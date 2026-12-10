"""
Görev 3 — Adım B: Şartnamelerdeki benzersiz malzeme adlarını besinler.json
kayıtlarıyla eşler, sınıf/durum/hazır ürün bilgisini ekler.

Kurallar:
  - Mevcut malzeme_eslesme.csv içinde onay dolu olan satırlara DOKUNULMAZ.
  - Malzeme adı config/cekirdek_liste.txt içindeki bir yaygın adla eşleşiyorsa
    doğrudan çekirdek kayıt kullanılır (Gemini'ye sorulmaz).
  - Malzeme metninde açıkça yazmıyorsa pişmiş/haşlanmış/konserve/kurutulmuş/
    dondurulmuş/hazır/toz kayıtları aday listesine HİÇ ALINMAZ.
  - sinif yalnızca kural ile besin grubundan türetilir ('kuruyemis' dahil).
  - Bulunamayan -> besin_id boş + neden.

Çıktı:
  veri/yemekler/malzeme_eslesme.csv
  veri/yemekler/malzeme_eslesme.xlsx
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.styles import Font
import pandas as pd
from google import genai
from google.genai import types

KOK = Path(__file__).resolve().parent
SARTNAME_CIKTI = KOK.parent / "tarifler" / "sartnameler" / "cikti"
BESIN_VERI = KOK.parent / "besin_veri"
CEKIRDEK_LISTE_TXT = BESIN_VERI / "config" / "cekirdek_liste.txt"
CEKIRDEK_ADAY_CSV = BESIN_VERI / "cikti" / "cekirdek_aday.csv"
BESINLER_JSON = KOK.parent / "web" / "besinler.json"
CIKTI_CSV = KOK / "malzeme_eslesme.csv"
CIKTI_XLSX = KOK / "malzeme_eslesme.xlsx"
ONBELLEK_JSON = KOK / ".malzeme_onbellek_v2.json"
OCR_DUZELTME_JSON = KOK / "config" / "ocr_duzeltme.json"

KAYNAK_ONCELIK = {"BLS_4_0": 0, "USDA_SR": 1, "USDA_FOUNDATION": 2}
SU_BESIN_ID = "BLS_4_0:N110000"  # İçme suyu

HAZIR_TOZ_KALIPLAR = [
    (r"puding\s*toz|çilekli\s*puding|fındık\s*puding|kakaolu\s*puding|muzlu\s*puding", "paket puding tozu"),
    (r"kremalı\s+tavuk\s+çorba|çorba\s+tozu|hazır\s+çorba", "paket çorba tozu"),
    (r"toz\s+kazandibi|kazandibi\s+tozu|revani\s+tozu|browni\s+tozu|supangle\s+tozu|keşkül\s+tozu|sakızlı\s+muhallebi", "hazır tatlı tozu"),
    (r"overex|kabartma\s+katkı|emülgatör", "pastacılık katkı maddesi"),
    (r"bulyon|et\s+suyu\s*\(dana\s+veya\s+tavuk\)", "hazır bulyon / et suyu"),
    (r"krem\s+şanti", "hazır krem şanti"),
]

# Yasaklı işlenmiş/pişmiş anahtarlar (malzeme metninde açıkça geçmiyorsa adaydan elenir)
ISLENMIS_KALIPLAR = [
    ("pismis", ("pismis", "haslanmis", "kizartilmis", "izgara", "firin", "kavrulmus", "bugulanmis", "kizarmis")),
    ("haslanmis", ("haslanmis", "pismis")),
    ("konserve", ("konserve", "salamura", "tursu")),
    ("kurutulmus", ("kurutulmus", "kuru")),
    ("dondurulmus", ("dondurulmus", "donuk")),
    ("hazir", ("hazir", "paket", "karisim")),
    ("toz", ("toz", "tozu", "pudra")),
]

# Doğal olarak kuru/toz/işlenmiş olan gruplar/besinler için "kuru" / "toz" yasağını gevşet
DOGAL_KURU_GRUPLAR = {"baklagil", "baharat"}

SISTEM_TALIMATI = """Sen deneyimli bir beslenme ve diyetetik uzmanısın.
Görevin, yemek ihalesi teknik şartnamelerinden çıkarılan her `malzeme` için YALNIZCA verilen `adaylar` listesinden en doğru TEK `besin_id` kaydını seçmektir.

