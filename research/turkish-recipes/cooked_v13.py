"""V13 (research only): cooked values with source-checked methods, oil tiers, trout swap and cooking yields.

Builds on cooked_v12.py (same base, same V12 fills, same USDA Release 6 retention) and adds:
- method classes from method_classes_v13.json (build_v13.py), with a change log;
- row swap: TEZ656367-001/002/003 trout BLS T422100 -> USDA SR 175153 (BLS fatty acids add up to more than its fat);
- scenario rows (MEB2-259 butter, MEB3-147 oil), always flagged, never 'ready';
- cooking yields (Bognár 2002) at recipe or ingredient level; otherwise per 100 g is a raw-mass proxy;
- mass-balance and micronutrient checks on every recipe.
The core CSV is never written. release_approved stays False. Run: python3 cooked_v13.py
"""
import csv, json, sys, collections, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import integrated_handoff_audit as ia
import cooked_v12 as v12
from cooked_v12 import KEYS, KMAP, F, FILLS, NOT_FILLED, SCENARIO_LAYERS, code_for, rd

MC = ia.read("method_classes_v13.json")
G = dict(v12.G); G["USDA_SR:175153"] = "fish_lean"
WATER = "BLS_4_0:N110000"
OK_CONF = {"meb_page_read", "thesis_appendix_checked_external"}
SOURCED = {"yield_recipe_direct", "yield_recipe_analog", "yield_ingredient_analog"}

def core_row(fid):
    src, cid = fid.split(":", 1)
    with open(HERE / "../../veri/besin_veri/cikti/temel_besinler.csv", encoding="utf-8-sig") as fp:
        for row in csv.DictReader(fp):
            if row["kaynak"] == src and row["kaynak_id"] == cid:
                return {k: (None if row[k] in ("", None) else float(row[k])) for k in KEYS}, row["ad_en"]
    raise SystemExit(f"{fid} not in core CSV")

TROUT_NEW, TROUT_NAME = core_row("USDA_SR:175153")
SWAPS = {(f"TEZ656367-{n}", 1): dict(old="BLS_4_0:T422100", new="USDA_SR:175153", per100=TROUT_NEW,
          why="BLS T422100 trout: saturated + mono + poly fatty acids (8.19 g) exceed total fat (7.63 g); USDA SR 175153 trout, mixed species, raw has all 29 values and its fatty acids (5.90 g) stay under its fat (6.61 g)",
          url="https://fdc.nal.usda.gov/food-details/175153/nutrients", alternative="USDA SR 173717 rainbow trout, farmed, raw (fat 6.18 g)")
         for n in ("001", "002", "003")}
CONFIRMED_4 = {"MEB1-193", "MEB2-067", "MEB2-201", "MEB2-203", "MEB2-221", "MEB2-263"}
UL = {"vit_a_ug_rae": 3000, "vit_d_ug": 100, "demir_mg": 45, "cinko_mg": 40, "kalsiyum_mg": 2500, "sodyum_mg": 2300}

