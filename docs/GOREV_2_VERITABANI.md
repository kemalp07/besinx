# Görev 2: Veritabanı bölümü (Antigravity)

Önce oku: URUN.md (en alttaki "Ürün yapısı" ve "Grup filtresi"), TASARIM_KURALLARI.md (yasaklar), VERI.md.
Aynı uygulama (`uygulama/`), yeni bölüm. Sunucu yok, veri `besinler.json`.

## Adım 1: İskelet
- Üst çubuk: sol başta ürün adı yeri (şimdilik "Besin" yazısı), yanında iki bölüm bağlantısı **Veritabanı · Diyet** (düz metin, seçili olan koyu ve altı çizili; sekme kutusu/hap YOK).
- Basit yönlendirme (hash tabanlı, kütüphane yok): `#/veritabani`, `#/veritabani/besin/<id>`, `#/diyet`. Diyet mevcut ekran.

## Adım 2: Veritabanı ana sayfası
- Sayfa genişliğinde arama (Diyet'teki arama mantığı ve çekirdek önceliği aynen, ortak bileşen).
- Altında grup filtresi (URUN.md "Grup filtresi"): 11 grup, 20 px işaret + ad. Grup seçiliyken boş aramada o grubun çekirdek besinleri, sonra diğerleri (sayfalı, 50'şer).
- Sonuç listesi tablo: ad · grup karesi · kcal/100 g · protein · yağ · karbonhidrat · kaynak. Sütun başlığına tıklayınca sıralama.

## Adım 2b: Satır içi hızlı bakış (ÖNCELİKLİ — Kemal'in ana isteği)
Sayfa değiştirmeden bakmak esas kullanım.
- Satıra tıklayınca (ya da ↑↓ ile seçip Enter) satırın hemen altında küçük bir panel açılır; aynı anda yalnız bir panel açık. Esc kapatır.
- Panelin solunda **miktar alanı**, açılınca otomatik odakta, varsayılan "100 g". Yazılan miktar anında tüm değerleri değiştirir (Hesapla düğmesi YOK).
- Miktar ayrıştırıcı (`miktar.ts`, testli): "100", "100 g", "100g", "1 kg", "1,5 kg", "1.5 kg", "250 mg", "0,5 g". Birimsiz sayı = gram. Türkçe ondalık virgül desteklenir. Geçersiz girişte son geçerli değer kalır, alan altında küçük gri "örn. 150 g, 1 kg, 500 mg". (Ev ölçüleri — "1 su bardağı" — ölçü tablosu gelince eklenecek; kod buna açık olsun.)
- Panelde **temel değerler** (büyük, tek sıra): Enerji kcal · Protein · Yağ · Karbonhidrat.
  Altında **birkaç değer daha** (küçük, iki sütun): Lif · Şeker · Doymuş yağ · Sodyum · Potasyum · Kalsiyum · Demir · Kolesterol.
  Boş değer "—". Birimler g/mg/µg doğru; çok küçük değerler için ondalık 2 hane, büyükler tam sayı.
- Panelin sağında iki bağlantı: **tüm değerler** (besin sayfasına gider, aynı miktarla: `#/veritabani/besin/<id>?m=150g`) ve **diyete ekle** (bu miktarla).
- Panel açıkken ↑↓ başka satıra geçer ve paneli oraya taşır; miktar korunur (aynı miktarla besinleri karşılaştırmak için).

## Adım 3: Besin sayfası (`#/veritabani/besin/<id>`)
- Başlık: Türkçe ad (büyük), altında orijinal ad (ad_en / ad_de, küçük gri) ve kaynak (BLS 4.0 / USDA SR / USDA Foundation, kod ile).
- Sağ üstte grup çizimi (cizim/ tek nesne, 96 px).
- Miktar alanı: Adım 2b'deki ayrıştırıcı (g/mg/kg); URL'deki ?m= değeriyle açılır; tüm değerler anında o miktara göre.
- 29 öge, 4 blok: Enerji ve makrolar · Yağ asitleri ve kolesterol · Mineraller · Vitaminler. Her satır: değer, birim, veri kökeni (analiz / hesaplanmış değer / literatür / tahmin). Boş değer "—" ve "ölçülmemiş"; asla 0 yazma.
- "Diyete ekle" düğmesi: Diyet'teki aktif öğüne bu gramla ekler ve Diyet'e geçer.
- "Benzerleri": aynı alt gruptan enerjisi ±%25 olan 5 besin (arama.ts'teki yerine mantığı).
- Kaynak dipnotu: BLS için DOI 10.25826/Data20251217-134202-0, USDA için FDC ID ve "FoodData Central" atfı.

## Adım 4: Karşılaştırma (küçük)
- Besin sayfasında "karşılaştır" → ikinci besin seçilir → iki sütun yan yana (aynı gram). Fazlası yok.

## Yapma
- Hesap/giriş, sunucu, analitik/izleme betiği.
- Değer uydurma, yuvarlayıp 0 gösterme.
- Hap etiket, kart içinde kart, sol renk şeridi.

## Bitince
Testler (miktar ayrıştırıcı: tüm örnek girişler ve hatalı girişler; panelde miktar değişince değerler; yönlendirme, besin sayfasında gram değişince değerler, boş değerin "—" görünmesi), ekran görüntüleri (satır içi panel açık ve miktar 1 kg yazılmış hali, ana sayfa, grup filtresi seçili, besin sayfası, karşılaştırma). Dur.
