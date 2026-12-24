#!/usr/bin/env python3
"""Produce a build of index.html for a chosen edition.

  python tools/make_edition.py educational -o dist/index.html [--layer data/ddinter_layer.json]
  python tools/make_edition.py commercial  -o dist/index.html

educational: keeps every rule; the optional non-commercial layer is embedded when given.
commercial : refuses a layer, keeps only rules whose license allows commercial use, and fails if any trace of a
             non-commercial data source remains in the output.
"""
import re, sys, json, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANNED = ['ddinter', 'cc by-nc', 'cc-by-nc', 'noncommercial', 'non-commercial use only']


def build(edition, layer_path=None, src=None):
    html = (src or (ROOT / 'index.html').read_text(encoding='utf-8'))
    if edition not in ('educational', 'commercial'):
        raise SystemExit('edition must be educational or commercial')
    html, n = re.subn(r"window\.APP_EDITION='[a-z]+';", "window.APP_EDITION='%s';" % edition, html, count=1)
    if n != 1:
        raise SystemExit('edition marker not found in index.html')
    html = re.sub(r'<script id="src-ext-layer"[^>]*>.*?</script>', '', html, flags=re.S)
    if layer_path:
        if edition == 'commercial':
            raise SystemExit('A non-commercial data layer cannot be added to the commercial edition.')
        layer = json.loads(Path(layer_path).read_text(encoding='utf-8'))
        tag = '<script id="src-ext-layer" type="application/json">' + json.dumps(layer, ensure_ascii=False, separators=(',', ':')) + '</script>'
        html = html.replace('<script id="src-edition">', tag + '<script id="src-edition">', 1)
    if edition == 'commercial':
        low = html.lower()
        hits = [b for b in BANNED if b in low]
        if hits:
            raise SystemExit('Commercial build still contains non-commercial markers: %s' % hits)
    return html


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('edition')
    ap.add_argument('--layer')
    ap.add_argument('-o', '--out', required=True)
    a = ap.parse_args(argv)
    html = build(a.edition, a.layer)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    print('wrote %s (%s edition, %d KB)' % (out, a.edition, len(html) // 1024))
    if a.edition == 'commercial':
        print('NOTE: the page still carries its educational/research wording. Do not remove it until the regulatory '
              'review (SFDA, app-store rules) is finished.')


if __name__ == '__main__':
    main()
