"""
Metinli yemek ihalesi teknik şartnamelerinden gramaj tablosu çıkarma yardımcıları.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

KOK = Path(__file__).resolve().parent
CIKTI_DIR = KOK / "cikti"

ALANLAR = [
    "belge", "sayfa", "bolum", "yemek_no", "yemek_adi",
    "malzeme", "miktar", "birim", "porsiyon_basina", "not",
]

# Ambalaj / sarf / gıda olmayan satır kalıpları (silinmez, not="gida_degil" eklenir)
GIDA_DEGIL_KALIPLAR = [
    r"\bkase\b",
    r"\bkasesi\b",
    r"\bsup\s*kase\b",
    r"\bköpük\s*kap\b",
    r"\bplastik\s*(kap|kase|çatal|kaşık|bıçak|bardak)\b",
    r"\balüminyum\s*(kap|kase|folyo)\b",
    r"\bpoşet\b",
    r"\bposet\b",
    r"\bpeçete\b",
    r"\bpecete\b",
    r"\bıslak\s*mendil\b",
    r"\bmendil\b",
    r"\bçatal\b",
    r"\bkaşık\b",
    r"\bbıçak\b",
    r"\bkürdan\b",
    r"\bstreç\b",
    r"\bfolyo\b",
    r"\bpipet\b",
    r"\bambalaj\b",
    r"\bkapak\b",
    r"\bservis\s*kabı\b",
    r"\bkarton\s*(bardak|kap|kutu)\b",
]
_GIDA_DEGIL_RE = re.compile("|".join(GIDA_DEGIL_KALIPLAR), re.IGNORECASE)

KESIR_HARITA = {
    "½": "1/2",
    "¼": "1/4",
    "¾": "3/4",
    "⅓": "1/3",
    "⅔": "2/3",
    "⅛": "1/8",
}


def temizle(s: str | None) -> str:
    if not s:
        return ""
    t = re.sub(r"-\s*\n\s*", "-", s)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def gida_degil_mi(malzeme: str) -> bool:
    if not malzeme:
        return False
    low = malzeme.lower()
    # "kaşık" -> "yemek kaşığı" ölçü ifadesi hariç; burada malzeme adı kontrol edilir
    return bool(_GIDA_DEGIL_RE.search(low))


def not_ekle(mevcut: str, yeni: str) -> str:
    if not yeni:
        return mevcut
    if not mevcut:
        return yeni
    parcalar = [p.strip() for p in mevcut.split(";") if p.strip()]
    if yeni not in parcalar:
        parcalar.append(yeni)
    return ";".join(parcalar)


def birim_norm(birim_ham: str) -> tuple[str, str]:
    b = birim_ham.strip().lower().rstrip(".")
    if not b:
        return "diger", "birim_belirtilmemis"
    if b in ("g", "gr", "gram"):
        return "g", ""
    if b in ("gn",):
        return "g", "pdf_birim:GN"
    if b in ("ml", "cc"):
        return "ml", ""
    if b in ("adet", "ad", "adt"):
        return "adet", ""
    if b in ("kg", "kilogram"):
        return "diger", f"birim:{b}"
    if b in ("lt", "l", "litre"):
        return "diger", f"birim:{b}"
    return "diger", f"birim:{b}"


def miktar_coz(ham: str, ayri_birim: str = "") -> tuple[str, str, str]:
    """
    Ham miktar (ve opsiyonel ayrı birim) hücresini (miktar, birim, not) olarak ayrıştırır.
    Değer uydurulmaz; okunamayan hücre boş bırakılır.
    """
    t = temizle(ham)
    for k, v in KESIR_HARITA.items():
        t = t.replace(k, v)

    # "¼=15GR" veya "1/6=10 GR" gibi eşitlik içeren hücreler: sağdaki gramajı al, kesiri not düş
    m_esit = re.match(r"^([0-9]+/[0-9]+)\s*=\s*(.+)$", t)
    if m_esit:
        kesir_ham, sag = m_esit.group(1), m_esit.group(2)
        m_s, b_s, n_s = miktar_coz(sag, ayri_birim)
        return m_s, b_s, not_ekle(n_s, f"ham:{kesir_ham}")

    # "1/2 AD-180 GR." gibi iki birimli hücreler: gramajı al, ham halini not düş
    m_cift = re.match(r"^([0-9]+/[0-9]+\s*ad(?:et)?)\s*[-–]\s*(.+)$", t, re.I)
    if m_cift:
        m_s, b_s, n_s = miktar_coz(m_cift.group(2), ayri_birim)
        return m_s, b_s, not_ekle(n_s, f"ham:{m_cift.group(1)}")

    if not t:
        return "", "", ""

    # Kesir (ör. "1/4 ADET", "1/ 4 ADET", "1/10 DM")
    m_kesir = re.match(r"^([0-9]+)\s*/\s*([0-9]+)\s*(.*)$", t)
    if m_kesir:
        pay, payda = int(m_kesir.group(1)), int(m_kesir.group(2))
        birim_str = m_kesir.group(3).strip() or ayri_birim.strip()
        if payda > 0:
            deger = f"{pay / payda:.4g}"
            birim, n = birim_norm(birim_str)
            return deger, birim, not_ekle(n, f"kesir:{pay}/{payda}")

    # Aralık (ör. "100-120 GR", "140-170 GR")
    m_aralik = re.match(r"^([0-9]+(?:[.,][0-9]+)?)\s*[-–]\s*([0-9]+(?:[.,][0-9]+)?)\s*(.*)$", t)
    if m_aralik:
        a = m_aralik.group(1).replace(",", ".")
        b_val = m_aralik.group(2).replace(",", ".")
        birim_str = m_aralik.group(3).strip() or ayri_birim.strip()
        birim, n = birim_norm(birim_str)
        return f"{a}-{b_val}", birim, not_ekle(n, "aralik")

    # Rakam içi boşluk (ör. "0 4 gr", "2 5 gr", "0 ,5 gr")
    t_sayi = re.sub(r"(?<=[0-9.,])\s+(?=[0-9.,])", "", t)
    m = re.match(r"^([0-9]+(?:[.,][0-9]+)?)\s*(.*)$", t_sayi)
    if not m:
        return "", "diger", f"ham_miktar:{t}"

    sayi_raw = m.group(1).replace(",", ".")
    # Baştaki gereksiz sıfırları temizle (ör. "05" -> "5", ama "0.5" kalsın)
    if re.match(r"^0[0-9]+$", sayi_raw):
        sayi_raw = str(int(sayi_raw))

    birim_str = m.group(2).strip() or ayri_birim.strip()
    birim, n = birim_norm(birim_str)
    return sayi_raw, birim, n


def csv_yaz(belge: str, satirlar: list[dict], kurallar_metni: str = "", porsiyon_satirlari: list[dict] | None = None):
    CIKTI_DIR.mkdir(parents=True, exist_ok=True)

    for s in satirlar:
        if gida_degil_mi(s["malzeme"]):
            s["not"] = not_ekle(s.get("not", ""), "gida_degil")

    csv_yolu = CIKTI_DIR / f"{belge}.csv"
    with csv_yolu.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=ALANLAR)
        w.writeheader()
        w.writerows(satirlar)

    if kurallar_metni.strip():
        (CIKTI_DIR / f"{belge}_kurallar.txt").write_text(kurallar_metni.strip() + "\n", encoding="utf-8")

    if porsiyon_satirlari:
        p_yolu = CIKTI_DIR / f"{belge}_porsiyon.csv"
        with p_yolu.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["yemek_adi", "pismis_g"])
            w.writeheader()
            w.writerows(porsiyon_satirlari)

    yemekler = {(s["bolum"], s["yemek_adi"]) for s in satirlar if s["yemek_adi"]}
    gida_degil_say = sum(1 for s in satirlar if "gida_degil" in (s.get("not") or ""))
    bos_miktar = sum(1 for s in satirlar if not s["miktar"])
    bolumler = {}
    for b, _ in yemekler:
        bolumler[b] = bolumler.get(b, 0) + 1
    print(
        f"[{belge}] satir={len(satirlar)} | yemek={len(yemekler)} {bolumler} | "
        f"bos_miktar={bos_miktar} | gida_degil={gida_degil_say} | "
        f"porsiyon={len(porsiyon_satirlari or [])}"
    )
