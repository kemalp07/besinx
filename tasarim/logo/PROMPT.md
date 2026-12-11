# Logo yeniden çizim promptları (Gemini vb.)

Amaç: Kemal'in kedi + B çizimini (`kaynak_kedi_B.png`) temizlemek. Düzeltilecekler:

1. Zemin gerçekten şeffaf olsun; dama deseni resmin içine "basılmış" olmasın.
2. Kedi, tanıtım sayfasındaki Sütlaç'la aynı kedi olsun (kulak, yüz maskesi, kafa biçimi).
3. B küçükte de okunsun; kedi B'nin gövdesini kapatmasın.
4. Kenarlar temiz olsun, gri hale / bulanık kenar olmasın.
5. Sekme simgesi için ayrı, sade bir sürüm (yalnız kedi kafası).

Görsel üreticiler gerçek şeffaf PNG vermeyebilir. O yüzden promptlar **düz beyaz zemin** ister; şeffaflığı biz çıkarırız (vektöre çevirirken beyaz silinir). "Transparent background" yazınca çoğu araç dama desenini resmin içine çiziyor; bu sorunun kaynağı buydu.

Her promptun yanına referans olarak iki görsel ekle: `kaynak_kedi_B.png` ve sayfadaki Sütlaç görseli.

## 1. Ana işaret (kedi + B)

```
Redraw the attached logo as a clean flat vector-style mark: a cat biting the top-left corner of a heavy capital letter B.

Keep the same cat character as the second reference image (same ear shape, same face mask pattern, same head proportions). The cat is drawn only from the head and front paws; it peeks from behind the B and bites the B's upper-left corner.

The letter B: very bold, rounded geometric sans-serif, dark navy #232834, solid fill. The B must stay fully readable: the cat may cover at most the top-left corner, never the two bowls of the B.

Cat colors only: warm light grey #DEDBD3, mid grey #5C5E68, outline #303238. Exactly four flat colors in the whole image, including the navy B. No gradients, no shading, no texture, no soft shadows, no highlights.

Clean, even outlines of consistent thickness, crisp edges, no blur, no grey halo around shapes. Simple shapes that still read at 32 pixels.

Plain solid pure white background (#FFFFFF), nothing else on it. No checkerboard pattern, no frame, no text, no watermark. Centered, generous margin, square 1024x1024.
```

## 2. Sekme simgesi (yalnız kedi kafası)

```
Using the same cat character as the attached references, draw only the cat's head, front view, as an app icon mark.

Very simplified, bold shapes made to be recognized at 16 to 32 pixels: two clear triangular ears, the face mask as one big shape, two eyes as simple solid shapes, no whiskers, no fur detail, no small lines.

Colors only: #DEDBD3, #5C5E68, #303238, and dark navy #232834 for a solid circle behind the head. Four flat colors, no gradients, no shading, no texture.

Thick outlines, crisp edges, no grey halo. The head fills about 80 percent of the circle.

Plain solid pure white background outside the circle, no checkerboard, no text. Square 1024x1024.
```

## 3. İsteğe bağlı: tam yazı "besinX"

Yazıyı görsel üreticiye yazdırmak yerine gerçek yazı tipiyle dizmek daha güvenilir (harfler bozulmaz, sonra değiştirilebilir). Yine de denemek istersen:

```
A horizontal wordmark reading exactly "besinX" (lowercase b-e-s-i-n, capital X), where the first letter is the attached cat-and-B mark used as the "b".

The remaining letters "esin" in a heavy rounded geometric sans-serif that matches the weight and roundness of the B, color #304059. The final "X" in the same typeface, color #2B6FA8.

Letters sit on one baseline; the cat mark is the same height as the B would be. Flat colors only, no gradients, no shadows, no outline around the letters.

Plain solid pure white background, no checkerboard, no other text. Wide format 2048x768.
```

## Sonra

1. Beğendiğin görseli `tasarim/logo/` içine koy.
2. Claude vektöre çevirir: 4 renge sabitler, beyaz zemini siler, `besinx-isaret.svg` / `besinx-simge.svg` ve PNG boylarını yeniden üretir.
3. 16, 32, 64 px'de beyaz ve koyu zeminde kontrol edilir.
