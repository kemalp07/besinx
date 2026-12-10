# 02 Kurubaklagil: inceleme (10 Aralık 2026)

8 yemek, 4-6 kaynak. Yeni şemaya uyulmuş: sınıf, kaynak bazlı değerler, servis ekleri, kurum/ev ayrımı. Adet ağırlıkları artık Sağlık Bakanlığı "Turkish Cuisine" Tablo 6'dan (resmi). Islatılmış ve haşlanmış ölçüler kuruyla karıştırılmamış, ayrı satırda. **Çorbalardan belirgin şekilde iyi; ham veri olarak kabul.** GPT'nin varyant ortancaları yine kullanılmaz.

## 1. Ortanca gramdan değil, ORANDAN alınacak (yeni kural)
Kaynaklar porsiyonu farklı tanımlıyor (biri 4 kişiye 525 g fasulye, şartname 200 g). Malzemeleri ayrı ayrı ortancalayınca fasulyesi bir kaynaktan, yağı başka kaynaktan gelen bir tarif çıkıyor. Besin yoğunluğunu belirleyen şey oran.
**Kural:** her kaynak ana malzeme (kuru baklagil) = 100 g olacak şekilde normalize edilir; sınıf toplamlarının ortancası bu oranlar üzerinden alınır. Porsiyon büyüklüğü ayrı bir bilgi olarak tutulur.

## 2. Sınıf eşiği sorunu sürüyor (betikte çözülüyor)
GPT'nin "ev" varyantında **etli kuru fasulyede et yok** (kuzu, dana but, belirtilmemiş kuşbaşı ayrı ayrı 1/3 → hepsi opsiyonel). **Kıymalı yeşil mercimekte de kıyma opsiyonel.** Sınıf bazlı hesapta: etli kuru fasulye ev ≈ 55 g et / 100 g fasulye, kıymalı mercimek ev ≈ 72 g kıyma / 100 g mercimek.

## 3. Kaşık dönüşümleri ~2 kat yüksek (kanıtlandı)
Etsiz yemeklerde tuz / 100 g kuru baklagil:
| | kurum | ev, gram yazan kaynak | ev, kaşıktan çevrilen |
|---|---|---|---|
| Etsiz kuru fasulye | 1,7 | 1,5 – 1,7 | 1,9 |
| Etsiz nohut | 1,7 | – | 3,6 |
| Etsiz yeşil mercimek | – | 1,7 | 4,7 |
| Zeytinyağlı barbunya | 0,2 – 2,0 | – | 2,8 – 3,7 |

Gramla yazan ev tarifleri kurumla aynı yerde; kaşıktan çevrilenler 2 kat yukarıda. dadagastro'daki "çay kaşığı" değerleri ABD teaspoon değerleri (tuz 6 g, karabiber 2,3 g), Türk çay kaşığı ise ondan küçük. **Kaşık dönüşümleri Kemal'in tartımına kadar geçersiz** (`veri/olculer/TARTIM_LISTESI.md`).

## 4. Porsiyon ölçüsü kullanılmaz
Kaynak bir böbrek hastası rehberi (küçük, kısıtlı porsiyon). Aynı ölçü ("3 yemek kaşığı") bir yemekte 150 g, ötekinde 110 g. Porsiyon: şartname porsiyon gramı veya bizim verim hesabı.

## 5. Diğer
- Kurum kaynakları az çeşitli: ESOGÜ, Kızılay (afet beslenmesi), İÜ üç yemekte tekrar ediyor. Etsiz yeşil mercimek ve kuru börülcede kurum kaynağı yok → yalnız ev varyantı.
- İÜ hastane şartnamesinde tuz 0,3 g/porsiyon. Hastane mutfağı az tuzlu, kurum varyantında uç değer olarak işaretlenecek.
- Kuru börülce: kuru miktar 113–500 g / 4 kişi (4,4 kat fark). Oran bazlı hesapla yağ ve tuz oranı korunur; porsiyon gramı "zayıf".
- Barbunya pilakide limon bir yerde malzeme, bir yerde servis. Pilakide limon pişirmede kullanılıyor → malzeme.
- Haşlanmış / ıslatılmış baklagil satırları şimdilik dışarıda. İleride USDA verim faktörüyle kuruya çevrilebilir.
