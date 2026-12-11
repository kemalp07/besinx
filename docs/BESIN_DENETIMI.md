# Besin verisi denetimi

`veri/besin_veri/besin_denetim.py` üretir. 9.076 besin tek tek kontrol edildi. Değer değiştirilmez; yalnız raporlanır. Ölçütler betiğin başında yazılı.

## Sonuç

| Sınıf | Besin | Anlamı |
|---|---:|---|
| Temiz | 8.858 | Hiçbir ölçütte bulgu yok |
| Açıklandı | 152 | Tutarsızlık var ama bilinen bir nedeni var (alkol. organik asit. tatlandırıcı. yüksek lif...) |
| Bilgi | 0 | Hata değil: aynı kaynakta aynı Türkçe adlı başka besin var |
| Sorun | 66 | Bakılması gereken |

## Kaynağa göre sorun

| Kaynak | Besin | Sorun | Oran |
|---|---:|---:|---:|
| BLS_4_0 | 3.814 | 60 | %1.6 |
| USDA_FOUNDATION | 392 | 3 | %0.8 |
| USDA_SR | 4.870 | 3 | %0.1 |

## Açıklanan enerji farklarının nedenleri

- alkol: 64
- lif / özel Atwater katsayısı: 56
- şeker alkolü / tatlandırıcı: 15
- organik asit: 6
- tuz / katkı maddesi, kaynak mantıksal sıfırı boş bırakmış: 4
- kaynakta yuvarlama (yoğunluk ~1, su 100 g'ı ≤ %1 aşıyor): 3
- lesitin / fosfolipit: 1

## Sorunlu besinler

| Kaynak | Ad | Bulgu |
|---|---|---|
| BLS_4_0 | Alabalık, buğulanmış | A: yağ asitleri toplamı (7,8 g) toplam yağdan (7,3 g) fazla |
| BLS_4_0 | Alabalık, yağsız fırında kızartılmış | A: yağ asitleri toplamı (9,9 g) toplam yağdan (9,2 g) fazla |
| BLS_4_0 | Alabalık, yağsız tavada kızartılmış | A: yağ asitleri toplamı (9,2 g) toplam yağdan (8,6 g) fazla |
| BLS_4_0 | Alabalık, çiğ | A: yağ asitleri toplamı (8,2 g) toplam yağdan (7,6 g) fazla |
| BLS_4_0 | Alabalık, ızgara | A: yağ asitleri toplamı (10,1 g) toplam yağdan (9,4 g) fazla |
| BLS_4_0 | Amarant, buğulanmış | A: yağ asitleri toplamı (1,2 g) toplam yağdan (0,3 g) fazla |
| BLS_4_0 | Amarant, yağsız tavada kızartılmış | A: yağ asitleri toplamı (1,7 g) toplam yağdan (0,5 g) fazla |
| BLS_4_0 | Bal kabağı, buğulanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 107,2 g |
| BLS_4_0 | Bal kabağı, fırınlanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 107,2 g |
| BLS_4_0 | Bal kabağı, haşlanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 107,3 g |
| BLS_4_0 | Bal kabağı, kısık ateşte, yağsız | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 107,2 g |
| BLS_4_0 | Bal kabağı, yağsız, tavada kızartılmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 107,0 g |
| BLS_4_0 | Balkabağı (C. pepo), çiğ | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 107,2 g |
| BLS_4_0 | Balık, tuzlanmış, kurutulmuş | A: yağ asitleri toplamı (1,7 g) toplam yağdan (0,7 g) fazla |
| BLS_4_0 | Beyaz halibut, buğulanmış | A: yağ asitleri toplamı (7,4 g) toplam yağdan (5,5 g) fazla |
| BLS_4_0 | Beyaz halibut, dondurulmuş, buğulanmış | A: yağ asitleri toplamı (7,2 g) toplam yağdan (5,4 g) fazla |
| BLS_4_0 | Bezelye, buğulanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 106,0 g |
| BLS_4_0 | Bezelye, fırınlanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,8 g |
| BLS_4_0 | Bezelye, yağsız, tavada kızartılmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,9 g |
| BLS_4_0 | Bezelye, çiğ | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 106,1 g |
| BLS_4_0 | Chia tohumu | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 106,7 g |
| BLS_4_0 | Halibut balığı, dondurulmuş, yağsız tavada kızartılmış | A: yağ asitleri toplamı (8,7 g) toplam yağdan (6,6 g) fazla |
| BLS_4_0 | Halibut balığı, yağsız tavada kızartılmış | A: yağ asitleri toplamı (8,7 g) toplam yağdan (6,6 g) fazla |
| BLS_4_0 | Halibut, haşlanmış | A: yağ asitleri toplamı (8,3 g) toplam yağdan (6,2 g) fazla |
| BLS_4_0 | Halibut/Ak halibut, dondurulmuş | A: yağ asitleri toplamı (7,7 g) toplam yağdan (5,8 g) fazla |
| BLS_4_0 | Halibut/Ak halibut, çiğ | A: yağ asitleri toplamı (7,7 g) toplam yağdan (5,8 g) fazla |
| BLS_4_0 | Hamsi, yağsız pişirilmiş (fırında) | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 109,0 g |
| BLS_4_0 | Hamsi, yağsız pişirilmiş (tavada) | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 109,0 g |
| BLS_4_0 | Hamsi, çiğ | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 109,1 g |
| BLS_4_0 | Hamsi, ızgara | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 108,8 g |
| BLS_4_0 | Istavrit, buğulanmış | A: yağ asitleri toplamı (5,4 g) toplam yağdan (4,5 g) fazla |
| BLS_4_0 | Istavrit, tavada yağsız kızartılmış | A: yağ asitleri toplamı (5,7 g) toplam yağdan (4,8 g) fazla |
| BLS_4_0 | Kuru fasulye, haşlanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,2 g |
| BLS_4_0 | Kuşburnu, çiğ | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,3 g |
| BLS_4_0 | Maltoz içeren glikoz şurubu | E: enerji 413 kcal, makrolardan hesaplanan yaklaşık 318 kcal (fark +95) |
| BLS_4_0 | Maya, taze, preslenmiş | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 115,3 g |
| BLS_4_0 | Patates, soyulmamış, dondurulmuş | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Soya fasulyesi filizi, çiğ | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 106,0 g |
| BLS_4_0 | Sprey krema/çırpılmış krema, şekerli, en az %30 yağlı | A: yağ asitleri toplamı (30,7 g) toplam yağdan (30,0 g) fazla |
| BLS_4_0 | Tam yağlı soya unu | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 112,7 g |
| BLS_4_0 | Tamarillo, çiğ | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Ton balığı, konserve, yağlı, süzülmüş | A: yağ asitleri toplamı (12,3 g) toplam yağdan (10,4 g) fazla |
| BLS_4_0 | Tortilla cipsi (Nachos) | A: yağ asitleri toplamı (21,8 g) toplam yağdan (21,2 g) fazla |
| BLS_4_0 | Yeşil dolmalık biber, haşlanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Yoğurt, en az %3,5 yağlı, kuruyemiş ilaveli, şekerli | A: yağ asitleri toplamı (4,7 g) toplam yağdan (3,7 g) fazla |
| BLS_4_0 | Yumurtalı makarna, haşlanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 109,0 g |
| BLS_4_0 | Yumurtalı makarna, haşlanmış, fırınlanmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 108,8 g |
| BLS_4_0 | Yumurtalı makarna, haşlanmış, yağsız tavada kızartılmış | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 108,9 g |
| BLS_4_0 | Çin ıspanağı, çiğ | A: yağ asitleri toplamı (1,2 g) toplam yağdan (0,3 g) fazla |
| BLS_4_0 | Ördek budu, derili, dondurulmuş, yağsız kısık ateşte pişmiş | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,3 g |
| BLS_4_0 | Ördek budu, derili, dondurulmuş, yağsız kızartılmış (fırın) | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Ördek budu, derili, dondurulmuş, yağsız kızartılmış (tava) | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Ördek budu, derili, dondurulmuş, ızgara | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Ördek budu, derili, yağsız kısık ateşte pişmiş | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,3 g |
| BLS_4_0 | Ördek budu, derili, yağsız kızartılmış (fırın) | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Ördek budu, derili, yağsız kızartılmış (tava) | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Ördek budu, derili, ızgara | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,1 g |
| BLS_4_0 | Ördek but, derili, dondurulmuş | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,4 g |
| BLS_4_0 | Ördek but, derili, çiğ | T: su, protein, yağ, karbonhidrat ve lif toplamı 100 g'da 105,4 g |
| BLS_4_0 | İstavrit, çiğ | A: yağ asitleri toplamı (5,4 g) toplam yağdan (4,5 g) fazla |
| USDA_FOUNDATION | Avokado, hass, soyulmuş, çiğ | A: yağ asitleri toplamı (21,7 g) toplam yağdan (20,3 g) fazla |
| USDA_FOUNDATION | Beyaz ekmek, ticari | A: yağ asitleri toplamı (4,6 g) toplam yağdan (2,8 g) fazla |
| USDA_FOUNDATION | Kinoa, patlatılmış | A: yağ asitleri toplamı (9,5 g) toplam yağdan (6,8 g) fazla |
| USDA_SR | Dana eti, gerdan rosto, kemiksiz, yağlı-yağsız, 0" yağ, select, çiğ | A: yağ asitleri toplamı (11,3 g) toplam yağdan (10,7 g) fazla |
| USDA_SR | Dana, gerdan, kemiksiz, sadece yağsız et, yağsız, select kalite, çiğ | A: yağ asitleri toplamı (9,1 g) toplam yağdan (5,4 g) fazla |
| USDA_SR | Hindi, perakende parça, göğüs, sadece et, solüsyon eklenmiş, çiğ | A: yağ asitleri toplamı (7,2 g) toplam yağdan (2,5 g) fazla |

## Boş değer oranı (besin ögesi başına)

Boş = ölçülmemiş; sıfır değildir. Arayüzde «veri yok».

| Öge | Boş |
|---|---:|
| vit_k_ug | %28.4 |
| vit_e_mg | %20.2 |
| vit_d_ug | %19.5 |
| seker_g | %16.8 |
| folat_ug_dfe | %9.9 |
| vit_a_ug_rae | %6.8 |
| vit_b12_ug | %6.6 |
| tekli_doymamis_g | %6.6 |
| vit_c_mg | %6.3 |
| lif_g | %5.5 |
| coklu_doymamis_g | %5.4 |
| kolesterol_mg | %4.8 |
| doymus_yag_g | %4.6 |
| vit_b6_mg | %3.6 |
| riboflavin_mg | %3.6 |
| tiamin_mg | %3.3 |
| niasin_mg | %3.3 |
| cinko_mg | %2.0 |
| magnezyum_mg | %1.4 |
| fosfor_mg | %1.4 |
| potasyum_mg | %1.2 |
| sodyum_mg | %0.7 |
| demir_mg | %0.7 |
| kalsiyum_mg | %0.6 |
| su_g | %0.1 |
| yag_g | %0.0 |
| protein_g | %0.0 |
| karbonhidrat_g | %0.0 |
| enerji_kcal | %0.0 |
