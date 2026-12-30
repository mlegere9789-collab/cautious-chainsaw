"""Restore the scans of tmp/ (gitignored, absent in a fresh container) from the manifest GOVERNANCE/library/acquired-scans.json.
usage: python3 -I tools/horde/restore_scans.py [--dry-run] [--limit N]
Each manifest entry records source_url, sha256, bytes and local_path. Limits are binding (DEC-ACQUIRE-CORS-1): plain GET, generic user agent, one request per 2 s,
any 403/429/challenge on a host stops that host for the session and is recorded as failed (nothing else is tried). Files that exist with the right sha256 are skipped."""
import json, os, sys, time, hashlib, ssl, urllib.request, urllib.error
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MAN = os.path.join(ROOT, 'docs/battle-theatre/GOVERNANCE/library/acquired-scans.json')
dry = '--dry-run' in sys.argv
limit = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 10**9
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt') if os.path.exists('/root/.ccr/ca-bundle.crt') else ssl.create_default_context()
entries = json.load(open(MAN))['scans']
entries = entries if isinstance(entries, list) else list(entries.values())
stopped = set(); done = miss = fail = 0
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
for e in entries:
    url, lp, want = e.get('source_url'), (e.get('local_path') or '').split(' (')[0].strip(), e.get('sha256')
    if not url or not lp: continue
    url = url.split()[0]
    if '/details/' in url: _i = url.rsplit('/', 1)[1]; url = f'https://archive.org/cors/{_i}/{_i}.pdf'
    p = os.path.join(ROOT, lp)
    if os.path.exists(p) and (not want or sha(p) == want): done += 1; continue
    host = url.split('/')[2]
    if host in stopped: fail += 1; print('SKIP (host stopped)', lp); continue
    miss += 1
    if dry or miss > limit: print('MISSING', lp, url); continue
    os.makedirs(os.path.dirname(p), exist_ok=True)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'library-research-client/1.0'})
        with urllib.request.urlopen(req, timeout=300, context=ctx) as r, open(p + '.part', 'wb') as out:
            while True:
                b = r.read(1 << 20)
                if not b: break
                out.write(b)
        os.replace(p + '.part', p)
        ok = (not want) or sha(p) == want
        print('OK ' if ok else 'SHA MISMATCH', lp)
        if not ok: fail += 1
    except urllib.error.HTTPError as ex:
        print('FAILED', lp, ex.code); fail += 1
        if ex.code in (403, 429): stopped.add(host); print('STOP host', host, '(final for the session)')
    except Exception as ex:
        print('FAILED', lp, str(ex)[:80]); fail += 1
    time.sleep(2)
print('present', done, 'missing', miss, 'failed', fail)
