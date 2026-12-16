# Calculation-details tests: every calculator shows its equations; numbers in the details equal the displayed results;
# every referenced basis exists in the equation register. Run: python tests/details.py
import asyncio,json,math,re,functools,http.server,threading
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def nums(s):return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',s)]
async def main():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    rec=[]
    def t(name,ok,detail=''):rec.append({'name':name,'passed':bool(ok),'detail':str(detail)[:300]})
    reg={e['id']:e for e in json.loads((ROOT/'data/equations.json').read_text())['entries']}
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True);pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{server.server_port}/')
        await pg.select_option('#research-reviewed','yes');await pg.select_option('#acute-screen','clear')
        async def setv(vals):await pg.evaluate('(x)=>{for(const [k,v] of Object.entries(x)){const e=document.getElementById(k);if(e)e.value=v}}',vals)
        async def call(fn):return await pg.evaluate('(f)=>{try{window[f]();return "ok"}catch(e){return "ERR "+e.message}}',fn)
        async def details(sel):
            return await pg.evaluate('(s)=>{const d=document.querySelector(s+" details.calc");if(!d)return null;return {text:d.textContent,refs:[...d.querySelectorAll("[data-ref]")].map(e=>e.dataset.ref),open:d.open,steps:d.querySelectorAll("li").length}}',sel)
        async def check(mod,sel,must_contain):
            d=await details(sel)
            ok=bool(d) and d['steps']>=2 and all(m in d['text'] for m in must_contain) and all(r in reg for r in d['refs']) and 'unregistered reference' not in d['text']
            t(f'{mod}: details show equations, values, results and registered sources',ok,(d and (d['steps'],[m for m in must_contain if m not in d['text']],[r for r in d['refs'] if r not in reg])))
            return d
        # ---- vancomycin (independent recomputation)
        await pg.locator('#modes button[data-m="1"]').click()
        age,sex,ht,wt,scr,tau,ti,tauc=50,'Male',175,80,1.0,12,1,500
        await setv({'age':str(age),'sex':sex,'ht':str(ht),'wt':str(wt),'scr':str(scr),'unit':'mg','tau':str(tau),'ti':str(ti),'mic':'1','dose':'','tauc':str(tauc),'ttr':'12','l1':'','t1':'','l2':'','t2':'','trend':'Stable','dial':'No','icu':'No','sep':'No','neph':'No','vld':'Yes','legacy-level-verified':'yes'})
        await call('run');out=await pg.locator('#out').inner_text()
        d=await check('vancomycin','#out',['Equation:','(140 − age) × weight','CL (L/h) = 0.65 × CrCl × 0.06','Basis:','Loading dose'])
        crcl=(140-age)*wt/(72*scr);CL=.65*crcl*.06;dose=max(250,round(tauc*CL*tau/24/250)*250)
        t('vancomycin details CrCl equals independent computation',d and abs(nums(re.search(r'Creatinine clearance \(Cockcroft–Gault\).*?Result:\s*([\d.]+) mL/min',d['text'],re.S).group(1))[0]-crcl)<0.06)
        t('vancomycin details dose equals the displayed regimen and the independent computation',d and f'{dose} mg every {tau} h' in d['text'] and f'{dose} mg every {tau} h' in out,(dose,out[:300]))
        # ---- aminoglycosides
        await pg.locator('#drugs button[data-d="gent"]').click()
        await setv({'gdrug':'gent','gage':'50','gsex':'Male','ght':'175','gwt':'80','gscr':'1','gunit':'mg','gdial':'No','gtrend':'Stable','gkm':'sz','gp':'8','gt':'1','gd':'','gtau':''})
        await call('grun');out=await pg.locator('#gout').inner_text();m=re.search(r'(\d+) mg every (\d+) h',out)
        d=await check('gentamicin','#gout',['ke = 0.00293 × CrCl + 0.014','Dosing weight','dose = target peak × ti × CL'])
        t('gentamicin details dose and interval equal the displayed regimen',bool(m and d and f'{m.group(1)} mg (' in d['text'] and f'every {m.group(2)} h' in d['text']),(m and m.groups()))
        await pg.locator('#drugs button[data-d="amik"]').click();await setv({'gdrug':'amik','gkm':'mz','gp':'25','gt':'5'});await call('grun')
        d=await check('amikacin (alternative equation)','#gout',['ke = 0.0024 × CrCl + 0.010'])
        # ---- theophylline: IV, oral, adjustment
        await pg.locator('#drugs button[data-d="theo"]').click()
        base={'tage':'40','tsex':'Male','tht':'175','twt':'70','tsmk':'No','tchf':'No','tliv':'No','tdrug':'none','tform':'Aminophylline IV','ttgt':'10','ttau':'12','ton':'No','tcur':'','tdose':'','tlvl':'','tss':'Yes','theo-product':'x','theo-hours':'200','theo-days':'10','theo-sample':'ivsteady'}
        await setv(base);await call('trun');out=await pg.locator('#tout').inner_text()
        d=await check('theophylline IV','#tout',['CL = 0.04 L/kg/h','Loading dose','Maintenance infusion','Aminophylline correction'])
        ml=re.search(r'Loading: (\d+) mg',out);mr=re.search(r'Infusion: (\d+) mg/h',out)
        t('theophylline IV details equal displayed loading and infusion',bool(ml and mr and d and f'{ml.group(1)} mg (' in d['text'] and f'{mr.group(1)} mg/h (' in d['text']),(ml and ml.group(1),mr and mr.group(1)))
        await setv({**base,'tform':'Theophylline oral','theo-hours':'6','theo-days':'3','theo-sample':'oralpeak'});await call('trun');out=await pg.locator('#tout').inner_text()
        d=await check('theophylline oral','#tout',['Oral dose per interval','Predicted average concentration'])
        mo=re.search(r'(\d+) mg every (\d+) h \(theophylline\)',out)
        t('theophylline oral details equal displayed dose',bool(mo and d and f'{mo.group(1)} mg every {mo.group(2)} h' in d['text']))
        await setv({**base,'tform':'Theophylline oral','ton':'Yes','tcur':'6','tdose':'300','tlvl':'6','theo-hours':'6','theo-days':'3','theo-sample':'oralpeak'});await call('trun');out=await pg.locator('#tout').inner_text()
        d=await check('theophylline adjustment','#tout',['Level-based adjustment','capped at 1.25'])
        t('theophylline adjustment still shows the 25%-bounded result','Adjusted: 350 mg every 12 h' in out,out[:200])
        # ---- linezolid
        await pg.locator('#drugs button[data-d="linez"]').click()
        await setv({'zage':'40','zsex':'Male','zwt':'70','zscr':'1','zunit':'mg','zdial':'No','zind':'ussi','zser':'No','zlvl':'','zdays':''});await call('zrun');out=await pg.locator('#zout').inner_text()
        d=await check('linezolid','#zout',['Dose from the label table','400 mg orally every 12 h','Renal function'])
        t('linezolid details equal displayed dose','400 mg every 12 h' in out and d and '400 mg every 12 h' in d['text'])
        # ---- fluconazole (renal adjustment)
        await pg.locator('#drugs button[data-d="fluc"]').click()
        await setv({'fage':'70','fsex':'Female','fwt':'60','fscr':'1.5','funit':'mg','fdial':'No','find':'Invasive candidiasis'});await call('frun');out=await pg.locator('#fout').inner_text()
        d=await check('fluconazole','#fout',['Regimen from the label','Renal adjustment','loading limited to 400 mg'])
        t('fluconazole details equal displayed regimen','Load 400 mg once' in out and d and 'load 400 mg' in d['text'])
        # ---- anticoagulants
        await pg.locator('#drugs button[data-d="anticoag"]').click()
        async def ac_run(vals):
            await pg.select_option('#ac_drug',vals['drug']);await pg.select_option('#ac_ind',vals['ind'])
            for k in ['age','weight','scr']:await pg.fill('#ac_'+k,vals[k])
            await pg.select_option('#ac_sex',vals['sex']);await pg.select_option('#ac_unit',vals['unit'])
            for k in ['bleed','dialysis','unstable','pregnancy','liver','neuraxial','hit','interaction','otherAC','valve']:await pg.select_option('#ac_'+k,'No')
            await pg.click('#ac_calculate')
        safe={k:'No' for k in ['bleed','dialysis','unstable','pregnancy','liver','neuraxial','hit','interaction','otherAC','valve']}
        await ac_run({**safe,'drug':'apixaban','ind':'af','age':'82','sex':'Male','weight':'58','scr':'1.0','unit':'mg'})
        d=await details('#ac_out');out=await pg.locator('#ac_out').inner_text()
        t('anticoagulant: apixaban criteria shown and dose equals result',bool(d and 'at least 2 of' in d['text'] and '2.5 mg PO every 12 h' in d['text'] and '2.5 mg PO every 12 h' in out and all(r in reg for r in d['refs'])),(d and d['text'][:200]))
        await ac_run({**safe,'drug':'enoxaparin','ind':'vte','age':'60','sex':'Male','weight':'80','scr':'3.0','unit':'mg'})
        d=await details('#ac_out');out=await pg.locator('#ac_out').inner_text()
        t('anticoagulant: enoxaparin renal rule shown',bool(d and 'every 24 h' in d['text'] and 'every 24 h' in out),(d and d['text'][:240]))
        # ---- rewritten modules
        import json as J
        F=J.loads((ROOT/'tests/fixtures.json').read_text())
        async def newmod(mod,over=None):
            vals={**F['common'],**F[mod],**(over or {})}
            await pg.evaluate('(x)=>{for(const e of document.querySelectorAll("#"+x.mod+" [data-key]")){if(e.closest("#split")&&x.mod!=="split")continue;const v=x.vals[e.dataset.key];e.value=v==null?"":String(v);}NewModules.run(x.mod);}',{'mod':mod,'vals':vals})
        for mod,must,res in [('dig',['Digoxin clearance and volume','Sheiner'.replace('Sheiner','Vd (L) = 3.8'),'Proportional estimate'],'137.5'),('phen',['Km = (D2 − D1)','Vmax'],'350'),('tacro',['Proportional estimate from the trough'],'5'),('cyclo',['Proportional estimate from the trough'],'250'),('ped',['Epinephrine IV/IO','Defibrillation energies'],'0.6'),('split',['Exact split'],'375')]:
            await newmod(mod);d=await details('#newout-'+mod)
            t(f'{mod}: details show equations and registered sources',bool(d and all(m in d['text'] for m in must) and all(r in reg for r in d['refs']) and res in d['text']),(d and [m for m in must if m not in d['text']]))
        t('no uncaught JavaScript errors',not errs,errs)
        await b.close()
    server.shutdown()
    resj={'passed':sum(x['passed'] for x in rec),'failed':sum(not x['passed'] for x in rec),'checks':rec}
    (ROOT/'DETAILS_TEST_RESULTS.json').write_text(json.dumps(resj,indent=2));print(json.dumps({k:v for k,v in resj.items() if k!='checks'}))
    for x in rec:
        if not x['passed']:print('FAIL',x['name'],x['detail'])
    return resj
if __name__=='__main__':
    r=asyncio.run(main());raise SystemExit(1 if r['failed'] else 0)
