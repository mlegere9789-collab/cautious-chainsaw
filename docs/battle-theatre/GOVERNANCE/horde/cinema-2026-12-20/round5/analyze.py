import json, glob, sys, collections
rows={}
for f in glob.glob('tmp/cinema5/scan-final/*.jsonl'):
    for l in open(f):
        l=l.strip()
        if not l: continue
        try: r=json.loads(l)
        except: continue
        rows[r['t']]=r
ts=sorted(rows)
def lab(t):
    d=t//1440; m=t-d*1440; return f"{d-29} Jul {m//60:02d}:{m%60:02d}"
print('minutes scanned', len(ts), 'of 4917')
if not ts: sys.exit()
means=[rows[t]['mean'] for t in ts]
mn=min(ts, key=lambda t: rows[t]['mean']); mx=max(ts, key=lambda t: rows[t]['mean'])
print('min mean', rows[mn]['mean'], 'at', lab(mn), '| max mean', rows[mx]['mean'], 'at', lab(mx))
under=[t for t in ts if rows[t]['mean']<24]; print('minutes under 24:', len(under), [lab(t) for t in under[:20]])
for k,th,cmp in (('p5',6,'<'),('dark',0.02,'>='),('michelson',0.2,'<')):
    bad=[t for t in ts if (rows[t][k]<th if cmp=='<' else rows[t][k]>=th)]; print(f'{k} fails ({cmp}{th}):', len(bad), [lab(t) for t in bad[:10]])
print('p5 min', min(rows[t]['p5'] for t in ts), 'michelson min', min(rows[t]['michelson'] for t in ts), 'max', max(rows[t]['michelson'] for t in ts), 'dark max', max(rows[t]['dark'] for t in ts))
steps=[(abs(rows[b]['mean']-rows[a]['mean']), a, b) for a,b in zip(ts,ts[1:]) if b==a+1]
steps.sort(reverse=True); print('max per-minute step of the mean:'); [print('  ', round(s,2), lab(a),'->',lab(b), rows[a]['mean'], rows[b]['mean']) for s,a,b in steps[:8]]
print('gaps (missing minutes between scanned):', sum(1 for a,b in zip(ts,ts[1:]) if b!=a+1))
# per-night
nights=collections.defaultdict(list)
for t in ts: nights[(t-43200+1440*0-0)//1440 if (t%1440)>=720 else (t//1440)-1].append(t)
for k in sorted(nights):
    L=nights[k]; m=min(L,key=lambda t:rows[t]['mean']); M=max(L,key=lambda t:rows[t]['mean']); print(f'night of day {k-29}: {len(L)} min, mean {rows[m]["mean"]} ({lab(m)}) .. {rows[M]["mean"]} ({lab(M)})')
# exposure per-minute step
es=sorted(((abs(rows[b]['ex']-rows[a]['ex']),a,b) for a,b in zip(ts,ts[1:]) if b==a+1), reverse=True)[:3]; print('max exposure step per minute (from the page):', [(round(s,4), lab(a)) for s,a,b in es])
