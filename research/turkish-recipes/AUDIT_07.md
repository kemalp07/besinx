# AUDIT_07 — V9 eksik satır çözümü (research/full-recipe-gap-audit)

Durum: yalnızca araştırma. Çiğ girdi toplamları; pişmiş ürün /100 g, verim, tutulma ve yayın onayı yok. Ana dal ve çekirdek CSV değişmedi.

## Ne yapıldı

`UNIFIED_CLAUDE_START.md` önceliğine göre, V7+V8+formül (`existing_rule_and_food`) tabanında 1 ve 2 eksikli tariflerin kalan 310 satırı tek tek sınıflandırıldı. Yalnızca kaynağı izlenebilen dönüşümler `gap_resolution_v9.json` dosyasına üç kademede eklendi:

| Kademe | Satır | Dayanak |
|---|---|---|
| strict | 7 | katalog yoğunluk/hacim kuralı veya kaynakta açık gram + doğrudan besin |
| alternative | 1 | kaynağın kendi verdiği ikinci seçenek (kanlıca *veya* kültür mantarı) |
| proxy | 4 | belgelenmiş vekil yoğunluk veya besin (kıyma, salça, kuş üzümü ×2) |

Her satırda `source_url`, `recipe_source_url`, `source_row_sha256`, handoff etiketi ve ölçü belirteçleri ile gerekçe var.

Yeni dış kaynak: USDA *Nutritive Value of Foods* Tablo 9 madde 366, çekirdeksiz kuru üzüm 1 su bardağı (cup, sıkıştırılmamış) = 145 g. Bu, kuş üzümü için **vekil** yoğunluk olarak kullanıldı (0,613 g/mL). Aynı belge madde 152 (tereyağı 1 yemek kaşığı = 14 g) katalogdaki 14,3 g değerini doğruluyor.

## Sonuçlar (`python research/turkish-recipes/integrated_handoff_audit.py`)

Eski senaryo sayıları değişmedi (126, 129, 129, 135, 138, 143, 146). Yeni senaryolar:

| Senaryo | Tam girdi | Çözülmemiş satır | 29 besin tam |
|---|---|---|---|
| formula → v9_strict | 135 → 136 | 1086 → 1079 | 106 → 106 |
| formula → v9_all_tiers | 135 → 136 | 1086 → 1074 | 106 → 106 |
| spoon_alternative → v9 | 138 → 139 | 1050 → 1038 | 109 → 109 |
| strict seasoning → v9 | 143 → 144 | 977 → 965 | 109 → 109 |
| broad seasoning → v9 | 146 → 148 | 929 → 917 | 109 → 109 |

- Yeni tamamlanan tarifler: MEB3-103 HARŞO (tüm senaryolarda), MEB1-257 ORMAN KEBABI (yalnızca geniş baharat dışlama senaryosunda).
- MEB3-103: 659,3 kcal çiğ girdi; Atwater oranı 0,988; şeker ≤ karbonhidrat. K vitamini eksik olduğu için 29 besin tam değil.
- Daha önce tam olan tarif toplamlarının hiçbiri değişmedi.
- 12 tarif 2 eksikten 1 eksiğe indi.

## Bekleyenler (`gap_pending_v9.csv`, 297 satır)

Uydurulmadı, sıfır sayılmadı:

- **Ölçü (MEASURE):** demet/bağ (yeşil soğan, ebegümeci, pezik…), adet (çarliston biber, arpacık soğan), belirsiz "fincan" ve "kâse", tutam. Katalogda yeşil soğan için yalnızca dal ağırlığı var, demet yok.
- **Eşleştirme (MATCH):** Türk peynirleri (tulum, kelle, çökelek, dil, ovma), yöresel otlar (madımak, merevcen, kaldirik…), türü belirsiz "et", kemikli kesimler, kurutulmuş sebzeler, pestil, kaymak. TürKomp izni olmadan doldurulmadı.
- **Kaynak sayfasıyla kontrol gereken kararlar:** asma yaprağı taze mi salamura mı (sodyum farkı çok büyük), kestanenin yenen kısmı, MEB2-279 "+ yemek kaşık un" ayrıştırması, MEB2-201 "sütün çiği" kimliği.
- **Profil:** biber salçası (12 satırın 8'i) ve karbonat (4). Karbonat sodyum bikarbonattır; çekirdek CSV'de profili yok ve çekirdek veri değişmediği için eklenmedi.
- **Bloklu:** yaş maya ve kabartma tozu profilleri tutarsız; açılmadı.
- **Miktarsız su, baharat, kızartma yağı** bekliyor.

## Sınırlar

MEB sayfaları ve birkaç kaynak alan adı bu ortamdan açılamadı. MEB satırları yeniden okunamadı; handoff etiketleri ve SHA değerleri esas alındı. Vekil kademe ayrı tutuldu; uygulamaya alınmadan önce bağımsız kontrol gerekir.
