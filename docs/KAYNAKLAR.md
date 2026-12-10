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

## Türk literatürü (makalelerdeki laboratuvar analizleri)

Seçim ve hesap kuralları: `docs/LITERATUR.md`. Lisans sütunu makalenin kendi yayın sayfasında yazandır; «belirtilmemiş» olanlar yeniden kullanım izni açısından belirsizdir.

| Makale | Bu veritabanındaki besin | Lisans |
|---|---|---|
| [Erdoğrul Ö, Ergün Ö (2005). Kahramanmaraş Piyasasında Tüketilen Sucukların Bazı Fiziksel, Kimyasal, Duyusal ve Mikrobiyolojik Özellikleri. İstanbul Üniversitesi Veteriner Fakültesi Dergisi, 31(1):55-65.](https://dergipark.org.tr/en/download/article-file/173359) | Sucuk, fermente, kangal (Kahramanmaraş piyasası) | belirtilmemiş |
| [Gençcelep H, İhtiyar B, Yüzer MO (2022). Determination of quality properties of Kastamonu pastırma: A dry-cured meat product. Harran Tarım ve Gıda Bilimleri Dergisi, 26(4):491-500.](https://doi.org/10.29050/harranziraat.1082192) | Pastırma, sırt (Kastamonu, 6 fabrika); Pastırma, kuşgömü (Kastamonu, 6 fabrika) | CC BY-NC 4.0 |
| [Özer CO, Zorlugenç B, Seçen SM, Demir Özer E (2019). Sızgıt as a Traditional Food of Cappadocia: Differences in Traditional and Commercial Production (Geleneksel Bir Kapadokya Ürünü Sızgıt: Geleneksel ve Ticari Üretimdeki Farklılıklar). Türk Tarım ve Doğa Bilimleri Dergisi, 6(3):457-461.](https://doi.org/10.30910/turkjans.595348) | Sızgıt (kavurma benzeri geleneksel et ürünü, Kapadokya) | belirtilmemiş |
| [Türkmen H, Tiske İnan SS (2025). Microbiological and Some Physicochemical Properties of Chicken Döner Kebabs Consumed in Karaman. Selcuk Journal of Agriculture and Food Sciences, 39(3):539-549.](https://doi.org/10.15316/selcukjafsci.1640278) | Tavuk döner, pişmiş (Karaman, 20 restoran) | CC BY-NC 4.0 |
| [Nurhan Akyüz (t.y.). Erzincan (Şavak) Tulum Peynirinin Yapılışı ve Bileşimi. Atatürk Üniversitesi Ziraat Fakültesi Dergisi, 12(1):85-112 (sayfalar PDF'ten; yayın yılı PDF'te yok).](https://dergipark.org.tr/en/download/article-file/34976) | Tulum peyniri, Erzincan (Şavak) (piyasa, 26 örnek) | CC BY-NC 4.0 |
| [Duygu Çavuşoğlu, Enver Barış Bingöl (2025). Determination of chemical, textural and sensorial properties of civil cheese consumed in Erzurum-Horasan region. Food and Health, 11(3):247-257.](https://doi.org/10.3153/FH25021) | Civil peyniri (Erzurum-Horasan, 120 örnek) | CC BY 4.0 |
| [Abdullah Dikici, Bahri Patır, Mehmet Çalıcıoğlu, Gülsüm Ateş Öksüztepe (2007). Microbiological and chemical quality of cokelek marketed in Elazığ. Fırat Üniversitesi Sağlık Bilimleri Dergisi, 21(1):27-31.](https://www.acarindex.com/firat-universitesi-saglik-bilimleri-dergisi/microbiological-and-chemical-quality-of-cokelek-marketed-in-elazig-654166/fulltext.pdf) | Çökelek (Elazığ piyasası, 40 örnek) | CC BY 4.0 |
| [Yonca Yüceer, Muhammed Ali Doğan (2019). Ezine Eski Kaşar Peynirinin Karakteristik Bazı Özellikleri. GIDA, 44(5):849-860.](https://doi.org/10.15237/gida.GD19052) | Eski kaşar, Ezine (5 üretici, 20 örnek) | CC BY-NC 4.0 |
| [Onur Yaldız, Ekrem Kurdal (2003). Kırklareli İl Merkezinde Tüketime Sunulan Taze ve Eski Kaşarların Kimyasal Bileşimlerinin ve Hijyenik Kalitesinin Belirlenmesi Üzerine Bir Araştırma. Gıda ve Yem Bilimi-Teknolojisi, Sayı 3 (cilt ve sayfa okunamadı).](https://dergipark.org.tr/tr/download/article-file/44888) | Taze kaşar (Kırklareli piyasası, 6 firma, 24 örnek) | belirtilmemiş |
| [Çağla Özbek, Nuray Güzeler, Murat Kalender (2021). Aroma profiles and mineral composition of Buffalo kaymak collected from markets in the Çukurova region of Turkey. International Journal of Agriculture, Environment and Food Sciences, 5(4):666-674.](https://doi.org/10.31015/jaefs.2021.4.28) | Manda kaymağı (Mersin ve Adana pazarları, 20 üretici) | CC BY 4.0 |
| [Mahmut Güllü, Devrim Beyaz, Hilal Demirpençe (2023). Determination of Chemical and Microbiological Quality of Strained Yoghurt Samples Marketed in Aydın Province. Animal Health Production and Hygiene, 12(2):13-19.](https://doi.org/10.53913/aduveterinary.1297717) | Süzme (torba) yoğurt, semt pazarı (Aydın, 30 örnek); Süzme (torba) yoğurt, mandıra ve market (Aydın, 30 örnek) | belirtilmemiş |
| [Tarık Yörükoğlu, Kenan Sinan Dayısoylu (2016). Yöresel Maraş Tarhanasının Fonksiyonel ve Kimyasal Bazı Özellikleri. Atatürk Üniversitesi Ziraat Fakültesi Dergisi, 47(1):53-63.](https://dergipark.org.tr/en/download/article-file/278068) | Tarhana, kuru (Kahramanmaraş, 13 işletme) | CC BY-NC 4.0 |
| [Sayaslan A, Akarçay E, Tokatlı M (2016). Kavrulmuş Mısır, Buğday ve Nohut (Leblebi) Çerezlerinin Beslenme Açısından Önemli Karbonhidrat Fraksiyonları. Akademik Gıda, 14(3):284-292.](https://dergipark.org.tr/tr/download/article-file/1186212) | Leblebi, sarı (piyasa, 3 üretici karışımı); Leblebi, beyaz (piyasa, 3 üretici karışımı) | CC BY-NC 4.0 |
| [Yıldız O (2013). Physicochemical and sensory properties of mulberry products: Gümüşhane pestil and köme. Turkish Journal of Agriculture and Forestry, 37(6):762-771.](https://doi.org/10.3906/tar-1301-41) | Pestil, dut (Gümüşhane, geleneksel üretim); Köme (cevizli sucuk), dutlu (Gümüşhane) | belirsiz |
| [Karataş N, Şengül M (2018). Dut Pekmezinin Bazı Kimyasal ve Fiziksel Özellikleri ile Antioksidan Aktivitesi Üzerine Depolamanın Etkisi. Türk Tarım ve Doğa Bilimleri Dergisi, 5(1):34-43.](https://dergipark.org.tr/en/download/article-file/407853) | Dut pekmezi, geleneksel (Erzurum Tortum, 15 köy örneği) | belirtilmemiş |

## Yöntem kaynakları

- **Ev ölçüleri (bardak, kaşık, adet, dilim):** U.S. Department of Agriculture, Agricultural Research Service. FoodData Central, SR Legacy (2018), food_portion.csv. CC0. Kullanım: USDA'nın cup/tbsp/tsp gramından yoğunluk (g/ml) çıkarılır, Türk ölçüsünün hacmiyle çarpılır; adet, dilim, diş gibi doğal birimler olduğu gibi alınır. BLS çekirdek besinlerine elle kontrol edilmiş benzer USDA besininden ödünç verilir.
- **Türk mutfak ölçülerinin hacmi:** Paşabahçe mutfak ölçü tablosu (su bardağı ~200 ml); yemek.com mutfak ölçü birimleri (çay bardağı 100 ml, yemek kaşığı 15 ml, çay kaşığı 5 ml). Tatlı kaşığı 10 ml yaklaşık. Kullanım: veri/olculer/turk_olculeri.json; tartım gelince yalnız ml değişir.
- **Kızartmada yağ emilimi:** Bognár, A. (2002). Tables on weight yield of food and retention factors of food constituents for the calculation of nutrient composition of cooked foods (dishes). BFE-R-02-03, Bundesforschungsanstalt für Ernährung, Karlsruhe. Kullanım: Kızartma seçildiğinde emilim tahmini (tablo 10–13, 21, 23, 31); her zaman 'tahmini' etiketiyle gösterilir.
- **Yumurta adedinin grama çevrilmesi:** Türk Gıda Kodeksi Yumurta Tebliği (Tebliğ No: 2014/55), M boy 53–63 g; FAO besin tablosu kabuk atığı %11. Kullanım: 1 yumurta = 50 g yenen kısım (Kemal onayı, 10.12.2026).
- **Yumurta sarısı adedinin grama çevrilmesi:** USDA FoodData Central SR Legacy 172184, 'Egg, yolk, raw, fresh', porsiyon: 1 large = 17 g. Kullanım: 1 yumurta sarısı = 17 g (Kemal onayı, 10.12.2026).
- **Limon adedinin grama çevrilmesi:** USDA FoodData Central SR Legacy 167746, 'Lemons, raw, without peel', porsiyon: 1 fruit (2-1/8" dia) = 58 g. Kullanım: 1 limon = 58 g yenen kısım (Kemal onayı, 10.12.2026).
- **Maydanoz demetinin grama çevrilmesi:** Tokat Gaziosmanpaşa Üniversitesi kamu ihale şartnamesi (2019): 'Her maydanoz demetinin ağırlığı yaklaşık 100 gram olmalıdır' (birim ağırlık 100–180 g; TS 1816'ya atıf). Kullanım: 1 demet maydanoz = 100 g (Kemal onayı, 10.12.2026; dereotu demeti için kaynak yok, tartım bekliyor).
