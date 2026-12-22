import json,sys,os
sys.path.insert(0,'/home/user/cautious-chainsaw/tmp/dayread/sp')
from common import *
VF=ROOT+'tmp/dayread/cs-johnson-verdicts.jsonl'
def verdict(g,ids,v,reason,new=None):
    L,ev,dec=maps(g)
    with open(VF,'a') as f:
        for i in ids:
            i=f'cs-{g}:{i}' if ':' not in i else i
            f.write(json.dumps({'id':i,'verdict':v,'old':ev[i]['as_of'],'new':new or ev[i]['as_of'],'reason':reason})+'\n')
def edit(g,ids,**kw):
    p=ROOT+f'tmp/dayread/edits-{g}.json'
    d=json.load(open(p)) if os.path.exists(p) else {}
    for i in ids:
        i=f'cs-{g}:{i}' if ':' not in i else i
        d.setdefault(i,{}).update(kw)
    json.dump(d,open(p,'w'),indent=0)
