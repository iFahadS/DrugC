"""Independent exact-fraction reference solver and case generator for the theophylline teaching model.
Run: python tests/gen_reference.py   (writes tests/generated/* and verifies data/reference_cases.json)"""
import json, math, random, sys
from fractions import Fraction as Fr
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def solve(c):
    R=lambda x:Fr(str(x))
    fem=c['sex']=='Female';ht=R(c['ht']);wt=R(c['wt'])
    ibw=(Fr(91,2) if fem else Fr(50))+Fr(23,10)*max(Fr(0),ht/Fr(254,100)-60)
    dw=wt if wt<ibw else ibw
    mult=Fr(1)
    if c.get('smoker'):mult*=Fr(8,5)
    if c.get('hf'):mult*=Fr(1,2)
    if c.get('liver'):mult*=Fr(1,2)
    mult*={'none':Fr(1),'low':Fr(3,5),'high':Fr(8,5)}[c.get('drug','none')]
    CL=Fr(1,25)*dw*mult;V=dw/2;S=Fr(4,5) if c['form']=='Aminophylline IV' else Fr(1)
    IV=c['form']!='Theophylline oral';T=R(c['target'])
    near=lambda x,step:math.floor(x/step+Fr(1,2))*step
    out={'status':'ok','dw':float(dw),'CL':float(CL),'V':float(V),'half':math.log(2)*float(V/CL)}
    L=c.get('level');D=c.get('dose')
    if L is not None:
        Lr=R(L)
        if Lr<=0 or Lr>15:return {**out,'status':'blocked','reason':'level_scope'}
        if c.get('steady',True) is False:return {**out,'status':'blocked','reason':'not_steady'}
        if D is None:return {**out,'status':'blocked','reason':'no_dose'}
        Dr=R(D);raw=Dr*min(T/Lr,Fr(5,4))
        step=Fr(1) if IV else Fr(50)
        hi=min(Dr*Fr(5,4),dw) if IV else min(Dr*Fr(5,4),Fr(900)*R(c['tau'])/24)
        lo_n=math.ceil(step/step);hi_n=math.floor(hi/step)
        if lo_n>hi_n:out['adjusted']=None;return out
        out['adjusted']=float(min(hi_n,max(lo_n,math.floor(raw/step+Fr(1,2))))*step);return out
    if IV:
        on=c.get('on',False);C0=c.get('cur')
        if on and C0 is None:return {**out,'status':'blocked','reason':'missing_current_level'}
        LDraw=max(Fr(0),(T-(R(C0) if on else 0))*V/S);LD=near(LDraw,Fr(5));rate=max(Fr(1),near(T*CL/S,Fr(1)))
        out.update({'LD':float(LD),'rate':float(rate),'ss':float(S*rate/CL)})
        if LD/dw>7:out['LD_status']='blocked_cap'
        if rate/dw>1:out['rate_status']='blocked_cap'
        return out
    tau=R(c['tau']);dose=max(Fr(50),near(CL*T*tau/S,Fr(50)))
    out.update({'dose':float(dose),'daily':float(dose*24/tau),'avg':float(S*dose/(CL*tau))})
    if dose*24/tau>900:out['dose_status']='blocked_cap'
    return out
def case(i,title,cat,**k):
    d=dict(id=f'T{i:02d}',title=title,category=cat,sex='Male',ht=175,wt=70,smoker=False,hf=False,liver=False,drug='none',form='Aminophylline IV',target=10,tau=12);d.update(k);return d
