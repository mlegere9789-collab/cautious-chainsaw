#!/usr/bin/env python3
"""Equivalence of the node dump of the old whole-memory library (git HEAD 699d521b: every scenario's full hash map kept) and the new one (delta hashes, behaviour cache) over the same subset of S* (--only), and of the verdicts the gate's judge gives on each:
   python3 equiv13.py <gate q04|q05|q06> <old dump> <new dump>   -> prints the number of differences in the dump (the wall-clock `ms` of the scans and the list of files read are not compared: `inputs_read` is compared as a set after removing the cache-key reads, which the old library had not) and the number of item differences of the judged records."""
import json, sys, subprocess, tempfile, os
gate, a, b = sys.argv[1:4]
A, B = json.load(open(a)), json.load(open(b))
n = [0]; ex = []
def diff(x, y, path=''):
    if type(x) != type(y): n[0] += 1; ex.append(('type', path)); return
    if isinstance(x, dict):
        for k in set(x) | set(y):
            if k in ('ms', 'inputs_read'): continue
            if k not in x or k not in y: n[0] += 1; ex.append(('key', path + '/' + k)); continue
            diff(x[k], y[k], path + '/' + k)
    elif isinstance(x, list):
        if len(x) != len(y): n[0] += 1; ex.append(('len', path)); return
        for i, (p, q) in enumerate(zip(x, y)): diff(p, q, path + '/%d' % i)
    elif x != y: n[0] += 1; ex.append(('val', path, str(x)[:60], str(y)[:60]))
diff(A, B); print('dump differences (ms and inputs_read apart):', n[0], ex[:5])
ia, ib = set(A.get('inputs_read') or []), set(B.get('inputs_read') or []); print('inputs_read: only old', sorted(ia - ib)[:3], 'only new', sorted(ib - ia)[:3], '(counts %d / %d)' % (len(ia), len(ib)))
if len(sys.argv) > 4 and sys.argv[4] == '--judge':
    script = {'q04': 'q04_arrival.py', 'q05': 'q05_speed.py', 'q06': 'q06_path.py'}[gate]; recs = []
    for d in (a, b):
        out = tempfile.mkdtemp(prefix='eq13-'); subprocess.run([sys.executable, '-I', 'tools/bt/gates/' + script, '--dump', d, '--out', out, '--quiet'] + (['--no-undrawn-check'] if gate == 'q06' else []), capture_output=True, text=True)
        f = [x for x in os.listdir(out) if x.endswith('.json')]; recs.append({i['id']: (i.get('result') or i.get('verdict'), i.get('reason')) for i in json.load(open(os.path.join(out, f[0])))['items']})
    ka, kb = recs; dv = [k for k in ka if k in kb and ka[k][0] != kb[k][0]]; dr = [k for k in ka if k in kb and ka[k] != kb[k] and ka[k][0] == kb[k][0]]
    print('judged items old %d new %d; only old %d only new %d; verdict differences %d; reason differences %d' % (len(ka), len(kb), len(set(ka) - set(kb)), len(set(kb) - set(ka)), len(dv), len(dr)))
