"""FP6 fix lane E3 mechanical rules of the kit evidence checker (groups cs-anderson, cs-art-1c, cs-art-3c, cs-cav, cs-early, cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-rodes, cs-art-2c),
hooked in kit_evidence_check.py beside kit_evidence_fp2d3.py.

FP6 re-read the 427 lines that the FP5 fix lanes had edited (27 confirmed defects) and 800 fresh control lines (33 confirmed defects, 4.12 %). The faults of lane E3 are almost all faults of a note or of a quote
against the text layer or the scan. The families below repeat across the lines of the groups and were probed over every line of the 26 groups (the hits outside the eleven groups are in
docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp6/fix/FAMILIES-OTHER-E3.json):

    FP6E3_TOTAL_LABEL_IN_BLOCK     an image_row line of a Total row whose note says that the text layer lacks the row label where the layer prints the label Total in the block of the brigade (between the
                                   heading that is the quote and the next heading): say that the layer prints the label and has the figures detached, scrambled or dropped (DEC-QC21-ROWLABEL)
    FP6E3_CORPS_TOTAL_LABEL        an image_row line of a Total row of a corps in the abstract of the strength (label_read 'Total ... Corps') whose note gives 'lacks most division labels' as the reason: the layer prints
                                   Total with the figures of the row in order, and the quote is the corps heading because Total alone is not unique on the page
    FP6E3_FALSE_SENTENCE           a note, value note or waiver that holds a sentence that the second readers of FP6 found false or unsupported and that was rewritten (the table FALSE_SENTENCES names each and what the
                                   source prints)
    FP6E3_RANK_PRINTED_LT          a value.rank_printed in the form 'Lt. Col.': the volumes print Lieut. Col. and Lieutenant-Colonel and no Lt.
    FP6E3_PRINTED_NOT_IN_QUOTE     a guns line whose value.pieces[].printed is not a run of the quote or of an anchor (the field is for the printed words; a gloss belongs to value.note)
    FP6E3_MISPRINT_QUOTE_SILENT    a quote that keeps a misprint of the text layer that the second readers found against the scan (the table MISPRINTS: behwiging, woimded, {Louisiana), ...) where the line carries no
                                   image_read and the note does not give the layer's reading
    FP6E3_OFFSET_IN_WORD           an image_row line whose offset is in the middle of a word of the text layer (the row of the quote is the previous row)
"""
import difflib
import re

CODES = ('FP6E3_TOTAL_LABEL_IN_BLOCK', 'FP6E3_CORPS_TOTAL_LABEL', 'FP6E3_FALSE_SENTENCE', 'FP6E3_RANK_PRINTED_LT', 'FP6E3_PRINTED_NOT_IN_QUOTE', 'FP6E3_MISPRINT_QUOTE_SILENT', 'FP6E3_OFFSET_IN_WORD')
LINE_CODES = CODES
GROUP_CODES = ()
FP6E3_WARNING_CODES = ('FP6E3_PRINTED_NOT_IN_QUOTE',)          # two lines of other groups hold a hit (FAMILIES-OTHER-E3.json); the coordinator promotes the rule by emptying this tuple and the ADVISORY entry of kit_evidence_rules.py

LOST = re.compile(r'lacks (?:this|the|most) row labels?|lacks this row label or misreads')
DIVLOST = re.compile(r'lacks most division labels|lacks the division labels of the rows')
TOTAL_TOKEN = re.compile(r'\bTota[l1IJ]t?\b')
# the end of the block of a brigade in the text layer: the next heading (as the layer misprints it too), a battery or battalion row, the title of a division or corps
BLOCK_END = re.compile(r"\b[A-Za-z]{1,3}[a-z]?[gj]ade\b|Brigaxie|Brifjad|Briyade|Briqade|Brigad|\bbattery\b|Artillery\s+Battalion|Artillery\s+\(|Corps|DIVISION|division", re.I)
# (pattern, what the source prints): sentences found false or unsupported by the second readers of FP6 and rewritten
FALSE_SENTENCES = [
    (re.compile(r'the OCR prints howitzer>s'), "the text layer breaks the word at the line end as 'howitz-' and 'ers' (OR27-2 p. 437); the string 'howitzer>' occurs nowhere in the volume"),
    (re.compile(r"Hart's battery was with Imboden's force that day"), "Eshleman's sentence puts Hart's battery between the two roads beside Moore of Garnett's battalion and names 'a few guns of General Imboden's command' separately (OR27-2 p. 437)"),
    (re.compile(r'The OCR misses the J\. of the name'), "the text layer prints 'Maj. Gen. J.' at the end of the heading and 'E. B. Stuart.' after 'division.' (OR27-2 p. 290)"),
    (re.compile(r'it also names Trimble, wounded on 3 July'), "Longstreet's list prints no day for either wound (OR27-2 p. 362); Engelhard has Trimble wounded on 3 July"),
    (re.compile(r"The tier is inferred because the quote is the row's bare regiment label, which also names an infantry regiment"), "the rows of the return are one structure under one title and brigade headings; the bare label rows of pp. 334-335 stand at one tier"),
    (re.compile(r'Rodes on the evening of 1 July|up to the evening of 1 July'), "Rodes's narrative of 1 July prints no hour and no 'evening' for the sentence about renewing the attack (OR27-2 p. 555)"),
    (re.compile(r"The OCR of this page lacks most row labels; the quote is the nearest printed label and the row was read from the scan"), "the layer of p. 714 prints most row labels (it loses 1st South Carolina, Cobb's, the 5th and the 10th Virginia)"),
    (re.compile(r'Wilcox\'s report of the afternoon of 3 July'), "the report prints no time of day for the sentence; its only hour on 3 July is about 3.20 p. m. for the cannonade (OR27-2 p. 619)"),
]

