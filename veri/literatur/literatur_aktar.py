"""
Türk besinlerini hakemli literatürden besinler.json'a ekler (kaynak kodu TR_LITERATUR).

Girdi:
  secim.json      veritabanına alınan kayıtlar ve her kayda giren makale değerleri
  kanit/*.json    makalelerden iki kez okunarak toplanmış ham değerler, künye ve lisans
Çıktı:
  ../web/besinler.json    eski TR_LITERATUR kayıtları silinip yenileri eklenir (tekrar çalıştırmak güvenli)
  cikti/denetim.csv       her kaydın hesap adımları, elle gözden geçirmek için

Kurallar (ayrıntı: TOPLAMA_KURALLARI.md, docs/LITERATUR.md):
  - secim.json'daki her değer kanıt dosyasında aynı makalede birebir bulunmalı; bulunmazsa betik durur.
  - Kuru madde bazlı değerler AYNI makalenin nemiyle ürüne çevrilir. Farklı makaleler karıştırılmaz.
  - Karbonhidrat farktan: 100 - su - protein - yağ - kül; diyet lifi ölçülmüşse ayrıca lif çıkarılır.
  - Enerji makalede varsa ondan, yoksa 4/9/4 (+ lif için 2) katsayılarıyla hesaplanır ve bu not düşülür.
  - Sodyum tuzdan (NaCl) hesaplanır: 1 g NaCl = 393,4 mg Na.
  - Makalenin ölçmediği her öge boş (null) kalır; tahmin yazılmaz.
Kullanım: python literatur_aktar.py   (web_aktar.py sonunda kendiliğinden çalışır)
"""
import csv
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
KAYNAK = "TR_LITERATUR"
NA_NACL = 393.4  # mg Na / g NaCl (22,99 / 58,44 x 1000)

# secim.json'daki girdi adı -> besinler.json öge kodu (girdiden doğrudan geçen ögeler)
DOGRUDAN = ["protein_g", "yag_g", "lif_g", "seker_g", "kolesterol_mg"]


class VeriHatasi(Exception):
    pass


def kanit_yukle():
    kanit = {}
    for yol in sorted((KOK / "kanit").glob("*.json")):
        kanit[yol.stem] = json.loads(yol.read_text(encoding="utf-8"))
    return kanit


def kaynagi_bul(kanit, k):
    """secim.json'daki kaynak tanımına uyan tek makaleyi döndürür."""
    adaylar = []
    for b in kanit[k["dosya"]]["besinler"]:
        if b["anahtar"] != k["anahtar"]:
            continue
        for kay in b["kaynaklar"]:
            if str(kay["kunye"]["yazarlar"]).startswith(k["yazar"]):
                adaylar.append(kay)
    if len(adaylar) != 1:
        raise VeriHatasi(f"{k}: kanıtta {len(adaylar)} makale eşleşti, tam 1 olmalı")
    return adaylar[0]


def degeri_dogrula(kay, oge, deger, ornek):
    """Değer makalenin kanıt kaydında birebir (aynı öge, aynı sayı, aynı örnek) geçmeli."""
    for v in kay["degerler"]:
        if v["oge"] != oge or v["deger"] is None or abs(float(v["deger"]) - deger) > 1e-9:
            continue
        metin = f"{v.get('not') or ''} {v.get('tablo') or ''}"
        if ornek and ornek not in metin:
            continue
        return v
    raise VeriHatasi(f"{kay['kunye']['yazarlar']}: {oge}={deger} (örnek: {ornek}) kanıtta yok")


