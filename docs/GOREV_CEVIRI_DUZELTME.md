# Görev: Türkçe besin adlarını düzeltme (Antigravity)

İlk çeviri tamam (9106/9106, değerler değişmemiş). Ama denetimde 2502 kayıtta sorun çıktı. Sorunların çoğu biçimsel ama birkaçı anlam hatası:

- **Anlam hatası:** adzuki fasulyesi "barbunya" olmuş. Kidney fasulyesi bir yerde "barbunya", bir yerde "kidney fasulye". Navy fasulyesinin filizi "kuru fasulye" olmuş. Grünkern "firik" olmuş (firik başka bir tahıl). Quark "çökelek" olmuş.
- **Aynı kaynakta aynı ad (157 grup):** BLS'de buğulanmış ile haşlanmış aynı ada düşmüş. İki farklı rezene, iki farklı kavun aynı adı almış. Kullanıcı bunları ayırt edemez, yanlış kaydı seçer.
- **Tutarsız terim:** "olgun tohumlar" (doğrusu "kuru"), "katı ve sıvı maddeler" (doğrusu "suyuyla"). Braised kelimesi üç ayrı şekilde çevrilmiş.
- **1330 ad 70 karakterden uzun.** Arama listesinde sığmıyor.

## Kurallar
- Sabit terimler ve yasak ifadeler: `veri/besin_veri/config/ceviri_sozlugu.json`. Bu dosyayı ben (Claude) yönetiyorum, sen değiştirme. Bir terim yanlışsa rapora yaz.
- Denetim: `python ceviri_kontrol.py` → `cikti/ceviri_sorunlari.csv`. Sorun yoksa çıkış kodu 0 olur.

## Adımlar
1. `turkce_isim.py`'ye `--yeniden cikti/ceviri_sorunlari.csv` seçeneği ekle. Bu seçenek yalnızca o dosyada adı geçen satırları yeniden çevirir.
2. Sistem talimatına sözlükteki `terimler` (en/de → tr, yasak, not) ve `genel_kurallar` eklensin. Sözlük dosyadan okunsun, koda gömülmesin.
3. "Aynı kaynakta aynı ad" sorunu olan satırlar Gemini'ye **grup halinde** gitsin (aynı ada düşen kayıtlar aynı istekte). Talimat: "bu kayıtlar farklıdır, farkı adda göster".
4. Yeniden çevir, `ceviri_kontrol.py`'yi tekrar çalıştır. En fazla 3 tur dene. Kalan sorunlar varsa bırak, raporda listele, kendin elle düzeltme.
5. `python web_aktar.py`.

## Rapor
Tur başına sorun sayısı, kalan sorunların ilk 30 satırı, token ve süre.

## Yapma
- Besin değerlerine, gruplara, `gizli` sütununa dokunma (kontrol: değer sütunları temel_besinler.csv ile birebir aynı kalmalı).
- Sorunsuz satırları yeniden çevirme.
