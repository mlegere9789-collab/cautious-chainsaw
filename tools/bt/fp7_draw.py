"""FP7 draw: (chg) every line changed or added since the FP5 snapshot (the FP5 fix lanes D1-D3 and the probe lane, which re-read only their own edits), (ctl) 500 random lines never re-read since FP1 (not read in FP2 to FP5, unchanged since FP1): the residual-rate sample against the 2 % bar.
Batches of up to 68. Seed fixed so the draw is reproducible."""
import json, subprocess, os, random, sys, glob, re
sys.path.insert(0, 'tools/bt')
import fp3_risk as R
SNAP = subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip()
K = R.KIT; OUT = K + os.environ.get('FP7_DIR', 'fp7') + '/'; os.makedirs(OUT + 'batches', exist_ok=True)
fp1s = json.load(open(K + 'fp1/seed.json'))['snapshot']; fp3 = json.load(open(K + 'fp6/seed.json')); fp3s = os.environ.get('FP7_PRIOR') or fp3['snapshot']
now = R.lines_at(SNAP); l1 = R.lines_at(fp1s); l3 = R.lines_at(fp3s)
same = lambda a, b: json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
changed = [i for i in now if i not in l3 or not same(l3[i], now[i])]
def diffkeys(a, b):
    return {k for k in set(a) | set(b) if json.dumps(a.get(k), sort_keys=True) != json.dumps(b.get(k), sort_keys=True)}
pageonly = [i for i in changed if i in l3 and diffkeys(l3[i], now[i]) <= {'printed_page', 'printed_page_end'}]
po = set(pageonly)
cs = set(changed)
read = set()
for fp in ('fp2', 'fp3', 'fp4', 'fp5', 'fp6'):
    for f in glob.glob(K + fp + '/batches/b*.json'):
        for it in json.load(open(f)): read.add(it['id'])
fam = set()
pool = [i for i in now if i not in cs and i not in fam and i not in read and i in l1 and same(l1[i], now[i])]
ctl = sorted(pool)   # FP7 reads EVERY line never re-read since FP1
order = lambda i: (str(now[i].get('source_id')), now[i].get('offset') or 0, i)
pgs = []
items = ([] if os.environ.get('FP7_ONLY') == 'unr' else [('chg', i) for i in sorted((i for i in changed), key=order)]) + [('pgs', i) for i in sorted(pgs, key=order)] + ([] if os.environ.get('FP7_ONLY') == 'chg' else [('unr', i) for i in sorted(ctl, key=order)])
json.dump({'snapshot': SNAP, 'prior': fp3s, 'population': len(now), 'changed': len(changed), 'page_only_changed': len(pageonly), 'page_only_sampled': len(pgs), 'control_pool': len(pool), 'unread': len(ctl),
           'withdrawn_since_prior': sorted(set(l3) - set(now))}, open(OUT + 'seed.json', 'w'), indent=1)
n = 0
for j in range(0, len(items), 68):
    json.dump([{'sample': s, 'id': i, 'line': now[i]} for s, i in items[j:j + 68]], open(OUT + f'batches/b{n:03d}.json', 'w'), indent=0); n += 1
print(len(now), 'changed', len(changed), 'pageonly', len(pageonly), 'pgs', len(pgs), 'pool', len(pool), 'unr', len(ctl), 'batches', n)
