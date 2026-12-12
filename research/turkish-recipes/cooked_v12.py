"""V12 (research only): cooked nutrient values for the 154 recipes with complete raw inputs.

Steps: rebuild the V11 research base -> add V12 sourced micronutrient fills at row level ->
apply USDA Release 6 retention per ingredient row (EuroFIR: retention at ingredient level,
yield at recipe level) -> per portion and per 100 g -> QC -> release levels.
The core CSV is never written. release_approved stays False for every recipe.
Run: python3 cooked_v12.py [--test]
"""
import csv, json, sys, collections, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import integrated_handoff_audit as ia

FDC = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
BLS = "https://blsdb.de/ (BLS 4.0, code {})"
# Each fill: value per 100 g of the TARGET food as the target is defined in the core CSV.
# Moisture scaling: donor value x (100 - target water) / (100 - donor water) (same dry matter basis).
FILLS = {
 "USDA_SR:172239": {"vit_e_mg": dict(value=1.14, conf="low", source="Matvaretabellen 2024, 'Mint, dried': 1 mg alpha-TE, marked imputed/estimated, water 22 g; scaled to target water 11.3 g",
     url="https://www.matvaretabellen.no/en/mint-dried/", why="dried spearmint; the only located value is itself an estimate and earlier checks found conflicting values")},
 "BLS_4_0:H750100": {
   "tekli_doymamis_g": dict(value=0.302, conf="medium", source="USDA SR Legacy 175205 broad beans mature raw 0.303 g, water 10.98 g; scaled to water 11.4 g", url=FDC.format(175205), why="same food (dry fava bean), other database"),
   "vit_k_ug": dict(value=8.96, conf="medium", source="USDA SR Legacy 175205 broad beans mature raw 9.0 ug, water 10.98 g; scaled to water 11.4 g", url=FDC.format(175205), why="same food (dry fava bean), other database")},
 "BLS_4_0:Q901000": {"vit_k_ug": dict(value=0.0, conf="medium", source="USDA SR Legacy 170189 tahini from roasted kernels reports 0.0 ug", url=FDC.format(170189), why="same food, other database")},
 "BLS_4_0:U886100": {
   "vit_c_mg": dict(value=0.0, conf="medium", source="USDA SR Legacy 174311 lamb leg raw reports 0.0 mg", url=FDC.format(174311), why="raw lamb/mutton leg"),
   "vit_k_ug": dict(value=3.56, conf="medium", source="USDA SR Legacy 174312 lamb leg roasted 4.2 ug, water 57.48 g; scaled to raw target water 64.0 g", url=FDC.format(174312), why="no raw value; roasted value moved to raw dry matter (vit K treated as heat-stable for this scaling)")},
 "BLS_4_0:U291100": {"vit_k_ug": dict(value=1.24, conf="medium", source="USDA SR Legacy 168694 beef round raw 1.5 ug, water 65.44 g; scaled to water 71.4 g", url=FDC.format(168694), why="beef cut proxy (round for hind shank)")},
 "RES_V10:YEAST_FRESH": {"vit_k_ug": dict(value=0.12, conf="medium", source="BLS 4.0 R458000 baker's yeast dried 0.4 ug, water 5.08 g; scaled to water 72 g", url=BLS.format("R458000"), why="same organism, dried form moved to fresh dry matter")},
 "RES_V11:CHESTNUT_DRIED_IN_SHELL": {
   "seker_g": dict(value=23.31, conf="medium", source="BLS 4.0 H230100 sweet chestnut 13.9 g, water 44.87 g; scaled to water 7.56 g", url=BLS.format("H230100"), why="fresh chestnut moved to dried dry matter"),
   "vit_e_mg": dict(value=0.838, conf="medium", source="BLS 4.0 H230100 sweet chestnut 0.5 mg, water 44.87 g; scaled to water 7.56 g", url=BLS.format("H230100"), why="fresh chestnut moved to dried dry matter"),
   "vit_k_ug": dict(value=12.11, conf="medium", source="USDA SR Legacy 170190 european chestnut roasted 7.8 ug, water 40.48 g; scaled to water 7.56 g", url=FDC.format(170190), why="roasted chestnut moved to dried dry matter")},
}
NOT_FILLED = {
 "BLS_4_0:U981700": ("vit_d_ug, vit_e_mg, vit_k_ug", "canned basic stock: no donor with these vitamins found"),
 "RES_V10:BAKING_POWDER_TR": ("tekli_doymamis_g, tiamin_mg, riboflavin_mg, niasin_mg, vit_b6_mg, vit_c_mg, vit_e_mg, vit_k_ug", "USDA leavening rows are not in the core CSV and the USDA API host is not reachable from this session"),
 "BLS_4_0:G431100": ("vit_e_mg", "BLS and USDA fennel values differ about tenfold; no value chosen"),
 "BLS_4_0:G730100": ("vit_k_ug", "fresh broad bean donors differ about sixfold; no value chosen"),
 "USDA_SR:169393": ("seker_g", "raw-leaf donor (USDA 168575, 6.3 g scaled to 5.64 g) is above the canned leaf's available carbohydrate (1.81 g), so it failed the sugar <= carbohydrate check; brining leaches sugar. Upper bound only: 1.81 g"),
}

