# Denetim 06 — V7: handoff satırlarından kaynaklı tamamlama

V6 ile karşılaştırıldığında 83 tarifte 92 satır tamamlandı: 57 miktar dönüşümü, 35 besin eşleştirmesi (gram değeri kaynak tarifte zaten yazılı). Girdi: `handoff_MEB1/2/3.json` ve `handoff_TEZ6.json` (1.236 açık satır). Handoff dosyaları aday bilgi olarak okundu; her değer aşağıdaki kaynaklardan birine dayanır. Kaynakta karşılığı olmayan hiçbir değer uydurulmadı, bilinmeyen sıfır sayılmadı, mevcut ölçülmüş değerlerin üzerine yazılmadı.

| Ölçüt | V6 | V7 |
|---|---:|---:|
| Tam girdi | 126 | 129 |
| Kısmi | 399 | 396 |
| 29 alan dolu | 105 | 106 |
| İnceleme satırı | 1236 | 1144 |
| Yayıma onaylı | 0 | 0 |

Yeni tam girdiler: MEB1-303 (K vitamini eksik), MEB2-093 (D, E, K eksik), MEB2-207 (29 alan dolu). Önceki 126 tam girdinin besin toplamları değişmedi. Yeni tam tariflerde Atwater oranı 0,995–1,036; hiçbir tam tarifte şeker karbonhidratı aşmıyor.

## Satır türleri

| Tür | Satır | Yöntem |
|---|---:|---|
| Besin eşleştirmesi (gram kaynakta yazılı) | 35 | Kemal onaylı `malzeme_eslesme.csv`, veri setindeki aynı malzemenin mevcut eşleşmesi veya açık vekil |
| Ev ölçüsü, mevcut faktör yeniden kullanımı | 19 | Aynı malzeme ve aynı ölçü için veri setinde zaten kullanılan faktör ve kaynağı |
| Ev ölçüsü, yeni kaynaklı dönüşüm | 38 | Aşağıdaki kaynaklar |

## Kaynaklar ve varsayımlar
- Yemek ve Besin Fotoğraf Kataloğu (net ağırlık): sivri biber orta 25 g (17–34), patlıcan büyük 186 g, yeşil soğan dal orta 23 g (15–40), taze nane dal 4 g (2–6), nane demet 33 g (24–55), pazı orta bağ 157 g (113–157). Boy belirtilmemişse orta boy kullanıldı (`household_medium_default`), aralık `mass_range_g` alanında.
- Tez ölçü tablosu (`source_index.json` → tez): yumurta adet 50 g, sıvı yağ çay bardağı 115 g / su bardağı 210 g (fındık yağına uygulandı), buğday su bardağı 185 g.
- Hacim ölçüleri (`source_index.json` → tuba): et/tavuk/kemik suyu ve sirke için mL × 1 g/mL (su yoğunluğu yaklaşımı).
- Haşlanmış yumurta için çiğ yumurta bileşimi kullanıldı. Et suyu BLS U981700 (konserve temel et suyu) vekildir; ev yapımı et suyunun sodyum ve yağı farklı olabilir.
- Kıyma türü belirtilmediğinde mevcut satırlardaki gibi dana kıyma alındı. Koyun eti BLS U886100 (but), kuzu eti USDA 172479, tel kadayıf USDA 172791 vekildir.
- Aralıklarda orta değer kullanıldı; `quantity_range` ve `mass_range_g` korunur.

## Kaynak kaydı (bağımsız kontrol için)
92 satırın tamamı `quantity_recovery_v7_provenance.csv` dosyasındadır. Her satırda: tarif ve satır numarası, MEB sayfa adresi, handoff SHA-256, handoff malzeme adı ve miktar/ölçü belirteci, kullanılan orta miktar ve aralık, g/ölçü, sonuç gram ve aralık, besin kimliği ve İngilizce adı, vekil olup olmadığı, yöntem, kaynak adresi, gerekçe ve MEB sayfasında neyin kontrol edileceği. Bu dosya MEB belgeleri üzerinden satır satır doğrulama için hazırlandı.

