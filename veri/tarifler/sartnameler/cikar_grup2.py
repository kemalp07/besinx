"""
Kalan 3 metinli şartname PDF'sini çıkarır:
  5. alanya_univ_2024.pdf       (s.10-35 çizgisiz 3 sütunlu gramaj + pişmiş porsiyon + kurallar)
  6. reyhanli_meb_2019.pdf      (s.3-5 OCR-metinli öğrenci porsiyonu -> bolum=cocuk)
  7. uludag_glutensiz_2024.pdf  (s.8-43 9 sütunlu yan yana tablolar, dikey yemek adları)
"""
from __future__ import annotations

import re
import pdfplumber

from ortak import KOK, csv_yaz, miktar_coz, not_ekle, temizle


def _satirlara_grupla(words: list[dict], tol: float = 4.5) -> list[tuple[float, list[dict]]]:
    if not words:
        return []
    sirali = sorted(words, key=lambda w: (w["top"], w["x0"]))
    gruplar: list[list[dict]] = [[sirali[0]]]
    for w in sirali[1:]:
        if abs(w["top"] - gruplar[-1][0]["top"]) <= tol:
            gruplar[-1].append(w)
        else:
            gruplar.append([w])
    return [(min(w["top"] for w in g), sorted(g, key=lambda w: w["x0"])) for g in gruplar]


def _metin(ws: list[dict]) -> str:
    return temizle(" ".join(w["text"] for w in sorted(ws, key=lambda w: w["x0"])))


