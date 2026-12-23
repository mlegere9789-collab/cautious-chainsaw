"""FP5 fix lane D3 mechanical rules of the kit evidence checker (groups cs-art-3c, cs-cav, cs-early, cs-heth, cs-rodes, cs-anderson, cs-art-2c, cs-hood, cs-johnson, cs-mclaws, cs-pender, cs-pickett),
hooked in kit_evidence_check.py beside kit_evidence_fp2aa.py.

FP5 re-read the lines that the FP4 lanes had edited, 151 page-only edits and 500 fresh control lines (12 defects, 2.40 %) and confirmed 30 defects and 105 borderline lines. The families below repeat in the lines of lane D3
and were probed over every line of the 26 groups (the hits outside the twelve groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp5/fix/FAMILIES-OTHER-D3.json; the 26 groups hold none of them besides the twelve):

    FP2D3_NOTE_GENERIC_OCR         a corrected quote (ocr_corrected) without image_read whose note is the bare template 'The OCR of this page is corrected from the scan.': the note names neither the
                                   text layer's word nor the scan's (DEC-FP4C3-IMAGEREAD: a note that corrects a word of the quote names both readings; 114 lines of the table of the organization of the army)
    FP2D3_ORG31_RANGE              a note that cites the organization table of 31 July 1863 as 'OR27-3 (Correspondence, pp. 1058-N)' with N other than 1065: the table begins on p. 1058 and ends on p. 1065 above the
                                   abstract of the return for July (12 notes cited pp. 1058-1063)
    FP2D3_WAIVER_YOUNG_RANK        a text of a line of the report OR27-2-R551 (Report of Capt. J. J. Young, quartermaster Twenty-sixth North Carolina Infantry, p. 645) that calls the writer 'Colonel Young': a waiver
                                   states a fact about the source and names the writer's printed rank (Captain)
    FP2D3_FALSE_SENTENCE           a note, value note or waiver that holds a sentence that the second readers of FP5 found false and that was rewritten (the table FALSE_SENTENCES names each and what the source prints)
    FP2D3_TOTAL_LABEL_PRINTED      an image_row line whose note says that the text layer lacks the row label where the layer prints the label Total followed by the figures of the row (the first six tokens after it hold at
                                   least two of the row's figures in order): say that the layer prints the label and why the quote is a heading (DEC-QC21-ROWLABEL, DEC-FP4C3-HEADINGS)
    FP2D3_HEADING_MISPRINT_SILENT  an image_row line whose quote is the text layer's misprint of a heading of the table (the table HEADINGS: 'Nicliolls' Brigade.', 'Doles' Bngade.', 'Iverson''s Bmgade.', ...) and whose note
                                   does not give the layer's reading: the note says what the scan prints
"""
import re

CODES = ('FP2D3_NOTE_GENERIC_OCR', 'FP2D3_ORG31_RANGE', 'FP2D3_WAIVER_YOUNG_RANK', 'FP2D3_FALSE_SENTENCE', 'FP2D3_TOTAL_LABEL_PRINTED', 'FP2D3_HEADING_MISPRINT_SILENT')
LINE_CODES = CODES
GROUP_CODES = ()
FP2D3_WARNING_CODES = ('FP2D3_TOTAL_LABEL_PRINTED',)          # warning: cs-art-1c:0070 (another lane's group) is a hit, listed in fp5/fix/FAMILIES-OTHER-D3.json; the coordinator promotes it by emptying this tuple and the ADVISORY entry of kit_evidence_rules.py

GENERIC = 'The OCR of this page is corrected from the scan.'
ORG31 = re.compile(r'OR27-3 \(Correspondence, pp\. 1058-(\d+)\)')
YOUNG = re.compile(r"\bColonel Young's (?:letter|report)")

