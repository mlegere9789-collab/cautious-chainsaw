"""QC-16 mechanical rules of the kit evidence checker (hooked in kit_evidence_check.py beside the QC-13 to QC-15 rules, under --strict).

QC 16 read 300 lines of the evidence independently and found 5 defective (1.7 per cent; 14 of the 711 read in all). The classes that a token check can see are line rules here (all ERROR, in
RULE_CODES so that a line can carry a reasoned waiver). Each was measured on the whole population before it went to error (QC-SWEEP-4-LOG.md, 'QC-16 fixes'):

    PROCESS_PRODUCT      free text (note, basis_note, distinct_basis, the free strings of value, the reasons of waive_rules) that names the product or says what the product models ('the campaign window the
                         Battle Theatre models', 'the theatre', 'the animation', 'the simulation', 'the viewer', 'the player'): a line states what the source says, not what the product does with it
    DAY_SUPPORT_FOREIGN  a documented line whose day of as_of is carried only by a day token of another month or year ('on the 4th of November' for 4 July, 'July 12, 1865' for the 12th of July 1863): the
                         loose day reader of ASOF_DAY_IN_SUPPORT takes 'the 4th' of any month for the day; the line is inferred, or the anchor that dates it is the right one
    DAY_ANCHOR_FAR       a documented line whose day of as_of is carried only by an anchor more than 10,000 characters from the quote in a plain-text volume (a volume has no report to bound the anchor): the
                         sentence that dates the quote stands near it; anchor that one, or make the line inferred
    PRINTED_NAMES        a value.weapons[].printed or value.items[].printed that names a proper noun or gives a number that neither the quote nor an anchor carries ('like a short Springfield rifle, made to
                         sling' where the quote ends at 'made in Richmond'): quote the words, anchor them, or drop them from the value (OCR damage within two letters is read as the word)
    TIER_UNIT_NAME       a documented line of a unit that is not in the plan (unit_id null, the unit named by unit_name) whose quote and anchors name none of the distinctive tokens of that name (state, number,
                         commander named in the name): TIER_UNIT reads plan units only, so such a line stood documented on a unit the passage does not name
"""
import re

import kit_evidence_rules as RU
import kit_evidence_qc13 as Q13
import kit_evidence_qc15 as Q15

# ------------------------------------------------------------------------------------------------------------------------------
# PROCESS_PRODUCT
_PRODUCT = re.compile(r"\bbattle theatre\b|\bthe (?:theatre|theater)\b(?! of (?:war|operations))|\bthe animation\b|\bthe simulation\b|\bthe (?:viewer|player)\b(?! of)|\bwindow the [A-Z][a-z]+ [A-Z][a-z]+ models\b", re.I)