def cikar_alanya_univ_2024():
    belge = "alanya_univ_2024"
    satirlar = []
    porsiyonlar = []
    kurallar = []

    X_C1 = 275.0

    with pdfplumber.open(KOK / f"{belge}.pdf") as pdf:
        aktif_yemek = ""
        for pno in range(10, 36):
            page = pdf.pages[pno - 1]
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
            for top, ws in _satirlara_grupla(words, tol=4.5):
                tam = _metin(ws)
                if not tam or tam == str(pno):
                    continue
                ust = tam.upper()
                if pno == 35 and "MADDE 5" in ust:
                    break
                if ust.startswith("MADDE 4") or ust in ("MALZEME İÇERİĞİ ÇİĞ", "MİKTARLAR", "MALZEME İÇERİĞİ ÇİĞ MİKTARLAR"):
                    continue

                # Kategori başlığı + pişmiş porsiyon (tek satır veya parantezli)
                if "GRUP" in ust or "PORSİYON" in ust:
                    if "PORSİYON" in ust:
                        porsiyonlar.append({"yemek_adi": tam, "pismis_g": tam})
                    continue

                if "AYNISIDIR" in ust or "OLACAKTIR" in ust or "KULLANILACAKTIR" in ust:
                    kurallar.append(f"[s.{pno}] {tam}")
                    continue

                c1_w = [w for w in ws if w["x0"] < X_C1]
                sag_w = [w for w in ws if w["x0"] >= X_C1]

                c1 = _metin(c1_w)
                sag = _metin(sag_w)
                for k, v in (("½", "1/2"), ("¼", "1/4"), ("¾", "3/4")):
                    sag = sag.replace(k, v)

                # s.35 MEYVELER bloğu: c1="MEYVELER ELMA" veya "ARMUT", sag="200 GR."
                if pno == 35 and c1 and sag and re.match(r"^[0-9]+(?:\s*GR\.?)$", sag, re.I):
                    meyve_ad = re.sub(r"^MEYVELER\s+", "", c1, flags=re.I).strip()
                    miktar, birim, n = miktar_coz(sag)
                    satirlar.append({
                        "belge": belge,
                        "sayfa": pno,
                        "bolum": "normal",
                        "yemek_no": "",
                        "yemek_adi": meyve_ad,
                        "malzeme": meyve_ad,
                        "miktar": miktar,
                        "birim": birim,
                        "porsiyon_basina": "evet",
                        "not": n,
                    })
                    continue

                # Tek başına "GR" veya "ADET" (col1'de veya sağda) bir önceki satırın birimi
                if ((not c1 and sag) or (c1 and not sag)) and (c1 or sag).upper().rstrip(".") in ("GR", "G", "ML", "ADET", "AD") and satirlar:
                    birim_parca = (c1 or sag)
                    if satirlar[-1]["not"] == "birim_belirtilmemis":
                        m_s, b_s, n_s = miktar_coz(f"{satirlar[-1]['miktar']} {birim_parca}")
                        satirlar[-1]["miktar"] = m_s
                        satirlar[-1]["birim"] = b_s
                        satirlar[-1]["not"] = n_s
                    continue

                if c1.upper().rstrip(".") == "GR" and sag:
                    c1 = ""

                # Yalnızca col1 varsa yemek adı devam satırı veya kategori başlığı
                if c1 and not sag:
                    if c1.startswith("(") and satirlar and satirlar[-1]["yemek_adi"] == aktif_yemek:
                        yeni_ad = f"{aktif_yemek} {c1}".strip()
                        for prev in reversed(satirlar):
                            if prev["yemek_adi"] == aktif_yemek:
                                prev["yemek_adi"] = yeni_ad
                            else:
                                break
                        aktif_yemek = yeni_ad
                    elif "GRUP" not in c1.upper() and "MİKTAR" not in c1.upper():
                        aktif_yemek = c1
                    continue

                if c1:
                    aktif_yemek = c1
                if not sag:
                    continue

                # Sağ kısmı (malzeme + miktar) sondaki miktar kalıbına göre ayır
                # Alternatif satır (ör. "SALÇA 15 GR VEYA DOMATES 50 GR") -> ilkini al, alternatif not düş
                ek_not = ""
                if " VEYA " in sag.upper():
                    parcalar = re.split(r"\s+VEYA\s+", sag, maxsplit=1, flags=re.I)
                    sag = parcalar[0].strip()
                    ek_not = f"alternatif:{parcalar[1].strip()}"

                # Bozuk "*" içeren miktar (ör. "KABAK 1* GR")
                m_bozuk = re.match(r"^(.+?)\s+([0-9*]+\s*(?:GR\.?|G\.?|ML\.?|ADET)?)$", sag, re.I)
                if m_bozuk and "*" in m_bozuk.group(2):
                    c2 = temizle(m_bozuk.group(1))
                    c3 = temizle(m_bozuk.group(2))
                    miktar, birim, n = "", "g" if "GR" in c3.upper() else "diger", not_ekle(ek_not, f"okunamayan:{c3}")
                else:
                    m_ayir = re.match(
                        r"^(.+?)\s+([0-9]+(?:\s*[.,/]\s*[0-9]+)?(?:\s*[-–]\s*[0-9]+(?:[.,][0-9]+)?)?\s*(?:GR\.+|GR|G\.?|ML\.?|ADET|AD\.?|DM|DEMET|DİLİM|TUTAM|PAKET)?)$",
                        sag,
                        re.I,
                    )
                    if m_ayir:
                        c2, c3 = temizle(m_ayir.group(1)), temizle(m_ayir.group(2))
                        miktar, birim, n = miktar_coz(c3)
                        n = not_ekle(n, ek_not)
                    else:
                        c2, miktar, birim, n = sag, "", "diger", not_ekle(ek_not, f"ham:{sag}")

                satirlar.append({
                    "belge": belge,
                    "sayfa": pno,
                    "bolum": "normal",
                    "yemek_no": "",
                    "yemek_adi": aktif_yemek,
                    "malzeme": c2,
                    "miktar": miktar,
                    "birim": birim,
                    "porsiyon_basina": "evet",
                    "not": n,
                })

    csv_yaz(belge, satirlar, "\n".join(kurallar), porsiyonlar)


