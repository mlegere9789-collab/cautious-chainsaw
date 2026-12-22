"""Rebuild the untracked source corpus tmp/library (and the Official Records scan files under tmp/kit-plan) from the tracked acquisition records.

Nothing is invented: every target is a file that a tracked record names (kit/evidence/sources.json, library/acquired*.json, statevol_index.json,
or27_leaf_pages.json), fetched from the URL the record gives (or the archive.org item the record names), and compared by sha256 with the hash the
record holds. A mismatch is kept beside the target as <name>.mismatch and logged; it is never moved into place silently. A host refusal is logged,
never circumvented. At most one request per second per host, a generic User-Agent, no credentials.

    python -I tools/bt/restore_library.py plan   [--prio 1,2]     write tmp/restore/manifest.json and print the summary
    python -I tools/bt/restore_library.py fetch  [--prio 1,2]     download what is missing (resumable), append to tmp/restore/results.jsonl
    python -I tools/bt/restore_library.py report                  rewrite tmp/restore/progress.md from the manifest and results.jsonl

Priorities: 1 = Official Records vol. 27 texts, scan PDFs, leaf-map inputs; 2 = every source id cited by kit/evidence/sources.json;
3 = the rest of acquired.json / acquired_2.json (archive.org texts); 4 = acquired_3.json (nps / loc files, derived texts)."""
import hashlib, json, os, re, shutil, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
LIB = os.path.join(BT, 'GOVERNANCE', 'library')
RD = os.path.join(ROOT, 'tmp', 'restore')
UA = 'research-fetch/1.0 (educational; 1 request per second per host)'
OR27 = {1: 'cu31924077699761', 2: 'cu31924077728255', 3: 'cu31924077700262'}


def J(*p):
    with open(os.path.join(BT, *p), encoding='utf-8') as f:
        return json.load(f)


def cors(ident, name):
    return 'https://archive.org/cors/%s/%s' % (ident, name)


def dicts_with_sha(o, key=None):
    """every dict inside o that carries a sha256 (families keep their records in lists, in a 'files' list or keyed by file name)"""
    if isinstance(o, dict):
        if isinstance(o.get('sha256'), str):
            yield dict(o, file=o.get('file') or key)
        else:
            for k, v in o.items():
                yield from dicts_with_sha(v, k)
    elif isinstance(o, list):
        for v in o:
            yield from dicts_with_sha(v, key)


def fetch_url(path, url):
    """the download URL for a path recorded with a source URL: archive.org items by identifier (cors), other hosts only when the URL names the file"""
    if not url or not url.startswith('http'):
        return None
    base = os.path.basename(path)
    if '__' in base:
        base = base.split('__', 1)[1]                                         # tmp/life/lib/ID__<ident>_djvu.txt
    m = re.match(r'https://archive\.org/(?:details|stream|download|cors)/([^/?#]+)(?:/([^?#]+))?', url)
    if m:
        ident, f = m.group(1), m.group(2)
        if base == ident + '_metadata.json':
            return 'https://archive.org/metadata/' + ident                     # the item metadata API answer (live data: the hash may differ)
        if f and os.path.basename(f) == base:
            return cors(ident, f)
        if base.endswith(('_djvu.txt', '.pdf')) and base.startswith(ident):
            return cors(ident, base)
        if base == ident + '.txt' or (f and f.endswith('_djvu.txt') and base.endswith('.txt')):
            return cors(ident, f if f and f.endswith('_djvu.txt') else ident + '_djvu.txt')
        if base.endswith('.txt'):                    # a renamed copy of the item's text (e.g. kit-us-2c-2d3d/lib/ma20.txt): try the djvu text; the hash decides
            return cors(ident, ident + '_djvu.txt')
        return None
    ext = os.path.splitext(base)[1].lower()
    if ext in ('.pdf', '.jpg', '.jp2', '.png', '.tif') and url.split('?')[0].lower().endswith(ext):
        return url
    return None


def harvest():
    import glob
    found = {}

    def walk(o, src):
        if isinstance(o, dict):
            lp = o.get('local_path') or o.get('text') or o.get('path')
            if isinstance(lp, str) and lp.startswith('tmp/') and isinstance(o.get('sha256'), str) and len(o['sha256']) == 64 and '{' not in lp and ' ' not in lp:
                found.setdefault(lp, []).append({'sha256': o['sha256'], 'url': o.get('url'), 'src': src})
            for v in o.values():
                walk(v, src)
        elif isinstance(o, list):
            for v in o:
                walk(v, src)
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', '**', '*.json*'), recursive=True)):
        if os.path.getsize(f) > 60e6 or not f.endswith(('.json', '.jsonl')):
            continue
        try:
            if f.endswith('.jsonl'):
                for l in open(f, encoding='utf-8'):
                    if '"tmp/' in l and 'sha256' in l:
                        try:
                            walk(json.loads(l), f)
                        except ValueError:
                            pass
            else:
                t = open(f, encoding='utf-8').read()
                if '"tmp/' in t and 'sha256' in t:
                    walk(json.loads(t), f)
        except (ValueError, UnicodeDecodeError):
            pass
    return found


