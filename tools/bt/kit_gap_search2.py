"""Precision search of ALL held texts for the not_found gap lines (GAP_SEARCH_ALL_SOURCES, second generation).

The first generation (kit_gap_search.py) listed every passage in which a unit's search term stood within 220 characters of a word of the field. It listed 108,968 passages for 318 gaps,
most of them noise (a number and a state matched cavalry and heavy artillery; a surname matched other men; rosters, case histories and other campaigns), and it MISSED statements whose unit
was named by a heading or a table row and whose figure stood further away (a monument inscription, a table of 30 June). This tool replaces the proximity test by structure:

  1. a unit is found by its FULL designation as the text prints it (number + state, any printed form: 20th, 20 th, Twentieth, 20th Me.; regiment, volunteers, state-volunteers fillers; the arm
     word that follows is read: a number and state followed by Cavalry, Artillery, Battery, Heavy, Sharpshooters or Engineers is another body of the name and is set aside by rule X1_ARM, a battery
     is found by its letter plus the regiment or by its number, or by its commander's name with the word battery; a brigade by its commander's name and the word brigade (or command, or division)
     and its corps or regiments in the context (rule X5_CONTEXT));
  2. the SCOPE of a mention is read from its place on the page: a heading or a table row (the mention opens the line) governs the lines that follow until the next heading or row of another
     unit (monument inscriptions, tables, 'heading then list'); a mention inside a sentence governs that sentence and the one around it;
  3. a passage is a candidate when the scope holds a STATEMENT of the field (a word of the field of the gap, and for a figure field a figure next to it; for an officer field a rank and a name);
     a mention whose scope holds no such statement is set aside by rule X2_SCOPE;
  4. each rule that sets a mention aside is MEASURED: a seeded random sample of at least 400 set-aside mentions is read against the text (a wider window than the scope is shown) and the
     statements of the gap's field for the gap's unit that the rule hid are counted; the 95% Clopper-Pearson interval of the miss rate goes into the record. A rule is accepted for a gap only
     when the upper bound is under 1%.

    python3 -I tools/bt/kit_gap_search2.py scan           scan every held text for the designations and names of the gap units (cached in tmp/mech/gs2)
    python3 -I tools/bt/kit_gap_search2.py search [--group G]   candidate passages and set-aside counts per gap (tmp/mech/gs2/search.json)
    python3 -I tools/bt/kit_gap_search2.py sample --rule R --n 400 --seed S        the seeded sample of set-aside mentions of a rule (for reading)
    python3 -I tools/bt/kit_gap_search2.py interval K N          the 95% Clopper-Pearson interval of K misses in N draws
"""
import argparse, collections, gzip, hashlib, json, math, os, pickle, random, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_rules as RU
import kit_evidence_qc12 as Q12
import kit_gap_search as G1

GS2 = os.path.join(ROOT, 'tmp', 'mech', 'gs2')
ENGINE = 'precision-1'
SCAN_VERSION = 3

# ------------------------------------------------------------------------------------------------------------------------------
# number and state words (raw-text regexes)
_ONES = ['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth',
         'eighteenth', 'nineteenth']
_TENSO = {20: 'twentieth', 30: 'thirtieth', 40: 'fortieth', 50: 'fiftieth', 60: 'sixtieth', 70: 'seventieth', 80: 'eightieth', 90: 'ninetieth'}
_TENSC = {2: 'twenty', 3: 'thirty', 4: 'forty', 5: 'fifty', 6: 'sixty', 7: 'seventy', 8: 'eighty', 9: 'ninety'}


