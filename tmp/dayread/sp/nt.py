import json,sys,collections
g=sys.argv[1]
L=[json.loads(l) for l in open(f'docs/battle-theatre/kit/evidence/cs-{g}.jsonl')]
ev=[o for o in L if o.get('type')=='evidence']
d=collections.OrderedDict()
for o in ev:
    d.setdefault((o.get('report_id'),o['as_of'],o.get('note','')[:int(sys.argv[2])]),[]).append(o)
for k,v in d.items():
    ids=[x['id'].split(':')[1] for x in v]
    print(f'\n[{len(v)}] {k[0]} {k[1]} ids {ids[:6]}{"..." if len(ids)>6 else ""} {sorted(set(x["field"] for x in v))} {v[0].get("tier")}')
    print('  N:',k[2]); print('  Q:',v[0]['quote'][:120].replace('\n',' '))
