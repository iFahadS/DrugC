# Verification of the legacy calculators against independent simulation and label thresholds.
# Run: python tests/legacy.py
import asyncio,json,math,re,functools,http.server,threading
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def sim_peak_trough(D,CL,V,tau,ti,dt=0.002):
    k=CL/V;n_int=max(6,int(7*math.log(2)/k/tau)+3);C=0.0;pk=tr=0.0
    steps=int(round(tau/dt));tis=int(round(ti/dt))
    for n in range(n_int):
        for i in range(steps):
            C+=((D/ti/V) if i<tis else 0.0)*dt-k*C*dt
            if n==n_int-1 and i+1==tis:pk=C
        if n==n_int-1:tr=C
    return pk,tr
def level(D,CL,V,tau,ti,t_after):
    k=CL/V;pk=(D/ti/CL)*(1-math.exp(-k*ti))/(1-math.exp(-k*tau));return pk*math.exp(-k*t_after)
def agl(age,sex,ht,wt,scr,km,P,T):
    fem=sex=='Female';ibw=(45.5 if fem else 50)+2.3*max(0,ht/2.54-60)
    dw=wt if wt<ibw else (ibw+.4*(wt-ibw) if wt>1.2*ibw else ibw)
    crcl=max(0,(140-age)*dw/(72*scr))*(.85 if fem else 1)
    ke={'sz':.00293*crcl+.014,'mz':.0024*crcl+.01}[km];V=.25*dw;CL=ke*V;ti=.5
    rt=None
    for tt in [8,12,18,24,36,48,72]:
        if P*math.exp(-ke*(tt-ti))<=max(T,.01):rt=tt;break
    d=None
    if rt:d=math.floor(P*ti*CL*(1-math.exp(-ke*rt))/(1-math.exp(-ke*ti))/10+.5)*10
    return dict(dw=dw,crcl=crcl,ke=ke,V=V,CL=CL,rt=rt,d=d)