RET = ia.read("retention_factors_v12.json"); MC = ia.read("method_classes_v12.json")
KEYS = ['enerji_kcal','su_g','protein_g','yag_g','doymus_yag_g','tekli_doymamis_g','coklu_doymamis_g','kolesterol_mg','karbonhidrat_g','seker_g','lif_g','sodyum_mg','potasyum_mg','kalsiyum_mg','magnezyum_mg','fosfor_mg','demir_mg','cinko_mg','vit_a_ug_rae','vit_d_ug','vit_e_mg','vit_k_ug','vit_c_mg','tiamin_mg','riboflavin_mg','niasin_mg','vit_b6_mg','vit_b12_ug','folat_ug_dfe']
KMAP = dict(RET["nutrient_keys"]); G = RET["groups"]; M = RET["method_map"]; F = RET["factors"]
SCENARIO_LAYERS = {"assumed_spoon", "documented_alternative", "t9_alternative", "t9_proxy", "t10_cheese", "t11_alternative"}

def code_for(group, cond):
    if group in ("none", "precooked") or cond == "raw": return None, False
    c = M[group].get(cond)
    if c is None: return "MISSING", False
    return c.rstrip("a"), c.endswith("a")

def layers():
    r = ia.read
    f = r("handoff_formula_layers.json"); t9 = r("gap_resolution_v9.json")["tiers"]; t10 = r("gap_resolution_v10.json")["tiers"]; T = r("gap_resolution_v11.json")["tiers"]
    return [("v7", r("handoff_v7_rows.json")), ("v8", r("reference_portions_v8.json")["rows"]), ("existing_rule_and_food", f["existing_rule_and_food"]),
            ("assumed_spoon", f["assumed_spoon"]), ("documented_alternative", f["documented_alternative"]), ("t9_strict", t9["strict"]),
            ("t9_alternative", t9["alternative"]), ("t9_proxy", t9["proxy"]), ("t10_paste", t10["paste"]), ("t10_cheese", t10["cheese"]),
            ("t11_reference", T["reference"]), ("t11_cited_by_audit09", T["cited_by_audit09"]), ("t11_alternative", T["alternative"])]

def base_results():
    L = layers(); base = ia.combine(*[x for _, x in L])
    p10 = ia.read("supplementary_profiles_v10.json"); p11 = ia.read("supplementary_profiles_v11.json")
    sw = {p["replaces"]: k for k, p in p10["profiles"].items() if p.get("replaces")}
    ex = {"rows": [p["row"] for p in list(p10["profiles"].values()) + list(p11["profiles"].values())], "swaps": sw, "unblock": list(sw), "literature": p10["literature"]}
    prov = {}
    for name, layer in L:
        for rid, rows in layer.items():
            for row, spec in rows.items(): prov[(rid, int(row))] = (name, spec)
    for rid, rows in ia.read("quantity_recovery_v6.json")["rows"].items():
        for row, spec in rows.items(): prov.setdefault((rid, int(row)), ("v6", spec))
    return ia.simulate(base, ex), prov

def num(x): return None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)

