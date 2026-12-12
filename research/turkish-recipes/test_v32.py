"""V32 regression tests. Run: python test_v32.py   (python test_v32.py --write-baseline to refresh the baseline on purpose)

These tests recompute values independently from the core CSV and from the recipe rows; they do not compare a
value with itself. Each validator is also run against deliberately broken copies (mutation tests) to prove that
it catches the fault it is meant to catch.
"""
import csv, json, copy, subprocess, sys, unicodedata
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
CORE = REPO / 'veri/besin_veri/cikti/temel_besinler.csv'
BASELINE = HERE / 'regression_baseline_v32.json'
MACROS = ('enerji_kcal','protein_g','yag_g','karbonhidrat_g','lif_g','seker_g','doymus_yag_g','tekli_doymamis_g','coklu_doymamis_g','kolesterol_mg')
DISPLAY_TOP = {'id','ad','kaynak_url','yayin_onayi','durum','notlar','meb_kaynak_kontrolu_bekliyor','cig_malzeme_toplami',
               'pisirme_senaryosu_toplami','yuz_gram','porsiyon','sodyum_notu','porsiyon_notu','pilot'}
DISPLAY_BLOCK = {'aciklama','degerler','bilinmeyen'}
NUMERIC_BLOCKS = ('cig_malzeme_toplami','pisirme_senaryosu_toplami','yuz_gram','porsiyon')
TR_LETTERS = set('çğıöşüâîûÇĞİÖŞÜÂÎÛ')
MOJIBAKE = ('\u00c4\u00b1', '\u00c5\u0178', '\u00c3\u00a7', '\u00c3\u00b6', '\u00c3\u00bc', '\u00c4\u0178', '\u00c4\u00b0', '\u00c5\u017e', '\u00c3\u2021', '\u00c3\u2013', '\u00c3\u0153', '\u00c4\u017e', '\ufffd')  # UTF-8 read as cp1252/latin-1 (c4 b1 for dotless i, c5 9f for s-cedilla, ...) and U+FFFD

def load():
    research = json.loads((HERE / 'research_v32_results.json').read_text(encoding='utf-8'))
    display = json.loads((HERE / 'display_v32.json').read_text(encoding='utf-8'))
    rules = json.loads((HERE / 'rules_v32.json').read_text(encoding='utf-8'))
    return research, display, rules

def load_core():
    core = {}
    with CORE.open(encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f)
        keys = rd.fieldnames[rd.fieldnames.index('enerji_kcal'):]
        for r in rd:
            core[f"{r['kaynak']}:{r['kaynak_id']}"] = {k: (float(r[k]) if r[k] not in ('', None) else None) for k in keys}
    return core, keys

def near(a, b, tol=2e-3): return abs(a - b) <= tol * max(1.0, abs(b) * 1e-3)

# ---------------- validators (each returns a list of error strings) ----------------
def check_core_rows(research, core, allowed_fill):
    err, fill = [], set()
    for r in research:
        for y in r['ingredient_rows']:
            c = core.get(y['food_id'])
            if c is None: continue
            for k, v in y['raw_contribution'].items():
                if c.get(k) is None:
                    if v is not None: fill.add(f"{r['id']}|{y['row']}|{k}")
                    continue
                if v is None or not near(v, c[k] * y['g'] / 100): err.append(f"{r['id']} row {y['row']} {k}: {v} != core {c[k]}*{y['g']}/100")
    extra = sorted(fill - set(allowed_fill))
    if extra: err.append(f'{len(extra)} new filled cells not in baseline, e.g. {extra[:3]}')
    return err, sorted(fill)

