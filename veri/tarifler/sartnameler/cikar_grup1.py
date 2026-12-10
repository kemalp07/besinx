"""
İlk 4 metinli şartname PDF'sini çıkarır:
  1. ogu_yemek_2019.pdf     (p.7 pişmiş porsiyon, p.8-41 5 sütunlu gramaj)
  2. omu_sks_2020.pdf       (p.4 pişmiş/çiğ et-balık, p.9-18 4 sütunlu gramaj)
  3. meb_dhgm_2025.pdf      (p.15-19 çocuk/öğrenci 3 sütunlu gramaj, p.20 kurallar)
  4. omu_hastane_2021.pdf   (p.32-39 grup gramajları, p.93 diyet gramajları)
"""
from __future__ import annotations

import re
import pdfplumber

from ortak import KOK, csv_yaz, miktar_coz, not_ekle, temizle


def cikar_ogu_yemek_2019():
    belge = "ogu_yemek_2019"
    satirlar = []
    porsiyonlar = []
    kurallar_parcalari = []

    with pdfplumber.open(KOK / f"{belge}.pdf") as pdf:
        # s.7: YEMEK GRAMAJ LİSTESİ (Pişmiş Olarak)
        t7 = pdf.pages[6].extract_tables() or []
        for t in t7:
            for r in t:
                c0 = temizle(r[0]) if len(r) > 0 else ""
                c1 = temizle(r[1]) if len(r) > 1 else ""
                c2 = temizle(r[2]) if len(r) > 2 else ""
                if not c0 or "YEMEĞİN CİNSİ" in c0.upper():
                    continue
                if not c2:
                    if len(c0) > 40:
                        kurallar_parcalari.append(c0)
                    continue
                ad = f"{c0} ({c1})" if c1 else c0
                porsiyonlar.append({"yemek_adi": ad, "pismis_g": c2})

        # s.8-41: 5 sütun (SIRA NO | MAMUL ADI | MALZEMENİN CİNSİ | BİRİM | MİKTAR)
        aktif_no = ""
        aktif_yemek = ""
        for pno in range(8, len(pdf.pages) + 1):
            page = pdf.pages[pno - 1]
            tables = page.extract_tables() or []
            for t in tables:
                for r in t:
                    if len(r) < 5:
                        continue
                    c0, c1, c2, c3, c4 = [temizle(x) for x in r[:5]]
                    if "MAMUL ADI" in c1.upper() or "MALZEMENİN CİNSİ" in c2.upper():
                        continue
                    if not c2 and not c4:
                        continue
                    if c0:
                        aktif_no = c0
                    if c1:
                        aktif_yemek = c1
                    if not c2:
                        continue
                    miktar, birim, n = miktar_coz(c4, c3)
                    satirlar.append({
                        "belge": belge,
                        "sayfa": pno,
                        "bolum": "normal",
                        "yemek_no": aktif_no,
                        "yemek_adi": aktif_yemek,
                        "malzeme": c2,
                        "miktar": miktar,
                        "birim": birim,
                        "porsiyon_basina": "evet",
                        "not": n,
                    })

    csv_yaz(belge, satirlar, "\n".join(kurallar_parcalari), porsiyonlar)


def cikar_omu_sks_2020():
    belge = "omu_sks_2020"
    satirlar = []
    porsiyonlar = []
    kurallar_parcalari = []

    with pdfplumber.open(KOK / f"{belge}.pdf") as pdf:
        # s.3-4: genel et/pişirme kuralları ve porsiyonlar
        for pno in (3, 4):
            txt = pdf.pages[pno - 1].extract_text() or ""
            kurallar_parcalari.append(f"--- Sayfa {pno} ---\n{txt}")

        # s.9-18: 4 sütun (YEMEK ADI | MALZEMELER | MİKTAR | BİRİM)
        aktif_yemek = ""
        for pno in range(9, len(pdf.pages) + 1):
            page = pdf.pages[pno - 1]
            tables = page.extract_tables() or []
            for t in tables:
                for r in t:
                    if len(r) < 4:
                        continue
                    c0, c1, c2, c3 = [temizle(x) for x in r[:4]]
                    if "YEMEK ADI" in c0.upper() or "MALZEMELER" in c1.upper():
                        continue
                    # "1. hafta", "1. gün" başlık satırlarını atla
                    if c0 and not c1 and not c2:
                        continue
                    if c0:
                        aktif_yemek = c0
                    if not c1 and not c2:
                        continue
                    # "Su (200 cc)", "Ekmek (50 gr)" gibi miktarı parantez içinde verilen satırlar
                    if not c2 and c1:
                        m_par = re.search(r"\(([^)]+)\)", c1)
                        if m_par:
                            miktar, birim, n = miktar_coz(m_par.group(1))
                        else:
                            miktar, birim, n = "", "", ""
                    else:
                        miktar, birim, n = miktar_coz(c2, c3)
                    satirlar.append({
                        "belge": belge,
                        "sayfa": pno,
                        "bolum": "normal",
                        "yemek_no": "",
                        "yemek_adi": aktif_yemek,
                        "malzeme": c1,
                        "miktar": miktar,
                        "birim": birim,
                        "porsiyon_basina": "evet",
                        "not": n,
                    })

    csv_yaz(belge, satirlar, "\n\n".join(kurallar_parcalari), porsiyonlar)


