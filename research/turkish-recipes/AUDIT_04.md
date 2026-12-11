# Denetim 04 — V5: kaynaklı eksik tamamlama ve uygulamaya uygunluk

Bu denetim V4 sonucunu bağımsız olarak yeniden üretir, eksik değerleri yalnızca izlenebilir kaynaklarla tamamlar ve hangi tam girdili tariflerin uygulamaya aktarım incelemesine hazır olduğunu listeler. Hiçbir şey uygulamaya aktarılmamıştır; temel besin CSV'si değişmemiştir.

Çalıştırma (repo kökünden): `python research/turkish-recipes/audit.py` (V5). Karşılaştırma için `--v4`, `--v3`, `--v2`, `--baseline`.

## Yeniden üretim

V4 sayıları değişmeden üretildi: 115 tam girdi, 410 kısmi, 86 tarifte 29 alanın hepsi; eksik şeker 28, lif 2, E 13, K 7.

## V5'te ne değişti (`nutrient_fill_v5.json`)

Kurallar: yalnızca boş alan doldurulur; mevcut değer, raporlanmış sıfır dahil, üzerine yazılmaz. Şeker, hedef kaydın kendi kullanılabilir karbonhidratını geçemez (audit.py bunu doğrular). Zincirleme bağış yok. Her doldurma satır bazında `estimated_nutrient_fields` içinde görünür.

