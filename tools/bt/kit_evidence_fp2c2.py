"""FP4 fix lane C2 mechanical rules of the kit evidence checker (groups us-2c-2d3d and us-2c-1d), hooked in kit_evidence_check.py beside kit_evidence_fp2aa.py.

FP4 re-read the 471 lines that the FP3 fix lanes changed and 400 random control lines; the second readers confirmed defects and borderline lines in the two groups of lane C2. The families below repeat as a
template and were probed over every line of the 26 groups (hits outside the two groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp4/fix/FAMILIES-OTHER-C2.json):

    FP2C2_OCR_NO_IMAGE_READ    a line of the list of officers killed or mortally wounded (OR27-1-R013, pp. 188-192) whose quote is ocr_corrected without an image_read: the correction of a rank word, a name
                               letter or the regiment's ordinal ('Ist' for 1st, '13th' for 12th) enters a line only through the scan reading with its 300 dpi crop (DEC-FP1C-DIGITS, DEC-FP1A-NAMELETTER)
    FP2C2_PAGE_NULL_HELD       a line of a source of the two groups whose scan is held under tmp/ (the table HELD_PAGE_SOURCES) with printed_page null: the running heads of the scan give the page
                               (DEC-FP3Z-PAGES); a quote that crosses a page break carries printed_page_end
    FP2C2_LAYER_LETTER_SILENT  a quote that keeps a letter error of the text layer ('Begiment' for Regiment, 'witli' for with, '1 had' or 'T now' for I) where neither the note, the value note nor a waiver names the layer's
                               word: the scan prints the right letters and the note says what the layer prints
    FP2C2_FALSE_SENTENCE       a note, value note, value.detail or waiver that holds a sentence that the second readers of FP4 found false and that was rewritten (the table FALSE_SENTENCES names each and what the
                               source prints)

Two rules stand at warning because lines of groups of other lanes hold hits: FP2C2_OCR_NO_IMAGE_READ (us-1c:0317, us-3c-1d:0162 and 0169-0172, us-6c:0116) and FP2C2_LAYER_LETTER_SILENT (cs-pender:0125, us-11c:0099); the hits are
listed in fp4/fix/FAMILIES-OTHER-C2.json and the coordinator promotes the rules by emptying FP2C2_WARNING_CODES and the ADVISORY entry of kit_evidence_rules.py once the other lanes have landed. FP2C2_PAGE_NULL_HELD stood at
warning until the page lanes PG3 and PG4 landed (they hold the 50 lines of the two groups that carry a null page on a held scan); with them it has no hit in the 26 groups and stands at error."""
import re

