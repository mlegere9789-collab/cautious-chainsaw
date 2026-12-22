"""Second generation of the context sections (kit_gap_search2.run_context): the mechanisms added to raise the recall of the gap search (measured by tools/bt/kit_gap_recall.py).

Every mechanism produces cards of kind 'ctx:<name>' in the format of the engine (unit, text, offsets, hits per gap). A card of an ancestor (brigade, division) of the gap's unit carries `units`: the gap units it speaks for.

  rec     the subject of a passage is the body named last before it (recency): a hit of the field belongs to the body whose mention is the nearest before it (a unit by its full designation, a brigade or
          division by its commander's name with the word brigade or division, a nickname), within 6,000 characters and without a heading of another body, a report or a chapter between; the statements
          about a brigade or division of an item field (arms, dress, flags) are statements for the units under it (the gap's units carry the card)
  list    a rank and a name beside a designation in a row, a heading list or a sentence ('Lieut. Col. M. T. Smith, of the Fifty-fifth North Carolina') without a verb of command: the commander and officer fields
  sec     whole sections whose subject the text itself declares (the report of a commander, a book by a commander, a book of one regiment named by its running heads and front matter)
  alias   a brigade or division named by a nickname that a held text ties to it
  table   a table row whose labels the text layer separates from the figures
  item    an item sentence with no cue of possession, issue or wear, found by the vocabulary of the item
"""
import collections, hashlib, json, os, pickle, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_gap_search2 as S
import kit_gap_search as G1

REC_WINDOW = 6000
BREAK_RX = None


def _break_rx():
    global BREAK_RX
    if BREAK_RX is None:
        BREAK_RX = re.compile(r'\n[ \t]*(?:CHAPTER|Chapter|CHAP\.|REPORT OF|Report of|No\. \d+\.)[^\n]{0,60}\n|%s|%s' % (S.UNIT_LINE.pattern, S.CAPS_HEAD.pattern))
    return BREAK_RX


GENERIC_NAME = re.compile(r"(?<![A-Za-z])([A-Z][a-z]{2,14})(?:['\u2019]s?|['\u2019])?[\s,]+(?:\(?[A-Za-z.]{1,12}\)?[\s,]+){0,1}?(Brigade|Division|Corps|Battery|Battalion|Artillery|Legion)\b")
KIND_OF = {'brigade': 'brigade', 'division': 'division', 'corps': 'corps', 'battery': 'battery', 'battalion': 'battalion', 'artillery': 'battery', 'legion': 'brigade'}
RANK_RX = S.RANK_NAME
ITEM_FIELDS = ('arms', 'dress')
FIGURE_FIELDS = ('strength', 'casualties', 'horses', 'guns')
LISTLINE_BACK, LISTLINE_FWD = 170, 230


_EVNAMES = {}


def evidence_names(exclude_pairs, uids, canon=None):
    """{uid: {surname}} of the officers the evidence lines of the commander and officer fields name for each unit: the commanders of a unit that changed hands (acting commanders, successors) and the officers of
    its list. A line whose (unit, text) pair is in exclude_pairs is not read (the recall test leaves out the lines of the sampled statements' own texts)."""
    import kit_evidence_lib as K
    if 'rows' not in _EVNAMES:
        reg = K.registry()
        rows = []
        for fn in sorted(os.listdir(K.EV)):
            if not fn.endswith('.jsonl') or fn == 'examples.jsonl':
                continue
            decl = {}
            with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
                for raw in f:
                    if not raw.strip():
                        continue
                    o = json.loads(raw)
                    if o.get('type') == 'source':
                        decl[o['id']] = o
                    elif o.get('type') == 'evidence' and o.get('field') in ('commander', 'officer') and o.get('quote') and o.get('unit_id'):
                        rec = reg.get(o.get('source_id')) or decl.get(o.get('source_id')) or {}
                        rows.append((o['unit_id'], (rec.get('local_path') or '').replace(os.sep, '/'), o['quote']))
        _EVNAMES['rows'] = rows
    out = collections.defaultdict(set)
    for uid, rel, quote in _EVNAMES['rows']:
        if uid not in uids or (uid, (canon or {}).get(rel, rel)) in exclude_pairs:
            continue
        for m in RANK_RX.finditer(quote):
            w = re.sub(r'[^A-Za-z\'\u2019-]', '', m.group().split()[-1])
            if len(w) >= 4:
                out[uid].add(w)
    return out


def descendants(uid, units):
    out, stack = [], [uid]
    kids = collections.defaultdict(list)
    for k, v in units.items():
        if v.get('parent'):
            kids[v['parent']].append(k)
    while stack:
        u = stack.pop()
        for c in kids.get(u, ()):
            out.append(c)
            stack.append(c)
    return out


def ancestors(uid, units, up=4):
    out, cur, k = [], units.get(uid), 0
    while cur and k < up:
        par = units.get(cur.get('parent'))
        if not par or par.get('level') in ('corps', 'army'):
            break
        out.append(par['unit_id'])
        cur, k = par, k + 1
    return out


class Ctx:
    """What the mechanisms need of the library: the specs of the units with gaps and of their ancestors, the gaps of each, the nicknames."""

    def __init__(self, groups=None, exclude_pairs=(), canon=None):
        self.exclude_pairs = set(exclude_pairs)
        self.specs, self.units = S.specs_for(groups)
        self.gaps = S.us_gaps(groups)
        self.gaps_of = collections.defaultdict(list)
        for g in self.gaps:
            for u in g['units']:
                self.gaps_of[u].append(g)
        self.ancs = set()
        for u in list(self.gaps_of):
            for a in ancestors(u, self.units):
                self.ancs.add(a)
                if a not in self.specs:
                    self.specs[a] = S.unit_spec(a, self.units)
        # ancestors that stand for the units under them (an item gap of a regiment reads the statements about its brigade and division)
        self.anc_of = {}                                  # ancestor uid -> [gap unit uids under it that have an item gap]
        for u in list(self.gaps_of):
            if not any(f in ITEM_FIELDS for g in self.gaps_of[u] for f, _kf, _rx in g['fields']):
                continue
            for a in ancestors(u, self.units):
                self.anc_of.setdefault(a, []).append(u)
                if a not in self.specs:
                    self.specs[a] = S.unit_spec(a, self.units)
        self.by_desig = collections.defaultdict(list)
        self.by_name = collections.defaultdict(list)
        for uid, sp in self.specs.items():
            if uid in self.gaps_of or uid in self.anc_of:
                if sp['kind'] in ('reg', 'battery'):
                    for d in sp['desig']:
                        self.by_desig[d].append(uid)
                for nm in sp['names']:
                    if nm.lower() not in S.SURNAME_STOP and len(nm) >= 3:
                        self.by_name[nm].append(uid)
        try:
            import kit_gap_alias as AL
            self.aliases = AL.aliases_by_unit()
        except Exception:
            self.aliases = {}
        self.cmd_names = evidence_names(self.exclude_pairs, set(self.gaps_of) | set(self.anc_of), canon)
        cnt = collections.Counter()
        for uid_, e_ in self.units.items():
            if e_.get('level') in ('brigade', 'division', 'battery', 'artillery_brigade', 'artillery_battalion'):
                for nm in set(S.commander_surnames(e_)) | set(S.unit_spec(uid_, self.units)['names']):
                    cnt[nm.lower()] += 1
        self.name_count = cnt
        self.pa_ind = {}
        for uid, sp in self.specs.items():
            if sp['kind'] == 'battery' and uid in self.gaps_of and not sp['desig'] and sp['letters']:
                m = re.search(r'(Pennsylvania|Maryland|West Virginia|Michigan)', sp['name'] or '', re.I) or re.search(r'-(pa|md|wv)', uid)
                if m:
                    st = {'pa': 'pennsylvania', 'md': 'maryland', 'wv': 'west virginia'}.get(m.group(1).lower(), m.group(1).lower())
                    self.pa_ind.setdefault(st, []).append(uid)
        self.ctx_rx = {}
        for uid, sp in self.specs.items():
            if sp['kind'] in ('name', 'battery', 'reg') and (uid in self.gaps_of or uid in self.anc_of):
                self.ctx_rx[uid] = S.context_regex(uid, self.units, self.specs)

    def targets(self, uid, field_kinds):
        """[(uid, [gap units it stands for])]: the unit itself when it has gaps; an ancestor for the units under it when they have an item gap."""
        out = []
        if self.gaps_of.get(uid):
            out.append((uid, None))
        if uid in self.anc_of and (field_kinds & set(ITEM_FIELDS)):
            out.append((uid, self.anc_of[uid]))
        return out


