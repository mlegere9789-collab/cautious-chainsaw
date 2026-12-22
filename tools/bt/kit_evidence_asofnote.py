"""QC 15 (part 2), item 3: the structured basis of the day for the inferred lines whose day rests on the free text of the note.

An inferred line may name the day of as_of in its note when neither the quote nor an anchor carries it (ASOF_DAY_IN_SUPPORT lets the note stand in). Where the report PRINTS that day, a structured
`as_of_basis` item (day, offset, text, context) proves it, and the checker verifies the item (kit_evidence_qc15.basis_verify); a note that names a printed day proves nothing. Two rules read the lines that
still rely on the note:

    ASOF_NOTE_DAY_UNPROVEN   (error; waive_rules with a reason) an inferred line whose day is carried by the note alone while the report prints that day as the controlling day of the quote: the nearest printed
                             mention of the day in the scope (the report of the quote in the Official Records and the state volumes; 6,000 characters either side in a plain text) that no other day separates from the
                             quote, found before the quote (or, failing that, within 400 characters after it), and that a verified as_of_basis item can state. Give the item, or waive the rule with the reason that the
                             printed day is not the day of the statement.
    ASOF_NOTE_DAY_ONLY       (warning) an inferred line whose day is carried by the note alone and that the report does not print as a controlling day: the honest range basis, listed so that it is counted.

The search and the item builder (try_day, items_for) are shared with the converter that wrote the items."""
import datetime, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_rules as RU
import kit_evidence_qc13 as Q13
import kit_evidence_qc15 as Q15

