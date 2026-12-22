"""The extraction rules of the infantry fire record (DEC-INFFIRE-1): candidate fire events read from the Official Records vol. 27 report texts by FIXED rules, the same rules for every report.

Read by tools/bt/build_infantry_record.py. Nothing here is a source and nothing is a pick: a candidate is a sentence of a report that holds (a) a fire verb of the lexicon VERBS, (b) a clock of the lexicon
CLOCKS within CLOCK_REACH characters of the verb, (c) a subject that is not the enemy and not artillery, and (d) a day that the report itself fixes (DAY_MARKS: the latest day mark before the sentence).
Every quote is the report's own words, cut from the normalised text (whitespace joined, hyphenated line ends joined, running heads removed: tools/bt/or27_find.py) and found again by verify() in the builder.

Subject rules (who fired):
  P1 a sentence of a REGIMENT's own report with a first-person or regimental subject ("we", "the regiment", "my command", "my men", "my line") fires that regiment (documented: the commander's own report).
  P2 a sentence of a BRIGADE's report that names a regiment of the brigade as the subject fires that regiment (documented: the brigade commander states it of the regiment).
  P3 a sentence of a BRIGADE's report with a brigade subject ("the brigade", "we", "my command") fires the BRIGADE (scope brigade). The layer reads it for a drawn regiment of the brigade that has no window of
     its own as INFERRED, never documented (the report does not say that each regiment fired).
  A DIVISION or CORPS report is read only for sentences that name a regiment as subject (P2 with the commander's own units); a corps or division subject is not read (no regiment is named).
Excluded subjects: the enemy, rebels, "they", "their", artillery, batteries, guns (the gun record holds the batteries), a Union or Confederate regiment other than the author's when the report is a regiment's.
Clocks: a printed clock ("4 p. m.", "10.30 a. m."), a printed hour without meridian ("4 o'clock": the meridian is read from morning/afternoon/evening in the same sentence, else the clock is UNPLACED and no window is built
from it), or a word ("noon", "daylight", "dawn", "daybreak", "sunrise", "sundown", "dark", "night": conventions, tier plausible-procedural, never documented).
Nothing is read across sentences: a clock in the sentence before the verb is not carried over (no time is invented).
"""
import re, bisect, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CLOCK_REACH = 90         # characters between the verb and its clock (inside one sentence, no semicolon between)
MAX_QUOTE = 520

