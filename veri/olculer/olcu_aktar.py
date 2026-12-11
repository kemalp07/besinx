"""
USDA SR Legacy porsiyon ağırlıklarından (ham/food_portion.csv) besin başına Türk ölçüleri üretir.

Mantık (Kemal ile, 10.12.2026):
  - USDA her ölçünün TARTILMIŞ gramını verir ("1 cup = 185 g"). Cup, tbsp, tsp, fl oz bilinen hacimler
    olduğu için bu gram o besinin yoğunluğunu verir (g/ml). Yoğunluk x Türk ölçüsünün hacmi
    (turk_olculeri.json) = Türk ölçüsünün gramı.
  - "Doğranmış", "rendelenmiş" gibi nitelikler yoğunluğu değiştirir; korunur ("1 su bardağı (doğranmış)").
  - Doğal birimler (orta boy, dilim, diş, demet, yaprak...) gramıyla doğrudan alınır.
  - oz ve lb zaten ağırlıktır; kutu, kavanoz, paket, porsiyon (serving/NLEA) Amerikan ambalaj ve
    porsiyon ölçüleridir: alınmaz.
  - Kaşık ölçüleri USDA'nın kendi tbsp/tsp satırından; yoksa ve besin kaşıkla ölçülen bir gruptaysa
    (yağ, şeker, baharat, süt, tahıl, kuruyemiş) bardak yoğunluğundan.
  - Küp inç (cubic inch) katı bir parçanın ağırlığıdır, yığın yoğunluğu değildir: bardağa çevrilmez.
  - Yoğunluk 0,03–2,0 g/ml dışındaysa ölçü üretilmez, rapora yazılır.

Girdi : ham/food_portion.csv (USDA FoodData Central SR Legacy, CC0), turk_olculeri.json,
        ../web/besinler.json
Çıktı : ../web/olculer.json, cikti/olcu_raporu.csv
Kullanım: python olcu_aktar.py
"""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parent
PORSIYON_CSV = KOK / "ham" / "food_portion.csv"
TURK_OLCULERI = KOK / "turk_olculeri.json"
BESINLER_JSON = KOK.parent / "web" / "besinler.json"
CIKTI_JSON = KOK.parent / "web" / "olculer.json"
RAPOR_CSV = KOK / "cikti" / "olcu_raporu.csv"
ESLESME_JSON = KOK / "bls_usda_olcu_eslesme.json"

# ABD hacim birimleri (ml)
HACIM_ML = {
    "cup": 236.5882, "cups": 236.5882,
    "tbsp": 14.7868, "tablespoon": 14.7868, "tablespoons": 14.7868,
    "tsp": 4.92892, "teaspoon": 4.92892, "teaspoons": 4.92892,
    "fl oz": 29.5735, "quart": 946.353, "quarts": 946.353, "pint": 473.176, "pints": 473.176,
    "liter": 1000.0, "liters": 1000.0, "ml": 1.0,
}
KASIK_BIRIMLERI = {"tbsp", "tablespoon", "tablespoons", "tsp", "teaspoon", "teaspoons"}
HACIM_DESENI = re.compile(
    r"^(fl oz|cups?|tbsp|tablespoons?|tsp|teaspoons?|quarts?|pints?|liters?|ml)\b[\s,]*(.*)$"
)
KASIKLA_OLCULEN_GRUPLAR = {"yag", "seker", "baharat", "sut", "tahil", "kuruyemis"}
YOGUNLUK_ARALIGI = (0.03, 2.0)

# Hacim niteliği -> Türkçe (boş = niteliksiz). Listede olmayan nitelik alınmaz.
NITELIK_TR = {
    "": "", "(8 fl oz)": "", "8 fl oz": "", "(4 fl oz)": "", "(1 nlea serving)": "", "(1 serving)": "",
    "chopped": "doğranmış", "chopped or diced": "doğranmış", "diced": "küp doğranmış", "cubes": "küp doğranmış",
    "sliced": "dilimlenmiş", "slices": "dilimlenmiş", "shredded": "rendelenmiş", "grated": "rendelenmiş",
    "mashed": "ezilmiş", "crushed": "ezilmiş", "halves": "ikiye bölünmüş", "whole": "bütün", "ground": "öğütülmüş",
    "pieces": "parça", "(1\" pieces)": "parça", "pitted": "çekirdeksiz", "packed": "bastırılmış",
    "(not packed)": "bastırılmamış", "not packed": "bastırılmamış", "drained": "süzülmüş",
    "kernels": "tane", "whole kernels": "tane", "leaves": "yaprak", "cooked": "pişmiş",
    "thawed": "çözülmüş", "unthawed": "donmuş", "sections, with juice": "dilim, suyuyla",
    "sifted": "elenmiş", "unsifted": "elenmemiş", "melted": "eritilmiş", "crumbled": "ufalanmış",
    "pureed": "püre", "penne": "penne", "shells": "kabuk makarna", "rotini": "burgu makarna",
    "farfalle": "kelebek makarna", "elbows": "dirsek makarna", "lasagne": "lazanya", "spaghetti": "spagetti",
}
# Bardak yoğunluğundan kaşık türetilirken yalnız bu nitelikler (dökülebilir, ince taneli hâller)
KASIGA_UYGUN_NITELIK = {"", "rendelenmiş", "öğütülmüş", "elenmiş", "elenmemiş", "eritilmiş", "püre"}

