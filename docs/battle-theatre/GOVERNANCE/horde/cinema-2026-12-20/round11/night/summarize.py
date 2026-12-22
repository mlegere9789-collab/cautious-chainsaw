#!/usr/bin/env python3
"""Summary of the every-minute night table: python3 summarize.py [night-scan.jsonl]"""
import json, sys, statistics as S
p = sys.argv[1] if len(sys.argv) > 1 else 'night-scan.jsonl'
rows = {}
for l in open(p):
    l = l.strip()
    if l:
        try: r = json.loads(l); rows[r['t']] = r
        except Exception: pass
R = sorted(rows.values(), key=lambda r: r['mean']); n = len(R)
order = [int(x) for x in open('scan-order.txt').read().split(',')]
print(f'{n} of {len(order)} night minutes measured ({100*n/len(order):.1f} percent)')
m = [r['mean'] for r in R]
print(f'mean luminance: min {min(m):.2f} (minute {R[0]["t"]}), mean {S.mean(m):.2f}, max {max(m):.2f}; floor 24, margin of the darkest {min(m)-24:.2f}')
print('minutes under 29 (margin 5):', sum(1 for x in m if x < 29), '; under 24 (the floor):', sum(1 for x in m if x < 24))
print('p5 min', min(r['p5'] for r in R), '(floor 6); dark max', max(r['dark'] for r in R), '(limit 0.02); michelson min', min(r['michelson'] for r in R), '(floor 0.2)')
print('darkest 8:', [(r['t'], r['mean']) for r in R[:8]])