CODES = ('FP2C2_OCR_NO_IMAGE_READ', 'FP2C2_PAGE_NULL_HELD', 'FP2C2_LAYER_LETTER_SILENT', 'FP2C2_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2C2_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

# (group, source id) of the sources of the two groups whose volume is held under tmp/ (tmp/digits2/pdf, HELD-INVENTORY.json) and whose running heads give the printed page
HELD_PAGE_SOURCES = {('us-2c-2d3d', s) for s in ('MN-1ST-1916', 'NJ-TOOMBS-1888', 'us-2c-2d3d:0004', 'us-2c-2d3d:0005', 'us-2c-2d3d:0007', 'us-2c-2d3d:0009', 'us-2c-2d3d:0010', 'us-2c-2d3d:0011',
                                                'us-2c-2d3d:0012', 'us-2c-2d3d:0448', 'us-2c-2d3d:0449', 'us-2c-2d3d:0549')} | \
                    {('us-2c-1d', s) for s in ('us-2c-1d:0267', 'us-2c-1d:0268', 'us-2c-1d:0275')}

# the text layer's letter errors of words of the quote that the scan prints right
LAYER_LETTERS = [
    ('Begiment', re.compile(r"\bBegiment\b")), ('witli', re.compile(r"\bwitli\b")), ('tlie', re.compile(r"\btlie\b")), ('1 had / 1 have (I)', re.compile(r"(?<![\w.,/-])1 (?:had|have|am|now)\b")),
    ('T now / T had (I)', re.compile(r"(?<![\w.,/-])T (?:now|had|have|am)\b")),
]

PRONOUN_NAMED = re.compile(r"pronoun I\b|digit 1\b|prints? (?:'|\")?[1T](?:'|\")? (?:for|where)")

# (pattern, what the source prints): sentences found false by the second readers of FP4 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"a dagger wounded, a double dagger captured, \*\* killed in a subsequent battle \(the key is printed under each page"),
     "Stewart's roster prints a different key under each page for the double dagger: 'Captured at Gettysburg' (pp. 133, 139, 140, 142, 143), 'Captured or missing at Gettysburg' (pp. 134-137), 'Captured in subsequent battle and died in prison' (p. 138), 'Missing at Gettysburg' (p. 141); the note gives the key of its own page"),
    (re.compile(r"the regiment reached the field on the morning of 2 July \(Coates"),
     "Coates prints 'About 3 o'clock on the morning of July 2, we were ordered into position near the center of our line', not an arrival"),
    (re.compile(r"its running head is 'The First Taste of Camp Life'"),
     "Mulholland's p. 8 prints the running head 'The Story of the 116th Regiment.'; 'The First Taste of Camp Life.' is the head of p. 9"),
    (re.compile(r"through the crossing at the ford at 11 a\. m\."),
     "the History prints that Heintzelman's division 'came up to the ford at 11 a. m.' and that Franklin's Brigade, to which the regiment belonged, 'crossed the ford at about 11:30' (p. 43)"),
    (re.compile(r"\(the colonel and lieutenant colonel, 4 line officers killed"),
     "McDermott prints the colonel mortally wounded, the lieutenant colonel killed, the major desperately wounded and the adjutant slightly wounded (pp. 32-33)"),
    (re.compile(r"commencing fire in the evening of 2 July"),
     "Reynolds prints 'About 5 o'clock we were again ordered to march by the left flank ... moved forward into a wheat-field, halted, and commenced firing' (OR27-1 p. 414): no evening"),
    (re.compile(r"the advance at Ricketts' battery on the evening of 2 July"),
     "Coons prints 'About dark, under orders from Colonel Carroll, I moved to the right with the brigade' (OR27-1 p. 459), not 'evening'"),
    (re.compile(r"Lochren's account of the charge on the evening of 2 July"),
     "the History introduces Lochren's account as that of the services of the regiment 'on the second day of the battle' and prints no hour for the charge; Coates prints 'about 5 p.m.'"),
    (re.compile(r"devolved on him on the evening of the 2d"),
     "Coates prints that the command devolved on Captain Messick after the advance that began 'about 5 p.m.' and prints no 'evening'"),
    (re.compile(r"the convention for a damaged name"),
     "no decision of the log makes a line inferred for a layer-damaged surname that the scan reads: a quote that prints the unit and the man's name once corrected on the scan is documented"),
    (re.compile(r"as_of is 2 July 1863: the scope of this line names the day"),
     "the scope string is the line's own words: the day rests on the sentence that the History prints before the passage ('the second day of the battle', p. 342)"),
]


def _texts(o):
    """[text] of the note, the value note, detail, exchange, place and statement, and the waivers"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'exchange', 'place', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for k in ('distinct_basis', 'waive_numbers'):
        if isinstance(o.get(k), str):
            out.append(o[k])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if o.get('report_id') == 'OR27-1-R013' and o.get('field') == 'officer' and o.get('quote_mode') == 'ocr_corrected' and 'image_read' not in o:
        out.append(('FP2C2_OCR_NO_IMAGE_READ', "an officer of the list of casualties (OR27-1-R013) whose quote corrects the text layer carries no image_read: read the row on the 300 dpi scan, keep the crop under digit-reads and record it in digit-scan-record.json"))
    if quote and o.get('printed_page') is None and o.get('id') and (str(o['id']).split(':')[0], o.get('source_id')) in HELD_PAGE_SOURCES:
        out.append(('FP2C2_PAGE_NULL_HELD', "printed_page is null although the scan of the source is held: read the printed page from the running heads of the scan (printed_page_end where the quote crosses a page break)"))
    for name, rx in LAYER_LETTERS:
        m = rx.search(quote)
        if m and m.group(0) not in all_text and not PRONOUN_NAMED.search(all_text):
            out.append(('FP2C2_LAYER_LETTER_SILENT', "the quote keeps the text layer's %r (%s) and no note, value note or waiver names it: say what the layer prints and what the scan prints" % (m.group(0), name)))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2C2_FALSE_SENTENCE', 'the text holds a sentence that FP4 found false (%s)' % why))
    return out