BOY_TR = {"large": "büyük", "medium": "orta", "small": "küçük"}
BIRIM_TR = {
    "slice": "dilim", "slices": "dilim", "piece": "parça", "pieces": "parça", "fruit": "adet",
    "leaf": "yaprak", "head": "baş", "stalk": "sap", "ear": "koçan", "wedge": "dilim (kama)",
    "clove": "diş", "sprig": "dal", "bunch": "demet", "olive": "adet", "egg": "adet", "cookie": "adet",
    "cracker": "adet", "fillet": "fileto", "filet": "fileto", "steak": "biftek", "chop": "pirzola",
    "breast": "göğüs", "thigh": "üst but", "drumstick": "baget", "wing": "kanat", "link": "adet",
    "patty": "köfte", "muffin": "adet", "biscuit": "adet", "doughnut": "adet", "bar": "adet",
    "unit": "adet", "item": "adet", "each": "adet",
}
DISLANAN = re.compile(r"\b(roll|yields?|yield|refuse|package|can|jar|bottle|container|box|bag|packet|"
                      r"scoop|serving|nlea|pizza|sandwich|pie|cake|oz|lb)\b")


def sayi(s: str) -> float | None:
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def gram_metni(g: float) -> float:
    return round(g) if g >= 10 else round(g, 1)


def dogal_birim_etiketi(modifier: str) -> str | None:
    m = modifier.lower().split("(")[0]
    if DISLANAN.search(modifier.lower()):
        return None
    kelimeler = re.findall(r"[a-z]+", m)
    if not kelimeler:
        return None
    boy = birim = None
    for k in kelimeler:
        if k in BOY_TR and boy is None:
            boy = BOY_TR[k]
        elif k in BIRIM_TR and birim is None:
            birim = BIRIM_TR[k]
    if "extra" in kelimeler or "jumbo" in kelimeler:
        boy = "çok büyük" if boy == "büyük" or "jumbo" in kelimeler else boy
    if birim is None and boy is None:
        return None
    if birim is None:
        return f"1 {boy} boy"
    return f"1 {boy} {birim}" if boy else f"1 {birim}"


