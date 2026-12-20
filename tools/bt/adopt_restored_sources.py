"""DEC-LIB-ADOPT (2026-12-20): what became of the ledger members that the source library lost with the container, and of every quotation that cited them.

Reads GOVERNANCE/library/restore_2026-12-20b.members.jsonl (written by tools/bt/restore_members_slow.py: the last line of a member wins) and writes, deterministically:

  GOVERNANCE/library/adopted_sources_2026-12-20.json       the members: restored (hash equal), adopted as a NEW dated source <ID>@2026-12-20 (a live page whose hash differs from the ledger's),
                                                           failed / refused / 404 (nothing placed); the old id of an adopted page is 'not held'
  GOVERNANCE/library/adopted_quotations_2026-12-20.jsonl   one line per quotation that a record of the project cites from one of the 58 members (file, line, record, key, quote, stored offset)
                                                           and what became of it: re-found in the held text of the same id (restored member), moved to the new dated id with fresh raw offsets
                                                           (page and heading named), not found in the changed text (it stays visibly unsupported: 'source text changed, quotation no longer found'),
                                                           or its page is not held (HTTP error)

Nothing is re-pointed silently: a quotation is moved only after it re-finds verbatim (the project's own normalised search, tools/bt/tl_cite_text.py) in the new text; the record that cites it is not
edited (correction records and the claim ledger builder read these two files).
Read-only on every consumer file.

    python3 -I tools/bt/adopt_restored_sources.py build
    python3 -I tools/bt/adopt_restored_sources.py ledger      append one row per adopted id to section 10 of GOVERNANCE/conflicts/SOURCES.md (idempotent; no existing row is edited)"""
import glob, hashlib, html as htmlmod, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
LIB = os.path.join(G, 'library')
MEMBERS = os.path.join(LIB, 'restore_2026-12-20b.members.jsonl')
OUT_SRC = os.path.join(LIB, 'adopted_sources_2026-12-20.json')
OUT_Q = os.path.join(LIB, 'adopted_quotations_2026-12-20.jsonl')
LEDGER_MD = os.path.join(G, 'conflicts', 'SOURCES.md')
DATE = '2026-12-20'
sys.path.insert(0, HERE)
import tl_cite_text as T

TIER_NOTE = ('a modern secondary source (a web page of the National Park Service): never "documented" for a fact of 1863 by itself; the tier of every claim that cites it is unchanged '
             'by the adoption (DEC-LIB-ADOPT)')
SCAN = ['GOVERNANCE/timeline_corrections/*.jsonl', 'GOVERNANCE/timeline_decomposition/*.jsonl', 'GOVERNANCE/conflicts/resolutions/C-*.json', 'GOVERNANCE/evidence_corrections/*.jsonl',
        'GOVERNANCE/horde/ws-web/nps/extracts/extracts.jsonl', 'life/evidence/*.jsonl', 'medical/evidence/*.jsonl', 'history/positions/*.jsonl', 'kit/evidence/*.jsonl', 'town/evidence/*.jsonl']


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def members():
    last = {}
    for l in open(MEMBERS, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            last[r['member']] = r
    return last


def ledger_rows():
    sys.path.insert(0, os.path.join(HERE, 'conflicts'))
    import cfl_lib as L
    return {k: v for k, v in L.new_ctx().ledger().items() if k != '__duplicates__'}


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, '/')


def consumers(ids):
    """every (file, line, record id, key, source id, quote, stored offset) in the scanned record files that cites one of `ids`"""
    out = []
    pat = re.compile('|'.join(re.escape(i) for i in sorted(ids, key=len, reverse=True)))

    def walk(o, base, ctx):
        if isinstance(o, dict):
            c2 = dict(ctx)
            for k in ('id', 'xid'):
                if isinstance(o.get(k), str):
                    c2['record'] = o[k]
            if isinstance(o.get('key'), str):
                c2['key'] = o['key']
            sid = o.get('source_id') if isinstance(o.get('source_id'), str) else (o.get('source') if isinstance(o.get('source'), str) else None)
            if sid in ids:
                for qk in ('quote', 'context_quote'):
                    q = o.get(qk)
                    if isinstance(q, str) and q.strip():
                        out.append(dict(base, record=c2.get('record'), key=c2.get('key'), quote_field=qk, source_id=sid, quote=q,
                                        offset=o.get('text_offset') if isinstance(o.get('text_offset'), int) else (o.get('offset') if isinstance(o.get('offset'), int) else None),
                                        offset_end=o.get('text_offset_end') if isinstance(o.get('text_offset_end'), int) else None))
            for v in o.values():
                walk(v, base, c2)
        elif isinstance(o, list):
            for v in o:
                walk(v, base, ctx)
    for g in SCAN:
        for f in sorted(glob.glob(os.path.join(BT, g))):
            if f.endswith('.jsonl'):
                for n, l in enumerate(open(f, encoding='utf-8'), 1):
                    if pat.search(l):
                        walk(json.loads(l), {'file': rel(f), 'line': n}, {})
            else:
                t = open(f, encoding='utf-8').read()
                if pat.search(t):
                    walk(json.loads(t), {'file': rel(f), 'line': 0}, {})
    return out


