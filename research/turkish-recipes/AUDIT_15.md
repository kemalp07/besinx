# AUDIT 15: V14 veri doğruluğu düzeltmesi

Tarih: 2026-12-12. Dal: `research/full-recipe-gap-audit`. Main'e ve çekirdek CSV'ye dokunulmadı. Yayın onayı yok (release_approved = false).

## Özet

| Ölçüt | V14 | V15 |
|---|---|---|
| Girdisi tam tarif (katı + izinli bayraklı) | 210 | 243 |
| V14'te tam sayılıp artık tam olmayan | – | 9 |
| V14'e göre yeni tamamlanan | – | 42 |
| 29 besin ögesi tam | 192 | 214 |
| Kalite kontrolünden geçen | 192 | 213 |
| Porsiyon değeri verilebilen (çiğ malzemeden) | 147 | 159 |
| İnceleme bayrağı olmadan hazır | 137 | 145 |
| Kaynaklı pişmiş verim (V13, girdisi değişmemiş) | 35 | 35 |
| Kızartma yağı ayrılan tarif | 0 | 9 |
| Hâlâ eksik | 315 | 282 |

Tek besin eşleşmesi eksik 118 tariften 27'si tamamlandı. 12'sinde porsiyon değeri de var. Kalanların çoğu çekirdek tabloda hiç bulunmayan bir besin bekliyor.

## 1. V14'te bulunan hatalar ve düzeltmeleri

- **Un, yağ, sebze baharat sayılıyordu.** V14, miktarı yazılmamış toz gıdaları (un dahil) "baharat" sınıfına koyup atlıyordu. V15'te yalnız miktarı yazılmamış tuz, baharat ve su atlanabilir. Un, yağ, sebze ve diğer besinler miktarsızsa tarif eksik kalır. Örnek: MEB1-007, MEB1-237, MEB2-021, MEB2-079, MEB2-247 un satırları. Un satırlarına `coating_or_dusting_amount_unknown` bayrağı kondu.
- **Miktarı yazılmış tuz atlanıyordu.** Artık sayılıyor (sofra tuzu USDA 173468, katalog kaşık ağırlıklarıyla). Örnek: MEB3-107 1 kahve kaşığı tuz = 5 g. Su bardağı veya çay bardağı ölçüsündeki kaba tuz (MEB3-091 turşu, MEB3-235 taflan tuzlusu) salamura veya kabuk tuzu olabileceği için tahmin edilmedi; satır açık kaldı.
- **Tuzun miktarı bibere aktarılıyordu.** Tek ölçünün birden çok besine ait olduğu satırlar (MEB1-113, MEB1-301, MEB1-015 vb.) artık açık kalıyor: `shared_measure_not_assignable`. Her besinin kendi ölçüsü olan satırlarda ölçüler sırayla eşleniyor. Örnek: MEB1-005 r7, pul biber 1 yemek kaşığı, tuz 1 tatlı kaşığı. İkinci besin `extra_components` olarak ayrı profiliyle toplama ekleniyor.
- **Karma kesir.** "1 ½ kg" artık 1,5 kg okunuyor. MEB3-025 domates: V14 500 g, V15 1500 g. "\ yeşil soğan 1 2 bağ" yarım bağ (MEB3-101, MEB3-133). "7, 8 adet" 7–8 aralığı (MEB2-005).
- **Taze biber baharat sayılıyordu.** "acı", "tatlı" ve adetle yazılmış "biber" artık taze biber. Kaşıkla ölçülen acı kırmızıbiber ise toz acı biber.
- **"domates, biber salçası"** artık salça okunuyor, taze domates değil (MEB1-061 r5).
- Miktarı yazılmış su ve baharatlar (sumak hariç; sumak çekirdekte yok) artık sayılıyor.

V14'e göre değişen 146 satırın her biri, eski ve yeni değeriyle, `standard_measure_v15.json` → `changes_vs_v14` içinde.

## 2. Eşleşmeyen 385 satır

