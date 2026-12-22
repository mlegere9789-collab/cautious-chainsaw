"""Full-text search of ALL held sources for the gap lines of the kit evidence (GAP_SEARCH_ALL_SOURCES).

A gap line (type gap, result not_found) says that the record held locally has no statement of a field for a unit. QC 13 found that such a gap can be false because the search that backed it ran over
a few reports (or with the words of another field), while a held source (a regimental history, Battles and Leaders, Clark, a state volume) does say it. This tool re-runs EVERY not_found gap over a
full-text index of every text held under tmp/library and reports each passage that names the gap's unit (its designation in any printed form, its brigade's or commander's name) within 300 characters
of a word of the gap's field (the term list of GAP_TERMS_COVER_FIELD, kit_evidence_qc12.field_terms).

    python3 -I tools/bt/kit_gap_search.py manifest                  the corpus (files, characters, id)
    python3 -I tools/bt/kit_gap_search.py index                     build the SQLite FTS5 index (tmp/mech/gapidx.sqlite)
    python3 -I tools/bt/kit_gap_search.py search [--group G] [--gap ID] [--out FILE]      every candidate passage of the gaps (JSON)
    python3 -I tools/bt/kit_gap_search.py verify [--group G]       re-run and compare with docs/.../ws-kit/gap-search-record.json: exit 1 when a passage has no disposition, a record is stale or a gap lacks one
    python3 -I tools/bt/kit_gap_search.py record --dispositions FILE      write the record (gaps, passages, dispositions) from a search output and a dispositions file

The record (gap-search-record.json) keeps for each gap: sig (a hash of the unit ids, the field terms and the unit terms the gap was run with), the passages (key, source, offset, snippet, unit term, field term) and a
disposition for each (not_this_unit | not_this_field | not_a_statement | no_figure | other_period | lead_only: the source is a lead; a passage that states the field of the unit is a contradiction and is converted to an evidence line, never left standing). The checker
(kit_evidence_qc13.gap_findings) reads the record only; it never runs the index.
"""
import argparse, collections, gzip, hashlib, json, os, re, sqlite3, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_rules as RU
import kit_evidence_qc12 as Q12