# ------------------------------------------------------------------------------------------------------------------------------ the verb lexicon (class -> regex)
VERBS = [
    ('opened_fire', r"(?:open(?:ed|ing)|commenc(?:ed|ing)|began|begun|beg an|began to|commenced to)\s+(?:a\s+|the\s+|our\s+|their\s+)?(?:(?:heavy|severe|brisk|rapid|steady|sharp|terrific|murderous|destructive|galling|deadly|vigorous|effective|well-directed|volley|musketry|infantry|rifle|general|continuous|incessant|constant|fierce|hot|warm|telling|rapid|spirited)\s+){0,3}(?:fire|firing|upon|on)\b|(?:began|commenced)\s+(?:to\s+)?fir(?:e|ing)\b|(?:began|commenced)\s+the\s+fire\b|opened\s+fire\b|opened\s+on\b|opened\s+upon\b"),
    ('volley', r"fired?\s+(?:a\s+|one\s+|two\s+|several\s+|three\s+|by\s+)?(?:volleys?|by\s+file|by\s+rank|by\s+company|by\s+battalion|by\s+wing)\b|firing\s+by\s+(?:volley|file|rank|company|battalion|wing)s?\b|(?:delivered|poured)\s+(?:in\s+)?(?:a|one|two|three)\s+(?:heavy\s+|effective\s+|destructive\s+|deadly\s+|well-directed\s+|terrible\s+|galling\s+)?volleys?\b"),
    ('engaged', r"(?:became|were|was|become)\s+(?:hotly\s+|warmly\s+|heavily\s+|severely\s+|furiously\s+|desperately\s+|closely\s+|sharply\s+|fiercely\s+|briskly\s+|actively\s+|again\s+|soon\s+|immediately\s+|fully\s+|generally\s+|slightly\s+)?engaged\b|engaged\s+(?:the\s+enemy|with\s+the\s+enemy)\b|(?:went|going|go)\s+into\s+(?:action|the\s+fight|the\s+engagement)\b"),
    ('ceased_fire', r"(?:ceased|cease|ceasing|ceases)\s+(?:our\s+|the\s+)?(?:firing|fire)\b|(?:firing|fire)\s+(?:ceased|ceasing|slackened|died\s+away)\b|(?:ordered|directed|commanded)\s+(?:the\s+men\s+|them\s+|us\s+)?to\s+cease\s+(?:firing|fire)\b|(?:order|command)\s+to\s+cease\s+firing\b|stopped\s+firing\b"),
    ('fixed_bayonets', r"fix(?:ed|ing)?\s+bayonets?\b|bayonets?\s+(?:were\s+)?fixed\b"),
    ('charged', r"(?:made|ordered|led|executed|delivered)\s+(?:a\s+|the\s+|an\s+)?(?:bayonet\s+|desperate\s+|gallant\s+|determined\s+|impetuous\s+|brilliant\s+|furious\s+|vigorous\s+|splendid\s+|successful\s+)?(?:charge|charging)\b|charged\s+(?:the\s+|upon\s+|on\s+|with\s+|across\s+|up\s+|down\s+|into\s+|at\s+|and\s+|forward|bayonets|the\s+enemy|[a-z]+\s+(?:the\s+)?(?:enemy|battery|line|lines|works|wall|hill))|(?:we|regiment|brigade|command|line|men)\s+(?:then\s+|again\s+|at\s+once\s+|immediately\s+|promptly\s+|gallantly\s+)?charged\b"),
    ('ammo_exhausted', r"(?:ammunition|cartridges?|rounds?)\s+(?:was\s+|were\s+|being\s+|had\s+been\s+|had\s+|became\s+|began\s+to\s+(?:give\s+out|fail)|nearly\s+|almost\s+|entirely\s+|all\s+|soon\s+|now\s+)*(?:exhausted|expended|spent|gone|used\s+up|out|failed|giving\s+out|gave\s+out|running\s+short|ran\s+short|ran\s+out|running\s+out)\b|out\s+of\s+(?:ammunition|cartridges)\b|(?:expended|exhausted|used)\s+(?:all|the\s+last|our\s+last|every)\s+(?:of\s+)?(?:their\s+|our\s+|the\s+|my\s+)?(?:ammunition|cartridges|rounds)\b|ran\s+out\s+of\s+(?:ammunition|cartridges)\b"),
    ('continued_fire', r"(?:continued|kept\s+up|maintained|sustained)\s+(?:a\s+|the\s+|our\s+|their\s+)?(?:(?:heavy|severe|brisk|rapid|steady|sharp|terrific|constant|incessant|continuous|galling|deadly|vigorous|effective|musketry|infantry|rifle|warm|hot|desultory|fierce)\s+){0,3}(?:firing|fire)\b|(?:continued|kept)\s+(?:to\s+)?fir(?:e|ing)\b|(?:firing|fire)\s+(?:was\s+)?(?:continued|kept\s+up)\b"),
    ('fell_back', r"(?:fell|falling|fall)\s+back\b|(?:ordered|directed|commanded|compelled|forced|obliged|ordered\s+to)\s+(?:us\s+|me\s+|it\s+|the\s+(?:regiment|brigade|command)\s+)?(?:to\s+)?(?:fall\s+back|retire|retreat|withdraw)\b|(?:retired|withdrew|retreated|(?:was|were|being|been|when|until|till|be)\s+withdrawn|(?:was|were|being|been|when|until|till|be)\s+relieved)\b"),
]
VERB_RES = [(k, re.compile(v, re.I)) for k, v in VERBS]

