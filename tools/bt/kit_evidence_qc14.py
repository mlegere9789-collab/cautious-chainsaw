"""QC-14 mechanical rules of the kit evidence checker (hooked in kit_evidence_check.py beside the QC-13 rules).

QC 14 read 300 of the 2,804 change units of the bulk edit b65fdb72 and found 28.3 per cent defective. The classes that a token check can see are rules here:

    NAME_SHAPE          (line rule, ERROR) value.name of a commander or officer line is a printed name: not all lower case ('fraser'), no trailing comma or semicolon ('Chambliss,'), no rank, corps or unit word in
                        it ('Corps. MacConnell')
    NAME_GIVEN_PRINTED  (line rule, ERROR) the quote or an anchor prints a given name or initials beside the surname (OCR spellings count) that value.name leaves out: the printed form is kept ('Heney Baxter'
                        read on the scan is 'Henry Baxter', not 'Baxter')
    ROLE_AIDE_PRINTED   (line rule, ERROR) the quote or an anchor prints 'aide-de-camp' (OCR joins such as 'aidesde-camp' count) for the man of the line: value.role is 'aide'
    TEXT_FRAGMENT       (line rule, ERROR) a free-text member that was cut in the middle of a clause: empty brackets, a space before a comma or semicolon, a doubled full stop, unbalanced brackets or quotation
                        marks, an ending on a connecting word, a start on a pronoun whose noun was cut away
    DAY_SENTENCE_FALSE  (line rule, ERROR) a note sentence that says where a day is printed must be true of the report: 'D is named / printed elsewhere in the same report' needs every D printed in the report
                        (and states the place, not only the template); 'D is the span the statement describes, not a day the report prints near the quotation' needs no D printed within 700 characters
    GAP_NOTE_PROCESS    (gap rule, ERROR) the note of a gap states the sources searched and what they hold; it does not report the state of a search ('remain unread', 'Searched in all held texts', 'on disk')
"""
import os, re, difflib

import kit_evidence_rules as RU