def pieces(q):
    return [p.strip() for p in re.split(r'\s*(?:\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…)\s*', q) if len(re.sub(r'\W', '', p)) >= 3]


def find_all_ul(path, query):
    """as T.find_all, with the underscore of the italic markup of a Project Gutenberg text left out of the text (the marks are not part of the words); raw offsets"""
    with open(path, 'rb') as f:
        data = f.read().decode('utf-8', 'replace')
    keep = [i for i, ch in enumerate(data) if ch != '_']
    nt, mp = T.view(''.join(data[i] for i in keep))
    q = T._qnorm(query)
    out, at = [], 0
    while q:
        j = nt.find(q, at)
        if j < 0:
            return out
        out.append((keep[mp[j]], keep[mp[j + len(q) - 1]] + 1))
        at = j + 1
    return out


def refind(path, quote, near=None):
    """-> (found, start, end, hits): every piece of the quote, in order, in the file (the project's normalised search; a second try ignores the underscores of italic markup); the cut spans the first piece to the last"""
    ps = pieces(quote)
    if not ps:
        return False, None, None, 0
    for finder in (T.find_all, find_all_ul):
        first = finder(path, ps[0])
        if not first:
            continue
        if near is not None:
            first = sorted(first, key=lambda h: (abs(h[0] - near), h[0]))
        for a, b in first:
            end, ok = b, True
            for p in ps[1:]:
                nxt = [h for h in finder(path, p) if h[0] >= end]
                if not nxt:
                    ok = False
                    break
                end = nxt[0][1]
            if ok:
                return True, a, end, len(first)
    return False, None, None, 0


def headings(html_path):
    raw = open(html_path, 'rb').read().decode('utf-8', 'replace')
    out = []
    for m in re.finditer(r'(?is)<h([1-4])\b[^>]*>(.*?)</h\1>', raw):
        t = re.sub(r'\s+', ' ', htmlmod.unescape(re.sub(r'(?s)<[^>]+>', ' ', m.group(2)))).strip()
        if len(t) >= 3:
            out.append((int(m.group(1)), t))
    return out


def heading_at(text_path, html_path, start):
    best = None
    for lvl, h in headings(html_path):
        for a, b in T.find_all(text_path, h):
            if a <= start and (best is None or a >= best[0]):
                best = (a, lvl, h)
    return {'heading': best[2], 'heading_level': best[1], 'heading_offset': best[0]} if best else {'heading': None}


