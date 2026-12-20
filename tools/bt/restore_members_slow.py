"""Restore the ledger members that tools/bt/restore_library.py could not rebuild after the container replacement of 2026-12-20 (the www.nps.gov pages, three NPS files, two Gutenberg texts).

One request at a time, 30 s timeout, 3 tries per URL (pauses of 5 s and 15 s), at least 2 s between two requests to one host, a generic User-Agent, no credentials.
A host that answers HTTP 403 three times in a row is left alone for the rest of the run (recorded). A 403, a challenge page or a 404 is final for that URL: nothing else is tried
(no other host, no header tricks); the exact answer (status, headers, first bytes of the body, the [agent-proxy] text of a proxy refusal) goes to the attempts log.
Nothing is invented: every target comes from a tracked record (the ledger row of GOVERNANCE/conflicts/SOURCES.md, library/acquired_3.json, ws-web/retry/fetches.jsonl, the ledger row's
own 'fetched from' URL); the sha256 of the answer decides.

  restored        the bytes (html / pdf / text) have the recorded hash and the text derived from them has the recorded text hash: the file is put under its recorded name
  adopted         the page answers 200 with other bytes (a live web page): kept under a NEW dated id  <ID>@2026-12-20  (decision DEC-LIB-ADOPT); the old id is 'not held'
  refused / 404 / failed   recorded exactly, nothing placed

    python3 -I tools/bt/restore_members_slow.py run [--only ID,ID] [--limit N]      appends to GOVERNANCE/library/restore_2026-12-20b.attempts.jsonl and writes
                                                                                      GOVERNANCE/library/restore_2026-12-20b.members.jsonl (one line per member, last wins)
    python3 -I tools/bt/restore_members_slow.py run --retry-failed [--timeout N]     members whose last outcome is failed / refused / 404 again (N seconds replaces the 30 s cap: a deliberate choice of the owner or the lead)
    python3 -I tools/bt/restore_members_slow.py status                               prints the last outcome of every member
"""
import hashlib, html, importlib.util, json, os, re, shutil, socket, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
LIB = os.path.join(G, 'library')
ATTEMPTS = os.path.join(LIB, 'restore_2026-12-20b.attempts.jsonl')
MEMBERS = os.path.join(LIB, 'restore_2026-12-20b.members.jsonl')
DATE = '2026-12-20'
UA = 'research-fetch/1.0 (educational; one request at a time)'
TIMEOUT, TRIES, PAUSES, HOST_GAP = 30, 3, (5, 15), 2.0
LAST = {}
CONSEC403 = {}
HOST_STOPPED = {}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def log(path, rec):
    with open(path, 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')


def load(path):
    out = []
    if os.path.exists(path):
        for l in open(path, encoding='utf-8'):
            if l.strip():
                out.append(json.loads(l))
    return out


def modload(name, rel):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def get(url, member, purpose, tries=None):
    """One URL: up to 3 tries of 30 s (`tries` replaces the 3). Returns {'status', 'body', 'attempts'}; every try is appended to the attempts log."""
    host = urllib.parse.urlparse(url).netloc
    if HOST_STOPPED.get(host):
        rec = {'member': member, 'url': url, 'at': now(), 'purpose': purpose, 'result': 'not requested: host %s answered HTTP 403 three times in a row earlier in this run' % host}
        log(ATTEMPTS, rec)
        return {'status': None, 'body': None, 'error': rec['result'], 'attempts': 0, 'final': True}
    last = None
    tries = tries or TRIES
    for k in range(tries):
        gap = HOST_GAP - (time.time() - LAST.get(host, 0))
        if gap > 0:
            time.sleep(gap)
        t0 = time.time()
        rec = {'member': member, 'url': url, 'at': now(), 'try': k + 1, 'timeout_s': TIMEOUT, 'purpose': purpose}
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                body = r.read()
                rec.update(http=r.status, bytes=len(body), sha256=sha(body), headers={h: r.headers.get(h) for h in ('content-type', 'content-length', 'date', 'last-modified', 'etag', 'age', 'x-cache', 'server') if r.headers.get(h)})
                rec['seconds'] = round(time.time() - t0, 2)
                LAST[host] = time.time()
                CONSEC403[host] = 0
                log(ATTEMPTS, rec)
                return {'status': r.status, 'body': body, 'attempts': k + 1, 'headers': rec['headers'], 'seconds': rec['seconds']}
        except urllib.error.HTTPError as e:
            body = e.read() if hasattr(e, 'read') else b''
            rec.update(http=e.code, bytes=len(body), sha256=sha(body), body_start=body[:240].decode('utf-8', 'replace'),
                       headers={h: e.headers.get(h) for h in ('content-type', 'content-length', 'date', 'server', 'cf-mitigated') if e.headers.get(h)})
            rec['seconds'] = round(time.time() - t0, 2)
            LAST[host] = time.time()
            log(ATTEMPTS, rec)
            last = {'status': e.code, 'body': body, 'attempts': k + 1, 'headers': rec['headers'], 'error': 'HTTP %d %s' % (e.code, e.reason)}
            if e.code == 403:
                CONSEC403[host] = CONSEC403.get(host, 0) + 1
                if CONSEC403[host] >= 3:
                    HOST_STOPPED[host] = True
                    log(ATTEMPTS, {'member': member, 'url': url, 'at': now(), 'result': 'host %s stopped for the rest of the run: HTTP 403 three times in a row' % host})
                last['final'] = True
                return last
            if e.code in (401, 404, 410, 451):
                CONSEC403[host] = 0
                last['final'] = True
                return last
        except (socket.timeout, TimeoutError) as e:
            rec.update(error='timeout after %d s (%s)' % (TIMEOUT, e), seconds=round(time.time() - t0, 2))
            LAST[host] = time.time()
            log(ATTEMPTS, rec)
            last = {'status': None, 'body': None, 'attempts': k + 1, 'error': rec['error']}
        except Exception as e:
            msg = '%s: %s' % (type(e).__name__, e)
            rec.update(error=msg, seconds=round(time.time() - t0, 2))
            LAST[host] = time.time()
            log(ATTEMPTS, rec)
            last = {'status': None, 'body': None, 'attempts': k + 1, 'error': msg}
            if 'Tunnel connection failed: 403' in msg or 'refused by the egress proxy' in msg:
                last['proxy_refusal'] = True
                last['final'] = True
                return last
        if k < tries - 1:
            time.sleep(PAUSES[k])
    return last


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


def members():
    """the 58 ledger members that restore_2026-12-20.json lists as missing (other_missing_members.ids) with what the tracked records say about each"""
    miss = json.load(open(os.path.join(LIB, 'restore_2026-12-20.json'), encoding='utf-8'))['other_missing_members']['ids']
    a3 = {x['id']: x for x in json.load(open(os.path.join(LIB, 'acquired_3.json'), encoding='utf-8'))['items']}
    sys.path.insert(0, os.path.join(HERE, 'conflicts'))
    import cfl_lib as L
    led = {k: v for k, v in L.new_ctx().ledger().items() if k != '__duplicates__'}
    out = []
    for sid in miss:
        row = led[sid]
        m = {'id': sid, 'ledger_text': row['text'], 'ledger_text_sha256': row['sha256'], 'ledger_url': row.get('url')}
        if sid in a3:
            it = a3[sid]
            d, name = os.path.split(it['local_path'])
            m.update(kind='nps_page', url=it['url'], html_path=os.path.join(d, sid + '.html'), html_sha256=it['sha256'], html_bytes=it['bytes'], derive='acquire_html_text')
        elif sid == 'NPS-CONFEDERATE-COMMANDERS':
            m.update(kind='nps_page', url='https://www.nps.gov/articles/000/confederates-gettysburg.htm', html_path='tmp/library/web/retry/F-161/confederates-gettysburg.html',
                     html_sha256='368ec454c33eef050531ea797a630345b1d45b5ab3324b5e421f3fac073e28c2', html_bytes=40571, derive='rlib_html_text',
                     basis='ws-web/retry/fetches.jsonl F-161 (fetched 2026-11-13T21:58:10Z)')
        elif sid in ('FREMANTLE-1863-GUT-C007', 'DICKERT-1899-GUT-C007'):
            ident = {'FREMANTLE-1863-GUT-C007': ('threemonthsinthe20928gut', '20928'), 'DICKERT-1899-GUT-C007': ('historyofkershaw13124gut', '13124')}[sid]
            m.update(kind='gutenberg', url='https://archive.org/cors/%s/%s.txt' % ident, gutenberg_ebook=ident[1], derive='none',
                     basis='the ledger row notes: fetched 2026-11-24 from https://archive.org/cors/%s/%s.txt for C-007' % ident)
        elif sid == 'NPS-SEM16-HARMAN-C042':
            m.update(kind='pdf_text', url=row['url'], pdf_path='tmp/library/conflicts/C-042/seminar16-essay6.pdf', derive='pdftotext_layout', basis='ledger row: text by pdftotext -layout')
        elif sid == 'NPS-SEM10-ATKINSON-C044':
            m.update(kind='pdf_text', url='https://www.npshistory.com/series/symposia/gettysburg_seminars/13/essay5.pdf', pdf_path='tmp/library/medical/NPS-SEM13-ESSAY5/essay5.original.pdf',
                     pdf_sha256='4bf15b1711cd767e68f72383ffb53b5a5b464b1486cb55f34c4f8f9e9715a5ec', derive='pdftotext_pages', basis='medical/SOURCES.md rows NPS-SEM13-ESSAY5 and NPS-SEM13-ESSAY5-PDF')
        else:
            m.update(kind='unknown')
        out.append(m)
    return out


def derive_text(m, raw_path, out_path):
    d = m['derive']
    if d == 'acquire_html_text':
        A = modload('nps_acquire', 'docs/battle-theatre/GOVERNANCE/horde/ws-web/nps/scripts/acquire.py')
        A.html_text(raw_path, out_path)
    elif d == 'rlib_html_text':
        R = modload('rlib', 'docs/battle-theatre/GOVERNANCE/horde/ws-web/retry/scripts/rlib.py')
        write(out_path, R.html_text(open(raw_path, 'rb').read()).encode('utf-8'))
    elif d == 'pdftotext_layout':
        t = subprocess.run(['pdftotext', '-layout', raw_path, '-'], capture_output=True, check=True).stdout
        write(out_path, t)
    elif d == 'pdftotext_pages':
        npg = int(subprocess.run(['pdfinfo', raw_path], capture_output=True, text=True, check=True).stdout.split('Pages:')[1].split()[0])
        parts = []
        for pg in range(1, npg + 1):
            t = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), raw_path, '-'], capture_output=True, text=True, check=True).stdout
            parts.append('=== PAGE %d ===\n%s' % (pg, t))                  # the form feed pdftotext prints after a page stays; pages joined by one newline (reproduces the recorded hash of NPS-SEM13-ESSAY5)
        write(out_path, '\n'.join(parts).encode('utf-8'))
    else:
        raise ValueError(d)


