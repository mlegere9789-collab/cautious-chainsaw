"""Open a not_found gap for one (unit, field) pair of a kit evidence group with the stamp of the precision search, and edit lines of the same group, in one atomic step.

Why: when a line is withdrawn (a wrong unit, DEC-QC21-WRONGUNIT / DEC-GAP23-*) and it was the only line of its (unit, field) pair, the pair is open and a not_found gap needs the record of the search
(gap-search-record.json.gz: index, rules, passages and their dispositions, units searched) and the recall of the declared test (scope.recall). This tool does not write a stamp by hand: it calls the
engine's own functions (kit_gap_search2.gap_sig2, load_cards, gap_note; kit_gap_recall_check.stamp) over a search output of kit_gap_search2.run_search and the readings of its cards.

    python3 -I tools/bt/kit_gap_open.py PLAN.json [--dry]

PLAN.json
  group                      the evidence group (us-11c)
  gap                        optional {unit_ids, field, kit_field?, searched [...], prefix_note, register_proposal}: the gap to open (its id is the next number of the group's file at the time of the run)
  search                     [search outputs of kit_gap_search2.run_search] (their cards; the set-aside counts of the gap id given in search_gap_id)
  search_gap_id              the id the gap carried in the search run (a scratch id)
  scan_meta                  path of the scan pickle the search ran over (its document list gives the corpus id)
  verdicts                   {card key: [verdict code n|u|f|p|l|x, reason]} one for every card of the search output that has no verdict in the record yet
  remove_ids                 line ids to take out of the group file
  line_edits                 {line id: {key: new value, null drops the key}}
  new_lines                  [line with id 'NEW:k' (numbered after the last number of the file as it stands; '{NEW:k}' in a text becomes that number)]
Both checkers (plain with --coverage --require-complete, and --strict) must exit 0 on a scratch copy (the group file and the record are edited there, the record through KIT_GAP_RECORD); the live files are
replaced only if their hashes are still those that were read (another lane edits the same files; the merge is by line id on the file as it stands).
"""
import collections, copy, gzip, hashlib, json, os, pickle, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_gap_search as G1
import kit_gap_search2 as G2
import kit_gap_recall_check as RC

