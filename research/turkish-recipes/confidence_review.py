"""Read-only evidence grading and seasoning sensitivity; no publication."""
import contextlib,io,json,collections
from pathlib import Path
import audit
HERE=Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    results=audit.run()
scenario=json.loads((HERE/"seasoning_sensitivity_v6.json").read_text(encoding="utf-8"))
def qualify(r, rows):
    return bool(r["missing_rows"]) and all(str(i) in rows.get(r["id"],{}) for i in r["missing_rows"])
counts=collections.Counter()
for r in results:
    if r["status"]=="raw_input_only":
        complete=all(v is not None for v in r["raw_totals"].values())
        grade="B" if complete and not r["estimated_nutrient_fields"] else "C"
    else:
        grade="D"
    counts[grade]+=1
    assert not r["release_approved"]
print(json.dumps({"grade_A":0,"grade_B_input_only":counts["B"],"grade_C_input_only":counts["C"],"grade_D_pending":counts["D"],"strict_seasoning_scenario":[r["id"] for r in results if qualify(r,scenario["strict_rows"])],"broader_seasoning_scenario":[r["id"] for r in results if qualify(r,scenario["rows"])],"note":"Input evidence grades only; no food release. Scenarios remain D until amounts or bounded estimates are independently established."},ensure_ascii=False,indent=2))
