# V20 – Kaynaklı toplu tarif tamamlama

Araştırma dalı; yayın onayı yok. Çekirdek CSV değişmedi.

- V19 313/525 → V20 386/525 (+73). 261 strict, 125 flagged.
- 291 tarif 29 besin tam ve QC geçer; 95 makro adayından 94 uygulanabilir kısmi QC geçer. 213 tam, 59 kısmi tarifte porsiyon sayısı ve hesap vardır.
- 75 yeni miktar/besin eşleştirmesi, 10 etiketli küçük bileşen istisnası. 9 ek profil; doğrudan analiz, ürün etiketi ve açıkça belirtilen model/proxy ayrı. Eksik mikrobesinler null.
- 7 yüksek yağ kaydı MEB kaynak yöntemi üzerinden ayrıca incelendi. Kuru Tava için listelenen 460 g kızartma yağı yerine 51.8 g emilim senaryosu kullanıldı; Borana ve diğer kızartma senaryolarında yalnız kızartılan kütle esas alındı. Ölçüm değildir.
- 6659 birim/tutarlılık karşılaştırması; önceki tamamlanmış tariflerin hiçbiri kaybedilmedi; etkilenmeyen V19 toplamları değişmedi.
- Madımak analizindeki yüksek demir değerini kaynağıyla koruduk; genellenebilirliği belirsiz, inceleme gerekir. Bakla kısmi QC, sitrik asitin su değeri bilinmediğinden geçmedi. 31 enerji/porsiyon uyarısı kalıyor.
- 139 tarif eksik, 93 tek eksikli. Her tarifin eksik satır ve nedeni portion_v20_index.csv içinde. Pişmiş 100 g değeri diye çiğ girdi hesabını sunmayın; kaynaklı pişme verimi mevcut 35 tarif değişmedi. Yayın/izin ve porsiyon incelemeleri ayrı.
- V20 hesapları yeniden üretmek için önceki V15–V19 katmanları ve sonuçları mevcut olmalı, ardından python portion_v20.py çalıştırılmalı. batch_overlay_v20.json kaynak URL, miktar varsayımları ve profil kökenlerini içerir. 

Bu sürümde eklenen profiller: madımak, çiriş, ebegümeci, kaldirik, tarhana, kaymak, az yağlı beyaz peynir, sarımsaklı yoğurt, kuru dut. Bunların bazıları kısmi veya modeldir; ölçülmüş eksiksiz profil olarak sunulmaz.