def cook(r, cls, prov, recipe_rows, unity=False, g_over=None):
    flags = collections.Counter(); fills = []; trace = []
    tot = {k: 0.0 for k in KEYS}; raw = {k: 0.0 for k in KEYS}; mass = 0.0; missing = set(); maxp = {k: 0.0 for k in KEYS}
    scen = {} if unity else MC.get("scenario_rows", {}).get(r["id"], {})
    for t in r["row_trace"]:
        g = t["g"]; fid = t["food_id"]; p = dict(t["per100"]); swap = None
        if not unity:
            sw = SWAPS.get((r["id"], t["row"]))
            if sw:
                assert fid == sw["old"], (r["id"], fid); fid = sw["new"]; p = dict(sw["per100"]); swap = sw["new"]; flags["v13_food_swap"] += 1
            s = scen.get(str(t["row"]))
            if s:
                assert abs(g - s["from_g"]) < 0.01, (r["id"], g); g = (g_over or {}).get(t["row"], s["g"]); flags["v13_scenario_row"] += 1
                if s["conf"] == "low": flags["low_confidence_scenario"] += 1
            for k, spec in FILLS.get(fid, {}).items():
                if p.get(k) is None:
                    p[k] = spec["value"]; fills.append(dict(row=t["row"], food_id=fid, nutrient=k, **spec))
                    if spec["conf"] == "low": flags["low_confidence_fill"] += 1
        mass += g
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
            maxp[k] = max(maxp[k], v)
            rf = 1.0 if unity or code is None or k not in KMAP else fac[KMAP[k]] / 100
            tot[k] += v * g / 100 * rf; raw[k] += v * g / 100
        trace.append(dict(row=t["row"], food_id=fid, g=rd(g, 2), group=grp, cond=cond, code=code, analog=analog, tier=tier, swapped_in=swap,
                          water_g=None if p.get("su_g") is None else p["su_g"] * g / 100))
    for k in missing: tot[k] = raw[k] = None
    return tot, raw, mass, flags, fills, trace, maxp

def cooked_mass(y, trace, mass, cls):
    """Returns (cooked mass, basis, note) or (None, None, reason) when the yield is rejected."""
    if not y: return None, None, None
    raw_rows = {t["row"] for t in trace if t["cond"] == "raw"}
    if y["mode"] == "recipe":
        fry = set(y.get("fry_fat_rows", []))
        U = sum(t["g"] for t in trace if t["row"] not in raw_rows and t["row"] not in fry and (y.get("water_in_U") or t["food_id"] != WATER))
        cm = y["d"] * U + sum(t["g"] for t in trace if t["row"] in raw_rows)
        basis = {"direct": "yield_recipe_direct", "analog": "yield_recipe_analog"}.get(y["match"], "yield_recipe_analog_weak")
        drained = any(t["cond"] in ("boil_drained", "boil_drained_little") for t in trace)
        if not drained and cm > mass + 1e-6:
            return None, None, f"rejected: d x U = {cm:.1f} g is more than all listed ingredients and water ({mass:.1f} g)"
        return cm, basis, f"d={y['d']} x U={U:.1f} g + served-raw rows"
    cm = 0.0; assumed = False
    for t in trace:
        rr = y["rows"].get(str(t["row"]))
        if rr: cm += rr["d"] * t["g"]
        elif t["row"] in y.get("drained_rows", []): continue
        else:
            cm += t["g"]
            if t["cond"] != "raw" and G[t["food_id"]] != "none" and t["g"] > 0: assumed = True
    return cm, ("yield_ingredient_with_assumption" if assumed else "yield_ingredient_analog"), "row-level yield"

def qc13(tot, raw, per100, mass, maxp):
    if any(v is None for v in tot.values()): return {"all_29_present": False}, False
    q, ok = v12.qc(tot, per100)
    q["retention_le_raw"] = all(tot[k] <= raw[k] + 1e-9 for k in KEYS if k != "su_g")
    q["mixture_within_ingredient_range"] = all(raw[k] / mass * 100 <= maxp[k] + 1e-6 for k in KEYS)
    s = sum(per100[k] for k in ("protein_g", "yag_g", "karbonhidrat_g", "lif_g", "su_g"))
    q["mass_balance_g_per_100g"] = round(s, 2); q["mass_balance_ok"] = s <= 103
    q["water_ge_0"] = per100["su_g"] >= 0
    return q, ok and q["retention_le_raw"] and q["mixture_within_ingredient_range"] and q["mass_balance_ok"] and q["water_ge_0"]

