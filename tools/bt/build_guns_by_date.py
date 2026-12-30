#!/usr/bin/env python3
"""Build docs/battle-theatre/kit/guns_by_date.json: the per-date gun schedule of every battery (or artillery battalion) whose documented count is not one number for the whole battle.

    python3 -I tools/bt/build_guns_by_date.py            write the table
    python3 -I tools/bt/build_guns_by_date.py --check    exit 1 when the table on disk differs from what kit/verified_batteries.json gives

Decision DEC-DELEG-K (2026-12-04, delegated, reversible): Q14.5 "guns by date" is taken as option (b): a battery whose documented count changes by date is carried as a schedule of its documented
lines (date, state, total, tier, citation), never averaged and never collapsed to one number; a battery whose lines conflict (status `conflict`) is carried with every line, selectable, and NO default.
A row enters when its lines show a state other than present/engaged (lost, disabled, detached), more than one total among its present/engaged lines, or status conflict.  Nothing is written that the
verified table does not hold: each entry is a copy of one documented line with its evidence ids.  The layer, the world builder and the Q14.5 comparison read this table in the follow-up feature
(horde/STATE.md, "next features"); until then the gate item stays FAIL (the gate is not lowered)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'kit'))
SRC = os.path.join(KIT, 'verified_batteries.json')
DST = os.path.join(KIT, 'guns_by_date.json')
FIRING = ('present', 'engaged')


def entry(g):
    return dict({'as_of': g.get('as_of'), 'state': g.get('state'), 'scope': g.get('scope'), 'total': g.get('total'), 'tier': g.get('tier'),
                 'evidence_ids': list(g.get('evidence_ids') or []), 'cite': g.get('cite')},
                **({'shared_with': list(g['shared_with'])} if g.get('shared_with') else {}),
                **{k: True for k in ('outside_scene', 'part_of_total') if g.get(k)})        # DEC-RECON-Q14-2: a line placed outside the scene's dates, or printed as a part of another figure, keeps its flag        # a line of a consolidated entry (Ricketts' F and G) is the entry's figure, not the unit's own


def varies(row):
    lines = [g for g in (row.get('guns') or []) if g.get('total') is not None and not g.get('outside_scene') and not g.get('part_of_total')]
    totals = {g['total'] for g in lines if g.get('state') in FIRING}
    other = any(g.get('state') not in FIRING for g in lines)
    return row.get('status') == 'conflict' or len(totals) > 1 or other


def build():
    v = json.load(open(SRC, encoding='utf-8'))
    out = {}
    for table in ('batteries', 'formations'):
        for bid, row in sorted((v.get(table) or {}).items()):
            if row.get('level') in ('artillery_group', 'artillery_brigade'):
                continue                                                     # a total of batteries, not a battery (EG-0973)
            if not varies(row):
                continue
            ents = [entry(g) for g in row.get('guns') or []]
            ents.sort(key=lambda e: (str(e['as_of']), str(e['state']), e['total'] if e['total'] is not None else -1))
            conflict = row.get('status') == 'conflict'
            out[bid] = {'name': row.get('name'), 'army': row.get('army'), 'level': row.get('level'), 'table': table, 'status': row.get('status'),
                        'selectable_lines': conflict, 'default': None if conflict else 'schedule',
                        'firing_totals': sorted({e['total'] for e in ents if e['state'] in FIRING and e['total'] is not None}), 'lines': ents}
    return {'schema': 'guns-by-date-1',
            '_doc': 'Per-date gun schedule of the batteries whose documented count is not one number for the whole battle (tools/bt/build_guns_by_date.py, DEC-DELEG-K). Each line is a copy of one documented line of '
                    'kit/verified_batteries.json with its evidence ids; nothing is averaged. default "schedule": the documented lines in time order are the count by date; default null: the sources conflict, '
                    'every line stays selectable and no default is chosen.',
            'source': 'kit/verified_batteries.json', 'rows': len(out), 'batteries': out}


def text():
    return json.dumps(build(), indent=1, ensure_ascii=False) + '\n'


def main(argv):
    t = text()
    if '--check' in argv:
        have = open(DST, encoding='utf-8', newline='').read() if os.path.exists(DST) else None
        if have != t:
            print('DIFF %s differs from what kit/verified_batteries.json gives' % os.path.relpath(DST))
            return 1
        print('build_guns_by_date --check: in step (%d rows)' % json.loads(t)['rows'])
        return 0
    with open(DST, 'w', encoding='utf-8', newline='') as f:
        f.write(t)
    print('wrote %s (%d rows)' % (os.path.relpath(DST), json.loads(t)['rows']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
