"""Read-only integrated research scenarios; no source books required."""
import contextlib
import csv
import io
import json
import sys
import tempfile
from pathlib import Path
import audit

HERE = Path(__file__).resolve().parent

def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))

def combine(*layers):
    result = {}
    for layer in layers:
        for rid, rows in layer.items():
            result.setdefault(rid, {}).update(rows)
    return result

def simulate(overlay=None, extra=None):
    """extra (V10, research-only): {"rows": [csv dicts], "swaps": {old: new}, "unblock": [ids], "literature": {id: {key: spec}}}.
    Supplementary rows go into a temporary copy of the core CSV; the core file is never written."""
    original, original_csv = audit.load, audit.CSV
    extra = extra or {}
    def load(name):
        data = original(name)
        if name == "quantity_recovery_v6.json":
            for rid, rows in (overlay or {}).items():
                base = data["rows"].setdefault(rid, {})
                assert not set(base).intersection(rows), (rid, "base overlap")
                base.update(rows)
        if name == "corrections_v2.json" and extra:
            for old, new in extra.get("swaps", {}).items():
                assert old not in data.get("food_replacements", {})
                data.setdefault("food_replacements", {})[old] = new
            data["blocked_food_ids"] = [x for x in data.get("blocked_food_ids", []) if x not in extra.get("unblock", [])]
        if name == "nutrient_fill_v5.json" and extra:
            for target, mapping in extra.get("literature", {}).items():
                for key, spec in mapping.items():
                    assert key not in data.setdefault("literature", {}).get(target, {})
                    data["literature"].setdefault(target, {})[key] = spec
        return data
    tmp = None
    if extra.get("rows"):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="")
        with original_csv.open(encoding="utf-8-sig", newline="") as fp:
            reader = csv.DictReader(fp)
            writer = csv.DictWriter(tmp, fieldnames=reader.fieldnames)
            writer.writeheader()
            ids = set()
            for row in reader:
                ids.add(f'{row["kaynak"]}:{row["kaynak_id"]}'); writer.writerow(row)
            for row in extra["rows"]:
                assert f'{row["kaynak"]}:{row["kaynak_id"]}' not in ids
                writer.writerow(row)
        tmp.close()
        audit.CSV = Path(tmp.name)
    audit.load = load
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            results = audit.run()
    finally:
        audit.load, audit.CSV = original, original_csv
        if tmp: Path(tmp.name).unlink()
    assert len(results) == 525
    assert all(not r["release_approved"] for r in results)
    return results

def metrics(results, excluded=None):
    excluded = excluded or {}
    full = [r for r in results if r["matched"] and not set(r["missing_rows"]) - set(excluded.get(r["id"], []))]
    return {
        "full_raw_input_or_scenario":len(full),
        "unresolved_rows":sum(len(set(r["missing_rows"])-set(excluded.get(r["id"], []))) for r in results),
        "complete_29_without_exclusions":sum(not r["missing_rows"] and all(v is not None for v in r["raw_totals"].values()) for r in results),
        "release_approved":False,
    }

def main():
    v7 = read("handoff_v7_rows.json")
    v8 = read("reference_portions_v8.json")["rows"]
    f = read("handoff_formula_layers.json")
    s = read("handoff_seasoning_rows.json")
    # V8 wins the documented 3-large-onion conflict; not final harmonization.
    base = combine(v7,v8)
    strict = combine(base,f["existing_rule_and_food"])
    broad = combine(strict,f["assumed_spoon"],f["documented_alternative"])
    baseline = simulate()
    scenarios = {"v6":metrics(baseline),"v7":metrics(simulate(v7)),"v7_v8":metrics(simulate(base)),"formula":metrics(simulate(strict))}
    expanded = simulate(broad)
    scenarios["spoon_alternative"] = metrics(expanded)
    scenarios["strict_seasoning_sensitivity"] = metrics(expanded,s["strict_rows"])
    scenarios["broad_seasoning_sensitivity"] = metrics(expanded,s["rows"])
    print(json.dumps(scenarios,ensure_ascii=False,indent=2))
    expected = [126,129,129,135,138,143,146]
    assert [d["full_raw_input_or_scenario"] for d in scenarios.values()] == expected, "Base or inputs changed; review rather than forcing counts."
    scenarios.update(v9_scenarios(strict, broad, s))
    scenarios.update(v10_scenarios(broad, s))
    return scenarios

