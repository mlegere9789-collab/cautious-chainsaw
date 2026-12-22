"""The nicknames of brigades, divisions and regiments, tied to their units by held texts (a table, never a guess).

A brigade or division is often named in the held texts by a nickname ('the Iron Brigade', 'the Irish Brigade', 'the Philadelphia Brigade', 'the Stonewall Brigade'), a regiment by a title ('the Orange Blossoms',
'the Bucktails'); the engine of kit_gap_search2.py finds a brigade by its commander's surname and a regiment by its number and state, so a statement made under the nickname alone is missed. This tool builds the
table of nicknames from the held texts and records, for every nickname of the table, the passages of held texts that tie it to the unit:

  brigade / division   a phrase 'the <Name> Brigade|Division' (the name is not a surname in the possessive, not a number or a position word) that stands within 500 characters of the commander's surname of ONE
                       brigade or division of the library, or of two of its regiments by their full designation: a tie. The nickname is taken into the table when at least 4 ties in at least 2 held texts name the same
                       unit and that unit holds at least 60% of all the ties of the phrase.
  regiment             a designation followed within 80 characters by 'known as', 'called', 'styled' or 'or the' and a capitalised title: a tie. The title is taken when at least 3 ties in 2 held texts name the same
                       regiment (the same number and state, the arm word compatible).
  the unit records     the name printed in the units file ('Meredith's Iron Brigade', 'Kelly's Irish Brigade', 'Brewster Excelsior') is a nickname the plan prints; it is taken into the table only when the same test passes.

    python3 -I tools/bt/kit_gap_alias.py build [--out FILE] [--procs 4]       build the table over the held texts of the latest scan
    python3 -I tools/bt/kit_gap_alias.py show                                  print the table
"""
import argparse, collections, json, os, pickle, re, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_gap_search2 as S
import kit_gap_search as G1
import kit_gap_search_cs as C
import kit_evidence_lib as K

ROOT = S.ROOT
TABLE = os.path.join(K.BT, 'GOVERNANCE', 'horde', 'ws-kit', 'unit-nicknames.json')
PHRASE = re.compile(r"(?<![A-Za-z'\u2019])(?:[Tt]he\s+)?((?:[A-Z][A-Za-z-]{2,14})(?:\s+(?:of\s+)?[A-Z][A-Za-z-]{2,14}){0,2})\s+(Brigade|Division)\b")
STOP_FIRST = {'First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Eleventh', 'Twelfth', 'Light', 'Cavalry', 'Infantry', 'Artillery', 'Union', 'Confederate', 'Federal', 'This', 'That',
              'His', 'Her', 'Our', 'The', 'Whole', 'One', 'Two', 'Three', 'Four', 'Army', 'Corps', 'Regular', 'Reserve', 'Same', 'Other', 'Each', 'Both', 'Third', 'Division', 'Brigade', 'Old', 'New', 'Brig', 'Gen', 'General',
              'Col', 'Colonel', 'Major', 'Capt', 'Captain', 'Lieut', 'Lieutenant', 'Maj', 'Hq', 'Headquarters', 'Staff', 'Of', 'And', 'In', 'At', 'To', 'By', 'On', 'From', 'With', 'Hon', 'Mr', 'Chief', 'Adjutant'}
TIE_WINDOW = 500
# phrases the tie test took in and the passages show to name something else (read in the held texts); never in the table
REJECT = {'Red River Division': 'the Red River campaign of 1864, not a body of the army', 'River Division': 'a division of a river command, not a body of the army',
          'Halleck Infantry': 'a name of a person, not a title of the regiment', 'Leppien': 'a surname of a captain, not a title of the regiment'}


_COMMON = set()


def common_words():
    if not _COMMON:
        with open(os.path.join(HERE, 'kit_common_words.json'), encoding='utf-8') as f:
            _COMMON.update(json.load(f))
    return _COMMON


def unit_keys(units):
    """{uid: ([surnames], [(n, state)], level)} of the brigades, divisions and regiments of both armies."""
    keys = {}
    for uid, e in units.items():
        lv = e.get('level')
        if lv in ('brigade', 'division'):
            names = [n for n in G1_surnames(e) if n.lower() not in S.SURNAME_STOP and len(n) >= 4]
            if names:
                keys[uid] = (names, [], lv)
    return keys


def G1_surnames(e):
    out = list(S.commander_surnames(e))
    nm = e.get('name') or ''
    for t in re.findall(r"([A-Z][a-z]+(?:[A-Z][a-z]+)?)", re.sub(r"\([^)]*\)", '', nm)):
        if t not in out and t not in ('Div', 'Brigade', 'Division', 'Iron', 'Irish', 'Corps', 'Excelsior', 'Louisiana', 'Artillery', 'Horse'):
            out.append(t)
    return out


