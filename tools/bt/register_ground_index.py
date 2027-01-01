#!/usr/bin/env python3
"""Index rows of EG-GROUND-AUDIT-1 and EG-GROUND-CORRECT-1 in GOVERNANCE/register_index.json (idempotent; DEC-RECON-REDFIX-1).

    python3 -I tools/bt/register_ground_index.py            writes the two rows, read from the entries' own register/*.md (the text is not changed)
    python3 -I tools/bt/register_ground_index.py --check    exit 1 if a row is missing or differs

The two entries were written as register/*.md by the ground lane (tools/bt/ground_audit.py, tools/bt/ground_correct.py) without a row in the index, so the gate's open-entry lookup (lib/datum_scan.py, the
register_open set read from register_index.json) did not know them and the terrain record that names them failed the procedural check (Q02.5). Nothing is added to the entries.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
ENTRIES = {'EG-GROUND-AUDIT-1': 'tools/bt/ground_audit.py', 'EG-GROUND-CORRECT-1': 'tools/bt/ground_correct.py'}
FIELD = {'Description': 'desc', 'Why literal 100% is not possible or blocked': 'why', 'Evidence searched': 'searched', 'Autonomous substitute applied': 'subst', 'Strongest evidence-based reconstruction': 'recon',
         'Competing values': 'competing', 'Product marking': 'marking', 'Visual and audio impact': 'impact', 'Owner decision requested': 'owner_q', 'Agent recommendation': 'rec'}
ORDER = ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status', 'source_file')


def row_of(eid):
    text = open(os.path.join(G, 'register', eid + '.md'), encoding='utf-8').read()
    r = {'id': eid, 'title': re.match(r'# %s: (.*)' % re.escape(eid), text).group(1)}
    cells = {}
    for m in re.finditer(r'^\| (.+?) \| (.*) \|$', text, re.M):
        cells[m.group(1)] = m.group(2)
    r['rids'] = [x.strip() for x in cells['Requirement IDs'].split(',')]
    r['cat'] = cells['Category']
    for k, v in FIELD.items():
        r[v] = cells[k]
    r['tier'] = cells['Confidence tier'].split(' ')[0]
    r['status'] = cells['Status'].split(' ')[0]
    r['source_file'] = ENTRIES[eid]
    return {k: r[k] for k in ORDER}


def main(argv):
    p = os.path.join(G, 'register_index.json')
    idx = json.load(open(p, encoding='utf-8'))
    new = list(idx)
    for eid in ENTRIES:
        r = row_of(eid)
        hit = [i for i, x in enumerate(new) if x.get('id') == eid]
        if hit:
            new[hit[0]] = r
        else:
            new.append(r)
    if '--check' in argv:
        print('register_ground_index: %s' % ('in step' if new == idx else 'OUT OF STEP'))
        return 0 if new == idx else 1
    if new != idx:
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(new, f, indent=1, ensure_ascii=False)
    print('register_ground_index: index %d rows' % len(new))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
