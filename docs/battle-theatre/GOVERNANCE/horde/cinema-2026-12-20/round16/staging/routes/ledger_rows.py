#!/usr/bin/env python3
"""R16-6 / R16-2 follow-up: the two missing ledger sources of the routes bundle (HOWARD-1907, BACH-STORY-1904) with their locators, and the ledger rows that the held texts support EXACTLY (Eleventh Corps, Third Division; First Cavalry Division).

    python3 -I ledger_rows.py [--root DIR] [--tmp DIR]            print what the held texts give (nothing is written)
    python3 -I ledger_rows.py [--root DIR] [--tmp DIR] --write    write ledger-sources.json and ledger-rows-r16.jsonl next to this file
    python3 -I ledger_rows.py [--root DIR] [--tmp DIR] --check    exit 1 when those files differ from what the held texts give now (hash, offset, words)

Held texts (the main checkout's `tmp/library`; --tmp defaults to ROOT/tmp/library): the text layers (djvu OCR) of two other copies of the books, used to FIND the quote (raw offset, sha256). Both books are also held as scans now: Bachelder 1904 (tmp/digits2/pdf/storyofbattleofg00bach.pdf; row read on the 300 dpi image, page 9, counted;
DEC-CIN16-LEDGERREAD-4) and Howard 1907 vol. 1 (tmp/digits2/pdf/autobiographyofo01howa.pdf, 658 leaves, NYPL copy; the Howard row and both passages read on the 300 dpi image, 2026-12-24, DEC-CIN16-LEDGERREAD-5: the passage is on printed p. 408, the second on p. 413). The text layer of Howard prints a page's
folio AFTER the page's text (the folio is at the foot of the page, the running head of the next page follows it), so the page of a quote is the folio that FOLLOWS it; the draft read the folio that precedes it and was one page low (407 for 408, 412 for 413). A row is written only where the held text prints the claim: the quote is found by whitespace-collapsed match in the held text (its raw character offset is stored), is at most 15 words, and the
printed page is the one whose printed folio precedes it in the text. The builder (tools/claim-ledger.mjs `unusable()`) uses a claim only after `fidelity_check` is `passed_full_read` or `corrected`: both rows have been read on their scans (Bachelder: DEC-CIN16-LEDGERREAD-4; Howard: DEC-CIN16-LEDGERREAD-5) and carry `corrected`, set from what the reader saw (never before). A row without such a read stays `not_rechecked`. The rows are not appended to history/positions/positions_E.jsonl by freeze_apply.py: the
sections of the E index (tools/bt/statevol_index.py) do not cover these two books (no head style for them), every literal of tests/ledgerE.test.mjs counts 200 rows, and the curation rows need a claim that may be used.
Nothing is invented: what is not found is recorded as not found in `not_written`."""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOWARD = ('conflicts/C-039/howard-1907_djvu.txt', '3ec276873c801f154a2e97c8af98a35f93be6af5c39db4478d41117dd54a8ec5')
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
    """The printed folio of the page that holds `off`. In the text layer the folio is printed at the FOOT of its page (the running head of the next page follows it): the last folio line before the quote ('407') closes the PREVIOUS page, the first folio line after it ('408') is the foot folio of the page that holds the quote. Verified on the scan (DEC-CIN16-LEDGERREAD-5)."""
    pre = raw[:off]
    m = list(re.finditer(r'\n(\d{2,3}) *\n\s*\n\s*[A-Z][^\n]{5,60}\n', pre))
    nxt = re.search(r'\n(\d{2,3}) *\n', raw[off:off + 4000])
    if not m or not nxt:
        raise SystemExit('Howard: no folio found around offset %d' % off)
    a, b = int(m[-1].group(1)), int(nxt.group(1))
    if b != a + 1:
        raise SystemExit('Howard: the folios around the quote are %d and %d (not consecutive)' % (a, b))
    return b, m[-1].start() + 1


