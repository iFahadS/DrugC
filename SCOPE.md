# Scope and limits — 7.9 research

## Provenance
Rebuilt from the original 7.3 `index.html` plus the documented changes (7.4 safeguards, 7.5 rewritten modules, 7.6 teaching mode). The earlier 7.5 files were not available in this session, so this is a rebuild, not a byte-for-byte copy.

## Theophylline
The calculator is checked against an independent exact-fraction solver on 30 fixture cases (`data/reference_cases.json`). Model constants (CL 0.04 L/kg/h, Vd 0.5 L/kg, clearance factors) are inherited assumptions; only the aminophylline fraction 0.8, the ~25% increase guidance and product-specific peak-sampling principle are label-supported (see `data/constants.json`). Caps (7 mg/kg loading, 1 mg/kg/h infusion, 900 mg/day, 5-15 mg/L) are prototype boundaries.

## Rewritten modules (research / educational arithmetic only)
- Digoxin: proportional adjustment only when the target refers to the same post-dose time as the verified sample (>=6 h, >=5 model half-lives unchanged). No automatic loading total; a separate utility splits a prescribed total 1/2, 1/4, 1/4 exactly or refuses.
- Phenytoin: two distinct same-product steady-state dose/trough pairs, total (albumin 35–55 g/L, stable CrCl, no hepatic disease) or measured free. No population fallback, no IV loading, no formulation conversion.
- Tacrolimus / cyclosporine: stable maintenance only, same exact formulation, verified C0, protocol-authorized target and change limit. No starting dose, interaction multipliers, conversions or C2 interpretation. Proportional arithmetic is not a label-endorsed titration rule.
- Paediatric arrest: restricted AHA 2025 educational core (epinephrine IV/IO 0.1 mg/mL, amiodarone OR lidocaine for VF/pVT, shock energies). No ET drugs, airway sizes, fluids, electrolytes or perfusing-rhythm pathways. Not for real emergencies.

## Legacy modules
Vancomycin, aminoglycosides, linezolid (indication required), fluconazole (fixed label-based regimens), anticoagulants and theophylline calculator keep conservative gates; their status per equation is in data/equations.json; interaction rules and their limits are in data/interactions.json (acute screen, stable renal function, no RRT, verified level timing, output withheld when a critical rule fails). They are NOT comprehensively validated; four `Math.round` calls remain unaudited for floating-point ties.

## What the tests prove — and do not
Engineering regression only: arithmetic, input blocking, rendering, navigation, mobile page overflow in Chromium. They do not prove clinical suitability, label equivalence for every product, interaction coverage, Safari/iOS behaviour, or that GitHub Actions passes in your repository.

## Before any real clinical use
Independent review by clinical pharmacists/specialists, local protocols and products, requirements traceability, usability/accessibility testing, and institutional/regulatory authorization.
