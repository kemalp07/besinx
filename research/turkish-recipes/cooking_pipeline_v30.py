"""V30: ingredient-stage retention pipeline. No changes to existing core or V22 results."""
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

from cooked_v12 import KMAP,F,M,G
RAW_ASSEMBLY={'MEB2-117','MEB2-179','MEB3-107','MEB3-197'}
SUPPLEMENT_GROUPS={'RES_V20:LOWFAT_WHITE_CHEESE':'cheese','RES_V20:KALDIRIK':'veg_leafy','RES_V20:MALLOW':'veg_leafy','RES_V20:MADIMAK':'veg_leafy','RES_V20:CIRIS':'veg_leafy','RES_V21:SMILAX':'veg_leafy','RES_V21:SCOLYMUS':'veg_leafy','RES_V21:SAKARCA':'veg_leafy','RES_V21:SEA_FENNEL':'veg_leafy','RES_V20:TARHANA':'cereal','RES_V21:GOCE_TARHANA':'cereal','RES_V21:CORNEL_TARHANA':'cereal','RES_V20:KAYMAK':'dairy_liquid','RES_V20:GARLIC_YOGURT':'dairy_liquid','RES_V20:DRIED_MULBERRY':'fruit_dried','RES_V21:DRY_YUFKA':'precooked','RES_V21:DRY_OKRA':'veg_other','RES_V21:DRY_PUMPKIN':'veg_other','RES_V21:DRY_EGGPLANT':'veg_other','RES_V21:SUCUK':'precooked','RES_V19:NAR_EKSISI':'fruit','RES_V10:PEPPER_PASTE':'veg_other'}
def group(fid,foods):
 if fid in G:return G[fid],'existing_food_map'
 if fid in SUPPLEMENT_GROUPS:return SUPPLEMENT_GROUPS[fid],'supplement_food_map'
 x=foods.get(fid)
 if not x:return 'unknown','no_group'
 alt=x.get('alt_grup','');name=x.get('ad_en','').lower()
 if x.get('durum')=='pismis':
  if alt.startswith('BAK_'):return 'legume_precooked','core_category'
  return 'precooked','core_cooked_state'
 if alt=='SEB_YAPRAK':return 'veg_leafy','core_category'
 if alt.startswith('SEB_'):
  if 'potato' in name and 'sweet' not in name:return 'potato','core_category'
  if 'tomato' in name:return 'tomato','core_category'
  if any(w in name for w in ('carrot','beetroot','celeriac','turnip','radish','parsnip')):return 'veg_root','core_category_analogue'
  return 'veg_other','core_category'
 if alt=='TAH_PIRINC':return 'rice','core_category'
 if alt=='TAH_MAKARNA':return 'pasta','core_category'
 if alt=='TAH_EKMEK':return 'precooked','core_category'
 if alt.startswith('TAH_'):return 'cereal','core_category'
 if alt.startswith('BAK_'):return ('legume_red_lentil' if 'red lentil' in name else 'legume_dry'),'core_category'
 if alt=='ET_KUMES':return 'poultry','core_category'
 if alt=='ET_BALIK':return 'fish_lean','core_category_analogue'
 if alt=='ET_YUMURTA':return 'egg','core_category'
 if alt in ('ET_KIRMIZI','ET_SAKATAT'):
  if 'lamb' in name or 'mutton' in name:return 'lamb','core_category'
  if 'veal' in name:return 'veal','core_category'
  if 'beef' in name:return 'beef','core_category'
  return 'unknown','unknown_animal'
 if alt=='SUT_PEYNIR':return 'cheese','core_category'
 if alt.startswith('SUT_'):return 'dairy_liquid','core_category'
 if alt=='MEY_KURU':return 'fruit_dried','core_category'
 if alt.startswith('MEY_'):return 'fruit','core_category'
 if alt.startswith('KY_'):return 'nut','core_category'
 if alt.startswith(('SEK_','BAH_','YAG_','ICE_')):return 'none','no_specific_retention_group'
 return 'unknown','no_group'