def build(tmp):
    hw = read(tmp, *HOWARD)
    bc = read(tmp, *BACH)
    ad = read(tmp, *ADAMS)
    q1 = "Steinwehr's and Schurz's were to follow a road"
    s1, e1 = locate(hw, q1)
    page, _ = howard_page(hw, s1)
    assert page == 408, 'the scan prints the first passage on p. 408 (leaf 436): the text layer gives %s' % page
    p2 = "a road, clearer and better, a little farther to the eastward, passing Horner's Mill and entering the route from Taneytown"
    s2, e2 = locate(hw, p2)
    q5 = "back on the Emmittsburg and Taneytown roads, to Barlow, Schurz, and Steinwehr"
    s5, e5 = locate(hw, q5)
    page5, _ = howard_page(hw, s5)
    assert page5 == 413, 'the scan prints the second passage on p. 413 (leaf 441): the text layer gives %s' % page5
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
                'ledger_rows.py --check. The held texts are the text layers of scans of other copies; the scan images of Howard 1907 (autobiographyofo01howa) and Bachelder 1904 (storyofbattleofg00bach) ARE held now and were read for the two rows (DEC-CIN16-LEDGERREAD-4, -5); the scan of the 1886 county history is NOT held. The registrations that exist elsewhere: BACH-STORY-1904 in GOVERNANCE/library/acquired_2.json (the same file, the same hash); '
                'Howard 1907 as HOWARD-1907-C039 in GOVERNANCE/conflicts/SOURCES.md and as a declared source of kit/evidence/us-11c.jsonl (us-11c:0274). Neither is a source of the position ledgers (positions_E.jsonl cites the state volumes and Battles and Leaders by `section`).',
        'sources': {
            'HOWARD-1907': {'work': 'Autobiography of Oliver Otis Howard, Major General, United States Army, vol. 1 (New York: The Baker & Taylor Company, 1907)', 'author': 'Oliver Otis Howard (commanding the Eleventh Corps)', 'class': 'participant_account',
                            'held_text': 'tmp/library/' + HOWARD[0], 'sha256': HOWARD[1], 'bytes': len(hw.encode('utf-8')), 'archive_item': 'autobiographyofo01howarich', 'licence_basis': 'public domain (pre-1929 US publication)',
                            'page_locator': 'printed folio at the FOOT of the page, read on the scan (300 dpi): the Third Division passage is on printed p. 408 (PDF leaf 436; the foot of leaf 435 prints 407, leaf 437 prints 409) and the Reynolds-call passage on printed p. 413 (PDF leaf 441; leaf 442 prints 414); the PDF leaf is the printed page plus 28 here. In the text layer the folio line FOLLOWS its page (then the running head of the next page), so the page of a quote is the folio after it; the first draft took the folio before it and cited 407 and 412 (one page low; DEC-ACQUIRE-B-2, DEC-CIN16-LEDGERREAD-5)',
                            'scan_images': 'held: tmp/digits2/pdf/autobiographyofo01howa.pdf (658 leaves; sha256 4a9e502c70b1234625878c9842c06ed57c84634f1d4c41f454107f73f7f44b3d; New York: The Baker & Taylor Company, 1907, vol. one, title page read on PDF leaf 9, New York Public Library copy; registered in library/acquired-scans.json, archive item autobiographyofo01howa). Leaves 435, 436, 437, 441, 442 read at 300 dpi, 2026-12-24 (DEC-CIN16-LEDGERREAD-5). A different copy from the OCR text\'s (the text layer is the University of California, Santa Cruz copy, archive item autobiographyofo01howarich: the same 1907 edition, the folios 407, 408, 413 fall on the same text)',
                            'ocr': 'djvu OCR text of the other copy, raw; words are as the OCR prints them (double spaces and line breaks collapsed for the test). Read against the scan: the two quotes of the rows are word for word on the print (\"Horner\'s Mill\" with a capital M, \"Emmittsburg\" with two t as the book prints it)'},
            'BACH-STORY-1904': {'work': "J. B. Bachelder, The story of the battle of Gettysburg and description of the painting of the repulse of Longstreet's assault by James Walker (1904)", 'author': 'John B. Bachelder (battlefield historian, not a participant)',
                                'class': 'compiler_account', 'held_text': 'tmp/library/' + BACH[0], 'sha256': BACH[1], 'bytes': len(bc.encode('utf-8')), 'archive_item': 'storybattlegett00bachgoog', 'licence_basis': 'public domain (pre-1929 US publication)',
                                'page_locator': 'printed p. 9 (counted, not printed): the sentence is on the leaf that opens the section "The First Day of the Battle" (PDF leaf 17 of tmp/digits2/pdf/storyofbattleofg00bach.pdf), which prints neither a running head nor a folio; the leaf before it (PDF leaf 16) prints folio 8 and the leaf after the next (PDF leaf 19) prints folio 11, and the section-opening leaf 18 (The Second Day) prints none, so the leaf is p. 9. Read on the 300 dpi render, 2026-12-24 (DEC-CIN16-LEDGERREAD-4). The raw offset and the section stay as a second locator into the OCR text',
                                'scan_images': 'held: tmp/digits2/pdf/storyofbattleofg00bach.pdf (100 leaves; sha256 88a5d18c547965e16810ca9dba5ec36bfd8409440bbdcb299364e2259c716ac7; Boston: Historical Art Company, 1904, title page read on PDF leaf 9; registered in library/acquired-scans.json); the passage read on the scan at 300 dpi (leaf 17), not on the text layer. A different copy from the OCR text\'s archive item (storybattlegett00bachgoog), the sentence being word-for-word the same apart from OCR noise',
                                'ocr': 'djvu OCR text of the other copy, unverified; the scan shows its "road L>" to be the bold key letter L of the painting\'s legend (OCR noise on the symbol), and prints "Emmettsburg" as the OCR does'},
            'HISTORY-ADAMS-1886': {'work': 'History of Cumberland and Adams Counties, Pennsylvania (Chicago: Warner, Beers & Co., 1886), Adams County part', 'author': 'H. C. Bradsby and others', 'class': 'published_local_history',
                                   'held_text': 'tmp/library/' + ADAMS[0], 'sha256': ADAMS[1], 'bytes': len(ad.encode('utf-8')), 'licence_basis': 'public domain (pre-1929 US publication)',
                                   'page_locator': 'the folio of the NEXT page (313) follows the sentence after the running head "MOUNTJOY TOWNSHIP."; the sentence is on the page before it', 'scan_images': 'not held',
                                   'ocr': 'djvu OCR text, raw'},
        },
        'locators': {
            'HOWARD-1907': [{'id': 'HOWARD-1907@408', 'printed_page': str(page), 'scan_leaf_1based': 436, 'quote': q1, 'raw_offset': s1, 'raw_end': e1, 'supports': 'Howard, on the morning of 1 July 1863, resolved that Steinwehr\'s and Schurz\'s divisions were to follow a road a little farther to the eastward'},
                            {'id': 'HOWARD-1907@408-road', 'printed_page': str(page), 'scan_leaf_1based': 436, 'quote': p2, 'raw_offset': s2, 'raw_end': e2, 'supports': 'that road passed Horner\'s Mill and entered the route from Taneytown (a plan: "the columns did not start till 8.30 A.M.")'},
                            {'id': 'HOWARD-1907@413', 'printed_page': str(page5), 'scan_leaf_1based': 441, 'quote': q5, 'raw_offset': s5, 'raw_end': e5, 'supports': 'Reynolds\'s last call for help, when Howard took command of the field, went back on the Emmittsburg and Taneytown roads to Barlow, Schurz and Steinwehr (the pairing of the two roads with the three names is a reading, not printed)'}],
            'BACH-STORY-1904': [{'id': 'BACH-STORY-1904@first-day', 'printed_page': '9', 'printed_page_basis': 'counted: no folio is printed on the section-opening leaf (PDF leaf 17); p. 8 is printed on leaf 16 and p. 11 on leaf 19', 'scan_leaf_1based': 17, 'section': 'The First Day of the Battle', 'quote': q3, 'raw_offset': s3, 'raw_end': e3, 'supports': 'on 30 June, Buford\'s cavalry advanced by the Emmettsburg road'}],
            'HISTORY-ADAMS-1886': [{'id': 'HISTORY-ADAMS-1886@312', 'printed_page': '312', 'quote': q4, 'raw_offset': s4, 'raw_end': e4, 'supports': 'Horner\'s mill stood on the Taneytown road (a covered bridge of 1841 over Rock Creek "at Horner\'s mill on the Taneytown road")'}],
        },
    }
    when = {'printed': "July 1st (the columns did not start till 8.30 A.M.)", 'date': '1863-07-01', 't_iso': None, 'approx': False}
    row1 = {
        'claim_id': 'POS-E-US-11C-3D-R16-001', 'unit_id': 'us-11c-3d', 'kind': 'arrival_road', 'when': when,
        'place': {'printed': p2, 'gazetteer_ref': None, 'direction_or_road': 'the route from Taneytown'},
        'activity': "Howard, commanding the Eleventh Corps at Emmitsburg on the morning of 1 July: he resolved to send Barlow's division by the direct road to Gettysburg; Steinwehr's and Schurz's divisions were to follow a road, clearer and better, a little farther to the eastward, passing Horner's Mill and entering the route from Taneytown (Schurz's is the Third Division).",
        'source': {'source_id': 'HOWARD-1907', 'work': sources['sources']['HOWARD-1907']['work'], 'author': 'Oliver Otis Howard', 'held_text': 'tmp/library/' + HOWARD[0], 'sha256': HOWARD[1], 'printed_page': str(page), 'interpolated': False,
                   'page_basis': 'printed: folio 408 at the foot of the leaf (PDF leaf 436 of tmp/digits2/pdf/autobiographyofo01howa.pdf); the draft cited 407 (the folio before the quote in the text layer), one page low',
                   'scan': {'file': 'tmp/digits2/pdf/autobiographyofo01howa.pdf', 'sha256': '4a9e502c70b1234625878c9842c06ed57c84634f1d4c41f454107f73f7f44b3d', 'leaf_index_1based': 436, 'dpi': 300, 'seen_scan': True},
                   'quote': q1, 'quote_offset': s1, 'ocr_note': 'raw djvu OCR of another copy (UC Santa Cruz); the quote is a whitespace-collapsed match (line break and double spaces in the text); the road words of place.printed are the next 20 words of the same sentence (offset %d). Read on the scan of the NYPL copy: the print has the same words, "Schurz\'s were to follow a road, clearer and better, a / little farther to the eastward, passing Horner\'s Mill / and entering the route from Taneytown." (line breaks only)' % s2,
                   'cite': 'Howard, Autobiography vol. 1 (1907), p. %s' % page},
        'tier': 'documented', 'render_flag': 0, 'weak_source': False, 'claim_support_verified': True, 'ocr_uncertain': False, 'conflicts_with': [],
        'note': "A plan, as Howard prints it (a road for the two divisions; \"the columns did not start till 8.30 A.M.\"); the road is the route from Taneytown, which the gazetteer holds as the Taneytown Road only by identification (curation row, not this claim): Horner's mill stood on the Taneytown road at Rock Creek (HISTORY-ADAMS-1886 p. 312, \"at Horner's mill on the Taneytown road\"). The 1863 reports print only the route by Horner's Mill. Speaker and unit, read on the scan: Howard writes in the first person as the corps commander (\"I resolved to send Barlow's division by the direct road to Gettysburg\"); \"Steinwehr's and Schurz's\" are the Second and the Third Division, so the row's unit (the Third, Schurz's) is one of the two named, and the sentence is about both. The hour is a conflict carried, not chosen: Howard 1907 prints that the columns did not start till 8.30 A.M. (the same paragraph, as the reason: waiting for Reynolds's order of execution); Schurz's report (OR27-1-R253 p. 727) prints that the Third Division left camp at 7 a. m.; Howard's report of 31 Aug. 1863 (R243 p. 701) prints orders received at 8 a. m. and the column at once set in motion (scenarios SC-H-T-A..C in eleventh-corps-horner.json, default PENDING OWNER; the row's hour stays Howard 1907's as a printed statement and does not settle it). The same page then says Barlow's column was slowed (p. 408-409).",
        'flag_single_source': True, 'fidelity_check': 'corrected',
        'fidelity_note': 'Written 2026-12-24 by the writer of this bundle (quote and next 20 words found in the held text by code, offset %d, sha256 above); read on the 300 dpi scan the same day (PDF leaf 436 of autobiographyofo01howa.pdf; staging/ledger-scan-read.jsonl, DEC-CIN16-LEDGERREAD-5): the quote, the place words, the hour clause, the speaker (Howard, first person) and the units (Steinwehr\'s and Schurz\'s) match the print word for word; corrected: printed_page 408 (the draft said 407: the folio before the quote in the text layer; the print has 408 at the foot of the page), page_basis and scan block added, note extended with the speaker and the carried time conflict. The clause \'a little farther to the eastward ... entering the route from Taneytown\' is read on the print and rests on Howard 1907 alone (no other held text prints it): single source, tier documented as the participant\'s later statement.' % s1}
    row2 = {
        'claim_id': 'POS-E-US-CAV-1D-R16-001', 'unit_id': 'us-cav-1d', 'kind': 'arrival_road', 'when': {'printed': 'on June 30th', 'date': '1863-06-30', 't_iso': None, 'approx': False},
        'place': {'printed': 'Up from the south', 'gazetteer_ref': None, 'direction_or_road': 'the Emmettsburg road'},
        'activity': "Bachelder: 'Up from the south, at break of day,' on June 30th, Buford's cavalry advanced by the Emmettsburg road and, passing through Gettysburg, at noon moved out on the Chambersburg turnpike and bivouacked for the night beyond the western slope of Seminary Ridge (a statement about the division; no brigade is named).",
        'source': {'source_id': 'BACH-STORY-1904', 'work': sources['sources']['BACH-STORY-1904']['work'], 'author': 'John B. Bachelder', 'held_text': 'tmp/library/' + BACH[0], 'sha256': BACH[1], 'printed_page': '9', 'interpolated': False,
                   'page_basis': 'counted, not printed: the section-opening leaf (PDF leaf 17 of tmp/digits2/pdf/storyofbattleofg00bach.pdf) prints no folio; folio 8 is printed on the leaf before it and folio 11 on the leaf after the next',
                   'scan': {'file': 'tmp/digits2/pdf/storyofbattleofg00bach.pdf', 'leaf_index_1based': 17, 'dpi': 300, 'seen_scan': True},
                   'section': 'The First Day of the Battle', 'quote': q3, 'quote_offset': s3, 'ocr_note': 'the quote was found by code in the raw djvu OCR (offset in that text) and read on the scan, which prints the same words ("Buford\'s cavalry advanced by the Emmettsburg road", the last word followed by the bold legend letter L); "Emmettsburg" is the book\'s spelling',
                   'cite': "Bachelder, The story of the battle of Gettysburg (1904), p. 9 (folio not printed, counted), section 'The First Day of the Battle'"},
        'tier': 'inferred', 'render_flag': 1, 'weak_source': False, 'claim_support_verified': True, 'ocr_uncertain': False,
        'conflicts_with': ['POS-E-US-CAV-1D-003'],
        'note': "A compiler's sentence of 1904 (Bachelder was not a participant; the page names no source for the sentence and no note number stands on it): tier inferred, not documented. The scan prints the opening words 'Up from the south, at break of day,' in quotation marks, so they are a quotation of an unnamed author, not Bachelder's own statement of fact; the page does not say whose they are (the words are the opening line of Thomas Buchanan Read's poem 'Sheridan's Ride' by the recognition of the scan reader, NOT confirmed against any held text of the poem). They are a literary flourish: they give no hour, and 'at break of day' is not claimed as a time. What Bachelder states in his own words is that on 30 June Buford's cavalry advanced by the Emmettsburg road, passed through Gettysburg, moved out at noon on the Chambersburg turnpike and bivouacked beyond the western slope of Seminary Ridge. It is in tension with Hunt (Battles and Leaders vol. 3 p. 272, POS-E-US-CAV-1D-003), who has the division cross into the Cumberland valley by Boonsboro and Fairfield early on 29 June and enter Gettysburg on the afternoon of 30 June; the Official Records Itinerary prints 'via Emmitsburg' (R007 p. 144; R339 p. 938: Emmitsburg, not a road name). DEC-CIN16-ROUTES-3 reads Hunt's as the earlier march; this row does not settle the two and the conflict is carried, not chosen. The draft of this bundle put the statement on the brigades of Devin and Gamble: Bachelder names the cavalry of Buford, so the row is the division's.",
        'flag_single_source': True, 'fidelity_check': 'corrected',
        'fidelity_note': 'Written 2026-12-24 by the writer of this bundle (quote found in the OCR by code, offset %d, sha256 above); read on the 300 dpi scan the same day (PDF leaf 17 of storyofbattleofg00bach.pdf; staging/ledger-scan-read.jsonl, DEC-CIN16-LEDGERREAD-4): the quote, the unit (Buford\'s cavalry, the division) and the day (June 30th) match the print; corrected: printed_page recovered as 9 (counted, no folio printed on that leaf), ocr_uncertain false, and the note no longer says that the sentence cites no source (its opening words are printed in quotation marks; the quoted author is not named on the page).' % s3}
    not_written = [
        {'unit': 'us-11c-art-1ohi (Dilger\'s battery)', 'draft': 'POS-E-US-11C-ART-1OHI-R16-001', 'why': 'NOT WRITTEN. Howard (p. 408, read on the scan) names Barlow\'s, Steinwehr\'s and Schurz\'s divisions and no battery; the only place that names Dilger\'s battery near this march is the foot of p. 413 running on to p. 414 (\"Dilger\'s Ohio battery preceded the corps, and soon after Wheeler\'s, the two passing through the town at a trot\"): an arrival in the town, no road of march. The Official Records say that Dilger marched "in advance with the Third Division" from Emmitsburg (OR27-1-R264 Osborn, p. 747) and that his battery was "attached to the Third Division" (R253 Schurz, p. 728; R028 Hunt p. 229: "attached to Schurz\'s division"): that places the battery with the division, not on a road. No held passage prints a road of march for the battery itself: tools/bt/or27_find.py on 2026-12-24, regex Dilger.{0,250}(road|pike|Taneytown|Emmitsburg|Emmittsburg), OR27 part 1: 2 hits, both read (Dobke R256 p. 734, a battle position of 1 July on “the road to York”; Osborn R264 p. 749, the batteries on Cemetery Hill on 2 July “next the Baltimore road and parallel with the Emmitsburg road”): neither names the road of the march from Emmitsburg. A row that put Howard\'s words on the battery would claim more than the text says (Law cl. 4).',
         'outcome': 'failed lookup recorded as failed'},
        {'unit': 'us-cav-1d-devin, us-cav-1d-gamble', 'draft': 'POS-E-US-CAV-1D-DEVIN-R16-001, POS-E-US-CAV-1D-GAMBLE-R16-001', 'why': 'REPLACED by the division row POS-E-US-CAV-1D-R16-001 above: Bachelder prints "Buford\'s cavalry", not the two brigades. The brigade rows would claim the brigades by name where the text names the division; the brigades take the road through their line of command.', 'outcome': 'narrowed to what the text prints'},
        {'unit': 'the three Eleventh Corps batteries (13th NY, K 1st Ohio, G 4th US)', 'draft': None, 'why': 'No row: two readings (Taneytown Road or Emmitsburg Road), default PENDING OWNER (eleventh-corps-horner.json scenario_readings_not_placed). Nothing in Howard p. 408 names them.', 'outcome': 'unchanged'},
    ]
    curation = [
        {'claim': row1['claim_id'], 'unit': 'us-11c-3d', 'road': 'Taneytown Road', 'phrase': 'entering the route from Taneytown', 'phrase_in': 'place.printed',
         'identification': "printed as the route from Taneytown (Howard, 1907, p. 408); the gazetteer road is Taneytown Road (GZ-042); Horner's mill is on the Taneytown road (History of Cumberland and Adams Counties, 1886, p. 312: \"at Horner's mill on the Taneytown road\"). The 1863 reports print the route by Horner's Mill, not a road name.",
         'why': "The Third Division reached Gettysburg by the route that enters the Taneytown road after Horner's Mill: a route ending in a road the gazetteer holds. Tier inferred.", 'status': 'PENDING: the second reader has passed the row (fidelity_check corrected, scan read 2026-12-24, DEC-CIN16-LEDGERREAD-5); a claim is admitted only after tools/verify_claim_phrases.py and build-claim-placement.mjs have re-checked the phrase (not run here)'},
        {'claim': row2['claim_id'], 'unit': 'us-cav-1d', 'road': 'Emmitsburg Road', 'phrase': 'Emmettsburg road', 'phrase_in': 'quote',
         'identification': "printed as the Emmettsburg road (Bachelder, 1904); the gazetteer road is Emmitsburg Road (GZ-041). The Itinerary of the Official Records prints 'via Emmitsburg'; Hunt's 'Boonsboro and Fairfield' (POS-E-US-CAV-1D-003) is in tension and is carried, not chosen.",
         'why': "Bachelder's cavalry of Buford came up from the south by the Emmettsburg road on 30 June. Tier inferred.", 'status': 'PENDING as above; the units stay undrawn until R16-5 gives them places (no single-label day position)'},
    ]
    # Second reader (2026-12-30, DEC-CIN16-LEDGERREAD-9): independent re-read of the printed pages; see ledger-second-read.jsonl
    row1['second_reading'] = {'verdict': 'supported (as corrected)', 'date': '2026-12-30', 'page': '408', 'scan_leaf': 436, 'decision': 'DEC-CIN16-LEDGERREAD-9', 'basis': 'quote, place words, hour clause, speaker and the 408 folio re-read on the print; first reader correction (407 to 408) confirmed', 'record': 'staging/ledger-second-read.jsonl'}
    row2['second_reading'] = {'verdict': 'supported (as corrected)', 'date': '2026-12-30', 'page': '9 (counted)', 'scan_leaf': 17, 'decision': 'DEC-CIN16-LEDGERREAD-9', 'basis': 'quote and activity re-read on the print; folio 8 (leaf 16) and folio 11 (leaf 19) re-seen, so leaf 17 is p. 9 by count; tier stays inferred', 'record': 'staging/ledger-second-read.jsonl'}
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