def cikar_meb_dhgm_2025():
    belge = "meb_dhgm_2025"
    satirlar = []
    kurallar_parcalari = []

    with pdfplumber.open(KOK / f"{belge}.pdf") as pdf:
        # s.20: Menü Uygulama Esasları
        txt20 = pdf.pages[19].extract_text() or ""
        kurallar_parcalari.append(txt20)

        # s.15 (T1) ve s.16-19: 3 sütun (Yemek Adı | Malzeme | Miktar), öğrenci porsiyonu -> bolum=cocuk
        aktif_yemek = ""
        for pno in range(15, 20):
            page = pdf.pages[pno - 1]
            tables = page.extract_tables() or []
            for ti, t in enumerate(tables):
                if pno == 15 and ti == 0:
                    continue  # 2 haftalık örnek menü tablosu
                for r in t:
                    if len(r) < 3:
                        continue
                    c0, c1, c2 = [temizle(x) for x in r[:3]]
                    if c0 and not c1 and not c2:
                        # Kategori başlığı (ör. ZEYTİNYAĞLI SEBZELER)
                        continue
                    if not c1 and not c2:
                        continue
                    if c0:
                        # "(200Cal)" gibi kalori notunu yemek adından temizlemeden not düş veya koru
                        aktif_yemek = c0
                    miktar, birim, n = miktar_coz(c2)
                    satirlar.append({
                        "belge": belge,
                        "sayfa": pno,
                        "bolum": "cocuk",
                        "yemek_no": "",
                        "yemek_adi": aktif_yemek,
                        "malzeme": c1,
                        "miktar": miktar,
                        "birim": birim,
                        "porsiyon_basina": "evet",
                        "not": n,
                    })

    csv_yaz(belge, satirlar, "\n\n".join(kurallar_parcalari))


def cikar_omu_hastane_2021():
    belge = "omu_hastane_2021"
    satirlar = []
    kurallar_parcalari = []

    with pdfplumber.open(KOK / f"{belge}.pdf") as pdf:
        # s.30: Kısaltmalar
        txt30 = pdf.pages[29].extract_text() or ""
        if txt30.strip():
            kurallar_parcalari.append(f"--- Sayfa 30 (Kısaltmalar) ---\n{txt30}")

        # s.32-39: TABLO I (YEMEK GRUBU ADI | YİYECEK ADI | BİR PORSİYONDAKİ MİKTAR (Gr) | AÇIKLAMA)
        aktif_grup = ""
        for pno in range(32, 40):
            page = pdf.pages[pno - 1]
            tables = page.extract_tables() or []
            for t in tables:
                for r in t:
                    if len(r) < 3:
                        continue
                    c0 = temizle(r[0]) if len(r) > 0 else ""
                    c1 = temizle(r[1]) if len(r) > 1 else ""
                    c2 = temizle(r[2]) if len(r) > 2 else ""
                    c3 = temizle(r[3]) if len(r) > 3 else ""
                    if "YEMEK GRUBU" in c0.upper() or "YİYECEK ADI" in c1.upper() or "BİR PORSİYONDAKİ" in c2.upper():
                        continue
                    if c3:
                        kurallar_parcalari.append(f"[s.{pno} {c0 or aktif_grup}] {c3}")
                    if c0:
                        aktif_grup = c0
                    if not c1 and not c2:
                        continue
                    if not c2 and c1:
                        # Bölüm başlığı (ör. "C.III. KAP YEMEKLER")
                        aktif_grup = c1
                        continue
                    # Birim sütun başlığında "(Gr)" olarak verilmiş; hücrede birim yoksa "g" kabul edilir
                    birim_varsayilan = "" if re.search(r"[a-zA-ZçğıöşüÇĞİÖŞÜ]", c2) else "g"
                    miktar, birim, n = miktar_coz(c2, birim_varsayilan)
                    satirlar.append({
                        "belge": belge,
                        "sayfa": pno,
                        "bolum": "normal",
                        "yemek_no": "",
                        "yemek_adi": aktif_grup,
                        "malzeme": c1,
                        "miktar": miktar,
                        "birim": birim,
                        "porsiyon_basina": "evet",
                        "not": n,
                    })

        # s.93: EK:6 Diyet Yemek İçeriği Menülerindeki Besin Miktarlarının Gramaj Karşılığı Listesi
        txt93 = pdf.pages[92].extract_text() or ""
        for line in txt93.splitlines():
            if line.strip().upper().startswith("NOT:"):
                kurallar_parcalari.append(f"[s.93 EK:6] {line.strip()}")
        for t in pdf.pages[92].extract_tables() or []:
            for r in t:
                if len(r) < 2:
                    continue
                ad, mik = temizle(r[0]), temizle(r[1])
                if not ad or not mik:
                    continue
                miktar, birim, n = miktar_coz(mik)
                satirlar.append({
                    "belge": belge,
                    "sayfa": 93,
                    "bolum": "diyet",
                    "yemek_no": "",
                    "yemek_adi": ad,
                    "malzeme": ad,
                    "miktar": miktar,
                    "birim": birim,
                    "porsiyon_basina": "evet",
                    "not": not_ekle(n, "ek6_diyet_karsiligi"),
                })

    csv_yaz(belge, satirlar, "\n".join(kurallar_parcalari))


if __name__ == "__main__":
    cikar_ogu_yemek_2019()
    cikar_omu_sks_2020()
    cikar_meb_dhgm_2025()
    cikar_omu_hastane_2021()
