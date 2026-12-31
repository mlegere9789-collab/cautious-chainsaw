"""Builds app/data/infantry-fire-record.json: the documented FIRE EVENTS of the infantry (regiments, then brigades where only the brigade is stated), the WINDOWS built from them, the source CONFLICTS between reports
as selectable alternatives, and the registered GAPS (every infantry unit of the roster with no documented window, with the reports read and the search made).  DEC-INFFIRE-1..; pattern: build_gun_record.py (K8, K9).

    python3 -I tools/bt/build_infantry_record.py [--check] [--report]

The rules of reading are in tools/bt/infantry_fire_extract.py (one rule set for every report; none is chosen per unit); the review decisions (a candidate the rules read wrongly, with the reason) are in
tools/bt/infantry_fire_review.py.  Every quote is cut from the normalised Official Records text and found again by or27_find.verify() at its raw offsets: the builder stops if one is not found
(a failed lookup is recorded as failed, never as a quote).  Deterministic, no clock.  `--check` exits 1 when the checked-in file differs.

Tiers:  documented = a report prints the start (opened fire / commenced firing / fired by volley, with its clock) and an end clock of the same fire ("ceased firing at", "continued until", the printed duration);
        inferred = the start is "engaged" (in action: the fire is read from it) or the end is "ammunition exhausted" (the stop is read from it) or the start is "daylight" (civil dawn convention) or the unit is a
                   regiment read from a statement about its BRIGADE; plausible-procedural = the end is a bound ("fell back", "withdrew", "was relieved": the fire stopped at or before it) or a convention ("until dark").
        The window shows the weakest tier of its start and end (and of its scope).  Nothing is documented that a non-lead source does not state exactly: every source is a report of the Official Records.
"""
import json, os, sys, re, bisect, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import infantry_fire_extract as X
import infantry_fire_review as R

BT = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'battle-theatre'))
OUT = os.path.join(BT, 'app', 'data', 'infantry-fire-record.json')
TIER_ORDER = ['documented', 'inferred', 'plausible-procedural']
DUSK, NIGHT = 19 * 60 + 32, 20 * 60 + 4          # history/placement.mjs PERIODS: labelled conventions (PDF B.2.2), not historical claims


def weakest(*t):
    return max(t, key=TIER_ORDER.index)


def base(day):
    return (30 + day - 1) * 1440