def cikar_reyhanli_meb_2019():
    belge = "reyhanli_meb_2019"
    satirlar = []
    kurallar = []

    X_C1 = 192.0
    X_C2 = 352.0

    with pdfplumber.open(KOK / f"{belge}.pdf") as pdf:
        aktif_yemek = ""
        tablo_basladi = False
        for pno in (3, 4, 5):
            page = pdf.pages[pno - 1]
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False)
            for top, ws in _satirlara_grupla(words, tol=5.0):
                tam = _metin(ws)
                if not tam or tam == str(pno):
                    continue
                ust = tam.upper()
                if pno == 5 and "YEMEK YAPIMINDA KULLANILACAK" in ust:
                    break
                if pno == 3 and not tablo_basladi:
                    if re.search(r"\d+\s*(gr|ml|adet)", tam, re.I):
                        tablo_basladi = True
                    else:
                        kurallar.append(tam)
                        continue

                c1_w = [w for w in ws if w["x0"] < X_C1]
                c2_w = [w for w in ws if X_C1 <= w["x0"] < X_C2]
                c3_w = [w for w in ws if w["x0"] >= X_C2]

                c1 = _metin(c1_w)
                c2 = _metin(c2_w)
                c3 = _metin(c3_w)

                if not c2 and not c3 and re.search(r"\d+\s*gr", c1, re.I):
                    m_ic = re.match(r"^(.+?)\s+([0-9]+(?:[.,][0-9]+)?\s*(?:gr|ml|adet)\.?)$", c1, re.I)
                    if m_ic:
                        ad = temizle(m_ic.group(1))
                        miktar, birim, n = miktar_coz(m_ic.group(2))
                        satirlar.append({
                            "belge": belge,
                            "sayfa": pno,
                            "bolum": "cocuk",
                            "yemek_no": "",
                            "yemek_adi": ad,
                            "malzeme": ad,
                            "miktar": miktar,
                            "birim": birim,
                            "porsiyon_basina": "evet",
                            "not": n,
                        })
                        continue

                if not c3 and (not c2 or not re.search(r"\d", c2)):
                    continue

                if c1:
                    aktif_yemek = c1
                if not c2:
                    continue

                miktar, birim, n = miktar_coz(c3)
                satirlar.append({
                    "belge": belge,
                    "sayfa": pno,
                    "bolum": "cocuk",
                    "yemek_no": "",
                    "yemek_adi": aktif_yemek,
                    "malzeme": c2,
                    "miktar": miktar,
                    "birim": birim,
                    "porsiyon_basina": "evet",
                    "not": n,
                })

    csv_yaz(belge, satirlar, "\n".join(kurallar))


def _dikey_hucre_oku(page, bbox: tuple[float, float, float, float]) -> str:
    """
    Uludağ PDF'sindeki 90 derece saat yönünün tersine döndürülmüş (aşağıdan yukarıya
    yazılmış) yemek adı hücresini karakter koordinatlarından okur.
    """
    x0, top, x1, bottom = bbox
    cropped = page.crop((max(0, x0 - 1), max(0, top - 1), min(page.width, x1 + 1), min(page.height, bottom + 1)))
    chars = [c for c in cropped.chars if c.get("text", "").strip()]
    if not chars:
        return ""

    # Hücre dar ve uzunsa (dikey metin: aşağıdan yukarıya, sütunlar soldan sağa)
    dikey_hucre = (bottom - top) > (x1 - x0) * 1.4
    if not dikey_hucre:
        sirali = sorted(chars, key=lambda c: (round(c["top"] / 4), c["x0"]))
        return temizle("".join(c["text"] for c in sirali))

    # x0 merkezine göre dikey sütunlara grupla (soldan sağa)
    sutunlar: list[list[dict]] = []
    for c in sorted(chars, key=lambda ch: (ch["x0"] + ch["x1"]) / 2):
        cx = (c["x0"] + c["x1"]) / 2
        if not sutunlar or cx - ((sutunlar[-1][0]["x0"] + sutunlar[-1][0]["x1"]) / 2) > 7.5:
            sutunlar.append([c])
        else:
            sutunlar[-1].append(c)

    satir_metinleri = []
    for sut in sutunlar:
        # Aşağıdan yukarıya (bottom azalan)
        sirali = sorted(sut, key=lambda ch: -((ch["top"] + ch["bottom"]) / 2))
        parca = []
        onceki_top = None
        for ch in sirali:
            if onceki_top is not None:
                bosluk = onceki_top - ch["bottom"]
                if bosluk > 1.2:
                    parca.append(" ")
            parca.append(ch["text"])
            onceki_top = ch["top"]
        satir_metinleri.append("".join(parca).strip())

    return temizle(" ".join(satir_metinleri))


