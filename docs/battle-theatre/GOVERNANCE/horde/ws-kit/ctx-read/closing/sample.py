#!/usr/bin/env python3
"""Seeded sample of the reading-quality check: 200 'not a statement / other unit / other field' verdict rows from each lane (seed 20261220), with the card behind each row.
    python3 sample.py   writes quality_sample.json"""
import collections, glob, gzip, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reconcile as R

SEED = 20261220
cards = R.load_cards()
ke = collections.defaultdict(list); k10 = collections.defaultdict(list)
idx = {}
for i, c in enumerate(cards):
    ke[c['ke']].append(i); k10[c['k10']].append(i); idx[(c['uid'], c['rel'], c['s'], c['e'])] = i
lanes = {}
rows = []
for f in sorted(glob.glob(os.path.join(HERE, '..', 'first', 'verdicts-0*.jsonl'))):
    for l in open(f):
        r = json.loads(l)
        if r['v'] in 'NUF':
            rows.append(('first', 'pass1', r['gi'], r['v'], k10[r['key']]))
for nm, pat in (('sup', 'verdicts-sup-*.jsonl'), ('sup2', 'verdicts-sup2-*.jsonl')):
    for f in sorted(glob.glob(os.path.join(HERE, '..', 'first', pat))):
        for l in open(f):
            r = json.loads(l)
            if r['v'] in 'NUF':
                rows.append(('first', nm, r['j'], r['v'], [i for i in ke[r['key_e']] if r['gap'] in cards[i]['gaps']]))
lane_rows = {'first': [r for r in rows if r[0] == 'first'], 'second': [], 'third': []}
for f in sorted(glob.glob(os.path.join(HERE, '..', 'second', '*.jsonl'))):
    for l in open(f):
        r = json.loads(l)
        if r['v'] in 'nuf':
            lane_rows['second'].append(('second', 'second', r['i'], r['v'].upper(), [i for i in ke[r['key']] if cards[i]['uid'] in r['units'] and cards[i]['lg'] == r['fg']]))
for l in open(os.path.join(HERE, '..', 'third', 'verdicts.jsonl')):
    r = json.loads(l)
    if r['v'] in 'NUF':
        lane_rows['third'].append(('third', 'third', r['i'], r['v'], [idx[(c['uid'], c['rel'], c['s'], c['e'])] for c in r['cards']]))
rng = random.Random(SEED)
out = {'seed': SEED, 'population': {k: len(v) for k, v in lane_rows.items()}, 'sample': []}
for lane in ('first', 'second', 'third'):
    pop = [r for r in lane_rows[lane] if r[4]]
    out['population'][lane + '_with_cards'] = len(pop)
    for r in rng.sample(pop, 200):
        out['sample'].append({'lane': lane, 'file': r[1], 'row': r[2], 'verdict': r[3], 'cards': r[4]})
json.dump(out, open(os.path.join(HERE, 'quality_sample.json'), 'w'))
print(out['population'], len(out['sample']))
