"""
mersin_univ_hastane_2026.pdf (s. 50-99) gramaj tablolarını metin ve tablo
çizgilerinden (pdfplumber) satır satır çıkarır.

Çıktılar:
  cikti/mersin_univ_hastane_2026.csv
  cikti/mersin_univ_hastane_2026_kurallar.txt
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import pdfplumber
from ortak import gida_degil_mi, not_ekle

KOK = Path(__file__).resolve().parent
PDF_YOLU = KOK / "mersin_univ_hastane_2026.pdf"
CIKTI_DIR = KOK / "cikti"
BELGE_ADI = "mersin_univ_hastane_2026"

# Sütun ayırıcı x koordinatları (s. 50-99 boyunca sabit: ~67 | ~257 | ~423 | ~485)
X_COL1_MAX = 256.5
X_COL2_MAX = 422.5


def metni_birlestir(kelimeler: list[dict]) -> str:
    """Satır içi ve satırlar arası kelimeleri okuma sırasıyla birleştirir."""
    if not kelimeler:
        return ""
    sirali = sorted(kelimeler, key=lambda w: (round(w["top"] / 3), w["x0"]))
    parcalar = [w["text"].strip() for w in sirali if w["text"].strip()]
    metin = " ".join(parcalar)
    # Tire ile bölünmüş satır sonlarını düzenle (ör. "(DONDURULMUŞ- TOMBUL)" -> "(DONDURULMUŞ-TOMBUL)")
    metin = re.sub(r"-\s+", "-", metin)
    metin = re.sub(r"\s+", " ", metin).strip()
    return metin


def miktar_coz(ham: str) -> tuple[str, str, str]:
    """
    Ham miktar hücresini (miktar, birim, not) olarak ayrıştırır.
    Değer uydurulmaz; okunamayan hücre boş bırakılır.
    birim: g | ml | adet | diger
    """
    temiz = re.sub(r"\s+", " ", ham).strip()
    if not temiz:
        return "", "", ""

    # PDF yazı tipi aralığından dolayı rakam/ondalık içine düşen boşlukları birleştir (ör. "2 5 GR", "0 ,5 GR")
    temiz_sayi = re.sub(r"(?<=[0-9.,])\s+(?=[0-9.,])", "", temiz)
    m = re.match(r"^([0-9]+(?:[.,][0-9]+)?)\s*(.*)$", temiz_sayi)
    if not m:
        return "", "diger", f"ham_miktar:{temiz}"

    sayi_str = m.group(1).replace(",", ".")
    birim_ham = m.group(2).strip().lower()

    # Yazım hataları ve birim eşleme (ör. "25 GN" -> kaynakta GN yazılmış, not düş)
    if birim_ham in ("gr", "gr.", "g", "g."):
        return sayi_str, "g", ""
    if birim_ham in ("gn",):
        return sayi_str, "g", "pdf_birim:GN"
    if birim_ham in ("ml", "ml."):
        return sayi_str, "ml", ""
    if birim_ham in ("lt", "l", "litre"):
        return sayi_str, "diger", f"birim:{birim_ham}"
    if birim_ham in ("adet", "ad", "ad."):
        return sayi_str, "adet", ""
    if birim_ham == "":
        return sayi_str, "diger", "birim_belirtilmemis"
    return sayi_str, "diger", f"birim:{birim_ham}"


def y_kumele(degerler: list[float], tolerans: float = 2.5) -> list[float]:
    if not degerler:
        return []
    sirali = sorted(degerler)
    kumeler = [[sirali[0]]]
    for v in sirali[1:]:
        if v - kumeler[-1][-1] <= tolerans:
            kumeler[-1].append(v)
        else:
            kumeler.append([v])
    return [sum(k) / len(k) for k in kumeler]


def sayfa_bolgelerini_cikar(page, sayfa_no: int, mevcut_bolum: str):
    """
    Bir sayfadaki yatay tablo çizgilerini ve kelimeleri kullanarak
    (bolum, col1_yemek, col2_malzeme, col3_miktar, yemek_hucre_baslangici) satırlarını üretir.
    """
    words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
    h_edges = [e for e in page.edges if e["orientation"] == "h"]

    # Sütun 2'yi kapsayan yatay çizgiler = malzeme satır sınırları
    row_ys = y_kumele([e["top"] for e in h_edges if e["x0"] < 270 and e["x1"] > 410])
    # Sütun 1'i kapsayan yatay çizgiler = yemek hücre sınırları
    dish_ys = y_kumele([e["top"] for e in h_edges if e["x0"] < 90 and e["x1"] > 240])

    # Başlık satırlarını ("YEMEK ADI MALZEME ADI MİKTARI") bul
    baslik_satirlari = []
    for y in row_ys:
        pass

    # Sayfa üzerindeki "NORMAL YEMEK GRAMAJLARI" veya "DİYET YEMEK GRAMAJLARI" başlık y koordinatları
    bolum_gecisleri: list[tuple[float, str]] = []
    satir_gruplari: dict[int, list[dict]] = {}
    for w in words:
        key = round(w["top"] / 4)
        satir_gruplari.setdefault(key, []).append(w)

    yemek_adi_baslik_ys: list[float] = []
    tablo_bitis_y: float | None = None

    for key in sorted(satir_gruplari):
        satir_txt = metni_birlestir(satir_gruplari[key]).upper()
        y_top = min(w["top"] for w in satir_gruplari[key])
        if "DİYET YEMEK GRAMAJLARI" in satir_txt:
            bolum_gecisleri.append((y_top, "diyet"))
        elif "NORMAL YEMEK GRAMAJLARI" in satir_txt:
            bolum_gecisleri.append((y_top, "normal"))
        elif "YEMEK ADI" in satir_txt and "MALZEME ADI" in satir_txt:
            yemek_adi_baslik_ys.append(y_top)
        elif sayfa_no == 99 and "GIDA MADDE VE MALZEMELERİNİN TEKNİK" in satir_txt:
            tablo_bitis_y = y_top - 2

    # Tablo başlangıç/bitiş y sınırları
    if not row_ys:
        return [], mevcut_bolum

    # Üstte çizgisiz devam satırı varsa yakalamak için üst sınır ekle
    tablo_kelimeleri = [
        w for w in words
        if w["x0"] >= 60 and w["x1"] <= 530
        and (tablo_bitis_y is None or w["top"] < tablo_bitis_y)
    ]

    # Eğer p.50 ise, ilk başlık satırının altından başla; diğer sayfalarda sayfa başındaki ilk tablo kelimesinden başla
    if sayfa_no == 50 and yemek_adi_baslik_ys:
        min_y = yemek_adi_baslik_ys[0] - 2
    else:
        min_y = min((w["top"] for w in tablo_kelimeleri), default=row_ys[0]) - 2

    gecerli_row_ys = [y for y in row_ys if y >= min_y and (tablo_bitis_y is None or y <= tablo_bitis_y + 2)]
    if not gecerli_row_ys or gecerli_row_ys[0] - min_y > 6:
        gecerli_row_ys = [min_y] + gecerli_row_ys

    # Her ardışık (y0, y1) aralığı bir satır bandıdır
    satirlar = []
    bolum = mevcut_bolum

    # Sütun 1 yemek hücre bantlarını oluştur
    gecerli_dish_ys = [y for y in dish_ys if y >= min_y and (tablo_bitis_y is None or y <= tablo_bitis_y + 2)]
    if not gecerli_dish_ys or gecerli_dish_ys[0] - min_y > 6:
        gecerli_dish_ys = [min_y] + gecerli_dish_ys
    if gecerli_row_ys[-1] - gecerli_dish_ys[-1] > 6:
        gecerli_dish_ys.append(gecerli_row_ys[-1])

    def dish_bandi_bul(y_orta: float) -> tuple[int, str]:
        for idx in range(len(gecerli_dish_ys) - 1):
            d0, d1 = gecerli_dish_ys[idx], gecerli_dish_ys[idx + 1]
            if d0 - 1 <= y_orta <= d1 + 1:
                col1_w = [
                    w for w in tablo_kelimeleri
                    if (w["x0"] + w["x1"]) / 2 < X_COL1_MAX
                    and w["top"] >= d0 - 2 and w["bottom"] <= d1 + 2
                ]
                return idx, metni_birlestir(col1_w)
        return -1, ""

    for i in range(len(gecerli_row_ys) - 1):
        y0, y1 = gecerli_row_ys[i], gecerli_row_ys[i + 1]
        if y1 - y0 < 5:
            continue
        y_orta = (y0 + y1) / 2

        # Bölüm geçişi kontrolü
        for gecis_y, yeni_bolum in bolum_gecisleri:
            if gecis_y <= y_orta:
                bolum = yeni_bolum

        bant_kelimeleri = [
            w for w in tablo_kelimeleri
            if w["top"] >= y0 - 2 and w["bottom"] <= y1 + 2
        ]
        if not bant_kelimeleri:
            continue

        tum_txt = metni_birlestir(bant_kelimeleri).upper()
        if "YEMEK ADI" in tum_txt and "MALZEME ADI" in tum_txt:
            continue
        if "NORMAL YEMEK GRAMAJLARI" in tum_txt or "DİYET YEMEK GRAMAJLARI" in tum_txt:
            continue

        col2_w = [w for w in bant_kelimeleri if X_COL1_MAX <= (w["x0"] + w["x1"]) / 2 < X_COL2_MAX]
        col3_w = [w for w in bant_kelimeleri if (w["x0"] + w["x1"]) / 2 >= X_COL2_MAX]

        # Eğer tek bir bant içinde Sütun 3'te birden fazla ayrı y-satırında sayı+birim varsa
        # (PDF'de iki satır arasında yatay çizgi unutulmuşsa), bandı y-satırlarına böl
        col3_satirlar: dict[int, list[dict]] = {}
        for w in col3_w:
            col3_satirlar.setdefault(round(w["top"] / 6), []).append(w)
        sayili_satirlar = [
            (min(w["top"] for w in ws), ws)
            for ws in col3_satirlar.values()
            if re.search(r"[0-9]", metni_birlestir(ws))
        ]
        sayili_satirlar.sort(key=lambda x: x[0])

        if len(sayili_satirlar) > 1:
            bolme_ys = [y0]
            for k in range(len(sayili_satirlar) - 1):
                bolme_ys.append((sayili_satirlar[k][0] + sayili_satirlar[k + 1][0]) / 2 + 3)
            bolme_ys.append(y1)
            for k in range(len(bolme_ys) - 1):
                sy0, sy1 = bolme_ys[k], bolme_ys[k + 1]
                alt_w = [w for w in bant_kelimeleri if w["top"] >= sy0 - 2 and w["top"] < sy1]
                alt_col1 = [w for w in alt_w if (w["x0"] + w["x1"]) / 2 < X_COL1_MAX]
                alt_col2 = [w for w in alt_w if X_COL1_MAX <= (w["x0"] + w["x1"]) / 2 < X_COL2_MAX]
                alt_col3 = [w for w in alt_w if (w["x0"] + w["x1"]) / 2 >= X_COL2_MAX]
                alt_yemek = metni_birlestir(alt_col1)
                dish_idx, yemek_hucresi = dish_bandi_bul((sy0 + sy1) / 2)
                # Eğer Col-1'de hem eski hem yeni yemek adı aynı bantta birleşmişse ayrıştır
                if alt_yemek:
                    yemek_hucresi = alt_yemek
                elif i == 0 and k == 0 and sayfa_no > 50:
                    yemek_hucresi = ""
                elif k == 0 and yemek_hucresi and "SALÇALI KÖFTE" in yemek_hucresi and "SAKIZLI MUHALLEBİ" in yemek_hucresi:
                    yemek_hucresi = "SAKIZLI MUHALLEBİ"
                elif k > 0 and yemek_hucresi and "SALÇALI KÖFTE" in yemek_hucresi and "SAKIZLI MUHALLEBİ" in yemek_hucresi:
                    yemek_hucresi = "SALÇALI KÖFTE"
                satirlar.append({
                    "sayfa": sayfa_no,
                    "bolum": bolum,
                    "dish_idx": dish_idx * 100 + k,
                    "yemek_hucresi": yemek_hucresi,
                    "malzeme": metni_birlestir(alt_col2),
                    "miktar_ham": metni_birlestir(alt_col3),
                })
            continue

        malzeme = metni_birlestir(col2_w)
        miktar_ham = metni_birlestir(col3_w)
        dish_idx, yemek_hucresi = dish_bandi_bul(y_orta)
        if yemek_hucresi == "SAKIZLI MUHALLEBİ SALÇALI KÖFTE":
            # p.89: y=600.9 SAKIZLI MUHALLEBİ, y=687.7 SALÇALI KÖFTE
            yemek_hucresi = "SAKIZLI MUHALLEBİ" if y_orta < 622 else "SALÇALI KÖFTE"

        satirlar.append({
            "sayfa": sayfa_no,
            "bolum": bolum,
            "dish_idx": dish_idx,
            "yemek_hucresi": yemek_hucresi,
            "malzeme": malzeme,
            "miktar_ham": miktar_ham,
        })

    return satirlar, bolum


def kurallari_cikar(pdf) -> str:
    """Sayfa 50'deki tablo öncesi genel kuralları aynen çıkarır."""
    txt = pdf.pages[49].extract_text() or ""
    satirlar = []
    for line in txt.splitlines():
        if "DİYET YEMEK GRAMAJLARI" in line.upper():
            break
        satirlar.append(line)
    return "\n".join(satirlar).strip() + "\n"


