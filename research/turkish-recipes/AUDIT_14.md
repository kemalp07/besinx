# AUDIT 14: Kalan tariflerin standart ölçülerle doldurulması ve porsiyon değerleri

Tarih: 2026-12-12. Araştırma dalı, yayın onayı yok (release_approved = false). Ana dal ve çekirdek besin dosyası değişmedi.

## Ne kararlaştırıldı

Kemal ile 12 Aralık'ta anlaşılan yaklaşım:

1. Ana değer **porsiyon başına değer**dir: çiğ malzeme toplamı / porsiyon sayısı (en az ve en çok porsiyona göre iki değer).
2. Pişmiş 100 g değeri ikincildir. Yalnızca V13'te kaynaklı verim katsayısı olan tariflerde verilir; diğerlerinde boş bırakılır, diyetisyen tartılmış pişmiş ağırlığı girebilir. Çiğ kütleye göre 100 g değeri ayrıca, adıyla etiketli olarak verilir.
3. Kalan 371 eksik tarifte yalnızca eksik miktarlar standart ev ölçüleriyle doldurulur. Çözülemeyen satır sıfır sayılmaz, gerekçesiyle işaretlenir.

## Sayılar

| Ölçüt | V13 | V14 |
|---|---|---|
| Tam girdili tarif (bütün satırlar dolu) | 154 | 173 |
| Yalnızca miktarı yazılmamış tuz, baharat ya da su satırı kalan tarif (işaretli) | yok | 37 |
| Toplam hesaplanabilir tarif | 154 | 210 |
| 29 besini tam | 144 | 192 |
| Tutarlılık kontrollerinden geçen | 138 (pişmiş) | 192 (çiğ toplam) |
| Porsiyon değeri hesaplanan (kontrol geçti, porsiyon sayısı var) | | 147 |
| Porsiyon değeri inceleme notu olmadan hazır | | 137 |
| Kaynaklı verimle pişmiş 100 g değeri | 35 | 35 |
| Hâlâ eksik tarif | 371 | 315 |
| Yayın onayı | 0 | 0 |

Eksik tariflerden 56'sı tamamlandı (19'u bütün satırları dolu, 37'si yalnızca işaretli tuz, baharat ya da su satırıyla). Bunların 48'inin 29 besini tam ve hepsi kontrolden geçti. 31'inde porsiyon değeri var, 17'sinde kaynakta porsiyon sayısı yazmadığı için yalnızca tarif toplamı var.

## Standart ölçü katmanı (standard_measure_v14.json)

177 satır dolduruldu, 132 tarife dokunuldu. Her satırda kaynağı, katsayısı ve güven basamağı yazılı:

| Basamak | Satır | Anlamı |
|---|---|---|
| from_recipe | 30 | Gram tarifte yazılı, yalnızca besin eşleşmesi eklendi |
| metric | 13 | Tarif g, kg, ml ya da litre veriyor |
| catalog | 27 | Kataloğun besine özel kuralı (tez, TÜBER, FAO, USDA, fotoğraf kataloğu) |
| density | 36 | Standart kaşık ya da bardak hacmi × besine özel yoğunluk (katalogdan ya da kataloğun bardak ağırlığından türetilmiş) |
| category | 22 | Standart hacim × geniş grup yoğunluğu: sıvı 1,0; yağ 0,92; pekmez 1,4; tahıl ve bakliyat 0,8; toz baharat 0,5 g/mL |
| category_assumption | 23 | Kaynaksız varsayım: doğranmış sebze 0,5 g/mL, doğranmış taze ot 0,2 g/mL, bir tutam 0,3 g |
| analog | 26 | Benzer besinin adet ya da demet ağırlığı: demet 75 g (katalogdaki maydanoz, dereotu, roka), biber adedi 25 g (sivri biber) |

Standart hacimler kataloğun hacim tablosundan: su bardağı 200, çay bardağı 100, yemek kaşığı 15, tatlı kaşığı 10, çay kaşığı 5, kâse 200, kahve fincanı 60 mL. Ölçüsü belirtilmemiş "kaşık" yemek kaşığı sayıldı ve işaretlendi.

