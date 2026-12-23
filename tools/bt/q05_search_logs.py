"""Writes the dated search logs (GATE-SPEC 1.4, register/search_logs/<id>.json) of the Q05 register entries EG-0933..EG-0940, EG-0949 and EG-ANIM-07 from REAL searches of the held texts (Cinema Round 16, R16-1).

    python3 -I tools/bt/q05_search_logs.py review [EG-id ...]     run the searches and print every hit (to be READ before a reading is written into q05_search_logs_data.py)
    python3 -I tools/bt/q05_search_logs.py write  [EG-id ...]     run the searches, verify every quoted passage verbatim against the text, write register/search_logs/<id>.json
    python3 -I tools/bt/q05_search_logs.py check                  exit 1 when a committed log differs from what the searches and readings give now

A row records a search that was made: the tool makes it (case-insensitive regular expression over the whitespace-normalised OCR text of the source: end-of-line hyphenation joined, running heads of
the OR text and the state volumes blanked as in or27_find.py / statevol_find.py) and counts the hits. The READING of the hits (result found or negative, the sentence of the note, the quoted passages) is
written by hand in tools/bt/q05_search_logs_data.py after the hits were read; every quoted passage is checked here to occur verbatim (OCR errors kept) in the text and gets the citation the text gives
(record and printed page for the Official Records, section and printed page for the state volumes, character offset in the normalised text for the plain files). A passage that does not occur verbatim
stops the run. A source held only as a scan that the tools cannot read is a row with result `unreachable` and the words "not read". Nothing is closed by a log: a passage that fills a gap is said so in the
note and goes to a proposal under register/proposed/ (the entry's tier and status are the coordinator's call)."""
import hashlib, json, os, re, sys, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
LOGS = os.path.join(BT, 'GOVERNANCE', 'register', 'search_logs')
DATE = '2026-12-23'
FLAGS = re.I

_OR = {}
_SV = {}
_PL = {}


def _or():
    import or27_find as F
    return F


def _svmod():
    import statevol_find as SF
    return SF


def plain_text(path):
    if path not in _PL:
        raw = open(os.path.join(ROOT, path), 'rb').read()
        t = re.sub(r'\s+', ' ', raw.decode('utf-8', 'replace'))
        t = re.sub(r'(\w)- (\w)', r'\1\2', t)
        _PL[path] = (t, hashlib.sha256(raw).hexdigest()[:12])
    return _PL[path]


def or_hits(parts, pat, recs=None, ctx=150, flags=FLAGS):
    F = _or()
    hs = F.search(pat, parts=tuple(parts), ctx=ctx, flags=flags, max_hits=5000)
    if recs:
        hs = [h for h in hs if h['record'] and any(h['record'] == r for r in recs)]
    out = []
    for h in hs:
        a, b = h['context_match_at']
        out.append({'cite': h['cite'], 'record': h['record'], 'page': h['page'], 'match': h['context'][a:b], 'ctx': h['context'], 'a': a, 'b': b})
    return out


def sv_hits(vols, pat, only=None, ctx=150, flags=FLAGS):
    SF = _svmod()
    rx = re.compile(pat, flags)
    out = []
    for key in vols:
        V = SF.Vol(key, SF.index())
        for m in rx.finditer(V.ntext):
            o = V.orig(m.start())
            sec, page, interp, cite = V.cite(o)
            if only and not re.search(only, cite, re.I):
                continue
            a, b = max(0, m.start() - ctx), min(len(V.ntext), m.end() + ctx)
            out.append({'cite': '%s [%s]' % (cite, key), 'record': sec['id'] if sec else None, 'page': page, 'match': m.group(0), 'ctx': V.ntext[a:b], 'a': m.start() - a, 'b': m.end() - a})
    return out


def pl_hits(paths, pat, ctx=150, flags=FLAGS):
    out = []
    rx = re.compile(pat, flags)
    for p in paths:
        t, sha = plain_text(p)
        for m in rx.finditer(t):
            a, b = max(0, m.start() - ctx), min(len(t), m.end() + ctx)
            out.append({'cite': '%s offset %d (sha256 %s)' % (p, m.start(), sha), 'record': os.path.basename(p), 'page': None, 'match': m.group(0), 'ctx': t[a:b], 'a': m.start() - a, 'b': m.end() - a})
    return out


def run_search(s):
    kind = s['kind']
    if kind == 'or':
        return or_hits(s['parts'], s['pat'], s.get('recs'))
    if kind == 'sv':
        return sv_hits(s['vols'], s['pat'], s.get('only'))
    if kind == 'pl':
        paths = []
        for g in s['paths']:
            paths += sorted(glob.glob(os.path.join(ROOT, g)))
        paths = [os.path.relpath(p, ROOT) for p in paths]
        return pl_hits(paths, s['pat'])
    raise ValueError(kind)


