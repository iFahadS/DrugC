# Commercial plan B (7.11)

Status: the app is **educational** (owner decision, 24 Dec 2026). This file keeps the commercial route open so that no rework is needed if that changes. It is a technical and planning note, not legal advice.

## 1. Two editions from one code base
| | Educational (default) | Commercial |
|---|---|---|
| Label-based rules (FDA labels, paraphrased) | yes (138) | yes (138) |
| Non-commercial database layer (DDInter) | optional, never bundled | impossible: the build refuses it and the engine ignores it |
| Rules without a commercial-use license | shown | removed automatically |
| Build | `python tools/make_edition.py educational -o dist/index.html [--layer data/ddinter_layer.json]` | `python tools/make_edition.py commercial -o dist/index.html` |

The commercial build fails if any non-commercial marker remains in the output, and `tests/tools.py` runs the whole interaction suite (397 checks) against both builds.

## 2. Data sources and what each allows
| Source | License / terms | Commercial use |
|---|---|---|
| FDA drug labels, our paraphrased rules (`license: fda-label`) | public documents; openFDA data is CC0 | yes (we restate facts in our own words and link each label; label text is written by manufacturers, so do not paste it wholesale) |
| openFDA label API (`drug_interactions` field) | CC0 | yes |
| DDInter 2.0 | CC BY-NC-SA 4.0: personal, non-commercial, scholarly use; attribution and share-alike | no |
| DrugBank | free only for non-commercial research and teaching; commercial use needs a paid license through their sales team (price not published) | only with a paid license |
| RxNav drug-interaction API | discontinued on 2 January 2024 | not available |

## 3. Plan B: grow the commercial-safe database ourselves
1. Pick a drug, then run `python tools/draft_from_openfda.py <generic name> -o drafts/<name>.json` (needs internet). It lists candidate sentences from the label's drug-interaction section, all marked `needs-pharmacist-review`.
2. A pharmacist reads the label, writes each interaction in their own words as a rule in `data/interactions.json` with `license: fda-label`, the section number and the label URL, and the same rule goes into the embedded copy in `index.html`.
3. Add the drug names listed in the label tables to `tests/interactions.cjs` as a label snapshot, so a missing name fails the build (this is how 9 gaps were found in 7.9/7.11).
4. Priority drugs not yet covered: clarithromycin and other macrolides, rifampin and rifabutin as the object drug, carbamazepine, valproate, lithium, QT-prolonging drugs, statins, antiretrovirals, antiepileptics, immunosuppressants other than tacrolimus and cyclosporine.
5. If wider coverage is needed faster than we can write it: license a commercial interaction database. DrugBank is one option (sales contact required); other vendors were not evaluated.

## 4. Before charging anyone (outside the code)
- **Regulation (Saudi Arabia):** SFDA treats software as a medical device when its intended use meets the device definition; mobile health apps that meet the SaMD definition are regulated as SaMD and need marketing authorization. Decide the intended use, then ask SFDA whether this tool falls under it.
- **Apple App Store:** guideline 1.4.2 requires drug-dose calculators to come from a manufacturer, hospital, university, insurer, pharmacy or other approved entity, or to have FDA (or counterpart) approval; 1.4.1 requires disclosed methodology and a reminder to consult a doctor.
- **Clinical validation:** independent review by a clinical pharmacist, documented in `VERIFICATION.md`; the equation register still has assumptions and open items.
- **Legal:** terms of use, liability and insurance, privacy policy, and the company or institution that will own the product.
- **Wording:** the app still says educational/research. Remove that only after the regulatory decision, not when switching edition.

## 5. Release checklist (commercial)
1. `python tools/make_edition.py commercial -o dist/index.html` succeeds.
2. All suites pass on `dist/index.html` (copy the tests beside it or point `INDEX_PATH` to it for `tests/interactions.cjs`).
3. No `ddinter` text anywhere in `dist/` (the build script enforces this for the page).
4. Regulatory and store requirements above are met and documented.
5. A named clinical pharmacist signs off the rule set and the equation register.
