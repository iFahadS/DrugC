// Interaction rule tests. The label snapshots below were read from the FDA labels on 16 Dec 2026 and are
// independent of the rule file: every drug the label names must be matched with the right action.
const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const vm=require('node:vm');
const html=fs.readFileSync(process.env.INDEX_PATH||path.join(__dirname,'../index.html'),'utf8');
function script(id){const m=html.match(new RegExp('<script id="'+id+'"[^>]*>([\\s\\S]*?)</script>'));if(!m)throw Error('missing '+id);return m[1];}
const dataText=script('src-interactions');
const ctx=vm.createContext({});ctx.window=ctx;ctx.document={getElementById:id=>id==='src-interactions'?{textContent:dataText}:(id==='src-ext-layer'&&layerText?{textContent:layerText}:null)};
let layerText=null;try{layerText=script('src-ext-layer')}catch(e){}
if(process.env.LAYER_PATH)layerText=fs.readFileSync(process.env.LAYER_PATH,'utf8');
try{vm.runInContext(script('src-edition'),ctx)}catch(e){}
if(process.env.EDITION)ctx.APP_EDITION=process.env.EDITION;
vm.runInContext(script('src-interactions-engine'),ctx);
const I=ctx.Interactions,data=I.data;
const records=[];function t(name,fn){try{fn();records.push({name,passed:true})}catch(e){records.push({name,passed:false,error:e.message})}}
const sev=(a,b)=>I.check([a,b]).results.map(r=>r.rule.severity);
const has=(a,b,s)=>{const x=sev(a,b);assert.ok(x.includes(s),`${a} + ${b}: expected ${s}, got ${JSON.stringify(x)}`)};
const SEV=['contraindicated','avoid','dose-adjust','monitor','info'];const ALLSEV=[...SEV,'db-major','db-moderate','db-minor','db-unclassified'];
// ---------- integrity
if(!process.env.INDEX_PATH)t('embedded data equals data/interactions.json',()=>{const file=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/interactions.json'),'utf8'));assert.equal(JSON.stringify(Object.keys(file.classes)),JSON.stringify(Object.keys(data.classes)));assert.equal(file.rules.length,JSON.parse(dataText).rules.length)});
t('rule ids are unique',()=>{const ids=data.rules.map(r=>r.id);assert.equal(new Set(ids).size,ids.length)});
for(const r of data.rules){
 t('rule fields '+r.id,()=>{assert.ok(ALLSEV.includes(r.severity));assert.ok(r.effect&&r.management&&r.section);assert.ok(r.license&&data.licenses[r.license],'license '+r.license);assert.ok(['label','label-class','database'].includes(r.evidence),r.evidence);
  assert.ok(r.evidence==='database'?/^https:\/\//.test(r.source):/^https:\/\/(dailymed\.nlm\.nih\.gov|www\.accessdata\.fda\.gov)\//.test(r.source),r.source);
  for(const side of [r.a,r.b]){assert.ok(side.drug||side.class);if(side.class)assert.ok(data.classes[side.class]&&data.classes[side.class].members.length>0,'class '+side.class)}
  assert.ok(r.affects==='both'||typeof r.affects==='string')});}
t('base severities defined',()=>{for(const s of SEV)assert.ok(data.severities[s],s)});
// ---------- engine behaviour
t('alias and case handling',()=>{assert.equal(I.resolve('Prograf'),'tacrolimus');assert.equal(I.resolve('Zyvox'),'linezolid');assert.equal(I.resolve('Aminophylline'),'theophylline');assert.equal(I.resolve("St. John's Wort"),'st johns wort');assert.equal(I.resolve('xyz'),null)});
t('symmetric and de-duplicated',()=>{const a=I.check(['linezolid','phenelzine']).results,b=I.check(['phenelzine','linezolid']).results;assert.equal(a.length,b.length);assert.equal(I.check(['linezolid','phenelzine','linezolid']).results.length,a.length)});
t('unknown names are reported, not matched',()=>{const r=I.check(['linezolid','notadrug']);assert.deepEqual(JSON.parse(JSON.stringify(r.unknown)),['notadrug']);assert.equal(r.results.length,0)});
t('single drug gives no pair results',()=>assert.equal(I.check(['digoxin']).results.length,0));
t('results sorted most severe first',()=>{const r=I.check(['linezolid','phenelzine','sertraline','warfarin']).results.map(x=>x.rule.severity);const o=r.map(s=>SEV.indexOf(s));assert.deepEqual(JSON.stringify(o),JSON.stringify([...o].sort((a,b)=>a-b)));assert.equal(r[0],'contraindicated')});
t('no false positive for unrelated pair',()=>assert.equal(I.check(['digoxin','linezolid']).results.length,0));
// ---------- label snapshot: digoxin (7.2 table)
const dig_gt50=['amiodarone','captopril','clarithromycin','dronedarone','gentamicin','erythromycin','itraconazole','lapatinib','propafenone','quinidine','ranolazine','ritonavir','telaprevir','tetracycline','verapamil'];
const dig_lt50=['carvedilol','conivaptan','diltiazem','indomethacin','mirabegron','nefazodone','nifedipine','propantheline','quinine','rabeprazole','saquinavir','spironolactone','telmisartan','ticagrelor','tolvaptan','trimethoprim'];
const dig_unclear=['alprazolam','azithromycin','cyclosporine','diclofenac','diphenoxylate','epoprostenol','esomeprazole','ibuprofen','ketoconazole','lansoprazole','metformin','omeprazole'];
const dig_down=['acarbose','activated charcoal','albuterol','antacids','cholestyramine','colestipol','exenatide','kaolin-pectin','metoclopramide','miglitol','neomycin','penicillamine','phenytoin','rifampin',"St John's wort",'sucralfate','sulfasalazine'];
dig_gt50.forEach(d=>t('digoxin >50% '+d,()=>has('digoxin',d,'dose-adjust')));
dig_lt50.forEach(d=>t('digoxin <50% '+d,()=>has('digoxin',d,'dose-adjust')));
dig_unclear.forEach(d=>t('digoxin unclear '+d,()=>assert.ok(sev('digoxin',d).length>0,d)));
dig_down.forEach(d=>t('digoxin decreased '+d,()=>assert.ok(sev('digoxin',d).length>0,d)));
// ---------- theophylline Table II
const th_up=['allopurinol','cimetidine','ciprofloxacin','clarithromycin','disulfiram','enoxacin','erythromycin','ethinyl estradiol','fluvoxamine','interferon alfa','methotrexate','mexiletine','pentoxifylline','propafenone','propranolol','tacrine','thiabendazole','ticlopidine','troleandomycin','verapamil','alcohol'];
const th_down=['aminoglutethimide','carbamazepine','isoproterenol','moricizine','phenobarbital','phenytoin','rifampin',"St John's wort",'sulfinpyrazone'];
const th_other=['lithium','diazepam','lorazepam','midazolam','flurazepam','halothane','ketamine','adenosine','ephedrine','pancuronium'];
th_up.forEach(d=>t('theophylline raised by '+d,()=>{const r=I.check(['theophylline',d]).results;assert.ok(r.length>0,d);assert.ok(r.some(x=>/increase|rise/i.test(x.rule.effect)),d)}));
th_down.forEach(d=>t('theophylline lowered by '+d,()=>{const r=I.check(['theophylline',d]).results;assert.ok(r.length>0,d);assert.ok(r.some(x=>/decrease|fall|lower/i.test(x.rule.effect)),d)}));
th_other.forEach(d=>t('theophylline other interaction '+d,()=>assert.ok(sev('theophylline',d).length>0,d)));
// ---------- tacrolimus (Prograf table)
['telaprevir','boceprevir','ritonavir','nelfinavir','voriconazole','posaconazole','itraconazole','ketoconazole','clarithromycin','troleandomycin','chloramphenicol','nefazodone','letermovir'].forEach(d=>t('tacrolimus strong inhibitor '+d,()=>has('tacrolimus',d,'dose-adjust')));
['rifampin','rifabutin','phenytoin','carbamazepine','phenobarbital',"St John's wort"].forEach(d=>t('tacrolimus strong inducer '+d,()=>has('tacrolimus',d,'dose-adjust')));
['clotrimazole','erythromycin','fluconazole','verapamil','diltiazem','nifedipine','nicardipine','amiodarone','danazol','ethinyl estradiol','cimetidine','lansoprazole','omeprazole','metoclopramide','antacids'].forEach(d=>t('tacrolimus raised by '+d,()=>assert.ok(sev('tacrolimus',d).length>0,d)));
['gentamicin','tobramycin','amikacin','ganciclovir','amphotericin B','cisplatin'].forEach(d=>t('tacrolimus nephrotoxic '+d,()=>assert.ok(sev('tacrolimus',d).length>0,d)));
t('tacrolimus + grapefruit juice avoid',()=>has('tacrolimus','grapefruit juice','avoid'));
// ---------- apixaban, linezolid, fluconazole
['ketoconazole','itraconazole','ritonavir'].forEach(d=>t('apixaban combined inhibitor '+d,()=>has('apixaban',d,'dose-adjust')));
['rifampin','carbamazepine','phenytoin',"St John's wort"].forEach(d=>t('apixaban combined inducer '+d,()=>has('apixaban',d,'avoid')));
['phenelzine','isocarboxazid'].forEach(d=>t('linezolid MAOI '+d,()=>has('linezolid',d,'contraindicated')));
['pseudoephedrine','epinephrine','norepinephrine','dopamine','dobutamine'].forEach(d=>t('linezolid pressor '+d,()=>assert.ok(sev('linezolid',d).length>0,d)));
t('linezolid + rifampin',()=>assert.ok(sev('linezolid','rifampin').length>0));
t('linezolid + warfarin / phenytoin: no adjustment',()=>{has('linezolid','warfarin','info');has('linezolid','phenytoin','info')});
['warfarin','phenytoin','carbamazepine','rifampin','rifabutin','tolvaptan'].forEach(d=>t('fluconazole + '+d,()=>assert.ok(sev('fluconazole',d).length>0,d)));
t('fluconazole + rifampin suggests dose increase',()=>has('fluconazole','rifampin','dose-adjust'));

// ---------- licenses and editions
t('every active rule has a known license',()=>{for(const r of data.rules)assert.ok(data.licenses[r.license],r.id)});
if(data.layers.length===0){
 t('base data is entirely commercial-safe (fda-label)',()=>{for(const r of data.rules)assert.equal(data.licenses[r.license].commercial_use,true,r.id)});
}
// ---------- warfarin label 7.2 (read 24 Dec 2026)
const w2c9_inh=['amiodarone','capecitabine','cotrimoxazole','etravirine','fluconazole','fluvastatin','fluvoxamine','metronidazole','miconazole','oxandrolone','sulfinpyrazone','tigecycline','voriconazole','zafirlukast'];
const w2c9_ind=['aprepitant','bosentan','carbamazepine','phenobarbital','rifampin'];
const w3a4_inh=['alprazolam','amiodarone','amlodipine','amprenavir','aprepitant','atorvastatin','atazanavir','bicalutamide','cilostazol','cimetidine','ciprofloxacin','clarithromycin','conivaptan','cyclosporine','darunavir/ritonavir','diltiazem','erythromycin','fluconazole','fluoxetine','fluvoxamine','fosamprenavir','imatinib','indinavir','isoniazid','itraconazole','ketoconazole','lopinavir/ritonavir','nefazodone','nelfinavir','nilotinib','oral contraceptives','posaconazole','ranitidine','ranolazine','ritonavir','saquinavir','telithromycin','tipranavir','voriconazole','zileuton'];
const w3a4_ind=['armodafinil','amprenavir','aprepitant','bosentan','carbamazepine','efavirenz','etravirine','modafinil','nafcillin','phenytoin','pioglitazone','prednisone','rifampin','rufinamide'];
[...new Set([...w2c9_inh,...w3a4_inh])].forEach(d=>t('warfarin label inhibitor '+d,()=>assert.ok(sev('warfarin',d).length>0,d)));
[...new Set([...w2c9_ind,...w3a4_ind])].forEach(d=>t('warfarin label inducer '+d,()=>assert.ok(sev('warfarin',d).length>0,d)));
['capecitabine','metronidazole','voriconazole','ciprofloxacin'].forEach(d=>t('warfarin inhibitor effect direction '+d,()=>assert.ok(I.check(['warfarin',d]).results.some(x=>/raise|increase/i.test(x.rule.effect)),d)));
['rifampin','carbamazepine','bosentan'].forEach(d=>t('warfarin inducer effect direction '+d,()=>assert.ok(I.check(['warfarin',d]).results.some(x=>/lower|decrease/i.test(x.rule.effect)),d)));
t('amiodarone + warfarin: reduce by one-third to one-half',()=>{const r=I.check(['amiodarone','warfarin']).results;assert.equal(r.length,1);assert.equal(r[0].rule.severity,'dose-adjust');assert.ok(/one-third to one-half/.test(r[0].rule.management))});
t('amiodarone + digoxin: reduce by half or stop (single alert)',()=>{const r=I.check(['amiodarone','digoxin']).results;assert.equal(r.length,1);assert.ok(/half/.test(r[0].rule.management))});
t('amiodarone + simvastatin: limit to 20 mg',()=>{const r=I.check(['amiodarone','simvastatin']).results;assert.equal(r.length,1);assert.ok(/20 mg/.test(r[0].rule.management))});
['lovastatin','atorvastatin'].forEach(d=>t('amiodarone + '+d,()=>assert.ok(sev('amiodarone',d).length>0)));
t('fluconazole + warfarin gives one alert (no duplicate from the class)',()=>assert.equal(I.check(['fluconazole','warfarin']).results.length,1));
t('phenytoin + warfarin gives one alert',()=>assert.equal(I.check(['phenytoin','warfarin']).results.length,1));

if(!process.env.EDITION&&!process.env.LAYER_PATH&&!process.env.INDEX_PATH){
 const layer={id:'testlayer',name:'Test layer',license:'TEST NC',attribution:'Test attribution.',url:'https://example.org/terms',licenses:{'test-nc':{name:'Test',commercial_use:false,note:'x'}},severities:{'db-major':'m','db-moderate':'m','db-minor':'m','db-unclassified':'m'},
  rules:[{id:'x1',a:{drug:'foo'},b:{drug:'bar'},severity:'db-major',affects:'both',effect:'e',management:'m',evidence:'database',license:'test-nc',source:'https://example.org',section:'s',note:''},
         {id:'x2',a:{drug:'warfarin'},b:{drug:'fluconazole'},severity:'db-moderate',affects:'both',effect:'e',management:'m',evidence:'database',license:'test-nc',source:'https://example.org',section:'s',note:''}]};
 function load(edition,layerObj,extraRule){const c=vm.createContext({});c.window=c;if(edition)c.APP_EDITION=edition;
  let dt=dataText;if(extraRule){const d=JSON.parse(dt);d.rules.push(extraRule);dt=JSON.stringify(d)}
  c.document={getElementById:id=>id==='src-interactions'?{textContent:dt}:(id==='src-ext-layer'&&layerObj?{textContent:JSON.stringify(layerObj)}:null)};
  vm.runInContext(script('src-interactions-engine'),c);return c.Interactions}
 const base=data.rules.length;
 t('educational + layer: layer rules active and attributed',()=>{const X=load('educational',layer);assert.equal(X.data.rules.length,base+2);assert.equal(X.data.layers.length,1);assert.equal(X.data.layers[0].license,'TEST NC');assert.equal(X.check(['foo','bar']).results[0].rule.severity,'db-major')});
 t('educational + layer: a label rule hides the database rule for the same pair',()=>{const X=load('educational',layer);const r=X.check(['warfarin','fluconazole']).results;assert.equal(r.length,1);assert.equal(r[0].rule.license,'fda-label')});
 t('commercial edition ignores a layer even if one is present',()=>{const X=load('commercial',layer);assert.equal(X.data.rules.length,base);assert.equal(X.data.layers.length,0);assert.equal(X.check(['foo','bar']).results.length,0);assert.equal(X.edition,'commercial')});
 t('commercial edition drops any rule without a commercial-use license',()=>{const bad={id:'nolic',a:{drug:'foo'},b:{drug:'bar'},severity:'monitor',affects:'both',effect:'e',management:'m',evidence:'label',source:'https://dailymed.nlm.nih.gov/x',section:'s',note:''};const X=load('commercial',null,bad);assert.equal(X.data.rules.length,base);assert.equal(X.check(['foo','bar']).results.length,0);const Y=load('educational',null,bad);assert.equal(Y.data.rules.length,base+1)});
 t('educational is the default edition',()=>assert.equal(load(null,null).edition,'educational'));
}
const result={passed:records.filter(x=>x.passed).length,failed:records.filter(x=>!x.passed).length,failures:records.filter(x=>!x.passed)};
fs.writeFileSync(path.join(__dirname,'../INTERACTIONS_TEST_RESULTS.json'),JSON.stringify(result,null,2));console.log(JSON.stringify({passed:result.passed,failed:result.failed}));for(const f of result.failures.slice(0,15))console.error(f.name,'|',f.error);process.exitCode=result.failed?1:0;
