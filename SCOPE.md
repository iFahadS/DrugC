# Scope and safety rationale — 7.5 research

## What was re-enabled, and what was intentionally replaced
The five historical functions (drun/prun/krun/crun/pdrun) now dispatch to new calculation contracts. Their previous dose-selection bodies were removed from index.html. This is not an unlock of the old algorithms. It is a scope-limited redesign; several old functions (automatic transplant starts, phenytoin IV loading, broad resuscitation card) deliberately have no replacement automatic dose path.

## Digoxin
- Uses a level-based proportional calculation ONLY when the target explicitly refers to the same post-dose time as the sample. No average target is substituted for a trough target.
- The approximate one-compartment population concentration at the sampling time is separately labeled; it is not an observed value or a validated individual fit.
- Requires sample >=6 h after the dose, unchanged conditions and at least five estimated model half-lives. The half-life condition is conservative engineering scope, not proof that this individual reached steady state.
- Current level scope 0.1–1.5 ng/mL and target 0.5–1.2 ng/mL are prototype boundaries, not a guarantee of absent toxicity or a universal indication target.
- Current regimen, route, verified measurable increment and a protocol maximum change of 1–25% are required. Rounding must satisfy BOTH lower and upper change bounds and prototype 500-mcg/day boundary. These limits are not a label-based dosing recommendation.
- Does not select a loading total from serum target × distribution volume. A separate utility splits an already prescribed total exactly; if the quarter-dose is not measurable, it refuses rather than rounding portions independently.
- Renal replacement, suspected toxicity, pregnancy/breastfeeding and relevant interactions are outside the automatic scope.

## Phenytoin
- Requires TWO distinct, same-product, same-matrix, same-assay dose/trough pairs at independently verified steady state; >=10 days per regimen in this conservative implementation.
- For same oral product, administered-dose units can fit Vmax directly; a constant salt/bioavailability factor is absorbed in Vmax and cancels when predicting another dose of that SAME product. The tool does not infer bioavailability, switch salts or convert formulations.
- Total path requires entered albumin 35–55 g/L, CrCl 60–250 mL/min and no hepatic disease; otherwise no total-level model. Free path uses actual measured free concentrations and target, never albumin-corrected totals.
- Equations: K=(D2-D1)/(D1/C1-D2/C2); Vmax=D1*(K+C1)/C1. Rejects nonpositive/invalid K and Vmax not exceeding both doses. No population fallback.
- Dose and concentration pairs must differ by >=5% as an engineering separation guard; this does not quantify fit uncertainty. Two measurements cannot establish robust parameter confidence.
- Rounded candidate must remain below fitted Vmax, below the prototype 600-mg/day boundary, within a clinician-entered change limit <=50 mg/day, and inside the supported predicted-concentration bounds. These are engineering limits, not universal treatment rules.
- No IV loading, emergency seizure management, drug-interaction fitting or formulation conversion is provided. Targets: total 10–20 mg/L or measured free 1–2 mg/L.

## Tacrolimus and cyclosporine
- There is NO automatic starting dose and NO arbitrary liver/CYP multiplier.
- Outputs are protocol-authorized proportional arithmetic (Dnew=Dold*Ctarget/Cmeasured), explicitly not a label-endorsed titration algorithm, not a validated exposure model, and not a prediction of clinical outcome.
- Stable established transplant maintenance only (>=3 months; >=7 unchanged days, conservative prototype boundaries), same exact formulation, verified whole-blood pre-dose C0, timing within a prototype +/-15-min window around q12h.
- Target/assay/local-protocol reference/organ/follow-up plan and protocol maximum change are supplied and verified by the user. The software cannot authenticate those confirmations.
- Tacrolimus: unchanged immediate-release capsules q12h only; no ER/granules/IV. Cyclosporine: unchanged Modified (Neoral) OR Original (Sandimmune); no interchange, no C2 interpretation. Only Kidney/Liver/Heart/Lung transplant records are supported, not RA/autoimmune or unknown indications.
- Candidate rounding uses per-dose increments of 0.5 mg tacrolimus or 25 mg cyclosporine, equal q12h split; daily increment is therefore double. Rechecks bounds AFTER rounding, and returns no candidate if none fits. A change cap of <=25% is a conservative authorized arithmetic scope, NOT a universal transplant recommendation.
- Suspected toxicity, relevant interactions/recent medication changes, liver dysfunction, unstable conditions, RRT, pregnancy/breastfeeding, early post-transplant, rejection or conversion require a specialist pathway instead.
- No claim that generic proportionality fully describes tacrolimus/cyclosporine pharmacokinetics.

## Paediatric educational cardiac-arrest core
- Source: AHA/AAP 2025 pediatric cardiac arrest algorithm. Not a full resuscitation system; explicitly blocks an actual-emergency-use acknowledgement path.
- Age 28 days to <18 years and measured weight 2–100 kg are prototype scope; clinical choice between pediatric/adult pathways is not automated.
- Epinephrine IV/IO 0.01 mg/kg, maximum 1 mg, ONLY 0.1 mg/mL concentration; source interval every 3–5 min in the full algorithm. The software does not determine timing from shock count or run CPR cycles.
- Shockable arrest: first 2 J/kg, second 4 J/kg; subsequent >=4 up to min(10 J/kg, locally confirmed adult/device ceiling). If the supplied ceiling is below 4 J/kg, this limited model refuses the case rather than modifying the second shock silently. Device ceiling 120–360 J is a prototype input boundary, not a universal device specification.
- Amiodarone initial 5 mg/kg, max 300 mg; subsequent 5 mg/kg, max 150 mg. UI preserves AHA wording about repeats; it does not track cumulative doses or automate repeat administration.
- OR lidocaine initial 1 mg/kg, not both. No lidocaine repeat/infusion algorithm.
- Antiarrhythmic volumes use the USER-VERIFIED PREPARED concentration, not an assumed stock vial. Conservative concentration and volume bounds are engineering guardrails, not dilution instructions or compatibility validation. No automatic dilution.
- Nonshockable branch displays no shock or antiarrhythmic dose. All original ET drugs, bicarbonate/calcium, naloxone, fluids, cardioversion and airway-size rows removed, not implicitly validated or restored.
- No emergency-use certification; independent pediatric specialist validation is still required.

## Reconstructed legacy safeguards
- Default-unknown research acceptance; remaining legacy models additionally require acute screen clear.
- Stable renal function / non-RRT guard for remaining population pathways; no generic RRT doses.
- Theophylline: post-rounding 25% increase bound, route/sample eligibility, absent timing/product/history blocks, no instant-absorption oral peak/trough. 900-mg/day prototype boundary is not a universal dose maximum.
- Legacy output element setter removes numeric regimen panels if a critical .msg.e message is included, including early-return paths. It cannot detect clinical errors that were never encoded as a rule.
- Aminoglycosides: validate SCr and label end-infusion predictions distinctly from later sampled peaks.
- Linezolid and fluconazole remain limited reference models; not a full indication-appropriateness engine. No exhaustive audit of other legacy formulas or anticoagulant labels is claimed.

## Release boundary
This package is for code review and synthetic education. Passing a screen is not proof of clinical eligibility. No independent clinical validation, regulatory authorization, current Saudi-label harmonization, complete drug-interaction database, or patient-outcome evidence is provided.