### Dönüşüm faktörleri (57 miktar satırı)
| Malzeme | Ölçü | g/ölçü | Kaynak | Satır |
|---|---|---:|---|---:|
| buğday | sb | 185.0 | tez | 2 |
| dövülmüş buğday | sb | 185.0 | tez | 1 |
| et suyu | lt | 1000.0 | tuba | 1 |
| et suyu | sb | 200.0 | tuba | 7 |
| fındık yağı | cb | 115.0 | tez | 1 |
| fındık yağı | sb | 210.0 | tez | 2 |
| haşlanmış yumurta | adet | 50.0 | tez | 2 |
| ince bulgur | cb | 85.0 | tez | 1 |
| iri patlıcan | adet | 186.0 | katalog | 1 |
| karabiber | ck | 2.5 | fao | 2 |
| kemik suyu | sb | 200.0 | tuba | 1 |
| köftelik bulgur | sb | 155.0 | tez | 1 |
| mısır unu | sb | 124.0 | fao_density | 1 |
| nane | demet | 33.0 | katalog | 1 |
| nohut | sb | 180.0 | tez | 1 |
| pazı | demet | 157.0 | katalog | 2 |
| sirke | cb | 100.0 | tuba | 2 |
| sirke | kf | 60.0 | tuba | 1 |
| sirke | yk | 15.0 | tuba | 3 |
| soğan | adet | 50.0 | tez | 1 |
| su | cb | 100.0 | tuba | 1 |
| sıcak su | sb | 200.0 | tuba | 1 |
| sıvı yağ | yk | 10.0 | tez | 2 |
| tavuk suyu | sb | 200.0 | tuba | 4 |
| taze nane | dal | 4.0 | katalog | 1 |
| taze soğan | adet | 23.0 | katalog | 3 |
| tereyağı | yk | 14.3 | tuba | 2 |
| toz şeker | yk | 9.0 | tez | 1 |
| un | yk | 6.0 | tez | 1 |
| yeşil mercimek | sb | 178.0 | fao_density | 1 |
| yeşil nane | demet | 33.0 | katalog | 1 |
| yeşil sivri biber | adet | 25.0 | katalog | 2 |
| yoğurt | yk | 13.0 | tez | 1 |
| yumurta | adet | 50.0 | tez | 1 |
| şeker | cb | 100.0 | tez | 1 |

## Hatalı eşleştirme: karbonat
`veri/yemekler/malzeme_eslesme.csv` 156. satırdaki KARBONAT → BLS R421200 (amonyum bikarbonat, E 503) eşleştirmesi hatalı olarak işaretlendi (`mapping_issues.json`). Yemek karbonatı sodyum bikarbonattır (NaHCO3). R421200 100 g'da 0 mg sodyum taşır; sodyum bikarbonat formül gereği 100 g'da yaklaşık 27,4 g sodyum içerir. Bu eşleştirmeyi kullanan tariflerde sodyum olduğundan düşük hesaplanır. Çekirdek besin tablosunda sodyum bikarbonat kaydı yok; düzeltme için önce kaynaklı bir bileşim kaydı eklenmeli. Araştırma katmanlarındaki 7 karbonat satırı bekletiliyor ve `audit.py` işaretli eşleştirmenin hiçbir katmanda kullanılmadığını denetliyor. Uygulama tablosu bu dalda değiştirilmedi; aynı içerik main dalında da var.

## Bekletilen satırlar (1.144)
- Ölçüsüz, karışık, alternatifli veya isteğe bağlı satırlar (519), örneğin "tuz, karabiber", "yeteri kadar".
- Kaynaklı faktörü bulunmayan ölçüler: boyu belirtilmemiş soğan, domates, ayva, enginar; yufka, ekmek dilimi; bilinmeyen ot demetleri; kâse, fincan, kaşık gibi kap boyu belirsiz ölçüler; tahin, nar ekşisi, kuş üzümü hacimleri (yoğunluk kaynağı yok).
- Besin profili veri setinde olmayanlar: biber salçası (yaklaşık 25 satır), yöresel yabani otlar, kaymak, pastırma, yöresel peynirler.
- Kemikli et (kemikli kuzu, but, kaburga) ve bütün balık: yenen kısım oranı kaynağı yok. Türü belirtilmemiş "et", "kuşbaşı et", "incik".
- Karbonat (7 satır): yukarıdaki hatalı eşleştirme nedeniyle kullanılmadı.
- Daha önce engellenen 17 satır.

## Doğrulama sınırı
MEB kaynak sayfaları bu ortamdan açılamadı. Handoff dosyalarındaki miktar ve ölçü belirteçleri özgün sayfaya karşı yeniden okunamadı; her satırda handoff SHA-256 ve sayfa adresi saklanır. Yayıma geçmeden önce bu satırlar yerel kaynak arşivinde kontrol edilmelidir.

## Çalıştırma
`python research/turkish-recipes/audit.py` (V7) veya `--v6` (önceki sonuç). Ana dal, çekirdek CSV ve uygulama değiştirilmedi.
