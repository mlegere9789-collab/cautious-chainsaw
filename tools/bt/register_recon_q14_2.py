#!/usr/bin/env python3
"""Register entry EG-RECON-Q14-2 of DEC-RECON-Q14-2 (idempotent): the marked readings of the verified battery table (tools/bt/recon_q14_guns.py) and what the search of the held texts found and did not find.

    python3 -I tools/bt/register_recon_q14_2.py     writes register/EG-RECON-Q14-2.md, its search log and its row of register_index.json

The search log lists passages read in the held texts on 2026-12-30 (OR27 volumes 1 to 3, NPS Historical Handbook 9, New York at Gettysburg vol. 3, the Southern Historical Society Papers); a count of mentions is a lead, a printed passage that the log quotes is read by its page."""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
DATE = '2026-12-30'
E1 = {
    'id': 'EG-RECON-Q14-2', 'title': 'Gun counts of the verified battery table whose date, scope or place the held texts settle only in part: marked readings, and the counts that stay a visible gap',
    'rids': ['R04', 'R12'], 'cat': 'evidence missing (reconstructed)',
    'desc': 'Gate Q14.5 compares the guns the layer draws with the verified battery table at every date the table has. Five groups of rows could not agree. (1) Figures dated before the scene (26 June 1863): Stuart\'s six pieces of 24 June (OR27-2 p. 692), the 3rd NY\'s six guns of 3 May (New York at Gettysburg vol. 3, p. 1284) and Jones\'s thirteen of 5 June (OR27-2 p. 493): no unit of the product is on the field on those days. Rule RQ-GUN-PRESCENE keeps each line, flags it `outside_scene` and moves its bucket to `range_outside_scene`; a row left with no figure of the scene (Stuart Horse Artillery, 3rd NY) is a gap, not a count. (2) The table "Artillery in the Army of Northern Virginia, after Gettysburg" (OR27-2 p. 355-356) is printed "from a statement in General William N. Pendleton\'s handwriting, but undated": rule RQ-GUN-AFTER dates the figure of Garnett\'s battalion (11) after the battle and before the indorsement of 19 January 1864 (the row\'s own losses are of 4 July and after), which removes the false conflict with 15 on 2-3 July (9 rifled pieces + the remaining six: RQ-GUN-PART); Jones keeps 16 (undated, no dated figure of the battle days differs). (3) 1st RI C (Waterman, OR27-1 p. 694): a section of two under Lieutenant Rich was attached to Torbert\'s brigade on 30 June and rejoined on 10 July; four pieces on 9 July: rule RQ-GUN-SECTION gives four for 30 June to 9 July beside the existing six of 10 July. (4) The Horse Artillery of the Cavalry Corps: one printed total (44) and no battery in the roster: rule RQ-GUN-FORMATION draws the total at the formation and states the even split among the eight batteries the kit names for it (not drawn). (5) CONF-JAMES-MATERIAL: the Official Records print "four James rifled brass guns" (OR27-3 p. 259) beside the table\'s "bronze" (NPS Historical Handbook 9, p. 49: "four bronze James guns"): rule RQ-WPN-CONF carries both wordings as the two positions. Also: the 1st Ohio K conflict is of guns LOST (one, one light 12-pounder, two pieces): no alternative states a count of the guns present, so the common figure (four) is drawn and the three alternatives of the loss stay selectable, no default (build-guns.mjs).',
    'why': 'Not closed, stated: (a) 4th US G (six on 1 July, four at 11:00) and 2nd Maine B (three or four on 2 July; three dismounted on 1 July) are source conflicts of the guns present: every alternative is carried, selectable, with no default (Law cl. 6; the default view is the owner\'s) and the gate has no pass for a carried conflict; 2nd Maine B also has a key (1 July) that states only guns disabled. (b) 1st Ohio K and the Horse Artillery now state a count but have no place in the layer (Q06): drawn at 0 until placed. (c) I Corps artillery (83, Pendleton, after Gettysburg) is the sum of battalions the roster draws elsewhere (Cabell 15, Dearing 18, Henry 18, Washington 10, Bath 4, Brooks 4, Madison 4 = 73): drawing 83 on the group leaf would draw the same guns twice; the residual of 10 for the three batteries without a count (Ashland, Bedford, Richmond) is arithmetic, but the gate compares the group with 83, not with the sum of its members. (d) The emplacement rows G-01, G-04 and G-16 name batteries (2nd US A, Chesapeake, Alleghany, 1st Md, Lee, Rockbridge, Hurt) that are units of the kit table and not of the roster (history/units.json): a roster addition with an arrival and a place, not a gun count. (e) CONF-SPENCER-RATE: no held text prints a rate (the texts print the magazine, "seven shooters"); one position. (f) Q14.7 states 10 to 12 (canister variant, retire by prolonge, casualty and melee): the plan (B.6.14.3) documents the retirement of Bigelow\'s battery by prolonge and hand-to-hand fighting at batteries; the crowd driver and the scenario hold no such event for any piece, and this entry builds none (an event needs the report page of the battery it belongs to and a place in the layer; neither was read for this entry): the gap stays visible.',
    'searched': DATE + ' Held texts read: OR27-1 (Waterman, Harn), OR27-2 (Pendleton table and footnote, Garnett, Stuart), OR27-3 p. 259, NY-GB-1902-v3 p. 1284-1285, NPS-HB9-1962 p. 49, SHSP-11 and SHSP-12 (passages on James rifles of the Confederate side, read in context only), scripted scan of all held texts for "Spencer" with a rate (none). See register/search_logs/EG-RECON-Q14-2.json.',
    'subst': 'The layer draws the count the reading allows (Garnett 15 then 11, Jones 16, 1st RI C 4 then 6, 1st OH K 4) marked inferred; the formation total is drawn at the formation, plausible-procedural; the rows without a figure of the scene draw nothing and say why. Every changed row of the table carries `reconstructions` {id EG-RECON-Q14-2, rule, tier, statement}; the layer record carries the same and its basis begins "RECONSTRUCTED, not documented".',
    'recon': 'Rules RQ-GUN-PRESCENE, RQ-GUN-AFTER, RQ-GUN-PART, RQ-GUN-SECTION, RQ-GUN-FORMATION, RQ-WPN-CONF (tools/bt/recon_q14_guns.py, deterministic, run after kit_verified.py build). No figure is added that a held text does not print; each rule changes the date, the scope, the place or the wording of a printed figure. Tier inferred (plausible-procedural for the formation split).',
    'tier': 'inferred', 'competing': 'Garnett: 11 (Pendleton, after Gettysburg) against 15 (Garnett\'s own report, 2-3 July) are read as two dates of one battalion, not as rivals; the owner may restore the carried conflict by removing RQ-GUN-AFTER. 4th US G: 6 against 4; 2nd Maine B: 3 against 4: carried, no default.',
    'marking': 'Table rows: `reconstructions`, `outside_scene`, `part_of_total`, `range_outside_scene`, `as_of_origin`, `as_of_basis`; layer record: `reconstructions`, `basis`, `tier`; weapons row: the conflict\'s `reconstruction` and the `kind` "wording" of its second position.',
    'impact': 'Guns drawn: +16 (Jones), +15 (Garnett, 11 from 4 July), +6 (1st RI C, 4 until 9 July), the Horse Artillery 44 when it is placed. No gun is added to a battery whose figure is a conflict.',
    'owner_q': 'Whether the table "after Gettysburg" may be read as dated after the battle (it is undated in the print); whether a figure dated before the scene may stay outside the dates the gate compares; whether the two printed wordings bronze and brass count as the two positions of CONF-JAMES-MATERIAL (delegated decision DEC-RECON-Q14-2, reversible: re-run kit_verified.py build, build_kit_data.py and the builders without recon_q14_guns.py).',
    'rec': 'Keep the readings. For 4th US G and 2nd Maine B the owner chooses a default view or leaves the conflict carried; the roster additions for G-01, G-04 and G-16 and the places of the Horse Artillery and 1st Ohio K belong to the roster and placement lanes.', 'status': 'open'}
