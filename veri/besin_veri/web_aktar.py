"""
Temiz tabloyu arayüzün okuyacağı JSON'a çevirir.
Girdi: cikti/temel_besinler_tr.csv varsa onu (Türkçe adlı), yoksa cikti/temel_besinler.csv
Çıktı: ../web/besinler.json  (gizli kayıtlar hariç)
Kullanım: python web_aktar.py
"""
import json
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent
GRUP = {"TAHIL": "tahil", "BAKLAGIL": "baklagil", "ET": "et", "SUT": "sut", "SEBZE": "sebze", "MEYVE": "meyve",
        "YAG": "yag", "KURUYEMIS": "kuruyemis", "SEKER": "seker", "ICECEK": "icecek", "BAHARAT": "baharat"}


def metin(x):
    return x if isinstance(x, str) else ""


def main():
    girdi = KOK / "cikti" / "temel_besinler_tr.csv"
    if not girdi.exists():
        girdi = KOK / "cikti" / "temel_besinler.csv"
    d = pd.read_csv(girdi)
    ogeler = [o["kod"] for o in json.loads((KOK / "config" / "besin_ogeleri.json").read_text(encoding="utf-8"))["ogeler"]]

    cekirdek_ids: set[str] = set()
    for onay_dosyasi in ("cekirdek_aday.csv", "kontrol_listesi.csv"):
        yol = KOK / "cikti" / onay_dosyasi
        if yol.exists():
            kdf = pd.read_csv(yol, dtype=str, keep_default_na=False)
            if "onay" not in kdf.columns:
                continue
            onayli = kdf[kdf["onay"].str.strip().str.lower() == "evet"]
            if "besin_id" in kdf.columns:
                cekirdek_ids.update(r.besin_id.strip() for r in onayli.itertuples(index=False) if r.besin_id.strip())
            elif {"kaynak", "kaynak_id"}.issubset(kdf.columns):
                cekirdek_ids.update(f"{r.kaynak}:{r.kaynak_id}" for r in onayli.itertuples(index=False))

    rows = []
    enerjisiz = 0
    for r in d[~d["gizli"]].itertuples(index=False):
        if pd.isna(r.enerji_kcal):
            enerjisiz += 1
            continue
        kayit_id = f"{r.kaynak}:{r.kaynak_id}"
        kayit = {
            "id": kayit_id, "kaynak": r.kaynak,
            "ad_tr": metin(r.ad_tr), "ad_en": r.ad_en, "ad_de": metin(r.ad_de),
            "grup": GRUP[r.grup], "alt_grup": r.alt_grup, "durum": r.durum,
            "koken": metin(r.veri_kokeni), "kh_yontem": metin(r.karbonhidrat_yontemi),
            "d": [None if pd.isna(getattr(r, k)) else round(float(getattr(r, k)), 3) for k in ogeler],
        }
        if kayit_id in cekirdek_ids:
            kayit["cekirdek"] = True
        rows.append(kayit)
    out = {"girdi": girdi.name, "ogeler": ogeler, "birim": "100 g yenilebilir kısım", "besinler": rows}
    hedef = KOK.parent / "web" / "besinler.json"
    hedef.parent.mkdir(exist_ok=True)
    hedef.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Enerji değeri boş olduğu için çıkarılan kayıt: {enerjisiz}")
    print(f"Çekirdek (onay='evet') kayıt: {len(cekirdek_ids)}")
    print(f"{len(rows)} besin -> {hedef}  (Türkçe adı olan: {sum(1 for x in rows if x['ad_tr'])})")


if __name__ == "__main__":
    main()
