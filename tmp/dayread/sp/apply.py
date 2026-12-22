import sys,json
sys.path.insert(0,'/home/user/cautious-chainsaw/tmp/dayread/sp')
from common import *
g=sys.argv[1]
E_=json.load(open(ROOT+f'tmp/dayread/edits-{g}.json'))
path=ROOT+f'docs/battle-theatre/kit/evidence/cs-{g}.jsonl'
out=[];n=0
for l in open(path,encoding='utf-8').read().split('\n'):
    if not l.strip(): out.append(l); continue
    o=json.loads(l); e=E_.get(o.get('id'))
    if e:
        n+=1
        if 'as_of' in e:
            o['as_of']=e['as_of']
            for k in list((o.get('waive_rules') or {})):
                if k.startswith('ASOF'): del o['waive_rules'][k]
            if 'waive_rules' in o and not o['waive_rules']: del o['waive_rules']
        if 'period' in e and isinstance(o['value'],dict): o['value']['period']=e['period']
        if 'vset' in e:
            for k,v in e['vset'].items(): o['value'][k]=v
        if 'note_set' in e: o['note']=e['note_set']
        if 'note_add' in e: o['note']=(o.get('note','')+' '+e['note_add']).strip()
        if 'note_sub' in e:
            a,b=e['note_sub']; assert a in o['note'],(o['id'],a); o['note']=o['note'].replace(a,b)
        if 'waive' in e and '/' in o['as_of']:
            o.setdefault('waive_rules',{})[e['waive'][0]]=e['waive'][1]
        l=json.dumps(o,ensure_ascii=False)
    out.append(l)
open(ROOT+f'tmp/dayread/scratch-{g}.jsonl','w',encoding='utf-8').write('\n'.join(out))
print('edited',n,'of',len(E_))