V14'ün "no_core_food_match" dediği 385 satır, 10.023 çekirdek besinin tamamında yeniden arandı. "Eşleşme bulunamadı" ile "tabloda yok" artık ayrı:

| Durum | Satır |
|---|---|
| Eşleşti (V15) | 122 |
| Çekirdek tabloda gerçekten yok | 131 |
| Kimliği belirsiz (ör. "balık", "fıstık", "dolma içi") | 15 |
| Besin bulundu, ama adet ağırlığı kaynaksız | 40 |
| Besin bulundu, kaynakta miktar yok | 27 |
| Besin bulundu, birimsiz sayı | 12 |
| Besin bulundu, hacim için yoğunluk yok | 14 |
| Diğer (süs, damla, kızartma yağı, atılan su, gıda olmayan) | 24 |

Tabloda bulunmayanlar: nar ekşisi (11 satır), ebegümeci, merevcen, sumak, kaymak, tarhana çeşitleri, sucuk, işkembe, yöresel otlar (madımak, çıntar, galdirik, kenger vb.), turşular, kurutulmuş meyveler (dut, kuşburnu, vişne), yöresel peynirler. Tam liste: `standard_measure_v15.json` → `absent_in_core`.

Vekil (proxy) eşleşmeler `proxy_food` bayrağı taşır. Örnek: yufka için USDA phyllo, lavaş ve sac ekmeği için BLS buğday yassı ekmeği, dut pekmezi için üzüm pekmezi.

Yaş maya (BLS R459000) daha önce kütle dengesi tutarsızlığı nedeniyle engellenmişti; engel korundu ve MEB2-013 r4 açık kaldı.

## 3. Kaynaklı profiller (yalnız araştırma)

29 besin ögesinin çoğu bilinmediği için bu profiller toplama girmedi. Satırlar "tabloda yok" olarak açık. Ayrıntı: `literature_profiles_v15.json`.

- **Nar ekşisi:** İncedayı B, Tamer CE, Çopur ÖU (2010). Uludağ Üniv. Ziraat Fak. Derg. 24(2):37-47. Yedi Bursa markası. Toplam şeker 44,8–65,3 g/100 g; protein 0,08–1,54 g; K 450–4700 mg; Ca 71,9–1803,6 mg; Fe 1,05–22,99 mg/100 g. Dört örnekte glikoz şurubu var. Enerji, su, sodyum bildirilmemiş.
- **Kaymak:** Özbek Ç, Güzeler N, Kalender M (2021). Int J Agric Environ Food Sci 5(4):666-674. https://doi.org/10.31015/jaefs.2021.4.28. Manda kaymağı: yağ %78,0, protein %4,01, kuru madde %85,31. Mineraller mg/L olarak verilmiş.
- **Ebegümeci (Malva neglecta):** Özbakır Özer M, Aksoy M (2019). Turk J Food Agric Sci 1(1):18-23. Kuru madde %20,3. Kuru ağırlıkta protein %16,9; K 2828,6, Ca 1519,9, Fe 19,2 mg/100 g. Yağ ve lif yok.
- **Madımak:** Güzelsoy NA ve ark. (2017). Anadolu J AARI 27(2):39-45. Yalnız kül 3,05 g, lif 9,52 g, demir 37,4 mg/100 g (baz belirtilmemiş). Profil için yetersiz. PubMed'de taze yaprak bileşimi bulunamadı. Coban F ve ark. (2021, https://doi.org/10.56042/ijtk.v20i1.28438) özetinde sayı yok. Cankurtaran-Kömürcü ve Bilgiçli (2026, https://doi.org/10.1007/s11130-026-01518-9) kraker içinde madımak tozu inceliyor.

## 4. Kızartma yağı

