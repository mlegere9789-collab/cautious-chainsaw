#!/usr/bin/env python3 -I
"""Q05.5 vehicle-range search (DEC-Q055-SEARCH-1). Scans every distinct text under <repo>/tmp (held library, tmp/src-txt, kit libs; NPS handbooks excluded; distinct by file name) for a printed rate of movement
(miles an hour or a day, yards a minute, rate of march/travel, walk/trot/gallop with yards, miles or minutes) with a vehicle word within 200 characters, and lists the hits for a hand reading.

    python3 -I tools/bt/q055_vehicle_search.py scan [--texts DIR] [--out FILE]      print counts, write the hits
    python3 -I tools/bt/q055_vehicle_search.py record [--date YYYY-MM-DD]            append the dated rows to register/search_logs/EG-Q055-*.json (idempotent)

The hand reading of the hits is in DEC-Q055-SEARCH-1 (decision_log.md); `record` writes what it says, not a computed verdict. `result` is one of found, negative, unreachable (oobgates_common.py): negative here means no rate for a vehicle in action; the note says what else was found.
"""
import glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LOGS = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'register', 'search_logs')
IDS = ['EG-Q055-CAISSON', 'EG-Q055-GUN-PIECE', 'EG-Q055-LIMBER', 'EG-Q055-WAGON-FORGE']
RATE = re.compile(r'(mile\S{0,2}\s+(an|per|in\s+an|a|in\s+a|each)\s+(hour|day)|yard\S{0,2}\s+(a|per|in\s+a|in)\s+(minute|second)|feet\s+(a|per|in\s+a)\s+(minute|second)|rate\s+of\s+(march|travel|speed|movement|marching)|(at|a)\s+(a\s+)?(walk|trot|gallop)\b[^.]{0,80}(yards|miles|minutes|hour))', re.I)
SUBJ = re.compile(r'\b(caisson|limber|forges?|gun[- ]carriage|field[- ]piece|battery[- ]wagon|baggage[- ]wagon|army wagon|wagon[- ]train|supply train|ammunition[- ]train|artillery[- ]train|carriages|wagons?|trains?)\b', re.I)


def scan(texts):
    seen, files = set(), []
    for f in sorted(glob.glob(os.path.join(texts, '**', '*.txt'), recursive=True)):
        b = os.path.basename(f)
        if '/nps/' in f or b in seen:
            continue
        seen.add(b); files.append(f)
    hits = []
    for f in files:
        t = open(f, errors='ignore').read()
        t = re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', t))
        for m in RATE.finditer(t):
            if SUBJ.search(t[max(0, m.start() - 200):m.end() + 200]):
                hits.append({'file': os.path.basename(f), 'offset': m.start(), 'context': t[max(0, m.start() - 350):m.end() + 350]})
    return len(files), hits


