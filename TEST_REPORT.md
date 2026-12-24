# Test report — DrugC 7.11, 24 Dec 2026

Environment: Chromium (Playwright), Node. Engineering verification only; not clinical validation.

| Suite | File | Checks | Result |
|---|---|---:|---|
| Reference cases (independent exact solver) | tests/gen_reference.py | 30 | pass |
| Core arithmetic | tests/core.cjs | 1129 | pass |
| Browser UI | tests/browser.py | 62 | pass |
| Legacy drugs | tests/legacy.py | 97 | pass |
| Calculation details | tests/details.py | 25 | pass |
| Interaction rules and editions | tests/interactions.cjs | 397 | pass |
| Patient bar | tests/patientbar.py | 45 | pass |
| Palette, accessibility, copy | tests/phase2.py | 45 | pass |
| Plan-B tooling (importer, editions, openFDA drafting) | tests/tools.py | 17 | pass |
| Edition UI (educational vs commercial) | tests/editions_ui.py | 7 | pass |
| **Total** | | **1854** | **0 failures** |

## New in 7.11
- 93 more interaction checks: every drug named in the warfarin label table 7.2 (inhibitors, inducers) and the amiodarone label (digoxin, warfarin, simvastatin 20 mg limit) must produce an alert with the right direction and wording; amiodarone + warfarin, amiodarone + digoxin and fluconazole + warfarin must give exactly one alert (no duplicates).
- Edition tests: the educational build with a layer shows database levels with attribution and hides a database level when a label rule exists for the same pair; the commercial build ignores a layer, drops rules without a commercial-use license, contains no non-commercial marker, and passes the full 397-check interaction suite.
- Tooling tests: importer merges symmetric pairs and keeps the higher level, skips self-pairs, rejects unknown headers; make_edition refuses a layer for the commercial edition; openFDA draft parser marks every sentence as needing pharmacist review.

## Not tested
GitHub Actions in the owner's repository (the workflow now lists all suites); live openFDA calls (no internet in the test environment); the real DDInter CSV header names (importer stops with a message if they differ); Safari/iOS/Android; screen readers; legal and regulatory conclusions.