def check_totals(research):
    err = []
    for r in research:
        rows = r['ingredient_rows']
        for field, total in (('raw_contribution', 'raw_input_total'),):
            for k, t in r[total].items():
                vals = [y[field][k] for y in rows]
                if any(v is None for v in vals):
                    if t is not None: err.append(f"{r['id']} {total}.{k}: unknown row but total {t}")
                elif t is None or not near(t, sum(vals)): err.append(f"{r['id']} {total}.{k}: {t} != {sum(vals)}")
        for k, p in r['known_retained_partial'].items():
            known = [y['retained_contribution'][k] for y in rows if y['retained_contribution'][k] is not None]
            if p['known_rows'] != len(known) or p['unknown_rows'] != len(rows) - len(known): err.append(f"{r['id']} partial {k} counts")
            if (p['known_rows_sum'] is None) != (not known): err.append(f"{r['id']} partial {k}: empty known set must be null, not 0")
            if p['complete'] != (len(known) == len(rows)): err.append(f"{r['id']} partial {k} complete flag")
        if 'known_retained_subtotal' in r: err.append(f"{r['id']}: zero-filled known_retained_subtotal still present")
    return err

def check_display(display, research):
    err = []
    R = {r['id']: r for r in research}
    if display.get('release_approved') is not False: err.append('display release_approved must be false')
    try:
        import jsonschema
        schema = json.loads((HERE / 'display_v32_schema.json').read_text(encoding='utf-8'))
        err += [f'schema: {e.message[:120]} at {list(e.absolute_path)[:4]}' for e in list(jsonschema.Draft202012Validator(schema).iter_errors(display))[:5]]
    except ImportError:
        pass  # the hand-written whitelist checks below still run
    for d in display['recipes']:
        rid = d['id']; r = R[rid]
        extra = set(d) - DISPLAY_TOP
        if extra: err.append(f'{rid}: keys outside whitelist {sorted(extra)}')
        blob = json.dumps(d, ensure_ascii=False)
        if 'nominal' in blob or 'known_' in blob: err.append(f'{rid}: research-only field name leaked into display')
        if d.get('yayin_onayi') is not False: err.append(f'{rid}: yayin_onayi must be false')
        if d['durum'] == 'gosterilmiyor':
            if any(d.get(b) for b in NUMERIC_BLOCKS): err.append(f'{rid}: blocked recipe shows numbers')
            continue
        for b in NUMERIC_BLOCKS:
            blk = d.get(b)
            if not blk: continue
            if set(blk) - DISPLAY_BLOCK: err.append(f'{rid}.{b}: block keys {sorted(set(blk) - DISPLAY_BLOCK)}')
            if sorted(blk['bilinmeyen']) != sorted(k for k, v in blk['degerler'].items() if v is None): err.append(f'{rid}.{b}: bilinmeyen list wrong')
        raw = d['cig_malzeme_toplami']['degerler']; cooked = d['pisirme_senaryosu_toplami']['degerler']
        for k, v in raw.items():
            if v is None: continue
            rv = r['raw_input_total'][k]
            if rv is None or not near(v, rv): err.append(f'{rid} raw {k}: display {v} but research {rv} (unknown must stay null)')
        for k, v in cooked.items():
            if v is None: continue
            rv = r['nominal_retention_scenario'][k]
            if rv is None or not near(v, rv): err.append(f'{rid} cooked {k}: display {v} but research {rv} (unknown must stay null)')
            if r.get('v32_pilot') and r['v32_pilot']['besin_kademeleri'].get(k) == 'varsayim': err.append(f'{rid} cooked {k}: assumption-tier value shown')
        acts = set(r['v32_actions'])
        if acts & {'suppress_cooked_macros', 'suppress_cooked_macros_and_sodium'}:
            for b in ('pisirme_senaryosu_toplami', 'yuz_gram', 'porsiyon'):
                if d.get(b) and any(d[b]['degerler'][k] is not None for k in MACROS): err.append(f'{rid}.{b}: macros shown despite {sorted(acts)}')
        if r['sodium_scope_notice'] or acts & {'suppress_sodium', 'suppress_cooked_macros_and_sodium'}:
            for b in NUMERIC_BLOCKS:
                if d.get(b) and d[b]['degerler']['sodyum_mg'] is not None: err.append(f'{rid}.{b}: sodium shown although scoped')
        if d.get('porsiyon'):
            if r['v32_high_portion']: err.append(f'{rid}: high portion shown')
            e = d['porsiyon']['degerler']['enerji_kcal']
            if e is not None and e > 1000: err.append(f'{rid}: portion above 1000 kcal shown')
            if 'suppress_portion' in acts: err.append(f'{rid}: conflicting portion shown')
        if d.get('yuz_gram') and r.get('v32_pilot'): err.append(f'{rid}: per-100 g shown on assumed pilot mass')
    return err

