# Full recipe gap audit — research only

525 recipe records, 4,540 source rows, current core CSV (10,023 records), local published V6 runner with pending V7 and V8 overlays. V8 preferred for the one conflicting large-onion row (450 g vs V7's 150 g); V8's inconsistent onion size references still need harmonization. No main or core data changes. This does not reproduce recipe source text. The audit is local, not a GitHub workflow run. Source rows refer to the existing recipe IDs and row indices.

## Results
- V6: 126 complete raw-input records, 1,236 unresolved rows, 105 with all 29 nutrient fields.
- V7+V8: 129 complete, 1,111 unresolved, 106 with all 29 fields.
- Additional existing conversion and validated core-profile candidates: 25 rows, 135 complete (106 with all 29 fields).
- Add 15 bare-spoon assumptions and 21 first documented alternatives: 138 complete, 109 with all 29 fields.
- Omit 73 unquantified strict-seasoning rows for a labeled sensitivity scenario: 143 potential, 977 remaining rows. Broader scenario 146 potential, 929 remaining. These are not full nutrient results; missing spices are not zero.
- 101 have only 1 remaining row and 119 have 2. 382 incomplete under strict seasoning scenario.
- No cooked yield or release approval. All 525 records remain research-only.

## Codes and counts (mutually exclusive primary triage, V7+V8)
MEASURE 400: quantity present but conversion/identity not yet resolved; may need new reference, parsing, or both.
AMOUNT 191: no usable mandatory amount or optional ingredient ambiguity; recipe-specific standards needed.
MATCH 161: usable mass but ingredient matching not confirmed, including uncommon plants/cheeses.
MIXED 138: split compound rows or choose variant.
SPICE 73: strict unquantified seasoning sensitivity only.
PROFILE 37: pepper paste 30, sodium bicarbonate 7. Pepper paste not present as a verified standalone profile; use documented subrecipe or separately authorized source. Do not replace NaHCO3 with ammonium bicarbonate.
FORMULA 25: additional candidate conversion/profile from existing rules and new reference sources.
ALT 21: explicit first alternative scenario.
BLOCKED 17: original fresh yeast and baking powder profiles have physical/composition consistency issues; cannot merely unblock.
SPOON 15: assumed tablespoon when unspecified.
EDIBLE 12: bone/skin/portion treatment.
WATER 12: no usable water amount.
FRY 9: retained oil not determined.

Conditional structural ceilings (NOT calculated nutrient results): starting from strict seasoning scenario 143, resolving all MEASURE rows reaches at most 215; additionally all MATCH rows 275; PROFILE and BLOCKED 297; MIXED 381; EDIBLE, FRY and WATER 398; remaining AMOUNT requires recipe-specific assumptions. These are precisely counted from the remaining row sets, not guarantees of feasibility.

## Method and sources
Raw amount = count × mass per unit or volume × food-specific bulk density; nutrient total = sum(grams × nutrient per 100 g / 100). Retained nutrient per 100 g cooked = 100 × sum(ingredient nutrient mass × retention) / verified cooked batch mass. FAO INFOODS https://www.fao.org/fileadmin/templates/food_composition/documents/Guidelines_data_checking_02.pdf and https://www.fao.org/fileadmin/templates/food_composition/documents/Nutrition_assessment/INFOODSGuidelinesforFoodMatching_version_1_2.pdf. Source for dill sprig https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR/SR28/reports/sr28fg02.pdf#page=8; tahini https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg12.pdf#page=335. Other candidate references are in JSON. Turkish pepper paste existing reference https://turkomp.tarimorman.gov.tr/food-biber-salcasi-181 (not imported; permission and method review pending).
CSV shows every recipe, missing source row numbers with primary category, remaining rows across scenarios, and initial missing nutrient fields when otherwise complete. JSON lists all 61 candidate rows with core IDs, assumed mass, recipe and reference URLs, status and row hash. No recipe prose included. Candidate estimates, cultivar analogues, preparation state and edible basis require review; exact source pages were not re-verified for every private source row in this audit. A MATCH label does not prove a profile is missing from the entire CSV, merely no validated mapping was selected. The source text classifier is a triage tool, not an independent manual verification of each ingredient. No recipe is released by this report.
