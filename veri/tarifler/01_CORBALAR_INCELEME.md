# 01 Çorbalar: inceleme (10 Aralık 2026)

12 tarif, her birinde 4-7 kaynak, toplam 55 kaynak kaydı. Şema geçerli, ortancalar min-max aralığında, her tarifte tuz var. GPT kendi belirsizliklerini dürüstçe işaretlemiş (brüt ağırlık, yağ türü, et türü). **Ham veri olarak çok iyi; GPT'nin ortancaları olduğu gibi kullanılamaz.** Ortancaları biz yeniden hesaplayacağız; kaynak bazlı değerler `not` alanında var.

## Kritik sorunlar (birleştirme yöntemi)

1. **Yağ türlere bölününce kayboluyor.** Ayçiçek, tereyağı, margarin, zeytinyağı ayrı malzeme sayıldığı için hiçbiri "kaynakların yarısı" eşiğini geçemiyor.
   - Düğün çorbası: 4/4 kaynakta yağ var, standart tarifte **hiç yağ yok.**
   - Tavuk suyu çorbası: 5/5 kaynakta yağ var, standart tarifte **hiç yağ yok.**
   - Ezogelin: 7/7 kaynakta yağ var, standart tarifte yalnızca 4 kaynaktan gelen sıvı yağ var; tereyağı düşmüş → yağ eksik hesaplanır.
   **Kural:** eşik kontrolü malzeme SINIFI üzerinden yapılır (toplam yağ). Miktar = sınıfın kaynak bazlı toplamlarının ortancası. Tür = en sık geçen tür (eşitlikte kaynak türü önceliği: şartname > standart reçete > ev).
2. **Aynı sorun et ve tavukta.** Tavuk suyu çorbasında tavuk "parça belirtilmemiş / göğüs / kalça / baget" diye bölündüğü için standart tarifte **tavuk yok.** Düğün çorbasında dana ve kuzu bölünmüş. Sınıflar: kırmızı et, tavuk, sıvı (su / et suyu / tavuk suyu), un, nişasta.
3. **Toplu beslenme ve ev tarifleri tek ortancada karışıyor.** Şartnamelerde mercimek 20-30 g/porsiyon, ev tarifinde ~49 g/porsiyon. Karışık ortanca ikisini de temsil etmeyen bir tarif üretir. **Kural:** her yemek için iki varyant: `kurum` (şartname + standart reçete) ve `ev` (kitap + site). Bir varyantta 3'ten az kaynak varsa o varyant "zayıf" işaretlenir. Kullanıcı varyant seçebilir; varsayılan `ev`, hastane/kurum modunda `kurum`.

## Ölçü dönüşümleri
4. **Tuz dönüşümleri şüpheli yüksek:** 1 çay kaşığı = 6,5 g, 1 tatlı kaşığı = 13 g (kaynak tek bir site). Hacimden beklenen yaklaşık yarısı. Ev tariflerinde tuz bu yüzden ~2 kat şişmiş olabilir; sodyum hesabını doğrudan bozar.
   **Karar:** ev ölçüleri web sitelerinden değil, diyetisyenlerin kullandığı ölçü/fotoğraf kataloğu değerlerinden ya da Kemal'in mutfak tartısıyla yapacağı tartımdan gelir (`veri/olculer/` – ayrı görev). O zamana kadar ev tariflerinde tuz "belirsiz".
5. **Adet ağırlıkları brüt:** soğan, havuç, domates, limon kabuklu/saplı. Yenilebilir kısım oranı uygulanmalı (ölçü tablosuna `yenilebilir_oran` sütunu).
6. "1 küçük kase" 180 mL verilmiş, grama çevrilmemiş. Çorba yoğunluğu ~1,03 alınarak çevrilebilir; ölçü tablosunda tutulur.

## Garnitür ve servis
7. Limon (brüt, 70-120 g) malzeme olarak girmiş. Çorbalarda limon servis sırasında sıkılır; tarifin içine değil "servis önerisi" alanına. Kıtır ekmek, kaşar rendesi gibi servis ekleri de ayrı tutulur (kullanıcı ekleyip çıkarabilsin).

## Verim (pişmiş ağırlık)
8. Hiçbir kaynakta tartılmış pişmiş ağırlık yok. Ama şartnameler hem **porsiyon başına çiğ malzeme** hem **porsiyon ölçüsü** (ör. 200 g / 250 mL) veriyor → `kurum` varyantı için verim doğrudan hesaplanabilir. `ev` varyantında su miktarı + buharlaşma faktörü ile tahmin edilir ve "tahmini verim" işaretlenir.

## Tarif bazında notlar
- Kremalı mantar: krema tek sayısal gözleme dayanıyor; 1 paket krema = 200 mL varsayımı Kemal onayına.
- Kaşarlı domates: Afiyetle kaynağı ekmekle koyulaştırılmış uç varyant; `ev` varyantından çıkar.
- Tarhana: şartnamede 60 g/porsiyon uç değer; `kurum` varyantında kalır, uç değer işaretlenir.
- Salçalı pirinç: hiç şartname kaynağı yok → yalnızca `ev` varyantı.

## Sonuç
Veri kullanılabilir. Birleştirme (sınıf bazlı eşik, iki varyant, garnitür ayrımı, verim) bizim betikte yapılacak: `docs/GOREV_TARIF_ARASTIRMA.md` → "Birleştirme kuralları". Sonraki kategoriler için Prompt 2'ye kaynak bazlı yapılandırılmış değer alanı eklendi.