def ordwords(n):
    if n < 20:
        return [_ONES[n]]
    if n < 100:
        return [_TENSO[n]] if n % 10 == 0 else [_TENSC[n // 10] + ' ' + _ONES[n % 10]]
    if n == 100:
        return ['one hundredth']
    return ['one hundred and ' + w for w in ordwords(n - 100)] + ['one hundred ' + w for w in ordwords(n - 100)]


WORDMAP = {}
for _n in range(1, 200):
    for _w in ordwords(_n):
        WORDMAP[_w] = _n


def trie_regex(words):
    """One regex for a word list as a prefix tree (the flat alternation of 400 spelled ordinals was twelve times slower on the 657 MB corpus)."""
    root = {}
    for w in words:
        n = root
        for ch in w:
            n = n.setdefault(ch, {})
        n['$'] = 1

    def rx(n):
        if list(n) == ['$']:
            return ''
        alts, opt = [], False
        for ch, sub in sorted(n.items()):
            if ch == '$':
                opt = True
                continue
            alts.append((re.escape(ch) if ch != ' ' else r'[\s-]+') + rx(sub))
        s = alts[0] if len(alts) == 1 else '(?:' + '|'.join(alts) + ')'
        return '(?:' + s + ')?' if opt else s
    return '(?:' + rx(root) + ')'


WORDRE = trie_regex(list(WORDMAP))

STATES = collections.OrderedDict([
    ('new york', ['new\\s+york', 'n\\.?\\s?y\\.?']), ('pennsylvania', ['pennsylvania', 'penn\\.?', 'penna\\.?', 'pa\\.?', 'p\\.\\s?v\\.?']),
    ('massachusetts', ['massachusetts', 'mass\\.?']), ('new jersey', ['new\\s+jersey', 'n\\.?\\s?j\\.?']), ('new hampshire', ['new\\s+hampshire', 'n\\.?\\s?h\\.?']),
    ('maine', ['maine', 'me\\.?']), ('vermont', ['vermont', 'vt\\.?']), ('connecticut', ['connecticut', 'conn\\.?']), ('rhode island', ['rhode\\s+island', 'r\\.?\\s?i\\.?']),
    ('michigan', ['michigan', 'mich\\.?']), ('wisconsin', ['wisconsin', 'wis\\.?']), ('minnesota', ['minnesota', 'minn\\.?']), ('indiana', ['indiana', 'ind\\.?']), ('ohio', ['ohio']),
    ('illinois', ['illinois', 'ill\\.?']), ('maryland', ['maryland', 'md\\.?']), ('delaware', ['delaware', 'del\\.?']), ('united states', ['united\\s+states', 'u\\.?\\s?s\\.?']),
    ('virginia', ['virginia', 'va\\.?']), ('west virginia', ['west\\s+virginia', 'w\\.?\\s?va\\.?']), ('kentucky', ['kentucky', 'ky\\.?']), ('missouri', ['missouri', 'mo\\.?']),
    ('iowa', ['iowa']), ('california', ['california']), ('district of columbia', ['district\\s+of\\s+columbia'])])
STATEKEYS = list(STATES)
_ALLSTATE = '|'.join('(?P<s%d>%s)' % (i, '|'.join(v)) for i, (_k, v) in enumerate(STATES.items()))
_NUM = r'(?:(?P<d>\d{1,3})\s?(?:st|nd|rd|th|d|\.)?|(?P<w>%s))' % WORDRE
_MID = r"(?:[\s,.]{0,3}(?:regiment|regt|reg|reg't)\.?)?[\s,.]{0,3}"
MASTER = re.compile(r'(?<![\w.])(?<!\d,)' + _NUM + _MID + r'(?:of\s+)?(?:' + _ALLSTATE + r')(?![a-z])', re.I)


def scan_designations(text):
    """[(n, state, start, end)] of every 'number + state' in the raw text, in any printed form."""
    out = []
    for m in MASTER.finditer(text):
        if m.group('d'):
            n = int(m.group('d'))
        else:
            n = WORDMAP.get(re.sub(r'[\s-]+', ' ', m.group('w').lower()))
            if n is None:
                continue
        for i in range(len(STATEKEYS)):
            if m.group('s%d' % i):
                out.append((n, STATEKEYS[i], m.start(), m.end()))
                break
    return out


# the word after a designation: another arm sets the mention aside (X1_ARM) for an infantry unit; the unit's own arm word is accepted
ARM_WORDS = [('cav', r'cav(?:alry)?\b|mounted|dragoons|lancers|hussars|horse\b'), ('heavy', r'heavy|h\.\s?art|h\.\s?a\b'), ('art', r'light\s+art|artillery|art\b|battery|batt?y?\b|btry|battalion\s+of\s+art'),
             ('sharp', r'sharp\s?shooters|sharpshooters|s\.\s?s\b|\bsharp\b'), ('eng', r'engineers?|eng\b'), ('inf', r'inf(?:antry)?\b|infy|volunteers?|vols?\b|v\.\s?v|regulars')]
_AFTER = re.compile(r"[\s,.;:()\-]{0,4}(?:(?:vol(?:unteer)?s?|state|veteran|vet|zouaves?|reserves?|independent|new)\b\.?[\s,.;:()\-]{0,4}){0,3}(.{0,40})", re.I | re.S)


def arm_after(text, end):
    """The arm word printed after a designation: 'cav', 'heavy', 'art', 'sharp', 'eng', 'inf' or None (nothing printed)."""
    m = _AFTER.match(text, end)
    tail = (m.group(1) if m else '')[:34]
    first = re.match(r'\s*([A-Za-z.]+(?:\s+[A-Za-z.]+){0,2})', tail)
    t = first.group(1) if first else ''
    for k, rx in ARM_WORDS:
        if re.match(r'(?:%s)' % rx, t, re.I):
            return k
    return None


_LET = r'([A-M])(?:\s*(?:,|and|&|\+)\s*([A-M]))?'


def battery_letters_before(text, start):
    """The battery letters printed before a designation: 'Battery E, 1st New York', 'Btry. D, 5th U.S.', '(D, First New York' and '(F and K, Third United States' (the form of the reports)."""
    pre = text[max(0, start - 40):start]
    m = re.search(r'(?:batter(?:y|ies)|btrys?\.?|batt\.?)\s+' + _LET + r'\s*[,.(]?\s*(?:of\s+)?(?:the\s+)?$', pre, re.I)
    if not m:
        m = re.search(r'[(\s]' + _LET + r'\s*,\s*(?:the\s+)?$', pre)
    return tuple(x.upper() for x in m.groups() if x) if m else ()


def company_letters_before(text, start):
    pre = text[max(0, start - 30):start]
    m = re.search(r'(?:co\.|company|companies)\s+' + _LET + r'\s*[,.(]?\s*(?:of\s+)?(?:the\s+)?$', pre, re.I)
    return tuple(x.upper() for x in m.groups() if x) if m else ()


def battery_letters_after(text, end):
    post = text[end:end + 70]
    m = re.match(r'[\s,.;:()\-]{0,4}(?:light\s+|independent\s+|volunteer\s+)?(?:artillery|art\.?|battery|btry\.?)?[\s,.;:()\-]{0,3}(?:batter(?:y|ies)|btrys?\.?|batt\.?)\s+' + _LET + r'\b', post, re.I)
    return tuple(x.upper() for x in m.groups() if x) if m else ()


# ------------------------------------------------------------------------------------------------------------------------------
# units: the specification of how a body is named
PA_RESERVES = {1: 30, 2: 31, 3: 32, 4: 33, 5: 34, 6: 35, 7: 36, 8: 37, 9: 38, 10: 39, 11: 40, 12: 41}
SURNAME_STOP = {'brigade', 'division', 'corps', 'army', 'battery', 'artillery', 'reserve', 'horse', 'the', 'and', 'von', 'van', 'de', 'wounded', 'first', 'second', 'third'}


def _term_designations(terms):
    out = []
    for t in terms:
        n = RU.nt(t)
        m = re.match(r'^(\d+) (.+)$', n)
        if m and m.group(2) in STATES:
            out.append((int(m.group(1)), m.group(2)))
    return list(dict.fromkeys(out))


def commander_surnames(entry):
    """Surnames of the commanders by which a brigade or a battery is named in the reports ('Cutler's', 'Hall's')."""
    out = []
    for t in entry.get('search_terms') or []:
        m = re.match(r"^([A-Za-z][A-Za-z' .\-]*?)['\u2019]s$", t.strip())
        if m:
            out.append(m.group(1).split()[-1])
    return list(dict.fromkeys(out))


def unit_spec(uid, units):
    """{'id', 'kind', 'desig': [(n, state)], 'arm', 'letters': [...], 'names': [...], 'ctx': [...]} : how the unit is named in a text."""
    e = units[uid]
    lv = e.get('level')
    nm = e.get('name') or ''
    sp = {'id': uid, 'level': lv, 'name': nm, 'arm': e.get('arm'), 'desig': [], 'letters': (), 'names': [], 'ctx': [], 'kind': None}
    if lv in ('regiment', 'battalion') and e.get('search_terms'):
        d = _term_designations(e['search_terms'])
        sp['desig'] = d
        sp['kind'] = 'reg'
        m = re.match(r'^(\d+)(?:st|nd|rd|th) PA Reserves$', nm)
        if m and int(m.group(1)) in PA_RESERVES:
            sp['desig'] = list(dict.fromkeys(d + [(PA_RESERVES[int(m.group(1))], 'pennsylvania')]))
            sp['reserves'] = int(m.group(1))
        if e.get('arm') == 'cavalry':
            sp['want'] = 'cav'
        elif 'Sharpshooters' in nm:
            sp['want'] = 'sharp'
        elif 'Bn' in nm:
            sp['want'] = 'inf'
        else:
            sp['want'] = 'inf'
    elif lv == 'battery':
        d = _term_designations(e.get('search_terms') or [])
        sp['desig'] = d
        sp['kind'] = 'battery'
        sp['letters'] = tuple(re.findall(r'(?:^|\s)([A-M])(?=$|\s|&)', re.sub(r'^\d+\w*\s+\w+\s*', '', nm))) or ()
        sp['names'] = commander_surnames(e)
        sp['want'] = 'art'
    elif lv in ('brigade', 'division', 'artillery_brigade'):
        sp['kind'] = 'name'
        sp['names'] = commander_surnames(e)
    return sp


# ------------------------------------------------------------------------------------------------------------------------------
# the Clopper-Pearson interval
def _beta_cdf_inv(p, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if _betai(a, b, mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-30 else 1e-30)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-30 else 1e-30)
        c = 1 + aa / c
        c = c if abs(c) > 1e-30 else 1e-30
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-30 else 1e-30)
        c = 1 + aa / c
        c = c if abs(c) > 1e-30 else 1e-30
        de = d * c
        h *= de
        if abs(de - 1) < 3e-14:
            break
    return h


def clopper_pearson(k, n, conf=0.95):
    """Two-sided exact interval for k misses in n draws: (lower, upper)."""
    al = 1 - conf
    lo = 0.0 if k == 0 else _beta_cdf_inv(al / 2, k, n - k + 1)
    hi = 1.0 if k == n else _beta_cdf_inv(1 - al / 2, k + 1, n - k)
    return lo, hi


# ------------------------------------------------------------------------------------------------------------------------------
# names: brigades, divisions and batteries known by the surname of their commander
UNIT_WORDS = {'brigade': 'brigade', 'brig': 'brigade', 'division': 'division', 'div': 'division', 'command': 'brigade', 'battery': 'battery', 'section': 'battery', 'guns': 'battery', 'artillery': 'battery',
              'battalion': 'battalion'}
_AFTER_NAME = re.compile(r"(?:['\u2019]s?|['\u2019])?[\s,]+(?:[A-Za-z.]{2,12}[\s,]+){0,2}?(brigade|brig|division|div|command|battery|section|guns|artillery|battalion)\b", re.I)
_BEFORE_NAME = re.compile(r"(brigade|division|battery|command)\s+(?:of\s+|under\s+|commanded\s+by\s+|belonging\s+to\s+)?(?:(?:Brig|Brigadier|Gen|General|Col|Colonel|Capt|Captain|Lieut|Lieutenant|Maj|Major|Lt)\.?\s+){0,3}(?:[A-Z][a-z]{0,12}\.?\s+){0,3}$", re.I)


def name_regex(surnames):
    alt = '|'.join(sorted({re.escape(s) for s in surnames}, key=len, reverse=True))
    return re.compile(r"(?<![A-Za-z])(%s)(?![A-Za-z])" % alt)


def scan_names(text, rx):
    """[(surname, start, end, kind)] of capitalised surnames that name a unit: followed (within two words) by brigade, division, command, battery, section, guns, artillery or battalion, or preceded by
    'brigade of (Gen.) ' / 'battery under (Capt.) '. kind is 'brigade', 'division', 'battery' or 'battalion'."""
    out = []
    for m in rx.finditer(text):
        a = _AFTER_NAME.match(text, m.end())
        if a:
            out.append((m.group(1), m.start(), m.end(), UNIT_WORDS[a.group(1).lower()]))
            continue
        b = _BEFORE_NAME.search(text[max(0, m.start() - 70):m.start()])
        if b:
            out.append((m.group(1), m.start(), m.end(), UNIT_WORDS[b.group(1).lower()]))
    return out


def all_gap_units(groups=None):
    """{uid: entry} for every unit named by a not_found gap of the Union groups (us-*.jsonl and army-hq)."""
    units = G1.all_units()
    out = collections.OrderedDict()
    for g, o in G1.load_gaps():
        if not (g.startswith('us-') or g == 'army-hq'):
            continue
        if groups and g not in groups:
            continue
        for i in G1.gap_units(o):
            if i in units:
                out.setdefault(i, units[i])
    return out, units


def needed_designations(specs):
    s = set()
    for sp in specs.values():
        for d in sp['desig']:
            s.add(d)
    return s


def needed_surnames(specs, units=None):
    s = set()
    for sp in specs.values():
        for n in sp['names']:
            if n.lower() not in SURNAME_STOP and len(n) >= 3:
                s.add(n)
    if units:
        for sp in specs.values():
            cur, k = units.get(sp['id']), 0
            while cur and k < 2:
                par = units.get(cur.get('parent'))
                if not par or par.get('level') in ('corps', 'army'):
                    break
                for n in commander_surnames(par):
                    if n.lower() not in SURNAME_STOP and len(n) >= 3:
                        s.add(n)
                cur, k = par, k + 1
    return s


def _raw_bytes(p):
    with open(p, 'rb') as f:
        b = f.read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b


def read_doc(rel, kind=None):
    """The text of a held file as the offsets of the evidence lines count it (characters; a gzip file is decompressed; a file named .gz that is not gzip is read as it is)."""
    p = os.path.join(ROOT, rel)
    if kind == 'gz' or rel.endswith('.gz'):
        return _raw_bytes(p).decode('utf-8', errors='replace')
    with open(p, encoding='utf-8', errors='replace', newline='') as f:
        return f.read()


HELD_DIRS = re.compile(r'^(library|kit-[a-z0-9-]+/lib|units-[a-z0-9-]+/[a-z0-9]+|tl-\d+/(acq|dl)|fence-\d+/dl|kit-plan/ia|digits2/(hocr|alt)|law\d*)(/|$)')
SKIP_DIRS = ('mech', 'b1863', 'cinema', 'gunfire', 'snap-', 'r2', 'chkaudit', 'qc')


def corpus_files2():
    """[(relpath, kind)] of every text held on disk: the files of the first index (tmp/library and the ledger paths) and the texts the workstreams fetched into tmp/kit-*/lib, tmp/units-*, tmp/tl-*, tmp/fence-*,
    tmp/kit-plan/ia and tmp/digits2 (the first index did not hold these: 301 files, 330 MB), and the local path of every source line of the evidence files."""
    out = dict(G1.corpus_files())
    tmp = os.path.join(ROOT, 'tmp')
    for dp, dn, fn in os.walk(tmp):
        rel = os.path.relpath(dp, tmp)
        if rel.startswith(SKIP_DIRS):
            dn[:] = []
            continue
        for f in fn:
            p = os.path.join(dp, f)
            rr = os.path.relpath(p, tmp)
            if HELD_DIRS.match(rr):
                if f.endswith('.txt'):
                    out.setdefault(os.path.relpath(p, ROOT).replace(os.sep, '/'), 'txt')
                elif f.endswith('_searchtext.txt.gz'):
                    out.setdefault(os.path.relpath(p, ROOT).replace(os.sep, '/'), 'gz')
    for fn in sorted(os.listdir(K.EV)):
        if fn.endswith('.jsonl') and fn != 'examples.jsonl':
            with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
                for raw in f:
                    if '"type": "source"' in raw:
                        o = json.loads(raw)
                        lp = o.get('local_path')
                        if isinstance(lp, str) and lp.endswith('.txt') and os.path.isfile(os.path.join(ROOT, lp)):
                            out.setdefault(lp, 'txt')
    return sorted(out.items())


def doc_list():
    """Held texts without byte-identical copies: [[rel, kind, [copies]]]."""
    seen, out = {}, []
    for rel, kind in corpus_files2():
        full = os.path.join(ROOT, rel)
        h = hashlib.sha1(_raw_bytes(full)).hexdigest()
        if h in seen:
            out[seen[h]][2].append(rel)
            continue
        seen[h] = len(out)
        out.append([rel, kind, []])
    return out


def corpus_id(docs):
    h = hashlib.sha256()
    n = 0
    for rel, kind, copies in docs:
        sz = os.path.getsize(os.path.join(ROOT, rel))
        h.update(('%s|%d\n' % (rel, sz)).encode())
        n += sz
    return h.hexdigest()[:12], len(docs), n


# ------------------------------------------------------------------------------------------------------------------------------
# scan: every held text once, the designations and names of the gap units, cached per text
def specs_for(groups=None):
    ents, units = all_gap_units(groups)
    return {uid: unit_spec(uid, units) for uid in ents}, units


def scan_key(rel):
    return hashlib.sha1(rel.encode()).hexdigest()[:20]


# bodies the number-and-state form cannot name (batteries known by state and letter, companies, a legion): the printed forms
_ST = r"(?:the\s+)?"
EXTRA_PATTERNS = {
    'us-12c-art-pae': [r"Batter(?:y|ies)\s+(?:[A-Z]\s*(?:and|&|,)\s*)?[\"\u201c\u201d']?E[\"\u201c\u201d']?[,.]?\s*(?:of\s+the\s+)?(?:Independent\s+)?(?:Light\s+)?(?:Artillery,?\s+)?(?:Pennsylvania|Penn\.|Pa\.)", r"Pennsylvania\s+(?:Independent\s+|Light\s+)*(?:Artillery\s+)?Batter(?:y|ies)\s+[\"\u201c\u201d']?E[\"\u201c\u201d']?\b", r"Independent\s+Battery\s+[\"\u201c\u201d']?E[\"\u201c\u201d']?\b"],
    'us-art-reserve-mcgilvery-pac': [r"Batter(?:y|ies)\s+[\"\u201c\u201d']?C[\"\u201c\u201d']?(?:\s*(?:and|&|,)\s*F)?[,.]?\s*(?:of\s+the\s+)?(?:Independent\s+)?(?:Light\s+)?(?:Artillery,?\s+)?(?:Pennsylvania|Penn\.|Pa\.)", r"Pennsylvania\s+(?:Independent\s+|Light\s+)*(?:Artillery\s+)?Batter(?:y|ies)\s+[\"\u201c\u201d']?C[\"\u201c\u201d']?\b", r"Independent\s+Batter(?:y|ies)\s+[\"\u201c\u201d']?C[\"\u201c\u201d']?\b", r"Independent\s+Batteries\s+C\s*(?:and|&)\s*F\b"],
    'us-art-reserve-mcgilvery-paf': [r"Batter(?:y|ies)\s+(?:C\s*(?:and|&|,)\s*)?[\"\u201c\u201d']?F[\"\u201c\u201d']?[,.]?\s*(?:of\s+the\s+)?(?:Independent\s+)?(?:Light\s+)?(?:Artillery,?\s+)?(?:Pennsylvania|Penn\.|Pa\.)", r"Pennsylvania\s+(?:Independent\s+|Light\s+)*(?:Artillery\s+)?Batter(?:y|ies)\s+[\"\u201c\u201d']?F[\"\u201c\u201d']?\b", r"Independent\s+Batter(?:y|ies)\s+[\"\u201c\u201d']?F[\"\u201c\u201d']?\b", r"Independent\s+Batteries\s+C\s*(?:and|&)\s*F\b"],
    'us-art-reserve-huntington-wvc': [r"Battery\s+[\"\u201c\u201d']?C[\"\u201c\u201d']?,?\s+(?:of\s+the\s+)?(?:1st\s+|First\s+)?West\s+Virginia", r"West\s+Virginia\s+(?:Light\s+)?(?:Artillery\s+)?Battery\s+[\"\u201c\u201d']?C[\"\u201c\u201d']?\b", r"1st\s+West\s+Virginia\s+(?:Light\s+)?Artillery,?\s+Battery\s+[\"\u201c\u201d']?C[\"\u201c\u201d']?\b"],
    'us-art-reserve-fitzhugh-mda': [r"Battery\s+[\"\u201c\u201d']?A[\"\u201c\u201d']?,?\s+(?:of\s+the\s+)?(?:1st\s+|First\s+)?Maryland", r"Maryland\s+(?:Light\s+)?(?:Artillery\s+)?Battery\s+[\"\u201c\u201d']?A[\"\u201c\u201d']?\b", r"(?:1st|First)\s+Maryland\s+(?:Light\s+)?(?:Artillery,?\s+)?Battery\s+[\"\u201c\u201d']?A[\"\u201c\u201d']?\b", r"Rigby'?s\s+(?:Maryland\s+)?Batter(?:y|ies)"],
    'US.ART.9th_Mich': [r"(?:9th|Ninth)\s+(?:Michigan|Mich\.)\s+(?:Light\s+|Independent\s+)*Batter(?:y|ies)", r"9th\s+Michigan\s+Artillery"],
    'us-2c-2d-1comass': [r"(?:1st|First)\s+(?:Co\.|Company)\s+(?:of\s+)?Massachusetts\s+(?:Sharp-?\s?shooters|Volunteers)", r"Andrew\s+Sharp-?\s?shooters", r"Massachusetts\s+Sharp-?\s?shooters"],
    'US.MN_CO_L': [r"Company\s+L,?\s+(?:of\s+the\s+)?(?:1st|First)\s+(?:Regiment\s+)?Minnesota", r"(?:1st|First)\s+Minnesota[^.]{0,40}Company\s+L\b", r"Minnesota\s+(?:Company\s+L|Sharp-?\s?shooters)"],
    'US.CAV.PURNELL_A': [r"Purnell\s+Legion", r"Company\s+A,?\s+Purnell"],
    'us-cav-2d-mcintosh-purnell-a': [r"Purnell\s+Legion", r"Company\s+A,?\s+Purnell"],      # the roster ids of the same units (DEC-RECON-ROSTER-1)
    'us-cav-art-9mi': [r"(?:9th|Ninth)\s+(?:Michigan|Mich\.)\s+(?:Light\s+|Independent\s+)*Batter(?:y|ies)", r"9th\s+Michigan\s+Artillery"],
    'us-2c-2d-harrow-mnss-co': [r"Company\s+L,?\s+(?:of\s+the\s+)?(?:1st|First)\s+(?:Regiment\s+)?Minnesota", r"(?:1st|First)\s+Minnesota[^.]{0,40}Company\s+L\b", r"Minnesota\s+(?:Company\s+L|Sharp-?\s?shooters)"],
    'US.CAV.3WV': [r"(?:3d|3rd|Third)\s+West\s+Virginia\s+Cavalry", r"Conger'?s?\s+(?:company|squadron|command)"],
}
_EXTRA_RX = {u: re.compile('|'.join('(?:%s)' % x for x in v), re.I) for u, v in EXTRA_PATTERNS.items()}


def scan_one(args):
    rel, kind, need, surn = args
    cp = os.path.join(GS2, 'scan', scan_key(rel) + '.pkl')
    t = read_doc(rel, kind)
    des = [x for x in scan_designations(t) if (x[0], x[1]) in need]
    nm = scan_names(t, name_regex(surn)) if surn else []
    ex = [(u, m.start(), m.end()) for u, rx in _EXTRA_RX.items() for m in rx.finditer(t)]
    return rel, {'len': len(t), 'des': des, 'names': nm, 'extra': ex}


def cmd_scan(groups=None, procs=4):
    from multiprocessing import Pool
    specs, _units = specs_for(groups)
    need, surn = needed_designations(specs), needed_surnames(specs, _units)
    os.makedirs(os.path.join(GS2, 'scan'), exist_ok=True)
    docs = doc_list()
    meta = {'need': sorted(need), 'surnames': sorted(surn), 'docs': [[d[0], d[1], d[2]] for d in docs]}
    sig = hashlib.sha1(json.dumps([SCAN_VERSION, meta['need'], meta['surnames'], [d[0] for d in docs]], sort_keys=True).encode()).hexdigest()[:12]
    out_path = os.path.join(GS2, 'scan-%s.pkl' % sig)
    if os.path.exists(out_path):
        print('scan cached', out_path)
        return out_path
    items = [(d[0], d[1], need, surn) for d in docs]
    res = {}
    t0 = time.time()
    with Pool(procs) as pool:
        for k, (rel, r) in enumerate(pool.imap_unordered(scan_one, items, chunksize=1)):
            res[rel] = r
            if k % 200 == 0:
                print(k, len(items), '%.0fs' % (time.time() - t0), flush=True)
    with open(out_path + '.tmp', 'wb') as f:
        pickle.dump({'meta': meta, 'docs': res}, f, protocol=4)
    os.replace(out_path + '.tmp', out_path)
    print('scan done %.0fs: %d designation mentions, %d name mentions' % (time.time() - t0, sum(len(v['des']) for v in res.values()), sum(len(v['names']) for v in res.values())))
    return out_path


# ------------------------------------------------------------------------------------------------------------------------------
# scope of a mention: heading or table row (governs the lines that follow), inline (the sentence and its neighbours)
_NUMTOK = r'(?:\d[\d,]*|(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)(?:[\s-]+(?:and\s+)?(?:one|two|three|four|five|six|seven|eight|nine|hundred|thousand))*)'
UNIT_LINE = re.compile(r'\n[ \t]*(?:\d{1,3}\s?(?:st|nd|rd|th|d)\b|%s\b)[^\n]{0,70}?(?:%s)' % (WORDRE, _ALLSTATE.replace('?P<s', '?:__').replace('(?:__', '(?:')), re.I)
CAPS_HEAD = re.compile(r'\n[ \t]*[A-Z0-9][A-Z0-9 .,\'\u2019*&-]{8,80}(?:INFANTRY|CAVALRY|ARTILLERY|BATTERY|BRIGADE|REGIMENT|DIVISION|CORPS|VOLUNTEERS)[A-Z .,*]{0,20}(?=\n)')
HEAD_MAX, HEAD_MIN, INLINE_BACK, INLINE_FWD = 3000, 300, 250, 450


def line_bounds(t, s):
    ls = t.rfind('\n', 0, s) + 1
    le = t.find('\n', s)
    return ls, (len(t) if le < 0 else le)


def mention_kind(t, s, e):
    """'heading' (a short line that opens with the mention), 'row' (the mention opens the line and figures follow on it) or 'inline'."""
    ls, le = line_bounds(t, s)
    if t[ls:s].strip(' \t.,;:-\u2014()[]*\u2022') != '':
        return 'inline'
    line = t[ls:le].strip()
    rest = t[e:le]
    if len(line) <= 90 and not re.search(r'[a-z]{3,}\s+[a-z]{3,}\s+[a-z]{3,}', rest):
        return 'heading'
    if re.search(r'\d{2,}', rest) and len(re.findall(r'\d[\d,]*', rest)) >= 2:
        return 'row'
    return 'inline'


def region_of(t, s, e, kind=None):
    """(kind, lo, hi): the text a mention governs."""
    kind = kind or mention_kind(t, s, e)
    if kind in ('heading', 'row'):
        ls, le = line_bounds(t, s)
        hi_cap = min(len(t), le + HEAD_MAX)
        seg = t[le:hi_cap]
        cut = None
        for rx in (UNIT_LINE, CAPS_HEAD):
            m = rx.search(seg)
            if m and m.start() >= 0 and (cut is None or m.start() < cut):
                cut = m.start()
        hi = hi_cap if cut is None else le + cut                      # the next unit's heading or row ends the scope, however near
        if kind == 'row':
            hi = min(hi, le + 400)
        return kind, ls, min(hi, len(t))
    lo = max(0, s - INLINE_BACK)
    hi = min(len(t), e + INLINE_FWD)
    pb = t.rfind('\n\n', lo, s)
    if pb >= 0:
        lo = pb + 2
    pf = t.find('\n\n', e, hi)
    if pf >= 0:
        hi = pf
    return 'inline', lo, hi


# ------------------------------------------------------------------------------------------------------------------------------
# a statement of a field in a scope
_SP = r'(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)'
SPELLED = r'(?:%s(?:[\s-]+(?:and[\s]+)?%s)*)' % (_SP, _SP)
FIG = r'(?:\d[\d,.]*|%s)' % SPELLED
RANK_NAME = re.compile(r"(?:Lieut(?:enant)?\.?[\s-]*Col(?:onel)?\.?|Col(?:onel)?\.?|Maj(?:or)?\.?|Capt(?:ain)?\.?|Lieut(?:enant)?\.?|Brig(?:adier)?\.?[\s-]*Gen(?:eral)?\.?|Gen(?:eral)?\.?|Adjt\.?|Surg(?:eon)?\.?)\s+(?:[A-Z][\w.'\u2019-]*\s+){0,3}[A-Z][a-z]{2,}")
COMPANY_OFFICER = re.compile(r"(?:Capt(?:ain)?\.?|Lieut(?:enant)?\.?(?![\s-]*Col)|Lieutenants?)\s+(?:[A-Z][\w.'\u2019-]*\s+){0,3}[A-Z][a-z]{2,}")
SHAPE = {
    'strength': [r'(?<![\d,])%s\s*(?:officers\s+and\s+|enlisted\s+|effective\s+)?(?:men|muskets|rifles|bayonets|sabres|sabers|effectives?|strong|present|aggregate|guns)\b' % FIG,
                 r'(?:strength|numbered|numbering|aggregate|present for duty|effectives?|carried into|took into|taken into|went into|brought into|engaged|for duty|present)[^.;]{0,50}?(?<![\d,])%s(?![\d,])' % FIG],
    'casualties': [r'%s[^.;]{0,25}?(?:killed|wounded|missing|captured|prisoners|casualties)' % FIG, r'(?:killed|wounded|missing|loss|lost|casualties)[^.;]{0,40}?(?<![\d,])%s(?![\d,])' % FIG],
    'horses': [r'%s\s*(?:\w+\s+){0,2}(?:horses?|mules?)' % FIG, r'(?:horses?|mules?)[^.;]{0,30}?(?<![\d,])%s(?![\d,])' % FIG],
    'guns': [r'%s\s+(?:[\w-]+\s+){0,3}(?:guns?|pieces|howitzers?|napoleons?|parrotts?|cannon)\b' % FIG, r'%s\s+(?:[\w-]+\s+){0,2}(?:\d+-?\s?pound(?:er)?s?|\d+-?\s?inch|rifled|smooth-?bores?|rifles)\b' % FIG, r'(?:guns?|pieces|howitzers?|cannon)[^.;]{0,30}?(?<![\d,])%s(?![\d,])' % FIG],
}
SHAPE = {k: [re.compile(x, re.I) for x in v] for k, v in SHAPE.items()}
TABLE_FIG = re.compile(r'(?<![\d,])\d{2,5}(?![\d,])')
TABLE_WORDS = {'strength': re.compile(r'present|effective|aggregate|strength|officers|men\b|engaged|for duty|numbered|muster|inscription', re.I),
               'casualties': re.compile(r'killed|wounded|missing|loss|casualt|captured', re.I), 'horses': re.compile(r'horses|mules', re.I), 'guns': re.compile(r'guns|pieces|howitzer|napoleon|parrott', re.I)}
ENTRY_VOCAB = re.compile(r"\b(?:enl|must|disch|transf|desert|Res|Priv|Corpl|Sergt|Serg|Musician|Wagoner|Drummer|prisoner|exchanged|paroled|mustered|discharged|promoted|detached|furlough|de-?\s?serted|substitute|reenl|re-enl|Pt|Amputation|Excision|Resection|Specs?|Died|Died of)\b", re.I)
SENSE_NOT = re.compile(r"shoe-?makers?|boot-?makers?|booth|bootes|coat[- ]of[- ]arms|address(?:es|ed)?|dress[- ]parade|dressed? (?:the|his|their) (?:line|ranks)|dress(?:ing)? (?:on|to) the|under arms|stack(?:ed|ing)? arms|take up arms|taken up arms|took up arms|in arms\b", re.I)


def entry_grammar(t, s, e):
    """True when the mention stands inside an entry about one soldier (a roster line, a case history): at least three entry words of the roster or case-history vocabulary within 220 characters."""
    seg = t[max(0, s - 220):min(len(t), e + 220)]
    return len(ENTRY_VOCAB.findall(seg)) >= 3


ABBREV = {'col', 'lieut', 'lt', 'maj', 'capt', 'gen', 'brig', 'sergt', 'serg', 'sgt', 'corp', 'corpl', 'cpl', 'co', 'cos', 'com', 'comdg', 'cmdg', 'adjt', 'surg', 'asst', 'regt', 'reg', 'inf', 'cav', 'art', 'batt',
          'btry', 'div', 'vols', 'vol', 'st', 'mr', 'mrs', 'dr', 'hon', 'rev', 'no', 'nos', 'pa', 'pvt', 'gov', 'jr', 'sr', 'ny', 'nj', 'mass', 'conn', 'me', 'vt', 'md', 'va', 'ill', 'ind', 'mich', 'wis', 'minn', 'u', 's', 'c'}
_BOUND = re.compile(r'([.!?])["\u201d\u2019)]?\s+(?=["\u201c\u2018(\[]?[A-Z])')


def _is_boundary(text, m):
    if m.group(1) != '.':
        return True
    w = re.search(r'([A-Za-z]+)$', text[max(0, m.start() - 12):m.start()])
    if not w:
        return True
    tok = w.group(1)
    if len(tok) == 1 or tok.lower() in ABBREV:
        return False
    return True


def sentences(region):
    """[(start, end)] of the sentences of a region (a full stop after an abbreviation or an initial does not end one; a blank line does)."""
    out = []
    for part_start, part in _paragraphs(region):
        last = 0
        for m in _BOUND.finditer(part):
            if _is_boundary(part, m):
                out.append((part_start + last, part_start + m.start() + 1))
                last = m.end()
        out.append((part_start + last, part_start + len(part)))
    return [x for x in out if x[1] > x[0]]


def _paragraphs(region):
    pos = 0
    for blank in re.finditer(r'\n[ \t]*\n', region):
        yield pos, region[pos:blank.start()]
        pos = blank.end()
    yield pos, region[pos:]


CUE = {
    ('arms', 'weapon'): re.compile(r"armed|arming|equipped|issued|exchang|furnished|supplied|provided|received|drew|calibre|caliber|\.5\d|\.6\d|rifled|smooth|springfield|enfield|sharps|spencer|henry|colt|remington|burnside|austrian|lorenz|belgian|whitworth|minie|harper|flint|percussion|buck and ball|new arms|old arms|breech|repeating|revolving|muzzle|small[- ]arms", re.I),
    ('dress', 'headgear'): re.compile(r"wore|wear|worn|dress|uniform|clad|clothed|attire|garb|issued|furnished|supplied|new|old|black|blue|gray|grey|red|white|brown|dark|felt|straw|slouch|forage|hardee|zouave|fez|turban|hats? and|caps? and|bareheaded|headgear", re.I),
    ('dress', None): re.compile(r"wore|wear|worn|dress|uniform|clad|clothed|attire|garb|issued|furnished|supplied|new|old|ragged|tattered|barefoot|shoeless|black|blue|gray|grey|red|white|brown|dark|zouave|lost|left|threw|discarded|carried|carrying|piled|stripped|naked|worn out", re.I),
    ('dress', 'badge'): re.compile(r"badge|insignia|mark|worn|wore|distinguish|emblem|device|sleeve|breast|cap|hat|pinned|sewed|trefoil|corps", re.I),
    ('dress', 'flag_or_instrument'): re.compile(r".", re.I),
}
for _k in list(CUE):
    if CUE[_k].pattern != '.':
        CUE[_k] = re.compile(r'\b(?:%s)' % CUE[_k].pattern, re.I)
SENSE_FLAG = re.compile(r"(?<![\w-])standard(?![\w-])(?!.{0,25}(?:bear|bore|color|flag|staff|regiment|captur|lost|saved|rais))|(?<![\w-])band(?![\w-])(?!.{0,6}(?:play|music|brass|regiment|drum))|instrument(?:s)?\s+of|colors? of (?:the )?(?:\w+ ){0,2}(?:horse|cloth)|(?<!color )(?<!state )(?<!national )(?<!regimental )(?<!the )\bcolors?\b(?= of (?:his|her|their) (?:cheeks|face))", re.I)


FLAGWORD = re.compile(r'(?:flag|colou?rs?|banner|standard|guidon|drum|bugle|fife|band|instrument)', re.I)


def item_hits(region, field, kit_field, frx):
    """Item fields (arms, dress, flag): a word of the field in a sentence that carries a cue of possession, issue, wear or use; the words of another sense do not count."""
    out = []
    kf = kit_field
    cue = CUE.get((field, kf)) or (CUE.get((field, None)) if field == 'dress' else None)
    for a, b in sentences(region):
        sent = region[a:b]
        for m in frx.finditer(sent):
            lo, hi = max(0, m.start() - 40), min(len(sent), m.end() + 40)
            if SENSE_NOT.search(sent[lo:hi]):
                continue
            flaglike = field == 'dress' and kf in (None, '*') and FLAGWORD.match(m.group())     # a gap of every dress field also asks for the colors and instruments: their words need no garment cue
            if field == 'dress' and (kf == 'flag_or_instrument' or flaglike) and SENSE_FLAG.search(sent[max(0, m.start() - 12):m.end() + 40]):
                continue
            if cue is not None and not flaglike and not (cue.search(sent[:m.start()]) or cue.search(sent[m.end():])):
                continue
            out.append((a + m.start(), m.group()))
    return out


def stmt_hits(region, field, kit_field, frx, kind='inline', header=''):
    """[(pos, term)] positions in the region where the field is stated: the words of the field with a figure (a figure field), a rank and a name (an officer or commander field), a word of the item in a
    sentence with a cue (arms, dress, flag); the words of another sense (a trade, a coat of arms, an address) do not count."""
    out = []
    if field in ('commander', 'officer'):
        for m in frx.finditer(region):
            lo, hi = max(0, m.start() - 70), min(len(region), m.end() + 90)
            if field == 'officer':
                if COMPANY_OFFICER.search(region, lo, hi) and re.search(r'\b(?:Co\.|Company|company)\b', region[max(0, lo - 60):hi + 60]):
                    out.append((m.start(), m.group()))
            elif RANK_NAME.search(region, lo, hi) and re.search(r'command|devolv|succeed|assum|took charge|in charge', region[max(0, m.start() - 80):m.end() + 120], re.I):
                out.append((m.start(), m.group()))
        return out
    if field in SHAPE:
        for rx in SHAPE[field]:
            for m in rx.finditer(region):
                if field == 'horses' and re.match(r'horse\s+guards', m.group(), re.I):
                    continue
                out.append((m.start(), m.group()[:20]))
        if not out and kind in ('row', 'heading') and TABLE_FIG.search(region[:600]) and (TABLE_WORDS[field].search(region) or (header and TABLE_WORDS[field].search(header) and len(TABLE_FIG.findall(region[:300])) >= 2)):
            m = TABLE_FIG.search(region[:600])
            out.append((m.start(), 'table'))
        return sorted(set(out))
    return item_hits(region, field, kit_field, frx)


NEXT_REF = re.compile(r"\s*(?:It|They|Its|Their|This|These|The\s+(?:regiment|battalion|battery|brigade|command|division|men|colonel|company|companies|squadron))\b")


def sentence_window(region, s_rel, e_rel):
    """(lo, hi) of the sentence of the mention in a region, widened over the next sentence when that one opens with a pronoun or a word for the body ('It numbered ...', 'The regiment was armed ...')
    or names no other number-and-state ('The orders were to unsling knapsacks, fix bayonets ...': the sentence goes on about the same body)."""
    sents = sentences(region)
    k = next((i for i, (a, b) in enumerate(sents) if a <= s_rel < b), None)
    if k is None:
        return 0, len(region)
    lo, hi = sents[k]
    if k + 1 < len(sents):
        na, nb = sents[k + 1]
        if NEXT_REF.match(region, na) or not scan_designations(region[na:nb]):
            hi = nb
    return lo, hi


HEADER_WORDS = re.compile(r'officers|aggregate|present|effective|strength|for duty|total|killed|wounded|missing|\bmen\b|enlisted|captured|horses|guns|pieces', re.I)


def table_header(text, s, back=4000):
    """The nearest line above a table row that names two or more columns (officers, men, aggregate, present, killed, wounded, missing ...): the header the figures of the row stand under."""
    lo = max(0, s - back)
    seg = text[lo:s]
    best = ''
    for m in re.finditer(r'[^\n]+', seg):
        line = m.group()
        if len(set(w.lower() for w in HEADER_WORDS.findall(line))) >= 2 and len(re.findall(r'\d', line)) < len(line) * 0.4:
            best = line
    return best


def hits_in_sentence(region, s_rel, e_rel, field, kf, frx, kind):
    lo, hi = sentence_window(region, s_rel, e_rel)
    return [(lo + p, w) for p, w in stmt_hits(region[lo:hi], field, kf, frx, kind)]


# a monument inscription is one statement of the unit across its sentences: 'Rigby's Battery A, 1st Maryland Light Artillery ... Losses in Action ... Strength at Gettysburg. Officers 4. Enlisted men 102'
INSCR_CONTEXT = re.compile(r"inscri|monument|tablet|On\s+the\s+(?:front|right|left|rear|reverse|obverse|east|west|north|south)\b|Tribute|Casualties[:.]|Organized\s|Mustered\s+in|Losses\s+in\s+Action|Killed\s+\d|Total\s+\d", re.I)
INSCR_CUE = re.compile(r"(?:[Ee][A-Za-z]{1,3}ective\s+(?:strength|force)|Strength\s+at\s+Gettysburg|(?:Went|Carried|Taken)\s+into\s+(?:the\s+)?(?:action|fight|battle)\s+with|Number\s+(?:engaged|present)|Present\s+at\s+Gettysburg|Present\s+for\s+duty|Engaged[,.]?\s+\d{2,4}\b|Strength[,.]?\s+(?:\d{2,4}|officers))[^\n]{0,60}?\d", re.I)
INSCR_SPAN = 1800


def inscription_hits(text, s, e, gap):
    """For a gap of strength: the figure statements of an inscription that follows the mention within the span, when the mention stands in an inscription block."""
    if not any(f == 'strength' for f, _kf, _rx in gap['fields']):
        return []
    if not INSCR_CONTEXT.search(text[max(0, s - 500):min(len(text), e + INSCR_SPAN)]):
        return []
    out = []
    for m in INSCR_CUE.finditer(text[e:e + INSCR_SPAN]):
        out.append((e + m.start() - s, m.group()[:24]))
    return out


def field_word_near(t, s, e, gap, width=220):
    """The old test: a word of the gap's field within `width` characters of the mention (the eligibility of a set-aside mention for the measured sample)."""
    seg = t[max(0, s - width):min(len(t), e + width)]
    return any(rx.search(seg) for _f, _kf, rx in gap['fields'])


# ------------------------------------------------------------------------------------------------------------------------------
# mentions of a unit in a text, with the rules that set a mention aside
class Reservoir:
    """Seeded uniform sample of a stream (algorithm R) with the total count."""

    def __init__(self, k, seed):
        self.k, self.n, self.items = k, 0, []
        self.rng = random.Random(seed)

    def add(self, item):
        self.n += 1
        if len(self.items) < self.k:
            self.items.append(item)
        else:
            j = self.rng.randrange(self.n)
            if j < self.k:
                self.items[j] = item


def reserve_ok(text, s, e):
    return bool(re.search(r'reserve', text[max(0, s - 25):min(len(text), e + 40)], re.I))


def kind_is_reg(sp):
    return sp['kind'] == 'reg'


def classify_designation(sp, text, n, state, s, e):
    """('accept', form) or ('X1_ARM', why): is the number-and-state mention at s:e the unit of the spec, or another body of the name?"""
    arm = arm_after(text, e)
    lb, la = battery_letters_before(text, s), battery_letters_after(text, e)
    if kind_is_reg(sp) and lb and company_letters_before(text, s):
        lb = ()
    kind = sp['kind']
    if state == 'united states' and arm is None and kind == 'reg':
        return 'X1_ARM', 'a regular regiment of that number is named by its arm'
    if kind == 'reg':
        if sp.get('reserves') and (n, state) == (sp['desig'][0]):
            if not reserve_ok(text, s, e):
                return 'X1_ARM', 'reserves not printed'
        want = sp.get('want', 'inf')
        if lb or la:
            return 'X1_ARM', 'battery letters %s' % (lb or la,)
        if want == 'inf':
            if arm in ('cav', 'heavy', 'art', 'sharp', 'eng'):
                return 'X1_ARM', arm
        elif want == 'cav':
            if arm in ('heavy', 'art', 'sharp', 'eng', 'inf'):
                return 'X1_ARM', arm
        elif want == 'sharp':
            if arm in ('cav', 'heavy', 'art', 'eng', 'inf'):
                return 'X1_ARM', arm
        return 'accept', arm or 'none'
    if kind == 'battery':
        letters = sp['letters']
        got = lb or la
        if got:
            if letters and set(letters) & set(got):
                return 'accept', 'letters'
            return 'X1_ARM', 'other battery %s' % (got,)
        if arm == 'art' and not letters:
            return 'accept', 'numbered battery'
        if arm in ('heavy', 'cav', 'inf', 'sharp', 'eng') or arm is None:
            return 'X1_ARM', 'no battery word' if arm is None else arm
        return 'X1_ARM', 'regiment of artillery without a battery letter'
    return 'X1_ARM', 'no spec'


# ------------------------------------------------------------------------------------------------------------------------------
# the search: candidate cards and set-aside counts per gap
def us_gaps(groups=None):
    """[{'id','group','units','fields': [(field, kit_field, compiled regex)], 'gap'}] of the not_found gaps of the Union groups."""
    out = []
    for g, o in G1.load_gaps():
        if not (g.startswith('us-') or g == 'army-hq'):
            continue
        if groups and g not in groups:
            continue
        fl = []
        for f, kf, rx in G1.gap_field_regexes(o):
            fl.append((f, kf, re.compile(rx, re.I)))
        out.append({'id': o['id'], 'group': g, 'units': G1.gap_units(o), 'fields': fl, 'gap': o})
    return out


def card_key(text, s, e):
    seg = text[max(0, s - 90):e + 90]
    return hashlib.sha1(re.sub(r'[^a-z0-9]+', '', seg.lower())[:150].encode()).hexdigest()[:14]


def sp_reserve_ok(e, sec_n):
    m = re.match(r'^(\d+)(?:st|nd|rd|th) PA Reserves$', e.get('name') or '')
    return bool(m and PA_RESERVES.get(int(m.group(1))) == sec_n)


def own_segments(uid, units, specs):
    """[(rel, start, end, label)] of the texts that are the unit's own: its sections in the state volumes and its own reports of the Official Records."""
    import statevol_index as SI
    e = units[uid]
    out = []
    secs = {}
    try:
        import statevol_find as SV
        idx = SV.index()
        secs = {s['id']: s for s in idx['sections']}
    except Exception:
        pass
    want_n = None
    for t in e.get('search_terms') or []:
        mm = re.match(r'^(\d+) ', RU.nt(t))
        if mm:
            want_n = int(mm.group(1))
            break
    for sid in e.get('state_sections') or []:
        sc = secs.get(sid)
        if not sc:
            continue
        sec_n = sc.get('number')
        if sec_n is None:
            mm = re.match(r'^(\d+) ', RU.nt(sc.get('title_ocr') or ''))
            sec_n = int(mm.group(1)) if mm else None
        if want_n is not None and sec_n is not None and sec_n != want_n and not (sp_reserve_ok(e, sec_n)):
            continue                                  # the plan's mapping names a section of another regiment
        v = SI.VOLUMES[sc['volume']]
        rel = os.path.relpath(os.path.join(SI.RAW_DIR, v['file'] + '_djvu.txt'), ROOT).replace(os.sep, '/')
        out.append((rel, sc['start'], sc['end'], sid))
    own = (e.get('reports') or {}).get('own') or []
    if own:
        import or27_find as F
        for rid in own:
            m = re.match(r'^OR27-(\d)-R\d+$', rid)
            if not m:
                continue
            part = int(m.group(1))
            P = F.get_part(part)
            for r in P.records:
                if r['id'] == rid:
                    src = K.registry()['OR27-%d' % part]
                    out.append((src['local_path'], r['start_offset'], r['end_offset'], rid))
    return out


_ROMAN_ORD = {'i': ('first', '1st'), 'ii': ('second', '2d', '2nd'), 'iii': ('third', '3d', '3rd'), 'v': ('fifth', '5th'), 'vi': ('sixth', '6th'), 'xi': ('eleventh', '11th'), 'xii': ('twelfth', '12th')}


def corps_tokens(uid, units):
    """Words by which the corps of the unit is printed: 'eleventh corps', '11th army corps', 'xi corps'; 'artillery reserve'; 'cavalry corps'."""
    cur, seen = units.get(uid), 0
    while cur and cur.get('level') != 'corps' and seen < 8:
        cur = units.get(cur.get('parent'))
        seen += 1
    if not cur:
        return []
    nm = (cur.get('name') or '').lower()
    m = re.match(r'^([ivx]+) corps$', nm)
    if m and m.group(1) in _ROMAN_ORD:
        return [r'(?:%s)\s+(?:army\s+)?corps' % '|'.join(list(_ROMAN_ORD[m.group(1)]) + [m.group(1)])]
    if 'artillery reserve' in nm:
        return [r'artillery\s+reserve|reserve\s+artillery']
    if 'cavalry' in nm:
        return [r'cavalry\s+(?:corps|division)']
    return []


def context_regex(uid, units, specs):
    own_names = {n.lower() for n in commander_surnames(units[uid])}
    """The words that make a surname the unit's: its corps, the commander of its division, the commander of its artillery brigade, its own designation and those of its regiments."""
    toks = list(corps_tokens(uid, units))
    e = units[uid]
    par = units.get(e.get('parent')) if e else None
    if par:
        for sn in commander_surnames(par):
            if sn.lower() not in own_names:
                toks.append(re.escape(sn))
        gp = units.get(par.get('parent'))
        if gp and gp.get('level') in ('division', 'artillery_brigade'):
            for sn in commander_surnames(gp):
                if sn.lower() not in own_names:
                    toks.append(re.escape(sn))
    for t in e.get('search_terms') or []:
        n = RU.nt(t)
        if re.match(r'^\d+ ', n):
            toks.append(re.escape(t).replace('\\ ', r'\s+'))
    for cid, ce in units.items():
        if ce.get('parent') == uid and ce.get('level') in ('regiment', 'battalion'):
            for t in (ce.get('search_terms') or [])[:2]:
                if re.match(r'^\d+ ', RU.nt(t)) or re.match(r'^[A-Z][a-z]+(?:-[a-z]+)? ', t):
                    toks.append(re.escape(t).replace('\\ ', r'\s+'))
    toks = [x for x in dict.fromkeys(toks) if x]
    return re.compile('|'.join('(?:%s)' % x for x in toks), re.I) if toks else None


# single-regiment histories held whole: every sentence of them is the regiment's own
WHOLE_DOC_OWN = {
    'tmp/library/rosters/MW/historyoftwentyf00curt_djvu.txt': 'us-1c-1d-meredith-24mi',
    'tmp/library/conflicts/C-035/kidd_personalrecollec00kidd.txt': 'us-cav-3d-custer-6mi',
    'tmp/library/rosters/REG/historyoffirstre00sevi_djvu.txt': 'us-2c-3d-smyth-1de',
    'tmp/library/rosters/REG/augustussecond00woodrich_djvu.txt': 'us-6c-3d-eustis-2ri',
    'tmp/library/rosters/REG/briefaccountofse53smit_djvu.txt': 'us-2c-1d-brooke-2de',
    'tmp/library/ws9/MN-1ST-1916__historyoffirstre00minn_djvu.txt': 'us-2c-2d-harrow-1mn',
}
def own_end(text, lo, hi, sp):
    """A section of a state volume may run on into the next regiment's text when the index missed a heading: the own scope ends at the first line that is a heading of another regiment (a short line that
    opens with another number and a state or an arm)."""
    want = {n for n, _st in sp['desig']}
    seg = text[lo:hi]
    for n, st, s_, e_ in scan_designations(seg):
        if s_ < 400 or n in want:
            continue
        ls, le = line_bounds(seg, s_)
        if seg[ls:s_].strip(' \t.,*') == '' and len(seg[ls:le].strip()) <= 70:
            return lo + ls
    return hi


SUBJECT = re.compile(r"\b(?:regiment|regt|battalion|battery|company|companies|command|brigade|we|our|us|men|boys|each man|every man|colonel|squadron|troop|troops)\b", re.I)
RESERVOIR_K = 3000
RULES = collections.OrderedDict([
    ('X0_FORM', 'a passage of the first index (a unit term within 220 characters of a word of the field) in which the unit is named by a form the precision search does not accept as the unit: a bare brigade or division number, a bare surname, a partial designation'),
    ('X1_ARM', 'the number and state are followed by (or are printed with the letters of) another arm: cavalry, artillery, battery, heavy artillery, sharpshooters or engineers of the same number are another body'),
    ('X2_SCOPE', 'the unit is named (full designation, its arm) but the scope the mention governs (the line and the lines of a heading or table row up to the next unit, or the sentence and its neighbours) holds no statement of the field of the gap'),
    ('X2_ITEM', 'the unit is named (full designation, its arm) but the whole passage around the mention (the paragraph, up to 250 characters before and 450 after, or the lines a heading or table row governs) holds no statement of the item of the gap (a word of the item in a sentence with a cue of possession, issue, wear or use); the gaps of arms, dress and flags only'),
    ('X3_ENTRY', 'the mention stands in an entry about one soldier (a roster line, a case history: three or more words of the roster or case-history vocabulary within 220 characters) and the gap is not about officers'),
    ('X7_OWN', 'in a section or report held to be the unit\'s own the unit is not named, so a hit counts only when its sentence has a subject of the regiment (regiment, company, command, brigade, we, our, us, men, colonel ...): a sentence of the book about other bodies is set aside'),
    ('X8_CTX_FIG', 'a card of the context-section search for a figure gap (a section or book of the unit, the lines after a heading, a bare ordinal inside the section of its brigade, the text after a mention) not read: the cards are a seeded sample of which the cards read state nothing of the field for the unit'),
    ('X8_CTX_ITEM', 'a card of the context-section search for an arms, dress or flag gap (a section or book of the unit, the lines after a heading, a bare ordinal inside the section of its brigade, the text after a mention, the badge of the corps) not read: the cards are a seeded sample of which the cards read state nothing of the item for the unit'),
    ('X5_CONTEXT', 'a surname that names a brigade, division or battery has none of the unit\'s own context (its corps, division commander or regiments) within 1,200 characters'),
    ('X2_PHRASE', 'a body named by its function (the Union army, the Confederates, surgeons, musicians): the phrase is in a sentence that holds no word of the field, while the paragraph around it (up to 250 characters before and 450 after) does'),
    ('X6_SELF', 'a body named by its function, whose only word of the field lies inside the matched phrase itself (bugle in bugler, band in bandage): the passage holds no other word of the field'),
    ('X3_ENTRY_HQ3', 'a mention of surgeons, the Confederate medical staff or teamsters (the gaps army-hq:0155-0164) that stands in a soldier\'s entry (a roster line or a case history: three or more words of the roster or case-history vocabulary within 220 characters), however near the word of the field'),
    ('X2_FAR_HQ3', 'a mention of surgeons, the Confederate medical staff or teamsters (the gaps army-hq:0155-0164) outside a soldier\'s entry, whose paragraph holds a word of the field of the gap only more than 100 characters from the mention and not in its sentence'),    ('X3_ENTRY_MUS', 'a mention of musicians, drummers, fifers, buglers or a band (the gap army-hq:0046) that stands in a soldier\'s entry (a roster line or personnel row of one man: a name with his enlistment, muster, promotion, wound or discharge), outside the Official Records volumes, whatever dates the entry carries: it names one man, not the body of musicians'),
    ('X2_NOUNIT_MUS', 'a mention of musicians, drummers, fifers, buglers or a band (the gap army-hq:0046) outside a soldier\'s entry that names no unit in its sentence or within 150 characters, with no word of the campaign (Gettysburg, the hills and towns of the march, a day of 24 June to 16 July 1863, the year 1863) within 800 characters, no sentence on the regulation of bands, and not in an Official Records volume'),
    ('X2_NOORG_MUS', 'a mention of musicians, drummers, fifers, buglers or a band (the gap army-hq:0046) that names a unit but has no word of an organization (regiment, brigade, division, corps, battery, company, band, corps of drums) in its sentence and no word of the campaign within 800 characters, no sentence on the regulation of bands, and is not in an Official Records volume'),
    ('X2_NOANCHOR_MUS', 'a mention of musicians, drummers, fifers, buglers or a band (the gap army-hq:0046) that names a unit and an organization in its sentence but has no word of the campaign within 800 characters, no order language and no sentence on the regulation of bands, and is not in an Official Records volume'),
])


FIGRANK_FIELDS = ('strength', 'casualties', 'horses', 'guns', 'commander', 'officer')


def x2_rule(g):
    """The rule that sets a mention aside for lack of a statement in its scope: X2_SCOPE (sentence and its neighbours) for the figure and rank fields, X2_ITEM (the whole passage) for arms, dress and flags (the sentence scope hid 3 statements in 140 item mentions)."""
    return 'X2_SCOPE' if all(f in FIGRANK_FIELDS for f, _kf, _rx in g['fields']) else 'X2_ITEM'


def scope_hits(region, s_rel, e_rel, f, kf, rx, kind):
    if kind == 'inline' and f in FIGRANK_FIELDS:
        return hits_in_sentence(region, s_rel, e_rel, f, kf, rx, kind)
    return stmt_hits(region, f, kf, rx, kind)


def run_search(scan_path, out_path, groups=None, seed=20261220):
    with open(scan_path, 'rb') as f:
        scan = pickle.load(f)
    specs, units = specs_for(groups)
    gaps = us_gaps(groups)
    gaps_of = collections.defaultdict(list)
    for g in gaps:
        for u in g['units']:
            gaps_of[u].append(g)
    by_desig = collections.defaultdict(list)
    for uid, sp in specs.items():
        if sp['kind'] in ('reg', 'battery'):
            for d in sp['desig']:
                by_desig[d].append(uid)
    canon = {}
    for rel, kind, copies in scan['meta']['docs']:
        canon[rel] = rel
        for c in copies:
            canon[c] = rel
    kinds = {rel: kind for rel, kind, _c in scan['meta']['docs']}
    res = {r: Reservoir(RESERVOIR_K, seed + i) for i, r in enumerate(RULES)}
    counts = collections.defaultdict(lambda: collections.Counter())     # gid -> counter of dispositions
    cards = {}                                                           # key -> card
    seen_sig = {}
    t0 = time.time()
    own = {uid: own_segments(uid, units, specs) for uid in specs if gaps_of.get(uid)}
    for rel0, uid0 in WHOLE_DOC_OWN.items():
        if uid0 in own and rel0 in canon:
            own[uid0].append((rel0, 0, scan['docs'][canon[rel0]]['len'], 'whole'))
    todo = collections.defaultdict(list)                                 # rel -> [('m', uid, n, st, s, e) | ('o', uid, lo, hi, label)]
    for rel, d in scan['docs'].items():
        for n, st, s, e in d['des']:
            for uid in by_desig.get((n, st), ()):
                if gaps_of.get(uid):
                    todo[rel].append(('m', uid, n, st, s, e))
    for uid, segs in own.items():
        for rel, lo, hi, label in segs:
            todo[canon.get(rel, rel)].append(('o', uid, lo, hi, label))
    by_name = collections.defaultdict(list)
    ctx = {}
    for uid, sp in specs.items():
        if sp['kind'] in ('name', 'battery') and gaps_of.get(uid):
            for nm in sp['names']:
                if nm.lower() not in SURNAME_STOP and len(nm) >= 3:
                    by_name[nm].append(uid)
            ctx[uid] = context_regex(uid, units, specs)
    parent_gaps = collections.defaultdict(list)       # brigade or division uid -> gaps of arms and dress items of the units under it
    for g in gaps:
        if not any(f in ('arms', 'dress') for f, _kf, _rx in g['fields']):
            continue
        for u in g['units']:
            cur, k = units.get(u), 0
            while cur and k < 2:
                par = units.get(cur.get('parent'))
                if not par or par.get('level') in ('corps', 'army'):
                    break
                if par['unit_id'] not in specs:
                    specs[par['unit_id']] = unit_spec(par['unit_id'], units)
                if g not in parent_gaps[par['unit_id']]:
                    parent_gaps[par['unit_id']].append(g)
                cur, k = par, k + 1
    for uid in parent_gaps:
        sp = specs[uid]
        for nm in sp['names']:
            if nm.lower() not in SURNAME_STOP and len(nm) >= 3 and uid not in by_name[nm]:
                by_name[nm].append(uid)
        if uid not in ctx:
            ctx[uid] = context_regex(uid, units, specs)
    for rel, d in scan['docs'].items():
        for uid_, s_, e_ in d.get('extra', ()):
            if gaps_of.get(uid_):
                todo[rel].append(('x', uid_, s_, e_))
        for nm, s_, e_, kd_ in d['names']:
            for uid in by_name.get(nm, ()):
                todo[rel].append(('n', uid, nm, s_, e_, kd_))
    elig = collections.Counter()
    for k, (rel, items) in enumerate(sorted(todo.items())):
        if rel not in kinds:                                              # a search over part of the corpus (the recall test)
            continue
        text = read_doc(rel, kinds[rel])
        for it in items:
            if it[0] == 'm':
                _t, uid, n, st, s, e = it
                sp = specs[uid]
                verdict, why = classify_designation(sp, text, n, st, s, e)
                if verdict != 'accept':
                    for g in gaps_of[uid]:
                        if field_word_near(text, s, e, g):
                            counts[g['id']]['X1_ARM'] += 1
                            res['X1_ARM'].add((g['id'], uid, rel, s, e, why))
                    continue
                kind, lo, hi = region_of(text, s, e)
                region = text[lo:hi]
                key0 = card_key(text, s, e)
                entry = None
                hdr = None
                for g in gaps_of[uid]:
                    hits = []
                    for f, kf, rx in g['fields']:
                        if kind == 'inline':
                            hits += scope_hits(region, s - lo, e - lo, f, kf, rx, kind)
                        else:
                            if hdr is None:
                                hdr = table_header(text, s) if len(TABLE_FIG.findall(region[:300])) >= 2 else ''
                            hits += stmt_hits(region, f, kf, rx, kind, hdr)
                    if not hits:
                        hits = [(s - lo + p, w) for p, w in inscription_hits(text, s, e, g)]
                    if not hits:
                        if field_word_near(text, s, e, g) or any(rx.search(region) for _f, _kf, rx in g['fields']):
                            counts[g['id']][x2_rule(g)] += 1
                            res[x2_rule(g)].add((g['id'], uid, rel, s, e, kind))
                        continue
                    if entry is None:
                        entry = entry_grammar(text, s, e)
                    if entry and not any(f == 'officer' for f, _kf, _rx in g['fields']):
                        counts[g['id']]['X3_ENTRY'] += 1
                        res['X3_ENTRY'].add((g['id'], uid, rel, s, e, kind))
                        continue
                    counts[g['id']]['candidate'] += 1
                    ck = (uid, key0)
                    c = cards.get(ck)
                    if c is None:
                        c = cards[ck] = {'uid': uid, 'rel': rel, 's': s, 'e': e, 'kind': kind, 'lo': lo, 'hi': hi, 'form': why, 'gaps': {}}
                    c['gaps'][g['id']] = sorted(set((lo + p, w.lower()) for p, w in hits))[:12]
            elif it[0] == 'x':
                _t, uid, s, e = it
                kind, lo, hi = region_of(text, s, e)
                region = text[lo:hi]
                key0 = card_key(text, s, e)
                for g in gaps_of[uid]:
                    hits = []
                    for f, kf, rx in g['fields']:
                        if kind == 'inline':
                            hits += scope_hits(region, s - lo, e - lo, f, kf, rx, kind)
                        else:
                            hits += stmt_hits(region, f, kf, rx, kind)
                    if not hits:
                        hits = [(s - lo + p, w) for p, w in inscription_hits(text, s, e, g)]
                    if not hits:
                        if field_word_near(text, s, e, g) or any(rx.search(region) for _f, _kf, rx in g['fields']):
                            counts[g['id']][x2_rule(g)] += 1
                            res[x2_rule(g)].add((g['id'], uid, rel, s, e, kind))
                        continue
                    counts[g['id']]['candidate'] += 1
                    ck = (uid, key0)
                    c = cards.get(ck)
                    if c is None:
                        c = cards[ck] = {'uid': uid, 'rel': rel, 's': s, 'e': e, 'kind': kind, 'lo': lo, 'hi': hi, 'form': 'extra', 'gaps': {}}
                    c['gaps'][g['id']] = sorted(set((lo + p, w.lower()) for p, w in hits))[:12]
            elif it[0] == 'n':
                _t, uid, nm, s, e, kd_ = it
                gl_ = list(gaps_of.get(uid, [])) + [g for g in parent_gaps.get(uid, []) if g not in gaps_of.get(uid, [])]
                cx = ctx.get(uid)
                want_battery = specs[uid]['kind'] == 'battery'
                win = text[max(0, s - 1200):min(len(text), e + 1200)]
                if specs[uid]['level'] != 'artillery_brigade' and (kd_ == 'battery') != want_battery:
                    for g in gl_:
                        if field_word_near(text, s, e, g):
                            counts[g['id']]['X1_ARM'] += 1
                            res['X1_ARM'].add((g['id'], uid, rel, s, e, 'name of a %s' % kd_))
                    continue
                if cx is None or not cx.search(win):
                    for g in gl_:
                        if field_word_near(text, s, e, g):
                            counts[g['id']]['X5_CONTEXT'] += 1
                            res['X5_CONTEXT'].add((g['id'], uid, rel, s, e, nm))
                    continue
                kind, lo, hi = region_of(text, s, e, 'inline')
                region = text[lo:hi]
                key0 = card_key(text, s, e)
                for g in gl_:
                    hits = []
                    for f, kf, rx in g['fields']:
                        hits += scope_hits(region, s - lo, e - lo, f, kf, rx, kind)
                    if not hits:
                        hits = [(s - lo + p, w) for p, w in inscription_hits(text, s, e, g)]
                    if not hits:
                        if field_word_near(text, s, e, g) or any(rx.search(region) for _f, _kf, rx in g['fields']):
                            counts[g['id']][x2_rule(g)] += 1
                            res[x2_rule(g)].add((g['id'], uid, rel, s, e, 'name'))
                        continue
                    counts[g['id']]['candidate'] += 1
                    ck = (uid, key0)
                    c = cards.get(ck)
                    if c is None:
                        c = cards[ck] = {'uid': uid, 'rel': rel, 's': s, 'e': e, 'kind': 'name', 'lo': lo, 'hi': hi, 'form': nm, 'gaps': {}}
                    c['gaps'][g['id']] = sorted(set((lo + p, w.lower()) for p, w in hits))[:12]
            else:
                _t, uid, lo, hi, label = it
                if label != 'whole':
                    hi = own_end(text, lo, hi, specs[uid])
                seg = text[lo:hi]
                for g in gaps_of[uid]:
                    hits = []
                    for f, kf, rx in g['fields']:
                        hits += stmt_hits(seg, f, kf, rx, 'own')
                    if hits:
                        sents = sentences(seg)
                        kept = []
                        for h in hits:
                            sent = next((seg[a:b] for a, b in sents if a <= h[0] < b), seg[max(0, h[0] - 150):h[0] + 150])
                            if SUBJECT.search(sent):
                                kept.append(h)
                        if not kept:
                            counts[g['id']]['X7_OWN'] += 1
                            res['X7_OWN'].add((g['id'], uid, rel, lo + hits[0][0], lo + hits[0][0] + 5, label))
                        hits = kept
                    if not hits:
                        counts[g['id']]['own_none'] += 1
                        continue
                    pos = sorted(set(p for p, _w in hits))
                    clusters, cur = [], [pos[0]]
                    for p in pos[1:]:
                        if p - cur[-1] <= 400:
                            cur.append(p)
                        else:
                            clusters.append(cur)
                            cur = [p]
                    clusters.append(cur)
                    for cl in clusters:
                        a = lo + cl[0]
                        key0 = card_key(text, a, a + 10)
                        counts[g['id']]['own_candidate'] += 1
                        ck = (uid, 'own:' + key0)
                        c = cards.get(ck)
                        if c is None:
                            c = cards[ck] = {'uid': uid, 'rel': rel, 's': a, 'e': lo + cl[-1], 'kind': 'own:' + label, 'lo': lo, 'hi': hi, 'form': 'own', 'gaps': {}}
                        c['gaps'][g['id']] = [[lo + p, w.lower()] for p, w in sorted(set(hits)) if cl[0] <= p <= cl[-1]][:12]
        if k % 100 == 0:
            print('search %d/%d docs %.0fs, cards %d' % (k, len(todo), time.time() - t0, len(cards)), flush=True)
    out = {'engine': ENGINE, 'scan': os.path.basename(scan_path), 'seed': seed, 'counts': {g: dict(c) for g, c in counts.items()},
           'rules': {r: {'total': res[r].n, 'sample': res[r].items} for r in RULES}, 'cards': list(cards.values())}
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f)
    print('search done: %d cards; set aside: %s' % (len(cards), {r: res[r].n for r in RULES}))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# bodies no designation names (support troops, the defaults of an army and arm): found by the phrase that names them in a sentence