# (pattern, what the source prints): sentences found false or unsupported by the second readers of FP5 and rewritten
FALSE_SENTENCES = [
    (re.compile(r'The period covers the fights at Brandy Station, Aldie, Middleburg and Upperville'),
     "the heading of the return prints only 'from June 9 to August 1, 1863, inclusive' and a footnote to the inclosure to Stuart's report (OR27-2 p. 334); the inclosures (R565 pp. 712-714) print separate returns"),
    (re.compile(r'McClellan prints no day for the fight at Fairfield'),
     "McClellan p. 348 footnote 1 prints 'The actual loss of the regiment on the 3d of July' of the 6th United States Cavalry, the regiment beaten in the fight"),
    (re.compile(r"the report has the brigade move at 4 o'clock on the morning of the 2d"),
     "Kershaw's report prints 'The command was ordered to move at 4 o'clock on the morning of the 2d, but did not leave camp until about sunrise' (OR27-2-R432 p. 366)"),
    (re.compile(r'is the figure supplied by the brigade|figure supplied by the brigade, division or corps commander'),
     "the page does not say whose figure a brigade total is; the preface of the Addenda says only that the differences are due to disagreement between Guild's statement and the numbers reported by the commanders"),
    (re.compile(r"it includes Carter's artillery battalion|Poague's artillery battalion of the Third Corps"),
     "pp. 342 and 345 print only 'Artillery Battalion.' over the batteries; the commanders' names are those of the organization table (pp. 287, 290)"),
    (re.compile(r'four of five regimental commanders were wounded on the first day'),
     "Wilcox's report prints 'four were wounded in this first day's battle': the brigade's first day of fighting, 2 July (OR27-2-R537 p. 619)"),
    (re.compile(r'Total of the five brigades \(the original omits the artillery\)'),
     "the dagger note 'The original omits the artillery serving with the division.' belongs to the title of Appendix B; the Total* of Appendix A carries 'See also p. 342.' (OR27-2 p. 562)"),
    (re.compile(r'the volume spells the name Harmon'),
     "the scan of Clark vol. 1 is not held: the text layer prints Harmon, the Official Records print Harman"),
    (re.compile(r"(?<!layer of )the report OR27-2-R\d+ prints no undamaged name of the unit \(Stonewall's\)"),
     "the text layer of the report prints no undamaged name of the Stonewall brigade; the scan prints the heading 'Stonewall Brigade.' (the waiver speaks of the layer)"),
    (re.compile(r'The quote is the word Total after the last row label'),
     "the quote is the layer's run of the row's own label and figures"),
    (re.compile(r"'At early dawn the Federal cavalry forced the passage of the Rappahannock'"),
     "Clark vol. 1 p. 423 prints 'At early dawn the Federal cavalry, with infantry supports, forced the passage of the Rappahannock'"),
    (re.compile(r'Supplied in the autumn of 1862'),
     "neither Sutton nor McLaurin prints a season; the passage prints no date"),
    (re.compile(r"The OCR of the table lacks the row labels(?=[\s\S]*The row is that of the 2d Louisiana)"),
     "the layer prints '2(1 Louisiana' as the label of the 2d Louisiana row and 'Total*' (OR27-3 p. 1015)"),
]

