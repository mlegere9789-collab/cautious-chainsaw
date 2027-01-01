#!/usr/bin/env python3
"""Register entry EG-RECON-Q14-4 of DEC-RECON-Q14-4 (idempotent): gun stretches whose nearest enemy lies inside the position uncertainty play with no round, range or target; the list is GOVERNANCE/gun_fire_unresolved.json (tools/bt/gun_unresolved.mjs).

    python3 -I tools/bt/register_recon_q14_4.py            writes register/EG-RECON-Q14-4.md, its search log and its row of register_index.json
    python3 -I tools/bt/register_recon_q14_4.py --check    exit 1 when any of the three differs from what this file gives (writes nothing)

No source text was searched for this entry: it records where a rule of the layer withholds a claim. The log lists the differential that was run in the product."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
DATE = '2027-01-01'
E1 = {
    'id': 'EG-RECON-Q14-4', 'title': 'A gun whose nearest enemy unit lies within the position uncertainty plays its fire with no round, range or target (74 pieces of 12 batteries in the default scenario, among them 13 pieces of Cabell\'s battalion that a 14 m shift of layout put inside the uncertainty); the stretch list is published, marked',
    'rids': ['R04', 'R10', 'R12'], 'cat': 'precision (positional uncertainty of the range basis)',
    'desc': 'Rule of the crowd driver (src/crowd/gun-slices.mjs, EG-GUN-04): the distance from a piece to the centre of the nearest enemy unit is used as a range only where it exceeds the combined 1-sigma position uncertainty of the two ends; inside it no round, no range, no target and no melee is claimed and the piece still fires (the record says the unit fired). The re-run of the downstream chain at commit 5c64ec32 (the 8th South Carolina entered at 215, and the peer-quartile ranges of 76 further reconstructed units re-computed) changed the widths of the Confederate units, the packing and separation of the layout moved the 7th New Jersey (Burling) by 14 m, and the distance of Cabell\'s pieces (1st North Carolina A 3 pieces, 1st Richmond Howitzers 4, Pulaski Georgia 4, Troup Georgia 2 of 4) to it fell from 98 m to 84 m against a combined sigma of 84 m: the 13 target-bearing fire plans they had (canister at the unit centre) are no longer emitted, so 46 Q14.2/Q14.3 items of the gate are no longer produced (Q14 default 790 items / PASS 733 to 764 / PASS 707, FAIL 7 unchanged).',
    'why': 'No source held prints the target or the range of these batteries for these minutes; the only range was the distance between two placed points, and the old 98 m lay 1.2 sigma from the boundary, so it was as unresolved in substance as the 84 m is by the rule: a claim that flips on a 14 m change of a procedural layout is not evidence. The rule of EG-GUN-04 (review of 18d9e829: XII Corps guns fired canister at "101 to 143 m", two point estimates 490 m and 125 m uncertain) stays; a target inside the uncertainty is not restored, and gates and thresholds are not touched.',
    'searched': DATE + ' No report text searched: the entry records where the layer\'s own rule withholds a claim. Differential run in the product (three builds of history/units.json: the committed file of 7f564bb8, the committed file of 5c64ec32, and each of the two halves of their difference); see register/search_logs/EG-RECON-Q14-4.json and DEC-RECON-Q14-4.',
    'subst': 'The product is unchanged: the pieces fire, with the cycle and stock of their type, without a round and a target. The list of every such stretch (battery, piece, window, nearest enemy, distance, sigma) is generated from the product by tools/bt/gun_unresolved.mjs into GOVERNANCE/gun_fire_unresolved.json (idempotent, --check), so the withheld claims are counted and named, not silent.',
    'recon': 'None added. A target is drawn only where the distance exceeds the uncertainty or a report prints the range (gun-fire-record.json windows); neither holds for these stretches.',
    'tier': 'plausible-procedural', 'competing': 'The nearest-centre target at 98 m (old layout) against none at 84 m (new layout): the same evidence, a layout change of 14 m; neither is a reading of a source.',
    'marking': 'This entry and the published list; EG-GUN-04 for the class. The fire plan of each piece carries its round basis text (FirePlan.roundBasis).',
    'impact': 'The pieces listed show the cycle of fire with no shell flight, round named or impact; the default scenario otherwise unchanged.',
    'owner_q': 'None as an owner act. Delegated decision DEC-RECON-Q14-4, reversible (delete the tool, the list, this entry and the test).',
    'rec': 'Accept. A report that prints the range or the target of Cabell\'s battalion on the afternoon of 2 July, or a placement source that narrows the position uncertainty of the batteries or of Burling\'s brigade below the distance, would restore the target on evidence.',
    'status': 'open',
}
LOG = [
    ('differential, history/units.json of 7f564bb8 against 5c64ec32', 'nearest enemy of cs-1c-mclaws-cabell-pulaskiga#gun301 at 2815212 s', 'found: us-3c-2d-burling-7nj, centre (-2918,3126) m, distance 98 m, sigma 84 m (7f564bb8); centre (-2927,3137) m, distance 84 m, sigma 84 m (5c64ec32); gun at (-2977,3203) in both', 'the gun does not move; the enemy centre does'),
    ('differential, only the 8th South Carolina entry taken from 5c64ec32', 'same', 'found: distance 98 m, target kept', 'the entry alone does not flip it'),
    ('differential, everything but the 8th South Carolina entry taken from 5c64ec32', 'same', 'found: distance 101 m, target kept', 'the 76 re-computed ranges alone do not flip it; the two together do (84 m): an interaction through the width of the units in the packing'),
]


def md(e):
    f = [('ID', e['id']), ('Requirement IDs', ', '.join(e['rids'])), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']),
         ('Evidence searched', e['searched']), ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']),
         ('Competing values', e['competing']), ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
         ('Owner decision requested', e['owner_q']), ('Agent recommendation', e['rec']), ('Status', e['status']), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n%s\n' % (e['id'], e['title'], '\n'.join('| %s | %s |' % kv for kv in f))


def outputs():
    log = json.dumps([{'source_id': a, 'locator': b, 'date_searched': DATE, 'result': c, 'note': d} for a, b, c, d in LOG], indent=1, ensure_ascii=False)
    p = os.path.join(G, 'register_index.json')
    idx = json.load(open(p, encoding='utf-8'))
    row = {k: E1[k] for k in ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')}
    row['source_file'] = 'tools/bt/register_recon_q14_4.py'
    at = [i for i, x in enumerate(idx) if x.get('id') == E1['id']]
    if at:
        idx[at[0]] = row
    else:
        q = [i for i, x in enumerate(idx) if x.get('id') == 'EG-RECON-Q14-3']
        idx.insert(q[0] if q else len(idx), row)
    return {os.path.join(REG, 'EG-RECON-Q14-4.md'): md(E1), os.path.join(REG, 'search_logs', 'EG-RECON-Q14-4.json'): log, p: json.dumps(idx, indent=1, ensure_ascii=False)}


def main(argv):
    out = outputs()
    if '--check' in argv:
        bad = [os.path.relpath(k, ROOT) for k, v in out.items() if not os.path.exists(k) or open(k, encoding='utf-8', newline='').read() != v]
        print('register EG-RECON-Q14-4 is in step' if not bad else 'would change: ' + ', '.join(bad))
        return 1 if bad else 0
    os.makedirs(os.path.join(REG, 'search_logs'), exist_ok=True)
    for k, v in out.items():
        with open(k, 'w', encoding='utf-8', newline='\n') as f:
            f.write(v)
    print('registered EG-RECON-Q14-4; index', len(json.loads(out[os.path.join(G, 'register_index.json')])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
