const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const vm=require('node:vm');
const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
function script(id){const m=html.match(new RegExp('<script id="'+id+'">([\\s\\S]*?)</script>'));if(!m)throw Error('missing script '+id);return m[1];}
const ctx=vm.createContext({});ctx.window=ctx;
for(const id of ['src-dosing-core','src-theo-core','src-cases'])vm.runInContext(script(id),ctx);
const C=ctx.DosingCore,T=ctx.TheoTeach,CASES=ctx.THEO_CASES;
const F=JSON.parse(fs.readFileSync(path.join(__dirname,'fixtures.json')));
const REF=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/reference_cases.json')));
const RAND=JSON.parse(fs.readFileSync(path.join(__dirname,'generated/random_expected.json')));
const records=[];function t(name,fn){try{fn();records.push({name,passed:true})}catch(e){records.push({name,passed:false,error:e.message})}}
const base=m=>({...F.common,...F[m]});const calc=(m,p={})=>C.calculate(m,{...base(m),...p});const close=(a,b,tol=1e-7)=>assert.ok(Math.abs(a-b)<=tol,`${a} != ${b}`);
t('embedded cases equal committed reference file',()=>assert.deepEqual(JSON.parse(JSON.stringify(CASES)),REF));
// ---- rewritten modules
for(const m of ['dig','phen','tacro','cyclo','ped','split'])t(m+' supported path works',()=>assert.equal(calc(m).ok,true,JSON.stringify(calc(m))));
for(const m of ['dig','phen','tacro','cyclo'])for(const [k,v] of Object.entries({age:17,toxicity:'yes',rrt:'yes',pregnancy:'yes',stable:'',interaction:'yes',adherence:'',sample:'',steady:''}))t(m+' blocks '+k,()=>assert.equal(calc(m,{[k]:v}).ok,false));
t('digoxin same-time target',()=>{const x=calc('dig').data;close(x.raw,125*.8/.7);close(x.expectedSameTime,.7*x.candidate/125);assert.ok(x.candidate<=156.25)});
for(const [k,v] of Object.entries({hours:5,days:1,targetVerified:'',level:2,step:0,interval:0,scr:0,sex:'',hf:''}))t('dig blocks '+k,()=>assert.equal(calc('dig',{[k]:v}).ok,false));
t('dig split exact',()=>{const x=calc('split').data;assert.deepEqual(JSON.parse(JSON.stringify(x.parts)),[375,187.5,187.5])});
t('dig split no independent round-up',()=>assert.equal(calc('split',{total:700,step:62.5}).ok,false));
t('dig split unknown order blocks',()=>assert.equal(calc('split',{orderVerified:''}).ok,false));
t('pheny fit recovers parameters',()=>{const d=calc('phen').data;close(d.Km,4);close(d.Vmax,450);close(d.candidate,350);close(d.expected,14)});
t('pheny free fit',()=>{const d=calc('phen',{matrix:'free',level:.8,level2:1.4,target:1.5,albumin:null,crcl:null,liver:'yes'});assert.equal(d.ok,true);close(d.data.Km,.4);close(d.data.Vmax,450)});
for(const [k,v] of Object.entries({form:'IV',days:9,days2:0,pairs:'',matrix:'corrected',albumin:25,crcl:30,liver:'yes',level:0,level2:25,dose2:300,target:30,step:0}))t('pheny blocks '+k,()=>assert.equal(calc('phen',{[k]:v}).ok,false));
t('pheny hepatic unknown blocks even for free',()=>assert.equal(calc('phen',{matrix:'free',level:.8,level2:1.4,target:1.5,liver:''}).ok,false));
t('pheny inconsistent pair',()=>assert.equal(calc('phen',{level:14,level2:8}).ok,false));
t('pheny negative Km',()=>assert.equal(calc('phen',{dose:100,level:8,dose2:350,level2:14}).ok,false));
t('tacro candidate',()=>{const d=calc('tacro').data;close(d.candidate,5);close(d.perDose,2.5);close(d.expected,7.5);assert.ok(d.changePct<=25)});
t('cyclo candidate',()=>{const d=calc('cyclo').data;close(d.candidate,250);close(d.perDose,125);close(d.expected,125)});
for(const m of ['tacro','cyclo'])for(const [k,v] of Object.entries({maintenance:'',months:1,targetVerified:'',trough:'',liver:'yes',days:2,hours:2,followup:0,protocol:'',assay:'',organ:'',level:0,limitPct:50}))t(m+' blocks '+k,()=>assert.equal(calc(m,{[k]:v}).ok,false));
t('tacro ER blocked',()=>assert.equal(calc('tacro',{form:'ER'}).ok,false));
t('cyclo unknown product blocked',()=>assert.equal(calc('cyclo',{form:'generic'}).ok,false));
t('cyclo Sandimmune same product',()=>assert.equal(calc('cyclo',{form:'Original (Sandimmune)'}).ok,true));
t('tacro no feasible increment',()=>assert.equal(calc('tacro',{dose:.5,limitPct:25}).ok,false));
t('ped epinephrine',()=>{const d=calc('ped').data;close(d.rows[0].mg,.6);close(d.rows[0].ml,6)});
t('ped amiodarone caps',()=>{const d=calc('ped').data;close(d.rows[1].mg,300);close(d.rows[2].mg,150);close(d.rows[1].ml,60);close(d.rows[2].ml,30)});
t('ped shocks',()=>assert.deepEqual(JSON.parse(JSON.stringify(calc('ped').data.shocks)),{first:120,second:240,subsequentMin:240,subsequentMax:360}));
t('ped nonshockable',()=>{const d=calc('ped',{rhythm:'nonshockable',conc:null,adultJ:null,anti:''}).data;assert.equal(d.shocks,null);assert.equal(d.rows.length,1)});
t('ped lidocaine',()=>{const d=calc('ped',{anti:'lidocaine',conc:10}).data;assert.equal(d.rows.length,2);close(d.rows[1].mg,60);close(d.rows[1].ml,6)});
t('ped absurd volume blocked',()=>assert.equal(calc('ped',{conc:1}).ok,false));
for(const [k,v] of Object.entries({training:'',weightVerified:'',concentrationVerified:'',ageDays:27,weight:0,rhythm:'SVT',adultJ:200,anti:'both',conc:0}))t('ped blocks '+k,()=>assert.equal(calc('ped',{[k]:v}).ok,false));
for(let d=1;d<=1000;d++)t('rounding limit '+d,()=>{const x=C.bounded(d*1.25,50,50,d*1.25);if(x!==null){assert.ok(x<=d*1.25+1e-8);assert.ok(x>=50);close(x/50,Math.round(x/50))}});
for(const v of [NaN,Infinity,-Infinity,0,-1])t('bounded invalid '+v,()=>assert.equal(C.bounded(v,50,50,500),null));
t('case2 cap after rounding',()=>assert.equal(C.bounded(375,50,50,375),350));
// ---- teaching module: 30 reference cases vs independent exact solver
function cmp(c,e,o){assert.equal(o.status,e.status);assert.ok(Math.abs(o.dw-e.dw)<1e-5);for(const k of ['LD','rate','dose']){if(e[k]!==undefined&&e[k]!==null)assert.equal(o[k],e[k])}if(e.status==='ok'&&'adjusted' in e)assert.equal(o.adjusted??null,e.adjusted);
 assert.equal(o.LD_status||null,e.LD_status||null);assert.equal(o.rate_status||null,e.rate_status||null);assert.equal(o.dose_status||null,e.dose_status||null);}
