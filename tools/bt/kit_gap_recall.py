"""The recall of the gap search: how many of the statements known to exist does a search of a gap's unit and field reach?

A gap 'not found' is only as strong as the recall of the search that found nothing: it means 'not found by a search of recall r', not 'absent from the library'. This module measures r.

The population is every evidence line of the Union and the Confederate groups whose quote is a quote of the text layer of a held text (a documented or inferred line of one of the fields below; a table row
read from a scan image is not a quote of a text layer). Each line is a statement known to exist. A seeded stratified sample is drawn (n lines, the strata the fields below, each stratum split between the two
sides); for each line a synthetic gap of its unit and field is searched over the text the line stands in, by the engine of kit_gap_search2.py (`run_search`) and by its context sections (`run_context`);
the line is FOUND when a card of the unit and the text has a hit within 1,500 characters of the quote (or the region of a heading or row card holds the quote, or an item of the promoted rules X3_ENTRY and X7_OWN
lies there). The Union lines are searched with the engine as it is, the Confederate lines with the engine patched by kit_gap_search_cs.install().

    python3 -I tools/bt/kit_gap_recall.py run SEED [N] [--out FILE] [--workdir DIR]       draw and search one sample
    python3 -I tools/bt/kit_gap_recall.py population                                         the size of every stratum
"""
import argparse, collections, json, os, pickle, random, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_gap_search as G1
import kit_gap_search2 as S
import kit_gap_search_cs as C
from kit_gap_recall_check import *          # the declared recall: load_recall, stamp, recall_findings
from kit_gap_recall_check import RECALL_FILE

ROOT = S.ROOT
STRATA = ('strength', 'casualties', 'horses', 'guns', 'arms', 'dress', 'flags', 'commander', 'officer')       # 'officer' = the rank-and-name field (company officers, staff, surgeons)
SIDES = ('us', 'cs')
EXTRA_STRATA = ('roster',)          # tested on a sample of its own (the gaps of the roster field of the support bodies), not in the 300
FIELD_OF_STRATUM = {'flags': 'dress'}


def stratum_of(o):
    f = o.get('field')
    if f == 'dress' and o.get('kit_field') == 'flag_or_instrument':
        return 'flags'
    return f if f in STRATA or f in EXTRA_STRATA else None


def named_units():
    """The units the engine can name in a text (a regiment, a battery or a body named by its commander: brigade, division, artillery battalion), per side; the bodies of the other levels (corps, army, support troops and
    defaults named by their function) are searched by the phrase engine of kit_gap_search2.py (`phrases`) and not measured here."""
    units = G1.all_units()
    out = {'us': set(), 'cs': set()}
    for uid in units:
        if S.unit_spec(uid, units)['kind']:
            out['us'].add(uid)
    C.install()
    try:
        for uid in units:
            if S.unit_spec(uid, units)['kind']:
                out['cs'].add(uid)
    finally:
        C.uninstall()
    return out


def population(groups=None):
    """[{'id','unit','field','stratum','side','kit_field','rel','offset','end','group'}]"""
    units = G1.all_units()
    named = named_units()
    reg = K.registry()
    out = []
    for fn in sorted(os.listdir(K.EV)):
        if not fn.endswith('.jsonl') or fn == 'examples.jsonl':
            continue
        grp = fn[:-6]
        if not (grp.startswith('us-') or grp.startswith('cs-') or grp == 'army-hq') or (groups and grp not in groups):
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
            st = stratum_of(o)
            if st is None or o.get('quote_mode') == 'image_row' or o.get('unit_id') not in units or o.get('tier') not in ('documented', 'inferred'):
                continue
            rec = reg.get(o.get('source_id')) or decl.get(o.get('source_id'))
            lp = (rec or {}).get('local_path')
            if not lp or not os.path.isfile(os.path.join(ROOT, lp)) or not isinstance(o.get('offset'), int) or not o.get('quote'):
                continue
            side = 'cs' if C.is_cs_unit(o['unit_id'], units) else 'us'
            if o['unit_id'] not in named[side]:
                continue
            out.append({'id': o['id'], 'unit': o['unit_id'], 'field': o['field'], 'stratum': st, 'side': side, 'kit_field': o.get('kit_field'), 'rel': lp.replace(os.sep, '/'),
                        'offset': o['offset'], 'end': o['offset'] + len(o['quote']), 'group': grp})
    return out