def process(m):
    sid = m['id']
    r = {'member': sid, 'at': now(), 'ledger_text': m['ledger_text'], 'ledger_text_sha256': m['ledger_text_sha256'], 'url': m.get('url'), 'kind': m['kind']}
    if m['kind'] == 'nps_page':
        dest_html, dest_txt = os.path.join(ROOT, m['html_path']), os.path.join(ROOT, m['ledger_text'])
        if os.path.exists(dest_txt) and sha_file(dest_txt) == m['ledger_text_sha256']:
            r.update(outcome='restored', note='already on disk with the recorded hash')
            return r
        a = get(m['url'], sid, 'page')
        r.update(http=a.get('status'), attempts=a.get('attempts'), error=a.get('error'), headers=a.get('headers'))
        if a.get('body') is None or a['status'] != 200:
            r['outcome'] = {404: '404', 403: 'refused'}.get(a.get('status'), 'refused' if a.get('proxy_refusal') else 'failed')
            if a.get('body') is not None:
                r.update(response_bytes=len(a['body']), response_sha256=sha(a['body']), response_body_start=a['body'][:240].decode('utf-8', 'replace'))
            return r
        body = a['body']
        h = sha(body)
        r.update(html_bytes=len(body), html_sha256=h, recorded_html_sha256=m['html_sha256'], recorded_html_bytes=m['html_bytes'])
        if h == m['html_sha256']:
            write(dest_html, body)
            derive_text(m, dest_html, dest_txt)
            th = sha_file(dest_txt)
            r['text_sha256'] = th
            if th == m['ledger_text_sha256']:
                r['outcome'] = 'restored'
            else:
                shutil.move(dest_txt, dest_txt + '.mismatch')
                r['outcome'] = 'html_restored_text_not_reproduced'
            return r
        # a live page with other bytes: adopt as a new dated source (DEC-LIB-ADOPT); the old id is 'not held'
        nid = '%s@%s' % (sid, DATE)
        d, name = os.path.split(m['html_path'])
        base = os.path.splitext(name)[0]
        if sid == 'NPS-CONFEDERATE-COMMANDERS':
            nd = d.replace('F-161', 'F-161@' + DATE)
            nh, nt = os.path.join(nd, 'confederates-gettysburg.html'), os.path.join(nd, 'confederates-gettysburg.html.txt')
        else:
            nd = os.path.join(os.path.dirname(d), nid)
            nh, nt = os.path.join(nd, nid + '.html'), os.path.join(nd, nid + '.txt')
        write(os.path.join(ROOT, nh), body)
        derive_text(m, os.path.join(ROOT, nh), os.path.join(ROOT, nt))
        r.update(outcome='adopted', new_id=nid, new_html_path=nh, new_text_path=nt, new_html_sha256=h, new_text_sha256=sha_file(os.path.join(ROOT, nt)),
                 new_text_bytes=os.path.getsize(os.path.join(ROOT, nt)), response_date=(a.get('headers') or {}).get('date'), cache_age=(a.get('headers') or {}).get('age'))
        return r
    if m['kind'] == 'gutenberg':
        dest = os.path.join(ROOT, m['ledger_text'])
        if os.path.exists(dest) and sha_file(dest) == m['ledger_text_sha256']:
            r.update(outcome='restored', note='already on disk')
            return r
        a = get(m['url'], sid, 'text at the address in the ledger row notes')
        r.update(http=a.get('status'), attempts=a.get('attempts'), error=a.get('error'), basis=m.get('basis'))
        if a.get('status') == 200:
            h = sha(a['body'])
            r.update(bytes=len(a['body']), sha256=h)
            if h == m['ledger_text_sha256']:
                write(dest, a['body'])
                r['outcome'] = 'restored'
            else:
                write(dest + '.mismatch', a['body'])
                r['outcome'] = 'hash_differs'
        else:
            r['outcome'] = '404' if a.get('status') == 404 else ('refused' if a.get('status') == 403 else 'failed')
        return r
    if m['kind'] == 'pdf_text':
        dest = os.path.join(ROOT, m['ledger_text'])
        if os.path.exists(dest) and sha_file(dest) == m['ledger_text_sha256']:
            r.update(outcome='restored', note='already on disk')
            return r
        pdf = os.path.join(ROOT, m['pdf_path'])
        if m.get('pdf_sha256') and not os.path.exists(pdf):
            held = pdf.replace('.original.pdf', '.pdf.mismatch')                  # restore_library.py fetched the original PDF once into the path of the text file
            if os.path.exists(held) and sha_file(held) == m['pdf_sha256']:
                shutil.copyfile(held, pdf)
                r['pdf_source'] = 'copied from %s (sha256 equal to the recorded hash of the original PDF; fetched by tools/bt/restore_library.py on 2026-12-20)' % os.path.relpath(held, ROOT)
        if not os.path.exists(pdf):
            a = get(m['url'], sid, 'pdf')
            r.update(http=a.get('status'), attempts=a.get('attempts'), error=a.get('error'), headers=a.get('headers'))
            if a.get('status') != 200:
                r['outcome'] = '404' if a.get('status') == 404 else ('refused' if a.get('status') == 403 else 'failed')
                if a.get('body') is not None:
                    r.update(response_bytes=len(a['body']), response_sha256=sha(a['body']), response_body_start=a['body'][:240].decode('utf-8', 'replace'))
                return r
            r.update(pdf_bytes=len(a['body']), pdf_sha256=sha(a['body']))
            if m.get('pdf_sha256') and sha(a['body']) != m['pdf_sha256']:
                write(pdf + '.mismatch', a['body'])
                r['outcome'] = 'pdf_hash_differs'
                return r
            write(pdf, a['body'])
        r['pdf_sha256'] = sha_file(pdf)
        out = dest if m['ledger_text'].endswith('.txt') else dest + '.derive'
        tmp = (dest if not m['ledger_text'].endswith('.pdf') else dest) + '.derive'
        derive_text(m, pdf, tmp)
        th = sha_file(tmp)
        r['text_sha256'] = th
        if th == m['ledger_text_sha256']:
            os.replace(tmp, dest)
            r['outcome'] = 'restored'
        else:
            os.replace(tmp, dest + '.mismatch')
            r['outcome'] = 'pdf_restored_text_not_reproduced'
        return r
    r['outcome'] = 'failed'
    r['error'] = 'no recipe'
    return r


