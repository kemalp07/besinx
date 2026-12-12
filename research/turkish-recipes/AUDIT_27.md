# V27 – Malzeme düzeyinde pişirme ve besin korunumu

V26 girdi toplamları değişmedi. Yeni işlem katmanı araştırma senaryosudur; main/çekirdek/uygulama değişmedi, yayın onayı yok.

- 525 kayıt, 482 hesaplanabilir, 43 eksik. 3.873 etkin malzeme/bileşen satırı (V26 ile her tarifin 29 besin alanı ve satır toplamı tekrar doğrulandı).
- 154 önceki V13 yöntem kaydı + 85 yeni kaynak yöntem sınıflaması = 239 tarif. Yeni 83 MEB ve 2 tez kaydı (PDF p155, 164). 1.996 etkin malzeme satırı sınıflandırılmış, 1.024 satırda USDA Release 6 mevcut retention kodu kullanılıyor.
- Gıda grubu eski eşleşmeler, ek profil haritası ve çekirdek alt gruplarından seçiliyor; yeni grup eşleşmeleri ve analog yöntemler izlenebilir. Çiğ servis malzemesi 1.0, ısıl işlem gören malzemeye uygun RF; ardışık işlemlerde ölçülmüş ayrı katsayı yoksa baskın analog (tam çok aşamalı ölçüm değildir).
- 377 satırda mineral için koşullu kütle korunumu (ısıl işleme rağmen tüketilen bileşen tutuluyorsa, süzme/atık/salamura kaybı şüphesi yoksa); kaynak katsayı yerine bu varsayım etiketli. USDA mevcut vitamin D/E/K RF kapsamı yetersiz, ısıl işlem için 1.0 otomatik atanmadı. Bilinmeyen alan null, bilinen katkı ayrı subtotal. Makrolar geçici korunma senaryosu, süzülen katı/yağ kaybını ölçmez.
- 34 eski Bognár benzer-verim senaryosu + 4 ısıl işlemsiz montaj tabanı = 38 tahmini 100g hesabı. Kalan 201 sınıflandırılmış tarifte nihai ağırlık bilinmiyor; girdi ağırlığına bölünerek pişmiş değer gösterilmedi. Miktarsız tuz/salamura uyarısında 100g sodyum alanı null.
- 243 hesaplanabilir tarif henüz malzeme düzeyinde yöntem incelemesi bekliyor. Kaynak sayfalarından otomatik sinyaller method_review_queue_v27.json içinde; bunlar hesaplara uygulanmadı. 43 eksik tarif ayrı.
- MEB yöntemleri kaynak üzerinden paraphrase edilmiş kısa notlar; kaynak prose saklanmadı. Tez 062 peynirli makarna: haşlama/süzme, sıcak peynirli karışım, çiğ maydanoz; haşlama suyundaki tuz tutulumu bilinmiyor. Tez 071 sigara böreği: fırın, kızartma değil.
- EuroFIR: https://www.fao.org/uploads/media/EuroFIR_recipe_calculation_procedures_including_yield_and_re-2008_02.pdf ; USDA RF: https://www.ars.usda.gov/ARSUserFiles/80400525/Data/retn/retn06.pdf ; Bognár mevcut analog kaynak.
- Tekrar üretim: V21–V26 sonuçları mevcutken python cooking_pipeline_v27.py. Çıktı 482 tarifin satır katkıları ve toplamları, 525 satırlık indeks ve özet. Hiçbir sonuç ölçülmüş pişmiş değer veya yayın onayı değildir.
