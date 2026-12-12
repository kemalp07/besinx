# AUDIT 11: V12 (pişmiş değerler ve kalan tarifler)

Bu not V12'de neyin hesaplandığını, neyin test edildiğini ve neyin hâlâ açık olduğunu anlatır. Ana dal ve `veri/besin_veri/cikti/temel_besinler.csv` değişmedi. Önceki katmanlardaki hiçbir değer üzerine yazılmadı. Hiçbir tarif `release_approved` olmadı; "hazır" sayısı bu araştırma dalındaki kurallara göre bir değerlendirmedir.

## Başarı ölçütleri

| Ölçüt | V11 | V12 |
|---|---|---|
| Tam girdili tarif (kaynaklı) | 154 | 154 |
| Kalan 371 içinden su ve baharat işaretiyle girdisi tamamlanan | – | 19 (28 besin tam, su bilinmiyor) |
| 29 besin ögesi tamam (154 içinde) | 123 | 144 |
| Pişmiş değeri hesaplanan | 0 | 129 |
| Kalite kontrolünden geçen | – | 127 |
| Yayına hazır (tuz notlu) | – | 21 |
| Yayına hazır (tuz notu da yok) | – | 15 |
| 100 g değeri ölçülmüş pişmiş ağırlıkla hazır | – | 0 |

"Yayına hazır" şunların hepsini ister: 29 besin tam, pişirme yöntemi MEB sayfasından okunmuş, engel yok, kalite kontrolü geçti, porsiyon sayısı kaynakta var, senaryo satırı yok, düşük güvenli dolgu yok, porsiyon başına enerji 1000 kcal'i geçmiyor. Tuz notlu sayıda ölçüsüz tuz uyarısı kabul edilir.

Hazır 15 tarif: MEB1-009 Ayran Aşı, MEB1-021 Çalı Çileği Çorbası, MEB1-041 Fasulye Çorbası, MEB1-155 Eli Böğründe, MEB1-179 Fırın Keşkeği, MEB1-227 Keskin Tava, MEB1-303 Yoğurtlu Köfte, MEB2-081 Kaşık Hamuru, MEB2-251 Pekmez Bulamacı, MEB2-261 Peynir Sündürmesi, MEB2-279 Tosmankara, MEB3-105 Hardal Ekşilemesi, MEB3-169 Lor Dolması, MEB3-243 Taze Fasulye Kavurması, MEB3-269 Zeytinyağlı Radika.

Tuz notuyla hazır 6 tarif: MEB1-071, MEB1-277, MEB1-285, MEB1-289, MEB2-161, MEB3-033.

154 tarifte hazır olmamanın ilk nedeni: 78 TEZ tarifinde yöntem yemek adından tahmin, 23 tarifte porsiyon yok, 15 tarifte pişirme engeli, 10 tarifte 29 besin eksik, 6 tarifte ölçüsüz tuz, 3 tarifte senaryo satırı, 2 tarifte kalite kontrolü, 2 tarifte porsiyon enerjisi 1000 kcal üstü.

## Dosyalar

- `build_v12.py`: `retention_factors_v12.json` (USDA Release 6, 62 kod, 120 besin grubu eşlemesi) ve `method_classes_v12.json` (154 tarifin pişirme yöntemi, engel ve uyarıları) üretir.
- `cooked_v12.py`: V11 tabanını yeniden kurar, V12 mikrobesin dolgularını satır düzeyinde ekler, tutulma katsayılarını uygular, porsiyon ve 100 g değerlerini, kalite kontrolünü ve hazır düzeylerini hesaplar. Çıktılar: `cooked_v12_results.json`, `cooked_v12_results.csv`, `cooked_v12_summary.json`, `turkomp_compare_template_v12.csv`.
- `gaps_v12.py`: 371 kısmi tarifin eksiklerini gruplar. Çıktı: `gap_resolution_v12.json`.
- `audit.py`: her tarif için satır izi (`row_trace`) eklendi; toplamlar değişmedi.

## Yöntem