def verify_quote(s, q):
    """Return the citation of the (first) verbatim occurrence of q in the source of search s, or raise."""
    kind = s['kind']
    qn = re.sub(r'\s+', ' ', q).strip()
    if kind == 'or':
        F = _or()
        hits = F.verify(qn, parts=tuple(s['parts']))
        if hits:
            return hits[0]['cite'].replace('OR Ser.I vol.27 ', 'OR27 ')
    elif kind == 'sv':
        SF = _svmod()
        for key in s['vols']:
            V = SF.Vol(key, SF.index())
            fq = SF.fold(qn)
            p = V.ntext.find(fq)
            if p >= 0:
                sec, page, interp, cite = V.cite(V.orig(p))
                return '%s [%s]' % (cite, key)
    elif kind == 'pl':
        for g in s['paths']:
            for p in sorted(glob.glob(os.path.join(ROOT, g))):
                rel = os.path.relpath(p, ROOT)
                t, sha = plain_text(rel)
                i = t.find(qn)
                if i >= 0:
                    return '%s offset %d (sha256 %s)' % (rel, i, sha)
    raise SystemExit('QUOTE NOT VERBATIM in the source of search %r: %r' % (s.get('id'), qn))


def locator(s):
    k = s['kind']
    if k == 'or':
        names = {1: 'tmp/library/or27/cu31924077699761_djvu.txt', 2: 'tmp/library/or27/cu31924077728255_djvu.txt', 3: 'tmp/library/or27/cu31924077700262_djvu.txt'}
        src = 'OR Ser.I vol.27 ' + ', '.join('pt.%d (%s)' % (p, names[p]) for p in s['parts'])
        if s.get('recs'):
            src += ', limited to record(s) ' + ', '.join(s['recs'])
        how = 'tools/bt/or27_find.py search (normalised view, running heads removed, page recovered)'
    elif k == 'sv':
        src = ', '.join(s['vols']) + ' (tools/bt/statevol_index.py volumes under tmp/library/misc)'
        if s.get('only'):
            src += ', limited to sections whose citation matches /%s/' % s['only']
        how = 'tools/bt/statevol_find.py search (normalised view)'
    else:
        src = ', '.join(s['paths'])
        how = 'whitespace-normalised, hyphenation-joined plain-text search'
    return '%s; %s; case-insensitive regex /%s/' % (src, how, s['pat'].replace('\n', ' '))


def build_rows(eid, specs):
    rows = []
    for s in specs:
        if s['kind'] == 'scan':
            rows.append({'source_id': s['source_id'], 'locator': s['locator'], 'date_searched': DATE, 'result': 'unreachable', 'note': s['note']})
            continue
        hs = run_search(s)
        n = len(hs)
        found = s['found']
        parts = ['%d hit(s)%s.' % (n, (' in %d record(s)/section(s)' % len({h['record'] for h in hs})) if n else '')]
        if s.get('read'):
            parts.append(s['read'])
        quotes = s.get('quotes') or []
        if quotes:
            qs = []
            for q in quotes:
                cite = verify_quote(s, q)
                qs.append('[%s] "%s"' % (cite, re.sub(r'\s+', ' ', q).strip()))
            parts.append('Quoted verbatim (checked against the text, OCR errors kept): ' + '; '.join(qs) + '.')
        if found and not quotes:
            raise SystemExit('a found row needs at least one verified quote: %r' % s.get('id'))
        rows.append({'source_id': s['source_id'], 'locator': locator(s), 'date_searched': DATE, 'result': 'found' if found else 'negative', 'note': ' '.join(parts)})
        if n == 0 and found:
            raise SystemExit('found but no hit: %r' % s.get('id'))
    return rows


def review(eid, specs, width=210):
    print('=' * 8, eid)
    for s in specs:
        if s['kind'] == 'scan':
            print('--- SCAN', s['source_id'])
            continue
        hs = run_search(s)
        print('--- %s | %s | %d hits' % (s.get('id'), s['source_id'], len(hs)))
        for h in hs[: s.get('show', 12)]:
            a, b = h['a'], h['b']
            c = h['ctx']
            print('   [%s | p.%s] ...%s<<%s>>%s...' % (h['record'], h['page'], c[max(0, a - width // 2):a], c[a:b], c[b:b + width // 2]))


def main(argv):
    from q05_search_logs_data import SPECS
    mode = argv[1] if len(argv) > 1 else 'review'
    ids = argv[2:] or sorted(SPECS)
    bad = 0
    for eid in ids:
        if mode == 'review':
            review(eid, SPECS[eid])
            continue
        rows = build_rows(eid, SPECS[eid])
        fn = os.path.join(LOGS, eid + '.json')
        txt = json.dumps(rows, indent=1, ensure_ascii=False) + '\n'
        if mode == 'write':
            os.makedirs(LOGS, exist_ok=True)
            with open(fn, 'w', encoding='utf-8') as f:
                f.write(txt)
            print('wrote', fn, len(rows), 'rows,', sum(1 for r in rows if r['result'] == 'found'), 'found')
        elif mode == 'check':
            old = open(fn, encoding='utf-8').read() if os.path.isfile(fn) else None
            if old != txt:
                print('DIFFERS', eid)
                bad += 1
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
