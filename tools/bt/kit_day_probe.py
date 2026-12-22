"""Population probe for lines whose as_of spans two or more days where a held text of the same unit gives the man's event one day (QC-20; method precedent QC-19, DEC-QC19-LISTDAY; extended in QC-21, DEC-QC21-PROBE).

    python -I tools/bt/kit_day_probe.py [--out PATH] [--group G ...] [--window 600] [--lines FILE] [--fixture FILE] [--units]

Population: every evidence line of a man (field officer or commander) or a casualty-list line (basis casualty_list, a name in the value) whose basis is not a table of organization, whose as_of spans two or more days,
and whose event is a person event (killed, wounded, mortally_wounded, captured, missing, died, assumed_command, relieved: the value's event or its change event). For each line the man's surname is searched in every
text the group holds (the group's declared sources and the sources of sources.json, newspapers excepted). A hit becomes a CANDIDATE when the day it gives lies inside the line's span and leaves at least one day of the
span out, the window holds a word of the line's event (killed, wounded, command, captured ...) and the unit's number, the man's given name or his title stands with the name. The days of a hit come from:

    A  a day word within DAY_NEAR characters of the name: the first / second / third day, July 1st-3d, the 1st-3d of July, 'on the 2d', a spelled-out day ('the third of July', 'July the second'), a weekday
       (Wednesday 1 July, Thursday 2 July, Friday 3 July), and the same words as the OCR damages them ('Jidy 3', 'Jnly 2', 'tlieSd', 'the 3.d instant')                                                  [QC-20, QC-21]
    B  the last day word within WIDE characters BEFORE the name (a history names the day at the head of a paragraph)                                                                                 [QC-20]
    S  the day that the SEQUENCE of day words before the name reaches: 'July 2 ... the next day ... the following day' is read in order, and 'the next day / the following day / the same day / this day's fight'
       is resolved against the day word before it, in the section that holds the name (up to SEQ_BACK characters)                                                                                      [QC-21]
    H  the day of the HEADING of the report that holds the name: 'Report of ... of the engagement of July 1', 'battle of July 2' (a heading that names one day with a word of fight beside it; a dateline
       'July 6, 1863' is not a day of the fight)                                                                                                                                                  [QC-21]
    O  the same heading read over the line's OWN passage (a report headed 'engagement on July 1' and an officer or casualty line that quotes that report)                                              [QC-21]
    U  the day that the UNIT'S OWN lines give: the other lines of the same unit (its brigade, division or regiment reports, its strength and casualty statements) that carry one day inside the span and no other day, and no
       line of the unit that carries a day outside the one (a unit that fought on one day only) -- read as a weak hint, never applied                                                                    [QC-21]
    R  the day of the unit's OWN REPORT (QC-22; QC-23: the unit is matched on the clean title of the OR27 index, toc_text, with the body title, which the OCR damages ('Sioety-eighth'), as the fallback): the held report of the regiment (an OR27 record whose title names the unit's number, cited by the unit's own report lines) is read paragraph by paragraph: a paragraph that
       names a day of July is that day's, and the undated paragraphs after it are the same day's until the next dated one (a closing paragraph of casualties, names or praise is no day's); a candidate where exactly one
       day of the span has five or more words of fight (engaged, fire, charge, attack, skirmish, killed, wounded, loss ...) and another day of the span has a dated paragraph of two or fewer: the report's
       only action is that day, and the list line that names no day takes it (Libby, Tippin, Trepp, Nelson, Craig, Taylor: DEC-QC22-ONEDAYREPORT)                                                     [QC-22]
A text that other lines of the same unit cite (the unit's own history) names the regiment by its number without the state word (QC-23: Ford's history of the 15th Massachusetts prints 'the Fifteenth' and no state).
--units lists the lines of the regiments whose own report dates the only fight to one day (exactly one day with five or more words of fight, no other day with three or more; the relative days 'the next morning' are followed) and whose as_of spans that day and another: the ONEDAYREPORT test over strength, loss, officer and commander lines (QC-23, DEC-QC23-ONEDAYREGT).
The candidates are written to horde/ws-kit/qc21/day-probe.json and READ by a person against the text: the probe proposes, it never edits. Counts: lines scanned, lines with a surname, lines with any hit,
candidate lines, candidates, by tier.

--fixture FILE runs the probe over the pre-fix lines of a regression fixture (tests/governance/fixtures/day_probe_fixture.json: the lines readers found in QC-19, QC-20 and QC-21 as the kit held them before the fix,
with the one day a held text gives) and prints the recall: lines of the fixture with a candidate of the right day / lines of the fixture; the lines the readers named are counted apart.
Offsets are character offsets into the source file decoded as UTF-8 with newline='' (the convention of the kit)."""
import argparse, collections, datetime, difflib, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
EVD = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
OUT = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc21', 'day-probe.json')
FIXTURE = os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'day_probe_fixture.json')
sys.path.insert(0, HERE)

PERSON_EVENTS = {'killed', 'wounded', 'mortally_wounded', 'captured', 'missing', 'died', 'assumed_command', 'relieved'}
SKIP_SOURCES = re.compile(r'^(GBG-COMPILER|ADAMS-SENTINEL|OR-25-1|OR-29-1)')
EVENT_NEAR = 300     # characters either side of the surname within which a word of the event must stand
WIDE = 2500          # tier B: the day word of the section stands within this many characters BEFORE the name (a history names the day at the head of a paragraph)
SEQ_BACK = 6000      # tier S: the day words before the name are read in order over this many characters
HEAD_BACK = 24000    # tier H: the heading of the report stands within this many characters before the name
DAY_NEAR = 600       # characters from the surname within which the nearest day word must stand
SUFFIX = {'jr', 'sr', 'ii', 'iii', 'esq'}

