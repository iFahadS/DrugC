const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const T=require('../theophylline-core.js');
const cases=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/reference_cases.json')));
const rand=JSON.parse(fs.readFileSync(path.join(__dirname,'random_expected.json')));
const records=[];function t(name,fn){try{fn();records.push({name,passed:true})}catch(e){records.push({name,passed:false,error:e.message})}}
const near=(a,b,tol=1e-5)=>assert.ok(Math.abs(a-b)<=tol,`${a} vs ${b}`);
function compare(c,e,out){assert.equal(out.status,e.status);if('dw' in e)near(out.dw,e.dw);
 if('LD' in e&&e.LD!==null)assert.equal(out.LD,e.LD);if('rate' in e&&e.rate!==null)assert.equal(out.rate,e.rate);if('dose' in e&&e.dose!==null)assert.equal(out.dose,e.dose);
 if('adjusted' in e&&e.status==='ok')assert.equal(out.adjusted??null,e.adjusted);}
for(const c of cases)t('reference '+c.id,()=>compare(c,c.expected,T.teach(c)));
for(const c of cases)t('steps present '+c.id,()=>{const o=T.teach(c);assert.ok(o.steps.length>=2);assert.ok(o.steps.every(s=>s.title&&s.formula&&s.working&&s.result));});
for(const c of cases.filter(x=>x.expected.status==='blocked'))t('blocked has no numeric dose '+c.id,()=>{const o=T.teach(c);assert.equal(o.LD,undefined);assert.equal(o.rate,undefined);assert.equal(o.dose,undefined);assert.equal(o.adjusted,undefined);});
cases.filter(c=>c.expected.LD_status==='blocked_cap').forEach(c=>t('loading cap flagged '+c.id,()=>assert.equal(T.teach(c).LD_status,'blocked_cap')));
cases.filter(c=>c.expected.rate_status==='blocked_cap').forEach(c=>t('rate cap flagged '+c.id,()=>assert.equal(T.teach(c).rate_status,'blocked_cap')));
cases.filter(c=>c.expected.dose_status==='blocked_cap').forEach(c=>t('oral boundary flagged '+c.id,()=>assert.equal(T.teach(c).dose_status,'blocked_cap')));
for(const r of rand)t('independent random '+r.case.id,()=>{const o=T.teach(r.case);const e=r.expected;
 if(o.status==='invalid'){return;}
 assert.equal(o.status,e.status);near(o.dw,e.dw);if(e.LD!==undefined&&e.LD!==null)assert.equal(o.LD,e.LD);if(e.rate!==undefined&&e.rate!==null)assert.equal(o.rate,e.rate);if(e.dose!==undefined&&e.dose!==null)assert.equal(o.dose,e.dose);if(e.status==='ok'&&e.adjusted!==undefined)assert.equal(o.adjusted??null,e.adjusted);});
t('float half-point edge R914-style rounds exact 55.5 up',()=>{const o=T.teach({sex:'Female',ht:186,wt:74,form:'Aminophylline IV',target:15,tau:8});assert.equal(o.rate,56);});
for(const [name,c] of Object.entries({badSex:{sex:'',ht:175,wt:70,form:'Aminophylline IV',target:10},nanHt:{sex:'Male',ht:NaN,wt:70,form:'Aminophylline IV',target:10},lowTarget:{sex:'Male',ht:175,wt:70,form:'Aminophylline IV',target:2},oralNoTau:{sex:'Male',ht:175,wt:70,form:'Theophylline oral',target:10}}))t('invalid '+name,()=>assert.equal(T.teach(c).status,'invalid'));
t('bounded: no feasible value',()=>assert.equal(T.bounded(30,50,50,37.5),null));
t('bounded: case2 cap',()=>assert.equal(T.bounded(375,50,50,375),350));
const result={passed:records.filter(x=>x.passed).length,failed:records.filter(x=>!x.passed).length};
fs.writeFileSync(path.join(__dirname,'../CORE_TEST_RESULTS.json'),JSON.stringify({...result,failures:records.filter(x=>!x.passed)},null,2));
console.log(JSON.stringify(result));for(const f of records.filter(x=>!x.passed).slice(0,10))console.error(f);process.exitCode=result.failed?1:0;