def cook(r, cls, prov, recipe_rows, unity=False):
    flags = collections.Counter(); fills = []; trace = []
    tot = {k: 0.0 for k in KEYS}; raw = {k: 0.0 for k in KEYS}; mass = 0.0; missing = set()
    for t in r["row_trace"]:
        g = t["g"]; fid = t["food_id"]; p = dict(t["per100"]); mass += g
        for k, spec in FILLS.get(fid, {}).items():
            if p.get(k) is None:
                p[k] = spec["value"]; fills.append(dict(row=t["row"], food_id=fid, nutrient=k, **spec))
                if spec["conf"] == "low": flags["low_confidence_fill"] += 1
        if fid not in G: raise SystemExit(f"no retention group for {fid} ({r['id']} row {t['row']})")
        grp = G[fid]; cond = cls["rows"].get(str(t["row"]), cls["groups"].get(grp, cls["default"]))
        code, analog = code_for(grp, cond)
        if code == "MISSING": raise SystemExit(f"MISSING retention map {grp}/{cond} in {r['id']} row {t['row']}")
        fac = F[code]["values"] if code else {}
        if analog: flags["analog_retention_code"] += 1
        tier, spec = prov.get((r["id"], t["row"]), ("source_recipe", recipe_rows[t["row"]]))
        if tier in SCENARIO_LAYERS: flags["scenario_tier_row"] += 1
        if spec.get("proxy"): flags["food_identity_proxy"] += 1
        for k in KEYS:
            v = p.get(k)
            if v is None: missing.add(k); continue
            rf = 1.0 if unity or code is None or k not in KMAP else fac[KMAP[k]] / 100
            tot[k] += v * g / 100 * rf; raw[k] += v * g / 100
        trace.append(dict(row=t["row"], food_id=fid, g=g, group=grp, cond=cond, code=code, analog=analog, tier=tier))
    for k in missing: tot[k] = raw[k] = None
    return tot, raw, mass, flags, fills, trace

def qc(tot, per100):
    res = {}
    if any(v is None for v in tot.values()):
        return {"all_29_present": False}, False
    res["all_29_present"] = True
    res["non_negative"] = all(v >= 0 for v in tot.values())
    P, Fa, C, Fi, E = tot["protein_g"], tot["yag_g"], tot["karbonhidrat_g"], tot["lif_g"], tot["enerji_kcal"]
    a = 4*P + 9*Fa + 4*C; b = a + 2*Fi
    res["atwater_ratio"] = round(E / a, 3) if a else None
    res["atwater_ratio_with_fibre"] = round(E / b, 3) if b else None
    res["atwater_ok"] = any(x is not None and 0.9 <= x <= 1.1 for x in (res["atwater_ratio"], res["atwater_ratio_with_fibre"]))
    res["sugar_le_cho"] = tot["seker_g"] <= C * 1.02 + 1e-9
    res["fatty_acids_le_fat"] = tot["doymus_yag_g"] + tot["tekli_doymamis_g"] + tot["coklu_doymamis_g"] <= Fa * 1.02 + 1e-9
    res["energy_density_ok"] = 0 < per100["enerji_kcal"] <= 900
    res["water_le_100"] = per100["su_g"] <= 100.0001
    ok = all(v for k, v in res.items() if k.endswith("_ok") or k in ("non_negative", "sugar_le_cho", "fatty_acids_le_fat", "water_le_100", "all_29_present"))
    return res, ok

def rd(x, n=4): return None if x is None else round(x, n)

