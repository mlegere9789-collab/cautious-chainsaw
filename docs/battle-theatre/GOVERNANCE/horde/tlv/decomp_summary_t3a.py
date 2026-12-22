"""Counts of the first T3 lane of the second round (tlv-t3-5 to tlv-t3-7: T3-103 to T3-171) from GOVERNANCE/timeline_elements.jsonl. Writes decomp-summary-t3a.json.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/decomp_summary_t3a.py"""
import collections, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, '..', '..')
L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
els = {r['id']: r for r in L(os.path.join(G, 'timeline_elements.jsonl'))}
WANT = ['T3-%03d' % n for n in [103, 109, 110] + list(range(112, 131)) + list(range(132, 157)) + list(range(158, 163)) + list(range(164, 172))]
lanes = {n: [r['id'] for r in L(os.path.join(G, 'timeline_decomposition', n + '.jsonl'))] for n in ('tlv-t3-5', 'tlv-t3-6', 'tlv-t3-7')}
ids = [i for v in lanes.values() for i in v]
assert sorted(ids) == sorted(WANT), (set(WANT) ^ set(ids))
tot = collections.Counter(); verified_rows = []; all_ok = []; per = {}
for n, v in lanes.items():
    c = collections.Counter()
    for i in v:
        e = els[i]; c.update(e['counts'])
        if e['row_status'] == 'verified':
            verified_rows.append(i)
        elif set(e['counts']) == {'verified'} and e['seed_covered']:
            all_ok.append(i)
    per[n] = {'rows': len(v), 'elements': sum(c.values()), 'by_status': dict(sorted(c.items()))}
    tot.update(c)
out = {'rows_cut': len(ids), 'elements': sum(tot.values()), 'by_status': dict(sorted(tot.items())), 'rows_verified_by_rule_v4': sorted(verified_rows), 'newly_verified_rows': [],
       'rows_all_elements_verified_but_record_open': sorted(all_ok), 'rows_seed_fully_covered': sum(1 for i in ids if els[i]['seed_covered']), 'per_file': per,
       'rows_open_by_the_cut': ['T3-118'],
       'note': 'T3-118 was verified by its old record; its printed time and place have no hour or name in the reports read, so the cut holds it open (the cut can only add blockers).'}
json.dump(out, open(os.path.join(HERE, 'decomp-summary-t3a.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'per_file'}, indent=1))