KURALLAR:
1. YALNIZCA o satırın `adaylar` listesindeki bir `id` değerini döndür. Listede olmayan ID ASLA üretme.
2. Gerçekten karşılık gelen uygun bir besin yoksa `besin_id` = "" ve kısa bir `neden` yaz (ör. "veritabanında yok", "hazır ürün"). Zorlama eşleme YAPMA.
3. Kaynak önceliği: `cekirdek=true` > BLS_4_0 > USDA_SR > USDA_FOUNDATION.
4. Çıktı: her girdi için aynı `i` indeksiyle JSON dizisi: [{"i": 0, "besin_id": "...", "neden": "..."}, ...]."""

YANIT_SEMASI = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "i": {"type": "INTEGER"},
            "besin_id": {"type": "STRING"},
            "neden": {"type": "STRING"},
        },
        "required": ["i", "besin_id", "neden"],
    },
}


def tr_lower(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


_OCR_TABLO: dict | None = None


def ocr_duzelt(s: str) -> str:
    """config/ocr_duzeltme.json ile eşleştirme öncesi yazım/OCR normalizasyonu."""
    global _OCR_TABLO
    if _OCR_TABLO is None:
        if OCR_DUZELTME_JSON.exists():
            _OCR_TABLO = json.loads(OCR_DUZELTME_JSON.read_text(encoding="utf-8"))
        else:
            _OCR_TABLO = {"tam_esleme": {}, "parca_duzeltme": {}}
    t = tr_lower(re.sub(r"\s+", " ", s).strip())
    if t in _OCR_TABLO.get("tam_esleme", {}):
        return _OCR_TABLO["tam_esleme"][t]
    for eski, yeni in _OCR_TABLO.get("parca_duzeltme", {}).items():
        if eski in t:
            t = t.replace(eski, yeni)
    return t


def norm(s: str) -> str:
    return (
        ocr_duzelt(s)
        .replace("ı", "i")
        .replace("ğ", "g")
        .replace("ü", "u")
        .replace("ş", "s")
        .replace("ö", "o")
        .replace("ç", "c")
        .replace("â", "a")
        .replace("ä", "a")
        .replace("ß", "ss")
        .strip()
    )


def cekirdek_sozlugu_yukle(besin_by_id: dict[str, dict]) -> dict[str, str]:
    """
    config/cekirdek_liste.txt + cikti/cekirdek_aday.csv üzerinden
    normalize yaygin_ad -> besin_id haritası oluşturur.
    """
    harita: dict[str, str] = {}
    if CEKIRDEK_ADAY_CSV.exists():
        cdf = pd.read_csv(CEKIRDEK_ADAY_CSV, dtype=str, keep_default_na=False)
        for r in cdf.itertuples(index=False):
            bid = r.besin_id.strip()
            if not bid or bid not in besin_by_id:
                continue
            # Yalnızca besinler.json'da cekirdek=true olan (veya adayda eşleşmiş) kayıtlar
            yaygin = norm(r.yaygin_ad)
            if yaygin and yaygin not in harita:
                harita[yaygin] = bid
            ilk = norm(r.yaygin_ad.split(",")[0].split("(")[0])
            # "Pirinç, haşlanmış" gibi ikincil sürümler ilk parçayı ezmesin: çiğ/kuru öncelikli
            if ilk and ilk not in harita and "haslanmis" not in yaygin and "konserve" not in yaygin:
                harita[ilk] = bid
            if "/" in r.yaygin_ad:
                for parca in r.yaygin_ad.split("/"):
                    pn = norm(parca.split(",")[0].split("(")[0])
                    if pn and pn not in harita:
                        harita[pn] = bid

    # Ayrıca besinler.json'daki cekirdek=true kayıtlarının tam adlarını ekle
    for bid, b in besin_by_id.items():
        if not b.get("cekirdek"):
            continue
        tam = norm(b["ad_tr"])
        if tam and tam not in harita:
            harita[tam] = bid
        ilk = norm(b["ad_tr"].split(",")[0].split("(")[0])
        if ilk and ilk not in harita and b.get("durum") == "cig":
            harita[ilk] = bid

    return harita


def sinif_turet(malzeme: str, besin: dict | None) -> str:
    """sinif'i kural ile besinin grubundan/alt_grubundan türetir ('kuruyemis' dahil)."""
    n = norm(malzeme)
    if re.search(r"\btuz\b", n) and "tuzsuz" not in n and "limon tuzu" not in n:
        return "tuz"
    if "salca" in n:
        return "salca"
    if re.search(r"^(su|icme suyu|buz)(\b|\s*\()", n):
        return "sivi"

    if besin:
        g = besin["grup"]
        ag = besin.get("alt_grup", "")
        if g == "yag":
            return "yag_kizartma" if "kizartma" in n else "yag"
        if g == "et":
            if ag == "ET_KUMES":
                return "tavuk"
            if ag == "ET_BALIK":
                return "balik"
            if ag == "ET_YUMURTA":
                return "yumurta"
            return "kirmizi_et"
        if g == "sut":
            return "sut_urunu"
        if g == "tahil":
            if ag == "TAH_UN" or any(k in n for k in ("un", "nisasta", "galeta")):
                return "un"
            return "tahil"
        if g == "baklagil":
            return "baklagil"
        if g == "sebze":
            return "sebze"
        if g == "meyve":
            return "meyve"
        if g == "kuruyemis":
            return "kuruyemis"
        if g == "seker":
            return "seker"
        if g == "icecek":
            return "sivi"
        if g == "baharat":
            return "baharat"

    # Besin eşleşmemişse kural tabanlı yedek
    if any(k in n for k in ("ceviz", "findik", "badem", "fistik", "susam", "tahin", "cekirdek")):
        return "kuruyemis"
    if any(k in n for k in ("zeytinyag", "aycicek", "misirozu", "siviyag", "sivi yag", "tereyag", "margarin")):
        return "yag"
    if any(k in n for k in ("tavuk", "pilic", "hindi")):
        return "tavuk"
    if any(k in n for k in ("balik", "alabalik", "somon", "hamsi", "mezgit", "uskumru")):
        return "balik"
    if "yumurta" in n:
        return "yumurta"
    if any(k in n for k in ("dana", "kuzu", "sigir", "kiyma", "kusbasi", "ciger", "et ")):
        return "kirmizi_et"
    if any(k in n for k in ("sut", "yogurt", "peynir", "kasar", "lor", "krema", "ayran", "kaymak")):
        return "sut_urunu"
    if any(k in n for k in ("un", "nisasta", "irmik", "galeta")):
        return "un"
    if any(k in n for k in ("seker", "bal", "pekmez", "recel", "kakao", "cikolata", "vanilya", "pudra")):
        return "seker"
    if any(k in n for k in ("karabiber", "pul biber", "kimyon", "kekik", "nane", "sumak", "tarcin", "baharat", "sirke", "kabartma", "maya")):
        return "baharat"
    return "diger"


