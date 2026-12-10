# Görev 3: Standart yemekler v1 (Antigravity)

Amaç: şartnamelerden çıkarılan kurum tariflerinden **standart yemek** kayıtları üretmek ve uygulamada (Veritabanı + Diyet) kullanılabilir yapmak. Bu sürümde yalnız **kurum varyantı**: gramlar şartnamede belli, ev ölçüsü tablosu gerekmez. Ev varyantı tartım tablosu gelince (v2).

Önce oku: GOREV_TARIF_ARASTIRMA.md → "Birleştirme kuralları", GOREV_SARTNAME_TOPLAMA.md, VERI.md, URUN.md.
Girdi: `veri/tarifler/sartnameler/cikti/*.csv` (8 metinli belge), `*_kurallar.txt`, `*_porsiyon.csv`, `veri/web/besinler.json`.
Çalışma klasörü: `veri/yemekler/` (betikler + çıktılar). Her adım ayrı betik, yeniden çalıştırılabilir, elle düzeltilmiş satırları ezmez (onay sütunu).

## Adım A: Yemek adlarını birleştirme → `yemek_eslesme.csv`
- Tüm belgelerdeki `yemek_adi` değerlerini topla (bolum=normal ve cocuk; **diyet ve gida_degil hariç**).
- Normalleştir: büyük/küçük harf, "ÇORBA/ÇORBASI", parantez içi garnitür notu ayrı alana ("(PÜRELİ)", "(GARNİTÜRLÜ)"), "(DİYET)" vb.
- Kural tabanlı grupla, kalan belirsizleri Gemini'ye yalnız aday listesiyle sor. Uydurma ad yok.
- Sütunlar: `kaynak_ad, belge, standart_ad, kategori (01-15, GOREV_TARIF_ARASTIRMA kategorileri), garnitur, onay`.
- Garnitürlü tabaklar (pilavüstü döner, püreli köfte) bileşenlerine ayrılır: ana yemek ayrı, garnitür ayrı standart yemek; ayrılamıyorsa `bilesik=evet` işaretle, v1'e alma.

## Adım B: Malzeme → besin eşleme → `malzeme_eslesme.csv`
- Tüm benzersiz malzeme adları (gida_degil hariç). Her biri için besinler.json'dan TEK kayıt; önce çekirdek liste, sonra kural tabanlı aday + Gemini seçimi (yalnız adaylardan). Öncelik BLS > USDA SR > Foundation.
- Ek sütunlar: `durum` (cig/kuru/hazir_urun), `yenilebilir_oran` (kemikli et, kabuklu sebze; bilinmiyorsa boş), `sinif` (yag, yag_kizartma, kirmizi_et, tavuk, balik, sivi, un, tahil, baklagil, sebze, meyve, sut_urunu, yumurta, salca, baharat, tuz, seker, diger), `hazir_urun_notu` (ör. "paket çorba tozu"), `onay`.
- Eşlenemeyen: `besin_id` boş + `neden`. Su ve buz: besin_id = içme suyu.
- **Burada dur**, iki CSV'yi .xlsx olarak da üret; Claude kontrol edecek.

