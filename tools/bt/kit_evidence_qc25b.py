"""QC-25 mechanical rules of the kit evidence checker, part A (notes, report dates, name letters, unit attribution, time of day), hooked in kit_evidence_check.py beside kit_evidence_qc24a.py under --strict.

QC 25 read 300 lines independently (two readers): main sample 8.0% (24 of 300), changed lines 4.0% (6 of 150), image-read 3.3% (2 of 60); target 2%. About 14 of the 24 main-sample defects were NOTE defects, and the
second reader's population probes (qc25/second/s4.families.json) found four families that the earlier rules did not see. Four rules, all ERROR, in RULE_CODES so that a line can carry a reasoned waiver
(DEC-QC25B-REPORTDATE, -NAMETOKENS, -UNITATTR, -TIMEOFDAY, -FIRSTDAYLATE):

    NOTE_REPORT_DATE_MISREAD   a note, waiver or distinct_basis that gives, as the date of a report it names (by its id, or the report of the line's own quote), the day that the text layer prints in the dateline of that report
                               and the scan prints otherwise (qc24/DAYTOKENS.json: 'August 31' for 'August 21', 'July 3' for 'July 2'): NOTE_DAYTOKEN_MISREAD fires only on a quoted date or one after a verb of printing and
                               missed the bare 'report of 31 August' and 'Col. Wister, 13 September 1863 (p. 334)'; this rule reads every date of a note ('31 August', 'August 31') against the dateline (the first 420 characters)
                               of the reports the note cites
    NAME_TOKEN_MISREAD         a quote, anchor or basis text that holds, at its place in the source, a word of a name that qc25/NAMETOKENS.json marks misread-by-text-layer (the scan prints another letter: 'Kice' for Rice, 'Boiling'
                               for Bolling, the initial E for R) when no note of the line names the layer's word as the layer's misprint: the quote is corrected with image_read (ocr_corrected, kind name), the anchor is cut short of
                               the word, or the line carries a reasoned waiver that cites the scan reading
    NOTE_UNIT_ATTRIBUTION      a note that glosses the unit of the line with a brigade or a division ('(Second Brigade, Second Division, Cavalry Corps)', 'Cutler's brigade (First Brigade, Second Division)') that disagrees with the
                               place of the unit's own roster line (the table of the order of battle prints it)
    NOTE_TIME_OF_DAY_UNPRINTED a note that puts a time of day on a day outside quotation marks ('on the evening of 2 July', 'the afternoon of the 3d') when the held text of the passage prints no such time word (or an hour of that part of
                               the day) within 4,000 characters before and 800 after the quote or in an anchor, and the sentence does not say that the time is a derivation (MOMENT_NOT_PRINTED reads value.moment and quoted time words)

The measure on the 26 groups at the QC-25 snapshot, the reading of every hit, the fixes and the waivers are in QC-SWEEP-4-LOG.md ('QC-25 fixes, part A') and qc25/APPLIED-PART-A.md."""
import bisect
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_qc24b as Q24B
import kit_evidence_qc25a as Q25A

CODES = ('NOTE_REPORT_DATE_MISREAD', 'NAME_TOKEN_MISREAD', 'NOTE_UNIT_ATTRIBUTION', 'NOTE_TIME_OF_DAY_UNPRINTED')
LINE_CODES = CODES
GROUP_CODES = ()

NAME_TABLE = os.path.join(Q25A.FT.Q25, 'NAMETOKENS.json')
_STATE = {}


def reset():
    _STATE.clear()


# ---------------------------------------------------------------------------------------------------------------------------------- the date of a report in a note
_MONTHS = ('january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december')
_MON3 = {m: m[:3] for m in _MONTHS}
_MON_RX = '(?:' + '|'.join(m.capitalize() for m in _MONTHS) + ')'
_DAY_MONTH = re.compile(r'(?<![\d.,])(?P<d>\d{1,2})(?:st|d|nd|rd|th)?\s+(?:of\s+)?(?P<m>' + _MON_RX + r')\b(?:,?\s+(?P<y>1[89]\d\d))?')
_MONTH_DAY = re.compile(r'\b(?P<m>' + _MON_RX + r')\s+(?P<d>\d{1,2})(?:st|d|nd|rd|th)?\b(?!\s*(?:men|officers|horses|guns))(?:,?\s+(?P<y>1[89]\d\d))?')
DATELINE = 420


