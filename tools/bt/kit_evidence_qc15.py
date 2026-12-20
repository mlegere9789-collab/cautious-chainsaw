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
    flat = ' '.join((text or '').split())
    out = []
    for m in re.finditer(r"[A-Za-z][A-Za-z'\-]{2,}", flat):
        if _fz(m.group(0), sur) < (0.84 if len(sur) >= 9 else 0.78 if len(sur) >= 6 else 1.0):
            continue
        pre = flat[max(0, m.start() - 40):m.start()]
        words = re.findall(r"[A-Za-z][A-Za-z'\-]*\.?(?=\s|$)", pre)
        import kit_evidence_qc14 as Q14
        out += [w for w in words[-3:] if not Q14._is_stop(w)]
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
    keep = [g for g in givens if any(_compat(p, g) or _compat(g, p) for p in printed)]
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
_STUB_RE = re.compile(r"as_of is [^.:;]{3,80}:\s*((?:(?:\d{1,2}|%s|to|and|the|of|,|\s)+))(?=\.|$)" % _DATE_WORDS, re.I)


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
_PHRASES = (
    (r"\bnever applied\b|\bnot applied\b", 'never applied'),
    (r"\bnot a unit of (?:the|this group's|this) (?:plan|roster)", 'not a unit of the plan'),
    (r"\bunit(?:s)? (?:that )?the plan lacks\b|\bthe plan (?:has no|lacks)\b|\bnot in the plan\b|\bthe plan's\b|\bunit of the plan\b|\bunit for the [^.;]{3,60}(?:plan|roster)\b|\broster has no unit\b|\bto the roster owner\b", 'the plan lacks'),
    (r"\bkit window\b", 'kit window'),
    (r"\b(?:scope|period|as_of|date|day)\s+no longer\b|\bno longer (?:names|says|states|claims|reads|carries)\b", 'no longer'),
    (r"\bthe earlier as_of\b|\bearlier as_of\b|\bthe as_of (?:was|of the earlier)\b|\bearlier (?:reading|version|draft)\b", 'earlier as_of'),
    (r"\b(?:of|in|on) this file\b|\bthis file\b|\bof the file\b", 'of this file'),
    (r"\bthe next lines?\b|\bthe lines? (?:above|below|before|after)\b|\bthe previous line\b|\bthe preceding line\b|\bthe following line\b|\bthe earlier line\b|\bthe later line\b|\bthe other line\b", 'the next line'),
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
        m = LINE_ID.search(t)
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