def main():
    turk = json.loads(TURK_OLCULERI.read_text(encoding="utf-8"))["olculer"]
    turk_kod = {o["kod"]: o for o in turk}
    besinler = json.loads(BESINLER_JSON.read_text(encoding="utf-8"))["besinler"]
    sr_besin = {x["id"].split(":")[1]: x for x in besinler if x["kaynak"] == "USDA_SR"}

    satirlar = defaultdict(list)
    with open(PORSIYON_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["fdc_id"] in sr_besin:
                satirlar[r["fdc_id"]].append(r)

    cikti: dict[str, list[dict]] = {}
    rapor: list[dict] = []
    for fdc, rs in satirlar.items():
        besin = sr_besin[fdc]
        rs = sorted(rs, key=lambda r: int(r["seq_num"] or 0))
        buyuk_hacim: dict[str, tuple[float, dict]] = {}   # nitelik_tr -> (yoğunluk, satır)
        kasik_hacim: dict[str, tuple[float, dict]] = {}
        dogal: dict[str, tuple[float, dict]] = {}
        for r in rs:
            miktar, gram = sayi(r["amount"]), sayi(r["gram_weight"])
            if not miktar or not gram or miktar <= 0 or gram <= 0:
                continue
            mod = r["modifier"].strip()
            hm = HACIM_DESENI.match(mod.lower())
            if hm:
                birim, nitelik = hm.group(1), hm.group(2).strip()
                if "cubic" in nitelik:
                    continue
                if nitelik not in NITELIK_TR:
                    rapor.append({"besin_id": besin["id"], "ad": besin["ad_tr"], "usda": f"{r['amount']} {mod} = {r['gram_weight']} g",
                                  "durum": "alınmadı", "neden": f"bilinmeyen nitelik: {nitelik}"})
                    continue
                yog = gram / (miktar * HACIM_ML[birim])
                if not (YOGUNLUK_ARALIGI[0] <= yog <= YOGUNLUK_ARALIGI[1]):
                    rapor.append({"besin_id": besin["id"], "ad": besin["ad_tr"], "usda": f"{r['amount']} {mod} = {r['gram_weight']} g",
                                  "durum": "alınmadı", "neden": f"yoğunluk {yog:.2f} g/ml aralık dışı"})
                    continue
                hedef = kasik_hacim if birim in KASIK_BIRIMLERI else buyuk_hacim
                hedef.setdefault(NITELIK_TR[nitelik], (yog, r))
                continue
            etiket = dogal_birim_etiketi(mod)
            if etiket:
                dogal.setdefault(etiket, (gram / miktar, r))

        olculer: list[dict] = []

        def ekle(ad: str, g: float, r: dict, hesap: str):
            olculer.append({"ad": ad, "g": gram_metni(g),
                            "kaynak": f"USDA SR {fdc}: {r['amount']} {r['modifier'].strip()} = {r['gram_weight']} g{hesap}"})

        for nitelik, (yog, r) in buyuk_hacim.items():
            ek = f" ({nitelik})" if nitelik else ""
            for kod in ("su_bardagi", "cay_bardagi"):
                o = turk_kod[kod]
                ekle(f"1 {o['ad']}{ek}", yog * o["ml"], r, f"; {yog:.2f} g/ml × {o['ml']} ml")
        kasik_kaynagi = kasik_hacim or (
            {n: v for n, v in buyuk_hacim.items() if n in KASIGA_UYGUN_NITELIK}
            if besin["grup"] in KASIKLA_OLCULEN_GRUPLAR else {}
        )
        for nitelik, (yog, r) in kasik_kaynagi.items():
            ek = f" ({nitelik})" if nitelik else ""
            for kod in ("yemek_kasigi", "tatli_kasigi", "cay_kasigi"):
                o = turk_kod[kod]
                ekle(f"1 {o['ad']}{ek}", yog * o["ml"], r, f"; {yog:.2f} g/ml × {o['ml']} ml")
        for etiket, (g, r) in dogal.items():
            ekle(etiket, g, r, "" if float(r["amount"]) == 1 else f"; {r['amount'].replace('.', ',')} adetten hesaplandı")

        if olculer:
            cikti[besin["id"]] = olculer
            for o in olculer:
                rapor.append({"besin_id": besin["id"], "ad": besin["ad_tr"], "usda": o["kaynak"],
                              "durum": "alındı", "neden": o["ad"] + f" = {o['g']} g"})

    # BLS çekirdek besinleri: elle kontrol edilmiş benzer USDA besininden ölçü ödünç al.
    tum = {x["id"]: x for x in besinler}
    eslesmeler = json.loads(ESLESME_JSON.read_text(encoding="utf-8"))["eslesmeler"]
    n_odunc = 0
    for e in eslesmeler:
        bls_id, usda_id = e["bls_id"], e["usda_id"]
        if bls_id not in tum or usda_id not in cikti or bls_id in cikti:
            continue
        usda_ad = tum[usda_id]["ad_en"]
        cikti[bls_id] = [{**o, "kaynak": f"benzer USDA besininden ({usda_ad}); {o['kaynak']}"} for o in cikti[usda_id]]
        n_odunc += 1
        rapor.append({"besin_id": bls_id, "ad": tum[bls_id]["ad_tr"], "usda": usda_id,
                      "durum": "ödünç", "neden": f"{len(cikti[bls_id])} ölçü, {usda_ad}"})

    CIKTI_JSON.write_text(json.dumps({
        "aciklama": "Besin başına ev ölçüleri. Gram, 100 g yenilebilir kısım tablosuyla aynı yenilebilir kısımdır.",
        "turk_olculeri": turk,
        "kaynak": "USDA FoodData Central, SR Legacy (2018), food_portion.csv (CC0)",
        "olculer": cikti,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    RAPOR_CSV.parent.mkdir(exist_ok=True)
    with open(RAPOR_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["besin_id", "ad", "usda", "durum", "neden"], lineterminator="\n")
        w.writeheader()
        w.writerows(rapor)

    n_olcu = sum(len(v) for v in cikti.values())
    n_sr = sum(1 for k in cikti if k.startswith("USDA_SR:"))
    print(f"Ölçüsü olan besin: {n_sr} / {len(sr_besin)} USDA SR, {len(cikti) - n_sr} BLS | toplam ölçü: {n_olcu}")
    print(f"BLS çekirdek besinine ödünç verilen: {n_odunc} / {len(eslesmeler)} eşleşme")
    print(f"Alınmayan USDA satırı (rapor): {sum(1 for r in rapor if r['durum'] == 'alınmadı')}")
    print(f"  -> {CIKTI_JSON}\n  -> {RAPOR_CSV}")


if __name__ == "__main__":
    main()