def _dt():
    return Q24B._dt()


_CUE = re.compile(r"(?i)(?:\breport|\bdated?|\bdateline|\bletter|\bdispatch|\bstatement|\btelegram|\bsigned|\bwritten|\baddress)(?:\s+(?:of|dated|on|from|is))?\s*[:,]?\s*(?:the\s+)?$|\b[A-Z][A-Za-z']{2,},\s*$")


def dates_of(sentence):
    """[(key, shown, year, cue)] the dates ('M:aug:21') that a sentence gives, in either order ('21 August', 'August 21'); cue: the date is given as the date of a report (a year beside it, or 'report of', 'dated', 'letter of',
    'Col. Wister,' before it): a bare 'July 2' is the day of the battle that a note talks of, not the dateline of a report"""
    out = []
    for rx in (_DAY_MONTH, _MONTH_DAY):
        for m in rx.finditer(sentence):
            d = int(m.group('d'))
            if 1 <= d <= 31:
                before = sentence[max(0, m.start() - 45):m.start()]
                cue = (bool(m.group('y')) and re.search(r'(?i)\b(?:report|dated?|dateline|letter|dispatch|statement|telegram)\b', sentence) is not None and not re.search(r'(?i)(?:\bto|\band|\bor|\bfrom|\bwas|\bis|\bwere|\bare|[-\u2013])\s*(?:\d{1,2}\s*)?$', before)) or bool(_CUE.search(before))
                out.append(('M:%s:%d' % (_MON3[m.group('m').lower()], d), m.group(0), m.group('y'), cue))
    return out


def dateline_rows(part, start, dt):
    """[(layer key, scan key, layer shown, scan shown, status)] the month tokens in the first characters of a report that the table marks misread, and the keys of its agreeing month tokens"""
    key = ('dl', part, start)
    if key in _STATE:
        return _STATE[key]
    mis, good = [], set()
    for r in dt.table().get(part, []):
        off, rawlen, leaf, pr, cls, layer, scan, st, lk = r
        if off is None or not (start <= off < start + DATELINE) or cls != 'month':
            continue
        if st in dt.MISREAD:
            mis.append((lk, dt.layer_key_of(scan), layer, scan, st))
        elif lk:
            good.add(lk)
    _STATE[key] = (mis, good)
    return _STATE[key]


def date_findings(o):
    if o.get('type') != 'evidence':
        return []
    dt = _dt()
    if not dt.table():
        return []
    texts = [t for t in Q24B.free_texts(o) if re.search(r'\d', t)]
    for text in texts:
        spans = None
        for sent in Q24B.sentences(text):
            if Q24B.ACKNOWLEDGED.search(sent):
                continue
            ds = dates_of(sent)
            if not ds:
                continue
            if spans is None:
                spans = [s for s in Q24B.cited_spans(o, text) if s[0] == 'report']
            for kind, part, a, b in spans:
                mis, good = dateline_rows(part, a, dt)
                for lk, sk, layer, scan, st in mis:
                    if lk in good:
                        continue
                    for key, shown, year, cue in ds:
                        if cue and key == lk and key != sk:
                            return [('NOTE_REPORT_DATE_MISREAD', 'the note gives "%s" as the date of a report it cites, but the dateline of that report (OR27-%d, its first %d characters) is "%s" in the text layer and "%s" on the scan '
                                     '(qc24/DAYTOKENS.json): cite what the scan prints (DEC-QC25B-REPORTDATE)' % (shown, part, DATELINE, layer, scan))]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- the letters of a name
def _name_table(path=None):
    p = path or NAME_TABLE
    if p in _STATE:
        return _STATE[p]
    out = {}
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = None
    if d:
        for part, off, rawlen, leaf, pr, layer, scan, st in d.get('misread') or []:
            out.setdefault(int(part), []).append((off, rawlen, leaf, pr, layer, scan))
        for k in out:
            out[k].sort()
    _STATE[p] = out
    return out