def main(test=False):
    R, prov = base_results()
    recipes = {}
    for fp in sorted(HERE.glob("recipes_*.json")):
        for rec in json.loads(fp.read_text(encoding="utf-8")): recipes[rec["id"]] = rec
    full = [r for r in R if r["status"] == "raw_input_only"]
    assert len(full) == 154 and set(MC["recipes"]) == {r["id"] for r in full}
    # food-level checks for fills
    foods = {}
    for r in full:
        for t in r["row_trace"]: foods[t["food_id"]] = t["per100"]
    for fid, m in FILLS.items():
        assert fid in foods, fid
        for k, s in m.items():
            assert foods[fid][k] is None, (fid, k)
            assert s["value"] >= 0 and s["url"].startswith("https://")
            if k == "seker_g": assert s["value"] <= foods[fid]["karbonhidrat_g"], (fid, s)
            if k == "tekli_doymamis_g":
                assert foods[fid]["doymus_yag_g"] + s["value"] + foods[fid]["coklu_doymamis_g"] <= foods[fid]["yag_g"], fid
    out = []; zero_check = 0
    for r in full:
        cls = MC["recipes"][r["id"]]; rows = {x["row"]: x for x in recipes[r["id"]]["rows"]}
        # test: with all factors = 1 and no fills, totals equal the base raw_totals
        tot1, raw1, _, _, _, _ = cook(r, cls, prov, rows, unity=True)
        for k in KEYS:
            if r["raw_totals"][k] is not None:
                assert abs(tot1[k] - r["raw_totals"][k]) <= 1e-6 * max(1, abs(r["raw_totals"][k])), (r["id"], k)
                assert abs(raw1[k] - r["raw_totals"][k]) <= 1e-6 * max(1, abs(r["raw_totals"][k])), (r["id"], k)
                zero_check += 1
        tot, raw, mass, flags, fills, trace = cook(r, cls, prov, rows)
        y = MC["yields"].get(r["id"])
        complete29 = all(v is not None for v in tot.values())
        if y:
            cooked_mass = mass * y["d"]; basis = "sourced_yield_analog" if y.get("analog") else "sourced_yield"
            per = dict(tot)
            if per["su_g"] is not None: per["su_g"] = max(0.0, per["su_g"] - (mass - cooked_mass))
        else:
            cooked_mass = mass; per = dict(tot)
            conds = {t["cond"] for t in trace}
            basis = "raw_mass_direction_unknown" if conds & {"boil_drained", "boil_drained_little", "pilaf"} or "pasta_water_assumed_drained" in cls["warnings"] else "raw_mass_lower_bound"
        per100 = {k: (None if v is None else v / cooked_mass * 100) for k, v in per.items()}
        q, qok = qc(per, per100) if complete29 else ({"all_29_present": False}, False)
        blockers = list(cls["blockers"]); cooked = complete29 and not blockers
        s = r["servings"]
        if isinstance(s, int): s = {"min": s, "max": s}
        ready_salt = cooked and qok and cls["confidence"] == "meb_page_read" and bool(s) and not flags["scenario_tier_row"] and not flags["low_confidence_fill"]
        big = bool(s) and complete29 and per["enerji_kcal"] / s["min"] > 1000
        ready_salt = ready_salt and not big
        ready = ready_salt and not r["salt_notice"]
        warns = list(cls["warnings"]) + [f"{k}:{v}" for k, v in flags.items()]
        if r["salt_notice"]: warns.append("unquantified_salt_not_in_totals")
        if r["removed_before_serving"]: warns.append("whole_spice_removed_before_serving")
        if r["estimated_nutrient_fields"]: warns.append(f"earlier_estimated_fields:{len(r['estimated_nutrient_fields'])}")
        warns.append("vit_D_E_K_no_retention_factor_upper_bound")
        if big: warns.append("portion_energy_over_1000_kcal_check_serving_count")
        out.append(dict(id=r["id"], name=recipes[r["id"]]["name"], source_url=recipes[r["id"]]["source"].get("url"), method_confidence=cls["confidence"],
            method_default=cls["default"], complete_29=complete29, cooked_computed=cooked, qc_pass=bool(cooked and qok), ready_with_salt_note=ready_salt,
            ready=ready, ready_per100=ready and basis.startswith("sourced_yield"), blockers=blockers, warnings=warns, salt_notice=r["salt_notice"],
            servings=s, raw_mass_g=rd(mass, 1), cooked_mass_g=rd(cooked_mass, 1), per100_basis=basis, qc=q, v12_fills=fills, rows=trace,
            retained_total={k: rd(v) for k, v in tot.items()}, raw_total={k: rd(v) for k, v in raw.items()},
            per100={k: rd(v) for k, v in per100.items()},
            per_portion_min={k: (None if v is None or not s else rd(v / s["max"])) for k, v in per.items()},
            per_portion_max={k: (None if v is None or not s else rd(v / s["min"])) for k, v in per.items()}))
    return out, zero_check

