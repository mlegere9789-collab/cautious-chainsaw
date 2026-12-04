"""Content rules of the kit evidence checker (run by kit_evidence_check.py): the defect classes that three QC rounds kept finding by sampling are errors now.

    ASOF_NARROW      as_of (or an hour) is narrower than what the quote and note state: a point date for a stated span ("three days", "since we entered the Valley"),
                     an hour the text does not state, a range that does not cover a range the text names, an as_of that does not cover the period of the value
    ASOF_HOUR        an hour in as_of that neither the quote nor an anchor (nor the text around the quote) states: never waivable (Law clause 4)
    ASOF_WIDE        as_of is a range but the quote, an anchor or the 400 characters before / 300 after the quote name one day of it, or the value carries a single day (change.date, from, to,
                     a one-day period) that the text does not state, or the value scope names one day of the range (QC 10: 'on 1 July' beside a span)
    ASOF_REPORT_DAY  as_of is a range, the 400/300 characters around the quote name no day, but the 6,000 characters before the quote (inside the report), the opening of the report (heading and first
                     1,200 characters) or the line's own scope name exactly one day of the range: as_of is that day, or the waiver says why the quoted sentence still spans the battle
    ASOF_PERIOD      value.period is a single day but as_of is a range: the line dates itself to one day and must say so (as_of is that day); never waivable
    ASOF_ARRIVAL     (group rule) as_of begins before the day the unit's own lines (quote, anchor, note) give for its arrival on the field
    CONFLICT_COMPONENT / CONFLICT_AGREE  (group rules) a conflict alternative that is a component of another alternative's total (one day inside the return of the whole battle), or that agrees
                     with a sibling of its set (same unit, field, overlapping period, identical figures): neither is a rival value, and neither carries an alternative letter
    ASOF_POINT       a point as_of on a narrative statement whose quote and note do not name that day
    TIER_UNIT        tier documented for a unit that neither the quote nor a declared anchor names
    VALUE_NAMES      a person or unit named in the value is in neither the quote nor a declared anchor (an inferred line may name it in its note)
    FIGURE_DISAGREE  a casualty or strength figure differs from another accepted line of the same unit, kind and overlapping dates, with neither a shared conflict key nor distinct_basis
    ENLISTED         men "enlisted_only" without a quote (or table columns) that say the officers are left out
    HEDGE            a bound or approximation ("less than", "not more than", "about", "over", "upward of" ...) on a recorded figure without the hedge field
    WAIVER / ANCHOR  malformed or stale waive_rules (a waiver with no finding to excuse, one that cites hour bounds the line does not have, one that calls an hour "the kit's declared limits"),
                     malformed hedge, distinct_basis or anchor, and an anchor that does not support what it is used for: a person's surname without his initial or given name (another man), a name
                     or a unit that is not tied to the person, a calendar day without the year of the line in the text around it (a day of 1862 is not a day of 1863), a designation matched
                     by a near word (Andrew for Andrews)

Optional members of an evidence line that these rules read:
    anchor          [{"text": <12-600 characters of the same source and report, as the source prints them>, "offset": <character offset>}]  a heading or caption that names what the quote leaves out
    hedge           {"word": "less than", "bound": "upper" | "lower" | "approx"}  the bound word of the quote and what it does to the figure
    distinct_basis  words (20+) saying how this figure differs from the figure it disagrees with. Checked for casualties: the scope must differ or the periods must differ after both are cut to the
                    unit's engagement window (the days its own lines name; the printed 1-4 July of a return is not a window). A different set of kinds never excuses a shared kind with another figure:
                    kinds are read from the value and from the quote ("killed, wounded, and missing"), and such lines are one quantity with two figures: give both one conflict key
    waive_rules     {"<RULE CODE>": "<reason, 25+ characters>"}  the line is correct as it stands; the reason is read by a reviewer (reported as the warning RULE_WAIVED)
"""
import datetime, difflib, itertools, re

RULE_CODES = ('ASOF_NARROW', 'ASOF_WIDE', 'ASOF_POINT', 'TIER_UNIT', 'VALUE_NAMES', 'FIGURE_DISAGREE', 'ENLISTED', 'HEDGE', 'CONFLICT_MEMBER', 'ASOF_ARRIVAL', 'ASOF_REPORT_DAY')
GROUP_CODES = ('CONFLICT_MEMBER', 'ASOF_ARRIVAL')        # judged over the lines of a group, not of one line; a waiver of these cannot be stale-checked line by line
SHAPE_CODES = ('WAIVER', 'ANCHOR')
HARD_CODES = ('ASOF_HOUR', 'ANCHOR', 'ASOF_PERIOD')          # findings that a waiver cannot excuse: an hour the text does not give is invented; a wrong anchor is repaired or removed
# bases whose date is printed in the heading of the table, not in the quoted row
TABLE_BASES = {'organization_table', 'casualty_return', 'corrected_return', 'abstract_return', 'ordnance_return', 'return', 'footnote', 'muster_or_roll', 'present_for_duty', 'effective_total',
               'aggregate_present', 'aggregate_present_and_absent', 'derived'}
MIN_REASON = 25
MIN_DISTINCT = 20
MOMENT_WORDS = ('morning', 'forenoon', 'noon', 'afternoon', 'evening', 'night', 'dusk', 'dawn', 'daybreak', 'earlier in the day', 'later in the day')
MOMENT_RE = re.compile(r'(?<![a-z])(?:' + '|'.join(MOMENT_WORDS) + r')(?![a-z])', re.I)

_UN = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
       'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19}
_TN = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_ORD_UN = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14,
           'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17, 'eighteenth': 18, 'nineteenth': 19}
_ORD_TN = {'twentieth': 20, 'thirtieth': 30, 'fortieth': 40, 'fiftieth': 50, 'sixtieth': 60, 'seventieth': 70, 'eightieth': 80, 'ninetieth': 90}
_ORD_H = {'hundredth': 100}


# ------------------------------------------------------------------------------------------------------------------------------
# text normalisation
def ordinals_to_digits(t):
    """'Fifty-seventh Pennsylvania' -> '57 Pennsylvania' (spelled ordinals up to the hundreds), on lower-case text with hyphens already spaced."""
    toks = t.split(' ')
    out, i = [], 0
    while i < len(toks):
        w = toks[i]
        if w in _ORD_UN or w in _ORD_TN or w in _ORD_H or w in _UN or w in _TN or w == 'hundred':
            j, total, cur, last_ord, seen = i, 0, 0, False, False
            end = None
            val = None
            while j < len(toks):
                x = toks[j]
                if x in _UN:
                    cur += _UN[x]
                elif x in _TN:
                    cur += _TN[x]
                elif x in _ORD_UN:
                    cur += _ORD_UN[x]; last_ord = True
                elif x in _ORD_TN:
                    cur += _ORD_TN[x]; last_ord = True
                elif x == 'hundred':
                    cur = max(cur, 1) * 100
                elif x == 'hundredth':
                    cur = max(cur, 1) * 100; last_ord = True
                elif x == 'and' and seen and j + 1 < len(toks) and (toks[j + 1] in _UN or toks[j + 1] in _TN or toks[j + 1] in _ORD_UN or toks[j + 1] in _ORD_TN):
                    j += 1
                    continue
                else:
                    break
                seen = True
                if last_ord:
                    end, val = j, total + cur
                    break
                j += 1
            if end is not None:
                out.append(str(val))
                i = end + 1
                continue
        out.append(w)
        i += 1
    return ' '.join(out)


_ROMAN = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11, 'xii': 12}


def nt(text):
    """Normal form for name matching: lower case, no punctuation or possessives, hyphens as spaces, ordinals as bare digits, roman corps numbers as digits."""
    t = (text or '').lower().replace('\u2019', "'").replace('\u2018', "'")
    t = re.sub(r"'s\b|'", '', t)
    t = re.sub(r'[-\u2013\u2014/]', ' ', t)
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    t = ' '.join(t.split())
    t = ordinals_to_digits(t)
    t = re.sub(r'\b(\d+)(?:st|nd|rd|th|d)\b', r'\1', t)
    t = re.sub(r'\b(i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii)\b(?= (?:army )?corps)', lambda m: str(_ROMAN[m.group(1)]), t)
    return t


