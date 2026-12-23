"""FP3 fix lane Y rules of the kit evidence checker (groups cs-rodes, cs-cav, cs-hood, cs-johnson), hooked in kit_evidence_check.py beside kit_evidence_fp2s.py.

FP3 read 531 lines that the FP2 fix lanes changed, the 1,516 untouched lines a risk model ranked highest and 200 control lines. The families below repeat as a template in the lines of lane Y and were probed
over every line of the 26 groups (hits outside the four groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp3/fix/FAMILIES-OTHER-Y.json):

    FP2Y_OCR_CORRECTED_GLITCH      a line of quote_mode ocr_corrected without image_read whose quote still carries a glyph error of the layer that a table row cannot print: a comma after an initial followed by
                                   another initial ('J, M. Hall', 'D. W, Hurtt') or a rank word followed by a comma or semicolon ('Maj, D. W.'): the scan prints full stops; correct the quote with an image_read
                                   (DEC-FP1G-CORRECTION, DEC-GAP23-PUNCT) or say what the layer prints and what the scan prints
    FP2Y_NOTE_KIT_RECKONS          a note, value note or waiver that gives 'as the kit reckons it' as the basis of a day or span: the kit is no source (the span is read from printed days or the line carries no as_of)
    FP2Y_BASIS_KIND_LEFT_CAMP      a strength line of the basis taken_into_action (or the like) whose quote says only that the unit 'left camp / set out / marched out' with N men, with no kind of figure named in
                                   the quote or an anchor and no sentence in the notes that says so: estimate_in_report with a value.note (DEC-QC27B-BASISKIND, DEC-FP2P-KIND)
    FP2Y_QUOTE_CARRIES_UNQUOTED    a note that says 'The quote carries the sentence beginning "X"' where X is not in the quote: say what the quote is and carry the rest of the sentence in an anchor
    FP2Y_FALSE_SENTENCE            a note, value note or waiver that holds one of the sentences that the third readers (FP3) found false and that were rewritten (the table FALSE_SENTENCES names each and what the source prints)

FP2Y_BASIS_KIND_LEFT_CAMP stands at warning (FP2Y_WARNING_CODES) while one line of us-cav (a group of another lane) holds a hit (fp3/fix/FAMILIES-OTHER-Y.json); the coordinator promotes it by emptying
FP2Y_WARNING_CODES once that line is fixed."""
import re

CODES = ('FP2Y_OCR_CORRECTED_GLITCH', 'FP2Y_NOTE_KIT_RECKONS', 'FP2Y_BASIS_KIND_LEFT_CAMP', 'FP2Y_QUOTE_CARRIES_UNQUOTED', 'FP2Y_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2Y_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

_GLITCH = re.compile(r"\b[A-Z], [A-Z]\.|\b(?:Maj|Col|Capt|Lieut|Brig|Gen|Adjt|Surg)[,;] [A-Z]")
_KIT = re.compile(r"as the kit reckon|the kit reckon", re.I)
_LEFT = re.compile(r"\b(?:left (?:its |his |their )?camp|set out|marched out|started with|went out with)\b", re.I)
_KIND_BASES = ('taken_into_action', 'present_for_duty', 'effective_total', 'aggregate_present', 'muster_or_roll')
_KIND_WORDS = re.compile(r'action|engag|duty|battle|carried|effective|equipped|aggregate|muster|roll|fight|entered', re.I)
_SAYS = re.compile(r'does not name the kind|names? no kind|kind of figure', re.I)
_CARRIES = re.compile(r"[Tt]he quote carries (?:the )?(?:sentence|passage|words?) beginning ['\"](.+?)['\"](?:[.;,]|$)")

# (pattern, what is false, what the source prints): sentences found false by the third readers of FP3 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"Stuart's report of 3 July"),
     "Stuart's report OR27-2-R565 (pp. 679-704 of the Gettysburg narrative) is headed 'Hdqrs. Cavalry Division, Army of Northern Virginia, August 20, 1863'; 3 July is the day of the fight it narrates"),
    (re.compile(r"the next paragraph begins 'On the next day \(3d instant\)' and prints no loss"),
     "Hillyer's report (OR27-2-R449 p. 400): two paragraphs (the praise with 'the loss of 189 out of 340' and the casualty list 'Not found; but see p. 339') stand between the loss sentence and 'On the next day (3d instant)'"),
    (re.compile(r"as the kit reckons it"),
     "the span of Ross's sentence is no source: p. 155 prints only 'In Pennsylvania'"),
    (re.compile(r"The day is that of the charge; it is not printed beside the passage"),
     "SHSP vol. 5 p. 297 prints 'on the morning of the 3d July' and p. 298 'those six fearful hours of battle that morning'"),
    (re.compile(r"the paragraph on the shortage of his division"),
     "Early's shoe sentence has no scope of its own: the paragraph is about the army (65,000 infantry, 150 guns), only the bayonet sentence names his division"),
    (re.compile(r"as_of is the span of the battle, 1 to 3 July 1863\. The sketch does not date"),
     "CMH vol. 3 p. 745 prints no day for Colonel Cochrane's command and gives 3 July to Captain Bouldin"),
    (re.compile(r"the day is that of Pickett's charge, which the text gives two sentences later"),
     "the Laurel Brigade p. 154 prints 'reached Cashtown July 3rd. Towards evening General Jones ... moved his command towards Fairfield'"),
]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def _n(s):
    return ' '.join(str(s or '').split()).lower()


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if o.get('quote_mode') == 'ocr_corrected' and not o.get('image_read') and _GLITCH.search(quote):
        out.append(('FP2Y_OCR_CORRECTED_GLITCH', "the quote is ocr_corrected without image_read and still carries a glyph error of the text layer (%r): the scan prints full stops there; correct the quote with an image_read or say what the layer prints" % _GLITCH.search(quote).group()))
    if _KIT.search(all_text):
        out.append(('FP2Y_NOTE_KIT_RECKONS', "the text gives 'as the kit reckons it' as the basis of a day or span: the kit is no source; read the days from a printed sentence or carry no as_of"))
    if o.get('field') == 'strength' and o.get('basis') in _KIND_BASES and _LEFT.search(quote + ' ' + str((o.get('value') or {}).get('scope') if isinstance(o.get('value'), dict) else '')):
        ctx = quote + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        if not _KIND_WORDS.search(ctx) and not _SAYS.search(all_text):
            out.append(('FP2Y_BASIS_KIND_LEFT_CAMP', "the quote (or the scope of the value) says only that the unit left camp / set out with N men and neither it nor an anchor names the kind of figure, yet basis is %s: a strength that does not name its kind is estimate_in_report and says so in value.note (DEC-QC27B-BASISKIND)" % o.get('basis')))
    m = _CARRIES.search(note)
    if m and _n(m.group(1))[:40] not in _n(quote):
        out.append(('FP2Y_QUOTE_CARRIES_UNQUOTED', "the note says the quote carries the sentence beginning %r, but the quote does not: say what the quote is (the closing clause) and anchor the opening of the sentence" % m.group(1)[:60]))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2Y_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    return out