def main():
    R, prov = v12.base_results()
    recipes = {}
    for fp in sorted(HERE.glob("recipes_*.json")):
        for rec in json.loads(fp.read_text(encoding="utf-8")): recipes[rec["id"]] = rec
    full = [r for r in R if r["status"] == "raw_input_only"]
    assert len(full) == 154 and set(MC["recipes"]) == {r["id"] for r in full}
    assert all(G.get(t["food_id"]) for r in full for t in r["row_trace"])
    out = []; unity_checked = 0; rejected = {}
    for r in full:
        cls = MC["recipes"][r["id"]]; rows = {x["row"]: x for x in recipes[r["id"]]["rows"]}
        t1, r1, *_ = cook(r, cls, prov, rows, unity=True)
        for k in KEYS:
            if r["raw_totals"][k] is not None:
                for v in (t1[k], r1[k]): assert abs(v - r["raw_totals"][k]) <= 1e-6 * max(1, abs(r["raw_totals"][k])), (r["id"], k)
                unity_checked += 1
        tot, raw, mass, flags, fills, trace, maxp = cook(r, cls, prov, rows)
        complete29 = all(v is not None for v in tot.values())
        y = MC["yields"].get(r["id"]); cm, basis, ynote = cooked_mass(y, trace, mass, cls)
        per = dict(tot)
        if cm is not None and per["su_g"] is not None:
            per["su_g"] = per["su_g"] - (mass - cm)
            if per["su_g"] < 0: cm, basis, ynote, per["su_g"] = None, None, f"rejected: cooked water would be {per['su_g']:.1f} g", tot["su_g"]
        if y and cm is None: rejected[r["id"]] = ynote
        if cm is None:
            cm = mass; basis = "raw_mass_proxy"
        per100 = {k: (None if v is None else v / cm * 100) for k, v in per.items()}
        q, qok = qc13(per, raw, per100, mass, maxp) if complete29 else ({"all_29_present": False}, False)
        blockers = list(cls["blockers"]); cooked = complete29 and not blockers
        s = r["servings"]
        if isinstance(s, int): s = {"min": s, "max": s}
        scen = flags["scenario_tier_row"] or flags["v13_scenario_row"]
        conflict = any(w.startswith("serving_size_conflict") for w in cls["warnings"])
        ready_salt = cooked and qok and cls["confidence"] in OK_CONF and bool(s) and not scen and not flags["low_confidence_fill"] and not conflict
        ready = ready_salt and not r["salt_notice"]
        warns = list(cls["warnings"]) + [f"{k}:{v}" for k, v in flags.items()]
        if r["salt_notice"]: warns.append("unquantified_salt_not_in_totals")
        if r["removed_before_serving"]: warns.append("whole_spice_removed_before_serving")
        if r["estimated_nutrient_fields"]: warns.append(f"earlier_estimated_fields:{len(r['estimated_nutrient_fields'])}")
        warns.append("vit_D_E_K_no_retention_factor_carried_raw_uncertain")
        diag = []
        if s and complete29:
            if per["enerji_kcal"] / s["min"] > 1000: diag.append("portion_energy_over_1000_kcal_servings_confirmed_by_page_check" if r["id"] in CONFIRMED_4 else "portion_energy_over_1000_kcal_check_servings")
            diag += [f"portion_{k}_over_{v}" for k, v in UL.items() if per[k] / s["min"] > v]
        alts = {}
        for row_s, spec in MC.get("scenario_rows", {}).get(r["id"], {}).items():
            for name, g in spec.get("alternatives", {}).items():
                at, _, am, *_ = cook(r, cls, prov, rows, g_over={int(row_s): g})
                alts[name] = {"basis": "raw_mass_proxy", "row": int(row_s), "g": g, "per100": {k: (None if v is None else rd(v / am * 100)) for k, v in at.items()}}
        out.append(dict(id=r["id"], name=recipes[r["id"]]["name"], source_url=recipes[r["id"]]["source"].get("url"), method_confidence=cls["confidence"],
            method_default=cls["default"], method_source=cls.get("method_source"), complete_29=complete29, cooked_computed=cooked, qc_pass=bool(cooked and qok),
            ready_with_salt_note=ready_salt, ready=ready, per100_sourced_yield=bool(cooked and basis in SOURCED), ready_per100=ready and basis in SOURCED,
            blockers=blockers, warnings=warns, diagnostics=diag, salt_notice=r["salt_notice"], servings=s, raw_mass_g=rd(mass, 1), cooked_mass_g=rd(cm, 1),
            per100_basis=basis, yield_spec=dict(y, note=ynote) if y else None, qc=q, v12_fills=fills, rows=trace,
            retained_total={k: rd(v) for k, v in tot.items()}, raw_total={k: rd(v) for k, v in raw.items()}, per100={k: rd(v) for k, v in per100.items()},
            per_portion_min={k: (None if v is None or not s else rd(v / s["max"])) for k, v in per.items()},
            per_portion_max={k: (None if v is None or not s else rd(v / s["min"])) for k, v in per.items()}, alternatives=alts))
    return out, unity_checked, rejected

