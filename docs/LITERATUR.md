# Türk literatüründen besinler (TR_LITERATUR)

BLS ve USDA tablolarında olmayan geleneksel Türk besinleri, hakemli dergilerdeki laboratuvar
analizlerinden eklenir. TÜRKOMP verisi izin alınmadan kullanılmaz (`docs/VERI.md`, 10.12.2026 kararı);
bu yüzden yalnız makalelerin kendi ölçümleri alınır.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `veri/literatur/kanit/*.json` | Makalelerden iki kez okunarak toplanan ham değerler: künye, lisans, örnek, tablo, baz, birim. 40 besin, 66 makale. |
| `veri/literatur/TOPLAMA_KURALLARI.md` | Toplamanın kuralları (uydurma yok, çift okuma, baz ve birim kaydı). |
| `veri/literatur/secim.json` | Veritabanına alınan kayıtlar ve her kayda giren değerler. |
| `veri/literatur/literatur_aktar.py` | Değerleri kanıtla karşılaştırır, ürüne çevirir, `veri/web/besinler.json`'a ekler. `web_aktar.py` sonunda kendiliğinden çalışır. |
| `veri/literatur/cikti/denetim.csv` | Her kaydın hesap adımları, elle gözden geçirmek için. |

## Seçim kuralları

- Bir kayda yalnız tek makaleden değer girer. Farklı makaleler karıştırılmaz, ortalaması alınmaz.
- Su (ya da kuru madde), protein, yağ ve kül aynı makalede ölçülmüş olmalı. Biri eksikse besin alınmaz
  (tek istisna: dut pekmezinde yağ ölçülmemiş, pekmezde ihmal edilebilir olduğu için alındı ve not düşüldü).
- Kontrol ya da geleneksel örnek alınır; deney grupları (katkılı, değiştirilmiş üretim) alınmaz.
- Değerlerin toplamı 100'ü belirgin aşıyorsa ya da tablo okuması şüpheliyse besin alınmaz.
- Makalenin ölçmediği öge boş kalır. Tahmin, benzer besinden ödünç ya da tablo değeri yazılmaz.

## Hesap kuralları

- Kuru madde bazlı değerler aynı makalenin nemiyle ürüne çevrilir: değer x (100 - su) / 100.
- Kuru maddede yüzde (ör. «kuru maddede yağ») kuru madde oranıyla çarpılır.
- Su verilmemişse su = 100 - kuru madde.
- Karbonhidrat farktan: 100 - su - protein - yağ - kül. Toplam diyet lifi ölçülmüşse ayrıca lif çıkarılır
  (`kh_yontem`: «kullanılabilir (farktan - lif)»); ölçülmemişse «farktan, lif dahil». Eksi çıkarsa 0 yazılır.
- Enerji makalede varsa ondan alınır; yoksa 4 x protein + 9 x yağ + 4 x karbonhidrat (+ 2 x lif) ile hesaplanır.
- Sodyum tuzdan hesaplanır: 1 g NaCl = 393,4 mg Na.
- Her kaydın `hesap_notu` alanı bu adımları yazar; uygulama besin sayfasında gösterir.

## Eklenen besinler (19)

