# Kaynaklar

Bu dosya `veri/kaynaklar_aktar.py` tarafından üretilir; elle düzenleme. Uygulamada aynı liste `#/kaynaklar` sayfasında görünür.

## Besin bileşim tabloları

| Kaynak | Kurum | Yıl | Bu veritabanında | Lisans | Atıf |
|---|---|---|---|---|---|
| Bundeslebensmittelschlüssel (BLS) 4.0 | Max Rubner-Institut, Almanya | 2025 | 3.814 besin | Ücretsiz kullanım | Max Rubner-Institut (2025): Bundeslebensmittelschlüssel (BLS), Version 4.0. DOI: 10.25826/Data20251217-134202-0 |
| FoodData Central, Foundation Foods | ABD Tarım Bakanlığı (USDA), Agricultural Research Service | 2026 | 392 besin | Kamuya açık (CC0) | U.S. Department of Agriculture, Agricultural Research Service. FoodData Central: Foundation Foods (29.10.2026). |
| FoodData Central, SR Legacy | ABD Tarım Bakanlığı (USDA), Agricultural Research Service | 2018 | 4.870 besin | Kamuya açık (CC0) | U.S. Department of Agriculture, Agricultural Research Service. FoodData Central: SR Legacy (2018). |

Lisans notu (iç): BLS 4.0'ın yeniden dağıtımı için Max Rubner-Institut'tan yazılı teyit, herkese açık yayından önce alınacak (`docs/VERI.md`).

## Kurum şartnameleri (standart yemekler)