def latest_scan():
    gs2 = S.GS2
    return sorted((os.path.join(gs2, x) for x in os.listdir(gs2) if x.startswith('scan-') and x.endswith('.pkl')), key=os.path.getmtime)[-1]


def quotas(n, strata=STRATA):
    """n lines over the strata (equal shares, the remainder to the first strata), each split between the two sides (the odd line to the Union)."""
    base, extra = divmod(n, len(strata))
    q = {}
    for i, s in enumerate(strata):
        m = base + (1 if i < extra else 0)
        q[(s, 'us')] = (m + 1) // 2
        q[(s, 'cs')] = m // 2
    return q


def draw(pop, n, seed, strata=STRATA, exclude=()):
    """The stratified seeded sample: per stratum and side the quota of lines (all of them when the stratum holds fewer; the shortfall goes to the other side of the stratum)."""
    rng = random.Random(seed)
    ex = set(exclude)
    q = quotas(n, strata)
    by = collections.defaultdict(list)
    for p in pop:
        if p['id'] not in ex:
            by[(p['stratum'], p['side'])].append(p)
    for k in by:
        by[k].sort(key=lambda p: p['id'])
    out = []
    for s in strata:
        take = {sd: min(q[(s, sd)], len(by[(s, sd)])) for sd in SIDES}
        short = sum(q[(s, sd)] - take[sd] for sd in SIDES)
        for sd in SIDES:
            if short and take[sd] < len(by[(s, sd)]):
                add = min(short, len(by[(s, sd)]) - take[sd])
                take[sd] += add
                short -= add
        for sd in SIDES:
            out += rng.sample(by[(s, sd)], take[sd])
    return out


def _canon(scan_meta):
    canon = {}
    for rel, kind, copies in scan_meta['docs']:
        canon[rel] = rel
        for c in copies:
            canon[c] = rel
    return canon