def durum_ve_hazir_notu(malzeme: str, sinif: str) -> tuple[str, str]:
    n = norm(malzeme)
    for pat, notu in HAZIR_TOZ_KALIPLAR:
        if re.search(pat, tr_lower(malzeme)):
            return "hazir_urun", notu
    if any(k in n for k in ("yufka", "milfoy", "puf boregi", "kol boregi", "sigara boregi", "pane", "kroket", "snitzel", "doner", "kemalpasa", "kadayif", "baklava", "pandispanya", "biskuvi")):
        return "hazir_urun", "hazır/yarı mamul ürün"
    if sinif in ("salca", "yag", "seker") and any(k in n for k in ("salca", "margarin", "ketcap", "mayonez", "hardal", "konserve", "salamura", "tursu")):
        return "hazir_urun", ""
    if sinif in ("baklagil", "tahil", "un", "baharat", "tuz", "seker", "kuruyemis") or "kuru " in n or "(kuru)" in n:
        return "kuru", ""
    return "cig", ""


def aday_uygun_mu(malzeme_norm: str, besin: dict) -> bool:
    """
    Kural 2: Malzeme metninde açıkça yazmıyorsa pişmiş/haşlanmış/konserve/
    kurutulmuş/dondurulmuş/hazır/toz kayıtları aday listesine HİÇ ALINMAZ.
    """
    ad_n = norm(besin["ad_tr"])
    grup = besin["grup"]

    # Pişmiş kayıt: malzeme metninde pişmiş/haşlanmış/kavrulmuş/ızgara/fırın/kızarmış yoksa ELE
    pismis_istendi = any(
        w in malzeme_norm
        for w in ("pismis", "haslanmis", "kavrulmus", "izgara", "firin", "kizartilmis", "kizarmis", "kozlenmis")
    )
    if besin.get("durum") == "pismis" and not pismis_istendi:
        return False

    for aday_kelime, malzeme_izinleri in ISLENMIS_KALIPLAR:
        if aday_kelime == "kurutulmus" and grup in DOGAL_KURU_GRUPLAR:
            continue
        if aday_kelime == "toz" and ("toz" in malzeme_norm or "pudra" in malzeme_norm or grup == "baharat" or "kakao" in malzeme_norm or "seker" in malzeme_norm):
            continue
        if aday_kelime in ad_n and not any(iz in malzeme_norm for iz in malzeme_izinleri):
            return False

    return True


