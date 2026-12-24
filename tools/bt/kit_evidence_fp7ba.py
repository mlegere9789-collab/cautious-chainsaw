"""FP7b fix lane A rules of the kit evidence checker (groups us-11c, army-hq, us-12c, us-1c, us-5c), hooked in kit_evidence_check.py beside kit_evidence_fp7p.py.

FP7b re-read the 800 lines edited since the FP6 draw; its second readers confirmed 73 defects and 23 borderline lines. Lane A fixed the 38 ids of its five groups (fp7b/fix/APPLIED-A.md) and probed every line of the
26 groups for the families below (hits outside the five groups are in fp7b/fix/FAMILIES-OTHER-A.json):

    FP7BA_LAYER_DASH_HYPHEN        a note that says the held text (the text layer) prints a hyphen where the layer at the quote prints an em or en dash and no hyphen: 27 notes of us-11c (the circular of
                                   21 March 1863, OR-25-1 p. 152) said 'the held text has a hyphen; the checker folds the two marks' and cs-art-1c:0125 and us-6c:0166 say it of p. 635 and of OR27-1 p. 688; the layer prints U+2014 in all
    FP7BA_ONLY_HEADING_FIRST_SENTENCE  a note that says the unit or the man is named 'only in' or 'only by' the heading of the report while an anchor is the first sentence of the report that names the regiment
                                   ('the part taken by this regiment (Twenty-ninth Ohio Volunteer Infantry)', 'the part taken by the Sixty-fourth Regiment New York Volunteers'): say which anchor names the
                                   unit and which the man (DEC-QC21-TIERSENTENCE)
    FP7BA_FALSE_SENTENCE           a note, value note or waiver that holds one of the sentences that the second readers of FP7b found false and that were rewritten (the table FALSE_SENTENCES names each and
                                   what the source prints)

FP7BA_FALSE_SENTENCE stands at error with no hit in the 26 groups. The other two stood at warning while cs-art-1c:0125, us-6c:0166 and us-2c-1d:0090, lines of groups of other lanes, held a hit
(fp7b/fix/FAMILIES-OTHER-A.json); lane R2 promoted them to error (FP7BA_WARNING_CODES and the ADVISORY entry of kit_evidence_rules.py are empty): the 26 groups hold no hit."""
import re

CODES = ('FP7BA_LAYER_DASH_HYPHEN', 'FP7BA_ONLY_HEADING_FIRST_SENTENCE', 'FP7BA_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP7BA_WARNING_CODES = ()          # promoted to error by FP7b residual lane R2 (DEC-FP7BR2-PROMOTE): the 26 groups hold no hit (cs-art-1c:0123, 0125 and us-6c:0166 were fixed by lanes B and C, us-2c-1d:0090 by lane R2)

# (pattern, what the source prints): sentences found false by the second readers of FP7b and rewritten
FALSE_SENTENCES = [
    (re.compile(r"the held text has a hyphen; the checker folds the two marks"),
     "the held OR-25-1 text (offset 409635, p. 152) prints an em dash (U+2014) after 'crescent', the same mark as the page; the layer differs from the page only in 'ame' for 'Eleventh' and the comma for the full stop"),
    (re.compile(r"the circular of the army's headquarters of 24 March 1862"),
     "the document of 24 March 1862 that names a yellow flag for hospitals is General Orders No. 102 of the Army of the Potomac (History of the Fifth Massachusetts Battery, p. 19), not a circular"),
    (re.compile(r"The division report prints the same words and names Haskell"),
     "the division report (Engelhard, OR27-2 p. 658) quotes only Perrin's later sentences on Haskell's death; the sentence 'This battalion of sharpshooters, led by the gallant Haskell' is in Perrin's report (p. 663) alone"),
    (re.compile(r"the history names no later change of dress"),
     "Davis (13th Massachusetts) prints on p. 9 that the hats and uniform coats issued by the State reached the regiment at Sandy Hook in August 1861"),
    (re.compile(r"the report names the (?:29th Ohio|regiment) (?:and Stevens )?only in its heading"),
     "Stevens's report (OR27-1-R297) names the regiment in its first sentence, 'this regiment (Twenty-ninth Ohio Volunteer Infantry)' (p. 842); only Stevens is named by the heading alone"),
    (re.compile(r"on the brigade's left some 30 rods in advance"),
     "Gates's report (OR27-1-R057 p. 320) prints 'now on our left and some 30 rods in advance of us': 'our' is the regiment's, the report does not say 'brigade'"),
    (re.compile(r"the aggregate of the Total row's sixth cell"),
     "the sixth cell of the Total row of OR27-1 p. 173 is missing enlisted (593); the aggregate is the seventh cell (1,041)"),
]

_HYPHEN_CLAIM = re.compile(r"(?i)(?:held text|text layer|the layer|held layer|ocr)[^.;()]{0,80}\bhyphen\b|\bhyphen\b[^.;()]{0,60}(?:held text|text layer)")
_ONLY_HEADING = re.compile(r"(?i)\bonly (?:in|by) (?:its|the|his) (?:report )?heading|named only by the (?:report )?heading|only in the heading")
_FIRST_SENTENCE_UNIT = re.compile(r"part taken by (?:this|the)\b|\bthis regiment \(")


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope'):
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


def _ws(t):
    return re.sub(r'\s+', ' ', t or '')


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    raw = getattr(src, 'raw', None)
    if isinstance(raw, str) and isinstance(start, int) and isinstance(end, int) and 0 <= start < end <= len(raw):
        seg = raw[start:end]
        if re.search('[\u2013\u2014]', seg) and '-' not in seg and _HYPHEN_CLAIM.search(note):
            out.append(('FP7BA_LAYER_DASH_HYPHEN', "the note says that the held text prints a hyphen, but the text layer at the quote prints an em or en dash and no hyphen: say that the layer prints the same dash as the page"))
    if _ONLY_HEADING.search(note) and 'Declared limits' not in note[:80] and 'a body named only by' not in note:
        for a in o.get('anchor') or []:
            t = _ws(a.get('text')) if isinstance(a, dict) else ''
            if _FIRST_SENTENCE_UNIT.search(t):
                out.append(('FP7BA_ONLY_HEADING_FIRST_SENTENCE', "the note says the unit is named only by the heading, but the anchor %r is the sentence of the report that names the regiment: say which anchor names the unit and which the man "
                            "(DEC-QC21-TIERSENTENCE)" % t[:70]))
                break
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP7BA_FALSE_SENTENCE', 'the text holds a sentence that FP7b found false (%s)' % why))
    return out
