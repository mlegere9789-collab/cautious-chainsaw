#!/usr/bin/env python3
"""The integrator step of the roster (DEC-RECON-ROSTER-1): units that the Official Records tables print and the roster lacked, merged into the order-of-battle tree.

    python3 -I tools/bt/roster_merge.py            writes docs/battle-theatre/history/undrawn/roster-additions.json (idempotent; no clock)
    python3 -I tools/bt/roster_merge.py --check    exit 1 when the file on disk is not what the group files and kit-links.json give

Input: history/undrawn/kit-links.json (which kit record is which roster unit, written by history/undrawn/tools/write_roster_groups.py) and the `unit` records of the group files that carry each unit
(checked by history/undrawn/tools/check_undrawn.py). Nothing is merged that a group file does not carry: a link whose unit record is missing, is not tier documented or inferred, or whose
`unit.parent`, `name`, `level` or `arm` differ from the link, stops the merge (exit 1). A link marked `reconstruction` (a kit record that is no unit) is carried by a gap record, not a unit record.

`tools/bt/build_arrivals.py` reads the file written here and adds each unit to the tree (`source` UNDRAWN-ROSTER, so that check_undrawn.py still sees them as additions of the group files, not as
roster units that an `add` record would collide with). A merged unit arrives with the gate of its formation and by a march, never earlier (no gate of its own is written here): `arrivals.json`
is not edited by this step.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
UND = os.path.join(ROOT, 'docs', 'battle-theatre', 'history', 'undrawn')
OUT = os.path.join(UND, 'roster-additions.json')
TIERS_OK = ('documented', 'inferred')
STATUS_OK = ('on_field', 'partly_on_field', 'never_on_field', 'never_main_field')


def load_rows(group):
    p = os.path.join(UND, group + '.jsonl')
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


def build():
    links = json.load(open(os.path.join(UND, 'kit-links.json'), encoding='utf-8'))['links']
    cache, rows, problems = {}, [], []
    seen = set()
    for lk in sorted(links, key=lambda x: (x['roster'], x['kit'])):
        rid = lk['roster']
        if rid in seen:
            continue
        seen.add(rid)
        g = lk['group']
        if g not in cache:
            cache[g] = {r['claim_id']: r for r in load_rows(g)}
        recs = [cache[g].get(c) for c in lk['claims']]
        if not all(recs):
            problems.append('%s: a claim of the link is not in %s.jsonl' % (rid, g))
            continue
        if lk.get('reconstruction'):
            ok = all(r['kind'] == 'gap' and r['tier'] == 'open gap' for r in recs)
            tier, cite = 'plausible-procedural', None
            if not ok:
                problems.append('%s: a reconstruction is carried by a gap record' % rid)
            statement = recs[0]['statement']
        else:
            us = [r for r in recs if r['kind'] == 'unit' and r['unit_id'] == rid and r['unit']['action'] == 'add']
            if len(us) != 1:
                problems.append('%s: %d unit records of action add among its claims' % (rid, len(us)))
                continue
            r = us[0]
            u = r['unit']
            if r['tier'] not in TIERS_OK:
                problems.append('%s: tier %s' % (rid, r['tier']))
            for k_a, k_b in (('parent', 'parent'), ('name', 'roster_name'), ('level', 'level'), ('arm', 'arm')):
                if u[k_a] != lk[k_b]:
                    problems.append('%s: %s %r in the record, %r in the link' % (rid, k_a, u[k_a], lk[k_b]))
            if u.get('status', 'on_field') != lk['status'] or lk['status'] not in STATUS_OK:
                problems.append('%s: status' % rid)
            tier, statement = r['tier'], r['statement']
            s = r.get('source') or {}
            cite = s.get('cite')
        army = 'CS' if rid.startswith('cs-') else 'US'
        notes = []
        if lk.get('reconstruction'):
            notes.append('RECONSTRUCTED, not documented: a placeholder for a kit record that names no unit; it is not drawn (register EG-RECON-ROSTER-1). ' + lk['basis'])
        else:
            notes.append('added by the roster merge (DEC-RECON-ROSTER-1) from %s of history/undrawn/%s.jsonl, tier %s: %s' % (', '.join(lk['claims']), g, tier, statement))
            if cite:
                notes.append('source: ' + cite)
        notes.append('designation in the unit record: %s' % lk['roster_name'])
        notes.append('kit record %s: %s' % (lk['kit'], lk['basis']))
        rows.append({'id': rid, 'army': army, 'level': lk['level'], 'arm': lk['arm'], 'parent': lk['parent'], 'name_printed': lk['kit_name'], 'name': lk['kit_name'], 'commanders_printed': [], 'status': lk['status'],
                     'source': 'UNDRAWN-ROSTER', 'flags': ['roster_addition'] + (['reconstructed_roster_unit'] if lk.get('reconstruction') else []), 'notes': notes, 'tier': tier, 'kit': sorted({x['kit'] for x in links if x['roster'] == rid}),
                     'group': g, 'claims': lk['claims']})
    # DEC-RECON-ROSTER-2: `added` = unit records of action add that are no kit record; the roster carries each with a row of the verified table that is a MARKED RECONSTRUCTION (tools/bt/kit_verified.py reads the flag `reconstructed_roster_row`)
    doc_links = json.load(open(os.path.join(UND, 'kit-links.json'), encoding='utf-8'))
    for ad in sorted(doc_links.get('added', []), key=lambda x: x['roster']):
        rid, g = ad['roster'], ad['group']
        if rid in seen:
            problems.append('%s: an added unit is also a link' % rid)
            continue
        seen.add(rid)
        if g not in cache:
            cache[g] = {r['claim_id']: r for r in load_rows(g)}
        recs = [cache[g].get(c) for c in ad['claims']]
        us = [r for r in recs if r] and [r for r in recs if r and r['kind'] == 'unit' and r['unit_id'] == rid and r['unit']['action'] == 'add']
        if len(us) != 1 or not all(recs):
            problems.append('%s: %d unit records of action add among its claims' % (rid, len(us)))
            continue
        r = us[0]
        u = r['unit']
        if r['tier'] not in TIERS_OK:
            problems.append('%s: tier %s' % (rid, r['tier']))
        for k_a, k_b in (('parent', 'parent'), ('name', 'roster_name'), ('level', 'level'), ('arm', 'arm')):
            if u[k_a] != ad[k_b]:
                problems.append('%s: %s %r in the record, %r in the entry' % (rid, k_a, u[k_a], ad[k_b]))
        if u.get('status', 'on_field') != ad['status'] or ad['status'] not in STATUS_OK:
            problems.append('%s: status' % rid)
        cite = (r.get('source') or {}).get('cite')
        notes = ['added by the roster merge (DEC-RECON-ROSTER-2) from %s of history/undrawn/%s.jsonl, tier %s: %s' % (', '.join(ad['claims']), g, r['tier'], r['statement'])]
        if cite:
            notes.append('source: ' + cite)
        notes.append('designation in the unit record: %s' % ad['roster_name'])
        notes.append('no kit record names this unit: its row of the verified table is a RECONSTRUCTED row, not documented (register %s): the unit is documented by the unit record above and no evidence line of the kit pass reads its commander, strength, arms or dress' % ad['register'])
        rows.append({'id': rid, 'army': 'CS' if rid.startswith('cs-') else 'US', 'level': ad['level'], 'arm': ad['arm'] if ad['arm'] in ('infantry', 'cavalry', 'artillery') else None,      # a headquarters or staff unit has no arm (as us-aop-hq has none): the table and the layer agree
                      'parent': ad['parent'], 'name_printed': ad['roster_name'], 'name': ad['roster_name'], 'commanders_printed': [], 'status': ad['status'],
                     'source': 'UNDRAWN-ROSTER', 'flags': ['roster_addition', 'reconstructed_roster_row'], 'notes': notes, 'tier': r['tier'], 'kit': [], 'group': g, 'claims': ad['claims']})
    if problems:
        sys.stderr.write('roster_merge: %d problem(s):\n  %s\n' % (len(problems), '\n  '.join(problems)))
        raise SystemExit(1)
    return {'_doc': 'Units of the Official Records organization tables that the roster lacked, merged into the order-of-battle tree by tools/bt/build_arrivals.py (DEC-RECON-ROSTER-1). Written by tools/bt/roster_merge.py from history/undrawn/kit-links.json and the unit records of the group files; never edited by hand. name and name_printed are the name the kit evidence plan holds for the record (the evidence lines and the gap searches were judged under it); the designation that the unit record of the group file gives is in the notes of the unit. status: never_main_field and never_on_field units are not drawn. tier: the tier of the unit record (documented, inferred) or plausible-procedural for a placeholder (RECONSTRUCTED, not documented).',
            'count': len(rows), 'units': rows}


def text(doc):
    return json.dumps(doc, ensure_ascii=False, indent=1) + '\n'


def main(argv):
    doc = build()
    s = text(doc)
    if '--check' in argv:
        cur = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        if cur != s:
            sys.stderr.write('roster_merge --check: %s is stale\n' % os.path.relpath(OUT, ROOT))
            return 1
        print('roster_merge --check: %d units, up to date' % doc['count'])
        return 0
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    print('roster_merge: %d units -> %s' % (doc['count'], os.path.relpath(OUT, ROOT)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
