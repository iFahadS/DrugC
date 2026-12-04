# Changelog

## 7.6-teaching — 2026-12-04
- Added 30 synthetic theophylline reference cases with independent solutions.
- Added worked-step teaching mode (practice and explore).
- Found and fixed a floating-point half-point rounding defect: an exact 55.5 mg/h rounded to 55 because the floating value was 55.49999999999999. Teaching core uses a 1e-9 guard and is tested against exact-fraction arithmetic (3000 random cases).
- The same unguarded `Math.floor(x+.5)` pattern exists in the 7.5 calculator and must be patched when this module is merged; not patched here because the 7.5 files were not available in this session.
- Added constants file separating label-supported values from model assumptions and prototype boundaries.

## Required release practice
Every change to a constant or formula needs: changelog entry, reference/review date, updated reference cases, and passing tests.
