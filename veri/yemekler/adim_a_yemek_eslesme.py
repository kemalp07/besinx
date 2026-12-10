"""
Görev 3 — Adım A: Şartnamelerdeki yemek adlarını standartlaştırır ve kategoriler.

Girdi : veri/tarifler/sartnameler/cikti/*.csv (8 metinli belge; bolum=normal|cocuk, gida_degil hariç)
Çıktı : veri/yemekler/yemek_eslesme.csv
        veri/yemekler/yemek_eslesme.xlsx

Yeniden çalıştırılabilir: mevcut yemek_eslesme.csv içinde onay="evet" (veya dolu) olan
satırlar ezilmez.

Kullanım: python adim_a_yemek_eslesme.py
"""
from __future__ import annotations

import re
from pathlib import Path

import openpyxl
from openpyxl.styles import Font
import pandas as pd

KOK = Path(__file__).resolve().parent
SARTNAME_CIKTI = KOK.parent / "tarifler" / "sartnameler" / "cikti"
CIKTI_CSV = KOK / "yemek_eslesme.csv"
CIKTI_XLSX = KOK / "yemek_eslesme.xlsx"

# OCR veya yazım hatalı kaynak adları için net düzeltmeler
OCR_DUZELTME = {
    "pirlne pilavi": "pirinç pilavı",
    "pirine pilavi": "pirinç pilavı",
    "sulu kofte": "sulu köfte",
    "kuru kofte": "kuru köfte",
    "salcali kofte": "salçalı köfte",
    "izmir kofte": "izmir köfte",
    "kadinbudu kofte": "kadınbudu köfte",
    "mercimek corbasi": "mercimek çorbası",
    "tarhana corbasi": "tarhana çorbası",
    "ezogelin corbasi": "ezogelin çorbası",
    "yayla corbasi": "yayla çorbası",
    "domates corbasi": "domates çorbası",
    "sehriye corbasi": "şehriye çorbası",
    "bulgur pilavi": "bulgur pilavı",
    "orman kebabi": "orman kebabı",
    "tas kebabi": "tas kebabı",
    "etli taze fasulye": "etli taze fasulye",
    "zeytinyagli taze fasulye": "zeytinyağlı taze fasulye",
    "zeytinyagli barbunya": "zeytinyağlı barbunya",
    "zeytinyagli pirasa": "zeytinyağlı pırasa",
    "sutlac": "sütlaç",
    "kadayif": "kadayıf",
    "sekerpare": "şekerpare",
    "coban salata": "çoban salata",
    "cacik": "cacık",
    "karniyarik": "karnıyarık",
    "imambayildi": "imambayıldı",
    "turlu": "türlü",
    "bahcevan kebap": "bahçıvan kebabı",
    "bahcivan kebabi": "bahçıvan kebabı",
    "bahcevan kebabi": "bahçıvan kebabı",
    "meyvesulan": "meyve suyu",
    "meyve sulan": "meyve suyu",
    "seker": "şeker",
}

# Garnitür / eşlikçi ifadeleri (parantez içi veya ad içinde)
GARNITUR_KALIPLAR = [
    (r"\(?\s*patates\s+kızartmalı\s*\)?", "patates kızartmalı"),
    (r"\(?\s*püreli\s*\)?", "püreli"),
    (r"\(?\s*patates\s+püreli\s*\)?", "patates püreli"),
    (r"\(?\s*garnitürlü\s*\)?", "garnitürlü"),
    (r"\(?\s*pilav\s*üstü\s*\)?", "pilav üstü"),
    (r"\bpilavüstü\b", "pilav üstü"),
    (r"\bbulgur\s+pilavlı\b", "bulgur pilavlı"),
    (r"\bpirinç\s+pilavlı\b", "pirinç pilavlı"),
    (r"\(?\s*pilavlı\s*\)?", "pilavlı"),
    (r"\(?\s*makarnalı\s*\)?", "makarnalı"),
    (r"\(?\s*yoğurtlu\s*\)?", "yoğurtlu"),
    (r"\(?\s*soslu\s*\)?", "soslu"),
]

# Bileşik tabak (ana yemek + yan yemek tek reçetede birleşmiş)
BILESIK_GARNITURLER = {
    "patates kızartmalı",
    "püreli",
    "patates püreli",
    "garnitürlü",
    "pilav üstü",
    "bulgur pilavlı",
    "pirinç pilavlı",
    "pilavlı",
    "makarnalı",
}

