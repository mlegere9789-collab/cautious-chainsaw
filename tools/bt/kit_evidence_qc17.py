"""QC-17 mechanical rules of the kit evidence checker (hooked in kit_evidence_check.py beside the QC-13 to QC-16 rules, under --strict).

QC 17 read 300 lines independently (two readers) and confirmed 80 defective or borderline lines. The classes of them that a token check can see are line rules here (all ERROR, in RULE_CODES so that a
line can carry a reasoned waiver). Each was measured on the whole population before it went to error (QC-SWEEP-4-LOG.md, 'QC-17 fixes'):

    QUOTE_NAMES_UNIT_NUM  the note says the quoted passage does not name the unit, but the quote carries the regiment's number (digits, spelled, OCR-damaged) beside its state: delete the sentence
                          (the older QUOTE_NAMES_UNIT reads the plan's name patterns and missed 'Forty-se^cond Mississippi', 'Sixty-third North Carolina (Fifth Cav.)' and the like)
    BASIS_ADDENDA_PAGE    a casualties line of the Addenda compilation of the Confederate returns (OR27-2-R427, printed page 337 and after) with the basis token casualty_return: the token of that table is
                          corrected_return (casualty_return is Guild's return, pages 329 to 335)
    NOTE_RETURN_FIGURE    a casualties line whose note says that the return, the report or the table gives a total other than the line's own (the same quantity, within half to one and two thirds) and
                          that declares neither a conflict key nor a distinct_basis: two sources state different totals, and every source conflict is a scenario
    ROLL_ROW_AS_PRINTED   a roll-read line (an anchor that is the reading's page heading) whose value note says 'the roll prints NAME as RANK' where the rank column of the quoted row prints a ditto or a
                          group heading of another rank, or whose note says 'a date of muster into service of X' where X is not the date the row prints
"""
import re

import kit_evidence_rules as RU

# ------------------------------------------------------------------------------------------------------------------------------
# QUOTE_NAMES_UNIT_NUM
_NOT_NAMED = re.compile(r"(?:quoted passage|quote|sentence|passage|row|line)\s+(?:does not|doesn't|do not|never)\s+name\s+the\s+unit", re.I)
_STATE = {'pa': 'pennsylvania', 'ny': 'new york', 'ma': 'massachusetts', 'nj': 'new jersey', 'nh': 'new hampshire', 'me': 'maine', 'vt': 'vermont', 'ct': 'connecticut', 'ri': 'rhode island',
          'mi': 'michigan', 'wi': 'wisconsin', 'mn': 'minnesota', 'in': 'indiana', 'oh': 'ohio', 'il': 'illinois', 'md': 'maryland', 'de': 'delaware', 'wv': 'west virginia', 'va': 'virginia',
          'nc': 'north carolina', 'sc': 'south carolina', 'ga': 'georgia', 'al': 'alabama', 'ms': 'mississippi', 'la': 'louisiana', 'tn': 'tennessee', 'tx': 'texas', 'fl': 'florida',
          'ar': 'arkansas', 'ky': 'kentucky', 'mo': 'missouri', 'ia': 'iowa'}


def _clean(q):
    return re.sub(r"(?<=[A-Za-z])[\^'*\u2019](?=[A-Za-z])", '', q)


