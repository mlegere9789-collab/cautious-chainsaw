"""FP7 fix lane F3 mechanical rules of the kit evidence checker (groups cs-anderson, cs-art-1c, cs-art-2c, cs-art-3c, cs-cav, cs-hood, cs-johnson, cs-pender, cs-pickett, cs-rodes),
hooked in kit_evidence_check.py beside kit_evidence_fp2e3.py.

FP7 re-read the 427 lines that the FP5 fix lanes had edited (27 confirmed defects, 6.3 %) and 800 fresh control lines (33 confirmed defects, 4.12 %). The faults of lane F3 are almost all faults of a note or of
a quote against the text layer or the scan. The families below were probed over every line of the ten groups and, for the hits outside them, over the 26 groups (the ids found outside the ten groups are in
docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp7/fix/FAMILIES-OTHER-F3.json):

    FP7F3_NAME_QUOTE_NO_IMAGE_READ  a corrected quote (ocr_corrected) of OR27-2 or OR27-3 without image_read whose correction replaces only tokens that image_read can carry (a figure, an ordinal, a spelled number,
                                    a name token or a rank, state or designation word of the line): the scan is read at 300 dpi and the crop and the scan-record entry are kept (DEC-OCR-NAME, DEC-FP2Q-NAMEQUOTE).
                                    FP4C3_NAME_QUOTE_NO_IMAGE_READ covers OR27-1 only; the FP7 readers found the same fault on OR27-2 (cs-cav:0039 'Ridgely', cs-pender:0136 'McGowan', cs-hood:0171 '121'); the same logic
                                    is applied to OR27-2 and OR27-3
    FP7F3_LAYER_TOKEN_SILENT        a quote that keeps a token that the text layer misprints and that the FP7 readers found against the scan (table LAYER_TOKENS: 'a.nd', 'B.aker', '.volved', '{Cavalry)', 'M>issie',
                                    'Colmiel', ...) where no note, value note or waiver of the line names the layer's token, or where image_read.printed_reading (which says what the page prints) holds it
    FP7F3_FALSE_SENTENCE            a note, value note or waiver that holds a sentence that the second readers of FP7 found false or unsupported and that was rewritten (the table FALSE_SENTENCES names each
                                    and what the source prints), or the sentence 'The quote is this row's own printed label' on an image_row quote that holds figures of another row
"""
import bisect
import re

CODES = ('FP7F3_NAME_QUOTE_NO_IMAGE_READ', 'FP7F3_LAYER_TOKEN_SILENT', 'FP7F3_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP7F3_WARNING_CODES = ('FP7F3_NAME_QUOTE_NO_IMAGE_READ',)          # sixteen lines of cs-early, cs-heth and cs-mclaws (groups of other lanes) hold a hit (FAMILIES-OTHER-F3.json); the coordinator promotes the rule by emptying this tuple and the ADVISORY entry of kit_evidence_rules.py

# the text layer's tokens found against the scan by the FP7 readers: (layer token, what the scan prints)
LAYER_TOKENS = [
    ('a.nd', 'and'),                      # OR27-2 p. 619 (Wilcox: 'gallantry a.nd energy')
    ('B.aker', 'Baker'),                  # OR27-2 p. 290 (Hampton's brigade: 'Col. L. S. BAKER.')
    ('.volved', 'volved'),                # OR27-2 p. 573 (Lewis: 'de- .volved': a speck at the head of the line)
    ('{Cavalry)', '(Cavalry)'),           # OR27-2 p. 733 (Young: 'Cobb's Legion (Cavalry).')
    ('M>issie', 'Massie'),                # OR27-2 p. 288 (Nelson's Battalion: 'Capt. J. L. Massie.')
    ('Colmiel', 'Colonel'),               # OR27-2 p. 767 (Massie: 'Lieutenant-Colonel')
    ('Riclimond', 'Richmond'),            # OR27-2 p. 288 ('2d Richmond (Virginia) Howitzers')
    ('Ridgcly', 'Ridgely'),               # OR27-2 p. 290 ('Maj. Ridgely Brown.')
    ('MeGowan', 'McGowan'),               # OR27-2 p. 656 ('S. McGowan')
    ('tmdor', 'under'),                   # OR27-2 p. 656 ('the latter under command of Col. A. Perrin')
]
_TOKEN_RX = [(w, s, re.compile(r'(?<![A-Za-z0-9])' + re.escape(w) + r'(?![A-Za-z0-9])')) for w, s in LAYER_TOKENS]

# (pattern, what the source prints): sentences found false or unsupported by the second readers of FP7 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"the sentence before the quoted words speaks of 'my regiment'"),
     "'my regiment' stands in the same sentence as the quote, before the quoted words ('The left wing of my regiment, Maj. T. J. Hardin commanding'); the sentence before it prints no regiment (OR27-2 p. 634)"),
    (re.compile(r"The index of OR27-3 heads the battery as 'Crenshaw's \(William G\.\) Artillery'"),
     "the index of OR27-3 (p. 1098) prints 'Crenshaw's (W. G.) Artillery. See Virginia Troops, Confederate.'; the form '(William G.)' is not in OR27-3"),
    (re.compile(r"The end 2 August is printed in the statement"),
     "the quoted statement prints no date; 2 August is the dateline of Garnett's report (No. 554), about 8,600 characters before it (OR27-2 p. 652)"),
    (re.compile(r"The quoted passage and its anchors give no day; 1 July 1863 is the span the statement describes, not a day the report prints near the quotation"),
     "Green's report prints 'Leaving York on Tuesday morning [June 30] ... on Wednesday afternoon' and 'Thursday evening, July 2' (OR27-2 p. 497): the day is reckoned in the report"),
    (re.compile(r"and fought that afternoon \('In this battle"),
     "Sheffield prints 'On the morning of the 2d ultimo' the march and 'After lying in line of battle a half hour, we were ordered forward'; no afternoon and no hour of the fight (OR27-2 pp. 395-396)"),
    (re.compile(r"the assault in the evening of 2 July|command passed to Dungan, in the evening of 2 July"),
     "Jones prints 'until about 4 p. m.' and 'the lateness of the hour at which the advance was made, the darkness in the woods'; Johnson prints 'it was dark' and 'the assault that night' (OR27-2 pp. 504, 531-532)"),
    (re.compile(r"\(Morris Artillery: Carter p\. 603, casualty table p\. 342\)"),
     "Carter's report p. 603 names Captain Page and Page's battery, not Morris Artillery; the name is printed in the organization table (p. 287) and the casualty table (p. 342)"),
    (re.compile(r"when it stayed at Hanover Junction"),
     "Longstreet's passage (OR27-2 p. 362) prints nothing of Hanover Junction; the fact is on Taylor's line (SHSP-04 p. 85, cs-pickett:0053)"),
    (re.compile(r"The Addenda return gives the same battalion 2 killed, 6 wounded, 8 in all"),
     "the Addenda return (OR27-2 p. 341) heads the row 'Artillery Battalion.' (Carrington's, Garber's, Green's and Tanner's batteries) and prints no battalion name"),
    (re.compile(r"The quote prints the name without the given name Joseph"),
     "the quote (Lambeth's report p. 591) prints no name of the new commander, only 'myself'; the name stands in the heading and the signature"),
]
_OWN_LABEL = re.compile(r"The quote is this row's own printed label")


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def _lev(a, b):
    """edit distance of two short strings"""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def foreign_figures(quote, row):
    """the figures of the quote that are no figure of the row (nor a layer misreading of one within two characters): the quote holds the figures of another row"""
    rows = [str(x) for x in (row or []) if isinstance(x, int)]
    out = []
    for tok in (quote or '').split():
        if not re.fullmatch(r'[.,;:]*\d[\d,.]*[.,;:]*', tok):
            continue                                                # a regiment number ('32d', '1st') or a word is no figure of a row
        d = re.sub(r'[^\d]', '', tok)
        if d and rows and not any(_lev(d, r) <= 1 for r in rows):
            out.append(tok)
    return out