_COMMON = set()


def distinctive(nm, cx):
    """A surname that names one body only: not an English word, not one of the surnames the engine already finds too common (kit_common_words.json), borne by one brigade, division or battery of the library."""
    if not _COMMON:
        with open(os.path.join(HERE, 'kit_common_words.json'), encoding='utf-8') as f:
            _COMMON.update(json.load(f))
    n = nm.lower()
    return n not in _COMMON and n not in S_BAD and cx.name_count.get(n, 0) <= 1


def body_events(text, d, cx, rel):
    """[(start, end, key, direct_uids)] of the mentions of bodies in a text, sorted: the units with gaps (and their ancestors) by their designation or name, every other designation and generic 'Surname's brigade'
    as a body that is not ours (it ends the subject of the unit before it)."""
    ev = []
    mine = set()
    for n, st, s_, e_ in d['des']:
        uids = []
        for uid in cx.by_desig.get((n, st), ()):
            sp = cx.specs[uid]
            if S.classify_designation(sp, text, n, st, s_, e_)[0] == 'accept':
                uids.append(uid)
        if uids:
            ev.append((s_, e_, ('d', n, st), tuple(uids)))
            mine.add((s_, e_))
    for uid_, s_, e_ in d.get('extra', ()):
        if uid_ in cx.gaps_of or uid_ in cx.anc_of:
            ev.append((s_, e_, ('x', uid_), (uid_,)))
            mine.add((s_, e_))
    for nm, s_, e_, kd in d['names']:
        uids = []
        win = None
        for uid in cx.by_name.get(nm, ()):
            sp = cx.specs[uid]
            want_battery = sp['kind'] == 'battery'
            if sp['level'] != 'artillery_brigade' and (kd == 'battery') != want_battery:
                continue
            rx = cx.ctx_rx.get(uid)
            if rx is not None and not distinctive(nm, cx):
                if win is None:
                    win = text[max(0, s_ - 1200):min(len(text), e_ + 1200)]
                if not rx.search(win):
                    continue
            uids.append(uid)
        if uids:
            ev.append((s_, e_, ('n', nm, kd), tuple(uids)))
            mine.add((s_, e_))
    for s_, e_, key, uids in bare_name_events(text, cx, mine):
        ev.append((s_, e_, key, tuple(uids)))
        mine.add((s_, e_))
    for s_, e_, key, uids in battery_letter_events(text, cx):
        ev.append((s_, e_, key, tuple(uids)))
        mine.add((s_, e_))
    for s_, e_, key, uids in ocr_designation_events(text, cx, mine):
        ev.append((s_, e_, key, tuple(uids)))
        mine.add((s_, e_))
    for s_, e_, nm, uids in cmd_events(text, cx):
        ev.append((s_, e_, ('c', nm), tuple(uids)))
        mine.add((s_, e_))
    return ev, mine


BATT_LET = re.compile(r"(?:\b([A-Z][a-z]+)['\u2019]s\s+(?:[Bb]attery\s+)?)?\(\s*(?:[Bb]attery\s+)?([A-M])(?:\s*(?:,|and|&)\s*([A-M]))?\s*,\s*(?:(?:First|Second|Third|Fourth|Fifth|Sixth|\d+(?:st|d|nd|rd|th))\s+)?((?:[A-Z][A-Za-z.]+\s?){1,3}?)(?:\s+(?:Light\s+|Independent\s+)*(?:Artillery|Battery|Art\.?))?\s*[,);]")
_STATE_RX = {}


def _state_key(w):
    w = re.sub(r'\s+', ' ', w.strip().rstrip('.'))
    w = re.sub(r'\s+(?:Light\s+|Independent\s+)*(?:Artillery|Battery|Art\.?)$', '', w, flags=re.I)
    for k, vs in S.STATES.items():
        for v in vs:
            if re.fullmatch(v, w, re.I) or re.fullmatch(v, w + '.', re.I):
                return k
    return None


def battery_letter_events(text, cx):
    """A battery of a list of the reports ("Walcott's (C, Massachusetts Artillery, six 12-pounders)", "Knap's battery (E, Pennsylvania, ...)"): the letters and the state name the battery."""
    want = collections.defaultdict(list)
    for uid, sp in cx.specs.items():
        if sp['kind'] == 'battery' and (uid in cx.gaps_of) and sp['letters']:
            for n, st in sp['desig']:
                want[st].append(uid)
    for uid, ex in S._EXTRA_RX.items():
        pass
    if not want and not cx.pa_ind:
        return []
    out = []
    for m in BATT_LET.finditer(text):
        k = _state_key(m.group(4))
        if k is None:
            continue
        letters = {x for x in (m.group(2), m.group(3)) if x}
        uids = [u for u in set(want.get(k, ())) | set(cx.pa_ind.get(k, ())) if letters & set(cx.specs[u]['letters'] or ())]
        if uids:
            out.append((m.start(), m.end(), ('b', k, tuple(sorted(letters))), uids))
    return out


_OCR_FIX = [(re.compile(r'(?<=\d)[lI](?=\d|st\b|d\b|nd\b|rd\b|th\b)'), '1'), (re.compile(r'\bIG(?=th\b)'), '16'), (re.compile(r'\b[lI]st\b'), '1st'), (re.compile(r'(?<=\d\d)1?[lI]8t\b'), '1st'),
            (re.compile(r'(?<=\d)8t\b'), 'st'), (re.compile(r'\b(\d)tli\b'), r'\1th'), (re.compile(r'(?<=\d)tli\b'), 'th'), (re.compile(r'(?<=\d)(?:ih|tb|lh)\b'), 'th')]
_OCRN = {}


