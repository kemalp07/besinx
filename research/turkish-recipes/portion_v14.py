"""V14 (research only): per-portion values from raw ingredient totals, with the V14 standard-measure layer added.

Main value: raw ingredient totals / servings (min-max). Cooked per-100 g is carried over from V13 only where a
sourced yield exists; otherwise it is left empty for a weighed cooked weight. Per-100 g on raw mass is given,
labelled, because it is what the totals say before cooking.
Checks on every recipe with complete input: Atwater energy, sugar <= carbohydrate, fatty acids <= fat,
energy density, water <= 100 g per 100 g, no negative value, mixture inside the range of its ingredients,
mass balance (protein + fat + carbohydrate + fibre + water <= 103 g per 100 g), and portion diagnostics
(energy over 1000 kcal per portion, upper intake levels) which are notes, not filters.
"""
import collections, json, csv, math
from pathlib import Path
import integrated_handoff_audit as ia
import cooked_v12 as v12
from cooked_v12 import KEYS, FILLS, rd
from cooked_v13 import SWAPS, CONFIRMED_4

HERE = Path(__file__).resolve().parent
UL = {"vit_a_ug_rae": 3000, "vit_d_ug": 100, "demir_mg": 45, "cinko_mg": 40, "kalsiyum_mg": 2500, "sodyum_mg": 2300}
OIL_IDS = {"BLS_4_0:Q320000", "BLS_4_0:Q120000", "BLS_4_0:Q140000", "USDA_SR:172346", "USDA_SR:173430"}   # sunflower, olive, hazelnut oil, margarine, butter
SCEN = ia.read("method_classes_v13.json")["scenario_rows"]   # V13 source-checked amount fixes (MEB2-259 butter, MEB3-147 oil)
FLAGGED_KINDS = {"water", "seasoning", "seasoning_strict", "seasoning_broad"}

def run(with_v14=True):
    L = v12.layers()
    if with_v14:
        L = L + [("v14_standard_measure", ia.read("standard_measure_v14.json")["rows"])]
    base = ia.combine(*[x for _, x in L])
    p10 = ia.read("supplementary_profiles_v10.json"); p11 = ia.read("supplementary_profiles_v11.json")
    sw = {p["replaces"]: k for k, p in p10["profiles"].items() if p.get("replaces")}
    ex = {"rows": [p["row"] for p in list(p10["profiles"].values()) + list(p11["profiles"].values())], "swaps": sw, "unblock": list(sw), "literature": p10["literature"]}
    return ia.simulate(base, ex)

def totals(r):
    tot = {k: 0.0 for k in KEYS}; mass = 0.0; fills = []; maxp = {k: 0.0 for k in KEYS}; low_fill = 0
    for t in r["row_trace"]:
        p = dict(t["per100"]); g = t["g"]; fid = t["food_id"]
        sc = SCEN.get(r["id"], {}).get(str(t["row"]))
        if sc and abs(g - sc["from_g"]) < 1e-6: g = sc["g"]; low_fill += sc["conf"] == "low"
        mass += g
        sw = SWAPS.get((r["id"], t["row"]))
        if sw and fid == sw["old"]: p = dict(sw["per100"]); fid = sw["new"]   # V13 trout profile fix
        for k, spec in FILLS.get(fid, {}).items():
            if p.get(k) is None:
                p[k] = spec["value"]; fills.append(dict(row=t["row"], food_id=fid, nutrient=k, conf=spec["conf"]))
                low_fill += spec["conf"] == "low"
        for k in KEYS:
            v = p.get(k)
            if v is None or tot[k] is None: tot[k] = None
            else: tot[k] += v * g / 100; maxp[k] = max(maxp[k], v)
    return tot, mass, fills, maxp, low_fill

def checks(tot, mass, maxp):
    per100 = {k: (None if v is None else v / mass * 100) for k, v in tot.items()}
    q, ok = v12.qc(tot, per100)
    if not q.get("all_29_present"): return q, False, per100
    q["mixture_within_ingredient_range"] = all(per100[k] <= maxp[k] + 1e-6 for k in KEYS)
    s = sum(per100[k] for k in ("protein_g", "yag_g", "karbonhidrat_g", "lif_g", "su_g"))
    q["mass_balance_g_per_100g"] = round(s, 2); q["mass_balance_ok"] = s <= 103
    return q, ok and q["mixture_within_ingredient_range"] and q["mass_balance_ok"], per100

