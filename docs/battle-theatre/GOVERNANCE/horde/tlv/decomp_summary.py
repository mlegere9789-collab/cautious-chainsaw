"""Counts of the decomposed rows per group, from GOVERNANCE/timeline_elements.jsonl (written by the merge tool). Writes decomp-summary.json.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/decomp_summary.py"""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, '..', '..')
L = lambda p: [json.loads(l) for l in open(os.path.join(G, p), encoding='utf-8') if l.strip()]
els = {r['id']: r for r in L('timeline_elements.jsonl')}
dec = {r['id']: sh for sh in ('tlv-01', 'tlv-02', 'tlv-03') for r in L('timeline_decomposition/%s.jsonl' % sh)}
groups = {'batch-01': [r['id'] for r in L('horde/tlv/batch-01.jsonl')], 'egtl-22': [r['id'] for r in L('horde/tlv/egtl-22.proposals.jsonl')],
          'batch-02': [i for i, s in dec.items() if s == 'tlv-02'], 'batch-03': [i for i, s in dec.items() if s == 'tlv-03']}
GAPS = ('gap', 'conflict', 'contradicted', 'partial')
out = {}
for n, ids in groups.items():
    c = collections.Counter(); rv = cov = 0
    for i in ids:
        e = els[i]; rv += e['row_status'] == 'verified'; cov += bool(e['seed_covered'])
        for k, v in e['counts'].items(): c[k] += v
    g = sum(c[k] for k in GAPS)
    out[n] = {'rows': len(ids), 'rows_verified': rv, 'rows_seed_fully_covered': cov, 'elements': sum(c.values()), 'elements_verified': c['verified'], 'elements_gap_conflict_partial': g,
              'elements_other': sum(c.values()) - c['verified'] - g, 'by_status': dict(sorted(c.items()))}
tot = collections.Counter()
for e in els.values():
    for k, v in e['counts'].items(): tot[k] += v
out['all_691'] = {'rows': len(els), 'rows_verified': sum(e['row_status'] == 'verified' for e in els.values()), 'elements': sum(tot.values()), 'by_status': dict(sorted(tot.items())), 'rows_decomposed': len(dec)}
out['note'] = 'rows_verified: rows the merge rule (v4, unchanged) makes verified (26 before and after). Elements are counted as the merge tool computes them (quotations re-read at stored offsets). batch-03 includes T1-025 (verified, cut to show its seed claim is covered).'
json.dump(out, open(os.path.join(HERE, 'decomp-summary.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps({k: {x: y for x, y in v.items() if x != 'by_status'} if isinstance(v, dict) else v for k, v in out.items()}))
