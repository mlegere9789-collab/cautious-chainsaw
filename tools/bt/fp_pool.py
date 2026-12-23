"""Pool the flagged (non-ok) first-read lines of a full-population pass into second-reader files of up to 20 lines.
usage: python tools/bt/fp_pool.py fp3     (incremental: lines already pooled are skipped; numbering continues; a final partial file is only written with --final)"""
import json, glob, os, sys
K = 'docs/battle-theatre/GOVERNANCE/horde/ws-kit/'
fp = sys.argv[1]; final = '--final' in sys.argv
lines = {}
for f in sorted(glob.glob(K + fp + '/batches/b*.json')):
    for it in json.load(open(f)): lines[it['id']] = it['line']
flag = {}
for f in sorted(glob.glob(K + fp + '/verdicts/b*.jsonl')):
    for l in open(f):
        d = json.loads(l)
        if d['verdict'] != 'ok': flag.setdefault(d['id'], []).append(d)
os.makedirs(K + fp + '/second', exist_ok=True)
pf = K + fp + '/second/POOLED.json'
pooled = json.load(open(pf)) if os.path.exists(pf) else {'ids': [], 'files': 0}
new = [i for i in sorted(flag, key=lambda i: (str(lines[i].get('source_id')), lines[i].get('offset') or 0, i)) if i not in set(pooled['ids'])]
n = pooled['files']; made = []
while len(new) >= 20 or (final and new):
    ch, new = new[:20], new[20:]
    json.dump([{'id': i, 'line': lines[i], 'first_readings': flag[i]} for i in ch], open(K + fp + f'/second/s{n:02d}.json', 'w'), indent=1)
    pooled['ids'] += ch; made.append(n); n += 1
pooled['files'] = n; json.dump(pooled, open(pf, 'w'))
print('flagged', len(flag), 'pooled', len(pooled['ids']), 'new files', made, 'waiting', len(new))
