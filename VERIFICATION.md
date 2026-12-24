# Verification report — 7.8 (14 Dec 2026)

Method: every equation, dose or threshold was compared with sources retrieved on 14 Dec 2026, and the shipped code was tested against independent simulation, an independent exact-fraction solver, or label boundaries (`tests/legacy.py`, 97 checks; `tests/core.cjs`, 1129 checks; `tests/browser.py`, 62 checks). The full register is `data/equations.json` (41 entries: 28 verified, 5 decisions, 3 assumptions, 3 prototype boundaries, 2 open). This is engineering verification, not clinical validation.

Status: VERIFIED = matches a retrieved source or independent test. FIXED = defect corrected; the previous build fails the new test. DECISION = documented choice. ASSUMPTION / BOUNDARY = no source, labelled in the app or register. OPEN = not yet verified.

## Legacy calculators
| Module | Item | Status | Evidence |
|---|---|---|---|
| Vancomycin | Peak, trough, AUC24 closed forms | VERIFIED | numerical integration, 5 regimens, error <0.2% |
| Vancomycin | Two-level fit recovers CL and Vd | VERIFIED | 5 simulated patients, error <1% |
| Vancomycin | AUC target 400-600; loading 25 mg/kg actual weight, max 3000 mg | VERIFIED | 2020 consensus guideline (20-35 mg/kg critically ill, 20-25 mg/kg obese, max 3000 mg) |
| Vancomycin | Loading infusion rate | FIXED | label: infuse over 60 min or longer; 10 mg/min or slower is associated with fewer infusion-related events; the calculator allowed 12.5 mg/min |
| Vancomycin | Result panel threw an error when a cap rule fired | FIXED | `tests/legacy.py` |
| Vancomycin | Population model CL = 0.65 x CrCl, Vd 0.7 L/kg | DECISION: keep | Matzke 1984: CL = 3.66 + 0.689 x CrCl; Vd 0.72-0.90 L/kg with no significant relation to CrCl. The kept model gives 9-35% lower clearance (table below). The result now states the model |
| Aminoglycosides | Closed forms and dose back-calculation | VERIFIED | UI equals independent formula and simulation |
| Aminoglycosides | ke = 0.00293 x CrCl + 0.014 (gentamicin, tobramycin) | VERIFIED | textbook initial-dosing equation |
| Aminoglycosides | ke = 0.0024 x CrCl + 0.010 (amikacin default) | DECISION | published alternative; always lower ke, so more conservative; labelled "sources differ". The previous label "Matzke/Dettli" was unsupported and removed |
| Aminoglycosides | Tobramycin-specific ke = 0.0031 x CrCl + 0.010 | FIXED | no source found; option removed (tobramycin default already used the textbook equation) |
| Aminoglycosides | Dosing weight above 120% of IBW | DECISION: keep | institutions use 120% or 125% |
| Linezolid | Dose by indication | FIXED | label: 600 mg q12h for pneumonia, complicated skin, VRE faecium; 400 mg PO q12h for uncomplicated skin infections in adults; calculator now requires an indication and shows the label duration |
| Linezolid | No renal adjustment | VERIFIED | label |
| Fluconazole | Systemic Candida regimen | FIXED | label: optimal dosage not established, up to 400 mg daily used, loading dose twice the daily dose; weight-based 12/6 mg/kg scheme replaced by fixed 800 then 400 mg with this wording |
| Fluconazole | Loading dose when CrCl <= 50 | FIXED | label: 50-400 mg; calculator capped at 400 mg |
| Fluconazole | Oesophageal 200 then 100 mg; 50% maintenance at CrCl <= 50 | VERIFIED | label |
| Fluconazole | Cryptococcal meningitis | DECISION: blocked | label 400 then 200 mg exists, but current regimens differ and need combination therapy |
| Anticoagulants | Apixaban (AF rule, VTE 10 then 5 mg, extended 2.5 mg) | VERIFIED | label |
| Anticoagulants | Rivaroxaban, dabigatran, edoxaban, fondaparinux thresholds | VERIFIED | labels + 30 boundary tests |
| Anticoagulants | Enoxaparin renal rules (1 mg/kg once daily therapeutic; 30 mg medical prophylaxis at CrCl <30) | VERIFIED | label Table 1 |
| Anticoagulants | Enoxaparin 40 mg medical prophylaxis | OPEN | not in retrieved excerpt |
| Theophylline | Calculator vs independent exact solver (30 cases) | VERIFIED | all match; a mutated copy fails 17 |
| Theophylline | Aminophylline 0.8; ~25% increase | VERIFIED | label |
| Theophylline | CL 0.04 L/kg/h, Vd 0.5 L/kg, clearance factors | ASSUMPTION | inherited, no source |

