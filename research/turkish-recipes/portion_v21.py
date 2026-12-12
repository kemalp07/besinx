"""V21 research only: household size scenarios, supplementary profiles and remaining source gaps; run V16-18 first. V16 base: documented household measure scenarios and source-checked oil roles.
No release approval, no core edits; unknown nutrient values remain null.
Run from this directory with the existing V15 files and source_review_v16.json.
"""
import collections, csv, json
from pathlib import Path
import integrated_handoff_audit as ia
import cooked_v12 as v12
from cooked_v12 import KEYS, FILLS, rd
from cooked_v13 import SWAPS, CONFIRMED_4
import build_v14 as b
from portion_v14 import UL, OIL_IDS, SCEN, checks

HERE = Path(__file__).resolve().parent
ALLOWED = {"seasoning_unquantified", "water_unquantified", "garnish_or_negligible", "spice_count_unweighed",
           "optional_without_amount", "discarded_liquid", "not_an_ingredient", "frying_oil"}
# matched recipe rows that are a frying medium, not part of the dish
FRY_ROWS = {("MEB2-207", 2): "V13 source check: kaday?f rolls are fried in this oil",
            ("MEB2-023", 9): "1 litre of oil for 4-6 servings of ?i b?rek, a deep-fried pastry; frying assumed, not source-checked"}

def read_batch():
    batch=ia.read("batch_overlay_v19.json")
    later=ia.read("batch_overlay_v20.json")
    latest=ia.read("batch_overlay_v21.json")
    for key in ("rows","allowed_overrides","oil_method_review","profile_overrides","scenario_rows","existing_oil_review"):
        for rid, rows in latest.get(key,{}).items():
            assert not set(rows).intersection(later.get(key,{}).get(rid,{})), (key,rid)
            later.setdefault(key,{}).setdefault(rid,{}).update(rows)
    later["supplementary_profiles"].update(latest["supplementary_profiles"])
    for key in ("rows","allowed_overrides","oil_method_review","profile_overrides","scenario_rows","existing_oil_review"):
        for rid, rows in later.get(key,{}).items():
            assert not set(rows).intersection(batch.get(key,{}).get(rid,{})), (key,rid)
            batch.setdefault(key,{}).setdefault(rid,{}).update(rows)
    batch["supplementary_profiles"].update(later["supplementary_profiles"])
    return batch

def run(sm):
    L = v12.layers() + [("v15_standard_measure", sm["rows"])]
    base = ia.combine(*[x for _, x in L])
    p10 = ia.read("supplementary_profiles_v10.json"); p11 = ia.read("supplementary_profiles_v11.json")
    sw = {p["replaces"]: k for k, p in p10["profiles"].items() if p.get("replaces")}
    ex = {"rows": [p["row"] for p in list(p10["profiles"].values()) + list(p11["profiles"].values())], "swaps": sw, "unblock": list(sw), "literature": p10["literature"]}
    ex["rows"].extend(p["row"] for p in read_batch()["supplementary_profiles"].values())
    # Historic thesis recipe metadata stores printed/PDF page, no URL. Attach canonical
    # source URL in-memory for the audit's provenance assertion; no original file edits.
    original=ia.audit.load
    def load_with_thesis_url(name):
        data=original(name)
        if name.startswith("recipes_") and isinstance(data,list):
            for rec in data:
                if rec["id"].startswith("TEZ656367-"):
                    rec["source"].setdefault("url","https://tezara.org/theses/656367")
        return data
    ia.audit.load=load_with_thesis_url
    try: return ia.simulate(base,ex)
    finally: ia.audit.load=original

def num(v):
    if v in (None, ""): return None
    try: return float(v)
    except (TypeError, ValueError): return None