# ------------------------------------------------------------------------------------------------------------------------------ the clock lexicon
MER = r"(?P<mer>[ap]\s?\.?\s?(?:m|in|rn)\b\.?)"
CLOCK_NUM = re.compile(r"(?<![\d.,])(?P<h>\d{1,2})(?:\s?[.:,]\s?(?P<m>\d{2}))?\s*(?:o.?clock\s*)?" + MER, re.I)
CLOCK_OCLOCK = re.compile(r"(?<![\d.,])(?P<h>\d{1,2})(?:\s?[.:,]\s?(?P<m>\d{2}))?\s*o.?clock\b(?!\s*[ap]\.?\s?m)", re.I)
CLOCK_NOON = re.compile(r"\b(?:noon|12\s*m\.)", re.I)
CLOCK_WORD = [('daylight', re.compile(r"\b(?:at\s+)?(?:daylight|day-break|daybreak|dawn|early\s+dawn|first\s+light)\b", re.I)),
              ('sunrise', re.compile(r"\bsun-?rise\b", re.I)), ('sundown', re.compile(r"\b(?:sundown|sun-down|sunset|sun-set)\b", re.I)),
              ('dark', re.compile(r"\b(?:until|till|when|at|after|before|near|by)\s+(?:it\s+(?:was|became|grew|got)\s+)?(?:dark|nightfall|night-fall|dusk)\b", re.I)),
              ('night', re.compile(r"\b(?:until|till)\s+(?:late\s+(?:at\s+)?)?night\b", re.I))]
APPROX = re.compile(r"\b(?:about|near|nearly|or\s+about|some\s+time|toward|towards|between|before|after|until|till|almost)\b\s*$", re.I)

STATES = [('ME', 'Maine'), ('NH', 'New Hampshire'), ('VT', 'Vermont'), ('MA', 'Massachusetts'), ('RI', 'Rhode Island'), ('CT', 'Connecticut'), ('NY', 'New York'), ('NJ', 'New Jersey'), ('PA', 'Pennsylvania'),
          ('DE', 'Delaware'), ('MD', 'Maryland'), ('OH', 'Ohio'), ('IN', 'Indiana'), ('MI', 'Michigan'), ('WI', 'Wisconsin'), ('IL', 'Illinois'), ('MN', 'Minnesota'), ('WV', 'West Virginia'), ('VA', 'Virginia'),
          ('NC', 'North Carolina'), ('SC', 'South Carolina'), ('GA', 'Georgia'), ('AL', 'Alabama'), ('MS', 'Mississippi'), ('LA', 'Louisiana'), ('TN', 'Tennessee'), ('FL', 'Florida'), ('TX', 'Texas'), ('AR', 'Arkansas')]


def _fuzzy(word):
    """a state name that tolerates the OCR (a hyphen and a space, v/iv, i for l) between letters"""
    out = []
    for i, c in enumerate(word):
        out.append(re.escape(c) if c != ' ' else r'\s+')
        if c != ' ' and i + 1 < len(word) and word[i + 1] != ' ' and i > 2:
            out.append(r'(?:-\s*)?')
    return ''.join(out)


STATE_RE = re.compile(r"\b(" + '|'.join(_fuzzy(n) for _, n in sorted(STATES, key=lambda s: -len(s[1]))) + r"|U\.\s?S\.)(?=[\s,.)]|$)", re.I)
STATE_CODE = {re.sub(r'[^a-z]', '', n.lower()): c for c, n in STATES}
STATE_CODE['us'] = 'US'

ONES = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14,
        'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17, 'eighteenth': 18, 'nineteenth': 19, 'twentieth': 20, 'thirtieth': 30, 'fortieth': 40, 'fiftieth': 50, 'sixtieth': 60, 'seventieth': 70,
        'eightieth': 80, 'ninetieth': 90, 'hundredth': 100}
TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}


def parse_ordinal(words):
    """['Twenty', 'fourth'] -> 24; ['One', 'hundred', 'and', 'twenty-sixth']; None if not an ordinal"""
    toks = [t for t in re.split(r"[\s-]+", ' '.join(words).lower()) if t]
    n, hund, seen = 0, 0, False
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in ('one', 'two') and i + 1 < len(toks) and toks[i + 1] == 'hundred':
            hund = 100 if t == 'one' else 200; i += 2; seen = True; continue
        if t == 'and' and seen: i += 1; continue
        if t in TENS: n += TENS[t]; i += 1; seen = True; continue
        if t in ONES: n += ONES[t]; i += 1; seen = True; continue
        return None
    return hund + n if seen and hund + n > 0 else None