# heading misprints of the text layer that stand as the quote of an image_row line: (garbled quote, what the scan prints)
HEADINGS = [
    ("Nicliolls' Brigade.", "Nicholls' Brigade."),
    ("Doles' Bngade.", "Doles' Brigade."),
    ("Iverson''s Bmgade.", "Iverson's Brigade."),
    ("DanieVs Brigade.", "Daniel's Brigade."),
    ("O'NeaVs Brigade.", "O'Neal's Brigade."),
    ("Perry''s Brigade.", "Perry's Brigade."),
    ("F. Lcr'a Brigade.", "Fitz. Lee's Brigade."),
    ("Wright's Brigade,", "Wright's Brigade."),
    ("Pen-ifs Brigade.", "Perry's Brigade."),
    ("WrighVs Brigade.", "Wright's Brigade."),
    ("Broe'kenbrough^s Brigade.", "Brockenbrough's Brigade."),
    ("Davis^ Brigade.", "Davis' Brigade."),
    ("Hays' Briyade.", "Hays' Brigade."),
    ('Hays" Brigade.', "Hays' Brigade."),
    ("Smith's Brigaxie.", "Smith's Brigade."),
    ("Benniag's Brifjadt'.", "Benning's Brigade."),
    ('SteicarVs Brigade.', "Steuart's Brigade."),
    ('StetiarVs Brigade.', "Steuart's Brigade."),
    ("Jones'' Brigade.", "Jones' Brigade."),
    ("Rodes' Brigade [O'NeaVs].", "Rodes' Brigade [O'Neal's]."),
    ("Mahone'^s Brigade.", "Mahone's Brigade."),
    ('Lane^s Brigade.', "Lane's Brigade."),
    ('Thomas" Brigade.', "Thomas' Brigade."),
    ('Scales" Brigade.', "Scales' Brigade."),
    ("Second {Lane's) Brigade.", "Second (Lane's) Brigade."),
    ("Eobertson'^s Brigade.", "Robertson's Brigade."),
    ('ir. H. F. Lee 8 Brigade.', "W. H. F. Lee's Brigade."),
    ("W. H. F. Lee's lirigade.", "W. H. F. Lee's Brigade."),
    ('First {Petfigrew^s) Brigade.', "First (Pettigrew's) Brigade."),
    ("Second {Brockenbrough's) Brigade.", "Second (Brockenbrough's) Brigade."),
    ("Tliird [Archer's) Brigade.", "Third (Archer's) Brigade."),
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
    for k in ('waive_rules',):
        w = o.get(k)
        if isinstance(w, dict):
            out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def _figs(row):
    out = []
    for x in row or []:
        if isinstance(x, int) and not isinstance(x, bool):
            out.append('{:,}'.format(x) if x >= 1000 else str(x))
    return out


def total_label_printed(raw, off, label, row):
    """(position, tokens) where the text layer prints the label Total with the figures of the row (the first six tokens after it hold at least two of them in order), else None"""
    lab = re.sub(r'\(.*?\)', '', label or '').strip()
    if not lab.lower().startswith('total') or not isinstance(raw, str) or not isinstance(off, int):
        return None
    fs = _figs(row)
    need = min(2, len(set(fs)))
    if need < 2:
        return None
    win = raw[max(0, off - 400):off + 2600]
    for m in re.finditer(r'Tota[l1I]t?\b', win):
        toks = re.findall(r'\S+', win[m.end():m.end() + 120])[:6]
        pos = []
        for f in fs:
            for k, t in enumerate(toks):
                if t.strip('.,') == f and (not pos or k > pos[-1][1]):
                    pos.append((f, k))
                    break
        if len(pos) >= need:
            return m.start(), toks
    return None


LOST = re.compile(r'lacks (?:this|the|most) row labels?|lacks this row label or misreads')


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    texts = _texts(o)
    all_text = ' '.join(texts)
    if o.get('quote_mode') == 'ocr_corrected' and 'image_read' not in o and GENERIC in note:
        out.append(('FP2D3_NOTE_GENERIC_OCR', "the note is the bare template sentence: name the text layer's word and the scan's for each word of the quote that is corrected (DEC-FP4C3-IMAGEREAD), or give image_read"))
    for t in texts:
        for m in ORG31.finditer(t):
            if m.group(1) != '1065':
                out.append(('FP2D3_ORG31_RANGE', "the organization table of 31 July 1863 runs from p. 1058 to p. 1065 (above the abstract of the return for July), not to p. %s" % m.group(1)))
    if o.get('report_id') == 'OR27-2-R551' and YOUNG.search(all_text):
        out.append(('FP2D3_WAIVER_YOUNG_RANK', "the writer of the report R551 is Capt. J. J. Young, quartermaster of the Twenty-sixth North Carolina (p. 645): write Captain Young's letter"))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2D3_FALSE_SENTENCE', 'the text holds a sentence that FP5 found false or unsupported (%s)' % why))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('quote_mode') == 'image_row' and LOST.search(note):
        raw = getattr(src, 'raw', None)
        hit = total_label_printed(raw, o.get('offset'), v.get('label_read'), v.get('row'))
        if hit:
            out.append(('FP2D3_TOTAL_LABEL_PRINTED', "the note says that the text layer lacks the row label, but the layer prints the label Total followed by %s: say that the layer prints the label (DEC-QC21-ROWLABEL)" % ' '.join(hit[1][:4])))
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if o.get('quote_mode') == 'image_row':
        for bad, good in HEADINGS:
            if q.startswith(bad) and bad not in note:
                out.append(('FP2D3_HEADING_MISPRINT_SILENT', "the quote is the text layer's misprint of the heading (%r; the scan prints %r) and the note does not give the layer's reading: say so (DEC-FP4C3-HEADINGS)" % (bad, good)))
    return out