- Pişirme yöntemi: 66 MEB tarifinin yöntemi özgün MEB sayfasında okundu (notlar kendi sözlerimle). 88 TEZ tarifinin yöntemi yemek adından tahmin edildi; bunlar "hazır" sayılmaz.
- Tutulma: USDA Table of Nutrient Retention Factors, Release 6 (2007). Katsayı malzeme satırına uygulanır, verim tarif düzeyindedir (EuroFIR kuralı). Release 6'da D, E, K ve makrobesinler için katsayı yok; bunlar ham taşındı, yani D, E ve K pişmiş değerde üst sınırdır.
- Verim: Bognár 2002 Tablo 31 (ekmek, 0,90) yalnızca MEB2-007 Bazlama ve MEB2-045 Gözleme için benzetme olarak kullanıldı. Diğer tariflerde 100 g değeri ham malzeme kütlesine bölünerek bulundu:
  - `raw_mass_lower_bound` (112 tarif): listeden dışarıdan su almıyor; buharlaşma yoğunluğu artıracağından değer alt sınırdır.
  - `raw_mass_direction_unknown` (40 tarif): süzülen haşlama suyu veya pilav suyu emilimi var; sapmanın yönü belli değil.
  - Porsiyon değerleri verimden bağımsızdır ve en güvenilir çıktıdır.
- Kalite kontrolü: 29 besin var, negatif değer yok, Atwater oranı 0,9–1,1 (lifli veya lifsiz hesaptan biri), şeker ≤ karbonhidrat, doymuş + tekli + çoklu yağ asitleri ≤ yağ (%2 pay), 100 g enerji 0–900 kcal, su ≤ 100 g. Atwater oranları 0,93–1,09 arasında kaldı.
- Test: Tüm katsayılar 1 alınınca 154 tarifin 4405 değeri V11 ham toplamlarıyla birebir eşleşti. `integrated_handoff_audit.py` hatasız çalıştı. Çekirdek CSV `origin/research/full-recipe-gap-audit` ile aynı.

## Kalite kontrolünde çıkanlar

- TEZ656367-002 ve -003 Alabalık Kızartma: BLS 4.0 T422100 alabalık satırında yağ asitleri toplamı (8,19 g) yağdan (7,63 g) büyük. Bu kaynak verideki bir tutarsızlık; düzeltmedim, tarifleri kalite kontrolünden geçmemiş saydım.
- Porsiyon enerjisi 1000 kcal üstü: MEB1-193, MEB2-067 Kabak Böreği (4 kişide 2916 kcal), MEB2-201, MEB2-203, MEB2-221 Kavut (2457 kcal), MEB2-263. Kitap 4 kişilik diyor ama tepsi tatlılarında bu sayı gerçekçi görünmüyor. Bunlar hazır sayılmadı; porsiyon sayısının kitapta yeniden okunması gerekiyor.

## V12 mikrobesin dolguları

Hepsi aynı besinin başka veri tabanındaki değeri, kuru madde oranına göre hedef suyuna ölçeklendi. Ayrıntı ve bağlantılar `cooked_v12.py` içindeki `FILLS` sözlüğünde ve özet JSON'da.

| Hedef | Besin | Değer /100 g | Kaynak | Güven |
|---|---|---|---|---|
| Kuru nane (USDA 172239) | E vit | 1,14 mg | Matvaretabellen, kendisi tahmin | düşük |
| Kuru bakla (BLS H750100) | tekli doymamış, K vit | 0,302 g; 8,96 µg | USDA 175205 | orta |
| Tahin (BLS Q901000) | K vit | 0 | USDA 170189 | orta |
| Koyun but (BLS U886100) | C vit, K vit | 0; 3,56 µg | USDA 174311, 174312 | orta |
| Dana incik (BLS U291100) | K vit | 1,24 µg | USDA 168694 | orta |
| Yaş maya | K vit | 0,12 µg | BLS R458000 | orta |
| Kuru kestane | şeker, E, K | 23,31 g; 0,838 mg; 12,11 µg | BLS H230100, USDA 170190 | orta |

Doldurulmayanlar:
- Konserve asma yaprağı şekeri: çiğ yapraktan ölçeklenen 5,64 g, konservenin kullanılabilir karbonhidratını (1,81 g) aştığı için testten kaldı. Yalnızca üst sınır 1,81 g biliniyor. TEZ656367-055, -056, -057 bu yüzden 28 besinde kaldı.
- Kabartma tozu (8 besin), konserve et suyu (D, E, K), arapsaçı (E), taze bakla (K): uygun kaynak yok veya kaynaklar çok farklı.

## Kalan 371 tarif