def name_quote_no_image_read(o, src):
    """True when the line corrects, without image_read, only tokens that image_read can carry (a figure, an ordinal, a spelled number, a name token of the line or a rank, state or designation word) and at least one token differs by more than a mark"""
    try:
        import kit_evidence_digitread as DR
    except ImportError:
        return False
    quote = o.get('quote')
    if not (isinstance(quote, str) and quote and isinstance(o.get('offset'), int)):
        return False
    r = src.fuzzy(quote, o['offset'], radius=300)
    if not r:
        return False
    k = bisect.bisect_left(src.nmap, r['start'])
    e = bisect.bisect_right(src.nmap, r['end'] - 1)
    ocr = src.ntext[k:e].strip()
    if not any(h['start'] == o['offset'] for h in src.locate(ocr)):
        return False
    pool = DR.name_pool(o)
    carryable = False
    for a, b, t in DR.token_diff(ocr, quote):
        if t != 'replace':
            return False
        if re.sub(r'[\W_]', '', a).casefold() == re.sub(r'[\W_]', '', b).casefold():
            continue
        if DR.change_ok(a, b) or DR.change_numberword_ok(a, b) or DR.change_name_ok(a, b, pool):
            carryable = True
        else:
            return False                                            # a word the line does not state: the note names it (image_read cannot carry it)
    return carryable


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    ir = o.get('image_read') if isinstance(o.get('image_read'), dict) else None
    if (src is not None and o.get('source_id') in ('OR27-2', 'OR27-3') and o.get('quote_mode') == 'ocr_corrected' and ir is None and quote
            and isinstance(o.get('offset'), int)):
        try:
            if name_quote_no_image_read(o, src):
                out.append(('FP7F3_NAME_QUOTE_NO_IMAGE_READ', "the quote corrects a name, figure, ordinal or number word of the text layer that the line states, without image_read: read the scan at 300 dpi, store the crop and the scan-record entry (DEC-OCR-NAME, DEC-FP2Q-NAMEQUOTE)"))
        except Exception:
            pass
    printed = ir.get('printed_reading') if ir else None
    for w, s, rx in _TOKEN_RX:
        in_quote = bool(rx.search(quote))
        in_printed = isinstance(printed, str) and bool(rx.search(printed))
        if in_printed:
            out.append(('FP7F3_LAYER_TOKEN_SILENT', "image_read.printed_reading holds %r, a misprint of the text layer (the scan prints %r): printed_reading says what the page prints" % (w, s)))
        elif in_quote and not any(w in t for t in texts):
            out.append(('FP7F3_LAYER_TOKEN_SILENT', "the quote keeps the text layer's %r where the scan prints %r and no note, value note or waiver names the layer's token: name both, or correct the quote with image_read" % (w, s)))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP7F3_FALSE_SENTENCE', 'the text holds a sentence that FP7 found false or unsupported (%s)' % why))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('quote_mode') == 'image_row' and _OWN_LABEL.search(o.get('note') or '') and isinstance(v.get('row'), list):
        bad = foreign_figures(quote, v['row'])
        if bad:
            out.append(('FP7F3_FALSE_SENTENCE', "the note says the quote is this row's own printed label, but the quote holds the figures %s that are no figure of the row %s: the layer lost the row's label (DEC-QC21-ROWLABEL)" % (', '.join(bad), v['row'])))
    return out