Besin eşleşmesi önce önceki katmanlarda doğrulanmış eşleşmelerden alındı. 47 etiket için V14'te yeni eşleşme yazıldı (dosyada `curated_food_map`, her birinde çekirdek besinin adı ve vekil olup olmadığı yazılı). Örnekler: çarliston biber → yeşil tatlı biber (vekil), az yağlı kıyma → %90 yağsız dana kıyma, kuşbaşı et → önceki "dana eti" eşleşmesi, genel "yağ" → ayçiçek yağı (vekil).

## Bilinçli değişiklikler ve gerekçeleri

- V13'ün alabalık profil düzeltmesi (TEZ 001 ile 003) ve kaynakla kontrol edilmiş iki miktar düzeltmesi (MEB2-259 tereyağı 83,33 g, MEB3-147 yağ 45,4 g) porsiyon hesabında da uygulandı. Böylece çiğ toplamlar V13 ile aynı kaynaklara dayanıyor.
- Porsiyon değeri çiğ malzeme toplamından hesaplanıyor; pişirme kaybı katsayısı porsiyon değerine uygulanmadı. V13'ün pişmiş ve kaynaklı verimli 100 g değerleri ayrıca korunuyor.
- Miktarı yazılmamış tuz, baharat ve su satırları toplamlara katılmadı ve her tarifte uyarı olarak duruyor. Tuz zaten önceki sürümlerde aynı şekilde işaretleniyordu.

## Kontroller

- Atwater enerji oranı, şeker ≤ karbonhidrat, yağ asitleri ≤ toplam yağ, enerji yoğunluğu, 100 g'da su ≤ 100 g, negatif değer yok, karışım değeri malzemelerin aralığında, kütle dengesi (protein + yağ + karbonhidrat + lif + su ≤ 103 g / 100 g). 192 tarifin hepsi geçti. Yeni tariflerde Atwater oranı 0,975 ile 1,12 arasında.
- Birlik testi: 4844 besin değerinde porsiyon betiğinin toplamı, denetim betiğinin toplamıyla aynı.
- İnceleme notları (filtre değil, değerler yine verilir):
  - 21 tarifte 200 g ve üstü yağ satırı var. Kızartma yağı tümüyle sayılmış olabilir, emilen miktar kaynakta yok.
  - 10 tarifte porsiyon başına enerji 1000 kcal'i aşıyor. 6'sının porsiyon sayısı V13'te sayfadan kontrol edildi; 4'ü yeni (MEB2-023 Çi Börek, MEB2-099 Lokum Pilavı, MEB2-101 Mantı, MEB2-141 Şam Böreği). Çi Börek'te 920 g kızartma yağı tümüyle sayıldığı için değer yüksek.

## Hâlâ eksik olan 315 tarif neden eksik

Açık kalan satırların nedeni (sıfır sayılmadı):

| Neden | Satır |
|---|---|
| Çekirdek veritabanında karşılığı olan besin yok (nar ekşisi, ebegümeci, madımak, merevcen otu gibi yöresel otlar, tarhana çeşitleri, kemikli et, sakatat) | 385 |
| Kaynakta hiç miktar yok ("yeterince", "kızartmak için") | 101 |
| Adet, dilim ya da dal ağırlığı için kaynak yok (yufka, kesme şeker, enginar, tavuk göğsü adedi) | 46 |
| Bir satırda birden çok besin, payı belli değil | 28 |
| Hacim verilmiş ama yoğunluk yok (çam fıstığı, kuş üzümü, et suyu kâsesi) | 13 |
| Miktar var, birim yok | 6 |
| Engellenmiş çekirdek besin | 2 |

166 tarifte yalnızca bir satır eksik. Bunların çoğunu açacak adım, yöresel besinlere çekirdek veritabanında profil eklemek (örneğin nar ekşisi 11 tarifte geçiyor).

## Dosyalar

- `build_v14.py`: standart ölçü katmanını kurar, `standard_measure_v14.json` yazar.
- `portion_v14.py`: V14 katmanıyla bütün tarifleri yeniden hesaplar, kontrolleri çalıştırır; `portion_v14_results.json`, `portion_v14_results.csv`, `portion_v14_summary.json` yazar.
- Önceki sürümlerin dosyaları değişmedi.