def run_side(sample, side, scan_meta, workdir, window=S.CTX_WINDOW, tag='', reuse=None):
    """Search the sample lines of one side; returns [{line, engine, context, by}]."""
    if not sample:
        return []
    cs_mode = side == 'cs'
    if cs_mode:
        C.install()
    try:
        units = G1.all_units()
        canon = _canon(scan_meta)
        sp_all = {u: S.unit_spec(u, units) for u in sorted({p['unit'] for p in sample})}
        need, surn = S.needed_designations(sp_all), S.needed_surnames(sp_all, units)
        mini_docs = sorted({canon[p['rel']] for p in sample})
        kinds0 = {rel: kind for rel, kind, _c in scan_meta['docs']}
        copies0 = {rel: c for rel, _k, c in scan_meta['docs']}
        mini = {'meta': {'need': sorted(need), 'surnames': sorted(surn), 'docs': [[d, kinds0[d], copies0[d]] for d in mini_docs]}, 'docs': {}}
        for d in mini_docs:
            r_, v_ = S.scan_one((d, kinds0[d], need, surn))
            mini['docs'][r_] = v_
        os.makedirs(workdir, exist_ok=True)
        mp = os.path.join(workdir, 'mini-%s%s.pkl' % (tag, side))
        with open(mp, 'wb') as f:
            pickle.dump(mini, f, protocol=4)
        syn = []
        for k, p in enumerate(sample):
            g = {'field': p['field'], 'kit_field': p['kit_field']}
            syn.append({'id': 'T:%04d' % k, 'group': 'T', 'units': [p['unit']], 'fields': [(f, kf, re.compile(rx, re.I)) for f, kf, rx in G1.gap_field_regexes(g)], 'gap': g})
        save = (S.us_gaps, S.specs_for)
        try:
            S.us_gaps = lambda groups=None: syn
            S.specs_for = lambda groups=None: (dict(sp_all), units)
            ep, cp = os.path.join(reuse or workdir, 'engine-%s%s.json' % (tag, side)), os.path.join(reuse or workdir, 'context-%s%s.json' % (tag, side))
            if reuse and os.path.exists(ep) and os.path.exists(cp):          # development runs: the engine and its context sections are unchanged, only the new mechanisms run again
                r1, r2 = json.load(open(ep, encoding='utf-8')), json.load(open(cp, encoding='utf-8'))
            else:
                r1 = S.run_search(mp, os.path.join(workdir, 'engine-%s%s.json' % (tag, side)), None)
                r2 = S.run_context(mp, os.path.join(workdir, 'context-%s%s.json' % (tag, side)), None, window)
            import kit_gap_ctx2 as X2
            r3 = X2.run(mp, os.path.join(workdir, 'ctx2-%s%s.json' % (tag, side)), None, verbose=False, exclude_pairs={(p['unit'], canon[p['rel']]) for p in sample})
            r2 = dict(r2, cards=r2['cards'] + r3['cards'])
        finally:
            S.us_gaps, S.specs_for = save
    finally:
        if cs_mode:
            C.uninstall()
    kinds_ctx = S.CTX_KINDS

    def found(cards, gid, p):
        for c in cards:
            if canon.get(c['rel'], c['rel']) != canon[p['rel']] or (c['uid'] != p['unit'] and p['unit'] not in c.get('units', ())) or (gid not in c['gaps'] and gid not in c.get('gap_ids', ())):
                continue
            if any(p['offset'] - 1500 <= pos <= p['end'] + 1500 for pos, _w in (c['gaps'].get(gid) or c.get('hits') or [])):
                return True
            if c['kind'] in ('heading', 'row') and c['lo'] <= p['offset'] < c['hi']:
                return True
        return False

    def promoted(r, gid, p):
        for rid in ('X3_ENTRY', 'X7_OWN'):
            for g_, u_, rel_, s_, e_, _why in (r['rules'].get(rid) or {'sample': []})['sample']:
                if g_ == gid and u_ == p['unit'] and canon.get(rel_, rel_) == canon[p['rel']] and p['offset'] - 1500 <= s_ <= p['end'] + 1500:
                    return True
        return False

    def aside(r, gid, p):
        out = []
        for rid in S.RULES:
            if rid in ('X3_ENTRY', 'X7_OWN'):
                continue
            for g_, u_, rel_, s_, e_, _why in (r['rules'].get(rid) or {'sample': []})['sample']:
                if g_ == gid and u_ == p['unit'] and canon.get(rel_, rel_) == canon[p['rel']] and p['offset'] - 1500 <= s_ <= p['end'] + 1500:
                    out.append(rid)
                    break
        return out
    res = []
    kinds_present = sorted({c['kind'] for c in r2['cards']})
    for k, p in enumerate(sample):
        gid = 'T:%04d' % k
        e = found(r1['cards'], gid, p) or promoted(r1, gid, p)
        by = sorted({c['kind'][4:] for c in r2['cards'] if c['kind'].startswith('ctx:') and found([c], gid, p)})
        c = e or bool(by)
        res.append(dict(p, engine=e, context=c, by=by, aside=[] if c else aside(r1, gid, p)))
    return res


def population_snapshot(path, canon=None):
    """The population is frozen in a file when a sample is drawn (the evidence files change while other lanes work): the file is read again for every later draw of the same snapshot."""
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    pop = [p for p in population() if canon is None or p['rel'] in canon]
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(pop, f)
    return pop


def run(seed, n=300, workdir=None, strata=STRATA, exclude=(), pop=None, reuse=None, snapshot=None):
    scan_path = latest_scan()
    with open(scan_path, 'rb') as f:
        scan_meta = pickle.load(f)['meta']
    canon = _canon(scan_meta)
    if snapshot:
        pop = population_snapshot(snapshot, canon)
    pop = pop if pop is not None else [p for p in population() if p['rel'] in canon]
    sample = draw(pop, n, seed, strata, exclude)
    workdir = workdir or os.path.join(S.GS2, 'recall-%d' % os.getpid())
    t0 = time.time()
    res = []
    for side in SIDES:
        res += run_side([p for p in sample if p['side'] == side], side, scan_meta, workdir, tag='%d-' % seed, reuse=reuse)
    out = summarize(res, strata)
    out.update({'seed': seed, 'strata': list(strata), 'n': len(res), 'scan': os.path.basename(scan_path), 'seconds': round(time.time() - t0), 'lines': res})
    return out


def interval(k, n):
    lo, hi = S.clopper_pearson(n - k, n)
    return [round(1 - hi, 4), round(1 - lo, 4)]            # the interval of the recall (found of n)