MONTHS = ('', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')
_MON = {m: i for i, m in enumerate(MONTHS) if m}

# ------------------------------------------------------------------------------------------------------------------------------
# NAME_SHAPE
_NAME_BAD_WORDS = {'corps', 'brigade', 'division', 'regiment', 'battery', 'battalion', 'army', 'staff', 'infantry', 'cavalry', 'artillery', 'company', 'headquarters'}
_RANK_WORDS = RU.RANKS - {'the', 'and', 'of'}
_PARTICLES = {'de', 'von', 'van', 'der', 'la', 'du', 'di', 'del', 'y', 'jr', 'sr', 'jr.', 'sr.', 'le', 'mc', 'dos'}


def _person_member(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('type') == 'evidence' and o.get('field') in ('commander', 'officer') and isinstance(v.get('name'), str):
        return v['name']
    return None


def name_shape_findings(o):
    name = _person_member(o)
    if name is None:
        return []
    out = []
    toks = name.split()
    letters = [t for t in toks if re.search(r'[A-Za-z]', t)]
    if letters and all(t == t.lower() for t in letters):
        out.append(('NAME_SHAPE', 'value.name %r is all lower case: a printed name is capitalised (the OCR token was copied in its case-folded form)' % name))
    if re.search(r'[,;:]$', name.strip()):
        out.append(('NAME_SHAPE', 'value.name %r ends in a comma, semicolon or colon: a suffix (jr.) was cut and its punctuation kept; keep the suffix or end the name at the surname' % name))
    bad = [t for t in toks if t.strip('.,').lower() in _NAME_BAD_WORDS or t.strip('.,').lower() in _RANK_WORDS]
    collective = any(t == t.lower() and t.lower() not in _PARTICLES and re.search(r'[a-z]', t) for t in toks) and not all(t == t.lower() for t in letters)      # 'Seven field officers of the brigade': a group, not a man
    if bad and not collective:
        out.append(('NAME_SHAPE', 'value.name %r holds a rank or unit word (%s): the name is the printed name of the man' % (name, ', '.join(bad))))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# NAME_GIVEN_PRINTED
_STOPNAME = _NAME_BAD_WORDS | _RANK_WORDS | {'of', 'to', 'by', 'at', 'on', 'in', 'with', 'from', 'under', 'for', 'was', 'were', 'is', 'are', 'had', 'has', 'his', 'her', 'its', 'their', 'our', 'my', 'this', 'that',
                                             'then', 'when', 'while', 'who', 'which', 'killed', 'wounded', 'captured', 'general', 'gen', 'major', 'maj', 'captain', 'capt', 'colonel', 'col', 'lieutenant', 'lieut',
                                             'sergt', 'sergeant', 'dr', 'surgeon', 'chaplain', 'adjutant', 'quartermaster', 'commanding', 'command', 'acting', 'assistant', 'brig', 'comdg', 'cmdg', 'first', 'second',
                                             'third', 'lt', 'jr', 'sr'}


def _fz(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _words(text):
    return [(m.group(0), m.start()) for m in re.finditer(r"[A-Za-z][A-Za-z'\-]*\.?", text)]


_GIVEN_TAIL = re.compile(r"((?:[A-Z][A-Za-z'\-]{2,}|[A-Z]\.)(?:\s+(?:[A-Z][A-Za-z'\-]{2,}|[A-Z]\.|de|von|van)){0,3})\s+$")


_RANKISH = ('general', 'colonel', 'lieutenant', 'captain', 'major', 'brigadier', 'sergeant', 'surgeon', 'adjutant', 'commanding', 'corporal', 'quartermaster', 'chaplain', 'lieutenants', 'captains', 'majors')


def _is_stop(w):
    parts = [p for p in re.split(r"[\-.]", w.lower()) if p]
    if not parts:
        return True
    for p in parts:
        if p in _STOPNAME or p in ('and', 'lieuts', 'capts', 'gens', 'cols', 'servant', 'troops', 'the', 'soon', 'here', 'then', 'now'):
            continue
        if len(p) >= 5 and any(_fz(p, r) >= 0.8 for r in _RANKISH):
            continue
        return False
    return True


def printed_given_all(name, text):
    """For every place where the text prints the surname of `name`: the given names or initials printed right before it with nothing between (a rank word or a comma stops the reading); a list of lists."""
    toks = [t for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", name) if t.lower() not in ('jr', 'sr')]
    if not toks:
        return []
    sur = toks[-1]
    flat = re.sub(r'[\[\]]', '', ' '.join(text.split()))
    found = []
    for m in re.finditer(r"[A-Za-z][A-Za-z'\-]{2,}", flat):
        if _fz(m.group(0), sur) < (0.84 if len(sur) >= 9 else 0.78 if len(sur) >= 6 else 1.0):
            continue
        pre = flat[max(0, m.start() - 45):m.start()]
        t = _GIVEN_TAIL.search(pre)
        words = []
        if t:
            words = t.group(1).split()
            while words and _is_stop(words[0]):
                words.pop(0)
            words = [w for w in words if not _is_stop(w)]
        found.append(words)
    return found


_CONFUSED = ({'B', 'R'}, {'E', 'R'}, {'I', 'J'}, {'E', 'F'}, {'C', 'G'}, {'O', 'Q'}, {'H', 'N'}, {'I', 'H'}, {'S', 'B'})


def _letters_agree(a, b):
    a, b = a.upper(), b.upper()
    return a == b or any(a in c and b in c for c in _CONFUSED)


def _compatible(printed, have):
    """every printed given word is matched by a word of the value (an initial matches a word that holds it as a capital, OCR spellings and look-alike capitals count)"""
    for p in printed:
        pc = p.strip('.')
        ok = False
        for h in have:
            hc = h.strip('.')
            caps = [c for c in hc if c.isalpha()] or [hc[:1]]
            if len(pc) == 1 or len(hc) == 1:
                ok = ok or any(_letters_agree(pc[:1], c) for c in caps)
            else:
                ok = ok or _fz(pc, hc) >= 0.6 or (pc[:1].lower() == hc[:1].lower() and _fz(pc, hc) >= 0.4)
        if not ok:
            return False
    return True


def given_printed_findings(o, anchors=None):
    name = _person_member(o)
    if name is None or not isinstance(o.get('quote'), str):
        return []
    texts = [o['quote']] + [a.get('text') for a in (anchors or []) if isinstance(a, dict) and isinstance(a.get('text'), str)]
    have = [t for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", name) if t.lower() not in ('jr', 'sr')][:-1]
    occ = []
    for tx in texts:
        occ += printed_given_all(name, tx)
    if not occ or any(_compatible(w, have) for w in occ):
        return []
    miss = max(occ, key=len)
    return [('NAME_GIVEN_PRINTED', 'the text prints %s before the surname of %r but value.name does not keep it: the printed form carries the given names or initials (read an OCR-damaged name on the scan and quote it ocr_corrected)' % (', '.join(repr(m) for m in miss), name))]


# ------------------------------------------------------------------------------------------------------------------------------
# ROLE_AIDE_PRINTED
AIDE_RE = re.compile(r"aid[es]*[\s\-]*(?:de|d['\u2019])?[\s\-]*camp", re.I)
_SENT_BREAK = re.compile(r"[;]|(?<![A-Z])(?<!th)(?<!st)(?<!nd)(?<!rd)(?<!d)\.\s+(?=[A-Z][a-z])")


def aide_findings(o, anchors=None):
    name = _person_member(o)
    if name is None:
        return []
    v = o.get('value')
    if v.get('role') == 'aide':
        return []
    sur = [t for t in re.findall(r"[A-Za-z][A-Za-z'\-]*", name) if t.lower() not in ('jr', 'sr')]
    if not sur:
        return []
    sur = sur[-1]
    texts = [o.get('quote')] + [a.get('text') for a in (anchors or []) if isinstance(a, dict)]
    for tx in texts:
        if not isinstance(tx, str):
            continue
        flat = ' '.join(tx.split())
        for k, (w, p) in enumerate(_words(flat)):
            if len(w.strip('.')) < 3 or _fz(w.strip('.'), sur) < (0.84 if len(sur) >= 9 else 0.78 if len(sur) >= 6 else 1.0):
                continue
            seg = flat[p + len(w): p + len(w) + 150]
            m = AIDE_RE.search(seg)
            if not m:
                continue
            mid = seg[:m.start()]
            if _SENT_BREAK.search(mid):
                continue
            if re.search(r'\b(?:Lieut|Lieuts|Capt|Capts|Col|Cols|Maj|Gen|Surg|Adjt|Lieutenants?|Captains?|Colonels?|Majors?|Generals?|Dr|Surgeons?)\b\.?', mid):
                continue
            return [('ROLE_AIDE_PRINTED', 'the text prints "%s" for %s but value.role is %r: the printed role is aide' % (m.group(0), sur, v.get('role')))]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# TEXT_FRAGMENT
_TEXT_KEYS = ('detail', 'note', 'scope', 'attached', 'statement', 'role', 'text_figure', 'exchange', 'place', 'printed')
_CONNECT_END = re.compile(r"\b(?:the|of|and|to|by|at|a|an|with|from|for|which|but|or)\s*$", re.I)
_PRONOUN_START = re.compile(r"^(?:it|he|she|they)\s", re.I)


def _strings(v, path='value'):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from _strings(x, path + '.' + k)
    elif isinstance(v, list):
        for n, x in enumerate(v):
            yield from _strings(x, '%s[%d]' % (path, n))
    elif isinstance(v, str):
        yield path, v


def _unclosed_bracket(t):
    """an opening bracket, set off by a space or the start, that nothing closes ('(p.'); an OCR label with a stray bracket inside a word ('2(1 Wisconsin') is not a cut"""
    stack = []
    for k, ch in enumerate(t):
        if ch in '([':
            stack.append((ch, k))
        elif ch in ')]' and stack:
            stack.pop()
    return any(k == 0 or t[k - 1].isspace() for _ch, k in stack)


def fragment_findings(o):
    if o.get('type') != 'evidence' or not isinstance(o.get('value'), dict):
        return []
    out = []
    for path, s in _strings(o['value']):
        key = path.split('.')[-1].split('[')[0]
        if key not in _TEXT_KEYS or not s.strip():
            continue
        t = s.strip()
        why = None
        if re.search(r'\(\s*\)|\[\s*\]', t):
            why = 'empty brackets'
        elif re.search(r'\s[,;](?=\s|$)', t):
            why = 'a space before a comma or semicolon (a word was cut out)'
        elif re.search(r'(?<![.\s])\.\.(?!\.)', t):
            why = 'a doubled full stop'
        elif _unclosed_bracket(t):
            why = 'a bracket that is never closed'
        elif t.count('"') % 2 == 1:
            why = 'an odd number of quotation marks'
        elif _CONNECT_END.search(t.rstrip('.;')):
            why = 'it ends on a connecting word'
        elif key in ('detail', 'note') and _PRONOUN_START.match(t):
            why = 'it starts on a pronoun whose noun was cut away'
        if why:
            out.append(('TEXT_FRAGMENT', '%s (%r) is cut in the middle of a clause: %s' % (path, t[:70], why)))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# DAY_SENTENCE_FALSE
_NAMED_RE = re.compile(r"((?:\d{1,2} (?:%s) \d{4})(?: and \d{1,2} (?:%s) \d{4})?) (?:is|are) (?:named elsewhere|printed) in the same report([^.]*)" % ('|'.join(MONTHS[1:]), '|'.join(MONTHS[1:])))
_SPAN_RE = re.compile(r"((?:\d{1,2} (?:%s) \d{4})(?: and \d{1,2} (?:%s) \d{4})?) (?:is|are) the span the statement describes, not a day the report prints near the quotation" % ('|'.join(MONTHS[1:]), '|'.join(MONTHS[1:])))
_DAY_RE = re.compile(r"(\d{1,2}) (%s) (\d{4})" % '|'.join(MONTHS[1:]))
_PLACED_RE = re.compile(r"give no day; ((?:\d{1,2} (?:%s) \d{4})(?: \([^;]*?)?(?: and \d{1,2} (?:%s) \d{4} \(.*?)?) (?:is|are) printed in the same report" % ('|'.join(MONTHS[1:]), '|'.join(MONTHS[1:])))
_PLACED_DAY = re.compile(r"(\d{1,2}) (%s) (\d{4})(?= \()" % '|'.join(MONTHS[1:]))
REPORT_WINDOW_STEP = 140
NEAR = 700
PLAIN_WINDOW = 6000        # QC 15: a plain-text volume is not one report: a day sentence is read against the 6,000 characters either side of the quote


def _printed_between(src, lo, hi, month, day, year=None, blank=None, bare=False):
    """positions in raw[lo:hi] of a mention of day `day` of `month` (month named; a year that differs from `year` in more than one digit rules it out); blank=(a, b): the quotation itself is not read"""
    raw = src.raw
    if blank:
        raw = raw[:blank[0]] + ' ' * (min(blank[1], len(raw)) - blank[0]) + raw[blank[1]:]
    pos = lo
    hits = []
    while pos < hi:
        w = ' '.join(raw[pos:min(hi, pos + 260)].split())
        pts = RU.day_mentions(w)[0]
        if (month, day) in pts or (bare and (None, day) in pts):
            ok = True
            if year:
                for ym in re.finditer(r'(?:%s)\.?\s+%d(?:st|nd|rd|th|d)?\s*,?\s*(\d{4})' % (MONTHS[month], day), w):
                    if sum(1 for a, b in zip(ym.group(1), str(year)) if a != b) > 1:
                        ok = False
            if ok:
                hits.append(pos)
        pos += REPORT_WINDOW_STEP
    return hits


def day_sentence_findings(o, src=None, start=None, end=None):
    n = o.get('note')
    if o.get('type') != 'evidence' or not isinstance(n, str) or src is None or start is None:
        return []
    out = []
    named = _NAMED_RE.search(n)
    placed = _PLACED_RE.search(n)
    span = _SPAN_RE.search(n)
    if not named and not placed and not span and 'named elsewhere in the same report' not in n:
        return []
    rid, st, en = src.record_at(start)
    if st is None or en is None:                              # QC 15: a plain-text volume is not one report: the window is the neighbourhood of the quote
        st = max(0 if st is None else st, start - PLAIN_WINDOW)
        en = min(len(src.raw) if en is None else en, end + PLAIN_WINDOW)
    if placed and not named:
        for m in _PLACED_DAY.finditer(placed.group(0)):
            d, mo, y = int(m.group(1)), _MON[m.group(2)], int(m.group(3))
            hits = _printed_between(src, st, en, mo, d, y, (start, end))
            if not hits:
                out.append(('DAY_SENTENCE_FALSE', 'the note says %s is printed in the same report but no mention of it stands in the report (%s): a month edge or a reckoned day is not a printed day' % (m.group(0), rid)))
    if named:
        if 'outside the quoted sentence' in n and 'named elsewhere' in n:
            out.append(('DAY_SENTENCE_FALSE', 'the note says a day is "named elsewhere in the same report" without saying where: state the printed place (page and words) of each day'))
        for m in _DAY_RE.finditer(named.group(1)):
            d, mo, y = int(m.group(1)), _MON[m.group(2)], int(m.group(3))
            hits = _printed_between(src, st, en, mo, d, y, (start, end))
            if not hits:
                out.append(('DAY_SENTENCE_FALSE', 'the note says %s is printed in the same report but no mention of it stands in the report (%s): a month edge or a reckoned day is not a printed day' % (m.group(0), rid)))
    elif 'named elsewhere in the same report' in n and not named:
        out.append(('DAY_SENTENCE_FALSE', 'the note says a day is "named elsewhere in the same report" without saying where: state the printed place (page and words) of each day'))
    if span:
        for m in _DAY_RE.finditer(span.group(1)):
            d, mo, y = int(m.group(1)), _MON[m.group(2)], int(m.group(3))
            hits = _printed_between(src, max(st, start - NEAR), min(en, end + NEAR), mo, d, y, (start, end), bare=True)         # QC 15: 'the 3d' without a month is a printed day too
            if hits:
                out.append(('DAY_SENTENCE_FALSE', 'the note says %s is not printed near the quotation but the report prints it within %d characters (offset %d): say so, and quote or anchor that sentence' % (m.group(0), NEAR, hits[0])))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# GAP_NOTE_PROCESS
_PROCESS_RE = re.compile(r"remains? unread|\bunread\b|searched in all held texts|\bon disk\b|\bthe local library\b|\bregex\b|\btmp/|\bscript\b|\bgrep\b", re.I)


def gap_findings(o):
    if o.get('type') != 'gap' or not isinstance(o.get('note'), str):
        return []
    m = _PROCESS_RE.search(o['note'])
    if m:
        return [('GAP_NOTE_PROCESS', 'the note of the gap reports the state of a search (%r): state the sources searched and what they hold or lack' % m.group(0))]
    return []


def line_findings(o, entry=None, anchors=None, src=None, start=None, end=None):
    """All QC-14 line rules of one evidence line (hooked in kit_evidence_check.py beside the QC-13 rules)."""
    if o.get('type') != 'evidence':
        return []
    return name_shape_findings(o) + given_printed_findings(o, anchors) + aide_findings(o, anchors) + fragment_findings(o) + day_sentence_findings(o, src, start, end)
