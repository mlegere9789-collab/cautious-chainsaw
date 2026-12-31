#!/usr/bin/env python3
"""Register entry EG-RECON-Q14-3 of DEC-RECON-Q14-3 (idempotent): the sum-of-members reading of the I Corps artillery total (tools/bt/recon_q14_guns.py, rule RQ-GUN-GROUPSUM), and what stays open of Q14.

    python3 -I tools/bt/register_recon_q14_3.py            writes register/EG-RECON-Q14-3.md, its search log and its row of register_index.json
    python3 -I tools/bt/register_recon_q14_3.py --check    exit 1 when any of the three differs from what this file gives (writes nothing)

The search log lists passages read in the held OCR text of the Official Records vol. 27 part 1 (tmp/library/or27) on 2026-12-31; a count of mentions is a lead, a printed passage that the log quotes is read."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
DATE = '2026-12-31'
E1 = {
    'id': 'EG-RECON-Q14-3', 'title': 'I Corps artillery total read as the sum of its five battalions; the Q14 items that stay open (4th US G, 2nd Maine B, Q14.7 state 11, G-04, G-08, army totals, Spencer rate)',
    'rids': ['R04', 'R12'], 'cat': 'evidence missing (reconstructed)',
    'desc': 'Gate Q14.5 compared the one printed total of the group "I Corps artillery" (83 guns, the undated table "after Gettysburg", OR27-2 p. 355-356) with the guns the layer draws at the group (none: the roster draws the guns at the five battalions). The held table prints the five battalions apart (Alexander 22, Washington Artillery 10, Cabell 15, Dearing 18, Henry 18) and 22 + 10 + 15 + 18 + 18 = 83: the group figure restates its members. Rule RQ-GUN-GROUPSUM flags the line `sum_of_members`, keeps it, and leaves it out of the dates compared; the row is a visible gap (gate: BLOCKED-INPUT), not a count of a unit of its own. Drawing the 83 at the group would draw the same guns twice.',
    'why': 'Not closed, stated: (a) 4th US G (six, Osborn OR27-1 p. 747, the morning of 1 July; four, Hunt OR27-1 p. 230, about 11 a.m.) and 2nd Maine B (six at 10.15 a.m. on 1 July, three dismounted on 1 July, three or four on 2 July: Hunt p. 229, 231, 233, Osborn p. 749) are source conflicts of the guns present. The layer draws no count for them and the gate has no pass for a carried conflict. Reading each pair as one range of the day and drawing the top is a default view of conflicting sources (the standing instructions, Law cl. 6): it was built and measured (Q14 FAIL 10 to 7 with it) and is STAGED, not applied (the staged patch folder q14-staging/dayspan); two tests state that the layer holds no default. (b) Q14.7 state 11 (prolonge retire): the held record has the dated event (GE-9MA-RETIRE: OR27-1 p. 882 "Captain Bigelow retired by prolonge, firing canister" and p. 886 "prolonges were fixed", about 17.45 on 2 July), but the layer places the 9th Massachusetts battery on its approach road and plays no serving stretch for it, so no piece plays the state; moving the battery to its documented place is a placement change (Q06, keyed files). (c) G-04 (Latimer 16 drawn against about 20 printed), G-08 (Parker: no count printed in the held texts), the two army totals (230 and 310 drawn against 281-282 and 366-372 printed) and CONF-SPENCER-RATE (no held text prints a rate) follow missing counts and sources and are not touched.',
    'searched': DATE + ' Held text read: OR27-1 vol. 27 part 1 OCR (tmp/library/or27/cu31924077699761_djvu.txt): the passages that print "prolonge" (four of the artillery reports, quoted in the log), Osborn p. 747, Hunt p. 229-233; verified_batteries.json rows of the five battalions. See register/search_logs/EG-RECON-Q14-3.json.',
    'subst': 'The group row of the verified table carries `reconstructions` {id EG-RECON-Q14-3, rule RQ-GUN-GROUPSUM, tier inferred, statement beginning "RECONSTRUCTED, not documented"} with the member ids and their printed figures; its line is flagged `sum_of_members`; the five battalions keep their own lines and are drawn as before.',
    'recon': 'Rule RQ-GUN-GROUPSUM (tools/bt/recon_q14_guns.py, deterministic, run after kit_verified.py build): fires only where the total equals the sum of the members\' printed present figures. No figure is added that a held text does not print.',
    'tier': 'inferred', 'competing': 'The 83 (undated table) against the sum of the battalions\' lines (equal): no competing value. 4th US G six against four; 2nd Maine B three against four: carried, no default.',
    'marking': 'Table row: `reconstructions`, `sum_of_members`; the row says "RECONSTRUCTED, not documented". The gate item reads "no verified gun count" (a visible gap).',
    'impact': 'None on the layer: no gun is added or removed; the I Corps battalions draw what they drew.',
    'owner_q': 'Whether the group total of a table that prints its members apart may be read as their sum (delegated decision DEC-RECON-Q14-3, reversible: remove RQ-GUN-GROUPSUM from recon_q14_guns.py and re-run it); whether the staged day-range reading of 4th US G and 2nd Maine B (the staged patch folder q14-staging/dayspan) may be applied, which makes the layer hold a default among conflicting sources.',
    'rec': 'Keep the sum-of-members reading. Leave 4th US G and 2nd Maine B carried until a default view is recorded; place the 9th Massachusetts battery at Trostle\'s for the afternoon of 2 July in the placement lane so that state 11 is played; read the remaining reports for Parker\'s and Latimer\'s counts.', 'status': 'open'}
LOG = [
    ('OR27-2 p. 355-356, table "Artillery in the Army of Northern Virginia, after Gettysburg"', 'the First Corps battalions and their total', 'found: Alexander 22, Washington Artillery 10, Cabell 15, Dearing 18, Henry 18 in the verified table; the group total 83', '22 + 10 + 15 + 18 + 18 = 83'),
    ('OR27-1 p. 747 (Osborn)', 'Wilkeson\'s battery on the morning of 1 July', '"Battery G, Fourth U. S. Artillery, commanded by Lieut. B. Wilkeson, six light 12-pounders"', 'against Hunt p. 230 "four 12-pounders" about 11 a.m.: a conflict, not resolved'),
    ('OR27-1 p. 229, 231, 233 (Hunt) and p. 749 (Osborn)', 'Hall\'s battery (2nd Maine B)', '"six 3-inch" at about 10.15 a.m.; "3 of Hall\'s guns dismounted" (1 July, no hour); "three 3-inch ... the other half being disabled" (2 July); Osborn "four 3-inch rifles"', 'a conflict of 2 July (three or four), not resolved'),
    ('OR27-1 held OCR text, passage on the 9th Massachusetts battery (McGilvery R318 p. 882)', 'the retirement by prolonge', '"Captain Bigelow retired by prolonge, firing canister"', 'the dated event GE-9MA-RETIRE is in the gun record; the battery is not placed at Trostle\'s by the layer'),
    ('OR27-1 held OCR text, Milton R320 p. 886', 'the battery\'s own account', '"prolonges were fixed, and, firing at skirmishers on our left ... we retired 300 yards"', 'distance 300 yd against McGilvery\'s 350 yd'),
    ('OR27-1 held OCR text (two other artillery reports)', 'a retirement with the prolonge fixed on 1 July', '"fired two double rounds of canister, with prolonge fixed ... then limbered up and retired" (battery not named in the lines read)', 'read, not used: the battery and the hour are not settled from the passage alone'),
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
    row['source_file'] = 'tools/bt/register_recon_q14_3.py'
    idx = [x for x in idx if x.get('id') != E1['id']] + [row]
    return {os.path.join(REG, 'EG-RECON-Q14-3.md'): md(E1), os.path.join(REG, 'search_logs', 'EG-RECON-Q14-3.json'): log, p: json.dumps(idx, indent=1, ensure_ascii=False)}


def main(argv):
    out = outputs()
    if '--check' in argv:
        bad = [os.path.relpath(k, ROOT) for k, v in out.items() if not os.path.exists(k) or open(k, encoding='utf-8', newline='').read() != v]
        print('register EG-RECON-Q14-3 is in step' if not bad else 'would change: ' + ', '.join(bad))
        return 1 if bad else 0
    os.makedirs(os.path.join(REG, 'search_logs'), exist_ok=True)
    for k, v in out.items():
        with open(k, 'w', encoding='utf-8', newline='\n') as f:
            f.write(v)
    print('registered EG-RECON-Q14-3; index', len(json.loads(out[os.path.join(G, 'register_index.json')])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