def effective(rr,extra,foods,fry):
 out=[]
 items=[(t['row'],t['food_id'],t['g'],dict(t['per100']),'row') for t in rr['row_trace']]
 items += [(e['row'],e['food_id'],e['g'],{k:v.num(foods[e['food_id']].get(k)) for k in v.KEYS},'extra') for e in extra]
 for n,fid,g,p,kind in items:
  if kind=='row' and n in fry:continue
  sc=v.SCEN.get(rr['id'],{}).get(str(n))
  if kind=='row' and sc and abs(g-sc['from_g'])<1e-6:g=sc['g']
  sw=v.SWAPS.get((rr['id'],n))
  if kind=='row' and sw and fid==sw['old']:fid=sw['new'];p=dict(sw['per100'])
  for k,s in v.FILLS.get(fid,{}).items():
   if p.get(k) is None:p[k]=s['value']
  out.append((n,fid,g,p,kind))
 return out
def main():
 old={r['id']:r for r in a.read('safety_audit_v22_results.json')}; rel={r['id']:r for r in a.read('reliability_v23_results.json')}; targets={rid for rid,r in old.items() if r.get('v22_raw_ingredient_total')}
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
 R=v.run(sm);foods=v.b.core_foods();out=[];baseline_checks=0
 methods=a.read('method_classes_v13.json')['recipes'];new=a.read('method_classes_v30.json')['recipes'];assert not set(methods)&set(new);methods.update(new)
 expected={r['id']:r for r in a.read('science_audit_v26_results.json')}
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
   if b is not None:assert abs(b-exp)<.00006,(rid,k);baseline_checks+=1

  # V25 sodium additions exactly as recorded, and V26 targeted source fixes.
  fills=[];changes=[]
  for t in rr['row_trace']:
   n=t['row'];fid=t['food_id'];q=t['per100']
   if n in fry:continue
   # Source says peppers cut in large pieces: fresh red sweet pepper, not powder.
   if rid=='MEB3-241' and n==1:
    assert fid=='USDA_SR:171329' and t['g']==500
    t['food_id']='BLS_4_0:G543100';q={k:v.num(foods[t['food_id']].get(k)) for k in v.KEYS};t['per100']=q;fid=t['food_id']
    changes.append({'row':n,'kind':'fresh_vs_spice','old_food_id':'USDA_SR:171329','new_food_id':fid,'source_url':old[rid]['source_url'],'note':'MEB method cuts red peppers into large pieces; source unlisted added salt and water also noted.'})
   if fid=='RES_V21:SMILAX':
    # Source measured dry matter 15.2%; protein 7.28% of dry matter. Use coherent raw asparagus dry solid ratio for model fat, fibre and ash.
    p0=foods['USDA_SR:168389'];dm=15.2;protein=7.28*dm/100
    scale=dm/(100-float(p0['su_g']));fat=float(p0['yag_g'])*scale;fibre=float(p0['lif_g'])*scale
    ash=(100-sum(float(p0[k]) for k in ('su_g','protein_g','yag_g','karbonhidrat_g','lif_g')))*scale
    assert ash>=0
    ch=dm-protein-fat-fibre-ash
    vals={'su_g':100-dm,'protein_g':protein,'yag_g':fat,'lif_g':fibre,'karbonhidrat_g':ch,'enerji_kcal':4*(protein+ch)+9*fat+2*fibre}
    assert abs(sum(vals[k] for k in ('su_g','protein_g','yag_g','lif_g','karbonhidrat_g'))+ash-100)<1e-8
    oldvals={k:q[k] for k in vals};q.update(vals)
    changes.append({'row':n,'kind':'smilax_mass_model','old':oldvals,'new':vals,'ash_model_g_per100':ash,'source_url':'https://ijnes.org/index.php/ijnes/article/download/340/311/949','note':'Measured dry matter/protein retained; same analogue food now uses internally coherent USDA asparagus dry solids (not direct Smilax assay).'})
   if fid=='RES_V20:CIRIS':
    # Another publication of the Eremurus analysis reports 0.12g rather than 1.22g protein; closure with ash and energy favour 0.12.
    oldval=q['protein_g'];q['protein_g']=.12
    q.update({'sodyum_mg':1.48,'potasyum_mg':263,'kalsiyum_mg':76,'magnezyum_mg':15.23,'fosfor_mg':42.8,'demir_mg':2.42,'cinko_mg':.36,'vit_c_mg':129.4})
    changes.append({'row':n,'kind':'ciris_source_discrepancy','old_protein':oldval,'new_protein':.12,'source_url':'https://www.academia.edu/87891074/Foxtail_lilly_Eremurus_spectabilis_M_Bieb_as_Priority_Species_of_Biodiversity_for_Food_and_Nutrition_Project_of_Turkey','note':'Published tables disagree 0.12 versus 1.22g; 0.12g coherent with published 25.9 kcal and mass incl ash; alternate scenario, not definitive. Raw minerals and C from Table 2.'})
   spec=FILL.get(fid) if fid!='RES_V20:TARHANA' else TARHANA.get(rid)
   if q.get('sodyum_mg') is None and spec:
    val,url,note=spec;q['sodyum_mg']=val;fills.append({'row':n,'food_id':fid,'value':val,'source_url':url,'note':note})
  after,mass,fills2,maxp,low,skipped=v.totals(rr,extra,foods,fry)
  t={k:v.rd(z) if z is not None else None for k,z in after.items()}
  if not changes:assert all(before[k]==after[k] for k in v.KEYS if k!='sodyum_mg'),rid

  # Verify V26 ingredient-level values before applying any cooking assumptions.
  for k,z in t.items():assert z==expected[rid]['input_total'][k],(rid,k,z,expected[rid]['input_total'][k])
  items=effective(rr,extra,foods,fry);cls=methods.get(rid);trace=[]
  accum={k:0.0 for k in v.KEYS};unknown=set();rawcheck={k:0.0 for k in v.KEYS}
  for n,fid,g,p,kind in items:
   grp,gb=group(fid,foods)
   cond=None if cls is None else cls['rows'].get(str(n),cls.get('groups',{}).get(grp,cls['default']))
   # pre-cooked ingredients are not assumed raw or exempt from further cooking; no factor if no reheating map.
   code=None;analog=False;factor={}
   if cond and cond!='raw' and grp in M:
    c=M[grp].get(cond)
    if c:code=c.rstrip('a');analog=c.endswith('a');factor=F[code]['values']
   if grp=='precooked' and cond and cond!='raw':gb+=';additional_heat_unmodeled'
   row_total={};ret={};mineral_conservation=[]
   for k in v.KEYS:
    val=p.get(k)
    contribution=val*g/100 if val is not None else None
    row_total[k]=contribution
    if contribution is None:rawcheck[k]=None
    elif rawcheck[k] is not None:rawcheck[k]+=contribution
    if contribution is None or cond is None:outv=None
    elif cond=='raw':outv=contribution
    elif contribution==0:outv=0.0
    elif k in KMAP and code:outv=contribution*factor[KMAP[k]]/100
    elif k in ('enerji_kcal','protein_g','yag_g','karbonhidrat_g','lif_g','seker_g','doymus_yag_g','tekli_doymamis_g','coklu_doymamis_g','kolesterol_mg'):outv=contribution # provisional conservation scenario; not measured
    elif fid in ('BLS_4_0:N110000','USDA_SR:173468') and k in KMAP:outv=contribution # retained water/salt conditional
    elif grp in ('none','precooked') and k in ('sodyum_mg','potasyum_mg','kalsiyum_mg','magnezyum_mg','fosfor_mg','demir_mg','cinko_mg') and cond in ('simmer','braise','heat','saute','bake','pilaf') and not any('discard' in w or 'drain' in w or 'brine' in w or 'loss' in w for w in cls.get('warnings',[])):
     outv=contribution;mineral_conservation.append(k) # explicitly conditional heat-stable minerals, if retained ingredient no physical loss
    else:outv=None
    if cls and ('discard_water_row_'+str(n)) in cls.get('warnings',[]):outv=0 if k!='su_g' else None
    if cls and ('salt_in_drained_water_row_'+str(n)) in cls.get('warnings',[]) and k=='sodyum_mg':outv=None # water discarded, but water-borne losses are modeled on leaf separately
    ret[k]=outv
    if outv is None:unknown.add(k)
    else:accum[k]+=outv
   trace.append(dict(row=n,component=kind,food_id=fid,g=g,food_group=grp,group_basis=gb,method=cond,retention_code=code,retention_analogue=analog,conditional_mineral_conservation=mineral_conservation,raw_contribution={k:v.rd(z) for k,z in row_total.items()},retained_contribution={k:v.rd(z) for k,z in ret.items()}))
  for k,z in rawcheck.items():assert (z is None and t[k] is None) or (z is not None and t[k] is not None and abs(z-t[k])<.00006),(rid,k)
  tt={k:None if k in unknown else v.rd(accum[k]) for k in v.KEYS}
  for k,z in tt.items():
   if z is not None and t[k] is not None:assert z<=t[k]+.0001,(rid,k,z,t[k])
  cm=None;yb=None;per100=None
  # Existing analogue yield only where V22 had verified all 29 matching inputs. Never use raw mass for a cooked food.
  if cls and rid in RAW_ASSEMBLY:cm=mass;yb='assembly_base_mass_assumption'
  elif cls and old[rid].get('v22_cooked_per100') and not changes and not fills:
   cm=old[rid]['v22_cooked_per100']['cooked_mass_g'];yb='existing_bognar_analogue_yield'
  if cm and cm>0:per100={k:None if z is None else v.rd(z/cm*100) for k,z in tt.items()}
  # Ingredient-only water after heating is unknown. Do not infer cooked concentration from missing yield.
  if per100 and yb!='assembly_base_mass_assumption':per100['su_g']=None
  sodium_notice=any('sodium' in f or 'salt' in f or 'brine' in f for f in expected[rid]['flags']) or bool(cls and any('salt' in w or 'brine' in w for w in cls.get('warnings',[])))
  if per100 and sodium_notice:per100['sodyum_mg']=None
  blocked=bool(cls and cls.get('confidence','').endswith('_v30') and cls.get('blockers'))
  if blocked:
   tt={k:None for k in v.KEYS};unknown=set(v.KEYS);per100=None;cm=None;yb=None
  ss=old[rid]['servings']
  perportion={k:None if z is None or not ss else v.rd(z/ss['min']) for k,z in tt.items()} if cls else None
  out.append(dict(id=rid,name=old[rid]['name'],source_url=old[rid]['source_url'],method_status=('source_reviewed_blocked' if blocked else 'source_classified_scenario') if cls else 'source_review_needed',method_provenance=cls,ingredient_rows=trace,raw_input_total=t,retention_adjusted_total=tt if cls else None,known_retained_subtotal={k:v.rd(z) for k,z in accum.items()} if cls else None,unknown_retention_or_input_nutrients=sorted(unknown) if cls else [],retention_adjusted_portion_max=perportion,estimated_finished_mass_g=cm,yield_basis=yb,estimated_per100=per100,source_servings=ss,sodium_scope_notice=sodium_notice,flags=expected[rid]['flags'],notes=['Macro conservation is provisional; do not infer discarded solids/fat','Heated nutrients without RF remain null, including D/E/K where no factor','Multi-stage uses documented dominant analogue unless individual measured stage factors exist','No clinical or release approval'],release_approved=False))
 assert len(out)==482
 counts={'recipes':525,'calculable':482,'source_classified':sum(r['method_provenance'] is not None for r in out),'source_review_needed':sum(r['method_provenance'] is None for r in out),'incomplete':43,'new_source_classifications':len(new),'ingredient_rows':sum(len(r['ingredient_rows']) for r in out),'classified_ingredient_rows':sum(len(r['ingredient_rows']) for r in out if r['method_provenance']),'rows_with_retention_code':sum(t['retention_code'] is not None for r in out for t in r['ingredient_rows']),'with_yield_scenario':sum(r['estimated_per100'] is not None for r in out),'release_approved':0}
 counts['newly_blocked_recipes']=[r['id'] for r in out if r['method_status']=='source_reviewed_blocked']
 counts['partial_method_scenarios']=[r['id'] for r in out if r['method_provenance'] and r['method_provenance'].get('confidence')=='meb_page_partial_method_scenario_v30']
 counts['conditional_mineral_rows']=sum(bool(t['conditional_mineral_conservation']) for r in out for t in r['ingredient_rows'])
 counts['known_retained_nutrients']={k:sum(r['retention_adjusted_total'] is not None and r['retention_adjusted_total'][k] is not None for r in out) for k in v.KEYS}
 (HERE/'cooking_pipeline_v30_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 (HERE/'cooking_pipeline_v30_summary.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2),encoding='utf-8')
 with (HERE/'cooking_pipeline_v30_index.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(['id','name','method_status','ingredient_rows','retention_code_rows','yield_basis','known_retained_nutrients','release_approved'])
  for x in out:w.writerow([x['id'],x['name'],x['method_status'],len(x['ingredient_rows']),sum(t['retention_code'] is not None for t in x['ingredient_rows']),x['yield_basis'],sum(z is not None for z in (x['retention_adjusted_total'] or {}).values()),False])
  for rid,r in old.items():
   if rid not in targets:w.writerow([rid,r['name'],'incomplete','','','','',False])
 print(json.dumps(counts,indent=2))
if __name__=='__main__':main()