def totals(r, extras, foods, skip_rows):
    tot = {k: 0.0 for k in KEYS}; mass = 0.0; fills = []; maxp = {k: 0.0 for k in KEYS}; low_fill = 0; skipped = []
    items = [(t["row"], t["food_id"], t["g"], dict(t["per100"]), "row") for t in r["row_trace"]]
    items += [(e["row"], e["food_id"], e["g"], {k: num(foods[e["food_id"]].get(k)) for k in KEYS}, "extra") for e in extras]
    for row, fid, g, p, kind in items:
        if kind == "row" and row in skip_rows: skipped.append(dict(row=row, food_id=fid, g=g, per100=p)); continue
        sc = SCEN.get(r["id"], {}).get(str(row))
        if kind == "row" and sc and abs(g - sc["from_g"]) < 1e-6: g = sc["g"]; low_fill += sc["conf"] == "low"
        mass += g
        sw = SWAPS.get((r["id"], row))
        if kind == "row" and sw and fid == sw["old"]: p = dict(sw["per100"]); fid = sw["new"]
        for k, spec in FILLS.get(fid, {}).items():
            if p.get(k) is None:
                p[k] = spec["value"]; fills.append(dict(row=row, food_id=fid, nutrient=k, conf=spec["conf"])); low_fill += spec["conf"] == "low"
        for k in KEYS:
            v = p.get(k)
            if v is None or tot[k] is None: tot[k] = None
            else: tot[k] += v * g / 100; maxp[k] = max(maxp[k], v)
    return tot, mass, fills, maxp, low_fill, skipped

def partial_qc(tot, mass, maxp):
    # Missing micronutrients are not zeros. Validate all applicable checks separately.
    if mass <= 0: return {"positive_mass": False}, False
    c = {k: v / mass * 100 for k,v in tot.items() if v is not None}
    needed = ("enerji_kcal","protein_g","yag_g","karbonhidrat_g","lif_g","su_g")
    if not all(k in c for k in needed): return {"required_mass_fields_known": False}, False
    e,p,f,h,fi,w = (c[k] for k in needed)
    at = 4*p + 9*f + 4*h
    q = {"required_mass_fields_known": True, "non_negative": all(v >= 0 for v in c.values()),
         "atwater_ok": any(a > 0 and 0.9 <= e/a <= 1.1 for a in (at,at+2*fi)),
         "mass_balance_ok": p+f+h+fi+w <= 103, "energy_density_ok": 0 < e <= 900,
         "water_le_100": w <= 100.0001, "mixture_within_ingredient_range": all(v <= maxp[k]+1e-6 for k,v in c.items())}
    if "seker_g" in c: q["sugar_le_cho"] = c["seker_g"] <= h*1.02+1e-9
    fats = ("doymus_yag_g","tekli_doymamis_g","coklu_doymamis_g")
    if all(k in c for k in fats): q["fatty_acids_le_fat"] = sum(c[k] for k in fats) <= f*1.02+1e-9
    return q, all(q.values())