def cikar_uludag_glutensiz_2024():
    belge = "uludag_glutensiz_2024"
    satirlar = []
    kurallar = []

    with pdfplumber.open(KOK / f"{belge}.pdf") as pdf:
        for pno in range(8, len(pdf.pages) + 1):
            page = pdf.pages[pno - 1]
            tables_obj = page.find_tables() or []

            for tobj in tables_obj:
                data = tobj.extract()
                if not data:
                    continue
                ncols = len(data[0])

                if ncols == 2:
                    for r in data:
                        ad, mik = temizle(r[0]), temizle(r[1])
                        if not ad or not mik or "MEYVE TÜRÜ" in ad.upper() or "MİKTARI" in mik.upper():
                            continue
                        miktar, birim, n = miktar_coz(mik)
                        satirlar.append({
                            "belge": belge,
                            "sayfa": pno,
                            "bolum": "normal",
                            "yemek_no": "",
                            "yemek_adi": ad,
                            "malzeme": ad,
                            "miktar": miktar,
                            "birim": birim,
                            "porsiyon_basina": "evet",
                            "not": n,
                        })
                    continue

                if ncols not in (3, 6, 9):
                    continue

                for blok in range(0, ncols, 3):
                    yemek_bbox = None
                    for row_obj in tobj.rows:
                        if blok < len(row_obj.cells) and row_obj.cells[blok] is not None:
                            yemek_bbox = row_obj.cells[blok]
                            break

                    yemek_ham = _dikey_hucre_oku(page, yemek_bbox) if yemek_bbox else ""
                    if not yemek_ham:
                        yemek_ham = temizle(data[0][blok]) if data[0][blok] else ""

                    yemek_no = ""
                    yemek_adi = yemek_ham
                    m_no = re.match(r"^(\d+)\s*\.\s*(.+)$", yemek_ham)
                    if m_no:
                        yemek_no, yemek_adi = m_no.group(1), temizle(m_no.group(2))

                    liste_bloku = any(k in yemek_adi.upper() for k in ("DİĞER YİYECEK", "DİĞER TATLI", "HAZIR KÖFTE"))
                    porsiyon_basina = "hayir" if re.search(r"\b\d+\s*KİŞİLİK\b", yemek_adi, re.I) else "evet"

                    for r in data:
                        malzeme = temizle(r[blok + 1]) if blok + 1 < len(r) else ""
                        mik_ham = temizle(r[blok + 2]) if blok + 2 < len(r) else ""
                        if not malzeme and not mik_ham:
                            continue
                        if not mik_ham or mik_ham == "-":
                            # Miktar "-" olan opsiyonel/belirtilmemiş satırları boş miktarla koru veya alt başlıkları atla
                            if mik_ham == "-":
                                satirlar.append({
                                    "belge": belge,
                                    "sayfa": pno,
                                    "bolum": "normal",
                                    "yemek_no": "" if liste_bloku else yemek_no,
                                    "yemek_adi": malzeme if liste_bloku else yemek_adi,
                                    "malzeme": malzeme,
                                    "miktar": "",
                                    "birim": "diger",
                                    "porsiyon_basina": porsiyon_basina,
                                    "not": "pdf_tire",
                                })
                            continue
                        miktar, birim, n = miktar_coz(mik_ham)
                        satirlar.append({
                            "belge": belge,
                            "sayfa": pno,
                            "bolum": "normal",
                            "yemek_no": "" if liste_bloku else yemek_no,
                            "yemek_adi": malzeme if liste_bloku else yemek_adi,
                            "malzeme": malzeme,
                            "miktar": miktar,
                            "birim": birim,
                            "porsiyon_basina": porsiyon_basina,
                            "not": n,
                        })

    csv_yaz(belge, satirlar, "\n".join(kurallar))


if __name__ == "__main__":
    cikar_alanya_univ_2024()
    cikar_reyhanli_meb_2019()
    cikar_uludag_glutensiz_2024()
