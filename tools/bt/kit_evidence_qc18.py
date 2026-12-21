"""QC-18 mechanical rule of the kit evidence checker (hooked in kit_evidence_check.py beside the QC-13 to QC-17 rules, under --strict).

QC 17 and QC 18 read 600 lines between them: the sentence 'The quoted passage does not name the unit ...' was false on 14 to 18 per cent of the lines it stood on, and every false one also kept the
line at tier inferred on the strength of it. QC 17's QUOTE_NAMES_UNIT_NUM caught only a regiment's number written beside its state in the quote. The designation the QC readers found is wider:

    QUOTE_NAMES_UNIT_DESIG   the note (or the value note) says the quoted passage does not name the unit, but the quote or an anchor of the line carries the unit's designation:
                             - the regiment's or battery's number beside its state ('48th Mississippi', 'One hundred and forty-third Pennsylvania', 'Forty-se^cond Mississippi', '114th Pemisylvania',
                               'Stississippi' for Mississippi: the numbers are read as digits or spelled ordinals and the state name within OCR distance, with its abbreviations)
                             - the regiment's number as a regiment of a narrative ('the Eleventh regiment', 'the 13th regt.', or a spelled ordinal of twenty-one or more such as 'the Ninetieth')
                             - the commander of a brigade, division, corps or battery in the form that names the command ('Meredith's brigade', 'Brig. Gen. Lysander Cutler', 'Col. Roy Stone',
                               'Knap's battery'; a surname beside a rank of the commander, with one OCR slip allowed; a staff or commander line of that very man is not read this way)
                             - a division with its corps ('Second Division ... First Army Corps')
                             The sentence is deleted and the note says why the line is inferred, if it is. A number that stands without the state of the list it belongs to ('Capt. X, 24th Infantry.' under
                             the heading of a state) and a surname beside the rank of another man ('Major Biddle' for the brigade of Col. Biddle) are not hits.

Measured before it was written into the checker: the lines of the 26 groups that carry the sentence (QC-SWEEP-4-LOG.md, 'QC-18: the unit-named sentence'); precision on the 322 lines of us-1c, every one read
against its source, and on a read sample of the others.
"""
import difflib
import re

import kit_evidence_rules as RU

_NOT_NAMED = re.compile(r"(?:quoted passage|quote|sentence|passage|row|line|label)\s+(?:does not|doesn't|do not|never)\s+(?:name|carry|print|give)\s+the\s+(?:unit|regiment|battery|brigade|command)", re.I)

_NUMW = set(RU._UN) | set(RU._TN) | set(RU._ORD_UN) | set(RU._ORD_TN) | {'hundred', 'hundredth'}
_STATEW = set()
for _s in RU.STATE_ALTS:
    _STATEW.update(_s.split(' '))
_STATEW -= {'new', 'north', 'south', 'west', 'united', 'states', 'island'}
_STATEW |= {'york', 'jersey', 'hampshire', 'carolina', 'island'}
_VOCAB = _NUMW | _STATEW
_BY_FIRST = {}
for _w in _VOCAB:
    _BY_FIRST.setdefault(_w[0], []).append(_w)

_RANK_GEN = r'(?:brig gen|brigadier general|major general|maj gen|lieut gen|general|gen|colonel|col|comdg|commanding)'
_RANK_BAT = r'(?:capt|captain|lieut|lieutenant|lieut col|lieutenant colonel|maj|major|col|colonel)'
_RANKED = ('brigade', 'division', 'battery')
_CMD_WORD = r'(?:brigade|division|corps|command|battery|battalion|regiment|staff|artillery|guns?|section|men|troops|line)'


def _clean(q):
    return re.sub(r"(?<=[A-Za-z])[\^'*\u2019](?=[A-Za-z])", '', q)


def _fix_token(w, extra):
    if w in _VOCAB or w in extra or len(w) < 5 or not w.isalpha():
        return w
    best, br, tie = None, 0.0, False
    cands = list(_BY_FIRST.get(w[0], ())) + [e for e in extra if e[0] == w[0]]
    if len(w) >= 8:
        cands += [c for c in _STATEW if len(c) >= 8 and c[0] != w[0]]          # the OCR also damages the first letter ('Stississippi')
    for cand in cands:
        if abs(len(cand) - len(w)) > 2:
            continue
        r = difflib.SequenceMatcher(None, w, cand).ratio()
        if r > br:
            best, br, tie = cand, r, False
        elif r == br:
            tie = True
    need = 0.8 if best in extra else ((0.8 if len(w) >= 8 else 0.84) if best and best[0] == w[0] else 0.85)
    return best if best and br >= need and not tie else w


def prep(text, extra=()):
    """normal form of a quote or an anchor for the designation tests: OCR slips inside number words, state names and the commander's surname are read as the word; ordinals as digits"""
    t = _clean(text or '').lower().replace('\u2019', "'")
    t = re.sub(r"'s\b|'", '', t)
    t = re.sub(r'[-\u2013\u2014/]', ' ', t)
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    toks = [_fix_token(w, extra) for w in t.split()]
    return RU.nt(' '.join(toks)), ' '.join(toks)