# misprints of the text layer kept in a quote: (misprint, what the scan prints)
MISPRINTS = [
    ('behwiging', 'belonging'),
    ('woimded', 'wounded'),
    ("Whitw(n'th", 'Whitworth'),
    ('{Louisiana)', '(Louisiana)'),
    ('tinder', 'under'),
    ('Nieholls', 'Nicholls'),
]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def _alnum(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())


def _norm_heading(q):
    try:
        import kit_evidence_fp2d3 as D3
        for bad, good in D3.HEADINGS:
            if (q or '').startswith(bad):
                return good
    except Exception:
        pass
    return q or ''


def total_in_block(raw, off, quote, label):
    """the position of the label Total that the text layer prints in the block that begins at the heading that is the quote (up to the next heading, a battery or battalion row, at most 1,500 characters), else None;
    the quote must be the heading of the brigade of the row (a word of the brigade in label_read, as the layer prints or misprints it)"""
    if not isinstance(raw, str) or not isinstance(off, int):
        return None
    m0 = re.search(r'\((.*?)\)', label or '')
    words = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", m0.group(1))] if m0 else []
    qn = _alnum(_norm_heading(quote))
    if not words or not any(w in qn for w in words):
        return None
    start = off + max(3, len(quote or ''))
    m = BLOCK_END.search(raw, start, off + 1500)
    end = m.start() if m else off + 1500
    t = TOTAL_TOKEN.search(raw, off, end)
    return t.start() if t else None


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    all_text = ' '.join(_texts(o))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    label = re.sub(r'\(.*?\)', '', v.get('label_read') or '').strip()
    page = o.get('printed_page')
    raw = getattr(src, 'raw', None)
    if o.get('quote_mode') == 'image_row' and label.lower().startswith('total') and LOST.search(note):
        if total_in_block(raw, o.get('offset'), o.get('quote'), v.get('label_read')) is not None:
            out.append(('FP6E3_TOTAL_LABEL_IN_BLOCK', "the note says that the text layer lacks the row label, but the layer prints the label Total in the block of the brigade: say that the layer prints the label and has the figures detached, scrambled or dropped (DEC-QC21-ROWLABEL)"))
    if o.get('quote_mode') == 'image_row' and re.match(r'Total .*Corps', v.get('label_read') or '') and DIVLOST.search(note):
        out.append(('FP6E3_CORPS_TOTAL_LABEL', "the row is the Total of a corps: the layer prints Total with the figures in order and the quote is the corps heading, because Total alone is not unique; 'lacks most division labels' is not the reason"))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP6E3_FALSE_SENTENCE', 'the text holds a sentence that FP6 found false or unsupported (%s)' % why))
    if page == 346 and o.get('source_id') == 'OR27-2' and re.search(r'The OCR of the cavalry page lacks most row labels', all_text):
        out.append(('FP6E3_FALSE_SENTENCE', "the layer of p. 346 prints most row labels, damaged in places (fith Virjnnia, nth Virginia*, the battery rows); it loses 7th, 12th Virginia and the 35th Virginia Battalion"))
    if page == 716 and re.search(r'the OCR text of the table lacks most row labels', all_text):
        out.append(('FP6E3_FALSE_SENTENCE', "the layer of p. 716 prints all row labels but two (1st North Carolina and Cobb's), some damaged (Oriffin's, McOrpgor'.s)"))
    rp = v.get('rank_printed')
    if isinstance(rp, str) and re.match(r'Lt\.', rp) and o.get('source_id') in ('OR27-2', 'OR27-3'):
        out.append(('FP6E3_RANK_PRINTED_LT', "rank_printed %r: the volumes print Lieut. Col. (the table) and Lieutenant-Colonel (the reports), never Lt. Col.: give the rank as the quote, an anchor or the table row prints it (DEC-QC22-RANKFORM)" % rp))
    if o.get('field') == 'guns' and o.get('basis') == 'report_text' and not o.get('quote_mode') and not o.get('waive_numbers'):
        hay = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        htoks = [_alnum(t) for t in re.findall(r'\S+', hay)]
        for p in v.get('pieces') or []:
            pr = p.get('printed') if isinstance(p, dict) else None
            if not (isinstance(pr, str) and pr):
                continue
            miss = [w for w in re.findall(r"[A-Za-z]{3,}", pr) if not any(w.lower().rstrip('s') in t or difflib.SequenceMatcher(None, w.lower(), t).ratio() >= 0.75 for t in htoks)]
            if miss:
                out.append(('FP6E3_PRINTED_NOT_IN_QUOTE', "value.pieces[].printed %r holds %s, which neither the quote nor an anchor prints: the field is for the printed words, the gloss belongs to value.note" % (pr, ', '.join(miss))))
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    for bad, good in MISPRINTS:
        if bad in q and 'image_read' not in o and bad not in note:
            out.append(('FP6E3_MISPRINT_QUOTE_SILENT', "the quote keeps the text layer's %r where the scan prints %r and the note does not give the layer's reading: name both, or correct the quote with image_read" % (bad, good)))
    if o.get('quote_mode') == 'image_row' and isinstance(raw, str) and isinstance(o.get('offset'), int) and o['offset'] > 0 and raw[o['offset'] - 1].isalnum() and q[:1].isalnum():
        out.append(('FP6E3_OFFSET_IN_WORD', "the offset is in the middle of a word of the text layer (%r): the quote found there is the tail of the previous row's label" % raw[max(0, o['offset'] - 8):o['offset'] + 12]))
    return out
