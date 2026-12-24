# Phase-2 tests (7.10): command palette, accessibility audit, contrast, copy buttons. Run: python tests/phase2.py
import asyncio,json,functools,http.server,threading
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
PROBE=r"""(sel)=>{
const parse=s=>{const m=s.match(/rgba?\(([^)]+)\)/);const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}};
const lum=c=>{const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b)};
const over=(f,b)=>({r:f.r*f.a+b.r*(1-f.a),g:f.g*f.a+b.g*(1-f.a),b:f.b*f.a+b.b*(1-f.a),a:1});
const bgOf=el=>{let stack=[];let e=el;while(e){const c=parse(getComputedStyle(e).backgroundColor);if(c.a>0)stack.push(c);if(c.a>=1)break;e=e.parentElement}
 let base={r:255,g:255,b:255,a:1};if(stack.length&&stack[stack.length-1].a<1){const bd=parse(getComputedStyle(document.body).backgroundColor);base=bd.a>0?bd:base}
 let cur=stack.length&&stack[stack.length-1].a>=1?stack.pop():base;while(stack.length)cur=over(stack.pop(),cur);return cur};
const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05)};
const el=document.querySelector(sel);if(!el)return null;const bg=bgOf(el);const fg=over(parse(getComputedStyle(el).color),bg);
return {fg:ratio(fg,bg),border:(()=>{const bc=parse(getComputedStyle(el).borderTopColor);return ratio(over(bc,bg),bg)})()};}"""
async def main():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    rec=[]
    def t(name,ok,detail=''):rec.append({'name':name,'passed':bool(ok),'detail':str(detail)[:240]})
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True)
        ctx=await b.new_context(viewport={'width':900,'height':900},permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.set_default_timeout(5000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(url)
        hidden=lambda i:pg.evaluate('(i)=>document.getElementById(i).classList.contains("hide")',i)
        val=lambda i:pg.evaluate('(i)=>document.getElementById(i).value',i)
        opts=lambda:pg.evaluate('()=>[...document.querySelectorAll("#cmdk_list [role=option]")].map(e=>e.textContent)')
        async def open_pal():
            await pg.keyboard.press('Control+k');await pg.wait_for_function('()=>!document.getElementById("cmdk").classList.contains("hide")')
        # ---------- command palette
        await pg.focus('#pb_age')
        await open_pal()
        t('Ctrl+K opens the palette and focuses the search box',await pg.evaluate('()=>document.activeElement.id')=='cmdk_in')
        t('page content is inert while the palette is open',await pg.evaluate('()=>document.getElementById("main").hasAttribute("inert")'))
        t('palette exposes dialog/combobox/listbox semantics',await pg.evaluate('()=>{const d=document.getElementById("cmdk"),i=document.getElementById("cmdk_in");return d.getAttribute("role")==="dialog"&&d.getAttribute("aria-modal")==="true"&&i.getAttribute("role")==="combobox"&&document.getElementById("cmdk_list").getAttribute("role")==="listbox"}'))
        await pg.keyboard.press('Escape')
        t('Esc closes and focus returns to the previous element',await hidden('cmdk') and await pg.evaluate('()=>document.activeElement.id')=='pb_age' and not await pg.evaluate('()=>document.getElementById("main").hasAttribute("inert")'))
        await open_pal();await pg.keyboard.type('vanc');o=await opts()
        t('typing "vanc" ranks Vancomycin first',len(o)>0 and 'Vancomycin' in o[0],o[:3])
        await pg.keyboard.press('Enter')
        t('Enter opens the vancomycin calculator and closes the palette',await hidden('cmdk') and not await hidden('vanc'))
        await open_pal();await pg.keyboard.type('aminoglycoside');o=' '.join(await opts())
        t('"aminoglycoside" lists gentamicin, amikacin and tobramycin',all(x in o for x in ['Gentamicin','Amikacin','Tobramycin']),o)
        await pg.keyboard.press('Control+k')
        t('Ctrl+K toggles the palette closed',await hidden('cmdk'))
        await open_pal();await pg.keyboard.type('warfarin');await pg.keyboard.press('Enter')
        t('"warfarin" opens the anticoagulant calculator',not await hidden('anticoag'))
        await open_pal();first=await pg.evaluate('()=>document.getElementById("cmdk_in").getAttribute("aria-activedescendant")')
        await pg.keyboard.press('ArrowDown');second=await pg.evaluate('()=>document.getElementById("cmdk_in").getAttribute("aria-activedescendant")')
        await pg.keyboard.press('ArrowUp');back=await pg.evaluate('()=>document.getElementById("cmdk_in").getAttribute("aria-activedescendant")')
        t('arrow keys move the active option (and wrap)',first!=second and back==first,(first,second,back))
        await pg.keyboard.press('ArrowUp');wrap=await pg.evaluate('()=>document.getElementById("cmdk_in").getAttribute("aria-activedescendant")')
        t('ArrowUp from the first option wraps to the last',wrap!=first,wrap)
        await pg.keyboard.press('Tab');t('Tab keeps focus inside the palette',await pg.evaluate('()=>document.activeElement.id')=='cmdk_in')
        await pg.keyboard.type('zzzzqq');t('no match shows an explicit message',await pg.evaluate('()=>document.getElementById("cmdk_list").textContent.includes("No matching")'))
        await pg.keyboard.press('Enter');t('Enter with no match does nothing and keeps the palette open',not await hidden('cmdk'))
        await pg.keyboard.press('Escape')
        await pg.select_option('#pb_sex','Male')
        for k,v in [('age',50),('ht',175),('wt',80),('scr',1.0)]:await pg.fill('#pb_'+k,str(v))
        await open_pal();await pg.keyboard.type('clear patient');await pg.keyboard.press('Enter')
        t('"Clear patient" action empties the patient bar',await val('pb_age')=='' and await val('wt')=='')
        await open_pal();await pg.keyboard.type('go to patient');await pg.keyboard.press('Enter')
        t('"Go to patient bar" focuses the age field',await pg.evaluate('()=>document.activeElement.id')=='pb_age')
        await open_pal();await pg.keyboard.type('linezolid');o=await opts()
        t('a known drug offers "Add to medication list"',any('Add "linezolid"' in x for x in o),o)
        await pg.keyboard.press('ArrowUp');await pg.keyboard.press('Enter')
        t('adding from the palette puts the drug in the interaction list',await pg.evaluate('()=>window.MedList.includes("linezolid")'))
        await pg.click('#cmdkbtn');t('the visible search button opens the palette (touch)',not await hidden('cmdk'))
        await pg.mouse.click(5,5);t('clicking the backdrop closes the palette',await hidden('cmdk'))
        # ---------- accessibility audit
        a=await pg.evaluate("""()=>{const bad=[];document.querySelectorAll('input,select,textarea').forEach(e=>{if(e.type==='hidden')return;const ok=(e.labels&&e.labels.length)||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.title;if(!ok)bad.push(e.id||e.name||e.tagName)});
          const nb=[];document.querySelectorAll('button').forEach(e=>{if(!(e.textContent.trim()||e.getAttribute('aria-label')))nb.push(e.id||'?')});
          const ids=[...document.querySelectorAll('[id]')].map(e=>e.id),dup=ids.filter((x,i)=>ids.indexOf(x)!==i);
          const pos=[...document.querySelectorAll('[tabindex]')].filter(e=>+e.getAttribute('tabindex')>0).length;
          const blank=[...document.querySelectorAll('a[target=_blank]')].filter(e=>!/noopener/.test(e.rel)).length;
          const refs=[];document.querySelectorAll('[aria-controls],[aria-labelledby]').forEach(e=>{(e.getAttribute('aria-controls')||e.getAttribute('aria-labelledby')).split(' ').forEach(id=>{if(id&&!document.getElementById(id))refs.push(id)})});
          return {unlabeled:bad,unnamedButtons:nb,dup:[...new Set(dup)],posTab:pos,blank,badRefs:refs,lang:document.documentElement.lang,title:document.title,h1:document.querySelectorAll('h1').length,main:document.querySelectorAll('main').length,live:document.querySelectorAll('[aria-live]').length,controls:document.querySelectorAll('input,select,textarea').length}}""")
        t(f"every form control has an accessible name ({a['controls']} controls)",not a['unlabeled'],a['unlabeled'])
        t('every button has a name',not a['unnamedButtons'],a['unnamedButtons'])
        t('no duplicate ids',not a['dup'],a['dup']);t('no positive tabindex',a['posTab']==0)
        t('external links use rel=noopener',a['blank']==0);t('aria-controls / aria-labelledby targets exist',not a['badRefs'],a['badRefs'])
        t('document language, title, one h1 and one main landmark',a['lang']=='en' and a['title'] and a['h1']==1 and a['main']==1,a)
        t('result areas are live regions (at least 10)',a['live']>=10,a['live'])
        await pg.goto(url);await pg.keyboard.press('Tab')
        t('first Tab stop is the skip link',await pg.evaluate('()=>document.activeElement.className')=='skip')
        await pg.keyboard.press('Enter');t('skip link moves to the main content',await pg.evaluate('()=>location.hash')=='#main')
        reach=False
        for _ in range(14):
            await pg.keyboard.press('Tab')
            if await pg.evaluate('()=>document.activeElement.id')=='cmdkbtn':reach=True;break
        t('search button is reachable by keyboard',reach)
        o=await pg.evaluate('()=>{const e=document.activeElement;const s=getComputedStyle(e);return parseFloat(s.outlineWidth)>=2&&s.outlineStyle!=="none"}')
        t('keyboard focus shows a visible focus ring',o)
        await pg.focus('#pbar summary');open0=await pg.evaluate('()=>document.getElementById("pbar").open');await pg.keyboard.press('Enter')
        t('patient bar summary toggles with the keyboard',await pg.evaluate('()=>document.getElementById("pbar").open')!=open0)
        # ---------- contrast
        await pg.evaluate("""()=>{const c=document.createElement('div');c.className='card';c.id='probe';c.innerHTML='<div class="msg w">w</div><div class="msg e">e</div><div class="msg m">m</div><div class="sm">sm</div><div class="rev y">y</div><div class="rev n">n</div><a href="#">link</a><h2>H</h2>';document.getElementById('main').appendChild(c)}""")
        await pg.evaluate("document.getElementById('cmdk').classList.remove('hide');document.getElementById('cmdk_in').dispatchEvent(new Event('input'))")
        TEXT=['#probe .msg.w','#probe .msg.e','#probe .msg.m','#probe .sm','#probe .rev.y','#probe .rev.n','#probe a','#probe h2','label','button.c','#modes button.on','#pb_sum','input#pb_age','#cmdk_list li[aria-selected="true"]','#cmdk_list li:not([aria-selected="true"])']
        for th in ['light','dark']:
            await pg.evaluate("(t)=>document.documentElement.setAttribute('data-theme',t)",th)
            low=[]
            for s in TEXT:
                r=await pg.evaluate(PROBE,s)
                if r and r['fg']<4.5:low.append((s,round(r['fg'],2)))
            t(f'{th} theme: all text meets WCAG AA 4.5:1 ({len(TEXT)} samples)',not low,low)
            r=await pg.evaluate(PROBE,'input#pb_age');t(f'{th} theme: input border meets 3:1',r['border']>=3,round(r['border'],2))
        await pg.evaluate("document.documentElement.removeAttribute('data-theme')")
        # ---------- numbered steps + copy buttons
        await pg.evaluate("()=>{document.getElementById('pbar').open=true;document.getElementById('cmdk').classList.add('hide')}")
        await pg.select_option('#research-reviewed','yes');await pg.select_option('#acute-screen','clear')
        await pg.select_option('#pb_sex','Male')
        for k,v in [('age',50),('ht',175),('wt',80),('scr',1.0)]:await pg.fill('#pb_'+k,str(v))
        await pg.locator('#modes button[data-m="1"]').click()
        for k,v in {'ti':'1','tau':'12','mic':'1','tauc':'500','ttr':'15'}.items():await pg.fill('#'+k,v)
        await pg.evaluate('()=>{run()}')
        n_li=await pg.evaluate('()=>document.querySelectorAll("#out details.calc li").length')
        n_cp=await pg.evaluate('()=>document.querySelectorAll("#out details.calc button.cp").length')
        t('every calculation step has a Copy button',n_li>=3 and n_li==n_cp,(n_li,n_cp))
        t('a "Copy all steps" button exists',await pg.evaluate('()=>document.querySelectorAll("#out details.calc button.cp-all").length')==1)
        await pg.evaluate('()=>{document.querySelector("#out details.calc").open=true}')
        mk=await pg.evaluate('()=>{const li=document.querySelector("#out details.calc li");return [getComputedStyle(li,"::before").content,getComputedStyle(li).counterIncrement,getComputedStyle(li.parentElement).counterReset]}')
        t('steps are numbered by a CSS counter (marker, increment, reset)',mk[0]=='counter(s)' and mk[1].startswith('s') and mk[2].startswith('s'),mk)
        step_txt=await pg.evaluate('()=>{const li=document.querySelector("#out details.calc li");const c=li.cloneNode(true);c.querySelectorAll("button").forEach(b=>b.remove());return c.textContent.replace(/\\s+/g," ").trim()}')
        await pg.locator('#out details.calc button.cp').first.click();await pg.wait_for_timeout(150)
        clip=await pg.evaluate('()=>navigator.clipboard.readText()')
        t('Copy step puts exactly that step on the clipboard (no button text)',clip==step_txt and 'Copy' not in clip,clip[:120])
        lab=await pg.evaluate('()=>document.querySelector("#out details.calc button.cp").textContent')
        t('button confirms with "Copied"',lab=='Copied',lab)
        await pg.locator('#out details.calc button.cp-all').click();await pg.wait_for_timeout(150)
        clip=await pg.evaluate('()=>navigator.clipboard.readText()');lines=[l for l in clip.split('\n') if l.strip()]
        t('Copy all gives one numbered line per step',len(lines)==n_li and lines[0].startswith('1. ') and lines[-1].startswith(f'{n_li}. '),(len(lines),n_li))
        t('copied steps contain the equation and the CrCl result',('CrCl' in clip or 'Cockcroft' in clip) and '100' in clip,clip[:160])
        t('no uncaught JavaScript errors',not errs,errs)
        await b.close()
    server.shutdown()
    out={'passed':sum(r['passed'] for r in rec),'failed':sum(not r['passed'] for r in rec),'checks':rec}
    (ROOT/'PHASE2_TEST_RESULTS.json').write_text(json.dumps(out,indent=1))
    print(json.dumps({k:out[k] for k in ('passed','failed')}))
    for r in rec:
        if not r['passed']:print('FAIL',r['name'],r['detail'])
    raise SystemExit(1 if out['failed'] else 0)
asyncio.run(main())
