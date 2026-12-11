"""Read-only review runner; recalculates raw inputs from the repo-local CSV."""
import csv,json,collections,math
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
def run():
    manifest=load("manifest.json")
    recipes=[r for f in manifest["recipe_files"] for r in load(f)]
    with CSV.open(encoding="utf-8-sig",newline="") as fp:
        reader=csv.DictReader(fp)
        fields=reader.fieldnames
        keys=fields[fields.index("enerji_kcal"):]
        foods={f'{x["kaynak"]}:{x["kaynak_id"]}':x for x in reader}
    assert len(recipes)==525 and len(keys)==29
    assert sum(len(r["rows"]) for r in recipes)==4540
    results=[]
    for r in recipes:
        sums={k:0.0 for k in keys}; coverage=collections.Counter()
        matched=0; missing=[]; excluded=0
        for line in r["rows"]:
            if line["status"]=="optional_salt_excluded":
                excluded+=1;continue
            f=foods.get(line.get("food_id")); g=line.get("g")
            if f is None or g is None or not math.isfinite(g) or g<0:
                missing.append(line["row"]);continue
            matched+=1
            for k in keys:
                v=value(f.get(k))
                if v is not None:
                    sums[k]+=v*g/100
                    coverage[k]+=1
        complete=not missing and matched>0
        results.append({"id":r["id"],"matched":matched,"missing_rows":missing,"salt_notice":any(x["salt_excluded"] for x in r["rows"]),"raw_totals":{k:round(v,6) if complete and coverage[k]==matched else None for k,v in sums.items()},"partial_subtotals":{k:round(v,6) if coverage[k] else None for k,v in sums.items()},"status":"raw_input_only" if complete else "partial","finished_weight":None,"release_approved":False})
    print(json.dumps({"recipes":len(results),"status":dict(collections.Counter(x["status"] for x in results)),"review_rows":sum(len(x["missing_rows"]) for x in results),"note":"Raw input only; no cooked /100g or release approval."},ensure_ascii=False,indent=2))
    return results
if __name__=="__main__":run()