# ---------------------------------------------------------------------------------------------------------------------
# day words
_UNITWORD = r'(?:[A-Z]|Brigade|Division|Corps|Regiment|Cavalry|Infantry|Artillery|Battery)'
_ORD = {'1st': 1, '2d': 2, '2nd': 2, '3d': 3, '3rd': 3, 'first': 1, 'second': 2, 'third': 3}
_NOT_JULY = {'june', 'jane', 'jan', 'john', 'jones', 'joel', 'jim', 'jr', 'jacob', 'james', 'jas', 'joseph', 'jos', 'jno', 'jack', 'jesse', 'jean', 'jenkins', 'jackson', 'jeff', 'jed', 'june.'}
DAY_PATTERNS = [
    (re.compile(r'\b(first|second|third)\s+day', re.I), lambda m: _ORD[m.group(1).lower()]),
    (re.compile(r'\b(?:July|Jul\.)\s*(1|2|3)(?:st|d|nd|rd)?(?![\d])', re.I), lambda m: int(m.group(1))),
    (re.compile(r'\b(1|2|3)(?:st|d|nd|rd)?\s+(?:of\s+)?July\b', re.I), lambda m: int(m.group(1))),
    (re.compile(r'\b(?:on|of|until|since|that|during|by|to|from|about|at|before|after)\s+the\s+(1st|2d|2nd|3d|3rd)\b(?!\s+' + _UNITWORD + ')'), lambda m: _ORD[m.group(1).lower()]),
    # spelled out: 'the third of July', 'July the second', 'the second instant'
    (re.compile(r'\b(?:the\s+)?(first|second|third)\s+of\s+July\b', re.I), lambda m: _ORD[m.group(1).lower()]),
    (re.compile(r'\bJuly\s+the\s+(first|second|third)\b', re.I), lambda m: _ORD[m.group(1).lower()]),
    (re.compile(r'\bthe\s+(first|second|third)\s+(?:instant|inst\.)', re.I), lambda m: _ORD[m.group(1).lower()]),
    # a day of the week (Wednesday 1 July 1863, Thursday 2 July, Friday 3 July)
    (re.compile(r'\b(Wednesday|Thursday|Friday)\b'), lambda m: {'wednesday': 1, 'thursday': 2, 'friday': 3}[m.group(1).lower()]),
    # OCR-damaged ordinals after 'the' ('tlieSd', 'the 3.d instant', 'the 2cl')
    (re.compile(r'\b(?:the|tlie|tbe|tho|ihe)\s*([123])\s*\.?\s*(?:d|st|nd|rd|cl|rl)\b\.?(?=\s+(?:instant|inst\b|of\s+July))'), lambda m: int(m.group(1))),
    (re.compile(r'\b(?:on|of|until|since|that|during)\s+(?:the|tlie|tbe)\s*([123])\s*\.\s*d\b'), lambda m: int(m.group(1))),
    (re.compile(r'\btlie([123])d\b'), lambda m: int(m.group(1))),
]
# a month token that is July once the OCR is allowed its usual damage: 'Jidy 3', 'Jnly 2', 'Juiy 1', 'J uly 3'
_FUZZY = re.compile(r'\b([A-Za-z]{3,6})\.?,?\s*(?:the\s+)?([123])(?:st|d|nd|rd|\.d|th)?(?![\d/,]\s*\d{3,4}\b)(?![\d])')
_FUZZY_SPLIT = re.compile(r'\bJ\s(?:uly|idy|nly|uiy)\s*([123])(?![\d])')
REL_NEXT = re.compile(r'\b(?:the\s+)?(?:next|following)\s+(?:day|morning)\b|\b(?:day|morning)\s+(?:following|after)\b|\bthe\s+day\s+after\b|\bnext\s+(?:day|morning)\b', re.I)
REL_SAME = re.compile(r"\b(?:the\s+same\s+day|this\s+day(?:'s)?\s+(?:fight|battle|action)|the\s+(?:fight|battle|action)\s+of\s+(?:this|that)\s+day)\b", re.I)
HEAD_WORD = re.compile(r'(?:engage|battle|action|fight|operations?|movements?|part\s+taken|part\s+of|affair|skirmish|assault|charge|cannonad)', re.I)
_LIST_TAIL = re.compile(r'(?:\s*(?:,|and|&|to|-)\s*(?:and\s+)?)([123])(?:st|d|nd|rd)?(?![\d])')
HEAD_MARK = re.compile(r'(?:Reports?\s+of\s+|REPORTS?\s+OF\s+|\bNo\.\s*\d{1,3}\.\s*\n?\s*Reports?\b)')


def _is_july(tok):
    """July as the OCR prints it: 'July', 'Jul', 'Jidy', 'Jnly', 'Juiy', 'Juty', 'Jidij' (J, one to three letters, y/v/j at the end); June, Jane, John and the other J-words are not July"""
    t = tok.lower().strip('.')
    if t in ('july', 'jul'):
        return True
    if t in _NOT_JULY or len(t) < 4 or len(t) > 5:
        return False
    return bool(re.fullmatch(r'j[a-z1]{1,3}[yvj]j?', t)) and t not in ('jury', 'jolly', 'jelly', 'jerry', 'jenny')