NUM_REG = re.compile(r"(?P<n>\d{1,3})\s?(?:st|nd|d|rd|th)\b\.?\s+(?P<tail>[A-Za-z][A-Za-z.\- ]{2,40})")


def find_regiments(text):
    """[(start, end, number, state_code)] regiments named in the text: 'Twenty-fourth Michigan', '24th Michigan', '143d Pennsylvania'."""
    out = []
    for m in STATE_RE.finditer(text):
        code = STATE_CODE.get(re.sub(r'[^a-z]', '', m.group(1).lower()))
        if not code: continue
        tail = text[m.end():m.end() + 28]
        if code == 'US' and re.match(r"\s*(?:Cavalry|Artillery|Battery|Colored)", tail, re.I): continue
        if re.match(r"\s*(?:Reserves?|Reserve\s+Corps)", tail, re.I) and code == 'PA': code = 'PA Reserves'
        elif re.match(r"\s*(?:Sharpshooters)", tail, re.I) and code == 'US': code = 'US Sharpshooters'
        elif re.match(r"\s*(?:Battalion|Bat-?\s?talion)", tail, re.I): code += ' Bn'
        pre = text[max(0, m.start() - 60):m.start()]
        mm = re.search(r"(\d{1,3})\s?(?:st|nd|d|rd|th)\.?\s*$", pre)
        if mm:
            out.append((m.start() - len(mm.group(0)), m.end(), int(mm.group(1)), code)); continue
        toks = re.findall(r"[A-Za-z]+(?:\s*-\s*[A-Za-z]+)?", pre)
        for k in range(min(6, len(toks)), 0, -1):
            n = parse_ordinal(toks[-k:])
            if n:
                st = pre.rfind(toks[-k]); out.append((max(0, m.start() - len(pre) + st), m.end(), n, code)); break
    return out


# ------------------------------------------------------------------------------------------------------------------------------ sentences, days, clocks
ABBR = re.compile(r"(?:\b(?:Col|Gen|Lieut|Capt|Maj|Brig|Maj|Gen|Lt|Sergt|Sgt|Corp|Surg|Dr|Mr|St|No|Co|Regt|Div|Brig|Cav|Inf|Art|Rev|Hon|Mrs|Ft|Mt|Va|Pa|Md|Mass|Conn|Penn|Wis|Mich|Ind|Ill|Minn|Del|Fla|Ala|Tenn|Ark|Miss|Tex|Ga|La|S|N|C|U|A|P|M|J|W|E|R|H|D|T|B|F|G|K|L|O|V|X|Z|I|Q|Y)\.|\b[ap]\.\s?m\.?|\b[ap]\.?\s?in\.?|\b\d{1,2}\.\d{2})\s*$")


SENT_STARTERS = {'We', 'I', 'The', 'At', 'On', 'He', 'In', 'It', 'Our', 'My', 'Then', 'After', 'About', 'Soon', 'There', 'This', 'That', 'Here', 'Immediately', 'Early', 'Late', 'During', 'By', 'From', 'Next', 'When', 'While', 'Shortly', 'Toward', 'Towards', 'Until', 'Orders', 'Having'}


def sentences(t):
    """[(start, end)] of the sentences of t (a normalised report text)."""
    out, s = [], 0
    for m in re.finditer(r"[.!?:]\s+(?=[\"'(]?[A-Z])", t):
        pre = t[s:m.end()].rstrip()
        if m.group(0)[0] == '.' and ABBR.search(t[max(s, m.start() - 12):m.start() + 1]):
            nxt = re.match(r"\s*([A-Z][a-z]+)", t[m.end() - 1:m.end() + 12])
            if not (re.search(r"[ap]\.?\s?(?:m|in)\.$", t[max(s, m.start() - 8):m.start() + 1]) and nxt and nxt.group(1) in SENT_STARTERS): continue
        out.append((s, m.start() + 1)); s = m.end()
    if s < len(t): out.append((s, len(t)))
    return out


