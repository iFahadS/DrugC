# Changelog

## 7.6 — 2026-12-13 (merged build)
- Single `index.html` containing: the original calculators with conservative gates, the five rewritten modules (digoxin, phenytoin, tacrolimus, cyclosporine, paediatric arrest core), and the new theophylline teaching mode.
- Theophylline teaching: 30 synthetic reference cases, answer checking, worked steps, explore mode.
- Fixed a floating-point half-point rounding defect in the legacy theophylline calculator: exact 21.5 mg/h was computed as 21.4999… and rounded to 21 (e.g. male, 150 cm, 43 kg, aminophylline IV, target 10). Guarded rounding now gives 22. Four other `Math.round(...)` calls remain in legacy modules (vancomycin, aminoglycosides, fluconazole) and have NOT been audited for the same floating-point tie issue.
- Teaching mode and legacy adjustments treat an unspecified steady-state flag as NOT verified.
- Added constants file separating label-supported values from model assumptions and prototype boundaries.
- The 7.5 package files were rebuilt from the original 7.3 `index.html` plus the documented changes, not copied from the earlier 7.5 files (not available in this session).

## Release practice
Every change to a constant or formula needs a changelog entry, a reference + review date, updated reference cases and passing tests.
