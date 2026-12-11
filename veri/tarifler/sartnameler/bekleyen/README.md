# Bekleyen şartnameler

Buradaki CSV'ler `cikti/` ile aynı biçimdedir ama henüz yemek ve malzeme eşleştirmesi (insan
gözden geçirmesi) yapılmadığı için `adim_a/b/c` betiklerine girmez. Eşleştirme tabloları gözden
geçirildikten sonra dosya `cikti/` klasörüne taşınır ve `sartname_listesi.csv`'ye bir satır eklenir.

## karabuk_univ_2026.csv

- Belge: Karabük Üniversitesi Sağlık Kültür ve Spor Daire Başkanlığı, Yemek İhalesi Teknik Şartnamesi,
  2026-2027 dönemi (01.07.2026-30.06.2027). Madde 45 «Yemek çeşitleri»: çiğ malzeme, kişi başı en az miktar.
- 81 yemek (19 çorba, yaklaşık 62 ana yemek), 626 malzeme satırı; her değer iki kez okundu.
- Eksik: Madde 45'in «Zeytinyağlı» alt başlığından sonrası okunamadı (belge metni okuma sınırını aştı).
- Alınmayan: Tavuk burger (ilk malzemenin adı iki okumada farklı çıktı).
- Kontrol edilecek olası yazım hataları: Tavuk kavurmada yağ 0,05 lt, etli terbiyeli kerevizde yumurta 2 g.
- Madde 7'deki örnek menü porsiyon ağırlıkları: çorba 200 g, ana yemek 140-180 g.

### Eşleştirme gözden geçirme listesi: karabuk_eslesme_gozden_gecir.csv

Karabük'teki 88 malzeme ve 81 yemek adı, `veri/yemekler/` altındaki onaylı eşleştirme tablolarıyla
karşılaştırıldı. Hiçbir tablo değiştirilmedi; liste yalnız öneridir, `onay` sütunu boş.

- Önce bakılacaklar: 6 yanlış benzerlik (ör. tarhana için lahana önerildi), 18 eşleşmeyen malzeme
  (en önemlileri sığır eti, 20 yemek; sığır kıyma, 29 yemek) ve 17 yeni olabilecek yemek.
- Sonra: 25 kuşkulu benzer ad (ör. «K.SOĞAN» → Soğan, «KIYMALI KARNIBAHAR» → Kıymalı karnabahar).
- 60 malzeme ve 43 yemek önceki şartnamelerde onaylanmış adın aynısı; hızlı bakış yeter.