def build():
    M = {}      # path -> entry

    def add(path, url, sha, prio, sid, kind='text', note=None, size=None):
        e = M.get(path)
        if e is None:
            M[path] = {'path': path, 'url': url, 'sha256': sha, 'prio': prio, 'ids': [sid], 'kind': kind, 'note': note, 'bytes': size}
        else:
            e['prio'] = min(e['prio'], prio)
            if sid not in e['ids']:
                e['ids'].append(sid)
            if not e.get('sha256') and sha:
                e['sha256'] = sha
            if not e.get('url') and url:
                e['url'] = url
    # --- priority 1: the Official Records
    lp = J('kit', 'evidence', 'or27_leaf_pages.json')['parts']
    for part, ident in OR27.items():
        p = lp[str(part)]
        add('tmp/library/or27/%s_djvu.txt' % ident, cors(ident, ident + '_djvu.txt'), p['djvu_sha256'], 1, 'OR27-%d' % part)
        add('tmp/library/or27/meta_%s.json' % ident, 'https://archive.org/metadata/' + ident, None, 1, 'OR27-%d' % part, 'meta',
            'item metadata API response (its page_numbers block feeds kit_or27_leafmap.py); no hash recorded: verified by rebuilding or27_leaf_pages.json')
        add('tmp/kit-plan/ia/%s_hocr_searchtext.txt.gz' % ident, cors(ident, ident + '_hocr_searchtext.txt.gz'), p['searchtext_sha256'], 1, 'OR27-%d' % part, 'leafmap')
        add('tmp/kit-plan/ia/%s_hocr_pageindex.json.gz' % ident, cors(ident, ident + '_hocr_pageindex.json.gz'), p['pageindex_sha256'], 1, 'OR27-%d' % part, 'leafmap')
        add('tmp/kit-plan/or27-pdf/%s.pdf' % ident, cors(ident, ident + '.pdf'), None, 1, 'OR27-%d' % part, 'pdf',
            'page-scan PDF (PDF page = leaf + 1); no hash recorded in the tracked files: checked by page count against leaves_in_item')
    # --- priority 2: every source of kit/evidence/sources.json
    src = J('kit', 'evidence', 'sources.json')['sources']
    acq1 = {x['source_id']: x for x in J('GOVERNANCE', 'library', 'acquired.json')['items']}
    acq2 = {x['id']: x for x in J('GOVERNANCE', 'library', 'acquired_2.json')['items']}
    for sid, s in src.items():
        if sid.startswith('OR27-'):
            continue
        lpth = s['local_path']
        name = os.path.basename(lpth)
        if sid in acq2:
            url = acq2[sid]['url']
        else:
            ident = name.split('__')[-1][:-len('_djvu.txt')]
            url = cors(ident, ident + '_djvu.txt')
        add(lpth, url, s['sha256'], 2, sid, 'text', None, None)
    # --- priority 3: acquired.json / acquired_2.json texts (the state volumes etc.), acquired_2 reverified prior copies
    a2 = J('GOVERNANCE', 'library', 'acquired_2.json')
    for it in a2['items']:
        add(it['local_path'], it['url'], it['sha256'], 3, it['id'], 'text', None, it.get('bytes'))
    for it in a2['reverified_prior_items']:
        ident = it['archive_identifier']
        add(it['local_path'], cors(ident, ident + '_djvu.txt'), it['sha256_recorded_in_acquired_json'], 3, it['source_id'])
    sv = J('library', 'statevol_index.json')['volumes']
    for v in sv:
        a = acq1.get(v['source_id'])
        if a and a.get('archive_identifier'):
            ident = a['archive_identifier']
            ex = [e for e in M.values() if v['source_id'] in e['ids']]
            if not ex:
                add('tmp/library/misc/%s_djvu.txt' % ident, cors(ident, ident + '_djvu.txt'), a['sha256'], 3, v['source_id'], 'text', 'misc layout of statevol_index.py (RAW_DIR)', a.get('bytes'))
    for sid, a in acq1.items():
        ident = a.get('archive_identifier')
        if not ident or any(sid in e['ids'] for e in M.values()):
            continue
        add('tmp/library/misc/%s_djvu.txt' % ident, cors(ident, ident + '_djvu.txt'), a['sha256'], 3, sid, 'text', None, a.get('bytes'))
    # --- priority 2 (continued): the roster texts (Bates and the other state rosters), hashes in rosters/data2/sources/*.json
    import glob
    for f in sorted(glob.glob(os.path.join(BT, 'rosters', 'data2', 'sources', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        for tid, t in (d.get('texts') or {}).items():
            for role, fi in (t.get('files') or {}).items():
                add(os.path.join(t['local_dir'], fi['name']).replace('\\', '/'), t['url_base'] + fi['name'], fi['sha256'], 2 if d['source_id'] == 'PA-BATES-1869' else 3, d['source_id'], 'roster', None, fi.get('bytes'))
    # --- priority 3: older roster acquisitions (rosters/data/<family>/acquired.json)
    for f in sorted(glob.glob(os.path.join(BT, 'rosters', 'data', '*', 'acquired.json'))):
        fam = os.path.basename(os.path.dirname(f))
        d = json.load(open(f, encoding='utf-8'))
        for x in dicts_with_sha(d):
            if x.get('status') not in (None, 'FETCHED', 'OK', 'ok') or not x.get('url') or not x.get('file'):
                continue
            url = re.sub(r'^https://archive\.org/download/', 'https://archive.org/cors/', x['url'])
            rel = x['file'] if x['file'].startswith('tmp/') else 'tmp/library/rosters/%s/%s' % (fam, x['file'])    # C-VASCGA keys its records by the repository path
            add(rel, url, x['sha256'], 3, 'ROSTERS-' + fam, 'roster', None, x.get('bytes'))
    # --- priority 3: the SOURCES.md ledgers of town, medical, conflicts (a row with a tmp/ path, a sha256 and a url)
    templates = {}
    for fam, f in (('town', 'town/SOURCES.md'), ('medical', 'medical/SOURCES.md'), ('conflicts', 'GOVERNANCE/conflicts/SOURCES.md')):
        for ln in open(os.path.join(BT, f), encoding='utf-8'):
            if not ln.startswith('|'):
                continue
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            paths = [c.strip('`') for c in cells if re.fullmatch(r'`?tmp/[^\s`]+`?', c)]
            sha = re.findall(r'\b[0-9a-f]{64}\b', ln)
            if paths and '{part}' in paths[0]:
                templates.setdefault(cells[0], paths[0])
                continue
            if not paths or not sha:
                continue
            path = paths[0]
            base = os.path.basename(path)
            urls = re.findall(r'https?://[^\s|)`,;]+', ln)
            url = None
            for u in urls:
                m = re.match(r'https://archive\.org/(?:cors|download)/([^/]+)/(.+)$', u)
                if m and os.path.basename(m.group(2).rstrip('.')) .replace('.gz', '') == base.replace('.gz', ''):
                    url = cors(m.group(1), m.group(2)); break
            if not url:
                for u in urls:
                    m = re.match(r'https://archive\.org/details/([^/?#]+)', u)
                    if m and (base.endswith('_djvu.txt') or base.endswith('.pdf')) and base.startswith(m.group(1)):
                        url = cors(m.group(1), base); break
            if not url:
                for u in urls:
                    if u.rstrip('.').endswith('/' + base):
                        url = u.rstrip('.'); break
            if not url and urls:
                url = fetch_url(path, urls[0])
            e = M.get(path)
            if e is not None:
                if sha[0] != e['sha256']:
                    e.setdefault('conflicts', []).append({'ledger': fam, 'sha256': sha[0]})
                continue
            add(path, url, sha[0], 3, cells[0], 'ledger' if url else 'derived', None if url else 'no direct download URL in the ledger row (derived text, manifest or image)')
    # --- priority 3: the weekly-paper families of the town ledger (hash of every issue in town/evidence/ledger-families.json)
    fam_doc = J('town', 'evidence', 'ledger-families.json')['families']
    for fam, parts in fam_doc.items():
        t = templates.get(fam)
        if not t:
            continue
        for part, sha in parts.items():
            path = t.replace('{part}', part)
            base = os.path.basename(path)
            ident = None
            m = re.match(r'(?:[A-Z0-9-]+__)?(.+)_djvu\.txt$', base)
            if m and re.match(r'^(adams-sentinel|gettysburg-compiler)-\d{4}-\d\d-\d\d$', m.group(1)):
                ident = m.group(1)
            if ident:
                add(path, cors(ident, ident + '_djvu.txt'), sha, 3, fam, 'paper')
            elif path not in M:
                add(path, None, sha, 3, fam, 'derived', 'a newspaper page text derived from the LOC page record; no direct download of this file')

    # --- priority 3: the Chronicling America page texts of ws-web/ca/pages.jsonl (text = the full_text member of the LOC text service answer; text_sha256 of the text)
    cap = os.path.join(BT, 'GOVERNANCE', 'horde', 'ws-web', 'ca', 'pages.jsonl')
    if os.path.exists(cap):
        for l in open(cap, encoding='utf-8'):
            if l.strip():
                o = json.loads(l)
                if o.get('local_path') and o.get('text_url') and o.get('text_sha256'):
                    M.pop(o['local_path'], None)                                  # the harvest may hold the page under another url (the ALTO segment)
                    add(o['local_path'], o['text_url'], o['text_sha256'], 3, o['page_id'], 'ca', None, o.get('chars'))
                    M[o['local_path']]['transform'] = 'ca_alto' if o['text_url'].endswith('.xml') else 'ca_full_text'
                    if o.get('alto_sha256'):
                        M[o['local_path']]['alto_sha256'] = o['alto_sha256']
                        M[o['local_path']]['alto_gz_path'] = o.get('alto_gz_path')

    # --- priority 4: acquired_3.json (NPS / LOC / photomatch); the tracked acquire_log.jsonl of ws-web/nps names the PDF and the derived texts
    a3 = J('GOVERNANCE', 'library', 'acquired_3.json')
    logp = os.path.join(BT, 'GOVERNANCE', 'horde', 'ws-web', 'nps', 'acquire_log.jsonl')
    logs = {}
    if os.path.exists(logp):
        for l in open(logp, encoding='utf-8'):
            if l.strip():
                r = json.loads(l)
                if r.get('id'):
                    logs[r['id']] = r
    for it in a3['items']:
        lg = logs.get(it['id'])
        if lg and lg.get('file_path') and lg.get('sha256'):
            add(lg['file_path'], lg['url'], lg['sha256'], 4, it['id'], 'nps-file')
            for k in ('text', 'layout_text'):
                if lg.get(k + '_path') and lg.get(k + '_sha256'):
                    add(lg[k + '_path'], None, lg[k + '_sha256'], 4, it['id'], 'derived', 'derived from the file above (pdftotext); regenerated, not downloaded')
        elif it.get('url', '').startswith('http') and it.get('sha256') and it['local_path'].startswith('tmp/') and it['local_path'].endswith(('.pdf', '.jpg', '.jp2', '.png')):
            add(it['local_path'], it['url'], it['sha256'], 4, it['id'], 'other')
        else:
            lpth = it['local_path']
            mm = re.match(r'(tmp/library/web/nps/(?:pages/)?([^/]+)/\2)\.txt$', lpth)
            u = it.get('url') or ''
            if mm and u.startswith('http') and it.get('sha256') and not it['id'].startswith('NPS-HABS'):          # the HABS texts are made from LOC record JSON + data PDF, not from this URL
                ext = '.pdf' if u.lower().split('?')[0].endswith('.pdf') else '.html'
                add(mm.group(1) + ext, u, it['sha256'], 4, it['id'], 'nps-file', 'the file as served; the record keeps its sha256 (a live web page may have changed)')
            add(lpth, it.get('url') if it.get('url', '').startswith('http') else None, it.get('text_sha256') or it.get('sha256'), 4, it['id'], 'derived', 'acquired_3 record without a per-file log line')

    # --- priority 3: the map scans and the atlas of acquired.json (the path is the part of local_path before the parenthesis; the URL is the one of
    # tools/bt/troopmaps/acquire.sh or built from the LOC storage-service path that the ledgers give for the same sheet; the sha256 decides)
    LOC = 'https://tile.loc.gov/storage-services/service/gmd/'
    mapurl = {'TM-B1876-S1': LOC + 'gmd382/g3824/g3824g/cw0325000a.jp2', 'TM-B1876-S2': LOC + 'gmd382/g3824/g3824g/cw0325000b.jp2', 'TM-B1876-S3': LOC + 'gmd382/g3824/g3824g/cw0325000c.jp2',
              'TM-WARREN-1869': LOC + 'gmd382/g3824/g3824g/cw0353500.jp2', 'TM-B1883-S3': LOC + 'gmd382/g3824/g3824g/cw0326000c.jp2', 'RC-HOPKINS-1858': LOC + 'gmd382/g3823/g3823a/la000697.jp2',
              'TM-OR-ATLAS': cors('atlastoaccompany00unit', 'atlastoaccompany00unit.pdf'),
              'TM-LOC99447494-J1': 'https://upload.wikimedia.org/wikipedia/commons/d/dc/Battle_of_Gettysburg%2C_July_1%2C_1863._First_day._General_position_of_troops%2C_2_to_3.30_p.m._LOC_99447494.jpg'}
    for sid, a in acq1.items():
        if sid in mapurl and a.get('local_path'):
            path = a['local_path'].split(' (')[0].split(';')[0].strip()
            add(path, mapurl[sid], a['sha256'], 3, sid, 'map', None, a.get('bytes'))

    # --- harvest: every tracked json / jsonl record of docs/ that names a tmp/ file with a sha256 (kit evidence 'source' lines, units, life, tl, fence ...)
    for path, recs in harvest().items():
        shas = {r['sha256'] for r in recs}
        if path in M:
            if M[path]['sha256'] and M[path]['sha256'] not in shas:
                M[path].setdefault('conflicts', []).append({'record': recs[0]['src'], 'sha256': sorted(shas)})
            continue
        if len(shas) > 1:
            # variants of one path (the NPS text variants): keep each hash as a conflict note, expect the most recent record
            pass
        r = recs[-1]
        prio = 2 if path.startswith('tmp/kit-') else 3
        url = fetch_url(path, r.get('url'))
        add(path, url, r['sha256'], prio, os.path.relpath(r['src'], ROOT) if r.get('src') else 'harvest', 'harvest' if url else 'derived',
            None if url else 'no direct download URL in the record')
        if len(shas) > 1:
            M[path].setdefault('conflicts', []).append({'record': 'several records with different hashes', 'sha256': sorted(shas)})
    return M


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


LAST = {}


def throttle(host):
    gap = 5.1 if host.endswith('loc.gov') else 1.05                   # robots Crawl-Delay of loc.gov is 5 s
    dt = time.time() - LAST.get(host, 0)
    if dt < gap:
        time.sleep(gap - dt)
    LAST[host] = time.time()


def get(url, dest, timeout=300):
    """returns (status, bytes_written, error)"""
    host = urllib.parse.urlparse(url).netloc
    last = None
    for attempt in range(3):
        throttle(host)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=timeout) as r, open(dest, 'wb') as f:
                n = 0
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
                    n += len(b)
            return r.status, n, None
        except urllib.error.HTTPError as e:
            last = (e.code, 0, 'HTTP %d %s' % (e.code, e.reason))
            if e.code in (401, 403, 404, 410, 451):
                return last                                     # a refusal is recorded, not retried or circumvented
        except Exception as e:
            last = (None, 0, '%s: %s' % (type(e).__name__, e))
            if 'Name or service not known' in str(e) or 'Temporary failure in name resolution' in str(e):
                return (None, 0, 'host refused by the egress proxy (name not resolved through the proxy): %s' % e)
            if 'Tunnel connection failed: 403' in str(e):
                return (403, 0, 'host refused by the egress proxy (not allowed by the session network settings): %s' % e)    # recorded, not retried, not worked around
        time.sleep(5 * (attempt + 1))
    return last


def ia_alt_url(url, scratch):
    """for an archive.org file that answered 404: the item's own file list names its text file (items whose file stem has spaces); returns that URL or None"""
    m = re.match(r'https://archive\.org/cors/([^/]+)/[^/]+_djvu\.txt$', url)
    if not m:
        return None
    st, n, err = get('https://archive.org/metadata/' + m.group(1), scratch + '.meta')
    try:
        if err:
            return None
        files = json.load(open(scratch + '.meta', encoding='utf-8')).get('files', [])
    except ValueError:
        return None
    finally:
        if os.path.exists(scratch + '.meta'):
            os.remove(scratch + '.meta')
    names = [f['name'] for f in files if f['name'].endswith('_djvu.txt')]
    return 'https://archive.org/cors/%s/%s' % (m.group(1), urllib.parse.quote(names[0])) if len(names) == 1 else None


def load_results():
    out = {}
    p = os.path.join(RD, 'results.jsonl')
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            if l.strip():
                r = json.loads(l)
                out[r['path']] = r
    return out


def fetch(prios, only_hosts=None, skip_hosts=None):
    os.makedirs(RD, exist_ok=True)
    M = build()
    res = load_results()
    def host_ok(e):
        h = urllib.parse.urlparse(e['url'] or '').netloc
        return (not only_hosts or h in only_hosts) and h not in (skip_hosts or ())
    todo = sorted((e for e in M.values() if e['prio'] in prios and host_ok(e)), key=lambda e: (e['prio'], e['path']))
    logp = open(os.path.join(RD, 'results.jsonl'), 'a', encoding='utf-8')
    refused = {}
    for i, e in enumerate(todo):
        dest = os.path.join(ROOT, e['path'])
        if e['kind'] == 'derived' or not e['url']:
            if os.path.exists(dest) and e['sha256'] and sha256_file(dest) == e['sha256']:
                st = 'match'
            else:
                st = 'derived_not_fetched' if e['kind'] == 'derived' else 'no_url'
            if res.get(e['path'], {}).get('status') != st:
                logp.write(json.dumps({'path': e['path'], 'status': st, 'ids': e['ids'], 'expected_sha256': e['sha256'], 'note': e.get('note')}) + '\n'); logp.flush()
            continue
        if os.path.exists(dest) and (not e['sha256'] or sha256_file(dest) == e['sha256']) and os.path.getsize(dest) > 0:
            if e['path'] not in res or res[e['path']]['status'] not in ('match', 'present'):
                r = {'path': e['path'], 'status': 'match' if e['sha256'] else 'present', 'sha256': sha256_file(dest), 'bytes': os.path.getsize(dest), 'ids': e['ids'], 'note': 'already on disk'}
                logp.write(json.dumps(r) + '\n'); logp.flush()
            continue
        if os.path.exists(dest + '.mismatch') and res.get(e['path'], {}).get('status') in ('mismatch', 'mismatch_other_placed'):
            continue                                                   # already tried: the host serves different bytes; recorded, not retried
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        part = dest + '.part%d' % os.getpid()
        host = urllib.parse.urlparse(e['url']).netloc
        if refused.get(host, 0) >= 3:
            logp.write(json.dumps({'path': e['path'], 'url': e['url'], 'ids': e['ids'], 'prio': e['prio'], 'expected_sha256': e['sha256'], 'status': 'fetch_failed', 'http': 403,
                                   'error': 'host %s refused or timed out on 3 consecutive requests in this run; not retried' % host}) + '\n')
            logp.flush()
            continue
        st, n, err = get(e['url'], part)
        if err and ('refused by the egress proxy' in err or st is None or st in (403, 408, 429, 500, 502, 503, 504)):
            refused[host] = refused.get(host, 0) + 1                    # a host that refuses or times out 3 times in a row is left alone for the rest of the run
        elif not err:
            refused[host] = 0
        alt = None
        if err and st == 404:
            alt = ia_alt_url(e['url'], part)                           # the item's text file has another name (spaces, a different stem): look it up in the item's own file list
            if alt:
                st, n, err = get(alt, part)
        r = {'path': e['path'], 'url': alt or e['url'], 'ids': e['ids'], 'prio': e['prio'], 'expected_sha256': e['sha256'], 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        if err or not n:
            r.update(status='fetch_failed', error=err or 'empty body', http=st)
            if os.path.exists(part):
                os.remove(part)
        else:
            if e.get('transform') == 'ca_alto':                                          # ALTO file of the page -> column-ordered reading text (the tracked rebuild_cols.py), as calib.fetch_page
                import gzip, importlib.util
                rsp = os.path.join(BT, 'GOVERNANCE', 'horde', 'ws-web', 'ca', 'scripts', 'rebuild_cols.py')
                sp = importlib.util.spec_from_file_location('rebuild_cols', rsp)
                RC = importlib.util.module_from_spec(sp)
                sp.loader.exec_module(RC)
                ah = sha256_file(part)
                r['alto_sha256'] = ah
                r['alto_sha256_match'] = (ah == e.get('alto_sha256'))
                if e.get('alto_gz_path'):
                    gzp = os.path.join(ROOT, e['alto_gz_path'])
                    os.makedirs(os.path.dirname(gzp), exist_ok=True)
                    with open(part, 'rb') as fi, open(gzp, 'wb') as fz, gzip.GzipFile(filename='', mode='wb', fileobj=fz, compresslevel=9, mtime=0) as fo:
                        shutil.copyfileobj(fi, fo)
                try:
                    text = RC.rebuild(part)[0]
                    with open(part, 'w', encoding='utf-8') as f:
                        f.write(text)
                    n = os.path.getsize(part)
                except Exception as ex:                                   # a truncated or malformed ALTO answer: recorded, the page is not restored
                    err = 'ALTO file not parsed (%s: %s)' % (type(ex).__name__, ex)
                    n = 0
            if e.get('transform') == 'ca_full_text':                                   # the LOC text service answers JSON {segment: {full_text}}; the saved text is full_text
                try:
                    d = json.load(open(part, encoding='utf-8'))
                    ft = list(d.values())[0]['full_text']
                    open(part, 'wb').write(ft.encode('utf-8'))
                    n = len(ft.encode('utf-8'))
                except (ValueError, KeyError, IndexError, AttributeError) as ex:
                    r['note'] = 'text service answer not parsed: %s' % ex
            if e['url'].endswith('.gz') and not e['path'].endswith('.gz'):          # the ledger hashes the uncompressed text
                import gzip
                with gzip.open(part, 'rb') as g, open(part + '.u', 'wb') as o:
                    o.write(g.read())
                os.replace(part + '.u', part)
                r['note'] = 'gunzipped after download'
            if err or not n:
                r.update(status='fetch_failed', error=err or 'empty body', http=st)
                if os.path.exists(part):
                    os.remove(part)
                logp.write(json.dumps(r) + '\n'); logp.flush()
                print('[%d/%d] %s %s %s' % (i + 1, len(todo), r['status'], e['path'], r.get('error', '')), flush=True)
                continue
            h = sha256_file(part)
            r.update(http=st, bytes=n, sha256=h)
            if e['sha256'] is None:
                os.replace(part, dest)
                r['status'] = 'fetched_unhashed'
            elif h == e['sha256']:
                os.replace(part, dest)
                r['status'] = 'match'
            else:
                os.replace(part, dest + '.mismatch')
                r['status'] = 'mismatch'
                for p2, e2 in M.items():                               # the bytes may be the file another record names (e.g. the original beside a processed copy)
                    d2 = os.path.join(ROOT, p2)
                    if e2['sha256'] == h and p2 != e['path'] and not os.path.exists(d2):
                        os.makedirs(os.path.dirname(d2), exist_ok=True)
                        with open(dest + '.mismatch', 'rb') as src_f, open(d2, 'wb') as dst_f:
                            dst_f.write(src_f.read())
                        r['status'] = 'mismatch_other_placed'
                        r['note'] = 'the bytes served match the recorded hash of %s and were placed there; the hash of this path differs (a processed copy)' % p2
                        break
        logp.write(json.dumps(r) + '\n'); logp.flush()
        print('[%d/%d] %s %s %s' % (i + 1, len(todo), r['status'], e['path'], r.get('error', '')), flush=True)
    logp.close()


def report():
    """tmp/restore/progress.md from the manifest and the last result per path (and a rescan of the disk, so a file restored by a later run counts)"""
    import collections
    M = build()
    res = load_results()
    rows = collections.defaultdict(list)
    for p, e in sorted(M.items()):
        dest = os.path.join(ROOT, p)
        r = res.get(p, {})
        st = r.get('status', 'not_attempted')
        if os.path.exists(dest):
            if e['sha256']:
                st = 'match' if sha256_file(dest) == e['sha256'] else 'mismatch_on_disk'
            elif st in ('not_attempted',):
                st = 'present_unhashed'
        elif os.path.exists(dest + '.mismatch'):
            st = 'mismatch'
        rows[(e['prio'], st)].append((p, e, r))
    names = {1: 'Priority 1: Official Records vol. 27 (texts, scan PDFs, leaf-map inputs)', 2: 'Priority 2: sources cited by the kit evidence, Bates', 3: 'Priority 3: the rest of the ledgers',
             4: 'Priority 4: acquired_3.json (NPS / LOC / photomatch)'}
    out = ['# Restore of tmp/library: progress', '', 'Generated by `python -I tools/bt/restore_library.py report` at %s from the tracked records (manifest of %d files); results in tmp/restore/results.jsonl.' % (time.strftime('%Y-%m-%d %H:%M:%SZ', time.gmtime()), len(M)), '']
    for pr in (1, 2, 3, 4):
        sts = {st: v for (q, st), v in rows.items() if q == pr}
        out.append('## %s' % names[pr])
        out.append('')
        out.append('| status | files |')
        out.append('|---|---|')
        for st, v in sorted(sts.items()):
            out.append('| %s | %d |' % (st, len(v)))
        out.append('')
        for st, v in sorted(sts.items()):
            if st in ('match', 'present_unhashed', 'fetched_unhashed'):
                continue
            out.append('### priority %d: %s (%d)' % (pr, st, len(v)))
            out.append('')
            for p, e, r in v[:400]:
                out.append('- `%s` (%s) %s' % (p, ', '.join(e['ids'][:3]), (r.get('error') or r.get('note') or e.get('note') or '')[:200]))
            if len(v) > 400:
                out.append('- ... and %d more' % (len(v) - 400))
            out.append('')
    open(os.path.join(RD, 'progress.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('wrote tmp/restore/progress.md')


def derive():
    """regenerate the derived NPS texts (<id>.txt and <id>.layout.txt: pdftotext with '=== PAGE n ===' markers; <id>.txt of an .html page) from the restored
    file, with the functions of the tracked acquire script (docs/.../ws-web/nps/scripts/acquire.py), and compare with the recorded sha256. A text whose hash
    differs is written as <name>.mismatch; the OCR texts (tesseract) are not regenerated here."""
    import importlib.util
    sp = os.path.join(BT, 'GOVERNANCE', 'horde', 'ws-web', 'nps', 'scripts', 'acquire.py')
    spec = importlib.util.spec_from_file_location('nps_acquire', sp)
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    M = build()
    logp = open(os.path.join(RD, 'results.jsonl'), 'a', encoding='utf-8')
    for p, e in sorted(M.items()):
        if e['kind'] != 'derived' or not p.startswith('tmp/library/web/nps/') or not e['sha256']:
            continue
        d, name = os.path.split(os.path.join(ROOT, p))
        ident = os.path.basename(d)
        layout = name.endswith('.layout.txt')
        if name.endswith('.raw.txt') and name == ident + '.raw.txt' and os.path.exists(os.path.join(d, ident + '.pdf')):
            dest = os.path.join(ROOT, p)
            if os.path.exists(dest) and sha256_file(dest) == e['sha256']:
                continue
            pdf = os.path.join(d, ident + '.pdf')
            npg = int(subprocess.run(['pdfinfo', pdf], capture_output=True, text=True, check=True).stdout.split('Pages:')[1].split()[0])
            out = []
            for pg in range(1, npg + 1):                                       # as scripts/rawtext.py: one pdftotext -raw call per page
                t = subprocess.run(['pdftotext', '-raw', '-f', str(pg), '-l', str(pg), pdf, '-'], capture_output=True, text=True, check=True).stdout
                out.append('=== PAGE %d ===\n%s' % (pg, t.replace('\f', '')))
            with open(dest + '.derive', 'w', encoding='utf-8') as f:
                f.write('\n'.join(out) if not out[-1].endswith('\n') else ''.join(x if x.endswith('\n') else x + '\n' for x in out))
            h = sha256_file(dest + '.derive')
            st = 'match' if h == e['sha256'] else 'derived_mismatch'
            os.replace(dest + '.derive', dest if st == 'match' else dest + '.mismatch')
            logp.write(json.dumps({'path': p, 'status': st, 'sha256': h, 'expected_sha256': e['sha256'], 'ids': e['ids'], 'note': 'regenerated from the pdf (pdftotext -raw per page)'}) + '\n')
            logp.flush()
            print(st, p, flush=True)
            continue
        if name.endswith('.ocr.txt') or name.endswith('.raw.txt') or not (name == ident + '.txt' or layout):
            continue
        pdf, html = os.path.join(d, ident + '.pdf'), os.path.join(d, ident + '.html')
        dest = os.path.join(ROOT, p)
        if os.path.exists(dest) and sha256_file(dest) == e['sha256']:
            continue
        tmpo = dest + '.derive'
        if os.path.exists(pdf):
            A.pdf_text(pdf, tmpo, layout)
        elif os.path.exists(html) and not layout:
            A.html_text(html, tmpo)
        else:
            continue
        h = sha256_file(tmpo)
        st = 'match' if h == e['sha256'] else 'derived_mismatch'
        os.replace(tmpo, dest if st == 'match' else dest + '.mismatch')
        logp.write(json.dumps({'path': p, 'status': st, 'sha256': h, 'expected_sha256': e['sha256'], 'ids': e['ids'], 'note': 'regenerated from ' + os.path.basename(pdf if os.path.exists(pdf) else html)}) + '\n')
        logp.flush()
        print(st, p, flush=True)


    # the state volumes live twice in the original layout: under tmp/library/ws9/prior (sources.json) and under tmp/library/misc (statevol_index.py RAW_DIR)
    for v in J('library', 'statevol_index.json')['volumes']:
        dest = os.path.join(ROOT, 'tmp', 'library', 'misc', v['file'])
        if os.path.exists(dest) and sha256_file(dest) == v['sha256']:
            continue
        for d in ('tmp/library/ws9/prior', 'tmp/library/ws9'):
            cand = [n for n in (os.listdir(os.path.join(ROOT, d)) if os.path.isdir(os.path.join(ROOT, d)) else []) if n.endswith(v['file'])]
            if cand and sha256_file(os.path.join(ROOT, d, cand[0])) == v['sha256']:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copyfile(os.path.join(ROOT, d, cand[0]), dest)
                logp.write(json.dumps({'path': 'tmp/library/misc/' + v['file'], 'status': 'match', 'sha256': v['sha256'], 'expected_sha256': v['sha256'], 'ids': [v['source_id']], 'note': 'copied from %s/%s (same sha256)' % (d, cand[0])}) + '\n')
                logp.flush()
                print('match (copied)', 'tmp/library/misc/' + v['file'], flush=True)
                break
    # unpacked copies: a text that a group saved by gunzipping a restored hOCR search text (kit-us-1c/lib/bates/bates_v*.txt = the PA-BATES-1869 files)
    import glob, gzip
    want = {e['sha256']: p for p, e in M.items() if e['kind'] in ('harvest', 'derived', 'ledger') and e['sha256'] and p.endswith('.txt') and not os.path.exists(os.path.join(ROOT, p))}
    for gz in sorted(glob.glob(os.path.join(ROOT, 'tmp', 'library', 'rosters', '**', '*.gz'), recursive=True)):
        try:
            b = gzip.open(gz).read()
        except OSError:
            continue
        h = hashlib.sha256(b).hexdigest()
        if h in want:
            dest = os.path.join(ROOT, want[h])
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, 'wb').write(b)
            if os.path.exists(dest + '.mismatch'):
                os.remove(dest + '.mismatch')
            logp.write(json.dumps({'path': want[h], 'status': 'match', 'sha256': h, 'expected_sha256': h, 'ids': M[want[h]]['ids'], 'note': 'gunzipped ' + os.path.relpath(gz, ROOT)}) + '\n')
            logp.flush()
            print('match (unpacked)', want[h], flush=True)
    logp.close()


PAPER_FAMILIES = {'ADAMS-SENTINEL-OTHER': 'adams-sentinel', 'GBG-COMPILER-OTHER': 'gettysburg-compiler', 'GBG-COMPILER-1860-62-PUB': 'gettysburg-compiler', 'ADAMS-SENTINEL-1860-62-PUB': 'adams-sentinel'}


def paper_citations():
    """(family, issue date) pairs that the tracked evidence cites (objects with source/source_id = a family and part = YYYY-MM-DD)"""
    import glob
    cit = {}

    def walk(o):
        if isinstance(o, dict):
            sid = o.get('source') or o.get('source_id')
            if sid in PAPER_FAMILIES and isinstance(o.get('part'), str) and re.fullmatch(r'\d{4}-\d\d-\d\d', o['part']):
                cit.setdefault(sid, set()).add(o['part'])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', '**', '*.json*'), recursive=True)):
        if os.path.getsize(f) > 60e6 or not f.endswith(('.json', '.jsonl')):
            continue
        try:
            if f.endswith('.jsonl'):
                for l in open(f, encoding='utf-8'):
                    if any(x in l for x in PAPER_FAMILIES):
                        try:
                            walk(json.loads(l))
                        except ValueError:
                            pass
            else:
                t = open(f, encoding='utf-8').read()
                if any(x in t for x in PAPER_FAMILIES):
                    walk(json.loads(t))
        except (ValueError, UnicodeDecodeError):
            pass
    return cit


def papers():
    """the weekly-paper families of the town ledger that have no per-issue hash (ADAMS-SENTINEL-OTHER, GBG-COMPILER-OTHER, *-1860-62-PUB). The tracked records do not say which
    111 / 81 / 163 / 156 issues the first acquisition held, and the archive.org holds more issues of those years now; so only the issues that the tracked evidence CITES are
    fetched (<paper>-<date>_djvu.txt into tmp/library/town/<family>/). No hash is recorded for them: the quotes of the town / medical / conflicts evidence are re-located
    in them instead (validate_evidence.py)."""
    os.makedirs(RD, exist_ok=True)
    logp = open(os.path.join(RD, 'results.jsonl'), 'a', encoding='utf-8')
    for fam, parts in sorted(paper_citations().items()):
        prefix = PAPER_FAMILIES[fam]
        for part in sorted(parts):
            ident = '%s-%s' % (prefix, part)
            rel = 'tmp/library/town/%s/%s_djvu.txt' % (fam, ident)
            dest = os.path.join(ROOT, rel)
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            tmpf = dest + '.part%d' % os.getpid()
            st, n, err = get(cors(ident, ident + '_djvu.txt'), tmpf)
            r = {'path': rel, 'url': cors(ident, ident + '_djvu.txt'), 'ids': [fam], 'prio': 3, 'expected_sha256': None, 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
            if err or not n:
                r.update(status='fetch_failed', error=err or 'empty body', http=st)
                if os.path.exists(tmpf):
                    os.remove(tmpf)
            else:
                os.replace(tmpf, dest)
                r.update(status='fetched_unhashed', http=st, bytes=n, sha256=sha256_file(dest))
            logp.write(json.dumps(r) + '\n'); logp.flush()
            print(r['status'], rel, flush=True)
    logp.close()


def summary(M):
    import collections
    c = collections.Counter(e['prio'] for e in M.values())
    print('manifest: %d files; by priority %s; with sha256 %d' % (len(M), dict(sorted(c.items())), sum(1 for e in M.values() if e['sha256'])))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'plan'
    prios = {1, 2, 3, 4}
    if '--prio' in sys.argv:
        prios = {int(x) for x in sys.argv[sys.argv.index('--prio') + 1].split(',')}
    if cmd == 'plan':
        os.makedirs(RD, exist_ok=True)
        M = build()
        json.dump(list(M.values()), open(os.path.join(RD, 'manifest.json'), 'w', encoding='utf-8'), indent=1)
        summary(M)
    elif cmd == 'fetch':
        arg = lambda k: set(sys.argv[sys.argv.index(k) + 1].split(',')) if k in sys.argv else None
        fetch(prios, arg('--only-hosts'), arg('--skip-hosts'))
    elif cmd == 'papers':
        papers()
    elif cmd == 'derive':
        derive()
    elif cmd == 'report':
        report()
    else:
        raise SystemExit(__doc__)
