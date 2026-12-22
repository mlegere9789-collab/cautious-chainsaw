"""QC-22 mechanical rules of the kit evidence checker, part B: days, tiers, derived sums and list headings (hooked in kit_evidence_check.py beside the QC-21 rules, under --strict).

QC 22 read 300 lines independently (two readers) and confirmed 63 lines (main sample 6.3%, changed lines 7.3%, image-read 1.7%; target 2%). The defects of the day, tier and conflict classes were: a list line
that kept the span of the battle where the unit's own report prints the unit's only action on one day (the Libby, Tippin and Trepp reports of the Third Corps), a documented line whose day stands in an anchor
or a side-heading that other days of the book separate from the quote (us-1c:0405, us-3c-1d:0289), a derived sum built on one alternative of a conflict set without saying so (us-art-reserve-horse:0243), a
point date taken from the day a regiment was mustered for a fact that lasted longer (us-12c:0241), and a row of a list whose brigade is printed only in a heading that is not an anchor (cs-mclaws:0036-0046).
The families were probed over the 26 groups, every hit was read against the source, the true ones were fixed, and the classes a token check can see are the rules below (all ERROR, in RULE_CODES so that
a line can carry a reasoned waiver). Measured on the groups as they stood before the QC-22 part B fixes (the snapshot f3227c06) and after them (QC-SWEEP-4-LOG.md, 'QC-22 fixes, part B'):

    DOC_DAY_SEPARATED         a documented line (not a table row, not the undated default window 1 to 3 July) whose quote does not print a day of its as_of and whose only printing of it is an anchor or an as_of_basis
                              item that a printing of another day (a side-heading, a dateline, 'July 3rd') separates from the quote in the source: the printed day of a documented line is the day of the quote's own
                              section (DEC-QC22-PRINTEDDAY). Anchor the sentence that dates the quote, make the line inferred, or give as_of the days the section prints
    DERIVED_ON_ALTERNATIVE    a derived line (a sum, difference or count built from other lines) that cites a line which is an alternative of a conflict set, whose note does not say that it rests on one alternative
                              (the word 'alternative') (DEC-QC22-DERIVEDALT)
    DAY_FROM_MUSTER           a dress or arms line of inferred tier and one day (as_of) whose as_of_basis, or whose note (a note that says that the passage gives no day), takes that day from the muster, the organization or the
                              enlistment of the regiment while the note does not say that the day is a declared choice of the day from which the state is stated (DEC-QC22-MUSTERDAY)
    DOC_PLACE_UNANCHORED      a documented roster line of a list (basis other than a table of organization or return) whose value.place names a brigade, a division or a battalion by a proper name that neither the quote
                              nor an anchor prints: the heading that groups the rows is an anchor (DEC-QC22-LISTHEADING)
"""
import datetime
import re

import kit_evidence_rules as RU

CODES = ('DOC_DAY_SEPARATED', 'DERIVED_ON_ALTERNATIVE', 'DAY_FROM_MUSTER', 'DOC_PLACE_UNANCHORED')
LINE_CODES = ('DOC_DAY_SEPARATED', 'DAY_FROM_MUSTER', 'DOC_PLACE_UNANCHORED')
GROUP_CODES = ('DERIVED_ON_ALTERNATIVE',)

BATTLE = (datetime.date(1863, 7, 1), datetime.date(1863, 7, 4))
WINDOW = (datetime.date(1863, 7, 1), datetime.date(1863, 7, 3))          # the undated default window (ASOF_DAY_IN_SUPPORT does not read it)
PERSON_EVENTS = {'killed', 'wounded', 'mortally_wounded', 'captured', 'missing', 'died', 'assumed_command', 'relieved'}
TABLE_LIKE = set(RU.TABLE_BASES) | {'derived', 'organization_table'}


# ------------------------------------------------------------------------------------------------------------------------------
# DOC_DAY_SEPARATED
def _asof_days(o):
    a = RU.parse_asof(o.get('as_of'))
    if not a or not (BATTLE[0] <= a[0] <= BATTLE[1] and BATTLE[0] <= a[1] <= BATTLE[1]):
        return None
    n = (a[1] - a[0]).days
    return [a[0] + datetime.timedelta(days=k) for k in range(n + 1)]


