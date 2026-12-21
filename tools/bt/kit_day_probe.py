"""Population probe for lines whose as_of spans two or more days where a held text of the same unit gives the man's event one day (QC-20; method precedent QC-19, DEC-QC19-LISTDAY).

    python -I tools/bt/kit_day_probe.py [--out PATH] [--group G ...] [--window 600] [--lines FILE]

Population: every evidence line of the field officer or commander whose basis is not a table of organization, whose as_of spans two or more days, and whose event is a person event
(killed, wounded, mortally_wounded, captured, missing, died, assumed_command, relieved: the value's event or its change event). For each line the man's surname is searched in every text the group holds (the group's
declared sources and the sources of sources.json, newspapers excepted); a hit counts when a day word (the first / second / third day, July 1st-3d, 1st-3d of July, 'on the 2d', 'next day') stands
within the window of the surname. A hit is a CANDIDATE when its days are all inside the line's span and leave at least one day of the span out, and the window holds a word of the line's event
(killed, wounded, command, captured ...). The candidates are written to horde/ws-kit/qc20/day-probe.json and READ by a person against the text: the probe proposes, it never edits.
Counts: lines scanned, lines with a surname, lines with any hit, candidate lines, candidates.
Offsets are character offsets into the source file decoded as UTF-8 with newline='' (the convention of the kit)."""
import argparse, collections, datetime, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
EVD = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
OUT = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc20', 'day-probe.json')
sys.path.insert(0, HERE)

PERSON_EVENTS = {'killed', 'wounded', 'mortally_wounded', 'captured', 'missing', 'died', 'assumed_command', 'relieved'}
SKIP_SOURCES = re.compile(r'^(GBG-COMPILER|ADAMS-SENTINEL|OR-25-1|OR-29-1)')
EVENT_NEAR = 300     # characters either side of the surname within which a word of the event must stand
WIDE = 2500          # tier B: the day word of the section stands within this many characters BEFORE the name (a history names the day at the head of a paragraph)
DAY_NEAR = 600       # characters from the surname within which the nearest day word must stand
SUFFIX = {'jr', 'sr', 'ii', 'iii', 'esq'}

# ---------------------------------------------------------------------------------------------------------------------
# day words
_UNITWORD = r'(?:[A-Z]|Brigade|Division|Corps|Regiment|Cavalry|Infantry|Artillery|Battery)'
DAY_PATTERNS = [
    (re.compile(r'\b(first|second|third)\s+day', re.I), lambda m: {'first': 1, 'second': 2, 'third': 3}[m.group(1).lower()]),
    (re.compile(r'\b(?:July|Jul\.)\s*(1|2|3)(?:st|d|nd|rd)?(?![\d])', re.I), lambda m: int(m.group(1))),
    (re.compile(r'\b(1|2|3)(?:st|d|nd|rd)?\s+(?:of\s+)?July\b', re.I), lambda m: int(m.group(1))),
    (re.compile(r'\b(?:on|of|until|since|that|during)\s+the\s+(1st|2d|2nd|3d|3rd)\b(?!\s+' + _UNITWORD + ')'), lambda m: {'1st': 1, '2d': 2, '2nd': 2, '3d': 3, '3rd': 3}[m.group(1).lower()]),
]
REL = re.compile(r'\b(?:next|following)\s+(?:day|morning)\b', re.I)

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


def day_words(text):
    """[(day_of_july, start, end, kind)] of the day words of a text (kind 'abs', or 'rel' for 'next day')"""
    out = []
    for rx, fn in DAY_PATTERNS:
        for m in rx.finditer(text):
            out.append((fn(m), m.start(), m.end(), 'abs'))
    for m in REL.finditer(text):
        out.append((0, m.start(), m.end(), 'rel'))
    return sorted(out, key=lambda x: x[1])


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


def population(lines):
    """[(line, (start, end), value, event)] of the probe's population"""
    out = []
    for o in lines:
        if o.get('type') != 'evidence' or o.get('field') not in ('officer', 'commander') or o.get('basis') == 'organization_table':
            continue
        a = parse_asof(o.get('as_of'))
        if not a or a[0] == a[1]:
            continue
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        ev = v.get('event') or (v.get('change') or {}).get('event')
        if ev not in PERSON_EVENTS or not surname(v.get('name')):
            continue
        out.append((o, a, v, ev))
    return out


