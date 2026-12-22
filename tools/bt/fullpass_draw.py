"""Full-population first-read draw (FP1): every evidence line of the frozen snapshot not already read in QC-28, clustered by source."""
import json, subprocess, os, glob
SNAP = subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
D = 'docs/battle-theatre/kit/evidence/'
OUT = 'docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp1/'
os.makedirs(OUT + 'batches', exist_ok=True)
def show(c, p):
    try: return subprocess.check_output(['git','show', f'{c}:{p}'], stderr=subprocess.DEVNULL).decode()
    except Exception: return ''
names = sorted(n for n in subprocess.check_output(['git','ls-tree','--name-only',SNAP,D]).decode().split() if n.endswith('.jsonl') and not n.endswith('examples.jsonl'))
recs = []
for p in names:
    for l in show(SNAP, p).splitlines():
        if l.strip():
            r = json.loads(l)
            if r.get('type') == 'evidence': recs.append(r)
done = set()
for f in glob.glob('docs/battle-theatre/GOVERNANCE/horde/ws-kit/qc28/batches/b0?.json'):
    for it in json.load(open(f)): done.add(it['id'])
todo = [r for r in recs if r['id'] not in done]
todo.sort(key=lambda r: (str(r.get('source_id')), r.get('offset') or 0, r['id']))
json.dump({'snapshot': SNAP, 'population': len(recs), 'already_read_qc28': len(done), 'to_read': len(todo)}, open(OUT + 'seed.json', 'w'), indent=1)
n = 0
for k in range(0, len(todo), 68):
    json.dump([{'sample': 'fp', 'id': r['id'], 'line': r} for r in todo[k:k+68]], open(OUT + f'batches/b{n:03d}.json', 'w'), indent=0)
    n += 1
print(len(recs), len(done), len(todo), 'batches', n)
