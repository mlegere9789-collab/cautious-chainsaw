"""QC-15 mechanical rules of the kit evidence checker (hooked in kit_evidence_check.py beside the QC-13 and QC-14 rules, under --strict).

QC 15 read 300 lines of the 6,416 evidence lines independently and found 19 defective (6.3 per cent). The classes that a token check can see are rules here (all line rules, ERROR, in RULE_CODES so that a
line can carry a reasoned waiver):

    SUPERSEDE_NAME     a commander or officer line that supersedes another line of the same man must carry the printed name of that line where that name is more complete ('Tayloe' for 'George E. Tayloe',
                       'Wm. Harrow' for 'William Harrow', 'J. M.' for 'John M.'): the superseded line is left out of the applied data, so a shorter name loses the given names the table prints. The carried name is
                       read against the quote of the superseded line (see rules_view): the other name rules judge the line by what its own quote prints.
    DAY_STUB           a note sentence 'as_of is 1 July 1863: 1 July.' (the basis of the day was cut and a restatement left): state what the source prints for the day or leave the sentence out
    PROCESS_WORDING    free text that says how the line was made or reaches into the evidence file instead of stating what the source says: 'never applied', 'Not a unit of the plan', 'kit window', 'the scope no
                       longer names', 'the earlier as_of', 'of this file', 'the next line', 'the line above', 'second OCR', 'reported to the roster owner', and any reference to another line of the file by its id
                       ('line us-1c:0033'): cite the source passage (report, page) instead
    SENTENCE_REPEATED  a sentence or clause of a free-text member that occurs twice in it (eight words or more, word for word): a cut-and-paste doubling
    NOTE_COPIED        a note that belongs to another kind of line: the arms note ('describes the arms of the regiment') on a dress line, the dress note on an arms line, or one specific note word for word on lines of
                       different fields that quote passages far apart in the same source
"""
import re, difflib

import kit_evidence_rules as RU