def kayit_hesapla(s, kay, ogeler):
    ornek = s["kaynak"].get("ornek")
    g = {}
    for ad, v in s["girdiler"].items():
        kanit_oge = ad
        degeri_dogrula(kay, kanit_oge, v["deger"], ornek)
        g[ad] = v

    notlar = []
    # 1) Su
    if "su_g" in g:
        if g["su_g"]["baz"] != "yas":
            raise VeriHatasi(f"{s['id']}: su yaş bazlı olmalı")
        su = g["su_g"]["deger"]
    elif "kuru_madde_g" in g:
        su = round(100 - g["kuru_madde_g"]["deger"], 4)
        notlar.append(f"Su = 100 - kuru madde ({g['kuru_madde_g']['deger']})")
    else:
        raise VeriHatasi(f"{s['id']}: su ya da kuru madde yok")
    km = 100 - su

    def yas(ad):
        v = g[ad]
        if v["baz"] == "yas":
            return v["deger"]
        if v["baz"] == "kuru":
            return v["deger"] * km / 100
        if v["baz"] == "km_de":
            return v["deger"] * km / 100
        raise VeriHatasi(f"{s['id']}: bilinmeyen baz {v['baz']}")

    if any(v["baz"] == "kuru" for v in g.values()):
        notlar.append(f"Kuru madde bazlı değerler x {km / 100:.4f} (aynı makalenin nemi %{su}) ile ürüne çevrildi")

    d = {}
    d["su_g"] = su
    for ad, v in g.items():
        hedef = v.get("hedef", ad)
        if hedef in DOGRUDAN:
            d[hedef] = yas(ad)
        if v["baz"] == "km_de":
            notlar.append(f"{hedef}: kuru maddede %{v['deger']} x kuru madde %{km:.2f}")
    kul = yas("kul_g")
    tuz = None
    for ad, v in g.items():
        if v.get("hedef", ad) == "tuz_nacl_g":
            tuz = yas(ad)
    if tuz is not None:
        d["sodyum_mg"] = tuz * NA_NACL
        notlar.append(f"Sodyum tuzdan hesaplandı: {tuz:.3f} g NaCl x 393,4")

    # 2) Karbonhidrat (farktan)
    if "protein_g" not in d:
        raise VeriHatasi(f"{s['id']}: protein yok")
    yag_var = "yag_g" in d
    toplam = 100 - su - d["protein_g"] - d.get("yag_g", 0) - kul
    if "lif_g" in d:
        kh = toplam - d["lif_g"]
        yontem = "kullanılabilir (farktan - lif)"
    else:
        kh = toplam
        yontem = "farktan, lif dahil" if yag_var else "farktan, yağ ve lif dahil (yağ ölçülmemiş)"
    if kh < 0:
        notlar.append(f"Farktan karbonhidrat {kh:.2f} çıktı (analiz toplamı 100'ü aşıyor), 0 yazıldı")
        kh = 0.0
        yontem += "; farktan eksi çıktı, 0 yazıldı"
    d["karbonhidrat_g"] = kh
    if "seker_g" in d and d["seker_g"] > kh + 0.5:
        raise VeriHatasi(f"{s['id']}: şeker ({d['seker_g']}) karbonhidrattan ({kh}) büyük")

    # 3) Enerji
    if "enerji_kcal" in g:
        d["enerji_kcal"] = yas("enerji_kcal")
        notlar.append("Enerji makalenin kendi değeri")
    else:
        e = 4 * d["protein_g"] + 9 * d.get("yag_g", 0) + 4 * kh + 2 * d.get("lif_g", 0)
        d["enerji_kcal"] = e
        kat = "4 x protein + 9 x yağ + 4 x karbonhidrat" + (" + 2 x lif" if "lif_g" in d else "")
        notlar.append(f"Enerji makalede yok, hesaplandı: {kat}")

    satir = [None if k not in d else round(float(d[k]), 3) for k in ogeler]
    return satir, yontem, notlar, kul, tuz


def lisans_kisa(metin):
    """Kanıttaki uzun lisans notunu kısa etikete indirir (ayrıntı kanit/*.json'da kalır)."""
    m = (metin or "").strip()
    for etiket in ("CC BY-NC 4.0", "CC BY 4.0"):
        if m.startswith(etiket):
            return etiket
    return "belirsiz" if m.startswith("belirsiz") else "belirtilmemiş"