# Sık geçen eş anlamlı / kısaltma standartlaştırmaları (normalize anahtar -> standart_ad)
STANDART_ESLEME = {
    "kirmizi mercimek corbasi": "Mercimek çorbası",
    "mercimek corbasi": "Mercimek çorbası",
    "suzme mercimek corbasi": "Mercimek çorbası",
    "ezogelin corbasi": "Ezogelin çorbası",
    "yayla corbasi": "Yayla çorbası",
    "tarhana corbasi": "Tarhana çorbası",
    "domates corbasi": "Domates çorbası",
    "kasarli domates corbasi": "Domates çorbası",
    "sutlu domates corbasi": "Domates çorbası",
    "sehriye corbasi": "Şehriye çorbası",
    "tel sehriye corbasi": "Şehriye çorbası",
    "arpa sehriye corbasi": "Arpa şehriye çorbası",
    "tavuk suyu corbasi": "Tavuk suyu çorbası",
    "tavuk corbasi": "Tavuk suyu çorbası",
    "sebze corbasi": "Sebze çorbası",
    "yayla corba": "Yayla çorbası",
    "pirinc pilavi": "Pirinç pilavı",
    "sehriyeli pirinc pilavi": "Şehriyeli pirinç pilavı",
    "tereyagli pirinc pilavi": "Pirinç pilavı",
    "sade pirinc pilavi": "Pirinç pilavı",
    "bulgur pilavi": "Bulgur pilavı",
    "sehriyeli bulgur pilavi": "Bulgur pilavı",
    "domatesli bulgur pilavi": "Domatesli bulgur pilavı",
    "meyhane pilavi": "Meyhane pilavı",
    "etli kuru fasulye": "Etli kuru fasulye",
    "kuru fasulye": "Kuru fasulye",
    "etli nohut": "Etli nohut",
    "nohut": "Nohut yemeği",
    "etli taze fasulye": "Etli taze fasulye",
    "etli bezelye": "Etli bezelye",
    "etli patates": "Etli patates",
    "etli kabak": "Etli kabak",
    "etli ispanak": "Etli ıspanak",
    "etli pirasa": "Etli pırasa",
    "etli karnabahar": "Etli karnabahar",
    "etli bamya": "Etli bamya",
    "etli turlu": "Etli türlü",
    "kiymali ispanak": "Kıymalı ıspanak",
    "kiymali kabak": "Kıymalı kabak",
    "kiymali bezelye": "Kıymalı bezelye",
    "kiymali patates": "Kıymalı patates",
    "kiymali makarna": "Kıymalı makarna",
    "soslu makarna": "Soslu makarna",
    "salcali makarna": "Salçalı makarna",
    "peynirli makarna": "Peynirli makarna",
    "kasarli makarna": "Kaşarlı makarna",
    "sade makarna": "Makarna",
    "makarna": "Makarna",
    "firin makarna": "Fırın makarna",
    "orman kebabi": "Orman kebabı",
    "tas kebabi": "Tas kebabı",
    "bahcivan kebabi": "Bahçıvan kebabı",
    "ciftlik kebabi": "Çiftlik kebabı",
    "bostan kebabi": "Bostan kebabı",
    "patlican kebabi": "Patlıcan kebabı",
    "izmir kofte": "İzmir köfte",
    "salcali kofte": "Salçalı köfte",
    "sulu kofte": "Sulu köfte",
    "kuru kofte": "Kuru köfte",
    "kadinbudu kofte": "Kadınbudu köfte",
    "dalyan kofte": "Dalyan köfte",
    "hasan pasa kofte": "Hasanpaşa köfte",
    "hasanpasa kofte": "Hasanpaşa köfte",
    "izgara kofte": "Izgara köfte",
    "inegol kofte": "İnegöl köfte",
    "ekşili kofte": "Ekşili köfte",
    "eksili kofte": "Ekşili köfte",
    "terbiyeli kofte": "Terbiyeli köfte",
    "et sote": "Et sote",
    "tavuk sote": "Tavuk sote",
    "pilic sote": "Tavuk sote",
    "tavuk haslama": "Tavuk haşlama",
    "haslama tavuk": "Tavuk haşlama",
    "tavuk haslama terbiyeli": "Terbiyeli tavuk haşlama",
    "firin tavuk": "Fırın tavuk",
    "firinda tavuk": "Fırın tavuk",
    "pilic but": "Fırın tavuk but",
    "tavuk doner": "Tavuk döner",
    "et doner": "Et döner",
    "arnavut cigeri": "Arnavut ciğeri",
    "ankara tava": "Ankara tava",
    "coban kavurma": "Çoban kavurma",
    "hunkar begendi": "Hünkar beğendi",
    "karniyarik": "Karnıyarık",
    "imambayildi": "İmambayıldı",
    "musakka": "Patlıcan musakka",
    "patlican musakka": "Patlıcan musakka",
    "kabak musakka": "Kabak musakka",
    "etli biber dolmasi": "Etli biber dolması",
    "etli yaprak sarmasi": "Etli yaprak sarması",
    "etli lahana sarmasi": "Etli lahana sarması",
    "etli kabak dolmasi": "Etli kabak dolması",
    "zeytinyagli taze fasulye": "Zeytinyağlı taze fasulye",
    "zeytinyagli barbunya": "Zeytinyağlı barbunya",
    "zeytinyagli pirasa": "Zeytinyağlı pırasa",
    "zeytinyagli kuru fasulye pilaki": "Zeytinyağlı fasulye pilaki",
    "zeytinyagli fasulye pilaki": "Zeytinyağlı fasulye pilaki",
    "zeytinyagli biber dolmasi": "Zeytinyağlı biber dolması",
    "zeytinyagli yaprak sarmasi": "Zeytinyağlı yaprak sarması",
    "zeytinyagli enginar": "Zeytinyağlı enginar",
    "zeytinyagli kereviz": "Zeytinyağlı kereviz",
    "zeytinyagli kabak": "Zeytinyağlı kabak",
    "coban salatasi": "Çoban salata",
    "coban salata": "Çoban salata",
    "mevsim salatasi": "Mevsim salata",
    "mevsim salata": "Mevsim salata",
    "havuc salatasi": "Havuç salatası",
    "patates salatasi": "Patates salatası",
    "marul salatasi": "Marul salatası",
    "piyaz": "Piyaz",
    "fasulye piyazi": "Piyaz",
    "cacik": "Cacık",
    "saksuka": "Şakşuka",
    "patates puresi": "Patates püresi",
    "patates kizartmasi": "Patates kızartması",
    "peynirli borek": "Peynirli börek",
    "ispanakli borek": "Ispanaklı börek",
    "kiymali borek": "Kıymalı börek",
    "patatesli borek": "Patatesli börek",
    "su boregi": "Su böreği",
    "sigara boregi": "Sigara böreği",
    "tepsi boregi": "Tepsi böreği",
    "manti": "Mantı",
    "sutlac": "Sütlaç",
    "firin sutlac": "Fırın sütlaç",
    "kazandibi": "Kazandibi",
    "keskul": "Keşkül",
    "supangle": "Supangle",
    "muhallebi": "Muhallebi",
    "sakizli muhallebi": "Sakızlı muhallebi",
    "tavuk gogsu": "Tavuk göğsü tatlısı",
    "irmik helvasi": "İrmik helvası",
    "un helvasi": "Un helvası",
    "revani": "Revani",
    "sekerpare": "Şekerpare",
    "kemalpasa tatlisi": "Kemalpaşa tatlısı",
    "kemalpasa": "Kemalpaşa tatlısı",
    "tulumba tatlisi": "Tulumba tatlısı",
    "tulumba": "Tulumba tatlısı",
    "kalburabasti": "Kalburabastı",
    "baklava": "Baklava",
    "kadayif": "Kadayıf",
    "tel kadayif": "Tel kadayıf",
    "asure": "Aşure",
    "kabak tatlisi": "Kabak tatlısı",
    "ayva tatlisi": "Ayva tatlısı",
    "kayisi kompostosu": "Kayısı kompostosu",
    "elma kompostosu": "Elma kompostosu",
    "visne kompostosu": "Vişne kompostosu",
    "armut kompostosu": "Armut kompostosu",
    "ayva kompostosu": "Ayva kompostosu",
    "uzum hosafi": "Üzüm hoşafı",
    "kuru uzum hosafi": "Üzüm hoşafı",
    "kayisi hosafi": "Kayısı hoşafı",
    "kuru kayisi hosafi": "Kayısı hoşafı",
    "erik hosafi": "Erik hoşafı",
    "ayran": "Ayran",
    "yogurt": "Yoğurt",
}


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
        .replace("î", "i")
        .replace("û", "u")
        .strip()
    )