DAY_WORDS = {'1': 1, '2': 2, '3': 3, '4': 4}
DAY_MARKS = [
    re.compile(r"\bJuly\s+(?P<d>\d{1,2})\b", re.I),
    re.compile(r"\b(?:morning|afternoon|evening|night|day|forenoon|noon|daybreak|dawn)\s+of\s+(?:the\s+)?(?P<d>\d{1,2})\s?(?:st|nd|d|rd|th)\b(?!\s+(?:Brigade|Division|Corps|Regiment|Battery|Army|Michigan|Massachusetts|Pennsylvania|New|Maine|Wisconsin|Indiana|Ohio|Vermont|Connecticut|Maryland|Georgia|Alabama|Mississippi|Virginia|North|South|Louisiana|Texas|Florida|Tennessee|Arkansas|Delaware|Rhode|Illinois|Minnesota|U\.))", re.I),
    re.compile(r"\b(?:on|of|until|till|by|since|during)\s+the\s+(?P<d>[1-4])\s?(?:st|nd|d|rd|th)\s+(?:instant|inst\b|of\s+July)", re.I),
    re.compile(r"\b(?:the|on\s+the)\s+(?P<d>[1-4])\s?(?:st|nd|d|rd|th)\s+(?:instant|inst\b)", re.I),
    re.compile(r"\b(?:on|of|until|till|by|since|during|upon)\s+the\s+(?P<d>[1-4])\s?(?:st|nd|d|rd|th)\b(?!\s+(?:[A-Z]|corps|brigade|division|regiment|battery))", re.I),
    re.compile(r"\b(?:the|on\s+the)\s+(?P<d>[1-4])\s?(?:st|nd|d|rd|th)\s*(?:\]|\)|,\s)", re.I),
]
NEXT_DAY = re.compile(r"\b(?:next|following)\s+(?:morning|day)\b|\bnext\s+day\b|\bearly\s+(?:on\s+)?(?:the\s+)?morning\s+(?:of\s+the\s+)?(?:2d|3d|second|third)\b", re.I)


def day_marks(sent):
    """[(pos, day)] the explicit July day marks inside the sentence"""
    out = []
    for rx in DAY_MARKS:
        for m in rx.finditer(sent):
            d = int(m.group('d'))
            if 1 <= d <= 4: out.append((m.start(), d))
    return sorted(out)


def clock_minutes(h, mi, mer):
    h = int(h); mi = int(mi) if mi else 0
    if h > 12 or mi > 59: return None
    m = mer.lower().replace(' ', '').replace('.', '')
    if m.startswith('a'): return (0 if h == 12 else h) * 60 + mi
    if m.startswith('p'): return (12 if h == 12 else h + 12) * 60 + mi
    return None


def clocks_in(sent):
    """[{pos, end, kind, text, min, approx}] the clocks of the sentence. kind: printed (a.m./p.m.), hour (o'clock, meridian read from the sentence or unplaced), noon, word:<name>"""
    out, taken = [], []
    for m in CLOCK_NUM.finditer(sent):
        v = clock_minutes(m.group('h'), m.group('m'), m.group('mer'))
        if v is None: continue
        pre = sent[max(0, m.start() - 22):m.start()]
        out.append({'pos': m.start(), 'end': m.end(), 'kind': 'printed', 'text': m.group(0), 'min': v, 'approx': bool(APPROX.search(pre))}); taken.append((m.start(), m.end()))
    for m in CLOCK_OCLOCK.finditer(sent):
        if any(a <= m.start() < b for a, b in taken): continue
        h = int(m.group('h')); mi = int(m.group('m')) if m.group('m') else 0
        if h > 12 or h < 1: continue
        mer = 'a' if re.search(r"\b(?:morning|forenoon|a\.\s?m)", sent, re.I) and not re.search(r"\b(?:afternoon|evening|p\.\s?m)", sent, re.I) else ('p' if re.search(r"\b(?:afternoon|evening)\b", sent, re.I) and not re.search(r"\bmorning\b", sent, re.I) else None)
        v = clock_minutes(h, mi, mer) if mer else None
        pre = sent[max(0, m.start() - 22):m.start()]
        out.append({'pos': m.start(), 'end': m.end(), 'kind': 'hour', 'text': m.group(0), 'min': v, 'approx': bool(APPROX.search(pre)), 'meridian_from_sentence': bool(mer)})
    for m in CLOCK_NOON.finditer(sent):
        if any(a <= m.start() < b for a, b in taken): continue
        out.append({'pos': m.start(), 'end': m.end(), 'kind': 'noon', 'text': m.group(0), 'min': 720, 'approx': bool(APPROX.search(sent[max(0, m.start() - 22):m.start()]))})
    for name, rx in CLOCK_WORD:
        for m in rx.finditer(sent):
            out.append({'pos': m.start(), 'end': m.end(), 'kind': 'word:' + name, 'text': m.group(0), 'min': None, 'approx': False})
    return sorted(out, key=lambda c: c['pos'])


