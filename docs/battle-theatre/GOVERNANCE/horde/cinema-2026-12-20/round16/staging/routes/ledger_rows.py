#!/usr/bin/env python3
"""R16-6 / R16-2 follow-up: the two missing ledger sources of the routes bundle (HOWARD-1907, BACH-STORY-1904) with their locators, and the ledger rows that the held texts support EXACTLY (Eleventh Corps, Third Division; First Cavalry Division).

    python3 -I ledger_rows.py [--root DIR] [--tmp DIR]            print what the held texts give (nothing is written)
    python3 -I ledger_rows.py [--root DIR] [--tmp DIR] --write    write ledger-sources.json and ledger-rows-r16.jsonl next to this file
    python3 -I ledger_rows.py [--root DIR] [--tmp DIR] --check    exit 1 when those files differ from what the held texts give now (hash, offset, words)

Held texts (the main checkout's `tmp/library`; --tmp defaults to ROOT/tmp/library): the text layers of the scans, NOT the scans: the scan images of Howard's Autobiography are not held (the HathiTrust copy answered 403, final), so the page is read from
the page numbers the OCR text itself prints. A row is written only where the held text prints the claim: the quote is found by whitespace-collapsed match in the held text (its raw character offset is stored), is at most 15 words, and the
printed page is the one whose printed folio precedes it in the text. Rows are written WITHOUT a second reader's pass: `fidelity_check` is `not_rechecked` (the builder, tools/claim-ledger.mjs `unusable()`, uses a claim only after
`passed_full_read` or `corrected`), `claim_support_verified` is true for the writer's own check only (the words, the page and the unit were read in the text). The rows are not appended to history/positions/positions_E.jsonl by freeze_apply.py: the
sections of the E index (tools/bt/statevol_index.py) do not cover these two books (no head style for them), every literal of tests/ledgerE.test.mjs counts 200 rows, and the curation rows need a claim that may be used.
Nothing is invented: what is not found is recorded as not found in `not_written`."""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOWARD = ('conflicts/C-039/howard-1907_djvu.txt', 'e5cf170ff486c4179e39a833a2c51f820d8b58ae642455ba33f8b55e33d84602')
BACH = ('ws9/BACH-STORY-1904__storybattlegett00bachgoog_djvu.txt', '0ef86dd4f39681c62dd0e0fed462ce79c11c7b90afd6028943da1128c9d74fc0')
ADAMS = ('town/HISTORY-ADAMS-1886/cu31924028852619_djvu.txt', '76c101c0575eab9d7d4a45ca46787244b97d848deef8449509eb835cd9289ab1')


def read(tmp, rel, sha):
    raw = open(os.path.join(tmp, *rel.split('/')), 'rb').read()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise SystemExit('%s: the held text has another sha256 than the one the sources table records (%s)' % (rel, sha))
    return raw.decode('utf-8', errors='replace')


def locate(raw, quote):
    rx = r'\s+'.join(re.escape(w) for w in quote.split())
    ms = list(re.finditer(rx, raw))
    if len(ms) != 1:
        raise SystemExit('quote %r: %d matches in the held text (need exactly one)' % (quote, len(ms)))
    return ms[0].start(), ms[0].end()


def howard_page(raw, off):
    """The printed folio of the page that holds `off`: the last bare folio line ('407') before it, which begins the page and is followed by the running head."""
    pre = raw[:off]
    m = list(re.finditer(r'\n(\d{2,3}) *\n\s*\n\s*[A-Z][^\n]{5,60}\n', pre))
    nxt = re.search(r'\n(\d{2,3}) *\n', raw[off:off + 4000])
    if not m or not nxt:
        raise SystemExit('Howard: no folio found around offset %d' % off)
    a, b = int(m[-1].group(1)), int(nxt.group(1))
    if b != a + 1:
        raise SystemExit('Howard: the folios around the quote are %d and %d (not consecutive)' % (a, b))
    return a, m[-1].start() + 1


