#!/usr/bin/env python3
"""Round 14 (a copy of the round 13 runner): the node suite in chunks: every docs/battle-theatre/app/tests/*.test.mjs as its own `node --test` process (timeout 1500 s each, nice 10), one JSON line per file (tests, pass, fail, skipped, seconds, exit code, the names of the failing subtests),
so that one heavy file cannot hold the others and a failure is a name, not a scrolled log. Run: python3 node-suite13.py <out.jsonl>   (files already in the out file are skipped: resumable)"""
import glob, json, os, re, subprocess, sys, time
out = sys.argv[1]; done = set()
if os.path.exists(out):
    for l in open(out):
        try: done.add(json.loads(l)['file'])
        except Exception: pass
files = sorted(glob.glob('docs/battle-theatre/app/tests/*.test.mjs'))
for f in files:
    if f in done: continue
    t0 = time.time(); fails = []
    try:
        p = subprocess.run(['nice', '-n', '10', 'node', '--test', '--test-reporter=tap', f], capture_output=True, text=True, timeout=1500, encoding='utf-8', errors='replace'); o = p.stdout; rc = p.returncode
    except subprocess.TimeoutExpired as e:
        o = (e.stdout or b'').decode('utf-8', 'replace') if isinstance(e.stdout, bytes) else (e.stdout or ''); rc = 124
    g = lambda k: int(m.group(1)) if (m := re.search(r'^# %s (\d+)' % k, o, re.M)) else None
    fails = re.findall(r'^not ok \d+ - (.*)$', o, re.M)
    rec = {'file': f, 'tests': g('tests'), 'pass': g('pass'), 'fail': g('fail'), 'skipped': g('skipped'), 'seconds': round(time.time() - t0, 1), 'exit': rc, 'failing': [x[:200] for x in fails[:20]]}
    open(out, 'a').write(json.dumps(rec) + '\n'); print(json.dumps(rec)[:300], flush=True)
