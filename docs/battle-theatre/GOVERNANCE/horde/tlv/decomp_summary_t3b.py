"""Counts of the second T3 lane (tlv-t3-9 to tlv-t3-11: T3-173 to T3-219) from GOVERNANCE/timeline_elements.jsonl. Writes decomp-summary-t3b.json.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/decomp_summary_t3b.py"""
import collections, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, '..', '..')
L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
els = {r['id']: r for r in L(os.path.join(G, 'timeline_elements.jsonl'))}
WANT = ['T3-%03d' % n for n in [173] + list(range(176, 180)) + list(range(181, 198)) + list(range(199, 205)) + [207, 208, 209] + list(range(211, 220))]
lanes = {n: [r['id'] for r in L(os.path.join(G, 'timeline_decomposition', n + '.jsonl'))] for n in ('tlv-t3-9', 'tlv-t3-10', 'tlv-t3-11')}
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
       'rows': 'T3-173, 176 to 179, 181 to 197, 199 to 204, 207 to 209, 211 to 219'}
json.dump(out, open(os.path.join(HERE, 'decomp-summary-t3b.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'per_file'}, indent=1))
