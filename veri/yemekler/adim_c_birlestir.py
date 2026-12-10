"""
Görev 3 — Adım C (C1-C4 düzeltme turu dahil):
  - C1: c1_haric_yemekler.json içindeki çift okuma uyuşmazlıklarını hariç tutar.
  - C2: Birbirinin yerine geçebilen sınıflarda (yag, kirmizi_et, tavuk, balik,
        sivi, salca, tuz, seker, baharat) sınıf toplamı; sebze, meyve, tahil,
        un, baklagil, sut_urunu, yumurta, kuruyemis sınıflarında besin_id bazlı
        eşik ve birleştirme + config/ad_ana_malzeme.json ile ad koruyucu.
  - C3: Yağı >= 20 g/porsiyon veya kızartma/börek/köfte vb. ad taşıyan yemekleri
        cikti/kizartma_aday.xlsx dosyasına yazar ve durum="taslak" bırakır.
  - C4: kcal_karsilastirma.csv'ye belge_kcal_100g, standart_kcal_100g ve
        fark_100g_yuzde ekler; yufka için yaklasik:true + uyarı; Peynirli tepsi
        böreği < 100 g ise taslak.
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Font
import pandas as pd

KOK = Path(__file__).resolve().parent
SARTNAME_CIKTI = KOK.parent / "tarifler" / "sartnameler" / "cikti"
BESINLER_JSON = KOK.parent / "web" / "besinler.json"
YEMEK_ESLESME_CSV = KOK / "yemek_eslesme.csv"
MALZEME_ESLESME_CSV = KOK / "malzeme_eslesme.csv"
ANA_MALZEME_JSON = KOK / "config" / "ad_ana_malzeme.json"
ADET_GRAM_JSON = KOK / "config" / "adet_gram.json"
KESIN_KIZARTMA_JSON = KOK / "config" / "kesin_kizartma.json"
KOPYA_GRUPLARI_JSON = KOK / "config" / "kopya_gruplari.json"
BELGE_BIRIM_JSON = KOK / "config" / "belge_birim_varsayilan.json"
SATIR_DUZELTME_JSON = KOK / "config" / "belge_satir_duzeltme.json"
CIKTI_DIR = KOK / "cikti"
C1_HARIC_JSON = CIKTI_DIR / "c1_haric_yemekler.json"
CIKTI_JSON = KOK / "yemekler_kurum.json"
KCAL_KARSILASTIRMA_CSV = KOK / "kcal_karsilastirma.csv"
KIZARTMA_ADAY_XLSX = CIKTI_DIR / "kizartma_aday.xlsx"
ARALIK_DISI_CSV = CIKTI_DIR / "aralik_disi.csv"
TUTARSIZ_TARIF_CSV = CIKTI_DIR / "tutarsiz_tarif.csv"
HESABA_GIRMEYEN_CSV = CIKTI_DIR / "hesaba_girmeyen_satirlar.csv"
YEMEK_OLCUM_CSV = CIKTI_DIR / "yemek_olcumleri.csv"

# Yalnız birbirinin yerine geçebilen sınıflarda sınıf toplamı kullanılır (C2)
SINIF_TOPLAMI_SINIFLARI = {
    "yag",
    "yag_kizartma",
    "kirmizi_et",
    "tavuk",
    "balik",
    "sivi",
    "salca",
    "tuz",
    "seker",
    "baharat",
}

# Bu sınıflarda eşik ve birleştirme besin_id bazında yapılır (C2)
BESIN_BAZLI_SINIFLAR = {
    "sebze",
    "meyve",
    "tahil",
    "un",
    "baklagil",
    "sut_urunu",
    "yumurta",
    "kuruyemis",
    "diger",
}

KIZARTMA_AD_ANAHTARLAR = (
    "kizartma",
    "borek",
    "boregi",
    "kofte",
    "karniyarik",
    "imambayildi",
    "imam bayildi",
    "musakka",
    "tava",
    "tulumba",
    "lokma",
    "kalburabasti",
)

KATEGORI_PISMIS_G: dict[str, tuple[float, str]] = {
    "01": (165.0, "ogu_yemek_2019 (Çorbalar 150-180 g)"),
    "07": (175.0, "ogu_yemek_2019 (Pilav/Makarna 170-180 g)"),
    "10": (150.0, "ogu_yemek_2019 (Salata/Cacık 150 g)"),
    "11": (150.0, "ogu_yemek_2019 (Sütlü tatlılar 150 g)"),
    "12b": (175.0, "ogu_yemek_2019 (Komposto/Hoşaf 150-200 g)"),
}

HARIC_NOT_KALIPLAR = (
    "hazır ürün",
    "tek besin",
    "standarda girmez",
    "standart tarife girmez",
    "yemeklere girmez",
)

KAYNAK_ONCELIK = {"BLS_4_0": 0, "USDA_SR": 1, "USDA_FOUNDATION": 2}
YUFKA_LAVAS_ID = "BLS_4_0:B782100"
YUFKA_PHYLLO_ID = "USDA_SR:172791"


def tr_lower(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


def norm(s: str) -> str:
    return (
        tr_lower(s)
        .replace("ı", "i")
        .replace("ğ", "g")
        .replace("ü", "u")
        .replace("ş", "s")
        .replace("ö", "o")
        .replace("ç", "c")
        .replace("â", "a")
        .strip()
    )


def slugify(ad: str) -> str:
    s = norm(ad)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return f"{s}-kurum"


def sayi_coz(miktar_str: str) -> float | None:
    t = miktar_str.strip().replace(",", ".")
    if not t:
        return None
    if "-" in t:
        parcalar = t.split("-")
        try:
            a, b = float(parcalar[0]), float(parcalar[1])
            v = (a + b) / 2.0
            return v if v > 0 else None
        except ValueError:
            return None
    try:
        v = float(t)
        return v if v > 0 else None
    except ValueError:
        return None


def yenilebilir_oran_coz(deger: str) -> float:
    t = deger.strip().replace(",", ".")
    if not t:
        return 1.0
    try:
        v = float(t)
        return v if 0.0 < v <= 1.0 else 1.0
    except ValueError:
        return 1.0


def gram_coz(
    miktar_str: str,
    birim: str,
    besin_id: str = "",
    malzeme_ham: str = "",
    sinif: str = "",
    adet_tablo: dict | None = None,
    yenilebilir_oran: float = 1.0,
) -> tuple[float | None, bool, bool]:
    """
    Döndürür: (gram_veya_None, adet_onaysiz_mi, adet_eslenmedi_mi)
    - g: doğrudan gram
    - ml: süt 1.03, sıvı yağ 0.92, su/et suyu/diğer 1.0
    - adet: yalnız config/adet_gram.json'da varsa çevrilir; yoksa ASLA gram sayılmaz
    - yenilebilir_oran < 1.0 ise (ör. kemikli et) uygulanır
    """
    v = sayi_coz(miktar_str)
    if v is None:
        return None, False, False

    b = birim.strip().lower()
    if b == "g":
        return v * yenilebilir_oran, False, False

    if b == "ml":
        m_n = norm(malzeme_ham)
        if sinif in ("yag", "yag_kizartma") or "yag" in m_n:
            carpan = 0.92
        elif sinif == "sut_urunu" or "sut" in m_n or "ayran" in m_n or "kefir" in m_n:
            carpan = 1.03
        else:
            carpan = 1.0
        return v * carpan * yenilebilir_oran, False, False

    if b in ("adet", "demet"):
        tablo = "besin_id_ile" if b == "adet" else "demet_besin_id_ile"
        bilgi = (adet_tablo or {}).get(tablo, {}).get(besin_id)
        if bilgi and bilgi.get("gram"):
            gram = v * float(bilgi["gram"]) * yenilebilir_oran
            return gram, bool(bilgi.get("onaysiz", False)), False
        return None, False, True

    return None, False, False


def malzeme_kalemi_coz(
    malzeme_ham: str,
    miktar_str: str,
    birim: str,
    malzeme_harita: dict[str, dict],
    adet_tablo: dict | None = None,
) -> dict:
    """
    C5: Yalnız onay=evet satırlar besin_id olarak kabul edilir.
    C6: adet -> gram yalnızca config/adet_gram.json ile yapılır.
    C7: yenilebilir_oran (< 1.0) uygulanır.
    """
    m_ham = malzeme_ham.strip()
    m_norm = norm(re.sub(r"\s+", " ", m_ham).strip())
    m_es = malzeme_harita.get(m_norm)

    onayli = bool(m_es and m_es.get("onay", "").strip().lower() == "evet")
    besin_id = m_es["besin_id"].strip() if (onayli and m_es) else ""
    onaysiz_satir = bool(m_es and not onayli)

    if besin_id:
        besin_ad_tr = m_es["besin_ad_tr"].strip() or m_ham
        kaynak = m_es["kaynak"].strip()
        sinif = m_es["sinif"].strip() or "diger"
        yo = yenilebilir_oran_coz(m_es.get("yenilebilir_oran", ""))
    else:
        besin_ad_tr = m_ham
        kaynak = ""
        sinif = "diger"
        yo = 1.0

    gram, adet_onaysiz, adet_eslenmedi = gram_coz(
        miktar_str,
        birim,
        besin_id=besin_id,
        malzeme_ham=m_ham,
        sinif=sinif,
        adet_tablo=adet_tablo,
        yenilebilir_oran=yo,
    )

    return {
        "malzeme_ham": m_ham,
        "besin_id": besin_id,
        "besin_ad_tr": besin_ad_tr,
        "kaynak": kaynak,
        "sinif": sinif,
        "gram": gram,
        "birim": birim.strip(),
        "onaysiz_satir": onaysiz_satir,
        "adet_onaysiz": adet_onaysiz,
        "adet_eslenmedi": adet_eslenmedi,
    }


def agirlikli_ortanca(degerler: list[tuple[float, float]]) -> float:
    sirali = sorted(degerler, key=lambda x: x[0])
    toplam_w = sum(w for _, w in sirali)
    if toplam_w <= 0:
        return 0.0
    yarim = toplam_w / 2.0
    birikimli = 0.0
    for i, (val, w) in enumerate(sirali):
        birikimli += w
        if birikimli >= yarim:
            if abs(birikimli - yarim) < 1e-9 and i + 1 < len(sirali):
                return (val + sirali[i + 1][0]) / 2.0
            return val
    return sirali[-1][0]


def recete_kcal_ve_gram(kalemler: list[dict], besin_by_id: dict[str, dict]) -> tuple[float, float, int]:
    toplam_kcal = 0.0
    toplam_g = 0.0
    eksik = 0
    for r in kalemler:
        bid = r["besin_id"]
        g = r["gram"]
        if g is not None:
            toplam_g += g
        if not bid or g is None or bid not in besin_by_id:
            eksik += 1
            continue
        kcal100 = besin_by_id[bid]["d"][0]
        if kcal100 is None:
            eksik += 1
        else:
            toplam_kcal += (kcal100 * g) / 100.0
    return toplam_kcal, toplam_g, eksik


def xlsx_yaz(df: pd.DataFrame, yol: Path) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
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
        maks = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max(maks + 2, 12), 48)
    wb.save(yol)


def kesin_kizartma_mi(st_norm: str, cfg: dict) -> bool:
    if any(ak in st_norm for ak in cfg.get("ad_anahtarlar", [])):
        return True
    if any(sy in st_norm for sy in cfg.get("sabit_yemekler", [])):
        return True
    return False


def kizartilan_malzeme_isaretle(
    st_ad: str,
    malzemeler: list[dict],
    secilebilir_kurallar: list[dict] | None = None,
) -> str | None:
    """
    C10b: Kesin kızartma veya kizartma_secilebilir (12 yemek) için kızartılan
    ana malzemelere kizartilan=True ve kizartma_tipi ekler.
    """
    st_n = norm(st_ad)

    def bul_id(ids: tuple[str, ...]) -> list[dict]:
        return [m for m in malzemeler if m.get("besin_id") in ids]

    def bul_sinif(siniflar: tuple[str, ...]) -> list[dict]:
        return [m for m in malzemeler if m.get("sinif") in siniflar]

    # C10b: Sabit 12 seçilebilir yemek kuralı varsa doğrudan uygula
    if secilebilir_kurallar:
        for kural in secilebilir_kurallar:
            hedef = kural["hedef"]
            tip = kural["tip"]
            if hedef == "et":
                etler = bul_sinif(("kirmizi_et", "tavuk", "balik"))
                if etler:
                    etler[0]["kizartilan"] = True
                    etler[0]["kizartma_tipi"] = tip
            elif hedef == "patates":
                pat = bul_id(("BLS_4_0:K110100", "BLS_4_0:K110132"))
                if pat:
                    pat[0]["kizartilan"] = True
                    pat[0]["kizartma_tipi"] = tip
            elif hedef == "patlican":
                patl = bul_id(("BLS_4_0:G510100",))
                if patl:
                    patl[0]["kizartilan"] = True
                    patl[0]["kizartma_tipi"] = tip
        return None

    # Kesin kızartma yemekleri
    if "karisik kizartma" in st_n:
        for m in malzemeler:
            if m.get("besin_id") == "BLS_4_0:G510100":
                m["kizartilan"] = True
                m["kizartma_tipi"] = "patlican"
            elif m.get("besin_id") == "BLS_4_0:K110100":
                m["kizartilan"] = True
                m["kizartma_tipi"] = "patates"
            elif m.get("sinif") == "sebze" and m.get("g_porsiyon", 0) >= 15:
                m["kizartilan"] = True
                m["kizartma_tipi"] = "diger"
        return None

    if "patates" in st_n:
        pat = bul_id(("BLS_4_0:K110100", "BLS_4_0:K110132"))
        if pat:
            pat[0]["kizartilan"] = True
            pat[0]["kizartma_tipi"] = "patates"
            return None

    if any(k in st_n for k in ("borek", "boregi", "tulumba", "lokma", "pisi", "pacanga")):
        hamurlar = [
            m for m in malzemeler
            if m.get("besin_id") in ("BLS_4_0:D072000", "USDA_SR:172790", "USDA_SR:172791")
            or m.get("sinif") == "un"
            or "yufka" in norm(m.get("ad", ""))
            or "milfoy" in norm(m.get("ad", ""))
        ]
        if hamurlar:
            hamurlar[0]["kizartilan"] = True
            hamurlar[0]["kizartma_tipi"] = "hamur"
            return None

    adaylar = [m for m in malzemeler if m.get("sinif") not in ("yag", "yag_kizartma", "sivi", "tuz", "baharat", "seker", "salca")]
    if adaylar:
        en_buyuk = max(adaylar, key=lambda x: x.get("g_porsiyon", 0))
        en_buyuk["kizartilan"] = True
        en_buyuk["kizartma_tipi"] = "diger"
        return f"{st_ad}: en büyük '{en_buyuk['ad']}' diger olarak işaretlendi"
    return f"{st_ad}: kızartılan malzeme belirlenemedi"


# Yemek adından ana ürün sözcüğü çıkarılırken atlanan genel sözcükler
AD_GENEL_SOZCUKLER = {
    "corba", "corbasi", "tatli", "tatlisi", "yemegi", "yemek", "salata", "salatasi", "pilavi",
    "pilav", "hazir", "kurum", "etli", "kuru", "dolmasi", "sebzeli", "kremali", "firin", "sicak", "soguk", "taze",
}


def ad_ana_sozcukleri(standart_ad: str) -> set[str]:
    """Yemek adındaki ana ürün sözcükleri (ör. 'Tarhana çorbası' -> {'tarhana'})."""
    return {
        t for t in re.split(r"[^a-z0-9]+", norm(standart_ad))
        if len(t) >= 4 and t not in AD_GENEL_SOZCUKLER
    }


# Hazır ürün kullanan kaynaklar ayrı bir yemek olarak çıkar (Kemal kararı, 10.12.2026):
# "Tarhana çorbası" yalnız sıfırdan tarif veren kaynaklardan, "Tarhana çorbası (hazır ürünle)"
# hazır ürün kullanan kaynaklardan; ikisi birbirinin değerini etkilemez.
HAZIR_EK = " (hazır ürünle)"

# Şartnamelerde demet birimi farklı kısaltmalarla yazılıyor (çıkarımda 'not' sütununa birim:<x>)
DEMET_NOT = re.compile(r"birim:(de|demet|dm|dmt)(;|$)")

# Kıyma sınıf temsilcisi: %20 yağlı dana kıyma (Kemal kararı, 10.12.2026). Yemekte açıkça yazılır.
KIYMA_YAGLI_ID = "USDA_SR:174036"
KIYMA_UYARI = "kıyma %20 yağlı kabul edildi (USDA SR 174036, dana kıyma 80/20)"


def hazir_urun_kullaniyor(standart_ad: str, rec: dict) -> bool:
    """Reçetede, yemeğin adındaki ürün (tarhana, mantı...) karşılıksız hazır ürün olarak geçiyor mu."""
    soz = ad_ana_sozcukleri(standart_ad)
    return any(
        not k["besin_id"] and soz & set(re.split(r"[^a-z0-9]+", norm(k["malzeme_ham"])))
        for k in rec["kalemler"]
    )


def kopya_grubu_haritasi() -> dict[str, str]:
    """belge -> kopya grubu adı. Grupta olmayan belge kendi adını grup olarak alır."""
    if not KOPYA_GRUPLARI_JSON.exists():
        return {}
    cfg = json.loads(KOPYA_GRUPLARI_JSON.read_text(encoding="utf-8"))
    return {b: ad for ad, g in cfg.get("gruplar", {}).items() for b in g["belgeler"]}


def zorunlu_gruplari_bul(standart_ad: str, anahtar_gruplar: dict[str, list[list[str]]]) -> list[list[str]]:
    """Yemek adına göre config/ad_ana_malzeme.json içinden zorunlu besin_id gruplarını döndürür."""
    ad_n = norm(standart_ad)
    sonuc: list[list[str]] = []
    goruldu: set[tuple[str, ...]] = set()

    # Uzun anahtar kelimeler önce (ör. "taze fasulye" > "fasulye", "kırmızı mercimek" > "mercimek")
    for anahtar in sorted(anahtar_gruplar.keys(), key=len, reverse=True):
        ak_n = norm(anahtar)
        if re.search(rf"(^|[\s,()/-]){re.escape(ak_n)}($|[\s,()/-])", ad_n):
            for grup_ids in anahtar_gruplar[anahtar]:
                t = tuple(grup_ids)
                # Daha spesifik bir eşleşme zaten bu besinlerden birini içeriyorsa tekrar ekleme
                if any(set(t) & set(g) for g in goruldu):
                    continue
                goruldu.add(t)
                sonuc.append(grup_ids)
    return sonuc


def main():
    CIKTI_DIR.mkdir(parents=True, exist_ok=True)
    ye_df = pd.read_csv(YEMEK_ESLESME_CSV, dtype=str, keep_default_na=False)
    me_df = pd.read_csv(MALZEME_ESLESME_CSV, dtype=str, keep_default_na=False)
    besin_verisi = json.loads(BESINLER_JSON.read_text(encoding="utf-8"))
    besin_by_id = {b["id"]: b for b in besin_verisi["besinler"]}
    anahtar_gruplar = json.loads(ANA_MALZEME_JSON.read_text(encoding="utf-8"))["anahtar_gruplar"]
    adet_tablo = json.loads(ADET_GRAM_JSON.read_text(encoding="utf-8")) if ADET_GRAM_JSON.exists() else {}
    kesin_kizartma_cfg = json.loads(KESIN_KIZARTMA_JSON.read_text(encoding="utf-8")) if KESIN_KIZARTMA_JSON.exists() else {}
    kopya_harita = kopya_grubu_haritasi()
    # PDF'e bakılarak doğrulanmış birim yazım hataları: (belge, sayfa, yemek, malzeme, miktar) -> birim
    satir_duzeltme: dict[tuple, str] = {}
    if SATIR_DUZELTME_JSON.exists():
        for o in json.loads(SATIR_DUZELTME_JSON.read_text(encoding="utf-8"))["duzeltmeler"]:
            satir_duzeltme[(o["belge"], o["sayfa"], o["yemek_adi"], o["malzeme"], o["miktar"])] = o["birim"]
    belge_birim = (
        json.loads(BELGE_BIRIM_JSON.read_text(encoding="utf-8")).get("belgeler", {})
        if BELGE_BIRIM_JSON.exists() else {}
    )

    # C1 uyuşmazlık hariç listesi
    c1_haric: set[tuple[str, str]] = set()
    if C1_HARIC_JSON.exists():
        for o in json.loads(C1_HARIC_JSON.read_text(encoding="utf-8")):
            c1_haric.add((o["belge"], o["kaynak_ad"]))

    malzeme_harita = {norm(r["malzeme"]): r for r in me_df.to_dict(orient="records")}
    yemek_harita = {(r["belge"], r["kaynak_ad"]): r for r in ye_df.to_dict(orient="records")}

    # 8 şartname CSV'sinden reçeteleri oku
    belge_receteleri: dict[tuple[str, str], dict] = {}
    csvler = sorted(p for p in SARTNAME_CIKTI.glob("*.csv") if not p.name.endswith("_porsiyon.csv"))

    for p in csvler:
        belge = p.stem
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        df = df[df["bolum"].isin(["normal", "cocuk"]) & ~df["not"].str.contains("gida_degil", na=False)]
        not_sutunu = df.columns.get_loc("not")  # itertuples 'not' adını _9 yapar
        for r in df.itertuples(index=False):
            kaynak_ad = r.yemek_adi.strip()
            if not kaynak_ad or r.porsiyon_basina.strip().lower() == "hayir":
                continue
            anahtar = (belge, kaynak_ad)
            rec = belge_receteleri.setdefault(
                anahtar,
                {
                    "belge": belge,
                    "kaynak_ad": kaynak_ad,
                    "bolum": r.bolum.strip(),
                    "sayfa": int(r.sayfa) if r.sayfa.isdigit() else 0,
                    "kalemler": [],
                },
            )
            birim = r.birim
            if birim.strip().lower() == "diger" and DEMET_NOT.search(r[not_sutunu]):
                birim = "demet"  # belgede demet: de / demet / dm / dmt
            duz = satir_duzeltme.get((belge, int(r.sayfa) if r.sayfa.isdigit() else 0, r.yemek_adi, r.malzeme, r.miktar))
            if duz:
                birim = duz  # config/belge_satir_duzeltme.json
            elif (
                birim.strip().lower() == "diger"
                and "birim_belirtilmemis" in r[not_sutunu]
                and belge in belge_birim
            ):
                birim = belge_birim[belge]["birim"]  # belgenin kendi kuralı (config/belge_birim_varsayilan.json)
            kalem = malzeme_kalemi_coz(r.malzeme, r.miktar, birim, malzeme_harita, adet_tablo)
            kalem["miktar_ham"] = r.miktar
            rec["kalemler"].append(kalem)

    # standart_ad bazında grupla
    standart_gruplar: dict[str, dict] = {}
    for anahtar, rec in belge_receteleri.items():
        if anahtar in c1_haric:
            continue
        y_es = yemek_harita.get(anahtar)
        if not y_es:
            continue
        if y_es.get("bilesik", "").strip().lower() == "evet":
            continue
        not_low = tr_lower(y_es.get("not", ""))
        if any(k in not_low for k in HARIC_NOT_KALIPLAR):
            continue

        st_ad = y_es["standart_ad"].strip()
        if not st_ad:
            continue
        grp = standart_gruplar.setdefault(
            st_ad,
            {"standart_ad": st_ad, "kategori": y_es["kategori"].strip(), "belge_receteleri": {}},
        )
        belge = rec["belge"]
        if belge not in grp["belge_receteleri"] or len(rec["kalemler"]) > len(grp["belge_receteleri"][belge]["kalemler"]):
            grp["belge_receteleri"][belge] = rec

    # Hazır ürün / sıfırdan tarif ayrımı
    recete_yemek_adi: dict[tuple[str, str], str] = {}
    for st_ad in list(standart_gruplar):
        grp = standart_gruplar[st_ad]
        if len({kopya_harita.get(b, b) for b in grp["belge_receteleri"]}) < 2:
            continue  # tek kaynaklı yemek zaten listeye girmiyor; bölünmez
        hazir = {b: r for b, r in grp["belge_receteleri"].items() if hazir_urun_kullaniyor(st_ad, r)}
        if not hazir:
            continue
        sifirdan = {b: r for b, r in grp["belge_receteleri"].items() if b not in hazir}
        if all(r["bolum"] == "cocuk" or r["belge"] == "omu_hastane_2021" for r in hazir.values()):
            # yalnız çocuk belgesi ya da yalnız OMÜ Hastanesi hazır ürün kullanıyor: ayrı yemek açılmaz
            # (ikisi de tek başına yemek açamaz), bu reçete hesaptan çıkar
            grp["belge_receteleri"] = sifirdan
            continue
        h_ad = st_ad + HAZIR_EK
        standart_gruplar[h_ad] = {
            **grp, "standart_ad": h_ad, "belge_receteleri": hazir, "temel_ad": st_ad, "esi": st_ad,
        }
        for r in hazir.values():
            recete_yemek_adi[(r["belge"], r["kaynak_ad"])] = h_ad
        if sifirdan:
            grp["belge_receteleri"] = sifirdan
            grp["esi"] = h_ad
            grp["bolundu"] = True
        else:
            del standart_gruplar[st_ad]
        standart_gruplar[h_ad]["bolundu"] = True

    yemekler_cikti = []
    hesaba_girmeyen: list[dict] = []
    yemek_olcumleri: list[dict] = []
    kizartma_adaylari = []
    aralik_disi_satirlar = []
    tutarsiz_tarif_satirlar = []
    tutarsiz_oncesi_say = 0
    oran_yontemine_gecenler: list[str] = []
    kizartma_emin_degil: list[str] = []
    tek_kaynak_kizartmalar: list[tuple[str, str]] = []
    standart_kcal_100g_harita: dict[str, float] = {}
    standart_kcal_porsiyon_harita: dict[str, float] = {}
    secilebilir_harita = kesin_kizartma_cfg.get("secilebilir_yemekler", {})

    for st_ad in sorted(standart_gruplar.keys()):
        grp = standart_gruplar[st_ad]
        temel_ad = grp.get("temel_ad", st_ad)  # ad kurallarında "(hazır ürünle)" eki yok sayılır
        receteler = list(grp["belge_receteleri"].values())
        # Kopya grubu: aynı şablondan türeyen belgeler tek kaynak sayılır
        rec_gruplari = [kopya_harita.get(r["belge"], r["belge"]) for r in receteler]
        grup_uye_say = Counter(rec_gruplari)
        kaynak_sayisi = len(grup_uye_say)
        if kaynak_sayisi < 2 and not grp.get("bolundu"):
            if kesin_kizartma_mi(norm(st_ad), kesin_kizartma_cfg):
                tek_kaynak_kizartmalar.append((st_ad, receteler[0]["belge"]))
            continue
        if all(r["belge"] == "omu_hastane_2021" for r in receteler):
            continue

        kaynak_agirliklari = [
            (0.5 if r["belge"] == "omu_hastane_2021" else 1.0) / grup_uye_say[g]
            for r, g in zip(receteler, rec_gruplari)
        ]
        zorunlu_gruplar = zorunlu_gruplari_bul(temel_ad, anahtar_gruplar)

        # Her kalem için birleştirme anahtarı:
        # - SINIF_TOPLAMI_SINIFLARI -> ("sinif", sinif)
        # - BESIN_BAZLI_SINIFLAR -> ("besin", besin_id) (veya eşleşmemişse ("ham", norm(malzeme_ham)))
        # Ayrıca aynı zorunlu gruptaki alternatif besin_id'leri (ör. taze + dondurulmuş bezelye)
        # tek bir anahtar altında birleştir!
        id_to_zorunlu: dict[str, str] = {}
        for zi, z_ids in enumerate(zorunlu_gruplar):
            for zid in z_ids:
                id_to_zorunlu[zid] = f"zorunlu:{zi}"

        def kalem_anahtari(k: dict) -> str:
            if k["besin_id"] in id_to_zorunlu:
                return id_to_zorunlu[k["besin_id"]]
            if k["sinif"] in SINIF_TOPLAMI_SINIFLARI:
                return f"sinif:{k['sinif']}"
            if k["besin_id"]:
                return f"besin:{k['besin_id']}"
            return f"ham:{norm(k['malzeme_ham'])}"

        kaynak_kovalari: list[dict[str, float]] = []
        kova_tur_sayac: dict[str, Counter[tuple[str, str, str, str]]] = defaultdict(Counter)
        kova_ham_sayac: dict[str, Counter[tuple[str, str]]] = defaultdict(Counter)
        kova_yufka_mi: set[str] = set()
        kova_kadayif_mi: set[str] = set()
        kova_adet_onaysiz: set[str] = set()
        adet_eslenmedi_adlar: list[str] = []
        kova_sinif: dict[str, str] = {}

        for rec, w in zip(receteler, kaynak_agirliklari):
            kova_g: dict[str, float] = defaultdict(float)
            for k in rec["kalemler"]:
                ka = kalem_anahtari(k)
                kova_sinif.setdefault(ka, k["sinif"])
                if k["gram"] is not None:
                    kova_g[ka] += k["gram"]
                if k.get("adet_onaysiz"):
                    kova_adet_onaysiz.add(ka)
                if k.get("adet_eslenmedi"):
                    ad_lbl = k["malzeme_ham"]
                    if ad_lbl not in adet_eslenmedi_adlar:
                        adet_eslenmedi_adlar.append(ad_lbl)
                if k["besin_id"]:
                    kova_tur_sayac[ka][(k["besin_id"], k["besin_ad_tr"], k["kaynak"], k["sinif"])] += 1
                kova_ham_sayac[ka][(k["besin_ad_tr"] or k["malzeme_ham"], k["sinif"])] += 1
                if "yufka" in norm(k["malzeme_ham"]) and k["besin_id"] == YUFKA_LAVAS_ID:
                    kova_yufka_mi.add(ka)
                if "kadayif" in norm(k["malzeme_ham"]) and k["besin_id"] == YUFKA_PHYLLO_ID:
                    kova_kadayif_mi.add(ka)

            kaynak_kovalari.append(dict(kova_g))

        # Yetişkin (normal) kaynak kümesi; hiç yoksa çocuk kaynaklarına düşülür
        yetiskin_indeksler = [
            i for i, (rec, kv) in enumerate(zip(receteler, kaynak_kovalari))
            if rec["bolum"] == "normal" and sum(kv.values()) > 0
        ]
        if not yetiskin_indeksler:
            yetiskin_indeksler = [
                i for i, kv in enumerate(kaynak_kovalari) if sum(kv.values()) > 0
            ]
        if not yetiskin_indeksler:
            continue

        # Her kovanın kaç kaynakta geçtiğini ve aynı yetişkin kümesindeki gramlarını topla (D1)
        # Eşik sayımı kopya grubu bazında: aynı gruptaki iki belge bir kaynak sayılır
        kova_gruplari: dict[str, set[str]] = defaultdict(set)
        kova_yetiskin_g: dict[str, list[tuple[float, float]]] = defaultdict(list)

        for i, (rec, kv, w) in enumerate(zip(receteler, kaynak_kovalari, kaynak_agirliklari)):
            if sum(kv.values()) <= 0:
                continue
            for ka, g in kv.items():
                if g <= 0:
                    continue
                kova_gruplari[ka].add(rec_gruplari[i])
                if i in yetiskin_indeksler:
                    kova_yetiskin_g[ka].append((g, w))

        kova_kaynak_say: Counter[str] = Counter({ka: len(g) for ka, g in kova_gruplari.items()})
        esik = math.ceil(kaynak_sayisi / 2)
        tum_kovalar = set(kova_kaynak_say.keys())
        dahil_kovalar: list[str] = []
        opsiyonel = []

        for ka in sorted(tum_kovalar):
            zorunlu_mu = ka.startswith("zorunlu:")
            if (kova_kaynak_say[ka] >= esik or zorunlu_mu) and kova_kaynak_say[ka] > 0:
                dahil_kovalar.append(ka)
            elif kova_kaynak_say[ka] > 0:
                en_sik_ad = kova_ham_sayac[ka].most_common(1)[0][0][0]
                opsiyonel.append({"ad": en_sik_ad, "kac_kaynakta": kova_kaynak_say[ka]})

        if not dahil_kovalar:
            continue

        # D1: Ana malzeme seçimi (yetişkin kaynaklarda medyan gramı en büyük ana malzeme)
        ana_adaylar = [
            ka for ka in dahil_kovalar
            if kova_yetiskin_g[ka] and kova_sinif.get(ka) not in ("sivi", "tuz", "baharat")
        ]
        if not ana_adaylar:
            ana_adaylar = [ka for ka in dahil_kovalar if kova_yetiskin_g[ka]]
        if not ana_adaylar:
            continue

        ana_kova = max(
            ana_adaylar,
            key=lambda ka: (
                agirlikli_ortanca(kova_yetiskin_g[ka]),
                len(kova_yetiskin_g[ka]),
            ),
        )
        ana_gram = agirlikli_ortanca(kova_yetiskin_g[ana_kova])

        # D1: Her dahil kova için g_porsiyon ve aralik AYNI yetişkin kaynak kümesinden hesaplanır:
        # - Yetişkin kaynaklarda >= 2 gözlem varsa (veya çocuk kaynak katkısı yoksa):
        #   doğrudan yetişkin porsiyon gramlarının ağırlıklı ortancası (daima [min, max] içinde).
        # - Yetişkin kaynak 1 tane ve çocuk kaynaklar da oran veriyorsa:
        #   yetişkin gram + çocuk kaynakların ana malzemeye göre ölçeklenmiş gramlarının ortancası.
        # - Yalnız çocuk kaynaklarda varsa: medyan(g / ana_g) * ana_gram.
        dahil_kova_gram: dict[str, float] = {}
        dahil_kova_aralik: dict[str, list[float]] = {}
        dahil_kova_gerekce: dict[str, str] = {}

        for ka in dahil_kovalar:
            yetiskin_ciftler = kova_yetiskin_g[ka]
            yetiskin_degerler = [g for g, _ in yetiskin_ciftler]

            cocuk_olcekli: list[tuple[float, float]] = []
            for i, (rec, kv, w) in enumerate(zip(receteler, kaynak_kovalari, kaynak_agirliklari)):
                if i in yetiskin_indeksler:
                    continue
                g_k = kv.get(ka, 0.0)
                g_a = kv.get(ana_kova, 0.0)
                if g_k > 0 and g_a > 0:
                    cocuk_olcekli.append(((g_k / g_a) * ana_gram, w))

            # Kural (Kemal, 10 Aralık 2026): bir malzeme en az bir yetişkin kaynakta varsa
            # değeri YALNIZ yetişkin kaynaklardan gelir. Çocuk porsiyonu yetişkinin küçültülmüş
            # hâli değildir (bileşim de farklı: ör. çocukta 50 g fasulyeye 20 g et), bu yüzden
            # çocuk oranı yalnız hiçbir yetişkin kaynakta bulunmayan malzemede kullanılır.
            if ka == ana_kova:
                g_val = ana_gram
                gerekce = "ana_malzeme_medyani"
            elif yetiskin_ciftler:
                g_val = agirlikli_ortanca(yetiskin_ciftler)
                gerekce = "yetiskin_medyani"
            elif cocuk_olcekli:
                g_val = agirlikli_ortanca(cocuk_olcekli)
                gerekce = "yalniz_cocuk_kaynagi_olcekli"
            else:
                tum_g_k = [
                    (kv[ka], w)
                    for kv, w in zip(kaynak_kovalari, kaynak_agirliklari)
                    if kv.get(ka, 0.0) > 0
                ]
                g_val = agirlikli_ortanca(tum_g_k)
                gerekce = "yalniz_cocuk_kaynagi"

            dahil_kova_gram[ka] = g_val
            if yetiskin_degerler:
                dahil_kova_aralik[ka] = [round(min(yetiskin_degerler), 1), round(max(yetiskin_degerler), 1)]
            elif cocuk_olcekli:
                # Aralık, değeri üreten ölçeklenmiş çocuk değerlerinden (aynı küme)
                olc = [g for g, _ in cocuk_olcekli]
                dahil_kova_aralik[ka] = [round(min(olc), 1), round(max(olc), 1)]
            else:
                tum_d = [kv[ka] for kv in kaynak_kovalari if kv.get(ka, 0.0) > 0]
                dahil_kova_aralik[ka] = [round(min(tum_d), 1), round(max(tum_d), 1)] if tum_d else [round(g_val, 1), round(g_val, 1)]
            dahil_kova_gerekce[ka] = gerekce

        porsiyon_cig_g = sum(dahil_kova_gram.values())
        if porsiyon_cig_g <= 0:
            continue

        # Her kova için temsilci besin_id ve kcal/100g haritası (tutarlılık kontrolü için)
        kova_temsilci: dict[str, tuple[str, str, str]] = {}
        for ka in dahil_kovalar:
            if kova_tur_sayac[ka]:
                sec = sorted(
                    kova_tur_sayac[ka].items(),
                    key=lambda kv: (-kv[1], KAYNAK_ONCELIK.get(kv[0][2], 9), kv[0][1]),
                )[0][0]
                kova_temsilci[ka] = (sec[0], sec[1], sec[3])
            else:
                bad, sinif = kova_ham_sayac[ka].most_common(1)[0][0]
                kova_temsilci[ka] = ("", bad, sinif)

        def kova_harita_kcal(g_harita: dict[str, float]) -> float:
            top_k = 0.0
            for ka_i, g_i in g_harita.items():
                bid_i = kova_temsilci[ka_i][0]
                if bid_i and bid_i in besin_by_id and besin_by_id[bid_i]["d"][0] is not None:
                    top_k += (besin_by_id[bid_i]["d"][0] * g_i) / 100.0
            return top_k

        # Yetişkin kaynakların kendi kcal/porsiyon değerleri (Tutarlılık kontrolü #1)
        yetiskin_kaynak_kcallar: list[tuple[str, float]] = []
        for idx_y in yetiskin_indeksler:
            rec_y = receteler[idx_y]
            kc_y, _, _ = recete_kcal_ve_gram(rec_y["kalemler"], besin_by_id)
            if kc_y > 0:
                yetiskin_kaynak_kcallar.append((rec_y["belge"], kc_y))

        ilk_st_kcal = kova_harita_kcal(dahil_kova_gram)
        kcal_tutarsiz_ilk = False
        if yetiskin_kaynak_kcallar:
            k_min = min(k for _, k in yetiskin_kaynak_kcallar) * 0.90
            k_max = max(k for _, k in yetiskin_kaynak_kcallar) * 1.10
            if ilk_st_kcal < k_min or ilk_st_kcal > k_max:
                kcal_tutarsiz_ilk = True
                tutarsiz_oncesi_say += 1

        def yetiskin_oranlari(ka_o: str) -> list[tuple[float, float]]:
            """Malzemenin ana malzemeye oranları, yalnız yetişkin kaynaklardan."""
            out = []
            for i_o in yetiskin_indeksler:
                kv_o = kaynak_kovalari[i_o]
                g_k, g_a = kv_o.get(ka_o, 0.0), kv_o.get(ana_kova, 0.0)
                if g_k > 0 and g_a > 0:
                    out.append((g_k / g_a, kaynak_agirliklari[i_o]))
            return out

        # Oran tutarsızlığı kontrolü (ör. Sütlaç: süt/şeker oranı sapması > %20)
        oran_tutarsiz = False
        for ka in dahil_kovalar:
            if ka == ana_kova:
                continue
            sinif_ka = kova_temsilci[ka][2]
            if dahil_kova_gram[ka] < 10.0 and sinif_ka not in ("seker", "yag"):
                continue
            oranlar_ka = yetiskin_oranlari(ka)
            if len(oranlar_ka) >= 2 and ana_gram > 0:
                med_oran = agirlikli_ortanca(oranlar_ka)
                mevcut_oran = dahil_kova_gram[ka] / ana_gram
                if med_oran > 0 and abs(mevcut_oran - med_oran) / med_oran > 0.20:
                    oran_tutarsiz = True
                    break

        # Tutarlılık #3: kcal veya oran tutarsızsa "ana malzemeye oran" yöntemini dene
        if kcal_tutarsiz_ilk or oran_tutarsiz:
            aday_gram: dict[str, float] = {ana_kova: ana_gram}
            aday_gerekce: dict[str, str] = {ana_kova: "ana_malzeme_medyani"}
            for ka in dahil_kovalar:
                if ka == ana_kova:
                    continue
                oranlar_ka = yetiskin_oranlari(ka)
                if oranlar_ka:
                    aday_gram[ka] = agirlikli_ortanca(oranlar_ka) * ana_gram
                    aday_gerekce[ka] = "ana_malzemeye_oran_duzeltmesi"
                else:
                    aday_gram[ka] = dahil_kova_gram[ka]
                    aday_gerekce[ka] = dahil_kova_gerekce[ka]

            # Aday yöntem yalnız TÜM malzemeler kendi yetişkin aralığında kalıyorsa uygulanır
            # (birleştirilmiş miktar, onu üreten kaynakların aralığının dışına çıkamaz - D1).
            yeni_st_kcal = kova_harita_kcal(aday_gram)
            hepsi_aralikta = all(
                dahil_kova_aralik[ka][0] - 0.05 <= round(g_v, 1) <= dahil_kova_aralik[ka][1] + 0.05
                for ka, g_v in aday_gram.items()
            )
            kabul = False
            if hepsi_aralikta:
                if kcal_tutarsiz_ilk and yetiskin_kaynak_kcallar:
                    k_ort = sum(k for _, k in yetiskin_kaynak_kcallar) / len(yetiskin_kaynak_kcallar)
                    kabul = abs(yeni_st_kcal - k_ort) < abs(ilk_st_kcal - k_ort)
                elif oran_tutarsiz:
                    kabul = True

            if kabul:
                dahil_kova_gram = aday_gram
                dahil_kova_gerekce = aday_gerekce
                porsiyon_cig_g = sum(dahil_kova_gram.values())
                oran_yontemine_gecenler.append(st_ad)

        # Son kcal tutarlılık kontrolü -> hâlâ dışındaysa tutarsiz_tarif.csv'ye yaz
        son_st_kcal = kova_harita_kcal(dahil_kova_gram)
        if yetiskin_kaynak_kcallar:
            k_min = min(k for _, k in yetiskin_kaynak_kcallar) * 0.90
            k_max = max(k for _, k in yetiskin_kaynak_kcallar) * 1.10
            if son_st_kcal < k_min or son_st_kcal > k_max:
                # En çok sapan malzemeyi bul (yetişkin kaynak ortalamasına göre kcal farkı)
                en_sapan_ad = ""
                en_sapan_fark = -1.0
                for ka in dahil_kovalar:
                    bid_i, bad_i, _ = kova_temsilci[ka]
                    k100 = besin_by_id[bid_i]["d"][0] if (bid_i and bid_i in besin_by_id and besin_by_id[bid_i]["d"][0] is not None) else 0.0
                    ort_g = sum(kaynak_kovalari[idx_y].get(ka, 0.0) for idx_y in yetiskin_indeksler) / len(yetiskin_indeksler)
                    fark_kcal = abs(dahil_kova_gram[ka] - ort_g) * k100 / 100.0
                    if fark_kcal > en_sapan_fark:
                        en_sapan_fark = fark_kcal
                        en_sapan_ad = f"{bad_i} ({round(dahil_kova_gram[ka],1)}g vs ort {round(ort_g,1)}g)"
                tutarsiz_tarif_satirlar.append({
                    "yemek": st_ad,
                    "standart_kcal": round(son_st_kcal, 1),
                    "kaynak_kcallari": "; ".join(f"{b}:{round(k,1)}" for b, k in yetiskin_kaynak_kcallar),
                    "en_cok_sapan_malzeme": en_sapan_ad,
                })

        # Denetim için yemek başı ölçümler (JSON'a yazılmaz)
        kcal_tutarli_mi = True
        if yetiskin_kaynak_kcallar:
            k_min = min(k for _, k in yetiskin_kaynak_kcallar) * 0.90
            k_max = max(k for _, k in yetiskin_kaynak_kcallar) * 1.10
            kcal_tutarli_mi = k_min <= son_st_kcal <= k_max
        # Kaynak eksik reçete mi? Her yetişkin kaynağın yazmadığı (standarda giren) malzemeleri
        # standart miktarla tamamlayıp yeniden karşılaştır. Fark yalnız eksik yazımdan geliyorsa
        # tutarsızlık "açıklandı" sayılır; standart değişmez.
        tamam_kcallar: list[float] = []
        for idx_y in yetiskin_indeksler:
            kv_y = kaynak_kovalari[idx_y]
            kc_y, _, _ = recete_kcal_ve_gram(receteler[idx_y]["kalemler"], besin_by_id)
            eksik_g = {ka: g for ka, g in dahil_kova_gram.items() if kv_y.get(ka, 0.0) <= 0}
            tamam_kcallar.append(kc_y + kova_harita_kcal(eksik_g))
        kcal_tamamla_tutarli = True
        if tamam_kcallar:
            kcal_tamamla_tutarli = (
                min(tamam_kcallar) * 0.90 <= son_st_kcal <= max(tamam_kcallar) * 1.10
            )
        yemek_olcumleri.append({
            "yemek": st_ad,
            "kaynak_sayisi": kaynak_sayisi,
            "yetiskin_kaynak_sayisi": len(yetiskin_indeksler) if any(receteler[i]["bolum"] == "normal" for i in yetiskin_indeksler) else 0,
            "standart_kcal": round(son_st_kcal, 1),
            "yetiskin_kaynak_kcallari": "; ".join(f"{b}:{round(k, 1)}" for b, k in yetiskin_kaynak_kcallar),
            "kcal_tutarli": "evet" if kcal_tutarli_mi else ("aciklandi" if kcal_tamamla_tutarli else "hayir"),
            "tamamlanmis_kaynak_kcallari": "; ".join(str(round(k, 1)) for k in tamam_kcallar),
            "oran_yontemi": "evet" if st_ad in oran_yontemine_gecenler else "hayir",
            "yalniz_cocuk_malzeme": "; ".join(
                kova_temsilci[ka][1] for ka, g in dahil_kova_gerekce.items() if g.startswith("yalniz_cocuk")
            ),
        })

        # Hesaba girmeyen kaynak satırları (eşlenmemiş ya da grama çevrilemeyen): denetim raporu için
        for rec in receteler:
            for k in rec["kalemler"]:
                if k["besin_id"] and k["gram"] is not None:
                    continue
                if not k["besin_id"]:
                    neden_h = "onay_bekliyor" if k.get("onaysiz_satir") else "eslesmemis"
                else:
                    neden_h = "birim_cevrilemedi"
                hesaba_girmeyen.append({
                    "yemek": st_ad,
                    "belge": rec["belge"],
                    "bolum": rec["bolum"],
                    "sayfa": rec["sayfa"],
                    "malzeme": k["malzeme_ham"],
                    "miktar": k.get("miktar_ham", ""),
                    "birim": k["birim"],
                    "besin_id": k["besin_id"],
                    "neden": neden_h,
                })

        # Ana ürün verisi yok: yemeğin adındaki ürün (tarhana, mantı, keşkül, döner...) kaynakta
        # hazır ürün olarak geçiyor ama eşlenemiyor ya da grama çevrilemiyorsa sessizce düşmesin.
        ad_sozcukleri = ad_ana_sozcukleri(temel_ad)
        hazir_urun_gruplari: set[str] = set()
        hazir_urun_adlari: list[str] = []
        for rec, grp_ad in zip(receteler, rec_gruplari):
            for k in rec["kalemler"]:
                if k["besin_id"]:
                    continue  # karşılığı var; birim sorunu ana ürün eksikliği değildir
                m_soz = set(re.split(r"[^a-z0-9]+", norm(k["malzeme_ham"])))
                if ad_sozcukleri & m_soz:
                    hazir_urun_gruplari.add(grp_ad)
                    if k["malzeme_ham"] not in hazir_urun_adlari:
                        hazir_urun_adlari.append(k["malzeme_ham"])
        ana_urun_verisi_yok = bool(hazir_urun_gruplari) and len(hazir_urun_gruplari) * 2 >= kaynak_sayisi

        # Zorunlu ana malzeme eksik kontrolü (C2)
        ana_malzeme_eksik = False
        for zi in range(len(zorunlu_gruplar)):
            if f"zorunlu:{zi}" not in dahil_kova_gram:
                ana_malzeme_eksik = True

        malzemeler_cikti = []
        uyarilar = ["pişirme kayıpları hesaba katılmadı"]
        if ana_malzeme_eksik:
            uyarilar.append("ana malzeme eksik")
        if temel_ad != st_ad:
            uyarilar.append(
                "hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor"
            )
        elif grp.get("esi"):
            uyarilar.append(f"hazır ürün kullanan kaynaklar ayrı yemekte: {grp['esi']}")
        if kaynak_sayisi < 2:
            uyarilar.append("tek kaynak")
        if hazir_urun_gruplari:
            n_h = len(hazir_urun_gruplari)
            if ana_urun_verisi_yok:
                uyarilar.append(
                    f"ana ürün verisi yok: {', '.join(hazir_urun_adlari[:3])} "
                    f"({n_h}/{kaynak_sayisi} kaynak hazır ürün kullanıyor; veritabanında karşılığı yok)"
                )
            else:
                uyarilar.append(
                    f"{n_h}/{kaynak_sayisi} kaynak hazır ürün kullanıyor ({', '.join(hazir_urun_adlari[:2])}); "
                    "değer sıfırdan tarif veren kaynaklardan"
                )

        yag_toplam_g = 0.0
        kizartma_sinifi_var = False
        yufka_uyari_eklendi = False
        kadayif_uyari_eklendi = False
        adet_onay_uyari_eklendi = False

        for ka, g_ham in sorted(dahil_kova_gram.items(), key=lambda x: -x[1]):
            g_porsiyon = round(g_ham, 1)

            if kova_tur_sayac[ka]:
                secilen = sorted(
                    kova_tur_sayac[ka].items(),
                    key=lambda kv: (-kv[1], KAYNAK_ONCELIK.get(kv[0][2], 9), kv[0][1]),
                )[0][0]
                bid, bad, _, sinif = secilen
            else:
                bid = ""
                bad, sinif = kova_ham_sayac[ka].most_common(1)[0][0]
                uyarilar.append(f"eşlenmemiş malzeme: {bad}")

            if sinif in ("yag", "yag_kizartma"):
                yag_toplam_g += g_porsiyon
            if sinif == "yag_kizartma":
                kizartma_sinifi_var = True

            aralik_pair = dahil_kova_aralik[ka]
            if g_porsiyon < aralik_pair[0] - 0.05 or g_porsiyon > aralik_pair[1] + 0.05:
                aralik_disi_satirlar.append({
                    "yemek": st_ad,
                    "malzeme": bad,
                    "g_porsiyon": g_porsiyon,
                    "aralik_min": aralik_pair[0],
                    "aralik_max": aralik_pair[1],
                    "gerekce": dahil_kova_gerekce[ka],
                })

            oge: dict = {
                "besin_id": bid,
                "ad": bad,
                "g_porsiyon": g_porsiyon,
                "sinif": sinif,
                "aralik": aralik_pair,
            }
            if ka in kova_yufka_mi:
                oge["yaklasik"] = True
                if not yufka_uyari_eklendi:
                    uyarilar.append("yufka ≈ lavaş (yaklaşık)")
                    yufka_uyari_eklendi = True
            if ka in kova_kadayif_mi:
                oge["yaklasik"] = True
                if not kadayif_uyari_eklendi:
                    uyarilar.append("kadayıf ≈ yufka hamuru (yaklaşık)")
                    kadayif_uyari_eklendi = True
            if ka in kova_adet_onaysiz and not adet_onay_uyari_eklendi:
                uyarilar.append("adet/demet→g çevrimi onay bekliyor")
                adet_onay_uyari_eklendi = True
            malzemeler_cikti.append(oge)

        if any(m["besin_id"] == KIYMA_YAGLI_ID for m in malzemeler_cikti):
            uyarilar.append(KIYMA_UYARI)

        if adet_eslenmedi_adlar:
            uyarilar.append(f"adet→g çevrimi yok (eşlenmemiş): {', '.join(adet_eslenmedi_adlar[:4])}")

        # C10b: Kesin kızartma (pisirme_tipi) ve daraltılmış kizartma_secilebilir (12 yemek)
        st_norm = norm(temel_ad)
        kesin_kizartma = kesin_kizartma_mi(st_norm, kesin_kizartma_cfg)
        secilebilir_kurallar = secilebilir_harita.get(st_norm)
        pisirme_tipi = "kizartma" if kesin_kizartma else "normal"
        kizartma_secilebilir = bool(secilebilir_kurallar and not kesin_kizartma)

        if kesin_kizartma or kizartma_secilebilir:
            yag_yuzde = round((yag_toplam_g / porsiyon_cig_g) * 100.0, 1) if porsiyon_cig_g > 0 else 0.0
            kizartma_adaylari.append({
                "ad": st_ad,
                "yag_g_porsiyon": round(yag_toplam_g, 1),
                "yag_yuzde": yag_yuzde,
                "kaynak_sayisi": kaynak_sayisi,
                "kizartma_mi": "kesin" if kesin_kizartma else "secilebilir",
                "not": "yag_kizartma sınıfı var" if kizartma_sinifi_var else "",
            })
            emin_not = kizartilan_malzeme_isaretle(
                st_ad,
                malzemeler_cikti,
                secilebilir_kurallar=secilebilir_kurallar if kizartma_secilebilir else None,
            )
            if emin_not:
                kizartma_emin_degil.append(emin_not)

        # C4: Peynirli tepsi böreği < 100 g ise taslak
        tepsi_boregi_kucuk = st_norm == "peynirli tepsi boregi" and porsiyon_cig_g < 100.0

        # C9: Kızartma sebebiyle taslak bırakma kuralı kaldırıldı
        if ana_malzeme_eksik or tepsi_boregi_kucuk or ana_urun_verisi_yok or kaynak_sayisi < 2:
            durum = "taslak"
        elif kaynak_sayisi >= 3:
            durum = "hazir"
        else:
            durum = "zayif"

        kat = grp["kategori"]
        pismis_bilgi = KATEGORI_PISMIS_G.get(kat)
        pismis_g = pismis_bilgi[0] if pismis_bilgi else None
        pismis_kaynak = pismis_bilgi[1] if pismis_bilgi else ""

        # Bellek içi kcal/100g çiğ (JSON'a YAZILMAZ)
        st_kcal = 0.0
        st_g = 0.0
        for m in malzemeler_cikti:
            st_g += m["g_porsiyon"]
            if m["besin_id"] and m["besin_id"] in besin_by_id:
                k100 = besin_by_id[m["besin_id"]]["d"][0]
                if k100 is not None:
                    st_kcal += (k100 * m["g_porsiyon"]) / 100.0
        standart_kcal_porsiyon_harita[st_ad] = st_kcal
        if st_g > 0:
            standart_kcal_100g_harita[st_ad] = (st_kcal / st_g) * 100.0

        yemekler_cikti.append({
            "id": slugify(st_ad),
            "ad": st_ad,
            "kategori": kat,
            "varyant": "kurum",
            "durum": durum,
            "pisirme_tipi": pisirme_tipi,
            "kizartma_secilebilir": kizartma_secilebilir,
            "kaynak_sayisi": kaynak_sayisi,
            "kaynaklar": [
                {"belge": r["belge"], "sayfa": r["sayfa"],
                 **({"kopya_grubu": kopya_harita[r["belge"]]} if r["belge"] in kopya_harita else {})}
                for r in sorted(receteler, key=lambda x: x["belge"])
            ],
            "porsiyon": {
                "ad": "1 porsiyon",
                "cig_g": round(porsiyon_cig_g, 1),
                "pismis_g": pismis_g,
                "pismis_kaynak": pismis_kaynak,
            },
            "malzemeler": malzemeler_cikti,
            "opsiyonel": opsiyonel,
            "uyarilar": uyarilar,
        })

    # yemekler_kurum.json yaz
    CIKTI_JSON.write_text(
        json.dumps({"yemekler": yemekler_cikti}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # D1: aralik_disi.csv yaz
    with open(ARALIK_DISI_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["yemek", "malzeme", "g_porsiyon", "aralik_min", "aralik_max", "gerekce"],
        )
        w.writeheader()
        w.writerows(aralik_disi_satirlar)
    toplam_malzeme = sum(len(y["malzemeler"]) for y in yemekler_cikti)
    icinde_yuzde = (
        ((toplam_malzeme - len(aralik_disi_satirlar)) / toplam_malzeme) * 100.0
        if toplam_malzeme > 0
        else 100.0
    )
    print(
        f"D1 aralık kontrolü: {toplam_malzeme - len(aralik_disi_satirlar)}/{toplam_malzeme} "
        f"(%{icinde_yuzde:.1f}) aralık içinde | aralık dışı: {len(aralik_disi_satirlar)} -> {ARALIK_DISI_CSV}"
    )

    # Denetim: hesaba girmeyen satırlar
    with open(HESABA_GIRMEYEN_CSV, "w", encoding="utf-8-sig", newline="") as f:
        alan_h = ["yemek", "belge", "bolum", "sayfa", "malzeme", "miktar", "birim", "besin_id", "neden"]
        w = csv.DictWriter(f, fieldnames=alan_h)
        w.writeheader()
        w.writerows(sorted(hesaba_girmeyen, key=lambda x: (x["yemek"], x["belge"], x["malzeme"])))
    print(f"Hesaba girmeyen satır: {len(hesaba_girmeyen)} -> {HESABA_GIRMEYEN_CSV}")
    with open(YEMEK_OLCUM_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(yemek_olcumleri[0].keys()))
        w.writeheader()
        w.writerows(yemek_olcumleri)

    # Tutarlılık: tutarsiz_tarif.csv yaz
    with open(TUTARSIZ_TARIF_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["yemek", "standart_kcal", "kaynak_kcallari", "en_cok_sapan_malzeme"],
        )
        w.writeheader()
        w.writerows(tutarsiz_tarif_satirlar)
    print(
        f"Kcal tutarlılık: öncesi tutarsız={tutarsiz_oncesi_say} | sonrası tutarsız={len(tutarsiz_tarif_satirlar)} "
        f"| oran yöntemine geçen={len(oran_yontemine_gecenler)} -> {TUTARSIZ_TARIF_CSV}"
    )

    # C3: kizartma_aday.xlsx yaz
    kiz_df = pd.DataFrame(kizartma_adaylari).sort_values(["yag_g_porsiyon", "ad"], ascending=[False, True]) if kizartma_adaylari else pd.DataFrame(columns=["ad", "yag_g_porsiyon", "yag_yuzde", "kaynak_sayisi", "kizartma_mi", "not"])
    xlsx_yaz(kiz_df, KIZARTMA_ADAY_XLSX)

    # C4: kcal_karsilastirma.csv (beyan farkı + kcal/100g çiğ farkı)
    karsilastirma = []
    for r in ye_df.to_dict(orient="records"):
        m_beyan = re.search(r"belge kcal beyanı:\s*([0-9]+(?:[.,][0-9]+)?)", r.get("not", ""), re.I)
        if not m_beyan:
            continue
        beyan_kcal = float(m_beyan.group(1).replace(",", "."))
        anahtar = (r["belge"], r["kaynak_ad"])
        rec = belge_receteleri.get(anahtar)
        if not rec:
            continue
        belge_kcal, belge_g, eksik_say = recete_kcal_ve_gram(rec["kalemler"], besin_by_id)
        fark_belge = ((belge_kcal - beyan_kcal) / beyan_kcal * 100.0) if beyan_kcal > 0 else 0.0
        belge_100g = (belge_kcal / belge_g * 100.0) if belge_g > 0 else None

        st_ad = recete_yemek_adi.get(anahtar, r["standart_ad"].strip())
        st_100g = standart_kcal_100g_harita.get(st_ad)
        fark_100g = (
            ((belge_100g - st_100g) / st_100g * 100.0)
            if (belge_100g is not None and st_100g is not None and st_100g > 0)
            else None
        )

        karsilastirma.append({
            "belge": r["belge"],
            "kaynak_ad": r["kaynak_ad"],
            "standart_ad": st_ad,
            "beyan_kcal": round(beyan_kcal, 1),
            "hesaplanan_belge_kcal": round(belge_kcal, 1),
            "fark_belge_yuzde": round(fark_belge, 1),
            "belge_kcal_100g": round(belge_100g, 1) if belge_100g is not None else "",
            "standart_kcal_100g": round(st_100g, 1) if st_100g is not None else "",
            "fark_100g_yuzde": round(fark_100g, 1) if fark_100g is not None else "",
            "eksik_malzeme_sayisi": eksik_say,
            "c1_haric": "evet" if anahtar in c1_haric else "",
        })

    with KCAL_KARSILASTIRMA_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        alanlar = [
            "belge", "kaynak_ad", "standart_ad", "beyan_kcal",
            "hesaplanan_belge_kcal", "fark_belge_yuzde",
            "belge_kcal_100g", "standart_kcal_100g", "fark_100g_yuzde",
            "eksik_malzeme_sayisi", "c1_haric",
        ]
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        w.writerows(karsilastirma)

    durum_say = Counter(y["durum"] for y in yemekler_cikti)
    kesin_liste = [y["ad"] for y in yemekler_cikti if y["pisirme_tipi"] == "kizartma"]
    secilebilir_say = sum(1 for y in yemekler_cikti if y["kizartma_secilebilir"])
    print(f"yemekler_kurum.json: {len(yemekler_cikti)} yemek")
    print(f"Durum dağılımı: hazir={durum_say['hazir']} | zayif={durum_say['zayif']} | taslak={durum_say['taslak']}")
    print(f"Kesin kızartma ({len(kesin_liste)}): {kesin_liste}")
    print(f"Tek kaynakta kalan kızartmalar ({len(tek_kaynak_kizartmalar)}): {tek_kaynak_kizartmalar}")
    print(f"kizartma_secilebilir: {secilebilir_say} yemek")
    print(f"Emin olunamayan malzeme ({len(kizartma_emin_degil)}):")
    for e in kizartma_emin_degil:
        print(f"  - {e}")
    print(f"kizartma_aday.xlsx: {len(kiz_df)} yemek -> {KIZARTMA_ADAY_XLSX}")
    print(f"kcal_karsilastirma.csv: {len(karsilastirma)} satır -> {KCAL_KARSILASTIRMA_CSV}")

    # İstenen 12 yemeğin malzeme listesi
    hedef_12 = [
        "Kıymalı bezelye", "Etli taze fasulye", "Patlıcan kebabı", "İzmir köfte",
        "Sebze çorbası", "Revani", "Aşure", "Barbunya",
        "Terbiyeli köfte", "Sigara böreği", "Tavuk sote", "Peynirli tepsi böreği",
    ]
    by_ad = {y["ad"]: y for y in yemekler_cikti}
    print("\n=== İstenen 12 yemeğin yeni malzeme listeleri ===")
    for h in hedef_12:
        y = by_ad.get(h)
        if not y:
            print(f"  {h}: (yemekler_kurum.json içinde yok)")
            continue
        ms = ", ".join(f"{m['ad']} {m['g_porsiyon']}g" + (" [yaklaşık]" if m.get("yaklasik") else "") for m in y["malzemeler"])
        print(f"  {h} [{y['durum']}, {y['kaynak_sayisi']} kaynak, {y['porsiyon']['cig_g']}g]: {ms}")


if __name__ == "__main__":
    main()
