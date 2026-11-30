/* 7.5 research: engineering-tested educational calculations, not prescribing orders. */
(function(root){'use strict';
const finite=x=>typeof x==='number'&&Number.isFinite(x);
function need(x,lo,hi,name){if(!finite(x)||x<lo||x>hi)throw Error(name+' missing or outside research bounds '+lo+'–'+hi);return x;}
function yes(x,name){if(x!=='yes')throw Error(name+' must be explicitly verified.');}
function no(x,name){if(x!=='no')throw Error(name+' must be explicitly absent; unknown is not No.');}
function bounded(value,step,lo,hi){if(![value,step,lo,hi].every(finite)||value<=0||step<=0||lo<0||lo>hi)return null;const a=Math.ceil((lo-1e-9)/step),b=Math.floor((hi+1e-9)/step);if(a>b)return null;const r=Math.min(b,Math.max(a,Math.round(value/step)))*step;return r>0&&r<=hi+1e-8?Number(r.toFixed(9)):null;}
function adult(p){no(p.rrt,'Dialysis / CRRT');no(p.pregnancy,'Pregnancy / breastfeeding (outside scope)');need(p.age,18,120,'Adult age');no(p.toxicity,'Suspected toxicity / acute deterioration');yes(p.stable,'Stable organ function and unchanged clinical conditions');no(p.interaction,'Relevant interaction or recent medication change');yes(p.adherence,'Adherence and unchanged product verified');}
function paired(p){yes(p.sample,'Sample timing and assay verified');yes(p.steady,'Steady state verified');}
function dig(p){adult(p);paired(p);need(p.weight,20,400,'Dosing weight');need(p.height,100,250,'Height');need(p.scr,.23,22.6,'SCr mg/dL');if(!['Male','Female'].includes(p.sex))throw Error('Sex required');if(!['Tablet','IV','Elixir','Capsule'].includes(p.form))throw Error('Digoxin form required');
 const ibw=(p.sex==='Female'?45.5:50)+2.3*Math.max(0,p.height/2.54-60),dw=Math.min(p.weight,ibw),crcl=(140-p.age)*dw/(72*p.scr)*(p.sex==='Female'?.85:1);
 const CL=(p.hf==='yes'?.33*dw+.9*crcl:.8*dw+crcl)*.06,V=3.8*dw+3.1*crcl,k=CL/V,half=Math.LN2/k;
 if(!['yes','no'].includes(p.hf))throw Error('Heart failure status required');
 need(p.interval,12,72,'Interval h');need(p.hours,6,p.interval,'Sample hours');need(p.days,0,3650,'Unchanged days');if(p.days*24<5*half)throw Error('Less than five model half-lives: measured-level fitting withheld');
 need(p.dose,1,1000,'Current dose mcg');need(p.level,.1,1.5,'Measured level ng/mL');need(p.target,.5,1.2,'Same-time target ng/mL');yes(p.targetVerified,'Target is for the SAME post-dose time, not average vs trough');need(p.step,.1,125,'Verified measurable dose increment mcg');need(p.limitPct,1,25,'Protocol maximum step %');
 const F={Tablet:.7,IV:1,Elixir:.8,Capsule:.9}[p.form],pred=F*p.dose/V*Math.exp(-k*p.hours)/(1-Math.exp(-k*p.interval));
 const raw=p.dose*p.target/p.level,lo=p.dose*(1-p.limitPct/100),hi=Math.min(p.dose*(1+p.limitPct/100),500*p.interval/24),candidate=bounded(raw,p.step,lo,hi);
 if(candidate===null)throw Error('No measurable dose respects the entered step limit and prototype daily boundary');
 return {kind:'timed-digoxin-educational-estimate',weight:dw,crcl,CL,V,halfLife:half,modelAtSampleTime:pred,raw,candidate,interval:p.interval,expectedSameTime:p.level*candidate/p.dose,changePct:100*(candidate/p.dose-1),unit:'mcg',warning:'Target, measured level and proportional estimate refer to the same verified time. One-compartment model is approximate; not a clinical order.'};
}
function split(p){no(p.toxicity,'Suspected toxicity');yes(p.orderVerified,'Independent clinician loading order and prior exposure reviewed');need(p.total,1,1500,'Prescribed total mcg');need(p.step,.1,125,'Measurable increment mcg');
 if(Math.abs(p.total/4/p.step-Math.round(p.total/4/p.step))>1e-8)throw Error('Quarter-dose cannot be measured with this increment; do not round split doses independently');
 return {total:p.total,parts:[p.total/2,p.total/4,p.total/4],unit:'mcg',note:'Arithmetic split only: 1/2 then 1/4 then 1/4, assessment before each dose. Confirm route-specific order and timing (label: every 6–8 h). No loading total is selected by this utility.'};}
function pheny(p){adult(p);paired(p);need(p.days,10,3650,'Days at first dose');need(p.days2,10,3650,'Days at second dose');yes(p.pairs,'Two troughs from separate steady regimens, SAME exact oral product and assay');
 if(!['Capsule','Chewable tablet','Suspension'].includes(p.form))throw Error('Only unchanged oral product supported; IV loading not automated');
 if(!['total','free'].includes(p.matrix))throw Error('Choose free or total concentrations consistently');
 if(!['yes','no'].includes(p.liver))throw Error('Hepatic disease status required');
 if(p.matrix==='total'){need(p.albumin,35,55,'Albumin g/L');need(p.crcl,60,250,'Stable CrCl mL/min');no(p.liver,'Hepatic disease');}
 const low=p.matrix==='total'?1:.1,high=p.matrix==='total'?20:2,targetLo=p.matrix==='total'?10:1,targetHi=p.matrix==='total'?20:2;
 need(p.level,low,high,'First trough');need(p.level2,low,high,'Second trough');need(p.target,targetLo,targetHi,'Target');need(p.dose,25,600,'First dose mg/day');need(p.dose2,25,600,'Second / current dose mg/day');
 if(Math.abs(p.level2/p.level-1)<.05||Math.abs(p.dose2/p.dose-1)<.05)throw Error('Pairs too similar for a stable two-point fit (research 5% separation rule)');
 if((p.dose2-p.dose)*(p.level2-p.level)<=0)throw Error('Dose and concentration ordering inconsistent');
 const den=p.dose/p.level-p.dose2/p.level2,K=(p.dose2-p.dose)/den,Vm=p.dose*(K+p.level)/p.level;
 if(!finite(K)||!finite(Vm)||K<=0||Vm<=Math.max(p.dose,p.dose2))throw Error('Invalid Michaelis–Menten fit; NO population fallback');
 const raw=Vm*p.target/(K+p.target);need(p.step,.1,100,'Measurable daily increment mg');need(p.maxChange,1,50,'Protocol max daily change mg');
 const hi=Math.min(600,p.dose2+p.maxChange,Vm*(1-1e-8)),lo=Math.max(p.step,p.dose2-p.maxChange),candidate=bounded(raw,p.step,lo,hi);
 if(candidate===null)throw Error('No feasible rounded dose within limits');const pred=K*candidate/(Vm-candidate);
 if(!finite(pred)||pred>targetHi||pred<low)throw Error('Rounded candidate gives concentration outside conservative model scope; no dose supplied');
 return {kind:'two-pair-nonlinear-model',Km:K,Vmax:Vm,raw,candidate,expected:pred,matrix:p.matrix,unit:'mg/day',change:candidate-p.dose2,warning:'Two-point nonlinear fit is sensitive to assay error; no statistical uncertainty estimate. Same-product administered-dose units; no salt conversion or formulation switching. Reassess after adequate equilibration; label generally at least 7–10 days.'};}
function transplant(p,drug){adult(p);paired(p);yes(p.maintenance,'Established stable maintenance, not initiation / rejection / conversion');need(p.months,3,1200,'Months since transplant (scope >=3)');yes(p.targetVerified,'Target and step limit authorized for organ, phase, assay and co-therapy');yes(p.trough,'Whole-blood pre-dose C0, not C2 or random');
 if(drug==='tacro'&&p.form!=='IR capsules')throw Error('Only unchanged tacrolimus immediate-release capsules q12h; no ER, granules or IV conversion');
 if(drug==='cyclo'&&!['Modified (Neoral)','Original (Sandimmune)'].includes(p.form))throw Error('Exact cyclosporine product required');
 no(p.liver,'Hepatic dysfunction');need(p.days,7,3650,'Unchanged days (conservative scope >=7)');need(p.hours,11.75,12.25,'Hours after prior dose (scope +/-15 min)');need(p.followup,1,7,'Protocol follow-up days');
 if(!['Kidney','Liver','Heart','Lung'].includes(p.organ))throw Error('Only specified transplant organs supported; autoimmune / other indications not automated');
 if(!p.protocol||!p.protocol.trim()||!p.assay||!p.assay.trim()||!p.organ||!p.organ.trim())throw Error('Record local protocol, assay and organ');
 const tac=drug==='tacro';need(p.level,tac?1:25,tac?15:300,'Measured C0 ng/mL');need(p.target,tac?3:50,tac?15:300,'Protocol target C0 ng/mL');need(p.dose,tac?.5:25,tac?20:1500,'Current total mg/day');
 const perStep=tac?.5:25;need(p.step,perStep,perStep,'Supported per-dose increment mg');need(p.limitPct,1,25,'Protocol maximum step %');
 const raw=p.dose*p.target/p.level,dayStep=2*p.step,candidate=bounded(raw,dayStep,p.dose*(1-p.limitPct/100),p.dose*(1+p.limitPct/100));
 if(candidate===null)throw Error('No equal-q12h measurable regimen within entered change limit; specialist formulation review');
 return {kind:'protocol-authorized-proportional-arithmetic',candidate,perDose:candidate/2,interval:12,raw,unit:'mg/day',expected:p.level*candidate/p.dose,changePct:100*(candidate/p.dose-1),warning:'Arithmetic estimate ONLY; not label-endorsed titration rule and not an individualized exposure model. No automatic start, interaction correction, target selection or product conversion.',followup:p.followup};}
function ped(p){yes(p.training,'Educational use, not an emergency decision');yes(p.weightVerified,'Measured weight independently verified');yes(p.concentrationVerified,'Drug and prepared concentrations independently checked');need(p.ageDays,28,18*365.25-1,'Age days');need(p.weight,2,100,'Weight kg (prototype scope)');if(!['shockable','nonshockable'].includes(p.rhythm))throw Error('Choose arrest rhythm; no perfusing-arrhythmia pathway');
 const w=p.weight,rows=[{name:'Epinephrine IV/IO',mg:Math.min(.01*w,1),concentration:.1,ml:Math.min(.01*w,1)/.1,note:'0.1 mg/mL ONLY; every 3–5 min in algorithm. Clinical timing follows full AHA pathway.'}];
 let shocks=null;
 if(p.rhythm==='shockable'){
  need(p.adultJ,120,360,'Locally confirmed adult/device shock ceiling J');if(p.adultJ<4*w)throw Error('Adult/device ceiling conflicts with 4 J/kg second shock in this limited implementation; use full device/local protocol');
  shocks={first:2*w,second:4*w,subsequentMin:4*w,subsequentMax:Math.min(10*w,p.adultJ)};
  if(p.anti==='amiodarone'){need(p.conc,1,50,'Prepared amiodarone mg/mL (prototype 1–50)');const first=Math.min(5*w,300),repeat=Math.min(5*w,150);if(first/p.conc>100)throw Error('Prepared antiarrhythmic volume exceeds prototype 100-mL boundary; review concentration');rows.push({name:'Amiodarone initial IV/IO',mg:first,concentration:p.conc,ml:first/p.conc,note:'Refractory VF/pVT only; alternative to lidocaine.'},{name:'Amiodarone subsequent IV/IO',mg:repeat,concentration:p.conc,ml:repeat/p.conc,note:'AHA wording: may repeat up to 3 doses (max 150 mg subsequent doses). Verify sequence and cumulative doses against full algorithm externally.'});}
  else if(p.anti==='lidocaine'){need(p.conc,1,20,'Prepared lidocaine mg/mL (prototype 1–20)');rows.push({name:'Lidocaine initial IV/IO',mg:w,concentration:p.conc,ml:w/p.conc,note:'1 mg/kg; alternative to amiodarone. Repeat / infusion not automated.'});}
  else throw Error('Choose amiodarone OR lidocaine');
 }
 return {kind:'AHA-2025-core-arrest-educational-reference',rows,shocks,warning:'Restricted educational core only. Not a full resuscitation system. No neonatal, ET drugs, airway sizes, fluids, electrolytes, perfusing rhythm or emergency-use validation.'};}
function calculate(name,p){try{let data;if(name==='dig')data=dig(p);else if(name==='split')data=split(p);else if(name==='phen')data=pheny(p);else if(name==='tacro'||name==='cyclo')data=transplant(p,name);else if(name==='ped')data=ped(p);else throw Error('Unknown module');return {ok:true,data};}catch(e){return {ok:false,error:e.message};}}
const api={calculate,bounded,version:'7.5-research'};root.DosingCore=Object.freeze(api);if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
