import asyncio,json,functools,http.server,threading
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
F=json.loads((ROOT/'tests/fixtures.json').read_text())
CASES=json.loads((ROOT/'data/reference_cases.json').read_text())
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
async def main():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    rec=[]
    def t(n,ok,d=''):rec.append({'name':n,'passed':bool(ok),'detail':str(d)[:400]})
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True);page=await b.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
        await page.goto(f'http://127.0.0.1:{server.server_port}/')
        async def text(sel):return await page.locator(sel).inner_text()
        async def nav(k):await page.locator(f'#drugs button[data-d="{k}"]').click()
        async def setmod(mod,over=None):
            vals={**F['common'],**F[mod],**(over or {})}
            await page.evaluate('(x)=>{for(const e of document.querySelectorAll("#"+x.mod+" [data-key]")){if(e.closest("#split")&&x.mod!=="split")continue;const v=x.vals[e.dataset.key];e.value=v==null?"":String(v);}NewModules.run(x.mod);}',{'mod':mod,'vals':vals})
        async def legacy(vals,fn):await page.evaluate('(x)=>{for(const [k,v] of Object.entries(x.vals))document.getElementById(k).value=v;window[x.fn]();}',{'vals':vals,'fn':fn})
        t('all rewritten modules blocked by default',all([await page.locator('#newout-'+m+' [data-status=blocked]').count()==1 for m in ['dig','phen','tacro','cyclo','ped','split']]))
        t('no duplicate IDs',await page.evaluate('(()=>{let x=[...document.querySelectorAll("[id]")].map(e=>e.id);return x.length===new Set(x).size})()'))
        await nav('theotutor');t('teaching mode visible, others hidden',await page.locator('#theotutor').is_visible() and not await page.locator('#vanc').is_visible())
        t('teaching badge text','Theophylline teaching mode' in await text('#badge'))
        # ---- teaching mode: all 30 cases through the real UI
        for c in CASES:
            e=c['expected']
            await page.select_option('#tt_cat',c['category']);await page.select_option('#tt_caseSel',c['id'])
            allowed=e['status']=='ok' and not e.get('LD_status') and not e.get('rate_status') and not e.get('dose_status')
            flag=None
            if e['status']=='ok':flag='both' if e.get('LD_status') and e.get('rate_status') else 'LD' if e.get('LD_status') else 'rate' if e.get('rate_status') else 'oral' if e.get('dose_status') else 'none'
            await page.fill('#tt_aDw',str(e['dw']));await page.select_option('#tt_aAllowed','yes' if allowed else 'no')
            if flag:await page.select_option('#tt_aFlag',flag)
            for fid,key in [('#tt_aLD','LD'),('#tt_aRate','rate'),('#tt_aDose','dose'),('#tt_aAdj','adjusted')]:
                if e.get(key) is not None and await page.locator(fid).is_visible():await page.fill(fid,str(e[key]))
            await page.click('#tt_check');tx=await text('#tt_feedback')
            t('teaching correct answer accepted '+c['id'],'All checked items match' in tx,tx)
            await page.click('#tt_reveal');st=await text('#tt_steps')
            t('teaching worked solution '+c['id'],'Formula:' in st and 'Working:' in st and 'Result:' in st,st)
        await page.select_option('#tt_cat','Level-based adjustment');await page.select_option('#tt_caseSel','T23')
        await page.fill('#tt_aDw','70');await page.select_option('#tt_aAllowed','yes');await page.select_option('#tt_aFlag','none');await page.fill('#tt_aAdj','400');await page.click('#tt_check')
        fb=await text('#tt_feedback');t('teaching wrong rounded answer flagged','need review' in fb and 'Adjusted dose: 350' in fb,fb)
        await page.click('#tt_tabE')
        await page.select_option('#tt_xsex','Male');await page.fill('#tt_xht','175');await page.fill('#tt_xwt','70');await page.select_option('#tt_xform','Aminophylline IV');await page.fill('#tt_xtarget','10');await page.click('#tt_xrun')
        x=await text('#tt_xout');t('teaching explore IV case','440 mg' in x and '35 mg/h' in x,x)
        await page.fill('#tt_xtarget','2');await page.click('#tt_xrun');t('teaching invalid target',('Input problem' in await text('#tt_xout')))
        await page.fill('#tt_xtarget','10');await page.select_option('#tt_xform','Theophylline oral');await page.fill('#tt_xlevel','6');await page.fill('#tt_xdose','300');await page.click('#tt_xrun')
        t('teaching unknown steady state blocked','No automatic numeric regimen' in await text('#tt_xout'))
        await page.select_option('#tt_xsteady','yes');await page.fill('#tt_xlevel','18');await page.click('#tt_xrun');t('teaching toxic level blocked','No automatic numeric regimen' in await text('#tt_xout'))
        # ---- rewritten modules
        await page.select_option('#research-reviewed','yes')
        for mod,expected in [('dig','137.5 mcg'),('phen','350 mg/day'),('tacro','5 mg/day'),('cyclo','250 mg/day'),('ped','Amiodarone subsequent'),('split','375 + 187.5 + 187.5 = 750 mcg')]:
            await setmod(mod);x=await text('#newout-'+mod);t(mod+' supported UI calculates',expected in x and await page.locator('#newout-'+mod+' [data-status=estimate]').count()==1,x)
        for mod,ch in [('dig',{'hours':5}),('dig',{'days':1}),('dig',{'targetVerified':''}),('dig',{'toxicity':'yes'}),('phen',{'level2':8}),('phen',{'albumin':25}),('phen',{'form':'IV'}),('phen',{'days2':2}),('tacro',{'trough':''}),('tacro',{'hours':2}),('tacro',{'interaction':'yes'}),('tacro',{'maintenance':''}),('cyclo',{'days':1}),('cyclo',{'protocol':''}),('cyclo',{'targetVerified':''}),('ped',{'weightVerified':''}),('ped',{'ageDays':20}),('ped',{'conc':0}),('ped',{'adultJ':200}),('split',{'total':700})]:
            await setmod(mod,ch);x=await text('#newout-'+mod);t(mod+' invalid input clears result '+str(ch),'withheld' in x and await page.locator('#newout-'+mod+' .big').count()==0,x)
        await setmod('phen',{'matrix':'free','level':.8,'level2':1.4,'target':1.5,'albumin':None,'crcl':None,'liver':'yes'});t('phenytoin free UI works',await page.locator('#newout-phen [data-status=estimate]').count()==1)
        await setmod('ped',{'rhythm':'nonshockable','conc':None,'adultJ':None,'anti':''});x=await text('#newout-ped');t('paediatric nonshockable excludes shock/antiarrhythmic','Amiodarone' not in x and 'Defibrillation educational reference:' not in x)
        # ---- legacy modules
        await page.select_option('#acute-screen','clear')
        c2={'tage':'45','tsex':'Male','tht':'178','twt':'75','tsmk':'Yes','tchf':'No','tliv':'No','tdrug':'none','tform':'Theophylline oral','ttgt':'10','ttau':'12','ton':'Yes','tcur':'6','tdose':'300','tlvl':'6','tss':'Yes'}
        await legacy(c2,'trun');x=await text('#tout');t('legacy theophylline unverified sample blocked','withheld' in x and 'Adjusted:' not in x,x)
        await legacy({'theo-product':'Synthetic verified product','theo-hours':'6','theo-days':'3','theo-sample':'oralpeak'},'trun');x=await text('#tout')
        t('legacy theophylline 25% cap after rounding','Adjusted: 350 mg every 12 h' in x and 'Adjusted: 400' not in x,x)
        await legacy({'tss':'No'},'trun');x=await text('#tout');t('legacy nonsteady blocked','withheld' in x and 'Adjusted:' not in x)
        await legacy({'tage':'35','tsex':'Male','tht':'175','twt':'70','tsmk':'No','tchf':'No','tliv':'No','tdrug':'none','tform':'Aminophylline IV','ttgt':'10','ton':'No','tcur':'','tdose':'','tlvl':''},'trun');x=await text('#tout')
        t('legacy aminophylline conversion','Loading: 440 mg' in x and 'Infusion: 35 mg/h' in x,x)
        await legacy({'tage':'40','tsex':'Male','tht':'150','twt':'43','tform':'Aminophylline IV','ttgt':'10','ton':'No','tcur':'','tdose':'','tlvl':''},'trun');x=await text('#tout')
        t('legacy half-point guard (exact 21.5 mg/h -> 22)','Infusion: 22 mg/h' in x,x)
        await page.evaluate("document.getElementById('tout').innerHTML='<div class=big>999 mg</div><div class=\"msg e\">Critical test</div>'")
        t('legacy critical output intercepted','999' not in await text('#tout'))
        for vals,fn,oid in [({'trend':'Worsening'},'run','out'),({'gtrend':'Stable','gscr':'0'},'grun','gout'),({'find':'Other / per protocol'},'frun','fout'),({'zlvl':'6'},'zrun','zout')]:
            await legacy(vals,fn);t(fn+' legacy guard','withheld' in await text('#'+oid))
        for key in ['dig','phen','tacro','cyclo','ped','theo','vanc','gent','amik','tobra','linez','fluc','anticoag','theotutor']:
            await nav(key);t('navigation '+key,True)
        await nav('dig');await page.select_option('#research-reviewed','yes');await setmod('dig');await page.locator('[data-reset=dig]').click()
        t('reset clears dig result','withheld' in await text('#newout-dig') and await page.locator('#newout-dig .big').count()==0)
        for m in ['dig','phen','tacro','cyclo','ped','split']:await setmod(m)
        await page.select_option('#research-reviewed','')
        t('global scope reset clears rewritten results',all([await page.locator('#newout-'+m+' .big').count()==0 and await page.locator('#newout-'+m+' [data-status=blocked]').count()==1 for m in ['dig','phen','tacro','cyclo','ped','split']]))
        await page.set_viewport_size({'width':390,'height':844})
        await page.select_option('#research-reviewed','yes')
        for key in ['dig','phen','tacro','cyclo','ped']:
            await nav(key);await setmod(key);t(key+' mobile page overflow',await page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'))
        await nav('theotutor');t('teaching mobile page overflow',await page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'))
        t('no uncaught JavaScript errors',not errs,errs)
        t('teaching UI script has no innerHTML',('innerHTML' not in (await page.evaluate('document.getElementById("src-teaching-ui").textContent'))))
        await b.close()
    server.shutdown()
    res={'browser':'Chromium / Playwright','passed':sum(x['passed'] for x in rec),'failed':sum(not x['passed'] for x in rec),'checks':rec}
    (ROOT/'BROWSER_TEST_RESULTS.json').write_text(json.dumps(res,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in res.items() if k!='checks'}))
    for x in rec:
        if not x['passed']:print('FAIL',x['name'],x['detail'])
    return res
if __name__=='__main__':
    r=asyncio.run(main());raise SystemExit(1 if r['failed'] else 0)
