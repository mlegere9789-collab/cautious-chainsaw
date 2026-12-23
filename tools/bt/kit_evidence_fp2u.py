"""FP3 fix lane U mechanical rules of the kit evidence checker (group us-1c, ids 0400 and above), hooked in kit_evidence_check.py beside kit_evidence_fp2s.py.

FP3 read 531 lines that the FP2 fix lanes had changed, the 1,516 untouched lines a risk model ranked highest and 200 control lines (95 confirmed defects, 158 borderline). The families below repeat as a template in
the lines of lane U and were probed over every line of the 26 groups (hits outside us-1c ids 0400 and above are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp3/fix/FAMILIES-OTHER-U.json):

    FP2U_SCOPE_NAMES_DAY      a note that gives as its basis for as_of 'the scope of this line names the day': the scope is the lane's own wording, not a source (the passage that dates the figure is named instead)
    FP2U_NOTE_LINE_ORDER      a note or value note that points at the evidence file's own line order ('the line before in the file', 'the next line in the file'): meaningless to a reader of the shipped text
    FP2U_NAME_WAIVER_JOHN     a NAME_TOKEN_MISREAD waiver that says the scan 'prints john' for the layer's 'fJohn': the scan of OR27-1 p. 260 prints '[John' (capital J, opening bracket)
    FP2U_MARKER_CALLED_MONUMENT  a note or value note that calls the inscription of the 16th Maine's position marker 'the inscription of the monument on the Mummasburg road' (the book prints it under 'Marker of Sixteenth
                              Maine Regiment', and the inscription itself says the regiment's monument stands elsewhere)
    FP2U_FALSE_SENTENCE       a note, value note or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES names each and what the source prints)

FP2U_SCOPE_NAMES_DAY stands at warning (FP2U_WARNING_CODES): one line of us-2c-2d3d (us-2c-2d3d:0155, a group of another lane) holds the sentence (fp3/fix/FAMILIES-OTHER-U.json; the nine lines of lane T's range of us-1c
held it when this lane probed and lane T has rewritten them); the coordinator promotes it by emptying FP2U_WARNING_CODES and the ADVISORY entry of kit_evidence_rules.py once that line is fixed."""
import re

CODES = ('FP2U_SCOPE_NAMES_DAY', 'FP2U_NOTE_LINE_ORDER', 'FP2U_NAME_WAIVER_JOHN', 'FP2U_MARKER_CALLED_MONUMENT', 'FP2U_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2U_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

SCOPE_RX = re.compile(r'the scope of this line names the day')
LINE_ORDER_RX = re.compile(r'\b(?:the )?(?:line|lines) (?:before|after|above|below) in the file\b|\bthe next line in the file\b|\bthe line before in the file\b')
JOHN_RX = re.compile(r"prints 'john'")
MARKER_RX = re.compile(r'inscription of the monument on the Mummasburg road|Monument inscription: killed 11, wounded 62')

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP3 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"brought up the stragglers of the regiment at the double-quick march"),
     "Chamberlin prints the stragglers in the account of the morning march of 1 July (p. 118: Dougal 'was instructed to gather up the stragglers'), not in the passage of the wound"),
    (re.compile(r"the chapter of the history opens with 'this first day's fight'"),
     "chapter XIV of Chamberlin opens 'On the morning of July 1'; 'this first day's fight against vast odds' stands 4,269 characters into it (the Crawford passage)"),
    (re.compile(r"occupy the buildings of the Harman farm"),
     "Gates's report (OR27-1-R057 p. 320) prints 'the house and buildings already spoken of' and no farm name; the name Harman is from Gates, The 'Ulster Guard' (1879) p. 433"),
    (re.compile(r"R029 pp\. 245-257"),
     "Doubleday's first report of the First Corps begins on p. 243 (OR27-1-R029 pp. 243-257)"),
    (re.compile(r"the men exchanged these arms for Austrian rifled muskets on 16 January 1862"),
     "Gates prints that the men exchanged 'their old-fashioned arms' for Austrian rifled muskets on 16 January; he does not say they were the Enfield rifles of 26 October 1861"),
    (re.compile(r"McCalmont's 80 counts those for duty with the men not set apart from the officers"),
     "McCalmont (OR27-1-R059 p. 325) prints 'numbering 80 for duty' and does not say whether officers are counted"),
    (re.compile(r"the list of the relics of the regiments"),
     "the page is the caption of a plate of the colors of the 20th Militia (A Common Pride and Fame II p. 344, footnote 418 to Plank), not a list of relics; p. 345 puts the gilt eagle in the third day"),
    (re.compile(r"medical inspector of the corps \(Newton's report\)"),
     "'Surg. T. H. Bache, medical inspector' is printed in Newton's report (OR27-1-R030 p. 263), not in the quote or the anchors of the line that carries Doubleday's sentence"),
]


def _texts(o):
    """[text] of the note, the value note and detail, the distinct_basis and the waivers"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for w in (v.get('weapons') or []):
        if isinstance(w, dict) and isinstance(w.get('note'), str):
            out.append(w['note'])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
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
    if SCOPE_RX.search(all_text):
        out.append(('FP2U_SCOPE_NAMES_DAY', "the text gives 'the scope of this line names the day' as the basis of as_of: name the passage that dates the figure (a day printed beside it, or the narrative it stands in)"))
    if LINE_ORDER_RX.search(all_text):
        out.append(('FP2U_NOTE_LINE_ORDER', "the text points at the evidence file's own line order ('the line before in the file'): cite the source (page and report) instead"))
    w = o.get('waive_rules')
    if isinstance(w, dict) and JOHN_RX.search(str(w.get('NAME_TOKEN_MISREAD', ''))):
        out.append(('FP2U_NAME_WAIVER_JOHN', "the waiver says the scan 'prints john': the scan of OR27-1 p. 260 prints '[John D.]' (capital J, opening bracket); say \"prints '[John'\""))
    if any(MARKER_RX.search(t) for t in texts):
        out.append(('FP2U_MARKER_CALLED_MONUMENT', "the text calls the inscription of the 16th Maine's position marker the inscription of 'the monument on the Mummasburg road': the book prints it under 'Marker of Sixteenth Maine Regiment' and the inscription says the monument stands elsewhere (Maine at Gettysburg p. 42)"))
    for rx, why in FALSE_SENTENCES:
        if any(rx.search(t) for t in texts):
            out.append(('FP2U_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    return out
