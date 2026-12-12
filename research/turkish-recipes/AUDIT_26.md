# V26 – Bilimsel tutarlılık denetimi

V22/V25 üzerine ayrı araştırma katmanı; main, çekirdek ve mevcut sonuçlar değişmedi, yayın onayı yok.

- 525 tarif, 482 hesaplanabilir, 43 eksik. 12.577 bilinen V22 girdi değerini yeniden üretme testi; V25'in 36 sodyum kaydının tamamı karşılaştırıldı.
- Tek formülle Atwater: 4P+9F+4CHOavailable+2fibre; 479/482 %5 içinde, 482/482 %10 içinde, medyan fark %0,755. Başlangıç 477/482 %5 içinde. Bu iç tutarlılıktır, laboratuvar doğruluğu değildir.
- 481 tarifde su+protein+yağ+kullanılabilir karbonhidrat+lif kontrolü: 103g/100g üzerinde 0; 100 üzerinde 13 (en çok ~0.83g). Kül ve alkol dahil değil, dolayısıyla FAO tam proximate kontrolü olarak sunulamaz.
- Şeker/karbonhidrat 415 değerlendirilebilir, ihlal 0. Yağ asitleri/yağ 418 değerlendirilebilir, ihlal 0. Diğerlerinde gerekli alan bilinmiyor.
- 8 tarifte düzeltme: MEB3-241 Dorak Aşı kaynakta iri doğranan 500g taze kırmızı biber, önceki toz paprika değil (toplam girdi enerjisi 1992.53 → 762.53; kaynak yöntemi listelenmeyen tuz ve su da içeriyor). Dikenucu altı tarifte 102.645g/100g profil kütlesi, negatif model külünden kaynaklanıyordu; aynı ölçülmüş kuru madde/protein ile kütle uyumlu USDA asparagus analoğu kullanıldı, doğrudan Smilax analizi diye sunulmaz. Çiriş iki çalışmada 1.22 ve 0.12g protein çelişkisi; 0.12 senaryosu yayınlanan enerji/kütle dengesiyle uyumlu, kesin değer değil; aynı bitki analiziyle mineraller/C eklendi.
- Pepeçura üzümün posası süzülüyor, girdi toplamı nihai ürün değil; kaynak yöntem uyarısı. Kalan %5 üzeri enerji farkının üçü peas ve kuru üzüm kaynak profillerinden.
- 325 tam 29 öğeli kalite kontrolü geçer, 156 kısmi geçer, 1 kısmi QC kalır (Bakla su değeri eksik). 479/482 hesaplanabilir tarifte girdi sodyumu var; miktarsız ilave tuz, salamura ve servis kayıpları belirsiz.
- En çok eksik mikrobesin K vitamini 138, E 111, D 87, B2 80, B1/B6/niasin 79. 38 yüksek porsiyon enerjisi uyarısı; 2 retinol, bir sodyum, bir demir uyarısı. V23'te yalnız 34 literatür analoğu pişmiş ağırlık hesabı var, ölçüm yok.
- FAO yönergeleri: https://www.fao.org/fileadmin/templates/food_composition/documents/Guidelines_data_checking_02.pdf ve https://www.fao.org/4/i3089e/i3089e.pdf. Bitki analizleri: https://ijnes.org/index.php/ijnes/article/download/340/311/949 ; https://dergipark.org.tr/tr/download/article-file/401817 ; https://www.academia.edu/87891074/Foxtail_lilly_Eremurus_spectabilis_M_Bieb_as_Priority_Species_of_Biodiversity_for_Food_and_Nutrition_Project_of_Turkey .
- Çalıştırma: V21/V22/V23/V25 sonuçları üretildikten sonra python science_audit_v26.py. 525 kayıt indekslenir; 482 hesap sonucu JSON üretilir, eksik 43 boş bırakılır. Tüm tariflerin bağımsız laboratuvar veya elle kaynak doğrulaması yapılmış değildir.
