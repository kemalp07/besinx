# V22 – Bağımsız tarif güvenilirliği ve yayın güvenliği denetimi

V21 ve çekirdek veriler değişmedi. Yeni V22 alanları öncekilerin üzerine ayrı denetim olarak üretilir; V21 eski alanları tarihsel karşılaştırma içindir. Main ve uygulama entegrasyonu yok; hiçbir tarif yayın onayı almadı.

## Sonuç
- 525 kayıt; 482 hesaplanabilir girdi (43 eksik); V21'in 12.590 bilinen besin değeri yeniden hesaplanarak birebir/yuvarlama toleransı içinde doğrulandı.
- 43 tarifte 43 satır düzeltmesi; 35 tarifteki etkili bileşen profili tutarsızlığı giderildi (kütle>103, şeker>karbonhidrat, yağ asitleri toplamı vb. test edilen alanlarda). Çekirdek profil dosyasına dokunulmadı.
- 325 tam 29 öğeli QC geçer, 156 kısmi QC geçer, 1 kısmi QC geçmez (Bakla: sitrik asit su alanı eksik).
- 60 öncelikli inceleme/hold, 422 araştırma tahmini, 43 eksik. Bu kategoriler yayın izni değildir.
- 190 tarifte sodyum bilinmiyor/yalnız subtotal (V21 109 uyarıya sahipti); izinli eksik tuz satırları dahil edildi. 27 eski per_portion_ready kaydı da bu uyarıyı alıyor.
- 149 hesaplanabilir tarifte kaynak porsiyon sayısı yok; 38 yüksek kaynak porsiyon enerjisi, 4 mikrobesin/porsiyon tanı uyarısı. Yüksek enerji tek başına veri hatası değil.
- 34 eski pişmiş 100g senaryosu, tüm 29 ham girdi alanları ve kütle kontrolü sonrası korunuyor; Supangle süt değişimi nedeniyle eski pişmiş değer geçersiz. Diğer 448 hesaplanabilir tarifte yeterli kaynaklı pişme verimi yok.

## Kaynak incelemesi
- 435 MEB sayfasının porsiyon başlığı otomatik olarak kaynakla karşılaştırıldı: 270'inde uyum, 165'inde sayı yok. Ev Baklavası 8 ile 12 kişilik ifadesi manuel doğrulandı.
- 90 tez kaydının sayfa başlığı kontrol edildi: 30 standart tek porsiyon, 60 değişiklik varyantı. Alabalık ve Supangle tabloları görsel olarak incelendi, net gramlar uyumlu. Tüm 90 tablonun hücrelerini yeniden elle doğruladığımız iddia edilmez.
- 38 yüksek enerji tarifinin kaynak porsiyon sayıları teyit edildi; sayının kaynakta yazması uygun porsiyon kütlesini kanıtlamaz.
- Beypazarı Güveci kişi başına 100g pişmiş et x4, önceki 100g toplam/çiğ eşleşmesi düzeltildi. MEB1 p131.
- Etli Ekmek MEB2 p37: iki un satırı, yöntem tek hamur. İki alternatif senaryo hesaplandı, hangisinin doğru olduğu belirlenmeden hold; eski toplam yayınlanmamalı.
- Isırgan Sızbalı MEB3 p111: haşlama suyu süzülüyor. Ham mikrobesin toplamı pişmiş yemek diye servis edilemez.
- Madımak MEB3 p171: kaynak servis sarımsaklı yoğurdu belirtir, listede miktarı yok. Analizde yüksek demir ölçümü ayrıca hold.
- BLS çiğ ısırgan C vitamini 333mg/100g, bağımsız literatürde farklı değerler: https://pmc.ncbi.nlm.nih.gov/articles/PMC8065540/ ve https://pmc.ncbi.nlm.nih.gov/articles/PMC4745470/. Otomatik olarak hiçbir yüksek değer sıfırlanmadı.
- Ciğer retinol uyarısı ile bitkisel A vitamini ayrımına dikkat: https://ods.od.nih.gov/factsheets/VitaminA-HealthProfessional/
- FAO INFOODS: pişme verimi ve besin korunumu uygulanmalı, eksik alan sıfıra dönüştürülmemeli: https://www.fao.org/4/y4705e/y4705e15.htm ve https://www.fao.org/fileadmin/templates/food_composition/documents/Guidelines_data_checking_final_oct2012.pdf

## Çalıştırma
Önce mevcut V21 katmanlarını ve portion_v21.py çalıştırarak V21 sonuçlarını üretin, ardından python safety_audit_v22.py. V22 sonuç JSON'u, özet ve indeks üretilir. Kaynak adları, gramlar ve varsayımlar değişiklik listesinde izlenebilir. V22 scripti statik kaynak belgelerine dayalı manuel hold listesini içerir; ham telifli belgeler bu dalda yoktur. Yayın kontrolü fail-closed: display alanları null; UI entegrasyonu, lisans ve gerçek pişmiş verim onayı ayrıca yapılacaktır.
