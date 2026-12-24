# Roadmap — next five updates

Product direction: dose calculation + drug-interaction checking. Educational status: the app is currently educational (owner will say if this becomes commercial). Practice cases and the theophylline steps panel were removed in 7.7.1. Vancomycin keeps the current population model (decision, 14 Dec 2026).

Rules for every update: each equation or rule has a cited source and retrieval date; each rule has an independent test; no hidden numeric multipliers; version note in CHANGELOG; items that cannot be verified stay blocked or clearly labelled.

## Update 1 — 7.8: Equation register and pending items (DONE 14 Dec 2026)
Delivered: `data/equations.json` (41 entries), model statements in the vancomycin and aminoglycoside results, label-based linezolid and fluconazole regimens, removal of the unsupported tobramycin equation, digoxin model shown only for verified forms, verification of the five rewritten modules (see VERIFICATION.md).
Carried forward: two OPEN items (enoxaparin 40 mg prophylaxis text; phenytoin targets and albumin scope) move to Update 3.
Decisions recorded: vancomycin keeps the current model; amikacin keeps the lower-ke equation with a "sources differ" note; dosing-weight threshold stays at 120%.

## Update 1b — 7.9: Interaction engine and calculation details (DONE 16 Dec 2026)
Delivered: Interactions tab (131 rules, each with effect, management, mechanism/section and source), per-calculation equation details in every module, interaction alerts inside calculator results, removal of the commercial plans mock-up.
Carried forward: expanding the rule set beyond the app drugs (needs a licensed source such as DDInter for non-commercial use), and severity grading review.

## Update 3a — 7.10 phase 1: patient bar and design tokens (DONE 24 Dec 2026)
Phase 2 (DONE 24 Dec 2026): command palette, accessibility pass, numbered steps with copy buttons. Remaining for 7.10: save/restore of calculator inputs per patient session and real-device checks.

## Update 4 — 7.11: Licensed rule sets, editions, plan B (DONE 24 Dec 2026)
Delivered: license field on every rule, educational/commercial editions, optional non-commercial layer importer, openFDA drafting tool, warfarin and amiodarone rules, `COMMERCIAL_PLAN.md`.
Next for the interaction engine: pharmacist-reviewed rules for the priority drugs listed in COMMERCIAL_PLAN.md section 3.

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

## Update 3 — 7.10: Close open items and shared patient profile
Goal: close the two OPEN register items, verify any new interaction rules, and stop re-entering patient data per drug.
Work:
- Re-retrieve the enoxaparin prophylaxis text and the Dilantin label wording; update the register.
- One shared patient profile (age, sex, height, weight, SCr, units) feeding all drugs; unit-conversion tests (mg/dL vs micromol/L).
- Extend the interaction check to the current medication list.
Tests: golden examples from sources; cross-module consistency of CrCl.
Exit: no OPEN item remains in the register.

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
