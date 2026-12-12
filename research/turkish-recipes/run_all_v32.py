"""One command for the whole recipe research chain, V16 to V32, with tests.

    python run_all_v32.py            regenerate everything, then run test_v32.py
    python run_all_v32.py --check    same, then compare every regenerated committed file with git HEAD by content
                                     (line endings, float noise, "386.0" vs "386" and key order are ignored);
                                     files equal in content are restored to the committed copy

Exit code is 0 only if every step, the tests and (with --check) the comparison pass.
Fixed environment: PYTHONHASHSEED=0 (dict order in reliability_v23_summary depends on it) and PYTHONUTF8=1.
Reads the core CSV, never writes it. Touches no branch.
"""
import csv, io, json, os, re, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
CHAIN = ['portion_v16.py', 'portion_v17.py', 'portion_v18.py', 'build_bilingual_index_v18.py', 'portion_v19.py', 'portion_v20.py',
         'portion_v21.py', 'safety_audit_v22.py', 'reliability_v23.py', 'salt_policy_v24.py', 'sodium_recovery_v25.py',
         'science_audit_v26.py', 'cooking_pipeline_v30.py', 'verification_v31.py', 'verification_v32.py']
INPUTS = [REPO / 'veri/besin_veri/cikti/temel_besinler.csv', HERE / 'rules_v32.json', HERE / 'regression_baseline_v32.json',
          HERE / 'bilingual_alias_dictionary_v18.json', HERE / 'bilingual_generic_v18.json'] + sorted(HERE.glob('recipes_*.json'))
ENV = dict(os.environ, PYTHONHASHSEED='0', PYTHONUTF8='1')

def preflight():
    missing = [str(p.relative_to(REPO)) for p in INPUTS + [HERE / s for s in CHAIN] if not p.exists()]
    if missing: sys.exit('missing inputs: ' + ', '.join(missing))
    if sys.version_info < (3, 9): sys.exit('Python 3.9 or newer is needed')

def run(script, *args):
    t = time.time()
    r = subprocess.run([sys.executable, script, *args], cwd=HERE, env=ENV, capture_output=True, text=True)
    print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {script} {' '.join(args)} ({time.time() - t:.0f} s)")
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:]); sys.exit(f'stopped at {script}')
    return r.stdout

NUM = re.compile(r'^-?\d+(\.\d+)?([eE][-+]?\d+)?$')
def norm(x):
    if isinstance(x, float): return int(x) if x == int(x) else x
    if isinstance(x, str):
        x = re.sub(r'(\d+)\.0\b', r'\1', x)
        return norm(float(x)) if NUM.match(x) else x
    if isinstance(x, list): return [norm(v) for v in x]
    if isinstance(x, dict): return {k: norm(v) for k, v in sorted(x.items())}
    return x

def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return a == b

def content(path, text):
    text = text.replace('\r\n', '\n')
    if path.endswith('.json'): return norm(json.loads(text))
    if path.endswith('.csv'): return [norm(r) for r in csv.reader(io.StringIO(text))]
    return text

def check():
    changed = subprocess.run(['git', 'diff', '--name-only', 'HEAD', '--', '.'], cwd=HERE, capture_output=True, text=True, check=True).stdout.split()
    bad = []
    for f in changed:
        rel = Path(f).relative_to(HERE.relative_to(REPO)).as_posix()
        old = subprocess.run(['git', 'show', f'HEAD:{f}'], cwd=REPO, capture_output=True, check=True).stdout.decode('utf-8-sig')
        new = (REPO / f).read_text(encoding='utf-8-sig')
        if same(content(rel, old), content(rel, new)):
            subprocess.run(['git', 'checkout', '--', f], cwd=REPO, check=True)
        else: bad.append(rel)
    print(f'comparison with HEAD: {len(changed)} files rewritten, {len(changed) - len(bad)} equal in content and restored, {len(bad)} differ')
    for b in bad: print('   differs:', b)
    return not bad

def main():
    preflight()
    for s in CHAIN: run(s)
    out = run('test_v32.py')
    print(out.strip().splitlines()[-1])
    ok = check() if '--check' in sys.argv else True
    print('REPRODUCED' if ok else 'NOT REPRODUCED')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