def unit_named_findings(o):
    if o.get('type') != 'evidence' or not isinstance(o.get('note'), str) or not _NOT_NAMED.search(o['note']) or not isinstance(o.get('quote'), str):
        return []
    m = re.search(r'(?:^|[-.])(\d+)([a-z]{2})$', o.get('unit_id') or '', re.I)
    if not m or m.group(2).lower() not in _STATE:
        return []
    n, st = int(m.group(1)), _STATE[m.group(2).lower()]
    q = RU.nt(_clean(o['quote']))
    if re.search(r'(?<![0-9])%d(?:st|nd|rd|th|d)?(?![0-9])' % n, q) and st in q:
        return [('QUOTE_NAMES_UNIT_NUM', 'the note says the quoted passage does not name the unit, but the quote names the %d%s regiment of %s: delete the sentence (and say in the note why the line is inferred, if it is)' % (n, 'th', st))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# BASIS_ADDENDA_PAGE
ADDENDA_FIRST_PAGE = 337


def basis_addenda_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'casualties' or o.get('basis') != 'casualty_return' or o.get('report_id') != 'OR27-2-R427':
        return []
    p = o.get('printed_page')
    if isinstance(p, int) and not isinstance(p, bool) and p >= ADDENDA_FIRST_PAGE:
        return [('BASIS_ADDENDA_PAGE', 'p. %d of OR27-2-R427 is the Addenda compilation (a corrected or revised return): its basis token is corrected_return; casualty_return is Guild\'s return (pp. 329-335)' % p)]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# NOTE_RETURN_FIGURE
_GIVES = re.compile(r"\b(?:the\s+)?(?:return|report|table|addenda|inscription|history|summary|roll)(?:'s)?\s+(?:row\s+)?(?:gives|prints|has|states|reads|puts)\s+(?:about\s+)?(\d[\d,]*)(?!\s*(?:killed|wounded|captured|missing|enlisted|officers?|men\b|horses|\+|and|in all))", re.I)


def note_return_figure_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'casualties' or o.get('conflict') or o.get('distinct_basis') or o.get('supersedes') or not isinstance(o.get('value'), dict):
        return []
    v = o['value']
    own = v.get('total') or v.get('high') or v.get('low')
    if not isinstance(own, int) or isinstance(own, bool):
        return []
    texts = [o.get('note') if isinstance(o.get('note'), str) else '', v.get('note') if isinstance(v.get('note'), str) else '']
    for t in texts:
        for sent in re.split(r'(?<=[.;])\s+', t):
            if re.search(r'(?i)\bsame\b', sent):
                continue
            for m in _GIVES.finditer(sent):
                n = int(m.group(1).replace(',', ''))
                if n != own and 0.5 * own <= n <= 1.7 * own:
                    return [('NOTE_RETURN_FIGURE', 'the note says another source gives %d for the quantity this line states as %d, and the line declares neither a conflict key nor a distinct_basis: carry the two as a conflict set' % (n, own))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# ROLL_ROW_AS_PRINTED
_DATE = r"(?:Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.? \d{1,2},? ?'?\d{2,4}"
_RANKNORM = {'captain': 'capt', 'lieutenant': 'lt', 'lieut': 'lt', 'sergeant': 'sgt', 'major': 'maj', 'colonel': 'col', 'quartermaster': 'qm', 'adjutant': 'adjt', 'surgeon': 'surg'}


def _rk(x):
    x = re.sub(r'[^a-z0-9 ]', ' ', (x or '').lower())
    return ' '.join(_RANKNORM.get(w, w) for w in x.split())


def roll_row_findings(o):
    if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str) or not isinstance(o.get('value'), dict):
        return []
    if not any(isinstance(a, dict) and isinstance(a.get('text'), str) and a['text'].startswith('== ') for a in (o.get('anchor') or [])):
        return []
    v, q, n = o['value'], o['quote'], o.get('note') or ''
    vn = v.get('note') if isinstance(v.get('note'), str) else ''
    name, rp = v.get('name'), v.get('rank_printed')
    if not (isinstance(name, str) and isinstance(rp, str) and q.startswith(name)):
        return []
    rest = q[len(name):].strip()
    out = []
    m = re.match(r"(?P<rank>.*?) (?P<date>" + _DATE + r"),? (?P<term>\d)\.? ?(?P<rem>.*)$", rest)
    if m:
        mm = re.search(r'date of muster into service of (.*?) and no remark', n)
        if mm and mm.group(1).strip() != m.group('date').strip():
            out.append(('ROLL_ROW_AS_PRINTED', 'the note says the row prints a date of muster into service of %r, the row prints %r' % (mm.group(1)[:40], m.group('date'))))
        br = re.search(r'\[(.*?)\]', m.group('rank'))
        if br and vn.startswith('the roll prints %s as %s' % (name, rp)) and _rk(br.group(1)) != _rk(rp) and m.group('rank').strip().startswith('do'):
            out.append(('ROLL_ROW_AS_PRINTED', 'the value note says the roll prints %s as %s, but the rank column prints a ditto for [%s]: say that the rank at the battle is read from the remarks' % (name, rp, br.group(1))))
    else:
        br = re.search(r'\[(.*?)\]', rest)
        if br and vn.startswith('the roll prints %s as %s' % (name, rp)) and _rk(br.group(1)) != _rk(rp):
            out.append(('ROLL_ROW_AS_PRINTED', 'the value note says the roll prints %s as %s, but the row stands under the heading [%s]: say that the rank at the battle is read from the remarks' % (name, rp, br.group(1))))
    return out


CODES = ('QUOTE_NAMES_UNIT_NUM', 'BASIS_ADDENDA_PAGE', 'NOTE_RETURN_FIGURE', 'ROLL_ROW_AS_PRINTED')


def line_findings(o):
    """All QC-17 line rules of one evidence line"""
    if o.get('type') != 'evidence':
        return []
    return unit_named_findings(o) + basis_addenda_findings(o) + note_return_figure_findings(o) + roll_row_findings(o)