def _acknowledged(o, token):
    """a note, value.note or detail of the line names the layer's word as the misprint ('the OCR prints Kice')"""
    for t in Q24B.free_texts({k: v for k, v in o.items() if k != 'waive_rules'}):
        if len(token) > 1 and re.search(r'(?<![A-Za-z])' + re.escape(token) + r'(?![A-Za-z])', t):
            return True
        if len(token) == 1 and re.search(r"(?i)(?:text layer|OCR|layer)[^.;]{0,80}['\"]?(?<![A-Za-z])" + re.escape(token) + r"\.?['\"]?\s+(?:for|where|reads?|instead)", t):
            return True
    return False


def name_findings(o, path=None, start=None, end=None):
    if o.get('type') != 'evidence':
        return []
    sid = o.get('source_id') or ''
    if not re.match(r'^OR27-[123]$', sid):
        return []
    part = int(sid[5])
    tab = _name_table(path).get(part)
    if not tab:
        return []
    offs = [r[0] for r in tab]
    src = Q25A._text(part)
    for what, text, off, layer_override in Q25A._items(o):
        if what == 'quote' and (o.get('quote_mode') or 'exact') in ('image_row', 'ocr_corrected'):
            continue                                    # a locator, or a quote that is the page's reading (the corrected words are not the layer's)
        if what.endswith('context'):
            continue
        if what == 'quote' and start is not None and end is not None:
            lo_off, hi_off = start, end
        else:
            hi_off = Q25A._located_end(o, text, off)
            if hi_off is None:
                hi_off = Q24B._span_end(src, text, off)
            lo_off = off
        for k in range(bisect.bisect_left(offs, lo_off), bisect.bisect_left(offs, hi_off)):
            off_t, rawlen, leaf, pr, layer, scan = tab[k]
            if len(layer) == 1:
                if not re.search(r'(?<![A-Za-z])' + re.escape(layer) + r'\.', text):
                    continue
            elif not re.search(r'(?<![A-Za-z])' + re.escape(layer) + r'(?![A-Za-z])', text):
                continue
            if _acknowledged(o, layer):
                continue
            return [('NAME_TOKEN_MISREAD', 'the %s holds "%s" as the text layer prints it at OR27-%d p. %s, but the scan prints "%s" there (qc25/NAMETOKENS.json, leaf %s, offset %d): correct the quote with image_read '
                     '(ocr_corrected, kind name), cut the anchor short of the word, name the misprint in the note, or waive with the scan reading (DEC-QC25B-NAMETOKENS)' % (what, layer, part, pr, scan, leaf, off_t))]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- brigade and division of a unit named by a note
_ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6}
_ORD_RX = '(?P<%s>First|Second|Third|Fourth|Fifth|Sixth|1st|2d|3d|4th)'
_GLOSS = re.compile(r'\(\s*(?:(?P<b>First|Second|Third|Fourth|Fifth|Sixth)\s+Brigade)(?:\s*,\s*(?:(?P<d>First|Second|Third|Fourth|Fifth|Sixth)\s+(?:Cavalry\s+|Army\s+)?Division))?[^)]{0,80}\)')
_GLOSS_DIV = re.compile(r'\(\s*(?:the\s+)?(?P<d>First|Second|Third|Fourth|Fifth|Sixth)\s+(?:Cavalry\s+)?Division[^)]{0,60}\)')
_PLACE_B = re.compile(r'\b(First|Second|Third|Fourth|Fifth|Sixth)\s+Brigade\b')
_PLACE_D = re.compile(r'\b(First|Second|Third|Fourth|Fifth|Sixth)\s+(?:Cavalry\s+)?Division\b')


def _place_index(lines):
    key = ('pl', id(lines))
    if key in _STATE:
        return _STATE[key]
    idx = {}
    for lid, o in (lines or {}).items():
        if not isinstance(o, dict) or o.get('type') != 'evidence' or o.get('field') != 'roster' or not o.get('unit_id'):
            continue
        v = o.get('value')
        pl = ' '.join(str(v.get(k) or '') for k in ('place', 'designation')) if isinstance(v, dict) else ''
        b, d = _PLACE_B.search(pl), _PLACE_D.search(pl)
        if b or d:
            idx.setdefault(o['unit_id'], (_ORD[b.group(1).lower()] if b else None, _ORD[d.group(1).lower()] if d else None, pl.strip()))
    _STATE[key] = idx
    return idx


