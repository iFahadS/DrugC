# Changelog

## 7.11 — 2026-12-24
- Interaction rules now carry a `license` and the data file lists the licenses; the engine has two editions (`window.APP_EDITION`): educational (default) and commercial. The commercial edition keeps only rules whose license allows commercial use and ignores any optional external layer.
- Optional non-commercial database layer: `tools/import_ddinter.py` turns DDInter CSV downloads into `data/ddinter_layer.json`; `tools/make_edition.py` embeds it only in the educational edition. Database levels are shown as "Major/Moderate/Minor (database)" with attribution, and a label rule always hides the database level for the same pair.
- Plan-B tooling for a commercial-safe database: `tools/draft_from_openfda.py` drafts candidate sentences from the openFDA label endpoint for pharmacist review.
- New rules from the warfarin and amiodarone labels (+7 rules, 3 classes; 138 rules in total): warfarin with CYP2C9/CYP3A4 inhibitors, inducers and mixed drugs; amiodarone with warfarin, digoxin and statins. Amiodarone moved out of the generic digoxin >50% class so the pair gives one precise alert.
- Tests: `tests/interactions.cjs` 397 checks (was 304), `tests/tools.py` 17 checks, `tests/editions_ui.py` 7 checks. `COMMERCIAL_PLAN.md` documents the commercial route.

## 7.10 (phase 2) — 2026-12-24
- Command palette (Ctrl+K / Cmd+K or the Search button): open any calculator, go to the patient bar, clear the patient, or add a drug to the interaction list; keyboard-only operation, focus trap, focus restored on close.
- Accessibility pass: skip link, main landmark, accessible names for all 227 form controls, live regions for results, visible focus ring, reduced-motion support, warning colour and input borders raised to meet WCAG AA contrast in both themes.
- Calculation details: numbered steps with a Copy button per step and Copy all steps.
- New test suite `tests/phase2.py` (45 checks) and `TEST_REPORT.md`.

## 7.10 (phase 1) — 2026-12-24
- Shared patient bar: age, sex, height, weight and SCr (mg/dL or µmol/L) are entered once and fill the adult calculators (vancomycin, aminoglycosides, digoxin, theophylline, linezolid, fluconazole, anticoagulants, phenytoin/tacrolimus/cyclosporine age). Filled fields get a dashed border; editing one overrides it; "Clear patient" empties everything it filled. Paediatric inputs are never touched. Nothing is stored.
- The bar shows IBW, BMI and Cockcroft-Gault CrCl (actual weight); each calculator still applies its own weight rule and shows it in its calculation details.
- Design tokens (radius, shadow, focus ring), 44 px touch targets on touch screens, two-column fields on phones; the open bar scrolls with the page, the collapsed bar stays pinned.
- New test suite `tests/patientbar.py` (45 checks).

## 7.9 — 2026-12-16
- New Interactions tab: 131 label-based rules with severity, effect, management, section and source link for every alert.
- Calculation details: every calculator shows the equation, the substituted values, the result, and the register status/source of each step, in a collapsible "Calculation details" block.
- Interaction alerts also appear inside the calculator result when the medication list contains a matching drug.
- Removed the commercial "Plans" mock-up card (the app stays educational and free).
- New test suite `tests/interactions.cjs` (304 checks): rule integrity, engine behaviour, and every drug named in each label snapshot.

## 7.8 — 2026-12-14
- Added `data/equations.json`, an equation register (41 entries) with status and source for each constant; `tests/core.cjs` checks its integrity.
- Linezolid: an indication is now required; dose and duration follow the label table (400 mg PO q12h for uncomplicated skin infections in adults, 600 mg q12h otherwise).
- Fluconazole: systemic Candida regimen is now fixed 800 mg then 400 mg daily with the label wording (was weight-based 12/6 mg/kg).
- Aminoglycosides: removed the unsupported "tobramycin-specific" ke option; relabelled the alternative equation; results now state the equation used.
- Vancomycin: result states the population model and its difference from Matzke; infusion-rate note now quotes the label accurately.
- Digoxin: model concentration shown only for tablets and IV (label-verified bioavailability).
- `tests/legacy.py` grows to 97 checks (linezolid indications, fluconazole fixed regimen, aminoglycoside model note, tobramycin option removal); the new tests fail on 7.7.1.

## 7.7.1 — 2026-12-14
- Removed the "Theophylline steps" panel and its code. Nothing teaching-related remains in `index.html`.
- Decision recorded: vancomycin keeps the current population model.
- `tests/legacy.py` now also checks the theophylline calculator against the independent exact-fraction solver on 30 fixture cases (85 checks in total). The fixtures stay in `data/` and `tests/gen_reference.py`.

## 7.7 — 2026-12-14
- Removed the practice-case mode, answer checking and the embedded case bank. The theophylline panel is now "Theophylline steps" (explains the calculation). The 30 reference cases stay in `data/` as test fixtures only.
- Fixed: vancomycin loading infusion rate now limited to 10 mg/min (600 mg/h) per label (was 750 mg/h).
- Fixed: fluconazole loading dose limited to 400 mg when CrCl <=50 mL/min without dialysis (label: 50-400 mg).
- Fixed: uncaught exception in the vancomycin panel when a cap rule fired.
- Added `tests/legacy.py` (55 checks: numerical simulation, label thresholds, UI vs independent formulas) and `VERIFICATION.md`, `ROADMAP.md`.
- Not changed (decision needed): vancomycin population model, tobramycin/amikacin ke equations, fluconazole adult weight-based regimen.

## 7.6 — 2026-12-13 (merged build)
- Single `index.html` containing: the original calculators with conservative gates, the five rewritten modules (digoxin, phenytoin, tacrolimus, cyclosporine, paediatric arrest core), and the new theophylline teaching mode.
- Theophylline teaching: 30 synthetic reference cases, answer checking, worked steps, explore mode.
- Fixed a floating-point half-point rounding defect in the legacy theophylline calculator: exact 21.5 mg/h was computed as 21.4999… and rounded to 21 (e.g. male, 150 cm, 43 kg, aminophylline IV, target 10). Guarded rounding now gives 22. Four other `Math.round(...)` calls remain in legacy modules (vancomycin, aminoglycosides, fluconazole) and have NOT been audited for the same floating-point tie issue.
- Teaching mode and legacy adjustments treat an unspecified steady-state flag as NOT verified.
- Added constants file separating label-supported values from model assumptions and prototype boundaries.
- The 7.5 package files were rebuilt from the original 7.3 `index.html` plus the documented changes, not copied from the earlier 7.5 files (not available in this session).

## Release practice
Every change to a constant or formula needs a changelog entry, a reference + review date, updated reference cases and passing tests.
