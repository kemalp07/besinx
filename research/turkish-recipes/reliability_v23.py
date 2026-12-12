"""V23: source-method audit, nutrient-specific reliability, no release approval."""
import json,csv,collections
from pathlib import Path
import portion_v21 as v
HERE=Path(__file__).resolve().parent
def read(n):return json.loads((HERE/n).read_text(encoding='utf-8'))
def write(n,o):(HERE/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
RAW_ASSEMBLY={
 'MEB2-117': 'Source combines cooked bread, oil, spices; olive garnish not quantified; base only',
 'MEB2-179': 'Source crushes dried mulberry and walnut, presses to shape; no heat or liquid added',
 'MEB3-107': 'Source mixes tahini, lemon, garlic, oil and seasoning; pickle/olive garnish excluded from base',
 'MEB3-197': 'Source mixes prepared bread, cheese, vegetables, oil; optional salt not quantified; base only',
}
EXTRA_MANUAL={
 'MEB2-005':'Source method serves mixture wrapped in grape leaves; leaf weight not in ingredient list; source water unquantified',
 'MEB2-017':'Source does not state pasta cooking step or cooked yield; raw dough calculation not final meal',
 'MEB2-213':'Flour paste prepared in boiling water; finished water retention not established',
 'MEB2-117':'Olive garnish unquantified; base calculation only',
 'MEB3-107':'Pickle/olive garnish unquantified; base calculation only',
 'MEB3-151':'Pickle/vegetable/olive garnish unquantified; base calculation only',
}
def main():
 a=read('safety_audit_v22_results.json'); facts=read('source_method_screen_v23.json')['recipes']
 rows=[];ct=collections.Counter();sodium=collections.Counter(); oil=collections.Counter();status=collections.Counter()
 for r in a:
  rid=r['id'];f=facts.get(rid,{});flags=set(r.get('v22_flags',[]));hold=list(r.get('v22_manual_hold',[]));s=r.get('servings')
  x=dict(id=rid,name=r['name'],source_url=r['source_url'],status=r['v22_status'],source_screen=f,release_approved=False)
  if r['v22_status']=='incomplete':
   x['reliability_status']='incomplete';x['open_rows']=r['open_rows'];rows.append(x);status['incomplete']+=1;continue
  t=r['v22_raw_ingredient_total'];raw=r['v22_raw_ingredient_per100']
  if rid in EXTRA_MANUAL:hold.append(EXTRA_MANUAL[rid])
  yr=f.get('unlisted_yogurt_review')
  if yr=='unquantified_served_side':
   flags.add('served_yogurt_quantity_unknown');hold.append('Source method serves yogurt, amount absent; base subtotal excludes yogurt')
  elif yr:flags.add('optional_yogurt_variant_excluded')
  dr=f.get('drain_review')
  if dr in ('discarded_cooking_liquid','filling_liquid_drained','soak_and_cooking_liquid_drained','cheese_drained','fruit_soaking_liquid_drained'):
   flags.add('water_or_nutrient_loss_unquantified')
  if dr=='brine_rinse_retention_unknown':flags.add('brine_sodium_retention_unknown')
  br=f.get('brine_review')
  if br in ('brine_rinse_retention_unknown','brined_leaf_retention_review','pickling_retention_unknown'):flags.add('brine_sodium_retention_unknown')
  elif br in ('salted_anchovy_profile_used_product_variability','pickled_pepper_profile_used_product_variability'):flags.add('brined_product_sodium_variable')
  elif br in ('optional_pickle_side','serving_suggestion','unquantified_pickle_garnish'):flags.add('pickle_garnish_not_in_base')
  if 'syrup' in f.get('signals',[]):flags.add('syrup_retention_review')
  # Distinguish explicitly missing absorbed oil from amount scenarios and ordinary incorporated fat.
  oils=[]
  for source in ('v16_oil_review','v19_oil_review'):
   for n,z in r.get(source,{}).items():
    if z.get('kind') in ('estimated_absorption','frying_medium','applied','allocation_uncertain') or 'estimated_g' in z:
     oils.append(dict(row=n,source=source,kind=z.get('kind'),estimated_g=z.get('estimated_g'),listed_g=z.get('listed_g')))
  if rid=='MEB3-147':oils.append(dict(row='4',source='V13 SCEN',kind='estimated_absorption',estimated_g=45.4,listed_g=420))
  if rid=='MEB2-259':oils.append(dict(row='1',source='V13 SCEN',kind='allocation_uncertain',estimated_g=83.33,listed_g=250))
  if any(o['kind'] in ('estimated_absorption','frying_medium','allocation_uncertain','applied') for o in oils) or r.get('frying_oil'):
   flags.add('oil_absorption_uncertain')
  if oils:flags.add('oil_quantity_estimated_or_uncertain')
  x['oil_scenarios']=oils
  # Explicit sodium scope. A missing ingredient profile is not a known subtotal.
  unquant_salt=bool(r.get('salt_notice') or any('salt' in w for w in r.get('warnings',[])) or any('tuz' in json.dumps(z,ensure_ascii=False).lower() or 'salt_without_amount' in json.dumps(z).lower() for z in r.get('allowed_open_rows',{}).values()))
  if t['sodyum_mg'] is None:na='missing_ingredient_sodium'
  elif 'brine_sodium_retention_unknown' in flags:na='brine_retention_unknown'
  elif yr=='unquantified_served_side':na='base_subtotal_excludes_served_yogurt'
  elif unquant_salt:na='known_ingredient_subtotal_plus_unknown_added_salt'
  elif 'brined_product_sodium_variable' in flags:na='calculated_from_brined_product_proxy'
  elif 'pickle_garnish_not_in_base' in flags:na='base_excludes_pickle_garnish'
  else:na='calculated_ingredient_sodium'
  sodium[na]+=1
  if na!='calculated_ingredient_sodium':flags.add('sodium_requires_scope_notice')
  x['sodium']=dict(status=na,ingredient_total_mg=t['sodyum_mg'],source_serving_min=s['min'] if s else None,source_serving_max=s['max'] if s else None,
    final_dish_sodium_mg=None,added_salt_g=None,added_salt_sensitivity_mg_per_g=387.58 if unquant_salt and t['sodyum_mg'] is not None and 'brine_sodium_retention_unknown' not in flags else None,
    note='USDA_SR:173468 salt table: 38758 mg Na/100g; sensitivity applies to salt actually retained, no default amount assumed.')
  # Retain historic totals for research only, never infer missing nutrients as zero.
  x['ingredient_total']=t;x['ingredient_per100']=raw
  y=r.get('v22_cooked_per100')
  if rid in RAW_ASSEMBLY:
   x['assembled_base_per100']={**raw}
   x['assembled_base_note']=RAW_ASSEMBLY[rid]+'; 100% mass assembly assumption, not measured.'
   if na!='calculated_ingredient_sodium':x['assembled_base_per100']['sodyum_mg']=None
   flags.add('source_checked_assembled_base')
  else:x['assembled_base_per100']=None
  x['cooked_yield_scenario']=y
  if y:x['cooked_yield_basis']='literature_analogue_not_measured'
  elif rid in RAW_ASSEMBLY:x['cooked_yield_basis']='no_thermal_assembly_base_only'
  else:x['cooked_yield_basis']='not_established'
  # Gate visibility of putative finished food profile, even when an old scenario exists.
  if hold or 'served_yogurt_quantity_unknown' in flags or r['v22_status']=='research_hold':
   tier='review_required'
  elif y:tier='cooked_analogue_estimate'
  elif rid in RAW_ASSEMBLY:tier='assembled_base_estimate'
  else:tier='ingredient_estimate_only'
  x['reliability_status']=tier;x['manual_notes']=hold;x['flags']=sorted(flags)
  x['finished_per100_display']=None;x['finished_portion_display']=None
  status[tier]+=1;ct.update(flags);oil.update(o['kind'] for o in oils)
  rows.append(x)
 assert len(rows)==525 and len({r['id'] for r in rows})==525
 assert all(not x['release_approved'] for x in rows)
 assert all(x.get('finished_per100_display') is None for x in rows)
 assert all(x['ingredient_total']==next(r['v22_raw_ingredient_total'] for r in a if r['id']==x['id']) for x in rows if x['reliability_status']!='incomplete')
 write('reliability_v23_results.json',rows)
 summary=dict(version=23,recipe_status=dict(status),sodium_status=dict(sodium),flag_counts=dict(ct),oil_rows_by_kind=dict(oil),source_method_screen=read('source_method_screen_v23.json')['counts'],release_approved=0)
 write('reliability_v23_summary.json',summary)
 with (HERE/'reliability_v23_index.csv').open('w',encoding='utf-8',newline='') as fp:
  w=csv.writer(fp);w.writerow(['id','name','status','sodium_status','sodium_ingredient_total_mg','yield_basis','flags','release_approved'])
  for x in rows:w.writerow([x['id'],x['name'],x['reliability_status'],x.get('sodium',{}).get('status'),x.get('sodium',{}).get('ingredient_total_mg'),x.get('cooked_yield_basis'),';'.join(x.get('flags',[])),False])
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
