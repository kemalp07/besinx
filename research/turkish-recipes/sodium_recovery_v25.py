"""V25: source-backed sodium-only recovery. No changes to existing core or V22 results."""
from pathlib import Path
import json,csv,copy,collections
import safety_audit_v22 as a
v=a.v;HERE=Path(__file__).resolve().parent
THESIS='https://earsiv.odu.edu.tr/jspui/bitstream/11489/1152/1/33-276148%20AYL%C4%B0N%20%C5%9E%C4%B0M%C5%9EEK%20%281%29.pdf'
FILL={
 'RES_V20:KALDIRIK':(3.4432,THESIS,'Fresh-weight Na mean 34.432 mg/kg divided by 10; range 11-56 mg/kg; same species, different sample'),
 'BLS_4_0:G261100':(4.2832,THESIS,'Fresh-weight Na mean 42.832 mg/kg divided by 10; range 26-66 mg/kg; same species, different sample'),
 'RES_V21:SMILAX':(4.3022,THESIS,'Fresh-weight Na mean 43.022 mg/kg divided by 10; range 29-61 mg/kg; raw shoot not pickled'),
 'RES_V20:CIRIS':(1.48,'https://dergipark.org.tr/en/download/issue-full-file/34063#page=78','Guzelsoy et al. 2017 Table 2 fresh edible Eremurus spectabilis; mg/100g'),
 'RES_V20:KAYMAK':(40,'https://44beydaggida.com/urun/sut-kaymak/','Label salt 0.1g/100g divided by 2.5; different producer from profile; proxy, rounded salt label'),
 'BLS_4_0:G263100':(4,'https://fdc.nal.usda.gov/food-details/170076/nutrients','Existing core USDA_SR:170076 Dock raw, 4mg/100g; Rumex proxy, species/part may differ'),
 'BLS_4_0:R552000':(0,'https://pubchem.ncbi.nlm.nih.gov/compound/Citric_acid','Pure citric acid C6H8O7 contains no Na; ordinary added salt separate and unknown, not zero for whole dish'),
}
TARHANA={
 'MEB1-085':(4.20*393.4,'https://dergipark.org.tr/en/download/article-file/278068','Maras tarhana, 13 samples mean 4.20g NaCl/100g (range 3.29-5.59), estimated sodium from NaCl; product variability'),
 'MEB1-077':(5.65*393.4,'https://www.scielo.br/j/cta/a/3nVmrQ63f5r8VKX5pc3dQ3m/?format=html&lang=en','Dried conventional tarhana study Table 2, salt 5.65g/100g; product proxy, not measured home tarhana'),
 'MEB2-029':(5.65*393.4,'https://www.scielo.br/j/cta/a/3nVmrQ63f5r8VKX5pc3dQ3m/?format=html&lang=en','Dried conventional tarhana study Table 2, salt 5.65g/100g; product proxy'),
}
def main():
 old={r['id']:r for r in a.read('safety_audit_v22_results.json')}; rel={r['id']:r for r in a.read('reliability_v23_results.json')}; targets={rid for rid,r in rel.items() if r.get('sodium',{}).get('status')=='missing_ingredient_sodium'}
 sm=a.read('standard_measure_v15.json');source=a.read('source_review_v16.json');batch=v.read_batch()
 for f in ('source_review_v16.json','source_alias_v17.json','source_bilingual_v18.json','batch_overlay_v19.json','batch_overlay_v20.json','batch_overlay_v21.json'):
  for rid,rs in a.read(f)['rows'].items():sm['rows'].setdefault(rid,{}).update(rs)
 for f in ('batch_overlay_v20.json','batch_overlay_v21.json'):
  for rid,rs in a.read(f).get('extra_components',{}).items():sm['extra_components'].setdefault(rid,[]).extend(rs)
 reviewed=source['oil_review']
 for rid,rs in batch['existing_oil_review'].items():reviewed.setdefault(rid,{}).update(rs)
 for rid,rs in batch['scenario_rows'].items():v.SCEN.setdefault(rid,{}).update(rs)
 for rid,rs in batch['profile_overrides'].items():
  for n,s in rs.items():v.SWAPS[(rid,int(n))]=s
 for rid,rs in reviewed.items():
  for n,s in rs.items():
   if s['kind']=='frying_medium':v.FRY_ROWS[(rid,int(n))]=s['note']
   elif s['kind']=='estimated_absorption':v.FRY_ROWS.pop((rid,int(n)),None)
 R=v.run(sm);foods=v.b.core_foods();out=[]
 for r in R:
  rid=r['id']
  if rid not in targets:continue
  rr=copy.deepcopy(r);extra=sm['extra_components'].get(rid,[]);fry={n for i,n in v.FRY_ROWS if i==rid}
  for t in rr['row_trace']:
   n=t['row'];fid=t['food_id'];sw=v.SWAPS.get((rid,n));eff=sw['new'] if sw and fid==sw['old'] else fid
   fix=a.ROW_FIX.get((rid,n))
   if not fix and eff in a.PROFILE_FIX:
    f,note=a.PROFILE_FIX[eff];fix=(f,None,note)
   if fix:
    f,g,_=fix;t['food_id']=f;t['g']=t['g'] if g is None else g;t['per100']={k:v.num(foods[f].get(k)) for k in v.KEYS}
  before,_,*_=v.totals(rr,extra,foods,fry)
  for k,b in before.items():
   exp=old[rid]['v22_raw_ingredient_total'][k]
   assert (b is None)==(exp is None),(rid,k)
   if b is not None:assert abs(b-exp)<.00006,(rid,k)
  fills=[];remaining=[]
  for t in rr['row_trace']:
   n=t['row'];fid=t['food_id'];p=t['per100']
   if n in fry:continue
   spec=FILL.get(fid) if fid!='RES_V20:TARHANA' else TARHANA.get(rid)
   if p.get('sodyum_mg') is None and spec:
    val,url,note=spec;p['sodyum_mg']=val;fills.append(dict(row=n,food_id=fid,mg_per_100g=val,source_url=url,note=note))
   elif p.get('sodyum_mg') is None:remaining.append(dict(row=n,food_id=fid))
  after,mass,*_=v.totals(rr,extra,foods,fry)
  assert all(before[k]==after[k] for k in v.KEYS if k!='sodyum_mg'),rid
  flags=rel[rid]['flags'];status='source_estimate' if after['sodyum_mg'] is not None else 'still_unknown'
  # Never promote to finished dish or remove other flags. Include unknown additional salt, brine and served side separately.
  scope='ingredient_sodium_estimate_only'
  if 'brine_sodium_retention_unknown' in flags:scope='brine_retention_unknown'
  elif rid=='MEB3-015' or old[rid].get('salt_notice') or any('tuz' in json.dumps(o,ensure_ascii=False).lower() for o in old[rid].get('allowed_open_rows',{}).values()) or any('salt' in w for w in old[rid].get('warnings',[])):scope='excludes_unquantified_added_salt'
  elif 'served_yogurt_quantity_unknown' in flags:scope='excludes_unquantified_served_yogurt'
  out.append(dict(id=rid,name=old[rid]['name'],status=status,scope=scope,sodium_ingredient_total_mg=round(after['sodyum_mg'],4) if after['sodyum_mg'] is not None else None,source_fills=fills,remaining=remaining,prior_flags=flags,finished_dish_sodium_mg=None,release_approved=False))
 assert len(out)==36
 print(collections.Counter(x['status'] for x in out));print(collections.Counter(x['scope'] for x in out if x['status']=='source_estimate'))
 for x in out:
  if x['status']=='still_unknown':print(x['id'],x['remaining'])
 (HERE/'sodium_recovery_v25_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 with (HERE/'sodium_recovery_v25_index.csv').open('w',encoding='utf-8',newline='') as fp:
  w=csv.writer(fp);w.writerow(['id','name','status','scope','sodium_ingredient_total_mg','remaining','release_approved'])
  for x in out:w.writerow([x['id'],x['name'],x['status'],x['scope'],x['sodium_ingredient_total_mg'],str(x['remaining']),False])
if __name__=='__main__':main()
