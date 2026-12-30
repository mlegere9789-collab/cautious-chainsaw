"""Cinema round 16, R16-2 (gate Q23.8): the register link of every open-gap member of kit/kit_specs.json.

A unit's `printed` block whose tier reads open (the PDF's own word: "open", "gap", "arms documented; dress open"), a reference row or scene record whose tier is a gap, gets `register`: the open register entries that hold
its gap. The link is read from the table itself, never guessed: a unit takes the entries of the PDF gap ids (G1..G21, kit_specs `pdf_open_items_G1_G21`) that list it (in `affected.units`) or one of its open items
(`affected.open_items`); the five Iron Brigade regiments carry open items with no gap id (OPEN-IB-*) and take EG-D16-KIT-IB; a reference row or scene record takes the entries of its own `gap_ids`. G4 (corps badges, the
Artillery Reserve badge) is held by EG-0042 (PDF open question 15) and EG-0015 (corps badge status per regiment). An open member whose gap id has no entry here raises: a new gap class needs its entry first.
The entries EG-D16-KIT-* are written by tools/bt/register_data16.py from the same table."""
import re

KIT_G = {'G1': ['EG-D16-KIT-G1'], 'G2': ['EG-D16-KIT-G2'], 'G4': ['EG-0042', 'EG-0015'], 'G5': ['EG-D16-KIT-G5'], 'G6': ['EG-D16-KIT-G6'], 'G7': ['EG-D16-KIT-G7'], 'G9': ['EG-D16-KIT-G9'], 'G10': ['EG-D16-KIT-G10'],
         'G11': ['EG-D16-KIT-G11'], 'G15': ['EG-D16-KIT-G15'], 'G16': ['EG-D16-KIT-G16']}
KIT_IB = 'EG-D16-KIT-IB'


def reads_open(tier):
    t = str(tier or '').lower()
    return t == 'gap' or t == 'open_gap' or bool(re.search(r'\bopen\b', t))


def _gids(gaps, uid, open_items):
    o2g, u2g = {}, {}
    for g in gaps:
        for o in g['affected'].get('open_items') or []:
            o2g.setdefault(o, set()).add(g['id'])
        for u in g['affected'].get('units') or []:
            u2g.setdefault(u, set()).add(g['id'])
    s = set(u2g.get(uid, ()))
    for o in open_items or []:
        s |= o2g.get(o, set())
    return s


def _entries(gids, what):
    out = []
    for g in sorted(gids, key=lambda x: int(x[1:])):
        if g not in KIT_G:
            raise SystemExit('kit_register: %s names gap %s and KIT_G has no register entry for it' % (what, g))
        for e in KIT_G[g]:
            if e not in out:
                out.append(e)
    return out


def link(kit_specs):
    gaps = kit_specs['pdf_open_items_G1_G21']
    for uid, u in kit_specs['units'].items():
        p = u.get('printed')
        if not isinstance(p, dict) or not reads_open(p.get('tier')):
            continue
        gs = _gids(gaps, uid, u.get('open'))
        if gs:
            p['register'] = _entries(gs, 'unit ' + uid)
        elif any(str(o).startswith('OPEN-IB-') for o in (u.get('open') or [])):
            p['register'] = [KIT_IB]
        else:
            raise SystemExit('kit_register: unit %s has an open printed block, no gap id and no Iron Brigade open item' % uid)
    for tbl in kit_specs['reference_tables'].values():
        for row in tbl if isinstance(tbl, list) else []:
            if isinstance(row, dict) and reads_open(row.get('tier')) and row.get('gap_ids'):
                row['register'] = _entries(set(row['gap_ids']), 'reference row ' + str(row.get('id')))
    for rec in kit_specs.get('scene_evidence_records') or []:
        if reads_open(rec.get('tier')) and rec.get('gap_ids'):
            rec['register'] = _entries(set(rec['gap_ids']), 'scene record ' + str(rec.get('id')))
    return kit_specs