def ocr_norm(text):
    """The text with the slips of the text layer in a number-and-ordinal mended (the same length: '14l8t' for '141st', 'IGth' for '16th', 'Ist' for '1st')."""
    if _OCRN.get('k') is not text:
        t = text
        for rx, rep in _OCR_FIX:
            if rep.startswith('\\') or not rep[0].isalnum() or True:
                def sub(m, rep=rep):
                    r = m.expand(rep) if '\\' in rep else rep
                    return (r + m.group()[len(r):])[:len(m.group())] if len(r) < len(m.group()) else r[:len(m.group())]
                t = rx.sub(sub, t)
        _OCRN['k'], _OCRN['v'] = text, t
    return _OCRN['v']


def ocr_designation_events(text, cx, mine):
    """Designations of units with gaps that the scan missed because the text layer damaged the number or the ordinal."""
    nt = ocr_norm(text)
    if nt == text:
        return []
    out = []
    for n, st, s_, e_ in S.scan_designations(nt):
        if (s_, e_) in mine:
            continue
        uids = [u for u in cx.by_desig.get((n, st), ()) if S.classify_designation(cx.specs[u], nt, n, st, s_, e_)[0] == 'accept']
        if uids:
            out.append((s_, e_, ('d', n, st), uids))
    return out


_BARE_RX = {}


def bare_name_events(text, cx, mine):
    """The surname of a brigade or division commander that no other body bears and no English word is ('Pickett', 'Kershaw', 'Pettigrew'), alone, as the reports and the histories name the body by its commander."""
    want = collections.defaultdict(list)
    for uid in set(cx.gaps_of) | cx.ancs:
        sp = cx.specs.get(uid)
        if sp and sp['kind'] == 'name':
            for nm in unit_surnames(uid, cx):
                if len(nm) >= 5 and distinctive(nm, cx):
                    want[nm].append(uid)
    if not want:
        return []
    key = tuple(sorted(want))
    rx = _BARE_RX.get(key)
    if rx is None:
        rx = _BARE_RX[key] = re.compile(r"(?<![A-Za-z])(%s)(?:['\u2019]s?|['\u2019])?(?![A-Za-z])" % '|'.join(sorted((re.escape(w) for w in want), key=len, reverse=True)))
    out = []
    for m in rx.finditer(text):
        if any(a <= m.start() < b for a, b in ()):
            continue
        out.append((m.start(), m.end(), ('s', m.group(1)), want[m.group(1)]))
    return out


_CMD_RX = {}


def cmd_events(text, cx):
    """A rank and the surname of an officer the evidence names for a unit ('Colonel O'Rorke'): the body is the unit when its own context stands within 1,200 characters (or the surname is borne by no other unit)."""
    want = collections.defaultdict(list)
    for uid, ns in cx.cmd_names.items():
        for nm in ns:
            if nm.lower() not in S_BAD:
                want[nm].append(uid)
    if not want:
        return []
    key = tuple(sorted(want))
    rx = _CMD_RX.get(key)
    if rx is None:
        rx = _CMD_RX[key] = re.compile(r"(?<![A-Za-z])(%s)(?![A-Za-z])" % '|'.join(sorted((re.escape(w) for w in want), key=len, reverse=True)))
    out = []
    for m in rx.finditer(text):
        pre = text[max(0, m.start() - 60):m.end()]
        if not RANK_RX.search(pre):
            continue
        uids = []
        win = None
        for uid in want[m.group(1)]:
            r = cx.ctx_rx.get(uid)
            if r is not None and not (len(want[m.group(1)]) == 1 and distinctive(m.group(1), cx)):
                if win is None:
                    win = text[max(0, m.start() - 1200):min(len(text), m.end() + 1200)]
                if not r.search(win):
                    continue
            uids.append(uid)
        if uids:
            out.append((m.start(), m.end(), m.group(1), uids))
    return out


def other_events(text, mine, lo=None, hi=None):
    """The mentions of bodies that are not units with gaps: any number-and-state, any 'Surname's brigade|division|battery|corps'."""
    seg = text if lo is None else text[lo:hi]
    off = lo or 0
    out = []
    for n, st, s_, e_ in S.scan_designations(seg):
        if (s_ + off, e_ + off) not in mine:
            out.append((s_ + off, e_ + off, ('d', n, st), ()))
    for m in GENERIC_NAME.finditer(seg):
        if (m.start() + off, m.end() + off) not in mine:
            out.append((m.start(1) + off, m.end() + off, ('n', m.group(1), KIND_OF[m.group(2).lower()]), ()))
    return out


def _line_start(text, pos):
    return text.rfind('\n', 0, pos) + 1


_FLAT = {}


def flat(text):
    """The text with every single line break a blank (the same length, so every offset stands): a phrase of the item vocabulary ('small arms') is found across the line break of the print."""
    if _FLAT.get('k') is not text:
        _FLAT['k'] = text
        _FLAT['v'] = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
    return _FLAT['v']


def field_hits(text, lo, hi, g):
    """The hits of the gap's fields in text[lo:hi] (positions absolute)."""
    seg = flat(text)[lo:hi]
    out = []
    for f, kf, rx in g['fields']:
        if f in ('commander', 'officer'):
            continue
        for p, w in S.stmt_hits(seg, f, kf, rx, 'inline'):
            out.append((lo + p, w))
    return out


def rank_hits(text, lo, hi):
    return [(m.start(), m.group()[:20]) for m in RANK_RX.finditer(text, lo, hi)]


# item vocabulary: words that say how a body stood as to an item although they are not words of issue, possession or wear ('nearly all of our small arms had been taken from the enemy', 'a very great deficiency in shoes')
CUE_EXTRA = {
    ('arms', None): r"taken|captured|capture|from the enemy|deficien|without|lack|short of|inferior|poor|good|best|bad|condition|quality|serviceable|useless|worthless|loaded|fired|used|carried|bore|bearing|abandon|rifle|musket|fire-?arms|small\s+arms|equipment|weapons?",
    ('dress', None): r"deficien|without|lack|short|supply|supplied|well|badly|barefoot|bare-?footed|ragged|destitute|clothing|clothes|suit|outfit|equipped|shod|poor|good|bad|need|wanting|replaced|replace|distributed|requisition|captured|taken|men\\b|officers\\b|troops|soldiers|division|brigade|regiment|company|companies|number|half|fourth|third|many|most|\\ball\\b|none",
}
CUE_FIELDS = {('arms', 'weapon'): 'arms', ('arms', 'bayonet'): 'arms', ('arms', 'sidearm_sword'): 'arms', ('dress', 'headgear'): 'dress', ('dress', 'badge'): 'dress', ('dress', None): 'dress'}


ITEM_VOCAB = [os.environ.get('CTX2_NOITEM') != '1']


