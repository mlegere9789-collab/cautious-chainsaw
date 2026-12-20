"""Builds GOVERNANCE/timeline_decomposition/<lane>.jsonl for the T2 series from the decomposition tables (decomp_t2_*.py), with the lane name in each record,
and reports the merge rule's result per row (DEC-TLV-ELEMENTS). Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/build_t2.py tlv-t2-1 decomp_t2_01a decomp_t2_01b ..."""
import importlib, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import decomp_lib as D, merge_timeline_verification as M

LEGACY = re.compile(r'shard|task brief|horde|workstream|CLAUDE\.md|Claude|\bagents?\b', re.I)


def main(lane, mods):
    ids = []
    for m in mods:
        for fn in importlib.import_module(m).ROWS:
            ids.append(fn().id)
    if len(set(ids)) != len(ids):
        raise SystemExit('duplicate ids in the tables')
    os.makedirs(M.DECOMP, exist_ok=True)
    path = os.path.join(M.DECOMP, lane + '.jsonl')
    recs = [D.R.ALL[i].record(lane) for i in ids]
    bad = []
    for rec in recs:
        def walk(o, p):
            if isinstance(o, dict):
                for k, v in o.items():
                    walk(v, p + [k])
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    walk(v, p + [i])
            elif isinstance(o, str) and 'quote' not in p and 'reading' not in p and LEGACY.search(o):
                bad.append((rec['id'], '/'.join(map(str, p)), o[:120]))
        walk(rec, [])
    if bad:
        for b in bad:
            print('LEGACY WORD', b)
        raise SystemExit('record text carries words that must not ship; fix the table or the cited record')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for rec in recs:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    tot = {}
    for rec in recs:
        i = rec['id']
        ok, blk = M.evaluate(D.BASE[i], D.SEED[i], {}, {'hits': 0, 'misses': 0}, None, rec, D.REGISTER)
        c = blk['element_counts']
        print('%s %-9s %s' % (i, 'VERIFIED' if ok else 'open', json.dumps(c, sort_keys=True)))
        for k, v in c.items():
            tot[k] = tot.get(k, 0) + v
        for x in blk['element_gaps']:
            if 'seed text not assigned' in x or 'seed_span' in x or 'decomposition' in x or 'register entry' in x:
                print('     !!', x[:300])
    print(len(recs), 'rows,', sum(tot.values()), 'elements', json.dumps(tot, sort_keys=True))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
