"""FP3 fix lane AA mechanical rules of the kit evidence checker (groups cs-art-1c, cs-art-2c, cs-pender, cs-pickett, cs-anderson, cs-early, cs-mclaws, cs-heth), hooked in kit_evidence_check.py beside kit_evidence_fp2s.py.

FP3 read 531 lines that the FP2 fix lanes had changed, the 1,516 untouched lines that a risk model ranked highest and 200 random control lines (95 confirmed defects, 158 borderline, 19 unreadable). The families below
repeat in the lines of lane AA and were probed over every line of the 26 groups (hits outside the eight groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp3/fix/FAMILIES-OTHER-AA.json):

    FP2AA_FALSE_SENTENCE            a note, value note, value statement or waiver that holds a sentence that the second readers of FP3 found false and that was rewritten (the table FALSE_SENTENCES names each and what the
                                    source prints): 'the OCR prints guns where Clark quotes men' (the Official Records print guns), 'the only statement of the bayonets of this regiment in the held texts' (Avery's sketch is a second),
                                    'no later change of arms appears' (McLaurin's main sketch prints another arm), 'the color-bearers were shot down at the works' (only the last bearer is placed at the works)
    FP2AA_DESIGNATION_ORDINAL       a roster line whose value.designation is the name of a unit without its printed ordinal where value.detail prints the same name with an ordinal elsewhere (the 2d Richmond Howitzers
                                    carried as 'Richmond (Virginia) Howitzers' beside '3d Richmond (Virginia) Howitzers')
    FP2AA_ANDREWS_LIST_DAY          a line of Andrews' report (OR27-2-R505, p. 544) from the casualty list, which prints no day, with one day as_of and no as_of_basis: the day is the report's one day of action and the line
                                    carries the sentence of the report that prints it
    FP2AA_FIGURE_DROPPED            a strength line whose quote prints 'came out with N' (a second figure of the same sentence) where the value carries no N
    FP2AA_ROW_ORDINAL_UNDISCLOSED   an image_row line whose quote begins with a regimental ordinal other than the ordinal of value.label_read (the text layer's misread: 34th for 24th) and whose note names neither ordinal
                                    (warning: other groups hold hits, listed in fp3/fix/FAMILIES-OTHER-AA.json; the coordinator promotes it by emptying FP2AA_WARNING_CODES and the ADVISORY entry)
"""
import re

CODES = ('FP2AA_FALSE_SENTENCE', 'FP2AA_DESIGNATION_ORDINAL', 'FP2AA_ANDREWS_LIST_DAY', 'FP2AA_FIGURE_DROPPED', 'FP2AA_ROW_ORDINAL_UNDISCLOSED')
LINE_CODES = CODES
GROUP_CODES = ()
FP2AA_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

ORD = re.compile(r'^\s*(\d+(?:st|d|nd|rd|th))\b', re.I)
ORD_BEFORE = re.compile(r'\b\d+(?:st|d|nd|rd|th)\s+$', re.I)

# (pattern, what the source prints): sentences found false by the second readers of FP3 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"the OCR prints guns where the history of the 33rd North Carolina quotes"),
     "OR27-2 p. 672 itself prints 'not numbering in all 800 guns'; Clark vol. 2 quotes the sentence with 'men'"),
    (re.compile(r"The only statement of the bayonets of this regiment in the held texts"),
     "Avery's sketch of the Sixth North Carolina (Clark vol. I p. 358) also prints bayonets of the regiment at the wall on 2 July"),
    (re.compile(r"no later change of arms appears, so the Enfield is inferred"),
     "McLaurin's main sketch of the 18th North Carolina (Clark vol. 2 p. 32) prints Springfield rifles for the raw recruits after Harper's Ferry, against Sutton's Enfield (p. 71)"),
    (re.compile(r"the regiment's color-bearers were shot down at the works in the charge"),
     "Shepard's report (OR27-2-R552 p. 647) places only the last color-bearer of each regiment at the works, and prints 'shot down' for the First and Fourteenth Tennessee and the Thirteenth Alabama only"),
]


def _texts(o):
    """[text] of the note, the value note, detail and statement, and the waivers"""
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
    return out


def _digits(s):
    return re.sub(r'[^0-9]', '', str(s))


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    all_text = ' '.join(_texts(o))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2AA_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    des, det = v.get('designation'), v.get('detail')
    if o.get('field') == 'roster' and isinstance(des, str) and isinstance(det, str) and des and not ORD.match(des):
        pos = [m.start() for m in re.finditer(re.escape(des), det)]
        with_ord = [p for p in pos if ORD_BEFORE.search(det[:p])]
        if with_ord and len(with_ord) < len(pos):
            out.append(('FP2AA_DESIGNATION_ORDINAL', "value.designation %r drops the ordinal that value.detail prints for the same name elsewhere ('3d ...'): carry the printed ordinal of the unit the line is for" % des))
    if o.get('report_id') == 'OR27-2-R505' and o.get('printed_page') == 544 and isinstance(o.get('as_of'), str) and '/' not in o['as_of'] and not o.get('as_of_basis'):
        out.append(('FP2AA_ANDREWS_LIST_DAY', "the casualty list of Andrews' report prints no day: give as_of_basis ('About 4 o'clock the following morning, July 2.') and say in the note that the day is the report's one day of action"))
    if o.get('field') == 'strength':
        m = re.search(r'came out with ([0-9][0-9,]*)', quote)
        if m and _digits(m.group(1)) not in _digits(json_text(v)):
            out.append(('FP2AA_FIGURE_DROPPED', "the quote prints 'came out with %s' in the sentence of the figure and the value carries no %s: carry it in value.note (DEC-QC27B-VALUES)" % (m.group(1), m.group(1))))
    lab = v.get('label_read')
    if o.get('quote_mode') == 'image_row' and isinstance(lab, str):
        a, b = ORD.match(quote), ORD.match(lab)
        if a and b and a.group(1).lower() != b.group(1).lower() and not (a.group(1) in note and b.group(1) in note):
            out.append(('FP2AA_ROW_ORDINAL_UNDISCLOSED', "the quote begins %r where the row label read on the scan begins %r and the note names not both: say that the text layer's ordinal is a misread (DEC-QC21-ROWLABEL)" % (a.group(1), b.group(1))))
    return out


def json_text(v):
    import json
    return json.dumps(v, ensure_ascii=False)