def cumle_duzeni(s: str) -> str:
    temiz = re.sub(r"\s+", " ", s).strip()
    if not temiz:
        return ""
    kucuk = tr_lower(temiz)
    ilk = kucuk[0]
    buyuk_ilk = {"i": "İ", "ı": "I", "ğ": "Ğ", "ü": "Ü", "ş": "Ş", "ö": "Ö", "ç": "Ç"}.get(ilk, ilk.upper())
    return buyuk_ilk + kucuk[1:]


def son_ek_norm(ad: str) -> str:
    """'ÇORBA' -> 'çorbası', 'KEBAP' -> 'kebabı', 'KOMPOSTO' -> 'kompostosu' vb."""
    s = ad.strip()
    donusumler = [
        (r"\bçorba$", "çorbası"),
        (r"\bkebap$", "kebabı"),
        (r"\bpilav$", "pilavı"),
        (r"\bkomposto$", "kompostosu"),
        (r"\bhoşaf$", "hoşafı"),
        (r"\bdolma$", "dolması"),
        (r"\bsarma$", "sarması"),
        (r"\bbörek$", "böreği"),
        (r"\btatlı$", "tatlısı"),
        (r"\bhelva$", "helvası"),
        (r"\bpüre$", "püresi"),
    ]
    for pat, rep in donusumler:
        s = re.sub(pat, rep, s)
    return s


