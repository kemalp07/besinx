# Denetim 01 — bağımsız hesap ve besin tutarlılığı (2026-12-11)

**Durum:** araştırma; hiçbir kayıt yayımlama onayı almadı. Bu rapor reçete veya çekirdek veri değerlerini değiştirmez.

## Yeniden hesaplama
- Araştırma dalından 525 reçete, 4.540 satır okundu. Kullanılan 107 ayrı besin kimliğinin tamamı dalın mevcut temel besin CSV'sinde bulundu.
- 119 ön girdi hesabında 29 besin öğesinin 3.451 hücresi (eksik/NULL durumları dahil) bağımsız yeniden hesaplandı. Yerel taslak ile 0 uyuşmazlık (tolerans 1e-5).
- 406 reçete kısmi; 119 tam girdi hesabının 118'i en az bir aday/proxy eşleşme içeriyor. Pişmiş nihai ağırlık, yenilebilir miktar ve korunma faktörleri onaylanmadı.
- 52/119 girdi hesabında 29 alan eksiksiz; 67/119'da en az bir alan eksik.
- Eksik reçete sayıları: K vitamini 46, fosfor 43, şeker 28, E vitamini 26, C vitamini 8, A vitamini 7, D vitamini 5; lif, doymuş yağ, tekli doymamış yağ, B1, B2, B3, B6 ve B12 ikişer; folat 1. Eksik değerler sıfır değildir.

## Fiziksel tutarlılık
Su + protein + yağ + kullanılabilir karbonhidrat + lif toplamı 100 g'ı %2'den fazla aşan kaynak kayıtları (tarama eşiği, otomatik ret değil):
| ID | Besin | Toplam g/100 g | Tüm tariflerde etki | Tam girdi hesabında etki |
|---|---|---:|---:|---:|
| BLS_4_0:R459000 | Yaş maya | 115.28 | 8 | 2 |
| BLS_4_0:G760100 | Bezelye çiğ | 106.12 | 12 | 10 |
| BLS_4_0:G541100 | Yeşil tatlı biber | 104.67 | 15 | 4 |
| BLS_4_0:G490100 | Sarımsak | 103.18 | 103 | 20 |
| BLS_4_0:G311100 | Karnabahar | 102.63 | 3 | 3 |
| BLS_4_0:C214100 | Tip 405 un | 102.05 | 132 | 28 |
| USDA_SR:172617 | Kuzu kıyma | 102.03 | 2 | 0 |

Ham girdi toplamı düzeyinde %1'i aşan iki kütle çakışması: MEB2-007 Bazlama ve MEB2-045 Gözleme. Kaynak tanımları, kuru/yaş baz ve lif/karbonhidrat örtüşmesi incelenmeli; otomatik normalizasyon yapılmamalı. Reçete enerji taramasında 4/4/9 + 2 kcal/g lif hesabından %10 ve 20 kcal eşiği birlikte aşılan kayıt bulunmadı (kaynak enerji tanımları farklı olabilir).

## Alternatif besin duyarlılık testi (değişiklik uygulanmadı)
Ayrı ayrı denenen mevcut CSV kayıtları:
- BLS_4_0:R258100 -> USDA_SR:170931 (karabiber): 43 tam girdi reçetesinde fosfor eksikliği giderilebiliyor; en büyük parti enerji farkı 1.325 kcal.
- BLS_4_0:G760100 -> USDA_SR:170419 (bezelye): 10 tam reçetede K vitamini eksikliği giderilebiliyor.
- BLS_4_0:G490100 -> USDA_SR:169230 (sarımsak): 20 tam reçete etkileniyor; en büyük parti lif değişimi 4.98 g, kalsiyum 31.65 mg. Besin tanımı ve lif yöntemi kontrol edilmeli.
- BLS_4_0:G541100 -> USDA_SR:170427 (yeşil biber) ve BLS_4_0:G311100 -> USDA_SR:169986 (karnabahar) adayları; tür/işleme uygunluğu incelemesi gerekir.
- Yaş maya için bağımsız karşılaştırma: Çek gıda bileşimi veri tabanı https://www.nutridatabaze.cz/en/food/?id=251 ; ABD kaydı 175042 aday kaynak, mevcut CSV'de bulunduğu doğrulanmadı.

## Kaynak/uygulama hataları
- MEB2-183 Ev baklavası: MEB Cilt 2, basılı sayfa 183, HTML 193. Kaynak porsiyon aralığı 8–12; taslak 12–12. Düzeltme önerisi 8–12. Hamur açmada kullanılan nişastanın tamamı son üründe kalmayabilir; net tüketim ve şerbetin tutulumu ölçülmeli.
- MEB3-175 Mıhlama (Mıkla): yumurta-soğan-tereyağı yöresel tarifi; peynirli Karadeniz muhlamasıyla otomatik eşleştirilmemeli.
- BLS_4_0:U371100 (çok yağsız dana kol) 6 tam tarifte generic dana eti olarak kullanılıyor; yağ oranı/anatomik bölge doğrulaması gerekli.
- USDA_SR:172791 phyllo hamuru 3 reçetede, 2 tam girdi tarifinde aday; Türk yufkası kimliği ve zenginleştirme farkları kontrol edilmeli. TürKomp'a uyum için değer ayarlamayın.
- 14 tam ön girdi reçetesinde porsiyon sayısı yok. Pişmiş /100 g çıktısı mevcut değil.

## Sonraki kabul kriteri
Önce fiziksel kaynak hataları ve yüksek etkili besin eşleşmeleri; sonra mikro eksikler için kaynak ve birim uyumu; en son yenilebilir miktar, pişirme verimi ve bağımsız karşılaştırma. NULL'u sıfır olarak kullanmayın. Bu rapor birebir TürKomp uyumunu başarı ölçütü saymaz.
