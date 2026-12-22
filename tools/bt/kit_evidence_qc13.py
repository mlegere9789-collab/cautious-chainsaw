"""QC-13 mechanical rules of the kit evidence checker (hooked in kit_evidence_check.py).

QC 11, 12 and 13 kept finding the same defect class by reader judgment: a detail, role, name, company, date or footnote fact of a line that comes from a passage the line neither quotes nor anchors.
The rules here make that class (and its three neighbours) mechanical.

    CLAIM_TOKENS_IN_SUPPORT  (line rule, ERROR, waivable with a per-line reason)  every proper noun, personal name (given names and initials beside the surname), rank, company letter, unit
                     designation, number, month, day and quoted phrase that a free-text member of the value asserts (detail, role, name, company, change.detail, note, scope, place, attached, statement,
                     exchange, text_figure and the notes and printed words of the items) occurs in the line's quote or in a declared anchor (normalised: OCR damage, hyphenation, abbreviations, spelled
                     numbers and ordinals, state abbreviations).  The line's own note is NOT a support: a note says where the claim comes from, it is not the passage.  A claim whose passage is
                     elsewhere is anchored (same report), moved to a line of its own that quotes that passage, or dropped.
    QUOTE_NAMES_UNIT         (line rule, ERROR) a quote that is a table footnote or a heading that carries none of the name tokens of the line's unit must carry an anchor that names the unit (the row label)
    ASOF_DAY_IN_SUPPORT      (line rule, ERROR; listed in RU.ADVISORY while the day sentences of the lines in the repair lane's hands are open) the day tokens of as_of (and of value.period / change.date) must occur in the quote or an anchor, or the line is tier inferred and its note states the basis
                     (ASOF_SRC_DAY reads the note's own claims; this reads the as_of itself, and a day taken from a rival table, report or source is such a day)
    GAP_SCOPE_DECLARED       (gap rule, ERROR) a not_found gap states what was run: scope.sources (the source ids searched, 'ALL' only with the index run id), scope.unit_terms (the unit and commander names
                     searched) and scope.field_terms (the words of the field, those of GAP_TERMS_COVER_FIELD); and the recall of the search for the field of the gap (scope.recall and the sentence 'Recall of the search'
                     of the note, as GOVERNANCE/horde/ws-kit/gap-search-recall.json declares it: a gap means 'not found by a search of that recall', not 'absent from the held texts')
    GAP_SEARCH_ALL_SOURCES   (gap rule, ERROR) the gap was re-run over the full-text index of ALL held sources (tools/bt/kit_gap_search.py) and no passage that names the gap's unit and holds a word of the
                     gap's field is left without a recorded disposition; a contradicted gap is not a gap; the recall figure of the field in the scope and the note must be the declared one

Repairs of the rules made while their hits were read against the held text (each a true fact the rule could not see; each has a test in `Followup` of tests/governance/test_kit_evidence_qc13.py):
a spelled compound number ('fifty-three', 'seventyfive', 'one hundred and fifty-first') is a number, an enumeration headed by a rank word ('Lieutenants A, B, and C'; 'Capts. A, Company F; B, Company A') or a rank
in apposition ('John Jones, jr., adjutant') carries the rank, a compound rank is no other rank ('Lieutenant-Colonel' is not 'Colonel'), a damaged 'Commanding' after a signature and a damaged 'Lieut.' before
'Col.' are read, a name in OCR-damaged letters is the name ('Eichard Byrnes', 'Pulf ord'), a compound with one damaged letter is the compound, a unit whose name has only three-letter words (Lee, Pee Dee) and
a battery named in the form of the records ('Pennsylvania Light, Batteries C and F', 'Massachusetts Light, 5th Battery') is named, 'aidesde-camp' is an aide, 'JULY I, 1863' is 1 July, a span that takes the
whole month or year the text names (and names no day of) is carried by the first and the last day of that month or year.
"""
import hashlib, json, os, re, difflib

import kit_evidence_rules as RU
import kit_evidence_lib as K

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------------------------------------------------------------------
# vocabulary
_COMMON = None


def common_words():
    global _COMMON
    if _COMMON is None:
        try:
            with open(os.path.join(HERE, 'kit_common_words.json'), encoding='utf-8') as f:
                _COMMON = set(json.load(f))
        except (OSError, ValueError):
            _COMMON = set()
    return _COMMON