def _prints(text, d):
    pts, _m = RU.day_mentions(text or '')
    return any((m is None or m == d.month) and dd == d.day for m, dd in pts)


_HEAD_DAY = re.compile(r"(?mi)^[ \t]*(?:[a-z]+day,?[ \t]+)?(?:july|jul\.|jidy|jnly|jvly|juiy)[ \t]*[1-4](?![0-9])(?:st|d|nd|rd)?\b")


def _foreign(text, days):
    """the days of July 1863 outside `days` that open a line of the text as its own heading ('July 2.', 'JULY 3RD', 'Thursday, July 2'): a side-heading or a dateline of another day of the book, not a day named inside a sentence"""
    ok = {d.day for d in days}
    out = set()
    for m in _HEAD_DAY.finditer(text or ''):
        dd = int(re.search(r'[1-4]', m.group(0)[re.search(r'(?i)(?:july|jul\.|jidy|jnly|jvly|juiy)', m.group(0)).end():]).group(0))
        if dd not in ok:
            out.add(dd)
    return sorted(out)


def _supports(o):
    """[(offset, text, kind)] of the anchors and as_of_basis items that carry an offset in the source of the quote"""
    out = []
    for a in o.get('anchor') or []:
        if isinstance(a, dict) and isinstance(a.get('offset'), int) and isinstance(a.get('text'), str):
            out.append((a['offset'], a['text'], 'an anchor'))
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict) and isinstance(b.get('offset'), int) and isinstance(b.get('text'), str):
            out.append((b['offset'], b['text'], 'an as_of_basis item'))
    return out


def day_separated_findings(o, raw, start, end):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or o.get('basis') in TABLE_LIKE or o.get('quote_mode') == 'image_row':
        return []
    if not isinstance(raw, str) or not isinstance(start, int) or not isinstance(end, int) or not isinstance(o.get('quote'), str):
        return []
    days = _asof_days(o)
    if not days:
        return []
    a = RU.parse_asof(o.get('as_of'))
    if (a[0], a[1]) == WINDOW:
        return []
    q = o['quote']
    sup = _supports(o)
    out = []
    for d in sorted({days[0], days[-1]}):
        if _prints(q, d):
            continue
        mine = [(off, t, k) for off, t, k in sup if _prints(t, d)]
        if not mine:
            continue                                   # ASOF_DAY_IN_SUPPORT reports a day that nothing prints
        best = None
        for off, t, k in mine:
            if off + len(t) <= start:
                between = raw[off + len(t): start]
            elif off >= end:
                between = raw[end: off]
            else:
                between = ''
            f = _foreign(between, days)
            if not f:
                best = None
                break
            best = best or (k, off, f)
        if best:
            k, off, f = best
            out.append(('DOC_DAY_SEPARATED', 'the day %s of as_of is printed only by %s (offset %d), and the source prints a day outside as_of (July %s) between it and the quote: that printing does not date the quote; '
                        'anchor the sentence or heading of the quote\'s own section, give as_of the days that section prints, or make the line inferred (DEC-QC22-PRINTEDDAY)' % (d.isoformat(), k, off, ', '.join(str(x) for x in f))))
            break
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# DAY_FROM_MUSTER
_DECLARED = re.compile(r"(?i)declared choice|declared reading|taken as the day|day from which|the passage ties the state to the muster")
_NO_DAY = re.compile(r"(?i)(?:gives|prints|names|states) no day|does not (?:give|print|name|state) (?:a|the) day|no day for the")
_MUSTER_NOTE = re.compile(r"(?i)\b(?:muster(?:ed|ing)?|organi[sz]ed|enlisted)\b[^.;]{0,90}")
_MUSTER_BASIS = re.compile(r"(?i)\b(?:last|first) company\b|\bmustered\b|\bmuster[- ]in\b|\borgani[sz]ed\b|\benlisted\b")


