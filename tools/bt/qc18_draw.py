"""Draws the QC-17 samples from a frozen snapshot (git show only). One draw per sample, seed written first."""
import json, random, subprocess, sys, os
SNAP = subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
PRIOR = '60adb4806760906e2a20b2ad29678c20b754ccf5'
SEED = 20261223
D = 'docs/battle-theatre/kit/evidence/'
OUT = 'docs/battle-theatre/GOVERNANCE/horde/ws-kit/qc18/'
os.makedirs(OUT + 'batches', exist_ok=True)
json.dump({'snapshot': SNAP, 'prior': PRIOR, 'seed': SEED}, open(OUT + 'seed.json', 'w'), indent=1)
def show(c, p):
    try: return subprocess.check_output(['git','show', f'{c}:{p}'], stderr=subprocess.DEVNULL).decode()
    except Exception: return ''
names = sorted(n for n in subprocess.check_output(['git','ls-tree','--name-only',SNAP,D]).decode().split() if n.endswith('.jsonl') and not n.endswith('examples.jsonl'))
def lines(c):
    out = {}
    for p in names:
        for l in show(c, p).splitlines():
            if not l.strip(): continue
            r = json.loads(l)
            if r.get('type') == 'evidence': out[r['id']] = (l, r)
    return out
now = lines(SNAP); old = lines(PRIOR)
pop = list(now)
main = random.Random(SEED).sample(pop, 300)
changed = [i for i in pop if i not in old or old[i][0] != now[i][0]]
s1 = random.Random(SEED + 1).sample(changed, min(150, len(changed)))
img = [i for i in pop if 'image_read' in now[i][0] or '"agree"' in now[i][0]]
s2 = [i for i in img if i not in main and i not in s1]
nn = [i for i in pop if 'does not name the unit' in now[i][0] and i not in main and i not in s1 and i not in changed]
s3 = random.Random(SEED + 3).sample(nn, min(100, len(nn)))
sample = {'snapshot': SNAP, 'seed': SEED, 'population': len(pop), 'main': main, 'changed_since_QC16_pop': len(changed), 's1_changed': s1, 's2_image': img, 's3_unitname_boilerplate_pop': len(nn), 's3': s3}
json.dump(sample, open(OUT + 'sample.json', 'w'), indent=0)
items = [('main', i) for i in main] + [('s1', i) for i in s1] + [('s2', i) for i in s2] + [('s3', i) for i in s3]
# batch of ~45 lines, shuffled so each reader sees a mix
random.Random(SEED + 2).shuffle(items)
n = 0
for k in range(0, len(items), 68):
    b = items[k:k+68]
    json.dump([{'sample': s, 'id': i, 'line': now[i][1]} for s, i in b], open(OUT + f'batches/b{n:02d}.json', 'w'), indent=0)
    n += 1
print(len(nn), len(s3), len(pop), len(main), len(changed), len(s1), len(img), len(s2), 'batches', n)
