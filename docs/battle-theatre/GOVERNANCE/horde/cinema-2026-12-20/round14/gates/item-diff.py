#!/usr/bin/env python3
"""Verdict differences of a gate run against an earlier run of the same gate: python3 item-diff.py <gate> <new json(.gz)> <old json(.gz)>"""
import json, gzip, sys, collections
def load(p): return json.load(gzip.open(p, 'rt')) if p.endswith('.gz') else json.load(open(p))
g, new, old = sys.argv[1], load(sys.argv[2]), load(sys.argv[3])
V = lambda i: i.get('result') or i.get('verdict') or ('PASS' if i.get('pass') else 'FAIL')
io = {i['id']: i for i in old['items']}; inew = {i['id']: i for i in new['items']}
ch = [k for k in io if k in inew and V(io[k]) != V(inew[k])]; rs = [k for k in io if k in inew and V(io[k]) == V(inew[k]) and io[k].get('reason') != inew[k].get('reason')]
print(f"{g}: old {len(io)} items, new {len(inew)} items; only in old: {len(set(io)-set(inew))}, only in new: {len(set(inew)-set(io))}; verdict differences: {len(ch)}; same verdict, reason differs: {len(rs)}")
print('  new counts', dict(collections.Counter(V(i) for i in inew.values()))); print('  old counts', dict(collections.Counter(V(i) for i in io.values())))
for k in ch[:12]: print('  DIFF', k, V(io[k]), '->', V(inew[k]))
gone = sorted(set(io) - set(inew)); print('  only in old (first 5):', gone[:5]); newf = sorted(k for k in set(inew) - set(io) if V(inew[k]) == 'FAIL'); print('  FAIL only in new:', len(newf), newf[:5])