def regiments_of(uid, units):
    return [c for c, ce in units.items() if ce.get('parent') == uid and ce.get('level') in ('regiment', 'battalion')]


def harvest_one(args):
    rel, kind, spec = args
    text = S.read_doc(rel, kind)
    nrx = spec['name_rx']
    desigs = spec['desigs']                            # (n, state) -> [(uid_brigade)]
    out = []
    # the ties of the whole text, once: (position, uid) of a commander's surname of a brigade or division, of a regiment of a brigade by its full designation
    ties = []
    for sm in nrx.finditer(text):
        for uid in spec['by_name'].get(sm.group(1), ()):
            ties.append((sm.start(), uid, 's'))
    for n, st, a, b in S.scan_designations(text):
        for uid in desigs.get((n, st), ()):
            ties.append((a, uid, 'd'))
    if not ties:
        return rel, out
    ties.sort()
    pos = [t[0] for t in ties]
    import bisect
    for m in PHRASE.finditer(text):
        words = re.findall(r"[A-Za-z-]+", m.group(1))
        if not words or words[-1] in STOP_FIRST or words[0] in STOP_FIRST:
            continue
        if text[m.end(1):m.end(1) + 1] in ("'", '\u2019'):
            continue
        i = bisect.bisect_left(pos, m.start() - TIE_WINDOW)
        j = bisect.bisect_right(pos, m.end() + TIE_WINDOW)
        if i == j:
            continue
        # the nearest tie: a surname counts as one, a designation counts as one for its brigade
        best = min(ties[i:j], key=lambda t: abs(t[0] - m.start()))
        keys = {words[-1] + ' ' + m.group(2)}
        if len(words) >= 2 and re.match(r'^[A-Z][a-z]{2,}$', words[-2]) and words[-2].lower() not in ('the', 'tlie', 'grand', 'old'):
            keys.add(words[-2] + ' ' + words[-1] + ' ' + m.group(2))
        for k in keys:
            out.append((k, rel, m.start(), {best[1]: 1}, text[max(0, m.start() - 80):m.end() + 120].replace('\n', ' ')))
    return rel, out


def reg_harvest_one(args):
    rel, kind, spec = args
    text = S.read_doc(rel, kind)
    out = []
    rx = re.compile(r"(?:known\s+as|called|styled|or)\s+(?:the\s+)?[\"\u201c']?([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})[\"\u201d']?", re.I)
    for n, st, s_, e_ in S.scan_designations(text):
        if (n, st) not in spec['regs']:
            continue
        m = re.match(r"[\s,.;:()\-]{0,4}(?:\w+\s+){0,3}?(?:infantry|volunteers|regiment|cavalry)?[\s,.;:()\-]{0,4}(known\s+as|called|styled|or\s+the)\s+(?:the\s+)?[\"\u201c']?([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})", text[e_:e_ + 90])
        if m:
            out.append((m.group(2), (n, st), rel, s_, text[max(0, s_ - 20):e_ + 100].replace('\n', ' ')))
    return rel, out