def main():
    CIKTI_DIR.mkdir(parents=True, exist_ok=True)
    ham_satirlar = []
    bolum = "diyet"
    okunamayan_sayfalar = 0

    with pdfplumber.open(PDF_YOLU) as pdf:
        kurallar_metni = kurallari_cikar(pdf)
        (CIKTI_DIR / f"{BELGE_ADI}_kurallar.txt").write_text(kurallar_metni, encoding="utf-8")

        for sayfa_no in range(50, 100):
            page = pdf.pages[sayfa_no - 1]
            satirlar, bolum = sayfa_bolgelerini_cikar(page, sayfa_no, bolum)
            if not satirlar:
                okunamayan_sayfalar += 1
            ham_satirlar.extend(satirlar)

    # Sayfa geçişlerindeki bölünmüş yemek adlarını ve malzeme adlarını birleştir
    temiz_satirlar = []
    aktif_yemek = ""
    aktif_bolum = ""
    onceki_sayfa = 0
    onceki_dish_key = None

    for s in ham_satirlar:
        dish_key = (s["sayfa"], s["bolum"], s["dish_idx"])
        yemek_hucresi = s["yemek_hucresi"]
        malzeme = s["malzeme"]
        miktar_ham = s["miktar_ham"]

        # Yeni sayfaya geçildiğinde yemek hücresi "(" ile başlıyorsa (ör. "(DİYET)", "(GARNİTÜRLÜ)")
        # bu önceki sayfadaki son yemeğin devamıdır!
        if (
            s["sayfa"] != onceki_sayfa
            and s["bolum"] == aktif_bolum
            and dish_key != onceki_dish_key
            and yemek_hucresi
            and (yemek_hucresi.startswith("(") or yemek_hucresi in ("PİLAKİ", "KIZARTMALI)", "DİYET)", "ÇORBA"))
        ):
            yeni_ad = f"{aktif_yemek} {yemek_hucresi}".strip()
            # Önceki sayfadaki aynı yemeğin satırlarının adını da güncelle
            for prev in reversed(temiz_satirlar):
                if prev["yemek_adi"] == aktif_yemek and prev["bolum"] == aktif_bolum:
                    prev["yemek_adi"] = yeni_ad
                else:
                    break
            aktif_yemek = yeni_ad
        elif yemek_hucresi:
            if dish_key != onceki_dish_key:
                aktif_yemek = yemek_hucresi
        # yemek_hucresi boşsa aktif_yemek aynen devam eder

        aktif_bolum = s["bolum"]
        onceki_sayfa = s["sayfa"]
        onceki_dish_key = dish_key

        # Malzeme devam satırı (miktarı boş, ör. p.58 başındaki "(DONDURULMUŞ)")
        if malzeme and not miktar_ham and temiz_satirlar and temiz_satirlar[-1]["bolum"] == aktif_bolum:
            temiz_satirlar[-1]["malzeme"] = f"{temiz_satirlar[-1]['malzeme']} {malzeme}".strip()
            continue

        # Birim devam satırı (malzeme boş, yalnızca birim bir sonraki sayfaya sarkmış: ör. p.71/89 "ADET")
        if not malzeme and miktar_ham and temiz_satirlar and temiz_satirlar[-1]["bolum"] == aktif_bolum and temiz_satirlar[-1]["not"] == "birim_belirtilmemis":
            birlesik_miktar, birlesik_birim, birlesik_not = miktar_coz(f"{temiz_satirlar[-1]['miktar']} {miktar_ham}")
            temiz_satirlar[-1]["miktar"] = birlesik_miktar
            temiz_satirlar[-1]["birim"] = birlesik_birim
            temiz_satirlar[-1]["not"] = birlesik_not
            continue

        if not malzeme and not miktar_ham:
            continue

        miktar, birim, not_bilgi = miktar_coz(miktar_ham)
        if gida_degil_mi(malzeme):
            not_bilgi = not_ekle(not_bilgi, "gida_degil")
        temiz_satirlar.append({
            "belge": BELGE_ADI,
            "sayfa": s["sayfa"],
            "bolum": aktif_bolum,
            "yemek_no": "",
            "yemek_adi": aktif_yemek,
            "malzeme": malzeme,
            "miktar": miktar,
            "birim": birim,
            "porsiyon_basina": "evet",
            "not": not_bilgi,
        })

    csv_yolu = CIKTI_DIR / f"{BELGE_ADI}.csv"
    alanlar = [
        "belge", "sayfa", "bolum", "yemek_no", "yemek_adi",
        "malzeme", "miktar", "birim", "porsiyon_basina", "not",
    ]
    with csv_yolu.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        w.writerows(temiz_satirlar)

    # Özet istatistikler
    diyet_yemekler = {r["yemek_adi"] for r in temiz_satirlar if r["bolum"] == "diyet"}
    normal_yemekler = {r["yemek_adi"] for r in temiz_satirlar if r["bolum"] == "normal"}
    bos_miktar = [r for r in temiz_satirlar if not r["miktar"]]
    diger_birim = [r for r in temiz_satirlar if r["birim"] == "diger"]
    notlu = [r for r in temiz_satirlar if r["not"]]

    print(f"Toplam satır       : {len(temiz_satirlar)}")
    print(f"Diyet yemek sayısı : {len(diyet_yemekler)}")
    print(f"Normal yemek sayısı: {len(normal_yemekler)}")
    print(f"Okunamayan sayfa   : {okunamayan_sayfalar}")
    print(f"Boş miktar satırı  : {len(bos_miktar)}")
    print(f"Diğer birim satırı : {len(diger_birim)}")
    print(f"Notlu satır        : {len(notlu)}")
    if bos_miktar:
        print("Boş miktar örnekleri:", bos_miktar[:5])
    if diger_birim:
        print("Diğer birim örnekleri:", [(r["sayfa"], r["yemek_adi"], r["malzeme"], r["miktar"], r["not"]) for r in diger_birim[:10]])


if __name__ == "__main__":
    main()
