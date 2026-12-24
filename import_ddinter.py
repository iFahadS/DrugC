#!/usr/bin/env python3
"""Build an optional NON-COMMERCIAL interaction layer from DDInter 2.0 CSV downloads.

DDInter data are CC BY-NC-SA 4.0 (https://ddinter2.scbdd.com/terms/): personal, non-commercial, scholarly use only,
with attribution and share-alike. The layer is therefore kept in a separate file and is never part of the commercial edition.

Usage:  python tools/import_ddinter.py ddinter_downloads_code_A.csv [more.csv ...] -o data/ddinter_layer.json
The CSV needs one column per drug name and one level column. Header names are matched case-insensitively
(drug_a / drug_b / level). The script stops with an explanation if they are not found.
"""
import csv, json, sys, argparse, re
from pathlib import Path

LEVEL = {'major': 'db-major', 'moderate': 'db-moderate', 'minor': 'db-minor'}
RANK = {'db-major': 3, 'db-moderate': 2, 'db-minor': 1, 'db-unclassified': 0}
LIC = 'ddinter-cc-by-nc-sa-4.0'


def norm_header(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def find_cols(fieldnames):
    m = {norm_header(f): f for f in fieldnames or []}
    a = next((m[k] for k in ('druga', 'drug1', 'druganame') if k in m), None)
    b = next((m[k] for k in ('drugb', 'drug2', 'drugbname') if k in m), None)
    lv = next((m[k] for k in ('level', 'severity', 'interactionlevel') if k in m), None)
    if not (a and b and lv):
        raise SystemExit('Cannot find drug/level columns. Headers seen: %s' % list(fieldnames or []))
    return a, b, lv


def clean(name):
    return re.sub(r'\s+', ' ', name.strip().lower())


def build_layer(rows_by_file):
    """rows_by_file: iterable of (filename, list-of-dict rows). Returns the layer dict."""
    best = {}
    for fname, rows in rows_by_file:
        for r in rows:
            a_col, b_col, l_col = r['__cols__']
            a, b = clean(r[a_col]), clean(r[b_col])
            if not a or not b or a == b:
                continue
            sev = LEVEL.get(clean(r[l_col]), 'db-unclassified')
            key = tuple(sorted((a, b)))
            if key not in best or RANK[sev] > RANK[best[key][0]]:
                best[key] = (sev, fname)
    rules = []
    for n, (key, (sev, fname)) in enumerate(sorted(best.items()), 1):
        lvl = sev[3:]
        rules.append({
            'id': 'ddi-%06d' % n, 'a': {'drug': key[0]}, 'b': {'drug': key[1]}, 'severity': sev, 'affects': 'both',
            'effect': 'This pair is recorded in the interaction database with level "%s". The database gives no label wording or size of effect.' % lvl,
            'management': 'Check the product labels or a licensed reference before acting; a database level is not a label instruction.',
            'evidence': 'database', 'license': LIC, 'source': 'https://ddinter2.scbdd.com/',
            'section': 'DDInter 2.0 download file %s' % fname, 'note': ''})
    return {
        'id': 'ddinter2', 'name': 'DDInter 2.0', 'license': 'CC BY-NC-SA 4.0',
        'attribution': 'Non-commercial use only; attribution and share-alike apply.', 'url': 'https://ddinter2.scbdd.com/terms/',
        'licenses': {LIC: {'name': 'DDInter 2.0 (CC BY-NC-SA 4.0)', 'commercial_use': False,
                           'note': 'Non-commercial only. Remove this layer before any commercial release.'}},
        'severities': {'db-major': 'database level: major', 'db-moderate': 'database level: moderate',
                       'db-minor': 'database level: minor', 'db-unclassified': 'database level: not classified'},
        'rules': rules}


def read_csv(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        rd = csv.DictReader(f)
        cols = find_cols(rd.fieldnames)
        rows = []
        for r in rd:
            r['__cols__'] = cols
            rows.append(r)
    return Path(path).name, rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('csv', nargs='+')
    ap.add_argument('-o', '--out', default='data/ddinter_layer.json')
    a = ap.parse_args(argv)
    layer = build_layer([read_csv(p) for p in a.csv])
    Path(a.out).write_text(json.dumps(layer, ensure_ascii=False, indent=1))
    print('wrote %s: %d pairs' % (a.out, len(layer['rules'])))


if __name__ == '__main__':
    main()
