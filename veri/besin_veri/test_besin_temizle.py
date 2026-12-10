"""
Sınıflama ve birim dönüşümü testleri.
UYARI: Buradaki besin değerleri UYDURMADIR, sadece kodun doğru çalıştığını sınamak içindir.
Gerçek değerler USDA'nın indirilen CSV dosyalarından gelir.

Çalıştır:  python -m pytest -q test_besin_temizle.py
"""
import pandas as pd
import pytest

from besin_temizle import Siniflayici, ayarlari_yukle, isle


@pytest.fixture(scope="module")
def sin():
    gruplar, _ = ayarlari_yukle()
    return Siniflayici(gruplar)


@pytest.mark.parametrize("ad, kat, grup, alt", [
    ("Lentils, raw", 16, "BAKLAGIL", "BAK_MERCIMEK"),
    ("Chickpeas (garbanzo beans, bengal gram), mature seeds, raw", 16, "BAKLAGIL", "BAK_NOHUT"),
    ("Beans, kidney, red, mature seeds, raw", 16, "BAKLAGIL", "BAK_FASULYE"),
    ("Peanuts, all types, raw", 16, "KURUYEMIS", "KY_YERFISTIGI"),
    ("Egg, whole, raw, fresh", 1, "ET", "ET_YUMURTA"),
    ("Olives, pickled, canned or bottled, green", 9, "YAG", "YAG_DIGER"),
    ("Cheese, feta", 1, "SUT", "SUT_PEYNIR"),
    ("Yogurt, plain, whole milk", 1, "SUT", "SUT_YOGURT"),
    ("Milk, whole, 3.25% milkfat", 1, "SUT", "SUT_SUT"),
    ("Beef, variety meats and by-products, liver, raw", 13, "ET", "ET_SAKATAT"),
    ("Lamb, ground, raw", 17, "ET", "ET_KIRMIZI"),
    ("Chicken, broilers or fryers, breast, meat only, raw", 5, "ET", "ET_KUMES"),
    ("Spinach, raw", 11, "SEBZE", "SEB_YAPRAK"),
    ("Potatoes, flesh and skin, raw", 11, "SEBZE", "SEB_NISASTALI"),
    ("Tomatoes, red, ripe, raw", 11, "SEBZE", "SEB_DIGER"),
    ("Apricots, dried, sulfured, uncooked", 9, "MEYVE", "MEY_KURU"),
    ("Apples, raw, with skin", 9, "MEYVE", "MEY_TAZE"),
    ("Bulgur, dry", 20, "TAHIL", "TAH_UN"),
    ("Rice, white, long-grain, regular, raw", 20, "TAHIL", "TAH_PIRINC"),
    ("Bread, pita, white, enriched", 18, "TAHIL", "TAH_EKMEK"),
    ("Oil, olive, salad or cooking", 4, "YAG", "YAG_SIVI"),
    ("Butter, salted", 4, "YAG", "YAG_KATI"),
    ("Honey", 19, "SEKER", "SEK_SEKER"),
    ("Candies, licorice", 19, "SEKER", "SEK_DIGER"),  # 'rice' yakalanmamalı
    ("Sesame butter, tahini", 12, "KURUYEMIS", "KY_TOHUM"),
    ("Nuts, hazelnuts or filberts", 12, "KURUYEMIS", "KY_KURUYEMIS"),
    ("Blackeye pea, dry", 16, "BAKLAGIL", "BAK_FASULYE"),
])
def test_siniflama(sin, ad, kat, grup, alt):
    s = sin.sinifla(ad, kat)
    assert s.get("grup") == grup and s.get("alt_grup") == alt, s


@pytest.mark.parametrize("ad, kat", [
    ("Cake, chocolate, commercially prepared", 18),   # koşullu kategori, ekmek değil
    ("Babyfood, cereal, rice", 20),                   # atılacak kelime
    ("Fast foods, hamburger", 21),                    # hariç kategori
    ("Soup, lentil, canned", 6),                      # hariç kategori
    ("Snacks, potato chips, plain", 23),              # atıştırmalık
    ("Alcoholic beverage, wine, table, red", 28),     # alkol
    ("Beans, Dry, Pink (0% moisture)", 16),           # kuru madde bazlı, kullanılamaz
])
def test_atilanlar(sin, ad, kat):
    assert "atildi" in sin.sinifla(ad, kat)