def summarize(res, strata=STRATA):
    def block(rows):
        n = len(rows)
        e = sum(1 for x in rows if x['engine'])
        c = sum(1 for x in rows if x['context'])
        return {'n': n, 'engine': e, 'found': c, 'recall': round(c / n, 4) if n else None, 'interval': interval(c, n) if n else None}
    out = {'all': block(res), 'by_field': {}, 'by_side': {}, 'by_field_side': {}}
    for s in strata:
        out['by_field'][s] = block([x for x in res if x['stratum'] == s])
        for sd in SIDES:
            out['by_field_side']['%s/%s' % (s, sd)] = block([x for x in res if x['stratum'] == s and x['side'] == sd])
    for sd in SIDES:
        out['by_side'][sd] = block([x for x in res if x['side'] == sd])
    out['by_mechanism'] = dict(collections.Counter(m for x in res for m in x['by']))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# the mechanical update of every not_found gap line (scope.recall and the sentence of the note); dispositions, passages and rules stay as they are
def stamp_all(apply=False, groups=None, scratch=None):
    """Stamp every not_found gap line of the evidence files; each touched group is checked (--coverage --require-complete and --strict) on a scratch copy first, the file is replaced only when it did not change
    meanwhile. Returns {group: number of gaps changed}."""
    import hashlib, subprocess, tempfile
    rec = load_recall()
    if not rec:
        raise SystemExit('no declared recall: %s' % RECALL_FILE)
    scratch = scratch or tempfile.mkdtemp(prefix='stamp-')
    done = {}
    for fn in sorted(os.listdir(K.EV)):
        if not fn.endswith('.jsonl') or fn == 'examples.jsonl' or (groups and fn[:-6] not in groups):
            continue
        group = fn[:-6]
        path = os.path.join(K.EV, fn)
        for attempt in range(3):
            with open(path, 'rb') as f:
                raw = f.read()
            sha = hashlib.sha256(raw).hexdigest()
            lines = raw.decode('utf-8').split('\n')
            out, n = [], 0
            for ln in lines:
                if ln.strip() and '"type": "gap"' in ln[:60] or ln.strip() and '"type":"gap"' in ln[:60]:
                    o = json.loads(ln)
                    if stamp(o, rec):
                        ln = json.dumps(o, ensure_ascii=False, separators=(',', ':'))
                        n += 1
                out.append(ln)
            if not n:
                break
            data = '\n'.join(out).encode('utf-8')
            sp = os.path.join(scratch, fn)
            with open(sp, 'wb') as f:
                f.write(data)
            ok = True
            for extra in (['--coverage', '--require-complete'], ['--strict']):
                r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', sp] + extra, capture_output=True, text=True)
                if r.returncode != 0 and extra == ['--strict']:
                    rb = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', path, '--strict'], capture_output=True, text=True)
                    new = sorted(S.error_keys(r.stdout) - S.error_keys(rb.stdout))
                    if new:
                        print(group, 'new strict errors', new[:5])
                        ok = False
                elif r.returncode != 0:
                    print(group, extra, 'exit', r.returncode, r.stdout[-600:])
                    ok = False
            if not ok:
                raise SystemExit('stamp of %s refused by the checker' % group)
            if apply:
                if S._write_atomic(path, data, sha):
                    done[group] = n
                    break
                print(group, 'changed meanwhile; stamping again')
            else:
                done[group] = n
                break
    return done


