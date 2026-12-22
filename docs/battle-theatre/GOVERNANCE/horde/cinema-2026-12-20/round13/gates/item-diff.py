#!/usr/bin/env python3
"""Verdict differences of a round-11 gate run against round 10's run of the same gate: python3 item-diff.py <gate> <round11 json> <round10 json(.gz)>"""
import json, gzip, sys, collections
def load(p): return json.load(gzip.open(p)) if p.endswith('.gz') else json.load(open(p))
g, a, b = sys.argv[1], load(sys.argv[3]), load(sys.argv[2])
V = lambda i: i.get('result') or i.get('verdict') or ('PASS' if i.get('pass') else 'FAIL')
ia = {i['id']: i for i in a['items']}; ib = {i['id']: i for i in b['items']}
ch = [k for k in ia if k in ib and V(ia[k]) != V(ib[k])]; rs = [k for k in ia if k in ib and V(ia[k]) == V(ib[k]) and ia[k].get('reason') != ib[k].get('reason')]
print(f"{g}: round 10 {len(ia)} items, round 11 {len(ib)} items; only in round 10: {len(set(ia)-set(ib))}, only in round 11: {len(set(ib)-set(ia))}; verdict differences: {len(ch)}; same verdict, reason differs: {len(rs)}")
c = collections.Counter(V(i) for i in ib.values()); print('  round 11 counts', dict(c)); c = collections.Counter(V(i) for i in ia.values()); print('  round 10 counts', dict(c))
for k in ch[:10]: print('  DIFF', k, V(ia[k]), '->', V(ib[k]))
for k in rs[:5]: print('  REASON', k, '|', str(ib[k].get('reason'))[:160])
