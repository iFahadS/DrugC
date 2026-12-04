/* Theophylline teaching core — educational model only; NOT a prescribing tool. */
(function(root){'use strict';
const LN2=Math.LN2;
const jsRound=x=>Math.floor(x+0.5+1e-9);
function bounded(v,step,lo,hi){if(![v,step,lo,hi].every(Number.isFinite)||v<=0||step<=0)return null;const a=Math.ceil((lo-1e-9)/step),b=Math.floor((hi+1e-9)/step);if(a>b)return null;return Math.min(b,Math.max(a,jsRound(v/step)))*step;}
function validate(c){const e=[];const n=(k,lo,hi)=>{if(typeof c[k]!=='number'||!Number.isFinite(c[k])||c[k]<lo||c[k]>hi)e.push(k+' must be '+lo+'–'+hi)};
 if(!['Male','Female'].includes(c.sex))e.push('sex required');n('ht',100,250);n('wt',20,400);n('target',5,15);
 if(!['Aminophylline IV','Theophylline IV','Theophylline oral'].includes(c.form))e.push('form required');
 if(c.form==='Theophylline oral')n('tau',6,48);
 return e;}
function teach(c){
 const errors=validate(c);if(errors.length)return {status:'invalid',errors,steps:[]};
 const steps=[],fem=c.sex==='Female',base=fem?45.5:50,inches=c.ht/2.54;
 const ibw=base+2.3*Math.max(0,inches-60),dw=Math.min(c.wt,ibw);
 steps.push({title:'1. Dosing weight / وزن الجرعة',formula:'IBW = '+base+' + 2.3 × (height in − 60); use actual weight if lower',working:'Height = '+c.ht+' cm = '+inches.toFixed(2)+' in → IBW = '+ibw.toFixed(2)+' kg; actual = '+c.wt+' kg',result:dw.toFixed(2)+' kg'});
 const smoker=!!c.smoker,hf=!!c.hf,liver=!!c.liver,drug=c.drug||'none';
 const parts=[];let f=1;if(smoker){f*=1.6;parts.push('smoker ×1.6')}if(hf){f*=.5;parts.push('heart failure ×0.5')}if(liver){f*=.5;parts.push('cirrhosis ×0.5')}if(drug==='low'){f*=.6;parts.push('clearance-lowering drug ×0.6')}if(drug==='high'){f*=1.6;parts.push('enzyme inducer ×1.6')}
 const CL=.04*dw*f,V=.5*dw,half=LN2*V/CL,S=c.form==='Aminophylline IV'?.8:1,IV=c.form!=='Theophylline oral',T=c.target;
 steps.push({title:'2. Clearance, Vd, half-life / التصفية والحجم',formula:'CL = 0.04 L/kg/h × dosing weight × factors; Vd = 0.5 L/kg × dosing weight; t½ = 0.693 × Vd / CL',working:'Factors: '+(parts.length?parts.join(', ')+' → product '+f.toFixed(3):'none (×1.000)')+'. CL = 0.04 × '+dw.toFixed(2)+' × '+f.toFixed(3)+' = '+CL.toFixed(3)+' L/h; Vd = '+V.toFixed(2)+' L; t½ = '+half.toFixed(2)+' h',result:'CL '+CL.toFixed(2)+' L/h · Vd '+V.toFixed(1)+' L · t½ '+half.toFixed(1)+' h'});
 const out={status:'ok',dw,CL,V,half,factor:f,steps};const L=c.level,D=c.dose;
 if(L!==undefined&&L!==null){
  if(L<=0||L>15){out.status='blocked';out.reason='level_scope';steps.push({title:'Safety stop / توقف أمان',formula:'Automatic level-based adjustment only for measured level >0 and ≤15 mg/L',working:'Measured level = '+L+' mg/L',result:'No numeric adjustment. Clinical assessment required.'});return out;}
  if(c.steady===false){out.status='blocked';out.reason='not_steady';steps.push({title:'Safety stop / توقف أمان',formula:'Level must be at verified steady state',working:'Steady state = No',result:'No numeric adjustment.'});return out;}
  if(typeof D!=='number'||!(D>0)){out.status='blocked';out.reason='no_dose';steps.push({title:'Safety stop',formula:'Current dose required',working:'Missing',result:'No numeric adjustment.'});return out;}
  const q=Math.min(T/L,1.25),raw=D*q,step=IV?1:50,hi=IV?Math.min(D*1.25,dw):Math.min(D*1.25,900*c.tau/24),adj=bounded(raw,step,step,hi);
  steps.push({title:'3. Proportional adjustment / التعديل التناسبي',formula:'ratio = target ÷ measured level; ratio capped at 1.25 (increase ≤25%)',working:'ratio = '+T+' ÷ '+L+' = '+(T/L).toFixed(3)+(T/L>1.25?' → capped at 1.25':'')+'; unrounded dose = '+D+' × '+q.toFixed(3)+' = '+raw.toFixed(2),result:raw.toFixed(2)+(IV?' mg/h':' mg per dose')});
  steps.push({title:'4. Round inside the limits / التقريب داخل الحدود',formula:'Choose a multiple of '+step+(IV?' mg/h':' mg')+' that does not exceed '+hi.toFixed(2)+' (25% cap and model boundary)',working:'Nearest feasible multiple of '+step+' within [ '+step+', '+hi.toFixed(2)+' ]',result:adj===null?'No feasible value → specialist review':adj+(IV?' mg/h':' mg every '+c.tau+' h')});
  out.adjusted=adj;out.q=q;out.raw=raw;return out;}
 if(IV){
  const on=!!c.on,C0=c.cur;
  if(on&&(C0===undefined||C0===null)){out.status='blocked';out.reason='missing_current_level';steps.push({title:'Safety stop',formula:'If already on theophylline, current level is required (unknown is not zero)',working:'Current level missing',result:'No loading dose or infusion shown.'});return out;}
  const base0=T-(on?C0:0),LDraw=Math.max(0,base0*V/S),LD=Math.floor(LDraw/5+.5+1e-9)*5;
  steps.push({title:'3. Loading dose / جرعة التحميل',formula:'LD = (target − current level) × Vd ÷ S; S = 0.8 for aminophylline, 1 for theophylline; round to 5 mg',working:'('+T+' − '+(on?C0:0)+') × '+V.toFixed(2)+' ÷ '+S+' = '+LDraw.toFixed(1)+' mg → '+LD+' mg',result:LD+' mg'+(LD/dw>7?' — exceeds 7 mg/kg cap: NOT SUGGESTED':' ('+(LD/dw).toFixed(1)+' mg/kg)')});
  out.LD=LD;out.LD_status=LD/dw>7?'blocked_cap':null;
  const rr=Math.max(1,Math.floor(T*CL/S+.5+1e-9)),ss=S*rr/CL;
  steps.push({title:'4. Maintenance infusion / جرعة الإدامة',formula:'Rate = target × CL ÷ S; round to 1 mg/h',working:T+' × '+CL.toFixed(3)+' ÷ '+S+' = '+(T*CL/S).toFixed(2)+' → '+rr+' mg/h',result:rr+' mg/h'+(rr/dw>1?' — exceeds 1 mg/kg/h cap: NOT SUGGESTED':' ('+(rr/dw).toFixed(2)+' mg/kg/h)')});
  out.rate=rr;out.rate_status=rr/dw>1?'blocked_cap':null;out.ss=ss;
  steps.push({title:'5. Check predicted level / فحص المستوى المتوقع',formula:'Css = S × rate ÷ CL',working:S+' × '+rr+' ÷ '+CL.toFixed(3)+' = '+ss.toFixed(2),result:ss.toFixed(1)+' mg/L'});
  return out;}
 const tau=c.tau,dm=CL*T*tau/S,dose=Math.max(50,Math.floor(dm/50+.5+1e-9)*50),daily=dose*24/tau,avg=S*dose/(CL*tau);
 steps.push({title:'3. Oral model dose / جرعة الفم النموذجية',formula:'Dose per interval = CL × target × τ ÷ S; round to nearest 50 mg',working:CL.toFixed(3)+' × '+T+' × '+tau+' = '+dm.toFixed(1)+' mg → '+dose+' mg',result:dose+' mg every '+tau+' h = '+daily.toFixed(0)+' mg/day'+(daily>900?' — above 900 mg/day prototype boundary: NOT SUGGESTED':'')});
 steps.push({title:'4. Predicted average level / المتوسط المتوقع',formula:'Cavg = S × dose ÷ (CL × τ)',working:dose+' ÷ ('+CL.toFixed(3)+' × '+tau+') = '+avg.toFixed(2),result:avg.toFixed(1)+' mg/L (population average, not a sampled peak)'});
 out.dose=dose;out.dose_status=daily>900?'blocked_cap':null;out.daily=daily;out.avg=avg;return out;}
const api={teach,bounded,validate,version:'7.6-teaching'};root.TheoTeach=Object.freeze(api);if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