for(const c of REF)t('reference '+c.id,()=>cmp(c,c.expected,T.teach(c)));
for(const c of REF)t('worked steps '+c.id,()=>{const o=T.teach(c);assert.ok(o.steps.length>=2);assert.ok(o.steps.every(s=>s.title&&s.formula&&s.working&&s.result))});
for(const c of REF.filter(x=>x.expected.status==='blocked'))t('blocked has no numeric dose '+c.id,()=>{const o=T.teach(c);for(const k of ['LD','rate','dose','adjusted'])assert.equal(o[k],undefined)});
for(const r of RAND)t('exact-solver random '+r.case.id,()=>{const o=T.teach(r.case);if(o.status==='invalid')return;cmp(r.case,r.expected,o)});
t('half-point 55.5 rounds up',()=>assert.equal(T.teach({sex:'Female',ht:186,wt:74,form:'Aminophylline IV',target:15,tau:8}).rate,56));
for(const [n,c] of Object.entries({badSex:{sex:'',ht:175,wt:70,form:'Aminophylline IV',target:10},nanHt:{sex:'Male',ht:NaN,wt:70,form:'Aminophylline IV',target:10},lowTarget:{sex:'Male',ht:175,wt:70,form:'Aminophylline IV',target:2},oralNoTau:{sex:'Male',ht:175,wt:70,form:'Theophylline oral',target:10}}))t('teaching invalid '+n,()=>assert.equal(T.teach(c).status,'invalid'));
t('teaching unknown steady state blocks',()=>assert.equal(T.teach({sex:'Male',ht:175,wt:70,form:'Theophylline oral',target:10,tau:12,level:6,dose:300}).status,'blocked'));
const result={passed:records.filter(x=>x.passed).length,failed:records.filter(x=>!x.passed).length,failures:records.filter(x=>!x.passed)};
fs.writeFileSync(path.join(__dirname,'../CORE_TEST_RESULTS.json'),JSON.stringify(result,null,2));console.log(JSON.stringify({passed:result.passed,failed:result.failed}));for(const f of result.failures.slice(0,10))console.error(f);process.exitCode=result.failed?1:0;
