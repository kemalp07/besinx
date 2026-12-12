# Unified Claude handoff (PR #6)

Checkout research/full-recipe-gap-audit. Run from repo root:
```
python research/turkish-recipes/integrated_handoff_audit.py
```
Expected counts: 126 V6, 129 V7, 129 V7+V8, 135 formula, 138 spoon/alternative, 143 strict seasoning sensitivity, 146 broad sensitivity. These are raw-input research scenarios, not cooked 100 g or release approval.

- gap_recipes_525.csv: all 525 records and unresolved row numbers by scenario.
- FULL_GAP_AUDIT.md: counts, category meanings, methods, conditional ceilings.
- handoff_MEB1.json / handoff_MEB2.json / handoff_MEB3.json / handoff_TEZ6.json: factual candidate labels, quantity tokens, source URL/page and flags. Join on recipe ID and row. Tokens may belong to different ingredients in mixed rows.
- handoff_reference_catalog.json: sourced household units, density, vessel volumes, aliases and core food ID candidates.
- handoff_v7_rows.json / reference_portions_v8.json / handoff_formula_layers.json / handoff_seasoning_rows.json: reproducible scenarios. V8 wins large-onion conflict provisionally, harmonize source references later.
- gap_formula_candidates.json: 61 proposals. No private book files or source narrative uploaded.

Priority: 101 one-gap recipes, then 119 two-gap recipes. Resolve common food matching, measurement and profile issues; verify raw vs cooked, edible fractions, cooking yield and retention, 29 nutrients, source provenance and licensing. Do not treat unquantified spices as zero. Do not publish or modify main. No need for earlier separate PRs to replay scenarios. Original MEB book archives and thesis PDF are not included; verify original public source pages where possible; if unavailable, keep ambiguous entries pending. Use this package for research only.