class _SpaceTolerant:
    """The cue words of the items of the engine, with a blank read as any run of blanks: the text layer of some prints has two blanks between words ('small  arms')."""

    def __enter__(self):
        self.save = dict(S.CUE)
        for k, rx in self.save.items():
            if rx.pattern != '.':
                pat = rx.pattern.replace('[- ]', '[-\\s]+').replace(' ', '\\s+')
                if ITEM_VOCAB[0] and k in CUE_FIELDS:
                    pat = pat.rstrip(')') + '|' + CUE_EXTRA[(CUE_FIELDS[k], None)].replace(' ', '\\s+') + ')' if pat.endswith(')') else pat + '|' + CUE_EXTRA[(CUE_FIELDS[k], None)]
                S.CUE[k] = re.compile(pat, re.I)
        if ITEM_VOCAB[0]:
            for fk, f in (('bayonet', 'arms'), ('sidearm_sword', 'arms')):
                S.CUE[(f, fk)] = re.compile(r'\b(?:%s)' % CUE_EXTRA[(f, None)].replace(' ', '\\s+'), re.I)
            for fk in ('shoes', 'coat', 'trousers', 'shirt', 'sash', 'accoutrements', 'pack_state'):
                S.CUE[('dress', fk)] = re.compile(r'\b(?:%s|wore|wear|worn|dress|uniform|clad|clothed|issued|furnished|supplied|new|old)' % CUE_EXTRA[('dress', None)].replace(' ', '\\s+'), re.I)
        return self

    def __exit__(self, *a):
        S.CUE.clear()
        S.CUE.update(self.save)


def run(scan_path, out_path, groups=None, window=REC_WINDOW, mech=('rec', 'list', 'sec', 'oob', 'army'), only_docs=None, engine_cards=None, verbose=True, exclude_pairs=(), keep=None):
    t0 = time.time()
    with open(scan_path, 'rb') as f:
        scan = pickle.load(f)
    canon = {}
    for rel, kind, copies in scan['meta']['docs']:
        canon[rel] = rel
        for c in copies:
            canon[c] = rel
    kinds = {rel: kind for rel, kind, _c in scan['meta']['docs']}
    cx = Ctx(groups, {(u, canon.get(r, r)) for u, r in exclude_pairs}, canon)
    cards, counts = {}, collections.defaultdict(collections.Counter)
    BR = _break_rx()

    def add(uid, rel, text, lo, hi, g, hits, kind, form, stands=None):
        pos = sorted(set(p for p, _w in hits))
        for cl in S._clusters(pos):
            a_, b_ = cl[0], cl[-1]
            key0 = S.card_key(text, a_, a_ + 10)
            ck = (uid, kind + ':' + key0)
            c = cards.get(ck)
            if c is None:
                c = cards[ck] = {'uid': uid, 'rel': rel, 's': a_, 'e': b_, 'kind': 'ctx:' + kind, 'lo': lo, 'hi': hi, 'form': form, 'gaps': {}}
                if stands is not None:
                    c['units'] = sorted(stands)
            c['gaps'][g['id']] = [[p, w.lower()] for p, w in sorted(set(hits)) if cl[0] <= p <= cl[-1]][:12]
            if stands is not None:
                c['units'] = sorted(set(c.get('units', [])) | set(stands))
            counts[g['id']]['ctx2_' + kind] += 1

    add.cards, add.counts = cards, counts
    docs = [r for r in sorted(scan['docs']) if (only_docs is None or r in only_docs)]
    _st = _SpaceTolerant().__enter__()
    for k, rel in enumerate(docs):
        d = scan['docs'][rel]
        if not (d['des'] or d['names'] or d.get('extra')) and 'army' not in mech:
            continue
        text = S.read_doc(rel, kinds[rel])
        ev, mine = body_events(text, d, cx, rel)
        if not ev and 'sec' not in mech and 'army' not in mech:
            continue
        ev.sort()
        # generic other-body events only where they matter: between a unit event and the hits after it (looked up lazily per window)
        if 'rec' in mech and ev:
            _rec(text, rel, ev, mine, cx, add, window, counts, BR)
        if 'list' in mech:
            if ev:
                _list(text, rel, ev, mine, cx, add)
            _cmdname(text, rel, cx, add)
        if 'oob' in mech:
            _oob(text, rel, cx, add)
            _statecarry(text, rel, cx, add)
        if 'sec' in mech:
            _sec(text, rel, d, cx, add, canon, kinds)
        if 'army' in mech:
            _army(text, rel, cx, add)
        if verbose and k % 200 == 0:
            print('ctx2 %d/%d docs %.0fs cards %d' % (k, len(docs), time.time() - t0, len(cards)), flush=True)
    _st.__exit__()
    per_gap = collections.defaultdict(collections.Counter)          # gap id -> kind -> number of cards (a card that stands for several gaps counts for each)
    for c in cards.values():
        for gid in set(c['gaps']) | set(c.get('gap_ids', ())):
            per_gap[gid][c['kind']] += 1
    kept = [c for c in cards.values() if keep is None or c['kind'][4:] in keep]
    out = {'engine': S.ENGINE + '-ctx2', 'scan': os.path.basename(scan_path), 'mech': list(mech), 'counts': {g: dict(c) for g, c in counts.items()}, 'per_gap': {g: dict(c) for g, c in per_gap.items()},
           'cards_total': len(cards), 'cards_kept': len(kept), 'keep': sorted(keep) if keep else None, 'cards': kept}
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f)
    if verbose:
        print('ctx2 done %.0fs: %d cards' % (time.time() - t0, len(cards)))
    return out


def _gap_groups(cx, uids, stands, items_only=True):
    """[(gap, stands)] the gaps a hit attributed to uids serves."""
    out = []
    for uid in uids:
        if stands is None:
            for g in cx.gaps_of.get(uid, ()):
                out.append((uid, g, None))
        else:
            seen = set()
            for u in stands:
                for g in cx.gaps_of.get(u, ()):
                    if (any(f in ITEM_FIELDS for f, _kf, _rx in g['fields']) or (not items_only and not all(f in ('commander', 'officer') for f, _kf, _rx in g['fields']))) and g['id'] not in seen:
                        seen.add(g['id'])
                        out.append((uid, g, [x for x in stands if g in cx.gaps_of.get(x, ())]))
    return out


def _rec(text, rel, ev, mine, cx, add, window, counts, BR):
    """Recency: the subject of the hits that follow a mention of a unit (or of its brigade or division, for the item fields) up to the next mention of another body."""
    import bisect
    oth = [o[0] for o in other_events(text, mine)]
    oth.sort()
    n_ev = len(ev)
    for i, (s_, e_, key, uids) in enumerate(ev):
        hi = min(len(text), e_ + window)
        stop = hi
        j = bisect.bisect_right(oth, e_ + 2)
        if j < len(oth):
            stop = min(stop, oth[j])
        for e2 in ev[i + 1:]:
            if e2[0] > e_ + 2 and e2[2] != key:
                stop = min(stop, e2[0])
                break
        m = BR.search(text, e_, stop)
        if m:
            stop = m.start()
        if stop - e_ < 60:
            continue
        for uid in uids:
            tg = cx.targets(uid, set(f for g in cx.gaps_of.get(uid, ()) for f, _k, _r in g['fields']) | ({'arms', 'dress'} if uid in cx.anc_of else set()))
            for tuid, stands in tg:
                for _u, g, st in _gap_groups(cx, [tuid], stands):
                    if all(f in ('commander', 'officer') for f, _kf, _rx in g['fields']):
                        continue
                    hits = field_hits(text, e_, stop, g)
                    if hits and all(f in FIGURE_FIELDS for f, _kf, _rx in g['fields']):
                        hits = [h for h in hits if PERIOD_OK(text, h[0])]
                    if hits:
                        add(tuid, rel, text, e_, stop, g, hits, 'rec', 'recency', stands=st)