def check_rules(research, display, rules):
    err = []
    D = {d['id']: d for d in display['recipes']}
    for r in research:
        rid = r['id']; codes = [h['code'] for h in r['v32_rule_hits']]
        for h in r['v32_rule_hits']:
            if h['class'] != 'covered_by_pilot' and h['code'] not in rules['codes']: err.append(f'{rid}: unclassified code {h["code"]}')
        pickle = any(y['method'] == 'pickle_storage' for y in r['ingredient_rows']) or r['name'].strip().endswith('TURŞUSU') \
            or any(w.startswith('pickling_') for w in r['method_provenance'].get('warnings', []))
        if pickle and D[rid]['durum'] != 'gosterilmiyor': err.append(f'{rid}: pickle recipe not blocked')
        for y in r['ingredient_rows']:
            if y['method'] in ('boil_drained', 'boil_drained_little', 'fry', 'fry_coated'):
                covered = r.get('v32_pilot') and r['v32_pilot']['row'] == y['row']
                c = D[rid].get('pisirme_senaryosu_toplami')
                if not covered and c and c['degerler']['enerji_kcal'] is not None: err.append(f'{rid}: {y["method"]} row {y["row"]} but cooked macros shown')
    for need, cls in (('boiling_water_not_listed', 'water_only'), ('removed_husks_unknown', 'discard'), ('pickling_transfer_unmodeled', 'pickle')):
        if rules['codes'].get(need, {}).get('class') != cls: err.append(f'rules: {need} should be {cls}')
    for rid, want in (('MEB3-037', 'gosterilmiyor'), ('MEB1-063', 'cig_malzeme_ve_kismi_pisirme')):
        if D[rid]['durum'] != want: err.append(f'{rid}: durum {D[rid]["durum"]} != {want}')
    return err

# ---------------- golden values from the core CSV ----------------
def golden(research, core):
    err = []
    R = {r['id']: r for r in research}
    def raw_kcal(rid): return sum(core[y['food_id']]['enerji_kcal'] * y['g'] / 100 if y['food_id'] in core and core[y['food_id']]['enerji_kcal'] is not None else y['raw_contribution']['enerji_kcal'] for y in R[rid]['ingredient_rows'])
    # MEB2-037: flour row 10 (1100 g) removed in V31 -> 9770.9 - 4004 = 5766.9 (4004 = 1100 g x 364 kcal/100 g)
    if not near(core['USDA_SR:169761']['enerji_kcal'] * 1100 / 100, 4004.0): err.append('MEB2-037 flour row energy')
    if not near(raw_kcal('MEB2-037'), 5766.9) or not near(R['MEB2-037']['raw_input_total']['enerji_kcal'], 5766.9): err.append('MEB2-037 raw kcal != 5766.9')
    # MEB3-007: 36 g cooked beans removed -> 3566.4995
    if not near(raw_kcal('MEB3-007'), 3566.4995) or not near(R['MEB3-007']['raw_input_total']['enerji_kcal'], 3566.4995): err.append('MEB3-007 raw kcal != 3566.4995')
    if not near(core['USDA_SR:175203']['enerji_kcal'] * 36 / 100, 50.04): err.append('MEB3-007 removed bean row energy != 50.04')
    # MEB3-261 pilot from scratch: green beans 250 g, Bognár factors
    b = core['USDA_SR:169961']; g = 2.5
    loss = 4 * 0.10 * b['protein_g'] * g + 9 * 0.10 * b['yag_g'] * g + 4 * 0.10 * b['karbonhidrat_g'] * g + 2 * 0.07 * b['lif_g'] * g
    beans = b['enerji_kcal'] * g - loss
    other = sum(core[f]['enerji_kcal'] * q / 100 for f, q in (('USDA_SR:171284', 100), ('USDA_SR:173430', 50), ('USDA_SR:169230', 4.5)))
    if not near(beans, 69.96): err.append(f'MEB3-261 bean row {beans} != 69.96')
    if not near(beans + other, 496.165): err.append(f'MEB3-261 total {beans + other} != 496.165')
    p = R['MEB3-261']
    if not near(p['nominal_retention_scenario']['enerji_kcal'], beans + other): err.append('MEB3-261 research total differs from independent recompute')
    if not near(p['v32_pilot']['tahmini_kutle_g'], 0.93 * 250 + 100 + 50 + 4.5): err.append('MEB3-261 mass != 387')
    if p['v32_pilot']['kaynakli_katsayilar'][0]['kademe'] != 'kaynak_dogrulandi': err.append('MEB3-261 yield tier')
    if {v['besin'] for v in p['v32_pilot']['varsayimlar'] if 'besin' in v} != {'seker_g', 'doymus_yag_g', 'tekli_doymamis_g', 'coklu_doymamis_g'}: err.append('MEB3-261 assumption set')
    # MEB3-239: cooked beans entered as cooked food, mass = row sum 1996.5 g
    m = sum(y['g'] for y in R['MEB3-239']['ingredient_rows'])
    if not near(m, 1996.5) or not near(R['MEB3-239']['estimated_finished_mass_g'], 1996.5): err.append('MEB3-239 mass')
    if not near(raw_kcal('MEB3-239') / m * 100, 127.5374, 5e-3): err.append('MEB3-239 kcal per 100 g')
    return err