ENEMY = re.compile(r"\b(?:enemy|rebels?|confederates?|they|their|them|federals?|yankees?|union\s+(?:troops|forces)|artillery|batter(?:y|ies)|guns?|cannon)\b", re.I)
SKIP_WORDS = {'then', 'soon', 'again', 'immediately', 'at', 'once', 'also', 'now', 'finally', 'quickly', 'promptly', 'gallantly', 'hotly', 'warmly', 'heavily', 'severely', 'thereupon', 'here', 'there', 'were', 'was', 'had', 'been',
              'became', 'become', 'being', 'having', 'in', 'turn', 'next', 'afterward', 'afterwards', 'shortly', 'still', 'so', 'thus', 'however', 'already', 'but', 'and', 'only', 'suddenly', 'steadily', 'bravely', 'nobly',
              'fully', 'actively', 'generally', 'later', 'just', 'ever', 'never', 'not'}
SUBJ = [('it', re.compile(r"\bit$", re.I)), ('self', re.compile(r"(?:\bwe|\bI|\bmy\s+(?:command|men|line|skirmishers|battalion|troops)|\bthe\s+command|\bour\s+(?:men|line|skirmishers))$", re.I)),
        ('regiment', re.compile(r"(?:\bmy\s+regiment|\bthe\s+regiment|\bthis\s+regiment|\bthe\s+battalion|\bthe\s+left\s+wing|\bthe\s+right\s+wing)$", re.I)),
        ('brigade', re.compile(r"(?:\bmy\s+brigade|\bthe\s+brigade|\bthis\s+brigade)$", re.I))]
CLAUSE_BREAK = ['; ', ': ', ', which ', ', who ', ' which ', ' while ', ' whilst ', ' as ', ' when ', ' until ', ' till ', ' but ', ' after ', ' before ', ' having ']
STOP_ELIDED = {'at', 'about', 'then', 'soon', 'shortly', 'after', 'and', 'were', 'was', 'being', 'had', 'been', 'the', 'this', 'that', 'night', 'morning', 'afternoon', 'evening', 'nearly', 'until', 'near', 'when', 'by', 'orders', 'order',
               'later', 'again', 'now', 'finally', 'length', 'last', 'which', 'dark', 'nightfall', 'a', 'an', 'in', 'on', 'of', 'to', 'it', 'before', 'toward', 'towards', 'or', 'but', 'day', 'daylight', 'dawn', 'sunrise', 'sundown',
               'early', 'late', 'o', 'clock', 'noon', 'p', 'm', 'only', 'also', 'still', 'so', 'thus', 'however', 'here', 'there', 'next', 'following', 'same', 'july', 'instant', 'inst', 'time', 'moment', 'hour'}


def elided_subject(clause):
    """True where the words before the verb hold no noun of their own (time phrases, auxiliaries, conjunctions): 'At about 4 o'clock were relieved', 'Retired at dark'. The report's own unit is then the subject."""
    t = CLOCK_NUM.sub(' ', clause); t = CLOCK_OCLOCK.sub(' ', t)
    toks = [w for w in re.findall(r"[A-Za-z]+", t.lower()) if w not in STOP_ELIDED and not re.fullmatch(r"\d+(?:st|nd|rd|th|d)?", w)]
    return not toks