def _list(text, rel, ev, mine, cx, add):
    """A rank and a name beside the designation of a unit (commander and officer fields), without a verb of command."""
    for i, (s_, e_, key, uids) in enumerate(ev):
        ls = _line_start(text, s_)
        if key[0] == 'n' and text[ls:s_].strip(' \t.,;:-()*') == '':        # 'Wilcox's Brigade.' on a line of its own: the rank and name that follow
            hi = min(len(text), e_ + 260)
            if i + 1 < len(ev) and e_ < ev[i + 1][0] < hi:
                hi = ev[i + 1][0]
            for uid in uids:
                for g in cx.gaps_of.get(uid, ()):
                    if any(f in ('commander', 'officer') for f, _kf, _rx in g['fields']):
                        hits = rank_hits(text, e_, hi)
                        if hits:
                            add(uid, rel, text, e_, hi, g, hits, 'list', 'heading and name')
            continue
        if key[0] != 'd' and key[0] != 'x':
            continue
        le = text.find('\n', e_)
        le = len(text) if le < 0 else le
        # the same line, the line before when the mention opens a continuation, and the next two lines when the mention is a heading ('20th Massachusetts:')
        lo = max(0, s_ - LISTLINE_BACK)
        hi = min(len(text), e_ + LISTLINE_FWD)
        nxt = ev[i + 1][0] if i + 1 < len(ev) else None
        if nxt is not None and nxt > e_ and nxt < hi:
            hi = nxt
        for uid in uids:
            for g in cx.gaps_of.get(uid, ()):
                if not any(f in ('commander', 'officer') for f, _kf, _rx in g['fields']):
                    continue
                hits = rank_hits(text, lo, hi)
                if hits:
                    add(uid, rel, text, lo, hi, g, hits, 'list', 'rank and name')


_NAME_RX_CACHE = {}


def _cmdname(text, rel, cx, add):
    """A rank and the surname of the commander a unit is known by ('Brig. Gen. Alex. Schimmelfennig', 'Col. Kershaw') where the unit's own context stands within 1,200 characters: the commander and officer fields
    of a brigade, division or battery named by its commander."""
    want = collections.defaultdict(list)                  # surname -> uids with a commander or officer gap
    for uid, gl in cx.gaps_of.items():
        sp = cx.specs.get(uid)
        if not sp or sp['kind'] not in ('name', 'battery') or not any(f in ('commander', 'officer') for g in gl for f, _k, _r in g['fields']):
            continue
        for nm in sp['names']:
            if nm.lower() not in S.SURNAME_STOP and len(nm) >= 3:
                want[nm].append(uid)
    if not want:
        return
    key = tuple(sorted(want))
    rx = _NAME_RX_CACHE.get(key)
    if rx is None:
        rx = _NAME_RX_CACHE[key] = S.name_regex(want)
    for m in rx.finditer(text):
        pre = text[max(0, m.start() - 70):m.end()]
        if not RANK_RX.search(pre):
            continue
        win = None
        for uid in want[m.group(1)]:
            r = cx.ctx_rx.get(uid)
            if r is not None:
                if win is None:
                    win = text[max(0, m.start() - 1200):min(len(text), m.end() + 1200)]
                if not r.search(win):
                    continue
            for g in cx.gaps_of[uid]:
                if any(f in ('commander', 'officer') for f, _kf, _rx in g['fields']):
                    add(uid, rel, text, max(0, m.start() - 70), m.end(), g, [(m.start(), m.group())], 'list', 'rank and surname of the commander')


# ------------------------------------------------------------------------------------------------------------------------------
# sec: sections and books whose subject the text itself declares
FIRST_PERSON = re.compile(r"\b(?:my|our)\s+(?:division|brigade|command|regiment|battery|battalion|corps|men|troops)\b|\bwe\b|\bour\b|\bI\s+(?:had|was|found|ordered|moved|reached|marched)\b", re.I)
MY_UNIT = re.compile(r"\bmy\s+(?:division|brigade|command|regiment|battery|battalion|corps)\b", re.I)
_TITLES = {}
_OR_BY_REL = {}


def titles():
    if not _TITLES:
        import kit_evidence_lib as K
        for fn in sorted(os.listdir(K.EV)):
            if not fn.endswith('.jsonl') or fn == 'examples.jsonl':
                continue
            with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
                for raw in f:
                    if '"type": "source"' in raw[:40] or '"type":"source"' in raw[:40]:
                        o = json.loads(raw)
                        if o.get('local_path') and o.get('title'):
                            _TITLES[o['local_path'].replace(os.sep, '/')] = o['title']
        for sid, r in K.registry().items():
            if r.get('local_path') and r.get('title'):
                _TITLES.setdefault(r['local_path'].replace(os.sep, '/'), r['title'])
    return _TITLES


def or_by_rel(canon=None):
    key = id(canon)
    if _OR_BY_REL.get('key') != key:
        _OR_BY_REL.clear()
        _OR_BY_REL['key'] = key
        for rel, r in S.or_records():
            _OR_BY_REL.setdefault((canon or {}).get(rel, rel), []).append(r)
    return _OR_BY_REL


def ocr_eq(a, b):
    """Two surnames equal but for the slips of the text layer: one letter, 'rn' for 'm', 'cl' for 'd', 'li' for 'h'."""
    def norm(x):
        x = x.lower()
        for u, v in (('rn', 'm'), ('cl', 'd'), ('li', 'h'), ('ii', 'u')):
            x = x.replace(u, v)
        return x
    return S._lev1(a, b) or S._lev1(norm(a), norm(b))


def unit_surnames(uid, cx, acting=False):
    sp = cx.specs.get(uid) or {}
    out = [n for n in sp.get('names', []) if len(n) >= 3 and n.lower() not in S.SURNAME_STOP]
    if acting:
        out += [n for n in cx.cmd_names.get(uid, ()) if n not in out]
    return out


