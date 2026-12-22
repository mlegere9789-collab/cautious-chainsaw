"""FP1 fix lane A (us-1c): mechanical rules for the families that the full-population read of the kit evidence (fp1/confirmed.json) found in group us-1c, hooked in kit_evidence_check.py beside
kit_evidence_qc27c.py under --strict. The full-population read (7,032 lines, two readers) confirmed 614 defects; the families of lane A that a check can see are:

    LABEL_READ_MULTI_ROW        value.label_read names two or more corps ('First Army Corps (Reynolds) . . Second Army Corps (Hancock) . Third Army Corps (Sickles)'): the text layer runs the labels of
                                three rows together and the figures are those of one row; label_read is the label of the row whose figures the line carries (us-1c:0138-0140; DEC-FP1A-LABELROW)
    VALUE_NOTE_FRAGMENT         a value.note or value.detail that ends with ';', ',' or ':' (an unfinished clause shipped as data: us-1c:0316, 0467, 0550; DEC-FP1A-FRAGMENT)
    KILLED_ROW_SERVICE_AFTER    a killed or mortally_wounded officer line whose note carries the roll template 'keep him in the service after 3 July 1863': the row's last date IS the day of his death
                                (us-1c:0821; DEC-FP1A-KILLEDROW)
    SCAN_HELD_CLAIMED_UNHELD    (warning in lane A: the hits are outside group us-1c) a note, value note or waiver that says the scan of the volume is not held where a PDF of the line's source is held
                                (qc25/HELD-INVENTORY.json): us-1c:0407 (NY at Gettysburg vol. 2; its p. 729 was read), us-12c:0266, us-2c-2d3d:0432, us-3c-2d:0191, us-5c:0231 (DEC-FP1A-SCANHELD)

All are in RULE_CODES (a line may carry a reasoned waiver); SCAN_HELD_CLAIMED_UNHELD is in ADVISORY (kit_evidence_rules.py) until the coordinator promotes it after the other lanes land.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('LABEL_READ_MULTI_ROW', 'VALUE_NOTE_FRAGMENT', 'KILLED_ROW_SERVICE_AFTER', 'SCAN_HELD_CLAIMED_UNHELD')
HELD_INVENTORY = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc25', 'HELD-INVENTORY.json')
_STATE = {}


def reset():
    _STATE.clear()


def label_findings(o):
    v = o.get('value')
    if isinstance(v, dict) and isinstance(v.get('label_read'), str) and len(re.findall(r'Army Corps', v['label_read'])) >= 2:
        return [('LABEL_READ_MULTI_ROW', 'value.label_read names two or more corps (%r): it is the label of the one row whose figures the line carries; the run of labels is the text layer\'s, say so in the note (DEC-FP1A-LABELROW)' % v['label_read'][:80])]
    return []


def fragment_findings(o):
    v = o.get('value')
    out = []
    if isinstance(v, dict):
        for k in ('note', 'detail'):
            t = v.get(k)
            if isinstance(t, str) and re.search(r'[;:,]\s*$', t):
                out.append(('VALUE_NOTE_FRAGMENT', 'value.%s ends with %r: an unfinished clause (DEC-FP1A-FRAGMENT)' % (k, t.strip()[-1])))
    return out


def killed_findings(o):
    v = o.get('value')
    if isinstance(v, dict) and v.get('event') in ('killed', 'mortally_wounded') and isinstance(o.get('note'), str) and re.search(r'keep him in the service after 3 July 1863', o['note']):
        return [('KILLED_ROW_SERVICE_AFTER', 'a killed officer is not kept in the service after 3 July 1863: the last date of the row is the day of his death (DEC-FP1A-KILLEDROW)')]
    return []


def held_sources():
    if 'held' not in _STATE:
        s = set()
        try:
            with open(HELD_INVENTORY, encoding='utf-8') as f:
                for p in json.load(f).get('pdfs', []):
                    s.update(p.get('sources') or [])
        except (OSError, ValueError):
            pass
        _STATE['held'] = s
    return _STATE['held']


UNHELD = re.compile(r'no scan of [^.;]{0,50}\bis held|scan of [^.;]{0,60}\bis not held|scan (?:is|was) not held', re.I)


def _strings(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            if k != 'waive_numbers':
                _strings(v, out)
    elif isinstance(x, list):
        for v in x:
            _strings(v, out)
    elif isinstance(x, str):
        out.append(x)
    return out


def held_findings(o):
    sid = o.get('source_id')
    if sid not in held_sources():
        return []
    texts = _strings({k: o[k] for k in ('note', 'value', 'waive_rules', 'distinct_basis') if k in o}, [])
    for t in texts:
        m = UNHELD.search(t)
        if m:
            return [('SCAN_HELD_CLAIMED_UNHELD', 'the text says %r but a scan of %s is held (qc25/HELD-INVENTORY.json): read the page and say what it prints (DEC-FP1A-SCANHELD)' % (m.group(0), sid))]
    return []


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    return label_findings(o) + fragment_findings(o) + killed_findings(o) + held_findings(o)


if __name__ == '__main__':
    print(__doc__)
