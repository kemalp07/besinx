# V32 – six review findings on V31 fixed

Base: V31 (commit 1e1a922) and the independent V31 review. Research branch only; main and the core CSV are untouched.
One command reproduces everything from a clean checkout: `python run_all_v32.py` (add `--check` to compare with the committed files).
Nothing here is release approved. MEB source page checks (MEB2-037, MEB3-007, the 38 portion headings) are left to the external MEB check and are marked `meb_kaynak_kontrolu_bekliyor`.

## 1. Research data and display data are now separate schemas
- `research_v32_results.json` (generated, not committed) keeps every V31 field plus the rule hits, actions and pilot tiers. `research_v32_index.csv` is its committed index.
- `display_v32.json` follows `display_v32_schema.json`: a fixed key list, `additionalProperties: false`, no `nominal_*` or `known_*` field anywhere, `yayin_onayi` always false.
- V31 exposed `nominal_source_portion_max` numerically for all 38 high-portion recipes and nominal sodium for 125 of the 208 sodium-scoped recipes. In V32 display: 0 high portions, 0 sodium values for the 208 scoped recipes (and for brine or unlisted-salt cases), no nominal fields.
- Display states: `gosterilmiyor` (no numbers at all), `cig_malzeme_ve_kismi_pisirme` (raw input totals and cooked micronutrients, cooked macros hidden), `cig_malzeme_ve_pisirme_senaryosu`.

## 2. Unknown values are never shown as zero
- V31 `known_retained_subtotal` added unknown rows as 0 (4038 cells in non-blocked recipes, 1405 of them exactly 0). It is removed.
- Replaced by `known_retained_partial` per nutrient: `known_rows_sum` (null when no row is known), `known_rows`, `unknown_rows`, `complete`. It exists only in the research schema.
- Every display block carries `bilinmeyen`, the list of nutrients that are null. A test checks that each non-null display value equals a non-null research value.

## 3. One rule table for pickles and discarded material
- `rules_v32.json`: 163 codes (warnings, QC flags, blockers, separating row methods, the pickle-recipe rule) each mapped to exactly one of 15 classes. No substring matching, so 'oil' no longer matches 'boil'. Every observed code is classified; an unknown code stops the build.
- A recipe makes a pickle if it has a `pickle_storage` row, a pickling warning or its name ends with "TURŞUSU". All five (MEB3-037, 099, 117, 185, 219) are blocked. V31 showed macros for MEB3-037.
- Separating row methods (`boil_drained`, `boil_drained_little`, `fry`, `fry_coated`) hide cooked macros even without a warning, unless a source-specific pilot covers that exact row (only MEB3-261 row 1).
- MEB1-063 (husks skimmed off) and MEB3-049 (drained, previously hidden only through the 'boil' bug) now hide cooked macros for a stated reason.
- `unlisted_water_and_paste` (MEB1-103) is a missing input and blocks.
- Effect: blocked 12 -> 15 (MEB1-103, MEB3-037, MEB3-117); recipes with a full cooked macro scenario 288 -> 246. The 42 newly hidden recipes are listed in `verification_v32_summary.json`. Nothing newly shown.

## 4. Real regression tests (`test_v32.py`)
- Core recompute: every core-matched row equals core value x g / 100. 361 cells where the core is empty but the row has a value (earlier fill layers v4/v5) are an explicit allow-list in `regression_baseline_v32.json`; a new one fails.
- Null-propagating totals; partial subtotals never turn an empty set into 0.
- Golden values computed from the core CSV, not from the outputs: MEB2-037 5766.9 kcal (1100 g flour = 4004 kcal removed), MEB3-007 3566.4995 (36 g cooked beans = 50.04 kcal removed), MEB3-261 bean row 69.96 and total 496.165 recomputed from USDA 169961 and the factors, mass 387 g, MEB3-239 1996.5 g and 127.5374 kcal/100 g.
- Cross-check against the committed `verification_v31_index.csv`.
- Display invariants (schema, whitelist, blocked without numbers, sodium, portions, assumption-tier values hidden) and rule completeness.
- 14 mutation tests: each validator is run on a deliberately broken copy and must catch it.
- Encoding: no U+FFFD or UTF-8-as-cp1252 sequences in the folder; every repair-log entry changes only U+FFFD positions, each to one Turkish letter, unless marked manual.
- The core CSV equals origin/main.
- The baseline is rewritten only with `python test_v32.py --write-baseline`.

## 5. Sourced factors and assumptions are separated; no hard-coded counts
MEB3-261 pilot (`v32_pilot` in research, `pilot` in display):
- Yield 0.93: `kaynak_dogrulandi` (Bognár 2002, BFE-R--02-03, Part 1 Table 20, green beans boiled, 0.93 ± 0.02, n=120; read on 2026-12-12).
- Protein, fat, carbohydrate 0.90, fibre 0.93, vitamin E 1.0, vitamin K 0.90: `kaynak_atfedildi_dogrulanmadi` (Table 28 boil A as cited by V31; the table text was not reachable in this review).
- Sugar and SFA/MUFA/PUFA 0.90, finished mass (butter fully retained): `varsayim`. These are hidden in display, and so is the per-100 g value, because it rests on the assumed mass.
- Energy follows the weakest of its inputs (attributed, not verified) and is shown.
All summary counts are derived from the data. `PORTION_IDS` is no longer used for logic; the high-portion set comes from the 1000 kcal threshold, and the test confirms it equals V31's heading-checked list.

## 6. Reproducibility and Turkish characters
- `run_all_v32.py` runs the whole chain in order (V16 ... V31, V32, tests) with PYTHONHASHSEED=0 and PYTHONUTF8=1, checks inputs first and stops with a non-zero exit on any failure. The V31 instruction "run V30 then V31" failed from a clean checkout because V30 needs the V22 results.
- Eight files had Turkish letters replaced by U+FFFD in their first commit (266 labels). `encoding_repair_v32.py` restored them from undamaged copies of the same strings in the folder (285 logged changes in `encoding_repair_v32_log.json`, five manual from the entry's own context). Proof: the V18 bilingual builder, which crashed before, now runs and reproduces the committed bilingual outputs exactly.
- Two code fixes were needed for that: the builder's lower-casing of "İ"/"I", and treating the typographic apostrophe as ASCII ('’er adet kofik').

## Counts (V32)
482 recipes: 15 blocked, 246 raw + cooked scenario, 221 raw + cooked micronutrients only. Cooked per 100 g shown for 32, portion for 287 (159 with energy). Sodium hidden in 201 displayed recipes. 39 recipes wait for the external MEB check.

## Still open
Bognár Table 28 text, the MEB page checks, frying oil and syrup uptake, drained-water losses and the 43 incomplete-input recipes. Display values are scenarios, not measured nutrition.