def _subjects(text, rel, d, cx, canon, kinds):
    """[(lo, hi, uid, label, mode)]: reports whose author commands the unit, books by or about the unit."""
    out = []
    # reports of the Official Records
    recs = or_by_rel(canon).get(rel)
    if recs:
        cand = [u for u in set(cx.gaps_of) | set(cx.anc_of) | cx.ancs if u in cx.specs]
        for r in recs:
            head = text[r['start_offset']:r['start_offset'] + 1200]
            scope0 = ((r.get('unit_scope') or '') + ' ' + (r.get('body_title') or '')).strip()
            scope = scope0 + ' ' + re.sub(r'\s+', ' ', head[:300])
            last = re.sub(r'[^A-Za-z -]', '', r.get('author') or '').split()
            for uid in cand:
                sp = cx.specs[uid]
                ok = False
                if sp['kind'] in ('reg', 'battery'):
                    if re.search(r'commanding\s+(?:\w+\s+){0,3}(?:brigade|division|corps|artillery)', scope0, re.I):
                        continue
                    for n, st, s_, e_ in S.scan_designations(scope0):
                        if (n, st) in sp['desig'] and S.classify_designation(sp, scope0, n, st, s_, e_)[0] == 'accept':
                            ok = True
                            break
                    if not ok and sp['kind'] == 'battery' and last and any(ocr_eq(last[-1], w) for w in unit_surnames(uid, cx, True)) and re.search(r'batter|artillery|guns', scope0 + head[:400], re.I):
                        ok = True
                    if not ok and sp['kind'] == 'battery':
                        rx_ = S._EXTRA_RX.get(uid)
                        ok = bool(rx_ and rx_.search(scope0))
                else:
                    names = unit_surnames(uid, cx, True)
                    lv = sp.get('level')
                    lvl_ok = (lv == 'division' and re.search(r'div', scope, re.I)) or (lv == 'brigade' and re.search(r'brig|command', scope, re.I)) or (lv in ('artillery_brigade', 'artillery_battalion') and re.search(r'artillery|battalion|reserve', scope, re.I)) or (lv == 'brigade' and re.search(r'div', scope, re.I) and re.search(r'brig', head[:500], re.I))
                    if last and names and any(ocr_eq(last[-1], w) for w in names) and lvl_ok:
                        ok = True
                    if not ok and names:
                        sc2 = re.sub(r'-\s*\n?\s*', '', scope)
                        for nm_, s0, e0, kd in S.scan_names(sc2, S.name_regex(set(names))):
                            if kd in ('brigade', 'division', 'battalion') and (kd != 'battalion' or lv in ('artillery_battalion', 'artillery_brigade')):
                                ok = True
                                break
                if ok:
                    out.append((r['start_offset'], r['end_offset'], uid, r['id'], 'report'))
    # books: a title that names one body, a title page that names one, the author a commander of the unit or of its brigade or division
    dsz = d['len']
    title = titles().get(rel) or titles().get(canon.get(rel, rel)) or ''
    if dsz <= S.TITLE_DOC_MAX * 2:
        tdes = {(n, st) for n, st, _s, _e in S.scan_designations(title)}
        tdes = {x for x in tdes if x in cx.by_desig}
        if len(tdes) == 1:
            for uid in cx.by_desig[next(iter(tdes))]:
                out.append((0, dsz, uid, 'declared title', 'book'))
        for uid in set(cx.gaps_of) | set(cx.anc_of):
            sp = cx.specs.get(uid)
            if not sp or sp['kind'] not in ('name', 'battery') or not title:
                continue
            for nm in unit_surnames(uid, cx) + list(cx.aliases.get(uid, ())):
                if re.search(r"\b%s\b[^.]{0,30}\b(?:Brigade|Division|Battalion|Battery|Legion|Artillery|Guard)" % re.escape(nm), title, re.I) or (nm in cx.aliases.get(uid, ()) and re.search(re.escape(nm), title, re.I)):
                    out.append((0, dsz, uid, 'title names ' + nm, 'book'))
                    break
        early = {(n, st) for n, st, s_, _e in d['des'] if s_ < 4000}
        early = {x for x in early if x in cx.by_desig}
        if len(early) == 1:
            for uid in cx.by_desig[next(iter(early))]:
                out.append((0, dsz, uid, 'title page', 'book'))
    front = text[:3500]
    if MY_UNIT.search(text) and len(MY_UNIT.findall(text)) >= 4:
        for uid in set(cx.gaps_of) | set(cx.anc_of):
            for nm in unit_surnames(uid, cx):
                if len(re.findall(r'\b%s\b' % re.escape(nm), front, re.I)) >= 2 and nm.lower() not in S_BAD:
                    out.append((0, dsz, uid, 'author ' + nm, 'memoir'))
                    break
    return out


S_BAD = {'smith', 'white', 'black', 'brown', 'davis', 'jones', 'lee', 'morgan', 'owen', 'young', 'green', 'page', 'price', 'fry', 'moore', 'taylor', 'parker', 'miller', 'johnson', 'thomas', 'wright', 'hill', 'anderson',
         'law', 'hood', 'jenkins', 'hampton', 'robertson', 'lewis', 'henry', 'nelson', 'carter', 'jordan', 'rice', 'garden', 'graham', 'ferguson', 'french', 'gordon', 'phillips', 'ward', 'brooks', 'stone', 'cross', 'hall'}


CMD_WORD = re.compile(r'command|devolv|succeed|assum|in charge|led\b|leading', re.I)
RANK_SURNAME = r"(?:Lieut(?:enant)?\.?[\s-]*Col(?:onel)?\.?|Col(?:onel)?\.?|Maj(?:or)?\.?|Capt(?:ain)?\.?|Lieut(?:enant)?\.?|Brig(?:adier)?\.?[\s-]*Gen(?:eral)?\.?|Gen(?:eral)?\.?)\s+(?:\[?[A-Z][\w.'\u2019-]*\.?\]?\s+){0,3}?\[?%s\b"


def _sec_hits(text, lo, hi, g, mode, own):
    """The hits of the fields of gap g inside text[lo:hi] of a section of subject `own` (the unit itself): figures and items by the engine's grammar, a rank and a name for the commander and officer fields."""
    seg = flat(text)[lo:hi]
    hits = []
    for f, kf, rx in g['fields']:
        if f == 'officer' and own:
            hits += [(lo + m.start(), m.group()[:20]) for m in RANK_RX.finditer(seg)]
        elif f == 'commander' and own:
            hits += [(lo + p, w) for p, w in S.stmt_hits(seg, f, kf, rx, 'own')]
            for m in RANK_RX.finditer(seg):
                if CMD_WORD.search(seg, max(0, m.start() - 120), m.end() + 120):
                    hits.append((lo + m.start(), m.group()[:20]))
        elif f in ('commander', 'officer'):
            continue
        else:
            hits += [(lo + p, w) for p, w in S.stmt_hits(seg, f, kf, rx, 'own')]
    return hits


def _sec(text, rel, d, cx, add, canon, kinds):
    subs = _subjects(text, rel, d, cx, canon, kinds)
    for lo, hi, uid, label, mode in subs:
        tg = []
        if cx.gaps_of.get(uid):
            tg.append((uid, None))
        kids = [c for c in descendants(uid, cx.units) if cx.gaps_of.get(c)] if mode in ('report', 'book') else []
        if kids:
            tg.append((uid, kids))
        elif uid in cx.anc_of:
            tg.append((uid, cx.anc_of[uid]))
        for tuid, stands in tg:
            for _u, g, st in _gap_groups(cx, [tuid], stands, items_only=not kids):
                hits = _sec_hits(text, lo, hi, g, mode, stands is None)
                if not hits:
                    continue
                if mode in ('book', 'memoir') and all(f in FIGURE_FIELDS for f, _kf, _rx in g['fields']):
                    hits = [h for h in hits if PERIOD_OK(text, h[0])]
                if mode == 'memoir':
                    hits = [h for h in hits if PERIOD_OK(text, h[0]) and FIRST_PERSON.search(text, max(0, h[0] - 600), h[0] + 300)]
                if hits:
                    add(tuid, rel, text, lo, hi, g, hits, 'sec', '%s:%s' % (mode, label), stands=st)
        if mode == 'report':
            _children(text, rel, lo, hi, uid, cx, add)


ORD_ANY = re.compile(r"(?<![\w.,$])(?:\d{1,3}\s?(?:st|nd|rd|th|d)|(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth|Sixteenth|Seventeenth|Eighteenth|Nineteenth|Twent\w+|Thirt\w+|Fort\w+|Fift\w+|Sixt\w+|Sevent\w+|Eight\w+|Ninet\w+|(?:One|Two)\s+[Hh]undred\w*(?:\s+and\s+\w+)?))(?![A-Za-z-])")
CHILD_WINDOW = 1600