def process_product_findings(o):
    if o.get('type') != 'evidence':
        return []
    texts = [t for _p, t in Q15.free_texts(o)]
    texts += [v for v in (o.get('waive_rules') or {}).values() if isinstance(v, str)]
    for t in texts:
        m = _PRODUCT.search(t)
        if m:
            return [('PROCESS_PRODUCT', 'free text names the product or says what the product models (%r): state what the source says and cite its page' % m.group(0))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# day tokens, strict reading (month and year as printed)
_MON = RU._MON
_MR = '(?:' + '|'.join(sorted(_MON, key=len, reverse=True)) + ')'
_ORD = r'(?:st|nd|rd|th|d)'
_OCR_YEAR = {1803, 1883, 1868}          # the OCR reads 1863 so


def _mentions(text):
    """[(month or None, day, year or None)]: day tokens read with the month and the year that stand beside them"""
    out = []
    t = re.sub(r'(?i)\b(%s)\.?\s+[Il](?=\s*,?\s*18\d\d)' % _MR, r'\1 1', text)
    for m in re.finditer(r'\b(%s)\b\.?\s*(?:the\s+)?(\d{1,2})(?!\d)(?:%s)?(?:\s*(?:,|and|&|to|-|\u2013|\u2014)\s*(?:the\s+)?(\d{1,2})(?!\d)(?:%s)?)*(?:\s*,?\s*(18\d\d))?' % (_MR, _ORD, _ORD), t, re.I):
        seg = m.group(0)
        days = {int(x) for x in re.findall(r'(?<!\d)(\d{1,2})(?!\d)', re.sub(r'18\d\d', '', seg))}
        r = re.search(r'(\d{1,2})\w*\s*(?:to|-|\u2013|\u2014)\s*(?:the\s+)?(\d{1,2})', seg)
        if r and int(r.group(2)) > int(r.group(1)):
            days |= set(range(int(r.group(1)), int(r.group(2)) + 1))
        yr = int(m.group(4)) if m.group(4) else None
        for d in days:
            out.append((_MON[m.group(1).lower()], d, yr))
    for m in re.finditer(r'\b(\d{1,2})%s?\s*(?:day\s+)?(?:of\s+)?(%s)\b\.?(?:\s*,?\s*(18\d\d))?' % (_ORD, _MR), t, re.I):
        out.append((_MON[m.group(2).lower()], int(m.group(1)), int(m.group(3)) if m.group(3) else None))
    for m in re.finditer(r'\b(?:the|on|of)\s+(\d{1,2})%s\b(?!\s+(?:of\s+)?%s)' % (_ORD, _MR), t, re.I):
        out.append((None, int(m.group(1)), None))
    return out


def _foreign(mo, yr, d):
    return (mo is not None and mo != d.month) or (yr is not None and yr != d.year and 1840 <= yr < 1900 and yr not in _OCR_YEAR)


def _own(mo, yr, d):
    return (mo is None or mo == d.month) and (yr is None or yr == d.year or yr in _OCR_YEAR)


def _skip_day_line(o):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or not isinstance(o.get('quote'), str) or o.get('basis') == 'derived':
        return None
    a = RU.parse_asof(o.get('as_of'))
    if not a or (a[0] == Q13.WINDOW[0] and a[1] == Q13.WINDOW[1]):
        return None
    table = o.get('basis') in Q13.UNIT_ROW_BASES or o.get('quote_mode') == 'image_row'
    if table and a[0] != a[1]:
        return None
    return a


def _basis_text(o):
    out = []
    for it in Q15.basis_items(o):
        if isinstance(it, dict):
            out += [str(it.get('text', '')), str((it.get('context') or {}).get('text', '')) if isinstance(it.get('context'), dict) else '']
    return out


def day_support_foreign_findings(o):
    a = _skip_day_line(o)
    if a is None:
        return []
    anchors = [x.get('text', '') for x in (o.get('anchor') or []) if isinstance(x, dict)]
    T = ' . '.join([o['quote']] + anchors + _basis_text(o))
    Tn = re.sub(r'(?i)\b(%s)\.?\s+[Il](?=\s*,?\s*18\d\d)' % '|'.join(sorted(Q13.MONTHS, key=len, reverse=True)), r'\1 1', T)
    pts = RU.day_mentions(Tn)[0]
    ments = _mentions(T)
    bad = []
    for d in sorted({a[0], a[1]}):
        if not Q13._has_day(pts, d) or Q13._boundary_named(d, Tn):
            continue
        if any(dd == d.day and _own(mo, yr, d) for mo, dd, yr in ments):
            continue
        if any(dd == d.day and _foreign(mo, yr, d) for mo, dd, yr in ments):
            bad.append(d.isoformat())
    if bad:
        return [('DAY_SUPPORT_FOREIGN', 'the day%s %s of as_of stand%s in the quote and the anchors only as a day of another month or year (e.g. "the 4th of November"): anchor the sentence that dates the quote, or make the line tier inferred' %
                 ('s' if len(bad) > 1 else '', ', '.join(bad), '' if len(bad) > 1 else 's'))]
    return []


FAR = 10000


def day_anchor_far_findings(o):
    a = _skip_day_line(o)
    if a is None or o.get('report_id') is not None or str(o.get('source_id', '')).startswith('OR27') or not isinstance(o.get('offset'), int) or not o.get('anchor'):
        return []
    q = o['quote']
    bad = []
    for d in sorted({a[0], a[1]}):
        if any(dd == d.day and _own(mo, yr, d) for mo, dd, yr in _mentions(q)):
            continue
        car = [x for x in o['anchor'] if isinstance(x, dict) and isinstance(x.get('offset'), int) and any(dd == d.day and _own(mo, yr, d) for mo, dd, yr in _mentions(x.get('text', '')))]
        if car and all(abs(x['offset'] - o['offset']) > FAR for x in car):
            bad.append(d.isoformat())
    if bad:
        return [('DAY_ANCHOR_FAR', 'the day%s %s of as_of stand%s only in an anchor more than %d characters from the quote (a plain-text volume has no report to bound it): anchor the sentence near the quote that dates it, or make the line tier inferred' %
                 ('s' if len(bad) > 1 else '', ', '.join(bad), '' if len(bad) > 1 else 's', FAR))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# PRINTED_NAMES
def _near(w, toks):
    import difflib
    wl = w.lower()
    for t in toks:
        if t == wl:
            return True
        if len(wl) >= 5 and abs(len(t) - len(wl)) <= 2 and difflib.SequenceMatcher(None, t, wl).ratio() >= 0.75:
            return True
        if 3 <= len(wl) <= 4 and len(t) == len(wl) and sum(1 for x, y in zip(t, wl) if x != y) <= 1:
            return True
    return False


_ORD_WORDS = {'first': 'one', 'second': 'two', 'third': 'three', 'fourth': 'four', 'fifth': 'five', 'sixth': 'six', 'seventh': 'seven', 'eighth': 'eight', 'ninth': 'nine', 'tenth': 'ten',
              'eleventh': 'eleven', 'twelfth': 'twelve', 'thirteenth': 'thirteen', 'fourteenth': 'fourteen', 'fifteenth': 'fifteen', 'sixteenth': 'sixteen', 'seventeenth': 'seventeen',
              'eighteenth': 'eighteen', 'nineteenth': 'nineteen', 'twentieth': 'twenty', 'thirtieth': 'thirty', 'fortieth': 'forty', 'fiftieth': 'fifty', 'sixtieth': 'sixty',
              'seventieth': 'seventy', 'eightieth': 'eighty', 'ninetieth': 'ninety', 'hundredth': 'hundred'}


def _ordinals_as_cardinals(t):
    """'One hundred and thirty-fourth New York' -> 'One hundred and thirty-four New York': a spelled ordinal prints its number (the regiments of the New York volumes are named so)"""
    return re.sub(r'(?i)\b(%s)\b' % '|'.join(sorted(_ORD_WORDS, key=len, reverse=True)), lambda m: _ORD_WORDS[m.group(1).lower()], t)


def printed_names_findings(o, anchors=None):
    if o.get('type') != 'evidence' or o.get('tier') not in ('documented', 'inferred') or o.get('basis') == 'derived' or not isinstance(o.get('quote'), str):
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    members = []
    for key in ('weapons', 'items'):
        for n, it in enumerate(v.get(key) or []):
            if isinstance(it, dict) and isinstance(it.get('printed'), str):
                members.append(('value.%s[%d].printed' % (key, n), it['printed']))
    if not members:
        return []
    texts = [o['quote']] + [x.get('text', '') for x in (anchors if anchors is not None else (o.get('anchor') or [])) if isinstance(x, dict)]
    sup = ' '.join(texts)
    toks = {t.lower() for t in re.findall(r"[A-Za-z^*][A-Za-z'\^*-]{1,}", sup)} | {re.sub(r"'s?$", '', t.lower().strip("'")) for t in re.findall(r"[A-Za-z][A-Za-z']+", sup)}
    nums = set(re.findall(r'\d+', sup)) | {str(n) for n in Q13.number_tokens(sup)} | {str(n) for n in Q13.number_tokens(_ordinals_as_cardinals(sup))}
    miss = []
    for path, s in members:
        for w in Q13.proper_tokens(Q13._strip_claim(s)):
            if not _near(re.sub(r"'s?$", '', w.strip("'")), toks):
                miss.append('%s: %s' % (path, w))
        for n in Q13.number_tokens(Q13._strip_claim(s)):
            if str(n) not in nums and not Q13._compound_number(s, n, Q13.Support(o, [{'text': x.get('text', '')} for x in (o.get('anchor') or []) if isinstance(x, dict)], None)):
                miss.append('%s: %s' % (path, n))
    if miss:
        return [('PRINTED_NAMES', 'the value prints what neither the quote nor an anchor carries: %s. Quote the words, anchor them, or drop them from the value' % ' | '.join(miss[:4]))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# TIER_UNIT_NAME
def tier_unit_name_findings(o, anchors=None):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or o.get('unit_id') or not isinstance(o.get('unit_name'), str) or not isinstance(o.get('quote'), str):
        return []
    sup = Q13._support_text(o, anchors if anchors is not None else o.get('anchor'))
    name = re.sub(r'(?i)\b(?:together|both|combined)\b', ' ', o['unit_name'])
    if RU.designation_named(name, sup) or RU.designation_named(re.sub(r'(?i)\bUnited States\b', 'U. S.', name), sup):
        return []
    people = re.findall(r'\(([A-Z][A-Za-z\.\' ]+)\)', name)          # 'Company C (Wingfield), Sumter Battalion': the commander in brackets names the unit
    if any(RU.designation_named(p, sup) and RU.nt(p) for p in people):
        return []
    return [('TIER_UNIT_NAME', 'tier documented, but neither the quote nor an anchor carries the name tokens of the unit (%s; the unit is not in the plan, so TIER_UNIT does not read it): anchor the heading or sentence that names it, or make the line inferred' % name[:60])]


def line_findings(o, anchors=None):
    """All QC-16 line rules of one evidence line"""
    if o.get('type') != 'evidence':
        return []
    return (process_product_findings(o) + day_support_foreign_findings(o) + day_anchor_far_findings(o) + printed_names_findings(o, anchors) + tier_unit_name_findings(o, anchors))