_UNION = r"(?:union|federal|northern|yankee|loyal)"
_CONF = r"(?:confederate|rebel|southern|secesh)"
PHRASES = collections.OrderedDict([
    ('US.SUP.AMBULANCE', r"ambulance[\s-]+(?:corps|men|drivers?|attendants?|train|service)"),
    ('US.SUP.STRETCHER', r"stretcher[\s-]*bearers?|litter[\s-]*bearers?|bearers? of the wounded|hospital bearers?"),
    ('US.SUP.MEDICAL', r"hospital stewards?|(?:regimental |assistant |acting )?surgeons?|medical (?:officers?|staff|department|corps|men)"),
    ('CS.SUP.MEDICAL', r"%s\s+(?:surgeons?|medical (?:officers?|staff|department))|(?:surgeons?|medical (?:officers?|staff)) of the %s" % (_CONF, _CONF)),
    ('US.SUP.MUSICIAN', r"musicians?|(?:regimental|brigade|brass|field)[\s-]+(?:band|music)|drum(?:mers?|\s+corps)|buglers?|fifers?|trumpeters?"),
    ('US.SUP.PROVOST', r"provost[\s-]+(?:guards?|marshal'?s? guard|brigade)|military police|patrol guards?"),
    ('US.SUP.ENGINEER', r"pioneers?|(?:corps|battalion|brigade|regiment|troops|companies|company) of engineers|engineer (?:corps|battalion|brigade|regiment|troops)|pontoniers?|pontoon (?:train|bridge|corps)|sappers?"),
    ('US.SUP.SIGNAL', r"signal[\s-]+(?:corps|officers?|men|detachment|party|station)|signalmen"),
    ('US.SUP.TEAMSTER', r"teamsters?|wagoners?|muleteers?|wagon[\s-]*(?:masters?|drivers?)|train guards?"),
    ('US.SUP.SUTLER', r"sutlers?"),
    ('US.SUP.ORDNANCE', r"ordnance[\s-]+(?:sergeants?|officers?|department|train|men)"),
    ('default.union.infantry', r"%s\s+(?:infantry|infantrymen|soldiers?|troops|army|regiments|volunteers)|army of the potomac|rank and file" % _UNION),
    ('default.union.xi_corps_german', r"(?:eleventh|11th|xi)\s+(?:army\s+)?corps|germans?\b|dutchmen|german (?:regiments?|troops|soldiers)"),
    ('default.union.officers', r"%s\s+officers|officers of the %s army|shoulder[\s-]?straps" % (_UNION, _UNION)),
    ('default.union.artillery', r"%s\s+(?:artillery|artillerymen|gunners|cannoneers|batteries)" % _UNION),
    ('default.union.cavalry', r"%s\s+(?:cavalry|cavalrymen|troopers)" % _UNION),
    ('default.confederate.infantry', r"%s\s+(?:infantry|infantrymen|soldiers?|troops|army|regiments|volunteers)|army of northern virginia|lee'?s? (?:army|infantry|men)|johnnies|johnny rebs?" % _CONF),
    ('default.confederate.officers', r"%s\s+officers|officers of the %s army" % (_CONF, _CONF)),
    ('default.confederate.artillery', r"%s\s+(?:artillery|artillerymen|gunners|cannoneers|batteries)" % _CONF),
    ('default.confederate.cavalry', r"%s\s+(?:cavalry|cavalrymen|troopers)|stuart'?s? (?:cavalry|horsemen|troopers)" % _CONF),
])
_PHRASE_RX = re.compile('|'.join('(?P<p%d>%s)' % (i, v) for i, v in enumerate(PHRASES.values())), re.I)
_PHRASE_IDS = list(PHRASES)
_PHRASE_GAPS = None


