# Besinx — Türk yemekleri araştırma dalı

Bu klasör **araştırma taslağıdır**. Ana ürün veritabanına veya canlı arayüze aktarılmamıştır.

## Başlangıç

- `manifest.json`: 525 kaynak reçete ve 4.540 malzeme satırı için durum sayıları.
- `inventory.json`: 866 yemek adayı; tekrarlar ve varyantlar ayrıca denetlenmelidir.
- `recipes_*.json`: reçete kimliği, kaynak sayfa, aday gramajlar, besin kimliği ve belirsizlik işaretleri.
- `source_index.json`: ölçü/yoğunluk kaynakları ve varsayımlar.
- `audit.py`: repodaki mevcut temel besin CSV'siyle bağımsız yeniden hesaplama.

Repo kökünde: `python research/turkish-recipes/audit.py`. Sonuç yerel olarak tutulur; dosya yazılmaz. Bilinmeyen değerler sıfır değildir. Girdi toplamları bitmiş yemek değerleri değildir.

## Bağımsız yapay zekâ incelemesi

1. Önce kaynak sayfayı kontrol et (reçete kimliği ve sayfa numarası). Eksik satırın asıl metni burada kopyalanmamıştır.
2. Ölçüyü, yenilebilir net ağırlığı ve besinin ham/pişmiş durumunu doğrula.
3. Besin kimliğini CSV'deki kaydıyla karşılaştır; aday eşleşmeleri açıkça belirt.
4. Pişirme suyu, atılan kısımlar, kızartmada emilen yağ, nihai ağırlık ve korunma faktörlerini araştır.
5. Hesabı bağımsız yürüt; mutlak/oransal sapmaları ayrı kaydet. TürKomp veya tez referansına benzememesi tek başına hata değildir.
6. Öneriyi reçete kimliği, satır numarası, eski/yeni değer, kanıt URL'si ve gerekçe ile raporla. Ana dala veya canlı veritabanına otomatik aktarım yapma.

### Sınırlar

119 reçete için aday girdi toplamı hesaplanabilir, 406 reçete eksiktir. 117 bağımsız tuz satırı hariç tutulmuştur; bu tuzsuz anlamına gelmez. Nihai yayımlama onayı sıfırdır.
Telifli MEB kitapları, tez PDF'si, tarif anlatımları, TürKomp değerleri ve BLS ham tabloları bu klasöre yüklenmemiştir. Yerel inceleme için kaynakları ayrı temin edin. BLS yeniden kullanım koşullarını doğrulamadan yeni bileşim değerlerini dağıtmayın.


## Aktif düzeltme — Denetim 02

`audit.py` varsayılan olarak `corrections_v2.json` dosyasını uygular. Orijinal kayıtlarla karşılaştırmak için `python research/turkish-recipes/audit.py --baseline` çalıştırın. Güncel kapsam: 115 tam girdi, 410 kısmi, 80 tam 29 alan; hiçbir reçete yayıma hazır değildir. Ayrıntılar `AUDIT_02.md`.