def _strip_skip(tail):
    """drop the trailing adverbs and auxiliaries between the subject and the verb"""
    toks = re.findall(r"\S+", tail)
    while toks and re.sub(r"[^a-z]", '', toks[-1].lower()) in SKIP_WORDS: toks.pop()
    return ' '.join(toks)


def subject_of(sent, vpos):
    """what the sentence says fired, read only from the words next to the verb. -> (kind, clause) with kind in self | regiment | brigade | named | elided | enemy | other"""
    left = sent[:vpos]
    k = max((left.rfind(b) for b in CLAUSE_BREAK), default=-1)
    clause = left[k + 1:] if k >= 0 else left
    clause = clause[-150:]
    j = clause.rfind(' and ')
    if j >= 0 and elided_subject(clause[j + 5:]) and k >= -1 and len(left[:k + 1 + j].strip()) > 5:       # "... was formed on the left, and was engaged": the subject is the one of the clause before the "and"
        return subject_of(sent, k + 1 + j)
    tail = _strip_skip(clause.strip().rstrip(','))
    if ENEMY.search(tail[-70:]): return 'enemy', clause
    for kind, rx in SUBJ:
        if rx.search(tail): return kind, clause
    regs = find_regiments(tail[-90:])
    if regs and len(tail[-90:]) - regs[-1][1] <= 3: return 'named', clause
    if elided_subject(clause): return 'elided', clause
    return 'other', clause


def trim_quote(sent, a, b):
    """the quote: from the sentence start (or the clause break before) to the end of the last of the verb and the clock"""
    s = 0
    end = min(len(sent), b)
    if end > MAX_QUOTE:
        k = sent.rfind(', ', 0, a); s = k + 2 if k > 0 else 0
        if end - s > MAX_QUOTE: s = max(0, a - 200)
    q = sent[s:end].strip()
    return q, s


UNTIL = re.compile(r"(?:until|till|to)\s*(?:about\s+|near\s+|nearly\s+)?$", re.I)
NUMW = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'twelve': 12, 'half': 0.5, 'an': 1, 'a': 1}
DURATION = re.compile(r"(?:for|during|lasting|lasted|continued|about|nearly|over)\s+(?:about\s+|nearly\s+|more\s+than\s+|upward\s+of\s+|fully\s+)?(?P<n>\d+|an|a|one|two|three|four|five|six|seven|eight|ten|twelve)(?P<half>\s+and\s+a\s+half)?\s+(?P<u>hours?|minutes?)\b", re.I)
NEXTDAY_CLOCK = re.compile(r"\b(?:next|following)\s+(?:day|morning)\b", re.I)


def duration_after(sent, ve):
    """a printed duration after the verb inside the sentence: minutes, text, or None"""
    m = DURATION.search(sent, ve, min(len(sent), ve + 160))
    if not m: return None
    n = m.group('n').lower(); n = float(n) if n.isdigit() else NUMW.get(n)
    if n is None: return None
    if m.group('half'): n += 0.5
    mins = n * (60 if m.group('u').lower().startswith('h') else 1)
    return {'min': round(mins), 'text': m.group(0), 'pos': m.start(), 'end': m.end()}


ANAPH = re.compile(r"\s*(?:At|By)\s+(?:this|that)\s+(?:time|moment|hour)\b", re.I)