def _children(text, rel, lo, hi, uid, cx, add):
    """Inside the report of a brigade, division or battalion commander the bodies under him are named by a bare ordinal ('the Eleventh'), a rank and surname ('Captain [M. C.] Macon') or 'the battery'; the lines
    that follow such a name, up to the next name of another body, are about that body."""
    kids = [c for c in descendants(uid, cx.units) if cx.gaps_of.get(c) and c in cx.specs]
    if not kids:
        return
    seg_len = hi - lo
    if seg_len < 300:
        return
    ev = []
    for c in kids:
        sp = cx.specs[c]
        if sp['kind'] == 'reg':
            rx = S.ordinal_regexes(sp)
            if rx is not None:
                for m in rx.finditer(text, lo, hi):
                    if S.BARE_STOP.match(text, m.end()):
                        continue
                    ev.append((m.start(), m.end(), c))
        for nm in unit_surnames(c, cx):
            if sp['kind'] == 'battery' or len(nm) >= 4:
                for m in re.finditer(RANK_SURNAME % re.escape(nm), text[lo:hi]):
                    ev.append((lo + m.start(), lo + m.end(), c))
    if not ev:
        return
    anyord = sorted(m.start() for m in ORD_ANY.finditer(text, lo, hi))
    import bisect
    ev.sort()
    for i, (s_, e_, c) in enumerate(ev):
        stop = min(hi, e_ + CHILD_WINDOW)
        for e2 in ev[i + 1:]:
            if e2[0] > e_ + 2 and e2[2] != c:
                stop = min(stop, e2[0])
                break
        j = bisect.bisect_right(anyord, e_ + 3)
        if j < len(anyord):
            stop = min(stop, anyord[j])
        if stop - e_ < 40:
            continue
        for g in cx.gaps_of.get(c, ()):
            hits = []
            for f, kf, rx in g['fields']:
                if f in ('commander', 'officer'):
                    hits += [(p, w) for p, w in rank_hits(text, s_, stop)]
                else:
                    hits += [(e_ + p, w) for p, w in S.stmt_hits(flat(text)[e_:stop], f, kf, rx, 'inline')]
            if hits:
                add(c, rel, text, s_, stop, g, hits, 'child', 'name inside the report of its commander')


PERIOD_WIDE = re.compile(r'gettysburg|\b1863\b|chancellorsville|pennsylvania|maryland|hagerstown|williamsport|winchester|\bjune\b|\bjuly\b|\bmay,? 18', re.I)


def PERIOD_OK(text, p):
    """A passage of a book about a whole career or war is of the campaign when a word of it stands within 10,000 characters."""
    return bool(PERIOD_WIDE.search(text, max(0, p - 10000), p + 10000))


# ------------------------------------------------------------------------------------------------------------------------------
# oob: the organization tables (a heading 'Third Division', 'First Brigade' under a corps heading, a commander's name under it)
import difflib
ORDW = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth']
CORPW = {'first': '1c', 'second': '2c', 'third': '3c', 'fifth': '5c', 'sixth': '6c', 'eleventh': '11c', 'twelfth': '12c', 'cavalry': 'cav', 'artillery': 'art'}
HEAD_BRDIV = re.compile(r'^[ \t]*([A-Za-z]{3,9})[ \t]+(Brigade|Division|Brig\.?|Div\.?)[.,:]?[ \t]*$', re.M | re.I)
HEAD_CORPS = re.compile(r'^[ \t]*([A-Za-z]{4,12})[ \t]+(?:Army[ \t]+)?(Corps|Reserve)[.,:]?[ \t]*$', re.M | re.I)


def _ord(w):
    m = difflib.get_close_matches(w.lower(), ORDW, n=1, cutoff=0.6)
    return ORDW.index(m[0]) + 1 if m else None


def _oob(text, rel, cx, add):
    """Union organization tables: the unit of a 'First Brigade' under 'Third Division' under 'Eleventh Corps' is found by its place in the table, checked by the commander's surname that follows."""
    units = cx.units
    want = {u for u in cx.gaps_of if any(f in ('commander', 'officer') for g in cx.gaps_of[u] for f, _k, _r in g['fields'])}
    if not any(units.get(u, {}).get('level') in ('brigade', 'division') for u in want):
        return
    heads = []
    for m in HEAD_CORPS.finditer(text):
        w = m.group(1).lower()
        k = difflib.get_close_matches(w, list(CORPW), n=1, cutoff=0.7)
        if k:
            heads.append((m.start(), m.end(), 'corps', CORPW[k[0]]))
    for m in HEAD_BRDIV.finditer(text):
        n = _ord(m.group(1))
        if n:
            heads.append((m.start(), m.end(), 'div' if m.group(2).lower().startswith('div') else 'brig', n))
    heads.sort()
    cur_corps, cur_div = None, None
    for i, (a, b, kind, val) in enumerate(heads):
        if kind == 'corps':
            cur_corps, cur_div = val, None
            continue
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        end = min(end, b + 700)
        names = [m.group().split()[-1] for m in RANK_RX.finditer(text, b, min(end, b + 300))]
        if kind == 'div':
            cands = [u for u, e in units.items() if e.get('level') == 'division' and (cur_corps is None or u.startswith('us-%s-' % cur_corps)) and S.division_number(u) == val]
            pick = [u for u in cands if any(ocr_eq(n_, w) for n_ in names[:2] for w in unit_surnames(u, cx))] or (cands if cur_corps else [])
            cur_div = pick[0] if len(pick) == 1 else None
            tgt = pick
        else:
            if cur_div is None:
                continue
            sib = [u for u, e in units.items() if e.get('parent') == cur_div and e.get('level') == 'brigade']
            pick = [u for u in sib if any(ocr_eq(n_, w) for n_ in names[:3] for w in unit_surnames(u, cx))]
            if not pick and val <= len(sib):
                pick = [sib[val - 1]]
            tgt = pick
        for u in tgt:
            for g in cx.gaps_of.get(u, ()):
                if any(f in ('commander', 'officer') for f, _kf, _rx in g['fields']):
                    hits = [(m.start(), m.group()[:20]) for m in RANK_RX.finditer(text, b, min(end, b + 260))]
                    if hits:
                        add(u, rel, text, a, end, g, hits, 'oob', 'place in the organization table')


STATE_LINE = re.compile(r'^[ \t]*([A-Z][A-Za-z .]{3,24}?)[.,]?[ \t]*$', re.M)
LIST_REG = re.compile(r'(\d{1,3})\s?(?:st|nd|rd|th|d)\s+(In\w*|Cav\w*|Art\w*|Sharp\w*|Vol\w*|Batt\w*)', re.I)
_STATE_NAMES = None


def _states():
    global _STATE_NAMES
    if _STATE_NAMES is None:
        _STATE_NAMES = {}
        for k, vs in S.STATES.items():
            _STATE_NAMES[re.sub(r'\\s\+?', ' ', vs[0]).lower()] = k
            _STATE_NAMES[k] = k
    return _STATE_NAMES