## Rewritten modules
| Module | Item | Status | Evidence |
|---|---|---|---|
| Digoxin | CL = (0.8 x W + CrCl) x 0.06; heart failure (0.33 x W + 0.9 x CrCl) x 0.06; Vd = 3.8 x W + 3.1 x CrCl | VERIFIED | pharmacokinetics texts (Sheiner, Koup-Jusko) |
| Digoxin | Tablet bioavailability 60-80%, IV 100%; sample at least 6 h after dose; loading half then 1/4 and 1/4 | VERIFIED | label; the label also says concentration is 10-25% lower at 24 h than at 8 h, which is why target and sample must refer to the same time |
| Digoxin | Elixir and capsule bioavailability | FIXED | not verified: the model concentration is no longer shown for those forms |
| Phenytoin | Two-point Michaelis-Menten equations | VERIFIED | algebraic derivation and exact parameter recovery |
| Phenytoin | Targets (total 10-20, free 1-2 mg/L) and albumin scope | OPEN | not re-retrieved |
| Tacrolimus, cyclosporine | Formulations not interchangeable; trough monitoring essential | VERIFIED | labels |
| Tacrolimus, cyclosporine | Proportional C0 arithmetic | ASSUMPTION | not a label titration rule; needs protocol target and limit |
| Paediatric arrest | Epinephrine 0.01 mg/kg (max 1 mg, 0.1 mg/mL); amiodarone 5 mg/kg (max 300 mg; repeats max 150 mg); lidocaine 1 mg/kg; shocks 2 J/kg, 4 J/kg, then >=4 J/kg up to 10 J/kg or adult dose | VERIFIED | AHA PALS cardiac arrest algorithm 2025 |

## Vancomycin population model: kept model vs Matzke clearance
| Patient | CrCl (mL/min) | CL kept (L/h) | CL Matzke (L/h) | Matzke vs kept | Daily dose for AUC 500: kept / Matzke (mg) |
|---|---:|---:|---:|---:|---|
| A: 50 y M 175 cm 80 kg SCr 1.0 | 100.0 | 3.90 | 4.35 | +11.6% | 1950 / 2177 |
| B: 70 y F 160 cm 60 kg SCr 1.5 | 33.1 | 1.29 | 1.59 | +23.0% | 645 / 793 |
| C: 35 y M 180 cm 90 kg SCr 0.8 | 164.1 | 6.40 | 7.00 | +9.4% | 3199 / 3501 |
| D: 80 y F 155 cm 55 kg SCr 2.0 | 19.5 | 0.76 | 1.02 | +34.9% | 380 / 512 |
Matzke Vd is 0.72-0.90 L/kg; the kept model uses 0.7 L/kg.

## Not verified
Vancomycin BMI >= 30 adjusted-weight convention; theophylline constants; all prototype boundaries (caps, rounding steps); interaction rules (not built yet); clinical suitability of any output.

## 7.9 additions (16 Dec 2026)

### Interaction engine
- Source: the FDA labels already used by the app (digoxin, theophylline, phenytoin, tacrolimus, cyclosporine, linezolid, fluconazole, apixaban, rivaroxaban, dabigatran, edoxaban, aminoglycosides). 131 rules, all with a source URL and section.
- Method: the label tables were read and every drug named in them was turned into a rule; classes (for example "strong CYP3A inhibitors") use the label's own member list.
- `tests/interactions.cjs` (304 checks) re-reads the embedded rule data and re-tests every drug named in the digoxin table, the theophylline Table II, the Prograf table, the apixaban and linezolid sections. Any missed or wrong-severity rule fails the build.
- Limits: no interaction checking for drugs outside the rule set (the UI says so explicitly); no severity grading beyond the label wording; no dose change is made by the tab.

### Calculation details
- Every calculator now exposes the equation, the substituted numbers, the intermediate results and the register entry (status + source) for each step.
- `tests/details.py` (25 checks) confirms that, for every module, the detail block exists, has at least two steps, cites only registered bases, and that its numbers equal the displayed result and an independent recomputation.

## 7.10 phase 1 (24 Dec 2026)
- Patient bar: 45 browser checks. Every mapped field in 8 calculators receives the bar value; the unit selects follow the bar; the mg/dL-only digoxin field converts from µmol/L; CrCl on the bar (independent formula) equals the vancomycin calculation details; clear empties all filled fields; paediatric inputs stay empty; no JavaScript errors.
- Not verified: iOS/Android rendering, screen-reader behaviour (phase 2).

## 7.10 phase 2 (24 Dec 2026)
See `TEST_REPORT.md`: 1737 checks, 0 failures. Contrast, labels, landmarks, keyboard operation, focus management and clipboard output are tested; real-device and screen-reader behaviour are not.

## 7.11 (24 Dec 2026)
- Warfarin label 7.2 (CYP2C9/CYP3A4 inhibitor and inducer tables) and the amiodarone label (digoxin, warfarin, simvastatin 20 mg limit) were read and every named drug is covered by a snapshot test (93 new checks).
- The warfarin rules take the direction of effect from the label's Inhibitors/Inducers columns; the table gives no size of effect, so no magnitude is claimed. Amprenavir appears in both columns and is treated as an inhibitor; aprepitant and etravirine appear in both and are reported as mixed.
- Editions: the commercial build is checked for non-commercial markers and the whole interaction suite runs against both builds. The importer's CSV header names (drug A, drug B, level) were not verified against a downloaded file in this session; the importer stops with a message listing the headers it saw if they differ.
- Not verified: live openFDA queries (no internet in the test environment); legal conclusions in COMMERCIAL_PLAN.md.
