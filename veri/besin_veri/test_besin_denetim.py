"""besin_denetim.py ve web_aktar.py'nin denetim notları için testler."""
import json
from pathlib import Path

from besin_denetim import denetle

WEB = Path(__file__).resolve().parent.parent / "web" / "besinler.json"


def _veri():
    b = json.loads(WEB.read_text(encoding="utf-8"))
    return b["ogeler"], b["besinler"]


def test_eksi_deger_yok():
    ogeler, besinler = _veri()
    for x in besinler:
        for k, v in zip(ogeler, x["d"]):
            assert v is None or v >= 0, (x["id"], k, v)


def test_sorunlu_her_besinde_not_var():
    ogeler, besinler = _veri()
    sorunlu = {s["id"] for s in denetle(ogeler, besinler) if s["sinif"] == "sorun"}
    notlu = {x["id"] for x in besinler if x.get("tutarsizlik")}
    assert sorunlu == notlu


def test_enerji_kurali_ornekler():
    ogeler = ["enerji_kcal", "su_g", "protein_g", "yag_g", "karbonhidrat_g", "lif_g"]

    def besin(ad, kaynak, grup, d):
        return {"id": ad, "kaynak": kaynak, "grup": grup, "ad_tr": ad, "ad_en": "", "ad_de": "",
                "kh_yontem": "kullanılabilir", "d": d}

    # tutarlı: 4*20 + 9*10 = 170
    assert not denetle(ogeler, [besin("et", "BLS_4_0", "et", [170, 69, 20, 10, 0, 0])])
    # alkol: enerji makrolardan çok yüksek, açıklanır
    s = denetle(ogeler, [besin("Rakı", "BLS_4_0", "icecek", [300, 60, 0, 0, 0, 0])])
    assert s[0]["sinif"] == "aciklandi" and "alkol" in s[0]["bulgular"]
    # nedeni olmayan büyük fark sorundur
    s = denetle(ogeler, [besin("Peynir", "BLS_4_0", "sut", [400, 50, 20, 10, 2, 0])])
    assert s[0]["sinif"] == "sorun"
    # toplam 100 g'ı aşıyor
    s = denetle(ogeler, [besin("Hamsi", "BLS_4_0", "et", [204, 75.3, 20.1, 13.7, 0, 0])])
    assert "toplamı" in s[0]["bulgular"]