ROWS = lambda date: [
    {'source_id': 'ALL-HELD-TEXTS-2027-01-01', 'locator': 'python3 -I tools/bt/q055_vehicle_search.py scan: 632 distinct texts under tmp/ (held library, tmp/src-txt, kit libs), whitespace-normalised, hyphenation joined; regex: a rate (miles an|per|in an hour; miles a|per|each day; yards|feet a|per minute|second; rate of march|travel|speed|movement; walk|trot|gallop with yards|miles|minutes|hour within 80 characters) with a vehicle word (caisson, limber, forge, gun carriage, field piece, battery wagon, baggage or army wagon, wagon train, supply train, ammunition train, carriages, wagon, train) within 200 characters either side',
     'date_searched': date, 'result': 'negative',
     'note': '72 regex hits (with duplicates of the same passage), all read by hand. Printed and usable: Gibbon 1860 p. 393 (convoy of carriages, forges named: usual 2 1/2 miles an hour, ceiling 5 miles an hour at a slow trot, half the distances); Instruction for Field Artillery 1863 p. 47 and Gibbon appendix p. 54 (horse speeds over 400 yards). Everything else is narrative (regimental histories: a day\'s march of infantry or a train on a railway, "a mile an hour" through mud, "a trot for two and a half miles"), a daily distance, or a railway speed. No held text prints a speed or range of movement of a gun carriage, limber, caisson, battery wagon or forge in action or manoeuvring; the School of the Battery (FA 1863 Nos. 281-525) names the gaits (walk, trot, brisk trot) and gives no rate.'},
    {'source_id': 'archive.org/cors/ordnancemanualfo00unit', 'locator': 'https://archive.org/cors/ordnancemanualfo00unit/ordnancemanualfo00unit_djvu.txt (plain GET, generic user agent library-research-client/1.0, one request per 2.2 s, DEC-ACQUIRE-CORS-1); The Ordnance Manual ... United States Army, Richmond: Johnston, 1861; text sha256 254660f502523478726b60cafb0eb637e9c0c473687ee37c11523fe21736f5c7; same regex as above plus 400 yards, slow trot, single file',
     'date_searched': date, 'result': 'negative', 'note': 'the first attempt was cut by the peer (connection reset, not a 403 or 429); one retry answered 200. The only rate printed is the appendix table of the horse (400 yards: walk 4 1/2 minutes, trot 2, gallop 1; OCR "4J") and the man 3.7 miles an hour: no carriage or convoy rate.'},
    {'source_id': 'archive.org/cors/ordnancemanualfo00conf', 'locator': 'https://archive.org/cors/ordnancemanualfo00conf/ordnancemanualfo00conf_djvu.txt (same limits); Ordnance Manual for the Use of the Officers of the Confederate States Army, Charleston 1863; text sha256 5c0f549050c287c8fdfc49a1e7f1bf7c8c5ade75ba125a2ae2ba30129efce022',
     'date_searched': date, 'result': 'negative', 'note': 'p. 438 (OCR running heads 438 before and 439 after): the same horse table and "A draught horse can draw 1,600 lbs. 23 miles a day, weight of carriage included"; no convoy, carriage or wagon rate (searched: rapid rate, convoy, slow trot, single file, miles an hour, miles a day).'},
    {'source_id': 'archive.org/cors/instructionforfi00unit', 'locator': 'https://archive.org/cors/instructionforfi00unit/instructionforfi00unit_djvu.txt (same limits); Instruction for Field Artillery, Horse and Foot, Baltimore: Robinson, 1850 (War Dept. order of 1845); text sha256 77b1fd56500850371f10989d542dbae81a60e392577c0476b0b2d98774ba130a',
     'date_searched': date, 'result': 'negative', 'note': 'the field-service text ("the artillery should be allowed to regulate its own rate of marching") has no figure; the horse table of the 1863 book is not in this edition; no rate of a carriage.'},
    {'source_id': 'archive.org/cors (ids tried without result)', 'locator': 'instructionforfie01unit, instructionsforfi00unit, manualforlightar00unit, regulationsforar00unit_0, regulationsforar00unit: HTTP 404 (an HTML error page, not an item); ordnancemanualfo00unit first attempt and regulationsforar00unit first attempt: connection reset by the peer, no 403, no 429, no challenge; regulationsforar00unit retried once: 404',
     'date_searched': date, 'result': 'unreachable', 'note': 'the identifiers were guessed from memory, not from the catalogue; the Regulations for the Army of 1861 and the 1861 Instruction for Field Artillery (Hunt board) are NOT obtained and their text is NOT read; a correct identifier is owed. No other route, mirror or host was tried.'},
    {'source_id': 'gibbon.pdf leaves 419, 420, 583', 'locator': 'tmp/q14rev/gibbon.pdf sha256 c96909b26efd040e5cec697b316d94f62e33f74f98cb1474edd25d3ee3dfc55f; pdftoppm 200 dpi',
     'date_searched': date, 'result': 'found', 'note': 'p. 393 (leaf 420) read on the scan: "The carriages march usually in single file, at about 2 1/2 miles an hour" (the OCR lost the number) and "The most rapid rate at which a well-harnessed convoy can travel, marching at a slow trot, is 5 miles an hour. This gait can be kept up only for half the marching distances"; the appendix page 54 (leaf 583) carries the horse table.'},
]


def record(date):
    for eid in IDS:
        p = os.path.join(LOGS, eid + '.json')
        d = json.load(open(p))
        have = {(r['source_id'], r['date_searched']) for r in d}
        add = [r for r in ROWS(date) if (r['source_id'], r['date_searched']) not in have]
        if add:
            d.extend(add)
            json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
        print(eid, 'rows added:', len(add))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['scan']:
        texts = a[a.index('--texts') + 1] if '--texts' in a else os.path.join(ROOT, 'tmp')
        n, hits = scan(texts)
        print('texts', n, 'hits', len(hits))
        if '--out' in a:
            json.dump(hits, open(a[a.index('--out') + 1], 'w'), indent=1)
    elif a[:1] == ['record']:
        record(a[a.index('--date') + 1] if '--date' in a else '2027-01-01')
    else:
        print(__doc__)