def iso(day, minute):
    return '1863-07-%02dT%02d:%02d' % (day, minute // 60, minute % 60)


# ------------------------------------------------------------------------------------------------------------------------------ the roster
def load_roster():
    us = json.load(open(os.path.join(BT, 'history', 'units.json'), encoding='utf-8'))['units']
    by_id = {u['id']: u for u in us}
    idx = collections.defaultdict(list)
    for u in us:
        if u['arm'] != 'infantry' or u['level'] not in ('regiment', 'battalion', 'company'): continue
        m = re.match(r"^(\d+)(?:st|nd|rd|th)\s+(.+?)(?:\s*\(.*)?$", u['name'])
        if not m: continue
        idx[(u['army'], int(m.group(1)), m.group(2).strip())].append(u['id'])
    return us, by_id, idx


# ------------------------------------------------------------------------------------------------------------------------------ the reports
def level_of(r):
    s = ((r.get('unit_scope') or '') + ' ' + (r.get('toc_text') or '')).lower()
    if re.search(r'cavalry|artillery|battery|engineer|provost|signal|ordnance|medical|hospital|navy', s): return 'other'
    if re.search(r'\bcorps\b|\barmy\b', s) and not re.search(r'brigade|regiment|infantry|volunteers', s): return 'corps'
    if re.search(r'\bdivision\b', s) and not re.search(r'brigade|infantry|volunteers|regiment', s): return 'division'
    if re.search(r'command(?:ing|er)\s+(?:the\s+)?(?:\w+\s+){0,3}(?:brigade|division)', s) and not re.search(r'command(?:ing|er)\s+(?:the\s+)?(?:regiment|battalion)', s): return 'division' if re.search(r'command(?:ing|er)\s+(?:the\s+)?(?:\w+\s+){0,3}division', s) else 'brigade'
    if re.search(r'brigade', s) and not re.search(r'infantry|volunteers|regiment|sharpshooters|rifles', s.replace('brigade', '')): return 'brigade'
    if re.search(r'infantry|volunteers|regiment|sharpshooters|rifles|battalion|legion|zouaves|militia|guard', s): return 'regiment'
    return 'other'


_TEXT = {}


def rec_text(r):
    from or27_find import get_part
    P = get_part(r['part']); nm = P.nmap
    a = bisect.bisect_left(nm, r['start_offset']); b = bisect.bisect_left(nm, r['end_offset'])
    return P, P.ntext[a:b], a


def verified(P, rid, abs_a, abs_b, quote):
    """the raw offsets and printed page of the quote, found again by or27_find.verify (the quote is the normalised text at [abs_a, abs_b))"""
    from or27_find import verify
    hits = [h for h in verify(quote, parts=(P.part,)) if (h.get('record') or '') == rid]
    os_, oe = P.orig_span(abs_a, abs_b)
    ok = [h for h in hits if h['start'] == os_ and h['end'] == oe] or hits[:1]
    if not ok: return None
    h = ok[0]
    return {'offset': [h['start'], h['end']], 'printed_page': str(h['page']), 'part': P.part}


def army_of(part):
    return 'US' if part == 1 else 'CS'


def _fuzzy_state_in(text, code):
    import difflib
    full = {c: n for c, n in X.STATES}.get(code.split(' ')[0])
    if not full: return False
    words = re.findall(r"[A-Za-z]+", text.lower()); f = full.lower().split()
    n = len(f)
    for i in range(len(words) - n + 1):
        if difflib.SequenceMatcher(None, ' '.join(words[i:i + n]), ' '.join(f)).ratio() >= 0.8: return True
    return False


def report_regiment_by_author(r, roster):
    """a heading the OCR has damaged ('Tliird Maine', 'Sirfy-second'): the roster regiment of the right army whose verified commander has the author's surname and whose state is read (fuzzily) in the heading"""
    army = army_of(r['part'])
    sur = re.sub(r'[^a-z]', '', (r.get('author') or '').split()[-1].lower()) if r.get('author') else ''
    if len(sur) < 3: return None, 'no author surname'
    head = (r.get('unit_scope') or '') + ' ' + (r.get('toc_text') or '')[:140]
    hits = []
    for u in roster:
        if u['arm'] != 'infantry' or u['level'] not in ('regiment', 'battalion', 'company') or u['army'] != army: continue
        names = [re.sub(r'[^a-z]', '', (c.get('name') or '').split()[-1].lower()) for c in (u.get('commanders_verified') or []) if c.get('name')]
        if sur not in names: continue
        m = re.match(r"^\d+(?:st|nd|rd|th)\s+(\S+)", u['name'])
        if m and (_fuzzy_state_in(head, m.group(1)) or m.group(1) == 'US'): hits.append(u['id'])
    if len(hits) == 1: return hits[0], None
    return None, 'author surname %s: %d roster regiments match' % (sur, len(hits))


def report_regiment(r, idx, roster=None):
    """the roster unit id of a regiment's own report, or (None, reason)"""
    army = army_of(r['part'])
    regs = X.find_regiments((r.get('unit_scope') or '') + ' ' + (r.get('toc_text') or '')[:140])
    if not regs:
        return report_regiment_by_author(r, roster) if roster else (None, 'no regiment designator in the heading')
    keys = []
    for (_, _, n, code) in regs:
        c = idx.get((army, n, code), [])
        if len(c) == 1: keys.append(c[0])
        elif len(c) > 1: return None, 'designator %d %s is ambiguous in the roster (%s)' % (n, code, ', '.join(c))
    keys = list(dict.fromkeys(keys))
    if len(keys) == 1: return keys[0], None
    return None, 'the heading names no unique roster regiment (%s)' % ', '.join(sorted(set('%d %s' % (n, c) for _, _, n, c in regs)))


# DEC-RECON-ROSTER-3, rule P0-SHARP: a report whose heading names a regiment (OR27-2-R527: "Reports of Maj. Eugene Blackford, Fifth Alabama Infantry") but whose body and signature are a battalion of
# sharpshooters' own ("the corps of sharpshooters under my command", signed "Major Fifth Alabama, Comdg. Battalion of Sharpshooters") is the report of that battalion, not of the regiment the heading
# names. Required, all of: the normalised text carries a signature "Comdg./Commanding (the) Battalion of Sharpshooters"; the army's roster holds exactly one infantry battalion or regiment whose name says
# sharpshooter and whose verified commander has the author's surname. Otherwise the heading rule stands.
SHARP_SIG = re.compile(r'(?i)\bcom(?:man)?d(?:g|ing|r)?\.?,?\s+(?:the\s+)?(?:a\s+)?battalion\s+of\s+sharp-?\s?shooters')


def sharpshooter_report_unit(r, text, roster):
    """the roster unit id of the sharpshooter battalion whose own report this is (rule P0-SHARP), or None"""
    if not text or not SHARP_SIG.search(text) or not r.get('author'): return None
    sur = re.sub(r'[^a-z]', '', r['author'].split()[-1].lower())
    if len(sur) < 3: return None
    army = army_of(r['part']); hits = []
    for u in roster:
        if u['arm'] != 'infantry' or u['level'] not in ('regiment', 'battalion') or u['army'] != army or not re.search(r'(?i)sharp-?\s?shooter', u['name']): continue
        if any(re.sub(r'[^a-z]', '', (c.get('name') or '').split()[-1].lower()) == sur for c in (u.get('commanders_verified') or []) if c.get('name')): hits.append(u['id'])
    return hits[0] if len(hits) == 1 else None


def main_series(r):
    return r.get('series') == 'main'


def run():
    from or27_lib import INDEX_PATH
    recs = json.load(open(INDEX_PATH, encoding='utf-8'))['records']
    roster, by_id, idx = load_roster()
    parent_of = {u['id']: u.get('parent') for u in roster}
    children = collections.defaultdict(list)
    for u in roster:
        if u['arm'] == 'infantry' and u['level'] in ('regiment', 'battalion', 'company') and u.get('parent'): children[u['parent']].append(u['id'])
    reg_ids = [u['id'] for u in roster if u['arm'] == 'infantry' and u['level'] in ('regiment', 'battalion', 'company')]

    reports = [r for r in recs if r['part'] in (1, 2) and r['kind'] == 'report' and main_series(r) and level_of(r) in ('regiment', 'brigade', 'division', 'corps')]
    events, rejects, log = [], collections.Counter(), collections.defaultdict(lambda: {'reports': [], 'sentences_with_fire_verb': 0, 'with_clock': 0})
    rep_info = {}; rep_stats = {}; rej_by = collections.defaultdict(collections.Counter)
    for r in reports:
        lvl = level_of(r); army = army_of(r['part'])
        P, text, a0 = rec_text(r)
        own, why = (report_regiment(r, idx, roster) if lvl == 'regiment' else (None, None))
        if lvl == 'regiment':
            sharp = sharpshooter_report_unit(r, text, roster)
            if sharp: own, why = sharp, None                                  # P0-SHARP: the report of a sharpshooter battalion under a regiment's heading
        if lvl == 'regiment' and not own: rejects['regiment report with no unique roster unit: ' + (why or '')] += 1
        # a brigade report: the roster brigade whose regiments it names most (two at least)
        brig = None; votes = {}
        if lvl in ('brigade', 'regiment', 'division', 'corps'):
            for (_, _, n, code) in X.find_regiments(text):
                c = idx.get((army, n, code), [])
                if len(c) == 1 and parent_of.get(c[0]): votes[parent_of[c[0]]] = votes.get(parent_of[c[0]], 0) + 1
            if lvl == 'brigade' and votes:
                top = sorted(votes.items(), key=lambda kv: (-kv[1], kv[0]))
                if top[0][1] >= 2 and (len(top) == 1 or top[0][1] > top[1][1]): brig = top[0][0]
            elif lvl == 'regiment' and own: brig = parent_of.get(own)
        if lvl == 'brigade' and not brig: rejects['brigade report with no roster brigade (fewer than two regiments of one roster brigade named)'] += 1
        rep_info[r['id']] = {'level': lvl, 'unit': own, 'brigade': brig, 'author': ('%s %s' % (r.get('rank') or '', r.get('author') or '')).strip(), 'scope': r.get('unit_scope')}
        cs = X.candidates(text)
        sents = X.sentences(text)
        nv = sum(1 for (a1, b1) in sents if any(rx.search(text[a1:b1]) for _, rx in X.VERB_RES)); nc = sum(1 for (a1, b1) in sents if any(rx.search(text[a1:b1]) for _, rx in X.VERB_RES) and X.clocks_in(text[a1:b1]))
        rep_stats[r['id']] = {'sentences': len(sents), 'sentences_with_fire_verb': nv, 'sentences_with_fire_verb_and_clock': nc, 'candidates': len(cs)}
        for c in cs:
            if c['day'] not in (1, 2, 3): rejects['no day 1-3 fixed by the report'] += 1; rej_by[r['id']]['no day 1-3 fixed by the report'] += 1; continue
            if c['subject'] == 'enemy': rejects['subject is the enemy or artillery'] += 1; rej_by[r['id']]['subject is the enemy or artillery'] += 1; continue
            # who fired (the subject next to the verb: tools/bt/infantry_fire_extract.py subject_of)
            sj = c['subject']; unit = None; rule = None; scope = 'regiment'
            if sj == 'named':
                regs = c['regs']; cand = []
                for (_, _, n, code) in regs[-1:]:
                    ids = idx.get((army, n, code), [])
                    if brig: ids2 = [i for i in ids if parent_of.get(i) == brig]; ids = ids2 or ids
                    if len(ids) == 1: cand.append(ids[0])
                if len(cand) == 1: unit, rule = cand[0], ('P1' if cand[0] == own else 'P2')
                else: rejects['the regiment named as subject is not one roster regiment'] += 1; rej_by[r['id']]['the regiment named as subject is not one roster regiment'] += 1; continue
            elif lvl == 'regiment' and own and sj in ('self', 'regiment', 'elided', 'it'): unit, rule = own, 'P1'
            elif lvl == 'brigade' and brig and sj in ('self', 'brigade', 'it'): unit, rule, scope = brig, 'P3', 'brigade'
            elif sj in ('self', 'regiment', 'brigade', 'elided', 'it'): rejects['a subject that this report cannot name (a regiment in a brigade report, the brigade in a regiment report, an elided subject outside a regiment report)'] += 1; rej_by[r['id']]['subject the report cannot name'] += 1; continue
            else: rejects['subject not clear (neither the author\'s unit nor a named regiment)'] += 1; rej_by[r['id']]['subject not clear'] += 1; continue
            if c['next_day_words'] and c['cls'] in ('fell_back', 'continued_until'): rejects['clock of the next day'] += 1; rej_by[r['id']]['clock of the next day'] += 1; continue
            rec = {'report': r['id'], 'part': r['part'], 'unit': unit, 'rule': rule, 'scope': scope, 'cand': c, 'author': rep_info[r['id']]['author'], 'level': lvl}
            events.append((r, P, a0, rec))
    return recs, roster, by_id, idx, children, reg_ids, events, rejects, rep_info, rep_stats, rej_by


def place_clock(c, role, cls):
    """-> (minute | None, kind, tier_of_the_clock, basis)"""
    k = c['kind']
    if k in ('printed', 'noon') and c['min'] is not None:
        return c['min'], 'printed', 'documented', 'printed %r' % c['text'] + (' (approximate: "about" or the like)' if c['approx'] else '')
    if k == 'hour' and c['min'] is not None:
        return c['min'], 'hour', 'inferred', 'printed %r, the meridian read from the sentence (morning / afternoon / evening)' % c['text']
    if k == 'hour': return None, 'unplaced', None, 'printed %r with no meridian in the sentence' % c['text']
    if k == 'word:daylight' and role == 'start': return 'civil_dawn', 'convention', 'inferred', '"daylight" (no clock): the civil dawn of the day from the ephemeris of the app'
    if k in ('word:dark', 'word:sundown') and role == 'end': return DUSK, 'convention', 'plausible-procedural', 'the period word %r: the labelled convention dusk 19:32 (history/placement.mjs PERIODS)' % c['text']
    if k == 'word:night' and role == 'end': return NIGHT, 'convention', 'plausible-procedural', 'the period word %r: the labelled convention night 20:04 (history/placement.mjs PERIODS)' % c['text']
    return None, 'unplaced', None, 'the word %r is not placed' % c['text']


def event_record(i, r, P, a0, rec):
    c = rec['cand']
    quote = c['quote']; abs_a = a0 + c['quote_off']; abs_b = abs_a + len(quote)
    v = verified(P, r['id'], abs_a, abs_b, quote)
    if not v: raise SystemExit('quote not found in %s: %r' % (r['id'], quote))
    minute, kind, ctier, cbasis = place_clock(c['clock'], c['role'], c['cls'])
    if c.get('anaphoric') and ctier: ctier, cbasis = weakest(ctier, 'inferred'), 'the clock of the sentence before ("At this time"): ' + cbasis
    return {'id': 'IE-%04d' % i, 'unit': rec['unit'], 'scope': rec['scope'], 'rule': rec['rule'], 'day': c['day'], 'day_from': c['day_from'], 'class': c['cls'], 'verb_text': c['verb_text'], 'role': c['role'],
            'clock_text': c['clock']['text'], 'clock_min': minute if isinstance(minute, int) else None, 'clock_rule': 'civil_dawn' if minute == 'civil_dawn' else None, 'clock_kind': kind, 'clock_tier': ctier, 'clock_basis': cbasis,
            'approx': c['clock'].get('approx', False), 'duration_min': c['duration']['min'] if c.get('duration') else None, 'report_id': r['id'], 'author': rec['author'], 'printed_page': v['printed_page'], 'part': v['part'], 'offset': v['offset'], 'quote': quote}




START_RANK = {'opened_fire': 0, 'volley': 0, 'engaged': 1}
DOC_START = ('opened_fire', 'volley')


def placed(e):
    return e['clock_min'] is not None or e['clock_rule']


def per_report(evs):
    """the state machine over the events of ONE report (one unit, one day) -> (windows, left_starts)"""
    evs = sorted([e for e in evs if placed(e) and e['role'] in ('start', 'end', 'dur')], key=lambda e: (e['clock_min'] if e['clock_min'] is not None else 4 * 60 + 3, {'start': 0, 'dur': 1, 'end': 2}[e['role']], e['id']))
    wins, op, left = [], None, []
    for e in evs:
        if e['role'] == 'start':
            if op is None: op = {'start': e, 'also': [], 'dur': None}
            elif op['start']['class'] == 'engaged' and e['class'] in DOC_START: op['also'].append(op['start']); op['start'] = e      # a printed opening of fire outranks an "engaged"
            else: op['also'].append(e)                                                                                           # a later start inside the open stretch (or the same clock): the first stays
        elif e['role'] == 'dur':
            if op is not None and op['dur'] is None and e['clock_min'] == op['start']['clock_min']: op['dur'] = e
        elif e['role'] == 'end' and op is not None and e['clock_min'] is not None:
            s = op['start']; s_min = s['clock_min'] if s['clock_min'] is not None else 4 * 60 + 3
            if e['clock_min'] > s_min: wins.append({'start': s, 'end': e, 'also': op['also'], 'dur': None}); op = None
    if op is not None:
        if op['dur'] is not None and op['start']['clock_min'] is not None: wins.append({'start': op['start'], 'end': None, 'also': op['also'], 'dur': op['dur']})
        else: left.append(op)
    return wins, left


def start_tier(e):
    t = e['clock_tier'] or 'inferred'
    return t if e['class'] in DOC_START else weakest(t, 'inferred')


def end_tier(e):
    t = e['clock_tier'] or 'inferred'
    if e['class'] in ('ceased_fire', 'continued_until', 'continued_fire'): return t
    if e['class'] == 'ammo_exhausted': return weakest(t, 'inferred')
    return 'plausible-procedural'                       # fell_back / withdrew / was relieved: the fire stopped at or before it (a bound)


def end_basis(e, dur):
    if e is None: return 'derived: the printed start plus the printed duration (%s)' % dur['quote'][:0] if False else 'derived: the printed start plus the printed duration'
    c = e['class']
    if e['clock_kind'] == 'convention': return 'CONVENTION (E5): the report has the fire or the engagement end at %r; %s' % (e['clock_text'], e['clock_basis'])
    if c == 'ceased_fire': return 'printed: the report has the fire cease at %s' % e['clock_text']
    if c in ('continued_until', 'continued_fire'): return 'printed: the report has the fire or the engagement continue until %s' % e['clock_text']
    if c == 'ammo_exhausted': return 'INFERRED: the report prints the ammunition exhausted at %s; the fire stopped then or before' % e['clock_text']
    return 'UPPER BOUND (E3): the report has the unit fall back, withdraw or be relieved at %s; the fire may have stopped before (%s)' % (e['clock_text'], e['clock_basis'])


def start_basis(e):
    w = {'opened_fire': 'printed: the report has the unit open fire / commence firing at', 'volley': 'printed: the report has the unit fire by volley at', 'engaged': 'INFERRED: the report has the unit engaged (in action; the fire is read from it) at'}[e['class']]
    return '%s %s (%s)' % (w, e['clock_text'], e['clock_basis'])


def src(e, role):
    return {'report_id': e['report_id'], 'author': e['author'], 'printed_page': e['printed_page'], 'quote': e['quote'], 'role': role, 'offset': e['offset'], 'part': e['part'], 'event': e['id']}


def short(uid):
    return re.sub(r'^(us|cs)-', '', uid).upper()


def hhmm(m):
    return '%02d:%02d' % (m // 60, m % 60)


def make_windows(ev_out):
    by = collections.defaultdict(list)
    for e in ev_out: by[(e['unit'], e['scope'], e['day'])].append(e)
    out, lefts = [], []
    for (unit, scope, day), evs in sorted(by.items()):
        reps = collections.defaultdict(list)
        for e in evs: reps[e['report_id']].append(e)
        lo, mine = [], []
        for rid, es in sorted(reps.items()):
            ws, left = per_report(es)
            for w in ws: w['report'] = rid; lo.append(w)
            for o in left: mine.append((rid, o)); lefts.append((unit, scope, day, rid, o))
        # a start with no end in its own report: the earliest later end of each other report of the same unit and day (an alternative per ending report)
        for rid, o in mine:
            s = o['start']; smin = s['clock_min'] if s['clock_min'] is not None else 4 * 60 + 3
            for r2, es in sorted(reps.items()):
                ends = sorted([e for e in es if e['role'] == 'end' and e['clock_min'] is not None and e['clock_min'] > smin], key=lambda e: (e['clock_min'], e['id']))
                if ends: lo.append({'start': s, 'end': ends[0], 'also': o['also'], 'dur': None, 'report': rid, 'cross': True})
        merged = {}
        for w in lo:
            k = (w['start']['clock_min'], w['start']['clock_rule'], w['end']['clock_min'] if w['end'] else ('dur', w['dur']['duration_min']))
            if k in merged: merged[k]['more'].append(w)
            else: merged[k] = {**w, 'more': []}
        for w in merged.values(): out.append((unit, scope, day, w))
    return out, lefts


def rng(w):
    s = w['start']; a = s['clock_min'] if s['clock_min'] is not None else 4 * 60 + 3
    b = w['end']['clock_min'] if w['end'] else a + w['dur']['duration_min']
    return a, b


def window_doc(unit, scope, day, w, idn, kids, conflict=None, alt=None):
    s, e, dur = w['start'], w['end'], w['dur']
    st = start_tier(s)
    et = end_tier(e) if e else ('documented' if s['clock_tier'] == 'documented' else 'inferred')
    f_min = None if s['clock_rule'] else base(day) + s['clock_min']
    if e is not None: t_min = base(day) + e['clock_min']; dmin = None
    else: t_min = (base(day) + s['clock_min'] + dur['duration_min']) if f_min is not None else None; dmin = dur['duration_min']
    tier = weakest(st, et)
    if scope == 'brigade': tier = weakest(tier, 'inferred')
    sources = [src(s, 'start')]
    if e is not None and e['quote'] != s['quote']: sources.append(src(e, 'end'))
    if dur is not None and dur['quote'] != s['quote']: sources.append(src(dur, 'duration'))
    seen = {(x['report_id'], x['quote']) for x in sources}
    extra = list(w.get('also', [])) + [x for m in w.get('more', []) for x in (m['start'], m['end'], *m['also']) if x]
    for o in extra:
        if (o['report_id'], o['quote']) not in seen: seen.add((o['report_id'], o['quote'])); sources.append(src(o, 'corroborates (%s)' % o['class']))
    return {'id': idn, 'units': [unit] if scope == 'regiment' else list(kids), 'scope': scope, 'brigade': unit if scope == 'brigade' else None, 'day': day, 'from_min': f_min, 'to_min': t_min,
            'from_iso': None if f_min is None else iso(day, f_min - base(day)), 'to_iso': None if t_min is None else iso(day, t_min - base(day)), 'from_rule': 'civil_dawn' if s['clock_rule'] else None, 'duration_min': dmin,
            'kind': 'fire', 'fire_mode': 'volley' if s['class'] == 'volley' else None, 'range_yd': None, 'tier': tier, 'start_tier': st, 'end_tier': et, 'start_basis': start_basis(s), 'end_basis': end_basis(e, dur),
            'partial': None, 'conflict': conflict, 'alt': alt, 'ocr_note': None, 'sources': sources,
            'note': 'Read from %s (%s), day %d; %s%s' % (s['report_id'], s['author'], day, 'the start is the %s of the report. ' % s['class'].replace('_', ' '), 'A statement about the brigade, read for the regiments of the brigade that have no window of their own.' if scope == 'brigade' else '')}


def added_event(a, recs_by_id):
    r = recs_by_id[a['report']]; P, text, a0 = rec_text(r)
    i = text.find(a['quote'])
    if i < 0 or text.find(a['quote'], i + 1) >= 0: raise SystemExit('review ADD: quote not found once in %s: %r' % (a['report'], a['quote'][:80]))
    v = verified(P, r['id'], a0 + i, a0 + i + len(a['quote']), a['quote'])
    if not v: raise SystemExit('review ADD: quote not verified in %s: %r' % (r['id'], a['quote'][:80]))
    role = {'engaged': 'start', 'opened_fire': 'start', 'volley': 'start'}.get(a['cls'], 'end') if a['role'] is None else a['role']
    return {'id': '', 'unit': a['unit'], 'scope': 'regiment', 'rule': a['rule'], 'day': a['day'], 'day_from': 'review', 'class': a['cls'], 'verb_text': '', 'role': role, 'clock_text': a['clock_text'], 'clock_min': a['clock_min'], 'clock_rule': a['clock_rule'],
            'clock_kind': a['kind'], 'clock_tier': a['tier'], 'clock_basis': a['basis'], 'approx': False, 'duration_min': None, 'report_id': r['id'], 'author': ('%s %s' % (r.get('rank') or '', r.get('author') or '')).strip(), 'printed_page': v['printed_page'], 'part': v['part'],
            'offset': v['offset'], 'quote': a['quote'], 'review': 'added: ' + a['why']}


def brigade_kids(kids, by_id, own_days, day):
    """the regiments of a brigade that a statement about the brigade is read for: on the field, and with no window of their own on that day"""
    return sorted(c for c in kids if day not in own_days.get(c, set()) and by_id[c]['status'] in ('on_field', 'partly_on_field'))


def build():
    recs, roster, by_id, idx, children, reg_ids, events, rejects, rep_info, rep_stats, rej_by = run()
    recs_by_id = {r['id']: r for r in recs}
    cand = [event_record(i, r, P, a0, rec) for i, (r, P, a0, rec) in enumerate(events, 1)]
    n0 = len(cand)
    ev_out, seen = [], set()
    for e in cand:                                                            # a candidate enters the record only by the review (infantry_fire_review.ACCEPT)
        note = R.accepted(e)
        if note is None: continue
        k = (e['unit'], e['day'], e['class'], e['role'], e['clock_min'], e['report_id'])
        if k in seen: continue
        seen.add(k); e['review'] = 'accepted: ' + note; ev_out.append(e)
    review_excluded = n0 - len(ev_out)
    ev_out += [added_event(a, recs_by_id) for a in R.ADD]
    ev_out.sort(key=lambda e: (e['unit'], e['day'], e['report_id'], e['offset'][0], e['class'], e['role']))
    for n, e in enumerate(ev_out, 1): e['id'] = 'IE-%04d' % n
    wins, lefts = make_windows(ev_out)
    own_days = collections.defaultdict(set)
    for (unit, scope, day, w) in wins:
        if scope == 'regiment': own_days[unit].add(day)
    groups = collections.defaultdict(list)
    for (unit, scope, day, w) in wins: groups[(unit, scope, day)].append(w)
    docs, conflicts = [], []
    for (unit, scope, day), ws in sorted(groups.items()):
        kids = []
        if scope == 'brigade':
            kids = brigade_kids(children.get(unit, []), by_id, own_days, day)
            if not kids: continue
        ws = sorted(ws, key=lambda w: (rng(w), w['start']['id']))
        clusters = []
        for w in ws:
            a, b = rng(w)
            if clusters and a < clusters[-1]['hi']: clusters[-1]['ws'].append(w); clusters[-1]['hi'] = max(clusters[-1]['hi'], b)
            else: clusters.append({'ws': [w], 'hi': b})
        for cl in clusters:
            a0, _ = rng(cl['ws'][0])
            if len(cl['ws']) == 1:
                docs.append(window_doc(unit, scope, day, cl['ws'][0], 'IW-%s-D%d-%s' % (short(unit), day, hhmm(a0).replace(':', '')), kids)); continue
            cid = 'CF-INF-%s-D%d-%s' % (short(unit), day, hhmm(a0).replace(':', '')); cands, used = [], set()
            for w in cl['ws']:
                a, b = rng(w)
                rn = lambda e: re.sub(r'\D', '', e['report_id'].split('-R')[-1]) if '-R' in e['report_id'] else e['report_id'].lower()
                key = 'r' + rn(w['start']) + (('_r' + rn(w['end'])) if w['end'] and w['end']['report_id'] != w['start']['report_id'] else '')
                if key in used: key += '_' + hhmm(a).replace(':', '')
                used.add(key)
                cands.append({'key': key, 'label': '%s (%s): %s to %s' % (w['start']['author'], w['start']['report_id'].split('-')[-1], hhmm(a), hhmm(b))})
                docs.append(window_doc(unit, scope, day, w, 'IW-%s-D%d-%s-%s' % (short(unit), day, hhmm(a).replace(':', ''), key), kids, conflict=cid, alt=key))
            conflicts.append({'id': cid, 'element': 'the fire of %s on %d July (the reports print different clocks)' % (unit if scope == 'regiment' else 'the brigade ' + unit, day), 'rule': 'range_end', 'pdf_note': 'Not a row of the plan.',
                              'candidates': cands, 'register': 'EG-INFFIRE-05', 'ref': None})
    docs.sort(key=lambda d: ((d['from_min'] if d['from_min'] is not None else base(d['day']) + 243), d['id']))
    return recs, roster, by_id, idx, children, reg_ids, ev_out, docs, conflicts, lefts, rejects, rep_info, rep_stats, rej_by, review_excluded


# DEC-RECON-ROSTER-3: the registered attribution gap of Blackford's battalion (DEC-RECON-ROSTER-2: the report OR27-2-R527 was given by the heading rule to the 5th Alabama Infantry) is closed by rule P0-SHARP
# (sharpshooter_report_unit); the table stays for a unit whose report is held under another unit's heading and no rule yet gives it back (none now).
ATTRIBUTION_GAPS = {}


def gaps_of(by_id, reg_ids, ev_out, docs, rep_info, rep_stats, rej_by):
    covered = collections.defaultdict(list)
    for d in docs:
        for u in d['units']: covered[u].append(d['id'])
    evs_by = collections.defaultdict(list)
    for e in ev_out: evs_by[e['unit']].append(e)
    reps_of, brig_reps = collections.defaultdict(list), collections.defaultdict(list)
    for rid, ri in rep_info.items():
        if ri['level'] == 'regiment' and ri['unit']: reps_of[ri['unit']].append(rid)
        if ri['level'] == 'brigade' and ri['brigade']: brig_reps[ri['brigade']].append(rid)
    gaps, not_on = [], []
    for uid in reg_ids:
        u = by_id[uid]
        if u['status'] not in ('on_field', 'partly_on_field'): not_on.append(uid); continue
        if covered.get(uid): continue
        own = sorted(reps_of.get(uid, [])); br = sorted(brig_reps.get(u.get('parent'), [])); mine = evs_by.get(uid, [])
        if not own and not br: kind, why = 'no_report_held', 'no report of the regiment and none of its brigade is among the reports read (Official Records vol. 27 parts 1 and 2, series main): nothing to read a fire clock from'
        elif not own: kind, why = 'no_own_report', 'no report of the regiment is among the reports read; the report(s) of its brigade were read and print no clocked fire event of the brigade'
        elif not mine: kind, why = 'no_clocked_fire_event', "the regiment's own report was read: no sentence holds a fire verb, a clock, a day and the regiment as subject (counts of the search below)"
        else:
            roles = {e['role'] for e in mine}
            kind = 'start_only' if 'start' in roles and 'end' not in roles else ('end_only' if 'end' in roles and 'start' not in roles else 'unpaired')
            why = {'start_only': 'the report prints a clocked start of the fire (opened fire / engaged) and no end of it, so no window is built (no time is invented)', 'end_only': 'the report prints a clocked end (fell back / ceased / relieved / continued until) and no start of the fire, so no window is built',
                   'unpaired': 'the report prints clocked events that do not close into one window (an end before the start, a start on another day than its end, or an unplaced clock)'}[kind]
        held_other = list(ATTRIBUTION_GAPS[uid][2]) if uid in ATTRIBUTION_GAPS else []
        if held_other: kind, why = ATTRIBUTION_GAPS[uid][0], ATTRIBUTION_GAPS[uid][1]
        stats = [{'report': r, 'author': rep_info[r]['author'], **rep_stats.get(r, {}), 'rejected': dict(rej_by.get(r, {}))} for r in own + br + held_other]
        gaps.append({'unit': uid, 'name': u['name'], 'army': u['army'], 'kind': kind, 'why': why, 'reports_read': own + br + held_other, 'own_reports': own, 'brigade_reports': br, 'search': stats,
                     'events': [{'event': e['id'], 'day': e['day'], 'class': e['class'], 'clock_text': e['clock_text'], 'report_id': e['report_id']} for e in mine]})
    return gaps, not_on


PLAY = {
    'cycle_s': {'min': 20, 'max': 30, 'basis': 'plausible-procedural: a man loads and fires once in 20 to 30 s (2 to 3 rounds a minute), inside the training standard of three a minute printed by the manuals held (Casey 1862, drill_infantry.json INF-RATE-01; Hardee 1855, drill_hardee.json: the nine times of loading, load in four times and at will). The product never fires faster than three a minute (gate Q14.4); the tempo of any unit at any minute is not documented (G-ANIM-01).'},
    'spread': {'rule': 'stock_over_window', 'min_cycle_s': 20, 'basis': 'plausible-procedural: where the stock would be spent before the documented window ends (the 5th Michigan: 40 rounds at 3 a minute last 13 to 20 minutes, the report has the fire go on for two hours), the pace is slowed so that the stock lasts the window: every cycle is multiplied by f = (playable seconds of the window) / (stock x 20 s), never below 1. The pace is never faster than the manuals\' three a minute; the report prints the fire as continuing, not at what rate; the fire is not shown as stopping while the report has it go on.'},
    'mode': {'default': 'at_will', 'basis': 'plausible-procedural: "fire at will" (Hardee: load in four times and at will) unless a window prints a volley (fire_mode volley)'},
    'stock': {'union_box_rounds': 40, 'confederate_box_rounds': [30, 40], 'basis': 'inferred: the cartridge box holds 40 rounds (kit/kit_specs.json: cartridge box, right hip, 40 rounds, tin-lined; Ordnance Manual 1861 ORD-OM-ROUNDS-SMALL in drill/ordnance_tables.json: 100 rounds a man, 40 in the box, 60 in the parks of reserve; the "40" is an OCR reading of "10", confidence medium); the Confederate box is a copy of the US pattern with 30 to 40 rounds (kit/kit_specs.json). The plan caps a man at the lower figure of a range (never above any figure). No resupply is modelled (EG-INFFIRE-04).'},
    'smoke_sound': 'every round of the plan is a "fire" event of the animation bus: the effects host draws its smoke and the audio host delays its report by distance / speed of sound (audio3d/planner.mjs), as for every other shot.',
}


def ammunition_lines(recs_by_id):
    out = []
    for n, (rid, unit, scope, day, kind, rounds, approx, quote) in enumerate(R.AMMO, 1):
        r = recs_by_id[rid]; P, text, a0 = rec_text(r)
        i = text.find(quote)
        if i < 0 or text.find(quote, i + 1) >= 0: raise SystemExit('review AMMO: quote not found once in %s: %r' % (rid, quote[:60]))
        v = verified(P, r['id'], a0 + i, a0 + i + len(quote), quote)
        if not v: raise SystemExit('review AMMO: quote not verified in %s' % rid)
        out.append({'id': 'IA-%02d' % n, 'unit': unit, 'scope': scope, 'day': day, 'kind': kind, 'rounds_per_man': rounds, 'approx': approx, 'tier': 'documented', 'report_id': rid, 'author': ('%s %s' % (r.get('rank') or '', r.get('author') or '')).strip(),
                    'printed_page': v['printed_page'], 'part': v['part'], 'offset': v['offset'], 'quote': quote})
    return out


def event_conflicts(ev_out):
    """events of one unit, day, class and role with different clocks in different reports: carried (no window is built from the unpaired ones, so the layer has nothing to choose between)"""
    g = collections.defaultdict(list)
    for e in ev_out:
        if e['scope'] == 'regiment' and e['clock_min'] is not None and e['role'] in ('start', 'end'): g[(e['unit'], e['day'], e['role'], e['class'] if e['role'] == 'start' else 'end')].append(e)
    out = []
    for (u, d, role, cl), es in sorted(g.items()):
        by_rep = {}
        for e in es: by_rep.setdefault(e['report_id'], e)
        if len(by_rep) > 1 and len({e['clock_min'] for e in by_rep.values()}) > 1:
            out.append({'id': 'EC-%s-D%d-%s' % (short(u), d, role.upper()), 'unit': u, 'day': d, 'role': role, 'alternatives': [{'report_id': r, 'author': e['author'], 'clock_text': e['clock_text'], 'clock_min': e['clock_min'], 'event': e['id']} for r, e in sorted(by_rep.items())],
                        'note': 'two reports print different clocks for the same event; no window is built from it (no start or no end), so the scenario has nothing to choose between; carried for the day a window can be built', 'register': 'EG-INFFIRE-05'})
    return out


def doc_of():
    recs, roster, by_id, idx, children, reg_ids, ev_out, docs, conflicts, lefts, rejects, rep_info, rep_stats, rej_by, review_excluded = build()
    gaps, not_on = gaps_of(by_id, reg_ids, ev_out, docs, rep_info, rep_stats, rej_by)
    return {'schema': 'infantry-fire-record-1',
            '_doc': ('The documented fire events of the infantry and the fire windows built from them (Official Records vol. 27 parts 1 and 2, the reports of regiments and brigades; every quote cut from the normalised text and found again in the OCR text at the raw offsets it names). '
                     'Minutes are since 1863-06-01 00:00. A unit with no window here does NOT fire: the layer\'s own activity clause decides and no firing time is invented; `gaps` lists every regiment of the roster with no window, the reports read and the counts of the search. '
                     'A window with `conflict` is one alternative of a source conflict: src/history/fire-windows.mjs chooses by the scenario\'s choice and an unset choice takes the rule `range_end` of C-028 (K9), no report is picked. A window with `scope` brigade is a statement about the BRIGADE '
                     'read for the drawn regiments of that brigade that have no window of their own (tier inferred at best). from_rule civil_dawn: the start is the civil dawn of `day` ("daylight"; inferred), the end `to_min` or the start plus duration_min. '
                     'Fire pace, volley behaviour and cartridge stock are in `play`. The rules of reading and the review of every candidate belong to the generator that built this file.'),
            'play': PLAY, 'rules': {'verbs': [k for k, _ in X.VERBS], 'clock_reach_chars': X.CLOCK_REACH, 'subject_rules': ['P1 own report, first-person or regimental subject', 'P2 a named regiment as subject', 'P3 the brigade as subject in a brigade report (read for regiments without a window, inferred)']},
            'windows': docs, 'events': ev_out, 'conflicts': conflicts, 'event_conflicts': event_conflicts(ev_out), 'ammunition': ammunition_lines({r['id']: r for r in recs}), 'gaps': gaps, 'not_on_field_skipped': not_on, 'read_not_used': [{'report_id': r, 'why': w} for r, w in R.REJECTED_READ],
            'search': {'reports_read': len(rep_info), 'by_level': dict(collections.Counter(r['level'] for r in rep_info.values())), 'events': len(ev_out), 'candidates_not_accepted': review_excluded, 'rejected_by_reason': dict(rejects.most_common()), 'starts_without_end': len(lefts)}}


def main(argv):
    doc = doc_of()
    text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
    if '--check' in argv:
        cur = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        if cur != text: print('infantry-fire-record.json differs from the build'); return 1
        print('infantry-fire-record.json is current'); return 0
    open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
    cov = {u for w in doc['windows'] for u in w['units']}
    own = {u for w in doc['windows'] if w['scope'] == 'regiment' for u in w['units']}
    print('wrote', OUT, '| events', len(doc['events']), '| windows', len(doc['windows']), '| units with a window', len(cov), '(own %d)' % len(own), '| conflicts', len(doc['conflicts']), '| gaps', len(doc['gaps']))
    if '--report' in argv:
        for k, v in doc['search']['rejected_by_reason'].items(): print(' ', v, k)
        for w in doc['windows']: print(w['id'], w['tier'], w['from_iso'] or 'dawn', w['to_iso'], w['units'][:3], w['conflict'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
