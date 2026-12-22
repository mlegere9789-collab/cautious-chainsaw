"""Draws the QC-17 samples from a frozen snapshot (git show only). One draw per sample, seed written first."""
import json, random, subprocess, sys, os
SNAP = subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
PRIOR = '1c2f6295102baf8568f7ed35cf0c7e8a21f3430e'
SEED = 20261226
D = 'docs/battle-theatre/kit/evidence/'
OUT = 'docs/battle-theatre/GOVERNANCE/horde/ws-kit/qc21/'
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
s2 = random.Random(SEED + 4).sample([i for i in img if i not in main and i not in s1], min(60, len([i for i in img if i not in main and i not in s1])))
sample = {'snapshot': SNAP, 'seed': SEED, 'population': len(pop), 'main': main, 'changed_since_QC16_pop': len(changed), 's1_changed': s1, 's2_image': img}
json.dump(sample, open(OUT + 'sample.json', 'w'), indent=0)
items = [('main', i) for i in main] + [('s1', i) for i in s1] + [('s2', i) for i in s2]
# batch of ~45 lines, shuffled so each reader sees a mix
random.Random(SEED + 2).shuffle(items)
n = 0
for k in range(0, len(items), 68):
    b = items[k:k+68]
    json.dump([{'sample': s, 'id': i, 'line': now[i][1]} for s, i in b], open(OUT + f'batches/b{n:02d}.json', 'w'), indent=0)
    n += 1
print(len(pop), len(main), len(changed), len(s1), len(img), len(s2), 'batches', n)
