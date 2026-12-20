"""Builds app/data/gun-fire-record.json: the WINDOWS in which a battery of the roster is documented to have fired, the RANGE its report prints, and the dated EVENTS of a gun detachment (retirement by prolonge), each
with its quotes found again in the OR Ser. I vol. 27 text (gate Q14.2, Q14.3, Q14.7; DEC-DELEG-K K7 item 3, "a machine record of documented targets and ranges built from the reports, Culp's Hill 3 July first").

    python3 -I tools/bt/build_gun_record.py [--check]

Only a quote that tools/bt/or27_find.py finds again, verbatim, in the local OCR text is accepted (the builder stops otherwise). Nothing here is a lead: every source is an Official Records report. A time that
a report prints is kept as printed; a derived end ("for fifteen minutes" after a printed start) is marked derived. A reading that rests on an elliptic sentence is marked `inferred`, never `documented`.
Deterministic, no clock. `--check` exits 1 when the checked-in file differs."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BT = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'battle-theatre'))
OUT = os.path.join(BT, 'app', 'data', 'gun-fire-record.json')
D3 = (31 + 2) * 1440 - 1440   # minutes from 1863-06-01 00:00 to 1863-07-03 00:00 (June has 30 days: 32 days)
assert D3 == 32 * 1440
D2 = 31 * 1440


def iso(day, hh, mm):
    return '1863-07-%02dT%02d:%02d' % (day, hh, mm)


def minutes(day, hh, mm):
    return (30 + day - 1) * 1440 + hh * 60 + mm


XII = ['us-12c-art-1nym', 'us-12c-art-4usf', 'us-12c-art-5usk', 'us-12c-art-pae']
SRC = {
    'R314': ('OR27-1-R314', 'Lieut. Edward D. Muhlenberg, Fourth U.S. Artillery, commanding the artillery brigade of the Twelfth Corps', '869-870'),
    'R028': ('OR27-1-R028', 'Brig. Gen. Henry J. Hunt, chief of artillery', '238'),
    'R272': ('OR27-1-R272', 'Brig. Gen. Alpheus S. Williams', '775'),
    'R318': ('OR27-1-R318', 'Lieut. Col. Freeman McGilvery', '882'),
    'R320': ('OR27-1-R320', 'Lieut. Richard S. Milton', '886'),
}


def q(key, text, role):
    return {'report_id': SRC[key][0], 'author': SRC[key][1], 'printed_page': SRC[key][2], 'quote': text, 'role': role}


WINDOWS = [
    {'id': 'GW-XII-0330-1', 'units': XII, 'from': (3, 4, 30), 'to': (3, 4, 45), 'kind': 'continuous', 'range_yd': [600, 800], 'tier': 'documented', 'end_basis': 'derived: the printed start plus the printed "fifteen minutes without intermission"',
     'sources': [q('R314', 'At 4.30 a. m. the two', 'start'), q('R314', 'fired for fifteen minutes without intermission at a range of from 600 to 800 yards', 'duration and range'),
                 q('R028', 'fired without intermission for fifteen minutes into the wood, at a range of from 600 to 800 yards', 'start, duration and range (Hunt, chief of artillery; corroborates)'),
                 q('R272', 'at from 600 to 800 yards range, which was continued by arrangement for fifteen minutes', 'range and duration (Williams; corroborates)')],
     'note': 'XII Corps artillery brigade, 3 July: the two rifle batteries (ten guns) and the two light 12-pounder batteries (ten guns) opened at 4.30 a. m. and fired fifteen minutes without intermission at 600 to 800 yd, then ceased "and allowed infantry to take part" (R314). Other reports print another start (Slocum 4 a. m., Geary 3.30 a. m., Candy 3.45 a. m.): the start is a source conflict that this record does not resolve; the product keeps the clock of the artillery commander himself. The round is not printed for this window: none is stated.'},
    {'id': 'GW-XII-0330-2', 'units': XII, 'from': (3, 5, 30), 'to': (3, 10, 0), 'kind': 'intervals', 'range_yd': None, 'tier': 'inferred', 'end_basis': 'printed: "until 10 a. m."',
     'sources': [q('R314', 'Commenced at 5.30 a. m., and continued firing at intervals until 10 a. m.', 'window'), q('R028', 'continued firing at intervals until 10 a. m', 'window (Hunt: "at 5.30 a. m. all the batteries opened"; corroborates)')],
     'note': 'After the pause (R314: "ceased firing, and allowed infantry to take part") the artillery fired "at intervals" from 5.30 a. m. to 10 a. m. Tier inferred: the subject of "Commenced" in R314 is elided (the artillery is the only subject of the sentence before it); Hunt names the batteries as the subject. "At intervals" prints no rate: the cadence inside the window is the product\'s own (plausible-procedural). No range is printed for this window.'},
]
EVENTS = [
    {'id': 'GE-9MA-RETIRE', 'unit': 'us-art-reserve-mcgilvery-9ma', 'kind': 'prolonge_retire', 'at': (2, 17, 45), 'approx': True, 'distance_yd': [300, 350], 'tier': 'documented', 'time_basis': 'printed "about a quarter to 6 o\'clock"; the meridian is not printed in the passage (p. m. read from the context: the engagement of the afternoon)',
     'sources': [q('R318', 'At about a quarter to 6 o\'clock the enemy\'s infantry gained possession', 'time'), q('R318', 'Captain Bigelow retired by prolonge, firing canister', 'event'),
                 q('R320', 'prolonges were fixed, and, firing at skirmishers on our left', 'event (the battery\'s own report; 300 yd)')],
     'note': 'Bigelow = the 9th Massachusetts battery (McGilvery R318: "the two Massachusetts batteries", Captains Bigelow and Phillips; Milton R320 took command of it). McGilvery orders the batteries to retire 350 yd; Milton prints 300 yd. The report places the battery at the Peach Orchard front (Trostle\'s); this layer places the battery at the Artillery Reserve park, so the retirement is NOT played (EG-GUN-03).'},
]
CASUALTIES = [
    {'id': 'GC-9MA-STAND', 'unit': 'us-art-reserve-mcgilvery-9ma', 'kind': 'aggregate', 'tier': 'documented', 'dated': False,
     'sources': [q('R318', 'one officer killed and the others wounded, and more than half his men', 'aggregate loss of the stand')],
     'note': 'An aggregate of the stand after about a quarter to 6: no man, post or minute is printed. No gunner falls at the piece from this line (a fall needs its own time); state 12 (casualty) stays unplayed (EG-GUN-03).'},
]
GAPS = []


def build():
    from or27_find import verify
    for coll in (WINDOWS, EVENTS, CASUALTIES):
        for e in coll:
            for s in e['sources']:
                h = verify(s['quote'], parts=(1,))
                rid = [x for x in h if (x.get('record') or '').startswith(s['report_id'])]
                if not rid:
                    raise SystemExit('quote not found in %s: %r (hits %s)' % (s['report_id'], s['quote'], [x.get('record') for x in h]))
                s['offset'] = [rid[0]['start'], rid[0]['end']]
                s['part'] = 1
    out = {'schema': 'gun-fire-record-1', '_doc': 'Fire windows, printed ranges and dated events of gun detachments, from Official Records reports (built by tools/bt/build_gun_record.py; every quote found again in the OCR text). Minutes are since 1863-06-01 00:00. A window with no entry here is NOT documented: the layer\'s own activity clause (placement) decides, and no firing time is invented.',
           'windows': [], 'events': [], 'aggregates': []}
    for w in WINDOWS:
        d, h, m = w['from']
        d2, h2, m2 = w['to']
        out['windows'].append({'id': w['id'], 'units': w['units'], 'from_min': minutes(d, h, m), 'to_min': minutes(d2, h2, m2), 'from_iso': iso(d, h, m), 'to_iso': iso(d2, h2, m2), 'kind': w['kind'], 'range_yd': w['range_yd'], 'tier': w['tier'], 'end_basis': w['end_basis'], 'sources': w['sources'], 'note': w['note']})
    for e in EVENTS:
        d, h, m = e['at']
        out['events'].append({'id': e['id'], 'unit': e['unit'], 'kind': e['kind'], 'at_min': minutes(d, h, m), 'at_iso': iso(d, h, m), 'approx': e['approx'], 'distance_yd': e['distance_yd'], 'tier': e['tier'], 'time_basis': e['time_basis'], 'sources': e['sources'], 'note': e['note']})
    for c in CASUALTIES:
        out['aggregates'].append(c)
    return out


if __name__ == '__main__':
    doc = build()
    text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
    if '--check' in sys.argv:
        cur = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        if cur != text:
            print('gun-fire-record.json differs from the build'); sys.exit(1)
        print('gun-fire-record.json is current'); sys.exit(0)
    open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
    print('wrote', OUT, len(doc['windows']), 'windows', len(doc['events']), 'events')