def phrase_one(args):
    rel, kind, gapids = args
    text = read_doc(rel, kind)
    gaps = {g['id']: g for g in us_gaps(['army-hq']) if g['id'] in gapids}
    gaps_of = collections.defaultdict(list)
    for g in gaps.values():
        for u in g['units']:
            gaps_of[u].append(g)
    cards, counts = {}, collections.Counter()
    elig = collections.defaultdict(list)
    for m in _PHRASE_RX.finditer(text):
        uid = next(_PHRASE_IDS[i] for i in range(len(_PHRASE_IDS)) if m.group('p%d' % i))
        s, e = m.start(), m.end()
        if not gaps_of.get(uid):
            continue
        kd, lo, hi = region_of(text, s, e, 'inline')
        region = text[lo:hi]
        key0 = card_key(text, s, e)
        for g in gaps_of[uid]:
            hits = []
            for f, kf, rx in g['fields']:
                hits += hits_in_sentence(region, s - lo, e - lo, f, kf, rx, kd)
            if not hits:
                if any(rx.search(region) for _f, _kf, rx in g['fields']):
                    counts[(g['id'], 'X2_SCOPE')] += 1
                    elig['X2_SCOPE'].append((g['id'], uid, rel, s, e, 'phrase'))
                continue
            counts[(g['id'], 'candidate')] += 1
            c = cards.setdefault((uid, key0), {'uid': uid, 'rel': rel, 's': s, 'e': e, 'kind': 'phrase', 'lo': lo, 'hi': hi, 'form': m.group().lower()[:30], 'gaps': {}})
            c['gaps'][g['id']] = sorted(set((lo + p, w.lower()) for p, w in hits))[:12]
    return rel, list(cards.values()), dict(counts), dict(elig)


