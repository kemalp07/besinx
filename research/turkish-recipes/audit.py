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
def run(corrected=True, donors_enabled=True, literature_enabled=True, v5_enabled=True, v6_enabled=True, v7_enabled=True):
    manifest=load("manifest.json")
    recipes=[r for f in manifest["recipe_files"] for r in load(f)]
    overlay=load("corrections_v2.json") if corrected else {}
    donors=load("micronutrient_donors_v3.json")["fields"] if corrected and donors_enabled else {}
    literature=load("micronutrient_literature_v4.json")["fields"] if corrected and donors_enabled and literature_enabled else {}
    v5=load("nutrient_fill_v5.json") if corrected and donors_enabled and literature_enabled and v5_enabled else {}
    v6=load("quantity_recovery_v6.json")["rows"] if v5 and v6_enabled else {}
    v7=load("quantity_recovery_v7.json")["rows"] if v6 and v7_enabled else {}
    swaps=dict(overlay.get("food_replacements",{}))
    for old,spec in v5.get("food_replacements",{}).items():
        assert old not in swaps
        swaps[old]=spec["new"]
    donors={t:dict(m) for t,m in donors.items()}
    for t,m in v5.get("donors",{}).items():
        for k,spec in m.items():
            assert k not in donors.get(t,{})
            donors.setdefault(t,{})[k]=spec
    literature={t:dict(m) for t,m in literature.items()}
    for t,m in v5.get("literature",{}).items():
        for k,spec in m.items():
            assert k not in literature.get(t,{})
            literature.setdefault(t,{})[k]=spec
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
    for target, mappings in donors.items():
        assert target in foods and target not in blocked
        for key, spec in mappings.items():
            donor=foods[spec["donor_id"]]
            assert key in keys and (key.startswith("vit_") or key=="seker_g")
            if key=="seker_g":
                assert value(donor[key])<=value(foods[target]["karbonhidrat_g"])
            assert foods[target]["durum"]==donor["durum"] and foods[target]["alt_grup"]==donor["alt_grup"]
            assert spec["donor_id"] not in blocked and spec["donor_id"]!=target
            assert value(donor.get(key)) is not None and value(donor.get(key))>=0
            assert value(foods[target].get(key)) is None
    for target, mappings in literature.items():
        assert target in foods and target not in blocked
        for key, spec in mappings.items():
            assert key in keys and (key.startswith('vit_') or key in ('folat_ug_dfe','seker_g'))
            if key=='seker_g':
                assert spec['value']<=value(foods[target]['karbonhidrat_g'])
            assert value(spec['value']) is not None and spec['value']>=0 and spec['url'].startswith('https://')
            if 'expected_water_g' in spec:
                assert value(foods[target]['su_g'])==spec['expected_water_g']
            assert value(foods[target].get(key)) is None
    row_matches=v5.get("row_matches",{}); row_exclusions=v5.get("row_exclusions",{})
    rows_by_id={r["id"]:{x["row"]:x for x in r["rows"]} for r in recipes}
    for rid,m in row_matches.items():
        for row,spec in m.items():
            line=rows_by_id[rid][int(row)]
            assert line["status"]=="missing_food_match" and line["ingredient"].strip().lower()==spec["expected_ingredient"]
            assert spec["food_id"] in foods and spec["food_id"] not in blocked
    for rid,m in row_exclusions.items():
        for row in m: assert rows_by_id[rid][int(row)]["status"]=="missing_food_match"
    for rid,m in v6.items():
        for row,spec in m.items():
            line=rows_by_id[rid][int(row)]
            assert line["status"]==spec["expected_status"] and line["status"] in ("missing_quantity","missing_food_match")
            if line["status"]=="missing_food_match":assert line["g"]==spec["g"]
            assert spec["food_id"] in foods and spec["food_id"] not in blocked
            assert math.isfinite(spec["g"]) and spec["g"]>0
            assert spec["recipe_source_url"]==next(r["source"]["url"] for r in recipes if r["id"]==rid)
            assert len(spec["source_row_sha256"])==64
    for rid,m in v7.items():
        for row,spec in m.items():
            line=rows_by_id[rid][int(row)]
            assert row not in v6.get(rid,{}) and row not in row_matches.get(rid,{}) and row not in row_exclusions.get(rid,{})
            assert line["status"]==spec["expected_status"] and line["status"] in ("missing_quantity","missing_food_match")
            if line["status"]=="missing_food_match":assert line["g"]==spec["g"]
            assert spec["food_id"] in foods and spec["food_id"] not in blocked
            assert math.isfinite(spec["g"]) and spec["g"]>0
            assert spec["recipe_source_url"]==next(r["source"]["url"] for r in recipes if r["id"]==rid)
            assert len(spec["source_row_sha256"])==64 and spec["source_url"]
    bad_maps={(i["ingredient"].lower(),i["mapped_food_id"]) for i in load("mapping_issues.json")["issues"] if i["status"]=="incorrect"}
    for layer in (v6,v7,row_matches):
        for rid,m in layer.items():
            for row,spec in m.items():
                ing=(spec.get("ingredient") or rows_by_id[rid][int(row)].get("ingredient") or "").strip()
                ing=ing.replace("I","ı").replace("İ","i").lower()
                assert (ing,spec["food_id"]) not in bad_maps, (rid,row)
    results=[]
    for r in recipes:
        sums={k:0.0 for k in keys}; coverage=collections.Counter()
        matched=0; missing=[]; excluded=0; applied=[]; blocked_rows=[]; estimated=[]; removed=[]
        for line in r["rows"]:
            if line["status"]=="optional_salt_excluded":
                excluded+=1;continue
            if str(line["row"]) in row_exclusions.get(r["id"],{}):
                excluded+=1; removed.append({"row":line["row"],"ingredient":line["ingredient"],"g":line["g"]});continue
            q7=v7.get(r["id"],{}).get(str(line["row"]))
            if q7:
                line=dict(line,**q7); line["status"]="provisional_matched"
                applied.append({"row":line["row"],"old":None,"new":q7["food_id"],"reason":"v7 handoff recovery","quantity_g":q7["g"],"source_url":q7["source_url"],"recipe_source_url":q7["recipe_source_url"]})
            q6=v6.get(r["id"],{}).get(str(line["row"]))
            if q6:
                line=dict(line,**q6); line["status"]="provisional_matched"
                applied.append({"row":line["row"],"old":None,"new":q6["food_id"],"reason":"v6 quantity recovery","quantity_g":q6["g"],"source_url":q6["source_url"],"recipe_source_url":q6["recipe_source_url"]})
            rm=row_matches.get(r["id"],{}).get(str(line["row"]))
            if rm:
                line=dict(line,food_id=rm["food_id"],status="provisional_matched",proxy=rm["proxy"])
                applied.append({"row":line["row"],"old":None,"new":rm["food_id"],"reason":"v5 row match"})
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
                spec=donors.get(effective_id,{}).get(k)
                if v is None and spec:
                    v=value(foods[spec["donor_id"]].get(k))
                    estimated.append({"row":line["row"],"nutrient":k,"target_id":effective_id,"donor_id":spec["donor_id"],"donor_value_per_100g":v,"reason":spec["reason"]})
                ls=literature.get(effective_id,{}).get(k)
                if v is None and ls and ('ingredient_names' not in ls or (line.get('ingredient') or '').strip().lower() in ls['ingredient_names']):
                    v=ls['value']
                    estimated.append({'row':line['row'],'nutrient':k,'target_id':effective_id,'literature_value_per_100g':v,'source':ls['source'],'url':ls['url'],'reason':ls['reason']})
                if v is not None:
                    sums[k]+=v*g/100
                    coverage[k]+=1
        complete=not missing and matched>0
        fix=recipe_fixes.get(r["id"],{})
        results.append({"id":r["id"],"servings":fix.get("servings",r.get("servings")),"review_notes":fix.get("notes",[]),"applied_corrections":applied,"blocked_rows":blocked_rows,"estimated_nutrient_fields":estimated,"matched":matched,"missing_rows":missing,"salt_notice":any(x["salt_excluded"] for x in r["rows"]),"removed_before_serving":removed,"raw_totals":{k:round(v,6) if complete and coverage[k]==matched else None for k,v in sums.items()},"partial_subtotals":{k:round(v,6) if coverage[k] else None for k,v in sums.items()},"status":"raw_input_only" if complete else "partial","finished_weight":None,"release_approved":False})
    full=[x for x in results if x["status"]=="raw_input_only"]
    missing_counts={k:sum(x["raw_totals"][k] is None for x in full) for k in keys}
    print(json.dumps({"mode":(((("v7" if v7_enabled else "v6") if v6_enabled else "v5") if v5 else "v4") if literature_enabled else "v3") if corrected and donors_enabled else ("v2" if corrected else "baseline"),"recipes":len(results),"status":dict(collections.Counter(x["status"] for x in results)),"complete_29":sum(all(v is not None for v in x["raw_totals"].values()) for x in full),"complete_29_without_new_estimates":sum(all(v is not None for v in x["raw_totals"].values()) and not x["estimated_nutrient_fields"] for x in full),"estimated_recipes":sum(bool(x["estimated_nutrient_fields"]) for x in results),"estimated_fields":sum(len(x["estimated_nutrient_fields"]) for x in results),"missing_nutrients":missing_counts,"review_rows":sum(len(x["missing_rows"]) for x in results),"changed_rows":sum(len(x["applied_corrections"]) for x in results),"blocked_rows":sum(len(x["blocked_rows"]) for x in results),"note":"Raw input only; no cooked /100g or release approval."},ensure_ascii=False,indent=2))
    return results
if __name__=="__main__":run(corrected="--baseline" not in sys.argv, donors_enabled="--v2" not in sys.argv, literature_enabled="--v3" not in sys.argv, v5_enabled="--v4" not in sys.argv, v6_enabled="--v5" not in sys.argv, v7_enabled="--v6" not in sys.argv)
