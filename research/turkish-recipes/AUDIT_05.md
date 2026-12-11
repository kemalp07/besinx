# Denetim 05 — V6: MEB kaynak satırı kurtarma

V5 ile karşılaştırıldığında 96 tarifte 110 satır tamamlandı: 77 miktar, 33 zaten gramı bulunan besin eşleşmesi. 1.057 kaynak satırının 683'ünde sayı/kesir bulundu; bu sayı otomatik olarak güvenli gramaja çevrilebilecek satır sayısı değildir. Her 110 düzeltmenin kaynak HTML sayfasında bulunduğu yerel üç ZIP içerisinde yeniden kontrol edildi. Tarif anlatımı veya kaynak arşivi paylaşılmadı. Kaynak sayfası, satır numarası, özgün satır SHA-256, gramaj ve yöntem mevcut.

| Ölçüt | V5 | V6 |
|---|---:|---:|
| Tam girdi | 121 | 126 |
| Kısmi | 404 | 399 |
| 29 alan dolu | 100 | 105 |
| İnceleme satırı | 1346 | 1236 |
| Yayıma onaylı | 0 | 0 |

Yeni tam girdiler: MEB1-255, MEB2-223, MEB2-243, MEB2-251, MEB3-269. Önceki 121 tam girdinin besin toplamları değişmedi. 57 aktarım adayı V5 listesinde kalır; yeni beş tarif yayıma uygunluk açısından değerlendirilmedi.

## Kaynaklar ve varsayımlar
- Önceden kaynaklandırılmış ev ölçüleri (source_index.json) kullanıldı; fincan ölçeklemesi 60/200 varsayımıdır. Hacim ve doluluk ölçümleri gerçek tartım değildir.
- USDA SR28, parsley fresh 11297: 10 dal 10 g, 240 mL doğranmış 60 g. https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg11.pdf#page=1164
- USDA Nutritive Value of Foods, kuru üzüm 145 g/240 mL (sıkıştırılmamış): https://www.ars.usda.gov/is/np/NutritiveValueofFoods/NutritiveValueofFoods.pdf#page=40
- USDA SR27 kuru kayısı yarımları 130 g/240 mL: https://www.ars.usda.gov/SP2UserFiles/Place/80400525/Data/SR27/reports/sr27fg09.pdf#page=127
- USDA survey codebook kuru incir 19 g/adet: https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/8586/csfii85_4days_codebook.pdf#page=593 (tane büyüklüğü değişir).
- Üzüm pekmezi yoğunluğu 1.33–1.43 g/mL, aralık ortası 1.38 kullanıldı. https://dergipark.org.tr/en/pub/ankutbd/article/786470 . BLS S157000 üzüm şurubu yalnız bileşim vekili; türü belirtilmeyen pekmez üzüm senaryosu; kesin Türkiye analizi değil.
- MEB1-255 kaynağın izin verdiği kuzu kıyması seçeneği, diğer varyantı temsil etmez. MEB3-269 kaynak başlığında karahindiba olarak tanımlandı, USDA 169226; bitki kimliği ve yenilebilir kısım yayımdan önce doğrulanmalı.
- Buğday nişastası mısır nişastasına dönüştürülmedi. Bazı eşleştirmeler, ürün çeşidi/yağ türü ve işleme durumu için vekildir. Un/nişasta ile açma, yağla yağlama, pişirme kayıpları ve net yenilen miktar belirsizdir. Kaynakta miktar-ölçü çelişkisi bulunan satırlar bekletildi.
- Açık kalan 980 orijinal miktar satırı: miktar hiç belirtilmemiş olanlar, belirsiz ölçüler, alternatifler, eksik çekirdek profiller ve karışımlar. Bilinmeyen miktar uydurulmadı; baharatları topluca sıfırlamadık.

## Çalıştırma
`python research/turkish-recipes/audit.py` (V6) veya `--v5` (önceki sonuç). Yerel 525 kayıt üzerinde test edildi. Ana dal, çekirdek CSV ve uygulama değiştirilmedi. Lisans/yayımlama onayı bekleyen konular sürüyor.
