"""Helpers for the group-C timeline verification pass (tl-09..tl-12): build OR27 citations from a regex hit and rewrite one
corrections row atomically, dry-running the merge rule (tools/bt/merge_timeline_verification.py) on a scratch copy first.
Never writes timeline_seed.jsonl. Use from a script:  python3 -I script.py (script puts tools/bt on sys.path)."""
import json, os, re, subprocess, sys, shutil, tempfile, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
CORR = os.path.join(G, 'timeline_corrections')
PARTFILE = {1: 'tmp/library/or27/cu31924077699761_djvu.txt', 2: 'tmp/library/or27/cu31924077728255_djvu.txt', 3: 'tmp/library/or27/cu31924077700262_djvu.txt'}
SHA = {}
def _sha(p):
    if p not in SHA:
        SHA[p] = hashlib.sha256(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()
    return SHA[p]

def hits(part, regex):
    out = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools/bt/or27_find.py'), '--json', '-C', '5', '--part', str(part), regex],
                         capture_output=True, text=True, cwd=ROOT).stdout
    return json.loads(out) if out.strip().startswith('[') else []

def cite(part, regex, key, pick=0, expect=None):
    """Citation from the pick-th hit of regex (regex must cover the whole quote). expect: substring the report author/id must contain."""
    h = hits(part, regex)
    if expect:
        h = [x for x in h if expect.lower() in x['who'].lower() or expect in x['record']]
    if not h:
        raise SystemExit('NO HIT %r part %d expect %r' % (regex, part, expect))
    if len(h) > 1 and pick is None:
        raise SystemExit('AMBIGUOUS %d hits for %r' % (len(h), regex))
    x = h[pick or 0]
    p = PARTFILE[part]
    txt = open(os.path.join(ROOT, p), encoding='utf-8', errors='replace').read()
    raw = txt[x['start']:x['end']]
    quote = re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', raw)).strip()
    who = x['who']
    rid = x['record']
    author = who.split(' ', 1)[1] if ' ' in who else who
    return {'key': key, 'source_id': 'OR27', 'work': 'Official Records of the Union and Confederate Armies, Ser. I, vol. 27, part %d' % part, 'part': part,
            'report_id': rid, 'author': author, 'printed_page': x['page'], 'page_basis': 'running-head model of the OCR text (tools/bt/or27_pages.py): %s' % x['page'],
            'quote': quote, 'text_offset': x['start'], 'text_offset_end': x['end'], 'source_file': p, 'sha256': _sha(p),
            'source_class': 'official report, order or dispatch of 1863 (printed 1889)'}

def load(shard):
    with open(os.path.join(CORR, shard + '.jsonl'), encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]

def shard_of(i):
    for s in ('tl-09', 'tl-10', 'tl-11', 'tl-12'):
        if any(r['id'] == i for r in load(s)):
            return s

def dry_status(shard, rows):
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
    import importlib; m = importlib.import_module('merge_timeline_verification')
    tmp = tempfile.mkdtemp()
    for s in m.SHARDS:
        shutil.copy(os.path.join(CORR, s + '.jsonl'), tmp)
    with open(os.path.join(tmp, shard + '.jsonl'), 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    old = m.CORR; m.CORR = tmp
    try:
        new, rep, cache, stats = m.build(use_cache=False)
    finally:
        m.CORR = old; shutil.rmtree(tmp)
    return {r['id']: (r['status'], rep.get(r['id'], {}).get('gaps')) for r in new}

def complete(i, sub_claims, citations, note, searched=None, write=True):
    """Mark row i confirmed with the given sub-claims (list of (claim_text, [cite keys])) and citations; dry-run the rule; write if verified."""
    shard = shard_of(i)
    rows = load(shard)
    r = next(x for x in rows if x['id'] == i)
    r['verdict'] = 'confirmed'
    r['corrected_claim'] = None
    r['sub_claims'] = [{'n': n + 1, 'claim': c, 'tier': 'documented', 'support': 'supported', 'citations': ks} for n, (c, ks) in enumerate(sub_claims)]
    r['citations'] = citations
    r['default'] = None; r['scenarios'] = []; r['remains_unsupported'] = []
    r['searched'] = (r.get('searched') or []) + [x for x in (searched or []) if x not in (r.get('searched') or [])]
    r['recheck_applied'] = note
    st = dry_status(shard, rows)
    status, gaps = st[i]
    print(i, status, gaps)
    if status == 'verified' and write:
        p = os.path.join(CORR, shard + '.jsonl')
        tmpf = p + '.tmpwrite'
        with open(tmpf, 'w', encoding='utf-8', newline='') as f:
            for x in rows:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
        os.replace(tmpf, p)
    return status == 'verified'


def citeparts(part, regexes, key, expect=None, maxspan=6000):
    """Citation whose quote is several verbatim pieces joined by ' ... ' (each regex one piece, found in order in the same report)."""
    pieces = []
    for rg in regexes:
        h = hits(part, rg)
        if expect:
            h = [x for x in h if expect.lower() in x['who'].lower() or expect in x['record']]
        if not h:
            raise SystemExit('NO HIT %r' % rg)
        pieces.append(h)
    for first in pieces[0]:
        chosen = [first]
        ok = True
        for hs in pieces[1:]:
            nxt = [x for x in hs if x['record'] == first['record'] and chosen[-1]['end'] <= x['start'] <= first['start'] + maxspan]
            if not nxt:
                ok = False; break
            chosen.append(nxt[0])
        if ok:
            break
    else:
        raise SystemExit('pieces not found in order in one report: %r' % regexes)
    p = PARTFILE[part]
    txt = open(os.path.join(ROOT, p), encoding='utf-8', errors='replace').read()
    qs = [re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', txt[x['start']:x['end']])).strip() for x in chosen]
    x0 = chosen[0]
    return {'key': key, 'source_id': 'OR27', 'work': 'Official Records of the Union and Confederate Armies, Ser. I, vol. 27, part %d' % part, 'part': part,
            'report_id': x0['record'], 'author': x0['who'].split(' ', 1)[1], 'printed_page': x0['page'],
            'page_basis': 'running-head model of the OCR text (tools/bt/or27_pages.py): %s' % x0['page'],
            'quote': ' ... '.join(qs), 'text_offset': chosen[0]['start'], 'text_offset_end': chosen[-1]['end'], 'source_file': p, 'sha256': _sha(p),
            'source_class': 'official report, order or dispatch of 1863 (printed 1889)'}
