"""FP1 fix lane C rules of the kit evidence checker (groups us-12c and us-11c), hooked in kit_evidence_check.py beside kit_evidence_qc27c.py under --strict.

The full-population read of the 7,032 kit evidence lines (FP1, fp1/confirmed.json) confirmed 614 defects. The lane that owns us-12c and us-11c fixed its 120 ids and probed the families of them over the 26 groups:

    NOTE_LAYER_ORDER_FALSE      a note that says the text layer 'runs the words of the line out of order' while the layer string that it quotes and the scan reading that it gives, in the same note,
                                run word for word in the same order (the layer misprints letters; it does not scramble: us-11c:0019, 0020, 0021, 0060, 0061). The sentence is true only where the two strings differ
                                in word order or in the number of words (the 82d Illinois row, us-11c:0063, 0064)
    NOTE_LAYER_MISQUOTE         a note that states as printed a sentence that the text layer misprints and the scan contradicts, or an error of reading that the second readers found: the table MISQUOTES holds the
                                phrase and what the page prints (Lockwood's 'July 3', Thomson's 234, Dobke's 33 miles, Creighton's 365, Hawley's 339, Schenck's 'received 3 p. m.', the Howard dispatch to Meade,
                                Greene's 'night of the 3d', the swords 'on the evening'); add a row when a further one is found
    STRENGTH_CAVEAT_NOT_CARRIED a strength line of the Total row of the Eleventh or Twelfth Army Corps of the consolidated field return of 4 July (OR27-1-R008 p. 153) whose value.scope does not carry the footnote of the
                                Artillery Brigade row that the total includes ('Does not include Battery K, First Ohio Light Artillery' / 'Battery M, First New York Light Artillery'; DEC-QC25C-VALUES: a
                                source's own caveat travels with its figure)
    SCAN_HELD_WAIVER_FALSE      (advisory) a note or waiver that says that no scan of the volume is held where the volume of the line's source is in qc25/HELD-INVENTORY.json: the scan is read, and the
                                waiver says what it shows
    TIME_OF_DAY_NOTE_VS_BASIS   (advisory) a note that says 'evening' (unquoted) where the as_of_basis text of the same line prints 'afternoon' and nothing in the quote, anchors or basis prints 'evening'
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('NOTE_LAYER_ORDER_FALSE', 'NOTE_LAYER_MISQUOTE', 'STRENGTH_CAVEAT_NOT_CARRIED', 'SCAN_HELD_WAIVER_FALSE', 'TIME_OF_DAY_NOTE_VS_BASIS')
LINE_CODES = CODES
GROUP_CODES = ()
ADVISORY_CODES = ()          # promoted to error by FP2 lane R: the 26 groups hold no hit (DEC-FP2R-PROMOTE)
_STATE = {}

MISQUOTES = (
    (r"8 a\. ?m\. July 3\b", "Lockwood (OR27-1-R282 p. 804) prints 'at 8 a. m. July 2' (the text layer prints 'July 3')"),
    (r"\b234 on 25 July", "Thomson (OR27-1-R261 p. 744) prints 224 present for duty on 25 July (the text layer prints 234)"),
    (r"33 miles, in rain", "Dobke (OR27-1-R256 p. 736) prints 'marching 32 miles from Emmitsburg' (the text layer prints 33)"),
    (r"365 enlisted men went in", "Creighton (OR27-1-R296 p. 841) prints 265 enlisted men and 247 (the text layer prints 365 and 347)"),
    (r"21 officers and 339 enlisted men", "Hawley (OR27-1-R292 p. 824) prints 21 officers and 239 enlisted men (the text layer prints 339)"),
    (r"\(received 3 p\. ?m\.\)", "Schenck's dispatch of 25 June 1863 (OR27-3 p. 327) is headed '(Received 2 p. m.)' (the text layer prints 3)"),
    (r"Howard to Meade, 10 p\. ?m\.", "the dispatch of 10 p. m., 1 July, that prints 'The loss in my corps is about 3,000' is addressed to Butterfield, Chief of Staff (OR27-1-R243 p. 697)"),
    (r"night of the 3d instant", "Greene (OR27-1-R307 p. 857) prints 'the night of the 2d instant' for Colonel Lane's wound (the text layer prints 3d)"),
    (r"70 swords in the five regiments of Greene's brigade on the evening", "NY-GB-1902-v3 p. 1013 prints 'On the afternoon of the 2d of July' for the five regiments of Greene's brigade"),
    (r"spring camp near Stafford Court House", "NY-GB-1902-v3 p. 940 names no camp for the issue of the stars (it prints the review at Stafford Court House on 10 April and a halt northwest of it on 26 April)"),
)
_MIS = [(re.compile(p, re.I), m) for p, m in MISQUOTES]
ORDER = re.compile(r'runs? the words of the line out of order \(([^)]*)\)[^"]*?(?:the scan[^"]*?reads|prints) "([^"]*)"', re.I)
CAVEATS = (('Eleventh', 'Battery K'), ('Twelfth', 'Battery M'))
HELD = re.compile(r"(no scan[^\"]{0,40}held|scans? (?:of (?:the|this) (?:volume|book|item|history)[^\"]{0,12} )?(?:is |are )?not held|not held[^\"]{0,30}scan|no page scan)", re.I)


def reset():
    _STATE.clear()


def _tokens(s):
    return re.findall(r'\S+', s.replace('"', ''))


def _sim(a, b):
    import difflib
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def order_findings(o):
    n = o.get('note')
    if not isinstance(n, str):
        return []
    m = ORDER.search(n)
    if not m:
        return []
    ta, tb = _tokens(m.group(1)), _tokens(m.group(2))
    if len(ta) == len(tb) and ta and all(_sim(x, y) > 0.5 for x, y in zip(ta, tb)):
        return [('NOTE_LAYER_ORDER_FALSE', 'the note says the text layer runs the words of the line out of order, but the layer string it quotes (%r) and the scan reading it gives (%r) run word for word in the same order: the layer misprints letters; say which letters' % (m.group(1)[:60], m.group(2)[:60]))]
    return []


def misquote_findings(o):
    n = o.get('note')
    texts = [n] if isinstance(n, str) else []
    v = o.get('value')
    if isinstance(v, dict) and isinstance(v.get('note'), str):
        texts.append(v['note'])
    out = []
    for t in texts:
        for rx, msg in _MIS:
            if rx.search(t):
                out.append(('NOTE_LAYER_MISQUOTE', 'the note states what the text layer misprints or what a reading found wrong: %s' % msg))
    return out


def caveat_findings(o):
    if o.get('field') != 'strength' or o.get('report_id') != 'OR27-1-R008' or o.get('printed_page') != 153:
        return []
    v = o.get('value') or {}
    lab = str(v.get('label_read') or '')
    out = []
    for corps, bat in CAVEATS:
        if re.match(r'^Total %s Army Corps' % corps, lab) and bat not in str(v.get('scope') or ''):
            out.append(('STRENGTH_CAVEAT_NOT_CARRIED', 'the total of the %s Corps includes the Artillery Brigade row, which the return marks "Does not include %s": the scope carries the caveat (DEC-QC25C-VALUES)' % (corps, bat)))
    return out


def _held():
    if 'held' not in _STATE:
        try:
            import kit_evidence_lib as K
            p = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc25', 'HELD-INVENTORY.json')
            _STATE['held'] = set(json.load(open(p, encoding='utf-8')).get('sources', {}))
        except Exception:
            _STATE['held'] = set()
    return _STATE['held']


def held_findings(o):
    sid = o.get('source_id')
    if sid not in _held():
        return []
    v = o.get('value')
    txt = json.dumps([o.get('note'), o.get('waive_rules'), o.get('waive_numbers'), v.get('note') if isinstance(v, dict) else None], ensure_ascii=False)
    m = HELD.search(txt)
    if not m:
        return []
    return [('SCAN_HELD_WAIVER_FALSE', 'the line says that no scan of its source %s is held, but the volume is in qc25/HELD-INVENTORY.json: read the scan and say what it shows' % sid)]


def timeofday_findings(o):
    n = o.get('note')
    basis = ' '.join(b.get('text', '') for b in (o.get('as_of_basis') or []) if isinstance(b, dict))
    if not isinstance(n, str) or not basis:
        return []
    sup = ' '.join([o.get('quote') or ''] + [a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict)] + [basis])
    unquoted = re.sub(r"(?<!\w)'[^']*'(?!\w)|\"[^\"]*\"", '', n)
    if re.search(r'\bevening\b', unquoted, re.I) and re.search(r'\bafternoon\b', basis, re.I) and not re.search(r'\bevening\b', sup, re.I):
        return [('TIME_OF_DAY_NOTE_VS_BASIS', 'the note says evening but the as_of_basis text of the line prints afternoon, and no quote, anchor or basis prints evening')]
    return []


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    return order_findings(o) + misquote_findings(o) + caveat_findings(o) + held_findings(o) + timeofday_findings(o)
