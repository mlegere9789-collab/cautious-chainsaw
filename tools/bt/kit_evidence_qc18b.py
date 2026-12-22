"""QC-18 mechanical rules of the kit evidence checker, second file (hooked in kit_evidence_check.py beside the QC-13 to QC-18 rules, under --strict).

QC 18 read 300 lines independently (two readers) and confirmed 118 defective or borderline lines. The classes of them that a token check can see are rules here (all ERROR, in RULE_CODES so that a line can
carry a reasoned waiver). Each was measured on the lines of the 26 groups as they stood before the QC-18 fixes (the snapshot 779546d9) and on the groups after them (QC-SWEEP-4-LOG.md, 'QC-18 fixes, part 2'):

    NOTE_TRUNCATED          a free-text note that is cut off: it names a page and stops ('(OR27-1-R013 p. The quote'), it ends without a closing mark, or a name's initial is left at its end ('...). John P.')
    NOTE_DAY1_ARRIVAL       a note that says that the unit was not engaged on 1 July, was not on the field on 1 July or has no loss of 1 July, on a line whose as_of begins on 1 July: the line starts on a day its own note excludes
    SUPERSEDE_UNDERIVED     (group) an inferred commander or officer line supersedes a documented line of the same field and carries a name that its quote and anchors do not print in full, without naming the superseded line in
                            derived_from: the printed name of the table line is then in no active line's support
    NOTE_FIGURE_OCR         (group) a note that gives, as the figure of a report, return or table, the text layer's misreading of a digit that another line of the same text corrected on the scan (image_read), in a sentence that
                            does not say that it is the text layer's reading
"""
import re

import kit_evidence_rules as RU

# ------------------------------------------------------------------------------------------------------------------------------
# NOTE_TRUNCATED
_PAGE_CUT = re.compile(r'\((?:OR\d+-\d+-R\d+|[A-Z][A-Za-z0-9-]*)\s+p\.\s*(?:[A-Z]|$)')
_INITIAL_TAIL = re.compile(r'\)\.\s+[A-Z][a-z]+(?:\s+[A-Z]\.)+$')


def truncated_findings(o):
    if o.get('type') != 'evidence':
        return []
    out = []
    n = o.get('note')
    if isinstance(n, str) and n.strip():
        t = n.rstrip()
        if len(t) >= 30 and not re.search(r'[.!?)\]"\'\u201d\u2019]$', t):
            out.append(('NOTE_TRUNCATED', 'the note ends without a closing mark (%r): it is cut off or unfinished' % t[-40:]))
        elif _PAGE_CUT.search(t):
            out.append(('NOTE_TRUNCATED', 'the note names a page and stops: %r' % _PAGE_CUT.search(t).group(0)))
        elif _INITIAL_TAIL.search(t):
            out.append(('NOTE_TRUNCATED', 'the note ends with a name cut at its initial: %r' % t[-30:]))
    v = o.get('value')
    vn = v.get('note') if isinstance(v, dict) else None
    if isinstance(vn, str) and (_PAGE_CUT.search(vn) or _INITIAL_TAIL.search(vn.rstrip())):
        out.append(('NOTE_TRUNCATED', 'value.note is cut off: %r' % vn.rstrip()[-40:]))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# NOTE_DAY1_ARRIVAL
_NOT_ENGAGED = re.compile(r"(?:was|were) not (?:engaged|on the field) on 1 July|no loss of this unit can be of 1 July|did not (?:reach|arrive on) the field (?:until|before) 2 July", re.I)


def day1_findings(o):
    if o.get('type') != 'evidence':
        return []
    a = RU.parse_asof(o.get('as_of'))
    n = o.get('note')
    if not a or str(a[0]) != '1863-07-01' or not isinstance(n, str):
        return []
    if o.get('basis') in RU.TABLE_BASES:                      # QC 19 (DEC-QC19-HEADING): a row of a table or return is dated by its heading, as ASOF_CORPS_DAY1 reads it; the note says why the unit's own first day is not entered
        return []
    m = _NOT_ENGAGED.search(n)
    if m:
        return [('NOTE_DAY1_ARRIVAL', 'as_of begins on 1 July but the note says %r: start the line on 2 July, the first day the unit\'s reports give, or say why 1 July stands' % m.group(0))]
    return []


def line_findings(o):
    """All line rules of this file for one evidence line"""
    return truncated_findings(o) + day1_findings(o)


# ------------------------------------------------------------------------------------------------------------------------------
# SUPERSEDE_UNDERIVED (group)
def _words(s):
    return re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ', s or '')).lower().split()


def supersede_underived(lines):
    """{id: message} over the live lines of a group (id, obj)"""
    by = {lid: o for lid, o in lines}
    out = {}
    for lid, o in lines:
        sup = o.get('supersedes')
        if not sup or o.get('tier') == 'documented' or o.get('field') not in ('commander', 'officer'):
            continue
        for t in (sup if isinstance(sup, list) else [sup]):
            T = by.get(t)
            if T is None or T.get('tier') != 'documented' or T.get('field') != o.get('field'):
                continue
            if t in (o.get('derived_from') or []):
                continue
            support = set(_words((o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))))
            name = (o.get('value') or {}).get('name') or ''
            if name and not all(w in support for w in _words(name)):
                out[lid] = "supersedes the documented line %s but its quote and anchors do not print the name %r in full and it does not name %s in derived_from: the printed name of the table line is in no active line's support" % (t, name, t)
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# NOTE_FIGURE_OCR (group)
_GIVES = re.compile(r"\b(?:report|return|table|statement|letter|history|list)(?:'s)?\s+(?:has|gives|prints|reads|states|puts|shows)\s+(?:about\s+)?(\d[\d,]*)", re.I)
_TEXTLAYER = re.compile(r'text layer|OCR|misprint|misread|scan reads|scan prints|the page prints', re.I)


def figure_ocr_findings(lines):
    ocr = []                                                         # (source_id, offset, token) of every digit the text layer misreads, from the image_read of a line
    for lid, o in lines:
        ir = o.get('image_read')
        if isinstance(ir, dict) and isinstance(o.get('offset'), int):
            for c in ir.get('changes') or []:
                if isinstance(c, dict) and c.get('kind', 'digit') == 'digit' and re.fullmatch(r'\d[\d,]*', str(c.get('ocr') or '').strip('.,;:')):
                    ocr.append((o.get('source_id'), o['offset'], str(c['ocr']).strip('.,;:').replace(',', ''), lid))
    out = {}
    if not ocr:
        return out
    for lid, o in lines:
        if not isinstance(o.get('offset'), int):
            continue
        n = o.get('note') if isinstance(o.get('note'), str) else ''
        for sent in re.split(r'(?<=[.;])\s+', n):
            if _TEXTLAYER.search(sent):
                continue
            for m in _GIVES.finditer(sent):
                tok = m.group(1).replace(',', '')
                for sid, off, t, other in ocr:
                    if other != lid and sid == o.get('source_id') and abs(off - o['offset']) <= 3000 and t == tok:
                        out[lid] = 'the note gives %s as the figure of a report, but %s corrects %s to the scan at this place: say that %s is the text layer\'s reading, or give the printed figure' % (tok, other, tok, tok)
    return out


CODES = ('NOTE_TRUNCATED', 'NOTE_DAY1_ARRIVAL', 'SUPERSEDE_UNDERIVED', 'NOTE_FIGURE_OCR')
LINE_CODES = ('NOTE_TRUNCATED', 'NOTE_DAY1_ARRIVAL')
GROUP_CODES = ('SUPERSEDE_UNDERIVED', 'NOTE_FIGURE_OCR')
