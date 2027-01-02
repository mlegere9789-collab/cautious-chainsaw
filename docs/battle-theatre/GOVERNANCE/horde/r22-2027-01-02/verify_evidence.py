#!/usr/bin/env python3 -I
"""Re-finds every quote of evidence.json in its held text (whitespace-normalised on both sides; nothing else is normalised, so OCR noise in a quote is the OCR noise of the held file).
usage: python3 -I verify_evidence.py [path-to-tmp]   (default: <repo>/tmp).  Exit 0 only if every quote is found exactly once or more; prints the failures."""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
tmp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', '..', '..', '..', '..', 'tmp')
d = json.load(open(os.path.join(here, 'evidence.json')))
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
cache, bad, n = {}, [], 0
for e in d['evidence']:
    for q in e.get('quotes', []):
        n += 1
        f = os.path.join(tmp, d['sources'][e['source']]['file'])
        if f not in cache:
            cache[f] = norm(open(f, errors='ignore').read()) if os.path.exists(f) else None
        t = cache[f]
        if t is None: bad.append((e['id'], 'file missing', f)); continue
        if norm(q) not in t: bad.append((e['id'], 'quote not found', q[:80]))
print('quotes checked: %d, not found: %d' % (n, len(bad)))
for b in bad: print(' ', b)
sys.exit(1 if bad else 0)