CASES=[
case(1,'IV initiation, ideal-weight male','Dosing weight and IV start'),
case(2,'IV initiation, female','Dosing weight and IV start',sex='Female',ht=160,wt=60),
case(3,'Obese male uses IBW','Dosing weight and IV start',ht=170,wt=110),
case(4,'Underweight female uses actual weight','Dosing weight and IV start',sex='Female',ht=165,wt=42),
case(5,'Smoker, theophylline IV','Clearance factors',form='Theophylline IV',smoker=True,ht=178,wt=75),
case(6,'Heart failure','Clearance factors',sex='Female',ht=160,wt=60,hf=True),
case(7,'Cirrhosis','Clearance factors',ht=170,wt=80,liver=True),
case(8,'Heart failure and cirrhosis','Clearance factors',ht=170,wt=80,hf=True,liver=True),
case(9,'Clearance-lowering drug','Clearance factors',drug='low'),
case(10,'Enzyme inducer','Clearance factors',drug='high'),
case(11,'Smoker plus inducer','Clearance factors',smoker=True,drug='high',form='Theophylline IV',target=8),
case(12,'Already on theophylline, level 6','Loading when already on drug',on=True,cur=6),
case(13,'Already on drug, level above target','Loading when already on drug',on=True,cur=12),
case(14,'Already on aminophylline, level 9','Loading when already on drug',on=True,cur=9,ht=165,wt=68),
case(15,'Loading exceeds 7 mg/kg cap','Safety caps',target=15),
case(16,'Infusion exceeds 1 mg/kg/h cap','Safety caps',smoker=True,drug='high',target=15,ht=178,wt=75),
case(17,'Missing current level, prior exposure','Safety caps',on=True),
case(18,'Oral model, nonsmoker','Oral model',form='Theophylline oral'),
case(19,'Oral model, smoker exceeds 900 mg/day boundary','Oral model',form='Theophylline oral',smoker=True,ht=178,wt=75),
case(20,'Oral model, heart failure q12h','Oral model',form='Theophylline oral',hf=True,sex='Female',ht=160,wt=60,target=8),
case(21,'Oral model, q8h interval','Oral model',form='Theophylline oral',tau=8,ht=172,wt=70),
case(22,'Oral adjustment, level 6 on 300 mg q12h','Level-based adjustment',form='Theophylline oral',level=6,dose=300,ht=178,wt=75,smoker=True,steady=True),
case(23,'Oral adjustment hits 25% cap','Level-based adjustment',form='Theophylline oral',level=8,dose=300,steady=True),
case(24,'Oral adjustment, level slightly high','Level-based adjustment',form='Theophylline oral',level=11,dose=400,steady=True),
case(25,'Oral adjustment, level 15 to target 10','Level-based adjustment',form='Theophylline oral',level=15,dose=600,steady=True),
case(26,'IV adjustment hits 25% cap','Level-based adjustment',level=8,dose=30,steady=True),
case(27,'IV adjustment, decrease','Level-based adjustment',level=14,dose=40,steady=True),
case(28,'Level above automatic scope (18 mg/L)','Blocked cases',form='Theophylline oral',level=18,dose=600,steady=True),
case(29,'Level not at steady state','Blocked cases',form='Theophylline oral',level=6,dose=300,steady=False),
case(30,'Measured level of zero','Blocked cases',form='Theophylline oral',level=0,dose=300,steady=True)]
def build_reference():
    out=[]
    for c in CASES:
        e={k:(round(v,6) if isinstance(v,float) else v) for k,v in solve(c).items()};out.append({**c,'expected':e})
    return out
def random_cases(n=3000,seed=20261204):
    rnd=random.Random(seed);res=[]
    for i in range(n):
        form=rnd.choice(['Aminophylline IV','Theophylline IV','Theophylline oral'])
        c=dict(id=f'R{i}',sex=rnd.choice(['Male','Female']),ht=rnd.randint(140,200),wt=rnd.randint(35,140),smoker=rnd.random()<.3,hf=rnd.random()<.2,liver=rnd.random()<.15,drug=rnd.choice(['none','none','low','high']),form=form,target=rnd.choice([5,6,8,10,12,15]),tau=rnd.choice([8,12,24]))
        r=rnd.random()
        if r<.35:
            c['level']=rnd.choice([0,2,4,6,8,10,11,12,14,15,16,20]);c['dose']=rnd.choice([30,40,100,200,300,400,600]) if form=='Theophylline oral' else rnd.choice([15,20,30,40,50]);c['steady']=rnd.random()>.15
        elif form!='Theophylline oral' and r<.55:
            c['on']=True;c['cur']=rnd.choice([None,0,3,6,9,12,16])
        res.append({'case':c,'expected':solve(c)})
    return res
if __name__=='__main__':
    ref=build_reference();path=ROOT/'data'/'reference_cases.json'
    if '--write' in sys.argv:path.write_text(json.dumps(ref,indent=2))
    elif json.loads(path.read_text())!=json.loads(json.dumps(ref)):
        print('data/reference_cases.json does NOT match the independent solver');sys.exit(1)
    (ROOT/'tests'/'generated').mkdir(exist_ok=True)
    (ROOT/'tests'/'generated'/'random_expected.json').write_text(json.dumps(random_cases()))
    print('reference cases verified:',len(ref))
