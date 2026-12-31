#!/usr/bin/env python3
"""DEC-RECON-Q02Q19-3 (idempotent): source keys on the values of conflicts_structured.json (Q02.7: "every conflict lists all its values with source keys").

    python3 -I tools/bt/conflicts/recon_value_sources.py --apply     writes `sources` (and `sources_basis`) on each value whose label prints no key
    python3 -I tools/bt/conflicts/recon_value_sources.py --check     exit 1 if the file differs from what --apply would write

A value of the PDF row prints its source keys in a closing parenthesis ("after midnight (SS1, W-D1)"); the values without one are the values the plan prints bare. The resolution file of the conflict
(GOVERNANCE/conflicts/resolutions/C-nnn.json) reads each value as a position whose `pdf_label` equals the label, and that position carries `support` entries (source, page, quote). Where it has
them, the value takes the sources of those entries (in the order they appear, no duplicate) and `sources_basis` names the position and its tier, so the key is read from the resolver's own evidence and
claims nothing more than the position does. Where the position has no support (the researcher searched the held texts and found none: the `failed_lookups` of the position), the value gets NO key: it
carries `sources: []` and `sources_basis` says that no source was found and where the failed lookups are. Nothing is invented; the label is never changed (the validators compare it to the PDF row
and the register); no value is added or dropped; the file keeps its line ending and `json.dump(indent=1)` layout (integrate_resolutions.py writes it the same way).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
PATH = os.path.join(G, 'conflicts_structured.json')
PRINTED_KEY = re.compile(r'\(([A-Za-z0-9][^()]*)\)\s*$')
DEC = 'DEC-RECON-Q02Q19-3'


def ws(s):
    return re.sub(r'\s+', ' ', str(s)).strip()


def positions_of(cid):
    p = os.path.join(G, 'conflicts', 'resolutions', cid + '.json')
    with open(p, encoding='utf-8') as f:
        return json.load(f)['positions']


def apply(doc):
    """returns (changed value count, [(conflict id, label) with no source found])"""
    n, none = 0, []
    for c in doc['conflicts']:
        pos = None
        for v in c['values']:
            if PRINTED_KEY.search(str(v.get('label') or '')):
                continue
            if pos is None:
                pos = positions_of(c['id'])
            mine = [p for p in pos if p.get('pdf_label') and ws(p['pdf_label']) == ws(v['label'])]
            srcs, basis = [], ''
            for p in mine:
                for s in p.get('support') or []:
                    if s['source'] not in srcs:
                        srcs.append(s['source'])
            if srcs:
                sup = [p for p in mine if p.get('support')]
                basis = 'the support entries of position%s %s of GOVERNANCE/conflicts/resolutions/%s.json (pdf_label equals this value; tier %s); the key is read from the resolver\'s own evidence' % (
                    's' if len(sup) > 1 else '', ', '.join(p['id'] for p in sup), c['id'], '/'.join(sorted({p['tier'] for p in sup})))
            else:
                fl = sum(len(p.get('failed_lookups') or []) for p in mine)
                basis = ('no source found: %s %s of GOVERNANCE/conflicts/resolutions/%s.json %s %d failed lookup(s) over the held non-lead texts and the plan\'s named hosts (outcomes not_found / not_read) and no support entry; '
                         'the value stays selectable and is carried at the tier its position states' % ('the positions' if len(mine) > 1 else 'the position', ', '.join(p['id'] for p in mine), c['id'], 'carry' if len(mine) > 1 else 'carries', fl))
                none.append((c['id'], v['label']))
            if v.get('sources') != srcs or v.get('sources_basis') != basis:
                v['sources'], v['sources_basis'] = srcs, basis
                n += 1
    return n, none


def main(argv):
    check = '--check' in argv
    if not check and '--apply' not in argv:
        print(__doc__)
        return 2
    raw = open(PATH, 'rb').read()
    crlf = b'\r\n' in raw[:400]
    doc = json.loads(raw.decode('utf-8'))
    n, none = apply(doc)
    text = json.dumps(doc, indent=1)
    if crlf:
        text = text.replace('\n', '\r\n')
    if text.encode('utf-8') == raw:
        print('nothing (up to date); %d value(s) have no source found' % len(none))
        return 0
    if check:
        print('stale: %d value(s) lack or differ in their source keys' % n)
        return 1
    with open(PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print('written: %d value(s); %d have no source found (failed lookups recorded in their resolution files)' % (n, len(none)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
