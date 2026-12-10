"""Türkçe besin adlarını sözlüğe ve genel kurallara göre denetler.
Kullanım: python ceviri_kontrol.py   ->  cikti/ceviri_sorunlari.csv
Çıkış kodu: sorun varsa 1 (CI'da kullanılabilir)."""
import json, re, sys
from pathlib import Path
import pandas as pd

KOK = Path(__file__).resolve().parent
soz = json.loads((KOK / "config/ceviri_sozlugu.json").read_text(encoding="utf-8"))
d = pd.read_csv(KOK / "cikti/temel_besinler_tr.csv", dtype=str, keep_default_na=False)
v = d[d["gizli"].str.lower() != "true"].copy()
MAKS = 70
sorunlar = []

def ekle(i, r, neden):
    sorunlar.append({"satir": i, "kaynak": r.kaynak, "kaynak_id": r.kaynak_id, "ad_en": r.ad_en,
                     "ad_de": r.ad_de, "ad_tr": r.ad_tr, "neden": neden})

for i, r in v.iterrows():
    tr = r.ad_tr.lower()
    if not tr.strip():
        ekle(i, r, "boş"); continue
    if tr == r.ad_en.lower():
        ekle(i, r, "çevrilmemiş")
    if len(r.ad_tr) > MAKS:
        ekle(i, r, f"uzun ({len(r.ad_tr)})")
    for s in soz["silinecek_ifadeler"]:
        if s.lower() in tr:
            ekle(i, r, f"silinecek ifade: {s}")
    for t in soz["terimler"]:
        en_es = bool(re.search(t["en"], r.ad_en, re.I)) if t.get("en") else False
        de_es = bool(re.search(t["de"], r.ad_de, re.I)) if t.get("de") and r.ad_de else False
        if not (en_es or de_es):
            continue
        if t["tr"].lower() not in tr:
            ekle(i, r, f"eksik terim: '{t['tr']}'")
        for y in t.get("yasak", []):
            if y.lower() in tr:
                ekle(i, r, f"yasak terim: '{y}'")

ayni = v[v.duplicated(["kaynak", "ad_tr"], keep=False)]
for i, r in ayni.iterrows():
    ekle(i, r, "aynı kaynakta aynı ad")

s = pd.DataFrame(sorunlar)
s.to_csv(KOK / "cikti/ceviri_sorunlari.csv", index=False, encoding="utf-8-sig")
if len(s):
    print(f"{s['satir'].nunique()} kayıtta {len(s)} sorun")
    print(s["neden"].str.replace(r"\(\d+\)", "", regex=True).value_counts().to_string())
    sys.exit(1)
print("sorun yok")
