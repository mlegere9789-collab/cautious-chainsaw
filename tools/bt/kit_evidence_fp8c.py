"""FP8 fix lane C rules of the kit evidence checker (hooked in kit_evidence_check.py beside kit_evidence_fp7bR2.py).

FP8 (a uniform sample of 1,000 lines of the final tree 05c320ce, read by first and second readers who saw no earlier verdict) confirmed 35 defects. Lane C (us-2c-1d, us-2c-2d3d, us-3c-1d, us-3c-2d, us-6c,
us-cav) repaired its lines and probed the 26 groups for the families (fp8/fix/APPLIED-C.md):

    FP8C_FALSE_SENTENCE        (error, 0 hits in the 26 groups) a note, value note or waiver that holds a sentence that lane C found false against the source and rewrote (the table FALSE_SENTENCES: a rank the
                               report does not print, a page that is not the passage's, a waiver that says a page prints no day number where it prints one, ...)
    FP8C_NEGATIVE_UNSOURCED    (error since FP8 residual lane R3: 0 hits) a sentence that says a unit 'was not on the field on 1 July' and names no source for it (a report, an address, a page); the 3 lines of cs-cav that held it name their sources
    FP8C_COLUMN_ORDER_STOCK    (error since lane B rewrote the 43 lines of cs-cav: 0 hits in the 26 groups) the stock sentence 'misprints some names and the order of its two columns' on a line whose page is not p. 290 of OR27-2, the one page of the cs-cav lines whose layer
                               misprints the order of its columns (FP8 batch 009: 90 lines of cs-cav carried it; the second reader found it false for p. 291; lane B rewrote the 43 lines of p. 291)
    FP8C_WAIVER_QUOTE_UNPRINTED (error since FP8 residual lane R3: 0 hits) a phrase that a waiver puts in quotation marks and that no held text near the quote prints (the machinery of NOTE_QUOTE_UNPRINTED, applied to waive_rules and waive_numbers;
                               FP8 us-3c-1d:0295 had put words in quotation marks that the address does not print); the five lines of cs-art-2c that held it no longer quote the plan's short names

Lane R3 rewrote the lines listed in fp8/fix/FAMILIES-OTHER-C.json and promoted both rules to error."""
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('FP8C_FALSE_SENTENCE', 'FP8C_NEGATIVE_UNSOURCED', 'FP8C_COLUMN_ORDER_STOCK', 'FP8C_WAIVER_QUOTE_UNPRINTED')
LINE_CODES = CODES
GROUP_CODES = ()
FP8C_WARNING_CODES = ()          # promoted to error by FP8 residual lane R3 (DEC-FP8R3-PROMOTE): cs-cav:0117-0119 name their sources, cs-art-2c:0022, 0023, 0034, 0035, 0082 no longer quote the plan's short names; the 26 groups hold no hit

# (pattern, what the source prints)
FALSE_SENTENCES = [
    (re.compile(r"Captain Dyer"),
     "Merrill's report (OR27-1-R153 p. 523) prints 'Lieutenant Dyer, commanding Company G, was instantly killed in the engagement on the 2d, while Captain Fogg, Company H'"),
    (re.compile(r"puts the regiment near Gettysburg 'on the night of 1 July'"),
     "Walker's address (ME-GB-1898 p. 179) does not print 'on the night of 1 July'; it prints 'arriving at 7 o'clock that evening' and 'presently the stars became dimly visible'"),
    (re.compile(r"NY-GB-1900-v2 p\. 869\)"),
     "Weygant's account of the shell that injured Lieutenant Colonel Cummins stands on p. 870 of NY-GB-1900-v2 (the address begins on p. 869)"),
    (re.compile(r"The text prints weekday names, not day numbers, near the quote"),
     "Craft p. 9 prints 'Thursday evening, August 28' on the same page as the quote"),
    (re.compile(r"before the embarkation of 13-14 March 1862"),
     "Floyd prints that the regiment stayed at Camp Sackett after 14 March and embarked on 17 March 1862 (chapter XIV)"),
    (re.compile(r"The quote prints the name without the given name Nathaniel"),
     "the quote of us-cav:0129 is first person and prints no name; the heading of the report prints 'Col. Nathaniel P. Richmond'"),
    (re.compile(r"the arms issued after the muster of 8 September 1862"),
     "Stewart prints the organization of the regiment on 8 September 1862, not a muster of that day"),
    (re.compile(r"the brigade was not on the field on 1 July \(McKeen has it in action from 4 o'clock on 2 July\)"),
     "the 1 July absence is not McKeen's print; Caldwell (OR27-1-R077 p. 379) prints that the division arrived on the field on the morning of 2 July"),
    (re.compile(r"The quote prints the name in the heading of the entry a few lines above \(anchor\)"),
     "the quote of us-2c-2d3d:0557 does not print the name; the heading of the entry (the anchor) does"),
    (re.compile(r"\(\"Sabre and Bayonet\"\)"),
     "Page's p. 154 prints the title of Rodenbough's book as \"Saber and Bayonet\""),
    (re.compile(r"The one rank field cannot hold both, and this line does not choose between them"),
     "value.rank of us-3c-1d:0350 holds the commission and says so; the rank at capture (first sergeant) stands in value.note"),
]

_NOT_ON_FIELD = re.compile(r"\bnot on the field on 1 July\b")
_SENT_END = re.compile(r"(?<=[a-z0-9)'\"])\.\s+(?=[A-Z])")
_SOURCE_WORDS = re.compile(r"report|address|OR27|\bR\d{3}\b|history|\bp\. ?\d|\bpp\. ?\d|prints|says|has the|Hancock|Meade|Forster|Caldwell|Merritt|Gregg|Kilpatrick|ledger|Cabell|Alexander|Pendleton|Dearing|dates")
_COLUMN_STOCK = re.compile(r"misprints some names and the order of its two columns")


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def waiver_texts(o):
    out = []
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(('waive_rules.' + str(k), str(v)) for k, v in w.items())
    if isinstance(o.get('waive_numbers'), str):
        out.append(('waive_numbers', o['waive_numbers']))
    return out


def line_findings(o, src=None, start=None, end=None, lines=None, declared=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    text = ' '.join(_texts(o))
    for rx, why in FALSE_SENTENCES:
        if rx.search(text):
            out.append(('FP8C_FALSE_SENTENCE', 'the text holds a sentence that FP8 lane C found false against the source (%s)' % why))
    for sent in _SENT_END.split(text):
        if _NOT_ON_FIELD.search(sent) and not _SOURCE_WORDS.search(sent):
            out.append(('FP8C_NEGATIVE_UNSOURCED', "the sentence '%s' says the unit was not on the field on 1 July and names no source for it: name the report, address or page that prints the arrival" % sent.strip()[:100]))
            break
    if _COLUMN_STOCK.search(text) and not (o.get('source_id') == 'OR27-2' and o.get('printed_page') == 290):
        out.append(('FP8C_COLUMN_ORDER_STOCK', "the note says the OCR of the page misprints the order of its two columns: that holds only for p. 290 of OR27-2 (the layer of p. 291 reads its two columns in the printed order); say what the layer of this page does"))
    if src is not None and start is not None and waiver_texts(o):
        try:
            import kit_evidence_noteclaims as NC
            cx = NC.Ctx(o, src, start, end, lines, declared)
            for _c, msg in NC.quote_findings(o, cx, waiver_texts(o)):
                out.append(('FP8C_WAIVER_QUOTE_UNPRINTED', msg))
        except (KeyError, OSError, TypeError, AttributeError):
            pass
    return out
