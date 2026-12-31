"""Builds app/data/gun-fire-record.json: the WINDOWS in which a battery of the roster is documented to have fired, the RANGE its report prints, and the dated EVENTS of a gun detachment (retirement by prolonge), each
with its quotes found again in the OR Ser. I vol. 27 text (gate Q14.2, Q14.3, Q14.7; DEC-DELEG-K K7 item 3, "a machine record of documented targets and ranges built from the reports, Culp's Hill 3 July first").

    python3 -I tools/bt/build_gun_record.py [--check]

Only a quote that tools/bt/or27_find.py finds again, verbatim, in the local OCR text is accepted (the builder stops otherwise). Nothing here is a lead: every source is an Official Records report. A time that
a report prints is kept as printed; a derived end ("for fifteen minutes" after a printed start) is marked derived. A reading that rests on an elliptic sentence is marked `inferred`, never `documented`.
Deterministic, no clock. `--check` exits 1 when the checked-in file differs."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gun_fire_windows import ALL as NEW_WINDOWS, CONFLICTS as NEW_CONFLICTS, GAPS as NEW_GAPS, GAPS_INSIDE, XII_MUHLENBERG_ALSO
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
    {'id': 'GW-XII-0330-1', 'units': XII, 'from': (3, 4, 30), 'to': (3, 4, 45), 'kind': 'continuous', 'range_yd': [600, 800], 'tier': 'documented', 'start_tier': 'documented', 'end_tier': 'documented', 'start_basis': 'printed: "At 4.30 a. m." (Muhlenberg; Hunt p. 237 and Ruger the same hour)', 'conflict': 'CF-GUN-XII-START', 'alt': 'muhlenberg',
     'end_basis': 'derived: the printed start plus the printed "fifteen minutes without intermission"',
     'sources': [q('R314', 'At 4.30 a. m. the two', 'start'), q('R314', 'fired for fifteen minutes without intermission at a range of from 600 to 800 yards', 'duration and range'),
                 q('R028', 'fired without intermission for fifteen minutes into the wood, at a range of from 600 to 800 yards', 'start, duration and range (Hunt, chief of artillery; corroborates)'),
                 q('R272', 'at from 600 to 800 yards range, which was continued by arrangement for fifteen minutes', 'range and duration (Williams; corroborates)')],
     'note': 'XII Corps artillery brigade, 3 July: the two rifle batteries (ten guns) and the two light 12-pounder batteries (ten guns) opened at 4.30 a. m. and fired fifteen minutes without intermission at 600 to 800 yd, then ceased "and allowed infantry to take part" (R314). Other reports print another start (Slocum 4 a. m., Geary 3.30 a. m., Candy 3.45 a. m.): the start is a source conflict that this record does not resolve; the product keeps the clock of the artillery commander himself. The round is not printed for this window: none is stated.'},
    {'id': 'GW-XII-0330-2', 'units': XII, 'from': (3, 5, 30), 'to': (3, 10, 0), 'kind': 'intervals', 'range_yd': None, 'tier': 'inferred', 'start_tier': 'inferred', 'end_tier': 'documented', 'start_basis': 'printed: "Commenced at 5.30 a. m." (the subject is elided in R314; Hunt: "at 5.30 a. m. all the batteries opened")', 'conflict': None, 'alt': None,
     'end_basis': 'printed: "until 10 a. m."',
     'sources': [q('R314', 'Commenced at 5.30 a. m., and continued firing at intervals until 10 a. m.', 'window'), q('R028', 'continued firing at intervals until 10 a. m', 'window (Hunt: "at 5.30 a. m. all the batteries opened"; corroborates)')],
     'note': 'After the pause (R314: "ceased firing, and allowed infantry to take part") the artillery fired "at intervals" from 5.30 a. m. to 10 a. m. Tier inferred: the subject of "Commenced" in R314 is elided (the artillery is the only subject of the sentence before it); Hunt names the batteries as the subject. "At intervals" prints no rate: the cadence inside the window is the product\'s own (plausible-procedural). No range is printed for this window.'},
]
EVENTS = [
    {'id': 'GE-9MA-RETIRE', 'unit': 'us-art-reserve-mcgilvery-9ma', 'kind': 'prolonge_retire', 'at': (2, 17, 45), 'approx': True, 'distance_yd': [300, 350], 'tier': 'documented', 'time_basis': 'printed "about a quarter to 6 o\'clock"; the meridian is not printed in the passage (p. m. read from the context: the engagement of the afternoon)',
     'sources': [q('R318', 'At about a quarter to 6 o\'clock the enemy\'s infantry gained possession', 'time'), q('R318', 'Captain Bigelow retired by prolonge, firing canister', 'event'),
                 q('R320', 'prolonges were fixed, and, firing at skirmishers on our left', 'event (the battery\'s own report; 300 yd)')],
     'note': 'Bigelow = the 9th Massachusetts battery (McGilvery R318: "the two Massachusetts batteries", Captains Bigelow and Phillips; Milton R320 took command of it). McGilvery orders the batteries to retire 350 yd; Milton prints 300 yd. The layer stands the battery at the first position (the label of McGilvery\'s artillery, RC-9MA-1) and marches it to the stand near the Trostle house (RC-9MA-2) from a minute after this clock (DEC-RECON-Q06-9MA-1, EG-RECON-Q06-9MA); the serving stretch continues across the clock (GW-9MA-2JUL-1700-hold), so the retirement is played (state 11).'},
]
CASUALTIES = [
    {'id': 'GC-9MA-STAND', 'unit': 'us-art-reserve-mcgilvery-9ma', 'kind': 'aggregate', 'tier': 'documented', 'dated': False,
     'sources': [q('R318', 'one officer killed and the others wounded, and more than half his men', 'aggregate loss of the stand')],
     'note': 'An aggregate of the stand after about a quarter to 6: no man, post or minute is printed. No gunner falls at the piece from this line (a fall needs its own time); state 12 (casualty) stays unplayed (EG-GUN-03: no minute of a fall is printed).'},
]



TIER_ORDER = ['documented', 'inferred', 'plausible-procedural']


def weakest(*t):
    return max(t, key=TIER_ORDER.index)


_IDX = None


def record_of(rid):
    """'R466' -> the index record (OR27-1-R466 or OR27-2-R466)."""
    global _IDX
    if _IDX is None:
        from or27_lib import INDEX_PATH
        _IDX = {r['id']: r for r in json.load(open(INDEX_PATH, encoding='utf-8'))['records']}
    for part in (1, 2):
        r = _IDX.get('OR27-%d-%s' % (part, rid))
        if r:
            return r
    raise SystemExit('no report %s in the index' % rid)


def source_of(s):
    """A source of the new data module ({rid, quote, role}) -> the record shape of the old windows (report_id, author, printed_page, quote, role); the page comes from the verified hit."""
    from or27_find import verify
    r = record_of(s['rid'])
    hits = [x for x in verify(s['quote'], parts=(r['part'],)) if (x.get('record') or '') == r['id']]
    if not hits:
        raise SystemExit('quote not found in %s: %r' % (r['id'], s['quote']))
    h = hits[0]
    return {'report_id': r['id'], 'author': ('%s %s, %s' % (r['rank'], r['author'], r['unit_scope'])).strip(), 'printed_page': str(h['page']), 'quote': s['quote'], 'role': s['role'], 'offset': [h['start'], h['end']], 'part': r['part']}


def window_json(w):
    d, h, m = (w['day'],) + (w['frm'] if w['frm'][0] != 'daylight' else (None, None))
    daylight = w['frm'][0] == 'daylight'
    f_min = None if daylight else minutes(w['day'], *w['frm'])
    if w['to'] is not None:
        t_min = minutes(w['day'], *w['to'])
    elif w['dur'] is not None and f_min is not None:
        t_min = f_min + w['dur']
    else:
        t_min = None                      # a convention start: the end is the start plus duration_min at run time
    iso_f = None if f_min is None else iso(w['day'], *w['frm'])
    iso_t = None if t_min is None else iso(w['day'], (t_min - minutes(w['day'], 0, 0)) // 60, (t_min - minutes(w['day'], 0, 0)) % 60)
    return {'id': w['id'], 'units': w['units'], 'day': w['day'], 'from_min': f_min, 'to_min': t_min, 'from_iso': iso_f, 'to_iso': iso_t, 'from_rule': 'civil_dawn' if daylight else None, 'duration_min': w['dur'] if (daylight or (w['to'] is None and w['dur'] is not None)) else None,
            'kind': w['kind'], 'range_yd': w['rng'], 'rounds_printed': w['rounds'], 'tier': weakest(w['start_tier'], w['end_tier']), 'start_tier': w['start_tier'], 'end_tier': w['end_tier'], 'start_basis': w['start_basis'], 'end_basis': w['end_basis'],
            'partial': w['partial'], 'conflict': w['conflict'], 'alt': w['alt'], 'ocr_note': w['ocr'], 'sources': [source_of(s) for s in w['sources']], 'note': w['note'], **({'play_pieces': w['play']} if w.get('play') else {})}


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
    out = {'schema': 'gun-fire-record-1', '_doc': 'Fire windows, printed ranges and dated events of gun detachments, from Official Records reports (every quote found again in the OCR text). Minutes are since 1863-06-01 00:00. A window with no entry here is NOT documented: the layer\'s own activity clause (placement) decides, and no firing time is invented. A window with a `conflict` is one alternative of a source conflict: src/history/fire-windows.mjs chooses by the scenario\'s choice, and an unset choice takes the rule of the conflict (range_end: the latest printed start, the earliest end of those; C-028, K9). from_rule civil_dawn: the start is the civil dawn of `day` plus nothing (a "daylight" convention), the end that start plus duration_min. A window with `partial` is recorded and not played (the layer serves a battery whole) unless it also carries `play_pieces` (DEC-CIN16-VISUAL-14: the pieces the report names, or a marked stand-in, are played; the others stand). `gaps` lists the batteries whose reports were read and print no window.',
           'windows': [], 'events': [], 'aggregates': [], 'conflicts': [], 'gaps': []}
    for w in WINDOWS:
        d, h, m = w['from']
        d2, h2, m2 = w['to']
        srcs = list(w['sources']) + ([source_of(x) for x in XII_MUHLENBERG_ALSO] if w['id'] == 'GW-XII-0330-1' else [])
        out['windows'].append({'id': w['id'], 'units': w['units'], 'day': d, 'from_min': minutes(d, h, m), 'to_min': minutes(d2, h2, m2), 'from_iso': iso(d, h, m), 'to_iso': iso(d2, h2, m2), 'from_rule': None, 'duration_min': None, 'kind': w['kind'], 'range_yd': w['range_yd'], 'rounds_printed': None,
                               'tier': w['tier'], 'start_tier': w['start_tier'], 'end_tier': w['end_tier'], 'start_basis': w['start_basis'], 'end_basis': w['end_basis'], 'partial': None, 'conflict': w['conflict'], 'alt': w['alt'], 'ocr_note': 'Ruger R273 prints "4. .30" (OCR)' if w['id'] == 'GW-XII-0330-1' else None,
                               'sources': srcs, 'note': w['note']})
    for w in NEW_WINDOWS:
        out['windows'].append(window_json(w))
    for e in EVENTS:
        d, h, m = e['at']
        out['events'].append({'id': e['id'], 'unit': e['unit'], 'kind': e['kind'], 'at_min': minutes(d, h, m), 'at_iso': iso(d, h, m), 'approx': e['approx'], 'distance_yd': e['distance_yd'], 'tier': e['tier'], 'time_basis': e['time_basis'], 'sources': e['sources'], 'note': e['note']})
    for c in CASUALTIES:
        out['aggregates'].append(c)
    for c in NEW_CONFLICTS:
        out['conflicts'].append({'id': c['id'], 'element': c['element'], 'rule': c['rule'], 'pdf_note': c['pdf_note'], 'candidates': [{'key': k, 'label': l} for k, l in c['cands']], 'register': c['register'], 'ref': c['ref']})
    for g in NEW_GAPS:
        out['gaps'].append({'unit': g['unit'], 'guns': g['guns'], 'kind': g['kind'], 'why': g['why'], 'reports_read': ['OR27-%s-%s' % (record_of(r)['part'], r) for r in g['reports_read']], 'sources': [source_of(s) for s in g['sources']]})
    out['gaps_inside_windowed_batteries'] = [{'unit': u, 'why': why} for u, why in GAPS_INSIDE]
    rekey_by_battery(out)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- DEC-RECON-ROSTER-2: windows and gaps keyed by the battery
def _battery_children():
    """formation id -> its battery children, for every formation of history/units.json whose children are all batteries of the roster"""
    units = json.load(open(os.path.join(BT, 'history', 'units.json'), encoding='utf-8'))['units']
    by = {u['id']: u for u in units}
    return {u['id']: list(u['children']) for u in units if u.get('children') and all(by[c].get('level') == 'battery' for c in u['children'])}, by


def _battery_count(bid):
    vb = json.load(open(os.path.join(BT, 'kit', 'verified_batteries.json'), encoding='utf-8'))
    row = (vb.get('batteries') or {}).get(bid) or {}
    from recon_q14_guns import firing_lines
    t = [g['total'] for g in firing_lines(row)]
    return max(t) if t else None


WASH_PLAY = {'select': 'all_present', 'tier': 'plausible-procedural', 'basis': 'Eshleman prints eight Napoleons and two 12-pounder howitzers, the howitzers "held in reserve", so eight of the battalion\'s ten pieces served. The roster now holds the four companies as units, and the engaged figures of the table for them are 1, 2, 3 and 2 guns (eight): the pieces the layer shows present for the four companies are the eight that served, and the two howitzers are drawn by no company. That the eight figures of the companies are the eight Napoleons is an inference, not a printed statement'}


def rekey_by_battery(out):
    """A window or gap that the reports state for a battalion (a formation of batteries) is carried by each battery of it, as the roster holds them (the infantry fire record reads a brigade statement for its regiments in the same way): `units` lists the batteries and the
    window keeps its quotes, tiers and bases unchanged; the battalion it was written for is named in `rekeyed_from`. The pieces of a window that the report fires only in part are re-read for the batteries (Washington Artillery: WASH_PLAY)."""
    kids, by = _battery_children()
    for w in out['windows']:
        fs = [u for u in w['units'] if u in kids]
        if not fs:
            continue
        w['units'] = [x for u in w['units'] for x in (kids[u] if u in kids else [u])]
        w['rekeyed_from'] = fs
        w['note'] = (w['note'] + ' ' if w.get('note') else '') + 'Re-keyed by battery (DEC-RECON-ROSTER-2): the report states this for the battalion (%s); its batteries are the roster\'s own children of it and each plays the window.' % ', '.join(fs)
    gaps = []
    for g in out['gaps']:
        if g['unit'] not in kids:
            gaps.append(g)
            continue
        for b in kids[g['unit']]:
            n = _battery_count(b)
            kind = 'no_guns_drawn' if n is None else ('no_clock' if g['kind'] == 'no_guns_drawn' else g['kind'])
            gaps.append(dict(g, unit=b, guns=n, kind=kind, rekeyed_from=g['unit'], why=g['why'] + ' (Re-keyed by battery, DEC-RECON-ROSTER-2: the report states this for the battalion %s.)' % g['unit']))
    out['gaps'] = gaps
    inside = []
    for g in out['gaps_inside_windowed_batteries']:
        if g['unit'] in kids:
            inside.extend(dict(g, unit=b, rekeyed_from=g['unit']) for b in kids[g['unit']])
        else:
            inside.append(g)
    out['gaps_inside_windowed_batteries'] = inside
    for w in out['windows']:                                              # Washington Artillery: the pieces of the partial window, re-read for the companies
        if w.get('rekeyed_from') == ['cs-1c-res-art-washington'] and w.get('partial'):
            w['rekeyed_partial'] = w['partial']
            w['partial'] = None
            w['play_pieces'] = dict(WASH_PLAY)


if __name__ == '__main__':
    doc = build()
    text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
    if '--check' in sys.argv:
        cur = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        if cur != text:
            print('gun-fire-record.json differs from the build'); sys.exit(1)
        print('gun-fire-record.json is current'); sys.exit(0)
    open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
    print('wrote', OUT, len(doc['windows']), 'windows', len(doc['events']), 'events', len(doc['conflicts']), 'conflicts', len(doc['gaps']), 'gaps')
