"""Read-only integrated research scenarios; no source books required."""
import contextlib
import io
import json
import sys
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

def simulate(overlay=None):
    original = audit.load
    def load(name):
        data = original(name)
        if name == "quantity_recovery_v6.json":
            for rid, rows in (overlay or {}).items():
                base = data["rows"].setdefault(rid, {})
                assert not set(base).intersection(rows), (rid, "base overlap")
                base.update(rows)
        return data
    audit.load = load
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            results = audit.run()
    finally:
        audit.load = original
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

if __name__ == "__main__":
    main()
