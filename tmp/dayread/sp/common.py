import json,sys,re,os
ROOT='/home/user/cautious-chainsaw/'
sys.path.insert(0,ROOT+'tools/bt')
import kit_evidence_lib as K
def maps(g):
    L=[json.loads(l) for l in open(ROOT+f'docs/battle-theatre/kit/evidence/cs-{g}.jsonl')]
    return L,{o['id']:o for o in L if o.get('type')=='evidence'},{o['id']:o for o in L if o.get('type')=='source'}
def show(g,ids,b=600,a=400,note=True):
    L,ev,dec=maps(g)
    for i in ids:
        o=ev[f'cs-{g}:{i}']
        print('=====',o['id'],o['field'],o['as_of'],o.get('tier'),json.dumps(o['value'])[:250])
        if note: print('NOTE:',o.get('note','')[:600])
        if o.get('waive_rules'): print('WAIVE:',json.dumps(o['waive_rules'])[:400])
        s=K.get_source(o['source_id'],dec); off=o['offset']
        print('REPORT:',s.record_at(off),'src',o['source_id'])
        print('--- before'); print(s.raw[max(0,off-b):off]); print('--- QUOTE>>'+o['quote']+'<<'); print('--- after'); print(s.raw[off+len(o['quote']):off+len(o['quote'])+a])
if __name__=='__main__':
    show(sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]),int(sys.argv[4]),len(sys.argv)<6)