def adaylari_bul(malzeme: str, besinler: list[dict], maks_aday: int = 12) -> list[dict]:
    n = norm(malzeme)
    sorgu = re.sub(r"\(\s*\d+[^)]*\)", "", n)
    kelimeler = [
        k for k in re.findall(r"[a-z0-9]+", sorgu)
        if len(k) >= 2 and k not in ("ve", "veya", "tip", "acik", "dokme", "yemeklik", "cig", "gr", "kg")
    ]
    if not kelimeler:
        kelimeler = [k for k in re.findall(r"[a-z0-9]+", n) if len(k) >= 2]

    puanli = []
    for b in besinler:
        if not aday_uygun_mu(n, b):
            continue

        tr_n = norm(b["ad_tr"])
        en_n = norm(b["ad_en"])
        birlesik = f"{tr_n} | {en_n}"
        tr_ilk = tr_n.split(",")[0].split("(")[0].strip()

        puan = 0.0
        if tr_ilk == sorgu or tr_n == sorgu:
            puan += 50.0
        elif tr_n.startswith(sorgu):
            puan += 28.0

        for k in kelimeler:
            k_yum = k[:-1] + "g" if len(k) >= 3 and k.endswith("k") else k
            if re.search(rf"(^|[\s,()/-]){re.escape(k)}", birlesik):
                puan += 15.0
            elif k_yum != k and re.search(rf"(^|[\s,()/-]){re.escape(k_yum)}", birlesik):
                puan += 11.0
            elif k in birlesik:
                puan += 6.0

        if puan <= 0:
            continue

        if b.get("cekirdek"):
            puan += 14.0
        k_sira = KAYNAK_ONCELIK.get(b["kaynak"], 9)
        puan += (2 - k_sira) * 2.5
        puan -= min(len(b["ad_tr"]), 80) * 0.06
        puanli.append((puan, k_sira, len(b["ad_tr"]), b))

    puanli.sort(key=lambda x: (-x[0], x[1], x[2]))
    return [x[3] for x in puanli[:maks_aday]]


def gemini_batch_sec(client: genai.Client, model: str, payload: list[dict], max_deneme: int = 10):
    icerik = json.dumps(payload, ensure_ascii=False)
    son_hata = None
    for deneme in range(1, max_deneme + 1):
        try:
            yanit = client.models.generate_content(
                model=model,
                contents=icerik,
                config=types.GenerateContentConfig(
                    system_instruction=SISTEM_TALIMATI,
                    response_mime_type="application/json",
                    response_schema=YANIT_SEMASI,
                    temperature=0.0,
                ),
            )
            veri = json.loads(yanit.text or "[]")
            return {
                int(o["i"]): (str(o.get("besin_id", "")).strip(), str(o.get("neden", "")).strip())
                for o in veri
            }
        except Exception as exc:
            son_hata = exc
            hata_str = str(exc)
            bekleme = 35.0 if ("429" in hata_str or "RESOURCE_EXHAUSTED" in hata_str) else min(20.0, 2 ** min(deneme, 4))
            print(f"[uyarı] Deneme {deneme}/{max_deneme}: {hata_str[:120]} — {bekleme:.0f}s bekleniyor...", file=sys.stderr, flush=True)
            time.sleep(bekleme)
    raise RuntimeError(f"Batch eşlenemedi: {son_hata}")


