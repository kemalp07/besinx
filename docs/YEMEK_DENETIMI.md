# Standart yemek denetimi

Bu dosya `veri/yemekler/denetim.py` tarafından üretilir; elle düzenleme. Ayrıntılı karne: `veri/yemekler/cikti/denetim_raporu.csv`, hesaba girmeyen kaynak satırları: `veri/yemekler/cikti/hesaba_girmeyen_satirlar.csv`.

**158 yemek:** 58 uygun · 54 dikkat · 46 sorunlu

## Ölçütler

```
Ölçütler (hepsi doğrulanabilir; dış kaynaktan değer uydurulmaz):
  K1 Aralık      : her malzeme, onu üreten yetişkin kaynakların min–max aralığında.
  K2 Kaynak      : en az 3 bağımsız kaynak (kopya grupları tek sayılır). 2 kaynak = zayıf.
  K3 Kcal        : standart kcal, yetişkin kaynakların kendi kcal'ının en düşüğünün %90'ı ile
                   en yükseğinin %110'u arasında. Dışındaysa, her kaynağın yazmadığı malzemeler
                   standart miktarla tamamlanıp yeniden bakılır; fark yalnız kaynağın eksik
                   yazımından geliyorsa "açıklandı" (ör. Alanya etli kuru fasulyede yağ ve salça yok).
                   Kıyma %20 yağlı kabulünden gelen fark da "açıklandı" sayılır ve yazılır.
  K4 Eksik satır : yetişkin kaynaklarda hesaba girmeyen (eşlenmemiş / birimi çevrilemeyen)
                   enerjisi önemli satır yok. Önemsiz sayılanlar: tuz, su, baharat, taze ot,
                   limon, 100 g'da 60 kcal'dan az besinler ve en fazla 3 g'lık satırlar.
                   Yemeğin kendi ana ürünü (tarhana, mantı...) K7'de sayılır, burada tekrar edilmez.
  K5 Resmî beyan : belgede kcal beyanı varsa (MEB), kcal/100 g çiğ farkı en fazla %35.
                   Beyan yalnız dedektördür; miktarlar beyana uydurulmaz. Çift okumayla
                   "belge_ici_tutarsiz" bulunan beyanlar (C7) sayılmaz.
  K6 Çocuk       : yalnız çocuk porsiyonlu kaynaktan (ölçeklenerek) gelen malzeme yok.
  K7 Durum       : taslak değil (ana malzeme eksik değil).

Sınıf:
  sorunlu : K1, K3, K4, K5 ya da K7'den biri tutmuyor.
  dikkat  : sorunlu değil ama K2 (2 kaynak) ya da K6 tutmuyor.
  uygun   : hepsi tutuyor.
```

Not: Türk yemeklerinin porsiyon başı enerjisi için asıl akademik kaynak (Merdol, *Toplu Beslenme Yapılan Kurumlar İçin Standart Yemek Tarifeleri*) açık erişimde değil; bu denetim dış kaynaktan değer almaz, yalnız kaynak belgelerin kendisine ve resmî kcal beyanlarına dayanır.

## Sorunlu (46)

