# Denetim 02 — düzeltme ve tekrar test

Orijinal reçeteler korunur. `corrections_v2.json` aktif araştırma düzeltmesidir; `audit.py --baseline` eski hesapları verir.

| Ölçüt | Önce | Sonra |
|---|---:|---:|
| Tam girdi |119|115|
| 29 alan eksiksiz |52|80|
| Fosfor eksik |43|0|
| K vitamini eksik |46|32|
| E vitamini eksik |26|22|
| Kütle toplamı %1 üzerinde |2|0|
| İnceleme satırları |1339|1356|
| Yayın onayı |0|0|

Yedi aday kimlik değişimi 373 satıra, 287 reçeteye etki etti. Yaş maya ve kabartma tozunda güvenilir alternatif doğrulanamadığından 17 satır, dört eski tam tarif dahil, beklemeye alındı. Kalan mikro eksikler: K 32, E 22, C 6, A 5, D 3, folat 1. Lif 2, şeker 28. B grubu eksikleri mevcut tam kümede sıfırlandı; bunun bir kısmı dört kaydın beklemeye alınmasından kaynaklanır. Ev baklavası 8–12 kişilik olarak düzeltildi; Mıkla'nın yöresel kimlik notu eklendi. Un ve kuzu kıyma eşleşmeleri temsilidir, sarımsakta lif tanımı farklı olabilir. Tüm yedi alternatif mevcut CSV'den doğrulandı. Bağımsız hesap ve Python audit.py iki kipte aynı sayıları verdi. Pişmiş ağırlık, yenilebilir miktar, yağ tutulumu ve korunma faktörleri henüz doğrulanmadı. Ana veri tabanı değiştirilmedi.
