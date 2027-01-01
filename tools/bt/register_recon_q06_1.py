#!/usr/bin/env python3
"""Register entry EG-RECON-Q06-1 of DEC-RECON-Q06-1 (idempotent): the facing of a group of units at its place, and so the lay-out of its pack and the separation of the groups that cross it, is read from the roads of the STARTING views of the road conflicts, whichever reading a scenario chooses.

    python3 -I tools/bt/register_recon_q06_1.py            writes register/EG-RECON-Q06-1.md, its search log and its row of register_index.json
    python3 -I tools/bt/register_recon_q06_1.py --check    exit 1 when any of the three differs from what this file gives (writes nothing)

No source text was searched for this entry: the rule concerns a tuning choice of the layer (how a group that stands at a place is turned), not a historical fact. The log lists what was read in the repository's own data."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
DATE = '2027-01-01'
E1 = {
    'id': 'EG-RECON-Q06-1', 'title': 'The facing of a group at its place does not follow the road a scenario chooses (the cavalry at the East Cavalry Field, four batteries of the First Virginia Artillery, one battery of the Eleventh Corps); a procedural facing, marked',
    'rids': ['R04', 'R10', 'R16'], 'cat': 'evidence missing (reconstructed)',
    'desc': 'Where several units stand at one place (a ledger stop of the layer), the layer turns the group by the bearing from where the first unit of the group leaves its road to the place, and packs the units on that facing; the separation rule then moves whole groups that cross. Under a road conflict (CF-ROAD-STUART-FLEE, CF-ROAD-2C-RESERVE, CF-ROAD-11C-ARTY and the others) the first unit of the group came by another road, so the group turned, the pack changed and the separation moved the group by another vector: the fighting position of every unit of the group differed from its position on the starting views (gate Q06.1: the last leg of the chain ended 279 to 365 m from the fighting position for the ten units of the East Cavalry Field (65 to 156 scenario classes each), 4 to 46 m for the four batteries of the First Virginia Artillery, 10 m for one battery of the Eleventh Corps).',
    'why': 'The reports give the road or the direction by which a unit came and the place where it stood; none of the sources held for these units prints the compass facing of a regiment or battery at its place, so the facing is a tuning choice of the layer in every reading (the start views included). It cannot be documented; it can be made independent of a choice that the scenario makes about something else. The repository carries one documented facing for the neighbouring group (Stuart\'s words for the horse artillery, RC-HORSEART-1, fixed at 225 degrees by the builder for the same reason).',
    'searched': DATE + ' No report text searched: the entry records a rule of the layer. Read in the repository: data/placement.json PO-61 (East Cavalry Field, 3 July 11:00, inferred, no facing field); data/reconstructions.json RC-HORSEART-1 (heading_deg 225 with its basis, fixed so that the slot does not depend on the road); src/history/placement.mjs planTracks (the facing is the bearing from the first unit\'s road to the place). See register/search_logs/EG-RECON-Q06-1.json.',
    'subst': 'src/history/placement.mjs planTracks takes `headingPlans` (the plans of the starting views); the group facing of ledger places and of day positions is read from the road line of the first unit of the group that has one in those plans. real.mjs passes them when it plans a scenario with chosen readings. On the starting views nothing changes (the same plans are read).',
    'recon': 'The facing of a group at its place is the bearing from the road of the starting view to the place, for every reading of every road conflict. The road, the entry and the route of the unit still follow the chosen reading; only the turn of the group at its place does not.',
    'tier': 'plausible-procedural', 'competing': 'The facing that a scenario\'s own road would give (carried until now, and the cause of the moved positions): not drawn any more; a unit whose road is the choice is drawn marching in by that road and standing where it stands on the starting views.',
    'marking': 'The card of each stop keeps its tier and the note of its place; the road conflict card keeps the label "Default chosen under delegated authority, reversible by the owner". This entry is named in DEC-RECON-Q06-1.',
    'impact': 'Under the non-default readings of the road conflicts no unit stands elsewhere than on the starting views (the fighting positions are equal in every combination of readings tested); the default scenarios are unchanged (same plans).',
    'owner_q': 'None as an owner act. Delegated decision DEC-RECON-Q06-1, reversible: delete the `headingPlans` argument of planTracks and its use in real.mjs plansFor.',
    'rec': 'Accept. A report or map that prints the facing of the cavalry at the East Cavalry Field (Gregg, Custer, Hampton, Chambliss, Fitz Lee) would replace the procedural facing at that place.',
    'status': 'open',
}
LOG = [
    ('data/placement.json PO-61', 'East Cavalry Field, 3 July 11:00, units cs-cav-flee-chambliss', 'found: tier inferred, no facing, no heading field', 'the facing of the group at this place is not held as a value'),
    ('data/reconstructions.json RC-HORSEART-1', 'a facing fixed against the road', 'found: heading_deg 225, heading_basis says it is fixed so that the slot does not depend on the road the unit came by', 'the precedent of this entry for the same ground'),
    ('src/history/placement.mjs planTracks', 'how a group is turned at its place', 'found: the bearing from the point of the first unit\'s road nearest to the place (`from`) to the place; `face_to` and a reconstructed `heading_deg` override it', 'the source of the scenario dependence of the slot'),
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
    row['source_file'] = 'tools/bt/register_recon_q06_1.py'
    at = [i for i, x in enumerate(idx) if x.get('id') == E1['id']]
    if at:
        idx[at[0]] = row
    else:
        q = [i for i, x in enumerate(idx) if x.get('id') == 'EG-RECON-Q14-3']
        idx.insert(q[0] if q else len(idx), row)
    return {os.path.join(REG, 'EG-RECON-Q06-1.md'): md(E1), os.path.join(REG, 'search_logs', 'EG-RECON-Q06-1.json'): log, p: json.dumps(idx, indent=1, ensure_ascii=False)}


def main(argv):
    out = outputs()
    if '--check' in argv:
        bad = [os.path.relpath(k, ROOT) for k, v in out.items() if not os.path.exists(k) or open(k, encoding='utf-8', newline='').read() != v]
        print('register EG-RECON-Q06-1 is in step' if not bad else 'would change: ' + ', '.join(bad))
        return 1 if bad else 0
    os.makedirs(os.path.join(REG, 'search_logs'), exist_ok=True)
    for k, v in out.items():
        with open(k, 'w', encoding='utf-8', newline='\n') as f:
            f.write(v)
    print('registered EG-RECON-Q06-1; index', len(json.loads(out[os.path.join(G, 'register_index.json')])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
