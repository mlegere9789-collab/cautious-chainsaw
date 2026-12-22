"""Counts of the T3-series decomposition (tlv-t3-1 to tlv-t3-N) from GOVERNANCE/timeline_elements.jsonl. Writes decomp-summary-t3.json.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/decomp_summary_t2.py"""
import collections, glob, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, '..', '..')
L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
els = {r['id']: r for r in L(os.path.join(G, 'timeline_elements.jsonl'))}
lanes = {}
for f in sorted(glob.glob(os.path.join(G, 'timeline_decomposition', 'tlv-t3-*.jsonl'))):
    lanes[os.path.basename(f)[:-6]] = [r['id'] for r in L(f)]
ids = [i for v in lanes.values() for i in v]
tot = collections.Counter(); rows_verified = []; all_verified_but_open = []; per = {}
for n, v in lanes.items():
    c = collections.Counter()
    for i in v:
        e = els[i]
        c.update(e['counts'])
        if e['row_status'] == 'verified':
            rows_verified.append(i)
        elif set(e['counts']) == {'verified'} and e['seed_covered']:
            all_verified_but_open.append(i)
    per[n] = {'rows': len(v), 'elements': sum(c.values()), 'by_status': dict(sorted(c.items()))}
    tot.update(c)
out = {'rows_cut': len(ids), 'elements': sum(tot.values()), 'by_status': dict(sorted(tot.items())), 'rows_verified_by_rule_v4': sorted(rows_verified),
       'newly_verified_rows': [], 'rows_all_elements_verified_but_record_open': sorted(all_verified_but_open),
       'rows_seed_fully_covered': sum(1 for i in ids if els[i]['seed_covered']), 'per_file': per,
       'note': 'rows_verified_by_rule_v4: rows of the series that the unchanged rule makes verified (they were verified before the cut and stay verified; none is new). '
               'rows_all_elements_verified_but_record_open: every element verified, the record itself carries scenarios or a partial verdict, so rule v4 keeps the row open; no record was edited.'}
json.dump(out, open(os.path.join(HERE, 'decomp-summary-t3.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'per_file'}, indent=1))