STATE_ALTS = {
    'pennsylvania': ('pa', 'penn', 'penna'), 'new york': ('ny', 'n y', 'new york'), 'massachusetts': ('mass', 'ma'), 'new jersey': ('nj', 'n j'), 'new hampshire': ('nh', 'n h', 'new hamp'),
    'maine': ('me',), 'vermont': ('vt',), 'connecticut': ('conn', 'ct'), 'rhode island': ('ri', 'r i'), 'michigan': ('mich',), 'wisconsin': ('wis',), 'minnesota': ('minn',), 'indiana': ('ind',),
    'ohio': ('o',), 'illinois': ('ill',), 'maryland': ('md',), 'delaware': ('del',), 'virginia': ('va',), 'north carolina': ('n c', 'nc', 'north carolina'), 'south carolina': ('s c', 'sc'),
    'georgia': ('ga',), 'alabama': ('ala',), 'mississippi': ('miss',), 'louisiana': ('la',), 'texas': ('tex',), 'florida': ('fla',), 'tennessee': ('tenn',), 'arkansas': ('ark',),
    'kentucky': ('ky',), 'missouri': ('mo',), 'west virginia': ('w va',), 'united states': ('us', 'u s', 'regular', 'regulars'),
}
FILLER = r'(?: (?:regiment|reg|infantry|volunteers?|vols?|vet|veteran|reserves?|cavalry|artillery|battalion|militia|battery|state|national guard|zouaves?|infty|inf|rifles?|sharpshooters?)){0,3}'


def _word_re(phrase):
    return r'(?<![a-z0-9])' + re.escape(phrase) + r'(?![a-z0-9])'


def unit_patterns(entry):
    """Regexes (on nt() text) that name the unit: its search terms with the abbreviations of the state, the designation of a division or corps, the surname of a brigade."""
    if not entry:
        return []
    pats = []
    terms = list(entry.get('search_terms') or [])
    for t in terms:
        n = nt(t)
        if not n:
            continue
        m = re.match(r'^(\d+)(?: (.*))?$', n)
        if m and m.group(2):
            rest = m.group(2)
            alts = [rest] + list(STATE_ALTS.get(rest, ()))
            first = rest.split(' ')[0]
            pats.append(r'(?<![a-z0-9])%s%s (?:%s)(?![a-z0-9])' % (m.group(1), FILLER, '|'.join(re.escape(a) for a in alts)))
            if rest in ('infantry', 'cavalry', 'battery', 'artillery') or first in ('us', 'regular'):
                pats.append(_word_re(n))
        else:
            pats.append(_word_re(n))
    name = nt(entry.get('name') or '') + ' ' + nt(entry.get('name_printed') or '')
    m = re.search(r'\b(\d+) (?:army )?corps\b', name)
    if m:
        pats.append(r'(?<![a-z0-9])%s (?:army )?corps(?![a-z0-9])' % m.group(1))
    m = re.search(r'\b(\d+) div(?:ision)?\b', name)
    if m:
        pats.append(r'(?<![a-z0-9])%s div(?:ision)?(?![a-z0-9])' % m.group(1))
    if entry.get('level') in ('brigade', 'division', 'corps', 'army', 'artillery_brigade', 'artillery_battalion', 'artillery_group', 'battery') or not pats:
        for w in nt(entry.get('name') or '').split(' '):
            if len(w) >= 4 and not w.isdigit() and w not in ('div', 'corps', 'brigade', 'division', 'battery', 'army', 'artillery', 'cavalry', 'infantry', 'reserve', 'battalion', 'horse', 'first', 'second', 'third'):
                pats.append(_word_re(w))
    return pats


def names_unit(entry, text):
    pats = unit_patterns(entry)
    if not pats:
        return True                          # nothing to match (a unit the plan lacks): the rule cannot judge
    n = nt(text)
    return any(re.search(p, n) for p in pats)


SUFFIX = {'jr', 'sr', 'ii', 'iii', 'iv', 'esq'}


def surname(name):
    toks = [t for t in nt(name).split(' ') if t and t not in SUFFIX]
    return toks[-1] if toks else ''


def has_word(text_n, w):
    """w in the normalised text, exactly or within OCR distance (one or two letters wrong)."""
    if not w:
        return True
    toks = set(text_n.split(' '))
    if w in toks:
        return True
    if len(w) < 5:
        return False
    for t in toks:
        if abs(len(t) - len(w)) <= 2 and difflib.SequenceMatcher(None, t, w).ratio() >= 0.8:
            return True
    # a name run together or split by the print: 'de trobriand' vs 'detrobriand'
    return w in text_n.replace(' ', '')


DESIG_STOP = {'the', 'of', 'and', 'regiment', 'infantry', 'volunteers', 'volunteer', 'vols', 'battalion', 'brigade', 'division', 'corps', 'army', 'battery', 'artillery', 'cavalry', 'company', 'reserves',
              'reserve', 'headquarters', 'staff', 'light', 'horse', 'a', 'in', 'at', 'with', 'first'}


def designation_named(designation, text):
    """The distinctive words and numbers of a printed designation are all in the text."""
    designation = re.sub(r'\([^)]*\)', ' ', designation).split(',')[0]          # the unit's own designation: not the places that follow it, not an alternative name in brackets
    d = [t for t in nt(designation).split(' ') if t and t not in DESIG_STOP]
    n = nt(text)
    return all(has_word(n, t) or (t.isdigit() and re.search(r'(?<![0-9])%s(?![0-9])' % t, n)) for t in d)


# ------------------------------------------------------------------------------------------------------------------------------
# dates
_MON = {'january': 1, 'jan': 1, 'february': 2, 'feb': 2, 'march': 3, 'mar': 3, 'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'jun': 6, 'july': 7, 'jul': 7, 'august': 8, 'aug': 8,
        'september': 9, 'sept': 9, 'sep': 9, 'october': 10, 'oct': 10, 'november': 11, 'nov': 11, 'december': 12, 'dec': 12}
_MONRE = '(?:' + '|'.join(sorted(_MON, key=len, reverse=True)) + ')'
_ORD = r'(?:st|nd|rd|th|d)'
_NOT_DATE_NEXT = r'(?!\s+(?i:division|brigade|corps|regiment|regt|battery|battalion|army|infantry|cavalry|artillery|regulars|sharpshooters|zouaves|excelsior|volunteers|reserves|vols?|pa|ny|massachusetts|new|pennsylvania|georgia|alabama|texas|virginia|ohio|maine|vermont|indiana|michigan|wisconsin|illinois|north|south|carolina|florida|mississippi|louisiana|tennessee|arkansas|kentucky|maryland|delaware|connecticut|jersey|york|hampshire|island|minnesota|missouri|iowa|u\.?\s?s|mass|penn|conn|mich|wis|minn|ind|ill|ala|miss|tenn|ark|fla|tex|ga|va|nc|sc|n\.\s?[cyjh])\b|\s+[A-Z][A-Za-z]{0,3}\.)'


_DAYWORD = {'first': 1, 'second': 2, 'third': 3}
_DAY_WORD = re.compile(r"\b(first|second|third)\s+day\b(?!\s*(?:'?s\s+march|of\s+(?:the\s+)?(?:march|week|month|campaign)|out\b|after\b|before\b))", re.I)


def _seq(s):
    """('1, 2 and 3') -> ([1, 2, 3], is_range) ; 'to' or a dash between two numbers makes the days between them part of it."""
    nums = [(int(x), c) for x, c in re.findall(r'(\d{1,2})(?!\d)' + _ORD + r'?(\s*(?:,|and|&|to|-|\u2013|\u2014)\s*)?', s)]
    days, rng = [], False
    for k, (d, c) in enumerate(nums):
        days.append(d)
        if k + 1 < len(nums) and c and re.search(r'to|-|\u2013|\u2014', c):
            lo, hi = d, nums[k + 1][0]
            if hi > lo:
                days += list(range(lo, hi + 1))
                rng = True
    return sorted(set(days)), len(set(days)) > 1


