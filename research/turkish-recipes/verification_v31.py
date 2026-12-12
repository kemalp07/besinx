"""V31 verification corrections, reproducible from V30. Research only."""
import json,copy,csv,math
from pathlib import Path
P=Path(__file__).resolve().parent
CORRECTIONS={
'MEB2-037':(10,'USDA_SR:169761',1100.0,'Single dough: prefer explicitly weighed 1 kg flour (row 1); 10 cups in secondary dough list is duplicate alternative.'),
'MEB3-007':(2,'USDA_SR:175203',36.0,'Dressing beans are taken from the already cooked batch, not an additional quantity.'),
}
# Source headings checked in MEB HTML; the stated counts are not validated serving weights.
PORTION_IDS=set('MEB1-131 MEB1-147 MEB1-193 MEB1-213 MEB1-229 MEB1-233 MEB1-235 MEB1-237 MEB2-019 MEB2-027 MEB2-037 MEB2-067 MEB2-099 MEB2-101 MEB2-105 MEB2-125 MEB2-133 MEB2-141 MEB2-143 MEB2-157 MEB2-173 MEB2-183 MEB2-193 MEB2-201 MEB2-203 MEB2-221 MEB2-225 MEB2-237 MEB2-247 MEB2-249 MEB2-253 MEB2-263 MEB2-269 MEB2-277 MEB2-283 MEB2-287 MEB2-291 MEB3-027'.split())
MACROS=('enerji_kcal','protein_g','yag_g','karbonhidrat_g','lif_g','seker_g','doymus_yag_g','tekli_doymamis_g','coklu_doymamis_g','kolesterol_mg')
def rd(v):return round(v,4) if v is not None else None
def aggregate(rows,field,keys):
 return {k:None if any(y[field][k] is None for y in rows) else rd(sum(y[field][k] for y in rows)) for k in keys}
