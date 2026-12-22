#!/usr/bin/env python3
"""Item-by-item comparison of each gate on the base tree and on this tree: python3 gate-diff.py gates > gates/item-diff.txt   (reads <gate>-base/<Qnn>.json[.gz] and <gate>-mine/...)"""
import gzip, json, os, sys, collections
G = sys.argv[1]
def load(d, q):
    for n in (f'{q}.json', f'{q}.json.gz'):
        p = os.path.join(G, d, n)
        if os.path.exists(p): return json.load(gzip.open(p, 'rt') if n.endswith('.gz') else open(p))
def items(r):
    o = {}
    for k in ('items', 'rows', 'results'):
        if isinstance(r.get(k), list):
            for it in r[k]: o[str(it.get('id') or it.get('item') or json.dumps(it)[:80])] = it
            return o
    for v in r.values():
        if isinstance(v, list) and v and isinstance(v[0], dict) and ('verdict' in v[0] or 'status' in v[0]):
            for it in v: o[str(it.get('id') or it.get('item') or json.dumps(it)[:80])] = it
            return o
    return o
print('# item-by-item comparison of each gate on the base tree (round-8 HEAD with the arrival memo patch) and this tree')
for gate, q in (('q23', 'Q23'), ('q03', 'Q03'), ('q06', 'Q06'), ('q04', 'Q04'), ('q05', 'Q05')):
    b, m = load(gate + '-base', q), load(gate + '-mine', q)
    if not b or not m: print(f'{q}: {"base" if not b else "mine"} result not present'); continue
    ib, im = items(b), items(m); vk = lambda it: it.get('result') or it.get('verdict') or it.get('status'); rk = lambda it: json.dumps([it.get('reason'), it.get('evidence')], sort_keys=True, default=str)
    both = set(ib) & set(im); vd = [k for k in both if vk(ib[k]) != vk(im[k])]; rd = [k for k in both if rk(ib[k]) != rk(im[k])]
    cb, cm = collections.Counter(vk(x) for x in ib.values()), collections.Counter(vk(x) for x in im.values())
    print(f'{q}: items base {len(ib)} mine {len(im)}; only base {len(set(ib) - set(im))}; only mine {len(set(im) - set(ib))}; verdict differences {len(vd)}; reason differences {len(rd)}; counts base {dict(cb)} mine {dict(cm)}; gate verdict base {b.get("verdict")} mine {m.get("verdict")}')
    for k in (vd + rd)[:6]: print('   ', k, vk(ib[k]), vk(im[k]))