def test_durum_ve_gizli(sin):
    assert sin.sinifla("Lentils, mature seeds, cooked, boiled, without salt", 16)["durum"] == "pismis"
    assert sin.sinifla("Lentils, raw", 16)["durum"] == "cig"
    assert sin.sinifla("Pork, fresh, loin, raw", 10)["gizli"] is True


def test_marka(sin):
    s = sin.sinifla("Yogurt, Greek, strawberry, DANNON OIKOS", 1)
    assert s["markali"] and s["gizli"]
    s = sin.sinifla("Oranges, raw, navels (Includes foods for USDA's Food Distribution Program)", 9)
    assert not s["markali"] and not s["gizli"]


def test_uctan_uca(tmp_path):
    """Sahte bir USDA paketiyle tüm hattı çalıştırır: birim dönüşümü, IU reddi, enerji yedeği."""
    d = tmp_path / "sr"
    d.mkdir()
    pd.DataFrame({
        "fdc_id": [1, 2, 3],
        "data_type": ["sr_legacy_food"] * 3,
        "description": ["Lentils, raw", "Cake, chocolate", "Spinach, raw"],
        "food_category_id": [16, 18, 11],
    }).to_csv(d / "food.csv", index=False)
    pd.DataFrame({
        "id": [1008, 2047, 1003, 1106, 1104, 1093, 1190],
        "name": ["Energy", "Energy (Atwater General)", "Protein", "Vitamin A, RAE", "Vitamin A, IU", "Sodium", "Folate, DFE"],
        "unit_name": ["KCAL", "KCAL", "G", "UG", "IU", "MG", "UG"],
    }).to_csv(d / "nutrient.csv", index=False)
    pd.DataFrame({
        "fdc_id":      [1,    1,    1,   1,    3,    3,   3,  2],
        "nutrient_id": [1008, 1003, 1104, 1093, 2047, 1106, 1190, 1008],
        "amount":      [100,  20,   999, 5,    10,   50,   7,  400],   # UYDURMA değerler
    }).to_csv(d / "food_nutrient.csv", index=False)

    df = isle([(d, "sr_legacy_food", "USDA_SR")], tmp_path / "cikti")
    assert len(df) == 2                                        # kek atıldı
    m = df.set_index("ad_en")
    assert m.loc["Lentils, raw", "protein_g"] == 20
    assert pd.isna(m.loc["Lentils, raw", "vit_a_ug_rae"])      # IU kabul edilmedi
    assert m.loc["Spinach, raw", "enerji_kcal"] == 10          # 1008 yoksa 2047 kullanıldı
    assert m.loc["Spinach, raw", "vit_a_ug_rae"] == 50
    assert (tmp_path / "cikti" / "atilanlar.csv").exists()


# ---------------------------------------------------------------- BLS
@pytest.mark.parametrize("kod, ad, alt", [
    ("H730000", "Lentil red mature", "BAK_MERCIMEK"),
    ("H725100", "Lentil mature", "BAK_MERCIMEK"),
    ("H000001", "Chickpea mature, canned, drained", "BAK_NOHUT"),
    ("H000002", "Hazelnut roasted without fat", "KY_KURUYEMIS"),
    ("H000003", "Peanut roasted", "KY_YERFISTIGI"),
    ("H000004", "Pumpkin seed", "KY_TOHUM"),
    ("H000005", "Olives green, pickled, drained", "YAG_DIGER"),
    ("G000005", "Olives black, pickled", "YAG_DIGER"),
    ("H000006", "Tofu", "BAK_SOYA"),
    ("H160100", "Pecan", "KY_KURUYEMIS"),
    ("G770400", "Chick pea mature", "BAK_NOHUT"),
    ("M000001", "Brine cheese made from sheep's milk, min. 45 % fat in dry matter", "SUT_PEYNIR"),
    ("M000002", "Yogurt from skimmed milk, max. 0.5 % fat", "SUT_YOGURT"),
    ("E000001", "Egg pasta raw", "TAH_MAKARNA"),
    ("E000002", "Chicken egg yolk, raw", "ET_YUMURTA"),
    ("C000001", "Oat whole grain, raw", "TAH_DIGER"),
    ("C000002", "Wheat flour type 405", "TAH_UN"),
    ("B000001", "White bread/wheat bread", "TAH_EKMEK"),
    ("K000001", "Potatoe peeled, raw", "SEB_NISASTALI"),
    ("K000002", "Porcini mushroom raw", "SEB_DIGER"),
    ("U000001", "Sheep shoulder, lean, raw", "ET_KIRMIZI"),
    ("U000002", "Pork fat belly flank, raw", "ET_DOMUZ"),
    ("V000001", "Chicken heart, raw", "ET_SAKATAT"),
    ("V000002", "Turkey breast, without skin, raw", "ET_KUMES"),
    ("V000003", "Venison saddle, raw", "ET_KIRMIZI"),
    ("T000001", "Turbot raw", "ET_BALIK"),
    ("Q000001", "Best quality butter", "YAG_KATI"),
    ("S000001", "Honey", "SEK_SEKER"),
    ("R000001", "Common salt/table salt", "BAH_BAHARAT"),
])
def test_bls_siniflama(sin, kod, ad, alt):
    s = sin.sinifla_bls(kod, ad)
    assert s.get("alt_grup") == alt, s