# capitalised words that name no person, place or unit of their own (military terms, the war, the calendar words handled apart)
STOP_PROPER = {
    'brigade', 'brigades', 'division', 'divisions', 'corps', 'regiment', 'regiments', 'regt', 'company', 'companies', 'battery', 'batteries', 'battalion', 'battalions', 'army', 'armies', 'infantry', 'cavalry',
    'artillery', 'volunteers', 'volunteer', 'regulars', 'reserve', 'reserves', 'union', 'confederate', 'confederates', 'federal', 'federals', 'rebel', 'rebels', 'colonel', 'lieutenant', 'major', 'captain',
    'general', 'brigadier', 'sergeant', 'corporal', 'private', 'privates', 'surgeon', 'adjutant', 'chaplain', 'quartermaster', 'col', 'lieut', 'maj', 'capt', 'gen', 'brig', 'comdg', 'cmdg', 'sergt', 'lt',
    'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
    'north', 'south', 'east', 'west', 'northern', 'southern', 'eastern', 'western', 'state', 'states', 'united', 'national', 'guard', 'militia', 'headquarters', 'staff', 'table', 'report', 'reports',
    'return', 'footnote', 'heading', 'list', 'the', 'and', 'of', 'in', 'at', 'on', 'by', 'to', 'from', 'a', 'an', 'as', 'is', 'was', 'its', 'his', 'her', 'their', 'for', 'with', 'not', 'no', 'see', 'also',
    'sic', 'ocr', 'scan', 'page', 'pages', 'ibid', 'note', 'notes', 'printed', 'prints', 'row', 'column', 'columns', 'section', 'volume', 'vol', 'part', 'chapter', 'official', 'records', 'rebellion',
    'sharpshooters', 'zouaves', 'rifles', 'rifle', 'light', 'heavy', 'horse', 'foot', 'engineers', 'engineer', 'signal', 'ambulance', 'provost', 'guards', 'guard', 'pennsylvanians',
    'm', 'jr', 'sr', 'esq', 'dr', 'mr', 'mrs',
}
MONTHS = {'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6, 'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12,
          'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'jun': 6, 'jul': 7, 'aug': 8, 'sept': 9, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}
DAYNAMES = {'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}

# ranks: class -> regex on the lower-case, punctuation-stripped text (word boundaries are added)
RANK_CLASSES = (
    ('ltcol', r'lieut(?:enant)?\.? ?col(?:onel)?|lt\.? ?col(?:onel)?'),
    ('lgen', r'lieut(?:enant)?\.? ?gen(?:eral)?'),
    ('mgen', r'maj(?:or)?\.? ?gen(?:eral)?'),
    ('bgen', r'brig(?:adier)?\.? ?gen(?:eral)?'),
    ('major', r'maj(?:or)?'),
    ('col', r'col(?:onel)?'),
    ('captain', r'capt(?:ain)?'),
    ('lieut', r'lieut(?:enant)?|lt'),
    ('sergeant', r'serg(?:t|eant)?|sgt'),
    ('corporal', r'corporal|corp\.|cpl'),
    ('general', r'gen(?:eral)?'),
    ('surgeon', r'surg(?:eon)?'),
    ('adjutant', r'adj(?:t|utant)?'),
    ('chaplain', r'chaplain'),
    ('quartermaster', r'quartermaster|q\.? ?m'),
)
_RANK_RE = [(c, re.compile(r'(?<![a-z])(?:%s)s?(?![a-z])' % rx, re.I)) for c, rx in RANK_CLASSES]
_GENERAL = {'lgen', 'mgen', 'bgen', 'general'}


def rank_classes(text):
    """The set of rank classes a text names (a 'Lieut. Col.' is a lieutenant colonel, neither a colonel nor a lieutenant)."""
    t = re.sub(r'[,;:()\[\]"]', ' ', text.replace('\u2019', "'")).replace('-', ' ').replace('\u2014', ' ')
    got, taken = set(), []
    for c, rx in _RANK_RE:
        for m in rx.finditer(t):
            if any(m.start() < e and s < m.end() for s, e in taken):
                continue
            taken.append((m.start(), m.end()))
            got.add(c)
    if got & {'lgen', 'mgen', 'bgen'}:
        got.add('general')
    return got


# events a claim can assert in words (the support must carry a word of the same class)
EVENT_CLASSES = (
    ('capture', r'captur|prisoner|surrender|taken', r'captur|prisoner|surrender|taken|fell into the hands|in the hands of the enemy|missing'),
    ('escape', r'escap', r'escap|rejoin|returned to|made his way|got away'),
    ('rejoin', r'rejoin', r'rejoin|returned|came back|resum'),
    ('signature', r'sign(?:s|ed|ing)? (?:the|his|its|a) (?:report|letter)|signed|signs', r'respectfully|obedient|comd?g\.?|commanding|signed'),
    ('aide', r'\baides?\b|aide.de.camp', r'aides?\b|aides?-?de-?camp|a\.? ?d\.? ?c\.?'),
    ('indisposition', r'indispos|sick|\bill\b|illness|exhaust', r'indispos|sick|\bill\b|illness|exhaust|unwell|disabled|incapacitat'),
)
_NONE = re.compile(r'(?!)')


# ------------------------------------------------------------------------------------------------------------------------------
# claim members of a value
_FREE = ('detail', 'role', 'attached', 'statement', 'exchange', 'text_figure', 'note', 'scope', 'company', 'companies')
_ENUM_SCOPE = {'battery', 'section', 'battalion', 'brigade', 'corps', 'other', 'regiment', 'division', 'army', 'company'}
_ENUM_ROLE = {'field', 'staff', 'company', 'aide', 'chief_of_artillery', 'surgeon', 'other'}
LOCATOR = re.compile(r"\b(?:OR27|NY|PA|ME|NJ|MI|VT|MN)[-\w]*R\d{2,4}\b|\bR\d{3}\b|\b[a-z][a-z0-9]*(?:-[a-z0-9]+)*:\d{4}\b|\b(?:pp?|pages?|off(?:set)?s?|leaf|pdf page)\.?\s*~?\d[\d,\-\u2013~ ]*|\bscan(?: page)?\s+\d+|\b\d+\s*dpi\b|\bsource [A-Z0-9-]+\b", re.I)
_QUOTED = re.compile(r'(?<![A-Za-z0-9])"(?=[A-Za-z0-9\[])([^"]{8,}?)(?<=[A-Za-z0-9.,;!?\])])"(?![A-Za-z0-9])|(?<![A-Za-z0-9])\u201c(?=[A-Za-z0-9\[])([^\u201d]{8,}?)\u201d|(?<![A-Za-z0-9\'])\'(?=[A-Z\[])([^\']{12,}?)(?<=[A-Za-z0-9.,;!?\])])\'(?![A-Za-z0-9])')


def claim_members(o):
    """[(path, text, kind)] of the free-text members of the value of a line that assert something about the passage. kind: 'name' (value.name), 'company' (value.company), 'full' (detail, role, change.detail,
    attached, statement, text_figure, companies: names, dates, numbers, ranks, events, company letters, designations and quoted words), 'scope' (names, numbers and quoted words; a scope names its day in words
    that as_of carries) or 'note' (a gloss of the engineer: only the words it puts in quotation marks as the source's own)."""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    f = o.get('field')
    out = []

    def add(path, s, kind):
        if isinstance(s, str) and s.strip():
            out.append((path, s, kind))
    for k, kind in (('detail', 'full'), ('role', 'full'), ('attached', 'full'), ('statement', 'full'), ('text_figure', 'full'), ('company', 'company'), ('companies', 'full'),
                    ('scope', 'scope'), ('note', 'note'), ('exchange', 'note'), ('place', None)):
        s = v.get(k)
        if kind is None:
            continue
        if k == 'scope' and (f == 'guns' or (isinstance(s, str) and s.lower() in _ENUM_SCOPE)):
            continue
        if k == 'role' and f == 'officer' and s in _ENUM_ROLE:
            if s in ('aide', 'surgeon'):
                add('value.role', s, 'full')
            continue
        add('value.' + k, s, kind)
    if f in ('commander', 'officer'):
        add('value.name', v.get('name'), 'name')
    ch = v.get('change')
    if isinstance(ch, dict):
        add('value.change.detail', ch.get('detail'), 'full')
    for lst in ('weapons', 'items', 'pieces'):
        for i, it in enumerate(v.get(lst) or []):
            if isinstance(it, dict):
                add('value.%s[%d].note' % (lst, i), it.get('note'), 'note')
                add('value.%s[%d].printed' % (lst, i), it.get('printed'), 'printed')
                add('value.%s[%d].companies' % (lst, i), it.get('companies'), 'full')
    return out


def _dehyphenate(x):
    """Join a word broken at the end of a line ('Infan- try') but keep a spelled-out compound number ('fifty-three', 'ninety-one'): joined, 'fiftythree' reads as no number at all."""
    def join(m):
        if not re.search(r'\s', m.group(0)) and re.search(r'(?<![A-Za-z])(?:%s)$' % '|'.join(sorted(RU._TN, key=len, reverse=True)), m.string[:m.start()], re.I) and \
                re.match(r'(?:%s)(?![a-z])' % '|'.join(sorted(RU._UN, key=len, reverse=True)), m.string[m.end():], re.I):
            return '-'
        return ''
    return re.sub(r'(?<=[A-Za-z])-\s*(?=[a-z])', join, x)


def _split_tens(x):
    """'seventyfive' (a quote that joins 'seventy-\\nfive' across a line break) read as 'seventy-five'."""
    tens = '|'.join(sorted(RU._TN, key=len, reverse=True))
    units = '|'.join(sorted(RU._UN, key=len, reverse=True))
    return re.sub(r'(?<![A-Za-z])(%s)(%s)(?![a-z])' % (tens, units), r'\1-\2', x, flags=re.I)


# ------------------------------------------------------------------------------------------------------------------------------
# support
class Support:
    """The text the line itself offers for a claim: the quote and the declared anchors (the text around them is not a support)."""

    def __init__(self, o, anchors, entry=None):
        q = o.get('quote') if isinstance(o.get('quote'), str) else ''
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if o.get('quote_mode') == 'image_row' and isinstance(v.get('label_read'), str):
            q += ' ' + v['label_read']
        self.parts = [_dehyphenate(x) for x in [q] + [a['text'] for a in (anchors or []) if isinstance(a, dict) and isinstance(a.get('text'), str)]]
        self.raw = ' '.join(self.parts)
        self.n_hyph = RU.nt(' '.join([q] + [a['text'] for a in (anchors or []) if isinstance(a, dict) and isinstance(a.get('text'), str)]))      # the text as printed, compounds with their hyphen ('two-fifth')
        self.n = RU.nt(self.raw)
        self.tokens = set(self.n.split(' '))
        self.compact = self.n.replace(' ', '')
        self.low = self.raw.lower().replace('\u2019', "'")
        self.nums = {int(x) for x in re.findall(r'(?<![A-Za-z])\d+', self.n)} | set(K.numbers_in_text(self.raw)) | set(K.numbers_in_text(_split_tens(self.raw)))
        self.nums |= {int(x.replace(',', '')) for x in re.findall(r'\d{1,3}(?:,\d{3})+', self.raw)}
        self.nums |= {int(x) for x in re.findall(r'(?<![A-Za-z])\d+', RU.nt(' '.join([q] + [a['text'] for a in (anchors or []) if isinstance(a, dict) and isinstance(a.get('text'), str)])))}      # spelled ordinals of the text as printed ('One hundred and fifty-first' is 151)
        self.ranks = rank_classes(self.raw)
        self.unit_tokens = set()
        self.unit_bigrams = set()
        if entry:
            for t in list(entry.get('search_terms') or []) + [entry.get('name') or '', entry.get('name_printed') or '']:
                tk = RU.nt(t).split(' ')
                self.unit_tokens |= set(tk)
                self.unit_bigrams |= set(zip(tk, tk[1:]))
        self.state_ok = set()
        for st, alts in RU.STATE_ALTS.items():
            if any(re.search(r'(?<![a-z0-9])%s(?![a-z0-9])' % re.escape(a), self.n) for a in alts) or st in self.n:
                self.state_ok |= set(st.split(' '))

    def has_word(self, w):
        w = RU.nt(w)
        if not w:
            return True
        if all(p in self.tokens or p in self.unit_tokens or p in self.state_ok for p in w.split(' ')):
            return True
        return all(RU.has_word(self.n, p) or p in self.unit_tokens for p in w.split(' '))

    def has_phrase(self, text):
        t = RU.nt(text)
        return bool(t) and (t in self.n or t in self.n_hyph or t.replace(' ', '') in self.compact)


# ------------------------------------------------------------------------------------------------------------------------------
# tokens of a claim
_WORD = re.compile(r"[A-Za-z][A-Za-z\u2019']*(?:-[A-Za-z][A-Za-z\u2019']*)*")


def _strip_claim(s):
    s = LOCATOR.sub(' ', s)
    return s


def _sentence_initial(s, i):
    j = i - 1
    while j >= 0 and s[j] in ' \t"\u201c\u2018\'':
        j -= 1
    return j < 0 or s[j] in '.:;!?\n' or (j >= 1 and s[j] == '\u2014')


def proper_tokens(s):
    """Capitalised words of a claim that name a person, place or unit (not an initial, not a military or calendar word, not a sentence-initial common word)."""
    out = []
    common = common_words()
    for m in _WORD.finditer(s):
        w = m.group()
        if not w[0].isupper():
            continue
        base = re.sub(r"[\u2019']s$", '', w)
        parts = [p for p in base.split('-') if p]
        for p in parts:
            pl = p.lower()
            if len(p) <= 1 or pl in STOP_PROPER or pl in MONTHS or pl in DAYNAMES or p.isupper() and len(p) <= 2:
                continue
            if pl in common and (_sentence_initial(s, m.start()) or p is not parts[0] or pl in ('wood', 'stone')):
                continue
            out.append(p)
    return list(dict.fromkeys(out))


_DETAIL_MARK = re.compile(r'table entries (?:that follow|below) the heading', re.I)
_DATE_EXPR = re.compile(r"\b(?:(?:on|of|in|by|until|since|before|after|from|to)\s+)?(?:the\s+)?(?:\d{1,2}(?:st|nd|rd|th|d)?\s+(?:of\s+)?(?:" + '|'.join(sorted(MONTHS, key=len, reverse=True)) + r")\b\.?|(?:" + '|'.join(sorted(MONTHS, key=len, reverse=True)) + r")\b\.?\s+\d{1,2}(?:st|nd|rd|th|d)?\b)", re.I)


def strip_dates(s):
    return _DATE_EXPR.sub(' ', s)


def month_tokens(s):
    out = []
    for m in re.finditer(r"\b(" + '|'.join(sorted(MONTHS, key=len, reverse=True)) + r")\b\.?(\s+\d{1,2}\b)?", s, re.I):
        w = m.group(1)
        if not w[0].isupper():
            continue                                                   # 'on the march to Gettysburg' is no month
        if w.lower() == 'may' and not (m.group(2) or re.search(r'\d\s*$', s[:m.start()])):
            continue
        if w.lower() in ('mar', 'jan', 'dec', 'sept', 'sep', 'oct', 'nov', 'aug', 'jul', 'jun', 'apr', 'feb') and not m.group(2):
            continue
        out.append(MONTHS[w.lower()])
    return list(dict.fromkeys(out))


def _month_in(sup, mi):
    names = [k for k, v in MONTHS.items() if v == mi]
    return any(re.search(r'(?<![a-z])%s(?![a-z])' % re.escape(n), sup.low) for n in names)


def number_tokens(s):
    """Integers a claim states (digits, comma groups and spelled cardinals of two or more); years 1800 to 1899 and the numbers of a locator are not read."""
    s = _strip_claim(s)
    nums = []
    for m in re.finditer(r'\d{1,3}(?:,\d{3})+|\d+', s):
        v = int(m.group().replace(',', ''))
        a, b = m.start(), m.end()
        if 1800 <= v <= 1899 and ',' not in m.group():
            continue
        if re.match(r'[A-Za-z]', s[b:b + 1] or ' ') and not re.match(r'(?:st|nd|rd|th|d)\b', s[b:b + 3]):
            continue                                                # 3inch, 12pdr, 8th? (ordinal handled) : a measure word glued to digits
        if a > 0 and re.match(r'[A-Za-z]', s[a - 1]):
            continue
        nums.append(v)
    sp = [x for x in K.numbers_in_text(re.sub(r'\d', ' ', s)) if x >= 2]
    return list(dict.fromkeys(nums + sp))


COMPANY_RE = re.compile(r"\b(?:compan(?:y|ies)|co(?:s)?\.?)\s+((?:[A-Z](?:\s*(?:,|and|&|to)\s*)?)+)\b", re.I)


def company_letters(s):
    out = []
    for m in re.finditer(r"\b(?:Company|Companies|Co\.|Cos\.|company|companies)\s+((?:[A-Z]\b(?:\s*(?:,|and|&|to)\s*)?)+)", s):
        out += re.findall(r'\b[A-Z]\b', m.group(1))
    return list(dict.fromkeys(out))


def support_company(sup, letter):
    L = re.escape(letter)
    rx = (r"(?:\bcompan(?:y|ies)|\bcos?\.?)\s+(?:[A-Z]\b\s*(?:,|and|&|to)?\s*)*%s\b|\(\s*%s\s*\)|[,;]\s*%s\s*[,.;)]|\b[A-Z]\s*(?:,|and|&)\s*%s\b|\b%s\s*(?:,|and|&)\s*[A-Z]\b|\bcompany\s*%s\b" % (L, L, L, L, L, L))
    return bool(re.search(rx, sup.raw, re.I if False else 0)) or bool(re.search(r"(?:\bcompan(?:y|ies)|\bcos?\.?)\s+(?:[A-Za-z]\b\s*(?:,|and|&|to)?\s*)*%s\b" % L, sup.raw, re.I))


_DESIG = re.compile(r"\b(\d+)(?:st|nd|rd|th|d)?\s+(corps|division|brigade|company|battery|battalion|regiment)\b")


def designation_tokens(s):
    t = RU.nt(_strip_claim(s))
    return list(dict.fromkeys((int(m.group(1)), m.group(2)) for m in _DESIG.finditer(t) if int(m.group(1)) < 100))


def support_designation(sup, n, w):
    return bool(re.search(r'(?<![a-z0-9])%d (?:\w+ ){0,2}%s\b' % (n, w), sup.n)) or bool(re.search(r'\b%s %d\b' % (w, n), sup.n)) or \
        (w == 'company' and bool(re.search(r'(?<![0-9])%d\b' % n, sup.n)) and False)


def quoted_spans(s):
    out = []
    for m in _QUOTED.finditer(s):
        t = next(g for g in m.groups() if g)
        if len(RU.nt(t).split(' ')) >= 3:
            out.append(t)
    return out


def _phrase_parts(t):
    return [p for p in re.split(r'\s*(?:\.\.\.|\u2026|\[[^\]]*\])\s*', t) if p.strip()]


def _given_letters_in(g, prefix):
    """Every given name or initial of the value stands in the first letters of the damaged run (an initial as its letter, a name within OCR distance): a run that lacks 'J. M.' is not 'J. M. Brockenbrough'."""
    pos = 0
    for t in g:
        if len(t) == 1:
            j = prefix.find(t, pos)
            if j < 0:
                return False
            pos = j + 1
        else:
            best = max((difflib.SequenceMatcher(None, prefix[i:i + len(t)], t).ratio() for i in range(0, max(1, len(prefix) - len(t) + 1))), default=0)
            if best < 0.7:
                return False
    return True


def _ocr_name_ok(name, sup):
    """The name stands in the support in OCR-damaged letters ('Eichard Byrnes', 'Pulf ord', 'Ca.ssidy', 'WiUiamJ. Sewell', 'WM. HAREOW'): the given names and the surname, read as one run of letters, are within
    two or three misprinted letters of the printed run; or the given names stand in the quote right before a surname that an anchor prints in damaged letters ('Samuel W.' ... 'Ceawford')."""
    s = RU.surname(name)
    g = RU.given_tokens(name)
    if not s or not g or len(s) < 4:
        return False
    exp = ''.join(g) + s
    for part in sup.parts:
        c = re.sub(r'[^a-z]', '', part.lower())
        for w in (len(exp) - 1, len(exp), len(exp) + 1):
            for i in range(0, max(0, len(c) - w) + 1):
                seg = c[i:i + w]
                if seg and (difflib.SequenceMatcher(None, seg, exp).ratio() >= 0.86 or (len(seg) == len(exp) >= 6 and sum(1 for a, b in zip(seg, exp) if a != b) <= 1)) and _given_letters_in(g, seg[:len(''.join(g)) + 1]):
                    return True
    gc = ''.join(g)
    if len(gc) >= 3 and any(gc in re.sub(r'[^a-z]', '', p.lower()) for p in sup.parts):
        for part in sup.parts:
            for t in RU.nt(part).split(' '):
                if len(t) >= 6 and len(s) >= 6 and difflib.SequenceMatcher(None, t, s).ratio() >= 0.8:
                    return True
    return False


def name_findings(name, sup):
    """Given names and initials of a value.name that are not printed beside the surname in the quote or an anchor. None when the surname is not in the support at all (VALUE_NAMES reads that)."""
    s = RU.surname(name)
    if not s or not RU.has_word(sup.n, s):
        return None
    g = RU.given_tokens(name)
    if not g:
        return []
    for part in sup.parts:
        k = RU.person_in_anchor(name, part)
        if k in ('full', 'surname'):
            return []
    if _ocr_name_ok(name, sup):
        return []
    # a given name printed in a roster row without being the person's own order (a different man of the surname) is read as not printed
    return g


_RANK_FORMS = {'captain': ('capt', 'captain'), 'lieut': ('lieut', 'lieutenant'), 'col': ('col', 'colonel'), 'major': ('maj', 'major'), 'ltcol': ('lieut col', 'lieutenant colonel'), 'sergeant': ('sergt', 'sergeant'),
               'general': ('gen', 'general'), 'bgen': ('brig gen', 'brigadier general'), 'mgen': ('maj gen', 'major general'), 'surgeon': ('surg', 'surgeon'), 'adjutant': ('adjt', 'adjutant')}


def _fuzzy_rank_before(cls, toks_before):
    """An OCR-damaged rank word ('Capl.', 'Ca))t.', 'Ideut.') among the words right before the name: close to a printed form of the class."""
    for c in cls:
        for form in _RANK_FORMS.get(c, ()):
            fw = form.split(' ')
            for i in range(len(toks_before)):
                seg = toks_before[i:i + len(fw)]
                if len(seg) == len(fw) and all(len(a) >= 3 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.7 for a, b in zip(seg, fw)):
                    return True
    return False


_LIST_ITEM = re.compile(r"^(?:[\s,;&]|\band\b|[\[\]]|\([^()]{0,100}\)|(?:of\s+)?Company\s+[A-Z]\b|[JjSs]r\.?|[A-Z][A-Za-z.'\u2019-]*)*$")
_ANY_RANK = re.compile(r'(?<![A-Za-z])(?:lieut(?:enant)?\.?[ -]*(?:col(?:onel)?s?|gen(?:eral)?s?)\.?|brig(?:adier)?\.?[ -]*gen(?:eral)?s?\.?|maj(?:or)?\.?[ -]*gen(?:eral)?s?\.?|lieut(?:enant)?s?\.?|lt\.?|capt(?:ain)?s?\.?|col(?:onel)?s?\.?|maj(?:or)?s?\.?|brig(?:adier)?\.?|gen(?:eral)?s?\.?|serg(?:t|eant)?s?\.?|sgts?\.?|corporals?|surgeons?|adj(?:t|utant)s?\.?|chaplains?)(?![A-Za-z])', re.I)


def _list_rank_ok(part, surname, cls):
    """The surname stands in an enumeration headed by a rank word ('Lieutenants Wilson, Schlagle, Campbell, ... Patrick, Gisse, and Nash'; 'Capts. J. L. Goddard, Company F; H. W. Pierce, Company A'): the
    text between the last rank word before the name and the name holds only names, initials, company letters, commas, semicolons, 'and' and parentheses, and the rank word is of the claimed class."""
    for m in re.finditer(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(surname), part, re.I):
        before = part[max(0, m.start() - 400):m.start()]
        last = None
        for rm in _ANY_RANK.finditer(before):
            last = rm
        if not last:
            continue
        head = before[last.start():last.end() + 8]
        if not (cls & rank_classes(head)):
            continue
        seg = before[last.end():]
        if _LIST_ITEM.match(seg.strip()) and len(seg) <= 330:
            return True
    return False


def _apposition_rank_ok(part, surname, cls):
    """The rank stands in apposition right after the name ('John Jones, jr., adjutant, reported himself wounded'): surname, optional 'jr.'/'sr.', a comma and the rank word in lower case."""
    for m in re.finditer(r"(?<![A-Za-z])%s(?![A-Za-z])(?:\s*,?\s*(?:jr|sr)\.?)?\s*,\s*([a-z][a-z.]*(?:\s+[a-z][a-z.]*)?)" % re.escape(surname), part, re.I):
        if cls & rank_classes(m.group(1)) and m.group(1)[:1].islower():
            return True
    return False


def _fuzzy_commanding(toks):
    """An OCR-damaged 'Commanding' ('Comtiumding') among the words after a signature's rank."""
    return any(len(t) >= 6 and t[:2] == 'co' and difflib.SequenceMatcher(None, t, 'commanding').ratio() >= 0.72 for t in toks)


def _fix_lieut(text):
    """An OCR-damaged 'Lieut.' right before 'Col.' ('Ideut. Col.', 'lAeut. Col.') read as the printed word; only that pair, so the rank class stays exact."""
    def fix(m):
        w = re.sub(r'[^A-Za-z]', '', m.group(1)).lower()
        if len(w) >= 4 and w != 'lieut' and difflib.SequenceMatcher(None, w, 'lieut').ratio() >= 0.7:
            return 'Lieut. ' + m.group(2)
        return m.group(0)
    return re.sub(r'(?<![A-Za-z])([A-Za-z]{4,6}\.?)\s+(Col(?:onel)?\b)', fix, text)


def rank_findings(rank, name, sup):
    """The rank class of value.rank must be printed in the support (beside the surname when the surname is there)."""
    cls = rank_classes(rank)
    if not cls:
        return []
    s = RU.surname(name) if name else ''
    ok = False
    for part in [_fix_lieut(x) for x in sup.parts]:
        pc = rank_classes(part)
        if not s:
            ok = ok or bool(cls & pc) or (cls & _GENERAL and pc & _GENERAL)
            continue
        toks = RU.nt(part).split(' ')
        for i, t in enumerate(toks):
            if t == s:
                win = ' '.join(toks[max(0, i - 6):i])
                if not (cls & rank_classes(win)) and 'and' in toks[max(0, i - 4):i]:
                    win = ' '.join(toks[max(0, i - 12):i])                  # 'Captains [Craig W.] Wadsworth and [Robert W.] Mitchell': one rank word heads the list
                if cls & rank_classes(win) or (not rank_classes(win) and _fuzzy_rank_before(cls, toks[max(0, i - 4):i])):
                    ok = True
                aft = ' '.join(toks[i + 1:i + 4])                          # a signature prints the rank after the name: 'B. C. McCURRY, Captain, Commanding'
                if cls & rank_classes(aft) and (re.search(r'(?:comd|command)', ' '.join(toks[i + 1:i + 8])) or _fuzzy_commanding(toks[i + 1:i + 8])):
                    ok = True
        if not any(t == s for t in toks):
            ok = ok or (bool(cls & pc))
        elif not ok and s and (_list_rank_ok(part, s, cls) or _apposition_rank_ok(part, s, cls)):
            ok = True
    return [] if ok else sorted(cls)


# ------------------------------------------------------------------------------------------------------------------------------
# the rule
def _compound_number(text, n, sup):
    """A spelled number inside a hyphenated compound ('four-button') whose compound the support prints joined or hyphenated ('fourbutton', 'four-button')."""
    for m in re.finditer(r"\b([A-Za-z]+)-([A-Za-z]+)\b", text):
        w = m.group(1).lower()
        if K.numbers_in_text(w) == {n} and (w + m.group(2).lower()) in sup.compact:
            return True
    return False


_NUMLIKE = set(RU._UN) | set(RU._TN) | set(RU._ORD_UN) | set(RU._ORD_TN) | {'half', 'halves', 'third', 'thirds', 'fourth', 'fourths', 'quarter', 'quarters', 'hundred', 'thousand', 'hundredth', 'fifths', 'tenths'}


def _ocr_compact_in(c, compact):
    """A compound ('color-bearer') printed with one damaged letter ('colorhearer'): a run of the support's letters of the same length that differs in at most one letter."""
    cc = re.sub(r'[^a-z]', '', c.lower())
    if len(cc) < 7:
        return False
    for i in range(0, max(0, len(compact) - len(cc)) + 1):
        seg = compact[i:i + len(cc)]
        if len(seg) == len(cc) and sum(1 for a, b in zip(seg, cc) if a != b) <= 1:
            return True
    return False


def claim_details(o, entry, anchors=None):
    """[{path, text, kind, miss}] of the claims of a line that its support does not carry; miss is a dict of token classes: given (initials or given names), rank (value.rank classes), names, months (numbers 1-12),
    numbers, designation [(n, word)], company [letters], ranks (classes in a free text), events [class], quoted [spans], printed [compounds]."""
    if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str) or o.get('tier') not in ('documented', 'inferred') or o.get('basis') == 'derived':
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    sup = Support(o, anchors, entry)
    own = set(K.value_numbers(o.get('field'), v)) if o.get('field') in K.FIELDS else set()       # the figures of the value itself are read by NUMBERS (and its waiver), not here
    out = []
    for path, s, kind in claim_members(o):
        miss = {}
        if kind == 'name':
            g = name_findings(s, sup)
            if g:
                miss['given'] = g
            rk = rank_findings(v.get('rank') or '', s, sup) if o.get('field') in ('commander', 'officer') and isinstance(v.get('rank'), str) else []
            if rk:
                out.append({'path': 'value.rank', 'text': v['rank'], 'kind': 'rank', 'miss': {'rank': rk}})
        elif kind == 'printed':
            cp = [c for c in re.findall(r"[A-Za-z]{3,}(?:-[A-Za-z]{3,})+", s) if not sup.has_phrase(c) and not all(x.lower() in _NUMLIKE for x in c.split('-')) and any(not sup.has_word(x) for x in c.split('-') if len(x) >= 3)]
            cp = [c for c in cp if not _ocr_compact_in(c, sup.compact)]
            if cp:
                miss['printed'] = cp
        elif kind == 'company':
            ls = [x for x in re.findall(r'[A-Z]', s)] if len(s) <= 12 else company_letters(s)
            ms = [x for x in ls if not support_company(sup, x)]
            if ms:
                miss['company'] = ms
        else:
            text = _strip_claim(s)
            if kind == 'full' and _DETAIL_MARK.search(text):
                continue
            if kind != 'note':
                if kind == 'scope':
                    text = strip_dates(text)
                pn = [p for p in proper_tokens(text) if not sup.has_word(p) and not (kind == 'scope' and p.lower() == 'gettysburg')]
                if pn:
                    miss['names'] = pn
                if kind == 'full':
                    mo = [m for m in month_tokens(text) if not _month_in(sup, m)]
                    if mo:
                        miss['months'] = mo
                nums = [n for n in number_tokens(text) if n not in sup.nums and n not in own and str(n) not in sup.unit_tokens and not _compound_number(text, n, sup)]
                if nums:
                    miss['numbers'] = nums
                if kind == 'full':
                    ds = [(n, w) for n, w in designation_tokens(text) if (str(n), w) not in sup.unit_bigrams and not support_designation(sup, n, w)]
                    if ds:
                        miss['designation'] = ds
                    cl = [x for x in company_letters(text) if not support_company(sup, x)]
                    if cl:
                        miss['company'] = cl
                    rk = [r for r in rank_classes(re.sub(r'\bmajor\b', 'greater', text)) if r not in sup.ranks and not (r == 'general' and sup.ranks & _GENERAL)]
                    if rk:
                        miss['ranks'] = rk
                    ev = [e for e, crx, srx in EVENT_CLASSES if re.search(crx, text, re.I) and not re.search(srx, sup.raw, re.I)]
                    if ev:
                        miss['events'] = ev
            qs = [q for q in quoted_spans(s) if not all(sup.has_phrase(p) for p in _phrase_parts(q))]
            if qs:
                miss['quoted'] = qs
        if miss:
            out.append({'path': path, 'text': s, 'kind': kind, 'miss': miss})
    return out


def _describe(miss):
    parts = []
    for k, v in miss.items():
        if k == 'given':
            parts.append('given name or initial %s not printed beside the surname' % ', '.join(repr(x) for x in v))
        elif k == 'rank':
            parts.append('rank %s not printed in the quote or an anchor' % '/'.join(v))
        elif k == 'names':
            parts.append('name%s %s' % ('s' if len(v) > 1 else '', ', '.join(v[:8])))
        elif k == 'months':
            parts.append('month %s' % ', '.join(max((x for x, y in MONTHS.items() if y == m), key=len).capitalize() for m in v))
        elif k == 'numbers':
            parts.append('number%s %s' % ('s' if len(v) > 1 else '', ', '.join(str(n) for n in v[:8])))
        elif k == 'designation':
            parts.append('designation %s' % ', '.join('%d %s' % d for d in v))
        elif k == 'company':
            parts.append('company %s' % ', '.join(v))
        elif k == 'ranks':
            parts.append('rank %s' % ', '.join(v))
        elif k == 'events':
            parts.extend('event %r' % e for e in v)
        elif k == 'quoted':
            parts.extend('quoted words "%s"' % q[:50] for q in v)
        elif k == 'printed':
            parts.append('printed word%s %s' % ('s' if len(v) > 1 else '', ', '.join(v[:5])))
    return '; '.join(parts)


def claim_findings(o, entry, anchors=None):
    """[(code, message)]: CLAIM_TOKENS_IN_SUPPORT for one evidence line with a quote (the claims of its value that its quote and anchors do not carry)."""
    det = claim_details(o, entry, anchors)
    if not det:
        return []
    bad = ['%s (%s): %s' % (d['path'], d['text'][:70], _describe(d['miss'])) if d['kind'] != 'rank' else 'value.rank %r: %s' % (d['text'], _describe(d['miss'])) for d in det]
    return [('CLAIM_TOKENS_IN_SUPPORT', 'the value asserts what neither the quote nor a declared anchor carries: %s. Quote the passage that holds it on a line of its own, anchor it (same report), or drop the claim' % ' | '.join(bad)[:900])]


# ------------------------------------------------------------------------------------------------------------------------------
# QUOTE_NAMES_UNIT
UNIT_ROW_BASES = (set(RU.TABLE_BASES) | {'casualty_list', 'report_heading'}) - {'derived'}


def _support_text(o, anchors):
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('quote_mode') == 'image_row' and isinstance(v.get('label_read'), str):
        q += ' ' + v['label_read']
    return ' '.join([q] + [a['text'] for a in (anchors or []) if isinstance(a, dict) and isinstance(a.get('text'), str)])


_NOT_NAMED = re.compile(r"(?:quoted passage|quote|sentence|passage|row|line)\s+(?:does not|doesn't|do not|never)\s+name\s+the\s+unit|\bunit\s+is\s+not\s+named\s+(?:by|in)\s+the\s+(?:quote|quoted)", re.I)


def quote_unit_contradiction(o, entry, anchors=None):
    """The note of a line says the quote does not name the unit, while the quote (or an anchor) does: the sentence is false and the tier it justifies is not (QC 13: us-3c-2d:0207, 0209)."""
    if o.get('type') != 'evidence' or entry is None or not isinstance(o.get('note'), str) or not _NOT_NAMED.search(o['note']) or not RU.unit_patterns(entry):
        return []
    if RU.names_unit(entry, o.get('quote') or ''):
        return [('QUOTE_NAMES_UNIT', 'the note says the quoted passage does not name the unit, but the quote names it (%s): delete the sentence, and the tier follows the quote' % (entry.get('name') or entry.get('name_printed')))]
    return []


_GENERIC_TOK = {'the', 'and', 'div', 'brigade', 'division', 'battery', 'battalion', 'corps', 'army', 'artillery', 'cavalry', 'infantry', 'regiment', 'first', 'second', 'third', 'horse', 'reserve', 'light', 'volunteers', 'militia', 'state'}


def _name_token_in(entry, text):
    """Any distinctive name token of the unit (a number of its designation, a word of four letters or more that is no arm or rank word, a state) is in the text (OCR distance allowed).
    A unit whose name has no such token (Lee's battery, the Pee Dee battery) is named by its three-letter words."""
    n = RU.nt(text)
    toks, short = set(), set()
    for t in list(entry.get('search_terms') or []) + [entry.get('name') or '', entry.get('name_printed') or '']:
        for w in RU.nt(t).split(' '):
            if w and w not in _GENERIC_TOK and (w.isdigit() or len(w) >= 4):
                toks.add(w)
            elif w and w not in _GENERIC_TOK and len(w) == 3 and w not in common_words() and w not in STOP_PROPER:
                short.add(w)
    toks = toks or short
    return any((re.search(r'(?<![0-9])%s(?![0-9])' % w, n) if w.isdigit() else RU.has_word(n, w)) for w in toks)


_STATE_BY_CODE = {'pa': 'pennsylvania', 'ny': 'new york', 'ma': 'massachusetts', 'nj': 'new jersey', 'nh': 'new hampshire', 'me': 'maine', 'vt': 'vermont', 'ct': 'connecticut', 'ri': 'rhode island',
                  'mi': 'michigan', 'wi': 'wisconsin', 'mn': 'minnesota', 'in': 'indiana', 'oh': 'ohio', 'il': 'illinois', 'md': 'maryland', 'de': 'delaware', 'wv': 'west virginia',
                  'us': 'united states', 'va': 'virginia'}


def _battery_named(entry, text):
    """A battery of the Official Records' own form: 'Pennsylvania Light Artillery, Battery C' / 'Massachusetts Light, 5th Battery (E)' (state first, then the battery by letter or by number), for a unit
    whose plan name is 'PA C' or '5th MA' (the search terms of such a unit are its captain's name, which a table row or a letter never prints)."""
    if entry.get('level') != 'battery':
        return False
    n = RU.nt(text)
    names = [entry.get('name_printed') or '', entry.get('name') or '']
    for nm in names:
        m = re.match(r'^([A-Z]{2}) ([A-Z])(?: and ([A-Z]))?$', nm.strip())
        if m and m.group(1).lower() in _STATE_BY_CODE:
            st = _STATE_BY_CODE[m.group(1).lower()]
            for letter in [x for x in m.groups()[1:] if x]:
                if re.search(r'(?<![a-z])(?:%s)(?![a-z]).{0,60}?batter(?:y|ies)\W{1,4}(?:[a-z]\W{1,5}(?:and\W{1,3})?)?%s(?![a-z])|batter(?:y|ies)\W{1,4}%s(?![a-z]).{0,60}?(?<![a-z])(?:%s)(?![a-z])' %
                             ('|'.join([st] + list(RU.STATE_ALTS.get(st, ()))), letter.lower(), letter.lower(), '|'.join([st] + list(RU.STATE_ALTS.get(st, ())))), n):
                    return True
        m = re.match(r'^(\d+)(?:st|nd|rd|th|d)? ([A-Z]{2})$', nm.strip())
        if m and m.group(2).lower() in _STATE_BY_CODE:
            st = _STATE_BY_CODE[m.group(2).lower()]
            if re.search(r'(?<![a-z])(?:%s)(?![a-z]).{0,25}?(?<![0-9])%s[a-z]{0,3}\W{1,3}batter(?:y|ies)' % ('|'.join([st] + list(RU.STATE_ALTS.get(st, ()))), m.group(1)), n):
                return True
    return False


def quote_unit_findings(o, entry, anchors=None):
    """QUOTE_NAMES_UNIT: a line whose basis is a table row, a list, a footnote or a heading, whose quote (with its anchors) carries no name token of the unit: the quote is a footnote or a bare entry of the
    table and the row label that names the unit is not on the line. Tier documented is TIER_UNIT's too; tier inferred is not excused by naming the heading in the note."""
    if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str) or o.get('tier') not in ('documented', 'inferred') or o.get('basis') not in UNIT_ROW_BASES or entry is None:
        return []
    if not RU.unit_patterns(entry):
        return []
    text = _support_text(o, anchors)
    if RU.names_unit(entry, text) or _battery_named(entry, text):
        return []
    if o.get('basis') != 'footnote' and not re.match(r'\s*[*\u2020\u2021\u00a7]', o.get('quote') or '') and _name_token_in(entry, text):
        return []                                                                  # a table row with a damaged or partial print of the name still carries a token of it
    return [('QUOTE_NAMES_UNIT', 'the quote (a %s) and the anchors carry no name token of the unit (%s): add an anchor with the row label or heading that names the unit (same report), or quote the row that does' %
             (o.get('basis').replace('_', ' '), entry.get('name') or entry.get('name_printed')))]


