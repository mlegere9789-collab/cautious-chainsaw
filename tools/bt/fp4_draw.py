"""FP4 draw: (chg) every line changed or added since the FP3 snapshot (the FP3 fix round, which re-read nothing yet), (fam) lines named in the FP3 lanes' small
family-candidate lists (families other lanes found but did not read), (ctl) 400 random lines never re-read since FP1 (not read in FP2 or FP3, unchanged since FP1).
Batches of up to 68. Seed fixed so the draw is reproducible."""
import json, subprocess, os, random, sys, glob, re
sys.path.insert(0, 'tools/bt')
import fp3_risk as R
SNAP = subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip()
K = R.KIT; OUT = K + 'fp4/'; os.makedirs(OUT + 'batches', exist_ok=True)
fp1s = json.load(open(K + 'fp1/seed.json'))['snapshot']; fp3 = json.load(open(K + 'fp3/seed.json')); fp3s = fp3['snapshot']
now = R.lines_at(SNAP); l1 = R.lines_at(fp1s); l3 = R.lines_at(fp3s)
same = lambda a, b: json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
changed = [i for i in now if i not in l3 or not same(l3[i], now[i])]
cs = set(changed)
read = set()
for fp in ('fp2', 'fp3'):
    for f in glob.glob(K + fp + '/batches/b*.json'):
        for it in json.load(open(f)): read.add(it['id'])
idre = re.compile(r'\b([a-z0-9]+(?:-[a-z0-9]+)*:\d{4})\b')
fam = set()
for f in glob.glob(K + 'fp3/fix/FAMILIES-OTHER-*.json'):
    d = json.load(open(f))
    for k, v in d.items():
        if k.startswith('_') or not isinstance(v, (list, dict)): continue
        ids = set(idre.findall(json.dumps(v)))
        if len(ids) <= 40: fam |= ids
fam = {i for i in fam if i in now and i not in cs}
pool = [i for i in now if i not in cs and i not in fam and i not in read and i in l1 and same(l1[i], now[i])]
ctl = random.Random(20270125).sample(sorted(pool), 400)
order = lambda i: (str(now[i].get('source_id')), now[i].get('offset') or 0, i)
items = [('chg', i) for i in sorted(changed, key=order)] + [('fam', i) for i in sorted(fam, key=order)] + [('ctl', i) for i in sorted(ctl, key=order)]
json.dump({'snapshot': SNAP, 'prior': fp3s, 'population': len(now), 'changed': len(changed), 'family_candidates': len(fam), 'control_pool': len(pool), 'control': len(ctl),
           'withdrawn_since_prior': sorted(set(l3) - set(now))}, open(OUT + 'seed.json', 'w'), indent=1)
n = 0
for j in range(0, len(items), 68):
    json.dump([{'sample': s, 'id': i, 'line': now[i]} for s, i in items[j:j + 68]], open(OUT + f'batches/b{n:03d}.json', 'w'), indent=0); n += 1
print(len(now), 'changed', len(changed), 'fam', len(fam), 'pool', len(pool), 'ctl', len(ctl), 'batches', n)
