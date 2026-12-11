"""
Standart yemek denetimi: her yemek için tek satırlık karne ve sıralı rapor.

Girdi (adim_c_birlestir.py çıktıları):
  yemekler_kurum.json, cikti/yemek_olcumleri.csv, cikti/hesaba_girmeyen_satirlar.csv,
  kcal_karsilastirma.csv
Çıktı:
  cikti/denetim_raporu.csv   (yemek başı karne, sorunlu → dikkat → uygun sıralı)
  ../../docs/YEMEK_DENETIMI.md (özet ve sorunlu yemek listesi)

Ölçütler (hepsi doğrulanabilir; dış kaynaktan değer uydurulmaz):
  K1 Aralık      : her malzeme, onu üreten yetişkin kaynakların min–max aralığında.
  K2 Kaynak      : en az 3 bağımsız kaynak (kopya grupları tek sayılır). 2 kaynak = zayıf.
  K3 Kcal        : standart kcal, yetişkin kaynakların kendi kcal'ının en düşüğünün %90'ı ile
                   en yükseğinin %110'u arasında. Dışındaysa, her kaynağın yazmadığı malzemeler
                   standart miktarla tamamlanıp yeniden bakılır; fark yalnız kaynağın eksik
                   yazımından geliyorsa "açıklandı" (ör. Alanya etli kuru fasulyede yağ ve salça yok).
                   Kıyma %20 yağlı kabulünden gelen fark da "açıklandı" sayılır ve yazılır.
  K4 Eksik satır : yetişkin kaynaklarda hesaba girmeyen (eşlenmemiş / birimi çevrilemeyen)
                   enerjisi önemli satır yok. Önemsiz sayılanlar: tuz, su, baharat, taze ot,
                   limon, 100 g'da 60 kcal'dan az besinler ve en fazla 3 g'lık satırlar.
                   Yemeğin kendi ana ürünü (tarhana, mantı...) K7'de sayılır, burada tekrar edilmez.
  K5 Resmî beyan : belgede kcal beyanı varsa (MEB), kcal/100 g çiğ farkı en fazla %35.
                   Beyan yalnız dedektördür; miktarlar beyana uydurulmaz. Çift okumayla
                   "belge_ici_tutarsiz" bulunan beyanlar (C7) sayılmaz.
  K6 Çocuk       : yalnız çocuk porsiyonlu kaynaktan (ölçeklenerek) gelen malzeme yok.
  K7 Durum       : taslak değil (ana malzeme eksik değil).

Sınıf:
  sorunlu : K1, K3, K4, K5 ya da K7'den biri tutmuyor.
  dikkat  : sorunlu değil ama K2 (2 kaynak) ya da K6 tutmuyor.
  uygun   : hepsi tutuyor.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
import re

from adim_c_birlestir import ad_ana_sozcukleri, norm

KOK = Path(__file__).resolve().parent
YEMEKLER_JSON = KOK / "yemekler_kurum.json"
BESINLER_JSON = KOK.parent / "web" / "besinler.json"
OLCUM_CSV = KOK / "cikti" / "yemek_olcumleri.csv"
HESABA_GIRMEYEN_CSV = KOK / "cikti" / "hesaba_girmeyen_satirlar.csv"
KCAL_KARSILASTIRMA_CSV = KOK / "kcal_karsilastirma.csv"
SATIR_KAYMASI_CSV = KOK / "cikti" / "satir_kaymasi_raporu.csv"
RAPOR_CSV = KOK / "cikti" / "denetim_raporu.csv"
RAPOR_MD = KOK.parent.parent / "docs" / "YEMEK_DENETIMI.md"

BEYAN_ESIK_YUZDE = 35.0
ONEMSIZ_KCAL_100G = 60.0
ONEMSIZ_KELIMELER = (
    "tuz", "su", "buz", "baharat", "biber toz", "karabiber", "kimyon", "nane", "kekik",
    "maydanoz", "dereotu", "dere otu", "roka", "limon", "sirke", "defne", "tarcin", "tarçın",
    "pul biber", "yenibahar", "vanilya", "karbonat", "kabartma", "sarimsak", "sarımsak",
)


def oku_csv(yol: Path) -> list[dict]:
    with open(yol, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def tr_kucuk(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


def onemsiz_mi(satir: dict, besin_kcal: dict[str, float]) -> bool:
    ad = tr_kucuk(satir["malzeme"])
    if satir["birim"] == "g":
        try:
            if float(satir["miktar"].replace(",", ".")) <= 3.0:
                return True
        except ValueError:
            pass
    if any(k in ad for k in ONEMSIZ_KELIMELER):
        return True
    k100 = besin_kcal.get(satir["besin_id"])
    return k100 is not None and k100 < ONEMSIZ_KCAL_100G


def main() -> None:
    yemekler = {y["ad"]: y for y in json.loads(YEMEKLER_JSON.read_text(encoding="utf-8"))["yemekler"]}
    besin_kcal = {
        b["id"]: b["d"][0]
        for b in json.loads(BESINLER_JSON.read_text(encoding="utf-8"))["besinler"]
        if b["d"][0] is not None
    }
    olcum = {r["yemek"]: r for r in oku_csv(OLCUM_CSV)}

    eksik: dict[str, list[dict]] = defaultdict(list)
    for r in oku_csv(HESABA_GIRMEYEN_CSV):
        if r["bolum"] != "normal" or onemsiz_mi(r, besin_kcal):
            continue
        # Yemeğin kendi hazır ürünü (ör. Tulumba'da TULUMBA TATLISI) yemek uyarısında zaten yazılı
        if not r["besin_id"] and ad_ana_sozcukleri(r["yemek"]) & set(re.split(r"[^a-z0-9]+", norm(r["malzeme"]))):
            continue
        eksik[r["yemek"]].append(r)

    belge_ici_tutarsiz = {
        (r["belge"], r["yemek"]) for r in oku_csv(SATIR_KAYMASI_CSV) if r["karar"] == "belge_ici_tutarsiz"
    } if SATIR_KAYMASI_CSV.exists() else set()
    beyan: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for r in oku_csv(KCAL_KARSILASTIRMA_CSV):
        if r.get("c1_haric", "").strip() == "evet" or not r.get("fark_100g_yuzde"):
            continue
        if (r["belge"], r["kaynak_ad"]) in belge_ici_tutarsiz:
            continue
        beyan[r["standart_ad"]].append((r["belge"], float(r["fark_100g_yuzde"])))

    satirlar = []
    for ad, y in yemekler.items():
        o = olcum.get(ad, {})
        bulgular: list[str] = []
        sorun = 0

        aralik_disi = [
            m["ad"] for m in y["malzemeler"]
            if not (m["aralik"][0] - 0.05 <= m["g_porsiyon"] <= m["aralik"][1] + 0.05)
        ]
        k1 = not aralik_disi
        if not k1:
            sorun += 2
            bulgular.append(f"K1 aralık dışı: {', '.join(aralik_disi)}")

        k2 = y["kaynak_sayisi"] >= 3
        if not k2:
            bulgular.append(f"K2 {y['kaynak_sayisi']} bağımsız kaynak")

        k3_durum = o.get("kcal_tutarli", "evet")
        kiyma_kabulu = any(u.startswith("kıyma %20 yağlı") for u in y["uyarilar"])
        if k3_durum == "hayir" and kiyma_kabulu:
            k3_durum = "kiyma"
        k3 = k3_durum in ("evet", "aciklandi", "kiyma")
        if k3_durum == "kiyma":
            bulgular.append(
                f"K3 açıklandı: standart kıyma %20 yağlı kabul edildi ({o.get('standart_kcal')} kcal); "
                f"kaynak reçeteler daha yağsız et yazıyor ({o.get('yetiskin_kaynak_kcallari')} kcal)"
            )
        if k3_durum == "aciklandi":
            bulgular.append(
                f"K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca {o.get('tamamlanmis_kaynak_kcallari')} kcal)"
            )
        if not k3:
            sorun += 2
            bulgular.append(
                f"K3 kcal {o.get('standart_kcal')} / kaynaklar {o.get('yetiskin_kaynak_kcallari')}"
            )

        ana_urun_yok = any("ana ürün verisi yok" in u for u in y["uyarilar"])
        e = [] if ana_urun_yok else eksik.get(ad, [])
        k4 = not e
        if not k4:
            sorun += len({(r["belge"], r["malzeme"]) for r in e})
            ornek = "; ".join(f"{r['belge']}: {r['malzeme']} {r['miktar']}{r['birim']} ({r['neden']})" for r in e[:4])
            bulgular.append(f"K4 hesaba girmeyen {len(e)} satır: {ornek}")

        b = beyan.get(ad, [])
        asan = [(bl, f) for bl, f in b if abs(f) > BEYAN_ESIK_YUZDE]
        k5 = not asan
        if not k5:
            sorun += 1
            bulgular.append("K5 beyan farkı (100 g): " + ", ".join(f"{bl} %{f:+.0f}" for bl, f in asan))

        cocuk = o.get("yalniz_cocuk_malzeme", "")
        k6 = not cocuk
        if not k6:
            bulgular.append(f"K6 yalnız çocuk kaynağından: {cocuk}")

        k7 = y["durum"] != "taslak"
        if not k7:
            sorun += 3
            bulgular.append("K7 taslak: " + ", ".join(u for u in y["uyarilar"] if "pişirme" not in u))

        if not (k1 and k3 and k4 and k5 and k7):
            sinif = "sorunlu"
        elif not (k2 and k6):
            sinif = "dikkat"
        else:
            sinif = "uygun"

        satirlar.append({
            "sinif": sinif,
            "yemek": ad,
            "durum": y["durum"],
            "kaynak_sayisi": y["kaynak_sayisi"],
            "standart_kcal": o.get("standart_kcal", ""),
            "K1_aralik": "✓" if k1 else "✗",
            "K2_kaynak": "✓" if k2 else "✗",
            "K3_kcal": ("✓" if k3_durum == "evet" else "açıklandı") if k3 else "✗",
            "K4_eksik_satir": "✓" if k4 else "✗",
            "K5_beyan": "✓" if k5 else "✗",
            "K6_cocuk": "✓" if k6 else "✗",
            "K7_durum": "✓" if k7 else "✗",
            "sorun_puani": sorun,
            "bulgular": " | ".join(bulgular),
        })

    sira = {"sorunlu": 0, "dikkat": 1, "uygun": 2}
    satirlar.sort(key=lambda r: (sira[r["sinif"]], -r["sorun_puani"], r["yemek"]))

    with open(RAPOR_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        w.writeheader()
        w.writerows(satirlar)

    say = {k: sum(1 for r in satirlar if r["sinif"] == k) for k in sira}
    print(f"Denetim: {len(satirlar)} yemek | sorunlu={say['sorunlu']} dikkat={say['dikkat']} uygun={say['uygun']}")
    print(f"  -> {RAPOR_CSV}")
    md_yaz(satirlar, say)
    print(f"  -> {RAPOR_MD}")


def md_yaz(satirlar: list[dict], say: dict[str, int]) -> None:
    olcut = "Ölçütler" + (__doc__ or "").split("Ölçütler", 1)[1]
    s = [
        "# Standart yemek denetimi",
        "",
        "Bu dosya `veri/yemekler/denetim.py` tarafından üretilir; elle düzenleme. "
        "Ayrıntılı karne: `veri/yemekler/cikti/denetim_raporu.csv`, hesaba girmeyen kaynak satırları: "
        "`veri/yemekler/cikti/hesaba_girmeyen_satirlar.csv`.",
        "",
        f"**{len(satirlar)} yemek:** {say['uygun']} uygun · {say['dikkat']} dikkat · {say['sorunlu']} sorunlu",
        "",
        "## Ölçütler",
        "",
        "```",
        olcut.strip(),
        "```",
        "",
        "Not: Türk yemeklerinin porsiyon başı enerjisi için asıl akademik kaynak (Merdol, *Toplu Beslenme "
        "Yapılan Kurumlar İçin Standart Yemek Tarifeleri*) açık erişimde değil; bu denetim dış kaynaktan "
        "değer almaz, yalnız kaynak belgelerin kendisine ve resmî kcal beyanlarına dayanır.",
        "",
    ]
    for sinif, baslik in (("sorunlu", "Sorunlu"), ("dikkat", "Dikkat"), ("uygun", "Uygun")):
        grup = [r for r in satirlar if r["sinif"] == sinif]
        s += [f"## {baslik} ({len(grup)})", ""]
        if sinif == "uygun":
            s += [", ".join(r["yemek"] for r in grup), ""]
            continue
        s += ["| Yemek | Durum | Kaynak | kcal | Bulgular |", "|---|---|---|---|---|"]
        for r in grup:
            bul = r["bulgular"].replace("|", "·")
            s.append(f"| {r['yemek']} | {r['durum']} | {r['kaynak_sayisi']} | {r['standart_kcal']} | {bul} |")
        s.append("")
    RAPOR_MD.write_text("\n".join(s), encoding="utf-8")


if __name__ == "__main__":
    main()