GATEWAY = {'id': 'NPS-ART-GATEWAY', 'url': 'https://www.nps.gov/articles/000/restoring-a-gateway-to-gettysburg.htm', 'html_sha256': '55bb9a181f5f4d106f1a5568fad6ca28892da3b8e01cfa97b95f108475d97b88',
           'text_path': 'tmp/tl-04/acq/NPS-ART-GATEWAY/NPS-ART-GATEWAY.txt', 'text_sha256': '871ebf2f2e9ec5d14778cb644412298018aca9dfdc1f60c9583977caa4965d6b',
           'basis': 'GOVERNANCE/horde/tl-04/sources_tl04.json item NPS-ART-GATEWAY (acquired 2026-11-13)'}


def gateway():
    """the NPS article Restoring a Gateway to Gettysburg (T1-188, T2-018): ONE request (it answered HTTP 500 five times earlier on 2026-12-20); the answer goes to restore_2026-12-20b.gateway.jsonl.
    A 200 with the recorded html hash is kept as <dir>/NPS-ART-GATEWAY.html; a 200 with other bytes as <dir>/NPS-ART-GATEWAY@2026-12-20.html (a new dated copy, never placed under the recorded name)."""
    g = GATEWAY
    a = get(g['url'], g['id'], 'page (the one retry at the end)', tries=1)
    r = {'member': g['id'], 'at': now(), 'url': g['url'], 'http': a.get('status'), 'error': a.get('error'), 'headers': a.get('headers'), 'recorded_html_sha256': g['html_sha256'], 'basis': g['basis']}
    if a.get('status') == 200:
        h = sha(a['body'])
        r.update(html_bytes=len(a['body']), html_sha256=h)
        d = os.path.dirname(os.path.join(ROOT, g['text_path']))
        if h == g['html_sha256']:
            write(os.path.join(d, 'NPS-ART-GATEWAY.html'), a['body'])
            r['outcome'] = 'html_restored_text_derivation_not_tried'
        else:
            write(os.path.join(d, 'NPS-ART-GATEWAY@%s.html' % DATE), a['body'])
            r['outcome'] = 'answers_200_with_other_bytes'
    else:
        if a.get('body') is not None:
            r.update(response_bytes=len(a['body']), response_sha256=sha(a['body']), response_body_start=a['body'][:200].decode('utf-8', 'replace'))
        r['outcome'] = '404' if a.get('status') == 404 else ('refused' if a.get('status') == 403 else 'failed')
    log(os.path.join(LIB, 'restore_2026-12-20b.gateway.jsonl'), r)
    print(r['outcome'], r.get('http'), r.get('error') or '')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'status':
        last = {}
        for r in load(MEMBERS):
            last[r['member']] = r
        for k, r in last.items():
            print(r['outcome'], k, r.get('http') or '', r.get('error') or '')
        return
    if cmd == 'gateway':
        gateway()
        return
    if cmd != 'run':
        raise SystemExit(__doc__)
    global TIMEOUT
    if '--timeout' in sys.argv:
        TIMEOUT = int(sys.argv[sys.argv.index('--timeout') + 1])
    only = set(sys.argv[sys.argv.index('--only') + 1].split(',')) if '--only' in sys.argv else None
    limit = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
    lastout = {}
    for r in load(MEMBERS):
        lastout[r['member']] = r['outcome']
    done = {k for k, v in lastout.items() if not ('--retry-failed' in sys.argv and v in ('failed', 'refused', '404'))}
    n = 0
    for m in members():
        if only and m['id'] not in only:
            continue
        if not only and m['id'] in done:
            continue
        if limit is not None and n >= limit:
            break
        n += 1
        try:
            r = process(m)
        except Exception as ex:                                         # recorded, never silently skipped
            r = {'member': m['id'], 'at': now(), 'outcome': 'failed', 'error': 'script error %s: %s' % (type(ex).__name__, ex)}
        log(MEMBERS, r)
        print('%s %s %s' % (r['outcome'], m['id'], r.get('error') or ''), flush=True)


if __name__ == '__main__':
    main()