| Belge | Kurum | İl | Yıl | Porsiyon | Kopya grubu | Yemek | Bağlantı |
|---|---|---|---|---|---|---|---|
| `mersin_univ_hastane_2026` | Mersin Üniversitesi Hastanesi | Mersin | 2026 | yetişkin | — | 102 | [belge](https://hastane.mersin.edu.tr/media/procurement_announcements/TEKN%C4%B0K_%C5%9EARTNAME_VE_TEKL%C4%B0F_CETVEL%C4%B0.pdf) |
| `uludag_glutensiz_2024` | Bursa Uludağ Üniversitesi SKS | Bursa | 2024 | yetişkin | — | 100 | [belge](https://uludag.edu.tr/dosyalar/saglikkultur/glutensiz_menu_teknik_sartname_v1.pdf) |
| `ogu_yemek_2019` | Eskişehir Osmangazi Üniversitesi | Eskişehir | 2019 | yetişkin | — | 92 | [belge](https://ogu.edu.tr/files/duyuru/a4706877-aa2c-41a8-86da-10cdbc8896e0/YEMEKTEKNIKSARTNAME2019.pdf) |
| `alanya_univ_2024` | Alanya Üniversitesi | Antalya | 2024 | yetişkin | — | 79 | [belge](https://3fcampus.alanyahep.edu.tr/uploads/cms/webadmin.ahep/6781_5.pdf) |
| `meb_dhgm_2025` | Millî Eğitim Bakanlığı Destek Hizmetleri Genel Müdürlüğü | Türkiye geneli | 2026 | çocuk/ergen (yalnız oran için) | meb | 28 | [belge](https://dhgm.meb.gov.tr/meb_iys_dosyalar/2026_01/20142153_20252026yemekhizmetalimitekniksartname_guncel.pdf) |
| `omu_sks_2020` | Ondokuz Mayıs Üniversitesi SKS | Samsun | 2020 | yetişkin | — | 26 | [belge](https://portal.omu.edu.tr/upload/ihale/10010800/2020/06/files/YEMEKHIZMETIALIMITEKNIKSARTNAME.pdf) |
| `reyhanli_meb_2019` | Reyhanlı İlçe Millî Eğitim Müdürlüğü | Hatay | 2019 | çocuk/ergen (yalnız oran için) | meb | 9 | [belge](https://reyhanli.meb.gov.tr/meb_iys_dosyalar/2019_01/30104731_5-ORTAYYRETYM_VE_YMAM_HATYP_ORTAOKULU_YYRENCYLERYNE_YYLE_YEMEYY_DAYITIMI_YYY_TEKNYK_YARTNAMESY.pdf) |
| `omu_hastane_2021` | Ondokuz Mayıs Üniversitesi Hastanesi | Samsun | 2021 | yetişkin | — | 7 | [belge](https://portal.omu.edu.tr/upload/ihale/10011200/2021/07/files/yakla%C5%9F%C4%B1k%20maliyet%20istemi.pdf) |

Kopya grupları aynı şablondan türeyen belgelerdir; bir yemekte tek kaynak sayılır.
- **meb:** Reyhanlı İlçe MEB şartnamesi MEB şablonunu kullanıyor; ortak 8 yemeğin 2'sinde miktarlar birebir aynı, diğerlerinde aynı kcal beyanı ve neredeyse aynı reçete (ör. Etli kuru fasulye 296 kcal, 20 g et / 50 g fasulye / 15 g soğan / 3 g salça / 10 g yağ). Karar: Kemal, 10 Aralık 2026.

## Yöntem kaynakları

- **Ev ölçüleri (bardak, kaşık, adet, dilim):** U.S. Department of Agriculture, Agricultural Research Service. FoodData Central, SR Legacy (2018), food_portion.csv. CC0. Kullanım: USDA'nın cup/tbsp/tsp gramından yoğunluk (g/ml) çıkarılır, Türk ölçüsünün hacmiyle çarpılır; adet, dilim, diş gibi doğal birimler olduğu gibi alınır. BLS çekirdek besinlerine elle kontrol edilmiş benzer USDA besininden ödünç verilir.
- **Türk mutfak ölçülerinin hacmi:** Paşabahçe mutfak ölçü tablosu (su bardağı ~200 ml); yemek.com mutfak ölçü birimleri (çay bardağı 100 ml, yemek kaşığı 15 ml, çay kaşığı 5 ml). Tatlı kaşığı 10 ml yaklaşık. Kullanım: veri/olculer/turk_olculeri.json; tartım gelince yalnız ml değişir.
- **Kızartmada yağ emilimi:** Bognár, A. (2002). Tables on weight yield of food and retention factors of food constituents for the calculation of nutrient composition of cooked foods (dishes). BFE-R-02-03, Bundesforschungsanstalt für Ernährung, Karlsruhe. Kullanım: Kızartma seçildiğinde emilim tahmini (tablo 10–13, 21, 23, 31); her zaman 'tahmini' etiketiyle gösterilir.
- **Yumurta adedinin grama çevrilmesi:** Türk Gıda Kodeksi Yumurta Tebliği (Tebliğ No: 2014/55), M boy 53–63 g; FAO besin tablosu kabuk atığı %11. Kullanım: 1 yumurta = 50 g yenen kısım (Kemal onayı, 10.12.2026).
- **Yumurta sarısı adedinin grama çevrilmesi:** USDA FoodData Central SR Legacy 172184, 'Egg, yolk, raw, fresh', porsiyon: 1 large = 17 g. Kullanım: 1 yumurta sarısı = 17 g (Kemal onayı, 10.12.2026).
- **Limon adedinin grama çevrilmesi:** USDA FoodData Central SR Legacy 167746, 'Lemons, raw, without peel', porsiyon: 1 fruit (2-1/8" dia) = 58 g. Kullanım: 1 limon = 58 g yenen kısım (Kemal onayı, 10.12.2026).
- **Maydanoz demetinin grama çevrilmesi:** Tokat Gaziosmanpaşa Üniversitesi kamu ihale şartnamesi (2019): 'Her maydanoz demetinin ağırlığı yaklaşık 100 gram olmalıdır' (birim ağırlık 100–180 g; TS 1816'ya atıf). Kullanım: 1 demet maydanoz = 100 g (Kemal onayı, 10.12.2026; dereotu demeti için kaynak yok, tartım bekliyor).
