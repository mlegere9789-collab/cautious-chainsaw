"""FP5 fix lane D2 rules of the kit evidence checker (groups us-2c-1d, us-3c-1d, us-3c-2d, us-5c, us-6c, us-11c, us-12c, army-hq), hooked in kit_evidence_check.py beside kit_evidence_fp2c5.py.

FP5 re-read the lines that the FP4 lanes changed and 500 fresh control lines; its second readers confirmed defects and borderline lines in the eight groups of lane D2. The families below repeat as a
template and were probed over every line of the 26 groups (hits outside the eight groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp5/fix/FAMILIES-OTHER-D2.json):

    FP2D2_FALSE_SENTENCE             a note, value note or waiver that holds one of the sentences that the second readers of FP5 found false and that were rewritten (the table FALSE_SENTENCES names each
                                     and what the source prints)
    FP2D2_QUOTE_LAYER_WORD_SILENT    an exact-mode quote (no ocr_corrected, image_row or image_read) that keeps a word the text layer damaged (the table LAYER_WORDS: 'hrigade' for 'Brigade', 'oflBcer' for
                                     'officer', 'inarches', 'tbe' ...) where no note, value note or waiver names the word (DEC-QC24A-SCANNOTE)
    FP2D2_AGGREGATE_CELL_BLOT        a line of the July 31 abstract (OR27-1 p. 152) whose row carries, in the column aggregate_present, one of the readings of the two cells that are halftone blots on the held
                                     scan (Second Army Corps 8,9?3, Sixth Army Corps 15,51?): the cell is carried as an open gap with both candidates, the column left empty (DEC-FP5D2-BLOT)
    FP2D2_ROSTER_ROW_DAY_UNNAMED     an officer line of the roster of the 140th Pennsylvania (the source of this group that holds the regimental roster and the rosters of its companies) whose value names an event
                                     (wounded, captured) and whose note does not name the roster passage that prints the man's day: the company roster or the field and staff roster (DEC-QC20-LISTDAY)

The rules stand at error with no hit in the 26 groups after the lane's edits."""
import re

CODES = ('FP2D2_FALSE_SENTENCE', 'FP2D2_QUOTE_LAYER_WORD_SILENT', 'FP2D2_AGGREGATE_CELL_BLOT', 'FP2D2_ROSTER_ROW_DAY_UNNAMED')
LINE_CODES = CODES
GROUP_CODES = ()
FP2D2_WARNING_CODES = ()          # promoted to error by the coordinator after FP5 (DEC-FP5-PROMOTE)

# the layer's damaged words that exact-mode quotes of the eight groups kept: the word and the word the page prints
LAYER_WORDS = {'hrigade': 'Brigade', 'oflBcer': 'officer', 'inarches': 'marches', 'tbe': 'the', 'Eichmond': 'Richmond'}