Kızartma ortamı yemeğe katılan yağdan ayrıldı:
- Kaynakta "kızartma için" yazan veya handoff'ta kızartma bayrağı taşıyan yağ satırları toplama girmez (MEB1-249, MEB1-281, MEB2-123, MEB2-133, MEB2-205, MEB2-273, MEB3-021).
- Eşleşmiş satırlardan MEB2-207 r2 (kadayıf dolması, V13 kaynak kontrolüyle kızartma) ve MEB2-023 r9 (çi börek, 1 litre yağ; kızartma varsayımı, kaynakla doğrulanmadı) çıkarıldı.
- Ana değerdeki yağ alt sınırdır, çünkü emilen yağ bilinmiyor. Listelenen yağın tamamı eklenerek üst sınır da veriliyor (`with_listed_frying_oil_per_portion_max_upper_bound`).
- Diğer 23 tarifte 200 g ve üzeri yağ var ama yöntem kontrol edilmedi (`large_oil_method_not_checked`). Bu tariflere o yağ satırları olmadan enerji ve yağ duyarlılık değeri eklendi.
- V13 tez yağ kademeleri, senaryo satırları (MEB2-259, MEB3-147), alabalık profili düzeltmesi ve dört onaylı MEB kaynak doğrulaması korundu.

## 5. Çiğ ve pişmiş

Tüm porsiyon alanları "çiğ malzeme" adıyla: `raw_ingredient_per_portion_min/max`, `raw_ingredient_per100`, CSV'de `raw_ingredients_portion_max_*`. Pişmiş porsiyon değeri verilmiyor.

Pişmiş 100 g değeri yalnız iki koşulda gösteriliyor: V13'te kaynaklı bir verim bulunmuş olmalı ve V15'teki çiğ girdi V13'ünkiyle aynı olmalı (35 tarif). Girdisi değişen tariflerde `cooked_note` yeniden hesap gerektiğini söylüyor.

## 6. V14'te tam olup artık eksik olan 9 tarif

Bunlar V14'ün hatalı atladığı satırlar:
- Miktarsız un: MEB1-237, MEB2-021, MEB2-079, MEB2-247.
- Tuz ve pul biberin ortak ölçüsü: MEB1-015.
- Çekirdekte olmayan sumak: MEB1-151.
- Kaynakta etiketsiz satırlar: MEB2-069, MEB2-235.
- Salamura tuzu: MEB3-235.

## 7. Testler

- `python3 test_v15.py`: 899 kontrol geçti. Kapsadığı noktalar: listelenen her V14 hatası; 385 satırın her birinin durumu; her doldurulan satırın engellenmemiş bir çekirdek besine, sonlu ve pozitif bir grama ve bir dayanağa sahip olması; kızartma ayrımı; çiğ ve pişmiş adları.
- `portion_v15.py`: çiğ toplamlar değişmeyen 5247 değerde denetimin toplamlarıyla birebir aynı.
- Kalite kontrolü: Atwater, şeker ≤ karbonhidrat, yağ asitleri ≤ yağ, karışım aralığı ve kütle dengesi ≤ 103. 214 tariften 213'ü geçti. MEB3-101 hamsi kuşu 104,9 g/100 g ile kütle dengesinden kaldı ve yayına alınmadı.
- `python3 integrated_handoff_audit.py` çıkış kodu 0.
- `git diff origin/research/full-recipe-gap-audit -- veri/` boş.

## Dosyalar

- `build_v15.py` → `standard_measure_v15.json`: düzeltilmiş katman, ikinci bileşenler, açık satırlar ve nedenleri, 385 satırın durumu, V14'e göre değişiklikler.
- `portion_v15.py` → `portion_v15_results.json/.csv`, `portion_v15_summary.json`. Özet dosyasında `single_gap_priority` (118 tarif) ve `recipes_no_longer_complete_vs_v14` var.
- `literature_profiles_v15.json`
- `test_v15.py`
- V14 dosyaları değiştirilmedi.

## Sınırlar

- Ev ölçüleri tahmindir, ölçülmüş miktar değildir.
- 27 satır kaynaksız kategori yoğunluğu varsayımı kullanıyor (`category_assumption`).
- 54 tarifte porsiyon sayısı yok.