async def main():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    rec=[]
    def t(name,ok,detail=''):rec.append({'name':name,'passed':bool(ok),'detail':str(detail)[:300]})
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True);pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{server.server_port}/')
        await pg.select_option('#research-reviewed','yes');await pg.select_option('#acute-screen','clear')
        async def setv(vals):await pg.evaluate('(x)=>{for(const [k,v] of Object.entries(x)){const e=document.getElementById(k);if(e)e.value=v}}',vals)
        async def call(fn):return await pg.evaluate('(f)=>{try{window[f]();return "ok"}catch(e){return "ERR "+e.message}}',fn)
        rows=await pg.evaluate("()=>[[1000,4.2,49,12,1],[1250,6.5,56,12,1.5],[750,2.1,40,24,1],[2000,8,60,8,2],[500,1.2,45,24,2]].map(([D,CL,V,tau,ti])=>{const o=ss(D,CL,V,tau,ti);return {D,CL,V,tau,ti,pk:o.pk,tr:o.tr,auc:o.auc}})")
        for r in rows:
            pk,tr=sim_peak_trough(r['D'],r['CL'],r['V'],r['tau'],r['ti'])
            t(f"vancomycin ss() closed form vs simulation {r['D']}mg q{r['tau']}h",abs(pk-r['pk'])/r['pk']<.002 and abs(tr-r['tr'])/r['tr']<.002 and abs(r['auc']-r['D']*24/r['tau']/r['CL'])<1e-9,(pk,r['pk'],tr,r['tr']))
        await pg.locator('#modes button[data-m="3"]').click()
        for CL,V,D,tau,ti in [(5,50,1000,12,1),(3,45,750,24,1),(8,70,1500,12,1.5),(2,40,500,24,1),(4.2,55,1250,12,1)]:
            t2=tau-ti-2
            await setv({'age':'50','sex':'Male','ht':'175','wt':'80','scr':'1','unit':'mg','tau':str(tau),'ti':str(ti),'mic':'1','dose':str(D),'tauc':'500','ttr':'8','l1':f'{level(D,CL,V,tau,ti,1):.6f}','t1':'1','l2':f'{level(D,CL,V,tau,ti,t2):.6f}','t2':str(t2),'trend':'Stable','dial':'No','icu':'No','sep':'No','neph':'No','vld':'No','legacy-level-verified':'yes'})
            r=await call('run');txt=await pg.locator('#out').inner_text()
            m1=re.search(r'Clearance\s*([\d.]+) L/h',txt);m2=re.search(r'Volume of distribution\s*([\d.]+) L',txt)
            ok=bool(m1 and m2 and abs(float(m1.group(1))-CL)/CL<.01 and abs(float(m2.group(1))-V)/V<.01)
            t(f'vancomycin two-level fit recovers CL {CL} V {V}',ok and r=='ok',(r,m1 and m1.group(1),m2 and m2.group(1),txt[:100]))
        n0=len(errs)
        await setv({'age':'50','sex':'Male','ht':'175','wt':'80','scr':'3','unit':'mg','tau':'24','ti':'1','mic':'1','dose':'750','tauc':'900','ttr':'40','l1':'20','t1':'1','l2':'','t2':'','trend':'Stable','dial':'No','icu':'No','sep':'No','neph':'No','vld':'No','legacy-level-verified':'yes'})
        r=await call('run');t('vancomycin cap path does not throw',r=='ok' and len(errs)==n0,(r,errs[n0:]))
        await pg.locator('#modes button[data-m="1"]').click()
        await setv({'age':'50','sex':'Male','ht':'175','wt':'80','scr':'1','unit':'mg','tau':'12','ti':'1','mic':'1','dose':'','tauc':'500','ttr':'10','l1':'','t1':'','l2':'','t2':'','trend':'Stable','dial':'No','icu':'No','sep':'No','neph':'No','vld':'Yes'})
        r=await call('run');txt=await pg.locator('#out').inner_text()
        m=re.search(r'Infuse over at least\s*([\d.]+) h',txt);ld=re.search(r'(\d+) mg IV once',txt)
        t('vancomycin loading 25 mg/kg capped by 10 mg/min rate',bool(m and ld and int(ld.group(1))==2000 and abs(float(m.group(1))-2000/600)<0.06),(m and m.group(1),ld and ld.group(1),txt[:150]))
        for drug,km,P,T,age,sex,ht,wt,scr in [('gent','sz',8,1,50,'Male',175,80,1.0),('gent','sz',10,1,70,'Female',160,60,1.4),('amik','mz',25,5,45,'Male',180,90,0.9),('tobra','sz',8,1,60,'Female',165,70,1.1)]:
            await pg.locator(f'#drugs button[data-d="{drug}"]').click()
            await setv({'gdrug':drug,'gage':str(age),'gsex':sex,'ght':str(ht),'gwt':str(wt),'gscr':str(scr),'gunit':'mg','gdial':'No','gtrend':'Stable','gkm':km,'gp':str(P),'gt':str(T),'gd':'','gtau':''})
            r=await call('grun');txt=await pg.locator('#gout').inner_text();ref=agl(age,sex,ht,wt,scr,km,P,T)
            m=re.search(r'(\d+) mg every (\d+) h',txt);pt=re.search(r'Predicted end-infusion concentration / trough\s*([\d.]+) / ([\d.]+) mg/L',txt)
            ok=bool(m and ref['d'] and int(m.group(1))==ref['d'] and int(m.group(2))==ref['rt'])
            t(f'{drug} UI regimen equals independent formula',ok,(m and m.groups(),ref['d'],ref['rt'],txt[:160]))
            if m and pt:
                pk,tr=sim_peak_trough(int(m.group(1)),ref['CL'],ref['V'],int(m.group(2)),.5)
                t(f'{drug} predicted peak/trough equal simulation',abs(float(pt.group(1))-pk)<0.06 and abs(float(pt.group(2))-tr)<0.06,(pt.groups(),pk,tr))
        t('tobramycin-specific unsupported equation option removed',await pg.locator('#gkm option[value="tb"]').count()==0)
        await pg.locator('#drugs button[data-d="tobra"]').click();await setv({'gdrug':'tobra','gkm':'sz'});await call('grun')
        t('aminoglycoside result states the model used','Population model: ke = 0.00293 x CrCl + 0.014' in await pg.locator('#gout').inner_text())
        await pg.locator('#drugs button[data-d="fluc"]').click()
        async def fluc(vals):
            await setv({'fdial':'No','funit':'mg',**vals});await call('frun');return await pg.locator('#fout').inner_text()
        x=await fluc({'fage':'40','fsex':'Male','fwt':'72','fscr':'1','find':'Invasive candidiasis'});t('fluconazole normal renal: load 800 then 400','Load 800 mg once, then 400 mg every 24 h' in x,x[:200])
        x=await fluc({'fage':'70','fsex':'Female','fwt':'60','fscr':'1.5','find':'Invasive candidiasis'});t('fluconazole CrCl<=50: load capped at 400, maintenance halved','Load 400 mg once' in x and 'limited to 400 mg' in x,x[:260])
        x=await fluc({'fage':'40','fsex':'Male','fwt':'50','fscr':'1','find':'Invasive candidiasis'});t('fluconazole fixed (not weight-based) regimen at 50 kg','Load 800 mg once, then 400 mg every 24 h' in x and 'optimal dosage has not been established' in x,x[:260])
        x=await fluc({'fage':'40','fsex':'Male','fwt':'110','fscr':'1','find':'Invasive candidiasis'});t('fluconazole fixed regimen at 110 kg','Load 800 mg once, then 400 mg every 24 h' in x,x[:200])
        lin=lambda ind,age='40',scr='1',dial='No':{'zage':age,'zsex':'Male','zwt':'70','zscr':scr,'zunit':'mg','zdial':dial,'zind':ind,'zser':'No','zlvl':'','zdays':''}
        async def linz(vals):
            await setv(vals);await call('zrun');return await pg.locator('#zout').inner_text()
        await pg.locator('#drugs button[data-d="linez"]').click()
        x=await linz(lin(''));t('linezolid requires an indication','indication' in x and 'every 12 h' not in x,x[:200])
        for ind,dose,route,dur in [('np','600','IV or PO','10 to 14'),('cap','600','IV or PO','10 to 14'),('csssi','600','IV or PO','10 to 14'),('vre','600','IV or PO','14 to 28'),('ussi','400','orally','10 to 14')]:
            x=await linz(lin(ind));t(f'linezolid label regimen {ind}',f'{dose} mg every 12 h, {route}' in x and f'{dur} days' in x,x[:260])
        x=await linz(lin('ussi',scr='4'));t('linezolid uncomplicated skin still 400 mg with renal impairment (no adjustment)','400 mg every 12 h' in x and 'does not require renal dose adjustment' in x,x[:260])
        x=await linz(lin('vre',dial='Hemodialysis'));t('linezolid dialysis blocked','withheld' in x and 'every 12 h' not in x,x[:200])
        x=await fluc({'fage':'40','fsex':'Male','fwt':'72','fscr':'1','find':'Oesophageal candidiasis'});t('fluconazole oesophageal 200 then 100','Load 200 mg once, then 100 mg every 24 h' in x,x[:200])
        async def ac(p):return await pg.evaluate('(p)=>{const r=acDose({week:[],...p});return {status:r.status,dose:r.dose??null,hours:r.hours??null}}',p)
        cases=[
         ({'drug':'rivaroxaban','ind':'af','crcl':50,'weight':70},15,24),({'drug':'rivaroxaban','ind':'af','crcl':50.01,'weight':70},20,24),
         ({'drug':'rivaroxaban','ind':'vte','crcl':15,'weight':70,'day':21},15,12),({'drug':'rivaroxaban','ind':'vte','crcl':15,'weight':70,'day':22},20,24),({'drug':'rivaroxaban','ind':'vte','crcl':14.9,'weight':70,'day':3},None,None),
         ({'drug':'dabigatran','ind':'af','crcl':30,'weight':70},75,12),({'drug':'dabigatran','ind':'af','crcl':30.01,'weight':70},150,12),({'drug':'dabigatran','ind':'af','crcl':14.9,'weight':70},None,None),
         ({'drug':'dabigatran','ind':'vte','crcl':30,'weight':70,'lead':7},None,None),({'drug':'dabigatran','ind':'vte','crcl':30.01,'weight':70,'lead':7},150,12),
         ({'drug':'edoxaban','ind':'af','crcl':95,'weight':70},60,24),({'drug':'edoxaban','ind':'af','crcl':95.01,'weight':70},None,None),({'drug':'edoxaban','ind':'af','crcl':50,'weight':70},30,24),({'drug':'edoxaban','ind':'af','crcl':50.01,'weight':70},60,24),
         ({'drug':'edoxaban','ind':'vte','crcl':80,'weight':60,'lead':7},30,24),({'drug':'edoxaban','ind':'vte','crcl':80,'weight':60.1,'lead':7},60,24),({'drug':'edoxaban','ind':'vte','crcl':50,'weight':90,'lead':7},30,24),
         ({'drug':'fondaparinux','ind':'vte','crcl':60,'weight':49.9},5,24),({'drug':'fondaparinux','ind':'vte','crcl':60,'weight':50},7.5,24),({'drug':'fondaparinux','ind':'vte','crcl':60,'weight':100},7.5,24),({'drug':'fondaparinux','ind':'vte','crcl':60,'weight':100.1},10,24),
         ({'drug':'fondaparinux','ind':'vte','crcl':29.9,'weight':70},None,None),({'drug':'fondaparinux','ind':'surgical','crcl':60,'weight':49.9},None,None),
         ({'drug':'enoxaparin','ind':'vte','crcl':30,'weight':80},80,12),({'drug':'enoxaparin','ind':'vte','crcl':29.9,'weight':80},80,24),
         ({'drug':'enoxaparin','ind':'medical','crcl':30,'weight':80},40,24),({'drug':'enoxaparin','ind':'medical','crcl':29.9,'weight':80},30,24),
         ({'drug':'apixaban','ind':'af','crcl':60,'weight':60,'age':80,'scr':1.0},2.5,12),({'drug':'apixaban','ind':'af','crcl':60,'weight':60.1,'age':80,'scr':1.0},5,12),({'drug':'apixaban','ind':'af','crcl':60,'weight':70,'age':79,'scr':1.5},5,12),({'drug':'apixaban','ind':'af','crcl':60,'weight':70,'age':80,'scr':1.5},2.5,12)]
        for p,dose,hours in cases:
            r=await ac(p);ok=(r['status']=='review') if dose is None else (r['status']=='dose' and abs(r['dose']-dose)<1e-9 and r['hours']==hours)
            t('anticoagulant label boundary '+json.dumps(p,sort_keys=True),ok,r)
        # ---------------- legacy theophylline calculator vs the independent exact-fraction solver (30 fixture cases)
        import importlib.util
        spec=importlib.util.spec_from_file_location('gen_reference',ROOT/'tests'/'gen_reference.py');gr=importlib.util.module_from_spec(spec);spec.loader.exec_module(gr)
        await pg.locator('#drugs button[data-d="theo"]').click()
        for c in gr.build_reference():
            e=c['expected'];IV=c['form']!='Theophylline oral';lvl=c.get('level')
            v={'tage':'40','tsex':c['sex'],'tht':str(c['ht']),'twt':str(c['wt']),'tsmk':'Yes' if c['smoker'] else 'No','tchf':'Yes' if c['hf'] else 'No','tliv':'Yes' if c['liver'] else 'No','tdrug':c['drug'],'tform':c['form'],'ttgt':str(c['target']),'ttau':str(c['tau']),
               'ton':'Yes' if (c.get('on') or lvl is not None) else 'No','tcur':'' if c.get('cur') is None else str(c['cur']),'tdose':'' if c.get('dose') is None else str(c['dose']),'tlvl':'' if lvl is None else str(lvl),'tss':'No' if c.get('steady') is False else 'Yes',
               'theo-product':'Fixture product','theo-hours':'200' if IV else '6','theo-days':'10' if IV else '3','theo-sample':'ivsteady' if IV else 'oralpeak'}
            if lvl is not None and IV:v['tcur']=str(lvl)
            await setv(v);r=await call('trun');x=await pg.locator('#tout').inner_text()
            if e['status']=='blocked':ok='withheld' in x and 'Loading:' not in x and 'Adjusted:' not in x
            elif lvl is not None:
                m=re.search(r'Adjusted: (\d+) mg',x);ok=bool(m and int(m.group(1))==int(e['adjusted']))
                if IV and not m:ok='withheld' in x and False
            elif IV:
                capped=bool(e.get('LD_status') or e.get('rate_status'))
                if capped:ok='withheld' in x
                else:
                    ml=re.search(r'Loading: (\d+) mg',x);mr=re.search(r'Infusion: (\d+) mg/h',x)
                    ok=bool(mr and int(mr.group(1))==int(e['rate'])) and ((e['LD']<=0 and 'No loading dose needed' in x) or bool(ml and int(ml.group(1))==int(e['LD'])))
            else:
                if e.get('dose_status'):ok='Population estimate withheld' in x
                else:
                    m=re.search(r'(\d+) mg every (\d+) h \(theophylline\)',x);ok=bool(m and int(m.group(1))==int(e['dose']) and int(m.group(2))==c['tau'])
            t('legacy theophylline equals exact solver '+c['id']+' '+c['title'],ok and r=='ok',(r,x[:260].replace(chr(10),' | ')))
        t('no uncaught JavaScript errors',not errs,errs)
        await b.close()
    server.shutdown()
    res={'passed':sum(x['passed'] for x in rec),'failed':sum(not x['passed'] for x in rec),'checks':rec}
    (ROOT/'LEGACY_TEST_RESULTS.json').write_text(json.dumps(res,indent=2))
    print(json.dumps({k:v for k,v in res.items() if k!='checks'}))
    for x in rec:
        if not x['passed']:print('FAIL',x['name'],x['detail'])
    return res
if __name__=='__main__':
    r=asyncio.run(main());raise SystemExit(1 if r['failed'] else 0)