def cmd_phrases(procs=4, out_path=None, seed=20261220):
    from multiprocessing import Pool
    gaps = [g['id'] for g in us_gaps(['army-hq']) if g['id'].split(':')[1] >= '0047']
    docs = doc_list()
    items = [(d[0], d[1], gaps) for d in docs]
    cards, counts = [], collections.Counter()
    res = Reservoir(RESERVOIR_K, seed + 99)
    t0 = time.time()
    with Pool(procs) as pool:
        for k, (rel, cs, cn, el) in enumerate(pool.imap_unordered(phrase_one, items, chunksize=1)):
            cards += cs
            for key, v in cn.items():
                counts[key] += v
            for it in el.get('X2_SCOPE', []):
                res.add(it)
            if k % 200 == 0:
                print('phrases %d/%d %.0fs cards %d' % (k, len(items), time.time() - t0, len(cards)), flush=True)
    seen, uniq = set(), []
    for c in cards:
        k = (c['uid'], card_key(read_doc(c['rel']), c['s'], c['e'])) if False else (c['uid'], c['rel'], c['s'])
        if k not in seen:
            seen.add(k)
            uniq.append(c)
    out = {'engine': ENGINE, 'seed': seed, 'counts': {'%s|%s' % k: v for k, v in counts.items()}, 'x2_total': res.n, 'x2_sample': res.items, 'cards': uniq}
    with open(out_path or os.path.join(GS2, 'phrases.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f)
    print('phrases done %.0fs: %d cards, X2 %d' % (time.time() - t0, len(uniq), res.n))


POSITIONAL = {'us-6c-2d-1brig': (r'(?:First|1st|1)\s+Brigade', [r'(?:Second|2d|2nd)\s+Division', r'(?:Sixth|6th|VI)\s+(?:Army\s+)?Corps|Howe'])}
# a unit whose printed form puts a qualifier where the number-and-state designation expects the arm: the 1st Maryland Eastern Shore is printed 'First Regiment Eastern Shore Maryland Volunteers', "1st Reg't Eastern Shore Maryland" and 'First Eastern Shore Regiment'; read over every held text
FORMS = {'us-12c-1d-lockwood-1mdeasternshore': (r"Eastern\s+Shore\s+(?:Maryland|Md\.?|Regiment|Reg'?t\.?|Volunteers|Infantry)", [r"Maryland|Md\.|Wallace|Comegys|Lockwood"])}


def positional_cards(docs, gaps, window=400, table=None, every_text=False):
    """A brigade known only by its place (First Brigade of the Second Division of the Sixth Corps): the words of the place within the window and, in the scope of the mention, a statement of the field.
    With a table of forms (FORMS) and every_text, the printed form is read over every held text."""
    cards = []
    reg = K.registry()
    rels = set()
    for sid, rec in reg.items():
        lp = rec.get('local_path')
        if isinstance(lp, str) and lp.endswith('.txt'):
            rels.add(lp)
    if every_text:
        rels = {rel for rel, kind, copies in docs}
    table = POSITIONAL if table is None else table
    canon = {}
    for rel, kind, copies in docs:
        canon[rel] = (rel, kind)
        for c in copies:
            canon[c] = (rel, kind)
    done = set()
    for lp in sorted(rels):
        if lp not in canon or canon[lp][0] in done:
            continue
        done.add(canon[lp][0])
        rel, kind = canon[lp]
        text = read_doc(rel, kind)
        for uid, (rx, ctxs) in table.items():
            gl = [g for g in gaps if uid in g['units']]
            for m in re.finditer(rx, text):
                win = text[max(0, m.start() - window):m.end() + window]
                if not all(re.search(c, win, re.I) for c in ctxs):
                    continue
                if every_text:
                    # a printed form read as a whole: the field's words anywhere within 1200 characters before and 1500 after (an inscription, a table row and its header, the sentences around)
                    kd, lo, hi = 'inline', max(0, m.start() - 1200), min(len(text), m.end() + 1500)
                else:
                    kd, lo, hi = region_of(text, m.start(), m.end(), 'inline')
                region = text[lo:hi]
                for g in gl:
                    hits = []
                    for f, kf, frx in g['fields']:
                        if every_text:
                            hits += [(mm.start(), mm.group()) for mm in frx.finditer(region)]
                        else:
                            hits += hits_in_sentence(region, m.start() - lo, m.end() - lo, f, kf, frx, kd)
                    if hits:
                        cards.append({'uid': uid, 'rel': rel, 's': m.start(), 'e': m.end(), 'kind': 'positional', 'lo': lo, 'hi': hi, 'form': m.group(), 'gaps': {g['id']: sorted(set((lo + p, w.lower()) for p, w in hits))[:12]}})
    return cards


# ------------------------------------------------------------------------------------------------------------------------------
# the record: cards read, rules measured
def gap_sig2(gap, corpus):
    units = sorted(G1.gap_units(gap))
    return hashlib.sha256('\n'.join([ENGINE, corpus, json.dumps(units), G1.field_regex(gap)]).encode()).hexdigest()[:16]


def load_cards(paths):
    """Every card of the search outputs with its key (unit + hash of the text around it), cards of one passage merged."""
    cards = []
    for p in paths:
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                d = json.load(f)
            cards += d['cards'] if isinstance(d, dict) else d
    byrel = collections.defaultdict(list)
    for c in cards:
        byrel[c['rel']].append(c)
    for rel, cs in byrel.items():
        t = read_doc(rel)
        for c in cs:
            own = c['kind'].startswith('own')
            c['ck'] = c['uid'] + '|' + ('own:' if own else '') + card_key(t, c['s'], c['s'] + 10 if own else c['e'])
    merged = {}
    for c in cards:
        if c['ck'] in merged:
            for g, h in c['gaps'].items():
                merged[c['ck']]['gaps'].setdefault(g, h)
        else:
            merged[c['ck']] = c
    return list(merged.values())


def build_precision(cards, disp, counts, rules, corpus, extra_counts=None, units_per_gap=None):
    """The `precision` section of the record: rules (measured), passages (read), gaps."""
    gaps = {g['id']: g for g in us_gaps()}
    P = {'engine': ENGINE, 'corpus': corpus, 'date': time.strftime('%Y-%m-%d'), 'rules': rules, 'passages': {}, 'gaps': {}}
    by_gap = collections.defaultdict(list)
    for c in cards:
        for g in c['gaps']:
            by_gap[g].append(c)
    for gid, g in gaps.items():
        cks, missing = [], []
        for c in by_gap.get(gid, []):
            d = disp.get(c['ck'])
            if d is None or d['v'] not in ('n', 'u', 'f', 'p', 'l', 'x', 'S'):
                missing.append(c['ck'])
                continue
            cks.append(c['ck'])
            if c['ck'] not in P['passages']:
                P['passages'][c['ck']] = {'source': c['rel'], 'offset': c['s'], 'unit_id': c['uid'], 'verdict': VERDICT_CODE[d['v']], 'reason': d.get('r') or ''}
        sa = {r: n for r, n in ((counts.get(gid) or {}).items()) if r in RULES and n}
        for r, n in (extra_counts or {}).get(gid, {}).items():
            if n:
                sa[r] = sa.get(r, 0) + n
        P['gaps'][gid] = {'sig': gap_sig2(g['gap'], corpus['id']), 'candidates': len(cks) + sum(sa.values()), 'read': len(cks), 'set_aside': sa, 'passages': sorted(cks), 'unread': len(missing)}
    return P


VERDICT_CODE = {'n': 'not_a_statement', 'u': 'not_this_unit', 'f': 'not_this_field', 'p': 'other_period', 'l': 'lead_only', 'x': 'no_figure', 'S': 'not_a_statement'}


# ------------------------------------------------------------------------------------------------------------------------------
# apply: record, scope and note of the gaps of a group
RECORD = G1.RECORD
VERDICT_WORDS = {'not_a_statement': 'give no statement of the field of the unit', 'not_this_unit': 'name another man, body or regiment of the number', 'other_period': 'belong to another campaign or year',
                 'not_this_field': 'state another field', 'lead_only': 'come from a source that is only a lead', 'no_figure': 'give no figure'}
OLD_SENTENCE = re.compile(r'\s*(?:Searched in all held texts|Held texts searched in full)[^\n]*$', re.S)


def rule_text_short(r):
    return {'X0_FORM': 'a bare number, surname or partial designation', 'X1_ARM': 'another arm or battery of the number', 'X2_SCOPE': 'a mention whose scope holds no statement of the field', 'X2_ITEM': 'a mention whose passage holds no statement of the item',
            'X5_CONTEXT': 'a surname without the corps, division or regiments of the unit', 'X8_CTX_FIG': 'a card of the context sections for a figure, not read (a sample was)', 'X8_CTX_ITEM': 'a card of the context sections for an item, not read (a sample was)', 'X3_ENTRY': 'a soldier\'s entry', 'X7_OWN': 'a sentence of a regimental section about other bodies',
            'X2_PHRASE': 'a mention of a body named by its function whose sentence holds no word of the field (the paragraph around it does)', 'X6_SELF': 'a mention whose only word of the field lies inside the matched phrase itself',
            'X3_ENTRY_HQ3': 'a mention in a soldier\'s entry (a roster line or a case history)', 'X2_FAR_HQ3': 'a mention whose paragraph holds the word of the field only more than 100 characters away', 'X3_ENTRY_MUS': 'a mention of musicians in the entry of one man (a roster or personnel line)', 'X2_NOUNIT_MUS': 'a mention of musicians that names no unit and no word of the campaign', 'X2_NOORG_MUS': 'a mention of musicians with a unit but no organization word and no word of the campaign', 'X2_NOANCHOR_MUS': 'a mention of musicians with a unit and an organization but no word of the campaign'}.get(r, r)


def gap_note(old_note, g, rec_gap, passages, rules, corpus, prefix=None, phrase=None):
    """The note of a gap after the precision search: what was kept of the old note (the reasons from the sources; `prefix` replaces it), and what the search found, with counts."""
    keep = prefix if prefix is not None else OLD_SENTENCE.sub('', old_note or '').rstrip()
    verdicts = collections.Counter(passages[ck]['verdict'] for ck in rec_gap['passages'])
    n = rec_gap['read']
    sa = rec_gap['set_aside']
    parts = ['Held texts searched in full (%d files): each mention of the unit by its full designation (number and state as printed, with the arm it names; a battery by its letters or its commander\'s name; a brigade by its '
             'commander\'s name with its corps or regiments near), the unit\'s own sections and reports, and the lines that a heading or a table row of the unit governs.' % corpus['files']]
    if phrase:                                  # a body no designation names (support troops, the defaults of an army and arm): found by the phrases that name it
        parts = ['Held texts searched in full (%d files) for the phrases that name this body by its function (%s): every mention whose passage (the paragraph, up to 250 characters before and 450 after, or the lines a heading governs) holds a word of the field.' % (corpus['files'], phrase)]
    if n:
        why = '; '.join('%d %s' % (v, VERDICT_WORDS[k]) for k, v in sorted(verdicts.items(), key=lambda kv: -kv[1]))
        nl = sum(1 for ck in rec_gap['passages'] if str(passages[ck].get('reason') or '').startswith('entered as line'))
        if nl:
            parts.append('%d passages state something in the words of the field within that scope; all %d were read; %d of them state an item of a unit and are entered as lines (counted below as passages that state another field of the unit), and none of the others states the field for the unit in July 1863 (%s).' % (n, n, nl, why))
        else:
            parts.append('%d passages state something in the words of the field within that scope; all %d were read and none states the field for the unit in July 1863 (%s).' % (n, n, why))
    else:
        parts.append('No mention of the unit has a statement in the words of the field within that scope.')
    if sa:
        bits = ['%d %s' % (c, rule_text_short(r)) for r, c in sorted(sa.items(), key=lambda kv: -kv[1])]
        lo_n = min((rules.get(r) or {}).get('sample', 0) for r in sa)
        hi = max((rules.get(r) or {}).get('upper95', 0) for r in sa)
        parts.append('Further mentions were set aside by classes whose miss rate was measured by reading a random sample of at least %d of each class (none hid a statement of the field for its unit; under %.2f%% at 95%% confidence): %s.' % (lo_n, 100 * hi, '; '.join(bits)))
    return (keep + ' ' if keep else '') + ' '.join(parts)


def _sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def _rule_entry(rid, m, total):
    k, n = m['misses'], m['read']
    lo, hi = clopper_pearson(k, n)
    return {'text': RULES.get(rid, ''), 'population': total, 'sample': n, 'seed': m.get('seed'), 'misses': k, 'lower95': round(lo, 5), 'upper95': round(hi, 5), 'method': 'Clopper-Pearson, two-sided 95%',
            'applies_to': m.get('applies_to', 'every gap'), 'note': m.get('note', '')}


def _write_atomic(path, data, expect_sha):
    """Replace `path` by `data` only when its bytes are still those of expect_sha (another lane edits the same files): re-read the hash immediately before the replace."""
    tmp = path + '.%d.tmp' % os.getpid()
    with open(tmp, 'wb') as f:
        f.write(data)
    if _sha(path) != expect_sha:
        os.remove(tmp)
        return False
    os.replace(tmp, path)
    return True


def error_keys(text):
    """{(code, line id)} of the ERROR lines of a checker run."""
    out = set()
    for ln in text.splitlines():
        m = re.match(r'^\s+ERROR\s+(\S+)\s+line\s+\d+\s+(\S+)', ln)
        if m:
            out.add((m.group(1), m.group(2)))
    return out


def _renumber(plan, group, lines):
    """New lines of a plan carry the id 'NEW:k'; their numbers are taken after the last number of the file as it stands now (another lane appends to the same file), and '{NEW:k}' in a note or patch becomes that number."""
    nums = [int(o['id'].split(':')[1]) for o in lines if isinstance(o.get('id'), str) and o['id'].startswith(group + ':')]
    mx = max(nums) if nums else 0
    mp, news = {}, []
    for o in plan.get('new_lines', []):
        key = o.get('id')
        if isinstance(key, str) and key.startswith('NEW:'):
            nid = '%s:%04d' % (group, mx + 1 + len(mp))
            mp[key] = nid
            o = dict(o, id=nid)
        news.append(o)

    def sub(x):
        if isinstance(x, str):
            for k, v in mp.items():
                x = x.replace('{' + k + '}', v.split(':')[1])
            return x
        if isinstance(x, list):
            return [sub(y) for y in x]
        if isinstance(x, dict):
            return {a: sub(b) for a, b in x.items()}
        return x
    return [sub(o) for o in news], sub(plan.get('note_prefix', {})), sub(plan.get('patch_lines', {})), sub


def cmd_apply(plan_path, scratch_dir):
    """Apply a plan to a group file and to the record: the gaps of the plan are dispositioned by the precision search (scope and note), the units of the plan that now have a line leave their gaps, the new lines are
    appended, both checkers must exit 0 on a scratch copy, and the files are replaced only if they did not change meanwhile."""
    import subprocess
    with open(plan_path, encoding='utf-8') as f:
        plan = json.load(f)
    group = plan['group']
    gpath = os.path.join(K.EV, group + '.jsonl')
    cards = load_cards(plan['cards'])
    disp = {}
    with open(plan['disp'], encoding='utf-8') as f:
        for raw in f:
            o = json.loads(raw)
            disp[o['ck']] = o
    searches = [json.load(open(p, encoding='utf-8')) for p in plan['search']]
    with open(os.path.join(GS2, searches[0]['scan']), 'rb') as f:
        smeta = pickle.load(f)['meta']
    cid, nfiles, nbytes = corpus_id(smeta['docs'])                     # the corpus the search ran over (the scan's list of texts), not the files on disk now
    corpus = {'id': cid, 'files': nfiles, 'bytes': nbytes}
    counts = collections.defaultdict(collections.Counter)
    for sd in searches:
        for gid, v in sd['counts'].items():
            for r, n in v.items():
                if r in RULES and r not in plan.get('promoted_rules', ()):
                    counts[gid][r] += n
    x0 = json.load(open(plan['x0'], encoding='utf-8')) if plan.get('x0') else {'items': []}
    x0c = collections.Counter(i[0] for i in x0['items'])
    measured = json.load(open(plan['rules'], encoding='utf-8'))
    rule_totals = {}
    for sd in searches:
        for r, v in sd['rules'].items():
            rule_totals[r] = max(rule_totals.get(r, 0), v['total'])
    rule_totals['X0_FORM'] = len(x0['items'])
    for attempt in range(3):
        base_sha = _sha(gpath)
        with open(gpath, encoding='utf-8') as f:
            raw_lines = [x.rstrip('\n') for x in f if x.strip()]
        lines = [json.loads(x) for x in raw_lines]
        new_lines, note_prefix, patched, sub_nums = _renumber(plan, group, lines)
        changed = set()
        gaps_by_id = {o['id']: o for o in lines if o.get('type') == 'gap'}
        units = G1.all_units()
        P_gaps, P_pas, used_rules = {}, {}, set()
        for gid in plan['gaps']:
            g = gaps_by_id[gid]
            changed.add(gid)
            orig_units = G1.gap_units(g)
            drop = set(plan.get('drop_units', {}).get(gid, []))
            keep = [u for u in orig_units if u not in drop]
            if g.get('unit_ids') is not None:
                g['unit_ids'] = keep
            else:
                g['unit_id'] = keep[0]
            fams = us_gaps([group])
            spec = next(x for x in fams if x['id'] == gid)
            cks = []
            for c in cards:
                if gid in c['gaps'] and c['uid'] in keep:
                    d = disp.get(c['ck'])
                    if d is None or d['v'] in ('S',):
                        raise SystemExit('card %s of %s has no final verdict (%s)' % (c['ck'], gid, d and d['v']))
                    cks.append(c['ck'])
                    P_pas[c['ck']] = {'source': c['rel'], 'offset': c['s'], 'unit_id': c['uid'], 'verdict': VERDICT_CODE[d['v']], 'reason': sub_nums(d.get('r') or '')}
            sa = {r: n for r, n in counts.get(gid, {}).items() if n}
            if x0c.get(gid):
                sa['X0_FORM'] = x0c[gid]
            used_rules |= set(sa)
            P_gaps[gid] = {'sig': None, 'candidates': len(cks) + sum(sa.values()), 'read': len(cks), 'set_aside': sa, 'passages': sorted(cks), 'units_searched': orig_units, 'units_with_a_line': sorted(drop)}
            g['scope'] = {'index': cid, 'sources': 'all held texts (%d files, %s bytes)' % (nfiles, format(nbytes, ',')), 'sig': G1.gap_sig(g), 'unit_terms': sorted({t for u in keep for t in G1.unit_term_list(units.get(u) or {}, units)}),
                          'field_terms': G1.field_regex(g), 'passages': len(cks) + sum(sa.values()), 'parent_level': 0,
                          'precision': {'engine': ENGINE, 'index': cid, 'sig': gap_sig2(g, cid), 'candidates': len(cks) + sum(sa.values()), 'read': len(cks), 'set_aside': sa}}
            P_gaps[gid]['sig'] = g['scope']['precision']['sig']
            g['note'] = gap_note(g.get('note'), g, P_gaps[gid], P_pas, {r: _rule_entry(r, measured[r], rule_totals.get(r, 0)) for r in set(sa) if r in measured}, corpus, note_prefix.get(gid), plan.get('phrase'))
            import kit_gap_recall_check as RC          # the recall of the search for the field of the gap: scope.recall and the sentence of the note
            RC.stamp(g)
        for gid, units_out in plan.get('drop_only', {}).items():
            g = gaps_by_id[gid]
            if isinstance((g.get('scope') or {}).get('precision'), dict):
                raise SystemExit('drop_only is for gaps without a precision record: %s' % gid)
            keep = [u for u in G1.gap_units(g) if u not in set(units_out)]
            if not keep:
                raise SystemExit('drop_only would empty %s' % gid)
            if g.get('unit_ids') is not None:
                g['unit_ids'] = keep
            else:
                g['unit_id'] = keep[0]
            units_ = G1.all_units()
            g['scope']['unit_terms'] = sorted({t for u in keep for t in G1.unit_term_list(units_.get(u) or {}, units_)})
            g['scope']['sig'] = G1.gap_sig(g)
            if plan.get('note_append', {}).get(gid):
                g['note'] = (g.get('note') or '').rstrip() + ' ' + sub_nums(plan['note_append'][gid])
            changed.add(gid)
        for o in lines:
            if o.get('id') in patched:
                pt = dict(patched[o['id']])
                for fld, pairs in pt.pop('__replace__', {}).items():
                    for a, b in pairs:
                        if a not in (o.get(fld) or ''):
                            raise SystemExit('patch of %s: the text to replace is not in %s: %r' % (o['id'], fld, a[:80]))
                        o[fld] = o[fld].replace(a, b, 1)
                for fld, add in pt.pop('__append__', {}).items():
                    o[fld] = (o.get(fld) or '').rstrip() + ' ' + add
                o.update(pt)
        removed = set(plan.get('remove_gaps', ()))           # a gap whose every unit now has a line (the passage read states the field): the gap line leaves the file
        for gid in removed:
            if gaps_by_id.get(gid) is None:
                raise SystemExit('remove_gaps: %s is not a gap of %s' % (gid, group))
        out_lines = [json.dumps(o, ensure_ascii=False, separators=(',', ':')) if ((o.get('id') in changed and o.get('type') == 'gap') or o.get('id') in patched) else raw for o, raw in zip(lines, raw_lines) if o.get('id') not in removed]
        out_lines += [json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in new_lines]
        data = ''.join(x + '\n' for x in out_lines).encode('utf-8')
        scratch = os.path.join(scratch_dir, group + '.jsonl')
        with open(scratch, 'wb') as f:
            f.write(data)
        rec_path = RECORD
        with gzip.open(rec_path, 'rt', encoding='utf-8') as f:
            rec = json.load(f)
        rec_sha = _sha(rec_path)
        P = rec.setdefault('precision', {'engine': ENGINE, 'rules': {}, 'passages': {}, 'gaps': {}})
        P['engine'], P['date'] = ENGINE, time.strftime('%Y-%m-%d')
        if not P.get('corpus'):
            P['corpus'] = corpus                                       # the corpus of the first search stays at `corpus` (other lanes' apply compares it); later corpora are listed under `corpora`
        P.setdefault('corpora', {})[corpus['id']] = {'files': corpus['files'], 'bytes': corpus['bytes']}
        for r in used_rules:
            if r in measured:
                P['rules'][r] = _rule_entry(r, measured[r], rule_totals.get(r, 0))
        P['passages'].update(P_pas)
        P['gaps'].update(P_gaps)
        rec_scratch = os.path.join(scratch_dir, 'record.json.gz')
        with gzip.GzipFile(rec_scratch, 'wb', mtime=0) as fb:
            fb.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8'))
        # the checkers read the record at its place: run them with the scratch record through the environment of the process
        env = dict(os.environ, KIT_GAP_RECORD=rec_scratch)
        ok = True
        base = None
        for extra in (['--coverage', '--require-complete'], ['--strict']):
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', scratch] + extra, env=env, capture_output=True, text=True)
            print(group, extra, 'exit', r.returncode)
            if r.returncode != 0 and extra == ['--strict']:
                # the strict check also reads the lines other lanes edit: the change must add no error of its own to those already at the file as it stands
                rb = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', gpath, '--strict'], capture_output=True, text=True)
                base = error_keys(rb.stdout)
                mine = error_keys(r.stdout)
                new_errors = sorted(mine - base)
                if not new_errors and mine:
                    print(group, 'strict: %d error(s) stand that are not of this change (%s)' % (len(mine), ', '.join('%s %s' % k for k in sorted(mine))))
                    continue
                print('\n'.join('  new error %s %s' % k for k in new_errors) or r.stdout[-3000:], r.stderr[-1500:])
                ok = False
            elif r.returncode != 0:
                print(r.stdout[-3000:], r.stderr[-1500:])
                ok = False
        if not ok:
            return 1
        done_g = _write_atomic(gpath, data, base_sha)
        with open(rec_scratch, 'rb') as f:
            rdata = f.read()
        done_r = _write_atomic(rec_path, rdata, rec_sha)
        if done_g and done_r:
            print('applied', group, 'gaps', len(plan['gaps']), 'new lines', len(new_lines))
            return 0
        print('a file changed meanwhile; applying again on the new content', done_g, done_r)
    return 2


# ------------------------------------------------------------------------------------------------------------------------------
# context sections: a unit named only by its number inside the narrative of its brigade or division ('the Eleventh' in the Third Brigade's section)
CTX_WINDOW = 8000
_STATE_ALT = '|'.join(v for _k, vs in STATES.items() for v in vs)
BARE_STOP = re.compile(r"[\s,]*(?:regiment|regt\.?|reg\.?)?[\s,]*(?:(?:%s)(?![a-z])|corps|army|division|brigade|battalion|battery|cavalry|artillery|infantry|sharpshooters|engineers|of\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)|day\b|hour|o'clock)" % _STATE_ALT, re.I)


def ordinal_regexes(sp):
    """The bare forms of the unit's number: '11th', '11 th', 'Eleventh' (the number alone, the state not printed)."""
    forms = set()
    for n, _st in sp['desig']:
        forms.add(r"(?<![\d,.$])%d\s?(?:st|nd|rd|th|d)\b" % n)
        for w, v in WORDMAP.items():
            if v == n:
                forms.add(r"(?<![A-Za-z])%s(?![A-Za-z-])" % re.sub(r'\s+', r'[\\s-]+', w))
    return re.compile('|'.join(sorted(forms)), re.I) if forms else None


BARE_BATTERY = re.compile(r"(?<![A-Za-z])(?:the|this|our|my|his)\s+(?:battery|section|guns|pieces)(?![A-Za-z])", re.I)


def context_anchors(uid, units):
    """The commanders' surnames of the unit's parents up to the division (a battery: its own commander and its artillery brigade's)."""
    names, cur, k = set(), units.get(uid), 0
    if units.get(uid, {}).get('level') == 'battery':
        for sn in commander_surnames(units[uid]):
            if sn.lower() not in SURNAME_STOP and len(sn) >= 3:
                names.add(sn)
    while cur and k < 3:
        par = units.get(cur.get('parent'))
        if not par or par.get('level') in ('corps', 'army'):
            break
        for sn in commander_surnames(par):
            if sn.lower() not in SURNAME_STOP and len(sn) >= 3:
                names.add(sn)
        cur, k = par, k + 1
    return names


CTX_HEADMAX = 30000
CTX_KINDS = ('own', 'head', 'ord', 'batt', 'cont', 'corps')
CONT_WINDOW = 5000
PERIOD_RX = re.compile(r'gettysburg|\b1863\b|\bjuly\s+[1-5]\b|\bjune\s+(?:1[5-9]|2\d|30)\b|\bhagerstown\b|\bwilliamsport\b|\bwestminster\b|\bhanover\b', re.I)
PRONOUN_RX = re.compile(r"(?<![A-Za-z])(?:It|Its|They|Their|Itself)(?![A-Za-z])")
BOOK_OWN = ('title page', 'declared title', 'whole')
_SENT_EDGE = re.compile(r'[.!?]["\u201d\u2019)]?\s+(?=["\u201c\u2018(\[]?[A-Z])')


def subject_near(text, pos, reach=400):
    """True when the sentence of text[pos] has a subject of the regiment or battery (SUBJECT)."""
    a = max(0, pos - reach)
    left = text[a:pos]
    cut = [m.end() for m in _SENT_EDGE.finditer(left)]
    a = a + cut[-1] if cut else a
    right = text[pos:pos + reach]
    m = _SENT_EDGE.search(right)
    b = pos + (m.start() + 1 if m else len(right))
    return bool(SUBJECT.search(text[a:b]))
BADGE_WORDS = re.compile(r'badge|trefoil|crescent|lozenge|insignia|maltese|greek cross|diamond|emblem|disk\b|\bstar\b', re.I)
TITLE_DOC_MAX = 2600000


def _clusters(pos, gap=400):
    pos = sorted(set(pos))
    out, cur = [], [pos[0]] if pos else []
    for p in pos[1:]:
        if p - cur[-1] <= gap:
            cur.append(p)
        else:
            out.append(cur)
            cur = [p]
    if cur:
        out.append(cur)
    return out


def _lev1(a, b):
    """True when the two words differ by at most one letter (an OCR slip: 'HaU' for 'Hall', 'Eowley' for 'Rowley')."""
    a, b = re.sub(r'(?<=[a-z])U', 'll', a).lower(), b.lower()           # 'HaU' for 'Hall'
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) < len(b):
        a, b = b, a
    return any(a[:i] + a[i + 1:] == b for i in range(len(a)))


def ordinal_of(uid, units):
    """The ordinal of a brigade among the brigades of its division (the order of the plan's table), of a division among those of its corps (its id: '-2d')."""
    e = units[uid]
    if e.get('level') == 'division':
        m = re.search(r'-(\d)d(?:$|-)', uid)
        return int(m.group(1)) if m else None
    sib = [k for k, v in units.items() if v.get('parent') == e.get('parent') and v.get('level') == 'brigade']
    return sib.index(uid) + 1 if uid in sib and len(sib) < 6 else None


def division_number(uid):
    m = re.search(r'-(\d)d(?:-|$)', uid)
    return int(m.group(1)) if m else None


_REPORT_CACHE = {}


def or_records():
    """[(local_path, record)] of the reports of the Official Records parts held (27-1, 27-2, 27-3)."""
    if not _REPORT_CACHE:
        import or27_find as F
        reg = K.registry()
        out = []
        for part in (1, 2, 3):
            sid = 'OR27-%d' % part
            if sid not in reg:
                continue
            try:
                P = F.get_part(part)
            except Exception:
                continue
            for r in P.records:
                if r.get('kind') == 'report':
                    out.append((reg[sid]['local_path'], r))
        _REPORT_CACHE['r'] = out
    return _REPORT_CACHE['r']


def header_reports(uid, units, specs):
    """The reports of the Official Records whose header (its author, his command, the head of the report) names the unit although the ledger does not list them as its own: a regiment or battery named by its
    designation in the author's command ('Report of Col. X, Eighty-third Pennsylvania Infantry', not 'commanding Third Brigade'); a brigade or division by its commander's surname (an OCR slip allowed) with the
    corps of the unit and the word brigade or division in the first 1,200 characters of the report."""
    sp = specs[uid]
    e = units[uid]
    out = []
    ctok = None
    if sp['kind'] == 'name':
        toks = corps_tokens(uid, units)
        ctok = re.compile('|'.join(toks), re.I) if toks else None
    words = [n for n in sp['names'] if len(n) >= 3 and n.lower() not in SURNAME_STOP]
    for rel, r in or_records():
        scope = r.get('unit_scope') or ''
        if sp['kind'] in ('reg', 'battery'):
            if re.search(r'commanding\s+(?:\w+\s+){0,3}(?:brigade|division|corps|artillery)', scope, re.I) or re.search(r'brig|div', scope[-40:], re.I):
                continue
            for n, st, s_, e_ in scan_designations(scope):
                if (n, st) in sp['desig'] and classify_designation(sp, scope, n, st, s_, e_)[0] == 'accept':
                    out.append((rel, r['start_offset'], r['end_offset'], r['id']))
                    break
        elif ctok is not None:
            if rel not in _DOC_CACHE:
                _DOC_CACHE[rel] = read_doc(rel)
            head = _DOC_CACHE[rel][r['start_offset']:r['start_offset'] + 1200]
            on = ordinal_of(uid, units) if sp['level'] in ('brigade', 'division') else None
            ok = False
            if on:
                forms = r'(?:%s|%d(?:st|d|nd|rd|th))' % (_ONES[on], on)
                if sp['level'] == 'brigade':
                    dn = division_number(uid)
                    ok = bool(dn) and bool(re.search(r'commanding\s+%s\s+brig' % forms, scope, re.I)) and bool(re.search(r'(?:%s|%d(?:st|d|nd|rd|th))\s+div' % (_ONES[dn], dn), head, re.I))
                else:
                    ok = bool(re.search(r'commanding\s+(?:\w+\s+){0,2}%s\s+div' % forms, scope, re.I))
                ok = ok and bool(ctok.search(head))
            if not ok and words:
                last = re.sub(r'[^A-Za-z -]', '', r.get('author') or '').split()
                ok = bool(last) and any(_lev1(last[-1], w) for w in words) and bool(ctok.search(head)) and bool(re.search(r'brig|div' if sp['level'] != 'division' else r'div', head, re.I))
            if ok:
                out.append((rel, r['start_offset'], r['end_offset'], r['id']))
    return out


_DOC_CACHE = {}


def _own_ctx_segments(uid, units, specs):
    """The unit's own segments (own_segments) and, for a brigade or division, the reports of its commander the ledger lists as commander_match: whole, not cut at a heading and not filtered by the subject of a sentence."""
    segs = list(own_segments(uid, units, specs))
    e = units[uid]
    if specs[uid]['kind'] == 'name':
        import or27_find as F
        have = {x[3] for x in segs}
        for rid in (e.get('reports') or {}).get('commander_match') or []:
            m = re.match(r'^OR27-(\d)-R\d+$', rid)
            if not m or rid in have:
                continue
            P = F.get_part(int(m.group(1)))
            for r in P.records:
                if r['id'] == rid:
                    segs.append((K.registry()['OR27-%s' % m.group(1)]['local_path'], r['start_offset'], r['end_offset'], rid))
    have = {x[3] for x in segs}
    segs += [x for x in header_reports(uid, units, specs) if x[3] not in have]
    return segs


def run_context(scan_path, out_path, groups=None, window=CTX_WINDOW, engine_path=None):
    """The context sections: statements in a text the unit is not named in sentence by sentence but whose section is the unit's.
    own   the whole of a section or report held to be the unit's own (the sentence needs no subject of the regiment: 'The loss is 136'), and the reports of the commander of a brigade or division;
    head  the lines that follow a heading naming the unit beyond the 3,000 characters a heading governs, to the next heading of another body (30,000 characters at most);
    ord   'the Eleventh' or 'the battery' inside the section of its brigade, division or battery commander, which opens at a mention of the commander's surname with the word brigade, division or battery;
    batt  a battery named by the possessive of its commander and its state in a list of batteries ('Stevens' (Fifth Maine, six 12-pounders)').
    A card is a cluster of hits (400 characters apart at most) of the field in the section."""
    with open(scan_path, 'rb') as f:
        scan = pickle.load(f)
    specs, units = specs_for(groups)
    gaps = us_gaps(groups)
    gaps_of = collections.defaultdict(list)
    for g in gaps:
        for u in g['units']:
            gaps_of[u].append(g)
    canon = {}
    for rel, kind, copies in scan['meta']['docs']:
        canon[rel] = rel
        for c in copies:
            canon[c] = rel
    kinds = {rel: kind for rel, kind, _c in scan['meta']['docs']}
    skip = collections.defaultdict(list)                   # (uid, canonical rel, gid) -> hit positions of the engine's cards
    if engine_path:
        with open(engine_path, encoding='utf-8') as f:
            for c in json.load(f)['cards']:
                for gid, hl in c['gaps'].items():
                    skip[(c['uid'], canon.get(c['rel'], c['rel']), gid)] += [h[0] for h in hl]
    cards, counts, t0 = {}, collections.defaultdict(collections.Counter), time.time()

    def add(uid, rel, text, lo, hi, g, hits, kind, form):
        """hits: [(pos relative to text[lo:hi], word)]"""
        if kind in ('cont', 'ord', 'head', 'own') and not str(form).startswith('OR27') and all(f in FIGRANK_FIELDS for f, _kf, _rx in g['fields']):
            hits = [x for x in hits if PERIOD_RX.search(text, max(0, lo + x[0] - 2500), lo + x[0] + 2500)]     # a figure of the campaign: the page names Gettysburg, 1863 or a day of the campaign
            if not hits:
                counts[g['id']]['ctx_off_period'] += 1
                return
        pos = sorted(set(p for p, _w in hits))
        sk = skip.get((uid, rel, g['id']), ())
        for cl in _clusters(pos):
            a_, b_ = lo + cl[0], lo + cl[-1]
            if any(a_ - 300 <= q <= b_ + 300 for q in sk):
                counts[g['id']]['ctx_in_engine_card'] += 1
                continue
            key0 = card_key(text, a_, a_ + 10)
            ck = (uid, kind + ':' + key0)
            c = cards.get(ck)
            if c is None:
                c = cards[ck] = {'uid': uid, 'rel': rel, 's': a_, 'e': b_, 'kind': 'ctx:' + kind, 'lo': lo, 'hi': hi, 'form': form, 'gaps': {}}
            c['gaps'][g['id']] = [[lo + p, w.lower()] for p, w in sorted(set(hits)) if cl[0] <= p <= cl[-1]][:12]
            counts[g['id']]['ctx_' + kind] += 1

    def seg_hits(seg, g, kind='own'):
        hits = []
        for f, kf, rx in g['fields']:
            hits += stmt_hits(seg, f, kf, rx, kind)
        return hits

    todo = collections.defaultdict(list)
    # own
    for uid in specs:
        if not gaps_of.get(uid):
            continue
        for rel, lo, hi, label in _own_ctx_segments(uid, units, specs):
            if canon.get(rel, rel) in scan['docs']:
                todo[canon.get(rel, rel)].append(('own', uid, lo, hi, label))
    for rel0, uid0 in WHOLE_DOC_OWN.items():
        if uid0 in specs and gaps_of.get(uid0) and rel0 in canon and canon[rel0] in scan['docs']:
            todo[canon[rel0]].append(('own', uid0, 0, scan['docs'][canon[rel0]]['len'], 'whole'))
    by_desig = collections.defaultdict(list)
    for uid, sp in specs.items():
        if sp['kind'] in ('reg', 'battery') and gaps_of.get(uid):
            for d in sp['desig']:
                by_desig[d].append(uid)
    for rel, d in scan['docs'].items():
        for n, st, s_, e_ in d['des']:
            for uid in by_desig.get((n, st), ()):
                todo[rel].append(('des', uid, n, st, s_, e_))
    anchors = {uid: context_anchors(uid, units) for uid, sp in specs.items() if sp['kind'] in ('reg', 'battery') and gaps_of.get(uid)}
    bare = {uid: (ordinal_regexes(specs[uid]) if specs[uid]['kind'] == 'reg' else BARE_BATTERY) for uid in anchors}
    titled = {}                                          # a source declared with a title that names one body ('Service with the Sixth Wisconsin Volunteers'): the history of that body
    for fn in sorted(os.listdir(K.EV)):
        if not fn.endswith('.jsonl') or fn == 'examples.jsonl':
            continue
        with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
            for raw in f:
                if '"type":"source"' not in raw[:30] and '"type": "source"' not in raw[:30]:
                    continue
                o = json.loads(raw)
                if o.get('local_path') and o.get('title'):
                    titled[o['local_path'].replace(os.sep, '/')] = o['title']
    for sid, r in K.registry().items():
        if r.get('local_path') and r.get('title'):
            titled.setdefault(r['local_path'].replace(os.sep, '/'), r['title'])
    for rp, title in titled.items():
        cr = canon.get(rp)
        if cr is None or cr not in scan['docs'] or scan['docs'][cr]['len'] > TITLE_DOC_MAX:
            continue
        dd = {(n, st) for n, st, _s, _e in scan_designations(title)}
        dd = {x for x in dd if x in by_desig}
        if len(dd) == 1:
            for uid in by_desig[next(iter(dd))]:
                todo[cr].append(('own', uid, 0, scan['docs'][cr]['len'], 'declared title'))
    for rel, d in scan['docs'].items():                  # a book whose title page names one body: the history of that body
        if d['len'] > TITLE_DOC_MAX:
            continue
        early = {(n, st) for n, st, s_, _e in d['des'] if s_ < 4000}
        if len(early) == 1:
            for uid in by_desig.get(next(iter(early)), ()):
                todo[rel].append(('own', uid, 0, d['len'], 'title page'))
    for rel, d in scan['docs'].items():
        if any(x[3] in ('brigade', 'division', 'battery') for x in d['names']):
            todo[rel].append(('names',))
    badge_units = {}                                       # corps token regex -> [(uid, gap)] of the gaps that ask for the badge of the corps
    for uid in specs:
        for g in gaps_of.get(uid, ()):
            if any(f == 'dress' and kf in (None, '*', 'badge') for f, kf, _rx in g['fields']):
                toks = corps_tokens(uid, units)
                if toks:
                    badge_units.setdefault('|'.join(toks), []).append((uid, g))
    badge_rx = {k: re.compile(k, re.I) for k in badge_units}
    if badge_rx:
        for rel in scan['docs']:
            todo[rel].append(('corps',))
    BATT_NUM = r"(?:\d+|one|two|three|four|five|six|eight)[\s-]+(?:\w+[\s-]+)?(?:pound|guns?|pieces|howitzers?|rifles?|parrotts?|napoleons?|inch)"
    for k, (rel, items) in enumerate(sorted(todo.items())):
        text = read_doc(rel, kinds[rel])
        full = None
        for it in items:
            if it[0] == 'own':
                _t, uid, lo, hi, label = it
                for g in gaps_of[uid]:
                    h = seg_hits(text[lo:hi], g)
                    if h and label in BOOK_OWN:                        # a whole book: a hit counts when its sentence has a subject of the unit (the book is about many bodies) and, for a figure, the page is of the campaign
                        h = [x for x in h if subject_near(text, lo + x[0])]
                        if h and all(f in FIGRANK_FIELDS for f, _kf, _rx in g['fields']):
                            h = [x for x in h if PERIOD_RX.search(text, max(0, lo + x[0] - 2500), lo + x[0] + 2500)]
                    if h:
                        add(uid, rel, text, lo, hi, g, h, 'own', label)
            elif it[0] == 'des':
                _t, uid, n, st, s_, e_ = it
                sp = specs[uid]
                verdict, why = classify_designation(sp, text, n, st, s_, e_)
                if sp['kind'] == 'battery' and verdict != 'accept' and why in ('no battery word', 'regiment of artillery without a battery letter'):
                    pre = text[max(0, s_ - 40):s_]
                    post = text[e_:e_ + 80]
                    if (re.search(r"[A-Z][a-z]+['\u2019]s?\s*\(\s*$", pre) or re.search(r"^\s*[,)]", post)) and re.search(BATT_NUM, post, re.I) or (re.search(r"(?:^|[;:(])\s*$", pre) and re.search(r"^\s*,\s*(?:\w+\s+){0,2}(?:\d+|%s)\s+(?:officers|men|guns|horses|pieces|killed|wounded)" % _SP, post, re.I)):
                        for g in gaps_of[uid]:
                            lo, hi = max(0, s_ - 300), min(len(text), e_ + 500)
                            h = seg_hits(text[lo:hi], g, 'inline')
                            if h:
                                add(uid, rel, text, lo, hi, g, h, 'batt', 'commander possessive')
                    continue
                if verdict != 'accept':
                    continue
                if mention_kind(text, s_, e_) != 'heading':
                    # a mention in a sentence: the text that follows it up to the next mention of another body (5,000 characters at most), past the 450 characters an inline mention governs
                    _k, lo0, hi0 = region_of(text, s_, e_)
                    wend = min(len(text), e_ + CONT_WINDOW)
                    mine = {(x, y) for x, y in sp['desig']}
                    for n2, st2, a2, b2 in scan_designations(text[hi0:wend]):
                        if (n2, st2) not in mine and a2 > 0:
                            wend = hi0 + a2
                            break
                    if wend - hi0 < 120:
                        continue
                    for g in gaps_of[uid]:
                        h = seg_hits(text[hi0:wend], g, 'inline')
                        h = [x for x in h if subject_near(text, hi0 + x[0]) or PRONOUN_RX.search(text, max(0, hi0 + x[0] - 160), hi0 + x[0] + 60)]    # the sentence speaks of the body (regiment, battery, we, it, its)
                        if h:
                            add(uid, rel, text, hi0, wend, g, h, 'cont', 'after a mention')
                    continue
                _k, lo, hi = region_of(text, s_, e_)
                seg = text[hi:hi + CTX_HEADMAX]
                cut = None
                for rx in (UNIT_LINE, CAPS_HEAD):
                    m = rx.search(seg)
                    if m and (cut is None or m.start() < cut):
                        cut = m.start()
                end = hi + (len(seg) if cut is None else cut)
                if end - hi < 200:
                    continue
                for g in gaps_of[uid]:
                    h = seg_hits(text[hi:end], g, 'heading')
                    if h:
                        add(uid, rel, text, hi, end, g, h, 'head', 'heading section')
            elif it[0] == 'corps':
                for k_, rx_ in badge_rx.items():
                    for m in rx_.finditer(text):
                        lo = max(0, m.start() - 300)
                        hi = min(len(text), m.end() + 400)
                        seg = text[lo:hi]
                        bm = BADGE_WORDS.search(seg, max(0, m.start() - lo - 150), m.end() - lo + 200)
                        if not bm:
                            continue
                        for uid, g in badge_units[k_]:
                            add(uid, rel, text, lo, hi, g, [(m.start() - lo, bm.group())], 'corps', 'badge of the corps')
            else:
                d = scan['docs'][rel]
                nm = [x for x in d['names'] if x[3] in ('brigade', 'division', 'battery')]
                fulld = sorted((s_, e_) for _n, _st, s_, e_ in d['des'])
                for uid, sns in anchors.items():
                    if not sns or bare[uid] is None:
                        continue
                    mine = [x for x in nm if x[0] in sns]
                    if not mine:
                        continue
                    others = [x[1] for x in nm if x[0] not in sns]
                    seen_end = -1
                    for _nm, s0, _e0, _kd in mine:
                        if s0 < seen_end:
                            continue
                        hi = min(len(text), s0 + window)
                        nxt = [o for o in others if s0 + 20 < o < hi]
                        if nxt:
                            hi = min(nxt)
                        seen_end = hi
                        for m in bare[uid].finditer(text, s0, hi):
                            s_, e_ = m.start(), m.end()
                            if specs[uid]['kind'] == 'reg' and (any(a_ <= s_ < b_ for a_, b_ in fulld if a_ - 2 <= s_ <= b_) or BARE_STOP.match(text, e_)):
                                continue
                            kind, lo, hi2 = region_of(text, s_, e_, 'inline')
                            region = text[lo:hi2]
                            for g in gaps_of[uid]:
                                h = []
                                for f, kf, rx in g['fields']:
                                    h += scope_hits(region, s_ - lo, e_ - lo, f, kf, rx, 'inline')
                                if h:
                                    add(uid, rel, text, lo, hi2, g, h, 'ord', 'context:' + _nm)
        if k % 200 == 0:
            print('context %d/%d docs %.0fs, cards %d' % (k, len(todo), time.time() - t0, len(cards)), flush=True)
    out = {'engine': ENGINE + '-context', 'scan': os.path.basename(scan_path), 'window': window, 'counts': {g: dict(c) for g, c in counts.items()}, 'cards': list(cards.values())}
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f)
    print('context done: %d cards' % len(cards))
    return out


