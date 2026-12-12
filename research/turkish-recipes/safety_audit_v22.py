"""V22 independent safety audit; never changes V21 or core data, never approves publication."""
import collections,copy,csv,json
from pathlib import Path
import portion_v21 as v
HERE=Path(__file__).resolve().parent
K=v.KEYS
MASS=('su_g','protein_g','yag_g','karbonhidrat_g','lif_g')
FATS=('doymus_yag_g','tekli_doymamis_g','coklu_doymamis_g')
def read(f):return json.loads((HERE/f).read_text(encoding='utf-8'))
def write(f,obj):(HERE/f).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def known(p,ks):return all(p.get(k) is not None for k in ks)
def profile_flags(p):
    issues=[]
    if known(p,MASS) and sum(p[k] for k in MASS)>103:issues.append('ingredient_mass_over_103')
    if known(p,('seker_g','karbonhidrat_g')) and p['seker_g']>1.02*p['karbonhidrat_g']+.1:issues.append('ingredient_sugar_exceeds_carbs')
    if known(p,FATS+('yag_g',)) and sum(p[k] for k in FATS)>1.02*p['yag_g']+.1:issues.append('ingredient_fatty_acids_exceed_fat')
    if any(x is not None and x<0 for x in p.values()):issues.append('ingredient_negative')
    if p.get('su_g') is not None and p['su_g']>100:issues.append('ingredient_water_over_100')
    return issues
