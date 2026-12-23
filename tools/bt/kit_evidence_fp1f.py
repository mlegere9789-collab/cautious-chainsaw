"""FP1 fix lane F: mechanical rules of the kit evidence checker for the families that the full-population second reader found in us-5c, us-6c and us-cav (fp1/second/*.verdicts.jsonl),
hooked in kit_evidence_check.py beside kit_evidence_qc27c.py under --strict.

FP1 read all 7,032 lines of the 26 groups and confirmed 614 defects (8.7%). Lane F (us-5c, us-6c, us-cav: 57 defects, 43 borderline, 1 unreadable) turned the repeated faults that a check can see into rules,
all ERROR and in RULE_CODES, so that a line can carry a reasoned waiver (DEC-FP1F-RULES):

    WAIVER_SCAN_HELD            a note, value note or waiver that says the scan, image or page of the source is not held, where the volume of the line's source is held as a PDF (tmp/digits2/pdf,
                                tmp/kit-plan/or27-pdf): the scan is read, so the sentence is false (us-5c:0231; the same sentence stood on us-12c:0266 and us-3c-2d:0191)
    QUOTE_MODE_NO_CORRECTION    quote_mode ocr_corrected (without image_read) on a line whose quote equals the text layer at the offset after spacing is collapsed: no token is corrected, so the mode and the image
                                block label a correction that does not exist (us-5c:0044, 0045, us-6c:0066, 0067, 0103; us-1c:0281)
    NOTE_BADGE_TEMPLATE_OFF_FIELD  the badge-line sentence 'not a day any source gives for the badge' on a line whose kit_field is not badge (us-6c:0248, 0251: arms lines)
    DETAIL_COMPANIES_PRESENT    a roster line whose value.detail is 'N companies present.': the table prints the company count in parentheses and never says 'present' (DEC-QC26B-VALUES; 12 lines of us-5c)
    KIND_TOTAL_WITH_RANK        a casualties line whose quote prints 'N enlisted men <kind>' while value.<kind> holds only {total}: the printed rank is dropped (DEC-QC27B-VALUES; us-5c:0194)
    AS_OF_CONTEXT_CIRCULAR      an as_of_basis item whose context is the date of a circular that the report answers ('of date August 1, 1863', 'circular received August 18'), not the dateline of the report
                                (DEC-QC27A-CONTEXT; us-6c:0160, us-1c:0067, 0068, 0158)

ENFORCED_GROUPS: the rules read the lines of the groups that lane F owns. The same families stand in lines of other groups (fp1/fix/FAMILIES-OTHER-F.json lists them): a line of another group is not read until the
coordinator sets ENFORCE_ALL = True here, after the lanes that own those lines have fixed them.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('WAIVER_SCAN_HELD', 'QUOTE_MODE_NO_CORRECTION', 'NOTE_BADGE_TEMPLATE_OFF_FIELD', 'DETAIL_COMPANIES_PRESENT', 'KIND_TOTAL_WITH_RANK', 'AS_OF_CONTEXT_CIRCULAR')
LINE_CODES = CODES
GROUP_CODES = ()
ENFORCED_GROUPS = ('us-5c', 'us-6c', 'us-cav')
ENFORCE_ALL = True       # promoted by DEC-PROMOTE-FP2: the 26 groups hold no hit of the lane-F rules
_STATE = {}


def reset():
    _STATE.clear()


def enforced(o):
    if ENFORCE_ALL:
        return True
    return str(o.get('id') or '').split(':')[0] in ENFORCED_GROUPS


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def note_text(o):
    out = [o.get('note')]
    v = o.get('value')
    if isinstance(v, dict):
        out.append(v.get('note'))
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out += list(w.values())
    wn = o.get('waive_numbers')
    if isinstance(wn, str):
        out.append(wn)
    return ' '.join(x for x in out if isinstance(x, str))


# ---- WAIVER_SCAN_HELD
NOT_HELD = re.compile(r"(?i)(scan|image|page)s?[^.;]{0,50}\bnot held|not held[^.;]{0,30}(scan|image)|(scan|image)s? (is|are) not (held|available)|no scan (is )?held")


def held_pdfs():
    if 'pdfs' not in _STATE:
        names = set()
        for d in (('tmp', 'digits2', 'pdf'), ('tmp', 'kit-plan', 'or27-pdf')):
            p = os.path.join(K.ROOT, *d)
            if os.path.isdir(p):
                names |= set(os.listdir(p))
        _STATE['pdfs'] = names
    return _STATE['pdfs']


def pdf_name(src):
    rec = getattr(src, 'rec', None) or {}
    if rec.get('pdf'):
        return os.path.basename(rec['pdf'])
    lp = rec.get('local_path')
    if not lp:
        return None
    b = re.sub(r'_djvu\.txt$', '', os.path.basename(lp)).split('__')[-1]
    return b + '.pdf'


def scan_held_findings(o, src):
    if not NOT_HELD.search(note_text(o)):
        return []
    name = pdf_name(src)
    if name and name in held_pdfs():
        return [('WAIVER_SCAN_HELD', 'a note or waiver says that the scan is not held, but %s is held under tmp/: read the page and say what it prints (DEC-FP1F-RULES)' % name)]
    return []


# ---- QUOTE_MODE_NO_CORRECTION
def raw_text(src):
    p = getattr(src, 'path', None)
    if not p or not os.path.exists(p):
        return None
    if p not in _STATE:
        with open(p, encoding='utf-8', newline='') as f:
            _STATE[p] = f.read()
    return _STATE[p]


def mode_findings(o, src, start=None):
    if o.get('quote_mode') != 'ocr_corrected' or o.get('image_read') or not isinstance(o.get('quote'), str):
        return []
    off = o.get('offset')
    raw = raw_text(src)
    if raw is None or not isinstance(off, int):
        return []
    q = norm(o['quote'])
    if q and norm(raw[off:off + len(o['quote']) * 3 + 200]).startswith(q):
        return [('QUOTE_MODE_NO_CORRECTION', 'quote_mode is ocr_corrected, but the quote equals the text layer at the offset once spacing is collapsed: no token is corrected, so drop quote_mode and image (DEC-FP1F-RULES)')]
    return []


# ---- NOTE_BADGE_TEMPLATE_OFF_FIELD
def badge_findings(o):
    if o.get('kit_field') != 'badge' and 'not a day any source gives for the badge' in note_text(o):
        return [('NOTE_BADGE_TEMPLATE_OFF_FIELD', "the badge-line sentence 'not a day any source gives for the badge' stands on a line whose kit_field is %r: say 'for the arm' (or the field) (DEC-FP1F-RULES)" % o.get('kit_field'))]
    return []


# ---- DETAIL_COMPANIES_PRESENT
def companies_findings(o):
    v = o.get('value')
    if o.get('field') == 'roster' and isinstance(v, dict) and re.match(r'^\w+ companies present\.?$', v.get('detail') or ''):
        return [('DETAIL_COMPANIES_PRESENT', "value.detail says '%s': the table prints the company count in parentheses and never says 'present' (DEC-QC26B-VALUES)" % v['detail'])]
    return []


# ---- KIND_TOTAL_WITH_RANK
NUM = r'(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'


def kind_findings(o):
    v, q = o.get('value'), o.get('quote')
    if o.get('field') != 'casualties' or not isinstance(v, dict) or not isinstance(q, str):
        return []
    out = []
    for k in ('killed', 'wounded', 'missing'):
        x = v.get(k)
        if isinstance(x, dict) and set(x) == {'total'} and re.search(NUM + r'\s+enlisted\s+(?:men|man)\s+(?:were\s+)?' + k, q, re.I):
            out.append(('KIND_TOTAL_WITH_RANK', "value.%s holds only a total, but the quote prints the rank ('enlisted men %s'): carry {'enlisted': n} (DEC-QC27B-VALUES)" % (k, k)))
    return out


# ---- AS_OF_CONTEXT_CIRCULAR
CIRC = re.compile(r'(?i)\b(of date|circular received|circular of|in obedience to circular)\b')
HEAD = re.compile(r'(?i)\b(headquarters|hdqrs|camp|near)\b')


def circular_findings(o, src=None):
    out = []
    b = o.get('as_of_basis')
    raw = raw_text(src) if src is not None else None
    for n, it in enumerate(b if isinstance(b, list) else []):
        c = it.get('context') if isinstance(it, dict) else None
        t = c.get('text') if isinstance(c, dict) else None
        if not isinstance(t, str) or HEAD.search(t):
            continue
        seen = t
        if raw is not None and isinstance(c.get('offset'), int):
            co = c['offset']
            seen = norm(raw[max(0, co - 60):co] + ' ' + t)          # the words that lead into the context ('... of date' + 'August 1, 1863')
        if CIRC.search(seen):
            out.append(('AS_OF_CONTEXT_CIRCULAR', "as_of_basis[%d]: the context is the date of a circular that the report answers, not the dateline of the report (DEC-QC27A-CONTEXT)" % n))
    return out


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence' or not enforced(o):
        return []
    out = []
    out += scan_held_findings(o, src)
    out += mode_findings(o, src, start)
    out += badge_findings(o)
    out += companies_findings(o)
    out += kind_findings(o)
    out += circular_findings(o, src)
    return out


if __name__ == '__main__':
    print(__doc__)
