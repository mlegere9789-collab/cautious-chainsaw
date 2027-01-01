#!/usr/bin/env python3
"""Static regression of a candidate against the PUBLISHED build (production deploy 6abd6d62..., kept as baseline/dist in the repo).
Pure standard library, no browser, small memory (one file in memory at a time). It is the file/route/data half of check 3 of
docs/battle-theatre/GOVERNANCE/FINAL-ACCEPTANCE.md; screenshots, visible text and control inventories stay with tools/accept/checks/c3_regression.mjs.

  python3 tools/accept/regress_static.py --baseline baseline/dist --candidate deliver/<zip or dist dir> [--json out.json]

Defects (exit 1): a published file missing from the candidate (unless waived in tools/accept/regression_waivers.json, kind "file"); a published route
(root .html) missing; a published JSON data file that shrank structurally (array shorter, key removed); a published file that got smaller by more than 50 %
without a waiver; _headers or _redirects rules of the published build missing from the candidate (lines only the published build had are listed; a
candidate that drops a security header line is a defect). Files only the candidate has are listed as additions, never defects.
Waivers are read, never written. Content-hashed bundle names (name-XXXXXXXX.js/css) are matched by their un-hashed form."""
import argparse, fnmatch, hashlib, io, json, os, re, sys, zipfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
WAIVERS = os.path.join(REPO, 'tools/accept/regression_waivers.json')
CONFIG = re.compile(r'^(netlify\.toml|version\.json)$|^_ops/')
HASHED = re.compile(r'-[A-Za-z0-9_-]{8}(\.(?:m?js|css))$')
MAXJSON = 60 * 1024 * 1024


class Tree:
    """files of a directory or a zip, read lazily."""
    def __init__(self, p):
        self.p = p; self.z = None
        if os.path.isdir(p):
            self.names = sorted(os.path.relpath(os.path.join(d, f), p).replace(os.sep, '/') for d, _, fs in os.walk(p) for f in fs)
            self.size = lambda n: os.path.getsize(os.path.join(p, n))
        else:
            self.z = zipfile.ZipFile(p)
            infos = {i.filename: i for i in self.z.infolist() if not i.filename.endswith('/')}
            self.names = sorted(infos); self.size = lambda n: infos[n].file_size
    def read(self, n):
        if self.z:
            return self.z.read(n)
        with open(os.path.join(self.p, n), 'rb') as f:
            return f.read()


def unhash(n):
    return HASHED.sub(lambda m: '-HASH' + m.group(1), n)


def shrink(a, b, path='', out=None, depth=0):
    out = [] if out is None else out
    if len(out) > 30 or depth > 6:
        return out
    if isinstance(a, list):
        if not isinstance(b, list):
            out.append(f'{path or "/"}: was an array of {len(a)}, is {type(b).__name__}')
        else:
            if len(b) < len(a):
                out.append(f'{path or "/"}: array shrank {len(a)} -> {len(b)}')
            for i in range(min(len(a), len(b), 50)):
                shrink(a[i], b[i], f'{path}[{i}]', out, depth + 1)
    elif isinstance(a, dict):
        if not isinstance(b, dict):
            out.append(f'{path or "/"}: was an object, is {type(b).__name__}')
        else:
            for k in a:
                if k not in b:
                    out.append(f'{path}/{k}: key removed')
                else:
                    shrink(a[k], b[k], f'{path}/{k}', out, depth + 1)
    return out


def rules(raw):
    return {l.strip() for l in raw.decode('utf8', 'replace').splitlines() if l.strip() and not l.strip().startswith('#')}


def compare(base, cand, waivers):
    defects, notes = [], []
    def waived(kind, target):
        for w in waivers:
            if w.get('kind') == kind and fnmatch.fnmatch(target, w.get('target', '')):
                return w
        return None
    def waived_key(target, detail):
        # kind "data-key": one narrowly scoped entry per file; it waives only the defects whose detail text fully matches its
        # "detail_re" (an entry without detail_re waives nothing). The browser half does not read this kind.
        for w in waivers:
            if w.get('kind') == 'data-key' and w.get('detail_re') and fnmatch.fnmatch(target, w.get('target', '')) and re.fullmatch(w['detail_re'], detail):
                return w
        return None
    def d(code, where, detail, kind='file'):
        w = waived(kind, where) or waived_key(where, detail)
        (notes if w else defects).append({'code': code + (':waived' if w else ''), 'where': where, 'detail': detail + (f' -- WAIVED: {w["reason"]}' if w else '')})
    bn = [n for n in base.names if not CONFIG.search(n)]
    cmap = {unhash(n): n for n in cand.names}
    for n in bn:
        m = cmap.get(unhash(n))
        if m is None:
            d('file-missing', n, 'in the published build, absent from the candidate')
            if '/' not in n and n.endswith('.html'):
                d('route-missing', '/' + n[:-5], 'published route has no page in the candidate', 'route')
            continue
        bs, cs = base.size(n), cand.size(m)
        if bs > 2048 and cs < bs * 0.5:
            d('file-shrank', n, f'{bs} -> {cs} bytes (more than half lost)')
        if n.endswith('.json') and bs <= MAXJSON and cs <= MAXJSON:
            try:
                for s in shrink(json.loads(base.read(n)), json.loads(cand.read(m))):
                    d('data-regressed', n, s)
            except ValueError as e:
                d('json-unparseable', n, str(e)[:120])
    for cfg in ('_headers', '_redirects'):
        if cfg in base.names:
            if cfg not in cand.names:
                d('config-missing', cfg, 'published build has it, candidate does not')
            else:
                for l in sorted(rules(base.read(cfg)) - rules(cand.read(cfg))):
                    d('config-rule-dropped', cfg, l[:200])
    adds = sorted(set(cand.names) - {cmap.get(unhash(n)) for n in bn} - {n for n in cand.names if CONFIG.search(n)})
    return defects, notes, adds


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('--baseline', required=True); ap.add_argument('--candidate', required=True); ap.add_argument('--json'); ap.add_argument('--waivers', default=WAIVERS)
    a = ap.parse_args(argv)
    for p in (a.baseline, a.candidate):
        if not os.path.exists(p):
            print('missing:', p); return 2
    waivers = json.load(open(a.waivers, encoding='utf8')).get('waivers', []) if os.path.exists(a.waivers) else []
    defects, notes, adds = compare(Tree(a.baseline), Tree(a.candidate), waivers)
    res = {'schema': 'accept-regress-static/1', 'baseline': a.baseline, 'candidate': a.candidate, 'defects': defects, 'notes': notes, 'additions': len(adds), 'verdict': 'DEFECTS' if defects else 'CLEAN (static half only)'}
    if a.json:
        json.dump(res, open(a.json, 'w'), indent=1)
    print(res['verdict'], len(defects), 'defects', len(notes), 'waived notes', len(adds), 'additions')
    for x in defects[:40]:
        print(' ', x['code'], x['where'], x['detail'])
    return 1 if defects else 0


if __name__ == '__main__':
    sys.exit(main())