# the recall of the search: statements known to exist (the evidence lines of the union groups) searched for as the gaps are searched
RECALL_FIELDS = ('strength', 'casualties', 'horses', 'guns', 'commander', 'officer', 'arms', 'dress')


def recall_population(groups=None):
    """[{'id','unit','field','kit_field','rel','offset','end','group'}] of evidence lines that a search by unit and field could be asked to find: a unit the engine names (regiment, battery, brigade, division), a text held on disk, a
    quote of the text layer (not a table row read from the scan)."""
    units = G1.all_units()
    reg = K.registry()
    out = []
    for fn in sorted(os.listdir(K.EV)):
        if not fn.endswith('.jsonl') or fn == 'examples.jsonl':
            continue
        grp = fn[:-6]
        if not (grp.startswith('us-')) or (groups and grp not in groups):
            continue
        decl, rows = {}, []
        with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
            for raw in f:
                if not raw.strip():
                    continue
                o = json.loads(raw)
                if o.get('type') == 'source':
                    decl[o['id']] = o
                elif o.get('type') == 'evidence':
                    rows.append(o)
        for o in rows:
            if o.get('field') not in RECALL_FIELDS or o.get('quote_mode') == 'image_row' or o.get('unit_id') not in units or o.get('tier') not in ('documented', 'inferred'):
                continue
            rec = reg.get(o.get('source_id')) or decl.get(o.get('source_id'))
            lp = (rec or {}).get('local_path')
            if not lp or not os.path.isfile(os.path.join(ROOT, lp)) or not isinstance(o.get('offset'), int) or not o.get('quote'):
                continue
            out.append({'id': o['id'], 'unit': o['unit_id'], 'field': o['field'], 'kit_field': o.get('kit_field'), 'rel': lp.replace(os.sep, '/'), 'offset': o['offset'], 'end': o['offset'] + len(o['quote']), 'group': grp})
    return out