def check_v31_index(research):
    err = []
    with (HERE / 'verification_v31_index.csv').open(encoding='utf-8') as f:
        idx = {r['id']: r for r in csv.DictReader(f)}
    for r in research:
        n = idx[r['id']]['nominal_kcal']
        v = r['nominal_retention_scenario']['enerji_kcal']
        if (n == '') != (v is None) or (v is not None and not near(float(n), v)): err.append(f"{r['id']}: committed V31 index nominal_kcal {n!r} vs {v}")
    return err

def snapshot(research, display):
    D = {d['id']: d for d in display['recipes']}
    return {r['id']: {'raw_kcal': r['raw_input_total']['enerji_kcal'], 'cooked_kcal_research': r['nominal_retention_scenario']['enerji_kcal'],
                      'durum': D[r['id']]['durum'],
                      'display_cooked_kcal': (D[r['id']].get('pisirme_senaryosu_toplami') or {}).get('degerler', {}).get('enerji_kcal'),
                      'display_per100_kcal': (D[r['id']].get('yuz_gram') or {}).get('degerler', {}).get('enerji_kcal'),
                      'display_portion_kcal': (D[r['id']].get('porsiyon') or {}).get('degerler', {}).get('enerji_kcal'),
                      'actions': r['v32_actions']} for r in research}

def check_baseline(snap, base):
    err = []
    if set(snap) != set(base): err.append(f'recipe set changed: +{sorted(set(snap) - set(base))[:5]} -{sorted(set(base) - set(snap))[:5]}')
    for rid in sorted(set(snap) & set(base)):
        for k, v in base[rid].items():
            s = snap[rid][k]
            if isinstance(v, float) and isinstance(s, (int, float)):
                if not near(s, v): err.append(f'{rid}.{k}: {s} != baseline {v}')
            elif s != v: err.append(f'{rid}.{k}: {s!r} != baseline {v!r}')
    return err

def check_encoding():
    err = []
    files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '.'], cwd=HERE, capture_output=True, text=True, check=True).stdout.split()
    for f in files:
        p = HERE / f
        if p.suffix not in ('.json', '.csv', '.py', '.md', '.txt') or not p.exists(): continue
        if f == 'encoding_repair_v32_log.json': continue  # the log keeps the damaged originals on purpose; checked entry by entry below
        t = p.read_text(encoding='utf-8', errors='replace')
        for m in MOJIBAKE:
            if m in t: err.append(f'{f}: contains {m!r}'); break
    log = json.loads((HERE / 'encoding_repair_v32_log.json').read_text(encoding='utf-8'))
    if log['count'] != len(log['replacements']): err.append('repair log count')
    for e in log['replacements']:
        o, n = e['old'], e['new']
        if '\ufffd' in n: err.append(f'repair left U+FFFD: {n!r}')
        if len(o) == len(n) and '\ufffd' in o:
            for a, b in zip(o, n):
                if a != b and not (a == '\ufffd' and b in TR_LETTERS): err.append(f'repair changed more than U+FFFD: {o!r} -> {n!r}'); break
        elif not e['method'].startswith('manual'): err.append(f'non-manual repair changes length: {o!r}')
    return err

