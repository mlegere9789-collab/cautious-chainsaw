"""FP2 draw: every evidence line changed (or new) since the FP1 snapshot, plus a 300-line control sample of untouched lines."""
import json, subprocess, os, random
SNAP = subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
PRIOR = json.load(open('docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp1/seed.json'))['snapshot']
D = 'docs/battle-theatre/kit/evidence/'
OUT = 'docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp2/'
os.makedirs(OUT + 'batches', exist_ok=True)
def show(c, p):
    try: return subprocess.check_output(['git','show', f'{c}:{p}'], stderr=subprocess.DEVNULL).decode()
    except Exception: return ''
names = sorted(n for n in subprocess.check_output(['git','ls-tree','--name-only',SNAP,D]).decode().split() if n.endswith('.jsonl') and not n.endswith('examples.jsonl'))
def lines(c):
    out = {}
    for p in names:
        for l in show(c, p).splitlines():
            if l.strip():
                r = json.loads(l)
                if r.get('type') == 'evidence': out[r['id']] = (l, r)
    return out
now = lines(SNAP); old = lines(PRIOR)
changed = [i for i in now if i not in old or old[i][0] != now[i][0]]
cs = set(changed)
untouched = [i for i in now if i not in cs]
ctrl = random.Random(20270123).sample(untouched, 300)
order = lambda i: (str(now[i][1].get('source_id')), now[i][1].get('offset') or 0, i)
items = [('chg', i) for i in sorted(changed, key=order)] + [('ctl', i) for i in sorted(ctrl, key=order)]
json.dump({'snapshot': SNAP, 'prior': PRIOR, 'population': len(now), 'changed': len(changed), 'control': len(ctrl), 'withdrawn_since_prior': sorted(set(old) - set(now))}, open(OUT + 'seed.json', 'w'), indent=1)
n = 0
for k in range(0, len(items), 68):
    json.dump([{'sample': s, 'id': i, 'line': now[i][1]} for s, i in items[k:k+68]], open(OUT + f'batches/b{n:03d}.json', 'w'), indent=0)
    n += 1
print(len(now), 'changed', len(changed), 'control', len(ctrl), 'batches', n)
