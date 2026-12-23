"""FP3 draw: (chg) every line changed since the FP2 snapshot, (rsk) the highest-risk 30 % of the lines untouched since FP1 and not yet read twice (risk model: fp3_risk.py),
(ctl) a random control sample of the other 70 % to measure the residual rate. Batches of up to 68."""
import json, subprocess, os, random, sys
sys.path.insert(0, 'tools/bt')
import fp3_risk as R
SNAP = subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip()
K = R.KIT; OUT = K + 'fp3/'; os.makedirs(OUT + 'batches', exist_ok=True)
fp1s = json.load(open(K + 'fp1/seed.json'))['snapshot']; fp2s = json.load(open(K + 'fp2/seed.json'))['snapshot']
now = R.lines_at(SNAP); l1 = R.lines_at(fp1s); l2 = R.lines_at(fp2s)
changed = [i for i in now if i not in l2 or json.dumps(l2[i], sort_keys=True) != json.dumps(now[i], sort_keys=True)]
cs = set(changed)
fp2ctl = set(); 
import glob
for f in glob.glob(K + 'fp2/batches/b*.json'):
    for it in json.load(open(f)):
        if it['sample'] == 'ctl': fp2ctl.add(it['id'])
pool = [i for i in now if i not in cs and i in l1 and json.dumps(l1[i], sort_keys=True) == json.dumps(now[i], sort_keys=True) and i not in fp2ctl]
rows1, d1 = R.labelled(); ids1 = sorted(rows1)
w, base = R.fit([rows1[i] for i in ids1], [1 if i in d1 else 0 for i in ids1])
ranked = sorted(pool, key=lambda i: -R.score(w, now[i]))
k = int(len(ranked) * 0.30); rsk = ranked[:k]; rest = ranked[k:]
ctl = random.Random(20270124).sample(rest, 200)
order = lambda i: (str(now[i].get('source_id')), now[i].get('offset') or 0, i)
items = [('chg', i) for i in sorted(changed, key=order)] + [('rsk', i) for i in sorted(rsk, key=order)] + [('ctl', i) for i in sorted(ctl, key=order)]
json.dump({'snapshot': SNAP, 'prior': fp2s, 'population': len(now), 'changed': len(changed), 'risk_pool': len(pool), 'risk_selected': len(rsk), 'control_from_rest': len(ctl), 'rest': len(rest),
           'withdrawn_since_prior': sorted(set(l2) - set(now))}, open(OUT + 'seed.json', 'w'), indent=1)
n = 0
for j in range(0, len(items), 68):
    json.dump([{'sample': s, 'id': i, 'line': now[i]} for s, i in items[j:j + 68]], open(OUT + f'batches/b{n:03d}.json', 'w'), indent=0); n += 1
print(len(now), 'changed', len(changed), 'pool', len(pool), 'rsk', len(rsk), 'ctl', len(ctl), 'batches', n)
