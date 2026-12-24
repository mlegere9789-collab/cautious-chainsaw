"""FP7b fix lane C mechanical rules of the kit evidence checker (hooked in kit_evidence_check.py beside kit_evidence_fp7p.py).

FP7b re-read the 800 lines edited since the FP6 draw; the second readers confirmed defects in the eight groups of lane C (us-2c-1d, us-2c-2d3d, us-3c-1d, us-3c-2d, us-6c, us-art-corps, us-art-reserve-horse, us-cav).
Three of the faults can be said exactly and were probed over every line of the 26 groups (hits after the fixes: none, so all three stand at error):

    FP7BC_CHECK_FIGURE_COUNT     a casualty line whose check says 'the N figures add to the printed aggregate' (N in digits or words) where N differs from the number of figures of value.row before the aggregate
                                 (us-2c-1d:0094 said five for the four figures 1, 26, 4, 49 of the 5th New Hampshire row)
    FP7BC_RANK_PRINTED_ORDINAL   an officer line whose quote prints 'First Lieut.' or 'Second Lieut.' (or the ordinal in figures) directly before the name of value.name where value.rank_printed drops the ordinal ('Lieut.'):
                                 rank_printed is the rank as the quote prints it (us-art-corps:0265)
    FP7BC_FALSE_SENTENCE         a note that holds one of the sentences that the FP7b second readers found false on the source and that were rewritten (the table FALSE_SENTENCES below)"""
import re

CODES = ('FP7BC_CHECK_FIGURE_COUNT', 'FP7BC_RANK_PRINTED_ORDINAL', 'FP7BC_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP7BC_WARNING_CODES = ()

_NUMWORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8}
_CHECK_RX = re.compile(r"\bthe (\w+) figures add to the printed aggregate", re.I)
_ORD_RX = r"(?:First|Second|1st|2d|2nd)\s+Lieut(?:enant|\.)?"

# (pattern, what is false, what the source prints)
FALSE_SENTENCES = [
    (re.compile(r"\(63d New York section\)"),
     "the sentence on the boxwood sprigs of the Irish Brigade stands in the historical sketch of the 69th New York (NY at Gettysburg vol. 2 pp. 507-509), not in the 63d's section"),
    (re.compile(r"prints the inscription of the monument of the Sixth Independent Battery, 'On west side of Taneytown Road"),
     "'On west side of Taneytown Road near General Meade's headquarters' is the caption of the photograph at the foot of p. 1298 (NY at Gettysburg vol. 3); the inscriptions are on p. 1299"),
    (re.compile(r"no other day until July 3 after the sentence"),
     "Wainwright's report prints the heading 'July 2.' after the sentence about Captain Reynolds (OR27-1 p. 358), before 'July 3.'"),
    (re.compile(r"the text layer prints a hyphen and a space after each dash"),
     "the text layer of OR27-1 p. 688 prints an em dash (U+2014) followed by a space after '1' and after 'Sample', not a hyphen"),
    (re.compile(r"at lines 2-3 of the page"),
     "on Ward p. 182 'General Gibbon assumed command of the Corps and General Harrow our Division' stands on lines 3-4"),
    (re.compile(r"the sentence before the quoted words gives the first gun as a 10-pounder Parrott"),
     "OR27-1 p. 870 prints the 10-pounder Parrott in the same sentence, before the quoted words"),
    (re.compile(r"took position about the same distance from the town"),
     "the First Division's batteries took position about 1 1/2 miles from Gettysburg (OR27-1 p. 869); 'the same distance' belongs to the batteries with the Second Division"),
]


def _count_findings(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    row = v.get('row')
    if not isinstance(row, list) or len(row) < 2:
        return []
    n = sum(1 for x in row[:-1] if x is not None)
    out = []
    for ck in o.get('checks') or []:
        m = _CHECK_RX.search(ck) if isinstance(ck, str) else None
        if not m:
            continue
        w = m.group(1).lower()
        k = int(w) if w.isdigit() else _NUMWORDS.get(w)
        if k is not None and k != n:
            out.append(('FP7BC_CHECK_FIGURE_COUNT', "the check says %s figures add to the printed aggregate, but the row holds %d figures before the aggregate (%s)" % (w, n, row)))
    return out


def _rank_findings(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    rp, name, q = v.get('rank_printed'), v.get('name'), o.get('quote')
    if not (isinstance(rp, str) and isinstance(name, str) and isinstance(q, str)) or re.match(r"(?:First|Second|1st|2d|2nd)\b", rp):
        return []
    parts = re.findall(r"[A-Za-z'-]+", name)
    if not parts:
        return []
    m = re.search(r"\b%s\s+(?:[A-Z]\.?\s*){0,3}[A-Za-z. ]{0,20}%s" % (_ORD_RX, re.escape(parts[-1])), q)
    if not m:
        return []
    return [('FP7BC_RANK_PRINTED_ORDINAL', "the quote prints %r before the name but rank_printed is %r: rank_printed is the rank as the quote prints it, with its ordinal" % (re.match(_ORD_RX, m.group(0)).group(0), rp))]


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
    return out


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = _count_findings(o) + _rank_findings(o)
    text = ' '.join(_texts(o))
    for rx, why in FALSE_SENTENCES:
        if rx.search(text):
            out.append(('FP7BC_FALSE_SENTENCE', 'the text holds a sentence that the FP7b second readers found false (%s)' % why))
    return out