# ------------------------------------------------------------------------------------------------------------------------------
# ASOF_DAY_IN_SUPPORT
import datetime
WINDOW = (datetime.date(1863, 7, 1), datetime.date(1863, 7, 3))


def _has_day(pts, d):
    return any((m is None or m == d.month) and dd == d.day for m, dd in pts)


def _boundary_named(d, text, note=False):
    """The first or the last day of a month (1 January and 31 December of a year) is carried by a text that names that month and its year (or that year alone, for the ends of a year) and names no day of
    that month: a line that takes 'the whole month' or 'June to August 1861' prints no day to match, and the ends of the span are the edges of what is printed. In a note (a line that cannot show it in its
    quote) the span must be declared as one: 'the whole month', 'the year 1863 is an inferred window', 'June to August 1861'; a note that names a day of the month ('the move of 11 December 1862') is a note
    about that day."""
    nxt = d + datetime.timedelta(days=1)
    first, last = d.day == 1, nxt.day == 1
    if not (first or last):
        return False
    if not re.search(r'(?<![0-9])%d(?![0-9])' % d.year, text):
        return False
    pts = RU.day_mentions(text)[0]
    months = [d.month] if (d.month, d.day) not in ((1, 1), (12, 31)) else [1, 12]
    if any(m in months for m, _day in pts if m is not None):
        return False
    mon = '|'.join(sorted(MONTHS, key=len, reverse=True))
    if note and not re.search(r'(?i)\b(?:whole|entire|full)\s+(?:month|year)|\b(?:%s)\s+(?:to|through)\s+(?:%s)\b|inferred window|window of|\bthe year\s+%d' % (mon, mon, d.year), text):
        return False
    if (d.month, d.day) in ((1, 1), (12, 31)) and re.search(r'(?i)\b(?:year|whole year|in %d)\b' % d.year, text):
        return True
    names = [k for k, v in MONTHS.items() if v == d.month and len(k) > 3] + [k for k, v in MONTHS.items() if v == d.month and len(k) == 3]
    return any(re.search(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(n), text, re.I) for n in names)