def build(tmp):
    hw = read(tmp, *HOWARD)
    bc = read(tmp, *BACH)
    ad = read(tmp, *ADAMS)
    q1 = "Steinwehr's and Schurz's were to follow a road"
    s1, e1 = locate(hw, q1)
    page, _ = howard_page(hw, s1)
    p2 = "a road, clearer and better, a little farther to the eastward, passing Horner's Mill and entering the route from Taneytown"
    s2, e2 = locate(hw, p2)
    q3 = "Buford's cavalry advanced by the Emmettsburg road"
    s3, e3 = locate(bc, q3)
    q4 = "at Horner's mill on the Taneytown road"
    s4, e4 = locate(ad, q4)
    nxt = re.search(r'\n\s*(\d{3})\s*\n', ad[e4:e4 + 1500])
    # page of the 1886 history: the running head 'MOUNTJOY TOWNSHIP.' and the folio of the NEXT page (313) follow the sentence, so the sentence is on the page before it (312)
    if not nxt or nxt.group(1) != '313':
        raise SystemExit('Adams 1886: the folio after the sentence is not 313')
    sources = {
        'schema': 'bt-ledger-sources/1',
        '_doc': 'The two ledger sources that the routes bundle names and that no ledger registered under the id the rows use, with their locators, and the third text that the identification of a road rests on. Every hash is the sha256 of the held text, re-checked by '
                'ledger_rows.py --check. The held texts are the text layers of scans; the scan images are NOT held (Howard, HathiTrust: 403, final). The registrations that exist elsewhere: BACH-STORY-1904 in GOVERNANCE/library/acquired_2.json (the same file, the same hash); '
                'Howard 1907 as HOWARD-1907-C039 in GOVERNANCE/conflicts/SOURCES.md and as a declared source of kit/evidence/us-11c.jsonl (us-11c:0274). Neither is a source of the position ledgers (positions_E.jsonl cites the state volumes and Battles and Leaders by `section`).',
        'sources': {
            'HOWARD-1907': {'work': 'Autobiography of Oliver Otis Howard, Major General, United States Army, vol. 1 (New York: The Baker & Taylor Company, 1907)', 'author': 'Oliver Otis Howard (commanding the Eleventh Corps)', 'class': 'participant_account',
                            'held_text': 'tmp/library/' + HOWARD[0], 'sha256': HOWARD[1], 'bytes': len(hw.encode('utf-8')), 'archive_item': 'autobiographyofo01howarich', 'licence_basis': 'public domain (pre-1929 US publication)',
                            'page_locator': 'printed folios of the page tops in the OCR text ("407" then the running head "Autobiography of Gen. O. O. Howard"); the page is the one whose folio precedes the quote and whose successor folio follows it',
                            'scan_images': 'not held (HathiTrust 403, final); the page was read from the OCR text only', 'ocr': 'djvu OCR text, raw; words are as the OCR prints them (double spaces and line breaks collapsed for the test)'},
            'BACH-STORY-1904': {'work': "J. B. Bachelder, The story of the battle of Gettysburg and description of the painting of the repulse of Longstreet's assault by James Walker (1904)", 'author': 'John B. Bachelder (battlefield historian, not a participant)',
                                'class': 'compiler_account', 'held_text': 'tmp/library/' + BACH[0], 'sha256': BACH[1], 'bytes': len(bc.encode('utf-8')), 'archive_item': 'storybattlegett00bachgoog', 'licence_basis': 'public domain (pre-1929 US publication)',
                                'page_locator': 'NOT RECOVERED: the OCR text carries no usable running heads for this text; the locator is the section "The First Day of the Battle" and the raw character offset',
                                'scan_images': 'not held', 'ocr': 'djvu OCR text, unverified (the key letters of the painting\'s legend are OCR noise: "road L>")'},
            'HISTORY-ADAMS-1886': {'work': 'History of Cumberland and Adams Counties, Pennsylvania (Chicago: Warner, Beers & Co., 1886), Adams County part', 'author': 'H. C. Bradsby and others', 'class': 'published_local_history',
                                   'held_text': 'tmp/library/' + ADAMS[0], 'sha256': ADAMS[1], 'bytes': len(ad.encode('utf-8')), 'licence_basis': 'public domain (pre-1929 US publication)',
                                   'page_locator': 'the folio of the NEXT page (313) follows the sentence after the running head "MOUNTJOY TOWNSHIP."; the sentence is on the page before it', 'scan_images': 'not held',
                                   'ocr': 'djvu OCR text, raw'},
        },
        'locators': {
            'HOWARD-1907': [{'id': 'HOWARD-1907@407', 'printed_page': str(page), 'quote': q1, 'raw_offset': s1, 'raw_end': e1, 'supports': 'Howard, on the morning of 1 July 1863, resolved that Steinwehr\'s and Schurz\'s divisions were to follow a road a little farther to the eastward'},
                            {'id': 'HOWARD-1907@407-road', 'printed_page': str(page), 'quote': p2, 'raw_offset': s2, 'raw_end': e2, 'supports': 'that road passed Horner\'s Mill and entered the route from Taneytown (a plan: "the columns did not start till 8.30 A.M.")'}],
            'BACH-STORY-1904': [{'id': 'BACH-STORY-1904@first-day', 'printed_page': None, 'section': 'The First Day of the Battle', 'quote': q3, 'raw_offset': s3, 'raw_end': e3, 'supports': 'on 30 June, Buford\'s cavalry advanced by the Emmettsburg road'}],
            'HISTORY-ADAMS-1886': [{'id': 'HISTORY-ADAMS-1886@312', 'printed_page': '312', 'quote': q4, 'raw_offset': s4, 'raw_end': e4, 'supports': 'Horner\'s mill stood on the Taneytown road (a covered bridge of 1841 over Rock Creek "at Horner\'s mill on the Taneytown road")'}],
        },
    }
    when = {'printed': "July 1st (the columns did not start till 8.30 A.M.)", 'date': '1863-07-01', 't_iso': None, 'approx': False}
    row1 = {
        'claim_id': 'POS-E-US-11C-3D-R16-001', 'unit_id': 'us-11c-3d', 'kind': 'arrival_road', 'when': when,
        'place': {'printed': p2, 'gazetteer_ref': None, 'direction_or_road': 'the route from Taneytown'},
        'activity': "Howard, commanding the Eleventh Corps at Emmitsburg on the morning of 1 July: he resolved to send Barlow's division by the direct road to Gettysburg; Steinwehr's and Schurz's divisions were to follow a road, clearer and better, a little farther to the eastward, passing Horner's Mill and entering the route from Taneytown (Schurz's is the Third Division).",
        'source': {'source_id': 'HOWARD-1907', 'work': sources['sources']['HOWARD-1907']['work'], 'author': 'Oliver Otis Howard', 'held_text': 'tmp/library/' + HOWARD[0], 'sha256': HOWARD[1], 'printed_page': str(page), 'interpolated': False,
                   'quote': q1, 'quote_offset': s1, 'ocr_note': 'raw djvu OCR; the quote is a whitespace-collapsed match (line break and double spaces in the text); the road words of place.printed are the next 20 words of the same sentence (offset %d)' % s2,
                   'cite': 'Howard, Autobiography vol. 1 (1907), p. %s' % page},
        'tier': 'documented', 'render_flag': 0, 'weak_source': False, 'claim_support_verified': True, 'ocr_uncertain': False, 'conflicts_with': [],
        'note': "A plan, as Howard prints it (a road for the two divisions; \"the columns did not start till 8.30 A.M.\"); the road is the route from Taneytown, which the gazetteer holds as the Taneytown Road only by identification (curation row, not this claim): Horner's mill stood on the Taneytown road at Rock Creek (HISTORY-ADAMS-1886 p. 312, \"at Horner's mill on the Taneytown road\"). The 1863 reports print only the route by Horner's Mill.",
        'flag_single_source': True, 'fidelity_check': 'not_rechecked',
        'fidelity_note': 'Written 2026-12-24 by the writer of this bundle: the quote and the 20 words after it were found in the held text by code (offset %d, sha256 of the held text above) and the page (%s) was read in the OCR text. No second reader has passed the row: the layer does not use it until fidelity_check is passed_full_read or corrected.' % (s1, page)}
    row2 = {
        'claim_id': 'POS-E-US-CAV-1D-R16-001', 'unit_id': 'us-cav-1d', 'kind': 'arrival_road', 'when': {'printed': 'on June 30th', 'date': '1863-06-30', 't_iso': None, 'approx': False},
        'place': {'printed': 'Up from the south', 'gazetteer_ref': None, 'direction_or_road': 'the Emmettsburg road'},
        'activity': "Bachelder: 'Up from the south, at break of day,' on June 30th, Buford's cavalry advanced by the Emmettsburg road and, passing through Gettysburg, at noon moved out on the Chambersburg turnpike and bivouacked for the night beyond the western slope of Seminary Ridge (a statement about the division; no brigade is named).",
        'source': {'source_id': 'BACH-STORY-1904', 'work': sources['sources']['BACH-STORY-1904']['work'], 'author': 'John B. Bachelder', 'held_text': 'tmp/library/' + BACH[0], 'sha256': BACH[1], 'printed_page': None, 'interpolated': False,
                   'section': 'The First Day of the Battle', 'quote': q3, 'quote_offset': s3, 'ocr_note': 'raw djvu OCR, unverified; "Emmettsburg" is the book\'s spelling; the page is not recovered (no usable running heads)',
                   'cite': "Bachelder, The story of the battle of Gettysburg (1904), section 'The First Day of the Battle' (page not recovered)"},
        'tier': 'inferred', 'render_flag': 1, 'weak_source': False, 'claim_support_verified': True, 'ocr_uncertain': True,
        'conflicts_with': ['POS-E-US-CAV-1D-003'],
        'note': "A compiler's sentence of 1904 (Bachelder was not a participant and cites no source for it): tier inferred, not documented. It is in tension with Hunt (Battles and Leaders vol. 3 p. 272, POS-E-US-CAV-1D-003), who has the division cross into the Cumberland valley by Boonsboro and Fairfield early on 29 June and enter Gettysburg on the afternoon of 30 June; the Official Records Itinerary prints 'via Emmitsburg' (R007 p. 144; R339 p. 938: Emmitsburg, not a road name). DEC-CIN16-ROUTES-3 reads Hunt's as the earlier march; this row does not settle the two and the conflict is carried, not chosen. The draft of this bundle put the statement on the brigades of Devin and Gamble: Bachelder names the cavalry of Buford, so the row is the division's.",
        'flag_single_source': True, 'fidelity_check': 'not_rechecked',
        'fidelity_note': 'Written 2026-12-24 by the writer of this bundle: the quote was found in the held text by code (offset %d, sha256 above) and the sentence read in its paragraph. No second reader has passed the row.' % s3}
    not_written = [
        {'unit': 'us-11c-art-1ohi (Dilger\'s battery)', 'draft': 'POS-E-US-11C-ART-1OHI-R16-001', 'why': 'NOT WRITTEN. Howard (p. 407) names Barlow\'s, Steinwehr\'s and Schurz\'s divisions and no battery. The Official Records say that Dilger marched "in advance with the Third Division" from Emmitsburg (OR27-1-R264 Osborn, p. 747) and that his battery was "attached to the Third Division" (R253 Schurz, p. 728; R028 Hunt p. 229: "attached to Schurz\'s division"): that places the battery with the division, not on a road. No held passage prints a road of march for the battery itself: tools/bt/or27_find.py on 2026-12-24, regex Dilger.{0,250}(road|pike|Taneytown|Emmitsburg|Emmittsburg), OR27 part 1: 2 hits, both read (Dobke R256 p. 734, a battle position of 1 July on “the road to York”; Osborn R264 p. 749, the batteries on Cemetery Hill on 2 July “next the Baltimore road and parallel with the Emmitsburg road”): neither names the road of the march from Emmitsburg. A row that put Howard\'s words on the battery would claim more than the text says (Law cl. 4).',
         'outcome': 'failed lookup recorded as failed'},
        {'unit': 'us-cav-1d-devin, us-cav-1d-gamble', 'draft': 'POS-E-US-CAV-1D-DEVIN-R16-001, POS-E-US-CAV-1D-GAMBLE-R16-001', 'why': 'REPLACED by the division row POS-E-US-CAV-1D-R16-001 above: Bachelder prints "Buford\'s cavalry", not the two brigades. The brigade rows would claim the brigades by name where the text names the division; the brigades take the road through their line of command.', 'outcome': 'narrowed to what the text prints'},
        {'unit': 'the three Eleventh Corps batteries (13th NY, K 1st Ohio, G 4th US)', 'draft': None, 'why': 'No row: two readings (Taneytown Road or Emmitsburg Road), default PENDING OWNER (eleventh-corps-horner.json scenario_readings_not_placed). Nothing in Howard p. 407 names them.', 'outcome': 'unchanged'},
    ]
    curation = [
        {'claim': row1['claim_id'], 'unit': 'us-11c-3d', 'road': 'Taneytown Road', 'phrase': 'entering the route from Taneytown', 'phrase_in': 'place.printed',
         'identification': "printed as the route from Taneytown (Howard, 1907, p. 407); the gazetteer road is Taneytown Road (GZ-042); Horner's mill is on the Taneytown road (History of Cumberland and Adams Counties, 1886, p. 312: \"at Horner's mill on the Taneytown road\"). The 1863 reports print the route by Horner's Mill, not a road name.",
         'why': "The Third Division reached Gettysburg by the route that enters the Taneytown road after Horner's Mill: a route ending in a road the gazetteer holds. Tier inferred.", 'status': 'PENDING: a claim is admitted only after a second reader has passed it (fidelity_check) and tools/verify_claim_phrases.py and build-claim-placement.mjs have re-checked the phrase'},
        {'claim': row2['claim_id'], 'unit': 'us-cav-1d', 'road': 'Emmitsburg Road', 'phrase': 'Emmettsburg road', 'phrase_in': 'quote',
         'identification': "printed as the Emmettsburg road (Bachelder, 1904); the gazetteer road is Emmitsburg Road (GZ-041). The Itinerary of the Official Records prints 'via Emmitsburg'; Hunt's 'Boonsboro and Fairfield' (POS-E-US-CAV-1D-003) is in tension and is carried, not chosen.",
         'why': "Bachelder's cavalry of Buford came up from the south by the Emmettsburg road on 30 June. Tier inferred.", 'status': 'PENDING as above; the units stay undrawn until R16-5 gives them places (no single-label day position)'},
    ]
    return sources, [row1, row2], not_written, curation


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--root', default=os.path.abspath(os.path.join(HERE, *(['..'] * 8))))
    ap.add_argument('--tmp', default=None)
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    tmp = a.tmp or os.path.join(a.root, 'tmp', 'library')
    sources, rows, nw, cur = build(tmp)
    sources['not_written'] = nw
    sources['curation_rows_pending'] = cur
    for r in rows:
        q = r['source']['quote']
        assert len(q.split()) <= 15, r['claim_id']
    out_s = json.dumps(sources, indent=1, ensure_ascii=False) + '\n'
    out_r = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
    fs, fr = os.path.join(HERE, 'ledger-sources.json'), os.path.join(HERE, 'ledger-rows-r16.jsonl')
    if a.write:
        open(fs, 'w', encoding='utf-8', newline='\n').write(out_s)
        open(fr, 'w', encoding='utf-8', newline='\n').write(out_r)
        print('wrote', fs, fr)
    elif a.check:
        ok = os.path.exists(fs) and os.path.exists(fr) and open(fs, encoding='utf-8', newline='').read() == out_s and open(fr, encoding='utf-8', newline='').read() == out_r
        print('ledger-sources.json and ledger-rows-r16.jsonl are current' if ok else 'the ledger rows differ from the held texts')
        return 0 if ok else 1
    else:
        for r in rows:
            print(r['claim_id'], r['unit_id'], r['tier'], 'p.', r['source']['printed_page'], '@', r['source']['quote_offset'], '|', r['source']['quote'])
        for n in nw:
            print('NOT WRITTEN:', n['unit'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