def day_mentions(text):
    """Days the text names, digits or spelled ordinals ("the sixteenth of January"); a number followed by a clock word ("6 P. M.") is not a day."""
    p1, m1 = _day_mentions_raw(text)
    base = ' '.join(re.sub(r'[^a-z0-9 ]', ' ', text.lower().replace('-', ' ')).split())
    sp = ordinals_to_digits(base)
    if sp != base:
        p2, m2 = _day_mentions_raw(sp)
        return p1 | p2, m1 + [x for x in m2 if x not in m1]
    return p1, m1


def _day_mentions_raw(text):
    """(points, multis): points = {(month or None, day)} the text names; multis = [(month or None, [days])] for a mention of two or more days together ('July 1, 2 and 3', 'the 1st to the 3d')."""
    pts, multis = set(), []

    def add(m, days, multi):
        for d in days:
            if 1 <= d <= 31:
                pts.add((m, d))
        if multi:
            multis.append((m, [d for d in days if 1 <= d <= 31]))
    for m in re.finditer(r'18\d\d-(\d\d)-(\d\d)(?:T\d\d:\d\d)?(?:/18\d\d-(\d\d)-(\d\d))?', text):
        a = (int(m.group(1)), int(m.group(2)))
        pts.add(a)
        if m.group(3):
            b = (int(m.group(3)), int(m.group(4)))
            pts.add(b)
            if a != b:
                multis.append((a[0], [a[1], b[1]]) if a[0] == b[0] else (None, [a[1], b[1]]))
    seq = r'((?:\d{1,2}(?!\d)(?!\s*(?:[ap]\.?\s?m\b|o\'?\s?clock))(?!\s+(?:officers?|men\b|enlisted|horses|guns|pieces|muskets|rifles|rounds|miles|killed|wounded|missing|prisoners|rations|companies|regiments|per\b|days\b))' + _ORD + r'?(?:\s*(?:,|and|&|to|-|\u2013|\u2014)\s*(?:the\s+)?)?)+)'
    for m in re.finditer(r'\b(' + _MONRE + r')\b\.?\s*(?:the\s+)?' + seq, text, re.I):
        days, multi = _seq(m.group(2))
        add(_MON[m.group(1).lower()], days, multi)
    for m in re.finditer(r'\b' + seq + r'\s*(?:day\s+)?(?:of\s+)?(' + _MONRE + r')\b', text, re.I):
        days, multi = _seq(m.group(1))
        add(_MON[m.group(2).lower()], days, multi)
    for m in re.finditer(r'\b(?:the|on|of)\s+((?:\d{1,2}(?!\d)' + _ORD + r'\b(?:\s*(?:,|and|&|to|-|\u2013|\u2014)\s*(?:the\s+)?)?)+)' + _NOT_DATE_NEXT, text):
        days, multi = _seq(m.group(1))
        add(None, days, multi)
    for m in _DAY_WORD.finditer(text):                              # "the engagement of the first day", "the fight on the second day": the 1st, 2d, 3d of the battle
        add(None, [_DAYWORD[m.group(1).lower()]], False)
    return pts, multis


SPAN_PHRASES = re.compile(
    r"\b(?:(?:two|three|four|five|six|seven|eight|nine|ten|\d+) days|the (?:whole|entire) (?:battle|campaign|time|engagement|action|period)|during the (?:battle|engagement|fight|action|campaign|march|three|whole|entire|siege|week)"
    r"|throughout|since (?:we|the|leaving|crossing|entering|our|June|July|May)|from the day|all (?:day|night|the day|the time)|day and night|every day|nearly every day|for (?:several|many|some|a few|the last|the past) days"
    r"|(?:entire|whole) campaign|within the last few days|the last few days|during the last|through the (?:battle|campaign|three)|the three days|the two days)\b", re.I)
CLOCK = re.compile(r"\b\d{1,2}(?::\d{2})?\s*(?:o'?\s?clock|a\.?\s?m\b|p\.?\s?m\b|m\b\.?)|\bnoon\b|\bmidnight\b|\b\d{3,4}\s*hours?\b|\b\d{1,2}\.\d{2}\s*(?:a|p)\.?\s?m", re.I)


def parse_asof(s):
    """(date lo, date hi, has_hour) or None."""
    if not isinstance(s, str):
        return None
    try:
        parts = s.split('/')
        ds = [datetime.date(int(p[0:4]), int(p[5:7]), int(p[8:10])) for p in parts]
        return ds[0], ds[-1], any('T' in p for p in parts)
    except Exception:
        return None


def _month_candidates(m, d, lo, hi):
    out = []
    for mm in ([m] if m else sorted({lo.month, hi.month})):
        try:
            out.append(datetime.date(1863, mm, d))
        except ValueError:
            pass
    return out


def dated_texts(o, anchor_text=''):
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    note = ' '.join(x for x in (o.get('note'), o.get('basis_note')) if isinstance(x, str))
    return q, note, anchor_text or ''