def write(out, zero_check):
    m = collections.OrderedDict()
    m["complete_input"] = len(out)
    m["complete_29_before_v12"] = sum(all(t is not None for t in x["raw_total"].values()) and not x["v12_fills"] for x in out)
    m["complete_29"] = sum(x["complete_29"] for x in out)
    m["cooked_computed"] = sum(x["cooked_computed"] for x in out)
    m["qc_pass"] = sum(x["qc_pass"] for x in out)
    m["ready_with_salt_note"] = sum(x["ready_with_salt_note"] for x in out)
    m["ready"] = sum(x["ready"] for x in out)
    m["ready_per100_sourced_yield"] = sum(x["ready_per100"] for x in out)
    why = collections.Counter()
    for x in out:
        if not x["complete_29"]: why["29_besin_eksik"] += 1; continue
        if x["blockers"]: why["pisirme_bilgisi_eksik(blocker)"] += 1; continue
        if not x["qc_pass"]: why["kalite_kontrol"] += 1; continue
        if x["method_confidence"] != "meb_page_read": why["yontem_isimden_tahmin(TEZ)"] += 1; continue
        if not x["servings"]: why["porsiyon_yok"] += 1; continue
        if any(w.startswith("scenario_tier_row") for w in x["warnings"]): why["senaryo_satiri"] += 1; continue
        if any(w.startswith("portion_energy_over_1000") for w in x["warnings"]): why["porsiyon_enerjisi_1000_ustu(porsiyon_sayisi_supheli)"] += 1; continue
        if any(w.startswith("low_confidence_fill") for w in x["warnings"]): why["dusuk_guvenli_dolgu"] += 1; continue
        if x["salt_notice"]: why["olculmemis_tuz"] += 1
    summary = {"version": 12, "release_approved": False, "metrics": m, "not_ready_first_reason": dict(why),
        "per100_basis": dict(collections.Counter(x["per100_basis"] for x in out)),
        "qc_failures": {x["id"]: {k: v for k, v in x["qc"].items() if v is False} for x in out if x["cooked_computed"] and not x["qc_pass"]},
        "fills": {f: {k: {kk: vv for kk, vv in s.items()} for k, s in m2.items()} for f, m2 in FILLS.items()},
        "not_filled": {f: {"nutrients": a, "why": b} for f, (a, b) in NOT_FILLED.items()},
        "tests": {"unity_factor_equals_base_raw_totals_values_checked": zero_check},
        "notes": ["Retention: USDA Release 6 per ingredient row (retention_factors_v12.json); D, E, K and macronutrients have no factor and are carried raw.",
                  "per100 without a sourced yield uses raw ingredient mass: 'raw_mass_lower_bound' when nothing gains water from outside the list (evaporation would raise concentration), 'raw_mass_direction_unknown' when drained boiling water or pilaf absorption is involved.",
                  "Unquantified salt and spices are not in the totals; their rows are listed in the recipe warnings.",
                  "Portion values: min uses the largest stated serving count, max the smallest."]}
    (HERE / "cooked_v12_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "cooked_v12_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(HERE / "cooked_v12_results.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(["id", "name", "complete_29", "cooked_computed", "qc_pass", "ready", "ready_with_salt_note", "method_confidence", "per100_basis", "servings", "blockers", "warnings"]
                   + [f"per100_{k}" for k in KEYS] + [f"portion_min_{k}" for k in KEYS] + [f"portion_max_{k}" for k in KEYS])
        for x in out:
            s = x["servings"]
            w.writerow([x["id"], x["name"], x["complete_29"], x["cooked_computed"], x["qc_pass"], x["ready"], x["ready_with_salt_note"], x["method_confidence"], x["per100_basis"],
                        "" if not s else f'{s["min"]}-{s["max"]}', ";".join(x["blockers"]), ";".join(x["warnings"])]
                       + [x["per100"][k] for k in KEYS] + [x["per_portion_min"][k] for k in KEYS] + [x["per_portion_max"][k] for k in KEYS])
    cmp = ["enerji_kcal", "protein_g", "yag_g", "karbonhidrat_g", "lif_g", "sodyum_mg", "demir_mg", "kalsiyum_mg"]
    with open(HERE / "turkomp_compare_template_v12.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(["id", "name", "per100_basis"] + [f"bizim_{k}" for k in cmp] + ["turkomp_yemek_kodu", "turkomp_yemek_adi"] + [f"turkomp_{k}" for k in cmp] + ["fark_aciklamasi"])
        for x in out:
            if x["cooked_computed"]:
                w.writerow([x["id"], x["name"], x["per100_basis"]] + [x["per100"][k] for k in cmp] + [""] * (2 + len(cmp)) + [""])
    return summary

if __name__ == "__main__":
    out, zc = main()
    s = write(out, zc)
    print(json.dumps({k: s[k] for k in ("metrics", "not_ready_first_reason", "per100_basis", "tests")}, ensure_ascii=False, indent=1))
    print("qc failures:", json.dumps(s["qc_failures"], ensure_ascii=False))
