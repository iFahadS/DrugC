# Patient-bar tests (7.10). Run: python tests/patientbar.py
import asyncio,json,functools,http.server,threading
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
async def main():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    rec=[]
    def t(name,ok,detail=''):rec.append({'name':name,'passed':bool(ok),'detail':str(detail)[:200]})
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True);pg=await b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{server.server_port}/')
        val=lambda i:pg.evaluate('(i)=>document.getElementById(i).value',i)
        cls=lambda i:pg.evaluate('(i)=>document.getElementById(i).classList.contains("pbsync")',i)
        async def bar(age,sex,ht,wt,scr,unit):
            await pg.select_option('#pb_unit',unit);await pg.select_option('#pb_sex',sex)
            for k,v in [('age',age),('ht',ht),('wt',wt),('scr',scr)]:await pg.fill('#pb_'+k,str(v))
        await pg.select_option('#research-reviewed','yes');await pg.select_option('#acute-screen','clear')
        await bar(50,'Male',175,80,1.0,'mg')
        calc=await pg.inner_text('#pb_calc')
        t('bar computes IBW, BMI and CrCl (independent: IBW 70.5, BMI 26.1, CrCl 100.0)','IBW 70.5' in calc and 'BMI 26.1' in calc and 'CrCl (Cockcroft-Gault, actual weight) 100.0' in calc,calc)
        for fid,exp in [('age','50'),('gage','50'),('dig__age','50'),('tage','50'),('zage','50'),('fage','50'),('ac_age','50'),('phen__age','50'),('wt','80'),('gwt','80'),('dig__weight','80'),('twt','80'),('zwt','80'),('fwt','80'),('ac_weight','80'),('ht','175'),('ght','175'),('dig__height','175'),('tht','175'),('scr','1.0'),('gscr','1.0'),('zscr','1.0'),('fscr','1.0'),('ac_scr','1.0'),('dig__scr','1'),('sex','Male'),('gsex','Male'),('dig__sex','Male'),('tsex','Male'),('zsex','Male'),('fsex','Male'),('ac_sex','Male')]:
            t(f'bar fills {fid}',await val(fid)==exp,await val(fid))
        t('filled fields are marked',await cls('wt') and await cls('dig__scr'))
        t('paediatric module is not touched',await val('ped__weight')=='' and await val('ped__ageDays')=='')
        await pg.select_option('#pb_unit','umol');await pg.fill('#pb_scr','88.4')
        t('umol/L: unit selects follow, mg/dL-only field converts',await val('unit')=='umol' and await val('gunit')=='umol' and await val('ac_unit')=='umol' and await val('dig__scr')=='1' and await val('scr')=='88.4',(await val('unit'),await val('dig__scr')))
        calc=await pg.inner_text('#pb_calc');t('CrCl identical after unit change','CrCl (Cockcroft-Gault, actual weight) 100.0' in calc,calc)
        await pg.fill('#wt','85');t('manual edit removes the marker (override)',not await cls('wt') and await val('wt')=='85')
        await pg.fill('#pb_wt','90');t('bar change overwrites the override and re-marks',await val('wt')=='90' and await cls('wt'))
        await pg.select_option('#pb_unit','mg');await pg.fill('#pb_scr','1.0');await pg.fill('#pb_wt','80')
        await pg.locator('#modes button[data-m="1"]').click()
        for k,v in {'ti':'1','tau':'12','mic':'1','tauc':'500','ttr':'15'}.items():await pg.fill('#'+k,v)
        await pg.evaluate('()=>{try{run()}catch(e){}}');out=await pg.inner_text('#out')
        t('vancomycin calculator uses bar values (CrCl 100.0 in its details)','100.0' in out,out[:120])
        await pg.click('#pb_clear')
        t('clear empties bar and every filled field',all([await val(i)=='' for i in ['pb_age','pb_wt','age','gage','dig__weight','tht','zscr','ac_scr','dig__scr','ac_sex']]))
        t('clear removes markers',not await cls('wt'))
        t('summary resets',await pg.inner_text('#pb_sum')=='no data entered')
        await pg.evaluate('()=>{document.getElementById("pbar").open=true}');await pg.click('#pb_done');t('Done button collapses the bar',not await pg.evaluate('()=>document.getElementById("pbar").open'))
        t('no uncaught JavaScript errors',not errs,errs)
        await b.close()
    server.shutdown()
    out={'passed':sum(r['passed'] for r in rec),'failed':sum(not r['passed'] for r in rec),'checks':rec}
    (ROOT/'PATIENTBAR_TEST_RESULTS.json').write_text(json.dumps(out,indent=1))
    print(json.dumps({k:out[k] for k in ('passed','failed')}))
    for r in rec:
        if not r['passed']:print('FAIL',r['name'],r['detail'])
    raise SystemExit(1 if out['failed'] else 0)
asyncio.run(main())