# the two cells of the July 31 abstract (OR27-1 p. 152) that are blots on the held scan: the readings the layer or the first readers gave
BLOT_CELLS = {'second army corps': (8933, 8983), 'sixth army corps': (15513, 15518)}

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP5 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"Third Brigade of the Second Division as the OCR prints it"),
     "OR27-1 p. 175 prints the Third Brigade (Zook, Fraser) under FIRST DIVISION (Caldwell); the SECOND DIVISION (Gibbon, Harrow) heading comes after it"),
    (re.compile(r"Selfridge, OR27-1-R281 p\. 802"),
     "Selfridge's sentences 'arriving there on the evening of the 1st instant' and 'commenced making breastworks' stand on p. 803 of OR27-1, not on p. 802"),
    (re.compile(r"the heading's 1 July holds no service of this man"),
     "a line whose span begins on 1 July says that the heading's 1 July holds no service of the man: the span is the roster heading's and no service on 1 July is claimed (the 140th Pennsylvania reached the field on the morning of 2 July, Fraser, OR27-1-R088 p. 394)"),
    (re.compile(r"under the battalion"),
     "the organization table (OR27-1 p. 157) prints '63d New York (two companies)' and '69th New York (two companies)'; the word battalion is not printed for them"),
    (re.compile(r"puts it about the middle of April|or about the middle of April 1863\)|alternative B, about the middle of April|Company I, this line: about the middle of April|(?<!after )about the middle of April 1863; a Company I account|in place of the A tents, about the middle of April 1863"),
     "Muffly p. 760 prints that the paymaster paid his first visit about the middle of April and that the coats were packed, the tents and the rifles exchanged a few days later"),
    (re.compile(r"scan reads \"32d\"|the scan reads '32d'"),
     "OR27-1 p. 179: the first digit of the row label 32d Massachusetts is over-inked on the held scan (302 ppi) and reads 3 or 8; it is not read from the scan"),
    (re.compile(r"The OCR lost the row label of \d+\w* United States; the quote is the OCR's reading of the heading of the block it belongs to, which the OCR prints as \"Col\. HAHHiBAii Day"),
     "the text layer of the block of Day's brigade (OR27-1 p. 179) prints two damaged labels ('fifh TTnitftd StatP<!', 'tath TTnited States') that it does not let one assign to a row"),
    (re.compile(r"The OCR lost the row label \"1st Massachusetts\""),
     "the text layer of OR27-1 p. 178 prints the label of the row damaged ('iRt. M^v^sfl^h^isf^tts')"),
    (re.compile(r"The report names him only as \"Captain McKee\""),
     "the report of the 2d U. S. Infantry (OR27-1 p. 647) prints 'Capt. S. A. McKee, acting field officer'"),
    (re.compile(r"The first report of Ayres prints no day before the quote"),
     "Ayres' first report (OR27-1 p. 634) prints 'the night of July 1 and 2' in its second sentence, before the quote"),
    (re.compile(r"(?s)does not name the unit by itself.{0,600}reverse face of the monument prints"),
     "the front face of the 120th New York monument (NY-GB-1900-v2 p. 813) prints the regiment, brigade, division, corps and 'the second day of July, 1863' above the casualties; the text layer lost those lines"),
    (re.compile(r"the report prints \"On the morning of July 3\" and \"the morning of July 4\" in the paragraph before the quoted sentence"),
     "Taylor's report (OR27-1 p. 506-507): the paragraph immediately before the quoted sentence prints 'On the morning of the 5th'; the 3 July and 4 July sentences stand one paragraph earlier"),
]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for it in (v.get('items') or v.get('weapons') or []):
        if isinstance(it, dict) and isinstance(it.get('note'), str):
            out.append(it['note'])
    if isinstance(o.get('role'), str):
        out.append(o['role'])
    if isinstance(v.get('role'), str):
        out.append(v['role'])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def _distance_false(o, text):
    """the 'about 7,000 characters' of Birney's report counted from two quotes that stand 5,100 and 5,900 characters before the next 'July 3' (OR27-1 p. 484)"""
    return o.get('source_id') == 'OR27-1' and o.get('offset') in (1693061, 1693878) and 'about 7,000 characters' in text


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2D2_FALSE_SENTENCE', 'the text holds a sentence that FP5 found false (%s)' % why))
    if _distance_false(o, all_text):
        out.append(('FP2D2_FALSE_SENTENCE', "the text says the next 'July 3' of Birney's report stands about 7,000 characters after the quote; it stands 5,100 (offset 1693878) or 5,900 (offset 1693061) characters after it (OR27-1 p. 484)"))
    if o.get('quote_mode') not in ('ocr_corrected', 'image_row') and not o.get('image_read'):
        for w, right in LAYER_WORDS.items():
            if re.search(r'(?<![A-Za-z])' + re.escape(w) + r'(?![A-Za-z])', quote) and w not in all_text:
                out.append(('FP2D2_QUOTE_LAYER_WORD_SILENT', "the quote keeps the text layer's damaged word %r (a misprint of %r) and no note, value note or waiver says so: say that the layer prints it" % (w, right)))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    cols, row = v.get('row_columns'), v.get('row')
    if o.get('as_of') == '1863-07-31' and isinstance(cols, list) and isinstance(row, list) and 'aggregate_present' in cols and len(cols) == len(row):
        cell = row[cols.index('aggregate_present')]
        label = str(v.get('label_read') or '').lower()
        for key, bad in BLOT_CELLS.items():
            if key in label and cell in bad:
                out.append(('FP2D2_AGGREGATE_CELL_BLOT', 'the aggregate cell of the %s row on OR27-1 p. 152 is a halftone blot (3 or 8) on the held scan: carry it as an open gap with both candidates and leave the column empty, do not store %s' % (key, cell)))
    if o.get('field') == 'officer' and o.get('source_id') == 'us-2c-1d:0272' and v.get('event') in ('wounded', 'captured'):
        n = o.get('note') or ''
        if not re.search(r"Roster of Company [A-K]|Field and Staff roster", n):
            out.append(('FP2D2_ROSTER_ROW_DAY_UNNAMED', "the note does not name the roster passage (the roster of the company or the field and staff roster, with its page) that prints the man's day: say what his own row prints"))
    return out
