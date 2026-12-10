# Veri

## Kaynaklar
| Kaynak | Ne | Lisans | Not |
|---|---|---|---|
| USDA FoodData Central, SR Legacy (2018) | ~7.800 besin | Kamuya açık, CC0. Kaynak gösterilmesi rica ediliyor | Klasik ABD besin tablosu |
| USDA FoodData Central, Foundation Foods (29.10.2026) | 498 besin | CC0 | Laboratuvar analizli, en kaliteli |
| BLS 4.0, Max Rubner-Institut (Aralık 2025) | 7.140 besin | Ücretsiz, "lisans engeli olmadan"; uygulama ve yazılım geliştirme kullanım alanı olarak sayılıyor | **Ham Excel dağıtılmaz** (yeniden dağıtım şartı belirsiz). Yayın öncesi enstitüden yazılı teyit alınacak. Atıf: Max Rubner-Institut (2025): Bundeslebensmittelschlüssel (BLS), Version 4.0, DOI: 10.25826/Data20251217-134202-0 |
| Türk literatürü (`TR_LITERATUR`) | 69 geleneksel Türk besini (peynir, et ve balık, tahıl, tatlı, kuruyemiş, baklagil, ayran), hakemli makale ve tezlerdeki laboratuvar analizi | Makaleye göre değişir: CC BY, CC BY-NC ya da belirtilmemiş | Her besin tek makaleye dayanır, künyesi besin sayfasında. Ayrıntı ve lisans listesi: `docs/LITERATUR.md` |
| TÜRKOMP | 580 besin, Türkiye'de analiz | Ticari kullanım firma üyeliğiyle | **Henüz eklenmedi**; üyelik şartları öğrenilecek |