# Direct source-checked corrections. These are separate from prior results.
ROW_FIX={
 ('MEB1-131',2):('BLS_4_0:U291132',400,'MEB p131 explicitly 100g cooked meat PER PERSON x four; cooked leg profile'),
 ('MEB1-043',4):('BLS_4_0:G570132',None,'source boiled corn, not raw'),
 ('MEB1-087',1):('BLS_4_0:C219232',None,'source boiled cracked wheat, cooked durum proxy'),
 ('MEB1-091',9):('BLS_4_0:U867132',None,'source lean boiled lamb; cooked shoulder proxy (cut unspecified)'),
 ('MEB1-211',1):('BLS_4_0:U291132',None,'source boiled shredded beef shank; cooked profile not raw veal shoulder'),
 ('MEB3-007',10):('USDA_SR:173424',None,'source boiled eggs'),
 ('MEB3-263',1):('USDA_SR:173424',None,'source boiled eggs before frying'),
 ('MEB3-025',16):('USDA_SR:170427',None,'source green pepper, not red'),
 ('MEB3-027',15):('USDA_SR:169976',None,'source white cabbage, not Chinese cabbage'),
}
# Replace inconsistent same-food source profiles with internally plausible alternatives.
PROFILE_FIX={
 'USDA_SR:172217':('BLS_4_0:M111300','whole milk 3.5% pasteurised alternative; prior sugar > available carbohydrate'),
 'USDA_SR:170108':('BLS_4_0:G543100','red sweet pepper alternative; prior sugar > available carbohydrate'),
 'USDA_SR:169291':('BLS_4_0:G582100','courgette alternative; prior sugar > available carbohydrate'),
 'BLS_4_0:T104100':('USDA_SR:174182','European anchovy raw; previous mass 109.1g/100g; missing vitamin D retained'),
 'BLS_4_0:U121100':('USDA_SR:171739','lean beef sirloin raw alternative; previous mass 103.3g/100g'),
}
# Ambiguities cannot be resolved by silently deleting ingredients or using another plant.
MANUAL_HOLD={
 'MEB2-037':['two flour rows 1000g and 1100g; MEB method makes only one dough; alternative totals calculated, not chosen'],
 'MEB3-027':['lettuce/cabbage listed twice; unclear if additional garnishes or reserved from main ingredients'],
 'MEB1-147':['dried apricot is explicitly stone-in and boiled; edible fraction and weight state unresolved'],
 'MEB2-143':['cooked soft yufka matched to uncooked phyllo; cooked sheet weight/profile unresolved'],
 'MEB3-041':['ekşimik curd product from cooked yogurt; cottage cheese proxy uncertain'],
 'MEB3-111':['1.2L boiling water discarded and nettles squeezed; raw vitamin C cannot be exposed as final portion'],
 'MEB3-171':['literature madimak iron 37.4mg/100g high; independent replicate needed; source serving includes garlic yogurt absent from ingredient list'],
 'MEB3-185':['pickled Smilax model does not measure retained brine sodium'],
 'MEB1-055':['cornelian cherry tarhana uses red currant proxy; different species and salt concentration estimated'],
 'MEB1-057':['cornelian cherry tarhana uses red currant proxy; different species and salt concentration estimated'],
 'MEB3-137':['sea fennel source header/basis inconsistent; provisional profile'],
 'MEB2-269':['ash water mineral/alkali not included'],
 'MEB2-087':['nigella seed excluded; package weight and mixture not known'],
 'MEB2-215':['2kg kaymak explicitly listed; preparation and batch yield must be verified, no servings'],
 'MEB3-149':['Scolymus root represented by leaf data, distinct edible part; oil split model'],
 'MEB1-245':['Scolymus edible part not confirmed; leaf data proxy'],
 'MEB3-005':['Scolymus leaf/root distinction not confirmed'],
}
def main():
    base=read('portion_v21_results.json'); old={x['id']:x for x in base}; v13={x['id']:x for x in read('cooked_v13_results.json')}
    sm=read('standard_measure_v15.json'); source=read('source_review_v16.json'); batch=v.read_batch()
    for f in ('source_review_v16.json','source_alias_v17.json','source_bilingual_v18.json','batch_overlay_v19.json','batch_overlay_v20.json','batch_overlay_v21.json'):
        for rid,rs in read(f)['rows'].items():sm['rows'].setdefault(rid,{}).update(rs)
    for f in ('batch_overlay_v20.json','batch_overlay_v21.json'):
        for rid,extras in read(f).get('extra_components',{}).items():sm['extra_components'].setdefault(rid,[]).extend(extras)
    reviewed=source['oil_review']
    for rid,rs in batch['existing_oil_review'].items():reviewed.setdefault(rid,{}).update(rs)
    for rid,rs in batch['scenario_rows'].items():v.SCEN.setdefault(rid,{}).update(rs)
    for rid,rs in batch['profile_overrides'].items():
        for n,s in rs.items():v.SWAPS[(rid,int(n))]=s
    for rid,rs in reviewed.items():
        for n,s in rs.items():
            if s['kind']=='frying_medium':v.FRY_ROWS[(rid,int(n))]=s['note']
            elif s['kind']=='estimated_absorption':v.FRY_ROWS.pop((rid,int(n)),None)
    R=v.run(sm); foods=v.b.core_foods()
    results=[]; fixes=[]; issues=collections.Counter(); beforechecks=0
    for r in R:
        rid=r['id']; x=old[rid]; row=copy.deepcopy(x)
        hard=bool(x['open_rows']); extra=copy.deepcopy(sm['extra_components'].get(rid,[]))
        fry={n for (i,n) in v.FRY_ROWS if i==rid}
        rowflags=[]; changes=[]
        if not hard:
            before,mass,*_=v.totals(r,extra,foods,fry)
            for k,b in before.items():
                expected=x['raw_ingredient_total'][k]
                assert (b is None)==(expected is None),(rid,k,b,expected)
                if b is not None:assert abs(b-expected)<.00006,(rid,k,b,expected); beforechecks+=1
        t2=copy.deepcopy(r)
        # Apply swaps already in V21 for row audits.
        for t in t2['row_trace']:
            n=t['row']; fid=t['food_id']; oldg=t['g']
            existing=v.SWAPS.get((rid,n))
            effective=dict(existing['per100']) if existing and fid==existing['old'] else t['per100']
            effective_id=existing['new'] if existing and fid==existing['old'] else fid
            if n not in fry:
                for flag in profile_flags(effective):rowflags.append(dict(row=n,food_id=effective_id,flag=flag))
            action=ROW_FIX.get((rid,n))
            if not action and effective_id in PROFILE_FIX:
                f,reason=PROFILE_FIX[effective_id];action=(f,None,reason)
            if action:
                f,g,reason=action;t['food_id']=f;t['g']=g if g is not None else oldg
                t['per100']={k:v.num(foods[f].get(k)) for k in K}
                changes.append(dict(row=n,old_food_id=effective_id,new_food_id=f,old_g=oldg,new_g=t['g'],reason=reason))
        if changes:fixes.append(dict(id=rid,changes=changes))
        row['v22_corrected_rows']=changes;row['v22_ingredient_issues_before']=rowflags
        row['v22_manual_hold']=list(MANUAL_HOLD.get(rid,[]))
        if any(t['food_id']=='BLS_4_0:G261100' for t in r['row_trace']):
            row['v22_manual_hold'].append('Nettle raw vitamin C 333mg/100g in BLS, independent fresh measurements 0.58-25.66 and other study 6.6-11; do not present as finished dish; see PMC8065540 and PMC4745470')
        if any(t['food_id']=='RES_V20:MADIMAK' for t in r['row_trace']):
            row['v22_manual_hold'].append('Madimak 37.4mg iron/100g in one source; independent validation needed, not assumed zero or representative')
        if hard:
            row['v22_status']='incomplete';row['v22_release_approved']=False;results.append(row);continue
        tot,mass,fills,maxp,low,skipped=v.totals(t2,extra,foods,fry)
        c29=all(z is not None for z in tot.values())
        if c29:q,ok,per100=v.checks(tot,mass,maxp)
        else:q,ok=v.partial_qc(tot,mass,maxp);per100={k:z/mass*100 if z is not None else None for k,z in tot.items()}
        row['v22_raw_ingredient_total']={k:v.rd(z) if z is not None else None for k,z in tot.items()}
        row['v22_raw_ingredient_mass_g']=v.rd(mass,1)
        row['v22_raw_ingredient_per100']={k:v.rd(z) if z is not None else None for k,z in per100.items()}
        row['v22_complete_29']=c29;row['v22_qc']=q;row['v22_qc_pass']=ok
        s=x['servings']
        row['v22_raw_per_portion_max']={k:v.rd(z/s['min']) if z is not None and s else None for k,z in tot.items()}
        row['v22_raw_per_portion_min']={k:v.rd(z/s['max']) if z is not None and s else None for k,z in tot.items()}
        after=[]
        for t in t2['row_trace']:
            n=t['row']
            if n in fry:continue
            sw=v.SWAPS.get((rid,n));p=dict(sw['per100']) if sw and t['food_id']==sw['old'] else t['per100']
            for flag in profile_flags(p):after.append(dict(row=n,food_id=t['food_id'],flag=flag))
        for e in extra:
            ep={k:v.num(foods[e['food_id']].get(k)) for k in K}
            for flag in profile_flags(ep):after.append(dict(row=e['row'],food_id=e['food_id'],flag=flag,extra_component=True))
        row['v22_ingredient_issues_after']=after
        # Preserve source numbers separately; no display of sodium if added salt/retained brine unknown.
        sodium_unknown=bool(tot.get('sodyum_mg') is None or x['salt_notice'] or any('salt' in w for w in x['warnings']) or any('tuz' in json.dumps(o,ensure_ascii=False).lower() or 'salt_without_amount' in json.dumps(o).lower() for o in x['allowed_open_rows'].values()) or rid=='MEB3-185')
        flags=[]
        if not ok:flags.append('qc_failed')
        if after:flags.append('ingredient_profile_inconsistent')
        if not c29:flags.append('unknown_micronutrients')
        if not s:flags.append('no_source_serving')
        if s and tot['enerji_kcal'] is not None and tot['enerji_kcal']/s['min']>1000:flags.append('source_portion_energy_review')
        if s and any(tot.get(k) is not None and tot[k]/s['min']>lim for k,lim in v.UL.items()):flags.append('micronutrient_review')
        if sodium_unknown:flags.append('sodium_incomplete')
        if x.get('frying_oil') or 'v16_oil_consumption_uncertain' in x.get('review',[]):flags.append('oil_absorption_uncertain')
        if x.get('allowed_open_rows'):flags.append('excluded_ingredients')
        if any('proxy' in w or 'reference_mass' in w or 'low_confidence' in w or 'unsourced' in w for w in x.get('warnings',[])) or changes:flags.append('estimated_or_proxy_inputs')
        if row['v22_manual_hold']:flags.append('manual_source_review')
        # Check every nutrient when reusing cooked result, not just mass and energy.
        cooked=x.get('cooked_per100')
        if cooked:
            prev=v13[rid]['raw_total']
            if any((prev.get(k) is None)!=(tot[k] is None) or (tot[k] is not None and abs(tot[k]-prev[k])>max(.001,abs(prev[k])*.005)) for k in K) or abs(v13[rid]['raw_mass_g']-mass)>.005*mass:
                cooked=None;flags.append('cooked_recompute_required')
        if not cooked:flags.append('no_verified_cooked_yield')
        row['v22_cooked_per100']=cooked
        row['v22_sodium_complete']=not sodium_unknown
        row['v22_sodium_status']='unknown_or_subtotal_only' if sodium_unknown else 'calculated_ingredient_sodium_not_measured'
        row['v22_flags']=flags
        row['v22_status']='research_hold' if any(f in flags for f in ('qc_failed','ingredient_profile_inconsistent','source_portion_energy_review','micronutrient_review','manual_source_review')) else 'research_estimate'
        row['v22_release_approved']=False
        # No final meal nutrition field when there is no cooked yield.
        row['v22_display_cooked_per100']=None
        row['v22_display_portion']=None
        # Duplicate flour alternative for sensitivity, no chosen value.
        if rid=='MEB2-037':
            alt={}
            for n in (1,10):
                tt,mm,*_=v.totals(t2,extra,foods,fry|{n});alt[str(n)]={'excluded_flour_row':n,'raw_energy_kcal':v.rd(tt['enerji_kcal']),'raw_mass_g':v.rd(mm,1)}
            row['v22_duplicate_flour_scenarios']=alt
        results.append(row)
        issues.update(flags)
    assert len(results)==525 and not any(x['v22_release_approved'] for x in results)
    assert len({x['id'] for x in results})==525
    counts=dict(recipe_count=len(results),v21_reproduced_nutrient_values=beforechecks,corrected_recipes=len(fixes),corrected_rows=sum(len(x['changes']) for x in fixes),input_complete=sum(x['v22_status']!='incomplete' for x in results),full_qc=sum(x.get('v22_complete_29',False) and x.get('v22_qc_pass',False) for x in results),partial_qc=sum(not x.get('v22_complete_29',False) and x.get('v22_qc_pass',False) for x in results),research_hold=sum(x['v22_status']=='research_hold' for x in results),research_estimate=sum(x['v22_status']=='research_estimate' for x in results),cooked_remaining=sum(bool(x.get('v22_cooked_per100')) for x in results),release_approved=0)
    write('safety_audit_v22_results.json',results)
    write('safety_audit_v22_summary.json',dict(metrics=counts,flag_counts=dict(issues),corrections=fixes,manual_hold={x['id']:x['v22_manual_hold'] for x in results if x['v22_manual_hold']}))
    with (HERE/'safety_audit_v22_index.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','status','flags','corrected_rows','input_energy_kcal','input_protein_g','input_fat_g','input_carbs_g','release_approved'])
        for x in results:
            t=x.get('v22_raw_ingredient_total',{});w.writerow([x['id'],x['name'],x['v22_status'],';'.join(x.get('v22_flags',[])),str([r['row'] for r in x['v22_corrected_rows']]),t.get('enerji_kcal'),t.get('protein_g'),t.get('yag_g'),t.get('karbonhidrat_g'),False])
    print(json.dumps(counts,indent=2));print(dict(issues))
if __name__=='__main__':main()