def day_words(text):
    """[(day_of_july, start, end, kind)] of the day words of a text (kind 'abs', 'rel' for 'next day' (day 1: add one day) or 'same' for 'this day's fight' (day 0))"""
    out = []
    for rx, fn in DAY_PATTERNS:
        for m in rx.finditer(text):
            out.append((fn(m), m.start(), m.end(), 'abs'))
    for m in _FUZZY.finditer(text):
        if _is_july(m.group(1)) and m.group(1).lower() not in ('july', 'jul'):
            out.append((int(m.group(2)), m.start(), m.end(), 'abs'))
    for m in _FUZZY_SPLIT.finditer(text):
        out.append((int(m.group(1)), m.start(), m.end(), 'abs'))
    for m in REL_NEXT.finditer(text):
        out.append((1, m.start(), m.end(), 'rel'))
    for m in REL_SAME.finditer(text):
        out.append((0, m.start(), m.end(), 'same'))
    return sorted(set(out), key=lambda x: (x[1], x[0]))


def sequence_day(text, hit, back=SEQ_BACK):
    """the day the order of the day words before `hit` reaches ('July 2 ... the next day' -> 3), or None"""
    lo = max(0, hit - back)
    cur = None
    for d, s, e, k in day_words(text[lo:hit]):
        if k == 'abs':
            cur = d
        elif k == 'rel' and cur is not None:
            cur = cur + 1
    return cur if cur in (1, 2, 3) else None


def heading_days(text, hit, back=HEAD_BACK):
    """the set of days of July named with a word of fight in the heading of the report before `hit` (a dateline is not a day of the fight), and the offset of the heading, or (set(), None)"""
    lo = max(0, hit - back)
    marks = [m for m in HEAD_MARK.finditer(text[lo:hit])]
    if not marks:
        return set(), None
    m = marks[-1]
    start = lo + m.start()
    head = text[start: start + 700]
    days = set()
    for d, s, e, k in day_words(head):
        if k != 'abs':
            continue
        ctx = head[max(0, s - 90): e + 40]
        if HEAD_WORD.search(ctx) and not re.search(r'(?:July\s*\d{1,2},\s*1863\.?\s*(?:\n|$))', ctx):
            days.add(d)
            for m in _LIST_TAIL.finditer(head[e: e + 40]):          # 'July 2 and 3', 'July 1, 2, and 3', 'the 2d and 3d instant'
                days.add(int(m.group(1)))
    return days, start