- Ortak kural (varsayım katmanı, etiketli): ölçüsüz sade su satırı besin tablosundan besin eklemez (musluk suyu mineralleri modellenmedi). Toplamı engellemez; yalnızca su miktarını ve pişmiş kütleyi bilinmez bırakır.
- Ölçüsüz baharat satırları V6'daki işaretli baharat senaryosuyla aynı.
- Sonuç: 19 tarifin girdisi su ve baharat işaretli olarak tamamlandı (6 yalnız su, 7 katı baharat listesi, 6 geniş liste). Hepsinde 28 besin tam, su bilinmiyor. Bunlar için pişirme yöntemi henüz sınıflandırılmadı.
- Geriye 123 tek eksikli, 95 iki eksikli, 77 üç, 33 dört, 24 beş ve üzeri eksikli tarif kaldı.
- 1–2 eksikli tariflerde en sık ortak eksikler (`gap_resolution_v12.json`): ölçüsüz sıvı yağ (10 tarif, 7'sini tek başına kapatır), ölçüsüz un (6), ölçüsüz maydanoz, zeytinyağı, demet yeşil soğan (4'er), merevcen otu besin eşleşmesi (4), fındık yağı, tereyağı, fincan sıvı yağ, karabiber, kaya tuzu (3'er). Liste uzun kuyruklu; tek bir ortak kaynak 10'dan fazla tarifi açmıyor.
- Ana engel veri tabanı değil, kitapta miktarın yazılmamış olması ("yeteri kadar yağ"). Bunları uydurmadım. Bir kural kararı (örneğin ölçüsüz kızartma yağı için literatür emilim oranı) en çok tarifi açacak adım.
- Fotoğraf kataloğunda yeşil soğanın yalnızca dal ağırlığı var (en küçük 10 g, küçük 15 g, orta 23 g, büyük 40 g net); demet ağırlığı yok. Demet satırları açık kaldı.

## Kemal'in kontrol etmesi gereken MEB sayfaları

Pişirme engeli olanlar (kitap sayfası, `mtegm.meb.gov.tr/tr/yemekkitabi/<cilt>/files/assets/basic-html/page<n>.html`):

- MEB1-193 İçli Köfte, cilt 1 sayfa 203: yağ ne için kullanılıyor (kızartma mı, iç harcı mı)?
- MEB1-251 Manisa Kebabı, 1/261: süzülen et karışımının ne kadarı servis ediliyor?
- MEB2-083 Kaypancak, 2/93: üstteki kıyma ve salça listede yok.
- MEB2-147 Taş Ekmeği, 2/157: tava yağı listede yok.
- MEB2-181 Dolaz, 2/191; MEB2-207 Kadayıf Dolması, 2/217; MEB3-147 Kelle Peynirli Patlıcan, 3/157: kızartma yağı emilimi.
- MEB2-191 Gasefe Tatlısı, 2/201: şurup servis ediliyor mu?
- MEB2-257 Pepeçura, 2/267: süzülen üzüm posası.
- MEB2-259 Peynir Helvası, 2/269: tereyağının bir kısmının kullanımı yazmıyor.
- MEB3-233 Şakşuka, 3/243: kızartma yağı listede yok.

Uyarı olarak tutulanlar: MEB1-021 Çalı Çileği Çorbası 1/31 (çilek haşlama suyunun ne olduğu), MEB2-109 Mor Havuç Pilavı 2/119 (pişirme suyu listede yok).

Porsiyon sayısı yazmayan ama hesaplanan 23 MEB tarifi: MEB1-037, MEB1-157, MEB1-255, MEB2-007, MEB2-039, MEB2-045, MEB2-053, MEB2-103, MEB2-109, MEB2-127, MEB2-135, MEB2-155, MEB2-211, MEB2-213, MEB2-219, MEB2-223, MEB2-227, MEB2-233, MEB2-243, MEB3-019, MEB3-093, MEB3-103, MEB3-175.

Porsiyon sayısı şüpheli 6 tarif: yukarıdaki 1000 kcal listesi.

88 TEZ656367 tarifinin pişirme yöntemi tezden doğrulanmalı (şu an yemek adından tahmin).

## Erişemediğim kaynaklar

- MEB sayfaları komut satırından (curl) açılmıyor; yalnızca okuma aracıyla okundu.
- Bognár 2002'nin ikinci bölümü ve ekleri: elimdeki kopya kesik.
- USDA Release 6 PDF'i doğrudan açılmadı; bir arşiv kopyasından okundu. Kodları `retn06.pdf` ile karşılaştırmak iyi olur.
- USDA FoodData Central API'si bu oturumdan erişilemiyor (kabartma tozu değerleri bu yüzden eksik).
- TürKomp: kullanım izni gerekiyor. Veri çekmedim; `turkomp_compare_template_v12.csv` boş sütunlarla hazır. Farklar doğrudan hata sayılmamalı: TürKomp tarif, porsiyon ve pişirme kaybı varsayımları farklı olabilir.
- TEZ656367 tezindeki pişmiş ağırlıklar.
- Sağlık Bakanlığı ölçü tablosunun (Tablo 6) erişilebilir bağlantısı.