def build():
    M = members()
    rows = ledger_rows()
    ids = sorted(M)
    adopted, restored, failed = [], [], []
    for sid in ids:
        r = M[sid]
        row = rows[sid]
        o = r['outcome']
        if o == 'adopted':
            adopted.append({
                'id': r['new_id'], 'replaces': sid, 'decision': 'DEC-LIB-ADOPT', 'url': r['url'], 'class': row['class'], 'tier_note': TIER_NOTE, 'title': row['title'],
                'retrieved': r['at'], 'server_date_header': r.get('response_date'), 'cache_age_s': r.get('cache_age'),
                'html_path': r['new_html_path'], 'html_sha256': r['new_html_sha256'], 'html_bytes': r['html_bytes'],
                'text_path': r['new_text_path'], 'text_sha256': r['new_text_sha256'], 'text_bytes': r['new_text_bytes'],
                'replaced': {'id': sid, 'html_sha256': r['recorded_html_sha256'], 'html_bytes': r['recorded_html_bytes'], 'text_path': r['ledger_text'], 'text_sha256': r['ledger_text_sha256'],
                             'status': 'not held'}})
        elif o == 'restored':
            restored.append({'id': sid, 'text_path': r['ledger_text'], 'text_sha256': r['ledger_text_sha256'], 'class': row['class'], 'title': row['title'], 'url': r.get('url'), 'at': r['at'],
                             'basis': r.get('basis') or r.get('note')})
        else:
            failed.append({'id': sid, 'outcome': o, 'http': r.get('http'), 'error': r.get('error'), 'attempts': r.get('attempts'), 'at': r['at'], 'url': r.get('url'),
                           'ledger_text': r['ledger_text'], 'ledger_text_sha256': r['ledger_text_sha256']})
    by_old = {a['replaces']: a for a in adopted}
    heads = {}
    qrows = []
    cache = {}
    for c in consumers(set(ids)):
        sid = c['source_id']
        q = {k: c[k] for k in ('file', 'line', 'record', 'key', 'quote_field', 'source_id')}
        q.update(offset_stored=c['offset'], offset_end_stored=c['offset_end'], quote_sha256=hashlib.sha256(c['quote'].encode('utf-8')).hexdigest(), quote_start=c['quote'][:90])
        if sid in by_old:
            a = by_old[sid]
            tp = os.path.join(ROOT, a['text_path'])
            ck = (sid, c['quote'])
            if ck not in cache:
                cache[ck] = refind(tp, c['quote'], c['offset'])
            ok, s, e, hits = cache[ck]
            if ok:
                hd = heading_at(tp, os.path.join(ROOT, a['html_path']), s)
                q.update(outcome='moved', new_source_id=a['id'], new_source_file=a['text_path'], new_file_sha256=a['text_sha256'], new_offset=s, new_offset_end=e, hits=hits,
                         page='=== PAGE 1 === (a single web page; no printed page)', **hd, refound='verbatim in the text of %s (normalised search of tools/bt/tl_cite_text.py)' % a['id'])
            else:
                q.update(outcome='source_text_changed_quotation_no_longer_found', new_source_id=a['id'],
                         note='source text changed, quotation no longer found: the page as served on %s (%s) does not contain it; the element or claim that cites it stays unsupported' % (DATE, a['id']))
        elif any(f['id'] == sid for f in failed):
            f = next(f for f in failed if f['id'] == sid)
            q.update(outcome='page_not_held', note='the page was not obtained on %s (%s%s): the quotation is not re-read' % (DATE, f['outcome'], (' HTTP %s' % f['http']) if f.get('http') else ''))
        elif any(r_['id'] == sid for r_ in restored):
            rr = next(r_ for r_ in restored if r_['id'] == sid)
            tp = os.path.join(ROOT, rr['text_path'])
            if sha_file(tp) != rr['text_sha256']:
                q.update(outcome='error', note='restored file hash differs')
            else:
                ok, s, e, hits = refind(tp, c['quote'], c['offset'])
                at = ok and c['offset'] is not None and abs(s - c['offset']) <= max(5, len(c['quote']))
                q.update(outcome='re-found_in_restored_text' if ok else 'not_found_in_restored_text', new_offset=s, new_offset_end=e, hits=hits, at_stored_offset=bool(at) if c['offset'] is not None else None)
        else:
            q.update(outcome='not_attempted')
        qrows.append(q)
    qrows.sort(key=lambda q: (q['file'], q['line'], q['record'] or '', q['key'] or '', q['quote_field']))
    counts = {}
    for q in qrows:
        counts[q['outcome']] = counts.get(q['outcome'], 0) + 1
    src = {'record': 'adopted_sources_2026-12-20', 'date': DATE, 'decision': 'DEC-LIB-ADOPT (GOVERNANCE/decision_log.md): a delegated decision under DEC-DELEG-K, reversible; not an owner decision',
           'rule': ['a live page whose hash differs from the ledger is adopted as a NEW dated source with its own id <ID>@2026-12-20; the tier of the source class and of every claim citing it is unchanged',
                    'the retrieval date and both hashes are recorded; the old id stays in the ledger marked NOT HELD',
                    'a quotation moves to the new id only after it re-finds verbatim in the new text (fresh raw offsets, page and heading named); otherwise the element or claim is recorded as "source text changed, quotation no longer found" and stays visibly unsupported',
                    'nothing is re-pointed silently: the records that cite the old id are not edited; correction records and the claim ledger builder read adopted_quotations_2026-12-20.jsonl'],
           'built_by': 'tools/bt/adopt_restored_sources.py', 'members': len(ids),
           'summary': {'restored': len(restored), 'adopted': len(adopted), 'failed_or_refused': len(failed), 'quotations_by_outcome': counts},
           'adopted': adopted, 'restored': restored, 'failed': failed}
    att = {}
    ap = os.path.join(LIB, 'restore_2026-12-20b.attempts.jsonl')
    for l in open(ap, encoding='utf-8'):
        a_ = json.loads(l)
        k = str(a_.get('http')) if a_.get('http') else ('timeout' if 'timeout' in (a_.get('error') or '') else ('refused-by-run' if a_.get('result') else 'other'))
        att[k] = att.get(k, 0) + 1
    src['requests_by_answer'] = dict(sorted(att.items()))
    src['requests_note'] = 'one request at a time, 30 s timeout, 3 tries per URL, 2 s between requests to a host; no host answered HTTP 403 (no host was stopped); the attempts are in restore_2026-12-20b.attempts.jsonl'
    src['owner_actions'] = [
        'the %d members in `failed` (HTTP 500 / 504 or no answer within 30 s from www.nps.gov, three tries each): rerun `python3 -I tools/bt/restore_members_slow.py run --retry-failed` (add --timeout N only by a decision of the owner or the lead: the 30 s cap did not suffice for the pages that need 30 to 160 s); until then the elements and claims that cite them stay unsupported (page_not_held in adopted_quotations_2026-12-20.jsonl)' % len(failed),
        'the HABS record page https://www.loc.gov/item/pa0007/ answers a Cloudflare challenge (HTTP 403): an owner action, unchanged (see restore_2026-12-20.json)',
        'the NPS article restoring-a-gateway-to-gettysburg (T1-188, T2-018): see restore_2026-12-20b.gateway.jsonl for the last answer']
    with open(OUT_SRC, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(src, f, indent=1, ensure_ascii=False)
        f.write('\n')
    with open(OUT_Q, 'w', encoding='utf-8', newline='\n') as f:
        for q in qrows:
            f.write(json.dumps(q, ensure_ascii=False, sort_keys=True) + '\n')
    print(json.dumps(src['summary'], indent=1))


def ledger():
    """one complete row per adopted id appended under the marker of section 10 of the conflicts ledger (append-only: the old rows are never edited; the 'not held' state of an old id is read
    from adopted_sources_2026-12-20.json by the ledger check, and each new row says in its notes which id it replaces)"""
    src = json.load(open(OUT_SRC, encoding='utf-8'))
    lines = open(LEDGER_MD, encoding='utf-8').read().split('\n')
    have = {ln.split('|')[1].strip() for ln in lines if ln.startswith('|') and ln.count('|') > 10}
    old = {}
    for ln in lines:
        if ln.startswith('|') and ln.count('|') > 10:
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            old.setdefault(cells[0], cells)
    add = []
    for a in src['adopted']:
        if a['id'] in have:
            continue
        new = list(old[a['replaces']])
        new[0] = a['id']
        new[4] = 'web page as served %s (a new dated version of %s)' % (src['date'], a['replaces'])
        new[5] = a['text_path']
        new[6] = a['text_sha256']
        new[-1] = ('adopted %s (DEC-LIB-ADOPT) from %s: the live page answered HTTP 200 with other bytes than the copy of %s (html sha256 %s... against %s...; the copy of %s is NOT HELD); '
                   'text derived by the tracked html_text function of the acquisition; %s; adopted_sources_2026-12-20.json' % (src['date'], a['url'], a['replaces'], a['html_sha256'][:12], a['replaced']['html_sha256'][:12], a['replaces'], TIER_NOTE))
        add.append('| ' + ' | '.join(c.replace('|', '/') for c in new) + ' |')
    if add:
        with open(LEDGER_MD, 'a', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(add) + '\n')
    print('added %d rows' % len(add))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'build':
        build()
    elif cmd == 'ledger':
        ledger()
    else:
        raise SystemExit(__doc__)