LIB = os.path.join(ROOT, 'tmp', 'library')
IDX = os.path.join(ROOT, 'tmp', 'mech', 'gapidx.sqlite')
RECORD = os.path.join(K.BT, 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz')
LEDGERS = os.path.join(K.BT, 'GOVERNANCE', 'library')
CHUNK, STRIDE = 1600, 1100
PROX = 220


# ------------------------------------------------------------------------------------------------------------------------------
# corpus
def corpus_files():
    """[(relpath, kind)] of every held text: every .txt under tmp/library, the *_searchtext.txt.gz of the hOCR volumes (Clark and others), and the local paths of the ledgers and of sources.json that are text."""
    out = {}
    for dp, _dn, fn in os.walk(LIB):
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if f.endswith('.txt'):
                out[rel] = 'txt'
            elif f.endswith('_searchtext.txt.gz'):
                out[rel] = 'gz'
    paths = set()

    def walk(x):
        if isinstance(x, dict):
            lp = x.get('local_path')
            if isinstance(lp, str):
                paths.add(lp)
            for y in x.values():
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    for fn in sorted(os.listdir(LEDGERS)):
        if fn.startswith('acquired') and fn.endswith('.json'):
            with open(os.path.join(LEDGERS, fn), encoding='utf-8') as f:
                walk(json.load(f))
    with open(os.path.join(K.EV, 'sources.json'), encoding='utf-8') as f:
        walk(json.load(f))
    for p in paths:
        if p.endswith('.txt') and os.path.isfile(os.path.join(ROOT, p)):
            out.setdefault(p, 'txt')
    return sorted(out.items())


def read_text(rel, kind):
    p = os.path.join(ROOT, rel)
    if kind == 'gz':
        with gzip.open(p, 'rb') as f:
            return f.read().decode('utf-8', errors='replace')
    with open(p, encoding='utf-8', errors='replace', newline='') as f:
        return f.read()


def manifest():
    files = corpus_files()
    h = hashlib.sha256()
    n = 0
    for rel, kind in files:
        st = os.stat(os.path.join(ROOT, rel))
        h.update(('%s|%d\n' % (rel, st.st_size)).encode())
        n += st.st_size
    return {'id': h.hexdigest()[:12], 'files': len(files), 'bytes': n}


# ------------------------------------------------------------------------------------------------------------------------------
# index
def build_index(corpus=None, idx=None):
    """corpus: [(name, text)] for a test; default: every held text (corpus_files)."""
    idx = idx or IDX
    os.makedirs(os.path.dirname(idx), exist_ok=True)
    if os.path.exists(idx):
        os.remove(idx)
    db = sqlite3.connect(idx)
    db.execute('create table files(id integer primary key, path text, kind text, chars integer)')
    db.execute('create table meta(k text, v text)')
    db.execute('create virtual table chunks using fts5(text, tokenize="unicode61 remove_diacritics 2")')
    db.execute('create table cpos(rowid integer primary key, fid integer, off integer)')
    man = manifest() if corpus is None else {'id': 'test', 'files': len(corpus), 'bytes': sum(len(t) for _n, t in corpus)}
    t0 = time.time()
    rid = 0
    items = [(rel, kind, None) for rel, kind in corpus_files()] if corpus is None else [(n, 'txt', t) for n, t in corpus]
    for fid, (rel, kind, given) in enumerate(items, 1):
        txt = given if given is not None else read_text(rel, kind)
        db.execute('insert into files values (?,?,?,?)', (fid, rel, kind, len(txt)))
        rows, pos = [], []
        for off in range(0, max(1, len(txt)), STRIDE):
            seg = txt[off:off + CHUNK]
            if len(seg.strip()) < 40:
                continue
            rid += 1
            rows.append((rid, seg))
            pos.append((rid, fid, off))
        db.executemany('insert into chunks(rowid, text) values (?,?)', rows)
        db.executemany('insert into cpos values (?,?,?)', pos)
        if fid % 100 == 0:
            db.commit()
            print('  %d files, %d chunks, %.0fs' % (fid, rid, time.time() - t0), flush=True)
    db.execute('insert into meta values (?,?)', ('manifest', json.dumps(man)))
    db.commit()
    db.close()
    print('index %s: %d files, %d chunks, %.0fs' % (man['id'], man['files'], rid, time.time() - t0))


# ------------------------------------------------------------------------------------------------------------------------------
# gap -> terms
def all_units():
    gdoc = K.groups_doc()
    return {u['unit_id']: u for g in gdoc['groups'] for u in g['units']}


def gap_units(gap):
    ids = gap.get('unit_ids') if gap.get('unit_ids') is not None else ([gap['unit_id']] if gap.get('unit_id') else [])
    return [i for i in ids if isinstance(i, str)]


def gap_fields(gap):
    fs = gap.get('fields') if gap.get('fields') is not None else ([gap['field']] if gap.get('field') else [])
    return [f for f in fs if isinstance(f, str)]


def gap_field_regexes(gap):
    """[(field, kit_field, regex)] of the term lists of the fields of the gap; kit_field '*' (every dress field) searches the dress list."""
    out = []
    kf = gap.get('kit_field')
    for f in gap_fields(gap):
        kfs = [kf] if kf not in (None, '*') else [None]
        for k in kfs:
            rx = Q12.field_terms(f, k) if not (kf == '*' and f == 'dress') else Q12.field_terms('dress', None)
            if rx:
                out.append((f, k, rx))
    if not out:
        out = [(f, kf, r'.') for f in gap_fields(gap)]
    return out


def field_regex(gap):
    rxs = gap_field_regexes(gap)
    return '|'.join('(?:%s)' % r for _f, _k, r in rxs)


def unit_term_list(entry, units):
    """The surface forms by which a unit is named: its search terms, its name and printed name, and, for a regiment or battery, its brigade's and division's own name terms (a statement of the brigade is a statement
    that may cover the regiment: it is reported as a parent hit)."""
    terms = list(entry.get('search_terms') or [])
    for k in ('name', 'name_printed'):
        if entry.get(k) and entry[k] not in terms:
            terms.append(entry[k])
    return terms


NUMERIC_FIELDS = ('strength', 'casualties', 'horses', 'guns', 'ammunition')


_NUM = r"(?:\d[\d,]*|(?:one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)\b)"
STATEMENT = {
    # (field, kit_field) -> regex on nt text: a passage that can state the field of the unit (the rest of the term-list hits are 'not_a_statement' by pattern)
    ('arms', 'weapon'): r"enfield|springfield|austrian|lorenz|sharps|spencer|henry rifle|colt|burnside|smooth.?bore|minie|rifle.?musket|musket|carbine|armed with|whitworth|(?:rifles|arms) (?:were )?(?:issued|exchanged|captured)|new arms|old arms|flint|buck and ball",
    ('arms', 'bayonet'): r"bayonet",
    ('arms', 'sidearm_sword'): r"sword|sabre|saber|pistol|revolver|side.?arm|bowie",
    ('strength', None): r"(?:%s)[ ]+(?:\w+ ){0,2}(?:men|muskets|rifles|officers|effectives?|strong|present|aggregate|bayonets|sabres|guns)|(?:effective|present for duty|aggregate|strength|numbered|took into|carried into|went into)[^.]{0,40}%s|(?:%s)[ ]+effective" % (_NUM, _NUM, _NUM),
    ('casualties', None): r"(?:killed|wounded|missing|captured|lost|loss|casualties)[^.]{0,60}%s|%s[^.]{0,40}(?:killed|wounded|missing|captured|lost)" % (_NUM, _NUM),
    ('horses', None): r"horses?[^.]{0,40}%s|%s[^.]{0,30}horses?" % (_NUM, _NUM),
    ('guns', None): r"(?:%s)[ ]+(?:\w+ ){0,3}(?:guns?|pieces|howitzers?|napoleons?|parrotts?|rifles|cannon|batteries|battery)|(?:guns?|pieces|howitzers?)[^.]{0,30}%s" % (_NUM, _NUM),
    ('commander', None): r"command(?:ed|ing|er)|(?:col|lieut|maj|capt|gen|brig)[ ]+\w+|under (?:col|major|captain|lieut|gen)|devolved",
    ('officer', None): r"(?:col|lieut|maj|capt|gen|brig|adjt|surg)[ ]+\w+",
    ('roster', None): r".",
}


def statement_regex(gap_field, kit_field):
    return STATEMENT.get((gap_field, kit_field)) or STATEMENT.get((gap_field, None))


def is_generic(entry):
    """A body that no designation or surname names (stretcher men, musicians, sutlers, 'others'): the index cannot say which passage names it; the gap declares it as skipped."""
    if not entry:
        return True
    terms = ' '.join(unit_term_list(entry, {}))
    if re.search(r'\d', terms):
        return False
    return entry.get('level') in ('group', 'other', 'command', 'detachment', 'headquarters') and not re.search(r"[A-Z][a-z]+['\u2019]s\b", terms)


ARM_WORDS = r'(?:brigade|battalion|battery|batteries|division|command|artillery|regiment|guns|infantry|cavalry|men|corps|legion|squadron|troops)'


def tight_patterns(entry):
    """Regexes on nt() text that name the unit: its designation with the state (as RU.unit_patterns) and, for a body known by a surname only (brigade, battalion, battery, division), the surname followed within one word by an arm word
    ('pegram battalion', 'garnett brigade'): a bare surname is a man, not a unit."""
    out = []
    for p in RU.unit_patterns(entry):
        if re.search(r'\\d|\(\?:', p) or ' ' in p.strip('()'):
            out.append(p)
    words = []
    for t in list(entry.get('search_terms') or []) + [entry.get('name') or '']:
        n = RU.nt(t)
        if re.match(r'^\d', n):
            continue
        for w in n.split(' '):
            if len(w) >= 4 and w not in ('brigade', 'division', 'battery', 'battalion', 'corps', 'army', 'artillery', 'cavalry', 'infantry', 'regiment', 'reserve', 'horse', 'first', 'second', 'third', 'light', 'batteries', 'volunteers'):
                words.append(w)
    for w in dict.fromkeys(words):
        out.append(r'(?<![a-z0-9])%s (?:\w+ ){0,1}%s(?![a-z0-9])' % (re.escape(w), ARM_WORDS))
    return out


def parent_chain(entry, units, up=2):
    out = []
    cur = entry
    for _ in range(up):
        p = units.get(cur.get('parent'))
        if not p or p.get('level') in ('corps', 'army'):
            break
        out.append(p)
        cur = p
    return out


def _num_variants(n):
    ones = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth', 9: 'ninth', 10: 'tenth', 11: 'eleventh', 12: 'twelfth', 13: 'thirteenth', 14: 'fourteenth', 15: 'fifteenth',
            16: 'sixteenth', 17: 'seventeenth', 18: 'eighteenth', 19: 'nineteenth'}
    tens = {20: 'twentieth', 30: 'thirtieth', 40: 'fortieth', 50: 'fiftieth', 60: 'sixtieth', 70: 'seventieth', 80: 'eightieth', 90: 'ninetieth'}
    tw = {2: 'twenty', 3: 'thirty', 4: 'forty', 5: 'fifty', 6: 'sixty', 7: 'seventy', 8: 'eighty', 9: 'ninety'}
    v = ['%d' % n, '%dst' % n, '%dd' % n, '%dnd' % n, '%drd' % n, '%dth' % n]
    if n in ones:
        v.append(ones[n])
    elif n in tens:
        v.append(tens[n])
    elif 20 < n < 100:
        v.append('%s %s' % (tw[n // 10], ones[n % 10]))
    elif n == 100:
        v.append('one hundredth')
    elif 100 < n < 200:
        m = n - 100
        w = ones.get(m) or tens.get(m) or ('%s %s' % (tw[m // 10], ones[m % 10]) if 20 < m < 100 else None)
        if w:
            v.append('one hundred and %s' % w)
            v.append('one hundred %s' % w)
    return v


def fts_unit_query(terms):
    """FTS5 expression for the surface forms of a unit: NEAR(number variant, state word) for a designation, the possessive surname for a commander's name."""
    alts = []
    for t in terms:
        n = RU.nt(t)
        toks = n.split(' ')
        if not toks or not toks[0]:
            continue
        m = re.match(r'^(\d+)(?: (.*))?$', n)
        if m and m.group(2):
            states = {m.group(2)} | set(RU.STATE_ALTS.get(m.group(2), ()))
            if m.group(2) in ('united states', 'us', 'regular', 'regulars'):
                states = {'united states', 'regulars', 'regular', 'infantry'}
            words = {w for s_ in states for w in s_.split(' ') if len(w) >= 3 and not w.isdigit() and w not in ('the', 'new')} | {s_ for s_ in states if s_ in ('new york', 'new jersey', 'new hampshire')}
            words = {w for w in words if ' ' not in w} or words
            if not words:
                continue
            for v in _num_variants(int(m.group(1))):
                for w in sorted(words):
                    alts.append('NEAR("%s" "%s", 6)' % (v, w))
        elif not m:
            words = [w for w in toks if len(w) >= 4 and w not in ('the', 'and', 'div', 'brigade', 'division', 'battery', 'battalion', 'corps', 'army', 'artillery', 'cavalry', 'infantry', 'regiment', 'first', 'second', 'third', 'horse', 'reserve')]
            if words:
                alts.append('(' + ' AND '.join('"%s"' % w for w in words) + ')')
    return ' OR '.join(dict.fromkeys(alts))


def fts_field_query(rx):
    words = set()
    for alt in rx.split('|'):
        w = re.sub(r'\\b|\(\?:|[\\()?.*+^$\[\]{}]|\\d', ' ', alt)
        for tok in re.findall(r'[a-z]{3,}', w.lower()):
            words.add(tok)
    return ' OR '.join('"%s"*' % w for w in sorted(words))


class Searcher:
    def __init__(self, idx=None, units=None):
        self.db = sqlite3.connect(idx or IDX)
        self.units = units if units is not None else all_units()
        self.files = {r[0]: r[1] for r in self.db.execute('select id, path from files')}
        self._uc = {}

    def manifest(self):
        r = self.db.execute("select v from meta where k='manifest'").fetchone()
        return json.loads(r[0]) if r else None

    def unit_chunks(self, uid, field_rx):
        """[(file id, chunk offset, nt text, [match starts])] of the chunks that name the unit AND hold a word of the field (cached per unit and field list for the run)."""
        ck = uid
        if ck in self._uc:
            return self._uc[ck]
        e = self.units[uid]
        uq = fts_unit_query(unit_term_list(e, self.units))
        urx = [re.compile(p) for p in tight_patterns(e)]
        out = []
        if uq and urx:
            for rid, text, fid, off in self.db.execute('select c.rowid, c.text, p.fid, p.off from chunks c join cpos p on p.rowid = c.rowid where chunks match ? ', (uq,)):
                n = RU.nt(text)
                pos = sorted({m.start() for rx in urx for m in rx.finditer(n)})
                if pos:
                    out.append((fid, off, n, pos))
        self._uc[ck] = out
        return out

    def passages(self, uid, field_rx, via, numeric=False):
        self_stmt = getattr(self, 'stmt', None)
        frx = re.compile(field_rx, re.I)
        out, seen = [], {}
        for fid, off, n, pos in self.unit_chunks(uid, field_rx):
            fm = [(m.start(), m.group()) for m in frx.finditer(n)]
            if not fm:
                continue
            for up in pos:
                near = [(abs(a - up), a, w) for a, w in fm if abs(a - up) <= PROX]
                if not near:
                    continue
                _d, a, w = min(near)
                lo, hi = max(0, min(a, up) - 120), min(len(n), max(a, up) + 200)
                snip = n[lo:hi]
                key = hashlib.sha1(re.sub(r'\W+', '', snip)[:160].encode()).hexdigest()[:14]
                if key in seen:
                    seen[key]['also_in'] = sorted((set(seen[key].get('also_in', [])) | {self.files[fid]}) - {seen[key]['source']})
                    continue
                seen[key] = {'key': key, 'source': self.files[fid], 'chunk_offset': off, 'snippet': snip, 'unit_term': n[up:up + 30], 'field_term': w, 'via': via}
                out.append(seen[key])
                if numeric and not re.search(r'\d', n[max(0, a - 80):a + 80]):
                    seen[key]['auto'] = 'no_figure'
                elif self.stmt and not re.search(self.stmt, snip, re.I):
                    seen[key]['auto'] = 'not_a_statement'
        return out

    def gap_passages(self, gap):
        units = self.units
        frx = field_regex(gap)
        numeric = any(f in NUMERIC_FIELDS for f in gap_fields(gap))
        res, seen = [], set()
        self.parent_keys = set()
        sm = [statement_regex(f, gap.get('kit_field') if gap.get('kit_field') != '*' else None) for f in gap_fields(gap)]
        self.stmt = '|'.join('(?:%s)' % x for x in sm if x) if sm and all(sm) else None
        for uid in gap_units(gap):
            e = units.get(uid)
            if not e or is_generic(e):
                continue
            for p in self.passages(uid, frx, 'unit', numeric):
                p = dict(p, unit_id=uid)
                res.append(p)
            for pe in (parent_chain(e, units) if any(f in ('arms', 'dress') for f in gap_fields(gap)) else []):
                if is_generic(pe):
                    continue
                for p in self.passages(pe['unit_id'], frx, 'parent:' + pe['unit_id'], numeric):
                    self.parent_keys.add(p['key'])                 # a statement of the brigade or division is counted (and fingerprinted), not listed: it is not a statement of the unit itself
        return res


def gap_sig(gap):
    units = all_units()
    parts = [json.dumps(sorted(gap_units(gap))), field_regex(gap)]
    for uid in sorted(gap_units(gap)):
        e = units.get(uid) or {}
        parts.append(json.dumps(unit_term_list(e, units), sort_keys=True) + ('G' if is_generic(e) else ''))
    return hashlib.sha256('\n'.join(parts).encode()).hexdigest()[:16]


def load_gaps(group=None, gap_id=None):
    gaps = []
    for fn in sorted(os.listdir(K.EV)):
        if not fn.endswith('.jsonl') or fn == 'examples.jsonl':
            continue
        g = fn[:-6]
        if group and g != group:
            continue
        with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
            for raw in f:
                if raw.strip():
                    o = json.loads(raw)
                    if o.get('type') == 'gap' and o.get('result') == 'not_found' and (not gap_id or o['id'] == gap_id):
                        gaps.append((g, o))
    return gaps


def search_all(group=None, gap_id=None):
    S = Searcher()
    out = {}
    for g, o in load_gaps(group, gap_id):
        ps = S.gap_passages(o)
        out[o['id']] = {'sig': gap_sig(o), 'passages': ps, 'parent': {'n': len(S.parent_keys), 'sha': hashlib.sha1(','.join(sorted(S.parent_keys)).encode()).hexdigest()[:12]}}
        print('%s: %d passages' % (o['id'], len(ps)), file=sys.stderr, flush=True)
    return S.manifest(), out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('manifest', 'index', 'search', 'verify', 'record'))
    ap.add_argument('--group')
    ap.add_argument('--gap')
    ap.add_argument('--out')
    ap.add_argument('--dispositions')
    ap.add_argument('--search')
    a = ap.parse_args(argv)
    if a.cmd == 'manifest':
        print(json.dumps(manifest()))
    elif a.cmd == 'index':
        build_index()
    elif a.cmd == 'search':
        man, res = search_all(a.group, a.gap)
        doc = {'index': man, 'gaps': res}
        if a.out:
            with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(doc, f, ensure_ascii=False, indent=1)
        print('%d gaps, %d passages' % (len(res), sum(len(v['passages']) for v in res.values())))
    elif a.cmd == 'record':
        with open(a.search, encoding='utf-8') as f:
            doc = json.load(f)
        disp = {}
        if a.dispositions and os.path.exists(a.dispositions):
            with open(a.dispositions, encoding='utf-8') as f:
                disp = json.load(f)
        disp = disp if isinstance(disp, dict) else {}
        rec = {'_doc': 'Passages of the held sources that name a gap line\'s unit within %d characters of a word of its field, with the disposition of each (kit_gap_search.py record). The checker reads this file only.' % PROX,
               'index': doc['index'], 'gaps': {}}
        gl = {o['id']: o for _g, o in load_gaps()}
        for gid, v in doc['gaps'].items():
            g = gl[gid]
            sm = [statement_regex(f, g.get('kit_field') if g.get('kit_field') != '*' else None) for f in gap_fields(g)]
            stmt = '|'.join('(?:%s)' % x for x in sm if x) if sm and all(sm) else None
            ps, autos = [], collections.Counter()
            akeys = []
            for p in v['passages']:
                auto = p.get('auto') or ('not_a_statement' if stmt and not re.search(stmt, p['snippet'], re.I) else None)
                dd = disp.get(gid, {}).get(p['key'])
                if dd is None and auto:
                    autos[auto] += 1
                    akeys.append(p['key'])
                    continue
                ps.append(dict({k: p[k] for k in ('key', 'source', 'unit_id', 'via') if k in p}, **(dd or {'verdict': 'open'})))
            rec['gaps'][gid] = {'sig': v['sig'], 'parent': v['parent'], 'auto': {'n': len(akeys), 'by_verdict': dict(autos), 'sha': hashlib.sha1(','.join(sorted(akeys)).encode()).hexdigest()[:12]}, 'passages': ps}
        outp = a.out or RECORD
        with (gzip.GzipFile(outp, 'wb', mtime=0) if outp.endswith('.gz') else open(outp, 'wb')) as fb:
            fb.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8'))
        print('record: %d gaps, %d passages, %d open' % (len(rec['gaps']), sum(len(g['passages']) for g in rec['gaps'].values()), sum(1 for g in rec['gaps'].values() for p in g['passages'] if p.get('verdict') == 'open')))
    elif a.cmd == 'verify':
        rec = json.load(gzip.open(RECORD, 'rt', encoding='utf-8'))
        man, res = search_all(a.group, a.gap)
        bad = 0
        for gid, v in res.items():
            r = rec['gaps'].get(gid)
            if not r or r['sig'] != v['sig']:
                print('STALE or missing record for', gid)
                bad += 1
                continue
            if r.get('parent') != v['parent']:
                print('PARENT passages changed for', gid, r.get('parent'), v['parent'])
                bad += 1
            have = {p['key']: p for p in r['passages']}
            allkeys = {p['key'] for p in v['passages']}
            if len(allkeys) != (r.get('auto') or {}).get('n', 0) + len(have):
                print('PASSAGE COUNT changed for', gid, len(allkeys), (r.get('auto') or {}).get('n', 0) + len(have))
                bad += 1
            for p in v['passages']:
                if p['key'] not in have:
                    continue
                if have[p['key']].get('verdict', 'open') == 'open':
                    print('NO DISPOSITION', gid, p['source'], p['snippet'][:100])
                    bad += 1
        print('verify: %d gaps, %d problems' % (len(res), bad))
        return 1 if bad else 0
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