def kategori_belirle(standart_ad: str) -> str:
    n = norm(standart_ad)
    if any(k in n for k in ("corba", "tarhana", "ezogelin", "yayla", "tutmac", "arabas")):
        return "01"
    if any(k in n for k in ("zeytinyagli", "z.yagli", "pilaki", "imambayildi")):
        return "04"
    if any(k in n for k in ("kuru fasulye", "nohut", "barbunya", "mercimek", "borulce", "bakla", "mas fasulyesi")) and "salata" not in n and "piyaz" not in n and "corba" not in n:
        return "02"
    if any(k in n for k in ("kofte", "kebap", "kebabi", "hunkar", "iskender", "adana")):
        return "06"
    if any(k in n for k in ("doner", "lahmacun", "pizza", "hamburger", "tost", "kumpir", "tantuni", "sandvic", "pide")):
        return "13"
    if any(k in n for k in ("pilav", "makarna", "eriste", "kuskus", "spagetti", "bulgur")):
        return "07"
    if any(k in n for k in ("borek", "boregi", "manti", "gozleme", "pogaca", "kol boregi")):
        return "08"
    if any(k in n for k in ("menemen", "omlet", "sahanda", "yumurta", "sucuklu")):
        return "09"
    if any(k in n for k in ("salata", "cacik", "piyaz", "tursu", "sogus", "ezme", "haydari", "kisir", "humus", "babagannus", "saksuka", "tarator", "patates puresi", "patates kizartmasi")):
        return "10"
    if any(k in n for k in ("sutlac", "muhallebi", "puding", "kazandibi", "keskul", "supangle", "profiterol", "tiramisu", "krem karamel", "tavuk gogsu tatlisi", "magnolia", "trilece")):
        return "11"
    if any(k in n for k in ("asure", "kabak tatlisi", "ayva tatlisi", "zerde", "gullac", "komposto", "hosaf", "hosafi", "meyve salatasi")):
        return "12b"
    if any(k in n for k in ("baklava", "kadayif", "tulumba", "sekerpare", "revani", "kemalpasa", "kalburabasti", "lokma", "helva", "kek", "browni", "pasta", "kurabiye", "tatli", "sambali", "dilber", "saray sarma", "beze")):
        return "12"
    if any(k in n for k in ("ayran", "meyve suyu", "salgam", "komposto suyu", "cay", "kahve", "sut", "su", "limonata", "icecek")) and len(n) <= 22:
        return "14"
    if any(k in n for k in ("dolma", "sarma", "karniyarik", "musakka", "turlu", "guvec", "ispanak", "pirasa", "bezelye", "taze fasulye", "kabak", "patlican", "bamya", "karnabahar", "brokoli", "kereviz", "patates", "lahana", "enginar", "semizotu")) and not any(k in n for k in ("tavuk", "pilic", "balik", "alabalik", "somon", "hamsi", "mezgit", "uskumru")):
        return "03"
    if any(k in n for k in ("et ", "dana", "kuzu", "tavuk", "pilic", "hindi", "balik", "alabalik", "mezgit", "uskumru", "somon", "hamsi", "ciger", "rosto", "sote", "kavurma", "tava", "yahni", "gulas", "biftek", "bonfile", "pirzola", "sis", "kanat", "baget", "snitzel", "pane", "kroket", "haslama")):
        return "05"
    return "15"


