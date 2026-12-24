# UI checks for the two editions. Run: python tests/editions_ui.py
import asyncio, json, functools, http.server, threading, tempfile, csv, importlib.util
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parents[1]
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
imp, mk = load('import_ddinter'), load('make_edition')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
async def main():
    tmp = Path(tempfile.mkdtemp())
    f = tmp / 'd.csv'
    with open(f, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['DDInterID_A', 'Drug_A', 'DDInterID_B', 'Drug_B', 'Level'])
        w.writerows([['1', 'Warfarin', '2', 'Aspirin', 'Major'], ['3', 'Warfarin', '4', 'Fluconazole', 'Moderate']])
    layer = tmp / 'layer.json'; imp.main([str(f), '-o', str(layer)])
    (tmp / 'edu').mkdir(); (tmp / 'com').mkdir()
    (tmp / 'edu' / 'index.html').write_text(mk.build('educational', str(layer)), encoding='utf-8')
    (tmp / 'com' / 'index.html').write_text(mk.build('commercial'), encoding='utf-8')
    servers = {}
    for k in ('edu', 'com'):
        s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(tmp / k)))
        threading.Thread(target=s.serve_forever, daemon=True).start(); servers[k] = s
    rec = []
    def t(n, ok, d=''): rec.append({'name': n, 'passed': bool(ok), 'detail': str(d)[:200]})
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True)
        async def run(k, meds):
            pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://127.0.0.1:%d/' % servers[k].server_port)
            await pg.locator('#drugs button[data-d="interact"]').first.click()
            for m in meds:
                await pg.fill('#ix_input', m); await pg.click('#ix_add')
            txt = await pg.inner_text('#ix_out'); ed = await pg.evaluate('()=>Interactions.edition'); await pg.close()
            return txt, ed, errs
        txt, ed, errs = await run('edu', ['warfarin', 'aspirin'])
        t('educational: database pair shown with its level', ed == 'educational' and 'Major (database)' in txt and 'interaction database (not label wording)' in txt, txt[:200])
        t('educational: attribution and licence of the layer shown', 'Includes data from DDInter 2.0 (CC BY-NC-SA 4.0)' in txt and 'Non-commercial' in txt, txt[-300:])
        t('educational: no JavaScript errors', not errs, errs)
        txt, ed, errs = await run('edu', ['warfarin', 'fluconazole'])
        t('educational: a label rule hides the database level for the same pair', 'Moderate (database)' not in txt and 'Prothrombin' in txt or 'prothrombin' in txt.lower(), txt[:200])
        txt, ed, errs = await run('com', ['warfarin', 'aspirin'])
        t('commercial: the database-only pair is absent (no alert, explicit no-evidence wording)', ed == 'commercial' and 'Major (database)' not in txt and 'No rule in this rule set matched' in txt and 'NOT evidence' in txt, txt[:200])
        t('commercial: no attribution block and no JavaScript errors', 'Includes data from' not in txt and not errs, errs)
        txt, ed, errs = await run('com', ['warfarin', 'amiodarone'])
        t('commercial: label rules still work (amiodarone + warfarin)', 'Dose adjustment' in txt and 'one-third to one-half' in txt, txt[:200])
        await b.close()
    for s in servers.values(): s.shutdown()
    r = {'passed': sum(x['passed'] for x in rec), 'failed': sum(not x['passed'] for x in rec), 'checks': rec}
    (ROOT / 'EDITIONS_UI_TEST_RESULTS.json').write_text(json.dumps(r, indent=1))
    print(json.dumps({k: r[k] for k in ('passed', 'failed')}))
    for x in rec:
        if not x['passed']: print('FAIL', x['name'], x['detail'])
    raise SystemExit(1 if r['failed'] else 0)
asyncio.run(main())
