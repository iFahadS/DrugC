# Roadmap — next five updates

Product direction: dose calculation + drug-interaction checking. Practice cases and the theophylline steps panel were removed in 7.7.1. Vancomycin keeps the current population model (decision, 14 Dec 2026).

Rules for every update: each equation or rule has a cited source and retrieval date; each rule has an independent test; no hidden numeric multipliers; version note in CHANGELOG; items that cannot be verified stay blocked or clearly labelled.

## Update 1 — 7.8: Equation register and open items
Goal: every number the app shows traces to a source or is labelled as a model assumption.
Work:
- Create `data/equations.json` (id, formula, units, source, retrieval date, scope, status). Generate the UI "model used" line from it.
- Vancomycin: keep CL = 0.65 x CrCl, Vd 0.7 L/kg (decision). Display model name and a standing note that it is a simplified population estimate that gives lower clearance than Matzke (9-35% in the four test patients); levels or Bayesian estimation take priority.
- Tobramycin and amikacin ke equations: check against primary papers; until then show "model not verified" beside results.
- Dosing-weight threshold (120% vs 125% of IBW): choose and document.
- Fluconazole: replace the weight-based adult candidiasis scheme with explicit, cited fixed regimens or block it; verify oesophageal regimen.
- Linezolid: add the indication list (uncomplicated skin infection in adults is 400 mg q12h in the label).
- Anticoagulants: verify apixaban VTE/extended regimens and enoxaparin renal therapeutic wording.
Tests: literature worked examples as golden tests; the existing simulation and label-boundary tests stay.
Exit: no OPEN item in VERIFICATION.md without a written decision.

## Update 2 — 7.9: Interaction engine v1
Goal: flag clinically relevant interactions among the app's drugs and common co-medications, with mechanism and management, without silent dose changes.
Work:
- Data model: drug, class, role (CYP/P-gp substrate, inhibitor, inducer), QT risk, serotonergic, bleeding, nephrotoxic, source link.
- Mechanistic base: FDA tables of CYP and transporter substrates, inhibitors and inducers; named-pair statements from labels (for example P-gp inhibitor rules for dabigatran and edoxaban).
- Do not depend on the NLM RxNav interaction API (discontinued 2 Jan 2024). DDInter 2.0 (2310 drugs, 302,516 records) is CC BY-NC-SA 4.0, non-commercial: use only after deciding how the app is distributed.
- UI: medication list input; each result shows severity, mechanism, management text, evidence link, and whether a dose rule applies.
- A dose changes only when a label states it; otherwise the app warns and points to monitoring.
Tests: one fixture per rule with its source; negative tests (no interaction flagged for unrelated pairs); no-multiplier test.
Exit: every shown interaction has a cited source and a test.

## Update 3 — 7.10: Re-verify rewritten modules and shared patient profile
Goal: finish verification of digoxin, phenytoin, tacrolimus, cyclosporine and the paediatric arrest constants; stop re-entering patient data per drug.
Work:
- Verify population equations (for example digoxin CL and Vd, phenytoin Km and Vmax handling) against primary sources and add them to the register.
- One shared patient profile (age, sex, height, weight, SCr, units) feeding all drugs; unit-conversion tests (mg/dL vs micromol/L).
- Extend the interaction check to the current medication list.
Tests: golden examples from sources; cross-module consistency of CrCl.
Exit: no NOT CHECKED item remains in VERIFICATION.md.

## Update 4 — 7.11: Architecture and quality gates
Goal: maintainable code and automatic safeguards.
Work:
- Split the single HTML into source modules with a build step that still outputs one `index.html`.
- Schema-validate constants and rules; CI fails if a constant has no source or an OPEN item remains.
- Audit every rounding call for floating-point ties (four `Math.round` calls remain unaudited) with exact-fraction tests.
- Cross-browser tests (Safari/iOS, Android), accessibility checks, Arabic/English interface.
Exit: green CI on all suites plus browser matrix.

## Update 5 — 8.0: Independent review and pilot
Goal: move from engineering-tested to reviewed.
Work:
- Clinical pharmacist review per module; usability test with PharmaD students; error-report channel.
- Governance: privacy statement (no patient data stored), licence choice, assessment of regulatory requirements for the intended deployment (not researched yet), review dates for every rule.
Exit: signed module reviews and a visible list of unsupported situations.