def candidates(text, scope=None):
    """The raw candidates of one report text -> list of dicts. role: 'start' | 'end' | 'mark' (a fire event that is neither: fixed bayonets, charged)."""
    out = []
    day = None; prev = None
    for (s, e) in sentences(text):
        sent = text[s:e]
        marks = day_marks(sent)
        day2 = min(4, day + 1) if (NEXT_DAY.search(sent) and day and not marks) else None
        verbs = []
        for cls, rx in VERB_RES:
            for m in rx.finditer(sent): verbs.append((m.start(), m.end(), cls, m.group(0)))
        if verbs:
            cl = clocks_in(sent)
            for (vs, ve, cls, vtext) in sorted(verbs):
                best = None
                for c in cl:
                    if cls in ('opened_fire', 'volley', 'engaged') and c['kind'] in ('word:dark', 'word:night', 'word:sundown'): continue          # a period word is a bound of an end, never the clock of a start
                    if c['end'] <= vs: d = vs - c['end']; between = sent[c['end']:vs]
                    else: d = c['pos'] - ve; between = sent[ve:c['pos']]
                    if d < 0: d = 0; between = ''
                    if d <= CLOCK_REACH and ';' not in between:
                        pref = 0 if (c['pos'] > ve and UNTIL.search(sent[max(0, c['pos'] - 22):c['pos']]) and cls in ('continued_fire', 'engaged', 'opened_fire', 'volley')) else 1
                        key = (pref if cls == 'continued_fire' else 1, d)
                        if best is None or key < best[2]: best = (d, c, key)
                dm = [d for p, d in marks if p <= vs] or ([marks[0][1]] if marks else [])
                dd = dm[-1] if dm else (day2 or day)
                who, clause = subject_of(sent, vs)
                base = {'verb': cls, 'verb_text': vtext, 'day': dd, 'day_from': 'sentence' if dm else ('previous mark' if day else None), 'subject': who, 'subject_words': clause.strip()[-110:],
                        'regs': find_regiments(clause[-140:]), 'sent_start': s, 'sent_end': e, 'sentence': sent, 'next_day_words': bool(NEXTDAY_CLOCK.search(sent))}
                anaph = False
                if not best and prev and ANAPH.match(sent):
                    best = (0, {**prev['clock'], 'anaphoric': True}); anaph = True
                if best:
                    c = best[1]
                    if cls == 'continued_fire' and not (c['pos'] > ve and UNTIL.search(sent[max(0, c['pos'] - 22):c['pos']])) and not anaph: continue
                    role = {'opened_fire': 'start', 'volley': 'start', 'engaged': 'start', 'ceased_fire': 'end', 'ammo_exhausted': 'end', 'fell_back': 'end', 'continued_fire': 'end'}.get(cls, 'mark')
                    cls2 = cls
                    if role == 'start' and c['pos'] > ve and UNTIL.search(sent[max(0, c['pos'] - 22):c['pos']]):
                        role, cls2 = 'end', 'continued_until'
                    elif role == 'start' and c['pos'] < vs and UNTIL.search(sent[max(0, c['pos'] - 22):c['pos']]):
                        continue                                            # "until 4 p. m. ... engaged": the clock belongs to another verb
                    if anaph:
                        ps, pe = prev['span']; a, b = ps - s, max(ve, 0)                       # the quote runs from the sentence that holds the clock to the verb of this one
                        full = text[ps:e]; quote, qs = full[:min(len(full), MAX_QUOTE)].strip(), ps - s
                        if len(full) > MAX_QUOTE: continue
                        out.append({**base, 'cls': cls2, 'role': role, 'clock': c, 'quote': quote, 'quote_off': ps, 'anaphoric': True})
                    else:
                        a, b = min(vs, c['pos']), max(ve, c['end'])
                        quote, qs = trim_quote(sent, a, b)
                        out.append({**base, 'cls': cls2, 'role': role, 'clock': c, 'quote': quote, 'quote_off': s + qs})
                if cls in ('opened_fire', 'volley', 'engaged'):
                    du = duration_after(sent, ve)
                    if du and best is not None and not (best[1]['pos'] > ve and UNTIL.search(sent[max(0, best[1]['pos'] - 22):best[1]['pos']])):
                        a, b = min(vs, best[1]['pos'], du['pos']), max(ve, best[1]['end'], du['end'])
                        quote, qs = trim_quote(sent, a, b)
                        out.append({**base, 'cls': 'continued_for', 'role': 'dur', 'clock': best[1], 'duration': du, 'quote': quote, 'quote_off': s + qs})
        if marks: day = marks[-1][1]
        elif day2: day = day2
        cl2 = [c for c in clocks_in(sent) if c['kind'] in ('printed', 'noon') or (c['kind'] == 'hour' and c['min'] is not None)]
        prev = {'clock': cl2[-1], 'span': (s, e)} if cl2 else None
    return out
