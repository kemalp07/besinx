# Aşamalı kabul — V6

Hedef: tarifleri tek bir kaynakta eksik bilgi olduğu için sonsuza dek bekletmek yerine bağımsız standart reçetelerle karşılaştırmak. Ana dal ve yayın onayı değişmez.

- A: standartlaştırılmış, doğrulanmış, yenilebilir gramaj, porsiyon, pişirme verimi/korunma ve kaynak izinleri kontrol edilmiş. Şu an 0.
- B (girdi ön incelemesi): tam girdi, 29 alan mevcut, yeni mikrobesin imputasyonu yok. V6 91; mevcut çekirdek profiller ve ölçüler yine vekil/tahmin içerebilir; A veya yayın onayı değildir.
- C (girdi ön incelemesi): tam girdi fakat eksik mikrobesin veya kaynaklı besin alanı tahmini var. V6 35. C'nin yayıma uygunluğu ayrıca doğrulanır.
- D: eksik girdi, V6 399. Alternatif reçetelerden kaynaklı aralık, porsiyon oranı ve uygun malzeme kimliği ile C'ye geçebilir. Kaynaksız miktar, sıfır veya sağlık iddiası üretilmez.

## Baharat duyarlılığı
V6: 73 açık satır/69 tarif yalnız kesin kuru çeşni veya tuz-çeşni satırları olarak sınıflandı; 3 tarifin diğer girdileri tam. Geniş senaryoda 121 satır/108 tarif, 5 tarifin diğer girdileri tam. V7 PR #4'ün 92 satırı çıkarıldığında aynı 3/5 tarif elde edildi; V7 henüz birleştirilmedi. Bu senaryolar gerçek besin toplamı değildir, eklenen tuzu ve baharatı sıfır saymaz. K vitamini, sodyum ve diğer mikrobesinler etkilenebilir. Miktarı belli olan baharatlar, taze sebze, yağ, salça ve ana malzemeler dışlanmaz. Belirsiz nane/kırmızıbiber geniş senaryoda ayrıca işaretli.

Yeni adaylar: MEB1-023, MEB1-081, MEB3-209; geniş senaryo MEB1-099, MEB1-103. Adaylar D olarak kalır; bir başka tariften miktar aktarılacaksa, öğün/porsiyon ve ana malzeme oranı doğrulanmalı. Örneğin Kültür Portalı Çatal Aşı tarifinde tuz miktarı var: https://kulturportali.gov.tr/turkiye/corum/neyenir/catal-asi ; farklı tarif formülasyonu olduğundan otomatik aktarılmaz.

## C standardizasyon süreci
1. Özgün tarif ve en az iki uygun alternatif reçete araştır; aynı yöre, yemek formu ve pişirme durumunu kontrol et.
2. Gramajları aynı ham girdiler/porsiyon ölçeğine çevir; kaynaklar arası aralık ve merkezi tahmini kaydet; özgün tarifi değiştirmek yerine variant oluştur.
3. Belirsiz yağ, ana malzeme, kemikli et veya su için rastgele tahmin yapma; yenilebilir kısım, su/hamur oranı, yağ emilimi veya verim için kaynaklı katsayı kullan.
4. Çeşni miktarı küçük olsa dahi besin alanı bazında belirsizliği taşı; özellikle sodyum ve vitamin K için sıfır varsayma. Bu aşamada sadece bilinen girdilerin toplamı hesaplanabilir.
5. Yeni kaynak, satır, aralık, yöntem ve belirsizlikleri kaydet; ardından bağımsız denetim ve yayın izni kontrolü.

`python research/turkish-recipes/confidence_review.py` mevcut girdi sınıflarını ve duyarlılık adaylarını yeniden üretir. V6 denetimi ve 57 eski aktarım adayı değişmedi.
