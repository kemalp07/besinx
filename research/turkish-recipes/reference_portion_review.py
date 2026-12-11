"""Research-only reference quantity scenario; never writes core or recipe data."""
import contextlib
import io
import json
from pathlib import Path
import audit

def run():
    original = audit.load
    with contextlib.redirect_stdout(io.StringIO()):
        baseline = audit.run()
    by_id = {r["id"]: r for r in baseline}
    overlay = original("reference_portions_v8.json")
    assert overlay["release_approved"] is False
    active = {}
    for rid, rows in overlay["rows"].items():
        for row, spec in rows.items():
            if int(row) not in by_id[rid]["missing_rows"]:
                continue
            assert spec["quantity_method"] == "reference_unit_estimate"
            assert spec["mass_range_g"][0] <= spec["g"] <= spec["mass_range_g"][1]
            assert spec["reference_urls"] and spec["reference_note_tr"]
            active.setdefault(rid, {})[row] = spec

    def load(name):
        data = original(name)
        if name == "quantity_recovery_v6.json":
            for rid, rows in active.items():
                target = data["rows"].setdefault(rid, {})
                assert not set(target).intersection(rows)
                target.update(rows)
        return data

    audit.load = load
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            results = audit.run()
    finally:
        audit.load = original
    new_full = []
    applied = 0
    for result in results:
        rid = result["id"]
        old = by_id[rid]
        assert result["release_approved"] is False
        expected = set(map(int, active.get(rid, {})))
        actual = set(old["missing_rows"]) - set(result["missing_rows"])
        assert actual == expected, (rid, actual, expected)
        applied += len(actual)
        if not old["missing_rows"]:
            assert old["raw_totals"] == result["raw_totals"]
        if old["missing_rows"] and not result["missing_rows"]:
            new_full.append(rid)
        result["reference_quantity_estimates"] = active.get(rid, {})
        if active.get(rid):
            result["quantity_quality"] = "reference_estimated"
    return {
        "release_approved": False,
        "baseline_full": sum(not r["missing_rows"] for r in baseline),
        "scenario_full": sum(not r["missing_rows"] for r in results),
        "applied_rows": applied,
        "affected_recipes": len(active),
        "new_full_ids": new_full,
        "results": results,
    }

if __name__ == "__main__":
    outcome = run()
    print(json.dumps({k: v for k, v in outcome.items() if k != "results"}, ensure_ascii=False, indent=2))