def _value_period(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    per = parse_asof(v.get('period')) if isinstance(v.get('period'), str) else None
    out = []
    if per:
        out.append(('period', per[0], per[1]))
    fr = parse_asof(v.get('from')) if isinstance(v.get('from'), str) else None
    to = parse_asof(v.get('to')) if isinstance(v.get('to'), str) else None
    if fr and to:
        out.append(('from..to', fr[0], to[1]))
    return out


def _single_days(o):
    """[(label, date)] of the single days the value itself carries: change.date, from, to, a one-day period."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    out = []
    ch = v.get('change') if isinstance(v.get('change'), dict) else {}
    for lab, s in (('change.date', ch.get('date')), ('from', v.get('from')), ('to', v.get('to')), ('period', v.get('period'))):
        a = parse_asof(s) if isinstance(s, str) else None
        if a and a[0] == a[1]:
            out.append((lab, a[0]))
    return out


def widen_findings(o, lo, hi, q, anc, ctx):
    """ASOF_WIDE: a range as_of over a day the text states (quote, anchor, 400 characters before and 300 after the quote) or over a single day of the value that the text does not state."""
    before = (ctx or {}).get('before') or ''
    after = (ctx or {}).get('after') or ''
    around = ' '.join((before, q, anc, after))
    pts, multis = day_mentions(around)
    if SPAN_PHRASES.search(q):
        return []
    out = []
    named = set()                                           # the days of the range that the text names, month-aware
    for m, d in pts:
        for c in _month_candidates(m, d, lo, hi):
            if lo <= c <= hi:
                named.add(c)
    multi_days = [ds for _m, ds in multis if len(set(ds)) > 1]
    if len(named) == 1 and not multi_days:
        d = next(iter(named))
        out.append(('ASOF_WIDE', 'as_of is the range %s but the text around the quote (400 characters before, 300 after) names only %s: as_of is that day, or quote the sentence that makes it a span' % (o['as_of'][:21], d.isoformat())))
    elif not named:
        for lab, d in _single_days(o):
            if lo <= d <= hi and lo != hi:
                out.append(('ASOF_WIDE', 'value %s is the single day %s but as_of is the range %s and neither the quote nor the text around it states that day (null the date, or quote the sentence)' % (lab, d.isoformat(), o['as_of'][:21])))
                break
    return out


SCOPE_SPAN = re.compile(r"\b(?:to|through|until|from|after|before|since)\b", re.I)


def scope_day_findings(o, lo, hi):
    """ASOF_WIDE (QC 10): the line's own value.scope names exactly one day of the as_of range as the day of the figure ("Second Division on 1 July", "regiment, 8 a.m. on 2 July") while as_of is the wider range.
    A scope that gives a span (to, through, until, from, after, before, since), two days, or a day outside the range is not read. 16 strength lines of the first two QC rounds had the contradiction."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    sc = v.get('scope')
    if not isinstance(sc, str) or SCOPE_SPAN.search(sc) or SPAN_PHRASES.search(sc):
        return []
    pts, multis = day_mentions(sc)
    if any(len(set(ds)) > 1 for _m, ds in multis):
        return []
    named = set()
    for m, d in pts:
        for c in _month_candidates(m, d, lo, hi):
            if lo <= c <= hi:
                named.add(c)
    if len(named) == 1:
        d = next(iter(named))
        return [('ASOF_WIDE', 'the value scope %r names only %s but as_of is the range %s: as_of is that day, or the scope drops the day (a figure of the whole battle)' % (sc[:80], d.isoformat(), o['as_of'][:21]))]
    return []


PROBE_BACK = 6000      # characters before the quote that the day probe reads (QC 7: the day stood 1,100 to 4,000 characters back, outside the 3,000 and 400 character windows)
PROBE_MAX_RANGE = 3    # days between the ends of a range for which the probe asks 'which day' (1 to 4 July is 3)
PROBE_HEAD = 1200      # characters of the opening of the report (heading and first paragraph)


def probe_days(o, lo, hi, ctx):
    """The days of the range lo..hi named by the 6,000 characters before the quote, the opening of the report and the line's own scope: {date: where}."""
    ctx = ctx or {}
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    parts = (('the %d characters before the quote' % PROBE_BACK, ctx.get('back') or ''), ('the opening of the report', ctx.get('head') or ''), ('the scope', v.get('scope') if isinstance(v.get('scope'), str) else ''))
    named, multi = {}, False
    for where, text in parts:
        if not text:
            continue
        pts, multis = day_mentions(text)
        if any(len(set(ds)) > 1 for _m, ds in multis):
            multi = True
        for m, d in pts:
            for c in _month_candidates(m, d, lo, hi):
                if lo <= c <= hi:
                    named.setdefault(c, where)
    return named, multi


def probe_findings(o, lo, hi, q, anc, ctx):
    """ASOF_REPORT_DAY: the day the near window misses but the report states within 6,000 characters before the quote, in its opening or in the line's scope."""
    if lo == hi or (hi - lo).days > PROBE_MAX_RANGE or SPAN_PHRASES.search(q):
        return []                                       # a month-long range (a period of dress or arms) is not a question of which day
    before = (ctx or {}).get('before') or ''
    after = (ctx or {}).get('after') or ''
    near, near_multi = day_mentions(' '.join((before, q, anc, after)))
    if any(any(lo <= c <= hi for c in _month_candidates(m, d, lo, hi)) for m, d in near) or near_multi:
        return []                                       # the near window names a day: ASOF_WIDE judges it
    named, multi = probe_days(o, lo, hi, ctx)
    if len(named) == 1 and not multi:
        d, where = next(iter(named.items()))
        return [('ASOF_REPORT_DAY', 'as_of is the range %s and the only day of it that %s name is %s: as_of is that day, or say in waive_rules why the quoted sentence spans the battle' % (o['as_of'][:21], where, d.isoformat()))]
    return []


def period_day_findings(o, lo, hi):
    """ASOF_PERIOD: value.period is one day while as_of is a range. The line states a day: as_of is that day (never waivable)."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    per = parse_asof(v.get('period')) if isinstance(v.get('period'), str) else None
    if per and per[0] == per[1] and lo != hi:
        return [('ASOF_PERIOD', 'value.period is the single day %s but as_of is the range %s: as_of is that day (a figure of one day is not dated to the whole battle)' % (per[0].isoformat(), o['as_of'][:21]))]
    return []


def asof_findings(o, anchor_text, ctx=None):
    out = []
    a = parse_asof(o.get('as_of'))
    if not a:
        return out
    lo, hi, has_hour = a
    q, note, anc = dated_texts(o, anchor_text)
    stated = ' '.join((q, note, anc))
    point = '/' not in (o.get('as_of') or '')
    if has_hour:
        around = ' '.join((q, anc, (ctx or {}).get('before') or '', (ctx or {}).get('after') or ''))
        if not CLOCK.search(around):
            out.append(('ASOF_HOUR', 'as_of %s names an hour that neither the quote, an anchor nor the text around the quote states: an hour the source does not give is invented (use the date alone)' % o['as_of']))
    pts, multis = day_mentions(stated)
    quoted = q + ' ' + anc
    if point:
        sp = SPAN_PHRASES.search(stated if o.get('basis') not in TABLE_BASES else quoted)
        pts_q, multis = day_mentions(quoted)
        named_here = any((m is None or m == lo.month) and day == lo.day for m, day in pts_q)      # a span phrase beside the stated day ("during the action of July 1") does not widen the statement
        if sp and not named_here:
            out.append(('ASOF_NARROW', 'as_of is the single day %s but the text says "%s": a span (give the range the text supports)' % (o['as_of'][:10], sp.group(0))))
        elif any(len(set(ds)) > 1 for _m, ds in multis):
            out.append(('ASOF_NARROW', 'as_of is the single day %s but the text names several days together (%s)' % (o['as_of'][:10], '; '.join('%s' % (ds,) for _m, ds in multis))))
    else:
        for m, ds in day_mentions(quoted)[1]:
            if len(set(ds)) < 2:
                continue
            ok = True
            for d in (min(ds), max(ds)):
                cands = _month_candidates(m, d, lo, hi)
                if cands and not any(lo <= c <= hi for c in cands):
                    ok = False
            if not ok:
                out.append(('ASOF_NARROW', 'as_of %s does not cover the days the text names together (%s)' % (o['as_of'][:21], ds)))
                break
    for what, p_lo, p_hi in _value_period(o):
        if lo > p_lo or hi < p_hi:
            out.append(('ASOF_NARROW', 'as_of %s does not cover value %s %s/%s: as_of is narrower than the period of the value' % (o['as_of'], what, p_lo, p_hi)))
    out += period_day_findings(o, lo, hi)
    if not point and o.get('quote_mode') != 'image_row' and o.get('basis') not in TABLE_BASES:
        out += widen_findings(o, lo, hi, q, anc, ctx)
        out += scope_day_findings(o, lo, hi)
        out += probe_findings(o, lo, hi, q, anc, ctx)
    if point and not o.get('quote_mode') == 'image_row' and (o.get('basis') not in TABLE_BASES):
        d = lo
        if not any((m is None or m == d.month) and day == d.day for m, day in pts):
            out.append(('ASOF_POINT', 'as_of is the single day %s but neither the quote nor the note names that day (a statement without a date takes the range it supports)' % o['as_of'][:10]))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# names
NOT_NAME = {'report', 'by', 'to', 'from', 'with', 'under', 'staff', 'regiment', 'brigade', 'division', 'corps', 'battery', 'infantry', 'cavalry', 'artillery', 'headquarters', 'near', 'at', 'camp', 'dated', 'signed', 'respectfully', 'servant', 'obedient', 'your', 'very'}
RANKS = {'col', 'colonel', 'lieut', 'lt', 'lieutenant', 'maj', 'major', 'capt', 'captain', 'brig', 'brigadier', 'gen', 'general', 'cmdg', 'comdg', 'commanding', 'adjt', 'sergt', 'sergeant', 'surg', 'surgeon', 'the', 'and', 'of'}


def has_word_strict(text_n, w):
    """w is a word of the normalised text, or (a long name only) within OCR distance: 'Andrew' is not 'Andrews'."""
    if not w:
        return True
    toks = text_n.split(' ')
    if w in toks:
        return True
    if len(w) >= 8:
        for t in set(toks):
            if abs(len(t) - len(w)) <= 1 and difflib.SequenceMatcher(None, t, w).ratio() >= 0.9:
                return True
        return w in text_n.replace(' ', '')
    return False


def designation_named_strict(designation, text):
    designation = re.sub(r'\([^)]*\)', ' ', designation).split(',')[0]
    d = [t for t in nt(designation).split(' ') if t and t not in DESIG_STOP]
    n = nt(text)
    return all(has_word_strict(n, t) or (t.isdigit() and re.search(r'(?<![0-9])%s(?![0-9])' % t, n)) for t in d)


def given_tokens(name):
    toks = [t for t in nt(name).split(' ') if t and t not in SUFFIX]
    return toks[:-1]


def _given_match(g, tok):
    if g == tok:
        return True
    if tok in RANKS:
        return False
    return (len(g) == 1 and tok.startswith(g)) or (len(tok) == 1 and g.startswith(tok))


def person_in_anchor(name, text):
    """None: the surname is not in the anchor. 'full': it stands with the initial or given name of the value (the name words right before it, rank words stop the reading). 'other': name words
    stand before the surname but none agrees with the value (another man). 'bare': the surname with no name word before it. 'surname': the value has no given name, so only the surname can be read."""
    s = surname(name)
    if not s:
        return None
    toks = nt(text).split(' ')
    idxs = [i for i, t in enumerate(toks) if t == s or (len(s) >= 8 and len(t) >= 7 and difflib.SequenceMatcher(None, t, s).ratio() >= 0.9)]
    if not idxs:
        return None
    g = given_tokens(name)
    if not g:
        return 'surname'
    seen_other = False
    for i in idxs:
        win = []
        for tok in reversed(toks[max(0, i - 3):i]):
            if tok in RANKS or tok in NOT_NAME:
                break
            win.append(tok)
        if any(_given_match(x, tok) for x in g for tok in win):
            return 'full'
        seen_other = seen_other or bool(win)
    return 'other' if seen_other else 'bare'


_MD = re.compile(r'\b' + _MONRE + r'\.?\s+\d{1,2}', re.I)


def _anchor_list(anchor_text, anchors):
    if anchors is not None:
        return [a for a in anchors if isinstance(a, dict) and isinstance(a.get('text'), str)]
    return [{'text': anchor_text, 'ctx': anchor_text}] if anchor_text else []


def anchor_year_findings(o, anchors):
    """A calendar day in an anchor needs the year of the line in the text around it (a July 1st with no 1863 near it can be July 1862)."""
    a = parse_asof(o.get('as_of'))
    if not a:
        return []
    yr = str(a[0].year)
    out = []
    for an in anchors:
        if not _MD.search(an['text']):
            continue
        ctx = an.get('ctx') or an['text']
        other = re.search(_MONRE + r'\.?\s+\d{1,2}(?:st|nd|rd|th|d)?,?\s+(18\d\d)', ctx, re.I)
        if yr not in ctx or (other and other.group(1) != yr):
            out.append(('ANCHOR', 'the anchor %r names a day but the text around it does not show the year %s%s: a day of another year is not a day of this one' % (an['text'][:60], yr, '' if not other else ' (it shows %s)' % other.group(1))))
    return out


def names_findings(o, entry, anchor_text, anchors=None):
    out = []
    q, note, anc = dated_texts(o, anchor_text)
    A = _anchor_list(anchor_text, anchors)
    tier = o.get('tier')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    text = q
    if o.get('quote_mode') == 'image_row' and isinstance(v.get('label_read'), str):
        text += ' ' + v['label_read']           # the printed label as read on the scan page: the quote of an image_row line is the OCR of that label
    unit_q = names_unit(entry, text) if entry is not None else True
    unit_a = [a for a in A if entry is not None and names_unit(entry, a['text'])]
    if tier == 'documented' and entry is not None and not unit_q and not unit_a:
        out.append(('TIER_UNIT', 'tier documented, but neither the quote nor an anchor names the unit (%s): quote the passage that names it, add an anchor (the heading), or make the line inferred' % (entry.get('name') or entry.get('name_printed'))))
    f = o.get('field')
    note_text = note if tier == 'inferred' else ''
    if f in ('commander', 'officer') and isinstance(v.get('name'), str):
        s = surname(v['name'])
        name_q = bool(s) and has_word(nt(text), s)
        name_note = bool(s) and not name_q and has_word(nt(note_text), s)
        kinds = [(a, person_in_anchor(v['name'], a['text'])) for a in A]
        name_from_anchor = bool(s) and not name_q and not name_note
        unit_from_anchor = tier == 'documented' and not unit_q
        for a, k in kinds:
            if k == 'other' or (k == 'bare' and (name_from_anchor or unit_from_anchor)):
                out.append(('ANCHOR', 'the anchor %r has the surname of %r but not his given name or initials (%s): the anchor needs the full name or the initials with the surname' % (a['text'][:60], v['name'], 'another man of that name?' if k == 'other' else 'a surname alone ties nothing to the person')))
        person_a = [a for a, k in kinds if k == 'full' or k == 'surname']
        if s and not name_q and not name_note and not person_a:
            out.append(('VALUE_NAMES', 'the name %r of the value is not in the quote or an anchor' % v['name']))
        used = (name_from_anchor and person_a) or (unit_from_anchor and unit_a)          # anchors that carry the name or the unit of this line
        if used and entry is not None:
            linked = [a for a in person_a if names_unit(entry, a['text'])]
            if not linked:
                out.append(('ANCHOR', 'no anchor ties the person to the unit: one anchor must hold both the name %r (with initial or given name) and the unit (%s)' % (v['name'], entry.get('name') or entry.get('name_printed'))))
    if f == 'roster' and isinstance(v.get('designation'), str) and v['designation'].strip():
        d = v['designation']
        if not (designation_named(d, text) or any(designation_named_strict(d, a['text']) for a in A) or (note_text and designation_named(d, note_text))):
            out.append(('VALUE_NAMES', 'the designation %r of the value is not in the quote or an anchor' % d))
    out += anchor_year_findings(o, A)
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# enlisted_only
ENLISTED_RE = re.compile(r"enlisted|exclusive of|excluding|not including|exclusively|besides|in addition|not counting|apart from|rank and file|non-?commissioned|privates|"
                         r"(?:and|with|plus|also)\s+(?:\w+\s+){0,3}of[fi]{1,2}i?c[eo]rs?|of[fi]{1,2}i?c[eo]rs?\s+(?:not|are not|were not)|without (?:the )?of[fi]{1,2}i?c[eo]rs?|(?:the )?of[fi]{1,2}i?c[eo]rs? (?:and|being|are)", re.I)    # the OCR often prints ofiicers


def enlisted_findings(o, anchor_text):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') != 'strength' or v.get('men') != 'enlisted_only':
        return []
    cols = [str(c).lower() for c in (v.get('row_columns') or [])]
    if any('officer' in c for c in cols) and any(('men' in c or 'enlisted' in c) and 'officer' not in c for c in cols):
        return []                                            # the table prints the officers in a column of their own
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if ENLISTED_RE.search(q + ' ' + (anchor_text or '')):
        return []
    return [('ENLISTED', 'men is enlisted_only but the quote does not say the officers are left out (use men not_stated, or quote the sentence or column that excludes them)')]


# ------------------------------------------------------------------------------------------------------------------------------
# hedges
UPPER = ('less than', 'fewer than', 'not more than', 'no more than', 'not exceeding', 'under', 'scarcely')
LOWER = ('over', 'upward of', 'upwards of', 'more than', 'at least', 'not less than', 'exceeding', 'did not fall short of', 'not fall short of')
APPROX = ('about', 'nearly', 'almost', 'approximately', 'around')
BOUND_WORDS = UPPER + LOWER + APPROX
BOUND_KIND = {w: 'upper' for w in UPPER}
BOUND_KIND.update({w: 'lower' for w in LOWER})
BOUND_KIND.update({w: 'approx' for w in APPROX})
_HEDGE_RE = re.compile(r'(?<![a-z])(' + '|'.join(sorted((re.escape(w).replace('\\ ', r'\s+') for w in BOUND_WORDS), key=len, reverse=True)) + r')(?![a-z])\s*(?:the\s+|a\s+)?(?:total\s+of\s+)?', re.I)
_NUMW = set(_UN) | set(_TN) | {'hundred', 'thousand', 'and', 'a'}


def _next_number(s):
    toks = re.findall(r"[A-Za-z]+|\d[\d,]*", s[:80])
    run = []
    for t in toks:
        tl = t.lower()
        if t[0].isdigit() or tl in _NUMW:
            run.append(t)
        else:
            break
        if len(run) >= 6:
            break
    while run and run[-1].lower() in ('and', 'a'):
        run.pop()
    if not run:
        return None
    import kit_evidence_lib as K
    nums = K.numbers_in_text(' '.join(run))
    return max(nums) if nums else None


def hedge_in_text(q, wanted):
    """[(word, number)] of the bound words of the text that stand directly before a number of `wanted`."""
    out = []
    for m in _HEDGE_RE.finditer(q):
        n = _next_number(q[m.end():])
        if n is not None and n in wanted:
            out.append((re.sub(r'\s+', ' ', m.group(1).lower()), n))
    return out


def hedge_findings(o, anchor_text):
    import kit_evidence_lib as K
    f, v = o.get('field'), o.get('value')
    if f not in K.NUMBER_PATHS or not isinstance(v, dict):
        return []
    q = (o.get('quote') if isinstance(o.get('quote'), str) else '') + ' ' + (anchor_text or '')
    wanted = set(K.value_numbers(f, v))
    if f == 'strength':
        wanted |= {x for x in (v.get('low'), v.get('high')) if isinstance(x, int) and x > 0}
    found = hedge_in_text(q, wanted) if o.get('quote_mode') != 'image_row' else []
    h = o.get('hedge')
    out = []
    if found and not isinstance(h, dict):
        w, n = found[0]
        out.append(('HEDGE', 'the quote says "%s %s" and the line has no hedge field ({"word": "%s", "bound": "%s"})' % (w, n, w, BOUND_KIND[w])))
    elif isinstance(h, dict):
        w = str(h.get('word', '')).lower()
        if w not in BOUND_WORDS:
            out.append(('HEDGE', 'hedge.word %r is one of %s' % (h.get('word'), ', '.join(BOUND_WORDS))))
        elif not re.search(r'(?<![a-z])' + re.escape(w).replace('\\ ', r'\s+') + r'(?![a-z])', q, re.I):
            out.append(('HEDGE', 'hedge.word %r is not in the quote' % h.get('word')))
        elif BOUND_KIND[w] != h.get('bound'):
            out.append(('HEDGE', 'hedge.bound for "%s" is %s, not %r' % (w, BOUND_KIND[w], h.get('bound'))))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def line_findings(o, entry, anchor_text='', anchors=None, ctx=None):
    """[(code, message)] of the content rules for one evidence line that has a quote, before waivers. anchors: [{"text", "ctx"}] (ctx: the source text around the anchor); ctx: {"before", "after"} the
    source text 400 characters before and 300 after the quote (inside the report)."""
    if not isinstance(o.get('quote'), str) or o.get('tier') not in ('documented', 'inferred') or o.get('basis') == 'derived':
        return []
    out = []
    out += asof_findings(o, anchor_text, ctx)
    out += names_findings(o, entry, anchor_text, anchors)
    out += enlisted_findings(o, anchor_text)
    out += hedge_findings(o, anchor_text)
    return out


def shape_errors(o):
    """Errors of the form of hedge, anchor and distinct_basis (waive_rules is judged by resolve)."""
    out = []
    if 'hedge' in o:
        h = o['hedge']
        if not (isinstance(h, dict) and set(h) == {'word', 'bound'} and isinstance(h['word'], str) and h['bound'] in ('upper', 'lower', 'approx')):
            out.append(('HEDGE', 'hedge is {"word": "<bound word of the quote>", "bound": "upper" | "lower" | "approx"}'))
    if 'anchor' in o:
        a = o['anchor']
        if not (isinstance(a, list) and a and len(a) <= 4 and all(isinstance(x, dict) and set(x) <= {'text', 'offset', 'note'} and {'text', 'offset'} <= set(x) and isinstance(x['text'], str) and 12 <= len(x['text']) <= 600
                                                                   and isinstance(x['offset'], int) and not isinstance(x['offset'], bool) and x['offset'] >= 0 for x in a)):
            out.append(('ANCHOR', 'anchor is a list of 1 to 4 {"text": 12-600 characters of the source, "offset": character offset}'))
    if 'moment' in o:
        m = o['moment']
        if not (isinstance(m, str) and 4 <= len(m.strip()) <= 80 and MOMENT_RE.search(m)):
            out.append(('FIGURE_DISAGREE', 'moment is a time of day (%s), 4-80 characters' % ', '.join(MOMENT_WORDS)))
        if isinstance(o.get('as_of'), str) and '/' in o['as_of']:
            out.append(('FIGURE_DISAGREE', 'moment is a time of one day: as_of is a single day, not the range %s' % o['as_of'][:21]))
        if not (isinstance(o.get('distinct_basis'), str) and len(o['distinct_basis'].strip()) >= MIN_DISTINCT):
            out.append(('FIGURE_DISAGREE', 'a line with a moment declares in distinct_basis (%d+ characters) how it differs from the same unit at another moment of the day' % MIN_DISTINCT))
    if 'distinct_basis' in o and not (isinstance(o['distinct_basis'], str) and len(o['distinct_basis'].strip()) >= MIN_DISTINCT):
        out.append(('FIGURE_DISAGREE', 'distinct_basis is a sentence (%d+ characters) saying how the figure differs in kind or period' % MIN_DISTINCT))
    return out


def waivers(o):
    """({code: reason} of valid waivers, [(code, message)] of malformed ones)."""
    w = o.get('waive_rules')
    if w is None:
        return {}, []
    if not isinstance(w, dict) or not w:
        return {}, [('WAIVER', 'waive_rules is {"<RULE CODE>": "<reason>"}')]
    good, bad = {}, []
    for k, r in w.items():
        if k not in RULE_CODES:
            bad.append(('WAIVER', 'waive_rules: %r is not a rule code (%s)' % (k, ', '.join(RULE_CODES))))
        elif not (isinstance(r, str) and len(r.strip()) >= MIN_REASON):
            bad.append(('WAIVER', 'waive_rules.%s needs a reason of at least %d characters (why the line is correct as it stands)' % (k, MIN_REASON)))
        else:
            good[k] = r.strip()
    return good, bad


DECLARED_RE = re.compile(r"declared limits?|kit'?s declared|the kit'?s (?:own )?limits", re.I)
HOURS_RE = re.compile(r"\bhour (?:bounds?|limits?)\b|\b\d{1,2}:\d{2}\b", re.I)


NO_DAY_RE = re.compile(r"\b(?:gives|names|states|dates) no (?:one )?day\b|\bno day (?:is )?(?:given|named|stated)\b|\bday (?:is )?not (?:given|named|stated)\b|\bdoes not (?:give|name|state) (?:a|the|any) day\b", re.I)


def waiver_reason_errors(o):
    """QC 8: a waiver reason of ASOF_REPORT_DAY is read against the line. Every month and day it names must be a month and a day of the as_of range (the old template named July for June
    ranges), and a reason that says the sentence gives no day is contradicted by a day of the range in the line's own scope, value note or change detail."""
    r = (o.get('waive_rules') or {}).get('ASOF_REPORT_DAY') if isinstance(o.get('waive_rules'), dict) else None
    a = parse_asof(o.get('as_of'))
    if not (isinstance(r, str) and a):
        return []
    lo, hi, _h = a
    errs = []
    pts, multis = day_mentions(r)
    months = {lo.month, hi.month}
    for m, d in sorted(pts, key=lambda x: (x[0] or 0, x[1])):
        if m is not None and m not in months:
            errs.append(('WAIVER', 'waive_rules.ASOF_REPORT_DAY names %d/%d (month/day) but as_of is %s: the reason names the wrong month (regenerate it from the range)' % (m, d, o['as_of'][:21])))
        elif m is not None and not (lo <= datetime.date(1863, m, d) <= hi if 1 <= d <= 31 and _valid_day(m, d) else False):
            errs.append(('WAIVER', 'waive_rules.ASOF_REPORT_DAY names day %d of month %d which is outside the as_of range %s' % (d, m, o['as_of'][:21])))
    if NO_DAY_RE.search(r):
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        ch = v.get('change') if isinstance(v.get('change'), dict) else {}
        own = ' '.join(x for x in (v.get('scope'), v.get('note'), ch.get('detail')) if isinstance(x, str))
        opts, _m = day_mentions(own)
        days = sorted({c.isoformat() for m, d in opts for c in _month_candidates(m, d, lo, hi) if lo <= c <= hi})
        if days:
            errs.append(('WAIVER', 'waive_rules.ASOF_REPORT_DAY says the sentence gives no day, but the line\'s own scope or note names %s: narrow as_of to it or reword the reason' % ', '.join(days)))
    return errs


def _valid_day(m, d):
    try:
        datetime.date(1863, m, d)
        return True
    except ValueError:
        return False


def resolve(o, findings):
    """(errors, waived codes): a finding whose code has a valid waiver is not an error; a malformed waiver is; so is a stale one (no finding of its code), one that cites hour bounds the line does not have,
    and one that calls an hour "the kit's declared limits" (an hour the source does not give is invented). ASOF_HOUR and ANCHOR findings have no waiver."""
    good, bad = waivers(o)
    errs = list(bad) + waiver_reason_errors(o)
    waived = set()
    present = {c for c, _m in findings}
    for c, m in findings:
        if c in good:
            waived.add(c)
        else:
            errs.append((c, m))
    has_hour = 'T' in str(o.get('as_of') or '')
    for k, r in good.items():
        if DECLARED_RE.search(r):
            errs.append(('WAIVER', 'waive_rules.%s: an hour the source does not give is invented: "the kit\'s declared limits" is not a reason (use the date alone)' % k))
        elif HOURS_RE.search(r) and not has_hour:
            errs.append(('WAIVER', 'waive_rules.%s cites hour bounds but as_of has no hour: a stale waiver (delete it)' % k))
        elif k != 'FIGURE_DISAGREE' and k not in GROUP_CODES and k not in present:
            errs.append(('WAIVER', 'waive_rules.%s: the line has no %s finding, so there is nothing to waive (a stale waiver: delete it)' % (k, k)))
    return errs, sorted(waived)


# ------------------------------------------------------------------------------------------------------------------------------
# figures of different lines
_KINDS = ('killed', 'wounded', 'missing')
_MEN_GROUP = {'officers_only': 'O', 'enlisted_only': 'E', 'rank_and_file': 'E', 'officers_and_men': 'T', 'aggregate': 'T', 'not_stated': 'T'}
_STRENGTH_KIND = {'taken_into_action': 'action', 'estimate_in_report': 'action', 'present_for_duty': 'pfd', 'effective_total': 'eff', 'aggregate_present': 'agg',
                  'aggregate_present_and_absent': 'aggabs', 'muster_or_roll': 'roll'}


def _kind_total(d):
    if not isinstance(d, dict):
        return None
    if d.get('total') is not None:
        return d['total']
    if d.get('officers') is not None or d.get('enlisted') is not None:
        return (d.get('officers') or 0) + (d.get('enlisted') or 0)
    return None


_QK = {'killed': 'killed', 'wounded': 'wounded', 'missing': 'missing', 'captured': 'missing', 'prisoners': 'missing'}


def quote_kinds(q):
    """The kinds of loss the quote names ("killed, wounded, and missing"; captured and prisoners count as missing)."""
    return {_QK[w] for w in re.findall(r'\b(killed|wounded|missing|captured|prisoners)\b', (q or '').lower())}


def cas_facts(v, qk=None):
    scope = v.get('scope') or ''
    kinds = {k: _kind_total(v.get(k)) for k in _KINDS}
    kinds = {k: t for k, t in kinds.items() if t is not None}
    facts = {}
    for r in range(1, len(kinds) + 1):
        for combo in itertools.combinations(sorted(kinds), r):
            facts[(scope, frozenset(combo))] = sum(kinds[k] for k in combo)
    for c in v.get('combined') or []:
        if isinstance(c, dict) and isinstance(c.get('total'), int):
            facts[(scope, frozenset(c.get('kinds') or ()))] = c['total']
    if v.get('total') is not None and not (v.get('combined') and not kinds):
        if not kinds:
            facts[(scope, frozenset(qk or _KINDS))] = v['total']              # an aggregate counts the kinds the text names, all three when it names none
        elif len(kinds) == len(_KINDS):
            facts[(scope, frozenset(_KINDS))] = v['total']
    return facts


def _dates(o, use_period):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    a = parse_asof(v.get('period')) if use_period and isinstance(v.get('period'), str) else None
    a = a or parse_asof(o.get('as_of'))
    return (a[0], a[1]) if a else None


def _overlap(x, y):
    return x is not None and y is not None and x[0] <= y[1] and y[0] <= x[1]


def _hedged_compatible(o1, o2, a, b):
    """a and b are the figures; True when a hedge on either line makes the two figures consistent."""
    for o, x, y in ((o1, a, b), (o2, b, a)):
        h = o.get('hedge')
        if isinstance(h, dict):
            if h.get('bound') == 'upper' and y <= x:
                return True
            if h.get('bound') == 'lower' and y >= x:
                return True
            if h.get('bound') == 'approx' and x and abs(x - y) <= 0.15 * max(x, y):
                return True
    return False


def _sig(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'casualties':
        per = v.get('period') if isinstance(v.get('period'), str) else o.get('as_of')
        kinds = tuple(k for k in _KINDS if _kind_total(v.get(k)) is not None)
        return (per, v.get('scope') or '', kinds, tuple(sorted(tuple(c.get('kinds') or ()) for c in v.get('combined') or [] if isinstance(c, dict))))
    return (o.get('as_of'), v.get('scope') or '', _MEN_GROUP.get(v.get('men')), _STRENGTH_KIND.get(o.get('basis')))


def _differ(o1, o2):
    f = o1['field']
    v1, v2 = o1['value'], o2['value']
    if f == 'casualties':
        if not _overlap(_dates(o1, True), _dates(o2, True)):
            return None
        f1, f2 = cas_facts(v1, quote_kinds(o1.get('quote')) if o1.get('quote_mode') != 'image_row' else None), cas_facts(v2, quote_kinds(o2.get('quote')) if o2.get('quote_mode') != 'image_row' else None)
        for k in f1:
            if k in f2 and f1[k] != f2[k] and not _hedged_compatible(o1, o2, f1[k], f2[k]):
                return 'casualties %s: %s against %s' % (sorted(k[1]), f1[k], f2[k])
        return None
    if f == 'strength':
        if _STRENGTH_KIND.get(o1.get('basis')) != _STRENGTH_KIND.get(o2.get('basis')) or _MEN_GROUP.get(v1.get('men')) != _MEN_GROUP.get(v2.get('men')):
            return None
        if (v1.get('scope') or '') != (v2.get('scope') or '') or not _overlap(_dates(o1, False), _dates(o2, False)):
            return None
        if (v1['low'], v1['high']) == (v2['low'], v2['high']):
            return None
        if _hedged_compatible(o1, o2, v1['high'], v2['high']) or _hedged_compatible(o1, o2, v1['low'], v2['low']):
            return None
        return 'strength %s-%s against %s-%s' % (v1['low'], v1['high'], v2['low'], v2['high'])
    return None


_BATTLE = (datetime.date(1863, 7, 1), datetime.date(1863, 7, 4))


def unit_windows(lines):
    """{unit_id: (first day, last day)}: the days of 1-4 July 1863 that the unit's own lines name as single days (not a return, whose printed period is its heading)."""
    days = {}
    for _lid, o in lines:
        u = o.get('unit_id')
        if not u or o.get('basis') in TABLE_BASES:
            continue
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        ch = v.get('change') if isinstance(v.get('change'), dict) else {}
        for s in (o.get('as_of'), v.get('period'), ch.get('date')):
            a = parse_asof(s) if isinstance(s, str) else None
            if a and a[0] == a[1] and _BATTLE[0] <= a[0] <= _BATTLE[1]:
                days.setdefault(u, set()).add(a[0])
    return {u: (min(d), max(d)) for u, d in days.items()}


def _effective_period(o, win):
    a = _dates(o, True)
    if not a:
        return None
    if win:
        lo, hi = max(a[0], win[0]), min(a[1], win[1])
        if lo <= hi:
            return (lo, hi)
    return a


def _cas_distinct(o1, o2, win):
    """Two casualty figures that differ are rival values unless their scope differs or their periods differ once both are cut to the unit's engagement window."""
    s1, s2 = [((o.get('value') or {}).get('scope') or '').strip().lower() for o in (o1, o2)]
    return s1 != s2 or _effective_period(o1, win) != _effective_period(o2, win)


def _moment(o):
    m = o.get('moment')
    return ' '.join(m.lower().split()) if isinstance(m, str) and m.strip() else None


def moment_in_conflict_set(lines):
    """{id: message}: a conflict set (one key) whose lines carry different moments of the day. Figures of different moments are not rival values of one quantity: they are an order in time and carry no conflict key."""
    sets = {}
    for lid, o in lines:
        c = o.get('conflict')
        if isinstance(c, dict) and isinstance(c.get('key'), str):
            sets.setdefault(c['key'], []).append((lid, o))
    out = {}
    for key, ms in sets.items():
        if len({_moment(o) for _l, o in ms if _moment(o)}) > 1:
            for lid, _o in ms:
                out[lid] = 'the conflict set %r holds lines with different moments of the day (%s): figures of different moments are not rival alternatives, give them no conflict key and a declared moment each' % (key, '; '.join(sorted({_moment(o) for _l, o in ms if _moment(o)})))
    return out


def disagreements(lines, in_set):
    """{id: message}: the later line of every pair of accepted casualty or strength lines of one unit whose figures differ over overlapping dates, unless both are in one conflict set
    (the same key), the pair differs in period, scope or kind and one line says so in distinct_basis, or the later line waives FIGURE_DISAGREE with a reason."""
    by = {}
    for lid, o in lines:
        if o.get('field') in ('casualties', 'strength') and o.get('unit_id') and isinstance(o.get('value'), dict) and o.get('basis') != 'derived':
            by.setdefault((o['unit_id'], o['field']), []).append((lid, o))
    out = {}
    wins = unit_windows(lines)
    for _k, ms in by.items():
        for j in range(1, len(ms)):
            lid2, o2 = ms[j]
            good, _bad = waivers(o2)
            if 'FIGURE_DISAGREE' in good:
                continue
            for i in range(j):
                lid1, o1 = ms[i]
                try:
                    why = _differ(o1, o2)
                except (KeyError, TypeError):
                    why = None
                if not why:
                    continue
                c1, c2 = o1.get('conflict'), o2.get('conflict')
                if isinstance(c1, dict) and isinstance(c2, dict) and c1.get('key') == c2.get('key'):
                    continue
                m1, m2 = _moment(o1), _moment(o2)
                if m1 and m2 and m1 != m2:                          # one unit at two declared moments of a day: an order in time, not rival figures
                    continue
                decl = [o for o in (o1, o2) if isinstance(o.get('distinct_basis'), str) and len(o['distinct_basis'].strip()) >= MIN_DISTINCT]
                if decl:
                    if o1['field'] == 'casualties':
                        if _cas_distinct(o1, o2, wins.get(o1['unit_id'])):
                            continue
                        out[lid2] = 'distinct_basis is declared against %s but the two lines count one scope over one period (%s) and a different set of kinds does not make a shared kind a different quantity: they are one quantity with two figures, give both the same conflict key' % (lid1, why)
                        break
                    if _sig(o1) != _sig(o2):
                        continue
                    out[lid2] = 'distinct_basis is declared against %s but the two lines have the same period, scope and kinds (%s): they are one quantity with two figures, give both the same conflict key' % (lid1, why)
                    break
                out[lid2] = 'differs from the accepted line %s (%s) and shares no conflict key: set conflict {"key", "alt"} on both (no default is picked), or declare distinct_basis if the period, scope or kind differs' % (lid1, why)
                break
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# group rules: conflict membership and arrival
def _figs(o):
    """The figures a line states, comparable across lines of one unit and field (None when the line is not a casualty or strength figure)."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'casualties':
        return ('c', tuple(sorted((k[0], tuple(sorted(k[1])), n) for k, n in cas_facts(v).items())))
    if o.get('field') == 'strength' and 'low' in v and 'high' in v:
        return ('s', v.get('low'), v.get('high'), _MEN_GROUP.get(v.get('men')), _STRENGTH_KIND.get(o.get('basis')), v.get('scope') or '')
    return None


def conflict_membership(lines):
    """{id: message}: an alternative of a conflict set that (a) is a component of another alternative's total: its period is one day, inside the longer period of another member of the set (one day's
    fight against the return of the whole battle) and every figure of the line is within that total, or (b) agrees with a sibling of its set (same unit, field, overlapping period, identical figures)
    when every member of the set states the same figures, so no rival value is left. Neither is an alternative of a source conflict."""
    sets = {}
    for lid, o in lines:
        c = o.get('conflict')
        if isinstance(c, dict) and isinstance(c.get('key'), str) and o.get('type') == 'evidence' and isinstance(o.get('value'), dict) and o.get('unit_id'):
            sets.setdefault(c['key'], []).append((lid, o))
    out = {}
    for key, ms in sets.items():
        for lid, o in ms:
            d1 = _dates(o, True)
            for lid2, o2 in ms:
                if lid2 == lid or o2.get('field') != o.get('field') or o2.get('unit_id') != o.get('unit_id'):
                    continue
                d2 = _dates(o2, True)
                if o.get('field') == 'casualties' and d1 and d2 and d1[0] == d1[1] and d1 != d2 and d2[0] <= d1[0] <= d2[1]:
                    a, b = cas_facts(o['value']), cas_facts(o2['value'])
                    sh = [k for k in a if k in b]
                    rival = False                           # another member that dates a different figure to the same day makes this line a rival of it, not a component of a total
                    for lid3, o3 in ms:
                        if lid3 != lid and o3.get('field') == o.get('field') and _dates(o3, True) == d1:
                            c3 = cas_facts(o3['value'])
                            rival = rival or any(k in c3 and a[k] != c3[k] for k in a)
                    twin = any(lid3 != lid and o3.get('field') == o.get('field') and _figs(o3) == _figs(o) for lid3, o3 in ms)         # an identical figure of a sibling: a corroboration, judged by the agreement rule
                    if sh and not rival and not twin and all(a[k] <= b[k] for k in sh) and any(a[k] < b[k] for k in sh):
                        out[lid] = 'component of a total: the one day %s lies inside the period %s..%s of %s in the same conflict set %r and every figure is within that total; one day of a fight is a component of the return, not an alternative (take the key off this line, and off the rest of the set if no rival is left)' % (d1[0], d2[0], d2[1], lid2, key)
                        break
        figs = {_figs(o) for _l, o in ms}
        if len(ms) > 1 and None not in figs and len(figs) == 1 and all(_overlap(_dates(o, True), _dates(ms[0][1], True)) for _l, o in ms):
            for lid, _o in ms:
                out.setdefault(lid, 'agrees with every other member of its conflict set %r (same unit, field, overlapping period, identical figures): a corroboration is not an alternative, no rival value is left (take the key off every member)' % key)
    return out


_ARRIVE = re.compile(r"\b(?:arriv(?:ed|ing)|reach(?:ed|ing)|came|come|got)\b[^.;]{0,30}?\b(?:on|upon|to|at|in|into)\s+(?:the\s+)?(?:field|ground|Gettysburg)\b", re.I)


def unit_arrivals(lines):
    """{unit_id: date}: the day the unit's own evidence lines (quote, anchor texts, note) give for the unit's arrival on the field: a sentence with an arrival word and exactly one day of 1-4 July."""
    out = {}
    for _lid, o in lines:
        u = o.get('unit_id')
        if not u or o.get('type') != 'evidence':
            continue
        texts = [o.get('quote')] + [a.get('text') for a in (o.get('anchor') or []) if isinstance(a, dict)] + [o.get('note')]
        for t in texts:
            if not isinstance(t, str):
                continue
            for m in _ARRIVE.finditer(t):
                pts, multis = day_mentions(t[m.start():m.end() + 100])
                days = {d for mo, d in pts if mo in (None, 7) and 1 <= d <= 4}
                if len(days) == 1 and not multis:
                    day = datetime.date(1863, 7, next(iter(days)))
                    out[u] = min(out.get(u, day), day)
    return out


ARRIVAL_FIELDS = ('strength', 'casualties', 'guns', 'horses', 'detachment')


def arrival_findings(lines):
    """{id: message}: (not for the rows of a return or table, whose as_of is the period the document prints) an as_of that begins before the day the unit's own lines give for its arrival (the line states the unit on the field before it was there)."""
    arr = unit_arrivals(lines)
    out = {}
    for lid, o in lines:
        a = parse_asof(o.get('as_of'))
        u = o.get('unit_id')
        if a and u in arr and o.get('field') in ARRIVAL_FIELDS and o.get('basis') not in TABLE_BASES and a[0] < arr[u]:
            out[lid] = 'as_of %s begins before %s, the day the unit\'s own lines give for its arrival on the field: as_of begins on the day of arrival' % (o['as_of'][:21], arr[u].isoformat())
    return out