EVDIR = K.EV
REC = G2.RECORD


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def dump_record(rec, path):
    with gzip.GzipFile(path, 'wb', mtime=0) as fb:
        fb.write((json.dumps(rec, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8'))


def replace_if_unchanged(path, data, expect):
    tmp = path + '.%d.tmp' % os.getpid()
    with open(tmp, 'wb') as f:
        f.write(data)
    if sha(path) != expect:
        os.remove(tmp)
        return False
    os.replace(tmp, path)
    return True


def checks(group, scratch, rec_path):
    env = dict(os.environ, KIT_GAP_RECORD=rec_path)
    ok = True
    for extra in (['--coverage', '--require-complete'], ['--strict']):
        r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', scratch] + extra, env=env, capture_output=True, text=True, cwd=ROOT)
        print(group, extra, 'exit', r.returncode)
        if r.returncode != 0:
            print('\n'.join(l for l in r.stdout.splitlines() if not l.startswith('  warn'))[-4000:], r.stderr[-1500:])
            ok = False
    return ok


def build(plan, lines, rec):
    """-> (new lines list of json strings in file order, record edits applied in place); raises SystemExit on a problem."""
    group = plan['group']
    nums = [int(o['id'].split(':')[1]) for o in lines if isinstance(o.get('id'), str) and o['id'].startswith(group + ':')]
    mx = max(nums) if nums else 0
    mp = {}
    news = []
    for o in plan.get('new_lines', []):
        key = o.get('id')
        if isinstance(key, str) and key.startswith('NEW:'):
            mp[key] = '%s:%04d' % (group, mx + 1 + len(mp))
    gap = plan.get('gap')
    gid = None
    if gap:
        gid = '%s:%04d' % (group, mx + 1 + len(mp))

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
    for o in plan.get('new_lines', []):
        o = dict(o)
        if o.get('id') in mp:
            o['id'] = mp[o['id']]
        news.append(sub(o))
    remove = set(plan.get('remove_ids', []))
    edits = plan.get('line_edits', {})
    out = []
    seen = set()
    for o in lines:
        lid = o.get('id')
        if lid in remove:
            seen.add(lid)
            continue
        if lid in edits:
            seen.add(lid)
            o = copy.deepcopy(o)
            for k, v in sub(edits[lid]).items():
                if v is None:
                    o.pop(k, None)
                else:
                    o[k] = v
        out.append(o)
    missing = (remove | set(edits)) - seen
    if missing:
        raise SystemExit('lines not in the file as it stands: %s' % sorted(missing))
    out += news
    P_edit = None
    if gap:
        P = rec.setdefault('precision', {})
        with open(plan['scan_meta'], 'rb') as f:
            smeta = pickle.load(f)['meta']
        cid, nfiles, nbytes = G2.corpus_id(smeta['docs'])
        corpus = {'id': cid, 'files': nfiles, 'bytes': nbytes}
        cards = G2.load_cards(plan['search'])
        searches = [json.load(open(p, encoding='utf-8')) for p in plan['search']]
        sa = {}
        for sd in searches:
            for r, n in (sd['counts'].get(plan['search_gap_id']) or {}).items():
                if r in G2.RULES and n:
                    sa[r] = sa.get(r, 0) + n
        units = G1.all_units()
        g = {'type': 'gap', 'id': gid, 'unit_ids': list(gap['unit_ids']), 'field': gap['field']}
        if gap.get('kit_field'):
            g['kit_field'] = gap['kit_field']
        g['searched'] = gap['searched']
        g['result'] = 'not_found'
        g['note'] = ''
        g['register_proposal'] = gap['register_proposal']
        cks, P_pas = [], {}
        for c in cards:
            if plan['search_gap_id'] not in c['gaps'] or c['uid'] not in g['unit_ids']:
                continue
            cks.append(c['ck'])
            have = P.get('passages', {}).get(c['ck'])
            if have is not None:                                 # the passage was read for another gap of the unit: its reading stands
                continue
            v = plan['verdicts'].get(c['ck'])
            if not v or v[0] not in ('n', 'u', 'f', 'p', 'l', 'x'):
                raise SystemExit('card %s has no verdict' % c['ck'])
            P_pas[c['ck']] = {'source': c['rel'], 'offset': c['s'], 'unit_id': c['uid'], 'verdict': G2.VERDICT_CODE[v[0]], 'reason': v[1]}
        for r in sa:
            if r not in P.get('rules', {}):
                raise SystemExit('rule %s is not measured in the record' % r)
        passages_all = dict(P.get('passages', {}))
        passages_all.update(P_pas)
        rg = {'sig': G2.gap_sig2(g, cid), 'candidates': len(cks) + sum(sa.values()), 'read': len(cks), 'set_aside': sa, 'passages': sorted(set(cks)), 'units_searched': list(g['unit_ids']), 'units_with_a_line': []}
        rg['candidates'] = rg['read'] + sum(sa.values())
        g['scope'] = {'index': cid, 'sources': 'all held texts (%d files, %s bytes)' % (nfiles, format(nbytes, ',')), 'sig': G1.gap_sig(g),
                      'unit_terms': sorted({t for u in g['unit_ids'] for t in G1.unit_term_list(units.get(u) or {}, units)}), 'field_terms': G1.field_regex(g),
                      'passages': rg['candidates'], 'parent_level': 0,
                      'precision': {'engine': G2.ENGINE, 'index': cid, 'sig': rg['sig'], 'candidates': rg['candidates'], 'read': rg['read'], 'set_aside': sa}}
        g['note'] = G2.gap_note('', g, rg, passages_all, {r: P['rules'][r] for r in sa}, corpus, sub(gap['prefix_note']))
        RC.stamp(g)

        def P_edit(rec2):
            P2 = rec2['precision']
            P2.setdefault('corpora', {})[corpus['id']] = {'files': corpus['files'], 'bytes': corpus['bytes']}
            P2['passages'].update(P_pas)
            P2['gaps'][gid] = rg
        out.append(g)
    return [json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in out], P_edit, gid


def main(plan_path, dry=False):
    plan = json.load(open(plan_path, encoding='utf-8'))
    group = plan['group']
    gpath = os.path.join(EVDIR, group + '.jsonl')
    for attempt in range(3):
        base = sha(gpath)
        rec_base = sha(REC)
        with open(gpath, encoding='utf-8') as f:
            raw = [x.rstrip('\n') for x in f if x.strip()]
        lines = [json.loads(x) for x in raw]
        with gzip.open(REC, 'rt', encoding='utf-8') as f:
            rec = json.load(f)
        # untouched lines keep their bytes
        built, P_edit, gid = build(plan, lines, rec)
        keep = {json.dumps(o, ensure_ascii=False, separators=(',', ':')): r for o, r in zip(lines, raw)}
        built = [keep.get(b, b) for b in built]
        data = ''.join(x + '\n' for x in built).encode('utf-8')
        sd = tempfile.mkdtemp(prefix='gapopen-')
        scratch = os.path.join(sd, group + '.jsonl')
        with open(scratch, 'wb') as f:
            f.write(data)
        rec_path = REC
        if P_edit:
            P_edit(rec)
            rec_path = os.path.join(sd, 'record.json.gz')
            dump_record(rec, rec_path)
        if not checks(group, scratch, rec_path):
            return 1
        if dry:
            print('dry run ok; gap', gid, 'lines', len(built), 'scratch', sd)
            return 0
        okg = replace_if_unchanged(gpath, data, base)
        if not okg:
            print('the group file changed meanwhile; applying again on the new content')
            continue
        okr = True
        if P_edit:
            okr = False
            for _ in range(5):                       # the group file is replaced: the record entry of its gap follows, merged into the record as it stands
                with gzip.open(REC, 'rt', encoding='utf-8') as f:
                    rec2 = json.load(f)
                h2 = sha(REC)
                P_edit(rec2)
                rp = os.path.join(sd, 'record2.json.gz')
                dump_record(rec2, rp)
                with open(rp, 'rb') as f:
                    okr = replace_if_unchanged(REC, f.read(), h2)
                if okr:
                    break
        print('applied', group, 'gap', gid, 'lines now', len(built), ('record ' + ('replaced' if okr else 'NOT REPLACED')) if P_edit else 'record untouched')
        return 0 if okr else 3
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], '--dry' in sys.argv))
