"""V26: complete mathematical and targeted scientific source audit. No changes to existing core or V22 results."""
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
  e=4*after['protein_g']+9*after['yag_g']+4*after['karbonhidrat_g']+2*after['lif_g']
  dev=abs(after['enerji_kcal']/e-1)
  masssum=sum(after[k] for k in ('su_g','protein_g','yag_g','karbonhidrat_g','lif_g'))/mass*100 if all(after[k] is not None for k in ('su_g','protein_g','yag_g','karbonhidrat_g','lif_g')) else None
  flags=list(rel[rid]['flags'])
  if rid=='MEB3-241':flags+=['unlisted_salt_and_water','fresh_pepper_corrected']
  if rid=='MEB2-257':flags+=['grape_solids_strained_unknown_retention']
  if any(c['kind']=='smilax_mass_model' for c in changes):flags+=['smilax_model_not_measured']
  if any(c['kind']=='ciris_source_discrepancy' for c in changes):flags+=['ciris_conflicting_published_protein']
  c29=all(z is not None for z in after.values())
  if c29:q,ok,_=v.checks(after,mass,maxp)
  else:q,ok=v.partial_qc(after,mass,maxp)
  ss=old[rid]['servings'];diag=[]
  if ss:
   if after['enerji_kcal']/ss['min']>1000:diag.append('portion_energy_review')
   for k,limit in v.UL.items():
    if after[k] is not None and after[k]/ss['min']>limit:diag.append(k)
  out.append(dict(id=rid,name=old[rid]['name'],input_total=t,mass_g=v.rd(mass,1),energy_deviation=dev,mass_components_per100=masssum,qc_pass=ok,complete_29=c29,source_corrections=changes,sodium_fills=fills,flags=flags,diagnostics=diag,release_approved=False))
 assert len(out)==482 and all(not r['release_approved'] for r in out)
 assert sum(bool(r['source_corrections']) for r in out)==8
 q=[r for r in out if r['mass_components_per100'] is not None]
 import statistics
 metrics={'recipes':525,'calculable':len(out),'incomplete':43,'baseline_values_reproduced':baseline_checks,'recipe_source_corrections':sum(bool(r['source_corrections']) for r in out),'energy_within_5_percent':sum(r['energy_deviation']<=.05 for r in out),'energy_within_10_percent':sum(r['energy_deviation']<=.1 for r in out),'median_energy_deviation':statistics.median(r['energy_deviation'] for r in out),'mass_over_100':sum(r['mass_components_per100']>100 for r in q),'mass_over_103':sum(r['mass_components_per100']>103 for r in q),'mass_evaluable':len(q),'full_qc':sum(r['complete_29'] and r['qc_pass'] for r in out),'partial_qc':sum(not r['complete_29'] and r['qc_pass'] for r in out),'qc_fail':sum(not r['qc_pass'] for r in out),'known_sodium_ingredient_total':sum(r['input_total']['sodyum_mg'] is not None for r in out),'release_approved':0}
 metrics['sugar_comparable']=sum(r['input_total']['seker_g'] is not None and r['input_total']['karbonhidrat_g'] is not None for r in out)
 metrics['fatty_acid_comparable']=sum(all(r['input_total'][k] is not None for k in ('doymus_yag_g','tekli_doymamis_g','coklu_doymamis_g','yag_g')) for r in out)
 metrics['unknown_nutrient_counts']=dict(collections.Counter(k for r in out for k,val in r['input_total'].items() if val is None))
 (HERE/'science_audit_v26_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 (HERE/'science_audit_v26_summary.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
 with (HERE/'science_audit_v26_index.csv').open('w',encoding='utf-8',newline='') as fp:
  w=csv.writer(fp);w.writerow(['id','name','input_status','energy_total_kcal','energy_deviation_percent','mass_components_per100','complete_29','qc_pass','sodium_ingredient_total_mg','correction_kinds','flags','release_approved'])
  for x in out:w.writerow([x['id'],x['name'],'calculable',x['input_total']['enerji_kcal'],round(x['energy_deviation']*100,3),x['mass_components_per100'],x['complete_29'],x['qc_pass'],x['input_total']['sodyum_mg'],';'.join(c['kind'] for c in x['source_corrections']),';'.join(x['flags']),False])
  for rid,x in old.items():
   if rid not in targets:w.writerow([rid,x['name'],'incomplete','','','','','','','','',False])
 # Preserve prior V25 values where same profile/mass unchanged.
 for item in a.read('sodium_recovery_v25_results.json'):
  rr=next(r for r in out if r['id']==item['id'])
  assert rr['input_total']['sodyum_mg']==item['sodium_ingredient_total_mg'],item['id']
 print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