def build(out_path=TABLE, procs=4):
    scan_path = sorted((os.path.join(S.GS2, x) for x in os.listdir(S.GS2) if x.startswith('scan-') and x.endswith('.pkl')), key=os.path.getmtime)[-1]
    with open(scan_path, 'rb') as f:
        meta = pickle.load(f)['meta']
    docs = meta['docs']
    units = G1.all_units()
    keys = unit_keys(units)
    by_name = collections.defaultdict(list)
    for uid, (names, _d, _lv) in keys.items():
        for n in names:
            by_name[n].append(uid)
    name_rx = S.name_regex(by_name)
    desigs = collections.defaultdict(list)
    for uid in keys:
        for r in regiments_of(uid, units):
            sp = S.unit_spec(r, units)
            for d in sp['desig']:
                desigs[d].append(uid)
    spec = {'names': {u: k[0] for u, k in keys.items()}, 'name_rx': name_rx, 'by_name': dict(by_name), 'desigs': dict(desigs)}
    t0 = time.time()
    phrases = collections.defaultdict(list)
    with Pool(procs) as pool:
        for k, (rel, rows) in enumerate(pool.imap_unordered(harvest_one, [(d[0], d[1], spec) for d in docs], chunksize=4)):
            for ph, rel_, off, ties, snip in rows:
                phrases[ph].append((rel_, off, ties, snip))
            if k % 300 == 0:
                print('harvest %d/%d %.0fs' % (k, len(docs), time.time() - t0), flush=True)
    seeds = collections.defaultdict(set)                       # words the plan prints in the name of a brigade besides the surname ('Meredith's Iron Brigade': Iron)
    for uid, e in units.items():
        if e.get('level') in ('brigade', 'division'):
            for w in re.findall(r"[A-Z][a-z]{3,}", re.sub(r"[A-Z][a-z]+[\u2019']s", '', (e.get('name_printed') or e.get('name') or '')).replace('Brigade', '').replace('Division', '')):
                seeds[uid].add(w)
    table = []
    for ph, occ in phrases.items():
        if len(occ) < 4:
            continue
        tot = collections.Counter()
        docs_of = collections.defaultdict(set)
        ex = collections.defaultdict(list)
        for rel, off, ties, snip in occ:
            for uid, n in ties.items():
                tot[uid] += 1
                docs_of[uid].add(rel)
                if len(ex[uid]) < 3 and (not ex[uid] or ex[uid][-1]['source'] != rel):
                    ex[uid].append({'source': rel, 'offset': off, 'quote': snip})
        if not tot:
            continue
        uid, n = tot.most_common(1)[0]
        allties = sum(tot.values())
        w0 = ph.split()[0]
        if re.match(r"^(?:See|Mrs|Total|Regiment)$", w0) or (w0.endswith('s') and w0[:-1].lower() in {x.lower() for e in units.values() for x in G1_surnames(e)}) or w0.lower() in {x.lower() for x in G1_surnames(units[uid])}:
            continue
        thes = sum(1 for rel, off, ties_, snip in occ if re.search(r'\b[Tt]he\s+(?:[A-Z][\w-]*\s+){0,1}%s' % re.escape(w0), snip))
        seeded = w0 in seeds.get(uid, ())
        if not seeded and w0.lower() in common_words():
            continue
        if thes / len(occ) < (0.2 if seeded else 0.4):
            continue
        if (n >= 8 and len(docs_of[uid]) >= 3 and n / allties >= 0.5) or (seeded and n >= 3 and len(docs_of[uid]) >= 2 and n / allties >= 0.35):
            table.append({'alias': ph, 'unit_id': uid, 'level': units[uid].get('level'), 'ties': n, 'all_ties': allties, 'texts': len(docs_of[uid]), 'passages': ex[uid]})
    # regiments
    regs = {}
    for uid, e in units.items():
        if e.get('level') in ('regiment', 'battalion'):
            sp = S.unit_spec(uid, units)
            for d in sp['desig']:
                regs.setdefault(d, []).append(uid)
    rspec = {'regs': regs}
    rphr = collections.defaultdict(list)
    with Pool(procs) as pool:
        for k, (rel, rows) in enumerate(pool.imap_unordered(reg_harvest_one, [(d[0], d[1], rspec) for d in docs], chunksize=4)):
            for title, d_, rel_, off, snip in rows:
                rphr[(title, d_)].append((rel_, off, snip))
            if k % 300 == 0:
                print('regiments %d/%d %.0fs' % (k, len(docs), time.time() - t0), flush=True)
    for (title, d_), occ in rphr.items():
        if len(occ) >= 3 and len({o[0] for o in occ}) >= 2 and title.split()[0] not in STOP_FIRST:
            for uid in regs.get(d_, ()):
                table.append({'alias': title, 'unit_id': uid, 'level': 'regiment', 'ties': len(occ), 'all_ties': len(occ), 'texts': len({o[0] for o in occ}),
                              'passages': [{'source': o[0], 'offset': o[1], 'quote': o[2]} for o in occ[:3]]})
    table = [r for r in table if r['alias'] not in REJECT]
    table.sort(key=lambda r: (r['unit_id'], r['alias']))
    out = {'built': time.strftime('%Y-%m-%d'), 'scan': os.path.basename(scan_path), 'texts': len(docs),
           'rejected': REJECT, 'method': __doc__.split('A brigade or division', 1)[-1].strip().split('\n\n')[0][:1800], 'aliases': table}
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print('aliases:', len(table), 'in %.0fs' % (time.time() - t0))
    return out


_LOADED = {}


def load(path=TABLE):
    if path not in _LOADED:
        try:
            with open(path, encoding='utf-8') as f:
                _LOADED[path] = json.load(f)
        except OSError:
            _LOADED[path] = {'aliases': []}
    return _LOADED[path]


def aliases_by_unit(path=TABLE):
    out = collections.defaultdict(list)
    for a in load(path)['aliases']:
        out[a['unit_id']].append(a['alias'])
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('build', 'show'))
    ap.add_argument('--out', default=TABLE)
    ap.add_argument('--procs', type=int, default=4)
    a = ap.parse_args(argv)
    if a.cmd == 'build':
        build(a.out, a.procs)
    else:
        for r in load(a.out)['aliases']:
            print('%-28s %-34s ties %3d of %3d in %2d texts' % (r['alias'], r['unit_id'], r['ties'], r['all_ties'], r['texts']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
