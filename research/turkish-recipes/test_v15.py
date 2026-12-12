"""V15 checks: the V14 errors the user listed are fixed, nothing is invented, and the core table is untouched."""
import json, math
import integrated_handoff_audit as ia
sm = ia.read("standard_measure_v15.json"); res = {x["id"]: x for x in ia.read("portion_v15_results.json")}
summ = ia.read("portion_v15_summary.json")
R, O, X = sm["rows"], sm["open_rows"], sm["extra_components"]
def row(rid, r): return R.get(rid, {}).get(str(r))
def op(rid, r): return O.get(rid, {}).get(str(r))
n = 0
def check(cond, msg):
    global n; assert cond, msg; n += 1
# 1 flour, oil and vegetables without amount stay open (not seasoning)
for rid, r in [("MEB1-007", 1), ("MEB1-237", 4), ("MEB2-003", 5), ("MEB2-021", 8), ("MEB2-075", 7), ("MEB2-079", 2), ("MEB2-125", 10),
               ("MEB2-149", 3), ("MEB2-173", 4), ("MEB2-209", 6), ("MEB2-247", 4), ("MEB2-277", 7)]:
    o = op(rid, r); check(o and o["kind"] == "no_amount_in_source", (rid, r, o))
# 2 salt with an amount is counted or left hard-open, never moved to another food or dropped
check(row("MEB3-107", 6)["food_id"] == "USDA_SR:173468" and row("MEB3-107", 6)["g"] == 5.0, "MEB3-107 salt")
for rid, r in [("MEB3-091", 3), ("MEB3-235", 2)]: check(op(rid, r)["kind"] == "salt_volume_large_possibly_brine_or_crust", (rid, r))
for rid, r in [("MEB1-113", 13), ("MEB1-301", 5), ("MEB1-015", 8)]: check(op(rid, r)["kind"] == "shared_measure", (rid, r))
x = row("MEB1-005", 7); check(x["normalized_label"] == "pul biber" and x["unit"] == "yk", "MEB1-005 pepper keeps its own spoon")
check(any(e["row"] == 7 and e["food_id"] == "USDA_SR:173468" and e["unit"] == "tk" for e in X["MEB1-005"]), "MEB1-005 salt keeps its own spoon")
# 3 mixed fractions, ranges, halves
check(row("MEB3-025", 2)["g"] == 1500.0, "1½ kg"); check(row("MEB2-005", 4)["quantity_range"] == [7.0, 8.0], "7-8 adet")
check(row("MEB3-101", 9)["quantity_range"] == [0.5, 0.5] and row("MEB3-133", 8)["quantity_range"] == [0.5, 0.5], "½ backslash")
# 4 fresh peppers are not spices; paste row reads as paste
check(row("MEB1-043", 8)["normalized_label"] == "acı biber", "acı = fresh hot pepper")
check(row("MEB1-061", 5)["food_id"] == "BLS_4_0:R160000", "domates, biber salçası = paste")
# 5 every V14 no-match row has a V15 status
check(len(sm["v14_no_match_resolution"]) == 385 and all(z["status"] for z in sm["v14_no_match_resolution"]), "385 statuses")
check(sum(z["status"] == "no_core_food_match" for z in sm["v14_no_match_resolution"]) == 0, "no row left as plain no-match")
# 6 no invented values: every filled row has a food in the core table, finite grams and a basis
foods = __import__("build_v14").core_foods(); blocked = set(ia.read("corrections_v2.json")["blocked_food_ids"])
for rid, rows in list(R.items()) + [(k, {str(i): e for i, e in enumerate(v)}) for k, v in X.items()]:
    for r, z in rows.items():
        check(z["food_id"] in foods and z["food_id"] not in blocked and math.isfinite(z["g"]) and z["g"] > 0 and z["basis"], (rid, r))
# 7 frying oil separated, raw labels, cooked only when unchanged
check(res["MEB2-207"]["frying_oil"] and res["MEB2-023"]["frying_oil"], "frying rows separated")
for x in res.values():
    check("per_portion_max" not in x and "per100_raw_mass" not in x and "cooked_per_portion" not in x, x["id"])
    if x.get("cooked_per100"): check("unchanged" in x["cooked_per100"]["note"], x["id"])
# 8 portion summary numbers are consistent
m = summ["metrics"]
check(m["complete_input_total"] == m["complete_input_strict"] + m["complete_input_with_allowed_flags"], "totals")
check(m["single_gap_v14_recipes"] == 118, "118 single-gap recipes")
check(m["release_approved"] == 0 and not sm["release_approved"], "not released")
print(f"V15 tests passed: {n} checks")
