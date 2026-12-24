# Tests for the commercial plan-B tooling. Run: python tests/tools.py
import json, subprocess, sys, tempfile, os, csv, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
imp, mk, fda = load('import_ddinter'), load('make_edition'), load('draft_from_openfda')
rec = []
def t(name, ok, detail=''): rec.append({'name': name, 'passed': bool(ok), 'detail': str(detail)[:200]})
tmp = Path(tempfile.mkdtemp())
# ---- importer
f = tmp / 'ddinter_downloads_code_X.csv'
with open(f, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['DDInterID_A', 'Drug_A', 'DDInterID_B', 'Drug_B', 'Level'])
    w.writerows([['1', 'Warfarin', '2', 'Aspirin', 'Moderate'], ['2', 'Aspirin', '1', 'Warfarin', 'Major'], ['3', 'Same', '4', 'same', 'Major'],
                 ['5', 'Foo', '6', 'Bar', 'Unknown'], ['7', ' Digoxin ', '8', 'Verapamil', 'Minor'], ['9', 'Alpha', '10', 'Beta', 'Major']])
out = tmp / 'layer.json'
imp.main([str(f), '-o', str(out)])
L = json.loads(out.read_text())
by = {tuple(sorted((r['a']['drug'], r['b']['drug']))): r for r in L['rules']}
t('importer merges symmetric pairs and keeps the higher level', by[('aspirin', 'warfarin')]['severity'] == 'db-major' and len(L['rules']) == 4, len(L['rules']))
t('importer skips a drug paired with itself', ('same', 'same') not in by)
t('importer maps levels (Unknown -> unclassified, Minor -> minor)', by[('bar', 'foo')]['severity'] == 'db-unclassified' and by[('digoxin', 'verapamil')]['severity'] == 'db-minor')
t('importer trims and lower-cases names', ('digoxin', 'verapamil') in by)
t('layer is licensed non-commercial and attributed', L['licenses'][L['rules'][0]['license']]['commercial_use'] is False and L['attribution'] and L['url'].startswith('https://'))
t('every layer rule is marked as database evidence with a source', all(r['evidence'] == 'database' and r['source'].startswith('https://') for r in L['rules']))
bad = tmp / 'bad.csv'; bad.write_text('Foo,Bar\n1,2\n')
try: imp.main([str(bad), '-o', str(tmp / 'x.json')]); t('importer rejects unknown headers', False)
except SystemExit as e: t('importer rejects unknown headers', 'Headers seen' in str(e))
# ---- make_edition
com = mk.build('commercial')
t('commercial build sets the edition and has no layer', "APP_EDITION='commercial'" in com and '<script id="src-ext-layer"' not in com)
t('commercial build has no non-commercial marker', not any(b in com.lower() for b in mk.BANNED))
try: mk.build('commercial', str(out)); t('commercial build refuses a layer', False)
except SystemExit: t('commercial build refuses a layer', True)
edu = mk.build('educational', str(out))
t('educational build embeds the layer', "APP_EDITION='educational'" in edu and '<script id="src-ext-layer"' in edu and 'DDInter 2.0' in edu)
try: mk.build('premium'); t('unknown edition rejected', False)
except SystemExit: t('unknown edition rejected', True)
# ---- run the complete interaction suite against both builds
(tmp / 'commercial.html').write_text(com, encoding='utf-8'); (tmp / 'educational.html').write_text(edu, encoding='utf-8')
def suite(path):
    r = subprocess.run(['node', str(ROOT / 'tests' / 'interactions.cjs')], env={**os.environ, 'INDEX_PATH': str(path)}, capture_output=True, text=True, cwd=ROOT)
    try: res = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: res = {'passed': 0, 'failed': -1}
    return r.returncode, res
rc, res = suite(tmp / 'commercial.html'); t('full interaction suite passes on the commercial build (%d checks)' % res['passed'], rc == 0 and res['failed'] == 0 and res['passed'] > 300, res)
rc, res = suite(tmp / 'educational.html'); t('full interaction suite passes on the educational build with the layer (%d checks)' % res['passed'], rc == 0 and res['failed'] == 0 and res['passed'] > 300, res)
# restore interaction results file written by the sub-runs
subprocess.run(['node', str(ROOT / 'tests' / 'interactions.cjs')], capture_output=True, cwd=ROOT)
# ---- openFDA drafting
mock = {'results': [{'set_id': 'abc', 'effective_time': '20260101', 'openfda': {'generic_name': ['DIGOXIN']},
        'drug_interactions': ['7.1 Amiodarone increases digoxin concentration by 70%. Reduce the digoxin dose by half. Short.']}]}
d = fda.parse_label(mock)
t('openFDA parser keeps set id, date and drug name', d[0]['set_id'] == 'abc' and d[0]['generic_name'] == ['DIGOXIN'] and d[0]['effective_time'] == '20260101')
t('every drafted sentence needs pharmacist review', len(d[0]['candidates']) >= 2 and all(c['status'] == 'needs-pharmacist-review' for c in d[0]['candidates']), d[0]['candidates'])
t('empty payload gives no candidates', fda.parse_label({}) == [])
r = {'passed': sum(x['passed'] for x in rec), 'failed': sum(not x['passed'] for x in rec), 'checks': rec}
(ROOT / 'TOOLS_TEST_RESULTS.json').write_text(json.dumps(r, indent=1))
print(json.dumps({k: r[k] for k in ('passed', 'failed')}))
for x in rec:
    if not x['passed']: print('FAIL', x['name'], x['detail'])
sys.exit(1 if r['failed'] else 0)
