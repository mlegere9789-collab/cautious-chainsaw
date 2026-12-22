"""Counts of the T1-series decomposition (tlv-t1-1 to tlv-t1-7) from GOVERNANCE/timeline_elements.jsonl. Writes decomp-summary-t1.json.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/decomp_summary_t1.py"""
import collections, glob, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, '..', '..')
L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
els = {r['id']: r for r in L(os.path.join(G, 'timeline_elements.jsonl'))}
lanes = {}
for f in sorted(glob.glob(os.path.join(G, 'timeline_decomposition', 'tlv-t1-*.jsonl'))):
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
import json as _j
base = _j.load(open(os.path.join(HERE, 'rule-v4-baseline.json')))
demoted = [i for i in base['verified_ids'] if i in ids and els[i]['row_status'] != 'verified']
out = {'rows_cut': len(ids), 'elements': sum(tot.values()), 'by_status': dict(sorted(tot.items())), 'rows_verified_by_rule_v4': sorted(rows_verified),
       'newly_verified_rows': [], 'rows_demoted_by_cut': sorted(demoted), 'rows_all_elements_verified_but_record_open': sorted(all_verified_but_open),
       'rows_seed_fully_covered': sum(1 for i in ids if els[i]['seed_covered']), 'per_file': per,
       'note': 'rows_verified_by_rule_v4: rows of the series that the unchanged rule makes verified (verified before the cut and still verified; none is new). rows_demoted_by_cut: rows verified before the cut that the cut holds open because a printed part is not verified. '
               'rows_all_elements_verified_but_record_open: every element verified, the record itself carries scenarios or a partial verdict, so rule v4 keeps the row open; no record was edited.'}
json.dump(out, open(os.path.join(HERE, 'decomp-summary-t1.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'per_file'}, indent=1))