| Besin | Alan | Değer /100 g | Kaynak | Not |
|---|---|---|---|---|
| Durum buğdayı (USDA 169721) | tüm kayıt | BLS C219200 | BLS 4.0 | USDA kaydı karbonhidratı lif dahil veriyor ve lif yok; projede karbonhidrat lif hariç. BLS kaydı "benzer besinden alınmış". |
| İrmik (USDA 168933) | şeker | 1,062 g | BLS C219300 (analiz) | V3'teki E/K bağışçısıyla aynı. |
| Kuzu kuşbaşı (USDA 172508) | şeker | 0 | USDA 174326 | Hedef karbonhidrat 0. |
| Kuzu boyun (USDA 172637) | K | 3,6 µg | USDA 174370 (kuzu kıyma) | Et K1'i düşük; kesim farkı belirsizlik. |
| Kuzu pirzola (BLS U727100) | K | 3,6 µg | USDA 174370 | Veritabanları arası bağış. |
| Dereotu (USDA 172233) | şeker | 4,92 g | [Matvaretabellen](https://www.matvaretabellen.no/en/dill-raw/) | Nişasta 0 ölçülmüş; kuru maddeye göre 5,74 çıkıyor, hedef karbonhidratla (4,92) sınırlandı. |
| Taze nane (USDA 173475) | şeker | 1,61 g | [Ciqual 2020, Matvaretabellen üzerinden](https://www.matvaretabellen.no/en/mint-raw/) | Ciqual 5,3 g; USDA karbonhidratı 1,61 olduğu için sınırlandı. Üst sınırlı tahmin. |
| Kuru nane (USDA 172239) | şeker | 22,2 g | [Matvaretabellen](https://www.matvaretabellen.no/en/mint-dried/) | Tablodaki değer de tahmin; düşük güven, tariflerde gram düzeyinde. |
| Taze bakla (BLS G730100) | E | 0,41 mg | [UK CoFID 2021](https://patient.info/nutrition/foods/beans-broad-whole-raw) | 0,46 mg (su 80 g) kuru maddeye göre su 82,1 g'a ölçeklendi. |

Satır eşleştirmeleri (yalnız tarifi tamamlayan ve anlamı açık olanlar): çalı çileği → BLS F413100 yaban böğürtleni; mısır yarması → USDA 170288 sarı mısır tanesi (renk belirtilmemiş); kurutulmuş köy eriştesi → USDA 169755 yumurtalı erişte, kuru (yakın kayıt); beyaz un → USDA 169761.

Pişirmeden sonra çıkarılan baharat: Elma kompostosu ve Üzüm hoşafı değiştirilmiş tariflerindeki çubuk tarçın (5 g) ve karanfil (4 g) yenmediği için tuz gibi hesap dışı bırakıldı ve `removed_before_serving` ile işaretlendi. Öğütülmüş baharat olarak eşleştirmek yenmeyen lif, mineral ve enerjiyi eklerdi. `--v4` ile eski hâl görülür.

## Açık bırakılanlar

- Taze nane K (4 tarif): açık kaynakta ölçüm bulunamadı (Damon 2005 [doi](https://doi.org/10.1016/j.jfca.2004.07.004), Koivu 1997 [doi](https://doi.org/10.1021/jf970357v), Molecules 2024 [doi](https://doi.org/10.3390/molecules29153655), Ciqual).
- Kuru nane E (12 tarif): Matvaretabellen 1 mg (atanmış), taze nane ölçümü kuru bazda çok daha yüksek; kurutma kaybı bilinmiyor.
- Taze bakla K (1 tarif): Molecules 2024 dondurarak kurutulmuş 1,56 µg/g (taze yaklaşık 28 µg/100 g) ile Ciqual haşlanmış 5,52 µg/100 g arasında yaklaşık 6 kat fark.
- Salamura asma yaprağı şeker (3 tarif): kaynak bulunamadı; üst sınır 1,81 g.
- 1.057 satırda miktar ve malzeme adı yok; MEB sayfaları bu ortamdan okunamadı. Bu satırlar kaynak sayfadan elle doldurulmadan 404 kısmi tarif tamamlanamaz.

## V5 sonucu

121 tam girdi (6 yeni), 404 kısmi. 100 tarifte 29 alanın hepsi var (V4: 86). Tam tariflerde eksik: şeker 3, E 13, K 5; lif 0. 79 tarifte toplam 196 tahmini alan var.

## Bağımsız denetim

- Atwater (4/4/9 + lif 2 kcal/g) ile kaynak enerji: 121 tam tarifte sapma −%3,5 ile +%6,9 arası, ortanca −%0,2. Aykırı yok.
- Şeker ≤ karbonhidrat: tüm tam tariflerde sağlanıyor.
- Yağ asitleri toplamı > toplam yağ: Alabalık kızartma değiştirilmiş 1 ve 2 (yaklaşık 1 g). Neden alabalık kaydının kendisi (yağ 7,63 g, yağ asitleri toplamı 8,19 g); kayıt değiştirilmedi.
- Porsiyon başı enerji uç değerleri: Kabak böreği (MEB2-067) yaklaşık 2.900 kcal ve İçli köfte (MEB1-193) yaklaşık 1.600 kcal; kaynaktaki kişi sayısı tek porsiyon gibi görünmüyor, aktarımdan önce kontrol edilmeli.
- Tam tariflerdeki tüm besin kimlikleri uygulamanın `besinler.json` dosyasında var.

## Uygulamaya uygunluk (`import_candidates_v5.json`)

Aktarım incelemesine hazır: 57 tarif (tezden 18 yemeğin standart ve iki değiştirilmiş hâli = 54; MEB'den Testi kebabı, Kaşık hamuru, Dolaz). Ölçüt: tam girdi, 29 alanın hepsi, porsiyon sayısı belli, yenilebilir kısım belirsizliği yok, kızartma yok, tüm kimlikler uygulamada.

Bekleyen 64 tarifin nedenleri (bir tarifte birden çok olabilir): yenilebilir kısım belirsiz 27, eksik besin öğesi 21, kızartma yağı emilimi 17, porsiyon sayısı yok 12.

Uygulamanın tarif biçimi çiğ gram ve porsiyon kullanır ve "pişirme kayıpları hesaba katılmadı" uyarısını zaten gösterir; bu tarifler o biçime uyar. Tezin değiştirilmiş hâlleri yağı azaltılmış ya da zeytinyağına geçirilmiş versiyonlardır; uygulamada varyant olarak gösterilmeleri uygun olur.

## Lisans ve kaynak notları

- Tarifler yalnızca malzeme ve gram bilgisi olarak tutuluyor; anlatım kopyalanmadı. Yine de tezden türetilen standart tarifleri açık bir uygulamada yayımlamadan önce tez yazarından, MEB tariflerini yayımlamadan önce MEB'den izin almak önerilir; her tarifte kaynak ve sayfa gösterilmeli.
- Matvaretabellen ve Ciqual değerleri bilgi olarak kullanıldı ve kaynağıyla anıldı. CoFID değeri, CoFID'i aynen veren patient.info sayfasından okundu; yayımdan önce asıl CoFID tablosundan doğrulanmalı.
- BLS yeniden dağıtımı için kurumdan yazılı onay `docs/VERI.md`'de hâlâ bekleyen bir konu; V5 bunu değiştirmez.
- TürKomp kullanılmadı.