MONN = {1: 'January', 2: 'February', 3: 'March', 4: 'April', 5: 'May', 6: 'June', 7: 'July', 8: 'August', 9: 'September', 10: 'October', 11: 'November', 12: 'December'}
_SHORT = {1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun', 7: 'Jul', 8: 'Aug', 9: 'Sept?', 10: 'Oct', 11: 'Nov', 12: 'Dec'}
ORD = r'(?:st|nd|rd|th|d)?'
AFTER_LIMIT = 400


def month_re(m):
    return r'(?:%s|%s)\.?' % (MONN[m], _SHORT[m])


def mention_res(day):
    m, d = day.month, day.day
    mr = month_re(m)
    full = [re.compile(r'(?<![A-Za-z0-9])' + mr + r'\s+0?%d%s(?![0-9])' % (d, ORD), re.I),
            re.compile(r'(?<![0-9])0?%d%s\s+(?:day\s+)?(?:of\s+)?' % (d, ORD) + mr + r'(?![A-Za-z])', re.I)]
    bare = [re.compile(r'(?<![0-9A-Za-z])(?:the\s+)?0?%d(?:st|nd|rd|th|d)(?![0-9A-Za-z])(?!\s+(?:division|brigade|corps|regiment|regt|battery|battalion|army|infantry|cavalry|artillery|regulars))' % d, re.I)]
    return full, bare


def scope(src, qs):
    """(lo, hi): where an item may stand (the report of the quote in the Official Records and the state volumes, within PLAIN_LIMIT characters in a plain text)"""
    if src.kind in ('or27', 'statevol'):
        r, rs, re_ = src.record_at(qs)
        if r is not None and rs is not None:
            return rs, re_
    return max(0, qs - Q15.PLAIN_LIMIT), qs + Q15.PLAIN_LIMIT


def _sent_bounds(raw, pos, lo, hi, span=(160, 90)):
    a = max(lo, pos - span[0])
    b = min(hi, pos + span[1])
    seg = raw[a:b]
    p = pos - a
    ends = [m for m in re.finditer(r'(?<=[.?!;])\s+(?=[A-Z\[(])', seg)]
    st = max([m.end() for m in ends if m.end() <= p], default=0)
    en = min([m.start() for m in ends if m.start() >= p], default=len(seg))
    return a + st, a + en


def _text(seg):
    """the segment as an item text: white space collapsed, a word broken at a line end ('Col- onel') joined (the checker's locate matches the joined form)"""
    return re.sub(r'(\w)- (?=[a-z])', r'\1', ' '.join(seg.split()))


def _find_ctx(raw, pos, lo, hi, need_month, year, month):
    """the nearest passage (same scope) that prints the year (and the month when need_month); a bare day needs it before the day, a day with its month may take it from after (the date line that closes a report)"""
    pat = re.compile((r'(?:%s)[^.]{0,30}?' % month_re(month) if need_month else r'') + r'(?<![0-9])%d(?![0-9])' % year)
    best = None
    for m in pat.finditer(raw, max(lo, pos - Q15.CONTEXT_LIMIT), pos):
        best = m
    if not best and not need_month:
        for m in pat.finditer(raw, pos, min(hi, pos + Q15.CONTEXT_LIMIT)):
            best = m
            break
    if not best:
        return None
    a = max(lo, best.start() - 30)
    b = min(hi, best.end() + 20)
    while b < hi and b < len(raw) and raw[b - 1].isalnum() and raw[b].isalnum():
        b += 1
    while a < b and raw[a].isspace():
        a += 1
    while a > lo and raw[a - 1].isalnum() and raw[a].isalnum():
        a -= 1
    return {'offset': a, 'text': _text(raw[a:b])}


_DAYTOK = re.compile(r'(?<![0-9A-Za-z])(?:' + '|'.join(month_re(m) for m in range(1, 13)) + r')\s+\d{1,2}' + ORD + r'(?![0-9])|(?<![0-9])\d{1,2}' + ORD + r'\s+(?:day\s+)?(?:of\s+)?(?:' +
                     '|'.join(month_re(m) for m in range(1, 13)) + r')(?![A-Za-z])|(?<![0-9A-Za-z])the\s+\d{1,2}(?:st|nd|rd|th|d)(?![0-9A-Za-z])', re.I)


def other_day_between(raw, a, b, day, allowed=()):
    """True when a day other than `day` (and than the days of `allowed`: the other days of the span of as_of) is named between a and b"""
    ok = [day] + list(allowed)
    for m in _DAYTOK.finditer(raw[a:b]):
        pts = RU.day_mentions(' '.join(m.group().split()))[0]
        if pts and not any((mm is None or mm == x.month) and dd == x.day for mm, dd in pts for x in ok):
            return True
    return False


def try_day(src, qs, qe, day, allowed=()):
    """(item or None, why): an as_of_basis item for `day`: its nearest controlling printed mention (see the module doc). The item still has to pass kit_evidence_qc15.basis_verify."""
    raw = src.raw
    lo, hi = scope(src, qs)
    full_res, bare_res = mention_res(day)
    cands = []
    for res in (full_res, bare_res):
        for rx in res:
            for m in rx.finditer(raw, lo, hi):
                pos = m.start()
                if qs <= pos < qe:
                    continue
                if pos < qs:
                    if src.kind not in ('or27', 'statevol') and qs - m.end() > Q15.PLAIN_LIMIT:
                        continue
                    cands.append((qs - m.end(), pos, m.end()))
                elif pos - qe <= AFTER_LIMIT:
                    cands.append((pos - qe, pos, m.end()))
    if not cands:
        return None, 'no printed mention in scope'
    before = sorted(c for c in cands if c[1] < qs)
    after = sorted(c for c in cands if c[1] >= qe)
    why = 'not the controlling day'
    for dist, pos, pe in before[:3] + after[:2]:
        if pos < qs:
            if other_day_between(raw, pe, qs, day, allowed):
                why = 'another day is named between the mention and the quote'
                continue
        elif other_day_between(raw, qe, pos, day, allowed):
            why = 'another day is named between the quote and the mention'
            continue
        a, b = _sent_bounds(raw, pos, lo, hi)
        if b - a > 300:
            a, b = max(a, pos - 120), min(b, pe + 120)
        while b < hi and b < len(raw) and raw[b - 1].isalnum() and raw[b].isalnum():
            b += 1                                     # the text ends on a word
        a += len(raw[a:b]) - len(raw[a:b].lstrip())    # and starts on a character
        text = _text(raw[a:b])
        if len(text) < 6:
            continue
        item = {'day': day.isoformat(), 'offset': a, 'text': text}
        fixed = re.sub(r'(?i)\b(%s)\.?\s+[Il](?=\s*,?\s*\w{0,2}\s*18\d\d)' % '|'.join(MONN.values()), r'\1 1', text)
        pts, multis = RU.day_mentions(fixed)
        if multis and len(allowed) <= 1:
            why = 'the text names several days together for a one-day line'
            continue
        full = (day.month, day.day) in pts
        if not full or not Q15._year_printed(text, day.year):
            ctx = _find_ctx(raw, pos, lo, hi, not full, day.year, day.month)
            if not ctx:
                why = 'no passage that prints the month and the year'
                continue
            item['context'] = ctx
        return item, 'ok'
    return None, why


def note_days(o, anchors=None, basis_days=None):
    """{date: 'as_of' | 'value.change.date'}: the days of an inferred line that neither the quote, an anchor nor a verified item carries and that the note names (ASOF_DAY_IN_SUPPORT lets the note stand in)"""
    if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str) or o.get('tier') != 'inferred' or o.get('basis') == 'derived':
        return {}
    a = RU.parse_asof(o.get('as_of'))
    days = {}
    table = o.get('basis') in Q13.UNIT_ROW_BASES or o.get('quote_mode') == 'image_row'
    if a and not (a[0] == Q13.WINDOW[0] and a[1] == Q13.WINDOW[1]) and (not table or a[0] == a[1]):
        for d in (a[0], a[1]):
            days.setdefault(d, 'as_of')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    ch = v.get('change') if isinstance(v.get('change'), dict) else {}
    cd = RU.parse_asof(ch.get('date')) if isinstance(ch.get('date'), str) else None
    if cd and not table:
        days.setdefault(cd[0], 'value.change.date')
    if not days:
        return {}
    text = Q13._support_text(o, anchors)
    text = re.sub(r'(?i)\b(%s)\.?\s+[Il](?=\s*,?\s*18\d\d)' % '|'.join(sorted(MONN.values(), key=len, reverse=True)), r'\1 1', text)
    pts = RU.day_mentions(text)[0]
    miss = {d: w for d, w in days.items() if not Q13._has_day(pts, d) and not Q13._boundary_named(d, text) and d not in (basis_days or ())}
    if not miss:
        return {}
    ntext = ' '.join(x for x in (o.get('note'), o.get('basis_note')) if isinstance(x, str))
    npts = RU.day_mentions(ntext)[0]
    return {d: w for d, w in miss.items() if Q13._has_day(npts, d) or Q13._boundary_named(d, ntext, note=True)}


