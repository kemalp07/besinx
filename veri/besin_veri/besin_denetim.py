"""
Besin bileşim verisinin (veri/web/besinler.json) besin besin denetimi.

Değer DEĞİŞTİRMEZ; yalnız kontrol eder ve raporlar. Enerji her kaynağın kendi hesabıdır
(docs/VERI.md): burada yalnız tutarlılık için yaklaşık yeniden hesaplanır.

Ölçütler:
  E  Enerji-makro tutarlılığı. Yaklaşık enerji: BLS 4P + 9Y + 4K + 2Lif (AB etiket katsayıları,
     K = kullanılabilir karbonhidrat); USDA 4P + 9Y + 4(K + Lif) (karbonhidrat farktan, lif dahil).
     Fark ≤ 25 kcal ya da ≤ %15 ise uyumlu. Değilse ve bilinen bir nedeni varsa "açıklandı":
       alkol (tabloda alkol sütunu yok, 7 kcal/g), organik asit (sitrik, laktik, asetik, sirke, ~3 kcal/g),
       şeker alkolü / tatlandırıcı (2,4 kcal/g ya da 0), yüksek lif ve kepek-kakao-baharat (USDA bu
       besinlerde 4/9/4 yerine düşük özel Atwater katsayıları kullanır), lesitin / fosfolipit.
  T  Ana bileşim toplamı: su + protein + yağ + karbonhidrat + lif ≤ 105 g / 100 g.
  N  Negatif değer yok.
  A  Alt bileşenler: doymuş + tekli + çoklu yağ asidi ≤ yağ + 0,5 g; şeker ≤ karbonhidrat + 1 g.
  R  Fizyolojik aralık: enerji ≤ 902 kcal; protein, yağ, karbonhidrat, su ≤ 100 g; sodyum ≤ 40.000 mg.
  M  Temel değer (enerji, protein, yağ, karbonhidrat) boş değil.
  D  Ad: Türkçe ad var; aynı kaynakta aynı Türkçe ada sahip farklı besin yok.

Çıktılar: cikti/besin_denetim.csv (yalnız bulgusu olanlar), docs/BESIN_DENETIMI.md (özet).
Kullanım: python besin_denetim.py
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parent
BESINLER_JSON = KOK.parent / "web" / "besinler.json"
CIKTI_CSV = KOK / "cikti" / "besin_denetim.csv"
RAPOR_MD = KOK.parent.parent / "docs" / "BESIN_DENETIMI.md"

ENERJI_MUTLAK = 25.0
ENERJI_ORAN = 0.15

NEDEN_DESENLERI = [
    ("alkol", r"alkol|likör|liqueur|şarap|wine|wein|bira|beer|bier|sake|rakı|viski|whisk|votka|vodka|"
              r"rom\b|rum\b|cin\b|gin\b|brandy|konyak|kokteyl|daiquiri|martini|punch|özüt|extract"),
    ("organik asit", r"asit|acid|säure|sirke|vinegar|essig|limon suyu|lemon juice|lime juice|zitronensaft|limettensaft"),
    ("şeker alkolü / tatlandırıcı", r"ksilitol|sorbitol|mannitol|maltitol|isomalt|eritritol|stevia|"
              r"aspartam|sakarin|sukraloz|şekersiz|sugar.?free|zuckerfrei|düşük kalorili|low calorie|"
              r"diyet|diet|light|tatlandırıcı|sweetener"),
    ("lif / özel Atwater katsayısı", r"kepek|bran|kakao|cocoa|kakao|keçiboynuzu|carob|baharat|spice|"
              r"gewürz|tohum|seed|çikolata|chocolate|kabuk|psyllium|lif|fiber|fibre"),
    ("lesitin / fosfolipit", r"lesitin|lecithin"),
]


def _v(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def yukle():
    b = json.loads(BESINLER_JSON.read_text(encoding="utf-8"))
    return b["ogeler"], b["besinler"]


def yaklasik_enerji(x: dict, g) -> float | None:
    P, Y, K, L = g("protein_g"), g("yag_g"), g("karbonhidrat_g"), g("lif_g")
    if None in (P, Y, K):
        return None
    L = L or 0.0
    if x["kaynak"] == "BLS_4_0":
        return 4 * P + 9 * Y + 4 * K + 2 * L
    if x["kh_yontem"] == "farktan, lif dahil":
        return 4 * P + 9 * Y + 4 * K
    return 4 * P + 9 * Y + 4 * (K + L)


def enerji_nedeni(x: dict, g, fark: float = 0.0) -> str:
    if x["kaynak"] != "BLS_4_0" and fark < 0 and x["grup"] in ("sebze", "meyve", "baharat"):
        # USDA sebze, meyve ve baharatta 4/9/4 yerine düşük özel Atwater katsayıları kullanır
        return "lif / özel Atwater katsayısı"
    ad = " ".join([x.get("ad_tr", ""), x.get("ad_en", ""), x.get("ad_de", "")]).lower()
    for neden, desen in NEDEN_DESENLERI:
        if re.search(desen, ad):
            return neden
    lif = g("lif_g")
    if lif is not None and lif >= 15:
        return "lif / özel Atwater katsayısı"
    return ""


def denetle(ogeler: list[str], besinler: list[dict]) -> list[dict]:
    i = {k: n for n, k in enumerate(ogeler)}
    tr_ad_sayaci = Counter((x["kaynak"], x["ad_tr"].strip().lower()) for x in besinler if x["ad_tr"].strip())
    satirlar = []
    for x in besinler:
        def g(k, _x=x):
            return _x["d"][i[k]] if k in i else None

        bulgular: list[tuple[str, str, str]] = []  # (ölçüt, sınıf, açıklama) sınıf: sorun | aciklandi | bilgi

        # M temel değerler
        bos = [k for k in ("enerji_kcal", "protein_g", "yag_g", "karbonhidrat_g") if g(k) is None]
        if bos:
            katki = x["grup"] == "baharat" or re.search(r"tuz|salt|glutamat|\(e \d", x["ad_tr"].lower())
            bulgular.append(("M", "aciklandi" if katki else "sorun", "boş temel değer: " + ", ".join(bos)
                             + ("; neden: tuz / katkı maddesi, kaynak mantıksal sıfırı boş bırakmış" if katki else "")))

        # N negatif
        neg = [k for k in ogeler if g(k) is not None and g(k) < 0]
        if neg:
            bulgular.append(("N", "sorun", "negatif: " + ", ".join(neg)))

        # E enerji
        E = g("enerji_kcal")
        h = yaklasik_enerji(x, g)
        if E is not None and h is not None:
            fark = E - h
            if abs(fark) > ENERJI_MUTLAK and abs(fark) > ENERJI_ORAN * max(E, h):
                neden = enerji_nedeni(x, g, fark)
                metin = f"enerji {E:.0f} kcal, makrolardan hesaplanan yaklaşık {h:.0f} kcal (fark {fark:+.0f})"
                if neden:
                    bulgular.append(("E", "aciklandi", f"{metin}; neden: {neden}"))
                else:
                    bulgular.append(("E", "sorun", metin))

        # T toplam
        parca = [g(k) for k in ("su_g", "protein_g", "yag_g", "karbonhidrat_g")]
        if None not in parca:
            toplam = sum(parca) + (g("lif_g") or 0.0)
            if toplam > 105:
                bulgular.append(("T", "sorun", f"su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da {_v(toplam)} g"))

        # A alt bileşenler
        Y = g("yag_g")
        ya = [g(k) for k in ("doymus_yag_g", "tekli_doymamis_g", "coklu_doymamis_g")]
        if Y is not None and None not in ya and sum(ya) > Y + 0.5:
            bulgular.append(("A", "sorun", f"yağ asitleri toplamı ({_v(sum(ya))} g) toplam yağdan ({_v(Y)} g) fazla"))
        K, S = g("karbonhidrat_g"), g("seker_g")
        if K is not None and S is not None and S > K + 1.0:
            neden = "USDA karbonhidratı farktan hesaplıyor, lif çıkarılınca şekerin altına düşebiliyor" \
                if x["kaynak"] != "BLS_4_0" else ""
            bulgular.append(("A", "aciklandi" if neden else "sorun",
                             f"şeker {S:.1f} g > karbonhidrat {K:.1f} g" + (f"; {neden}" if neden else "")))

        # R aralık
        sinirlar = {"enerji_kcal": 902, "protein_g": 100, "yag_g": 100, "karbonhidrat_g": 100,
                    "su_g": 100, "sodyum_mg": 40000}
        asan = [f"{k} {g(k)}" for k, s in sinirlar.items() if g(k) is not None and g(k) > s + 0.5]
        if asan:
            yuvarlama = all(a.startswith("su_g") for a in asan) and g("su_g") <= 101
            bulgular.append(("R", "aciklandi" if yuvarlama else "sorun", "aralık dışı: " + ", ".join(asan)
                             + ("; neden: kaynakta yuvarlama (yoğunluk ~1, su 100 g'ı ≤ %1 aşıyor)" if yuvarlama else "")))

        # D ad
        if not x["ad_tr"].strip():
            bulgular.append(("D", "sorun", "Türkçe ad yok"))
        elif tr_ad_sayaci[(x["kaynak"], x["ad_tr"].strip().lower())] > 1:
            bulgular.append(("D", "bilgi", "aynı kaynakta aynı Türkçe adlı başka besin var"))

        if bulgular:
            sinif = "sorun" if any(b[1] == "sorun" for b in bulgular) else \
                "aciklandi" if any(b[1] == "aciklandi" for b in bulgular) else "bilgi"
            satirlar.append({
                "id": x["id"], "kaynak": x["kaynak"], "grup": x["grup"], "ad_tr": x["ad_tr"],
                "ad_en": x["ad_en"], "sinif": sinif,
                "olcutler": ",".join(sorted({b[0] for b in bulgular})),
                "bulgular": " | ".join(f"{b[0]}: {b[2]}" for b in bulgular),
            })
    return satirlar


def bos_oranlari(ogeler, besinler):
    sonuc = {}
    for n, k in enumerate(ogeler):
        sonuc[k] = sum(1 for x in besinler if x["d"][n] is None) / len(besinler)
    return sonuc


def main():
    ogeler, besinler = yukle()
    satirlar = denetle(ogeler, besinler)
    CIKTI_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(CIKTI_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()) if satirlar else ["id"], lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(satirlar, key=lambda s: ({"sorun": 0, "aciklandi": 1, "bilgi": 2}[s["sinif"]], s["id"])))

    n = len(besinler)
    sinif_say = Counter(s["sinif"] for s in satirlar)
    temiz = n - len(satirlar)
    olcut_sorun = Counter(o for s in satirlar if s["sinif"] == "sorun"
                          for o in set(re.findall(r"(?:^|\| )([A-Z]): ", s["bulgular"]))
                          if f"{o}: " in s["bulgular"])
    kaynak_say = Counter(x["kaynak"] for x in besinler)
    kaynak_sorun = Counter(s["kaynak"] for s in satirlar if s["sinif"] == "sorun")
    bos = bos_oranlari(ogeler, besinler)
    sorunlar = [s for s in satirlar if s["sinif"] == "sorun"]
    aciklanan = Counter()
    for s in satirlar:
        for m in re.finditer(r"neden: ([^|]+)", s["bulgular"]):
            aciklanan[m.group(1).strip()] += 1

    md = [
        "# Besin verisi denetimi",
        "",
        f"`veri/besin_veri/besin_denetim.py` üretir. {n:,} besin tek tek kontrol edildi. "
        "Değer değiştirilmez; yalnız raporlanır. Ölçütler betiğin başında yazılı.".replace(",", "."),
        "",
        "## Sonuç",
        "",
        "| Sınıf | Besin | Anlamı |",
        "|---|---:|---|",
        f"| Temiz | {temiz:,} | Hiçbir ölçütte bulgu yok |".replace(",", "."),
        f"| Açıklandı | {sinif_say['aciklandi']:,} | Tutarsızlık var ama bilinen bir nedeni var (alkol, organik asit, tatlandırıcı, yüksek lif...) |".replace(",", "."),
        f"| Bilgi | {sinif_say['bilgi']:,} | Hata değil: aynı kaynakta aynı Türkçe adlı başka besin var |".replace(",", "."),
        f"| Sorun | {sinif_say['sorun']:,} | Bakılması gereken |".replace(",", "."),
        "",
        "## Kaynağa göre sorun",
        "",
        "| Kaynak | Besin | Sorun | Oran |",
        "|---|---:|---:|---:|",
    ]
    for k in ("BLS_4_0", "USDA_FOUNDATION", "USDA_SR"):
        md.append(f"| {k} | {kaynak_say[k]:,} | {kaynak_sorun[k]} | %{100 * kaynak_sorun[k] / kaynak_say[k]:.1f} |".replace(",", "."))
    md += ["", "## Açıklanan enerji farklarının nedenleri", ""]
    for k, v in aciklanan.most_common():
        md.append(f"- {k}: {v}")
    md += ["", "## Sorunlu besinler", "", "| Kaynak | Ad | Bulgu |", "|---|---|---|"]
    for s in sorted(sorunlar, key=lambda s: (s["kaynak"], s["ad_tr"])):
        md.append(f"| {s['kaynak']} | {s['ad_tr'] or s['ad_en']} | {s['bulgular']} |")
    md += ["", "## Boş değer oranı (besin ögesi başına)", "", "Boş = ölçülmemiş; sıfır değildir. Arayüzde «veri yok».", "",
           "| Öge | Boş |", "|---|---:|"]
    for k, v in sorted(bos.items(), key=lambda kv: -kv[1]):
        md.append(f"| {k} | %{100 * v:.1f} |")
    RAPOR_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Besin denetimi: {n} besin | temiz={temiz} açıklandı={sinif_say['aciklandi']} "
          f"bilgi={sinif_say['bilgi']} sorun={sinif_say['sorun']}")
    print(f"  -> {CIKTI_CSV}\n  -> {RAPOR_MD}")


if __name__ == "__main__":
    main()