| Besin | Makale | Not |
|---|---|---|
| Sucuk, kangal | Erdoğrul ve Ergün 2005, İÜ Vet Fak Derg | 60 örnek, kuru sucuk (nem %20,8) |
| Pastırma, sırt ve kuşgömü | Gençcelep ve ark. 2022, Harran Tarım Gıda Derg | Kastamonu; kuşgömünde toplam 100,46, karbonhidrat 0 |
| Sızgıt, geleneksel | Özer ve ark. 2019, TURKJANS | Kolesterol de ölçülmüş |
| Tavuk döner, pişmiş | Türkmen ve Tiske İnan 2025, Selcuk J Agric Food Sci | Yalnız döner eti |
| Tulum peyniri, Erzincan | Akyüz, Atatürk Üni Ziraat Fak Derg (yıl PDF'te yok) | Tuz tabloda 4,68, metinde 4,66 |
| Civil peyniri | Çavuşoğlu ve Bingöl 2025, Food and Health | Genel ortalama; farktan karbonhidrat 8,6 g yüksek |
| Çökelek | Dikici ve ark. 2007, Fırat Üni Sağ Bil Derg | |
| Eski kaşar, Ezine | Yüceer ve Doğan 2019, GIDA | |
| Taze kaşar | Yaldız ve Kurdal 2003, Gıda ve Yem Bil Tek | Yağ ve tuz kuru maddeden çevrildi |
| Manda kaymağı | Özbek ve ark. 2021, JAEFS | Mineraller alınmadı (katı üründe mg/L, Mg şüpheli) |
| Süzme yoğurt, pazar ve market | Güllü ve ark. 2023, Anim Health Prod Hyg | İki ayrı kayıt |
| Tarhana, Maraş | Yörükoğlu ve Dayısoylu 2016, Atatürk Üni Ziraat Fak Derg | Kuru maddeden çevrildi; enerji makaleden |
| Leblebi, sarı ve beyaz | Sayaslan ve ark. 2016, Akademik Gıda | Diyet lifi ölçülmüş |
| Dut pestili, köme | Yıldız 2013, Turk J Agric For | Şeker de ölçülmüş |
| Dut pekmezi, Tortum | Karataş ve Şengül 2018, TURKJANS | Yağ ölçülmemiş |

## Toplanıp alınmayanlar (kanıtta duruyor)

| Besin | Neden |
|---|---|
| Sızgıt, ticari | Aynı makalede su + protein + yağ + kül = 107,96 |
| Çökelek, çörek otlu (Akan 2024) | Karbonhidrat %12, peynir için kuşkulu |
| Civil (Arslaner ve Salık 2020) | Tablo sütunları karışık okunuyor |
| Lor | Ciftcioglu 2008 yalnız özet, kapalı erişim; Kılıçel 2004 yalnız kuru madde bazlı |
| Beyaz peynir, mihaliç (Akkaya 2024) | Kül yok |
| Firik | Baz (kuru/yaş) belirsiz |
| Lavaş | Yağ yok |
| Yufka, bazlama (Ertaş 2016) | Yalnız kuru madde bazlı, nem yok |
| Simit | Veri az |
| Erişte, sumak, tarhana (Cingöz 2025), dut pekmezi (Salık 2021) | Yalnız örnek başına değer, ortalama yok |
| Boza | Liyofilize örnek bazında |
| Keçiboynuzu pekmezi (Tetik 2010) | Kül yok |
| Üzüm pekmezi, lokum, tahin helvası, nar ekşisi, isot | Temel ögelerden biri eksik |
| Pastırma mineralleri (Aksu ve Erdemir 2014) | Başka makale ve kuru madde bazlı; Gençcelep kaydına karıştırılmadı |
| Antep fıstığı, fındık | Temel ögeler tam değil |

## Bulunamayanlar

Dövme buğday, Türk pidesi, kuru dut ve Kayseri pastırması için açık erişimli tam bileşim bulunamadı.
Antep fıstığında protein ve mineral veren Pala 1994 taranmış görüntü. Demirci 1988 (mihaliç, kaşar,
tulum, beyaz ve otlu peynir mineralleri) taranmış görüntü; metin tanıma ile ileride okunabilir.
Aranan yerler: DergiPark, PubMed, YÖK Tez, AcarIndex ve dergi sayfaları.

## Lisans

Sayılar olgu olduğu için makaledeki ölçüm değerleri kaynak gösterilerek kullanılabilir; makale metni,
tablosu ya da şekli kopyalanmaz. Yine de herkese açık yayından önce aşağıdaki durum gözden geçirilmeli.

- **CC BY 4.0:** Çavuşoğlu 2025, Dikici 2007 (lisans AcarIndex'te görüldü, yayıncı sayfası okunmadı), Özbek 2021.
- **CC BY-NC 4.0 (ticari olmayan kullanım):** Gençcelep 2022, Türkmen 2025, Akyüz, Yüceer 2019,
  Yörükoğlu 2016, Sayaslan 2016. Uygulama ücretli olursa bu kaynaklar için izin ya da hukuki görüş gerekir.
- **İzin belirsiz:** Erdoğrul 2005, Özer 2019, Yaldız 2003, Güllü 2023, Karataş 2018 (lisans yazmıyor);
  Yıldız 2013 (dergi «CC BY 4.0» diyor ama 2026 öncesi telif devri modelini de belirtiyor).