def xlsx_yaz(df: pd.DataFrame, yol: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = yol.stem[:31]
    ws.append(list(df.columns))
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in df.itertuples(index=False):
        ws.append(list(row))
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        maks = max((len(str(c.value or "")) for c in col), default=8)
        ws.column_dimensions[col[0].column_letter].width = min(max(maks + 2, 10), 46)
    wb.save(yol)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="gemini-2.5-flash")
    parser.add_argument("--batch-size", type=int, default=80)
    args = parser.parse_args()

    # Mevcut onaylı satırları birebir koru (ASLA dokunma!)
    mevcut_onayli: dict[str, dict] = {}
    if CIKTI_CSV.exists():
        eski = pd.read_csv(CIKTI_CSV, dtype=str, keep_default_na=False)
        for r in eski.to_dict(orient="records"):
            if r.get("onay", "").strip():
                mevcut_onayli[norm(r["malzeme"])] = r

    onbellek: dict[str, list[str]] = {}
    if ONBELLEK_JSON.exists():
        onbellek = json.loads(ONBELLEK_JSON.read_text(encoding="utf-8"))

    # Tüm 8 CSV'den benzersiz malzemeler (bolum=normal|cocuk, gida_degil hariç)
    sayac: Counter[str] = Counter()
    ornek_yazim: dict[str, Counter[str]] = {}
    csvler = sorted(p for p in SARTNAME_CIKTI.glob("*.csv") if not p.name.endswith("_porsiyon.csv"))
    for p in csvler:
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        df = df[df["bolum"].isin(["normal", "cocuk"]) & ~df["not"].str.contains("gida_degil", na=False)]
        for m in df["malzeme"]:
            temiz = re.sub(r"\s+", " ", m).strip()
            if not temiz:
                continue
            k = norm(temiz)
            sayac[k] += 1
            ornek_yazim.setdefault(k, Counter())[temiz] += 1

    malzemeler = [(k, ornek_yazim[k].most_common(1)[0][0], sayac[k]) for k, _ in sayac.most_common()]

    besin_verisi = json.loads(BESINLER_JSON.read_text(encoding="utf-8"))
    besinler = besin_verisi["besinler"]
    besin_by_id = {b["id"]: b for b in besinler}
    cekirdek_harita = cekirdek_sozlugu_yukle(besin_by_id)

    sonuclar: dict[str, tuple[str, str]] = {}
    gemini_gidecek: list[tuple[str, str, list[dict]]] = []
    cekirdek_eslesen = 0

    for k, ham_ad, _ in malzemeler:
        if k in mevcut_onayli:
            continue
        # 1) Su / buz -> içme suyu
        if re.match(r"^(su|icme suyu|buz)(\s*\(.*\))?$", k):
            sonuclar[k] = (SU_BESIN_ID, "")
            continue
        # 2) Bilinen hazır toz/katkı -> boş + neden
        hazir_bulundu = False
        for pat, notu in HAZIR_TOZ_KALIPLAR:
            if re.search(pat, tr_lower(ham_ad)):
                sonuclar[k] = ("", notu)
                hazir_bulundu = True
                break
        if hazir_bulundu:
            continue
        # 3) Kural 1: cekirdek_liste.txt yaygın adıyla doğrudan eşleşme
        sade_k = norm(re.sub(r"\([^)]*\)", "", ham_ad))
        if k in cekirdek_harita:
            sonuclar[k] = (cekirdek_harita[k], "")
            cekirdek_eslesen += 1
            continue
        if sade_k and sade_k in cekirdek_harita and not any(
            w in k for w in ("haslanmis", "pismis", "konserve", "dondurulmus", "kurutulmus", "toz")
        ):
            sonuclar[k] = (cekirdek_harita[sade_k], "")
            cekirdek_eslesen += 1
            continue
        # 4) Önbellek
        if k in onbellek:
            sonuclar[k] = (onbellek[k][0], onbellek[k][1])
            continue
        # 5) Kural 2: sıkı filtrelenmiş aday listesi -> Gemini
        adaylar = adaylari_bul(ham_ad, besinler, maks_aday=12)
        if not adaylar:
            sonuclar[k] = ("", "veritabanında uygun aday yok")
        else:
            gemini_gidecek.append((k, ham_ad, adaylar))

    print(
        f"Toplam: {len(malzemeler)} | Onaylı korunan: {len(mevcut_onayli)} | "
        f"Çekirdek/kural kesin: {len(sonuclar)} (çekirdek: {cekirdek_eslesen}) | Gemini'ye gidecek: {len(gemini_gidecek)}",
        flush=True,
    )

    if gemini_gidecek:
        client = genai.Client()
        batchler = []
        for bas in range(0, len(gemini_gidecek), args.batch_size):
            parca = gemini_gidecek[bas : bas + args.batch_size]
            payload = [
                {
                    "i": idx,
                    "malzeme": ham_ad,
                    "adaylar": [
                        {
                            "id": a["id"],
                            "kaynak": a["kaynak"],
                            "cekirdek": bool(a.get("cekirdek")),
                            "ad_tr": a["ad_tr"],
                            "durum": a["durum"],
                            "kcal": a["d"][0],
                        }
                        for a in adaylar
                    ],
                }
                for idx, (_, ham_ad, adaylar) in enumerate(parca)
            ]
            batchler.append((parca, payload))

        t0 = time.time()
        for tamam, (parca, payload) in enumerate(batchler, 1):
            secim = gemini_batch_sec(client, args.model, payload)
            for idx, (k, _, adaylar) in enumerate(parca):
                aday_id_set = {a["id"] for a in adaylar}
                bid, neden = secim.get(idx, ("", "eslesmedi"))
                if bid in aday_id_set:
                    sonuclar[k] = (bid, "")
                else:
                    sonuclar[k] = ("", neden or "veritabanında yok")
                onbellek[k] = [sonuclar[k][0], sonuclar[k][1]]
            ONBELLEK_JSON.write_text(json.dumps(onbellek, ensure_ascii=False), encoding="utf-8")
            print(f"İlerleme: {tamam}/{len(batchler)} batch ({time.time() - t0:.1f}s)", flush=True)

    satirlar = []
    for k, ham_ad, adet in malzemeler:
        if k in mevcut_onayli:
            # Onaylı satıra KESİNLİKLE dokunma
            satirlar.append(mevcut_onayli[k])
            continue
        bid, neden = sonuclar.get(k, ("", "eslesmedi"))
        b = besin_by_id.get(bid) if bid else None
        sinif = sinif_turet(ham_ad, b)
        durum, hazir_notu = durum_ve_hazir_notu(ham_ad, sinif)
        satirlar.append({
            "malzeme": ham_ad,
            "kullanim_sayisi": adet,
            "besin_id": bid,
            "besin_ad_tr": b["ad_tr"] if b else "",
            "kaynak": b["kaynak"] if b else "",
            "durum": durum,
            "yenilebilir_oran": "",
            "sinif": sinif,
            "hazir_urun_notu": hazir_notu,
            "neden": "" if bid else (neden or "veritabanında yok"),
            "onay": "",
        })

    df_out = pd.DataFrame(satirlar)
    df_out.to_csv(CIKTI_CSV, index=False, encoding="utf-8-sig")
    xlsx_yaz(df_out, CIKTI_XLSX)

    onayli_say = (df_out["onay"].str.strip() != "").sum()
    eslesen = (df_out["besin_id"] != "").sum()
    bos = (df_out["besin_id"] == "").sum()
    print(f"\nmalzeme_eslesme: {len(df_out)} satır | Onaylı korunan: {onayli_say} | Toplam eşleşen: {eslesen} | Boş: {bos}")
    print("Sınıf dağılımı:")
    print(df_out["sinif"].value_counts().to_string())


if __name__ == "__main__":
    main()
