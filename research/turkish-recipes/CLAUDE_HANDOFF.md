# V6 research handoff

Original MEB books and YÖK thesis are not included. This index gives short factual candidate labels and quantity/unit tokens from locally extracted source rows, not recipe directions or full source text.

| File | unresolved rows |
|---|---:|
| handoff_MEB1.json | 477 |
| handoff_MEB2.json | 337 |
| handoff_MEB3.json | 420 |
| handoff_TEZ6.json | 2 |
| Total | 1236 |

980 missing quantity, 239 missing food match, 17 previously blocked records. Join by recipe_id + row against recipes_*.json. Read AUDIT_05.md, manifest.json, source_index.json, and audit.py first. These files do not change audit results.

The extracted labels and quantity tokens are candidates, not guaranteed pairings. A number can refer to a component or instruction; a mixed/alternative row may contain several foods. No numeric token does not prove that the amount is absent from the source page. Repeated source hashes are a review cue only, not a reason to delete rows. Unspecified spoons, cups, edible weights, preparation states and botanical identities require independent evidence. Do not infer missing quantities as zero. Do not alter existing source records; use a new correction layer. If evidence is unavailable, leave the row pending.

V6 baseline: 525 records, 126 complete input, 105 complete 29 fields, 399 partial, 1236 review rows. V5 import review list remains unchanged; release approved zero. Do not merge to main or distribute raw source books. 

Test: python research/turkish-recipes/audit.py ; --v5 reproduces V5.
