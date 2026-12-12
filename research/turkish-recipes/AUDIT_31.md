# V31 – verification corrections for independent review

Base: V30 plus VERIFY_V30.md. Run cooking_pipeline_v30.py then verification_v31.py. No core/main changes; generated full results are reproducible.

## Actual corrections
- MEB2-037 source page47: 1 kg flour in main list and 10 cups in dough list describe one dough, not two. Explicit weighed flour retained; duplicate row10 removed. Raw total 9770.9 -> 5766.9 kcal.
- MEB3-007 source page17: cooked beans for dressing are taken from batch. Row2 (36 g cooked) removed; raw dry beans remain. Total 3616.5395 -> 3566.4995. Duplicate blocker removed; brine/drain uncertainty remains.
- Enforce blockers irrespective of version; additionally hold MEB3-015 input QC-failed water/mass. 12 blocked after corrections, 470 nominal macro scenarios.
- All 38 high nominal energy portions inspected in source headings and confirmed printed counts. Counts unchanged, numeric final portions suppressed; nominal original counts retained separately. Not a proof all amounts are correct.
- 208 sodium-scope cases suppress final total/portion/per100 sodium. Keep nominal known input scenario separately, no salt-free claim.
- Unresolved transfer warnings suppress macro results for affected dishes; keep nominal conservation scenarios separately. 288 still have macro scenarios without unresolved transfer flag (including one sourced pilot); not measured nutrition, not release eligible. Unknown nutrients remain null.
- MEB3-261 pilot: Bognar 2002 Table 28 boil A for fresh green beans; protein, fat, carbohydrate .90, fibre .93; E 1, K .90. Sugar and fatty acid proportional approximations, energy loss from macro change. Green bean yield .93; raw toppings and butter retained assumption (butter moisture loss unmodeled). 387g estimated mass and 128.208 kcal/100g. USDA micronutrient factors already applied not overwritten except previously missing E/K. Source https://publikationen.bibliothek.kit.edu/en/9642002.
- MEB3-239 source page249: preboiled beans and eggs mixed with cold dressing. Assembly base weight 1996.5 g, 127.5374 kcal/100g (ingredient scenario, no measured weight).
- 40 yield scenarios, 36 with numeric nominal energy. 43 prior incomplete-input recipes still open. No new universal yield or stage model; do not mistake gating for solving physical uncertainty. 187 multi-stage analogues remain for validation; source-specific factors should be extended over relevant groups, not arbitrary global factors.

## Tests
482 unique inputs regenerated, 480 raw totals preserved exactly, two trace-identified duplicate corrections. All blockers suppress whole-dish totals, all 38 flagged portions suppressed, all 208 scoped sodium final values suppressed; finite/nonnegative and bounded retained totals checked. No release approval.

## Claude review
Review verification_v31.py, summary, index and V30 lineage. Check source duplicate removal, explicit salt semantics, retained partial totals, Bognar pilot factor and yield basis, source portion mappings. Then address remaining physical transfer (frying oil/syrup/water), stage-specific nutrient retention and 43 incomplete recipes. Do not interpret 288 as published or measured cooked macro profiles.