def main():
    sm = ia.read("standard_measure_v15.json"); v14sum = ia.read("portion_v14_summary.json")
    source = ia.read("source_review_v16.json")
    aliases = ia.read("source_alias_v17.json")["rows"]
    old16 = {x["id"]: x for x in ia.read("portion_v16_results.json")}
    old17 = {x["id"]: x for x in ia.read("portion_v17_results.json")}
    old18 = {x["id"]: x for x in ia.read("portion_v18_results.json")}
    batch = read_batch()
    old19={x["id"]:x for x in ia.read("portion_v19_results.json")}
    v20=ia.read("batch_overlay_v20.json")
    v21=ia.read("batch_overlay_v21.json")
    old20={x["id"]:x for x in ia.read("portion_v20_results.json")}
    for rid,extras in v21.get("extra_components",{}).items(): sm["extra_components"].setdefault(rid,[]).extend(extras)
    for rid,extras in v20.get("extra_components",{}).items(): sm["extra_components"].setdefault(rid,[]).extend(extras)
    new18 = ia.read("source_bilingual_v18.json")["rows"]
    for rid, rows in new18.items():
        assert not set(rows).intersection(aliases.get(rid, {}))
        aliases.setdefault(rid, {}).update(rows)
    for rid, rows in aliases.items():
        assert not set(rows).intersection(source["rows"].get(rid, {}))
        source["rows"].setdefault(rid, {}).update(rows)
    old15 = {x["id"]: x for x in ia.read("portion_v15_results.json")}
    added = source["rows"]; reviewed = source["oil_review"]
    new19 = batch["rows"]; allowed19 = batch["allowed_overrides"]
    for rid, rows in batch["existing_oil_review"].items(): reviewed.setdefault(rid,{}).update(rows)
    for rid, rows in batch["scenario_rows"].items(): SCEN.setdefault(rid,{}).update(rows)
    for rid, rows in batch["profile_overrides"].items():
        for n, spec in rows.items(): SWAPS[(rid,int(n))]=spec
    changed19=set(new19)|set(allowed19)|set(batch["scenario_rows"])|set(batch["profile_overrides"])
    for rid, rows in new19.items():
        assert not set(rows).intersection(added.get(rid, {}))
        added.setdefault(rid, {}).update(rows)
    for rid, rows in allowed19.items():
        for n, spec in rows.items():
            assert n in sm["open_rows"].get(rid,{})
            sm["open_rows"][rid][n]=spec
    for rid, rows in added.items():
        for n, spec in rows.items():
            assert n in sm["open_rows"][rid]
            assert n not in sm["rows"].get(rid, {})
            sm["rows"].setdefault(rid, {})[n] = spec
            del sm["open_rows"][rid][n]
    for rid, rows in reviewed.items():
        for n, spec in rows.items():
            if spec["kind"] == "frying_medium":
                FRY_ROWS[(rid, int(n))] = "V16 MEB method check: " + spec["note"]
            elif spec["kind"] == "estimated_absorption":
                FRY_ROWS.pop((rid,int(n)),None)
    v14res = {x["id"]: x for x in ia.read("portion_v14_results.json")}
    foods = b.core_foods()
    R = run(sm)
    v13 = {x["id"]: x for x in ia.read("cooked_v13_results.json")}
    recipes = {r["id"]: r for f in ia.read("manifest.json")["recipe_files"] for r in ia.read(f)}
    out = []; first = collections.Counter(); diag = collections.Counter()
    for r in R:
        rid = r["id"]; open_rows = sm["open_rows"].get(rid, {}); extras = sm["extra_components"].get(rid, [])
        miss = [str(x) for x in r["missing_rows"]]
        allowed = [x for x in miss if open_rows.get(x, {}).get("kind") in ALLOWED]
        hard = [x for x in miss if x not in allowed]
        strict = r["status"] == "raw_input_only"
        input_ok = strict or not hard
        v15_rows = sorted(int(x) for x in sm["rows"].get(rid, {}) if int(x) in {t["row"] for t in r["row_trace"]})
        s = r["servings"]
        if isinstance(s, int): s = {"min": s, "max": s}
        rec = dict(id=rid, name=recipes[rid]["name"], source_url=recipes[rid]["source"].get("url"),
                   complete_input_v14=bool(v14res[rid]["complete_input_strict"] or v14res[rid]["complete_input_with_flags"]),
                   complete_input_strict=strict, complete_input_with_flags=input_ok and not strict, v15_rows_used=v15_rows,
                   extra_components=[dict(row=e["row"], label=e["normalized_label"], food_id=e["food_id"], g=e["g"]) for e in extras],
                   allowed_open_rows={x: open_rows[x] for x in allowed}, open_rows={x: open_rows.get(x, {"kind": "earlier_unresolved", "reason": "earlier_unresolved"}) for x in hard},
                   salt_notice=r["salt_notice"], servings=s)
        if input_ok:
            fry = {row: why for (i, row), why in FRY_ROWS.items() if i == rid}
            tot, mass, fills, maxp, low_fill, skipped = totals(r, extras, foods, set(fry))
            c29 = all(v is not None for v in tot.values())
            q, ok, per100 = checks(tot, mass, maxp) if c29 else ({"all_29_present": False}, False, {k: None for k in KEYS})
            dg = []
            if s and tot["enerji_kcal"] is not None:
                if tot["enerji_kcal"] / s["min"] > 1000: dg.append("portion_energy_over_1000_kcal_check_servings")
                dg += [f"portion_{k}_over_{v}" for k, v in UL.items() if tot[k] is not None and tot[k] / s["min"] > v]
            big_oil = [t for t in r["row_trace"] if t["food_id"] in OIL_IDS and t["g"] >= 200 and t["row"] not in fry
                       and str(t["row"]) not in SCEN.get(rid, {}) and str(t["row"]) not in reviewed.get(rid, {})]
            if big_oil: dg.append("large_oil_method_not_checked:" + ",".join(f'row{t["row"]}={t["g"]:g}g' for t in big_oil))
            for d in dg: diag[d.split("_over")[0].split(":")[0]] += 1
            review = [d for d in dg if d.startswith("large_oil") or (d.startswith("portion_energy") and rid not in CONFIRMED_4)]
            v16_used = [str(n) for n in v15_rows if str(n) in added.get(rid, {})]
            if v16_used: review.append("reference_quantity_scenario")
            if rid in allowed19: review.append("v19_source_unquantified_minor_component_notice")
            if any(o["kind"] in ("applied", "allocation_uncertain", "estimated_absorption") for o in reviewed.get(rid, {}).values()):
                review.append("v16_oil_consumption_uncertain")
            if any(o["kind"] == "frying_medium" for o in reviewed.get(rid, {}).values()):
                review.append("v16_absorbed_frying_oil_unknown")
            # frying: listed oil as upper bound
            fry_listed = [dict(row=k["row"], food_id=k["food_id"], listed_g=k["g"], why=fry[k["row"]]) for k in skipped]
            fry_listed += [dict(row=int(x), food_id=None, listed_g=o.get("listed_g"), why="frying row in source")
                           for x, o in open_rows.items() if o.get("kind") == "frying_oil" and x in allowed]
            upper = None
            if fry_listed and c29 and s:
                add = {k: 0.0 for k in ("enerji_kcal", "yag_g")}; unknown = False
                for f in fry_listed:
                    if f["listed_g"] is None: unknown = True; continue
                    p = next((sk["per100"] for sk in skipped if sk["row"] == f["row"]), None) or {k: num(foods["BLS_4_0:Q320000"].get(k)) for k in KEYS}
                    for k in add: add[k] += (p.get(k) or 0) * f["listed_g"] / 100
                upper = None if unknown else {k: rd((tot[k] + add[k]) / s["min"]) for k in add}
            oil_sens = None
            if big_oil and c29 and s:
                sub = {k: sum((t["per100"].get(k) or 0) * t["g"] / 100 for t in big_oil) for k in ("enerji_kcal", "yag_g")}
                oil_sens = dict(rows=[t["row"] for t in big_oil], per_portion_max_without_these_rows={k: rd((tot[k] - sub[k]) / s["min"]) for k in sub})
            # cooked per 100 g only when V13's raw input is unchanged
            v13r = v13.get(rid); cooked = None; cooked_note = None
            if v13r and v13r.get("per100_sourced_yield"):
                same = c29 and v13r.get("raw_mass_g") and abs(v13r["raw_mass_g"] - mass) <= 0.005 * mass and v13r["raw_total"].get("enerji_kcal") \
                    and abs(v13r["raw_total"]["enerji_kcal"] - tot["enerji_kcal"]) <= 0.005 * tot["enerji_kcal"]
                if same: cooked = dict(basis=v13r["per100_basis"], per100=v13r["per100"], cooked_mass_g=v13r["cooked_mass_g"], note="V13 retention and sourced yield; raw input unchanged in V15")
                else: cooked_note = "V13 sourced yield exists but the V15 raw input differs; cooked value needs recomputing"
            warns = []
            if allowed: warns.append("allowed_open_rows_not_in_totals:" + ",".join(sorted({open_rows[x]["kind"] for x in allowed})))
            if r["salt_notice"] or any(any("tuz" in k for k in o.get("labels",[])) for o in allowed19.get(rid,{}).values()): warns.append("unquantified_salt_not_in_totals")
            if fry_listed: warns.append("frying_oil_not_counted_fat_is_lower_bound")
            if v16_used: warns.append("v16_documented_reference_mass_not_measured")
            if any(added[rid][n]["food_id"] in ("USDA_SR:171478","USDA_SR:173757") for n in v16_used): warns.append("contains_pre_cooked_ingredient_not_all_raw")
            if reviewed.get(rid): warns.append("v16_source_oil_method_checked")
            if v15_rows: warns.append(f"v15_standard_measure_rows:{len(v15_rows)}")
            if extras: warns.append(f"v15_second_components:{len(extras)}")
            used = [sm["rows"][rid][str(x)] for x in v15_rows] + extras
            if any(u["quantity_tier"] == "category_assumption" for u in used): warns.append("v15_unsourced_density_assumption")
            if any(u.get("proxy") for u in used): warns.append("v15_proxy_food")
            if low_fill: warns.append(f"low_confidence_nutrient_fill:{low_fill}")
            rec.update(complete_29=c29, qc_pass=bool(c29 and ok), qc=q, per_portion_available=bool(c29 and ok and s), per_portion_ready=bool(c29 and ok and s and not review),
                       review=review, warnings=warns, diagnostics=dg, raw_ingredient_mass_g=rd(mass, 1),
                       raw_ingredient_total={k: (None if v is None else rd(v)) for k, v in tot.items()},
                       raw_ingredient_per_portion_min={k: (None if v is None or not s else rd(v / s["max"])) for k, v in tot.items()},
                       raw_ingredient_per_portion_max={k: (None if v is None or not s else rd(v / s["min"])) for k, v in tot.items()},
                       raw_ingredient_per100={k: (None if v is None else rd(v)) for k, v in per100.items()},
                       frying_oil=fry_listed or None, with_listed_frying_oil_per_portion_max_upper_bound=upper,
                       large_oil_sensitivity=oil_sens, cooked_per100=cooked, cooked_note=cooked_note, nutrient_fills=fills)
            if c29 and not ok: first["qc_fail:" + ",".join(k for k, v in q.items() if v is False)] += 1
            elif c29 and not s: first["no_servings"] += 1
            elif not c29: first["29_nutrients_missing"] += 1
        else:
            first["open_rows"] += 1
        rec["v16_rows_used"] = [n for n in v15_rows if str(n) in added.get(rid, {})]
        rec["v16_oil_review"] = reviewed.get(rid, {})
        rec["v19_rows_used"]=[n for n in v15_rows if str(n) in new19.get(rid,{})]
        rec["v20_rows_used"]=[n for n in v15_rows if str(n) in v20["rows"].get(rid,{})]
        rec["v19_allowed_overrides"] = allowed19.get(rid,{})
        rec["v19_oil_review"] = batch["oil_method_review"].get(rid,{})
        rec["v19_profile_overrides"] = batch["profile_overrides"].get(rid,{})
        rec["v19_scenario_rows"] = batch["scenario_rows"].get(rid,{})
        rec["complete_input_v15"] = bool(old15[rid]["complete_input_strict"] or old15[rid]["complete_input_with_flags"])
        if input_ok:
            rec["known_nutrient_count"] = sum(v is not None for v in tot.values())
            rec["unknown_nutrients"] = [k for k, v in tot.items() if v is None]
            rec["macro_values_known"] = all(tot[k] is not None for k in ("enerji_kcal","protein_g","yag_g","karbonhidrat_g"))
            rec["macro_only_candidate"] = rec["macro_values_known"] and not c29
            if rec["macro_only_candidate"]:
                rec["partial_qc"], rec["partial_qc_pass"] = partial_qc(tot, mass, maxp)
                rec["partial_ingredient_per100"] = {k: rd(v/mass*100) if v is not None else None for k,v in tot.items()}
                rec["partial_status"] = "research_only_missing_nutrients_not_zero"
        out.append(rec)
    # unity: unchanged strict recipes reproduce the audit's raw totals
    unity = 0
    for r in R:
        x = next(o for o in out if o["id"] == r["id"])
        if r["id"] in {k[0] for k in SWAPS} or r["id"] in SCEN or x["extra_components"] or any(k[0] == r["id"] for k in FRY_ROWS): continue
        if not x.get("raw_ingredient_total") or r["status"] != "raw_input_only": continue
        filled = {f["nutrient"] for f in x["nutrient_fills"]}
        for k in KEYS:
            if r["raw_totals"].get(k) is not None and k not in filled:
                assert abs(x["raw_ingredient_total"][k] - r["raw_totals"][k]) <= 1e-3 * max(1, abs(r["raw_totals"][k])), (r["id"], k); unity += 1
    # the 118 recipes V14 left with one unmatched food
    by = {x["id"]: x for x in out}
    single = []
    for rid, x in v14res.items():
        if x["complete_input_strict"] or x["complete_input_with_flags"] or len(x["open_rows"]) != 1: continue
        (row, o), = x["open_rows"].items()
        if not o["reason"].startswith("no_core_food_match"): continue
        y = by[rid]; complete = y["complete_input_strict"] or y["complete_input_with_flags"]
        row_now = sm["rows"].get(rid, {}).get(row)
        single.append(dict(id=rid, name=y["name"], row=int(row), v14_label=o["reason"].split(":", 1)[1],
                           v15_row=("matched:" + row_now["food_id"] + f" {row_now['g']} g") if row_now else sm["open_rows"].get(rid, {}).get(row, {}).get("reason"),
                           v15_complete_input=complete, v15_per_portion_available=bool(y.get("per_portion_available")),
                           v15_open_rows=[f'r{k}:{v["reason"]}' for k, v in y["open_rows"].items()]))
    single.sort(key=lambda z: (not z["v15_complete_input"], z["id"]))
    def count(pred): return sum(1 for x in out if pred(x))
    comp = lambda x: x["complete_input_strict"] or x["complete_input_with_flags"]
    metrics = dict(
        recipes=len(out),
        complete_input_v14=count(lambda x: x["complete_input_v14"]),
        complete_input_strict=count(lambda x: x["complete_input_strict"]),
        complete_input_with_allowed_flags=count(lambda x: x["complete_input_with_flags"]),
        complete_input_total=count(comp),
        newly_complete_vs_v14=count(lambda x: comp(x) and not x["complete_input_v14"]),
        no_longer_complete_vs_v14=count(lambda x: x["complete_input_v14"] and not comp(x)),
        complete_29=count(lambda x: x.get("complete_29")), qc_pass=count(lambda x: x.get("qc_pass")),
        per_portion_available=count(lambda x: x.get("per_portion_available")),
        per_portion_ready_no_review_flag=count(lambda x: x.get("per_portion_ready")),
        per_portion_available_no_unsourced_assumption=count(lambda x: x.get("per_portion_available") and "v15_unsourced_density_assumption" not in x["warnings"]),
        cooked_per100_sourced_and_unchanged=count(lambda x: x.get("cooked_per100")),
        frying_oil_separated=count(lambda x: x.get("frying_oil")),
        still_partial=count(lambda x: not comp(x)),
        single_gap_v14_recipes=len(single), single_gap_now_complete=sum(z["v15_complete_input"] for z in single),
        single_gap_now_per_portion=sum(z["v15_per_portion_available"] for z in single), release_approved=0)
    reasons = collections.Counter()
    for x in out:
        for v in x["open_rows"].values(): reasons[v.get("kind", "?")] += 1
    lost = [dict(id=x["id"], name=x["name"], open_rows={k: v["reason"] for k, v in x["open_rows"].items()}) for x in out if x["complete_input_v14"] and not comp(x)]
    metrics.update(complete_input_v15=count(lambda x: x["complete_input_v15"]),
                   newly_complete_vs_v15=count(lambda x: comp(x) and not x["complete_input_v15"]),
                   lost_vs_v15=count(lambda x: x["complete_input_v15"] and not comp(x)),
                   source_reference_rows_applied=sum(len(x["v16_rows_used"]) for x in out),
                   source_oil_recipes_reviewed=len(reviewed),
                   macro_only_candidates=count(lambda x: x.get("macro_only_candidate")),
                   macro_only_partial_qc_pass=count(lambda x: x.get("partial_qc_pass")),
                   macro_only_with_servings_and_partial_qc=count(lambda x: x.get("partial_qc_pass") and x["servings"]))
    assert metrics["lost_vs_v15"] == 0
    unaffected = [x for x in out if not x["v16_rows_used"] and not x["v16_oil_review"] and not x["v19_allowed_overrides"] and x["id"] not in changed19]
    for x in unaffected:
        assert x.get("raw_ingredient_total") == old15[x["id"]].get("raw_ingredient_total"), x["id"]
    retained_oil = [x for x in out if x["v16_oil_review"] and not x["v16_rows_used"] and x["id"] not in changed19 and all(o["kind"] != "frying_medium" for o in x["v16_oil_review"].values())]
    for x in retained_oil:
        assert x.get("raw_ingredient_total") == old15[x["id"]].get("raw_ingredient_total"), x["id"]
    metrics["unaffected_recipes_regression_checked"] = len(unaffected)
    metrics["retained_oil_recipes_regression_checked"] = len(retained_oil)
    assert metrics["source_reference_rows_applied"] == sum(len(rows) for rows in added.values())
    for x in out:
        if x.get("macro_only_candidate"):
            assert all(x["raw_ingredient_total"][k] is None and x["partial_ingredient_per100"][k] is None for k in x["unknown_nutrients"])
    metrics["complete_input_v16"] = sum(bool(x["complete_input_strict"] or x["complete_input_with_flags"]) for x in old16.values())
    metrics["newly_complete_vs_v16"] = count(lambda x: comp(x) and not comp(old16[x["id"]]))
    metrics["alias_rows_applied"] = sum(len(rows) for rows in aliases.values())
    assert all(comp(x) or not comp(old16[x["id"]]) for x in out)
    for x in out:
        if x["id"] not in aliases and x["id"] not in changed19:
            assert x.get("raw_ingredient_total") == old16[x["id"]].get("raw_ingredient_total"), x["id"]
    metrics["complete_input_v17"] = sum(bool(x["complete_input_strict"] or x["complete_input_with_flags"]) for x in old17.values())
    metrics["newly_complete_vs_v17"] = count(lambda x: comp(x) and not comp(old17[x["id"]]))
    metrics["bilingual_rows_applied"] = sum(len(rows) for rows in new18.values())
    assert all(comp(x) or not comp(old17[x["id"]]) for x in out)
    for x in out:
        if x["id"] not in new18 and x["id"] not in changed19:
            assert x.get("raw_ingredient_total") == old17[x["id"]].get("raw_ingredient_total"), x["id"]
    metrics["complete_input_v18"] = sum(bool(x["complete_input_strict"] or x["complete_input_with_flags"]) for x in old18.values())
    metrics["newly_complete_vs_v18"] = count(lambda x: comp(x) and not comp(old18[x["id"]]))
    metrics["v19_rows_applied"] = sum(len(x["v19_rows_used"]) for x in out)
    metrics["v19_allowed_rows"] = sum(len(rows) for rows in allowed19.values())
    assert metrics["v19_rows_applied"] == sum(len(rows) for rows in new19.values())
    assert all(comp(x) or not comp(old18[x["id"]]) for x in out)
    for x in out:
        if x["id"] not in changed19:
            assert x.get("raw_ingredient_total") == old18[x["id"]].get("raw_ingredient_total"), x["id"]
    metrics["complete_input_v19"]=sum(bool(x["complete_input_strict"] or x["complete_input_with_flags"]) for x in old19.values())
    metrics["newly_complete_vs_v19"]=count(lambda x: comp(x) and not comp(old19[x["id"]]))
    metrics["v20_rows_applied"]=sum(len(x["v20_rows_used"]) for x in out)
    metrics["v20_allowed_rows"]=sum(len(rs) for rs in v20["allowed_overrides"].values())
    assert metrics["v20_rows_applied"]==sum(len(rs) for rs in v20["rows"].values())
    assert all(comp(x) or not comp(old19[x["id"]]) for x in out)
    for x in out:
        if x["id"] not in set(v20["rows"])|set(v20["allowed_overrides"])|set(v21["rows"])|set(v21["allowed_overrides"]):
            assert x.get("raw_ingredient_total")==old19[x["id"]].get("raw_ingredient_total"),x["id"]
    metrics["complete_input_v20"]=sum(comp(x) for x in old20.values())
    metrics["newly_complete_vs_v20"]=count(lambda x: comp(x) and not comp(old20[x["id"]]))
    metrics["v21_rows_applied"]=sum(len(rs) for rs in v21["rows"].values())
    metrics["v21_allowed_rows"]=sum(len(rs) for rs in v21["allowed_overrides"].values())
    assert all(comp(x) or not comp(old20[x["id"]]) for x in out)
    for x in out:
        if x["id"] not in set(v21["rows"])|set(v21["allowed_overrides"]):
            assert x.get("raw_ingredient_total")==old20[x["id"]].get("raw_ingredient_total"),x["id"]
        x["v21_rows_used"]=sorted(int(n) for n in v21["rows"].get(x["id"],{}))
    summary = dict(version=21, release_approved=False, policy=__doc__.strip(), metrics=metrics, v14_metrics=v14sum["metrics"],
                   not_available_first_reason=dict(first), diagnostics=dict(diag), unity_values_checked=unity,
                   hard_open_row_kinds=dict(reasons), standard_measure_layer=sm["metrics"],
                   recipes_no_longer_complete_vs_v14=lost, single_gap_priority=single)
    (HERE / "portion_v21_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "portion_v21_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    with (HERE / "portion_v21_results.csv").open("w", encoding="utf-8", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(["id", "name", "complete_input", "allowed_open_rows", "complete_29", "qc_pass", "servings_min", "servings_max", "v15_rows", "second_components",
                    "frying_oil_separated", "warnings", "diagnostics"] + [f"raw_ingredients_portion_max_{k}" for k in KEYS])
        for x in out:
            ci = "strict" if x["complete_input_strict"] else ("with_allowed_flags" if x["complete_input_with_flags"] else "partial")
            s = x["servings"] or {}
            w.writerow([x["id"], x["name"], ci, len(x["allowed_open_rows"]), x.get("complete_29"), x.get("qc_pass"), s.get("min"), s.get("max"),
                        len(x["v15_rows_used"]), len(x["extra_components"]), bool(x.get("frying_oil")), ";".join(x.get("warnings", [])), ";".join(x.get("diagnostics", []))]
                       + [(x.get("raw_ingredient_per_portion_max") or {}).get(k) for k in KEYS])
    print(json.dumps(metrics, indent=1)); print(json.dumps(first, indent=1)); print(dict(diag)); print("unity", unity, "lost", len(lost))

if __name__ == "__main__":
    main()
