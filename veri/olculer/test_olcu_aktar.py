"""olcu_aktar.py çıktısı (veri/web/olculer.json) için testler."""
import json
from pathlib import Path

from olcu_aktar import HACIM_DESENI, NITELIK_TR, dogal_birim_etiketi

KOK = Path(__file__).resolve().parent
OLCU = json.loads((KOK.parent / "web" / "olculer.json").read_text(encoding="utf-8"))
BESIN = {x["id"]: x for x in json.loads((KOK.parent / "web" / "besinler.json").read_text(encoding="utf-8"))["besinler"]}
ESLESME = json.loads((KOK / "bls_usda_olcu_eslesme.json").read_text(encoding="utf-8"))["eslesmeler"]


def _g(besin_id, ad):
    return next(o["g"] for o in OLCU["olculer"][besin_id] if o["ad"] == ad)


def test_her_olcu_bilinen_besine_ait_ve_kaynakli():
    for bid, liste in OLCU["olculer"].items():
        assert bid in BESIN, bid
        for o in liste:
            assert o["g"] > 0 and o["kaynak"], (bid, o)


def test_turk_olcu_hacimleri():
    ml = {o["kod"]: o["ml"] for o in OLCU["turk_olculeri"]}
    assert ml["su_bardagi"] == 200 and ml["yemek_kasigi"] == 15 and ml["cay_kasigi"] == 5


def test_bilinen_degerler():
    # USDA: 1 cup = 185 g pirinç -> 0,78 g/ml × 200 ml ≈ 156 g
    assert _g("USDA_SR:168877", "1 su bardağı") == 156
    # 1 tbsp zeytinyağı = 13,5 g -> 15 ml'de ≈ 14 g
    assert _g("USDA_SR:171413", "1 yemek kaşığı") == 14


def test_yogunluk_makul():
    # Su bardağı ölçüsü 200 ml × 0,03–2,0 g/ml aralığında olmalı
    for liste in OLCU["olculer"].values():
        for o in liste:
            if o["ad"].startswith("1 su bardağı"):
                assert 6 <= o["g"] <= 400, o


def test_bls_odunc_olculer_kaynagi_belirtir():
    for e in ESLESME:
        assert e["bls_id"] in OLCU["olculer"], e
        for o in OLCU["olculer"][e["bls_id"]]:
            assert o["kaynak"].startswith("benzer USDA besininden"), o
        assert OLCU["olculer"][e["bls_id"]] and e["usda_id"].startswith("USDA_SR:")


def test_desenler():
    m = HACIM_DESENI.match("cup, chopped")
    assert m and m.group(1) == "cup" and NITELIK_TR[m.group(2).strip()] == "doğranmış"
    assert dogal_birim_etiketi("medium") is not None
    assert dogal_birim_etiketi("package") is None
