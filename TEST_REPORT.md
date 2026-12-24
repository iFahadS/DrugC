# Test report — DrugC 7.10 (phase 2), 24 Dec 2026

Environment: Chromium (Playwright) at 430 px and 900 px widths, Node. Engineering verification only; not clinical validation and not a substitute for review on real devices.

| Suite | File | Checks | Result |
|---|---|---:|---|
| Reference cases (independent exact solver) | tests/gen_reference.py | 30 | pass |
| Core arithmetic | tests/core.cjs | 1129 | pass |
| Browser UI | tests/browser.py | 62 | pass |
| Legacy drugs | tests/legacy.py | 97 | pass |
| Calculation details | tests/details.py | 25 | pass |
| Interaction rules | tests/interactions.cjs | 304 | pass |
| Patient bar | tests/patientbar.py | 45 | pass |
| Palette, accessibility, copy | tests/phase2.py | 45 | pass |
| Total | | 1737 | 0 failures |

## Phase 2 checks (45)
- Palette (17): Ctrl+K opens and focuses the box; page inert while open; dialog/combobox/listbox roles; Esc closes and returns focus; "vanc" ranks Vancomycin first; Enter opens it; "aminoglycoside" lists three drugs; toggle; "warfarin" opens anticoagulants; arrows move and wrap; Tab trapped; no-match message and harmless Enter; Clear patient; Go to patient bar; add a drug to the interaction list; search button; backdrop closes.
- Accessibility audit (10): all 227 form controls named; all buttons named; no duplicate ids; no positive tabindex; rel=noopener; ARIA references resolve; language, title, one h1, one main; at least 10 live regions; skip link first and working; search button reachable by keyboard; visible focus ring; keyboard toggle of the patient bar.
- Contrast (4): every sampled text colour meets 4.5:1 in light and dark themes (15 samples each); input border meets 3:1 in both.
- Copy buttons (6): one Copy button per step; Copy all; numbered steps; clipboard equals the step text; "Copied" feedback; numbered lines for Copy all.
- No uncaught JavaScript errors.

## Defects found and fixed in this phase
1. Warning text (amber) had 3.92:1 contrast on white; darkened to meet 4.5:1.
2. 69 form controls had no programmatic name; names added.
3. Input borders were too faint (1.4:1); darkened to 3.5:1 or better.
4. The new test suite was run against a deliberately broken copy (old amber colour, no `main`, unnamed search box): it failed 3 checks, so it detects these regressions.

## Not tested
- GitHub Actions in the owner's repository; Safari, iOS and Android; screen readers (NVDA, VoiceOver, TalkBack); axe-core (not available offline, so equivalent checks were written by hand); print layout.