## Adım C: Birleştirme → `yemekler_kurum.json`
Kurallar (GOREV_TARIF_ARASTIRMA "Birleştirme kuralları" geçerli; burada özet):
- Kaynak = belge. Aynı kopya grubundaki belgeler tek kaynak. Bir ilden en fazla 2 kaynak ağırlığı (Ağrı vb.).
- Çocuk porsiyonlu belgeler yalnız **oran** için; porsiyon gramına girmez.
- Şablon kurallar (`_kurallar.txt`'deki genel kurallar) yarım ağırlık; yemeğe özgü reçete yoksa tek başına yemek kurmaz.
- Her kaynak, ana malzeme(ler) = 100 olacak şekilde normalize edilir; **sınıf** toplamlarının ağırlıklı ortancası alınır; sınıf kaynakların yarısından azında varsa opsiyonel (yemeğe girmez, listede görünür).
- Sınıf içinde tür seçimi: en sık tür (ör. yağda ayçiçek/zeytinyağı/tereyağı).
- Porsiyon çiğ gramı: kaynakların porsiyon başına toplam çiğ gramının ortancası (yetişkin belgeler).
- `yag_kizartma` sınıfı: yemeğe geçen oran bilinmiyor → değer hesaplanır ama `uyari: "kızartma yağı; emilim varsayımı yok"`; v1'de bu yemekler `durum: taslak`.
- En az **3 bağımsız kaynaklı** yemekler `durum: hazir`, 2 kaynaklı `durum: zayif`, 1 kaynaklı alma.

Her yemek kaydı:
```
{ "id": "mercimek-corbasi-kurum", "ad": "Mercimek çorbası", "kategori": "01", "varyant": "kurum",
  "durum": "hazir|zayif|taslak", "kaynak_sayisi": 5, "kaynaklar": [{"belge":"...", "sayfa": 0}],
  "porsiyon": {"ad": "1 porsiyon", "cig_g": 0, "pismis_g": null, "pismis_kaynak": ""},
  "malzemeler": [{"besin_id": "...", "ad": "...", "g_porsiyon": 0, "sinif": "...", "aralik": [min, max]}],
  "opsiyonel": [{"ad": "...", "kac_kaynakta": 1}],
  "uyarilar": ["..."] }
```
- **Besin değeri JSON'a yazılmaz**; uygulama malzemelerden hesap motoruyla hesaplar (tek doğruluk kaynağı).
- `pismis_g`: kategori porsiyon tablosundan (ör. OGÜ "Çorbalar 150-180 g" → ortası) ya da boş. 100 g başına değer yalnız pismis_g varsa gösterilir.
- Pişirme kayıpları (vitamin) v1'de uygulanmaz → her yemekte `uyari: "pişirme kayıpları hesaba katılmadı"`.

## Adım D: Uygulama
- `web_aktar` benzeri `yemek_aktar.py` → `veri/web/yemekler.json`; veri-kopyala onu da kopyalar.
- Arama hem besin hem yemek döndürür; yemekler adın yanında küçük gri "yemek" etiketiyle (hap değil, düz metin).
- Hesap motoru: yemek kalemi = malzemelerin porsiyon oranına göre toplamı. `Kalem`'e `tur: 'besin'|'yemek'` ve yemek için `porsiyon` (adet, ör. 1.5) eklenir. Testler: yemek kalemiyle gün toplamı = malzemeleri tek tek eklemekle aynı.
- Veritabanı: yemek satırına tıklayınca hızlı bakış paneli (miktar "1 porsiyon", "1,5 porsiyon", pismis_g varsa "200 g" de kabul) + yemek sayfası (malzemeler tablosu, aralıklar, kaynak listesi, uyarılar, durum).
- Diyet: yemek eklenebilir, satırda "1 porsiyon" gösterilir.

## Yapma
- Diyet bölümü reçetelerini standarda katma. Ev tariflerini (GPT JSON'ları) bu sürümde kullanma.
- Eşlenemeyen malzemeyi atlayıp yemeği "tam" gibi gösterme: eksik malzeme → `uyari` + toplamda eksikKalem.

## Dur noktaları
1. Adım B sonunda (iki eşleme dosyası) → Claude kontrol.
2. Adım C sonunda: kaç yemek hazir/zayif/taslak, en sık 20 yemeğin malzeme listesi → Claude kontrol.
3. Adım D sonunda ekran görüntüleri (Veritabanı'nda "mercimek çorbası" paneli, yemek sayfası, Diyet'e eklenmiş hali).

---

## C düzeltme turu (Claude incelemesi, 10 Aralık 2026)

C'nin ilk çıktısı (148 yemek) D'ye geçmek için hazır değil. Üç kök neden var; sırayla düzelt, C'yi yeniden çalıştır, **D'ye geçmeden yine dur.**

### C1. Belge okumasında satır kayması (MEB, Reyhanlı)

MEB tablolarında miktarlar yanlış malzemeye yazılmış, komşu yemeğin satırları içeri sızmış. Kanıtlar (`cikti/meb_dhgm_2025.csv`):
- Barbunya: "Patates 200 g" (alt satırdaki yemeğin).
- Terbiyeli köfte: "Çiçek yağı 58 g", et 40 g. Değerler kaymış; belge kcal +236%.
- Kıymalı kapuska: iki ayrı kıyma satırı (25 g ve 80 g).
- Sebzeli tavuk: tavuk 30 g, yaz kabağı 250 g. Kayma.
- Reyhanlı "Komposto (147Cal) Uzum" + malzeme "kurusu": satır kırılması, doğrusu "Üzüm kurusu".

Önceki "değer sayfada geçiyor mu" kontrolü (8/8) bunu yakalayamazdı: değer sayfada var ama yanlış satırda. Yeni kural:
1. Belgede kcal beyanı olan her yemek için hesaplanan kcal'i beyanla karşılaştır. |fark| > %35 ise yemek **satır kayması şüphelisi** sayılır.
2. Şüpheli yemeklerin sayfalarını sayfa görüntüsünden yeniden oku (Gemini, iki bağımsız okuma). İki okuma uyuşuyorsa onu kullan, uyuşmuyorsa o yemeği birleştirmeden çıkar.
3. Kcal beyanı **yalnızca dedektördür**. Miktarları beyana uydurmak için asla oynama. Beyana yaklaşsın diye değer değiştirmek yasak.
4. Aynı yemekte aynı malzeme iki kez geçiyorsa (kapuska kıyması gibi) bu da şüphe işaretidir.
5. Sonuçta `cikti/satir_kaymasi_raporu.xlsx` üret: belge, yemek, ilk fark %, yeniden okuma sonrası fark %, karar.

### C2. Sınıf çöküşü — ana malzeme kayboluyor

Şu an bir sınıfın toplamı alınıyor ve tek bir temsilci besine yazılıyor. Sonuç:
- Kıymalı bezelye: 234 g soğan, bezelye yok.
- Etli taze fasulye: 200 g domates, taze fasulye yok.
- Patlıcan kebabı: 265 g yeşil biber, patlıcan yok.
- İzmir köfte: patates yok.
- Sebze çorbası: yalnız patates.
- Revani: irmik ve yumurta yok.
- Aşure: buğday ve nohut yok; kuru fasulye var.

Kural:
- **Sınıf toplamı** yalnız birbirinin yerine geçebilen sınıflarda kullanılır: `yag`, `kirmizi_et`, `tavuk`, `balik`, `sivi`, `salca`, `tuz`, `seker`, `baharat`. Bunlarda temsilci = sınıf içinde en sık geçen besin_id.
- `sebze`, `meyve`, `tahil`, `un`, `baklagil`, `sut_urunu`, `yumurta`, `kuruyemis` sınıflarında eşik ve birleştirme **besin_id bazında** yapılır. Her besin kendi eşiğinden geçer.
- **Ad koruyucu:** yemek adındaki ana malzeme (bezelye, taze fasulye, patlıcan, kabak, ıspanak, pırasa, bamya, nohut, mercimek, irmik, bulgur, şehriye, pırasa…) bir sözlükle eşlenir: `config/ad_ana_malzeme.json` (ad anahtar kelimesi → besin_id). Bu malzeme eşik yüzünden düşürülemez. Hiçbir kaynakta bulunamıyorsa yemek `taslak` olur, uyarısı "ana malzeme eksik".
- Tatlılar için ek koruma: revani → irmik + yumurta; aşure → buğday + nohut. Sözlüğe aynı şekilde ekle.

### C3. Kızartma — karar Kemal'in

Şartnameler kızartma yağını ayrı yazmıyor, otomatik yakalanmıyor. Otomatik karar verme:
- Yağı ≥ 20 g/porsiyon olan **veya** adı kızartma, börek, köfte, karnıyarık, imam bayıldı, musakka, tava, tulumba, lokma, kalburabastı içeren yemekleri `cikti/kizartma_aday.xlsx` dosyasına yaz. Sütunlar: ad, yağ g/porsiyon, yağın toplamdaki %'si, kaynak sayısı, `kizartma_mi` (boş; Kemal doldurur: evet/hayır/kısmen) ve `not`.
- Kemal doldurana kadar bu yemekler `taslak` kalır, uyarısı "yağ yüksek — kızartma olabilir, karar bekliyor".
- Talaş böreği (102 g yağ/porsiyon) ayrıca incelenecek: tereyağı + sıvı yağ toplanmış olabilir, ya da satır kayması olabilir. Kaynak satırlarını rapora koy.

### C4. Küçük düzeltmeler

- **Karşılaştırma metriği:** MEB porsiyonları çocuk porsiyonu, bu yüzden `fark_standart` (yetişkin standart porsiyon ile MEB beyanı) elma–armut karşılaştırması. Yerine her yemek için **kcal/100 g çiğ** hesapla: belgedeki hâli ile standart hâlini bu ölçüyle karşılaştır. Rapor sütunu `fark_100g_yuzde`. Beyan kıyası yalnız C1'deki dedektör için kalır.
- **Reyhanlı OCR adları** A'da eşleşmemiş (standart adı boş). Normalleştirme ekle: Kiymah → Kıymalı, 8ezelye → Bezelye, Etii / EtIi → Etli, "KI~Tiirliisii" → Kış türlüsü. Sonra A'yı yeniden eşle.
- **Peynirli tepsi böreği:** toplam 40 g çiğ, ana malzeme süt. Çöküş kaynaklı. C2'den sonra hâlâ 100 g altındaysa `taslak` yap.
- **Yufka:** lavaşla yaklaşıklama kalsın ama malzemeye `yaklasik: true` ekle, uyarısı "yufka ≈ lavaş (yaklaşık)". Doğru yufka değeri ileride makaleden ya da tariften eklenecek.
- **Bezelye ve soğan karışması:** Kıymalı bezelyede soğan 234 g. C2 bunu düzeltmeli; düzelmezse eşleşme tablosunu kontrol et.

### Dur noktası (C tekrar)

Raporla dur. Rapor içeriği:
1. Yeni `kcal_karsilastirma.csv` (beyan farkı + `fark_100g_yuzde`).
2. `satir_kaymasi_raporu.xlsx`.
3. `kizartma_aday.xlsx` (Kemal'e gidecek).
4. Yukarıda adı geçen 12 yemeğin yeni malzeme listeleri: Kıymalı bezelye, Etli taze fasulye, Patlıcan kebabı, İzmir köfte, Sebze çorbası, Revani, Aşure, Barbunya, Terbiyeli köfte, Sigara böreği, Tavuk sote, Peynirli tepsi böreği.
5. hazır / zayıf / taslak sayıları.

D'ye geçme.

---

## C düzeltme turu 2 (Claude, 10 Aralık 2026 akşam)

C düzeltme turu 1 iyi gitti (ana malzemeler geri geldi, satır kayması raporu doğru). Ama incelemede iki sistemik sorun daha çıktı.

### C5. Onaysız eşleşmeler kullanılıyordu

`adim_c_birlestir.py`, `malzeme_eslesme.csv`'deki **onaysız** satırları da kullanıyordu. 41 besin onaysız eşleşmeden geliyordu ve aralarında ağır hatalar vardı:
- TEL KADAYIF → dana biftek
- TEL ŞEHRİYE → soya şehriyesi (baklagil)
- Taze Meyve → meyve barı
- TOZ ŞEER → yağsız süt tozu
- BAKLAVA → bulgur
- PEYNİRLİ SU BÖREĞİ → içme suyu
- KEMALPAŞA → kremalı irmik tatlısı
- piliç satırları sınıf `kirmizi_et`
- AŞURELİK BUĞDAY → tam buğday unu
- Pathcan / Kiyrna / PRASA / Sarmısak / MAYDONOZ gibi yazım hatalı satırlar boş kaldığı için ana malzemeler düşüyordu.

Claude bu satırları elle düzeltti (yedek: `cikti/malzeme_eslesme_yedek_1012.csv`; düzeltilen satırların `neden` sütununda "Claude 10.12" yazıyor). Herhangi bir yemekte kullanılan tüm satırlar artık `onay=evet`.

**Kural (kalıcı):** C yalnız `onay=evet` satırları kullanır. Onaysız satır = eşlenmemiş malzeme → uyarı. Bunu `adim_c_birlestir.py`'ye koy, bir de test yaz: onaysız satır bir yemeğe besin_id olarak giremez.

**B için kural:** eşleştirmeden önce yazım normalizasyonu yap (OCR ve yazım hataları; ör. `ocr_duzeltme.json`: Pathcan→Patlıcan, Kiyrna→Kıyma, DOMETES→DOMATES). Ama bu satırların onayı yine Claude'dadır. `.xlsx`'i CSV'den yeniden üret.

### C6. "adet" birimi grama çevrilmiyor

Yumurta adetle yazılıyor (0.1 adet, 0.05 adet) ve 0,1 g gibi giriyor. Revani'de yumurta 0.6 g, tepsi böreklerinde 0.2–0.8 g. Kural:
- Adet → gram tablosu: `config/adet_gram.json`. Değerleri **Kemal onaylar**. Claude'un önerisi: yumurta 1 adet = 50 g yenen kısım (M boy). Kemal onaylayana kadar bu değeri `onaysiz: true` olarak kullan; yemeğe uyarı "adet→g çevrimi onay bekliyor".
- Maydanoz / dereotu "adet" (demet) → tartım listesine eklenir (`veri/olculer/TARTIM_LISTESI.md`), o zamana kadar eşlenmemiş say.
- Tabloda olmayan her adet birimi → eşlenmemiş + uyarı. **Asla sayıyı gram diye kullanma.**
- `ml` → g: süt 1,03; su ve et suyu 1,0; sıvı yağ 0,92. Bunlar zaten uygulanıyorsa dokunma, uygulanmıyorsa ekle.

### C7. Çift okuma uyuştu ama fark büyük kaldıysa

Fırın tavuk, Sebzeli tavuk, Orman kebabı, Terbiyeli köfte, Kıymalı bezelye: iki okuma PDF'le uyuşuyor ama beyan farkı aynı kaldı. Demek ki okuma doğru; tutarsızlık belgenin kendisinde. Karar sütununa `belge_ici_tutarsiz` yaz (`guncellendi` değil). Satır birleştirmede kalır; aykırı değer kuralı (max/min > 3) zaten koruyor.

Ayrıca Fırın tavuk'ta "Tavuk baget 150 g" var. Baget kemikli ve derili. Kemikli et için yenen kısım oranı uygulanıyor mu, kontrol et. Uygulanmıyorsa uygula (`yenilebilir_oran` sütunu).

### Dur noktası

1. C'yi yeniden çalıştır.
2. `kcal_karsilastirma.csv` ve hazır / zayıf / taslak sayılarını raporla.
3. Şu yemeklerin malzeme listelerini raporla: Aşure, Revani, Tel kadayıf, Talaş böreği, Kıymalı bezelye (Reyhanlı dahil), Fırın tavuk, Etli yaprak sarma (varsa).
4. D'ye geçme. `kizartma_aday.xlsx` Kemal'den gelince C'yi bir kez daha çalıştıracağız.

---

## C düzeltme turu 3 — eksik hamurlar ve küçük işler (Claude, 10 Aralık 2026)

Tur 2 temiz (onay kuralı, adet→g, testler). Kalan eşlenmemiş ana malzemeler için veri **zaten elimizde varmış**: `besin_temizle.py` bunları attı (`cikti/atilanlar.csv`).

### C8a. Hamurları veritabanına geri al (beyaz liste)
`besin_temizle.py`'ye `config/istisna_dahil.txt` ekle. Buradaki id'ler kategori/grup kuralına takılsa bile dahil edilir:
- `BLS_4_0:D072000` Puff pastry egg-free, raw → "Milföy hamuru, yumurtasız, çiğ" (BLS öncelikli)
- `USDA_SR:172790` Puff pastry, frozen, ready-to-bake → "Milföy hamuru, dondurulmuş" (yedek)
- `USDA_SR:172791` Phyllo dough → "Yufka (phyllo hamuru)"

Türkçe adları `ceviri_sozlugu.json`'a sabitle. Grup: tahıl. Sonra `besin_temizle` → `turkce_isim` (yalnız yeni 3 kayıt) → `web_aktar` → testler → uygulamaya kopyala.

Ardından `malzeme_eslesme.csv` (Claude onaylar, sen sadece öner; önerileri `onay` boş bırakarak yaz ve raporda listele):
- MİLFÖY HAMURU, MİLFÖY → D072000
- YUFKA, BÖREKLİK YUFKA, YUFKA BÖREKLİK → 172791. Lavaş yaklaşıklaması ve "yaklaşık" uyarısı kalkar. "Lavaş" satırı lavaşta kalır.
- KADAYIF, TEL KADAYIF → 172791, `yaklasik: true`, uyarı "kadayıf ≈ yufka hamuru (yaklaşık)"

### C8b. Kemikli tavuk
TAVUK BAGET satırı onaylandı (BLS V4B5100, derili baget; BLS değerleri yenen kısım içindir). `yenilebilir_oran`'ı **uydurma**. USDA SR 172373 (drumstick, meat and skin, raw) kaydının refuse (atık %) değerini ham veriden oku: oran = 1 − refuse/100. Kaynağı `neden` sütununa yaz. Ham veride refuse yoksa boş bırak ve raporla.

"TAVUK BAGET UN" birleşik satır olarak işaretlendi; C1'deki gibi belgeden ayrıştır.

### C8c. Claude'un yaptıkları (bilgi)
- ERİK (KURU) → BLS F220400 "Erik, kurutulmuş".
- YAPRAK (SALAMURA) varyantları → USDA_SR:169393 "Asma yaprağı, konserve".
- 40 satırda boş kalan `besin_ad_tr` onarıldı (Claude'un önceki düzeltmesinde ad alanı yanlış okunmuştu).
- xlsx'i CSV'den yeniden üret.

### Dur noktası
1. C'yi yeniden çalıştır.
2. Şunları raporla: yeni 3 besinin enerji/protein/yağ/KH değerleri (kaynaktan aynen), önerilen eşleşme satırları, baget oranı ve kaynağı, hazır/zayıf/taslak sayıları.
3. Şu yemeklerin listelerini raporla: Talaş böreği, Sigara böreği, Tel kadayıf, Etli yaprak sarması, Fırın tavuk.
4. D'ye geçme.

---

## C son tur + D'ye ekler (Claude, 10 Aralık 2026 gece)

Kemal'in kararları:
1. **Yumurta 1 adet = 50 g** onaylandı. `config/adet_gram.json`'da `onaysiz: false` yapıldı. "adet→g onay bekliyor" uyarısı kalkar.
2. **Kızartma:** yemek yemek karar verilmeyecek. Kurallar `docs/KIZARTMA.md` dosyasında; **oku ve uygula**. `kizartma_aday.xlsx`'te Kemal'in dolduracağı bir şey kalmadı; dosya yalnız `kizartma_secilebilir` bayrağının kaynağı.

### C9 (veri)
- `pisirme_tipi` ve `kizartma_secilebilir` alanlarını yemeklere ekle (KIZARTMA.md, Kural 1). `config/kesin_kizartma.json`'u oluştur.
- Kızartma sebebiyle `taslak` olan yemekler, başka sorunları yoksa `hazir`/`zayif`'a döner (kaynak sayısına göre).
- Malzemelere `kizartilan: true` + `kizartma_tipi` (et_galetasiz / et_galetali / patates / patlican / hamur / diger) alanı. Hangi malzemenin kızarıyor sayılacağı: `yag_kizartma` satırı varsa ya da yemek kesin kızartmaysa, ana malzeme. Emin olunamayan yemekleri raporda listele; Claude bakar.
- Bognár değerlerini `config/kizartma_emilim.json`'a kaynak ve tablo numarasıyla koy. Patates değerini (Tablo 31) orijinal PDF'ten doğrula; doğrulayamazsan patates de "üst sınır" kalsın.
- Hesap motoruna: `kizartmaEmilimi(kalem, yontem)` fonksiyonu. Testleri: köfte kızartma = fırın değeri; patlıcan kızartma = tarifteki yağın tamamı; "tahmini" bayrağı döner.

### D'ye ek (arayüz)
KIZARTMA.md Kural 3: Fırında / Kızartma seçimi (Diyet kalemi + hızlı bakış), "tahmini" etiketi, yöntemin adı, elle düzeltme.

### Dur noktası
C9 bitince rapor ver: kesin kızartma listesi, `kizartma_secilebilir` sayısı, emin olunamayan malzeme listesi, hazır/zayıf/taslak sayıları, 3 örnek (Sigara böreği, İzmir köfte fırın/kızartma, Karnıyarık fırın/kızartma) kcal. Sonra Claude onayıyla D'ye geç.

---

## C10 — kızartma son düzeltmeler (Claude, 10 Aralık 2026 gece)

C9 iyi. Dört düzeltme kaldı, sonra D.

### C10a. Kızartma modunun anlamı (hesap motoru)
"Kızartma" seçilince hesap şöyle yapılır: tarifteki **kızartma dışı** yağ aynen kalır; `yag_kizartma` satırları **çıkarılır**, yerine emilim tahmini girer (Bognár değeri × kızartılan malzemenin çiğ gramı / 100). Tipi `ust_sinir` olan malzemede `yag_kizartma` satırı olduğu gibi kalır.
- Yemekte `yag_kizartma` satırı yoksa yağı ayıramayız. Hesap fırınla aynı çıkar. Arayüz bunu gizlemez; şu notu gösterir: "Bu tarifte kızartma yağı ayrı yazılmamış; seçim hesabı değiştirmiyor."
- Test ekle: `yag_kizartma` satırlı sahte bir köfte yemeğinde kızartma modu = fırın modu − kızartma yağı (et_galetasiz, emilim 0).

### C10b. kizartma_secilebilir listesini daralt
"Yağı yüksek" ölçütü fazla geniş. Şu yemeklerde **false** yap (tencere, fırın, haşlama ya da kavurma yemekleri): Bahçıvan kebabı, Çiftlik kebabı, Etli türlü, Mantı, İrmik helvası, Tel kadayıf, Talaş böreği, tüm kol ve tepsi börekleri, Kalburabastı, Ekşili köfte, Terbiyeli köfte, Hasanpaşa köfte, Fırın köfte, Sebzeli köfte, Elbasan tava, Ankara tava.

**true** kalanlar ve kızartılan malzemeleri:
- Kadınbudu köfte → köfte `et_galetali` (yumurta ve una bulanıp kızartılır)
- Kuru köfte, İnegöl köfte, Hamburger köfte, Salçalı köfte, Çiftlik köfte → köfte `et_galetasiz`
- İzmir köfte → **iki** kızartılan malzeme: köfte `et_galetasiz` + patates `patates` (üst sınır)
- Karnıyarık, İmam bayıldı, Patlıcan musakka, Patlıcan kebabı, İslim köfte → patlıcan `patlican` (üst sınır)

### C10c. Kızartma yemek adları birleştirildi (Claude)
`yemek_eslesme.csv`'de birleştirmeler yapıldı (yedek: `cikti/yemek_eslesme_yedek_1012.csv`):
- P.kızartma → Patates kızartması
- Karışık kızartma kış / yaz, Sebze kızartmalar, Yoğ. havuç karnabahar kızartma → Karışık kızartma
- Yoğ. karnabahar kızartma → Karnabahar kızartma
- Patlıcan biber kızartma → Patlıcan kızartma
- Kırmızı yağ biber kızartma → Biber kızartma
- "Balık (kızartma,fırın)" → Balık (yöntem belirsiz notu ile)
- "Tavuk pirzola/ patates kızartma" bileşik işaretlendi; C1'deki gibi ikiye ayır.

A'dan itibaren yeniden çalıştır. Kesin kızartma listesine Patates kızartması'nın girmesi gerekir. Tek kaynakta kalan kızartma yemeklerini raporda ayrıca listele (Patlıcan kızartma, Kabak kızartma, Tavuk kızartma, Alabalık kızartma…); dahil etme kuralını değiştirme.

### C10d. Rapor
1. Kesin kızartma listesi.
2. `kizartma_secilebilir` listesi ve her yemekte kızartılan malzemeler.
3. Kadınbudu köfte ile İzmir köftenin fırın / kızartma kcal değerleri ve notları.
4. Yeni test sonuçları.
5. Hazır / zayıf / taslak sayıları.

Sonra Claude onayıyla D.

---

## D düzeltme turu (Claude, 10 Aralık 2026 gece)

Arayüzü Claude kendi açıp kontrol etti (dist build, 0 konsol hatası). Arayüz büyük ölçüde doğru. Ama **veride ciddi bir birleştirme hatası** var; D bitmiş sayılmaz.

### D1. Malzeme miktarları kendi kaynak aralığının dışında (KRİTİK)
`yemekler.json`'daki 1073 malzemenin **355'i** (102 yemek) kendi `aralik` değerinin dışında. Örnekler:
- Mercimek çorbası: mercimek 43,9 g (aralık 23–30), un 11,7 g (5–10). Porsiyon 292 kcal; gerçekçi değil.
- Domates salatası: domates 57,7 g (150), zeytinyağı 13,4 g (5–6).
- Bulgur pilavı: bulgur 64,3 g (40–60).
- Buhara pilavı, Beğendili kebabı, Baklava: tüm malzemeler aralığın altında.

Birleştirilmiş miktar, onu üreten kaynakların aralığının dışına çıkamaz (ancak çocuk porsiyonlu belge yalnız oran için kullanılıyorsa aralık hesabına girmemeli). Muhtemel nedenler: `aralik` ile `g_porsiyon` farklı kaynak kümelerinden hesaplanıyor, ya da porsiyon ölçekleme yanlış (oranların medyanı × hatalı ana malzeme miktarı).

Yapılacaklar:
1. Nedeni bul ve raporda bir paragrafla açıkla.
2. Kural: ana malzeme = yetişkin porsiyonlu kaynaklardaki ana malzeme miktarının medyanı. Diğer malzemeler = medyan oran × ana malzeme. `aralik` = **aynı** yetişkin kaynakların porsiyon başı min–max'ı.
3. Test (`test_adim_c.py`): malzemelerin ≥ %95'i kendi aralığında olmalı. Dışında kalan her malzeme gerekçesiyle `cikti/aralik_disi.csv`'ye yazılır.
4. C'yi yeniden çalıştır, `kcal_karsilastirma.csv`'yi yenile.

### D2. Arayüz düzeltmeleri (küçük)
- Veritabanı listesi: başlıkta "kcal / 100 g" yazıyor ama yemek satırları porsiyon değeri gösteriyor. Yemek satırında sayının yanına "/ pors." yaz. Başlığın altına tek satır not: "besin: 100 g · yemek: 1 porsiyon".
- Sayaç: "2 besin" değil, "2 yemek" veya "3 besin · 2 yemek".
- Renk karesi tablonun ortasında duruyor. Ad sütununun hemen solunda olsun.
- Yemek sayfası: besin değeri tablolarındaki "1 porsiyon" başlığı değer sütununun üstüne sağa hizalansın (şu an ortada asılı).
- Hızlı bakışta "1 pors. ≈ 165 g pişmiş" yazısının yanında kaynağı göster: "(OGÜ şartnamesi genel kuralı)".

### Dur noktası
D1 raporu (neden, aralık dışı sayısı, 5 örnek yemeğin yeni değerleri: Mercimek çorbası, Domates salatası, Bulgur pilavı, Buhara pilavı, Karnıyarık) + D2 ekran görüntüleri + Diyet'te İzmir köfte (Kızartma seçili).
