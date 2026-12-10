# Besin analiz ve diyet yazma sistemi (çalışma adı yok)

BeBiS'e ücretsiz, sade ve Türk mutfağına uygun bir alternatif. Diyetisyenin diyet yazması, öğrencinin tez verisi girmesi için.

## Bu klasörde ne var

| Yol | İçerik |
|---|---|
| `docs/URUN.md` | Ürün ne, kimin için, iki görünüm, ilk sürümün kapsamı |
| `docs/TASARIM_KURALLARI.md` | Görsel kimlik ve **yasaklar listesi** (yapay zekâ hissi veren her şey) |
| `docs/VERI.md` | Veri kaynakları, lisanslar, sütun tanımları, bilinen sınırlar |
| `docs/IKON_VE_CIZIM_DILI.md` | Ozalit / kara kalem teknik çizim dili, Gemini prompt'u, vektöre çevirme süreci |
| `docs/ALTYAPI_VE_GUVENLIK.md` | Mimari aşamaları, KVKK, veri sınıfları, veri tabanı şeması ve kuralları, kimlik doğrulama, yapay zekâ kullanımı |
| `docs/GOREV_1_ARAYUZ.md` | Antigravity'ye verilecek ilk yapım görevi |
| `veri/besin_veri/` | Veri hattı: temizleme betiği, testler, ayarlar, **temiz tablo** (`cikti/temel_besinler.csv`) |
| `tasarim/referans/` | Düzen referansları (Liste ve Değişim). **Renk ve yazı tipi referans değildir.** `ESKI_...KULLANMA.png` hiçbir açıdan referans değil |
| `tasarim/ikonlar/` | Boş: ikon seti sıfırdan tasarlanacak |

## Antigravity'de nasıl başlanır
1. Bu klasörü aç.
2. Ajana: **"Önce README.md ve docs/ klasöründeki tüm .md dosyalarını oku. Sonra docs/GOREV_1_ARAYUZ.md görevini yap. Kurallarla çelişen bir şey gerekirse yapmadan önce bana sor."**
3. Her aşama bitince ekran görüntüsünü düzen açısından `tasarim/referans/` görselleriyle, görünüm açısından `docs/TASARIM_KURALLARI.md` yasaklar listesiyle karşılaştır.

## Durum (10 Aralık 2026)
- [x] Veri temeli: USDA SR Legacy + Foundation + BLS 4.0 → 10.020 temel besin, 11 grup, 29 besin ögesi, 69 test
- [x] Düzen: Liste ve Değişim görünümü referansları
- [x] Yasaklar listesi (2026 yapay zekâ tasarım işaretleri araştırmasıyla)
- [ ] Görsel kimlik: renk, yazı tipi (krem-serif yönü yapay zekâ işareti olduğu için iptal)
- [x] İkon dili kararı: ozalit / kara kalem teknik çizim
- [ ] İkon seti: Gemini ile üretim, vektöre çevirme, küçük işaret sürümleri
- [x] Altyapı ve güvenlik kuralları (v1 yerel öncelikli, sağlık verisi sunucuya gitmiyor)
- [ ] Türkçe besin adları
- [ ] Arayüz: Liste görünümü (Görev 1)
- [ ] Standart Türk tarifleri ve ev ölçüleri
- [ ] Değişim görünümü
- [ ] Tez modu, PDF, danışan paylaşımı
