# AUDIT 09 — MEB original-page verification (ChatGPT)

Scope: all 921 HTML pages from the three user-provided MEB book archives were scanned for a measurement table or in-line demet/bağ/fincan mass or volume equivalences; no relevant table or direct equivalence found by textual search. This does not rule out an image-only source. 39 requested/relevant source rows were matched to their own pages after whitespace normalization; additionally 3 other carbonate rows were checked, making 42 checked rows. Original books and recipe instructions are not redistributed. Research only; no food profile or main changes; no release approval.

## Confirmed label: baking powder
Manufacturer official Turkish product page https://www.droetker.com.tr/urunler/p/hamur-kabartma-tozu confirms 10 g sachet and 48.7 g salt equivalent per 100 g, corroborated by https://www.a101.com.tr/kapida/firindan/dr-oetker-hamur-kabartma-tozu-20x10-g_p-28000225 and https://toptan.migros.com.tr/dr-oetker-hamur-kabartma-tozu-10lu-100-g-p-06061417 (19.48 g sodium). Sodium = salt / 2.5 = 19,480 mg/100 g or 1,948 mg/10 g. Verified official online label, NOT physical package back. Salt equivalent is not actual added NaCl. V10 sodium correct; BLS mineral proxies still not verified as that brand.

## Important Turkish reference
Ministry of Health Turkish Cuisine, PDF p20, printed p9, tables 5 and 6: https://hsgm.saglik.gov.tr/depo/birimler/saglikli-beslenme-ve-hareketli-hayat-db/Dokumanlar/Ingilizce_Yayinlar/Turkish_Cuisisne.pdf#page=20
Turkish vessel conventions: water cup 200 mL, tea cup 100 mL, tablespoon 10 mL, teaspoon 5 mL. This conflicts with the international/previous project 15 mL tablespoon; keep separate conventions and sensitivity, do not silently overwrite existing data. Gross parsley bunch 50–60 g, medium scallion 20–25 g, onion small 40–60 / medium 60–75 / large 75–100 g, medium quince 200–250 g, medium potato 90–110 g. Gross weights, not edible; source is not the MEB books. Revisit V8 onion inconsistency and 75 g parsley convention separately.

## Carbonate (all 7 source rows)
All source units clear; none specified heaped or level. Use level-volume assumption tagged explicitly, never measured grams. FDA reference 0.6 g per 1/8 US teaspoon: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/small-entity-compliance-guide-serving-sizes-reference-amount-baking-powder-baking-soda-and-pectin ; DailyMed Arm & Hammer https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=643fe204-4a7b-00e4-e053-2a91aa0aef06 independently reports 656 mg Na / half teaspoon, equivalent to ca. 2.4 g pure NaHCO3. Adopt nominal 4.8 g per 5 mL, 9.6 g per Turkish 10 mL tablespoon, 14.4 g alternative international 15 mL (not a confidence interval).
| ID/row | count/unit | nominal grams |
|---|---|---:|
| MEB2-021/6 | 1 tsp | 4.8 |
| MEB2-033/7 | 1 tsp | 4.8 |
| MEB2-079/1 | 1 tbsp | 9.6 (15 mL alternate 14.4) |
| MEB2-085/5 | 1 tsp | 4.8 |
| MEB2-203/3 | 1 tsp | 4.8 |
| MEB2-263/5 | 1.5 tsp | 7.2 |
| MEB3-021/5 | 0.5 tsp | 2.4 |
Use RES_V10:SODIUM_BICARBONATE (not ammonium). Sodium persists after CO2 loss; do not treat finished weight as raw.

## Bare fincan
All nine V10 entries explicitly say one fincan with no qualifier. No MEB definition identified. Maintain 60 mL candidate assumption only; 100 mL scenario can be sensitivity, not inferred from source. MEB1-077/15, MEB1-237/12, MEB2-011/2, MEB2-015/9, MEB2-143/3, MEB3-045/5, MEB3-065/9, MEB3-125/4, MEB3-215/5. MEB2-197/3 explicitly coffee cup but count omitted, likely singular measure; separate assumption, not a verified count.

## Demet / bağ
Original text confirms these 19 target records without gram equivalents: MEB1-019/2 (mixed, shared quantity unclear), MEB1-165/1, MEB1-219/1, MEB1-287/1, MEB3-031/7, MEB3-095/1, MEB3-101/9, MEB3-111/3, MEB3-137/1, MEB3-199/1, MEB3-203/1, MEB3-215/1, MEB3-217/1, MEB3-223/1, MEB3-225/1, MEB3-247/1, MEB3-249/1, MEB3-273/1 and /2. MEB3-101/9 slash is backslash in HTML, interpret 1/2 (not 1 and 2). MEB3-249/1 has 15–20 leaves per bunch, no weights. Do not assign parsley bunch weight to different species.
Green onion candidate: UK retailer explicitly sells 100 g bunch https://www.sainsburys.co.uk/groceries/browse/fruit-and-vegetables/fresh-salad/spring-onions-and-radishes/c%3A1054844 ; independent produce converter survey 105 g total https://www.howmuchisin.com/produce_converters/green-onion ; USDA SR28 4% rootlets https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg11.pdf#page=1142. Adopt 100 g gross ×0.96=96 g edible as commercial-reference scenario, not Turkish standard or measured recipe. BLS_4_0:G482100 present in current core. MEB3-031/7 and MEB3-273/2 96 g; MEB3-101/9 and MEB3-111/3 48 g. Other wild herbs/karalahana no reliable bunch mass here.

## Other target checks and candidates
- MEB1-079/3: 6–7 leaves boiled before cutting. No salting state explicitly stated, fresh-compatible scenario only. USDA SR28 NDB 11974 3 g per fresh leaf https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg11.pdf#page=804 ; 19.5 g (18–21 g), USDA_SR:168575 current core.
- MEB3-051/4: 250 g unspecified leaf; source explicitly allows brined leaf after hot-water desalting. Fresh branch USDA_SR:168575; brined branch needs retained Na (do not assume desalted to fresh).
- MEB3-257/1: 500 g leaves blanched until color changes, strongly consistent with fresh leaves; not explicit. USDA_SR:168575 fresh scenario. IMPORTANT preparation also adds extra oil/garlic/lemon/salt/water absent from ingredient list; don't promote as fully specified finished recipe.
- MEB2-219/1: 500 g whole dry-roasted chestnuts, shells removed before overnight soak. USDA SR27 NDB 12099 reports 20% shell refuse https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR27/reports/sr27fg12.pdf#page=92 ; 400 g edible dry pre-soak mass, USDA_SR:170576 confirmed in current core. The profile is itself per edible portion, so apply shell factor once. No cooked yield yet.
- MEB2-279/4: 2 cups + 1 level tablespoon flour. Current catalogue 110 g/cup, 6 g level tbsp =>226 g (not measured); use existing approved flour profile swap C214100 -> USDA_SR:169761. Recipe also has heaped butter: don't treat as level.
- MEB2-201/1: 500 g milk cream or kaymak expressly specified. Use cream alternative scenario USDA_SR:170859 (heavy cream, ~36% fat); do not conflate with Turkish kaymak. Source also allows sugar or honey topping, separate scenario.

No recipe counts recomputed in this note; Claude should implement as V11 research layer with transparent assumptions, source URLs, and original test invariants. All page URLs can be derived using existing recipe IDs or manifest (HTML page = printed page +10).