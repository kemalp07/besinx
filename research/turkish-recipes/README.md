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

Ham kaynak verisinde (`--baseline`) 119 reçete için aday girdi toplamı hesaplanabilir, 406 reçete eksiktir. Etkin sürümde (V7) sayılar aşağıdadır. 117 bağımsız tuz satırı hariç tutulmuştur; bu tuzsuz anlamına gelmez. Nihai yayımlama onayı sıfırdır.
Telifli MEB kitapları, tez PDF'si, tarif anlatımları, TürKomp değerleri ve BLS ham tabloları bu klasöre yüklenmemiştir. Yerel inceleme için kaynakları ayrı temin edin. BLS yeniden kullanım koşullarını doğrulamadan yeni bileşim değerlerini dağıtmayın.


## Aktif düzeltme — Denetim 02

`audit.py` varsayılan olarak `corrections_v2.json` dosyasını uygular. Orijinal kayıtlarla karşılaştırmak için `python research/turkish-recipes/audit.py --baseline` çalıştırın. Denetim 02 kapsamı: 115 tam girdi, 410 kısmi, 80 tam 29 alan. Ayrıntılar `AUDIT_02.md`.

## Katmanlar ve güncel sayılar

| Sürüm | Dosya | Bayrak | Tam girdi | Kısmi | 29 alanın hepsi |
|---|---|---|---|---|---|
| Ham | — | `--baseline` | 119 | 406 | 52 |
| V2 düzeltme | `corrections_v2.json` | `--v2` | 115 | 410 | 80 |
| V3 bağışçı | `micronutrient_donors_v3.json` | `--v3` | 115 | 410 | 86 |
| V4 literatür | `micronutrient_literature_v4.json` | `--v4` | 115 | 410 | 86 |
| V5 kaynaklı tamamlama | `nutrient_fill_v5.json` | `--v5` | 121 | 404 | 100 |
| V6 kaynak satırı kurtarma | `quantity_recovery_v6.json` | `--v6` | 126 | 399 | 105 |
| V7 handoff kurtarma (varsayılan) | `quantity_recovery_v7.json` | — | 129 | 396 | 106 |

V5'te tam tariflerde hâlâ eksik: şeker 3, E vitamini 13, K vitamini 5 tarif. Aktarım incelemesine hazır 57 tarif `import_candidates_v5.json` içinde; hiçbir reçete yayıma onaylı değildir. Ayrıntılar ve kaynaklar `AUDIT_04.md`.


V6: 96 tarifte 77 miktar ve 33 besin eşleştirmesi tamamlandı. 57 aktarım adayı V5'e aittir; yeni tarifler onaylanmadı. Kaynak ve sınırlamalar: `AUDIT_05.md`.

V7: ChatGPT'nin handoff dosyalarındaki 1.236 açık satırdan 92'si (83 tarif) kaynaklı gramaj veya besin eşleştirmesiyle tamamlandı: 57 miktar, 35 eşleştirme. 1.144 satır bilerek bekletildi. Ayrıntılar: `AUDIT_06.md`. V7 olmadan çalıştırmak için `--v6`. 92 satırın kaynak ve dönüşüm kaydı `quantity_recovery_v7_provenance.csv` içinde. KARBONAT → amonyum karbonat eşleştirmesi hatalı olarak işaretlendi (`mapping_issues.json`); yemek karbonatı sodyum bikarbonattır.
