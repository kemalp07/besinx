# Denetim 06 — V7: handoff satırlarından kaynaklı tamamlama

V6 ile karşılaştırıldığında 83 tarifte 92 satır tamamlandı: 57 miktar dönüşümü, 35 besin eşleştirmesi (gram değeri kaynak tarifte zaten yazılı). Girdi: `handoff_MEB1/2/3.json` ve `handoff_TEZ6.json` (1.236 açık satır). Handoff dosyaları aday bilgi olarak okundu; her değer aşağıdaki kaynaklardan birine dayanır. Kaynakta karşılığı olmayan hiçbir değer uydurulmadı, bilinmeyen sıfır sayılmadı, mevcut ölçülmüş değerlerin üzerine yazılmadı.

| Ölçüt | V6 | V7 |
|---|---:|---:|
| Tam girdi | 126 | 129 |
| Kısmi | 399 | 396 |
| 29 alan dolu | 105 | 106 |
| İnceleme satırı | 1236 | 1144 |
| Yayıma onaylı | 0 | 0 |

Yeni tam girdiler: MEB1-303 (K vitamini eksik), MEB2-093 (D, E, K eksik), MEB2-207 (29 alan dolu). Önceki 126 tam girdinin besin toplamları değişmedi. Yeni tam tariflerde Atwater oranı 0,995–1,036; hiçbir tam tarifte şeker karbonhidratı aşmıyor.

## Satır türleri

| Tür | Satır | Yöntem |
|---|---:|---|
| Besin eşleştirmesi (gram kaynakta yazılı) | 35 | Kemal onaylı `malzeme_eslesme.csv`, veri setindeki aynı malzemenin mevcut eşleşmesi veya açık vekil |
| Ev ölçüsü, mevcut faktör yeniden kullanımı | 19 | Aynı malzeme ve aynı ölçü için veri setinde zaten kullanılan faktör ve kaynağı |
| Ev ölçüsü, yeni kaynaklı dönüşüm | 38 | Aşağıdaki kaynaklar |

## Kaynaklar ve varsayımlar
- Yemek ve Besin Fotoğraf Kataloğu (net ağırlık): sivri biber orta 25 g (17–34), patlıcan büyük 186 g, yeşil soğan dal orta 23 g (15–40), taze nane dal 4 g (2–6), nane demet 33 g (24–55), pazı orta bağ 157 g (113–157). Boy belirtilmemişse orta boy kullanıldı (`household_medium_default`), aralık `mass_range_g` alanında.
- Tez ölçü tablosu (`source_index.json` → tez): yumurta adet 50 g, sıvı yağ çay bardağı 115 g / su bardağı 210 g (fındık yağına uygulandı), buğday su bardağı 185 g.
- Hacim ölçüleri (`source_index.json` → tuba): et/tavuk/kemik suyu ve sirke için mL × 1 g/mL (su yoğunluğu yaklaşımı).
- Haşlanmış yumurta için çiğ yumurta bileşimi kullanıldı. Et suyu BLS U981700 (konserve temel et suyu) vekildir; ev yapımı et suyunun sodyum ve yağı farklı olabilir.
- Kıyma türü belirtilmediğinde mevcut satırlardaki gibi dana kıyma alındı. Koyun eti BLS U886100 (but), kuzu eti USDA 172479, tel kadayıf USDA 172791 vekildir.
- Aralıklarda orta değer kullanıldı; `quantity_range` ve `mass_range_g` korunur.

## Bekletilen satırlar (1.144)
- Ölçüsüz, karışık, alternatifli veya isteğe bağlı satırlar (519), örneğin "tuz, karabiber", "yeteri kadar".
- Kaynaklı faktörü bulunmayan ölçüler: boyu belirtilmemiş soğan, domates, ayva, enginar; yufka, ekmek dilimi; bilinmeyen ot demetleri; kâse, fincan, kaşık gibi kap boyu belirsiz ölçüler; tahin, nar ekşisi, kuş üzümü hacimleri (yoğunluk kaynağı yok).
- Besin profili veri setinde olmayanlar: biber salçası (yaklaşık 25 satır), yöresel yabani otlar, kaymak, pastırma, yöresel peynirler.
- Kemikli et (kemikli kuzu, but, kaburga) ve bütün balık: yenen kısım oranı kaynağı yok. Türü belirtilmemiş "et", "kuşbaşı et", "incik".
- Karbonat: onaylı eşleştirme amonyum karbonatı gösteriyor; ev tipi karbonat sodyum bikarbonattır. İnceleme gerekiyor, kullanılmadı.
- Daha önce engellenen 17 satır.

## Doğrulama sınırı
MEB kaynak sayfaları bu ortamdan açılamadı. Handoff dosyalarındaki miktar ve ölçü belirteçleri özgün sayfaya karşı yeniden okunamadı; her satırda handoff SHA-256 ve sayfa adresi saklanır. Yayıma geçmeden önce bu satırlar yerel kaynak arşivinde kontrol edilmelidir.

## Çalıştırma
`python research/turkish-recipes/audit.py` (V7) veya `--v6` (önceki sonuç). Ana dal, çekirdek CSV ve uygulama değiştirilmedi.
