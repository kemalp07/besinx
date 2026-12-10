# Antigravity'ye verilecek görev: Temel besin veri tabanı (Aşama 1)

> **DURUM (10 Aralık 2026):** Adım 0-3 Claude tarafından gerçek USDA (SR Legacy + Foundation) ve Almanya BLS 4.0 verisiyle tamamlandı. `cikti/temel_besinler.csv` hazır (10.020 kayıt; 69 test geçiyor). Betiğin adı artık `besin_temizle.py`, testler `test_besin_temizle.py`. **Sadece Adım 4'ü (Türkçe isimler) yap.** Yeniden çalıştırman gerekirse: `python besin_temizle.py --sr ham/sr_legacy --foundation ham/foundation --bls ham/bls/BLS_4_0_2025_DE/BLS_4_0_Daten_2025_DE.xlsx --cikti cikti` (ham dosyalar pakette yok, Kemal'de).

Bu klasörde BeBiS'e alternatif ücretsiz bir besin analiz aracının **veri temeli** var. Senden istenen, hazır betiği gerçek USDA verisiyle çalıştırmak, sonuçları kontrol etmek ve Türkçe isim adımını eklemek. Arayüze, tariflere ve veri tabanı sunucusuna **bu aşamada dokunma**.

## Klasör yapısı
```
besin_veri/
  config/gruplar.json          # 11 temel besin grubu, alt gruplar, eşleme kuralları
  config/besin_ogeleri.json    # tutulacak 29 besin ögesi, USDA kimlikleri, birim dönüşümleri
  besin_temizle.py              # USDA + BLS -> temiz tablo
  test_besin_temizle.py         # 69 test (sahte verilerle)
  ham/                         # indirilen USDA dosyaları buraya
  cikti/                       # sonuçlar buraya
```

## Adım 0: Kurulum
- Python 3.11+, `pip install pandas pytest`
- `python -m pytest -q test_besin_temizle.py` → 69 testin hepsi geçmeli. Geçmezse önce onu düzelt, `config` dosyalarındaki kuralları değiştirme.

## Adım 1: Veriyi indir (bunu Kemal elle yapacak, sen sadece klasörleri kontrol et)
https://fdc.nal.usda.gov/download-datasets adresinden **CSV** formatında:
1. **SR Legacy** → `ham/sr_legacy/` içine aç
2. **Foundation Foods** (en güncel sürüm) → `ham/foundation/` içine aç

Her iki klasörde `food.csv`, `food_nutrient.csv`, `nutrient.csv` olmalı. Zip açılınca iç içe bir klasör daha çıkarsa dosyaları bir üst seviyeye taşı.
Markalı ürünler (Branded Foods), FNDDS ve diğer paketleri **indirme**.

## Adım 2: Çalıştır
```
python besin_temizle.py --sr ham/sr_legacy --foundation ham/foundation --cikti cikti
```

## Adım 3: Kontrol et ve bana (Kemal'e) rapor ver
1. `cikti/grup_ozeti.csv`: her grupta kaç kayıt var? Boş kalan grup ya da 2.000'den fazla kayıt alan alt grup varsa yaz.
2. `cikti/eksik_degerler.csv`: enerji, protein, yağ, karbonhidratta boşluk %5'i geçiyorsa yaz.
3. Stderr'de "dönüştürülemedi" uyarısı varsa hangi öge ve birim olduğunu yaz.
4. Şu 10 besini `temel_besinler.csv` içinde bul, grubunu ve 100 g başına enerji/protein değerini listele, USDA web sitesindeki değerle elle karşılaştır:
   Lentils raw, Chickpeas mature seeds raw, Bulgur dry, Rice white long-grain raw, Spinach raw, Tomatoes red ripe raw, Egg whole raw fresh, Cheese feta, Beef ground 80% lean raw, Oil olive.
5. `cikti/atilanlar.csv` içinden rastgele 30 kayda bak; aslında Türk mutfağında kullanılan bir ham besin yanlışlıkla atılmışsa listele.

**Sınıflama hatası bulursan** kodu değil `config/gruplar.json` içindeki anahtar kelimeleri düzelt, her düzeltme için `test_besin_temizle.py` içine bir test satırı ekle, testleri tekrar çalıştır.

## Adım 4: Türkçe isimler (yeni betik: `turkce_isim.py`)
- Girdi: `cikti/temel_besinler.csv`. Sadece `ad_tr` boş olan ve `gizli == False` olan satırlar (markalı ürünler ve domuz eti gizli, çevirme).
- Kemal'in mevcut Vertex AI (Gemini) kurulumunu kullan. 50'şerli gruplar halinde gönder.
- Modelden beklenen: kısa, diyetisyenin anlayacağı Türkçe ad. Örnek: `Lentils, raw` → `Mercimek, kırmızı/yeşil, çiğ` değil, açıklamada ne yazıyorsa o: `Mercimek, çiğ`. Pişirme durumunu ve yağ oranı gibi ayırt edici bilgiyi koru (`Dana kıyma, %20 yağlı, çiğ`).
- BLS satırlarında `ad_de` (Almanca) ve `ad_en` birlikte gönderilsin; Almanca ad daha kesin olabilir.
- Model marka adı, uydurma bilgi ya da açıklamada olmayan bir şey eklememeli.
- Çıktıyı `cikti/temel_besinler_tr.csv` olarak yaz; orijinal dosyanın üzerine yazma.
- Ayrıca `cikti/kontrol_listesi.csv` üret: `ad_en`, `ad_tr`, `onay` (boş) sütunlarıyla; Kemal elle onaylayacak. Sıralama: önce BAKLAGIL, TAHIL, SEBZE, MEYVE, SUT, ET; grup içinde `durum == cig` olanlar önce.
- Tekrar çalıştırıldığında daha önce çevrilmiş satırları yeniden göndermesin (maliyet).

## Yapma
- Değerleri yuvarlama, tahmin etme ya da eksikleri doldurma. Boş olan boş kalsın.
- IU cinsinden A/D vitamini ya da DFE olmayan folatı "dönüştürerek" ekleme.
- TÜRKOMP verisi ekleme; firma üyeliği şartları henüz netleşmedi.
- BLS ham Excel dosyasını uygulamayla birlikte dağıtma; yeniden dağıtım şartı belirsiz, sadece işlenmiş değerler kullanılacak.
- Veri tabanı, API, arayüz kurma; sonraki aşama.

## Bitince
Kısa bir rapor: kaç kayıt tutuldu, grup dağılımı, 10 besinlik karşılaştırma tablosu, bulduğun sınıflama hataları ve düzeltmeler, çeviri maliyeti (kaç istek).