def analyse(o, a, v, ev, text, hit, window):
    """one hit of the surname -> dict, or None when the window has no day word of the span or no word of the event"""
    lo, hi = max(0, hit - window), hit + window
    w = text[lo:hi]
    days = day_words(w)
    abs_days = sorted({d for d, s, e, k in days if k == 'abs'})
    rel = [x for x in days if x[3] == 'rel']
    if not re.search(EVENT_WORDS.get(ev, '.'), text[max(0, hit - EVENT_NEAR): hit + EVENT_NEAR], re.I):
        return None
    inside = [d for d in abs_days if a[0] <= datetime.date(1863, 7, d) <= a[1]]
    outside = [d for d in abs_days if d not in inside]
    near = sorted((abs(((s + e) // 2) - (hit - lo)), d, k) for d, s, e, k in days)
    nums, st = unit_numbers(o)
    hint = unit_hint(text[max(0, hit - 1500): hit + 1500], nums, st) if nums else None
    gh = given_before(v.get('name'), text[max(0, hit - 40): hit]) or bool(re.search(TITLE + r'\s+(?:[A-Z]\.?\s*)*$', text[max(0, hit - 40): hit]))
    # the day word nearest to the name must be inside the span and leave a day of it out; the unit's number or the man's given name stands with the name
    cand = bool(abs_days) and bool(inside) and len(inside) < (a[1] - a[0]).days + 1 and not outside and bool(hint or gh) and bool(near) and near[0][0] <= DAY_NEAR and near[0][2] == 'abs'
    tier = 'A' if cand else None
    if not cand and hint and (gh or re.search(EVENT_WORDS.get(ev, '.'), text[max(0, hit - EVENT_NEAR): hit + EVENT_NEAR], re.I)):
        before = [d for d, s_, e_, k in day_words(text[max(0, hit - WIDE): hit]) if k == 'abs']
        if before and a[0] <= datetime.date(1863, 7, before[-1]) <= a[1] and a[0] != a[1]:
            tier, cand, abs_days = 'B', True, [before[-1]]       # the last day word before the name, within WIDE characters
    return {'tier': tier, 'offset': hit, 'days': abs_days, 'rel': bool(rel), 'nearest_day': near[0][1] if near else None, 'unit_hint': hint, 'given_before': gh, 'candidate': cand,
            'snippet': re.sub(r'\s+', ' ', text[max(0, hit - 260): hit + 340])}


def run(groups=None, window=600, only=None, quiet=False):
    sources = load_sources()
    result, counts = [], collections.Counter()
    gl = groups or sorted(os.path.basename(f)[:-6] for f in glob.glob(os.path.join(EVD, '*.jsonl')) if not os.path.basename(f).startswith('examples'))
    cache = {}

    def text_of(path):
        if path not in cache:
            with open(os.path.join(ROOT, path), encoding='utf-8', newline='') as f:
                cache[path] = f.read()
        return cache[path]
    for g in gl:
        lines = group_lines(g)
        pop = [x for x in population(lines) if not only or x[0]['id'] in only]
        counts['lines'] += len(pop)
        if not pop:
            continue
        paths = dict(sources)
        paths.update({d['id']: d['local_path'] for d in lines if d.get('type') == 'source' and d.get('local_path')})
        names = collections.defaultdict(list)
        for x in pop:
            names[surname(x[2].get('name'))].append(x)
        rx = re.compile(r'\b(%s)\b' % '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True)))
        hits = collections.defaultdict(list)                    # surname -> [(source id, path, offset)]
        for sid, p in sorted(paths.items()):
            if not os.path.exists(os.path.join(ROOT, p)):
                continue
            t = text_of(p)
            for m in rx.finditer(t):
                hits[m.group(1)].append((sid, p, m.start()))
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
                    r = analyse(o, a, v, ev, text_of(p), off, window)
                    if r and r['candidate']:
                        r['source'] = sid
                        got.append(r)
                if nh:
                    counts['with_hit'] += 1
                if got:
                    counts['candidate_lines'] += 1
                    counts['candidates'] += len(got)
                    result.append({'id': o['id'], 'group': g, 'field': o['field'], 'event': ev, 'basis': o['basis'], 'tier': o.get('tier'), 'as_of': o['as_of'], 'name': v.get('name'), 'unit_id': o.get('unit_id'),
                                   'source_id': o.get('source_id'), 'offset': o.get('offset'), 'surname_hits': nh, 'candidates': got})
        cache.clear()
        if not quiet:
            print('%-22s lines %4d  candidate lines so far %4d' % (g, len(pop), counts['candidate_lines']), file=sys.stderr)
    return result, counts


def score(c):
    """reading order: the unit's number near the name, the given name before it, one nearest day"""
    return max((3 if h['unit_hint'] else 0) + (2 if h['given_before'] else 0) + (1 if len(h['days']) == 1 else 0) for h in c['candidates'])


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--group', action='append')
    ap.add_argument('--window', type=int, default=600)
    ap.add_argument('--lines', help='file with line ids (whitespace separated): probe only these lines')
    a = ap.parse_args(argv)
    only = set(open(a.lines).read().split()) if a.lines else None
    result, counts = run(a.group, a.window, only)
    result.sort(key=lambda c: (-score(c), c['id']))
    doc = {'method': 'kit_day_probe.py: surname within %d characters of a day word in any held text of the group; candidates = hits whose days are inside the line span and leave a day out' % a.window,
           'window': a.window, 'counts': dict(counts), 'candidates': result}
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(counts)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
