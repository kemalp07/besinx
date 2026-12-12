"""V24 policy: unquantified extra salt excluded from the base, never equated with salt-free."""
from pathlib import Path
import json,csv,math
HERE=Path(__file__).resolve().parent
NA_PER_G=387.58  # USDA_SR:173468; retained ordinary table salt, not brine.
TARGET='known_ingredient_subtotal_plus_unknown_added_salt'
def sodium_estimate(base_mg,retained_extra_salt_g=0,servings=None):
    # Research input calculation; not a cooked dish assay or clinical recommendation.
    if isinstance(retained_extra_salt_g,bool) or not isinstance(retained_extra_salt_g,(float,int)) or not math.isfinite(retained_extra_salt_g) or retained_extra_salt_g<0:
        raise ValueError('retained_extra_salt_g must be a finite nonnegative number')
    if base_mg is None:return None
    if not math.isfinite(base_mg) or base_mg<0:raise ValueError('invalid sodium subtotal')
    total=base_mg+NA_PER_G*retained_extra_salt_g
    if not math.isfinite(total):raise ValueError('sodium overflow')
    result={'known_ingredient_sodium_mg':round(base_mg,4),'retained_extra_salt_g':retained_extra_salt_g,'ingredient_sodium_with_extra_salt_mg':round(total,4),'per_portion_min_mg':None,'per_portion_max_mg':None}
    if servings:
        lo,hi=servings
        if not (0<lo<=hi):raise ValueError('invalid serving range')
        result.update(per_portion_min_mg=round(total/hi,4),per_portion_max_mg=round(total/lo,4))
    return result
def main():
    a=json.loads((HERE/'reliability_v23_results.json').read_text(encoding='utf-8'))
    out=[]
    for r in a:
        s=r.get('sodium',{})
        if s.get('status')!=TARGET:continue
        assert 'brine_sodium_retention_unknown' not in r['flags'] and s['ingredient_total_mg'] is not None
        sv=(s['source_serving_min'],s['source_serving_max']) if s['source_serving_min'] is not None else None
        z=sodium_estimate(s['ingredient_total_mg'],0,sv)
        out.append({'id':r['id'],'name':r['name'],'base_label_tr':'Miktarı belirtilmeyen ilave tuz hariç','salt_free_claim':False,'source_scope':'ingredient_estimate_only','sodium_base':z,'salt_parameter_enabled':True,'servings':sv,'recipe_reliability_status':r['reliability_status'],'other_flags':r['flags'],'finished_dish_sodium_mg':None,'release_approved':False})
        assert z['ingredient_sodium_with_extra_salt_mg']==round(s['ingredient_total_mg'],4)
        assert abs(sodium_estimate(s['ingredient_total_mg'],1)['ingredient_sodium_with_extra_salt_mg']-z['ingredient_sodium_with_extra_salt_mg']-NA_PER_G)<0.0002
    assert len(out)==145 and len({x['id'] for x in out})==145
    assert sum(x['servings'] is not None for x in out)==90
    for bad in [-1,float('nan'),float('inf'),True,'1']:
        try:sodium_estimate(100,bad)
        except ValueError:pass
        else:raise AssertionError('accepted invalid salt amount')
    assert sodium_estimate(None,2) is None
    (HERE/'salt_policy_v24_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    with (HERE/'salt_policy_v24_index.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','known_ingredient_sodium_mg','source_portion_min_mg','source_portion_max_mg','scope','status','salt_free_claim','release_approved'])
        for r in out:
            z=r['sodium_base'];w.writerow([r['id'],r['name'],z['known_ingredient_sodium_mg'],z['per_portion_min_mg'],z['per_portion_max_mg'],r['base_label_tr'],r['recipe_reliability_status'],False,False])
    print('PASS: 145 base estimates, 90 with source serving count, 55 without; source values unchanged; no publication approval.')
if __name__=='__main__':main()
