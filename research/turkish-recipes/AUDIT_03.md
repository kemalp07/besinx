# V3 micronutrient coverage audit

The recipe runner fills only missing vitamin fields using the reviewed food-ID pairs in micronutrient_donors_v3.json. Existing non-null values (including zero) are unchanged. Donor values are read from the repository CSV; borrowed zeros are estimates, not proven absence. Each applied field records target ID, donor ID, row and rationale. No recursive imputation.

| Metric | V2 | V3 |
|---|---:|---:|
| Raw-input complete recipes | 115 | 115 |
| Partial recipes | 410 | 410 |
| All 29 nutrient fields present | 80 | 86 |
| Missing A | 5 | 0 |
| Missing D | 3 | 0 |
| Missing C | 6 | 0 |
| Missing E | 22 | 17 |
| Missing K | 32 | 19 |
| Missing folate | 1 | 1 |

33 recipes had 59 ingredient-vitamin fields filled (including partial recipes). 80 fully populated recipes have no new V3 estimates. Missing sugar (28) and fibre (2) were not altered. Raw whole durum wheat has carbohydrate by difference including fibre; harmonize before adding a fibre value. Remaining herb E/K and lamb neck folate/K gaps require closer compositional sources; do not assume zero or interchange fresh and dried herbs.

Verification: both V2 and V3 ran against all 525 recipe records and relevant unchanged CSV rows, including donor rows. Counts were independently reproduced against the complete 10,023-row CSV in a separate calculation.

Commands: python audit.py (V3), python audit.py --v2 (previous corrected audit), python audit.py --baseline (immutable snapshot).

Not public release. No cooked yield or retention correction; no approval. BLS redistribution rights require review. Core CSV unchanged.
