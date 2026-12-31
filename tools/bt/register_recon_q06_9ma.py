#!/usr/bin/env python3
"""Register entry EG-RECON-Q06-9MA of DEC-RECON-Q06-9MA-1 (idempotent): the 9th Massachusetts Battery (Bigelow) placed at its first position and at its stand near the Trostle house on the afternoon of 2 July, so that the retirement by prolonge (event GE-9MA-RETIRE) is played (Q14.7 state 11).

    python3 -I tools/bt/register_recon_q06_9ma.py            writes register/EG-RECON-Q06-9MA.md, its search log and its row of register_index.json
    python3 -I tools/bt/register_recon_q06_9ma.py --check    exit 1 when any of the three differs from what this file gives (writes nothing)

The search log lists passages read in the held OCR text of the Official Records vol. 27 part 1 (tmp/library/or27) and of Battles and Leaders vol. 3 (tmp/src-txt) on 2026-12-31; a quoted passage is read, a count is a lead."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
DATE = '2026-12-31'
E1 = {
    'id': 'EG-RECON-Q06-9MA', 'title': 'The 9th Massachusetts Battery: first position at the label of McGilvery\'s artillery and the stand near the Trostle house, 2 July (reconstructed stops RC-9MA-1 and RC-9MA-2); the fire across the retirement; what stays open',
    'rids': ['R04', 'R12', 'R13'], 'cat': 'evidence missing (reconstructed)',
    'desc': 'The layer drew the battery at the stop it inherits from McGilvery\'s brigade (the Wheatfield Road, 16:00, PO-44: a road, not a field), so the dated retirement by prolonge of the gun record (GE-9MA-RETIRE, McGilvery R318 p. 882 "Captain Bigelow retired by prolonge, firing canister", about a quarter to 6; Milton R320 p. 886 "prolonges were fixed ... we retired 300 yards") fell outside any serving stretch and no piece played state 11 of the drill. Two reconstructed stops now stand for the battery: RC-9MA-1 (16:00, window 15:30 to 16:30) at the label of McGilvery\'s Reserve Artillery on the sheet of 2 July (TM2-109, the formation the battery belongs to; no report names the first position), and RC-9MA-2 (17:52, window 17:45 to 18:30) at the Trostle house (GZ-029), the place Hunt names for the stand (Battles and Leaders vol. 3, "made a stand close bv the Trostle house") and that Milton and McGilvery describe without a name (two stone walls at an obtuse angle; "orders to hold his position as long as possible at all hazards"). The march between them is the retirement: it starts at 17:46 and ends at 17:52 at the layer\'s march rate over about 394 m (431 yd), where Milton prints 300 yd and McGilvery 350 yd (carried, not corrected to either). The record gains one window, GW-9MA-2JUL-1700-hold (17:00 to 19:32, from Milton\'s covering fire and McGilvery\'s stand; the end is the sunset convention as an UPPER BOUND, no clock is printed for the loss of the four guns), so the stretch of fire runs across the retirement; the layer resumes the fire when a march inside a stretch ends (the rule the infantry windows already had).',
    'why': 'Not closed, stated: (a) No report names the first position; the label of the formation stands for it (the battery\'s own label is not on the sheet). It lies about 379 m (414 yd) west-south-west of the Trostle house, against the 300 yd (Milton) and 350 yd (McGilvery) printed. (b) The identification of the stone-wall angle with the Trostle house rests on Hunt, a post-war account by a man not with the battery (tier inferred; the research record U-us-hq-artres-0349 carries the same reading). (c) The two reports disagree about the end of the first fire (Milton: after an hour of slow firing; McGilvery: about a quarter to 6), the conflict CF-GUN-PEACH-END, which is still carried with both alternatives; but both have the battery firing between the fall-back of the batteries on its right and its own retirement, and the march is placed at McGilvery\'s clock, the only one printed for it, so for this battery the choice of the alternative changes the tier and the end of the first window and not the stretch played. A scenario-dependent time of the march is not supported by the placement module for a stop of this kind. (d) No clock is printed for the loss of the four guns or the end of the stand: the end is an upper bound (sunset 19:32), so the stand is probably drawn longer than it was. (e) The casualties are an aggregate with no minute (GC-9MA-STAND): state 12 stays unplayed. (f) The unit still enters the ground at the edge at the start of 2 July and stands at its first position from the end of its march (the arrival lane\'s default; Milton prints 10 a. m. at the park on the left of the Taneytown road, a place the layer does not hold): not changed here. (g) Milton\'s four guns lost at the stand and the two saved are not played (no clock); every piece serves.',
    'searched': DATE + ' Held text read: OR27-1 vol. 27 part 1 OCR (tmp/library/or27): McGilvery R318 p. 881-882, Milton R320 p. 886, Hunt R028 p. 235, Randolph R181 p. 582-583, Phillips R319; Battles and Leaders vol. 3 (tmp/src-txt/battlesleadersof03cent.txt), Hunt "The Second Day at Gettysburg" (BL3-S030): "Trostle" is NOT printed in the Official Records vol. 27 (0 hits); the house is named only by Hunt. See register/search_logs/EG-RECON-Q06-9MA.json.',
    'subst': 'Two reconstructed stops (reconstructions.json: places RP-9MA-FRONT and RP-9MA-TROSTLE, stops RC-9MA-1 and RC-9MA-2, tier plausible-procedural, label RECONSTRUCTED, not documented) and one record window (GW-9MA-2JUL-1700-hold); the battery arrives by march from the edge of the ground as before and marches from the first position to the stand.',
    'recon': 'The first position at the label of McGilvery\'s artillery (documented label of the formation, tier documented for the day; the reading as the battery\'s place is the builder\'s), the stand at the Trostle house (inferred identification: Hunt), the retirement as a march between the two at the layer\'s rate, the fire continuous across it (Milton: covering fire and fire while retiring; McGilvery: renewed fire and the stand). Every report phrase is re-found by tools/bt/verify_recon_words.py.',
    'tier': 'plausible-procedural', 'competing': 'CF-GUN-PEACH-END (own 17:00 against mcgilvery 17:45) stays selectable and unchanged; Milton 300 yd against McGilvery 350 yd against the layer\'s 394 m: carried, none preferred.',
    'marking': 'The stops and places carry "RECONSTRUCTED, not documented" and the tier plausible-procedural on the card; the window GW-9MA-2JUL-1700-hold shows its start (inferred) and its end (plausible-procedural, UPPER BOUND).',
    'impact': 'One battery (six guns) fires from its first position 16:00 to 17:46, retires by prolonge to the Trostle house (6 minutes of march) and fires there from 17:52 to 19:32; Q14.7 state 11 is played by its pieces in the real scenario.',
    'owner_q': 'None as an owner act. Delegated decision DEC-RECON-Q06-9MA-1, reversible: delete the two stops and the two places from tools/build-reconstructions.mjs and the window GW-9MA-2JUL-1700-hold from tools/bt/gun_fire_windows.py, then regenerate.',
    'rec': 'Search for a clock of the loss of the four guns and for the battery\'s own first-position place (Bachelder, the battery history, OR27 part 3 correspondence) before the end and the first place are read as anything better than a bound.',
    'status': 'open',
}
LOG = [
    ('OR27-1 held OCR text (all four parts of the search "Trostle")', 'the house in the Official Records', '0 hits: the Official Records vol. 27 do not print the name', 'the place of the stand is named only by Hunt (Battles and Leaders): a lower class of source, tier inferred'),
    ('BL3-S030 (Hunt, "The Second Day at Gettysburg"), tmp/src-txt/battlesleadersof03cent.txt', 'the stand of the Ninth Massachusetts', 'found: "made a stand close bv the Trostle house" (OCR "bv" for "by")', 'Hunt narrates at a remove; the page is printed 309 to 311 in the research record, not re-derived here'),
    ('OR27-1-R320 Milton p. 886', 'the first position and the retirement', 'found: "Went in battery in line with batteries of the Third Corps"; "retired 300 yards, until we reached a position near which two stone walls met"', 'no named place; 300 yd'),
    ('OR27-1-R320 Milton p. 886', 'the order and the covering fire', 'found: "Remained in park until 4 p. m., when ordered by Lieutenant-Colonel McGilvery"; "having covered the withdrawal of the batteries upon our right"; "firing at skirmishers on our left and the approaching line of battle on our right"', 'the fire goes on after the hour of slow firing'),
    ('OR27-1-R318 McGilvery p. 881-882', 'the order, the retirement and the stand', 'found: "at about 3.30 p. m. on July 2" (the order to report to Sickles); "I ordered them to retire 350 yards and renew their fire"; "Captain Bigelow retired by prolonge, firing canister"; "I gave Captain Bigelow orders to hold his position as long as possible at all hazards"; "Captain Bigelow did hold his position and execute his firing"', 'no clock for the loss of the four guns; the Sixth Maine reported "just before sundown", after the new line was formed'),
    ('daypositions.json TM2-109 against gazetteer GZ-029', 'the distance between the first position and the stand', 'the label of McGilvery\'s Reserve Artillery lies 379 m (414 yd) west-south-west of the Trostle house', 'against 300 yd (Milton) and 350 yd (McGilvery): carried, not corrected'),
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
    row['source_file'] = 'tools/bt/register_recon_q06_9ma.py'
    # in place: the row keeps its position when it exists (the index is rewritten by several register scripts, each of which moves its own row to the end); a new row goes before the row of EG-RECON-Q14-3 so that that script's own check stays in step
    at = [i for i, x in enumerate(idx) if x.get('id') == E1['id']]
    if at:
        idx[at[0]] = row
    else:
        q = [i for i, x in enumerate(idx) if x.get('id') == 'EG-RECON-Q14-3']
        idx.insert(q[0] if q else len(idx), row)
    return {os.path.join(REG, 'EG-RECON-Q06-9MA.md'): md(E1), os.path.join(REG, 'search_logs', 'EG-RECON-Q06-9MA.json'): log, p: json.dumps(idx, indent=1, ensure_ascii=False)}


def main(argv):
    out = outputs()
    if '--check' in argv:
        bad = [os.path.relpath(k, ROOT) for k, v in out.items() if not os.path.exists(k) or open(k, encoding='utf-8', newline='').read() != v]
        print('register EG-RECON-Q06-9MA is in step' if not bad else 'would change: ' + ', '.join(bad))
        return 1 if bad else 0
    os.makedirs(os.path.join(REG, 'search_logs'), exist_ok=True)
    for k, v in out.items():
        with open(k, 'w', encoding='utf-8', newline='\n') as f:
            f.write(v)
    print('registered EG-RECON-Q06-9MA; index', len(json.loads(out[os.path.join(G, 'register_index.json')])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
