# İkon ve çizim dili: ozalit / kara kalem

Karar (10 Aralık 2026, Kemal): ikonlar ve çizimler **teknik çizim** dilinde olacak. Bir mühendisin ozalit kâğıdına ya da bir çizimcinin kara kalemle çizdiği gibi: belirgin, detaylı, ama şık ve sakin. Kemal'in OZALIT oyunundaki çizim diliyle aynı aile.

Neden işe yarar: yapay zekâ ikonlarının ortak noktası düz, yuvarlak, içi dolu, "sevimli" şekiller. Gerçek el çizgisi, tarama (hatching), ölçü çizgisi ve gerçek besinin gerçek biçimi bunun tam tersi. Mercimeği "üç nokta" diye değil, gerçek bir mercimek tanesinin kesitiyle göstermek bizi ayırır.

## Kurallar

### Çizgi
- Tek mürekkep rengi. Seçenekler (Kemal karar verecek):
  - **Grafit:** `#2B2B2B`, kara kalem hissi
  - **Ozalit mavisi:** `#2E3A87`, klasik diazo baskı mavisi
- Zemin her zaman beyaz ya da şeffaf. **Mavi zeminli "blueprint" yok** (o da klişe), **grafik kâğıdı / ızgara zemin yok**, kâğıt dokusu yok.
- Çizgi kalınlığı iki kademe: kontur kalın, iç detay ve tarama ince (oran yaklaşık 2:1).
- Gölge ve hacim yalnızca **paralel tarama ve çapraz tarama** ile. Gri dolgu, gradyan, yumuşak gölge yok.
- Hafif el titremesi kabul, karikatür değil. Mühendis el yazısı gibi kontrollü.

### Konu
- Her grup **gerçek bir besinle** temsil edilir, soyut simgeyle değil:

| Grup | Çizilecek nesne |
|---|---|
| Tahıl, ekmek | Buğday başağı, yanında tek tane kesiti |
| Kurubaklagil | Mercimek ve nohut taneleri, biri kesit |
| Et, balık, yumurta | Yumurta, yarısı kesit (sarısı tarama ile) |
| Süt ürünleri | Süt şişesi ya da bir dilim beyaz peynir |
| Sebze | Domates, yarım kesit, çekirdek odaları görünür |
| Meyve | Elma, yarım kesit, çekirdekler |
| Yağlar | Zeytin dalı ve tek zeytin |
| Kuruyemiş, tohum | Ceviz, kabuğu yarım |
| Şeker, tatlı | Kesme şeker küpleri |
| İçecek | İnce belli çay bardağı |
| Baharat | Pul biber ve küçük kaşık |

- Hepsi aynı açıdan (hafif üstten 3/4 ya da tam yandan; set içinde tek açı), aynı ölçek mantığıyla.
- Teknik çizim detayları **ölçülü**: istenirse küçük bir ölçü çizgisi ya da kesit işareti (A–A), her ikonda değil, büyük boyda.

### İki boy, aynı çizim
Detaylı çizim küçükte okunmaz. Bu yüzden her grup için iki sürüm:
1. **Çizim (64 px ve üstü):** tam detaylı, taramalı. Kullanım: tabak açıklaması, boş durum, PDF çıktısı, tanıtım.
2. **İşaret (12-20 px):** aynı çizimin sadeleştirilmiş, yalnızca konturdan oluşan hali. Tarama yok, en fazla 2-3 iç çizgi. Kullanım: liste satırları, değişim tablosu.
İşaret, çizimin "uzaktan görünüşü" olmalı; ayrı bir ikon gibi değil.

### Renk ile ilişkisi
Çizimler tek renk mürekkep. Grup renkleri ayrı yaşar (tabak dilimi, tablo hücresi, satır başındaki küçük renk çentiği). Çizimin içi grup rengiyle **boyanmaz**; en fazla çizimin arkasında küçük, düz bir grup rengi lekesi (kâğıda dökülmüş mürekkep gibi değil, düz şekil) denenebilir, Kemal onaylarsa.

## Üretim süreci

