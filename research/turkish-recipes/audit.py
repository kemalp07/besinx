"""Read-only review runner; recalculates raw inputs from the repo-local CSV."""
import csv,json,collections,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CSV=ROOT/"veri/besin_veri/cikti/temel_besinler.csv"
def load(name):return json.loads((HERE/name).read_text(encoding="utf-8"))
def value(s):
    if s is None or str(s).strip()=="":return None
    try:
        v=float(s)
        return v if math.isfinite(v) else None
    except ValueError:return None
def run(corrected=True):
    manifest=load("manifest.json")
    recipes=[r for f in manifest["recipe_files"] for r in load(f)]
    overlay=load("corrections_v2.json") if corrected else {}
    swaps=overlay.get("food_replacements",{})
    blocked=set(overlay.get("blocked_food_ids",[]))
    recipe_fixes=overlay.get("recipe_corrections",{})
    with CSV.open(encoding="utf-8-sig",newline="") as fp:
        reader=csv.DictReader(fp)
        fields=reader.fieldnames
        keys=fields[fields.index("enerji_kcal"):]
        foods={f'{x["kaynak"]}:{x["kaynak_id"]}':x for x in reader}
    assert len(recipes)==525 and len(keys)==29
    assert all(x in foods for x in swaps.values()), "Correction target missing in current CSV"
    assert sum(len(r["rows"]) for r in recipes)==4540
    results=[]
    for r in recipes:
        sums={k:0.0 for k in keys}; coverage=collections.Counter()
        matched=0; missing=[]; excluded=0; applied=[]; blocked_rows=[]
        for line in r["rows"]:
            if line["status"]=="optional_salt_excluded":
                excluded+=1;continue
            original_id=line.get("food_id")
            effective_id=swaps.get(original_id,original_id)
            if original_id in blocked:
                missing.append(line["row"]); blocked_rows.append({"row":line["row"],"food_id":original_id});continue
            if effective_id!=original_id:applied.append({"row":line["row"],"old":original_id,"new":effective_id})
            f=foods.get(effective_id); g=line.get("g")
            if f is None or g is None or not math.isfinite(g) or g<0:
                missing.append(line["row"]);continue
            matched+=1
            for k in keys:
                v=value(f.get(k))
                if v is not None:
                    sums[k]+=v*g/100
                    coverage[k]+=1
        complete=not missing and matched>0
        fix=recipe_fixes.get(r["id"],{})
        results.append({"id":r["id"],"servings":fix.get("servings",r.get("servings")),"review_notes":fix.get("notes",[]),"applied_corrections":applied,"blocked_rows":blocked_rows,"matched":matched,"missing_rows":missing,"salt_notice":any(x["salt_excluded"] for x in r["rows"]),"raw_totals":{k:round(v,6) if complete and coverage[k]==matched else None for k,v in sums.items()},"partial_subtotals":{k:round(v,6) if coverage[k] else None for k,v in sums.items()},"status":"raw_input_only" if complete else "partial","finished_weight":None,"release_approved":False})
    full=[x for x in results if x["status"]=="raw_input_only"]
    missing_counts={k:sum(x["raw_totals"][k] is None for x in full) for k in keys}
    print(json.dumps({"mode":"corrected" if corrected else "baseline","recipes":len(results),"status":dict(collections.Counter(x["status"] for x in results)),"complete_29":sum(all(v is not None for v in x["raw_totals"].values()) for x in full),"missing_nutrients":missing_counts,"review_rows":sum(len(x["missing_rows"]) for x in results),"changed_rows":sum(len(x["applied_corrections"]) for x in results),"blocked_rows":sum(len(x["blocked_rows"]) for x in results),"note":"Raw input only; no cooked /100g or release approval."},ensure_ascii=False,indent=2))
    return results
if __name__=="__main__":run(corrected="--baseline" not in sys.argv)