## Veri hattı
`veri/besin_veri/besin_temizle.py` ham dosyaları okur, `cikti/temel_besinler.csv` üretir. Ham dosyalar bu klasörde yok (Kemal'de). 69 test: `python -m pytest -q test_besin_temizle.py`.

## `temel_besinler.csv` sütunları
| Sütun | Anlam |
|---|---|
| `kaynak` | `USDA_SR`, `USDA_FOUNDATION`, `BLS_4_0` |
| `kaynak_id` | Kaynaktaki kimlik (fdc_id ya da BLS kodu) |
| `ad_en`, `ad_de`, `ad_tr` | Adlar. `ad_tr` henüz boş (Gemini ile çevrilip Kemal onaylayacak) |
| `grup`, `alt_grup` (+ `_ad`) | 11 temel grup ve alt grupları (`config/gruplar.json`) |
| `durum` | `cig` ya da `pismis` |
| `gizli` | `True` ise aramada varsayılan olarak görünmez (markalı ürün, domuz eti) |
| `markali` | Açıklamada marka adı var |
| `veri_kokeni` | BLS için değerin nasıl elde edildiği (analiz, tarif hesabı, literatür...). USDA'da boş |
| `karbonhidrat_yontemi` | Aşağıya bak |
| 29 besin ögesi | 100 g yenilebilir kısım başına. Kodlar: `config/besin_ogeleri.json` |

## Önemli tanımlar
- **Karbonhidrat = kullanılabilir karbonhidrat (lif hariç).** BLS böyle veriyor. USDA "farktan" veriyor ve lifi içeriyor; betik lifi çıkarıyor. Lif değeri yoksa USDA değeri olduğu gibi kalır ve `karbonhidrat_yontemi` = "farktan, lif dahil" yazar. Arayüz bu durumda küçük bir not gösterir.
- **Enerji:** Her kaynağın kendi hesabı (BLS lifi 2 kcal/g sayar). Karıştırma, yeniden hesaplama yapma.
- **A vitamini:** yalnızca RAE (µg). IU kullanılmaz.
- **Folat:** yalnızca DFE / folat eşdeğeri (µg).
- **K vitamini:** yalnızca K1.
- **Eser ve ölçüm sınırı altı (BLS: TR, <LOD, <LOQ):** 0. **Ölçülmemiş:** boş. Boş, sıfır değildir; arayüzde "veri yok".

## Besin denetimi
`veri/besin_veri/besin_denetim.py` 9.076 besini tek tek kontrol eder (enerji-makro tutarlılığı, bileşim toplamı,
yağ asidi ve şeker alt toplamları, aralık, eksi değer, ad). Değer değiştirmez. Sonuç: `docs/BESIN_DENETIMI.md`.
Kaynağın kendi iç tutarsızlığı olan besinlere `besinler.json`'da `tutarsizlik` notu yazılır, besin sayfasında görünür.
Tek düzeltme: USDA'da farktan hesaplanıp eksiye düşen karbonhidrat (8 besin, en çok -0,48 g) 0 yazılır.

## Aynı besin birden fazla kaynakta
İkisi de tutulur. Arayüzde öncelik: TÜRKOMP (eklenince) > BLS > USDA Foundation > USDA SR. Kullanıcı satırdan kaynağı değiştirebilir.

## Bilinen sınırlar
- ABD unu demirle zenginleştirilmiş; USDA ekmek ve un değerlerinde demir Türkiye için yüksek çıkar (beyaz ekmek: USDA 3,6 mg, BLS 0,9 mg). Tahıl grubunda BLS öncelikli olmalı.
- Mercimek, bulgur gibi Türk temel besinlerinde USDA zayıf; BLS'de kırmızı mercimek, salamura beyaz peynir, ayran var.
- Pişmiş Türk yemekleri (tarifler) henüz yok. Sonraki aşama.
- Türk ev ölçüleri (kepçe, kibrit kutusu, ince dilim) henüz yok. USDA `food_portion.csv` Amerikan ölçüleri içeriyor; Türk ölçüleri Kemal tanımlayacak.

## Karşılaştırma
`cikti/usda_bls_karsilastirma.csv`: 8 temel besinde USDA ve BLS farkı. Makale için başlangıç tablosu.

## Türkiye'ye özgü eksikler (karar 10 Aralık 2026)
TÜRKOMP verisi izinsiz (kazınmış) kullanılmaz. Eksikler:
1. Bileşik ürünler (simit, sucuk, lokum, bisküvi, kek, biber salçası, leblebi…) → standart reçete + BLS/USDA malzemeleriyle tarif hesabı.
2. Tek besinler (kızılcık, iğde, alıç, kabak çiçeği, ebegümeci, turp otu, mürdümük…) → hakemli makalelerdeki analiz değerleri, kaynak gösterilerek; çoğu başka adla BLS/USDA'da olabilir, önce ad eşlemesi denenir.
3. TÜRKOMP'a ücretsiz/eğitim amaçlı kullanım izni için resmi başvuru (isteğe bağlı).
4. Ek (10 Aralık 2026): sucuk, pastırma, tulum, civil, tarhana, leblebi, pestil gibi ürünlerin bir kısmı için ürünün kendisini analiz eden hakemli makale bulundu; bunlar `TR_LITERATUR` kaydı olarak eklendi (`docs/LITERATUR.md`). Madde 1'deki tarif hesabı bunların yerine geçmez, ikisi yan yana durabilir.

## Ev ölçüleri (`veri/olculer/`)

- **Kaynak:** USDA SR Legacy `food_portion.csv` (CC0), `ham/` klasöründe.
- **Yöntem:** USDA'nın "1 cup = X g" gibi satırlarından yoğunluk (g/ml) çıkarılır, Türk ölçüsünün hacmiyle çarpılır. Türk ölçüleri `turk_olculeri.json`'da: su bardağı 200 ml, çay bardağı 100, yemek kaşığı 15, tatlı kaşığı 10 (düşük güven), çay kaşığı 5. Adet, dilim, diş, demet gibi doğal birimler olduğu gibi alınır.
- **Alınmayanlar:** oz/lb, "serving", paket/kutu/kavanoz, cubic inch ve 0,03–2,0 g/ml dışında yoğunluk. Bilinmeyen nitelikler (ör. bir hazırlanış şekli) atlanır ve `cikti/olcu_raporu.csv`'ye yazılır.
- **BLS:** BLS'nin kendi ölçü tablosu yok. 152 çekirdek BLS besinine, `bls_usda_olcu_eslesme.json`'daki elle kontrol edilmiş eşleşmeyle benzer USDA besininin ölçüsü ödünç verilir. Kaynak metni "benzer USDA besininden (...)" diye başlar. Türü farklı balıklar ve "adet"i belirsiz çikolatalar bilerek eşlenmedi.
- **Çalıştırma:** `python olculer/olcu_aktar.py` → `veri/web/olculer.json`. Test: `pytest olculer`.
- **Uygulamada:** besin sayfasında ölçü düğmeleri ve "Ölçüler nereden geliyor?" açıklaması; veritabanı hızlı bakışta ve diyet satırında tek tıkla ölçü. Miktar kutusuna "2 su bardağı" yazılabilir. Dosya yoksa uygulama ölçüsüz çalışır.
- **Eksik:** USDA Foundation besinlerinin porsiyon dosyası (`food_portion.csv`, Foundation sürümü) henüz yok.