def main():
 old=json.loads((P/'cooking_pipeline_v30_results.json').read_text(encoding='utf8'))
 out=[]; n=0
 for x in old:
  r=copy.deepcopy(x);rid=r['id'];cl=r['method_provenance'];keys=list(r['raw_input_total'])
  history=copy.deepcopy(r['raw_input_total']);before=copy.deepcopy(r['retention_adjusted_total'])
  rows=r['ingredient_rows'];flags=list(cl.get('warnings',[]));blockers=list(cl.get('blockers',[]))
  if rid in CORRECTIONS:
   row,fid,g,note=CORRECTIONS[rid]
   hit=[y for y in rows if (y['row'],y['food_id'],y['g'])==(row,fid,g)]
   assert len(hit)==1
   r['source_correction']={'removed_duplicate':hit[0],'note':note,'source_url':r['source_url']}
   rows.remove(hit[0]);r['raw_input_total']=aggregate(rows,'raw_contribution',keys);n+=1
   for k,z in r['raw_input_total'].items():
    if z is not None and history[k] is not None:assert z<=history[k]+.002
   before=aggregate(rows,'retained_contribution',keys)
   if rid=='MEB3-007':blockers.remove('possible_duplicate_beans');flags.remove('possible_duplicate_beans')
  # Single source-specific pilot; Bognar Table 28 boil A for green beans, external yield table 0.93.
  # No extrapolation to other vegetables or multi-stage recipes.
  if rid=='MEB3-261':
   y=next(y for y in rows if y['row']==1 and y['food_id']=='USDA_SR:169961')
   a=y['raw_contribution']; b=y['retained_contribution']
   factors={'protein_g':.90,'yag_g':.90,'karbonhidrat_g':.90,'lif_g':.93,'seker_g':.90,'doymus_yag_g':.90,'tekli_doymamis_g':.90,'coklu_doymamis_g':.90,'vit_e_mg':1.,'vit_k_ug':.90}
   for k,f in factors.items():b[k]=rd(a[k]*f) if a[k] is not None else None
   # A proportional energy change from the macro losses, retaining original energy-system baseline.
   energy_loss=sum(c*(a[k]-b[k]) for k,c in [('protein_g',4),('yag_g',9),('karbonhidrat_g',4),('lif_g',2)])
   b['enerji_kcal']=rd(a['enerji_kcal']-energy_loss)
   before=aggregate(rows,'retained_contribution',keys)
   r['physical_transfer_pilot']={'source':'Bognar 2002 Table 28 boil A; green beans boiled fresh/frozen yield table 0.93','url':'https://publikationen.bibliothek.kit.edu/en/9642002','factors':factors,'note':'Sugar and fatty acid factors proportional to total carbohydrate and fat; energy change estimated using macro loss. Butter topping assumed retained; hot butter mass loss not modeled. Separate research scenario, not validated finished dish.'}
   r['physical_transfer_pilot']['estimated_mass_g']=rd(.93*y['g']+sum(t['g'] for t in rows if t is not y))
   r['physical_transfer_pilot']['estimated_per100']={k:rd(z/r['physical_transfer_pilot']['estimated_mass_g']*100) if z is not None else None for k,z in before.items()}
  r['v30_raw_input_total']=history
  if rid not in CORRECTIONS:assert r['raw_input_total']==history
  cl['warnings']=flags;cl['blockers']=blockers
  # All generations of blockers enforced. Preserve trace as research, never as finished dish.
  if 'qc_failed' in r['flags']:blockers.append('input_mass_not_evaluable')
  nominal=before if not blockers else {k:None for k in keys}
  r['known_retained_subtotal']= {k:rd(sum(y['retained_contribution'][k] or 0 for y in rows)) for k in keys}
  r['nominal_retention_scenario']=copy.deepcopy(nominal)
  # The V30 macro assumption is conservation, not a complete edible transfer model.
  # Unknown oil, brine, syrup, drain, optional broth and incomplete ingredients are explicit.
  transfer=[w for w in flags if any(s in w for s in ('drain','discard','fry','oil','fat','syrup','brine','marinade','squeez','infusion','broth','wash','storage','soak','missing_major','loss'))]
  # Do not promote a provisional conserved macro tuple to a final cooked result.
  r['macro_basis']='source_specific_transfer_pilot_not_measured' if r.get('physical_transfer_pilot') else 'raw_input_conservation_scenario_not_measured'
  r['physical_transfer_review_reasons']=transfer
  r['retention_adjusted_total']=copy.deepcopy(nominal)
  if blockers or (transfer and not r.get('physical_transfer_pilot')):
   for k in MACROS:r['retention_adjusted_total'][k]=None
  # Known-salt component is preserved for transparency. No numeric dish/portion sodium with scope warning.
  r['sodium_known_ingredient_scenario_mg']=nominal.get('sodyum_mg')
  r['sodium_label_tr']='Miktarı belirtilmeyen ilave tuz hariç; salamura/haşlama geçişi belirsiz olabilir' if r['sodium_scope_notice'] else 'Kaynak girdilerinden hesaplanan tahmin'
  if r['sodium_scope_notice']:r['retention_adjusted_total']['sodyum_mg']=None
  r['salt_free_claim']=False
  ss=r['source_servings']
  r['nominal_source_portion_max']={k:rd(z/ss['min']) if z is not None and ss else None for k,z in nominal.items()}
  high=rid in PORTION_IDS or (r['nominal_source_portion_max']['enerji_kcal'] or 0)>1000
  r['source_servings_heading_checked']=rid in PORTION_IDS
  r['portion_status']='not_reportable_source_count_needs_yield_review' if high else 'nominal_source_count_not_measured' if ss else 'no_source_count'
  r['retention_adjusted_portion_max']={k:rd(z/ss['min']) if z is not None and ss and not high else None for k,z in r['retention_adjusted_total'].items()}
  mass=r['estimated_finished_mass_g']
  if r.get('physical_transfer_pilot'):
   mass=r['physical_transfer_pilot']['estimated_mass_g'];r['yield_basis']='bognar_green_bean_analogue_and_topping_mass_assumption'
  # Only previously confirmed yield scenarios and explicit pilot retained; no raw denominator substituted for heat.
  if rid=='MEB3-239':
   assert all(y['method']=='raw' for y in rows)
   mass=sum(y['g'] for y in rows)
   r['yield_basis']='source_read_preboiled_components_cold_assembly'
  if blockers:mass=None
  r['estimated_finished_mass_g']=mass
  if not mass:r['yield_basis']=None
  r['estimated_per100']={k:rd(z/mass*100) if z is not None else None for k,z in r['retention_adjusted_total'].items()} if mass else None
  r['method_status']='source_reviewed_blocked' if blockers else 'source_classified_scenario'
  r['release_approved']=False
  r['unknown_retention_or_input_nutrients']=[k for k,z in r['retention_adjusted_total'].items() if z is None]
  if blockers:assert all(z is None for z in r['retention_adjusted_total'].values())
  if high:assert all(z is None for z in r['retention_adjusted_portion_max'].values())
  if r['sodium_scope_notice']:assert r['retention_adjusted_total']['sodyum_mg'] is None and r['retention_adjusted_portion_max']['sodyum_mg'] is None
  for k,z in r['retention_adjusted_total'].items():
   assert z is None or (math.isfinite(z) and z>=0 and (r['raw_input_total'][k] is None or z<=r['raw_input_total'][k]+.002))
  out.append(r)
 assert len(out)==482 and n==2
 assert sum(r['source_servings_heading_checked'] for r in out)==38
 assert all(r['method_status']=='source_reviewed_blocked' for r in out if r['method_provenance']['blockers'])
 summary={'recipes':525,'historical_calculable':482,'input_incomplete_original':43,'duplicate_corrections':n,'blocked':sum(r['method_status']=='source_reviewed_blocked' for r in out),'nominal_macro_scenario':sum(r['nominal_retention_scenario']['enerji_kcal'] is not None for r in out),'macro_scenarios_without_unresolved_transfer_flag':sum(r['retention_adjusted_total']['enerji_kcal'] is not None for r in out),'source_portions_checked':38,'portion_suppressed':sum(r['portion_status']=='not_reportable_source_count_needs_yield_review' for r in out),'sodium_scoped':sum(r['sodium_scope_notice'] for r in out),'yield_scenarios':sum(r['estimated_per100'] is not None for r in out),'yield_scenarios_with_nominal_energy':sum(r['estimated_per100'] is not None and r['estimated_per100']['enerji_kcal'] is not None for r in out),'release_approved':0}
 summary['physical_transfer_pilots']=sum(bool(r.get('physical_transfer_pilot')) for r in out)
 summary['known_retained_nutrients']={k:sum(r['retention_adjusted_total'][k] is not None for r in out) for k in keys}
 (P/'verification_v31_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
 (P/'verification_v31_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
 with (P/'verification_v31_index.csv').open('w',encoding='utf8',newline='') as f:
  w=csv.writer(f);w.writerow(['id','name','status','nominal_kcal','transfer_review','portion_status','sodium_scope','yield_basis','source_correction','release_approved'])
  for r in out:w.writerow([r['id'],r['name'],r['method_status'],r['nominal_retention_scenario']['enerji_kcal'],';'.join(r['physical_transfer_review_reasons']),r['portion_status'],r['sodium_scope_notice'],r['yield_basis'],bool(r.get('source_correction')),False])
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