def span_days(o):
    """the days of the span of as_of (the other days a printed passage may name without being another day than the line's)"""
    a = RU.parse_asof(o.get('as_of'))
    if not a or (a[1] - a[0]).days > 6:
        return []
    return [a[0] + datetime.timedelta(days=i) for i in range((a[1] - a[0]).days + 1)]


def items_for(o, src, qs, qe, days):
    """([items], {day: why}) for the given days"""
    items, whys = [], {}
    for d in sorted(days):
        it, why = try_day(src, qs, qe, d, span_days(o))
        if it:
            items.append(it)
        else:
            whys[d.isoformat()] = why
    return items, whys


def analyse(o, src, start, end, anchors=None, basis_days=None):
    """({day: item} the report prints as the controlling day and that a verified item can state, [days] left to the honest range basis, {day: as_of | value.change.date})"""
    if src is None or start is None:
        return {}, [], {}
    rescued = note_days(o, anchors, basis_days)
    if not rescued:
        return {}, [], {}
    out, only = {}, []
    for d in sorted(rescued):
        it, _why = try_day(src, start, end, d, span_days(o))
        if it:
            probe = dict(o)
            probe['as_of_basis'] = list(o.get('as_of_basis') or []) + [it]
            days_ok, errs = Q15.basis_verify(probe, src, start, end)
            if d in days_ok and not [e for e in errs if 'as_of_basis[%d]' % (len(probe['as_of_basis']) - 1) in e[1]]:
                out[d] = it
                continue
        only.append(d)
    a = RU.parse_asof(o.get('as_of'))
    if out and only and a and a[0] != a[1] and all(d in (a[0], a[1]) for d in rescued):
        # a range whose ends are not all proved: an item for one end makes the other look unsupported (ASOF_WIDE): give none and keep the honest basis
        return {}, sorted(set(only) | set(out)), rescued
    return out, only, rescued


def line_findings(o, src, start, end, anchors=None, basis_days=None):
    """[(code, message)] ASOF_NOTE_DAY_UNPROVEN and ASOF_NOTE_DAY_ONLY of one inferred line (src: the held Source, start/end the located quote)"""
    out, only, rescued = analyse(o, src, start, end, anchors, basis_days)
    res = []
    if out:
        ds = sorted(out)
        res.append(('ASOF_NOTE_DAY_UNPROVEN', 'the day%s %s of %s %s carried by the note alone, but the report prints %s as the controlling day of the quote: add as_of_basis %s (%s), or waive the rule with the reason that the printed day is not the day of the statement' % (
            's' if len(ds) > 1 else '', ', '.join(d.isoformat() for d in ds), rescued[ds[0]], 'are' if len(ds) > 1 else 'is', 'them' if len(ds) > 1 else 'it',
            'items' if len(ds) > 1 else 'an item', '; '.join('%s at offset %d: %r' % (out[d]['day'], out[d]['offset'], out[d]['text'][:70]) for d in ds))))
    if only:
        res.append(('ASOF_NOTE_DAY_ONLY', 'the day%s %s of this inferred line %s carried by the note alone and the report prints no controlling mention of %s: the honest range basis' % (
            's' if len(only) > 1 else '', ', '.join(d.isoformat() for d in only), 'are' if len(only) > 1 else 'is', 'them' if len(only) > 1 else 'it')))
    return res
