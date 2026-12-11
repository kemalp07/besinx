# AUDIT 10: V11 katmanı (AUDIT_09 MEB kaynak kontrolünün uygulanması)

Bu not, Kemal'in `AUDIT_09_MEB_SOURCE_CHECK.md` dosyasındaki önerilerin V11 araştırma katmanına nasıl işlendiğini anlatır. Ana dal ve `veri/besin_veri/cikti/temel_besinler.csv` değişmedi. Önceki katmanlardaki hiçbir değer üzerine yazılmadı.

## Dosyalar

- `build_v11.py`: iki JSON dosyasını üretir, her çalıştırmada aynı sonucu verir.
- `supplementary_profiles_v11.json`: tek yeni profil, `RES_V11:CHESTNUT_DRIED_IN_SHELL` (USDA_SR:170576 × 0,80; %20 kabuk payı). Şeker, E ve K vitamini bilinmiyor olarak kaldı.
- `gap_resolution_v11.json`: 17 satır, dört katman.
- `integrated_handoff_audit.py`: `v11_scenarios` eklendi, beklenen sayılar sabitlendi.

## Katmanlar

| Katman | Satır | İçerik | Dayanak |
|---|---|---|---|
| reference | 8 | 7 karbonat satırı (sodyum bikarbonat; çk 4,8 g, yk 9,6 g, aralık 9,6–14,4 g); Tosmankara unu 226 g | FDA RACC: 1/8 çay kaşığı kabartma tozu/karbonat 0,6 g (Claude okudu). Un: katalog kuralı 2 su bardağı × 110 + 1 yk × 6 |
| cited_by_audit09 | 2 | Asma yaprağı 6–7 adet × 3 g = 19,5 g; kestane 500 g kabuklu | USDA SR değerleri AUDIT_09'da alıntılı; Claude buradan USDA sayfalarını yeniden açamadı |
| alternative | 1 | Höşmerim: 500 g sütün çiği yerine krema (USDA_SR:170859) | Kitaptaki alternatif; kaymak ayrıca modellenmedi |
| scenario | 6 | Taze soğan 1 demet 96 g, ½ demet 48 g (4 satır); taze asma yaprağı 250 g ve 500 g | Demet ağırlığı ve yaprak türü kitapta yok; senaryo olarak etiketlendi |

Kaşıkların doluluğu kaynakta yazmadığı için karbonat satırları referans hesaptır, ölçülmüş değer değildir.

## Ölçü notu

Sağlık Bakanlığı "Turkish Cuisine" kitabı (Tablo 5) yemek kaşığını 10 mL, katalog 15 mL alıyor. İki kural ayrı tutuldu, katalog değiştirilmedi. Fincan satırları V10'daki 60 mL varsayımıyla kaldı.

## Sonuçlar

Karşılaştırma tabanı V10 salça + peynir senaryosu: tam ham girdi 149, çözülmemiş satır 990, complete_29 119.

| Senaryo | Tam ham girdi | Çözülmemiş satır | complete_29 |
|---|---|---|---|
| v11_reference | 152 | 982 | 122 |
| v11_plus_cited | 153 | 980 | 122 |
| v11_plus_alternative | 154 | 979 | 123 |
| v11_plus_scenarios | 158 | 973 | 125 |
| v11_plus_fincan_assumption | 159 | 964 | 126 |
| v11_strict_seasoning_sensitivity | 161 | 906 | 123 |
| v11_broad_seasoning_sensitivity | 165 | 858 | 123 |
| v11_everything_broad_seasoning | 171 | 843 | 126 |

Yeni tamamlanan 9 tarifin hepsinde Atwater oranı 0,987–1,009 ve şeker ≤ karbonhidrat. Daha önce tamamlanmış tarif toplamları değişmedi.

- Kaynaklı: Höşmerim, Höşmerim Tatlısı, Kavşak Tatlısı, Peynir Topağı, Tosmankara.
- Senaryoya bağlı: Bello, Hamsi Kuşu, Isırgan Sızbalı, Yaprak Sarması.
- Isırgan Sızbalı tamamlandı ama sodyum, E vitamini ve bazı B vitaminleri bilinmiyor; complete_29'a girmedi. Kavşak Tatlısı'nda şeker, E ve K eksik.

## Açık kalanlar

- Kaynağı bulunmayan demet satırları (yabani otlar, karalahana, ebegümeci) bekliyor.
- Maydanoz demeti: Bakanlık 50–60 g brüt, katalog 75 g. V8'deki soğan ağırlığı da Bakanlık tablosuyla ayrıca karşılaştırılmalı. İkisi de üzerine yazılmadı, ayrı inceleme için işaretlendi.
- MEB3-257'nin tarifi listede olmayan malzemeler ekliyor; senaryo yalnızca listedeki yaprağı kapsıyor.
- MEB2-197/3 (sayısı yazılmamış kahve fincanı) bekliyor.
- Yayına hazırlık için pişirme verimi ve tuz/baharat miktarları hâlâ en büyük engel.
