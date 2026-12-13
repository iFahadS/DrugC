# Theophylline test fixtures (30 synthetic cases; not shipped in the app)

Answers come from an independent exact-fraction solver (`tests/gen_reference.py`) and are reproduced by the browser JavaScript. Teaching answers for the stated simplified model — not clinical recommendations.

| ID | Case | Expected result |
|---|---|---|
| T01 | IV initiation, ideal-weight male | LD 440 mg; rate 35 mg/h |
| T02 | IV initiation, female | LD 325 mg; rate 26 mg/h |
| T03 | Obese male uses IBW | LD 410 mg; rate 33 mg/h |
| T04 | Underweight female uses actual weight | LD 265 mg; rate 21 mg/h |
| T05 | Smoker, theophylline IV | LD 365 mg; rate 47 mg/h |
| T06 | Heart failure | LD 325 mg; rate 13 mg/h |
| T07 | Cirrhosis | LD 410 mg; rate 16 mg/h |
| T08 | Heart failure and cirrhosis | LD 410 mg; rate 8 mg/h |
| T09 | Clearance-lowering drug | LD 440 mg; rate 21 mg/h |
| T10 | Enzyme inducer | LD 440 mg; rate 56 mg/h |
| T11 | Smoker plus inducer | LD 280 mg; rate 57 mg/h |
| T12 | Already on theophylline, level 6 | LD 175 mg; rate 35 mg/h |
| T13 | Already on drug, level above target | LD 0 mg; rate 35 mg/h |
| T14 | Already on aminophylline, level 9 | LD 40 mg; rate 31 mg/h |
| T15 | Loading exceeds 7 mg/kg cap | LD 655 mg (cap); rate 53 mg/h |
| T16 | Infusion exceeds 1 mg/kg/h cap | LD 685 mg (cap); rate 141 mg/h (cap) |
| T17 | Missing current level, prior exposure | Blocked: missing_current_level |
| T18 | Oral model, nonsmoker | Oral 350 mg q12h |
| T19 | Oral model, smoker exceeds 900 mg/day boundary | Oral 550 mg q12h (flag: daily boundary) |
| T20 | Oral model, heart failure q12h | Oral 100 mg q12h |
| T21 | Oral model, q8h interval | Oral 200 mg q8h |
| T22 | Oral adjustment, level 6 on 300 mg q12h | Adjusted 350 mg q12h |
| T23 | Oral adjustment hits 25% cap | Adjusted 350 mg q12h |
| T24 | Oral adjustment, level slightly high | Adjusted 350 mg q12h |
| T25 | Oral adjustment, level 15 to target 10 | Adjusted 400 mg q12h |
| T26 | IV adjustment hits 25% cap | Adjusted 37 mg/h |
| T27 | IV adjustment, decrease | Adjusted 29 mg/h |
| T28 | Level above automatic scope (18 mg/L) | Blocked: level_scope |
| T29 | Level not at steady state | Blocked: not_steady |
| T30 | Measured level of zero | Blocked: level_scope |