1. **Gemini ile tek seferde set üret.** 11 nesne tek görselde, aynı tarzda (ayrı ayrı üretilirse tarz kayar). Prompt aşağıda.
2. Beğenilen seti **ayrı ayrı kırp**, her birini 1024 px kare yap.
3. **Vektöre çevir:** Inkscape "Bitmap'i izle" (Trace Bitmap, tek renk, eşik) ya da `potrace`. Çıkan SVG'yi temizle: gereksiz düğümleri azalt, tek renk yap.
4. **İşaret sürümünü elle çıkar:** vektör çizimden konturları bırak, taramayı sil, 20×20 ızgaraya oturt, 1.5 px çizgi. Bu adım otomatik değil; Antigravity'ye SVG düzenletebilirsin ama son kontrol göz.
5. Test: 12, 16, 20, 64, 128 px'de beyaz ve açık gri zeminde, ayrıca tek renk siyah baskıda (PDF) okunuyor mu?
6. Dosyalar: `tasarim/ikonlar/cizim/{grup}.svg`, `tasarim/ikonlar/isaret/{grup}.svg`.

## Gemini prompt'u (set)

```
A single sheet of 11 technical pencil drawings of foods, arranged in a clean 4-4-3 grid on a plain pure white background, each drawing isolated with generous space around it, no labels, no text, no frames, no grid paper, no texture.

Style: precise engineering-illustration line art, like an old diazo (ozalit) print or a careful graphite pencil study by an industrial draughtsman. One single ink color only: dark graphite grey (#2B2B2B). Confident outer contour lines, thinner interior detail lines, volume and shadow shown ONLY with fine parallel hatching and cross-hatching. No grey fills, no gradients, no soft shading, no color, no cartoon style, no cute rounded shapes. All objects drawn from the same three-quarter top view at a consistent scale and line weight, so they clearly belong to one set.

The 11 objects:
1. a wheat ear with one grain shown in cross-section next to it
2. a few red lentils and two chickpeas, one chickpea cut in half
3. an egg, half cut away showing the yolk in hatching
4. a small glass milk bottle
5. a tomato cut in half showing the seed chambers
6. an apple cut in half showing the core and seeds
7. a short olive branch with leaves and one olive
8. a walnut with half of the shell removed
9. three sugar cubes, slightly stacked
10. a Turkish tulip-shaped tea glass (ince belli çay bardağı), empty, with a small saucer
11. a small spoon holding red pepper flakes (pul biber)

Botanically and physically accurate shapes, calm and elegant, high resolution, crisp lines suitable for vectorization.
```

Ozalit mavisi istenirse `dark graphite grey (#2B2B2B)` yerine `deep diazo-print blue (#2E3A87)` yaz.

### Kabul kriterleri (Gemini çıktısı)
- [ ] 11 nesne de doğru ve tanınır (özellikle çay bardağı ince belli, pul biber pul pul).
- [ ] Tek renk; gri dolgu, renk lekesi yok.
- [ ] Hepsi aynı açı, aynı çizgi kalınlığı, aynı ölçek.
- [ ] Zemin düz beyaz; ızgara, doku, gölge yok.
- [ ] Yazı, imza, filigran yok.
- [ ] Vektöre çevrildiğinde çizgiler kopmuyor (yeterince keskin).

Biri tutmazsa tüm seti yeniden üretmek yerine "aynı stilde yalnızca şu nesneyi yeniden çiz" diye referans görselle iste.

## Güncelleme (10 Aralık 2026, Kemal'in önerisi): grup madalyonları
Tek nesne grubu tam anlatmıyor (yumurta → "et grubu" okunmuyor). Bu yüzden **üç katman**:
1. **Madalyon (64 px+):** ince çift çizgili daire içinde gruba özgü 3 besin (ör. et: kuşbaşı et + balık + yumurta). Tabak açıklaması, PDF, boş durumlar. Daire dolgulu rozet DEĞİL; gravür madalyonu gibi yalnızca çizgi.
2. **Tek nesne çizimi:** set_v2 (zaten onaylı), madalyonun içinden en tanınır nesne olarak yedekte.
3. **İşaret (12-20 px):** madalyondaki en ayırt edici TEK nesnenin konturu. Küçük boyda kompozisyon okunmaz.
Madalyon seti için prompt Claude'dan (sohbette); çıktı `tasarim/ikonlar/ham/madalyon_v1.png`.
- Sonuç (10 Aralık): daireli madalyon reddedildi (çıkartma/rozet görüntüsü, gri yumuşak gölge). Çerçevesiz 3'lü küme seti onaylandı: `tasarim/ikonlar/ham/grup_v1.png`.
