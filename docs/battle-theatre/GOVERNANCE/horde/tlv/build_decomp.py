"""Writes GOVERNANCE/timeline_decomposition/<shard>.jsonl from the decomposition tables (decomp_batch*.py) and reports what the merge rule makes of each row.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/build_decomp.py <shard> <module> [<module> ...]     e.g. tlv-01 decomp_batch01a decomp_batch01b"""
import importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import decomp_lib as D, merge_timeline_verification as M

def main(shard, mods):
    ids = []
    for m in mods:
        mod = importlib.import_module(m)
        for fn in mod.ROWS:
            ids.append(fn().id)
    os.makedirs(M.DECOMP, exist_ok=True)
    path = os.path.join(M.DECOMP, shard + '.jsonl')
    D.write(path, ids)
    out = {}
    cache, stats = {}, {'hits': 0, 'misses': 0}
    corr = {i: D.BASE[i] for i in ids}
    for i in ids:
        rec = D.R.ALL[i].record()
        ok, blk = M.evaluate(corr[i], D.SEED[i], cache, stats, None, rec, D.REGISTER)
        out[i] = (ok, blk['element_counts'], blk['element_gaps'][:3] if not ok else [])
    return ids, out

if __name__ == '__main__':
    ids, out = main(sys.argv[1], sys.argv[2:])
    tot = {}
    for i in ids:
        ok, c, g = out[i]
        print('%s %-9s %s' % (i, 'VERIFIED' if ok else 'open', json.dumps(c, sort_keys=True)))
        for k, v in c.items(): tot[k] = tot.get(k, 0) + v
        for x in g:
            if 'seed text not assigned' in x or 'seed_span' in x or 'decomposition' in x: print('     !!', x[:300])
    print(len(ids), 'rows,', sum(tot.values()), 'elements', json.dumps(tot, sort_keys=True))