def day_support_findings(o, anchors=None, basis_days=None):
    """ASOF_DAY_IN_SUPPORT: a day of as_of (its ends, or its one day) and the date of value.change.date must stand as a day token (month-aware) in the quote or a declared anchor. A line that cannot show it
    is tier inferred and its note names the day it rests on (the basis). A table row (and an image row) is read only for a single day (the heading that prints the day is anchored); not read: a range as_of of a table (the heading prints the span), and the undated default window 1 to 3 July 1863."""
    if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str) or o.get('tier') not in ('documented', 'inferred') or o.get('basis') == 'derived':
        return []
    a = RU.parse_asof(o.get('as_of'))
    days = {}
    table = o.get('basis') in UNIT_ROW_BASES or o.get('quote_mode') == 'image_row'
    if a and not (a[0] == WINDOW[0] and a[1] == WINDOW[1]) and (not table or a[0] == a[1]):
        for d in (a[0], a[1]):
            days.setdefault(d, 'as_of')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    ch = v.get('change') if isinstance(v.get('change'), dict) else {}
    cd = RU.parse_asof(ch.get('date')) if isinstance(ch.get('date'), str) else None
    if cd and not table:
        days.setdefault(cd[0], 'value.change.date')
    if not days:
        return []
    text = _support_text(o, anchors)
    text = re.sub(r'(?i)\b(%s)\.?\s+[Il](?=\s*,?\s*18\d\d)' % '|'.join(sorted(MONTHS, key=len, reverse=True)), r'\1 1', text)          # 'JULY I, 1863': the OCR reads the figure 1 as a capital I
    pts = RU.day_mentions(text)[0]
    miss = {d: w for d, w in days.items() if not _has_day(pts, d) and not _boundary_named(d, text) and d not in (basis_days or ())}
    if not miss:
        return []
    if o.get('tier') == 'inferred':
        npts = RU.day_mentions(' '.join(x for x in (o.get('note'), o.get('basis_note')) if isinstance(x, str)))[0]
        ntext = ' '.join(x for x in (o.get('note'), o.get('basis_note')) if isinstance(x, str))
        miss = {d: w for d, w in miss.items() if not _has_day(npts, d) and not _boundary_named(d, ntext, note=True)}
        if not miss:
            return []
        return [('ASOF_DAY_IN_SUPPORT', '%s: the day%s %s stand%s in neither the quote nor an anchor, and the note of this inferred line does not name %s as the basis: say in note where the day comes from, or anchor the sentence that dates it' %
                 (', '.join(sorted(set(miss.values()))), 's' if len(miss) > 1 else '', ', '.join(d.isoformat() for d in sorted(miss)), 's' if len(miss) == 1 else '', 'them' if len(miss) > 1 else 'it'))]
    return [('ASOF_DAY_IN_SUPPORT', '%s: the day%s %s stand%s in neither the quote nor an anchor (a day read from the sentence before, the heading or another source is not the quoted passage\'s): anchor the sentence that dates it (same report), '
             'or make the line tier inferred and name the basis of the day in note' % (', '.join(sorted(set(miss.values()))), 's' if len(miss) > 1 else '', ', '.join(d.isoformat() for d in sorted(miss)), 's' if len(miss) == 1 else ''))]


