# Verification report — 7.7.1 (14 Dec 2026)

Scope: the legacy calculators that were not rewritten (vancomycin, aminoglycosides, linezolid, fluconazole, anticoagulants, theophylline). Method: (1) compare each equation/threshold with sources retrieved on this date; (2) test the shipped code against independent numerical simulation or label thresholds (`tests/legacy.py`, 85 checks). This is engineering verification, not clinical validation.

## Status key
VERIFIED = matches a retrieved source and passes tests. FIXED = a defect was found and corrected (the previous build fails the new test). OPEN = equation not supported by a retrieved source, or sources disagree; NOT CHANGED, decision needed. NOT CHECKED = outside this pass.

| Module | Item | Status | Evidence / note |
|---|---|---|---|
| Vancomycin | Steady-state peak, trough, AUC24 closed forms | VERIFIED | 5 regimens vs numerical integration, error <0.2% |
| Vancomycin | AUC24 = daily dose / CL | VERIFIED | exact in tests |
| Vancomycin | Two-level fit (Sawchuk-Zaske) | VERIFIED | recovers simulated CL and Vd within 1% in 5 patients |
| Vancomycin | Loading 25 mg/kg actual weight, max 3000 mg | VERIFIED | within 2020 consensus range 20-35 mg/kg, max 3000 mg |
| Vancomycin | Loading infusion rate | FIXED | was 750 mg/h (12.5 mg/min); label advises <=10 mg/min (600 mg/h) and >=60 min |
| Vancomycin | Result panel when a cap rule fires | FIXED | uncaught TypeError (`$('cp')` null) after the output gate replaced the panel |
| Vancomycin | Population model CL = 0.65 x CrCl, Vd 0.7 L/kg | DECIDED: keep | Matzke: CL(mL/min) = 0.689 x CrCl + 3.66; Vd 0.72 (CrCl>60), 0.89 (10-60), 0.9 (<10). Calculator CL is 9-35% LOWER than Matzke in the 4 test patients (see table) so it recommends lower doses for the same AUC target |
| Gentamicin | ke = 0.00293 x CrCl + 0.014; Vd 0.25 L/kg | VERIFIED | matches institutional TDM manual and teaching sources |
| Aminoglycosides | Peak/trough closed forms and dose back-calculation | VERIFIED | UI equals independent formula and numerical simulation in 4 cases |
| Tobramycin | ke = 0.0031 x CrCl + 0.01 | OPEN | no retrieved source; the institutional manual applies the gentamicin equation to gentamicin/tobramycin |
| Amikacin | ke = 0.0024 x CrCl + 0.01 | OPEN | found only on an unrated formula page; the institutional manual shows one Kel equation for all three agents |
| Aminoglycosides | Dosing-weight threshold 120% of IBW | OPEN (minor) | institutional manual uses 125% |
| Linezolid | 600 mg q12h, no renal adjustment | VERIFIED | label; note uncomplicated skin infection adults 400 mg q12h is not modelled |
| Fluconazole | Renal: 50% maintenance at CrCl <=50, no dialysis | VERIFIED | label table |
| Fluconazole | Loading dose in impaired renal function | FIXED | label: initial loading dose 50-400 mg; calculator gave 700-800 mg |
| Fluconazole | Invasive candidiasis 12 mg/kg load (max 800), 6 mg/kg (max 400) | OPEN | adult label says optimal dosing not established; pediatric label uses 25 mg/kg load, 12 mg/kg/day; the adult scheme follows guideline practice that was not re-verified here |
| Fluconazole | Oesophageal 200 then 100 mg | NOT CHECKED | not re-retrieved |
| Anticoagulants | Apixaban AF dose-reduction rule (2 of age>=80, weight<=60 kg, SCr>=1.5) | VERIFIED | label; boundary tests |
| Anticoagulants | Rivaroxaban AF (CrCl>50 -> 20 mg, <=50 -> 15 mg), VTE 15 mg BID x21 d then 20 mg, avoid CrCl<15 | VERIFIED | label; boundary tests |
| Anticoagulants | Dabigatran AF 150/75 mg (CrCl>30 / 15-30), VTE needs CrCl>30 | VERIFIED | label; boundary tests |
| Anticoagulants | Edoxaban AF (>95 no, >50-95 60 mg, 15-50 30 mg); VTE 30 mg if CrCl 15-50 or weight<=60 kg | VERIFIED | label; boundary tests |
| Anticoagulants | Fondaparinux treatment 5/7.5/10 mg by weight; contraindicated CrCl<30; prophylaxis <50 kg | VERIFIED | label; boundary tests |
| Anticoagulants | Enoxaparin 1 mg/kg q12h; medical prophylaxis 40 mg, 30 mg if CrCl<30 | VERIFIED | label prophylaxis table; renal q24h therapeutic wording NOT re-retrieved |
| Anticoagulants | Apixaban VTE/extended regimens | NOT CHECKED | only the AF rule was retrieved in this pass |
| Theophylline | Aminophylline fraction 0.8, ~25% increase cap | VERIFIED | label |
| Theophylline | Calculator output vs independent exact-fraction solver (30 fixture cases: IV start, factors, caps, oral model, level adjustment, blocked cases) | VERIFIED | all 30 match; a mutated copy (CL 0.05) fails 17 of them |
| Theophylline | CL 0.04 L/kg/h, Vd 0.5 L/kg and clearance factors | OPEN | inherited assumptions, no source |
| Rewritten modules | Digoxin, phenytoin, tacrolimus, cyclosporine, paediatric arrest population equations | NOT CHECKED | design rules were label-based earlier; population equations not re-verified in this pass |

## Vancomycin population model: calculator vs Matzke
| Patient | CrCl (mL/min) | CL calculator (L/h) | CL Matzke (L/h) | Matzke vs calculator | Daily dose for AUC 500, calculator / Matzke (mg) |
|---|---:|---:|---:|---:|---|
| A: 50 y M 175 cm 80 kg SCr 1.0 | 100.0 | 3.90 | 4.35 | +11.6% | 1950 / 2177 |
| B: 70 y F 160 cm 60 kg SCr 1.5 | 33.1 | 1.29 | 1.59 | +23.0% | 645 / 793 |
| C: 35 y M 180 cm 90 kg SCr 0.8 | 164.1 | 6.40 | 7.00 | +9.4% | 3199 / 3501 |
| D: 80 y F 155 cm 55 kg SCr 2.0 | 19.5 | 0.76 | 1.02 | +34.9% | 380 / 512 |
Both are population approximations; neither replaces measured levels or Bayesian estimation. DECISION (14 Dec 2026): keep the current model; label it in Update 1.

## Sources used (retrieved 14 Dec 2026)
Vancomycin labels (DailyMed, 10 mg/min); Matzke GR et al., Antimicrob Agents Chemother 1984 (CL = 3.66 + 0.689 CrCl); ASHP/IDSA/PIDS/SIDP 2020 consensus (loading 20-35 mg/kg, max 3000 mg); Vanderbilt TDM manual (aminoglycoside Kel, Vd, DBW); fluconazole, linezolid, apixaban, rivaroxaban, dabigatran, edoxaban, fondaparinux, enoxaparin DailyMed labels.
