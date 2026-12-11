"""
Kaynaklar listesini üretir: veri/web/kaynaklar.json (uygulama) ve docs/KAYNAKLAR.md (belge).

Elle tutulan bir metin değil: şartname listesinden, besin ve yemek verisinden üretilir; her
çalıştırmada sayılar (kaç besin, kaç yemek) veriyle aynı kalır. Atıf metinleri docs/VERI.md,
docs/KIZARTMA.md ve veri/yemekler/config/*.json içindeki dayanaklardan alınmıştır.

Çalıştırma: python veri/kaynaklar_aktar.py  (yemek_aktar.py'den sonra)
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parent
BESINLER_JSON = KOK / "web" / "besinler.json"
YEMEKLER_JSON = KOK / "web" / "yemekler.json"
SARTNAME_LISTESI = KOK / "tarifler" / "sartnameler" / "sartname_listesi.csv"
SARTNAME_CIKTI = KOK / "tarifler" / "sartnameler" / "cikti"
KOPYA_GRUPLARI = KOK / "yemekler" / "config" / "kopya_gruplari.json"
CIKTI_JSON = KOK / "web" / "kaynaklar.json"
CIKTI_MD = KOK.parent / "docs" / "KAYNAKLAR.md"

# Besin bileşim tabloları (docs/VERI.md "Kaynaklar")
BILESIM_TABLOLARI = [
    {
        "kod": "BLS_4_0",
        "ad": "Bundeslebensmittelschlüssel (BLS) 4.0",
        "kurum": "Max Rubner-Institut, Almanya",
        "yil": "2025",
        "ne": "Alman ulusal besin bileşim tablosu",
        "lisans": "Ücretsiz kullanım",
        "atif": "Max Rubner-Institut (2025): Bundeslebensmittelschlüssel (BLS), Version 4.0. "
                "DOI: 10.25826/Data20251217-134202-0",
        "baglanti": "https://doi.org/10.25826/Data20251217-134202-0",
    },
    {
        "kod": "USDA_FOUNDATION",
        "ad": "FoodData Central, Foundation Foods",
        "kurum": "ABD Tarım Bakanlığı (USDA), Agricultural Research Service",
        "yil": "2026",
        "ne": "Laboratuvar analizli temel besinler",
        "lisans": "Kamuya açık (CC0)",
        "atif": "U.S. Department of Agriculture, Agricultural Research Service. FoodData Central: "
                "Foundation Foods (29.10.2026).",
        "baglanti": "https://fdc.nal.usda.gov/",
    },
    {
        "kod": "USDA_SR",
        "ad": "FoodData Central, SR Legacy",
        "kurum": "ABD Tarım Bakanlığı (USDA), Agricultural Research Service",
        "yil": "2018",
        "ne": "Klasik ABD besin bileşim tablosu",
        "lisans": "Kamuya açık (CC0)",
        "atif": "U.S. Department of Agriculture, Agricultural Research Service. FoodData Central: "
                "SR Legacy (2018).",
        "baglanti": "https://fdc.nal.usda.gov/",
    },
]

# Hesap yöntemlerinin dayanakları (docs/KIZARTMA.md, veri/yemekler/config/adet_gram.json)
YONTEM_KAYNAKLARI = [
    {
        "kod": "usda_sr_food_portion",
        "konu": "Ev ölçüleri (bardak, kaşık, adet, dilim)",
        "atif": "U.S. Department of Agriculture, Agricultural Research Service. FoodData Central, "
                "SR Legacy (2018), food_portion.csv. CC0.",
        "kullanim": "USDA'nın cup/tbsp/tsp gramından yoğunluk (g/ml) çıkarılır, Türk ölçüsünün hacmiyle "
                    "çarpılır; adet, dilim, diş gibi doğal birimler olduğu gibi alınır. BLS çekirdek "
                    "besinlerine elle kontrol edilmiş benzer USDA besininden ödünç verilir.",
    },
    {
        "kod": "turk_olcu_hacimleri",
        "konu": "Türk mutfak ölçülerinin hacmi",
        "atif": "Paşabahçe mutfak ölçü tablosu (su bardağı ~200 ml); yemek.com mutfak ölçü birimleri "
                "(çay bardağı 100 ml, yemek kaşığı 15 ml, çay kaşığı 5 ml). Tatlı kaşığı 10 ml yaklaşık.",
        "kullanim": "veri/olculer/turk_olculeri.json; tartım gelince yalnız ml değişir.",
    },
    {
        "kod": "bognar_2002",
        "konu": "Kızartmada yağ emilimi",
        "atif": "Bognár, A. (2002). Tables on weight yield of food and retention factors of food "
                "constituents for the calculation of nutrient composition of cooked foods (dishes). "
                "BFE-R-02-03, Bundesforschungsanstalt für Ernährung, Karlsruhe.",
        "kullanim": "Kızartma seçildiğinde emilim tahmini (tablo 10–13, 21, 23, 31); her zaman "
                    "'tahmini' etiketiyle gösterilir.",
    },
    {
        "kod": "tgk_yumurta_2014",
        "konu": "Yumurta adedinin grama çevrilmesi",
        "atif": "Türk Gıda Kodeksi Yumurta Tebliği (Tebliğ No: 2014/55), M boy 53–63 g; "
                "FAO besin tablosu kabuk atığı %11.",
        "kullanim": "1 yumurta = 50 g yenen kısım (Kemal onayı, 10.12.2026).",
    },
    {
        "kod": "usda_sr_172184",
        "konu": "Yumurta sarısı adedinin grama çevrilmesi",
        "atif": "USDA FoodData Central SR Legacy 172184, 'Egg, yolk, raw, fresh', porsiyon: "
                "1 large = 17 g.",
        "kullanim": "1 yumurta sarısı = 17 g (Kemal onayı, 10.12.2026).",
    },
    {
        "kod": "usda_sr_167746",
        "konu": "Limon adedinin grama çevrilmesi",
        "atif": "USDA FoodData Central SR Legacy 167746, 'Lemons, raw, without peel', porsiyon: "
                "1 fruit (2-1/8\" dia) = 58 g.",
        "kullanim": "1 limon = 58 g yenen kısım (Kemal onayı, 10.12.2026).",
    },
    {
        "kod": "gop_sartname_2019",
        "konu": "Maydanoz demetinin grama çevrilmesi",
        "atif": "Tokat Gaziosmanpaşa Üniversitesi kamu ihale şartnamesi (2019): 'Her maydanoz demetinin "
                "ağırlığı yaklaşık 100 gram olmalıdır' (birim ağırlık 100–180 g; TS 1816'ya atıf).",
        "kullanim": "1 demet maydanoz = 100 g (Kemal onayı, 10.12.2026; dereotu demeti için kaynak yok, tartım bekliyor).",
    },
]


def oku_csv(yol: Path) -> list[dict]:
    with open(yol, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    besinler = json.loads(BESINLER_JSON.read_text(encoding="utf-8"))["besinler"]
    yemekler = json.loads(YEMEKLER_JSON.read_text(encoding="utf-8"))["yemekler"]
    kopya = json.loads(KOPYA_GRUPLARI.read_text(encoding="utf-8")).get("gruplar", {}) if KOPYA_GRUPLARI.exists() else {}
    belge_grup = {b: ad for ad, g in kopya.items() for b in g["belgeler"]}

    besin_say = Counter(b["kaynak"] for b in besinler)
    yemek_say = Counter(k["belge"] for y in yemekler for k in y["kaynaklar"])
    kullanilan_belgeler = {
        p.stem for p in SARTNAME_CIKTI.glob("*.csv")
        if not p.stem.endswith(("_porsiyon", "_kurallar"))
    }

    tablolar = [{**t, "besin_sayisi": besin_say.get(t["kod"], 0)} for t in BILESIM_TABLOLARI]

    sartnameler = []
    for r in oku_csv(SARTNAME_LISTESI):
        belge = r["dosya_adi"].removesuffix(".pdf")
        if belge not in kullanilan_belgeler:
            continue
        kullanim = r["kullanim"].strip()
        cocuk = "çocuk" in kullanim
        sartnameler.append({
            "kod": belge,
            "kurum": r["kurum"].strip(),
            "il": r["il"].strip(),
            "yil": r["yil"].strip(),
            "porsiyon": "çocuk/ergen (yalnız oran için)" if cocuk else "yetişkin",
            "kopya_grubu": belge_grup.get(belge, ""),
            "yemek_sayisi": yemek_say.get(belge, 0),
            "baglanti": r["url"].strip(),
        })
    sartnameler.sort(key=lambda s: (-s["yemek_sayisi"], s["kurum"]))

    kopya_notlari = {ad: g["gerekce"] for ad, g in kopya.items()}

    # Hakemli Türk literatürü (veri/literatur, docs/LITERATUR.md): makale başına bir satır
    literatur: dict[str, dict] = {}
    for b in besinler:
        if b["kaynak"] != "TR_LITERATUR":
            continue
        k = b["kaynakca"]
        satir = literatur.setdefault(k["metin"], {
            "atif": k["metin"],
            "baglanti": f"https://doi.org/{k['doi']}" if k["doi"] else k["url"],
            "lisans": k["lisans"],
            "besinler": [],
        })
        satir["besinler"].append(b["ad_tr"])

    veri = {
        "bilesim_tablolari": tablolar,
        "sartnameler": sartnameler,
        "kopya_gruplari": kopya_notlari,
        "yontem": YONTEM_KAYNAKLARI,
        "literatur": list(literatur.values()),
    }
    CIKTI_JSON.write_text(json.dumps(veri, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"kaynaklar.json: {len(tablolar)} tablo, {len(sartnameler)} şartname, {len(YONTEM_KAYNAKLARI)} yöntem -> {CIKTI_JSON}")
    md_yaz(veri)
    print(f"  -> {CIKTI_MD}")


def md_yaz(v: dict) -> None:
    s = [
        "# Kaynaklar",
        "",
        "Bu dosya `veri/kaynaklar_aktar.py` tarafından üretilir; elle düzenleme. Uygulamada aynı liste "
        "`#/kaynaklar` sayfasında görünür.",
        "",
        "## Besin bileşim tabloları",
        "",
        "| Kaynak | Kurum | Yıl | Bu veritabanında | Lisans | Atıf |",
        "|---|---|---|---|---|---|",
    ]
    for t in v["bilesim_tablolari"]:
        sayi = f"{t['besin_sayisi']:,}".replace(",", ".")  # Türkçe binlik ayırıcı
        s.append(f"| {t['ad']} | {t['kurum']} | {t['yil']} | {sayi} besin | {t['lisans']} | {t['atif']} |")
    s += [
        "",
        "Lisans notu (iç): BLS 4.0'ın yeniden dağıtımı için Max Rubner-Institut'tan yazılı teyit, "
        "herkese açık yayından önce alınacak (`docs/VERI.md`).",
        "",
        "## Kurum şartnameleri (standart yemekler)",
        "",
        "| Belge | Kurum | İl | Yıl | Porsiyon | Kopya grubu | Yemek | Bağlantı |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in v["sartnameler"]:
        s.append(
            f"| `{r['kod']}` | {r['kurum']} | {r['il']} | {r['yil']} | {r['porsiyon']} | "
            f"{r['kopya_grubu'] or '—'} | {r['yemek_sayisi']} | [belge]({r['baglanti']}) |"
        )
    if v["kopya_gruplari"]:
        s += ["", "Kopya grupları aynı şablondan türeyen belgelerdir; bir yemekte tek kaynak sayılır."]
        for ad, g in v["kopya_gruplari"].items():
            s.append(f"- **{ad}:** {g}")
    if v["literatur"]:
        s += [
            "",
            "## Türk literatürü (makalelerdeki laboratuvar analizleri)",
            "",
            "Seçim ve hesap kuralları: `docs/LITERATUR.md`. Lisans sütunu makalenin kendi yayın sayfasında "
            "yazandır; «belirtilmemiş» olanlar yeniden kullanım izni açısından belirsizdir.",
            "",
            "| Makale | Bu veritabanındaki besin | Lisans |",
            "|---|---|---|",
        ]
        for r in v["literatur"]:
            atif = f"[{r['atif']}]({r['baglanti']})" if r["baglanti"] else r["atif"]
            s.append(f"| {atif} | {'; '.join(r['besinler'])} | {r['lisans']} |")
    s += ["", "## Yöntem kaynakları", ""]
    for y in v["yontem"]:
        s.append(f"- **{y['konu']}:** {y['atif']} Kullanım: {y['kullanim']}")
    s.append("")
    CIKTI_MD.write_text("\n".join(s), encoding="utf-8")


if __name__ == "__main__":
    main()
