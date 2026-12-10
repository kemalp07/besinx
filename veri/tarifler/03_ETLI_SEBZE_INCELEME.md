# 03 Etli sebze: inceleme (10 Aralık 2026)

12 yemek, 4-7 kaynak. Yeni kural uygulanmış: ev ölçüleri çevrilmeden "ham" alanında, kaynakların kendi porsiyon sayısı (`kaynak_porsiyon_sayisi`) ayrı alanda, şartnameden pişmiş porsiyon aralığı (Uludağ 180-200 g) alınmış. **Ham veri olarak kabul.** Kontrol, dosyanın tamamı üzerinde betikle yapıldı.

## Durum
- Kurum tarafı güçlü: 10 yemekte 2-5 şartname/standart reçete, gramlar tam. Etli enginarda kurum yok (yalnız ev).
- Ev tarafı neredeyse tamamen ev ölçüsü: ana sebze çoğu yerde "4-5 adet kabak", yağ "3 yemek kaşığı". **Ölçü tablosu bitmeden ev varyantı hesaplanamaz.** Bu beklenen bir durum, yeni kural bunun için konuldu.
- Kurum oranları (100 g çiğ sebze başına): et 27-47 g, yağ 2,5-5 g, tuz 0,5-1,3 g. Akla yatkın.

## Yeni sorunlar ve kurallar
1. **Şablon kural kaynak değildir.** AFSÜ şartnamesi 7 yemekte aynı genel kuralı veriyor ("sebze yemeğine porsiyon başına 70 g kemikli dana", 600 g sebze, aynı yağ ve salça). Yemeğe özgü reçete değil. Kurum varyantında **yarım ağırlıkla** sayılır ya da tek başına varyant kuramaz; tuz bilgisi de yok.
2. **Kemikli et.** "Kemikli dana" kemiksiz etle aynı değil; ölçü tablosuna `yenilebilir_oran` ile girer (USDA/BLS et verim değerlerinden; Antigravity bulur, Claude kontrol eder).
3. **Kızartma yağı ayrı sınıf.** Patates oturtmada şartname 30 g/porsiyon yağ veriyor (kızartma yağı), ev kaynakları "kızartmak için" diyor. Tavada kullanılan yağın hepsi yemeğe geçmez. Sınıf `yag_kizartma`; yemeğe geçen oran literatürden belirlenecek (açık iş). O zamana kadar bu yemeklerin yağı "belirsiz".
4. **Başka yemeği karıştıran kaynaklar dışlanır veya alt-varyant olur:**
   - Etli pırasa K3: 300 g haşlanmış kuru fasulye var → "pırasalı fasulye", dışla.
   - Etli pırasa K5: mantar, arpacık soğan → dışla (farklı yemek).
   - Etli bamya K6: ıslatılmış nohut → dışla.
   - Etli kereviz K1: yumurta, yoğurt, un → "terbiyeli etli kereviz" alt-varyantı.
   - Etli lahana: Ağrı K1 "kıymalı kapuska", diğerleri kuşbaşı → kıymalı ve kuşbaşı iki ayrı yemek.
   - Etli ıspanak: kaynakların çoğu kıymalı ıspanak (pirinçli) → yemek adı "Kıymalı ıspanak".
5. **Türlüde ana malzeme tek değil:** oran, toplam çiğ sebze = 100 g üzerinden alınır.
6. **Adet ağırlıkları:** kaşık değerlerini Kemal tartacak; sebze adetleri (kabak, patlıcan, patates, pırasa, kereviz kökü, enginar, lahana) için Sağlık Bakanlığı "Turkish Cuisine" Tablo 6 (brüt) + yenilebilir oran kullanılır. "1 bağ enginar", "yarım orta boy lahana" gibi ölçüler belirsiz kalır.
7. Uç değerler: enginar K2 "2 fincan zeytinyağı", ıspanak K6 50 g kıyma / 500 g ıspanak → "kontrol" işareti.
8. Dondurulmuş sebze (Uludağ, 320 g) taze sebzeyle birleştirilmez; ayrı besin olarak eşlenir.

## Verim
Uludağ'ın pişmiş porsiyonu (180-200 g) kurum varyantı için verim verir: 4 × 190 g ≈ 760 g pişmiş. Ev varyantında su + buharlaşma ile tahmin.
