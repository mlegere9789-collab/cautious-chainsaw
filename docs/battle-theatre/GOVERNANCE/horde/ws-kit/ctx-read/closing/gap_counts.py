#!/usr/bin/env python3
"""Per-gap counts of the context cards from the reconciled coverage (reconcile.py) and the verdict rows of the three lanes and of the closing reading.
    python3 gap_counts.py   writes gap_counts.json
For each gap: the cards of the queue that carry it; the cards read by one, two, three lanes; the cards only the closing reading covered; the verdict of each card (a card whose lanes agree
counts under that class; a card with a statement in any lane counts as a statement; a card the lanes classed differently counts as 'differ', none of them a statement)."""
import collections, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reconcile as R
cards = R.load_cards()
idx = {(c['uid'], c['rel'], c['s'], c['e']): i for i, c in enumerate(cards)}
ke = collections.defaultdict(list); k10 = collections.defaultdict(list)
for i, c in enumerate(cards):
    ke[c['ke']].append(i); k10[c['k10']].append(i)
votes = collections.defaultdict(list)       # card -> [(lane, class)]
def cls(v):
    v = v.upper()
    return 'N' if v == 'C' else v
for r in R.rows('first/verdicts-0*.jsonl'):
    for i in k10[r['key']]:
        votes[i].append(('first', cls(r['v'])))
for pat in ('first/verdicts-sup-*.jsonl', 'first/verdicts-sup2-*.jsonl'):
    for r in R.rows(pat):
        for i in ke[r['key_e']]:
            if r['gap'] in cards[i]['gaps']:
                votes[i].append(('first', cls(r['v'])))
for r in R.rows('second/*.jsonl'):
    for i in ke[r['key']]:
        if cards[i]['uid'] in r['units'] and cards[i]['lg'] == r['fg']:
            votes[i].append(('second', cls(r['v'])))
for r in R.rows('third/verdicts.jsonl'):
    for c in r['cards']:
        votes[idx[(c['uid'], c['rel'], c['s'], c['e'])]].append(('third', cls(r['v'])))
for l in open(os.path.join(HERE, 'verdicts-closing.jsonl')):
    r = json.loads(l)
    for c in r['cards']:
        votes[idx[(c['uid'], c['rel'], c['s'], c['e'])]].append(('closing', r['v']))
final = {}
for i, vs in votes.items():
    cl = [v for _l, v in vs]
    if 'S' in cl: final[i] = 'S'
    elif len(set(cl)) == 1: final[i] = cl[0]
    else: final[i] = 'differ'
# a card that states the flag or instrument of a unit (the guidon bearer, the band) carries the hits of the other dress gaps too: for those gaps it states another field
FLAG_ONLY = {'us-art-corps:0355', 'us-art-corps:0356', 'us-art-corps:0357', 'us-art-corps:0358', 'us-art-corps:0359', 'us-art-corps:0360', 'us-art-corps:0361', 'us-art-corps:0362',
             'us-cav:0221', 'us-cav:0222', 'us-cav:0223', 'us-cav:0224', 'us-cav:0225'}
per = {}
for g in sorted({g for c in cards for g in c['gaps']}):
    ix = [i for i, c in enumerate(cards) if g in c['gaps']]
    lanes = collections.Counter()
    for i in ix:
        ls = {l for l, _v in votes[i]}
        lanes[len(ls - {'closing'}) if 'closing' not in ls else 0] += 1
    onlyclosing = sum(1 for i in ix if {l for l, _ in votes[i]} == {'closing'})
    per[g] = {'cards': len(ix), 'read_by_0_lanes_closing_only': onlyclosing,
              'read_by_1_lane': sum(1 for i in ix if len({l for l, _ in votes[i]} - {'closing'}) == 1),
              'read_by_2_lanes': sum(1 for i in ix if len({l for l, _ in votes[i]} - {'closing'}) == 2),
              'read_by_3_lanes': sum(1 for i in ix if len({l for l, _ in votes[i]} - {'closing'}) == 3),
              'by_lane': {l: sum(1 for i in ix if any(x == l for x, _ in votes[i])) for l in ('first', 'second', 'third', 'closing')},
              'verdicts': dict(collections.Counter(('F' if (g in FLAG_ONLY and final[i] == 'S') else final[i]) for i in ix)),
              'unread': sum(1 for i in ix if i not in votes)}
json.dump({'doc': 'derived by gap_counts.py from reconcile.py and the verdict files', 'gaps': per}, open(os.path.join(HERE, 'gap_counts.json'), 'w'), indent=1)
for g, v in per.items():
    print(g, v['cards'], 'lanes0/1/2/3', v['read_by_0_lanes_closing_only'], v['read_by_1_lane'], v['read_by_2_lanes'], v['read_by_3_lanes'], 'unread', v['unread'], v['verdicts'])
