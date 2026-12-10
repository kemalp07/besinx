"""
Görev 3 — Adım C (C5–C7) birim ve bütünlük testleri:
  - C5: Onaysız malzeme_eslesme satırı asla besin_id olarak yemeğe giremez.
  - C6: adet -> gram yalnızca config/adet_gram.json ile yapılır; tabloda olmayan
        adet asla gram sayılmaz. ml -> g yoğunlukları doğru uygulanır.
  - C7: yenilebilir_oran (< 1.0) kemikli etlerde grama uygulanır.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from adim_c_birlestir import (
    ADET_GRAM_JSON,
    CIKTI_JSON,
    MALZEME_ESLESME_CSV,
    gram_coz,
    malzeme_kalemi_coz,
    norm,
)


def test_c5_onaysiz_satir_besin_id_olarak_giremez():
    malzeme_harita = {
        norm("TEL KADAYIF"): {
            "malzeme": "TEL KADAYIF",
            "besin_id": "BLS_4_0:U411000",
            "besin_ad_tr": "Dana biftek",
            "kaynak": "BLS_4_0",
            "sinif": "kirmizi_et",
            "yenilebilir_oran": "",
            "onay": "",
        },
        norm("DANA ETİ"): {
            "malzeme": "DANA ETİ",
            "besin_id": "BLS_4_0:U482100",
            "besin_ad_tr": "Dana but, çiğ",
            "kaynak": "BLS_4_0",
            "sinif": "kirmizi_et",
            "yenilebilir_oran": "",
            "onay": "evet",
        },
    }
    onaysiz = malzeme_kalemi_coz("TEL KADAYIF", "80", "g", malzeme_harita)
    assert onaysiz["besin_id"] == ""
    assert onaysiz["onaysiz_satir"] is True
    assert onaysiz["besin_ad_tr"] == "TEL KADAYIF"

    onayli = malzeme_kalemi_coz("DANA ETİ", "80", "g", malzeme_harita)
    assert onayli["besin_id"] == "BLS_4_0:U482100"
    assert onayli["onaysiz_satir"] is False
    assert onayli["gram"] == pytest.approx(80.0)


def test_c6_adet_cevrimi_ve_bilinmeyen_adet_asla_gram_olmaz():
    adet_tablo = json.loads(ADET_GRAM_JSON.read_text(encoding="utf-8"))
    malzeme_harita = {
        norm("YUMURTA"): {
            "malzeme": "YUMURTA",
            "besin_id": "BLS_4_0:E111100",
            "besin_ad_tr": "Tavuk yumurtası, çiğ",
            "kaynak": "BLS_4_0",
            "sinif": "yumurta",
            "yenilebilir_oran": "",
            "onay": "evet",
        },
        norm("MAYDANOZ"): {
            "malzeme": "MAYDANOZ",
            "besin_id": "BLS_4_0:G250100",
            "besin_ad_tr": "Maydanoz yaprağı, çiğ",
            "kaynak": "BLS_4_0",
            "sinif": "sebze",
            "yenilebilir_oran": "",
            "onay": "evet",
        },
    }

    yum = malzeme_kalemi_coz("YUMURTA", "0.5", "adet", malzeme_harita, adet_tablo)
    assert yum["gram"] == pytest.approx(25.0)
    assert yum["adet_onaysiz"] is False
    assert yum["adet_eslenmedi"] is False

    mayd = malzeme_kalemi_coz("MAYDANOZ", "0.1", "adet", malzeme_harita, adet_tablo)
    assert mayd["gram"] is None
    assert mayd["adet_eslenmedi"] is True


def test_c6_ml_yogunluklari():
    g_sut, _, _ = gram_coz("100", "ml", malzeme_ham="SÜT", sinif="sut_urunu")
    g_yag, _, _ = gram_coz("10", "ml", malzeme_ham="AYÇİÇEK YAĞI", sinif="yag")
    g_su, _, _ = gram_coz("100", "ml", malzeme_ham="SU", sinif="sivi")
    assert g_sut == pytest.approx(103.0)
    assert g_yag == pytest.approx(9.2)
    assert g_su == pytest.approx(100.0)


def test_c7_yenilebilir_oran_uygulanir():
    malzeme_harita = {
        norm("TAVUK BAGET"): {
            "malzeme": "TAVUK BAGET",
            "besin_id": "BLS_4_0:V4B5100",
            "besin_ad_tr": "Tavuk baget, derili, çiğ",
            "kaynak": "BLS_4_0",
            "sinif": "tavuk",
            "yenilebilir_oran": "0.72",
            "onay": "evet",
        }
    }
    kalem = malzeme_kalemi_coz("TAVUK BAGET", "150", "g", malzeme_harita)
    assert kalem["gram"] == pytest.approx(108.0)


def test_c5_yemekler_kurum_json_yalniz_onayli_besin_id_icerir():
    if not CIKTI_JSON.exists():
        pytest.skip("yemekler_kurum.json henüz üretilmedi")
    onayli_ids: set[str] = set()
    with open(MALZEME_ESLESME_CSV, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["onay"].strip().lower() == "evet" and r["besin_id"].strip():
                onayli_ids.add(r["besin_id"].strip())

    veri = json.loads(CIKTI_JSON.read_text(encoding="utf-8"))
    for y in veri["yemekler"]:
        for m in y["malzemeler"]:
            bid = m.get("besin_id", "").strip()
            if bid:
                assert bid in onayli_ids, f"Onaysız besin_id sızdı: {y['ad']} -> {bid} ({m['ad']})"


def test_d1_malzemelerin_en_az_yuzde_95i_kendi_araliginda():
    if not CIKTI_JSON.exists():
        pytest.skip("yemekler_kurum.json henüz üretilmedi")
    veri = json.loads(CIKTI_JSON.read_text(encoding="utf-8"))
    toplam = 0
    icinde = 0
    for y in veri["yemekler"]:
        for m in y["malzemeler"]:
            toplam += 1
            lo, hi = m["aralik"]
            g = m["g_porsiyon"]
            if lo - 0.05 <= g <= hi + 0.05:
                icinde += 1
    assert toplam > 0
    oran = (icinde / toplam) * 100.0
    assert oran >= 99.0, f"Yalnızca %{oran:.1f} ({icinde}/{toplam}) kendi aralığında (hedef >= %99)"


def test_cocuk_orani_yetiskin_degerini_ezemez():
    """Yetişkin kaynağı olan malzeme, yetişkin aralığının dışına çıkamaz (Kemal, 10.12.2026).

    Etli kuru fasulye: yetişkin (Alanya, Mersin) 40-50 g et, 12 g salça, 5 g soğan;
    çocuk (MEB) oranı 0,4 et / 0,06 salça / 0,3 soğan. Eskiden salça 2,9 g, soğan 14,2 g çıkıyordu.
    """
    if not CIKTI_JSON.exists():
        pytest.skip("yemekler_kurum.json henüz üretilmedi")
    veri = json.loads(CIKTI_JSON.read_text(encoding="utf-8"))
    y = next(y for y in veri["yemekler"] if y["ad"] == "Etli kuru fasulye")
    g = {m["ad"]: m["g_porsiyon"] for m in y["malzemeler"]}
    assert 40.0 <= g["Dana but, çiğ"] <= 50.0
    assert g["Domates salçası"] == 12.0
    assert g["Soğan, çiğ"] == 5.0


def test_kopya_grubu_tek_kaynak_sayilir():
    """MEB 2025 + Reyhanlı 2019 aynı şablon: bir yemekte ikisi de olsa kaynak sayısına bir kez girer."""
    if not CIKTI_JSON.exists():
        pytest.skip("yemekler_kurum.json henüz üretilmedi")
    veri = json.loads(CIKTI_JSON.read_text(encoding="utf-8"))
    for y in veri["yemekler"]:
        gruplar = {k.get("kopya_grubu", k["belge"]) for k in y["kaynaklar"]}
        assert y["kaynak_sayisi"] == len(gruplar), y["ad"]
        if y["kaynak_sayisi"] < 2:
            # yalnız hazır ürün ayrımından doğan yarılar tek kaynaklı olabilir; hep taslak
            assert "tek kaynak" in y["uyarilar"] and y["durum"] == "taslak", y["ad"]


def test_kcal_tutarlilik_raporu_ve_orani():
    from adim_c_birlestir import TUTARSIZ_TARIF_CSV

    if not CIKTI_JSON.exists() or not TUTARSIZ_TARIF_CSV.exists():
        pytest.skip("yemekler_kurum.json veya tutarsiz_tarif.csv henüz üretilmedi")
    veri = json.loads(CIKTI_JSON.read_text(encoding="utf-8"))
    toplam_yemek = len(veri["yemekler"])
    with open(TUTARSIZ_TARIF_CSV, encoding="utf-8-sig") as f:
        tutarsizlar = list(csv.DictReader(f))
    tutarli_oran = ((toplam_yemek - len(tutarsizlar)) / toplam_yemek) * 100.0
    assert tutarli_oran >= 90.0, (
        f"Kcal tutarlılığı %{tutarli_oran:.1f} ({len(tutarsizlar)}/{toplam_yemek} tutarsız)"
    )


def test_hazir_urun_ayri_yemek():
    """Hazır ürün kullanan kaynaklar ayrı yemekte; sıfırdan tarif verenin değerine karışmaz."""
    if not CIKTI_JSON.exists():
        pytest.skip("yemekler_kurum.json henüz üretilmedi")
    yemekler = {y["ad"]: y for y in json.loads(CIKTI_JSON.read_text(encoding="utf-8"))["yemekler"]}
    # Keşkül: iki kaynak sıfırdan, iki kaynak hazır -> iki ayrı yemek, ortak belge yok
    s, h = yemekler["Keşkül"], yemekler["Keşkül (hazır ürünle)"]
    assert {k["belge"] for k in s["kaynaklar"]}.isdisjoint({k["belge"] for k in h["kaynaklar"]})
    assert s["durum"] != "taslak" and not any("ana ürün verisi yok" in u for u in s["uyarilar"])
    assert "hazır ürün kullanan kaynaklar ayrı yemekte: Keşkül (hazır ürünle)" in s["uyarilar"]
    # Tarhana: sıfırdan tarif veren kaynak yok -> yalnız hazır ürünlü yemek, taslak
    assert "Tarhana çorbası" not in yemekler
    for ad, y in yemekler.items():
        if ad.endswith("(hazır ürünle)"):
            assert y["durum"] == "taslak", ad
            assert any("hazır ürünü içermiyor" in u for u in y["uyarilar"]), ad


def test_kiyma_yuzde_20_belirtilir():
    if not CIKTI_JSON.exists():
        pytest.skip("yemekler_kurum.json henüz üretilmedi")
    for y in json.loads(CIKTI_JSON.read_text(encoding="utf-8"))["yemekler"]:
        kiyma = any(m["besin_id"] == "USDA_SR:174036" for m in y["malzemeler"])
        yazili = any(u.startswith("kıyma %20 yağlı kabul edildi") for u in y["uyarilar"])
        assert kiyma == yazili, y["ad"]


def test_satir_duzeltmeleri_belgede_var():
    """config/belge_satir_duzeltme.json'daki her satır şartname CSV'sinde birebir bulunmalı (bayat kayıt olmasın)."""
    import pandas as pd
    yol = Path(__file__).parent / "config" / "belge_satir_duzeltme.json"
    cfg = json.loads(yol.read_text(encoding="utf-8"))
    sart = Path(__file__).parent.parent / "tarifler" / "sartnameler" / "cikti"
    for belge in {o["belge"] for o in cfg["duzeltmeler"]}:
        df = pd.read_csv(sart / f"{belge}.csv", dtype=str, keep_default_na=False)
        satirlar = {(int(r.sayfa), r.yemek_adi, r.malzeme, r.miktar) for r in df.itertuples(index=False)}
        for o in cfg["duzeltmeler"]:
            if o["belge"] == belge:
                assert (o["sayfa"], o["yemek_adi"], o["malzeme"], o["miktar"]) in satirlar, o
                assert o["gerekce"] in cfg["gerekceler"], o


def test_demet_birimi_grama_cevrilir():
    """Şartnamelerdeki demet yazımları (de/demet/dm/dmt) maydanozda tabloyla grama çevrilir; dereotu tartım bekler."""
    from adim_c_birlestir import DEMET_NOT, gram_coz
    for n in ("birim:de", "birim:demet", "birim:dm;kesir:1/20", "birim:dmt"):
        assert DEMET_NOT.search(n), n
    assert not DEMET_NOT.search("birim:det")  # OGÜ limon satırı: 'det' demet değil
    tablo = json.loads((Path(__file__).parent / "config" / "adet_gram.json").read_text(encoding="utf-8"))
    g, onaysiz, _ = gram_coz("0.05", "demet", "BLS_4_0:G250100", "MAYDANOZ", "sebze", tablo)
    assert g == pytest.approx(5.0) and not onaysiz  # Kemal onayı 10.12.2026
    g, _, eslenmedi = gram_coz("0.1", "demet", "USDA_SR:172233", "DEREOTU", "sebze", tablo)
    assert g is None and eslenmedi


def test_hazir_urun_esi_var():
    """'ayrı yemekte: X' uyarısı varsa X yemeği de çıktıda olmalı."""
    if not CIKTI_JSON.exists():
        pytest.skip("yemekler_kurum.json henüz üretilmedi")
    yemekler = {y["ad"]: y for y in json.loads(CIKTI_JSON.read_text(encoding="utf-8"))["yemekler"]}
    on_ek = "hazır ürün kullanan kaynaklar ayrı yemekte: "
    for ad, y in yemekler.items():
        for u in y["uyarilar"]:
            if u.startswith(on_ek):
                assert u[len(on_ek):] in yemekler, ad
