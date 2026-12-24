#!/usr/bin/env python3
"""Draft interaction candidates from the openFDA drug-label endpoint (CC0 data) for pharmacist review.

  python tools/draft_from_openfda.py digoxin -o drafts/digoxin.json     (needs internet)

The output is NOT a rule file. Each sentence is a candidate that a pharmacist must read against the label, write in
their own words, and turn into a rule in data/interactions.json with a section number and a source link.
"""
import json, re, sys, argparse, urllib.parse, urllib.request
from pathlib import Path

API = 'https://api.fda.gov/drug/label.json'


def parse_label(payload):
    out = []
    for res in payload.get('results', []):
        names = (res.get('openfda') or {}).get('generic_name') or []
        text = ' '.join(res.get('drug_interactions') or [])
        sents = [s.strip() for s in re.split(r'(?<=[.;])\s+(?=[A-Z0-9])', re.sub(r'\s+', ' ', text)) if len(s.strip()) > 25]
        out.append({'generic_name': names, 'set_id': res.get('set_id'), 'effective_time': res.get('effective_time'),
                    'candidates': [{'sentence': s, 'status': 'needs-pharmacist-review'} for s in sents]})
    return out


def fetch(drug, limit=1):
    q = urllib.parse.urlencode({'search': 'openfda.generic_name:"%s"' % drug, 'limit': limit})
    with urllib.request.urlopen(API + '?' + q, timeout=30) as r:
        return json.load(r)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('drug')
    ap.add_argument('-o', '--out')
    a = ap.parse_args(argv)
    data = parse_label(fetch(a.drug))
    text = json.dumps(data, indent=1, ensure_ascii=False)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text)
    else:
        print(text)


if __name__ == '__main__':
    main()