@pytest.mark.parametrize("kod, ad", [
    ("X462513", "Lentil soup with vegetables"),     # hazır yemek
    ("W000001", "Vienna sausage"),                  # şarküteri
    ("D000001", "Shortbread biscuits"),             # kek/bisküvi
    ("P000001", "Vodka"),                           # alkol
    ("H000007", "Almond drink unsweetened"),        # bitkisel içecek
    ("K000003", "Potato crisps/potato chips"),      # işlenmiş
])
def test_bls_atilanlar(sin, kod, ad):
    assert "atildi" in sin.sinifla_bls(kod, ad)


def test_bls_uctan_uca(tmp_path):
    """Sahte BLS tablosu: 'NA' sodyum sütunu, TR -> 0, '-' -> boş, B6 µg -> mg. Değerler UYDURMA."""
    def b(kod, ad, birim):
        return [f"{kod} {ad} [{birim}/100g]", f"{kod} Datenherkunft", f"{kod} Referenz"]
    cols = ["BLS Code", "Lebensmittelbezeichnung", "Food name"]
    for kod, ad, br in [("ENERCC", "Energie", "kcal"), ("PROT625", "Protein", "g"), ("NA", "Natrium", "mg"),
                        ("VITB6", "Vitamin B6", "µg"), ("VITC", "Vitamin C", "mg"), ("CHO", "KH", "g")]:
        cols += b(kod, ad, br)
    rows = [
        ["H730000", "Linse rot", "Lentil red mature", "350", "Formelberechnung", "-", "24", "Analyse", "-",
         "5", "Analyse", "-", "500", "Analyse", "-", "TR", "Spuren", "-", "50", "Analyse", "-"],
        ["X1", "Suppe", "Lentil soup", "60", "-", "-", "4", "Rezeptberechnung", "-",
         "300", "-", "-", "-", "-", "-", "-", "-", "-", "8", "-", "-"],
    ]
    bls = pd.DataFrame(rows, columns=cols)
    df = isle([], tmp_path / "c", bls_df=bls)
    assert len(df) == 1
    r = df.iloc[0]
    assert r["sodyum_mg"] == 5 and r["vit_b6_mg"] == 0.5 and r["vit_c_mg"] == 0
    assert r["veri_kokeni"] == "analiz" and r["karbonhidrat_yontemi"] == "kullanılabilir"
    assert r["alt_grup"] == "BAK_MERCIMEK"


def test_istisna_dahil_hamurlar(sin):
    s_bls = sin.sinifla_bls("D072000", "Puff pastry egg-free, raw")
    assert s_bls.get("grup") == "TAHIL", s_bls
    s_sr1 = sin.sinifla("Puff pastry, frozen, ready-to-bake", 18, tam_id="USDA_SR:172790")
    assert s_sr1.get("grup") == "TAHIL", s_sr1
    s_sr2 = sin.sinifla("Phyllo dough", 18, tam_id="USDA_SR:172791")
    assert s_sr2.get("grup") == "TAHIL", s_sr2
