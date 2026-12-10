# Kızartma politikası (Kemal + Claude, 10 Aralık 2026 — sade sürüm)

## Neden böyle
Kızartmada yağ emilimi yağın sıcaklığına, kaç kez kullanıldığına, malzemenin nemine, parça boyutuna ve kızartma süresine göre çok değişir. Şartnamelerin çoğu pişirme yöntemini yazmıyor. Aynı yemek (İzmir köfte, karnıyarık…) bir mutfakta kızartılıyor, ötekinde fırında pişiyor. Bu yüzden yöntemi veritabanında kimse tahmin etmez. **Yöntemi, mutfağı bilen kullanıcı seçer.** Seçim her yerde açıkça görünür.

## Kural 1 — Veritabanı
- **Kesin kızartma yemekleri** `pisirme_tipi: "kizartma"` alır. Belirlenme şekli: adında "kızartma / kızartması" geçenler (patates kızartması, karışık kızartma, balık / alabalık kızartma) ile kızartmadan yapılamayanların sabit listesi (`config/kesin_kizartma.json`): sigara böreği, tulumba, lokma, pişi, paçanga, çiğ börek.
- **Diğer tüm yemekler** `pisirme_tipi: "normal"`. Tarifteki yağın tamamı yemeğe dahil sayılır.
- Yağı yüksek olup yöntemi değişebilen yemekler (`kizartma_aday.xlsx` listesindekiler) `kizartma_secilebilir: true` alır. Liste artık Kemal'in karar vermesi için değil, yalnız bu bayrak için kullanılır.

## Kural 2 — Kızartma hesabı (kesin kızartmalarda ve kullanıcı "Kızartma" seçince)
Kızartılan malzemenin tipine göre:

| Kızartılan | Hesap | Dayanak |
|---|---|---|
| Galetasız et / köfte / tavuk | Ek yağ 0 | Bognár 2002, Tablo 10, 12 |
| Galetalı / unlu et, tavuk, balık | 4–6 g / 100 g çiğ | Bognár 2002, Tablo 11, 13, 21, 23 |
| Patates | 5 g / 100 g çiğ (orijinal tablodan doğrulanacak) | Bognár 2002, Tablo 31 |
| Patlıcan, hamur, diğer | Tarifteki kızartma yağının tamamı = **üst sınır** | Güvenilir tek değer yok |

Bognár, A. (2002). *Tables on weight yield of food and retention factors of food constituents for the calculation of nutrient composition of cooked foods (dishes)*. BFE-R-02-03, Karlsruhe. Bu yöntemi kullanan sistemlerde doğruluk ±%30 kabul ediliyor.

## Kural 3 — Arayüz (zorunlu)
- `kizartma_secilebilir` yemeklerde Diyet kalemine ve hızlı bakış paneline **Fırında / Kızartma** seçimi eklenir. Varsayılan: Fırında (tarifteki hal).
- Kızartma hesabı her zaman "tahmini" etiketiyle gösterilir. Hangi yöntemin kullanıldığı yazılır ("Bognár tablo X" veya "üst sınır — tarifteki yağın tamamı").
- Kesin kızartma yemeklerinde yemek sayfasında küçük bir "Kızartma" notu bulunur.
- Kullanıcı kızartma yağını elle değiştirebilir. Değiştirilen değer "elle" etiketi taşır.

## Yasak
- Kaynağı olmayan emilim yüzdesi.
- Bir besin grubunun ortalamasını, kendine özel verisi çok farklı olan besine uygulamak (patlıcan).
- Kızartma hesabını etiketsiz göstermek.