def kunye_metni(k):
    yil = k.get("yil") or "t.y."
    parca = [f"{k['yazarlar']} ({yil}). {k['baslik']}. {k.get('dergi') or ''}"]
    if k.get("cilt_sayi_sayfa"):
        parca.append(k["cilt_sayi_sayfa"])
    return ", ".join(p.strip().rstrip(".") for p in parca if p) + "."


def kayitlari_uret(ogeler):
    secim = json.loads((KOK / "secim.json").read_text(encoding="utf-8"))
    kanit = kanit_yukle()
    kayitlar, denetim = [], []
    for s in secim["besinler"]:
        kay = kaynagi_bul(kanit, s["kaynak"])
        satir, yontem, notlar, kul, tuz = kayit_hesapla(s, kay, ogeler)
        k = {**kay["kunye"], **s["kaynak"].get("kunye_duzeltme", {})}
        kayit = {
            "id": f"{KAYNAK}:{s['id']}", "kaynak": KAYNAK,
            "ad_tr": s["ad_tr"], "ad_en": s["ad_en"], "ad_de": "",
            "grup": s["grup"], "alt_grup": s["alt_grup"], "durum": s["durum"],
            "koken": "literatür", "kh_yontem": yontem, "d": satir,
            "kaynakca": {
                "metin": kunye_metni(k), "doi": k.get("doi") or "", "url": k.get("url") or "",
                "lisans": lisans_kisa(kay.get("lisans")),
            },
            "hesap_notu": notlar + ([s["not"]] if s.get("not") else []),
        }
        kayitlar.append(kayit)
        dk = dict(zip(ogeler, satir))
        denetim.append({
            "id": kayit["id"], "ad_tr": s["ad_tr"], "kaynak": kunye_metni(k),
            "su": dk["su_g"], "protein": dk["protein_g"], "yag": dk["yag_g"], "kul": round(kul, 3),
            "tuz": None if tuz is None else round(tuz, 3), "lif": dk["lif_g"],
            "karbonhidrat": dk["karbonhidrat_g"], "seker": dk["seker_g"],
            "enerji": dk["enerji_kcal"], "sodyum": dk["sodyum_mg"], "kh_yontem": yontem,
            "toplam_su_p_y_kul_kh_lif": round(sum(x or 0 for x in (dk["su_g"], dk["protein_g"], dk["yag_g"],
                                                                     dk["karbonhidrat_g"], dk["lif_g"])) + kul, 2),
            "lisans": kayit["kaynakca"]["lisans"], "notlar": " | ".join(kayit["hesap_notu"]),
        })
    return kayitlar, denetim


def ekle(hedef=None):
    hedef = hedef or KOK.parent / "web" / "besinler.json"
    veri = json.loads(Path(hedef).read_text(encoding="utf-8"))
    kayitlar, denetim = kayitlari_uret(veri["ogeler"])
    # Ana tablodaki iç tutarlılık denetimi bu kayıtlara da uygulanır; bulgu varsa besine not düşülür
    sys.path.insert(0, str(KOK.parent / "besin_veri"))
    from besin_denetim import denetle
    by_id = {x["id"]: x for x in kayitlar}
    for s in denetle(veri["ogeler"], kayitlar):
        if s["sinif"] == "sorun":
            by_id[s["id"]]["tutarsizlik"] = "; ".join(b.strip()[3:] if b.strip()[1:3] == ": " else b.strip()
                                                       for b in s["bulgular"].split(" | "))
    eski = len(veri["besinler"])
    veri["besinler"] = [b for b in veri["besinler"] if b["kaynak"] != KAYNAK] + kayitlar
    Path(hedef).write_text(json.dumps(veri, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (KOK / "cikti").mkdir(exist_ok=True)
    with open(KOK / "cikti" / "denetim.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(denetim[0]))
        w.writeheader()
        w.writerows(denetim)
    print(f"Literatür (TR_LITERATUR): {len(kayitlar)} kayıt eklendi; toplam {eski} -> {len(veri['besinler'])}")


if __name__ == "__main__":
    try:
        ekle()
    except VeriHatasi as e:
        sys.exit(f"HATA: {e}")