LOG = [
    ('OR27-2 p. 355-356, footnote of "Artillery in the Army of Northern Virginia, after Gettysburg"', 'the date of the table', 'printed: "From a statement in General William N. Pendleton\'s handwriting, but undated"; the table follows the indorsement of 19 January 1864', 'no date printed; bounds read from the title and the indorsement'),
    ('OR27-2 p. 652-653 (Garnett)', 'the nine rifled pieces and "The remaining six guns (four Napoleons and two howitzers) bore no part in these actions"', 'found', '9 + 6 = 15: the six are a part of the fifteen'),
    ('OR27-1 p. 694 (Waterman, 1st RI C)', '30 June section under Lieutenant Rich attached to Torbert; 9 July "Four pieces moved"; 10 July "Two pieces, under command of Lieutenant Rich, joined the battery"', 'found', 'the establishment of the battery is not printed'),
    ('OR27-2 p. 692 (Stuart)', '"six pieces of artillery" on the night of 24 June', 'found', 'dated before the scene; names no battery'),
    ('New York at Gettysburg vol. 3, p. 1284-1285 (3rd NY)', 'six ten-pounder Parrotts after the winter of 1862-63; Harn\'s report OR27-1 No. 240', 'found for spring 1863 only', 'no count of the guns on 1 to 3 July in either text'),
    ('OR27-3 p. 259', 'James rifles of the Connecticut battery', '"four James rifled brass guns, two 12-pounder howitzers" (22 June 1863)', 'second printed wording for CONF-JAMES-MATERIAL'),
    ('NPS Historical Handbook 9 (1962) p. 49', 'James rifles', '"four bronze James guns and two Whitworth rifles"', 'the wording of the table\'s position, from a government publication'),
    ('SHSP vol. 11 and 12', 'James rifles on the Confederate side', '"brass six-pounder smooth-bores, grooved" and "James Rifles (bronze twelve-pounders)"', 'read, not used (another battery)'),
    ('all held OCR texts', 'a rate of fire of the Spencer repeater', 'not found', 'the texts print "seven shooters" (the magazine), no rate'),
    ('roster (history/units.json)', 'units for Calef\'s 2nd US A, Chesapeake, Alleghany, 1st Md, Lee, Rockbridge, Hurt', 'not found', 'the roster holds the battalions as leaves (Andrews\'s, McIntosh\'s) and the Horse Artillery as one brigade'),
]
TEMPLATE = open(os.path.join(REG, 'EG-RECON-STR-1.md'), encoding='utf-8').read().split('\n')[2:]