def v9_scenarios(strict, broad, s):
    """V9 gap-resolution overlay (gap_resolution_v9.json); research-only, raw input only."""
    tiers = read("gap_resolution_v9.json")["tiers"]
    every = combine(broad)
    for tier, layer in tiers.items():
        for rid, rows in layer.items():
            assert not set(rows) & set(every.get(rid, {})), (tier, rid, "V9 row overlaps an earlier layer")
            every = combine(every, {rid: rows})
    v9_all = combine(tiers["strict"], tiers["alternative"], tiers["proxy"])
    expanded = simulate(combine(broad, v9_all))
    out = {
        "v9_strict": metrics(simulate(combine(strict, tiers["strict"]))),
        "v9_all_tiers": metrics(simulate(combine(strict, v9_all))),
        "v9_spoon_alternative": metrics(expanded),
        "v9_strict_seasoning_sensitivity": metrics(expanded, s["strict_rows"]),
        "v9_broad_seasoning_sensitivity": metrics(expanded, s["rows"]),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    expected = [136, 136, 139, 144, 148]
    assert [d["full_raw_input_or_scenario"] for d in out.values()] == expected, "V9 inputs changed; review rather than forcing counts."
    return out

def v10_scenarios(broad, s):
    """V10: supplementary profiles (fresh yeast, baking powder, pepper paste), spearmint vitamin K,
    proxy cheeses and a bare-'fincan' assumption. Research-only, raw input only."""
    t9 = read("gap_resolution_v9.json")["tiers"]
    base = combine(broad, t9["strict"], t9["alternative"], t9["proxy"])
    sp = read("supplementary_profiles_v10.json")
    tiers = read("gap_resolution_v10.json")["tiers"]
    for tier, layer in tiers.items():
        for rid, rows in layer.items():
            assert not set(rows) & set(base.get(rid, {})), (tier, rid, "V10 row overlaps an earlier layer")
    rows = [p["row"] for p in sp["profiles"].values()]
    swaps = {p["replaces"]: pid for pid, p in sp["profiles"].items() if p.get("replaces")}
    profiles = {"rows": rows, "swaps": swaps, "unblock": list(swaps), "literature": sp["literature"]}
    before = {r["id"]: r for r in simulate(base)}
    paste = combine(base, tiers["paste"])
    cheese = combine(paste, tiers["cheese"])
    every = combine(cheese, tiers["fincan_assumption"])
    runs = {"v10_profiles": simulate(base, profiles), "v10_profiles_paste": simulate(paste, profiles),
            "v10_profiles_paste_cheese": simulate(cheese, profiles)}
    with_fincan = simulate(every, profiles)
    out = {name: metrics(res) for name, res in runs.items()}
    out["v10_plus_fincan_assumption"] = metrics(with_fincan)
    out["v10_strict_seasoning_sensitivity"] = metrics(runs["v10_profiles_paste_cheese"], s["strict_rows"])
    out["v10_broad_seasoning_sensitivity"] = metrics(runs["v10_profiles_paste_cheese"], s["rows"])
    # Recipes that were already complete must keep identical totals, except where V10 fills a value that was None.
    for r in with_fincan:
        old = before[r["id"]]
        if old["status"] == "raw_input_only":
            for k, v in old["raw_totals"].items():
                assert v is None or v == r["raw_totals"][k], (r["id"], k, "V10 changed an existing total")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    expected = V10_EXPECTED
    got = [d["full_raw_input_or_scenario"] for d in out.values()]
    assert got == expected, ("V10 inputs changed; review rather than forcing counts.", got)
    return out

V10_EXPECTED = [144, 147, 149, 150, 156, 160]

if __name__ == "__main__":
    main()