def check_core_unchanged():
    r = subprocess.run(['git', 'diff', '--quiet', 'origin/main', '--', str(CORE.relative_to(REPO))], cwd=REPO)
    return [] if r.returncode == 0 else ['core CSV differs from origin/main']

# ---------------- mutation tests ----------------
def mutations(research, display, rules, core, fills):
    out = []
    def expect(name, fn):
        out.append((name, bool(fn())))
    R = {r['id']: i for i, r in enumerate(research)}
    D = {d['id']: i for i, d in enumerate(display['recipes'])}
    shown = next(d['id'] for d in display['recipes'] if d['durum'] == 'cig_malzeme_ve_pisirme_senaryosu' and d.get('porsiyon'))
    def mut_display(f):
        dd = copy.deepcopy(display); f(dd['recipes'][D[shown]] if True else None, dd); return check_display(dd, research)
    def blocked_numbers():
        dd = copy.deepcopy(display); b = dd['recipes'][D['MEB3-037']]; b['cig_malzeme_toplami'] = {'aciklama': '', 'degerler': {'enerji_kcal': 1.0}, 'bilinmeyen': []}
        return check_display(dd, research)
    def unknown_as_zero():
        dd = copy.deepcopy(display); x = next(d for d in dd['recipes'] if d['durum'] != 'gosterilmiyor' and d['cig_malzeme_toplami']['bilinmeyen'])
        k = x['cig_malzeme_toplami']['bilinmeyen'][0]; x['cig_malzeme_toplami']['degerler'][k] = 0.0; x['cig_malzeme_toplami']['bilinmeyen'].remove(k)
        return check_display(dd, research)
    def leak_nominal():
        dd = copy.deepcopy(display); dd['recipes'][D[shown]]['nominal_source_portion_max'] = {'enerji_kcal': 1}; return check_display(dd, research)
    def sodium_leak():
        dd = copy.deepcopy(display); rid = next(r['id'] for r in research if r['sodium_scope_notice'] and display['recipes'][D[r['id']]]['durum'] != 'gosterilmiyor')
        dd['recipes'][D[rid]]['cig_malzeme_toplami']['degerler']['sodyum_mg'] = research[R[rid]]['raw_input_total']['sodyum_mg'] or 1.0
        return check_display(dd, research)
    def high_portion():
        dd = copy.deepcopy(display); rid = next(r['id'] for r in research if r['v32_high_portion'] and display['recipes'][D[r['id']]]['durum'] != 'gosterilmiyor')
        dd['recipes'][D[rid]]['porsiyon'] = {'aciklama': '', 'degerler': {'enerji_kcal': 1200.0, 'sodyum_mg': None}, 'bilinmeyen': ['sodyum_mg']}
        return check_display(dd, research)
    def macros_on_drained():
        dd = copy.deepcopy(display); x = dd['recipes'][D['MEB1-063']]; x['pisirme_senaryosu_toplami']['degerler']['enerji_kcal'] = research[R['MEB1-063']]['nominal_retention_scenario']['enerji_kcal']
        x['pisirme_senaryosu_toplami']['bilinmeyen'].remove('enerji_kcal'); return check_display(dd, research) + check_rules(research, dd, rules)
    def total_off_by_one():
        rr = copy.deepcopy(research); rr[0]['raw_input_total']['enerji_kcal'] += 1; return check_totals(rr)
    def null_row_number_total():
        rr = copy.deepcopy(research); rr[0]['ingredient_rows'][0]['raw_contribution']['enerji_kcal'] = None; return check_totals(rr)
    def zero_subtotal():
        rr = copy.deepcopy(research); r = next(r for r in rr if any(not p['complete'] and p['known_rows'] == 0 for p in r['known_retained_partial'].values()))
        k = next(k for k, p in r['known_retained_partial'].items() if p['known_rows'] == 0); r['known_retained_partial'][k]['known_rows_sum'] = 0.0
        return check_totals(rr)
    def core_drift():
        rr = copy.deepcopy(research); y = next(y for y in rr[0]['ingredient_rows'] if y['food_id'] in core and core[y['food_id']]['protein_g'])
        y['raw_contribution']['protein_g'] *= 1.1; return check_core_rows(rr, core, fills)[0]
    def new_fill():
        cc = copy.deepcopy(core); y = research[0]['ingredient_rows'][0]; k = next(k for k, v in y['raw_contribution'].items() if v is not None and (k, y) and cc[y['food_id']].get(k) is not None)
        cc[y['food_id']][k] = None; return check_core_rows(research, cc, fills)[0]
    def pickle_unblocked():
        dd = copy.deepcopy(display); dd['recipes'][D['MEB3-117']]['durum'] = 'cig_malzeme_ve_kismi_pisirme'; return check_rules(research, dd, rules)
    def rule_regression():
        ru = copy.deepcopy(rules); ru['codes']['boiling_water_not_listed']['class'] = 'liquid_fate'; return check_rules(research, display, ru)
    def baseline_drift():
        snap = snapshot(research, display); base = copy.deepcopy(snap); base[shown]['display_cooked_kcal'] = (base[shown]['display_cooked_kcal'] or 0) + 5; return check_baseline(snap, base)
    for n, f in (('blocked recipe with numbers', blocked_numbers), ('unknown shown as 0', unknown_as_zero), ('nominal field in display', leak_nominal),
                 ('scoped sodium shown', sodium_leak), ('high portion shown', high_portion), ('macros on drained recipe', macros_on_drained),
                 ('raw total off by one', total_off_by_one), ('unknown row but numeric total', null_row_number_total), ('empty partial as 0', zero_subtotal),
                 ('row drifts from core', core_drift), ('unlisted fill cell', new_fill), ('pickle not blocked', pickle_unblocked),
                 ('water rule reclassified', rule_regression), ('display value drifts from baseline', baseline_drift)):
        expect(n, f)
    return out