def md(e):
    f = [('ID', e['id']), ('Requirement IDs', ', '.join(e['rids'])), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']),
         ('Evidence searched', e['searched']), ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']),
         ('Competing values', e['competing']), ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
         ('Owner decision requested', e['owner_q']), ('Agent recommendation', e['rec']), ('Status', e['status']), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n%s\n' % (e['id'], e['title'], '\n'.join('| %s | %s |' % kv for kv in f))


def main():
    os.makedirs(os.path.join(REG, 'search_logs'), exist_ok=True)
    with open(os.path.join(REG, 'EG-RECON-Q14-2.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(md(E1))
    log = [{'source_id': a, 'locator': b, 'date_searched': DATE, 'result': c, 'note': d} for a, b, c, d in LOG]
    with open(os.path.join(REG, 'search_logs', 'EG-RECON-Q14-2.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(log, f, indent=1, ensure_ascii=False)
    p = os.path.join(G, 'register_index.json')
    idx = json.load(open(p, encoding='utf-8'))
    row = {k: E1[k] for k in ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')}
    row['source_file'] = 'tools/bt/register_recon_q14_2.py'
    idx = [x for x in idx if x.get('id') != E1['id']] + [row]
    json.dump(idx, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    print('registered EG-RECON-Q14-2; index', len(idx))


if __name__ == '__main__':
    main()