MONTHS = ('', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')
PERSON_FIELDS = ('commander', 'officer')

# ------------------------------------------------------------------------------------------------------------------------------
# name completeness
_ABBR = {'wm': 'william', 'jas': 'james', 'chas': 'charles', 'geo': 'george', 'thos': 'thomas', 'hy': 'henry', 'jno': 'john', 'benj': 'benjamin', 'saml': 'samuel', 'robt': 'robert', 'edw': 'edward',
         'alex': 'alexander', 'danl': 'daniel', 'nath': 'nathaniel', 'fred': 'frederick', 'jos': 'joseph', 'rich': 'richard', 'theo': 'theodore', 'wash': 'washington', 'abm': 'abraham', 'lt': 'lieutenant'}
_SUFFIX = {'jr', 'sr', 'ii', 'iii', 'esq'}


def _toks(name):
    return [t for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", name or '') if t.lower() not in _SUFFIX]


def _fz(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _compat(short, full):
    """True when the token `short` is the same given name as `full` or an initial / abbreviation of it"""
    s, f = short.lower().rstrip('.'), full.lower().rstrip('.')
    if s == f:
        return True
    if len(s) == 1:
        return f[:1] == s
    s = _ABBR.get(s, s)
    s2, f2 = s.replace('rn', 'm'), f.replace('rn', 'm')           # the OCR reads rn as m ('Home' for 'Horne')
    return f.startswith(s) or f2.startswith(s2) or _fz(s2, f2) >= 0.75


def less_complete(new, old):
    """True when the name `new` is a shorter form of `old` (same surname; every given name or initial of new matches one of old in order; old has more given names, or spells one that new gives as an initial or
    an abbreviation). 'Macy' / 'George N. Macy', 'J. M.' form 'J. M. Brockenbrough' / 'John M. Brockenbrough', 'Wm. Harrow' / 'William Harrow'. Names that disagree in a letter ('I. R. Trimble' / 'J. R. Trimble') are not shorter forms."""
    tn, to = _toks(new), _toks(old)
    if not tn or not to or len(to) < 2:
        return False
    if _fz(tn[-1], to[-1]) < 0.82:
        return False
    gn, go = tn[:-1], to[:-1]
    if len(gn) > len(go):
        return False
    k = 0
    spelled = False
    for g in gn:
        while k < len(go) and not _compat(g, go[k]):
            k += 1
        if k >= len(go):
            return False
        if len(g.rstrip('.')) < len(go[k].rstrip('.')):
            spelled = True
        k += 1
    return len(go) > len(gn) or spelled


def _person_name(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('type') == 'evidence' and o.get('field') in PERSON_FIELDS and isinstance(v.get('name'), str):
        return v['name']
    return None


def supersede_name_findings(o, lines):
    name = _person_name(o)
    s = o.get('supersedes')
    if name is None or not isinstance(s, str) or not isinstance(lines, dict) or s not in lines:
        return []
    old = lines[s]
    oldname = _person_name(old)
    if oldname is None or old.get('unit_id') != o.get('unit_id'):
        return []
    if less_complete(name, oldname):
        return [('SUPERSEDE_NAME', 'value.name %r is a shorter form of %r, the printed name of the line it supersedes (%s): the superseded line is left out of the applied data, so carry the fuller printed name (and say in the note '
                                   'which passage prints it)' % (name, oldname, s))]
    return []


def carried_name(o, lines):
    """The printed name that this line carries from the line it supersedes, when it is a fuller form of what the line's own quote prints; else None."""
    name = _person_name(o)
    s = o.get('supersedes')
    if name is None or not isinstance(s, str) or not isinstance(lines, dict) or s not in lines:
        return None
    old = lines[s]
    oldname = _person_name(old)
    if oldname is None or old.get('unit_id') != o.get('unit_id') or name != oldname:
        return None
    return oldname


def _printed_before(text, sur):
    """the words (initials, abbreviations, given names) printed right before the surname in the text, wherever it prints it (case and OCR spelling aside)"""
    flat = re.sub(r'[\[\]()]', '', ' '.join((text or '').split()))
    out = []
    for m in re.finditer(r"[A-Za-z][A-Za-z'\-]{2,}", flat):
        if _fz(m.group(0), sur) < (0.84 if len(sur) >= 9 else 0.78 if len(sur) >= 6 else 1.0):
            continue
        pre = flat[max(0, m.start() - 40):m.start()]
        import kit_evidence_qc14 as Q14
        words = re.findall(r"[A-Za-z][A-Za-z'\-]*\.?(?=\s|$)", pre)
        got = []
        for w in reversed(words[-3:]):                      # back from the surname; a rank or other stop word ends the given names
            if Q14._is_stop(w):
                break
            got.insert(0, re.sub(r"'", '', w))          # a stray apostrophe of the OCR is no part of a name
        out += got
    return out


def rules_view(o, lines):
    """The line as the name rules of the other checks (GIVEN_NAME_UNPRINTED, CLAIM_TOKENS_IN_SUPPORT, NAME_GIVEN_PRINTED, the anchor rules) read it. A line that carries the printed name of the line it supersedes is read
    with the name its own quote and anchors print (the given names printed beside the surname there, else the surname): what the carried name adds was printed by the superseded line, whose own quote the checker
    reads in its turn; the other content of the line is read as it stands."""
    import copy
    full = carried_name(o, lines)
    if full is None:
        return o
    toks = [t for t in re.findall(r"[A-Za-z][A-Za-z'\-]*\.?,?", full) if t.lower().strip('.,') not in _SUFFIX]
    sur, givens = toks[-1].rstrip(','), toks[:-1]
    texts = [o.get('quote')] + [a.get('text') for a in (o.get('anchor') or []) if isinstance(a, dict)]
    printed = []
    for t in texts:
        if isinstance(t, str):
            printed += _printed_before(t, sur)
    keep = []
    for g in givens:
        hit = [p for p in printed if _compat(p, g) or _compat(g, p)]
        if hit:
            p = max(hit, key=lambda w: len(w.rstrip('.')))                   # the fullest form that the text prints
            pl, gl = p.rstrip('.'), g.rstrip('.')
            if len(pl) >= 3:
                keep.append(g)                                               # the text prints the given name (or its OCR spelling, or an abbreviation of three letters or more: THEO. for Theodore)
            else:
                keep.append(p)                                               # an initial or a short abbreviation: the printed form stands
    own = ' '.join(keep + [sur])
    if own == full:
        return o
    out = copy.deepcopy(o)
    out['value']['name'] = own
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# free text of a line
_NOTE_KEYS = ('note', 'basis_note', 'distinct_basis')


def free_texts(o, with_value=True):
    """[(path, text)] of the free-text members that can reach shipped data: note, basis_note, distinct_basis and every string of value that is not a printed form"""
    out = []
    for k in _NOTE_KEYS:
        if isinstance(o.get(k), str):
            out.append((k, o[k]))
    if with_value and isinstance(o.get('value'), dict):
        def walk(v, p):
            if isinstance(v, dict):
                for k, x in v.items():
                    walk(x, p + '.' + k)
            elif isinstance(v, list):
                for n, x in enumerate(v):
                    walk(x, '%s[%d]' % (p, n))
            elif isinstance(v, str):
                key = p.split('.')[-1].split('[')[0]
                if key in ('note', 'detail', 'scope', 'statement', 'exchange', 'attached', 'text_figure'):
                    out.append((p, v))
        walk(o['value'], 'value')
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# DAY_STUB
_DATE_WORDS = '|'.join(m for m in MONTHS[1:])
_STUB_RE = re.compile(r"as_of is [^.:;]{3,80}:\s*((?:(?:\d{1,2}|%s|to|and|the|of|,|\s)*))(?=\.|$)" % _DATE_WORDS, re.I)


def day_stub_findings(o):
    if o.get('type') != 'evidence':
        return []
    out = []
    for path, t in free_texts(o):
        for m in _STUB_RE.finditer(t):
            rest = m.group(1).strip()
            if re.search(r'\d', rest) or not rest:
                out.append(('DAY_STUB', '%s ends the day sentence on a bare restatement (%r): the basis of the day (what the source prints, and where) was cut out; state it, or leave the sentence out' % (path, m.group(0)[-60:])))
                break
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# PROCESS_WORDING
LINE_ID = re.compile(r"\b(?:army-hq|cs-[a-z0-9]+(?:-[a-z0-9]+)*|us-[a-z0-9]+(?:-[a-z0-9]+)*):\d{4}\b")
BARE_LINE = re.compile(r"\blines? \d{4}\b")          # 'line 0132': another line of the same file named by its number")
_PHRASES = (
    (r"\bnever applied\b|\bnot applied\b", 'never applied'),
    (r"\bnot a unit of (?:the|this group's|this) (?:plan|roster)", 'not a unit of the plan'),
    (r"\bunit(?:s)? (?:that )?the plan lacks\b|\bthe plan (?:has no|lacks)\b|\bnot in the plan\b|\bthe plan's\b|\bunit of the plan\b|\bunit for the [^.;]{3,60}(?:plan|roster)\b|\broster has no unit\b|\bto the roster owner\b", 'the plan lacks'),
    (r"\bkit window\b", 'kit window'),
    (r"\b(?:scope|period|as_of|date|day)\s+no longer\b|\bno longer (?:names|says|states|claims|reads|carries)\b", 'no longer'),
    (r"\bthe earlier as_of\b|\bearlier as_of\b|\bthe as_of (?:was|of the earlier)\b|\bearlier (?:reading|version|draft)\b", 'earlier as_of'),
    (r"\b(?:of|in|on) this file\b|\bthis file\b|\bof the file\b", 'of this file'),
    (r"\bthe (?:next|previous|preceding|following|earlier|later|other) lines?\b(?!\s+(?:of the (?:page|table|print|scan|text|paragraph|passage)|break))|\bthe lines? (?:above|below|before|after)\b(?=\s*(?:[).;,:]|$|\b(?:see|which|is|are|carries|states|has|gives|prints|and|where|of)\b))", 'the next line'),
    (r"\bsecond OCR\b", 'second OCR'),
    (r"\bwaive_[a-z]+\b", 'waive_'),
    (r"\barrival ledger, PDF\b|\bPDF B\.\d", 'PDF B'),
)
_PHRASE_RE = [(re.compile(p, re.I), name) for p, name in _PHRASES]


def process_wording_findings(o):
    if o.get('type') != 'evidence':
        return []
    out = []
    for path, t in free_texts(o):
        for rx, name in _PHRASE_RE:
            m = rx.search(t)
            if m:
                out.append(('PROCESS_WORDING', '%s says how the line was made or points into the evidence file (%r): state what the source says and cite its page' % (path, m.group(0))))
        m = LINE_ID.search(t) or BARE_LINE.search(t)
        if m:
            out.append(('PROCESS_WORDING', '%s refers to another line of the evidence file (%r): cite the source passage (report and page) instead of the line' % (path, m.group(0))))
    seen, res = set(), []
    for c, msg in out:
        if msg not in seen:
            seen.add(msg)
            res.append((c, msg))
    return res[:3]


# ------------------------------------------------------------------------------------------------------------------------------
# SENTENCE_REPEATED
def _words(t):
    return re.findall(r"[a-z0-9']+", t.lower())


def repeated_findings(o, nwords=12, nclause=5):
    """a stretch of `nwords` words or more that occurs twice in one free-text member, or a clause (between full stops and semicolons) of `nclause` words or more that stands twice"""
    if o.get('type') != 'evidence':
        return []
    for path, t in free_texts(o):
        w = _words(t)
        pos = {}
        for i in range(len(w) - nwords + 1):
            g = tuple(w[i:i + nwords])
            if g in pos and i - pos[g] >= nwords:
                return [('SENTENCE_REPEATED', '%s says the same thing twice (%r ...): it was pasted in twice; keep one' % (path, ' '.join(g)[:70]))]
            pos.setdefault(g, i)
        seen = set()
        for c in re.split(r'[.;]\s+|[.;]$', t):
            k = ' '.join(_words(c))
            if len(k.split()) >= nclause:
                if k in seen:
                    return [('SENTENCE_REPEATED', '%s says the same thing twice (%r ...): it was pasted in twice; keep one' % (path, k[:70]))]
                seen.add(k)
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# NOTE_COPIED
_ARMS_NOTE = re.compile(r"\bdescribes the arms\b|\babout the arms\b|\barms (?:of the regiment|the regiment carried)\b", re.I)
_DRESS_NOTE = re.compile(r"\bdescribes the (?:uniform|dress|clothing)\b|\babout the (?:uniform|dress|clothing)\b", re.I)


def note_copied_findings(o, lines=None):
    if o.get('type') != 'evidence' or not isinstance(o.get('note'), str):
        return []
    f = o.get('field')
    n = o['note']
    if f == 'dress' and _ARMS_NOTE.search(n):
        return [('NOTE_COPIED', 'the note of this dress line describes the arms (%r): it was copied from an arms line; say what the passage states of the uniform' % _ARMS_NOTE.search(n).group(0))]
    if f == 'arms' and _DRESS_NOTE.search(n):
        return [('NOTE_COPIED', 'the note of this arms line describes the uniform (%r): it was copied from a dress line; say what the passage states of the arms' % _DRESS_NOTE.search(n).group(0))]
    return []


def _sentences(t):
    return [x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-Z"\'(])', t) if x.strip()]


def copied_groups(lines, min_len=60, boilerplate_users=12, far=3000):
    """{id: message}: a specific note (what is left of it when the sentences that 12 or more lines carry word for word are taken out) that stands word for word on lines of different fields that quote
    passages that are not the same and not within `far` characters of each other: it was written for one of them"""
    ev = {lid: o for lid, o in lines.items() if o.get('type') == 'evidence' and isinstance(o.get('note'), str)}
    cnt = {}
    for o in ev.values():
        for x in set(' '.join(s.split()) for s in _sentences(o['note'])):
            cnt[x] = cnt.get(x, 0) + 1
    by = {}
    for lid, o in ev.items():
        res = ' '.join(x for x in (' '.join(s.split()) for s in _sentences(o['note'])) if cnt[x] < boilerplate_users)
        if len(res) >= min_len:
            by.setdefault(res, []).append((lid, o))
    out = {}
    for t, ms in by.items():
        if len(ms) < 2 or len({o.get('field') for _l, o in ms}) < 2:
            continue
        for lid, o in ms:
            for lid2, o2 in ms:
                if lid2 == lid or o2.get('field') == o.get('field'):
                    continue
                near = o.get('source_id') == o2.get('source_id') and isinstance(o.get('offset'), int) and isinstance(o2.get('offset'), int) and abs(o['offset'] - o2['offset']) <= far
                if not near and ' '.join(str(o.get('quote')).split()) != ' '.join(str(o2.get('quote')).split()):
                    out[lid] = 'the note says, word for word, what the note of the %s line says of another passage of the source: a note states what its own passage says; write the note from this passage' % o2.get('field')
                    break
    return out


def line_findings(o, lines=None):
    """All QC-15 line rules of one evidence line (hooked in kit_evidence_check.py beside the QC-13 and QC-14 rules); lines: {id: line} of the file (for SUPERSEDE_NAME)"""
    if o.get('type') != 'evidence':
        return []
    return supersede_name_findings(o, lines) + day_stub_findings(o) + process_wording_findings(o) + repeated_findings(o) + note_copied_findings(o, lines)


# ------------------------------------------------------------------------------------------------------------------------------
# AS_OF_BASIS: the structured basis of the days of a line (replaces the free-text day sentence)
#
#   "as_of_basis": [ {"day": "1863-07-09", "offset": 476138, "text": "NEAR SOUTH MOUNTAIN, ) JULY 9th, 1863."},
#                    {"day": "1863-07-02", "how": "reckoned", "from": "1863-07-09", "days": -7, "offset": 474591, "text": "marched barefooted for a week"},
#                    {"day": "1863-07-03", "offset": 1496240, "text": "the assault of the 3d", "context": {"offset": 1495100, "text": "July 3, 1863"}} ]
#
#   how "printed" (default): `text` is found in the same source at `offset`; for the Official Records and the state volumes the offset lies in the report (section) of the quote, for any other text within
#       PLAIN_LIMIT characters of the quote (a plain-text volume is not one report); the text names the day (month, day of month) of `day`; a bare day ('the 3d') needs `context` {offset, text}: a passage of the
#       same report (plain texts: within CONTEXT_LIMIT characters) that prints the month, before the day; the year is printed in the text or the context.
#   how "reckoned": `day` = `from` + `days`, where `from` is the day of a printed item of the list and `text` (found at `offset` as above) is the printed phrase that counts the days ('for a week').
#   how "window": the day is the first or the last day of a month (1 January and 31 December for a year) and `text` prints that month and its year (or the year alone for a year) with no day of it: the whole month the
#       passage names, a window and not a printed day; an inferred line only.
#   Every item must be used: its day is an end of as_of, the date of value.change.date, or the `from` of a reckoned item. The verified days stand beside the quote and the anchors in ASOF_DAY_IN_SUPPORT.
import datetime as _dt
PLAIN_LIMIT = 6000
CONTEXT_LIMIT = 20000
BASIS_KEYS = {'day', 'offset', 'text', 'how', 'context', 'from', 'days'}
_MONTH_RE = {i: re.compile(r'(?<![A-Za-z])(?:%s|%s)\.?(?![a-z])' % (MONTHS[i], MONTHS[i][:3]), re.I) for i in range(1, 13)}


def _iso(s):
    try:
        return _dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


_OCR_DIGIT = {'I': '1', 'l': '1', 'i': '1', 'S': '5', 'O': '0', 'o': '0', 'B': '8', 'G': '6', 'g': '9', 'Z': '2', 'Q': '0'}


def _year_printed(text, year):
    """the year is printed in the text: four characters whose digits are the year's; a letter the OCR reads for a digit (S for 5, O for 0, I or l for 1) counts, and one character that is no digit and no such
    letter; a digit that is another digit does not (1862 is not 1863)"""
    ys = str(year)
    for m in re.finditer(r'(?<![0-9A-Za-z])([0-9A-Za-z.]{4})(?![0-9A-Za-z])', text):
        g = m.group(1)
        bad = 0
        for c, d in zip(g, ys):
            if c == d:
                continue
            if c.isdigit():
                bad = 9
                break
            if _OCR_DIGIT.get(c) == d:
                continue
            bad += 1
        if bad <= 1 and sum(1 for c in g if c.isdigit()) >= 2:
            return True
    return False


def _locate(src, text, offset):
    return any(h['start'] == offset for h in src.locate(text))


def _in_scope(src, offset, start, rid, limit):
    """the item lies in the report of the quote (Official Records, state volumes) or, in a plain-text volume, within `limit` characters of the quote"""
    if src.kind in ('or27', 'statevol'):
        r2 = src.record_at(offset)[0]
        return r2 is not None and r2 == rid
    return abs(offset - start) <= limit


def basis_items(o):
    b = o.get('as_of_basis')
    return b if isinstance(b, list) else []


def basis_verify(o, src, start, end):
    """(set of verified days, [(code, message)]) for the as_of_basis of one line (src: the held Source of the quote, start/end the located quote)"""
    items = o.get('as_of_basis')
    if items is None:
        return set(), []
    out = []
    if not isinstance(items, list) or not items or src is None or start is None:
        return set(), [('AS_OF_BASIS', 'as_of_basis is a non-empty list of {"day", "offset", "text"} items')]
    rid = src.record_at(start)[0]
    printed_days = {it.get('day') for it in items if isinstance(it, dict) and it.get('how', 'printed') == 'printed'}
    used = set()
    a = RU.parse_asof(o.get('as_of'))
    wanted = set()
    if a:
        wanted |= {a[0].isoformat(), a[1].isoformat()}
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    ch = v.get('change') if isinstance(v.get('change'), dict) else {}
    if isinstance(ch.get('date'), str):
        wanted.add(ch['date'][:10])
    verified = {}
    if o.get('tier') == 'documented' and any(isinstance(it, dict) and it.get('how') == 'reckoned' for it in items):
        out.append(('AS_OF_BASIS', 'a documented line cannot rest on a reckoned day: the line is tier inferred'))
    for n, it in enumerate(items):
        tag = 'as_of_basis[%d]' % n
        if not isinstance(it, dict) or not set(it) <= BASIS_KEYS or not {'day', 'offset', 'text'} <= set(it):
            out.append(('AS_OF_BASIS', '%s is {"day", "offset", "text"} (optional "how", "context", "from", "days")' % tag))
            continue
        day = _iso(it['day'])
        how = it.get('how', 'printed')
        if day is None or how not in ('printed', 'reckoned', 'window') or not isinstance(it['offset'], int) or not isinstance(it['text'], str) or not 6 <= len(it['text']) <= 300:
            out.append(('AS_OF_BASIS', '%s: day is an ISO date, how is printed or reckoned, offset an integer, text 6 to 300 characters' % tag))
            continue
        if not _locate(src, it['text'], it['offset']):
            out.append(('AS_OF_BASIS', '%s: the text is not in the source at offset %d (copy it exactly; the OCR errors stay)' % (tag, it['offset'])))
            continue
        if not _in_scope(src, it['offset'], start, rid, PLAIN_LIMIT):
            out.append(('AS_OF_BASIS', '%s: the text lies %s (a plain-text volume is not one report: the basis must stand within %d characters of the quote; in the Official Records and the state volumes inside the report of the quote)' %
                        (tag, 'in another report' if src.kind in ('or27', 'statevol') else '%d characters from the quote' % abs(it['offset'] - start), PLAIN_LIMIT)))
            continue
        text = re.sub(r'(?i)\b(%s)\.?\s+[Il](?=\s*,?\s*\w{0,2}\s*18\d\d)' % '|'.join(MONTHS[1:]), r'\1 1', ' '.join(it['text'].split()))
        if how == 'printed':
            pts = RU.day_mentions(text)[0]
            full = (day.month, day.day) in pts
            bare = (None, day.day) in pts
            ctx = it.get('context')
            ytext = text
            if not full and not bare:
                out.append(('AS_OF_BASIS', '%s: the text prints no day %d of any month (the day of the item is %s)' % (tag, day.day, day.isoformat())))
                continue
            need_ctx = not full or not _year_printed(text, day.year)          # a bare day needs the month, a day without its year needs the year: a passage of the same report that prints it, before the day
            if ctx is not None or need_ctx:
                if not (isinstance(ctx, dict) and set(ctx) == {'offset', 'text'} and isinstance(ctx['offset'], int) and isinstance(ctx['text'], str)):
                    out.append(('AS_OF_BASIS', '%s: %s needs a "context" {"offset", "text"} of the same report that prints it' % (tag, 'a bare day ("the %d") needs the month' % day.day if not full else 'the year %d is not in the text; it' % day.year)))
                    continue
                if not _locate(src, ctx['text'], ctx['offset']) or not _in_scope(src, ctx['offset'], start, rid, CONTEXT_LIMIT):
                    out.append(('AS_OF_BASIS', '%s: the context text is not in the source at offset %d inside the report (or within %d characters of the quote)' % (tag, ctx['offset'], CONTEXT_LIMIT)))
                    continue
                if not full and ctx['offset'] > it['offset']:
                    out.append(('AS_OF_BASIS', '%s: the context (month) must be printed before the bare day' % tag))
                    continue
                if not full and not _MONTH_RE[day.month].search(ctx['text']):
                    out.append(('AS_OF_BASIS', '%s: the context prints no %s' % (tag, MONTHS[day.month])))
                    continue
                ytext = text + ' ' + ctx['text']
            if not _year_printed(ytext, day.year):
                out.append(('AS_OF_BASIS', '%s: the year %d is printed neither in the text nor in the context' % (tag, day.year)))
                continue
            verified[day] = tag
        elif how == 'window':
            nxt = day + _dt.timedelta(days=1)
            edge = day.day == 1 or nxt.day == 1
            ctx = it.get('context')
            if not edge:
                out.append(('AS_OF_BASIS', '%s: a window day is the first or the last day of a month' % tag))
                continue
            if o.get('tier') == 'documented':
                out.append(('AS_OF_BASIS', '%s: a documented line cannot rest on a window: the line is tier inferred' % tag))
                continue
            ytext = text + (' ' + ctx['text'] if isinstance(ctx, dict) and isinstance(ctx.get('text'), str) else '')
            if not _MONTH_RE[day.month].search(text) or not _year_printed(ytext, day.year):
                out.append(('AS_OF_BASIS', '%s: a window text prints the month (%s) and the year %d' % (tag, MONTHS[day.month], day.year)))
                continue
            if (day.month, day.day) in RU.day_mentions(text)[0] or any(m == day.month for m, _d in RU.day_mentions(text)[0] if m is not None):
                out.append(('AS_OF_BASIS', '%s: the text prints a day of %s: it is a printed day, not a window' % (tag, MONTHS[day.month])))
                continue
            verified[day] = tag + ' (window)'
        else:
            frm, dd = _iso(it.get('from')), it.get('days')
            if frm is None or not isinstance(dd, int) or frm + _dt.timedelta(days=dd) != day:
                out.append(('AS_OF_BASIS', '%s: a reckoned day is "from" (an ISO date) plus "days" (an integer): %s + %s is not %s' % (tag, it.get('from'), dd, day.isoformat())))
                continue
            if it.get('from') not in printed_days:
                out.append(('AS_OF_BASIS', '%s: "from" %s is not the day of a printed item of the list' % (tag, it.get('from'))))
                continue
            used.add(frm.isoformat())
            verified[day] = tag + ' (reckoned)'
    for n, it in enumerate(items):
        if isinstance(it, dict) and _iso(it.get('day')) and it['day'] not in wanted and it['day'] not in used:
            out.append(('AS_OF_BASIS', 'as_of_basis[%d]: the day %s is no end of as_of, no value.change.date and no "from" of a reckoned item: remove the item' % (n, it['day'])))
    return set(verified), out


def basis_support_text(o, verified_days):
    """the text of the verified items of as_of_basis (and their context), to stand beside the anchors in the day rules"""
    out = []
    for it in basis_items(o):
        if isinstance(it, dict) and _iso(it.get('day')) in verified_days:
            y = _iso(it['day']).year
            for t in [it.get('text', '')] + ([it['context'].get('text', '')] if isinstance(it.get('context'), dict) else []):
                t = ' '.join(str(t).split())
                out.append(re.sub(r'(?<![0-9A-Za-z])[0-9A-Za-z.]{4}(?![0-9A-Za-z])', lambda m: str(y) if _year_printed(m.group(0), y) else m.group(0), t))     # an OCR year ('1S61') reads as the year, not as two days
    return ' . '.join(out)
