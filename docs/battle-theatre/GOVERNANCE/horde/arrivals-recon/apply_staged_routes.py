#!/usr/bin/env python3
"""DEC-RECON-ARRIVALS-1, part A: apply the staged, second-read ledger rows of the routes bundle (round 16) to the keyed data.

    python3 -I docs/battle-theatre/GOVERNANCE/horde/arrivals-recon/apply_staged_routes.py [--root DIR]

Idempotent (a row already present is left alone). It writes only: history/positions/positions_E.jsonl (two rows: Howard 1907 for the Third Division of the Eleventh Corps, Bachelder 1904 for the First Cavalry
Division, both second-read: DEC-CIN16-LEDGERREAD-9), app/data/claim-curation.json
(`approach` rows). The Pendleton rows (the two Second Corps reserve battalions) are already in positions_D.jsonl and are the evidence of the road conflict CF-ROAD-2C-RESERVE (DEC-CIN16-ROADS-3): they are left as they are. The derived builders are run afterwards in the documented order (see README.md of this folder).
"""
import argparse, json, os
ap = argparse.ArgumentParser(); ap.add_argument('--root', default=os.path.abspath(os.path.join(os.path.dirname(__file__), *['..'] * 5))); a = ap.parse_args()
BT = os.path.join(a.root, 'docs', 'battle-theatre')
STAGE = os.path.join(BT, 'GOVERNANCE', 'horde', 'cinema-2026-12-20', 'round16', 'staging', 'routes')
def rows(p): return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
def append(p, new, key='claim_id'):
    have = {r[key] for r in rows(p)}; add = [r for r in new if r[key] not in have]
    if add:
        with open(p, 'a', encoding='utf-8', newline='\n') as f:
            for r in add: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    return [r[key] for r in add]
E_ROWS = rows(os.path.join(STAGE, 'ledger-rows-r16.jsonl'))
# the two rows of the routes bundle carry the second reading of DEC-CIN16-LEDGERREAD-9
for r in E_ROWS:
    assert r['claim_support_verified'] is True and r['fidelity_check'] == 'corrected', r['claim_id']
    r.setdefault('flag_single_source', True)
    r['source']['source_kind'] = 'book'      # a printed book: neither an OR27 report nor a state regimental volume (tools/claim-ledger.mjs sourceOf, round 17)
print('E', append(os.path.join(BT, 'history', 'positions', 'positions_E.jsonl'), E_ROWS))
cp = os.path.join(BT, 'app', 'data', 'claim-curation.json'); cur = json.loads(open(cp, encoding='utf-8', newline='').read())      # the file has CRLF line ends: kept
CUR = [
  {'claim': 'POS-E-US-11C-3D-R16-001', 'unit': 'us-11c-3d', 'road': 'Taneytown Road', 'phrase': 'entering the route from Taneytown', 'phrase_in': 'place.printed',
   'identification': 'printed as the route from Taneytown (Howard, 1907, p. 408: "passing Horner\'s Mill and entering the route from Taneytown"); the gazetteer road is the Taneytown Road (the road between Taneytown and Gettysburg); Horner\'s mill stood on the Taneytown road at Rock Creek (History of Cumberland and Adams Counties, 1886, p. 312). The 1863 reports print only the route by Horner\'s Mill',
   'why': 'The Third Division of the Eleventh Corps (Schurz) followed the road by Horner\'s Mill that enters the route from Taneytown (Howard 1907): a route ending in a road the gazetteer holds. Approach tier inferred; the hour of departure is a conflict carried (Schurz 7 a. m., Howard 1863 8 a. m., Howard 1907 8.30 a. m.), none chosen.', 'added_in': 'round 17'},
  {'claim': 'POS-E-US-CAV-1D-R16-001', 'unit': 'us-cav-1d', 'road': 'Emmitsburg Road', 'phrase': 'Emmettsburg road', 'phrase_in': 'quote',
   'identification': 'printed as the Emmettsburg road (Bachelder, 1904, p. 9, counted: "Buford\'s cavalry advanced by the Emmettsburg road"); the gazetteer road is the Emmitsburg Road (GZ-041); the Official Records print the march "via Emmitsburg" (R007 p. 144; R339 p. 938)',
   'why': 'Buford\'s cavalry came up from the south by the Emmitsburg road on 30 June (a statement about the division, no brigade named; tier inferred: a compiler of 1904). Merritt\'s reserve brigade has its own record (AP-05).', 'added_in': 'round 17'},
]
have = {e['claim'] for e in cur['approach']}; added = [e['claim'] for e in CUR if e['claim'] not in have]
cur['approach'] += [e for e in CUR if e['claim'] not in have]
if added:
    with open(cp, 'w', encoding='utf-8', newline='') as f: f.write((json.dumps(cur, indent=1, ensure_ascii=False) + '\n').replace('\n', '\r\n'))
print('curation', added)

# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# part B (DEC-RECON-ARRIVALS-1): Third Corps, Second Division (Humphreys): the Black Horse Tavern road of the PDF ledger (AP-07) does not cross the loaded ground. Humphreys's own report (OR27-1-R158 p. 531, the claim
# POS-B-us-3c-2d-11 already in ledger B) prints that after the aborted march by the Black Horse Tavern he "retraced my steps", reached the main road to Gettysburg and bivouacked "eastward of the Emmitsburg road"
# (OCR "Ernmitsburg"). The sentence is about the division; Burling's brigade has its own row (AP-24, the same page). Two brigade rows (Brewster, Carr) carry the division's statement to the brigades, as
# AP-24 does for Burling's: a nearer record than the division's off-ground AP-07; claim tier documented, approach tier inferred.
B_QUOTE = 'bivouacking at 1 a. m. on July 2 about 1 mile from Gettysburg'
def brig_row(b, name):
    return {
     'claim_id': 'POS-B-us-3c-2d-%s-R17-01' % b, 'unit_id': 'us-3c-2d-%s' % b, 'kind': 'arrival_road',
     'when': {'printed': '1 a. m. on July 2', 'date': '1863-07-02', 't_iso': '1863-07-02T01:00', 'approx': False},
     'place': {'printed': 'eastward of the Ernmitsburg road', 'gazetteer_ref': None, 'direction_or_road': None},
     'activity': 'Humphreys, commanding the Second Division of the Third Corps: after turning back from the Black Horse Tavern ("I accordingly retraced my steps") the division marched by the route he had indicated (the road leading into the main road to Gettysburg, reached about 2 miles from the town) and bivouacked at 1 a. m. on July 2 about 1 mile from Gettysburg and east of the Emmitsburg road (OCR "Ernmitsburg"). A statement about the division, no brigade named; carried to %s brigade as the Third Brigade\'s row POS-B-us-3c-2d-burling-02 carries the same report\'s statement of the main road to it.' % name,
     'source': {'report_id': 'OR27-1-R158', 'report_no': 158, 'author': 'Brig. Gen. Andrew A. Hmnphreys', 'printed_page': '531', 'interpolated': False, 'quote': B_QUOTE},
     'tier': 'documented', 'render_flag': 0, 'weak_source': False, 'claim_support_verified': True, 'ocr_uncertain': True,
     'conflicts_with': [],
     'note': 'Derived from POS-B-us-3c-2d-11 (the division\'s own row, same sentence) for the road of approach of the %s brigade. The PDF ledger prints the Black Horse Tavern road for the division (AP-07: a road that does not cross the loaded ground; Humphreys\'s own report says he turned back from it), the report prints the road the division finally reached and bivouacked beside; the two are not read as a conflict of sources but as the aborted leg and the entry (the same sentence prints both). Tier of the row documented (words printed), approach tier inferred (the OCR of the road name and the identification with the gazetteer road). Added under DEC-RECON-ARRIVALS-1 (delegated, reversible).' % name,
     'placement_refs': ['AP-07'],
     'fidelity_note': 'Read on 2026-12-30 in the held text of OR27 part 1: "I accordingly retraced my steps, and marched by the route I have heretofore indicated, bivouacking at 1 a. m. on July 2 about 1 mile from Gettysburg and eastward of the Ernmitsburg road" is one sentence of Humphreys\'s report, printed p. 531 (offsets 1851667-1851695 of part 1 and the lines before); only the road name is OCR-damaged ("Ernmitsburg"), as in POS-B-us-3c-2d-11. The text layer was read, not the scan image.',
     'fidelity_check': 'passed_full_read',
    }
BR = [brig_row('brewster', "Brewster\'s (the Second)"), brig_row('carr', "Carr\'s (the First)")]
print('B', append(os.path.join(BT, 'history', 'positions', 'positions_B.jsonl'), BR))
CUR_B = [{'claim': r['claim_id'], 'unit': r['unit_id'], 'road': 'Emmitsburg Road', 'phrase': 'Ernmitsburg road', 'phrase_in': 'place.printed',
          'identification': 'printed (OCR) as the Ernmitsburg road: the Emmitsburg road of the same report (POS-B-us-3c-2d-12, "facing the Emmitsburg road"; POS-B-us-3c-2d-burling-02, "the main road from Emmitsburg to Gettysburg"), the gazetteer\'s Emmitsburg Road (GZ-041); the OCR damage is in the letters of the name only',
          'why': 'The Second Division of the Third Corps came onto the field by the main road to Gettysburg after turning back from the Black Horse Tavern (Humphreys): the road is the division\'s entry, the one the Third Brigade also took on 2 July; the PDF ledger\'s Black Horse Tavern road (AP-07) lies outside the loaded ground.', 'added_in': 'round 17'} for r in BR]
cur = json.loads(open(cp, encoding='utf-8', newline='').read()); have = {e['claim'] for e in cur['approach']}
new = [e for e in CUR_B if e['claim'] not in have]; cur['approach'] += new
if new:
    with open(cp, 'w', encoding='utf-8', newline='') as f: f.write((json.dumps(cur, indent=1, ensure_ascii=False) + '\n').replace('\n', '\r\n'))
print('curation B', [e['claim'] for e in new])