def unit_findings(o, lines):
    if o.get('type') != 'evidence' or not o.get('unit_id') or not lines:
        return []
    pl = _place_index(lines).get(o['unit_id'])
    if not pl:
        return []
    pb, pd, place = pl
    for t in Q24B.free_texts(o):
        for m in _GLOSS.finditer(t):
            b = _ORD[m.group('b').lower()]
            d = _ORD[m.group('d').lower()] if m.group('d') else None
            if (pb and b != pb) or (d and pd and d != pd):
                return [('NOTE_UNIT_ATTRIBUTION', 'the note glosses the unit as "%s" but the place of its own roster line is "%s": the table of the order of battle decides the brigade and the division (DEC-QC25B-UNITATTR)' % (m.group(0).strip('() '), place))]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- a time of day that a note puts on a day
_TIME_RX = {
    'morning': r'morning|forenoon|a\.\s*m\.|sunrise|daybreak|daylight|dawn',
    'forenoon': r'morning|forenoon|a\.\s*m\.|daybreak|daylight|dawn',
    'afternoon': r'afternoon|\b(?:12|1|2|3|4|5)(?:[.:]\d\d)?\s*(?:o\'clock\s*)?p\.\s*m\.|\bnoon\b',
    'evening': r'evening|dusk|twilight|sunset|nightfall|\bdark\b|\b(?:[5-9]|1[01])(?:[.:]\d\d)?\s*(?:o\'clock\s*)?p\.\s*m\.|\bnight\b',
    'night': r'night|midnight|evening|dusk|\bdark\b|\b[1-4](?:[.:]\d\d)?\s*(?:o\'clock\s*)?a\.\s*m\.|\b(?:[6-9]|1[01])(?:[.:]\d\d)?\s*(?:o\'clock\s*)?p\.\s*m\.',
}
_DAYX = r'(?P<d>(?:[1-4]\s*(?:st|d|nd|rd|th)?\b(?:\s+(?:of\s+)?July)?)|July\s+[1-4]\b|[1-4]\s+July\b)'
_WORDX = r'(?P<w>morning|forenoon|afternoon|evening|night)'
# the note's own moment: 'Kohler's report, for the evening of 2 July', 'the wound ... is of the afternoon of 2 July', 'for the afternoon of the 3d'
# the note's own moment: 'Kohler's report, for the evening of 2 July', 'the wound ... is of the afternoon of 2 July', 'for the afternoon of the 3d', 'the section of the 149th New York: the five regiments ... on the evening of 2 July'
_TIME_DAY = re.compile(r"(?i)(?:\b(?:report|statement|account|letter|dispatch|address|diary|narrative|history|return|volume|section|sketch)\b[^;]{0,160}?\b(?:for|of|on|in|at)\s+the\s+" + _WORDX + r"\s+of\s+(?:the\s+)?" + _DAYX +
                       r"|\b(?:is|are|was|were)\s+(?:of|on|in)\s+the\s+" + _WORDX.replace('?P<w>', '?P<w2>') + r"\s+of\s+(?:the\s+)?" + _DAYX.replace('?P<d>', '?P<d2>') +
                       r"|\bfor\s+the\s+" + _WORDX.replace('?P<w>', '?P<w3>') + r"\s+of\s+(?:the\s+)?" + _DAYX.replace('?P<d>', '?P<d3>') + ")")
_OTHER_WORK = re.compile(r'(?i)\b(?:volume|vol\.|history|sketch|address|memoirs?|roster|diary|monument)\b|at Gettysburg \(')
_DERIVED = re.compile(r'(?i)\b(?:inferred|derive[sd]?|reading|read as|is read|computed|so the|so as_of|therefore|because|since the|which puts|puts it|follows from|from the (?:hour|sequence)|by inference|the note\'s own)\b')
_Q = [re.compile(r'"[^"]*"'), re.compile(r"(?<![\w])'[^']{2,300}'(?![\w])"), re.compile(r'\u201c[^\u201d]*\u201d')]
BEFORE, AFTER = 4000, 800


_DAYMENTION = re.compile(r'(?i)\bJuly\s+(\d{1,2})\b|\b(\d{1,2})(?:st|d|nd|rd|th)?\s+(?:of\s+)?July\b|\bthe\s+(\d{1,2})(?:st|d|nd|rd|th)\b')