def _statecarry(text, rel, cx, add):
    """A list of officers by state ('NEW YORK.' then 'Lieut. George W. Brankstone, 80th Infantry'): the designation without a state takes the state of the heading above."""
    want = collections.defaultdict(list)
    for u, gl in cx.gaps_of.items():
        if any(f in ('commander', 'officer') for g in gl for f, _k, _r in g['fields']):
            for n, st in cx.specs[u]['desig'] if u in cx.specs and cx.specs[u]['kind'] in ('reg', 'battery') else ():
                want[(n, st)].append(u)
    if not want:
        return
    states = _states()
    cur, spans = None, []
    for m in STATE_LINE.finditer(text):
        k = states.get(re.sub(r'\s+', ' ', m.group(1).strip().lower()))
        if k:
            spans.append((m.start(), k))
    if not spans:
        return
    import bisect
    starts = [x[0] for x in spans]
    for m in LIST_REG.finditer(text):
        j = bisect.bisect_right(starts, m.start()) - 1
        if j < 0 or m.start() - starts[j] > 12000:
            continue
        st = spans[j][1]
        n = int(m.group(1))
        for u in want.get((n, st), ()):
            sp = cx.specs[u]
            arm = m.group(2).lower()
            if (sp.get('want') == 'cav') != arm.startswith('cav') or (arm.startswith('art') or arm.startswith('batt')) != (sp['kind'] == 'battery'):
                continue
            lo = text.rfind('\n', 0, max(0, m.start() - 130)) + 1
            hi = m.end() + 30
            hits = [(x.start(), x.group()[:20]) for x in RANK_RX.finditer(text, lo, hi)]
            if hits:
                for g in cx.gaps_of.get(u, ()):
                    if any(f in ('commander', 'officer') for f, _kf, _rx in g['fields']):
                        add(u, rel, text, lo, hi, g, hits, 'oob', 'list under a state heading')


# ------------------------------------------------------------------------------------------------------------------------------
# army: a statement of an item (arms, dress, flags) about the army, a corps or the troops as a whole stands for every unit of that army that has such a gap
ARMY_RX = re.compile(r"\b(?:the|our|his|their|these)\s+(?:army|armies|troops|soldiers|infantry|cavalry|artillery|regiments|brigades|divisions|men|rank and file)\b|\b(?:Confederate|Southern|Federal|Union|Northern|Rebel|rebel)\s+(?:army|armies|troops|soldiers|infantry|cavalry|artillery)\b|\bLee['\u2019]s\s+(?:army|men|troops|soldiers|infantry)|\bArmy\s+of\s+(?:Northern\s+Virginia|the\s+Potomac)\b|\bthe\s+(?:rebels|Rebels|Yankees|enemy)\b|\bour\s+(?:men|boys)\b", re.I)
CS_MARK = re.compile(r"Confederate|Southern|Rebel|rebel|Lee['\u2019]s|Northern\s+Virginia|Davis|Richmond|Longstreet|Hill|Ewell|Stuart|Early|Jackson|Carolina|Georgia|Alabama|Virginia", re.I)


def _army(text, rel, cx, add):
    """The item gaps of the units of either army: the hits of an item in a sentence that speaks of the army or the troops as a whole (and of the campaign)."""
    cards, counts = add.cards, add.counts
    groups = collections.defaultdict(list)           # (field, kit_field, pattern) -> [(gap, uid)]
    for uid, gl in cx.gaps_of.items():
        for g in gl:
            if len(g['fields']) == 1 and g['fields'][0][0] in ITEM_FIELDS:
                f, kf, rx = g['fields'][0]
                groups[(f, kf, rx.pattern)].append((g, uid))
    if not groups:
        return
    for (f, kf, pat), members in groups.items():
        rx = members[0][0]['fields'][0][2]
        hits = S.stmt_hits(flat(text), f, kf, rx, 'own')
        keep = []
        for p, w in hits:
            if not ARMY_RX.search(text, max(0, p - 400), p + 300):
                continue
            if not PERIOD_OK(text, p):
                continue
            keep.append((p, w))
        if not keep:
            continue
        for side in ('cs', 'us'):
            mem = [(g, uid) for g, uid in members if (uid.startswith('cs-') or uid.startswith('CS.') or cx.units.get(uid, {}).get('army') == 'CS') == (side == 'cs')]
            if not mem:
                continue
            for cl in S._clusters(sorted(set(p for p, _w in keep))):
                hs = [(p, w) for p, w in keep if cl[0] <= p <= cl[-1]]
                if side == 'cs' and not CS_MARK.search(text, max(0, cl[0] - 3000), cl[0] + 1500):
                    continue
                # one card for the passage, whatever the number of units that have such a gap: the card lists their gaps and units
                key0 = S.card_key(text, cl[0], cl[0] + 10)
                ck = ('ARMY:' + side, 'army:%s:%s' % (hashlib.sha1(pat.encode()).hexdigest()[:8], key0))
                c = cards.get(ck)
                if c is None:
                    c = cards[ck] = {'uid': 'ARMY:' + side, 'rel': rel, 's': cl[0], 'e': cl[-1], 'kind': 'ctx:army', 'lo': cl[0], 'hi': cl[-1], 'form': 'the army or the troops as a whole', 'gaps': {}, 'gap_ids': [], 'units': [], 'hits': [[p, w.lower()] for p, w in hs][:12]}
                for g, uid in mem:
                    if g['id'] not in c['gap_ids']:
                        c['gap_ids'].append(g['id'])
                    if uid not in c['units']:
                        c['units'].append(uid)
                counts[mem[0][0]['id']]['ctx2_army'] += 1


# ------------------------------------------------------------------------------------------------------------------------------
def latest_scan(side):
    import kit_gap_search_cs as C
    d = C.GS2CS if side == 'cs' else S.GS2
    pick = 'scan-v5.pkl' if side == 'cs' else None
    if pick and os.path.exists(os.path.join(d, pick)):
        return os.path.join(d, pick)
    return sorted((os.path.join(d, x) for x in os.listdir(d) if x.startswith('scan-') and x.endswith('.pkl')), key=os.path.getmtime)[-1]


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('run', 'counts'))
    ap.add_argument('--side', choices=('us', 'cs'), default='us')
    ap.add_argument('--group', action='append')
    ap.add_argument('--scan')
    ap.add_argument('--out')
    ap.add_argument('--mech', default='rec,list,sec,oob,army')
    ap.add_argument('--keep')
    ap.add_argument('rest', nargs='*')
    a = ap.parse_args(argv)
    if a.cmd == 'run':
        if a.side == 'cs':
            import kit_gap_search_cs as C
            C.install()
        out = a.out or os.path.join(S.GS2 if a.side == 'us' else __import__('kit_gap_search_cs').GS2CS, 'ctx2-%s.json' % a.side)
        run(a.scan or latest_scan(a.side), out, a.group, mech=tuple(a.mech.split(',')), keep=set(a.keep.split(',')) if a.keep else None)
    else:
        d = json.load(open(a.rest[0]))
        n = collections.Counter()
        for c in d['cards']:
            for gid in set(c['gaps']) | set(c.get('gap_ids', ())):
                n[gid] += 1
        for gid, k in sorted(n.items()):
            print(gid, k)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
