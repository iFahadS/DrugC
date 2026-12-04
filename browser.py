import asyncio,json,functools,http.server,threading
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'data/reference_cases.json').read_text())
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
async def main():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    rec=[]
    def t(n,ok,d=''):rec.append({'name':n,'passed':bool(ok),'detail':d})
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True);page=await b.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
        await page.goto(f'http://127.0.0.1:{server.server_port}/')
        for c in CASES:
            e=c['expected']
            await page.select_option('#cat',c['category']);await page.select_option('#caseSel',c['id'])
            allowed=e['status']=='ok' and not e.get('LD_status') and not e.get('rate_status') and not e.get('dose_status')
            flag=None
            if e['status']=='ok':
                flag='both' if e.get('LD_status') and e.get('rate_status') else 'LD' if e.get('LD_status') else 'rate' if e.get('rate_status') else 'oral' if e.get('dose_status') else 'none'
            await page.fill('#aDw',str(e['dw']));await page.select_option('#aAllowed','yes' if allowed else 'no')
            if flag:await page.select_option('#aFlag',flag)
            for fid,key in [('#aLD','LD'),('#aRate','rate'),('#aDose','dose'),('#aAdj','adjusted')]:
                if e.get(key) is not None and await page.locator(fid).is_visible():await page.fill(fid,str(e[key]))
            await page.click('#check');txt=await page.locator('#feedback').inner_text()
            t('correct answer accepted '+c['id'],'All checked items match' in txt,txt)
            await page.click('#reveal');st=await page.locator('#steps').inner_text()
            t('worked solution shown '+c['id'],'Formula:' in st and 'Working:' in st and 'Result:' in st,st[:200])
        await page.select_option('#cat','Level-based adjustment');await page.select_option('#caseSel','T23')
        await page.fill('#aDw','70');await page.select_option('#aAllowed','yes');await page.select_option('#aFlag','none');await page.fill('#aAdj','400');await page.click('#check')
        t('wrong rounded answer 400 flagged',('need review' in await page.locator('#feedback').inner_text()) and 'Adjusted dose: 350' in await page.locator('#feedback').inner_text())
        await page.click('#tabE')
        await page.select_option('#xsex','Male');await page.fill('#xht','175');await page.fill('#xwt','70');await page.select_option('#xform','Aminophylline IV');await page.fill('#xtarget','10');await page.click('#xrun')
        x=await page.locator('#xout').inner_text();t('explore IV case',('440 mg' in x) and ('35 mg/h' in x),x)
        await page.fill('#xtarget','2');await page.click('#xrun');t('explore invalid target blocked','Input problem' in await page.locator('#xout').inner_text())
        await page.fill('#xtarget','10');await page.select_option('#xform','Theophylline oral');await page.fill('#xlevel','6');await page.fill('#xdose','300');await page.select_option('#xsteady','');await page.click('#xrun')
        t('explore unknown steady state blocked','No automatic numeric regimen' in await page.locator('#xout').inner_text())
        await page.select_option('#xsteady','yes');await page.fill('#xlevel','18');await page.click('#xrun');t('explore toxic level blocked','No automatic numeric regimen' in await page.locator('#xout').inner_text())
        await page.set_viewport_size({'width':390,'height':844});t('mobile no horizontal overflow',await page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'))
        t('no JavaScript errors',not errs,str(errs));t('no innerHTML in UI source','innerHTML' not in (ROOT/'teaching-ui.js').read_text())
        await b.close()
    server.shutdown()
    res={'browser':'Chromium / Playwright','passed':sum(x['passed'] for x in rec),'failed':sum(not x['passed'] for x in rec),'checks':rec}
    (ROOT/'BROWSER_TEST_RESULTS.json').write_text(json.dumps(res,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in res.items() if k!='checks'}))
    for x in rec:
        if not x['passed']:print('FAIL',x['name'],x['detail'][:300])
    return res
if __name__=='__main__':
    r=asyncio.run(main());raise SystemExit(1 if r['failed'] else 0)
