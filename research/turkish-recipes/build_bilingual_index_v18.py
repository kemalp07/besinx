"""Research bilingual recipe/search index; only normalized ingredient names, not source recipe text.
Run after portion_v18.py. Never assigns nutrients based solely on translated names.
"""
import json, csv
from collections import Counter
from pathlib import Path
import portion_v18 as v
HERE=Path(__file__).resolve().parent
read=v.ia.read
titles=read("recipe_titles_en_v18.json")
alias=read("bilingual_alias_dictionary_v18.json")
generic=read("bilingual_generic_v18.json")
sm=read("standard_measure_v15.json")
for fn in ("source_review_v16.json","source_alias_v17.json","source_bilingual_v18.json"):
    for rid,rows in read(fn)["rows"].items():
        sm["rows"].setdefault(rid,{}).update(rows)
R=v.run(sm)
foods=v.b.core_foods()
meta={r["id"]:r for f in read("manifest.json")["recipe_files"] for r in read(f)}
result={r["id"]:r for r in read("portion_v18_results.json")}
assert set(titles)==set(meta)==set(result)
rows=[]; recipes=[]; unresolved_aliases=[]; missing_labels=set()
def translate(label):
    label=label.replace("İ","i").replace("I","ı").lower().strip()
    spec=alias.get(normalize(label))
    if spec: return spec["en"]
    if label in generic: return generic[label]
    if " + " in label:
        parts=[translate(x) for x in label.split(" + ")]
        return " + ".join(parts) if all(parts) else None
    return None
def normalize(label):
    label=label.replace("’","'")
    return {"küçük boy ekmek kadayıfı":"ekmek kadayıfı", "miktar çördük otu":"çördük otu"}.get(label,label)
for r in R:
    rid=r["id"]; orig=meta[rid]; rr=result[rid]
    recipes.append({"id":rid,"name_tr":orig["name"],"name_en":titles[rid],"source_url":orig["source"].get("url")})
    trace={t["row"]:t for t in r["row_trace"]}
    for row in orig["rows"]:
        n=row["row"]; t=trace.get(n)
        gap=rr["open_rows"].get(str(n)) or rr["allowed_open_rows"].get(str(n))
        if t:
            fid=t["food_id"]; f=foods.get(fid,{})
            tr=t.get("ingredient") or row.get("ingredient") or f.get("ad_tr") or ""
            en=f.get("ad_en") or translate(tr)
            german=f.get("ad_de") or None
            status="matched_core_or_research_profile"
            spec=alias.get(tr,{})
            if not en: missing_labels.add(tr)
            candidates=[fid]
            note=None
        else:
            fid=None
            labels=(gap or {}).get("labels") or []
            reason=(gap or {}).get("reason","")
            if not labels and ":" in reason:
                labels=[reason.split(":")[-1]]
            tr=" + ".join(labels) or row.get("ingredient") or ("tuz" if row.get("salt_excluded") else None)
            ens=[translate(l) for l in labels]
            if tr and not labels: ens=[translate(tr)]
            en=" + ".join(ens) if ens and all(ens) else None
            if not en and tr: missing_labels.add(tr)
            german=None
            spec=alias.get(normalize(labels[0]),{}) if len(labels)==1 else {}
            if len(labels)>1 and all(translate(l) for l in labels):
                spec={"note":"Multiple source labels; alternatives or shared quantity require review"}
            candidates=spec.get("core_candidates",[])
            if gap and gap.get("kind")=="absent_in_core" and not spec:
                unresolved_aliases.append((rid,n,tr))
            status=(gap or {}).get("kind") or row.get("status","unknown")
            note=spec.get("note")
        rows.append({"recipe_id":rid,"row":n,"name_tr":tr,"name_en":en,"name_de":german,
                     "taxon_candidate":spec.get("taxon_candidate"),"food_id":fid,"candidate_ids":candidates,
                     "status":status,"identity_source_url":spec.get("identity_source_url"),"note":note})
    for e in sm["extra_components"].get(rid,[]):
        f=foods[e["food_id"]]
        rows.append({"recipe_id":rid,"row":e["row"],"component":"extra","name_tr":e["normalized_label"],"name_en":f["ad_en"],"name_de":f.get("ad_de") or None,"taxon_candidate":None,"food_id":e["food_id"],"candidate_ids":[e["food_id"]],"status":"matched_extra_component","identity_source_url":None,"note":None})
assert not unresolved_aliases, unresolved_aliases
for x in rows:
    assert all(fid in foods for fid in x["candidate_ids"]), (x["name_tr"],x["candidate_ids"])
out={"version":18,"release_approved":False,"recipes":recipes,"ingredient_rows":rows}
(HERE/"bilingual_recipe_index_v18.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
stats={"recipes":len(recipes),"ingredient_rows":len(rows),"english_names":sum(bool(x["name_en"]) for x in rows),
       "absent_rows":sum(x["status"]=="absent_in_core" for x in rows),"absent_names_translated":sum(x["status"]=="absent_in_core" and bool(x["name_en"]) for x in rows),
       "absent_core_candidates":sum(x["status"]=="absent_in_core" and bool(x["candidate_ids"]) for x in rows),"untranslated_labels":sorted(missing_labels)}
(HERE/"bilingual_index_summary_v18.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(stats,ensure_ascii=False,indent=2))