LIMITS = {
    'L1': {'short': 'a statement that exists only as a table row or a list whose row labels the text layer prints apart from the figures, or without them, is not reached by the name of a unit.',
           'why': 'the figure and its label are separate lines of the text layer (or the label alone is the quote): no sentence, row or heading of the unit holds both; the page geometry that would join them is held only for the few texts with a layout file (digits2/hocr), none of which holds these tables', 'fields': ['strength', 'casualties', 'horses', 'guns', 'commander', 'officer']},
    'L2': {'short': 'a designation, a rank or a name that the text layer damaged by more than one letter (an ordinal, a state, a figure read as letters), and a word broken at a line end, are not read.',
           'why': 'the printed form is not in the text layer: no tolerant reading recovers a number or a name damaged beyond the slips of one letter and the common pairs (rn/m, cl/d, li/h, ii/u)', 'fields': ['strength', 'casualties', 'horses', 'guns', 'arms', 'dress', 'flags', 'commander', 'officer']},
    'L3': {'short': 'a body named only by a bare ordinal or surname in a list, or by a nickname that no held text ties to it with the required number of passages (the Irish Brigade, the Excelsior Brigade), is reached only inside the report or book of its brigade or division.',
           'why': 'the nickname table (unit-nicknames.json) admits a nickname only when at least 8 passages of 3 held texts tie it to one unit (3 of 2 for a word the plan prints in the unit\'s name); the held texts name the Irish, Excelsior, Stonewall, Philadelphia and Vermont brigades too seldom beside a commander or two regiments', 'fields': ['strength', 'casualties', 'arms', 'dress', 'flags', 'commander', 'officer']},
    'L4': {'short': 'an officer or an acting commander whom no evidence line ties to the unit (a staff officer in a signature, a colonel who took a brigade) is not recognised as its commander or officer.',
           'why': 'the acting-commander names come from the lines of the evidence files for the unit and its organization table; a name that stands in none of them cannot be searched', 'fields': ['strength', 'guns', 'horses', 'commander', 'officer']},
    'L5': {'short': 'a passage that names neither the unit nor a body above it, and stands in no report or book the search can declare to be the unit\'s or its commander\'s (an observer\'s remark, a pronoun a page after the name), is not reached.',
           'why': 'the subject of such a passage is given by the reader\'s knowledge of the book, not by a word of the text that a search can read', 'fields': ['strength', 'casualties', 'arms', 'dress', 'flags', 'guns', 'horses']},
    'L7': {'short': 'the roster field is searched by the name of the unit in a sentence, a heading or a row that holds a figure or a word of the field; the rows of the organization tables that name the unit with its officers are read for the commander and officer fields only.',
           'why': 'the roster gap has no figure or item word to ask of a row: every row that names the unit would be a card, so the mechanisms of the commander and officer fields (list, oob) are not applied to it', 'fields': ['roster']},
    'L6': {'short': 'the recall of that search is not measured (the bodies are not named by a number and state, a battery letter or a commander, so the sample of the test holds none of them).',
           'why': 'the phrase search of kit_gap_search2.py names these bodies by their function; no evidence line of the sample can be searched as a gap of a body so named', 'fields': ['strength', 'casualties', 'horses', 'guns', 'arms', 'dress', 'flags', 'commander', 'officer', 'roster']},
}