def muster_day_findings(o):
    """a dress or arms line of inferred tier whose single day (outside the battle) is, by its structured as_of_basis, the day of the muster, the organization or the enlistment of the regiment, and whose note does not declare that
    reading: the state lasted longer than the muster day, and the passage prints no day for it"""
    if o.get('type') != 'evidence' or o.get('field') not in ('dress', 'arms') or o.get('basis') == 'derived' or o.get('tier') != 'inferred':
        return []
    a = RU.parse_asof(o.get('as_of'))
    if not a or a[0] != a[1] or BATTLE[0] <= a[0] <= BATTLE[1]:
        return []
    basis = [b for b in o.get('as_of_basis') or [] if isinstance(b, dict) and b.get('day') == a[0].isoformat() and b.get('how', 'printed') == 'printed']
    note = o.get('note') or ''
    from_basis = any(_MUSTER_BASIS.search(b.get('text') or '') for b in basis)
    from_note = False
    if not from_basis and _NO_DAY.search(note):          # a note that says the passage gives no day and takes the day from the sentence that dates the muster
        for m in _MUSTER_NOTE.finditer(note):
            pts, _multi = RU.day_mentions(m.group(0))
            if any((mm is None or mm == a[0].month) and dd == a[0].day for mm, dd in pts):
                from_note = True
    if not (from_basis or from_note) or _DECLARED.search(note):
        return []
    return [('DAY_FROM_MUSTER', 'as_of %s is the day of the muster, organization or enlistment that the as_of_basis prints, and the note does not say that it is a declared choice of the day from which the state is stated '
             '(the passage prints no day for the state): say so (a sentence with "declared choice"), or give the span the passage supports (DEC-QC22-MUSTERDAY)' % o.get('as_of'))]


# ------------------------------------------------------------------------------------------------------------------------------
# DOC_PLACE_UNANCHORED
_PLACE_UNIT = re.compile(r"(?i)\b(?:brigade|division|battalion|corps)\b")
_PLACE_SKIP = {'brigade', 'division', 'corps', 'army', 'battalion', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'light', 'artillery', 'cavalry', 'infantry', 'reserve', 'horse',
               'volunteer', 'the', 'north', 'south', 'legion', 'united', 'states', 'army', 'potomac', 'northern', 'virginia'}


def _alnum(s):
    return re.sub(r'[^a-z0-9 ]', '', (s or '').lower())


def place_unanchored_findings(o):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or o.get('field') != 'roster' or o.get('basis') in TABLE_LIKE:
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    place = v.get('place') if isinstance(v.get('place'), str) else ''
    if not _PLACE_UNIT.search(place) or len(place) > 60:
        return []
    names = [w for w in re.findall(r"[A-Z][A-Za-z\-]{2,}", place) if w.lower() not in _PLACE_SKIP]
    sup = _alnum((o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in o.get('anchor') or [] if isinstance(a, dict)))
    miss = [w for w in names if _alnum(w) not in sup]
    if not names or not miss:
        return []
    return [('DOC_PLACE_UNANCHORED', "value.place %r names %s, which neither the quote nor an anchor prints: the heading that groups the rows of the list is an anchor, or the line is inferred (DEC-QC22-LISTHEADING)" % (place, ', '.join(miss)))]


# ------------------------------------------------------------------------------------------------------------------------------
# DERIVED_ON_ALTERNATIVE
def derived_alternative_findings(lines):
    """{id: message}: a derived line that cites an alternative of a conflict set and does not say that its figure rests on one alternative"""
    by = dict(lines)
    out = {}
    for lid, o in lines:
        if o.get('type') != 'evidence' or o.get('basis') != 'derived' or isinstance(o.get('conflict'), dict):
            continue
        cited = [d for d in o.get('derived_from') or [] if isinstance(by.get(d), dict) and isinstance(by[d].get('conflict'), dict)]
        if not cited:
            continue
        txt = ' '.join(x for x in (o.get('note'), (o.get('value') or {}).get('note') if isinstance(o.get('value'), dict) else None) if isinstance(x, str))
        if re.search(r'(?i)\balternatives?\b', txt):
            continue
        out[lid] = ('the line cites %s, an alternative of a conflict set (%s), and its note does not say that the figure rests on that alternative: name the alternative and the figure under the other one (DEC-QC22-DERIVEDALT)' %
                    (', '.join(cited[:3]), by[cited[0]]['conflict'].get('key')))
    return out


def line_findings(o, raw=None, start=None, end=None):
    """All line rules of this file for one evidence line: [(code, message)]; raw/start/end: the source text and the quote's span in it"""
    if o.get('type') != 'evidence':
        return []
    return day_separated_findings(o, raw, start, end) + muster_day_findings(o) + place_unanchored_findings(o)
