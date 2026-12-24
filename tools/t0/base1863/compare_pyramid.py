#!/usr/bin/env python3
"""Compare a staged pyramid (tiles1863/<ver>/ tree made by stage_assets.py) with the hash list of a packed zip (deliver/*.zip.files.tsv: path TAB bytes TAB sha256).

    python tools/t0/base1863/compare_pyramid.py <stage-root> <files.tsv> [--ref-prefix tiles1863/v1-65d491b8/]

Prints, per kind and zoom, how many files are byte-identical.  Also recomputes the version name from the reference hashes with the stager's own rule
(sha256 over the sorted lines "path sha256" of every file except index.json, first 8 hex): if it equals the reference folder name the list is a valid reference.
Only hashes and sizes are compared; pixel differences need the reference files themselves.
The default --ref-prefix names the pyramid of the owner's Windows build (the REFERENCE this tool compares against); it is not a name this build produces: the stager names its own output
after its own bytes (DEC-TILES-ADOPT-1).
"""
import argparse, collections, hashlib, os, sys

ap = argparse.ArgumentParser()
ap.add_argument('stage'); ap.add_argument('tsv')
ap.add_argument('--ref-prefix', default='tiles1863/v1-65d491b8/')
a = ap.parse_args()
R = {}
for ln in open(a.tsv, encoding='utf-8'):
    p, s, h = ln.rstrip('\n').split('\t')
    if p.startswith(a.ref_prefix):
        R[p[len(a.ref_prefix):]] = (int(s), h)
hh = hashlib.sha256()
for k in sorted(k for k in R if k != 'index.json'):
    hh.update(('%s %s\n' % (k, R[k][1])).encode())
print('reference version recomputed from the list: v1-%s  (folder name in the list: %s)' % (hh.hexdigest()[:8], a.ref_prefix.rstrip('/').split('/')[-1]))
ver = os.listdir(os.path.join(a.stage, 'tiles1863'))[0]
base = os.path.join(a.stage, 'tiles1863', ver)
L = {}
for dp, dn, fn in os.walk(base):
    for f in fn:
        p = os.path.join(dp, f)
        L[os.path.relpath(p, base).replace(os.sep, '/')] = (os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest())
print('staged version %s: %d files; reference %d files; only staged %d; only reference %d' % (ver, len(L), len(R), len(set(L) - set(R)), len(set(R) - set(L))))
c = collections.Counter()
for k, (s, h) in R.items():
    kind = 'changed' if k.startswith('changed/') else ('photo' if k.endswith('.webp') else k)
    z = k.split('/')[1] if kind == 'changed' else (k.split('/')[0] if kind == 'photo' else '-')
    c[(kind, z, 'identical' if L.get(k, (0, ''))[1] == h else 'different')] += 1
for k in sorted(c):
    print('%-8s z%-3s %-10s %d' % (k[0], k[1], k[2], c[k]))
print('identical in total: %d of %d' % (sum(v for k, v in c.items() if k[2] == 'identical'), len(R)))