def main():
    write = '--write-baseline' in sys.argv
    research, display, rules = load(); core, _ = load_core()
    base = json.loads(BASELINE.read_text(encoding='utf-8')) if BASELINE.exists() else None
    allowed = base['filled_cells_from_fill_layers'] if base else []
    core_err, fills = check_core_rows(research, core, allowed if not write else [])
    if write:
        core_err = [e for e in core_err if 'new filled cells' not in e]
        base = {'version': 32, 'note': 'Written only with --write-baseline. Values are V32 outputs reviewed on 2026-12-13; filled cells are row values that come from earlier fill layers (v4/v5) where the core CSV is empty.',
                'filled_cells_from_fill_layers': fills, 'recipes': snapshot(research, display)}
        BASELINE.write_text(json.dumps(base, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(f'baseline written: {len(fills)} filled cells, {len(base["recipes"])} recipes')
    suites = [('core recompute (rows = core x g / 100)', core_err), ('null-propagating totals and partial subtotals', check_totals(research)),
              ('display schema and suppression', check_display(display, research)), ('rule table and pickles/drained/fried', check_rules(research, display, rules)),
              ('golden values from the core CSV', golden(research, core)), ('committed V31 index cross-check', check_v31_index(research)),
              ('regression baseline', check_baseline(snapshot(research, display), base['recipes'])), ('Turkish characters and repair log', check_encoding()),
              ('core CSV unchanged vs origin/main', check_core_unchanged())]
    fails = 0
    for name, err in suites:
        print(('PASS ' if not err else 'FAIL ') + name + ('' if not err else f' ({len(err)})'))
        for e in err[:8]: print('   ', e)
        fails += bool(err)
    for name, caught in mutations(research, display, rules, core, base['filled_cells_from_fill_layers']):
        print(('PASS ' if caught else 'FAIL ') + 'mutation caught: ' + name); fails += not caught
    print('ALL PASSED' if not fails else f'{fails} FAILED')
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main())