def yemek_coz(kaynak_ad: str) -> tuple[str, str, str, str]:
    """(standart_ad, kategori, garnitur, bilesik) döndürür."""
    temiz = re.sub(r"\s+", " ", kaynak_ad).strip()
    # Kalori parantezini temizle: "(200Cal)", "(139 Cal)"
    temiz = re.sub(r"\(\s*\d+\s*cal\.?\s*\)", "", temiz, flags=re.I).strip()
    # Kişilik notunu temizle: "(6 KİŞİLİK)"
    temiz = re.sub(r"\(\s*\d+\s*kişilik\s*\)", "", temiz, flags=re.I).strip()

    kucuk = tr_lower(temiz)
    garniturler: list[str] = []
    for pat, etiket in GARNITUR_KALIPLAR:
        if re.search(pat, kucuk):
            garniturler.append(etiket)
            kucuk = re.sub(pat, " ", kucuk).strip()

    # Boş parantezleri ve fazla boşlukları temizle
    kucuk = re.sub(r"\(\s*\)", "", kucuk)
    kucuk = re.sub(r"\s+", " ", kucuk).strip(" -–,")

    # OCR düzeltmeleri
    k_norm = norm(kucuk)
    if k_norm in OCR_DUZELTME:
        kucuk = OCR_DUZELTME[k_norm]

    # Sonek normalizasyonu ("çorba" -> "çorbası", "kebap" -> "kebabı")
    kucuk = son_ek_norm(kucuk)

    # Standart eşleme sözlüğü
    anahtar = norm(kucuk)
    if anahtar in STANDART_ESLEME:
        standart = STANDART_ESLEME[anahtar]
    else:
        # Parantez içi mevsim/dondurulmuş notu varsa sadeleştirip tekrar dene
        sade = re.sub(r"\([^)]*\)", "", kucuk).strip()
        sade_anahtar = norm(son_ek_norm(sade))
        if sade_anahtar in STANDART_ESLEME:
            standart = STANDART_ESLEME[sade_anahtar]
        else:
            standart = cumle_duzeni(kucuk)

    garnitur_str = ", ".join(dict.fromkeys(garniturler))
    bilesik = "evet" if any(g in BILESIK_GARNITURLER for g in garniturler) else "hayir"
    kategori = kategori_belirle(standart)
    return standart, kategori, garnitur_str, bilesik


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
        ws.column_dimensions[col[0].column_letter].width = min(max(maks + 2, 10), 48)
    wb.save(yol)


def main():
    # Mevcut elle onaylanmış satırları oku (ezme!)
    mevcut_onayli: dict[tuple[str, str], dict] = {}
    if CIKTI_CSV.exists():
        eski = pd.read_csv(CIKTI_CSV, dtype=str, keep_default_na=False)
        for r in eski.to_dict(orient="records"):
            if r.get("onay", "").strip():
                mevcut_onayli[(r["belge"], r["kaynak_ad"])] = r

    csvler = sorted(p for p in SARTNAME_CIKTI.glob("*.csv") if not p.name.endswith("_porsiyon.csv"))
    satirlar = []
    for p in csvler:
        belge = p.stem
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        df = df[df["bolum"].isin(["normal", "cocuk"]) & ~df["not"].str.contains("gida_degil", na=False)]
        for kaynak_ad in sorted({y.strip() for y in df["yemek_adi"] if y.strip()}):
            anahtar = (belge, kaynak_ad)
            if anahtar in mevcut_onayli:
                satirlar.append(mevcut_onayli[anahtar])
                continue
            standart_ad, kategori, garnitur, bilesik = yemek_coz(kaynak_ad)
            satirlar.append({
                "kaynak_ad": kaynak_ad,
                "belge": belge,
                "standart_ad": standart_ad,
                "kategori": kategori,
                "garnitur": garnitur,
                "bilesik": bilesik,
                "onay": "",
            })

    out = pd.DataFrame(satirlar).sort_values(["kategori", "standart_ad", "belge", "kaynak_ad"])
    KOK.mkdir(parents=True, exist_ok=True)
    out.to_csv(CIKTI_CSV, index=False, encoding="utf-8-sig")
    xlsx_yaz(out, CIKTI_XLSX)

    # Özet
    non_bilesik = out[out["bilesik"] != "evet"]
    belge_say = non_bilesik.groupby("standart_ad")["belge"].nunique()
    print(f"yemek_eslesme: {len(out)} satır -> {CIKTI_CSV}")
    print(f"Benzersiz standart_ad: {out['standart_ad'].nunique()} | bilesik=evet: {(out['bilesik']=='evet').sum()}")
    print(f"Bağımsız belge dağılımı (bilesik=hayir): >=3 belge: {(belge_say>=3).sum()} | 2 belge: {(belge_say==2).sum()} | 1 belge: {(belge_say==1).sum()}")
    print("En sık 15 standart yemek:")
    print(belge_say.sort_values(ascending=False).head(15).to_string())


if __name__ == "__main__":
    main()