def write(out, unity_checked, rejected):
    old = {x["id"]: x for x in json.loads((HERE / "cooked_v12_results.json").read_text(encoding="utf-8"))}
    m = collections.OrderedDict()
    m["complete_input"] = len(out)
    m["complete_29"] = sum(x["complete_29"] for x in out)
    m["cooked_computed"] = sum(x["cooked_computed"] for x in out)
    m["qc_pass"] = sum(x["qc_pass"] for x in out)
    m["ready_with_salt_note"] = sum(x["ready_with_salt_note"] for x in out)
    m["ready"] = sum(x["ready"] for x in out)
    m["per100_sourced_yield"] = sum(x["per100_sourced_yield"] for x in out)
    m["ready_with_salt_note_and_sourced_yield"] = sum(x["ready_with_salt_note"] and x["per100_basis"] in SOURCED for x in out)
    m["ready_per100_sourced_yield"] = sum(x["ready_per100"] for x in out)
    m["release_approved"] = 0
    v12m = json.loads((HERE / "cooked_v12_summary.json").read_text(encoding="utf-8"))["metrics"]
    why = collections.Counter()
    for x in out:
        if not x["complete_29"]: why["29_besin_eksik"] += 1; continue
        if x["blockers"]: why["pisirme_bilgisi_eksik(blocker)"] += 1; continue
        if not x["qc_pass"]: why["kalite_kontrol"] += 1; continue
        if x["method_confidence"] not in OK_CONF: why["yontem_dogrulanmadi"] += 1; continue
        if not x["servings"]: why["porsiyon_yok"] += 1; continue
        if any(w.startswith(("scenario_tier_row", "v13_scenario_row")) for w in x["warnings"]): why["senaryo_satiri"] += 1; continue
        if any(w.startswith("low_confidence_fill") for w in x["warnings"]): why["dusuk_guvenli_dolgu"] += 1; continue
        if any(w.startswith("serving_size_conflict") for w in x["warnings"]): why["porsiyon_bilgisi_celiskili"] += 1; continue
        if x["salt_notice"]: why["olculmemis_tuz"] += 1
    moved = collections.defaultdict(list)
    for x in out:
        o = old[x["id"]]
        for k in ("cooked_computed", "qc_pass", "ready_with_salt_note", "ready"):
            if o[k] != x[k]: moved[f"{k}:{o[k]}->{x[k]}"].append(x["id"])
    summary = {"version": 13, "release_approved": False, "metrics": m, "metrics_v12": v12m, "not_ready_first_reason": dict(why),
        "per100_basis": dict(collections.Counter(x["per100_basis"] for x in out if x["cooked_computed"])),
        "per100_basis_all": dict(collections.Counter(x["per100_basis"] for x in out)),
        "yield_rejected": rejected, "status_changes_vs_v12": dict(moved),
        "qc_failures": {x["id"]: {k: v for k, v in x["qc"].items() if v is False} for x in out if x["cooked_computed"] and not x["qc_pass"]},
        "diagnostics": {x["id"]: x["diagnostics"] for x in out if x["diagnostics"]},
        "swaps": {f"{a}:{b}": {k: v for k, v in s.items() if k != "per100"} for (a, b), s in SWAPS.items()},
        "scenario_rows": MC.get("scenario_rows"), "oil_tiers": MC.get("oil_tiers"),
        "fills": FILLS, "not_filled": {f: {"nutrients": a, "why": b} for f, (a, b) in NOT_FILLED.items()},
        "tests": {"unity_factor_equals_base_raw_totals_values_checked": unity_checked},
        "notes": ["Retention: USDA Release 6 per ingredient row; D, E, K and the macronutrients have no factor and are carried raw (uncertain, not a bound).",
                  "per100_basis: yield_recipe_* = Bognár recipe yield (direct or analog dish); yield_ingredient_analog = only one row changes mass, the rest are served raw;"
                  " yield_ingredient_with_assumption = pasta yield, sauce kept at raw mass; raw_mass_proxy = no accepted yield, raw ingredient mass used.",
                  "ready and ready_with_salt_note are research levels, not release approval. No recipe has a measured cooked weight.",
                  "Portion energy over 1000 kcal is a diagnostic only from V13; the outside page check confirmed the serving counts.",
                  "Unquantified salt and spices are not in the totals."]}
    (HERE / "cooked_v13_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "cooked_v13_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(HERE / "cooked_v13_results.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(["id", "name", "complete_29", "cooked_computed", "qc_pass", "ready", "ready_with_salt_note", "per100_sourced_yield", "method_confidence", "per100_basis",
                    "yield_d", "yield_source", "raw_mass_g", "cooked_mass_g", "servings", "blockers", "warnings", "diagnostics"]
                   + [f"per100_{k}" for k in KEYS] + [f"portion_min_{k}" for k in KEYS] + [f"portion_max_{k}" for k in KEYS])
        for x in out:
            s = x["servings"]; y = x["yield_spec"] or {}
            w.writerow([x["id"], x["name"], x["complete_29"], x["cooked_computed"], x["qc_pass"], x["ready"], x["ready_with_salt_note"], x["per100_sourced_yield"],
                        x["method_confidence"], x["per100_basis"], y.get("d", "rows" if y else ""), y.get("source", y.get("why", "")), x["raw_mass_g"], x["cooked_mass_g"],
                        "" if not s else f'{s["min"]}-{s["max"]}', ";".join(x["blockers"]), ";".join(x["warnings"]), ";".join(x["diagnostics"])]
                       + [x["per100"][k] for k in KEYS] + [x["per_portion_min"][k] for k in KEYS] + [x["per_portion_max"][k] for k in KEYS])
    cmp = ["enerji_kcal", "protein_g", "yag_g", "karbonhidrat_g", "lif_g", "sodyum_mg", "demir_mg", "kalsiyum_mg"]
    with open(HERE / "turkomp_compare_template_v13.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(["id", "name", "per100_basis"] + [f"bizim_{k}" for k in cmp] + ["turkomp_yemek_kodu", "turkomp_yemek_adi"] + [f"turkomp_{k}" for k in cmp] + ["fark_aciklamasi"])
        for x in out:
            if x["cooked_computed"]: w.writerow([x["id"], x["name"], x["per100_basis"]] + [x["per100"][k] for k in cmp] + [""] * (3 + len(cmp)))
    return summary

if __name__ == "__main__":
    out, uc, rej = main()
    s = write(out, uc, rej)
    print(json.dumps({k: s[k] for k in ("metrics", "metrics_v12", "not_ready_first_reason", "per100_basis", "yield_rejected", "tests")}, ensure_ascii=False, indent=1))
    print("qc failures:", json.dumps(s["qc_failures"], ensure_ascii=False))
    print("changes:", json.dumps({k: len(v) for k, v in s["status_changes_vs_v12"].items()}))
