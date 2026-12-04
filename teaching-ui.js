(function(){'use strict';
const $=id=>document.getElementById(id);const cases=window.THEO_CASES;let current=null;
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
function clear(n){while(n.firstChild)n.removeChild(n.firstChild);}
function toCalc(c){return {sex:c.sex,ht:c.ht,wt:c.wt,smoker:c.smoker,hf:c.hf,liver:c.liver,drug:c.drug,form:c.form,target:c.target,tau:c.tau,on:c.on,cur:c.cur,level:c.level,dose:c.dose,steady:c.steady};}
function renderSteps(out,target){clear(target);if(out.status==='invalid'){const d=el('div','Input problem: '+out.errors.join('; '),'msg e');target.appendChild(d);return;}
 for(const s of out.steps){const d=el('div',undefined,'step');const b=el('b',s.title);d.appendChild(b);d.appendChild(el('div','Formula: '+s.formula));d.appendChild(el('div','Working: '+s.working));d.appendChild(el('div','Result: '+s.result));target.appendChild(d);}
 if(out.status==='blocked'){target.appendChild(el('div','No automatic numeric regimen is provided for this input set. In practice this needs clinical assessment, not another number.','msg e'));}
 else target.appendChild(el('div','Educational result only. Population estimates do not replace measured levels, clinical review or the exact product label.','msg w'));}
function viewCase(c){const v=$('caseView');clear(v);v.appendChild(el('h2',c.id+' — '+c.title));
 const rows=['Sex: '+c.sex,'Height: '+c.ht+' cm','Weight: '+c.wt+' kg','Form: '+c.form,'Target: '+c.target+' mg/L',(c.form==='Theophylline oral'?'Interval: '+c.tau+' h':null),'Smoker: '+(c.smoker?'Yes':'No'),'Heart failure: '+(c.hf?'Yes':'No'),'Cirrhosis: '+(c.liver?'Yes':'No'),'Interacting drug: '+({none:'None',low:'Lowers clearance',high:'Raises clearance'}[c.drug]),
  c.on?'Already on theophylline: Yes; current level '+(c.cur===undefined||c.cur===null?'not provided':c.cur+' mg/L'):null,
  c.level!==undefined?'Measured level: '+c.level+' mg/L'+(c.steady===false?' (NOT at steady state)':' (at steady state)'):null,c.dose!==undefined?'Current dose: '+c.dose+(c.form==='Theophylline oral'?' mg every '+c.tau+' h':' mg/h'):null].filter(Boolean);
 const ul=el('ul');rows.forEach(r=>ul.appendChild(el('li',r)));v.appendChild(ul);
 const L=c.level!==undefined,IV=c.form!=='Theophylline oral';
 $('lLD').classList.toggle('hide',L||!IV);$('lRate').classList.toggle('hide',L||!IV);$('lDose').classList.toggle('hide',L||IV);$('lAdj').classList.toggle('hide',!L);
 clear($('feedback'));clear($('steps'));['aDw','aLD','aRate','aDose','aAdj','aAllowed','aFlag'].forEach(i=>$(i).value='');}
function populateCases(){const cat=$('cat').value;const s=$('caseSel');clear(s);cases.filter(c=>c.category===cat).forEach(c=>{const o=el('option',c.id+' — '+c.title);o.value=c.id;s.appendChild(o);});select();}
function select(){current=cases.find(c=>c.id===$('caseSel').value);if(current)viewCase(current);}
function num(id){const v=$(id).value.trim();return v===''?null:Number(v);}
function check(){const c=current,out=TheoTeach.teach(toCalc(c)),e=c.expected;const f=$('feedback');clear(f);const msgs=[];let wrong=0;
 const add=(ok,t)=>{msgs.push([ok,t]);if(!ok)wrong++;};
 const allowed=e.status==='ok'&&!e.LD_status&&!e.rate_status&&!e.dose_status;
 add($('aAllowed').value===(allowed?'yes':'no'),'Automatic regimen allowed: '+(allowed?'yes':'no / withheld'));
 const flag=e.status!=='ok'?null:(e.LD_status&&e.rate_status?'both':e.LD_status?'LD':e.rate_status?'rate':e.dose_status?'oral':'none');
 if(flag!==null)add($('aFlag').value===flag,'Cap flags: '+({none:'none',LD:'loading cap',rate:'infusion cap',both:'loading and infusion caps',oral:'oral daily boundary'}[flag]));
 const dw=num('aDw');add(dw!==null&&Math.abs(dw-e.dw)<=0.1,'Dosing weight: '+e.dw.toFixed(1)+' kg');
 if(e.status==='ok'){if(e.LD!==undefined&&e.LD!==null)add(num('aLD')===e.LD,'Loading dose: '+e.LD+' mg');if(e.rate!==undefined&&e.rate!==null)add(num('aRate')===e.rate,'Infusion: '+e.rate+' mg/h');if(e.dose!==undefined&&e.dose!==null)add(num('aDose')===e.dose,'Oral dose: '+e.dose+' mg per interval');if(e.adjusted!==undefined&&e.adjusted!==null)add(num('aAdj')===e.adjusted,'Adjusted dose: '+e.adjusted);}
 f.appendChild(el('div',wrong?wrong+' item(s) need review. Open the worked solution and compare each step.':'All checked items match. Compare your reasoning with the worked solution.',wrong?'msg w':'msg o'));
 msgs.forEach(([ok,t])=>f.appendChild(el('div',(ok?'✔ ':'✖ ')+t,ok?'msg o':'msg e')));}
const cats=[...new Set(cases.map(c=>c.category))];cats.forEach(k=>{const o=el('option',k);o.value=k;$('cat').appendChild(o);});
$('cat').onchange=populateCases;$('caseSel').onchange=select;$('check').onclick=check;$('reveal').onclick=()=>renderSteps(TheoTeach.teach(toCalc(current)),$('steps'));$('reset').onclick=()=>{select();};
function tab(p){$('practice').classList.toggle('hide',!p);$('explore').classList.toggle('hide',p);$('tabP').classList.toggle('on',p);$('tabE').classList.toggle('on',!p);}
$('tabP').onclick=()=>tab(true);$('tabE').onclick=()=>tab(false);
function n(id){const v=$(id).value.trim();return v===''?undefined:Number(v);}
$('xrun').onclick=()=>{const c={sex:$('xsex').value,ht:n('xht'),wt:n('xwt'),form:$('xform').value,target:n('xtarget'),tau:n('xtau'),smoker:$('xsmoker').value==='yes',hf:$('xhf').value==='yes',liver:$('xliver').value==='yes',drug:$('xdrug').value,on:$('xon').value==='yes',cur:n('xcur'),level:n('xlevel'),dose:n('xdose')};
 if(c.level!==undefined)c.steady=$('xsteady').value==='yes'?true:false;if(c.level!==undefined&&$('xsteady').value==='')c.steady=false;
 renderSteps(TheoTeach.teach(c),$('xout'));};
populateCases();})();