| Yemek | Durum | Kaynak | kcal | Bulgular |
|---|---|---|---|---|
| Peynirli tepsi böreği | taslak | 2 | 262.6 | K2 2 bağımsız kaynak · K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca 262.6 kcal) · K4 hesaba girmeyen 1 satır: ogu_yemek_2019: YUFKA 75adet (birim_cevrilemedi) · K6 yalnız çocuk kaynağından: Maydanoz yaprağı, çiğ; Yufka (phyllo hamuru) · K7 taslak: adet→g çevrimi yok (eşlenmemiş): YUFKA |
| Sakızlı muhallebi | taslak | 1 | 266.9 | K2 1 bağımsız kaynak · K4 hesaba girmeyen 1 satır: alanya_univ_2024: DAMLA SAKIZI 0.1diger (eslesmemis) · K7 taslak: hazır ürün kullanan kaynaklar ayrı yemekte: Sakızlı muhallebi (hazır ürünle), tek kaynak |
| Baklava | taslak | 1 | 635.6 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün kullanan kaynaklar ayrı yemekte: Baklava (hazır ürünle), tek kaynak |
| Baklava (hazır ürünle) | taslak | 1 | 0.0 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: BAKLAVA (KÖYLÜ-DÜRÜM-KAKAOLU) (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: BAKLAVA (KÖYLÜ-DÜRÜM-KAKAOLU) |
| Et döner (hazır ürünle) | taslak | 2 | 402.6 | K2 2 bağımsız kaynak · K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca 447.6; 357.6 kcal) · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, ana ürün verisi yok: ET DÖNER (2/2 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: ET DÖNER |
| Etli türlü (hazır ürünle) | taslak | 1 | 120.1 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: TÜRLÜ (DONDURULMUŞ) (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: TÜRLÜ (DONDURULMUŞ) |
| Kakaolu puding | taslak | 1 | 341.8 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün kullanan kaynaklar ayrı yemekte: Kakaolu puding (hazır ürünle), tek kaynak |
| Kakaolu puding (hazır ürünle) | taslak | 1 | 114.6 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: KAKAOLU PUDİNG (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: KAKAOLU PUDİNG |
| Kemalpaşa tatlısı (hazır ürünle) | taslak | 2 | 295.8 | K2 2 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, ana ürün verisi yok: KEMALPAŞA TATLISI, KEMALPAŞA HAZIR (2/2 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: KEMALPAŞA TATLISI, eşlenmemiş malzeme: KEMALPAŞA HAZIR |
| Keşkül (hazır ürünle) | taslak | 2 | 335.9 | K2 2 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, ana ürün verisi yok: KEŞKÜL, KEŞKÜL HAZIR (2/2 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: KEŞKÜL, eşlenmemiş malzeme: KEŞKÜL HAZIR |
| Kremalı tavuk çorbası | taslak | 1 | 104.8 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün kullanan kaynaklar ayrı yemekte: Kremalı tavuk çorbası (hazır ürünle), tek kaynak |
| Kremalı tavuk çorbası (hazır ürünle) | taslak | 1 | 59.8 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: KREMALI TAVUK ÇORBA (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: KREMALI TAVUK ÇORBA |
| Lokma tatlısı | taslak | 1 | 363.9 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün kullanan kaynaklar ayrı yemekte: Lokma tatlısı (hazır ürünle), tek kaynak |
| Lokma tatlısı (hazır ürünle) | taslak | 1 | 696.8 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: LOKMA TATLISI (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: LOKMA TATLISI |
| Mantı (hazır ürünle) | taslak | 3 | 116.4 | K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, ana ürün verisi yok: MANTI (DONDURULMUŞ), MANTI ETLİ HAZIR, Mantı (hazır) (3/3 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok) |
| Meyve suyu | taslak | 1 | 88.0 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün kullanan kaynaklar ayrı yemekte: Meyve suyu (hazır ürünle), tek kaynak |
| Sakızlı muhallebi (hazır ürünle) | taslak | 1 | 92.9 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: SAKIZLI MUHALLEBİ (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: SAKIZLI MUHALLEBİ |
| Supangle (hazır ürünle) | taslak | 1 | 172.0 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: SUPANGLE TOZU (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: SUPANGLE TOZU |
| Tarhana çorbası (hazır ürünle) | taslak | 4 | 63.8 | K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, ana ürün verisi yok: TARHANA, TARHANA ÇORBA, TARHANA HAZIR (4/4 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok) |
| Tulumba tatlısı (hazır ürünle) | taslak | 1 | 421.5 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: TULUMBA TATLISI (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: TULUMBA TATLISI, adet→g çevrimi yok (eşlenmemiş): LİMON |
| Tutmaç çorbası (hazır ürünle) | taslak | 1 | 59.8 | K2 1 bağımsız kaynak · K7 taslak: hazır ürün verisi gelince hesaplanacak; gösterilen değer hazır ürünü içermiyor, tek kaynak, ana ürün verisi yok: TUTMAÇ ÇORBA (1/1 kaynak hazır ürün kullanıyor; veritabanında karşılığı yok), eşlenmemiş malzeme: TUTMAÇ ÇORBA |
| Şehriye çorbası | hazir | 4 | 137.8 | K4 hesaba girmeyen 3 satır: alanya_univ_2024: SALÇA 10diger (birim_cevrilemedi); alanya_univ_2024: SIVIYAĞ 10diger (birim_cevrilemedi); alanya_univ_2024: YUMURTA 0.125diger (birim_cevrilemedi) |
| Ayva tatlısı | hazir | 3 | 372.9 | K4 hesaba girmeyen 2 satır: omu_hastane_2021: Taze Meyve 200g (eslesmemis); uludag_glutensiz_2024: KREM ŞANTİ 20g (eslesmemis) |
| Tutmaç çorbası | zayif | 2 | 158.4 | K2 2 bağımsız kaynak · K4 hesaba girmeyen 2 satır: alanya_univ_2024: YUMURTA 0.125diger (birim_cevrilemedi); uludag_glutensiz_2024: YUMURTA 0.1diger (birim_cevrilemedi) |
| Domates çorbası | hazir | 3 | 209.0 | K4 hesaba girmeyen 1 satır: ogu_yemek_2019: PEYNİR KAŞAR TAZE 5g (onay_bekliyor) |
| Et sote | hazir | 5 | 195.8 | K5 beyan farkı (100 g): meb_dhgm_2025 %+48 |
| Etli kış türlüsü | zayif | 2 | 214.1 | K2 2 bağımsız kaynak · K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca 214.1 kcal) · K5 beyan farkı (100 g): meb_dhgm_2025 %+67, reyhanli_meb_2019 %+98 · K6 yalnız çocuk kaynağından: Pırasa, çiğ; Patlıcan, çiğ; Kabak, çiğ |
| Etli yaprak sarması | zayif | 2 | 362.1 | K2 2 bağımsız kaynak · K4 hesaba girmeyen 1 satır: uludag_glutensiz_2024: YAPRAK(SALAMURA) 8adet (birim_cevrilemedi) |
| Fırın makarna | hazir | 5 | 428.3 | K4 hesaba girmeyen 1 satır: ogu_yemek_2019: PEYNİR KAŞAR TAZE 10g (onay_bekliyor) |
| Hamburger köfte | zayif | 2 | 219.0 | K2 2 bağımsız kaynak · K4 hesaba girmeyen 1 satır: uludag_glutensiz_2024: HAMBURGER KÖFTE 90-100diger (birim_cevrilemedi) |
| Ispanaklı tepsi böreği | zayif | 2 | 408.1 | K2 2 bağımsız kaynak · K4 hesaba girmeyen 1 satır: ogu_yemek_2019: YUFKA 75adet (birim_cevrilemedi) |
| Kabak dolması | zayif | 2 | 331.5 | K2 2 bağımsız kaynak · K4 hesaba girmeyen 1 satır: ogu_yemek_2019: YOĞURT DÖKME 75diger (birim_cevrilemedi) |
| Karışık kızartma | hazir | 4 | 655.5 | K4 hesaba girmeyen 1 satır: omu_hastane_2021: Taze Sebze Bitkisel Sıvıyağ Domates Yoğurt 2004050100g (eslesmemis) |
| Krem şokella | zayif | 2 | 325.2 | K2 2 bağımsız kaynak · K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca 306.5; 279.2 kcal) · K4 hesaba girmeyen 1 satır: ogu_yemek_2019: PRALİN 5g (onay_bekliyor) |
| Kuru köfte | hazir | 5 | 289.5 | K4 hesaba girmeyen 1 satır: ogu_yemek_2019: PATATES (ELMA DİLİM VEYA BATONNET) 50diger (birim_cevrilemedi) |
| Köylü çorbası | hazir | 3 | 210.9 | K4 hesaba girmeyen 1 satır: uludag_glutensiz_2024: YUMURTA 0.02273diger (birim_cevrilemedi) |
| Sebzeli pirinç pilavı | zayif | 2 | 272.8 | K2 2 bağımsız kaynak · K4 hesaba girmeyen 1 satır: ogu_yemek_2019: GARNİTÜR 30g (eslesmemis) |
| Sigara böreği | hazir | 5 | 782.9 | K4 hesaba girmeyen 1 satır: ogu_yemek_2019: YUFKA 75adet (birim_cevrilemedi) |
| Soslu makarna | hazir | 4 | 250.9 | K5 beyan farkı (100 g): meb_dhgm_2025 %+40 |
| Supangle | hazir | 3 | 235.0 | K4 hesaba girmeyen 1 satır: alanya_univ_2024: PANDİSPANYA 10g (eslesmemis) |
| Tahin helvası | hazir | 4 | 515.9 | K4 hesaba girmeyen 1 satır: mersin_univ_hastane_2026: TAHİN HELVA (PAKET) 1adet (birim_cevrilemedi) |
| Tavuk sote | hazir | 4 | 325.8 | K5 beyan farkı (100 g): meb_dhgm_2025 %+37 |
| Tavuksuyu çorbası | zayif | 2 | 157.1 | K2 2 bağımsız kaynak · K4 hesaba girmeyen 1 satır: alanya_univ_2024: YUMURTA 0.125diger (birim_cevrilemedi) |
| Tulumba tatlısı | hazir | 3 | 700.6 | K4 hesaba girmeyen 1 satır: alanya_univ_2024: KARPUZ 200g (onay_bekliyor) |
| İzmir köfte | hazir | 6 | 304.5 | K4 hesaba girmeyen 1 satır: ogu_yemek_2019: SIVI YAĞ AYÇİÇEK 10diger (birim_cevrilemedi) |
| Şekerpare | hazir | 4 | 440.0 | K4 hesaba girmeyen 1 satır: uludag_glutensiz_2024: YUMURTA SARISI FINDIK 0.06diger (onay_bekliyor) |

## Dikkat (54)

| Yemek | Durum | Kaynak | kcal | Bulgular |
|---|---|---|---|---|
| Armut | zayif | 2 | 116.0 | K2 2 bağımsız kaynak |
| Ayran | zayif | 2 | 79.2 | K2 2 bağımsız kaynak |
| Beğendili kebabı | zayif | 2 | 330.8 | K2 2 bağımsız kaynak |
| Buhara pilavı | zayif | 2 | 332.2 | K2 2 bağımsız kaynak |
| Domates salatası | zayif | 2 | 96.2 | K2 2 bağımsız kaynak |
| Domatesli bulgur pilavı | zayif | 2 | 291.7 | K2 2 bağımsız kaynak |
| Ekşili köfte | zayif | 2 | 285.2 | K2 2 bağımsız kaynak |
| Elbasan tava | zayif | 2 | 354.7 | K2 2 bağımsız kaynak |
| Erik kompostosu | zayif | 2 | 194.0 | K2 2 bağımsız kaynak |
| Etli bamya | zayif | 2 | 170.7 | K2 2 bağımsız kaynak |
| Etli bezelye | zayif | 2 | 303.3 | K2 2 bağımsız kaynak |
| Etli türlü | zayif | 2 | 515.6 | K2 2 bağımsız kaynak |
| Hasanpaşa köfte | zayif | 2 | 312.1 | K2 2 bağımsız kaynak |
| Havuç salatası | zayif | 2 | 114.4 | K2 2 bağımsız kaynak |
| Havuç tarator | zayif | 2 | 243.0 | K2 2 bağımsız kaynak |
| Ispanaklı kol böreği | zayif | 2 | 502.9 | K2 2 bağımsız kaynak |
| Karışık salata | zayif | 2 | 77.5 | K2 2 bağımsız kaynak |
| Karışık turşu | zayif | 2 | 51.6 | K2 2 bağımsız kaynak |
| Keşkül | zayif | 2 | 337.1 | K2 2 bağımsız kaynak |
| Kiraz | zayif | 2 | 140.0 | K2 2 bağımsız kaynak |
| Kâğıt kebabı | zayif | 2 | 297.5 | K2 2 bağımsız kaynak |
| Kısır | zayif | 2 | 162.0 | K2 2 bağımsız kaynak |
| Kıymalı bezelye | zayif | 2 | 434.2 | K2 2 bağımsız kaynak · K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca 396.2 kcal) · K6 yalnız çocuk kaynağından: Maydanoz yaprağı, çiğ; Havuç, çiğ; Patates, soyulmuş, çiğ |
| Kıymalı kol böreği | zayif | 2 | 549.9 | K2 2 bağımsız kaynak |
| Kıymalı ıspanak | zayif | 2 | 252.4 | K2 2 bağımsız kaynak · K6 yalnız çocuk kaynağından: Pirinç, beyaz, cilalı, çiğ |
| Macar gulaş | zayif | 2 | 281.8 | K2 2 bağımsız kaynak |
| Mandalina | zayif | 2 | 106.0 | K2 2 bağımsız kaynak |
| Mantarlı tavuk sote | zayif | 2 | 250.2 | K2 2 bağımsız kaynak |
| Mengen pilavı | zayif | 2 | 290.0 | K2 2 bağımsız kaynak |
| Meyhane pilavı | zayif | 2 | 316.8 | K2 2 bağımsız kaynak |
| Naneli yoğurt çorbası | zayif | 2 | 151.1 | K2 2 bağımsız kaynak · K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca 144.6; 141.5 kcal) |
| Patates kızartması | zayif | 2 | 327.0 | K2 2 bağımsız kaynak |
| Patatesli kol böreği | zayif | 2 | 491.0 | K2 2 bağımsız kaynak |
| Peynirli kol böreği | zayif | 2 | 719.1 | K2 2 bağımsız kaynak |
| Piliç topkapı | zayif | 2 | 423.2 | K2 2 bağımsız kaynak |
| Romen çorbası | zayif | 2 | 184.5 | K2 2 bağımsız kaynak |
| Salçalı köfte | zayif | 2 | 406.6 | K2 2 bağımsız kaynak |
| Sebzeli köfte | zayif | 2 | 308.9 | K2 2 bağımsız kaynak · K3 açıklandı: kaynak reçeteleri eksik yazılmış (tamamlanınca 320.6; 297.7 kcal) |
| Sütlü domates çorbası | zayif | 2 | 184.0 | K2 2 bağımsız kaynak |
| Sütlü irmik tatlısı | zayif | 2 | 201.6 | K2 2 bağımsız kaynak |
| Tel kadayıf | zayif | 2 | 946.9 | K2 2 bağımsız kaynak |
| Toyga çorbası | zayif | 2 | 140.4 | K2 2 bağımsız kaynak |
| Yeşil mercimek çorbası | zayif | 2 | 236.6 | K2 2 bağımsız kaynak |
| Zeytinyağlı barbunya | zayif | 2 | 301.8 | K2 2 bağımsız kaynak |
| Zeytinyağlı fasulye pilaki | zayif | 2 | 305.5 | K2 2 bağımsız kaynak |
| Çiftlik kebabı | zayif | 2 | 461.5 | K2 2 bağımsız kaynak |
| Çiftlik köfte | zayif | 2 | 459.6 | K2 2 bağımsız kaynak |
| Çilek | zayif | 2 | 76.0 | K2 2 bağımsız kaynak |
| Çilek kompostosu | zayif | 2 | 200.9 | K2 2 bağımsız kaynak |
| Özbek pilavı | zayif | 2 | 286.0 | K2 2 bağımsız kaynak |
| İmam bayıldı | zayif | 2 | 345.5 | K2 2 bağımsız kaynak |
| Şeftali | zayif | 2 | 78.0 | K2 2 bağımsız kaynak |
| Şeftali kompostosu | zayif | 2 | 203.4 | K2 2 bağımsız kaynak |
| Şehriyeli bulgur pilavı | zayif | 2 | 272.6 | K2 2 bağımsız kaynak |

## Uygun (58)

Ankara tava, Ayva kompostosu, Aşure, Bahçıvan kebabı, Bulgur pilavı, Cacık, Düğün çorbası, Elma kompostosu, Etli biber dolması, Etli kabak dolması, Etli kuru fasulye, Etli nohut, Etli taze fasulye, Ezogelin çorbası, Fırın köfte, Fırın sütlaç, Fırın tavuk, Kabak tatlısı, Kadınbudu köfte, Kalburabastı, Karnıyarık, Kayısı hoşafı, Kayısı kompostosu, Kremalı mantar çorbası, Kıymalı makarna, Kıymalı yumurta, Mercimek çorbası, Mercimekli bulgur pilavı, Mevsim salata, Nohutlu pirinç pilavı, Orman kebabı, Patates salatası, Patlıcan kebabı, Patlıcan musakka, Peynirli makarna, Pirinç pilavı, Piyaz, Revani, Sebze çorbası, Sütlaç, Talaş böreği, Tas kebabı, Tavuk haşlama, Terbiyeli köfte, Vişne kompostosu, Yayla çorbası, Zeytinyağlı pırasa, Zeytinyağlı taze fasulye, Çoban kavurma, Çoban salata, Üzüm hoşafı, İnegöl köfte, İrmik helvası, İslim kebabı, İslim köfte, İç pilavı, Şehriyeli güveç, Şehriyeli pirinç pilavı
