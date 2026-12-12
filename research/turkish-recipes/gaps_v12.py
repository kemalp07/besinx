"""V12 track 2 (research only): group the gaps of the 371 partial recipes and resolve shared ones together.

Shared rule added in V12 (assumption tier, labelled): an unquantified plain water row adds no
nutrients from the food tables (tap-water minerals are not modelled), so it does not block the
nutrient totals; it only leaves water content and cooked mass unknown. Unquantified seasoning
rows follow the existing V6 flagged scenario. Nothing is set to zero in the nutrient tables.
"""
import json, re, collections, csv, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cooked_v12 as C, integrated_handoff_audit as ia

WATER_WORDS = {"su", "sıcak", "ılık", "kaynar", "soğuk", "kadar", "yeteri", "yeterli", "yeterince", "kaynamış", "içme", "haşlama", "bol"}
def is_water(labels):
    return bool(labels) and all(set(l.split()) <= WATER_WORDS and "su" in l.split() for l in labels)

def main():
    R, prov = C.base_results()
    hand = {}
    for name in ("handoff_MEB1.json", "handoff_MEB2.json", "handoff_MEB3.json", "handoff_TEZ6.json"):
        for x in ia.read(name)["records"]:
            hand[(x["recipe_id"], x["row"])] = x
    ss = ia.read("seasoning_sensitivity_v6.json")
    strict = {(rid, int(r)) for rid, m in ss["strict_rows"].items() for r in m}
    broad = {(rid, int(r)) for rid, m in ss["rows"].items() for r in m}
    part = [r for r in R if r["status"] == "partial"]
    assert len(part) == 371
    out = {}; tiers = collections.Counter(); keyc = collections.Counter(); keyrec = collections.defaultdict(list)
    for r in part:
        blocked = {b["row"] for b in r["blocked_rows"]}
        rows = []
        for m in r["missing_rows"]:
            h = hand.get((r["id"], m), {}); labels = [l.strip().lower() for l in h.get("food_label_candidates", [])]
            unit = ",".join(t.get("unit_token") or "" for t in h.get("measure_tokens", []))
            kind = ("blocked_food" if m in blocked else "water" if is_water(labels) else "seasoning_strict" if (r["id"], m) in strict
                    else "seasoning_broad" if (r["id"], m) in broad else h.get("status", "missing"))
            rows.append({"row": m, "kind": kind, "labels": labels, "units": unit, "flags": h.get("flags", [])})
        kinds = {x["kind"] for x in rows}
        other = [x for x in rows if x["kind"] not in ("water", "seasoning_strict", "seasoning_broad")]
        # nutrient completeness of the rows that are matched (with V12 fills)
        miss_n = set()
        for t in r["row_trace"]:
            for k, v in t["per100"].items():
                if v is None and k not in C.FILLS.get(t["food_id"], {}): miss_n.add(k)
        if not other:
            tier = ("water_only" if kinds == {"water"} else "seasoning_only_strict" if kinds == {"seasoning_strict"}
                    else "seasoning_only_broad" if kinds <= {"seasoning_strict", "seasoning_broad"} else
                    "water_and_seasoning_strict" if kinds == {"water", "seasoning_strict"} else "water_and_seasoning_broad")
        else:
            tier = f"open_{min(len(other), 5)}" if len(other) < 5 else "open_5plus"
            if len(other) <= 2:
                for x in other:
                    key = (x["labels"][0] if x["labels"] else "?") + " | " + (x["units"] or "-") + " | " + x["kind"]
                    keyc[key] += 1; keyrec[key].append(r["id"])
        tiers[tier] += 1
        out[r["id"]] = {"tier": tier, "open_rows": len(other), "rows": rows, "nutrients_missing_in_matched_rows": sorted(miss_n),
                        "water_unknown": "water" in kinds, "seasoning_unknown": bool(kinds & {"seasoning_strict", "seasoning_broad"})}
    # recipes whose only open items are water / seasoning
    closed = {i: x for i, x in out.items() if x["tier"].startswith(("water", "seasoning"))}
    m = collections.OrderedDict()
    m["partial_recipes"] = len(part)
    m["open_rows_1"] = tiers["open_1"]; m["open_rows_2"] = tiers["open_2"]
    m["input_complete_water_flag_only"] = tiers["water_only"]
    m["input_complete_with_strict_seasoning_flag"] = sum(v for k, v in tiers.items() if k in ("water_only", "seasoning_only_strict", "water_and_seasoning_strict"))
    m["input_complete_with_broad_seasoning_flag"] = len(closed)
    m["of_these_28_nutrients_complete_water_unknown"] = sum(not x["nutrients_missing_in_matched_rows"] or x["nutrients_missing_in_matched_rows"] == ["su_g"] for x in closed.values())
    # greedy: which single shared answer would close the most 1-2 gap recipes
    need = {i: {(x["labels"][0] if x["labels"] else "?") + " | " + (x["units"] or "-") + " | " + x["kind"] for x in v["rows"] if x["kind"] not in ("water", "seasoning_strict", "seasoning_broad")}
            for i, v in out.items() if v["tier"] in ("open_1", "open_2")}
    unlock = collections.Counter()
    for i, keys in need.items():
        for k in keys: unlock[k] += 0
        if len(keys) == 1: unlock[next(iter(keys))] += 1
    top = [{"item": k, "appears_in_1_2_gap_recipes": keyc[k], "closes_alone": unlock[k], "recipes": keyrec[k][:12]} for k, _ in keyc.most_common(40)]
    res = {"version": 12, "release_approved": False, "policy": __doc__.strip(), "metrics": m, "tiers": dict(tiers),
           "shared_items_in_1_2_gap_recipes": top, "recipes": out}
    (HERE / "gap_resolution_v12.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res

if __name__ == "__main__":
    res = main()
    print(json.dumps(res["metrics"], ensure_ascii=False, indent=1)); print(json.dumps(res["tiers"], ensure_ascii=False))
    for t in res["shared_items_in_1_2_gap_recipes"][:30]: print(t["appears_in_1_2_gap_recipes"], t["closes_alone"], t["item"])
