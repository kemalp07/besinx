# V16 — household measure references and source oil review (2026-12-12)

Research only. No data release, no main/core changes. Build: `python research/turkish-recipes/portion_v16.py` from repository root. Outputs the complete JSON, CSV and summary. The committed index is a compact 525-row overview, not a deployment file. Core profiles come from the existing branch; the original MEB page content is not redistributed.

## Results (V15 → V16)

- 525 candidate source recipes, not unique dishes.
- Complete ingredient input (including explicitly allowed omissions): 243 → 250 (+7, none lost); strict 192 → 195, with flags 51 → 55.
- All 29 nutrients: 214 → 219; full QC pass: 213 → 218.
- Portion values with all 29 nutrients and QC: 159 → 161.
- No review flag under the inherited *research* rule: 145 → 148; this is not a release status.
- Sourced cooked per 100 g: 35 unchanged. No measured cooked masses.
- 31 additional incomplete-nutrient candidates have core macros with partial QC passed (20 have source serving counts). Unknown nutrients remain null; partial QC is not full QC.
- 275 ingredient-incomplete candidates; 166 have one hard gap.

## Changes

19 quantity estimates based on documented reference weights or pack mass/count. These are scenario estimates, never measured amounts. Source links, mass ranges, core IDs, recipe URLs and source-row hashes are in source_review_v16.json. The five new all-29 candidates: MEB1-119, MEB1-121, MEB1-195, MEB2-051, MEB3-023. Two other new candidates MEB2-129 and MEB2-131 have missing D/E/K. Cooked chicken ingredient explicitly flagged, not all raw. Generic quince reference 92 g does not establish Turkish medium size; white bread, phyllo and tomato proxies explicitly flagged; breast/leg interpretation and cucumber size uncertain. New estimates may not be treated as release-ready.

24 oil rows across 23 V15 recipes were checked against the locally supplied original MEB preparation pages. Three (MEB1-265 row 2, MEB2-091 row 13, MEB3-101 row 10) were frying media: excluded from main ingredient total, retained as listed-oil upper-limit scenario where possible. Other 21 rows are applied/integrated/uncertain allocation, not deep frying, and retain original ingredient totals. Applied oil residue and shared serving oil remain uncertain. Newly completed MEB2-051 row 8 is still a high-oil method flag. Hamsi Kuşu remains QC-failed (mass balance 105.65 g/100 g); no threshold relaxation.

## Verification

Ran V15 with local copies of the branch dependencies and the full branch core CSV; all 525 raw totals exactly matched remote V15 results. Ran V16: 5,250 unity comparisons, 483 unaffected recipe totals and 20 retained-oil recipe totals identical to V15; all 19 overlays applied; no former completed input lost; null checks for partial nutrient candidates. No publication permission presumed.

## Next high-impact work

Hard gaps: 155 no source amount, 134 absent core, 68 count/dimension, 26 volume/density, 19 amount without unit, 15 shared measure, 15 identity ambiguous, 11 no label, 2 brine/crust salt, 1 blocked core. These are rows, not recipes. Prioritize alternate independently sourced complete recipes for amount-free flour/oil and the 166 single-gap recipes; use research-only licenses-aware profiles for nar ekşisi (11 rows), ebegümeci (6), regional greens. Do not require all micronutrients to establish a known macro estimate; do not present missing values as zero. Verify all high-impact estimates and cooked-yield basis separately before release.