def recall_test(n=300, seed=20261221, scan_path=None, groups=None, window=CTX_WINDOW, workdir=None, fields=None, tag=''):
    """A seeded sample of n known statements; for each, a synthetic gap of its unit and field is searched over the text it stands in by the engine alone and by the engine with the context sections; a statement is
    found when a card of the unit has a hit within 1,500 characters of the quote (or its region holds the quote). Returns the record."""
    global us_gaps, specs_for
    pop = recall_population(groups)
    scan_path = scan_path or sorted((os.path.join(GS2, x) for x in os.listdir(GS2) if x.startswith('scan-') and x.endswith('.pkl')), key=os.path.getmtime)[-1]
    with open(scan_path, 'rb') as f:
        scan = pickle.load(f)
    canon = {}
    for rel, kind, copies in scan['meta']['docs']:
        canon[rel] = rel
        for c in copies:
            canon[c] = rel
    pop = [p for p in pop if p['rel'] in canon and (not fields or p['field'] in fields) and unit_spec(p['unit'], G1.all_units())['kind']]
    rng = random.Random(seed)
    sample = rng.sample(pop, min(n, len(pop)))
    workdir = workdir or os.path.join(GS2, 'recall')
    os.makedirs(workdir, exist_ok=True)
    units = G1.all_units()
    sp_all = {u: unit_spec(u, units) for u in sorted({p['unit'] for p in sample})}
    need, surn = needed_designations(sp_all), needed_surnames(sp_all, units)
    mini_docs = sorted({canon[p['rel']] for p in sample})
    kinds0 = {rel: kind for rel, kind, _c in scan['meta']['docs']}
    copies0 = {rel: c for rel, _k, c in scan['meta']['docs']}
    mini = {'meta': {'need': sorted(need), 'surnames': sorted(surn), 'docs': [[d, kinds0[d], copies0[d]] for d in mini_docs]}, 'docs': {}}
    for d in mini_docs:
        r_, v_ = scan_one((d, kinds0[d], need, surn))
        mini['docs'][r_] = v_
    mp = os.path.join(workdir, 'mini-%s%d-%d.pkl' % (tag, seed, n))
    with open(mp, 'wb') as f:
        pickle.dump(mini, f, protocol=4)
    syn = []
    for k, p in enumerate(sample):
        g = {'field': p['field'], 'kit_field': p['kit_field']}
        syn.append({'id': 'T:%04d' % k, 'group': 'T', 'units': [p['unit']], 'fields': [(f, kf, re.compile(rx, re.I)) for f, kf, rx in G1.gap_field_regexes(g)], 'gap': g})
    save = (us_gaps, specs_for)
    try:
        us_gaps = lambda groups=None: syn
        uids = sorted({p['unit'] for p in sample})
        specs_for = lambda groups=None: (dict(sp_all), units)
        r1 = run_search(mp, os.path.join(workdir, 'engine.json'), None)
        r2 = run_context(mp, os.path.join(workdir, 'context.json'), None, window)
    finally:
        us_gaps, specs_for = save
    def found(cards, gid, p):
        for c in cards:
            if canon.get(c['rel'], c['rel']) != canon[p['rel']] or c['uid'] != p['unit'] or gid not in c['gaps']:
                continue
            if any(p['offset'] - 1500 <= pos <= p['end'] + 1500 for pos, _w in c['gaps'][gid]):
                return True
            if c['kind'] in ('heading', 'row') and c['lo'] <= p['offset'] < c['hi']:
                return True
        return False

    def promoted(r, gid, p):
        """X3_ENTRY and X7_OWN are read in full: an item of them near the statement is a card."""
        for rid in ('X3_ENTRY', 'X7_OWN'):
            for g_, u_, rel_, s_, e_, _why in r['rules'][rid]['sample']:
                if g_ == gid and u_ == p['unit'] and canon.get(rel_, rel_) == canon[p['rel']] and p['offset'] - 1500 <= s_ <= p['end'] + 1500:
                    return True
        return False

    def aside(r, gid, p):
        out = []
        for rid in RULES:
            if rid in ('X3_ENTRY', 'X7_OWN'):
                continue
            for g_, u_, rel_, s_, e_, _why in r['rules'][rid]['sample']:
                if g_ == gid and u_ == p['unit'] and canon.get(rel_, rel_) == canon[p['rel']] and p['offset'] - 1500 <= s_ <= p['end'] + 1500:
                    out.append(rid)
                    break
        return out
    res = []
    for k, p in enumerate(sample):
        gid = 'T:%04d' % k
        e = found(r1['cards'], gid, p) or promoted(r1, gid, p)
        by = sorted({kd for kd in CTX_KINDS if found([c for c in r2['cards'] if c['kind'] == 'ctx:' + kd], gid, p)})
        c = e or bool(by)
        res.append(dict(p, engine=e, context=c, by=by, aside=[] if c else aside(r1, gid, p)))
    ne = sum(1 for x in res if x['engine'])
    nb = sum(1 for x in res if x['context'])
    out = {'n': len(res), 'seed': seed, 'fields': fields, 'engine_found': ne, 'both_found': nb, 'engine_ci': clopper_pearson(len(res) - ne, len(res)), 'both_ci': clopper_pearson(len(res) - nb, len(res)), 'lines': res}
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('scan', 'search', 'phrases', 'apply', 'interval', 'context', 'recall'))
    ap.add_argument('--group')
    ap.add_argument('--scan')
    ap.add_argument('--out')
    ap.add_argument('rest', nargs='*')
    ap.add_argument('--procs', type=int, default=4)
    a = ap.parse_args(argv)
    if a.cmd == 'scan':
        cmd_scan(procs=a.procs)
    elif a.cmd == 'apply':
        return cmd_apply(a.rest[0], a.rest[1])
    elif a.cmd == 'phrases':
        cmd_phrases(a.procs)
    elif a.cmd == 'search':
        run_search(a.scan or cmd_scan(), a.out or os.path.join(GS2, 'search.json'), [a.group] if a.group else None)
    elif a.cmd == 'context':
        run_context(a.scan or cmd_scan(), a.out or os.path.join(GS2, 'context.json'), [a.group] if a.group else None, engine_path=a.rest[0] if a.rest else None)
    elif a.cmd == 'recall':
        fl = a.rest[2].split(',') if len(a.rest) > 2 else None
        r = recall_test(int(a.rest[0]) if a.rest else 300, int(a.rest[1]) if len(a.rest) > 1 else 20261221, a.scan, fields=fl, tag=(a.rest[2][:3] if fl else ''))
        with open(a.out or os.path.join(GS2, 'recall.json'), 'w', encoding='utf-8') as f:
            json.dump(r, f)
        print('recall n=%d engine %d (miss CI %.4f-%.4f) engine+context %d (miss CI %.4f-%.4f)' % (r['n'], r['engine_found'], r['engine_ci'][0], r['engine_ci'][1], r['both_found'], r['both_ci'][0], r['both_ci'][1]))
    elif a.cmd == 'interval':
        k, n = int(a.rest[0]), int(a.rest[1])
        lo, hi = clopper_pearson(k, n)
        print('%d misses in %d: 95%% interval %.4f to %.4f' % (k, n, lo, hi))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
