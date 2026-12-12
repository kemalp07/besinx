# V23 – Besin öğesine özgü güvenilirlik ve yöntem taraması

V22 değerleri korunmuştur. V23 yalnızca güvenilirlik kapsamı, yöntem bulguları ve gösterim engelleri ekler. Main/çekirdek/uygulama değişmedi; yayın onayı yok.

## Kapsam ve bulgular
- 525 kayıt: 482 hesaplanabilir girdi, 43 eksik. V22 toplamlarının tamamı aynen korunur (regresyon testi).
- 392 hesaplanabilir MEB sayfası yerel kaynak arşivinden yöntem açısından otomatik tarandı; 89 sayfada 5 tür sinyal (20 süzme, 9 kızartma, 18 turşu/salamura, 35 yoğurtlu servis, 13 şerbet). Sinyaller tam yöntem sınıflaması değildir. Süzme ve kızartma sinyallerinin 20+9 kaydı ayrıca incelenerek ayrıldı; 9 listelenmemiş yoğurt kaydının 3'ü servis bileşeni, 6'sı isteğe bağlı. Salamura sinyalleri gerçek salamura, ürün profili, garnitür ve yalnız yemek adı olarak ayrıldı. Şerbet sinyalleri ön inceleme bekliyor.
- 13 tarifte su/besin kaybı veya süzme belirsizliği; 50 tarifte yağ miktarı tahmini veya belirsizliği; 37 tarifte tüketilen yağ/emilim kapsamı belirsiz. Önceki V19 ve V13 yağ senaryoları görünür şekilde işaretlendi.
- Sodyum kapsam uyarısı 198 tarif: 145 bilinen toplam + miktarsız ek tuz, 36 eksik bileşen sodyumu, 8 salamura tutunumu bilinmiyor, 5 turşu garnitürü hariç, 2 ürün varyasyonu, 2 servis yoğurdu hariç (kategoriler ayrık; başka eşzamanlı sorunlar flags içinde). 284'ü hesaplanan girdi sodyumu, ölçülmüş pişmiş yemek sodyumu değil.
- Tuz için, yalnız gerçekten tüketilen ek tuz gramı biliniyorsa USDA_SR:173468 üzerinden +387,58 mg Na/g duyarlılığı kaydedilir. Varsayılan tuz miktarı yok. Salamura için bu formül doğrudan uygulanmaz.
- 4 tarifte ısıl işlem görmeyen montaj/yapım tabanı kaynakta doğrulandı (Dut Unu, Övelemeç, Ovmaç, Hibeş). Son iki tarif garnitür miktarı belirsizliği nedeniyle ayrıca inceleme gerektirir. Hiçbiri ölçülmüş pişmiş yemek değildir.
- 68 inceleme gerekli, 378 yalnız girdi tahmini, 34 pişmiş benzer-verim tahmini, 2 montaj tabanı tahmini, 43 eksik. Sayılar ayrık. 4 montaj tabanının ikisi inceleme grubundadır.
- Önemli kaynak bulguları: Batma tüketimde asma yaprağı içerir ancak miktarı listede yok. Cimcik hamurunun pişirme aşaması kaynakta açık değil. Kaşık Hamuru kaynar su içerir, dolayısıyla çiğ karışım sayılmaz. Madımak, Kaşık Hamuru MEB2-081 ve Tomara Tavası yanında miktarsız yoğurt sunulur.
- Sadece kaynağı ve varsayımları belgelenen hesaplar araştırmada tutulur; bitmiş yemek gösterim alanları null. Salt, sıvı ve yağ kaybı için tahmin ile ölçüm ayrımı korunur. FAO INFOODS veri kontrolü: https://www.fao.org/fileadmin/templates/food_composition/documents/Guidelines_data_checking_final_oct2012.pdf
- Çalıştırma: önce V21 ve V22 sonuçlarını oluştur, ardından python reliability_v23.py. source_method_screen_v23.json yalnız kaynak URL, yöntem sinyali ve sınıflandırma içerir; ham telifli metin içermez. Kaynak taraması otomatik metin sinyallerinden oluştuğu için bütün pişirme işlemleri veya tüm malzeme satırlarının eksiksiz doğrulandığı iddia edilmez.
