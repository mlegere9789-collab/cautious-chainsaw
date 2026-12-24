"""FP7b residual lane R2 rule of the kit evidence checker (hooked in kit_evidence_check.py beside kit_evidence_fp7bC.py).

The three FP7b fix lanes (A: us-11c, army-hq, us-12c, us-1c, us-5c; B: the 13 cs groups; C: eight us groups) listed the hits of their families outside their own groups. Lane R2 read each line against the source and
probed the 26 groups for every family. Sentences that the source shows false, found by that reading and rewritten, are held here so that they cannot come back:

    FP7BR2_FALSE_SENTENCE   a note, value note or waiver that holds one of the sentences of the table FALSE_SENTENCES below (what each says and what the source prints is in the table)

The rule stands at error: the 26 groups hold no hit after the rewrites (fp7b/fix/APPLIED-R2.md)."""
import re

CODES = ('FP7BR2_FALSE_SENTENCE',)
LINE_CODES = CODES
GROUP_CODES = ()
FP7BR2_WARNING_CODES = ()

# (pattern, what the source prints)
FALSE_SENTENCES = [
    (re.compile(r"the corps is named only by the heading of Doubleday's report|the unit \(the First Corps\) is named only by the report heading"),
     "Doubleday's report (OR27-1-R029, p. 243) names the corps in its first sentence ('the First Corps left Middletown') and in later sentences, as well as in its heading"),
    (re.compile(r"the unit is named only by the report heading or the table heading"),
     "the reports of Doubleday (R029) and Newton (R030) name the First Corps in sentences of their bodies ('the First Corps left Middletown', 'assumed command of the First Corps')"),
    (re.compile(r"the Second Corps is named only by the report heading \(anchor\)"),
     "Hancock's report (OR27-1-R076) names the Second Corps in its narrative ('On the morning of June 28, the Second Corps marched from near Sugar Loaf Mountain', p. 367) as well as in its heading"),
    (re.compile(r"so the unit is named only by the report heading\."),
     "the reports of the 59th Georgia (R451), the 48th Alabama (R447) and the 15th Alabama (R444) name the regiment in their first sentences or signatures, not in the heading alone"),
    (re.compile(r"the brigade is Pettigrew's only by the heading of the report"),
     "Jones's report (OR27-2-R550, p. 642) names Pettigrew's brigade in its first sentence ('the part taken by Pettigrew's brigade')"),
    (re.compile(r"Bradley and the 64th New York are named together only by the report heading"),
     "Bradley's report (OR27-1-R094, p. 405) names the Sixty-fourth in its first sentence and in the first sentence of the paragraph that holds the quote"),
    (re.compile(r"the name and the unit are given only by the report heading"),
     "Ames's report (OR27-1-R244) names the brigade and the division in its dateline and signature as well as in its heading"),
    (re.compile(r"The unit is named only by the heading of the report, and no single passage holds both the man and the unit"),
     "de Trobriand's report (OR27-1-R152, p. 520) names 'the Fortieth New York Volunteers, Colonel Egan' together in an earlier sentence"),
    (re.compile(r"the Excelsior Brigade is named only by the report heading \(anchor\)"),
     "the report that holds the quote is dated from 'Hdqrs. Excelsior Brig., Second Div., Third A. C.' (the anchor) and says 'this brigade'"),
    (re.compile(r"the unit is named only by the heading of the report or section, not in the passage quoted"),
     "Robertson's report (OR27-1-R368, p. 1021) names the Reserve Artillery in an earlier sentence, 539 characters before the quote"),
    (re.compile(r"and hyphens for the dashes that the scan \(p\. 773\) prints"),
     "the text layer of OR27-2 p. 773 prints em dashes (U+2014) set off by spaces where the page prints em dashes joined to the words; it prints no hyphen there"),
]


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


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    text = ' '.join(_texts(o))
    return [('FP7BR2_FALSE_SENTENCE', 'the text holds a sentence that FP7b lane R2 found false against the source (%s)' % why) for rx, why in FALSE_SENTENCES if rx.search(text)]