def ordinal_words(n):
    ones = ['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth']
    tens = {20: 'twentieth', 30: 'thirtieth', 40: 'fortieth', 50: 'fiftieth', 60: 'sixtieth', 70: 'seventieth', 80: 'eightieth', 90: 'ninetieth'}
    tp = {2: 'twenty', 3: 'thirty', 4: 'forty', 5: 'fifty', 6: 'sixty', 7: 'seventy', 8: 'eighty', 9: 'ninety'}
    if n < 20:
        return ones[n]
    if n < 100:
        return tens[n] if n % 10 == 0 else tp[n // 10] + '-' + ones[n % 10]
    if n < 200:
        return 'one hundred and ' + ordinal_words(n - 100) if n > 100 else 'one hundredth'
    return ''


STATES = {'ny': r'New York|N\.? ?Y\b|Brooklyn|Militia', 'pa': r'Pennsylvania|Penn|\bPa\b', 'me': r'Maine', 'mi': r'Michigan|Mich\b', 'wi': r'Wisconsin|Wis\b', 'in': r'Indiana|Ind\b',
          'oh': r'Ohio', 'vt': r'Vermont|Vt\b', 'nj': r'New Jersey|N\.? ?J\b', 'ma': r'Massachusetts|Mass\b', 'ct': r'Connecticut|Conn\b', 'de': r'Delaware|Del\b', 'nh': r'New Hampshire|N\.? ?H\b',
          'ri': r'Rhode Island|R\.? ?I\b', 'md': r'Maryland|Md\b', 'mn': r'Minnesota|Minn\b', 'fl': r'Florida|Fla\b', 'ga': r'Georgia|Ga\b', 'nc': r'North Carolina|N\.? ?C\b',
          'sc': r'South Carolina|S\.? ?C\b', 'va': r'Virginia|Va\b', 'al': r'Alabama|Ala\b', 'ms': r'Mississippi|Miss\b', 'la': r'Louisiana|La\b', 'tx': r'Texas|Tex\b', 'tn': r'Tennessee|Tenn\b',
          'ar': r'Arkansas|Ark\b', 'us': r'United States|U\. ?S\b|Regulars'}
TITLE = r'(?:Col\.|Colonel|Lieut\.|Lieutenant|Lt\.|Capt\.|Captain|Maj\.|Major|Gen\.|General|Adjt\.|Adjutant|Chaplain|Surg\.|Surgeon|Sergt\.|Sergeant|Lieutenant-Colonel|Lieut\.-Col\.|Lieut\. Col\.)'
EVENT_WORDS = {
    'killed': r'kill|slain|fell|death|died|dead|shot',
    'mortally_wounded': r'mortal|died|death|fell|wound',
    'wounded': r'wound|hit|shot|struck|injur|disabled|fell',
    'captured': r'captur|prison|taken',
    'missing': r'miss|captur|prison',
    'assumed_command': r'command|devolv|assum|succeed|took',
    'relieved': r'relieved|command|superseded',
    'died': r'died|death',
    'temporarily_absent': r'absent|leave|sick',
}


def surname(name):
    w = [x for x in re.sub(r"[^A-Za-z'\-\. ]", ' ', name or '').split() if x.strip('.').lower() not in SUFFIX]
    return w[-1].strip('.') if w else ''


_OCR = {'l': '[lI1i]', 'I': '[Il1]', 'i': '[iI1lj]', 'u': '[uUn]', 'n': '[nu]', 'o': '[oe0]', 'e': '[ec]', 'c': '[ce]', 'h': '[hb]', 'b': '[bh]', 'U': '[UuIl]'}


def surname_rx(sn):
    """the surname as the OCR may print it: letters of one confusion class stand for each other (Muller -> MuUer, Cummins -> Gummins is not tried), for surnames of six letters or more; shorter names match as printed"""
    if len(sn) < 6:
        return re.escape(sn)
    return ''.join(_OCR.get(ch, re.escape(ch)) if ch in 'lIiunoecb' and k > 0 else re.escape(ch) for k, ch in enumerate(sn))


def given(name):
    w = [x for x in re.sub(r"[^A-Za-z'\-\. ]", ' ', name or '').split() if x.strip('.').lower() not in SUFFIX]
    return w[0].strip('.') if len(w) > 1 else ''


def parse_asof(s):
    """(start, end) dates of an as_of string, or None"""
    if not isinstance(s, str):
        return None
    m = re.match(r'^(\d{4}-\d{2}-\d{2})(?:/(\d{4}-\d{2}-\d{2}))?$', s)
    if not m:
        return None
    try:
        return datetime.date.fromisoformat(m.group(1)), datetime.date.fromisoformat(m.group(2) or m.group(1))
    except ValueError:
        return None


def unit_numbers(o):
    """(regiment numbers, state code) of the line's unit_id and quote (for the 'same unit' hint)"""
    nums, st = set(), None
    m = re.search(r'-(\d{1,3})([a-z]{0,4})$', o.get('unit_id') or '')
    if m:
        nums.add(int(m.group(1)))
        st = m.group(2) or None
    for m in re.finditer(r'\b(\d{1,3})(?:st|nd|rd|th|d)\b', o.get('quote') or ''):
        nums.add(int(m.group(1)))
    return nums, st


def unit_hint(window, nums, st=None):
    """True when one of the regiment numbers stands in the window as an ordinal (76th, Seventy-sixth), never as a bare digit (a day of July is a bare digit), with a word of the state within 150 characters when the unit's state is known"""
    srx = re.compile(STATES[st], re.I) if st in STATES else None
    for n in nums:
        pats = [r'(?<![\d/])%d(?:st|nd|rd|th|d)\b' % n]
        w = ordinal_words(n)
        if w:
            pats.append(r'\b' + re.escape(w).replace('\\-', '[\\- ]') + r'\b')
        for pt in pats:
            for m in re.finditer(pt, window, re.I if pt.startswith(r'\b') else 0):
                if n < 100 and re.search(r'(?i)hundred(?:\s+and)?\s+$', window[max(0, m.start() - 16): m.start()]):
                    continue                                             # 'One hundred and eleventh' is the 111th, not the 11th
                if srx is None or srx.search(window[max(0, m.start() - 150): m.end() + 150]):
                    return True
    return False


def given_before(name, before):
    """the man's given name (or its initial) stands directly before the surname: 'Philip Keeler', 'P. Keeler', 'Col. R. P. Roberts' for Richard P. Roberts"""
    g = given(name)
    if not g:
        return False
    rx = r'\b%s%s\.?\s+(?:[A-Z]\.?\s*)*$' % (re.escape(g[0]), re.escape(g[1:]) + '?' if len(g) > 1 else '')
    return bool(re.search(rx, before))


# ---------------------------------------------------------------------------------------------------------------------
def scan_corrected(path, text):
    """the text of a held source with the day tokens that the scan contradicts put right (QC-24 part B, DEC-QC24B-DAYTOKENS: qc24/DAYTOKENS.json; the Official Records' text layer prints '3' for '2' in 'July 2', 'the 2d'); other texts, and the Official Records
    without the table, are read as they are. Same length, so offsets stand."""
    try:
        import kit_ocr_daytoken as DT
        return DT.corrected_for_path(path, text)
    except Exception:
        return text


def load_sources():
    reg = json.load(open(os.path.join(EVD, 'sources.json'), encoding='utf-8'))['sources']
    return {sid: rec['local_path'] for sid, rec in reg.items() if not SKIP_SOURCES.match(sid) and rec.get('local_path')}


def group_lines(g):
    out = []
    with open(os.path.join(EVD, g + '.jsonl'), encoding='utf-8', newline='') as f:
        for l in f.read().split('\n'):
            if l.strip():
                try:
                    out.append(json.loads(l))
                except ValueError:
                    pass
    return out


def person_event(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    return v, v.get('event') or (v.get('change') or {}).get('event')


def population(lines):
    """[(line, (start, end), value, event)] of the probe's population: an officer or commander line of a person event, or a casualty-list line that names a man (QC-21)"""
    out = []
    for o in lines:
        if o.get('type') != 'evidence' or o.get('basis') == 'organization_table':
            continue
        if o.get('field') not in ('officer', 'commander') and o.get('basis') != 'casualty_list':
            continue
        a = parse_asof(o.get('as_of'))
        if not a or a[0] == a[1]:
            continue
        v, ev = person_event(o)
        if ev not in PERSON_EVENTS or not surname(v.get('name')):
            continue
        out.append((o, a, v, ev))
    return out


def _inside(a, days):
    """(days inside the span, days outside it)"""
    inside = [d for d in days if a[0] <= datetime.date(1863, 7, d) <= a[1]]
    return inside, [d for d in days if d not in inside]


def analyse(o, a, v, ev, text, hit, window, own=False):
    """one hit of the surname -> dict, or None when no tier reads a day inside the span that leaves a day of it out with a word of the event beside the name"""
    lo, hi = max(0, hit - window), hit + window
    w = text[lo:hi]
    days = day_words(w)
    abs_days = sorted({d for d, s, e, k in days if k == 'abs'})
    rel = [x for x in days if x[3] != 'abs']
    ev_near = bool(re.search(EVENT_WORDS.get(ev, '.'), text[max(0, hit - EVENT_NEAR): hit + EVENT_NEAR], re.I))
    if not ev_near:
        return None
    inside, outside = _inside(a, abs_days)
    near = sorted((abs(((s + e) // 2) - (hit - lo)), d, k) for d, s, e, k in days)
    nums, st = unit_numbers(o)
    if own:
        st = None                  # a text that other lines of the same unit cite is the unit's own history: it names the number without the state (QC-23)
    hint = unit_hint(text[max(0, hit - 1500): hit + 1500], nums, st) if nums else None
    gh = given_before(v.get('name'), text[max(0, hit - 40): hit]) or bool(re.search(TITLE + r'\s+(?:[A-Z]\.?\s*)*$', text[max(0, hit - 40): hit]))
    span_days = (a[1] - a[0]).days + 1
    gate = bool(hint or gh)
    tier, got = None, []
    # A: the day word nearest to the name must be inside the span and leave a day of it out; the unit's number or the man's given name stands with the name
    if abs_days and inside and len(inside) < span_days and not outside and gate and near and near[0][0] <= DAY_NEAR and near[0][2] == 'abs':
        tier, got = 'A', abs_days
    # B: the last day word within WIDE characters before the name
    if tier is None and hint and (gh or ev_near):
        before = [d for d, s_, e_, k in day_words(text[max(0, hit - WIDE): hit]) if k == 'abs']
        if before and a[0] <= datetime.date(1863, 7, before[-1]) <= a[1]:
            tier, got = 'B', [before[-1]]
    # S: a relative day word ('the next day', 'the following day', 'this day's fight') within DAY_NEAR characters before the name, resolved against the day word before it in the section
    if tier is None and gate and span_days > 1:
        near_rel = [x for x in day_words(text[max(0, hit - DAY_NEAR): hit + 120]) if x[3] in ('rel', 'same')]
        if near_rel:
            sd = sequence_day(text, hit + 120)
            if sd is not None and a[0] <= datetime.date(1863, 7, sd) <= a[1]:
                tier, got = 'S', [sd]
    # H: the heading of the report that holds the name names one day of fight
    if tier is None and gate:
        hd, hpos = heading_days(text, hit)
        if len(hd) == 1:
            d = next(iter(hd))
            if a[0] <= datetime.date(1863, 7, d) <= a[1] and span_days > 1:
                tier, got = 'H', [d]
    if tier is None:
        return None
    return {'tier': tier, 'offset': hit, 'days': got, 'rel': bool(rel), 'nearest_day': near[0][1] if near else None, 'unit_hint': hint, 'given_before': gh, 'candidate': True,
            'snippet': re.sub(r'\s+', ' ', text[max(0, hit - 260): hit + 340])}


def own_heading(o, a, text):
    """O: the heading of the report that holds the line's own passage names one day of fight inside the span that leaves a day out"""
    off = o.get('offset')
    if not isinstance(off, int) or o.get('source_id') is None:
        return None
    hd, hpos = heading_days(text, off)
    if len(hd) != 1:
        return None
    d = next(iter(hd))
    if not (a[0] <= datetime.date(1863, 7, d) <= a[1]) or a[0] == a[1]:
        return None
    return {'tier': 'O', 'offset': hpos, 'days': [d], 'rel': False, 'nearest_day': d, 'unit_hint': None, 'given_before': None, 'candidate': True,
            'snippet': re.sub(r'\s+', ' ', text[hpos: hpos + 420])}


def unit_days(lines):
    """{unit_id: [days of July the unit's own lines carry as a single day, and the days they carry as the end of a span]} from the lines of the group (a unit's own statements, not a table's span)"""
    d = collections.defaultdict(collections.Counter)
    for o in lines:
        if o.get('type') != 'evidence' or not o.get('unit_id') or o.get('basis') in ('organization_table', 'casualty_return', 'corrected_return', 'abstract_return', 'derived'):
            continue
        if o.get('field') not in ('casualties', 'strength', 'ammunition', 'guns', 'officer', 'commander'):
            continue
        a = parse_asof(o.get('as_of'))
        if a and a[0] == a[1] and datetime.date(1863, 7, 1) <= a[0] <= datetime.date(1863, 7, 3):
            d[o['unit_id']][a[0].day] += 1
    return d


def unit_candidate(o, a, ud):
    """U: every single-day line of the same unit (three or more) carries the same day, inside the span and leaving a day of it out"""
    c = ud.get(o.get('unit_id'))
    if not c or len(c) != 1:
        return None
    (d, n), = c.items()
    if n < 3 or not (a[0] <= datetime.date(1863, 7, d) <= a[1]) or a[0] == a[1]:
        return None
    return {'tier': 'U', 'offset': None, 'days': [d], 'rel': False, 'nearest_day': d, 'unit_hint': None, 'given_before': None, 'candidate': True,
            'snippet': 'the unit\'s own single-day lines (%d) all carry 1863-07-%02d' % (n, d)}


FIGHT = re.compile(r"(?i)engag|fir(?:e|ed|ing)\b|charg|attack|skirmish|musketry|advanc|enemy|repuls|killed|wounded|casualt|\bloss|\blost")
SUMMARY = re.compile(r"(?i)casualties|regret|loss of|list of|names|commend|distinguish|gallantry|behavior|conduct|mention")
OWN_BASES = ('report_text', 'report_statement', 'taken_into_action', 'estimate_in_report')
_OR27 = {}


def or27_records():
    if not _OR27:
        idx = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'library', 'or27_index.json'), encoding='utf-8'))
        for r in idx['records']:
            _OR27.setdefault(r['part'], []).append((r['start_offset'], r['end_offset'], r['id'], r.get('body_title') or '', r.get('toc_text') or '', r.get('kind') or ''))
        for k in _OR27:
            _OR27[k].sort()
    return _OR27


def record_at(part, off):
    import bisect
    L = or27_records().get(part) or []
    i = bisect.bisect_right([x[0] for x in L], off) - 1
    return L[i] if i >= 0 and L[i][0] <= off < L[i][1] else None


def day_sections(text):
    """{day of July: number of words of fight} over the dated paragraphs of a report and the undated paragraphs that follow them (a summary paragraph that has no day of its own is no day's)"""
    cur, out = None, collections.defaultdict(int)
    seen = set()
    for p in re.split(r'\n\s*\n', text):
        dw = [d for d, s_, e_, k in day_words(p) if k == 'abs' and 1 <= d <= 4]
        if dw:
            cur = dw[0]
            seen.add(cur)
        if cur is None or (not dw and SUMMARY.search(p)):
            continue
        out[cur] += len(FIGHT.findall(p))
    for d in seen:
        out.setdefault(d, 0)
    return dict(out)


def day_sections_seq(text):
    """day_sections that also follows the relative day words: a paragraph without a day of its own that opens with 'the next morning', 'the following day', 'the day after' is the day after the one before it (QC-23: the
    report of the 40th New York has its second day only as 'Early upon the following morning')"""
    cur, out, seen = None, collections.defaultdict(int), set()
    for p in re.split(r'\n\s*\n', text):
        dw = [d for d, s_, e_, k in day_words(p) if k == 'abs' and 1 <= d <= 4]
        rel = [1 for d, s_, e_, k in day_words(p) if k == 'rel' and s_ < 160]
        if dw:
            cur = dw[0]
            seen.add(cur)
        elif rel and cur is not None and cur < 4:
            cur += 1
            seen.add(cur)
        if cur is None or (not dw and SUMMARY.search(p)):
            continue
        out[cur] += len(FIGHT.findall(p))
    for d in seen:
        out.setdefault(d, 0)
    return dict(out)


def report_unit_match(body_title, toc_text, kind, nums, st):
    """True when the OR27 record is the report of the regiment whose number is in `nums`. The index's clean toc_text ('Col. Andrew H. Tippin, Sixty-eighth Pennsylvania Infantry.') names the unit; the body title, which the OCR
    damages ('Sioety-eighth'), is the fallback where the index holds no toc_text (QC-22 matched the body title only and missed nine lines of the 68th Pennsylvania: DEC-QC23-ONEDAYREGT). A report of a brigade,
    a division or a corps is no regiment's report"""
    if kind and kind != 'report':
        return False
    t = (toc_text or '').strip()
    if not t:
        t = (body_title or '').strip()
        if not re.match(r'(?i)\s*reports?\s+of\b', t):
            return False
    if not t or re.search(r'(?i)commanding\s+(?:\w+\s+){0,3}(?:brigade|division|corps)', t):
        return False
    return unit_hint(t.split(',', 1)[1] if ',' in t else t, nums, st)


def report_candidate(o, a, lines, text_of, sources, unit_only=False):
    """R: see the module doc. unit_only: the regiment is the one the line's unit_id names (a number and a state at its end), never a number that the quote prints (the rule ONEDAY_REPORT_WIDE reads it so)"""
    nums, st = unit_id_numbers(o.get('unit_id')) if unit_only else unit_numbers(o)
    if not nums or a[0] == a[1]:
        return None
    recs = set()
    for part, L in or27_records().items():
        if part not in (1, 2):
            continue
        for s_, e_, rid, title, toc, kind in L:
            if report_unit_match(title, toc, kind, nums, st):
                recs.add((part, s_, e_, rid, toc or title))
    best = None
    for part, s_, e_, rid, title in sorted(recs):
        p = sources.get('OR27-%d' % part)
        if not p or not os.path.exists(os.path.join(ROOT, p)):
            continue
        sec = day_sections(text_of(p)[s_:e_])
        span = [d for d in (1, 2, 3, 4) if a[0] <= datetime.date(1863, 7, d) <= a[1]]
        strong = [d for d in span if sec.get(d, 0) >= 5]
        quiet = [d for d in span if d in sec and sec[d] <= 2]
        if len(strong) == 1 and quiet:
            best = {'tier': 'R', 'offset': s_, 'days': strong, 'rel': False, 'nearest_day': strong[0], 'unit_hint': True, 'given_before': None, 'candidate': True, 'source': 'OR27-%d' % part,
                    'snippet': 'the unit\'s own report %s (%s): words of fight by day %s' % (rid, re.sub(r'\s+', ' ', title)[:80], dict(sorted(sec.items())))}
            break
    return best


UNIT_FIELDS = ('strength', 'casualties', 'officer', 'commander', 'ammunition', 'detachment', 'engaged')
TABLE_LIKE = {'effective_total', 'muster_or_roll', 'organization_table', 'casualty_return', 'present_for_duty', 'aggregate_present', 'footnote', 'corrected_return', 'abstract_return', 'ordnance_return', 'derived',
              'aggregate_present_and_absent', 'return'}


def unit_id_numbers(unit_id):
    """(regiment numbers, state code) of a unit id that ends in a regiment number and a state ('us-3c-1d-graham-68pa'), else (set(), None)"""
    m = re.search(r'-(\d{1,3})([a-z]{2,4})$', unit_id or '')
    if not m or m.group(2) not in STATES:
        return set(), None
    return {int(m.group(1))}, m.group(2)


def one_day_report(nums, st, sources, text_of):
    """(day, record id, title, sections) when the held report of the regiment (an OR27 record whose clean title names its number) dates its only fight to one day of 1 to 4 July: exactly one day with five or more words of
    fight and no other day with three or more (DEC-QC23-ONEDAYREGT); None otherwise, and None when the regiment has two reports that disagree or no report"""
    found = []
    for part, L in or27_records().items():
        if part not in (1, 2):
            continue
        for s_, e_, rid, title, toc, kind in L:
            if report_unit_match(title, toc, kind, nums, st):
                p = sources.get('OR27-%d' % part)
                if p and os.path.exists(os.path.join(ROOT, p)):
                    sec = day_sections_seq(text_of(p)[s_:e_])
                    strong = [d for d in (1, 2, 3, 4) if sec.get(d, 0) >= 5]
                    weak = [d for d in (1, 2, 3, 4) if sec.get(d, 0) >= 3 and d not in strong]
                    found.append((strong, weak, rid, toc or title, sec))
    if not found:
        return None
    days = {tuple(f[0]) for f in found}
    if len(days) != 1 or len(found[0][0]) != 1 or any(f[1] for f in found):
        return None
    strong, _w, rid, title, sec = found[0]
    return strong[0], rid, title, dict(sorted(sec.items()))


def one_day_unit_lines(groups=None):
    """[(line, day, record id, title, sections)]: the lines of regiments whose own report dates its only fight to one day, whose as_of spans that day and another (the ONEDAYREPORT test over strength, casualty, officer and
    commander lines of every group; a table row keeps the span of its heading, DEC-QC19-HEADING)"""
    sources = load_sources()
    cache, out, units = {}, [], {}

    def text_of(path):
        if path not in cache:
            with open(os.path.join(ROOT, path), encoding='utf-8', newline='') as f:
                cache[path] = scan_corrected(path, f.read())
        return cache[path]
    gl = groups or sorted(os.path.basename(f)[:-6] for f in glob.glob(os.path.join(EVD, '*.jsonl')) if not os.path.basename(f).startswith('examples'))
    for g in gl:
        for o in group_lines(g):
            if o.get('type') != 'evidence' or o.get('basis') in TABLE_LIKE or o.get('field') not in UNIT_FIELDS:
                continue
            a = parse_asof(o.get('as_of'))
            if not a or a[0] == a[1] or not (datetime.date(1863, 7, 1) <= a[0] and a[1] <= datetime.date(1863, 7, 4)):
                continue
            uid = o.get('unit_id')
            nums, st = unit_id_numbers(uid)
            if not nums:
                continue
            if uid not in units:
                units[uid] = one_day_report(nums, st, sources, text_of)
            r = units[uid]
            if r and a[0] <= datetime.date(1863, 7, r[0]) <= a[1]:
                out.append((o, r[0], r[1], r[2], r[3]))
        cache.clear()
    return out


def run(groups=None, window=600, only=None, quiet=False, override=None):
    sources = load_sources()
    result, counts = [], collections.Counter()
    gl = groups or sorted(os.path.basename(f)[:-6] for f in glob.glob(os.path.join(EVD, '*.jsonl')) if not os.path.basename(f).startswith('examples'))
    cache = {}

    def text_of(path):
        if path not in cache:
            with open(os.path.join(ROOT, path), encoding='utf-8', newline='') as f:
                cache[path] = scan_corrected(path, f.read())
        return cache[path]
    for g in gl:
        lines = group_lines(g)
        if override:
            lines = [override.get(o.get('id'), o) for o in lines]
        pop = [x for x in population(lines) if not only or x[0]['id'] in only]
        counts['lines'] += len(pop)
        if not pop:
            continue
        ud = unit_days(lines)
        paths = dict(sources)
        paths.update({d['id']: d['local_path'] for d in lines if d.get('type') == 'source' and d.get('local_path')})
        own_src = collections.defaultdict(set)
        for d in lines:
            if d.get('type') == 'evidence' and d.get('unit_id') and d.get('source_id') and d.get('source_id') not in ('OR27-1', 'OR27-2', 'OR27-3'):
                own_src[d['unit_id']].add(d['source_id'])
        names = collections.defaultdict(list)
        for x in pop:
            names[surname(x[2].get('name'))].append(x)
        rx = re.compile(r'(?<![A-Za-z])(?:%s)(?![a-z])' % '|'.join('(?P<n%d>%s)' % (k, surname_rx(n)) for k, n in enumerate(sorted(names, key=len, reverse=True))))
        order = sorted(names, key=len, reverse=True)
        hits = collections.defaultdict(list)                    # surname -> [(source id, path, offset)]
        for sid, p in sorted(paths.items()):
            if not os.path.exists(os.path.join(ROOT, p)):
                continue
            t = text_of(p)
            for m in rx.finditer(t):
                hits[order[int(m.lastgroup[1:])]].append((sid, p, m.start()))
            if len(cache) > 6:                                  # memory stays bounded: the group libraries are large
                cache.clear()
        for sn, xs in names.items():
            for o, a, v, ev in xs:
                counts['with_surname'] += 1
                got, nh = [], 0
                for sid, p, off in hits.get(sn, []):
                    if sid == o.get('source_id') and abs(off - (o.get('offset') or -10 ** 9)) < 4000:
                        continue
                    nh += 1
                    r = analyse(o, a, v, ev, text_of(p), off, window, own=sid in own_src.get(o.get('unit_id'), ()))
                    if r and r['candidate']:
                        r['source'] = sid
                        got.append(r)
                if nh:
                    counts['with_hit'] += 1
                # O: the heading over the line's own passage
                sp = paths.get(o.get('source_id'))
                if sp and os.path.exists(os.path.join(ROOT, sp)):
                    ro = own_heading(o, a, text_of(sp))
                    if ro:
                        ro['source'] = o.get('source_id')
                        got.append(ro)
                ru = unit_candidate(o, a, ud)
                if ru:
                    got.append(ru)
                rr = report_candidate(o, a, lines, text_of, sources)
                if rr:
                    got.append(rr)
                if got:
                    counts['candidate_lines'] += 1
                    counts['candidates'] += len(got)
                    for r in got:
                        counts['tier_' + r['tier']] += 1
                    result.append({'id': o['id'], 'group': g, 'field': o['field'], 'event': ev, 'basis': o['basis'], 'tier': o.get('tier'), 'as_of': o['as_of'], 'name': v.get('name'), 'unit_id': o.get('unit_id'),
                                   'source_id': o.get('source_id'), 'offset': o.get('offset'), 'surname_hits': nh, 'candidates': got})
        cache.clear()
        if not quiet:
            print('%-22s lines %4d  candidate lines so far %4d' % (g, len(pop), counts['candidate_lines']), file=sys.stderr)
    return result, counts


STRONG = ('A', 'B', 'S', 'H', 'O', 'R')


def score(c):
    """reading order: the unit's number near the name, the given name before it, one nearest day"""
    return max((3 if h['unit_hint'] else 0) + (2 if h['given_before'] else 0) + (1 if len(h['days']) == 1 else 0) + (1 if h['tier'] in ('A', 'S', 'H', 'O') else 0) for h in c['candidates'])


def recall(fixture_path=FIXTURE, quiet=True):
    """run the probe over the pre-fix lines of the fixture; the recall of the lines with a candidate of the day the held text gives"""
    fx = json.load(open(fixture_path, encoding='utf-8'))
    override = {i: v['line'] for i, v in fx.items()}
    groups = sorted({i.split(':')[0] for i in fx})
    result, counts = run(groups, 600, set(fx), quiet, override)
    by = {c['id']: c for c in result}
    rows = {}
    for i, v in fx.items():
        exp = parse_asof(v['expected_as_of'])
        c = by.get(i)
        right = False
        if c:
            for h in c['candidates']:
                if len(h['days']) == 1 and exp and exp[0] == exp[1] and h['days'][0] == exp[0].day:
                    right = True
        rows[i] = {'found': bool(c), 'right_day': right, 'tiers': sorted({h['tier'] for h in c['candidates']}) if c else [], 'round': v['round'], 'named_by_readers': bool(v.get('named_by_readers'))}
    return rows, counts, result


def summarize(rows):
    def pct(sel):
        n = [r for r in rows.values() if sel(r)]
        return len(n), sum(1 for r in n if r['right_day']), sum(1 for r in n if r['found'])
    out = {'all': pct(lambda r: True), 'named_by_readers': pct(lambda r: r['named_by_readers'])}
    for rd in ('QC-19', 'QC-20', 'QC-21', 'QC-22', 'QC-23'):
        out[rd] = pct(lambda r, rd=rd: r['round'] == rd)
        out[rd + ' named'] = pct(lambda r, rd=rd: r['round'] == rd and r['named_by_readers'])
    return out      # (lines, lines with a candidate of the right day, lines with any candidate)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--group', action='append')
    ap.add_argument('--window', type=int, default=600)
    ap.add_argument('--lines', help='file with line ids (whitespace separated): probe only these lines')
    ap.add_argument('--fixture', nargs='?', const=FIXTURE, help='run over the regression fixture and print the recall')
    ap.add_argument('--units', action='store_true', help='list the lines of regiments whose own report dates the only fight to one day and whose as_of spans that day and another (DEC-QC23-ONEDAYREGT)')
    a = ap.parse_args(argv)
    if a.units:
        rows = one_day_unit_lines(a.group)
        doc = [{'id': o['id'], 'unit_id': o.get('unit_id'), 'field': o['field'], 'basis': o['basis'], 'tier': o.get('tier'), 'as_of': o['as_of'], 'day': d, 'record': rid, 'title': title, 'sections': sec,
                'quote': (o.get('quote') or '')[:120]} for o, d, rid, title, sec in rows]
        with open(a.out, 'w', encoding='utf-8') as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        print(json.dumps({'lines': len(doc), 'units': len({r['unit_id'] for r in doc})}))
        return 0
    if a.fixture:
        rows, counts, _result = recall(a.fixture, quiet=True)
        s = summarize(rows)
        print(json.dumps({'counts': dict(counts), 'recall (lines, right day, any candidate)': s}, indent=1))
        missed = [i for i, r in rows.items() if not r['right_day'] and r['named_by_readers']]
        print('reader-named lines without a candidate of the right day:', ' '.join(sorted(missed)))
        return 0
    only = set(open(a.lines).read().split()) if a.lines else None
    result, counts = run(a.group, a.window, only)
    result.sort(key=lambda c: (-score(c), c['id']))
    doc = {'method': 'kit_day_probe.py (QC-21): surname within %d characters of a day word in any held text of the group (tier A), the last day word before the name (B), the sequence of day words with next/following day (S), the heading of the report (H), the heading over the line\'s own passage (O), the unit\'s own single-day lines (U); candidates = days inside the line span that leave a day out' % a.window,
           'window': a.window, 'counts': dict(counts), 'candidates': result}
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(counts)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