def main():
    sm = ia.read("standard_measure_v14.json")
    before = {r["id"]: r for r in run(False)}
    R = run(True)
    v13 = {x["id"]: x for x in ia.read("cooked_v13_results.json")}
    recipes = {r["id"]: r for f in ia.read("manifest.json")["recipe_files"] for r in ia.read(f)}
    out = []; m = collections.Counter(); first = collections.Counter(); diag = collections.Counter()
    for r in R:
        rid = r["id"]; was_complete = before[rid]["status"] == "raw_input_only"
        open_rows = sm["open_rows"].get(rid, {})
        miss = [str(x) for x in r["missing_rows"]]
        flagged = [x for x in miss if open_rows.get(x, {}).get("kind") in FLAGGED_KINDS]
        hard = [x for x in miss if x not in flagged]
        strict = r["status"] == "raw_input_only"
        input_ok = strict or not hard
        v14_rows = sorted(int(x) for x in sm["rows"].get(rid, {}) if int(x) in {t["row"] for t in r["row_trace"]})
        s = r["servings"]
        if isinstance(s, int): s = {"min": s, "max": s}
        rec = dict(id=rid, name=recipes[rid]["name"], source_url=recipes[rid]["source"].get("url"), complete_input_before_v14=was_complete,
                   complete_input_strict=strict, complete_input_with_flags=input_ok and not strict, v14_rows_used=v14_rows,
                   flagged_open_rows={x: open_rows[x] for x in flagged}, open_rows={x: open_rows.get(x, {"reason": "earlier_unresolved"}) for x in hard},
                   salt_notice=r["salt_notice"], servings=s)
        if input_ok:
            tot, mass, fills, maxp, low_fill = totals(r)
            c29 = all(v is not None for v in tot.values())
            q, ok, per100 = checks(tot, mass, maxp) if c29 else ({"all_29_present": False}, False, {k: None for k in KEYS})
            dg = []
            if c29 and s:
                if tot["enerji_kcal"] / s["min"] > 1000: dg.append("portion_energy_over_1000_kcal_check_servings")
                dg += [f"portion_{k}_over_{v}" for k, v in UL.items() if tot[k] / s["min"] > v]
            oil = [t for t in r["row_trace"] if t["food_id"] in OIL_IDS and t["g"] >= 200]
            if oil: dg.append("large_oil_amount_possibly_frying_counted_in_full:" + ",".join(f'row{t["row"]}={t["g"]:g}g' for t in oil))
            for d in dg: diag[d.split("_over")[0].split(":")[0]] += 1
            review = [d for d in dg if d.startswith("large_oil") or (d.startswith("portion_energy") and rid not in CONFIRMED_4)]
            v13r = v13.get(rid)
            cooked = None
            if v13r and v13r.get("per100_sourced_yield"):
                cooked = dict(basis=v13r["per100_basis"], per100=v13r["per100"], cooked_mass_g=v13r["cooked_mass_g"], note="from V13 (retention and sourced yield)")
            warns = []
            if flagged: warns.append("unquantified_seasoning_or_water_not_in_totals")
            if r["salt_notice"]: warns.append("unquantified_salt_not_in_totals")
            if v14_rows: warns.append(f"v14_standard_measure_rows:{len(v14_rows)}")
            if any(sm["rows"][rid][str(x)]["quantity_tier"] == "category_assumption" for x in v14_rows): warns.append("v14_unsourced_density_assumption")
            if low_fill: warns.append(f"low_confidence_nutrient_fill:{low_fill}")
            rec.update(complete_29=c29, qc_pass=bool(c29 and ok), qc=q, per_portion_available=bool(c29 and ok and s), per_portion_ready=bool(c29 and ok and s and not review), review=review, warnings=warns, diagnostics=dg,
                       raw_mass_g=rd(mass, 1), raw_total={k: (None if v is None else rd(v)) for k, v in tot.items()},
                       per_portion_min={k: (None if v is None or not s else rd(v / s["max"])) for k, v in tot.items()},
                       per_portion_max={k: (None if v is None or not s else rd(v / s["min"])) for k, v in tot.items()},
                       per100_raw_mass={k: (None if v is None else rd(v)) for k, v in per100.items()}, cooked_per100=cooked, nutrient_fills=fills)
            if c29 and not ok: first["qc_fail:" + ",".join(k for k, v in q.items() if v is False)] += 1
            elif c29 and not s: first["no_servings"] += 1
            elif not c29: first["29_nutrients_missing"] += 1
        else:
            first["open_rows"] += 1
        out.append(rec)
    unity = 0
    for r in R:
        if r["id"] in {k[0] for k in SWAPS} or r["id"] in SCEN: continue
        x = next(o for o in out if o["id"] == r["id"])
        if not x.get("raw_total"): continue
        filled = {f["nutrient"] for f in x["nutrient_fills"]}
        for k in KEYS:
            if r["raw_totals"].get(k) is not None and k not in filled and r["status"] == "raw_input_only":
                assert abs(x["raw_total"][k] - r["raw_totals"][k]) <= 1e-3 * max(1, abs(r["raw_totals"][k])), (r["id"], k); unity += 1
    def count(pred): return sum(1 for x in out if pred(x))
    metrics = dict(
        recipes=len(out),
        complete_input_before_v14=count(lambda x: x["complete_input_before_v14"]),
        complete_input_strict_after_v14=count(lambda x: x["complete_input_strict"]),
        complete_input_with_flags_after_v14=count(lambda x: x["complete_input_with_flags"]),
        complete_input_total_after_v14=count(lambda x: x["complete_input_strict"] or x["complete_input_with_flags"]),
        newly_complete_from_partial=count(lambda x: not x["complete_input_before_v14"] and (x["complete_input_strict"] or x["complete_input_with_flags"])),
        complete_29=count(lambda x: x.get("complete_29")),
        qc_pass=count(lambda x: x.get("qc_pass")),
        per_portion_available=count(lambda x: x.get("per_portion_available")),
        per_portion_ready_no_review_flag=count(lambda x: x.get("per_portion_ready")),
        per_portion_available_no_v14_assumption=count(lambda x: x.get("per_portion_available") and "v14_unsourced_density_assumption" not in x["warnings"]),
        cooked_per100_sourced=count(lambda x: x.get("cooked_per100")),
        still_partial=count(lambda x: not (x["complete_input_strict"] or x["complete_input_with_flags"])),
        release_approved=0)
    reasons = collections.Counter()
    for x in out:
        for v in x["open_rows"].values(): reasons[v["reason"].split(":")[0]] += 1
    summary = dict(version=14, release_approved=False, policy=__doc__.strip(), metrics=metrics, not_available_first_reason=dict(first),
                   diagnostics=dict(diag), unity_values_checked=unity, open_row_reasons_in_partial_recipes=dict(reasons), standard_measure_layer=sm["metrics"])
    (HERE / "portion_v14_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "portion_v14_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    with (HERE / "portion_v14_results.csv").open("w", encoding="utf-8", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(["id", "name", "complete_input", "flags", "complete_29", "qc_pass", "servings_min", "servings_max", "v14_rows", "warnings", "diagnostics"]
                   + [f"portion_max_{k}" for k in KEYS])
        for x in out:
            ci = "strict" if x["complete_input_strict"] else ("with_flags" if x["complete_input_with_flags"] else "partial")
            s = x["servings"] or {}
            w.writerow([x["id"], x["name"], ci, len(x["flagged_open_rows"]), x.get("complete_29"), x.get("qc_pass"), s.get("min"), s.get("max"),
                        len(x["v14_rows_used"]), ";".join(x.get("warnings", [])), ";".join(x.get("diagnostics", []))]
                       + [(x.get("per_portion_max") or {}).get(k) for k in KEYS])
    print(json.dumps(summary["metrics"], indent=1)); print(json.dumps(first, indent=1)); print(dict(diag))

if __name__ == "__main__":
    main()
