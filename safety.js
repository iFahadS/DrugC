/* Safety build 7.4-research. Conservative engineering safeguards; NOT clinical validation. */
(function(root){
'use strict';
const outputs={vanc:'out',gent:'gout',dig:'dout',theo:'tout',phen:'pout',tacro:'kout',cyclo:'cout',linez:'zout',fluc:'fout',ped:'pdout',ac:'ac_out'};
const raw=id=>{const e=document.getElementById(id);return e?e.value:'';};
const num=id=>{const x=raw(id);return x.trim()===''?null:Number(x);};
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const quarantined={
 dig:'Digoxin automatic maintenance / loading / level adjustment is quarantined: average-vs-timed-level target mismatch and loading split rounding require a validated indication-specific redesign. No dose is supplied.',
 phen:'Phenytoin automatic dosing is quarantined: nonlinear model fit failures, altered protein binding, missing pre-loading level and route handling require a validated free-level/protocol pathway. No dose is supplied.',
 tacro:'Tacrolimus automatic starting and adjustment pathways are quarantined: formulation, transplant phase, co-therapy, drug-specific interaction and verified trough timing are not captured. No dose is supplied.',
 cyclo:'Cyclosporine automatic starting and adjustment pathways are quarantined: formulation, transplant phase, indication-specific target and drug-specific interaction need validation. No dose is supplied.',
 ped:'Paediatric resuscitation outputs and copy card are quarantined pending independent PALS/local-protocol validation. Do not use this application for emergency dosing or airway selection.'
};
function boundedRound(value,step,minimum,maximum){
 if(![value,step,minimum,maximum].every(Number.isFinite)||step<=0||minimum<0||maximum<minimum||value<=0)return null;
 const lo=Math.ceil((minimum-1e-10)/step),hi=Math.floor((maximum+1e-10)/step);
 if(lo>hi)return null;
 const result=Math.min(hi,Math.max(lo,Math.round(value/step)))*step;
 return result>0&&result<=maximum+1e-9&&result>=minimum-1e-9?Number(result.toFixed(8)):null;
}
function block(mod,reason){
 const o=document.getElementById(outputs[mod]);
 if(o)o.innerHTML='<div class="card" data-safety="blocked"><h2>Automatic calculation withheld</h2><div class="msg e">'+esc(reason)+'</div><p>No dose or level-based adjustment has been approved. Use an independently verified local protocol / specialist review.</p></div>';
 if(mod==='vanc'&&typeof LAST!=='undefined')LAST=null;
 if(mod==='ped'&&typeof PDLAST!=='undefined')PDLAST=null;
 return true;
}
function installOutputGate(mod){
 const o=document.getElementById(outputs[mod]);
 if(!o||o.dataset.outputGate==='installed')return;
 const descriptor=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');
 Object.defineProperty(o,'innerHTML',{configurable:true,get(){return descriptor.get.call(this);},set(html){
  const tmp=document.createElement('div');tmp.innerHTML=String(html);
  if(tmp.querySelector('.msg.e')&&tmp.querySelector('.big,.kv,textarea,table')){
   const reasons=[...tmp.querySelectorAll('.msg.e')].map(e=>e.textContent).join(' ');
   html='<div class="card" data-safety="blocked"><h2>Critical rule failed — outputs withheld</h2><div class="msg e">'+esc(reasons)+'</div><p>No numeric regimen is supplied after a critical failure.</p></div>';
  }
  descriptor.set.call(this,html);
 }});
 o.dataset.outputGate='installed';
}
function guard(mod){
 installOutputGate(mod);
 if(quarantined[mod])return block(mod,quarantined[mod]);
 if(raw('safetyacute')!=='clear')return block(mod,raw('safetyacute')==='critical'?'Suspected acute toxicity or critical deterioration: urgent clinical assessment; all automatic calculations withheld.':'Complete the acute-toxicity / critical-deterioration safety screen. Unknown is not treated as absent.');
 const section={vanc:'vanc',gent:'gent',theo:'theo',linez:'linez',fluc:'fluc',ac:'anticoag'}[mod];
 const sec=document.getElementById(section);
 if(sec)for(const e of sec.querySelectorAll('input[type="number"]')){
  if(e.validity.badInput||(e.value!==''&&!Number.isFinite(Number(e.value))))return block(mod,'Invalid or non-finite numeric input.');
 }
 const dial={vanc:'dial',gent:'gdial',linez:'zdial',fluc:'fdial'}[mod];
 if(dial&&raw(dial)!=='No')return block(mod,'Renal replacement therapy is outside this validated model scope. No generic dialysis dose or protocol-shaped dose is provided.');
 const trend={vanc:'trend',gent:'gtrend'}[mod];
 if(trend&&raw(trend)!=='Stable')return block(mod,'Renal function must be confirmed stable. Population steady-state dose selection is withheld for changing or unknown renal function.');
 if(mod==='gent'){
  const sc=num('gscr');if(sc!==null){const u=raw('gunit')==='umol'?sc:sc*88.4;if(!Number.isFinite(u)||u<20||u>2000)return block(mod,'Serum creatinine is outside the application bounds (20–2000 micromol/L).');}
  const p=num('gp'),t=num('gt');if(p!==null&&t!==null&&p<=t)return block(mod,'Target end-infusion concentration must exceed target trough.');
 }
 if(mod==='vanc'){
  if(raw('icu')==='Yes'||raw('sep')==='Yes')return block(mod,'Critical illness / sepsis requires an independently validated individualized monitoring pathway.');
  const t=num('tau'),ti=num('ti');if(t!==null&&ti!==null&&ti>=t)return block(mod,'Infusion time must be strictly less than the dosing interval.');
 }
 if(mod==='theo'){
  const L=num('tlvl'),C=num('tcur'),D=num('tdose'),IV=raw('tform')!=='Theophylline oral';
  if((L!==null&&(L<=0||L>15))||(C!==null&&C>15))return block(mod,'Measured/current concentration is zero, above this conservative automatic-adjustment scope, or potentially toxic. Interpret clinically; no automatic regimen is supplied.');
  if(num('ttgt')!==null&&(num('ttgt')<5||num('ttgt')>15))return block(mod,'Target outside the research model scope 5–15 mg/L.');
  if(IV&&raw('ton')==='Yes'&&C===null)return block(mod,'Prior theophylline exposure is reported but the current level is missing. Unknown is not zero.');
  if(L!==null){
   if(D===null||D<=0)return block(mod,'A measured level requires a valid current dose.');
   if(raw('ton')!=='Yes')return block(mod,'Measured level conflicts with no recent theophylline exposure. Verify history.');
   if(raw('tss')!=='Yes')return block(mod,'Sample is not verified at steady state. No adjustment is calculated.');
   const hours=num('safetyhours'),days=num('safetydays'),kind=raw('safetysample');
   if(!raw('safetyproduct').trim()||hours===null||!Number.isFinite(hours)||hours<0||days===null||!Number.isFinite(days)||days<0)return block(mod,'Record exact product, sample timing and days on unchanged regimen.');
   if((!IV&&kind!=='oralpeak')||(IV&&kind!=='ivsteady'))return block(mod,'Sample eligibility is unknown, invalid or inappropriate for the route. No adjustment is calculated.');
   if(!IV&&(days<3||hours>num('ttau')))return block(mod,'Oral adjustment requires at least 3 days of unchanged dosing and sample timing within the entered interval; product-specific peak must also be independently verified.');
   const dw=(()=>{const h=num('tht'),w=num('twt');if(h===null||w===null)return null;return Math.min(w,(raw('tsex')==='Female'?45.5:50)+2.3*Math.max(0,h/2.54-60));})();
   const factor=(raw('tsmk')==='Yes'?1.6:1)*(raw('tchf')==='Yes'?.5:1)*(raw('tliv')==='Yes'?.5:1)*(raw('tdrug')==='low'?.6:raw('tdrug')==='high'?1.6:1);
   const fiveHalf=5*Math.LN2*.5/(.04*factor);
   if(IV&&(days*24<fiveHalf||hours<fiveHalf))return block(mod,'IV model requires at least five estimated half-lives on the unchanged infusion; earlier levels need individualized interpretation.');
   if(C!==null&&Math.abs(C-L)>1e-8)return block(mod,'Current and measured levels differ; sample chronology is not modeled. Reconcile before calculation.');
  }
 }
 if(mod==='linez'&&num('zlvl')!==null)return block(mod,'Linezolid measured-level interpretation is withheld: timing / steady-state / indication confirmation is not captured. Review TDM with a specialist.');
 if(mod==='fluc'&&!['Invasive candidiasis','Oesophageal candidiasis'].includes(raw('find')))return block(mod,'No generic regimen for this indication. Cryptococcal / other pathways require an indication-specific protocol and combination-therapy review.');
 return false;
}
function render(o,h){
 const tmp=document.createElement('div');tmp.innerHTML=h;
 const critical=tmp.querySelector('.msg.e');
 if(critical){
  const reasons=[...tmp.querySelectorAll('.msg.e')].map(x=>x.textContent).join(' ');
  o.innerHTML='<div class="card" data-safety="blocked"><h2>Calculation withheld</h2><div class="msg e">'+esc(reasons)+'</div><p>No dose is supplied when any critical rule fails. A blocked population model does not authorize a separate automatic adjustment.</p></div>';return;
 }
 o.innerHTML=h.replaceAll('Routine monitoring recommended','Research model only — independent pharmacist review required');
}
root.Safety=Object.freeze({guard,render,boundedRound,version:'7.4-research'});
if(typeof module!=='undefined'&&module.exports)module.exports=root.Safety;
})(typeof window!=='undefined'?window:globalThis);