def build_record(final_path, roster_path, classes_path, snapshot_path, dev, earlier, out_path):
    """The declared test: the sample of the final seed, its recall per field with the 95% interval, the limits that its misses show (classes read by hand and kept in classes_path), and the population it was drawn from."""
    import gzip, hashlib
    with open(final_path, encoding='utf-8') as f:
        fin = json.load(f)
    with open(roster_path, encoding='utf-8') as f:
        ros = json.load(f)
    with open(classes_path, encoding='utf-8') as f:
        classes = json.load(f)
    raw = open(snapshot_path, 'rb').read()
    pop = json.loads(raw.decode('utf-8'))
    popc = collections.Counter('%s/%s' % (p['stratum'], p['side']) for p in pop)
    named = named_units()
    units = G1.all_units()
    unnamed = sorted(u for u in units if u not in named['us'] and u not in named['cs'])
    declared, miss_by = {}, collections.defaultdict(collections.Counter)
    for x in fin['lines'] + ros['lines']:
        if not x['context']:
            miss_by[x['stratum']][classes.get(x['id'], '?')] += 1
    for st, b in list(fin['by_field'].items()) + list(ros['by_field'].items()):
        sides = {sd: [fin['by_field_side'].get('%s/%s' % (st, sd), ros['by_field_side'].get('%s/%s' % (st, sd)))['found'], (fin['by_field_side'].get('%s/%s' % (st, sd)) or ros['by_field_side']['%s/%s' % (st, sd)])['n']] for sd in SIDES}
        declared[st] = {'recall': b['recall'], 'interval': b['interval'], 'found': b['found'], 'n': b['n'], 'by_side': sides, 'limits': sorted(l for l in miss_by[st] if l in LIMITS), 'misses_by_class': dict(miss_by[st])}
    lines = [[x['id'], x['unit'], x['stratum'], x['side'], bool(x['engine']), bool(x['context']), x['by'], classes.get(x['id'], '') if not x['context'] else ''] for x in fin['lines'] + ros['lines']]
    out = {'_doc': 'The recall of the gap search (tools/bt/kit_gap_recall.py): statements known to exist, searched as gaps. Every not_found gap carries the recall of its field (scope.recall, the sentence of its note); the checker reads this file.',
           'test': {'id': 'recall-%d' % fin['seed'], 'date': time.strftime('%Y-%m-%d'), 'seed': fin['seed'], 'n': fin['n'], 'roster_n': ros['n'], 'scan': fin['scan'],
                    'engine': 'kit_gap_search2 precision-1 with its context sections (run_context) and the mechanisms of kit_gap_ctx2 (rec, list, sec, oob, army, with the item vocabulary and the nickname table)',
                    'found_definition': 'a synthetic gap of the unit and the field of an evidence line is searched over the text the line stands in; the line is found when a card of the unit (or of a body above it that stands for it) has a hit within 1,500 characters of the quote, or the region of a heading or row card holds the quote, or an item of the promoted rules X3_ENTRY and X7_OWN lies there',
                    'population': {'sha256': hashlib.sha256(raw).hexdigest(), 'size': len(pop), 'by_stratum_side': dict(sorted(popc.items())), 'kept': 'evidence lines of the us-, cs- and army-hq groups whose quote is a quote of the text layer of a held text, tier documented or inferred, of a unit the engine names (a regiment, a battery or a body named by its commander)'},
                    'sample': 'stratified: 300 lines over nine fields (strength, casualties, horses, guns, arms, dress, flags, commander, officer), each field split between the Union and the Confederate side; roster on a sample of its own',
                    'overall': fin['all'], 'engine_alone_found': fin['all']['engine'], 'by_mechanism': fin['by_mechanism'], 'by_field_side': {**fin['by_field_side'], **ros['by_field_side']},
                    'development_draws': dev, 'earlier_final_draws': earlier},
           'declared': declared, 'limits': {k: {'short': v['short'], 'why': v['why'], 'fields': v['fields']} for k, v in LIMITS.items()}, 'unnamed_units': unnamed, 'lines': lines}
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    pg = os.path.join(os.path.dirname(out_path), 'gap-recall-population.json.gz')
    with gzip.GzipFile(pg, 'wb', mtime=0) as fb:
        fb.write(raw)
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('run', 'population', 'stamp'))
    ap.add_argument('rest', nargs='*')
    ap.add_argument('--out')
    ap.add_argument('--workdir')
    ap.add_argument('--reuse')
    ap.add_argument('--snapshot')
    ap.add_argument('--strata')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args(argv)
    if a.cmd == 'stamp':
        r = stamp_all(apply=a.apply, groups=a.rest or None)
        print('gaps stamped:', sum(r.values()), r)
        return 0
    if a.cmd == 'population':
        c = collections.Counter((p['stratum'], p['side']) for p in population())
        for k, v in sorted(c.items()):
            print(k, v)
        return 0
    seed = int(a.rest[0])
    n = int(a.rest[1]) if len(a.rest) > 1 else 300
    strata = tuple(a.strata.split(',')) if a.strata else STRATA
    r = run(seed, n, workdir=a.workdir, reuse=a.reuse, snapshot=a.snapshot, strata=strata)
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as f:
            json.dump(r, f)
    print('seed %d n %d: engine %d, with context %d (%.1f%%, 95%% interval %s) in %ds' % (seed, r['n'], r['all']['engine'], r['all']['found'], 100 * r['all']['recall'], r['all']['interval'], r['seconds']))
    for s in strata:
        b = r['by_field'][s]
        print('  %-10s %3d/%3d %5.1f%%   us %s  cs %s' % (s, b['found'], b['n'], 100 * b['recall'] if b['n'] else 0, '%d/%d' % (r['by_field_side'][s + '/us']['found'], r['by_field_side'][s + '/us']['n']), '%d/%d' % (r['by_field_side'][s + '/cs']['found'], r['by_field_side'][s + '/cs']['n'])))
    print('  by mechanism', r['by_mechanism'])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