def _unit_number_state(entry):
    """[(number, state words, regex)] of the unit's own search terms ('143rd Pennsylvania' -> 143, pennsylvania)"""
    out = []
    for t in entry.get('search_terms') or []:
        n = RU.nt(t)
        m = re.match(r'^(\d+)(?: (.*))?$', n)
        if m and m.group(2):
            rest = m.group(2)
            alts = [rest] + list(RU.STATE_ALTS.get(rest, ()))
            rx = r'(?<![a-z0-9])%s%s (?:%s)(?![a-z0-9])' % (m.group(1), RU.FILLER, '|'.join(re.escape(a) for a in alts))
            out.append((m.group(1), rest, rx))
    return out


def _surnames(entry):
    out = []
    for t in entry.get('search_terms') or []:
        if t.rstrip().endswith(("'s", '\u2019s')):
            w = RU.nt(t)
            if w and ' ' not in w and len(w) >= 4:
                out.append(w)
    return out


def _states_in(n_text):
    """state names (full, as the plan spells them) that the normalised text carries"""
    found = set()
    for st, alts in RU.STATE_ALTS.items():
        for a in [st] + list(alts):
            if len(a) >= 4 and re.search(r'(?<![a-z0-9])%s(?![a-z0-9])' % re.escape(a), n_text):
                found.add(st)
    return found


def _spelled_values(pt):
    """numbers written out in words in the (OCR-read) token text: a run of number words that ends in an ordinal"""
    vals = set()
    toks = pt.split(' ')
    for i in range(len(toks)):
        if toks[i] in _NUMW:
            j = i
            while j < len(toks) and (toks[j] in _NUMW or toks[j] == 'and'):
                j += 1
                seg = ' '.join(toks[i:j])
                v = RU.ordinals_to_digits(seg)
                if v.strip().isdigit() and toks[j - 1] in (set(RU._ORD_UN) | set(RU._ORD_TN) | {'hundredth'}):
                    vals.add(int(v))
    return vals


def designation_in(entry, o, texts):
    """(kind, matched text) when one of the texts carries the designation of the unit, else None. entry is the unit's entry of groups.json."""
    if not entry:
        return None
    ns = _unit_number_state(entry)
    surn = _surnames(entry)
    level = entry.get('level')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    own = RU.surname(v['name']) if o.get('field') in ('commander', 'officer') and isinstance(v.get('name'), str) else ''
    for text in texts:
        n, pt = prep(text, surn)
        if not n:
            continue
        for number, state, rx in ns:
            m = re.search(rx, n)
            if m:
                return ('number and state', m.group(0))
        if ns and level in ('regiment', 'battalion'):
            number = ns[0][0]
            st = ns[0][1]
            others = _states_in(n) - {st}
            if not others:
                m = re.search(r'(?<![a-z0-9])%s (?:regiment|regt|reg|volunteers?|vols?)(?![a-z])' % number, n)
                if m:
                    return ('regiment number', m.group(0))
                if int(number) >= 21 and int(number) in _spelled_values(pt):
                    return ('spelled number', number)
        for s in surn:
            if s == own or o.get('field') == 'commander':
                continue                                    # a commander line quotes the succession: its generals and colonels are persons named, not the command
            m = re.search(r'(?<![a-z0-9])%s %s(?![a-z0-9])' % (re.escape(s), _CMD_WORD), n)
            if not m and level in ('battery', 'artillery_battalion', 'artillery_group'):
                m = re.search(r'(?<![a-z0-9])%s(?: [a-z0-9]+){0,3} (?:battery|battalion|artillery)(?![a-z0-9])' % re.escape(s), n)
            if not m and level in _RANKED:
                rank = _RANK_GEN if level in ('brigade', 'division') else _RANK_BAT
                m = re.search(r'(?<![a-z0-9])%s(?: [a-z]{1,15}){0,3} %s(?![a-z0-9])' % (rank, re.escape(s)), n)
            if m:
                return ('commander', m.group(0))
        uid = o.get('unit_id') or ''
        m = re.match(r'^(?:us|cs)-(\d+)c-(\d+)d$', uid)
        if m and level == 'division':
            cn, dn = m.group(1), m.group(2)
            if re.search(r'(?<![a-z0-9])%s div(?:ision)?(?![a-z0-9])' % dn, n) and re.search(r'(?<![a-z0-9])%s (?:army )?corps(?![a-z0-9])' % cn, n):
                return ('division and corps', 'division %s, corps %s' % (dn, cn))
    return None


def _note_texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value')
    if isinstance(v, dict) and isinstance(v.get('note'), str):
        out.append(v['note'])
    return out


def unit_designation_findings(o, entry, anchors=None):
    if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str) or entry is None:
        return []
    if not any(_NOT_NAMED.search(t) for t in _note_texts(o)):
        return []
    texts = [o['quote']]
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('quote_mode') == 'image_row' and isinstance(v.get('label_read'), str):
        texts.append(v['label_read'])
    for a in (anchors if anchors is not None else (o.get('anchor') or [])):
        if isinstance(a, dict) and isinstance(a.get('text'), str):
            texts.append(a['text'])
    hit = designation_in(entry, o, texts)
    if not hit:
        return []
    where = 'the quote' if designation_in(entry, o, texts[:1]) else 'an anchor'
    return [('QUOTE_NAMES_UNIT_DESIG', 'the note says the quoted passage does not name the unit, but %s carries its designation (%s: %r): delete the sentence, and say in the note why the line is inferred if it is' % (where, hit[0], hit[1][:60]))]


CODES = ('QUOTE_NAMES_UNIT_DESIG',)


def line_findings(o, entry=None, anchors=None):
    """All QC-18 line rules of one evidence line"""
    if o.get('type') != 'evidence':
        return []
    return unit_designation_findings(o, entry, anchors)