def _prints_time(text, word, day):
    """the text prints a time word of that part of the day that is not tied to another day: the nearest day mentioned before it (within 700 characters) is the day of the note, or none is"""
    for m in re.finditer(_TIME_RX[word], text, re.I):
        am = re.match(r'(?i)\s+(?:of|on)\s+(?:the\s+)?(?:July\s+(\d{1,2})|(\d{1,2})(?:st|d|nd|rd|th)?(?:\s+of\s+July)?)\b', text[m.end():m.end() + 40])
        if am:                                    # 'the morning of July 2': the day follows the word
            if int(am.group(1) or am.group(2)) == day:
                return True
            continue
        last = None
        for dm in _DAYMENTION.finditer(text[max(0, m.start() - 700):m.start()]):
            last = dm
        if last is None:
            return True
        n = int(next(g for g in last.groups() if g))
        if n == day or re.search(r'(?i)\b(?:following|next|same|that|second|third)\s+(?:day|morning)|\bday after\b', text[max(0, m.start() - 700) + last.end():m.start()]):
            return True
    return False


def _cited_report_texts(text):
    """[text] of the Official Records reports that a note names by id ('R430', 'OR27-2-R430')"""
    Q24B._probe()
    out = []
    for m in Q24B._REPORT.finditer(text):
        for part in ([int(m.group('part'))] if m.group('part') else [1, 2, 3]):
            rec = Q24B._STATE['rec'].get('OR27-%d-R%s' % (part, m.group('n')))
            if rec:
                out.append(Q25A._text(rec[0])[rec[1]:rec[2]])
                break
    return out


def time_findings(o, src=None, start=None, end=None):
    """the time word of the sentence must be printed in the text that the note can mean: the report or section of the line's own quote, the reports it names by id, the window of the quote and the anchors"""
    raw = getattr(src, 'raw', None)
    if o.get('type') != 'evidence' or not isinstance(raw, str) or not isinstance(start, int) or not isinstance(end, int):
        return []
    texts = None
    ex_all = None
    for text in Q24B.free_texts(o):
        plain = text
        for rx in _Q:
            plain = rx.sub(' ', plain)
        for sent in Q24B.sentences(plain):
            m = _TIME_DAY.search(sent)
            if not m or _DERIVED.search(sent):
                continue
            w = (m.group('w') or m.group('w2') or m.group('w3')).lower()
            is_or = bool(re.match(r'^OR27-[123]$', o.get('source_id') or ''))
            if is_or and _OTHER_WORK.search(sent):
                continue                              # the sentence tells what another work prints (a state volume, a history): it is read against that work by NOTE_QUOTE_UNPRINTED, not against this report
            if texts is None:
                lo, hi = max(0, start - BEFORE), end + AFTER
                rec = None
                try:
                    rid, rs, re_ = src.record_at(start)
                    if rid is not None and isinstance(rs, int) and isinstance(re_, int):
                        rec = (rs, re_)
                except Exception:
                    pass
                if rec:
                    lo, hi = max(lo, rec[0]), min(hi, rec[1])
                if is_or:
                    try:
                        raw = _dt().corrected_text(o['source_id'][5], raw)
                    except Exception:
                        pass
                texts = [raw[lo:hi] + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))]
                if rec:
                    texts.append(raw[rec[0]:rec[1]])         # the report or the section (an address, a sketch) is read whole: a time word counts only where its own day is the day of the note
            if ex_all is None:
                ex_all = [t for tt in Q24B.free_texts(o) for t in _cited_report_texts(tt)]
            ex = ex_all
            if not is_or and not ex and re.search(r'(?i)\breport\b', sent):
                continue                              # a report of the Official Records that no id names: not at hand
            day = int(re.search(r'\d+', m.group('d') or m.group('d2') or m.group('d3')).group())
            if not any(_prints_time(t, w, day) for t in texts + ex):
                return [('NOTE_TIME_OF_DAY_UNPRINTED', 'the note puts "%s" on a day, and neither the report or section of the quote, the reports the note names, nor the passage prints a %s time (say what the source prints, or that the time is a derivation: DEC-QC25B-TIMEOFDAY)' % (m.group(0).strip(), w))]
    return []


def line_findings(o, src=None, start=None, end=None, lines=None, path=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    out += date_findings(o)
    out += name_findings(o, path, start, end)
    out += unit_findings(o, lines)
    out += time_findings(o, src, start, end)
    return out
