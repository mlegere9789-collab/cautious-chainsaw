import sys,json
sys.path.insert(0,'' + __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), *['..']*5, 'tools', 'bt') + '')
import check_figures as CF
CK,GG,sha=CF.CK,CF.GG,CF.sha
exp=json.load(open(sys.argv[1]))
kit=CK.get_kit(); GG.add_defaults(kit); seed=exp['seed']
nstaff=0; gate_bad=[]; prod_bad=[]; withstaff=0; ex_ok=0
for u in exp['units']:
    staff=u.get('staff') or {}
    if staff: withstaff+=1
    for var in (u['variants'] or [None]):
        g=[];p=[]
        for k in range(u['figures']):
            sid='%s:%04d'%(u['id'],k)
            m=CK.manifest_for(sid,u['kit_unit'],seed,date=u['date'],rank=exp['rank'],role=u.get('bearers',{}).get(str(k),exp['role']),variant=var,kit=kit)
            g.append(sha(GG.canon(m)))
            st=staff.get(str(k))
            if st:
                m=CK.manifest_for(sid,u['kit_unit'],seed,date=u['date'],rank=st['rank'],role=st['role'],variant=var,kit=kit); CF.staff_marks(m,u)
                nstaff+=1
            p.append(sha(GG.canon(m)))
        want=u['variant_digests'][var] if var else u['digest']
        if sha(''.join(g))!=want: gate_bad.append(u['id'])
        if sha(''.join(p))!=want: prod_bad.append(u['id'])
        if staff and sha(''.join(g))==want: ex_ok+=1
print('units',len(exp['units']),'with staff',withstaff,'staff figures',nstaff)
print('gate-method digest mismatches',len(gate_bad),'product-method mismatches',len(prod_bad))
print('mismatch units without staff:',[x for x in gate_bad if not any(u['id']==x and u.get('staff') for u in exp['units'])])
print('staff units that match anyway',ex_ok)
print(sorted(gate_bad)[:5], [x for x in gate_bad if 'cav' in x or 'hq' in x][:0])
json.dump(sorted(gate_bad),open(sys.argv[2],'w'))