def line_findings(o, entry, anchors=None, basis_days=None):
    """All QC-13 line rules of one evidence line (hooked in kit_evidence_check.py beside kit_evidence_rules.line_findings); basis_days: the days that the as_of_basis of the line proves (kit_evidence_qc15.basis_verify)."""
    return claim_findings(o, entry, anchors) + quote_unit_findings(o, entry, anchors) + quote_unit_contradiction(o, entry, anchors) + day_support_findings(o, anchors, basis_days)


# ------------------------------------------------------------------------------------------------------------------------------
# GAP_SCOPE_DECLARED and GAP_SEARCH_ALL_SOURCES (read the record that tools/bt/kit_gap_search.py writes; the index is never run by the checker)
RECORD_PATH = os.environ.get('KIT_GAP_RECORD') or os.path.join(K.BT, 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz')      # the environment names a scratch copy of the record when an edit is checked before it replaces the file
GAP_VERDICTS = ('not_this_unit', 'not_this_field', 'not_a_statement', 'no_figure', 'other_period', 'lead_only')
SCOPE_KEYS = {'index', 'sources', 'sig', 'unit_terms', 'field_terms', 'passages', 'parent_level', 'precision', 'recall'}
_REC = {}


def load_record(path=None):
    p = os.path.abspath(path or RECORD_PATH)
    st = None
    try:
        st = (os.path.getmtime(p), os.path.getsize(p))
    except OSError:
        return None
    hit = _REC.get(p)
    if hit is None or hit[0] != st:
        try:
            import gzip
            with (gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8')) as f:
                hit = _REC[p] = (st, json.load(f))
        except (OSError, ValueError):
            return None
    return hit[1]


def _gs():
    import kit_gap_search as G          # imported late: it reads groups.json and the lead lists
    return G


def gap_scope_findings(gap):
    """GAP_SCOPE_DECLARED: a not_found gap states what was run (scope: index, sources, sig, unit_terms, field_terms, passages, parent_level)."""
    if gap.get('type') != 'gap' or gap.get('result') != 'not_found':
        return []
    sc = gap.get('scope')
    if not isinstance(sc, dict) or not SCOPE_KEYS >= set(sc) or not {'index', 'sources', 'sig', 'unit_terms', 'field_terms', 'passages'} <= set(sc):
        return [('GAP_SCOPE_DECLARED', 'a not_found gap says what was run: scope {"index": <index id>, "sources": "all held texts (N files)", "sig": ..., "unit_terms": [the names searched], "field_terms": <the regex of the words of the field>, '
                 '"passages": <number of passages of the held sources that name the unit near a word of the field>} (tools/bt/kit_gap_search.py writes it)')]
    G = _gs()
    out = []
    want_f = G.field_regex(gap)
    if sc.get('field_terms') != want_f:
        out.append('scope.field_terms is not the term list of the field of the gap (%s)' % want_f[:80])
    units = G.all_units()
    terms = sorted({t for u in G.gap_units(gap) for t in G.unit_term_list(units.get(u) or {}, units)})
    if not isinstance(sc.get('unit_terms'), list) or sorted(sc['unit_terms']) != terms:
        out.append('scope.unit_terms are not the names of the units of the gap (their search terms and names)')
    if sc.get('sig') != G.gap_sig(gap):
        out.append('scope.sig is not that of the gap as it stands (the units or fields changed since the search was run)')
    return [('GAP_SCOPE_DECLARED', '; '.join(out))] if out else []


def gap_recall_findings(gap):
    """The recall of the search for the field of the gap, as the declared test gives it (tools/bt/kit_gap_recall_check.py): scope.recall and the sentence of the note; a gap means 'not found by a search of this
    recall', not 'absent from the held texts'."""
    import kit_gap_recall_check as RC
    return RC.recall_findings(gap)


def gap_search_findings(gap, record=None, line_ids=()):
    """GAP_SEARCH_ALL_SOURCES: the gap was re-run over the index of all held sources and every passage that names the unit near a word of the field has a disposition that leaves the gap standing. A passage
    still open, a record that is missing or older than the gap, or a verdict outside GAP_VERDICTS is an error: a contradicted gap is not a gap."""
    if gap.get('type') != 'gap' or gap.get('result') != 'not_found' or not isinstance(gap.get('scope'), dict):
        return []
    rec = record if record is not None else load_record()
    if isinstance(gap['scope'].get('precision'), dict):                       # the precision search (tools/bt/kit_gap_search2.py) supersedes the proximity listing of the first index
        import kit_gap_precision as GP
        return GP.precision_findings(gap, rec)
    gid = gap.get('id')
    if not rec or gid not in (rec.get('gaps') or {}):
        return [('GAP_SEARCH_ALL_SOURCES', 'gap-search-record.json holds no search of this gap over the full-text index of all held sources (python3 -I tools/bt/kit_gap_search.py search, then record)')]
    r = rec['gaps'][gid]
    sc = gap['scope']
    out = []
    if r.get('sig') != sc.get('sig'):
        out.append('the record of the search is older than the gap (sig %s against %s)' % (r.get('sig'), sc.get('sig')))
    if (rec.get('index') or {}).get('id') != sc.get('index'):
        out.append('the gap names index %s but the record was made with %s' % (sc.get('index'), (rec.get('index') or {}).get('id')))
    ps = r.get('passages') or []
    total = len(ps) + (r.get('auto') or {}).get('n', 0)
    if sc.get('passages') != total:
        out.append('scope.passages says %s, the record holds %d' % (sc.get('passages'), total))
    openp = [p for p in ps if p.get('verdict') not in GAP_VERDICTS]
    if openp:
        out.append('%d passage%s without a disposition that leaves the gap standing (first: %s: %s)' % (len(openp), 's' if len(openp) > 1 else '', openp[0].get('source', '?')[-50:], (openp[0].get('snippet') or '')[:90]))
    if sc.get('parent_level', 0) != (r.get('parent') or {}).get('n', 0):
        out.append('scope.parent_level (%s) is not the number of passages of the record that name only the brigade or division (%s)' % (sc.get('parent_level'), (r.get('parent') or {}).get('n')))
    return [('GAP_SEARCH_ALL_SOURCES', '; '.join(out))] if out else []
