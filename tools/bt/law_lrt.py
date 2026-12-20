"""Law's brigade on 1-2 July 1863 from the held Official Records (OR27): corrections, rows and conflicts in the formats of the timeline chain.

    python3 -I tools/bt/law_lrt.py            # build and write docs/battle-theatre/GOVERNANCE/horde/law-lrt/*
    python3 -I tools/bt/law_lrt.py --check    # files on disk == build, every quote re-found (exit 1 otherwise)

Data: tools/bt/law_lrt_data.py (quotes copied from the OCR, claims no wider than their quotes). Test: tools/bt/law_lrt_selftest.py.
Offsets and printed pages are not typed in: each quote is searched with or27_find.verify inside the record it names and must be found exactly once.
Rows are NEW rows (ids LAW-nnn, not in timeline_seed.jsonl): they are kept in a separate file and do not enter the seed or the overlay.
Follow-up (DEC-LAW2): the rows also cite two book-class texts, each with its source class stated on the citation: Law's own 'The Struggle for Round Top' (Battles and Leaders vol. 3, Tier 3, single
source) and Norton (1913, secondary); a claim that rests only on them is `inferred`, never `documented`. Their quotes are found in their files by tools/bt/law_lrt.py (normalised, exactly once),
the printed page comes from the running heads of the file. verify.json also holds the absence counts of the Law, Hood and Warren reports on five scans of OR27, and stop-candidates.json holds the
draft stop claims run through the placement builder's own stop test (docs/battle-theatre/app/tools/law-bl3-stops.mjs).
Their state is computed by merge_timeline_verification.evaluate (rule v4); with scenarios, unsupported parts or an inferred sub-claim they stay seeded_unverified.
No default is chosen anywhere (Law cl. 6).
"""
import os, re, sys, json, hashlib, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import or27_find as F  # noqa: E402
import or27_lib  # noqa: E402
import merge_timeline_verification as M  # noqa: E402
import law_lrt_data as D  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'law-lrt')
IDX = os.path.join(ROOT, 'docs', 'battle-theatre', 'library', 'or27_index.json')
SHARD = 'law-lrt'
WORK = {1: 'Official Records of the Union and Confederate Armies, Ser. I, vol. 27, part 1',
        2: 'Official Records of the Union and Confederate Armies, Ser. I, vol. 27, part 2'}
PAGE_BASIS = ('printed page of the running-head model of the OCR text (tools/bt/or27_pages.py via tools/bt/or27_find.py); a leading ~ marks a page '
              'interpolated inside a run of lost running heads and is given with its range')
HEAD_BASIS = ('contents entry of the volume as read by OCR (tools/bt/or27_index.py); names the writer and the unit he commanded; OCR errors are not corrected')
SOURCE_CLASS = 'official report, order or dispatch of 1863 (printed 1889)'

_index = None


def _rec(rid):
    global _index
    if _index is None:
        _index = {r['id']: r for r in json.load(open(IDX, encoding='utf-8'))['records']}
    return _index[rid]


def is_lead(ci):
    return M.is_lead(ci)


def _locate(rid, quote):
    part = int(rid.split('-')[1])
    hits = [h for h in F.verify(quote, parts=(part,)) if h['record'] == rid]
    if len(hits) != 1:
        raise SystemExit('quote found %d times in %s (must be exactly once): %r' % (len(hits), rid, quote[:90]))
    return hits[0]


_NORM_MEMO = {}


def _norm_chars(txt):
    k = (len(txt), hash(txt))
    if k not in _NORM_MEMO:
        _NORM_MEMO[k] = _norm_chars_raw(txt)
    return _NORM_MEMO[k]


def _norm_chars_raw(txt):
    """normalised text (as merge_timeline_verification.norm) and, for each normalised character, its offset in the raw text"""
    out, mp, i, n = [], [], 0, len(txt)
    hy = re.compile(r'-[ \t\r\f\v]*\n\s*')
    tr = {'\u00ad': '', '\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"'}
    while i < n:
        c = txt[i]
        m = hy.match(txt, i) if c == '-' else None
        if m:
            i = m.end()
            continue
        if c.isspace():
            j = i
            while j < n and txt[j].isspace():
                j += 1
            if out and out[-1] != ' ':
                out.append(' ')
                mp.append(i)
            i = j
            continue
        c = tr.get(c, c)
        for ch in c.lower():
            out.append(ch)
            mp.append(i)
        i += 1
    return ''.join(out), mp


def locate_file(txt, quote=None, span=None):
    """(quote text as found, start, end) of a quote in a raw text, exactly once after normalisation; `span` = (first words, last words) names the contiguous passage from one to the other."""
    nt, mp = _norm_chars(txt)
    if span:
        a, b = M.norm(span[0]), M.norm(span[1])
        i = nt.find(a)
        if i < 0 or nt.find(a, i + 1) >= 0:
            raise SystemExit('span start not found exactly once: %r' % span[0][:80])
        j = nt.find(b, i)
        if j < 0 or nt.find(b, j + 1) >= 0 and nt.find(b, j + 1) < i + 4000:
            raise SystemExit('span end not found once after its start: %r' % span[1][:80])
        qn_start, qn_end = i, j + len(b)
    else:
        qn = M.norm(quote)
        i = nt.find(qn)
        if i < 0:
            raise SystemExit('quote not found: %r' % quote[:90])
        if nt.find(qn, i + 1) >= 0:
            raise SystemExit('quote found more than once (must be exactly once): %r' % quote[:90])
        qn_start, qn_end = i, i + len(qn)
    start, end = mp[qn_start], mp[qn_end - 1] + 1
    return nt[qn_start:qn_end], start, end


BL3_TITLE = re.compile(r'THE\s+STRUGGLE\s+FOR\s+["\'\u201c\u2018]+\s*ROUND\s+TOP[^\n]*\n\s*\n\s*BY\s+E\.\s+M\.\s+LAW')
BL3_HEAD = re.compile(r'THE\s+STRUGGLE\s+FOR\s+["\'\u201c\u2018]+\s*ROUND\s+TOP[^\n]*')
NORTON_HEAD = re.compile(r'(?:LITTLE\s+ROUND\s+TOP,\s+GETTYSBURG\s+(\d+)|^(\d+)\s+THE\s+ATTACK\s+AND\s+DEFENSE\s+OF)', re.M)
BL3_FIRST = 318


def bl3_heads(txt):
    """offsets of the running heads of Law's article (the head opens the page whose number is 318 + its place in the sequence); the title is not a head"""
    t = BL3_TITLE.search(txt)
    if not t:
        raise SystemExit('title of the article not found in the Battles and Leaders text')
    heads = []
    for m in BL3_HEAD.finditer(txt, t.end()):
        if m.start() - t.end() > 120000:
            break
        heads.append(m)
    return t, heads


def bl3_page(txt, off):
    t, heads = bl3_heads(txt)
    if off < t.start():
        raise SystemExit('offset before the article')
    return str(BL3_FIRST + sum(1 for m in heads if m.start() <= off))


def bl3_heads_check():
    """-> list of mismatches between the ordinal page of a head and the number the OCR kept on the head line itself (the digits that survive)"""
    txt = open(os.path.join(ROOT, D.SOURCES['BL-3']['file']), 'rb').read().decode('utf-8', 'replace')
    t, heads = bl3_heads(txt)
    bad = []
    for n, m in enumerate(heads, 1):
        d = re.findall(r'(?<!\d)(\d{3})(?!\d)', m.group(0))
        if d and int(d[-1]) != BL3_FIRST + n and int(d[-1]) < 400:
            bad.append('head %d reads %s' % (n, d[-1]))
    if len(heads) < 11:
        bad.append('only %d running heads found' % len(heads))
    return bad


def norton_page(txt, off):
    """Norton's running heads open their page: the page of an offset is the number of the next head, less one"""
    for m in NORTON_HEAD.finditer(txt, off):
        return str(int(m.group(1) or m.group(2)) - 1)
    raise SystemExit('no running head after the offset')


PAGE_FNS = {'bl3': bl3_page, 'norton': norton_page}


def make_file_citation(key):
    spec = D.FCITES[key]
    S = D.SOURCES[spec['src']]
    path = os.path.join(ROOT, S['file'])
    if not os.path.isfile(path):
        raise SystemExit('%s is not present: run tools/bt/restore_library.py (the file is named with url and sha256 in GOVERNANCE/library/%s)' % (S['file'], S['ledger']))
    raw = open(path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    if S.get('sha256_ledger') and sha != S['sha256_ledger']:
        raise SystemExit('%s: sha256 %s differs from the library ledger (%s)' % (S['file'], sha, S['sha256_ledger']))
    txt = raw.decode('utf-8', 'replace')
    quote, a, b = locate_file(txt, spec.get('quote'), spec.get('span'))
    page = S['page_const'] if S.get('page_const') else PAGE_FNS[S['page']](txt, a)
    ci = {'key': key, 'source_id': S['source_id'], 'work': S['work'], 'part': None, 'report_id': None, 'author': S['author'], 'locator': 'file', 'file_id': spec['src'],
          'printed_page': page, 'page_basis': S['page_basis'], 'quote': _flat(txt[a:b]) if spec.get('span') else spec['quote'], 'text_offset': a, 'text_offset_end': b,
          'source_file': S['file'], 'sha256': sha, 'source_class': S['source_class'], 'report_heading': '', 'report_heading_basis': S.get('heading_basis', '')}
    if spec.get('note'):
        ci['note'] = spec['note']
    return ci


def make_citation(key):
    if key in D.FCITES:
        return make_file_citation(key)
    rid, quote, note = D.CITES[key]
    h = _locate(rid, quote)
    part = int(rid.split('-')[1])
    r = _rec(rid)
    path = or27_lib.raw_path(part)
    ci = {
        'key': key, 'source_id': 'OR27', 'work': WORK[part], 'part': part, 'report_id': rid,
        'author': ((r.get('rank') or '') + ' ' + (r.get('author') or '')).strip(),
        'printed_page': str(h['page']), 'page_basis': PAGE_BASIS,
        'quote': quote, 'text_offset': h['start'], 'text_offset_end': h['end'],
        'source_file': os.path.relpath(path, ROOT).replace(os.sep, '/'),
        'sha256': or27_lib.sha256_file(path),
        'source_class': SOURCE_CLASS,
        'report_heading': r.get('toc_text') or '', 'report_heading_basis': HEAD_BASIS,
    }
    if note:
        ci['note'] = note
    return ci


def relocate(ci):
    """(ok, why): the quote is found at the stored offsets (merge rule), exactly once in its record, with the stored offsets and page."""
    ok, why = M.check_quote(ci, {}, {'hits': 0, 'misses': 0})
    if not ok:
        return False, why
    if ci.get('locator') == 'file':
        S = D.SOURCES[ci['file_id']]
        txt = open(os.path.join(ROOT, ci['source_file']), 'rb').read().decode('utf-8', 'replace')
        try:
            q, a, b = locate_file(txt, ci['quote'])
        except SystemExit as e:
            return False, str(e)
        if (a, b) != (ci['text_offset'], ci['text_offset_end']):
            return False, 'offsets differ from the search (%s-%s)' % (a, b)
        pg = S['page_const'] if S.get('page_const') else PAGE_FNS[S['page']](txt, a)
        if pg != ci['printed_page']:
            return False, 'printed page differs (%s)' % pg
        return True, 'ok'
    try:
        hits = [h for h in F.verify(ci['quote'], parts=(ci['part'],)) if h['record'] == ci['report_id']]
    except Exception as e:  # noqa: BLE001
        return False, 'search failed: %s' % e
    if len(hits) != 1:
        return False, 'quote found %d times in %s' % (len(hits), ci['report_id'])
    h = hits[0]
    if (h['start'], h['end']) != (ci['text_offset'], ci['text_offset_end']):
        return False, 'offsets differ from the search (%s-%s)' % (h['start'], h['end'])
    if str(h['page']) != ci['printed_page']:
        return False, 'printed page differs (%s)' % h['page']
    return True, 'ok'


def _flat(s):
    s = re.sub(r'-\s*\n\s*', '', s)
    return re.sub(r'\s+', ' ', s)


REPORT_HEAD = re.compile(r'(?:Report\s+of\s+|No\.\s*\d+\.\s*[\u2014\u2013-]+\s*)(?:Maj\.|Brig\.|Lieut\.|Major|Brigadier)\s*(?:Gen\.?|General)\s+(?:John\s+B\.\s+Hood|E\.\s*M\.\s*Law|Evander\s+M\.\s+Law|G\.\s*K\.\s*Warren|Gouverneur\s+K\.?\s+Warren)', re.I)
MENT = r'M\w{3,5}ioned'


def scan_absence(sc):
    path = os.path.join(ROOT, sc['file'])
    if not os.path.isfile(path):
        raise SystemExit('%s is not present: run tools/bt/restore_library.py (url and sha256 are in GOVERNANCE/library/acquired_4.json and or27_leaf_pages.json)' % sc['file'])
    raw = open(path, 'rb').read()
    txt = raw.decode('utf-8', 'replace')
    r = {'kind': 'scan_absence', 'part': sc['part'], 'what': sc['what'], 'file': os.path.basename(sc['file']), 'where': sc['file'], 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw),
         'report_headings': len(REPORT_HEAD.findall(txt))}
    if sc['part'] == 2:
        r['contents_run_dearing_to_sheffield'] = bool(re.search(r'No\.\s*\d+\.\s*[\u2014\u2013-]+\s*Maj\.\s*James\s+Dearing.{0,900}?Scruggs.{0,300}?(?:Oates|Dates).{0,300}?Perry.{0,300}?Campbell.{0,300}?Sheffield', txt, re.S))
        for who, rx in (('law', r'\bLaw,\s*E\.\s*M\.\s+'), ('hood', r"Hood,\s*John\s*B\.?\s+")):
            ent = [m for m in re.finditer(rx + MENT, txt)]
            r['index_%s_mentioned_only' % who] = bool(ent) and all('report' not in txt[m.start():m.start() + 160].lower() for m in ent)
            r['index_%s_entries' % who] = len(ent)
    else:
        mains = [m for m in re.finditer(r'^\W*Warren,\s*Gou\w+\s+K\.?[ \t]*$', txt, re.M)]
        rep = False
        for m in mains:
            nxt = re.search(r'\n\W*Warren,\s', txt[m.end():])
            win = txt[m.start():m.end() + (nxt.start() if nxt else 600)]
            rep = rep or bool(re.search(r'Report\s+of', win))
        r['index_warren_main_entries'] = len(mains)
        r['index_warren_report_line'] = rep
    r['result'] = '%d report heading(s) for Hood, Law or Warren in %s' % (r['report_headings'], r['file'])
    return r


def run_search(sid):
    s = D.SEARCHES[sid]
    if s['kind'] == 'scan_absence':
        return scan_absence(s)
    rx = re.compile(s['pattern'], re.I)
    if s['kind'] == 'index_author':
        found = []
        for p in s['parts']:
            for r in json.load(open(IDX, encoding='utf-8'))['records']:
                if r['part'] == p and r.get('kind') == 'report' and rx.search((r.get('author') or '') + ' ' + (r.get('toc_text') or '')):
                    found.append('%s %s' % (r['id'], r.get('toc_text')))
        res = '%d index record(s) whose author or contents entry matches' % len(found) + (': ' + '; '.join(found) if found else '')
        return {'what': s['what'], 'pattern': s['pattern'], 'where': 'docs/battle-theatre/library/or27_index.json, part %s' % ','.join(map(str, s['parts'])), 'result': res, 'hits': len(found)}
    total, per = 0, []
    for rid in s['records']:
        r = _rec(rid)
        P = F.get_part(r['part'])
        txt = _flat(P.text[r['start_offset']:r['end_offset']])
        n = len(rx.findall(txt))
        total += n
        if n:
            per.append('%s %s x%d' % (rid, rx.findall(txt)[0], n))
    res = '%d match(es) in %d record(s)' % (total, len(s['records'])) + (': ' + '; '.join(per) if per else '')
    return {'what': s['what'], 'pattern': s['pattern'], 'where': '%d records of OR27 part 2' % len(s['records']), 'result': res, 'hits': total}


def _draft_claim(sc, cites):
    ci = cites[sc['quote_key']]
    w = dict(sc['when'])
    return {'claim_id': sc['id'], 'unit_id': sc['unit'], 'kind': sc['kind'], 'when': w, 'place': dict(sc['place']), 'source': {'quote': ci['quote'], 'printed_page': ci['printed_page'], 'work': ci['work']}}


def stop_candidates(cites):
    """Run each draft stop claim through the placement builder's own stopTest (node) and record the answer next to the hand disposition."""
    drafts = [_draft_claim(sc, cites) for sc in D.STOP_DRAFTS]
    fix = dict(D.STOP_FIXTURE)
    node = os.environ.get('NODE', 'node')
    js = os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'tools', 'law-bl3-stops.mjs')
    p = subprocess.run([node, js], input=json.dumps({'claims': drafts + [fix]}), capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        raise SystemExit('stopTest harness failed: %s' % p.stderr[-400:])
    res = {r['claim_id']: r for r in json.loads(p.stdout)['results']}
    cands = []
    for sc, dr in zip(D.STOP_DRAFTS, drafts):
        r = res[sc['id']]
        cands.append({'id': sc['id'], 'unit': sc['unit'], 'kind': sc['kind'], 'claim_as_a_ledger_row_would_state_it': sc['claim'], 'quote_key': sc['quote_key'], 'quote': dr['source']['quote'], 'printed_page': dr['source']['printed_page'],
                      'when': sc['when'], 'place': sc['place'],
                      'mechanical': {'ok': r['ok'], 'reason': r['reason'], 'why': r['why'], 'place_found': r['place'], 'time': r['time']},
                      'disposition': sc['disposition']})
    fx = res[fix['claim_id']]
    out = {'_doc': ("Draft stop claims that Law's own account (Battles and Leaders vol. 3, Tier 3) would make for the regiments of his brigade, each run through the placement builder's own mechanical stop test "
                    "(docs/battle-theatre/app/tools/build-claim-placement.mjs stopTest, via app/tools/law-bl3-stops.mjs) and then read by hand against the curation rule (a clock and a place printed together in one "
                    "quote, the place a gazetteer place that is not a road, the unit AT the place at that time). No draft is written to a position ledger, to claim-curation.json or to placement-claims.json: none passed both."),
           'harness': 'docs/battle-theatre/app/tools/law-bl3-stops.mjs', 'candidates': cands,
           'harness_sanity': {'claim': fix['source']['quote'], 'accepts_constructed_good_claim': bool(fx['ok']), 'place': fx['place']},
           'summary': {'drafts': len(cands), 'mechanical_pass': sum(1 for c in cands if c['mechanical']['ok']), 'admitted': sum(1 for c in cands if not c['disposition'].startswith('excluded: '))}}
    return out


def _text_raw(row):
    return ' | '.join([row['time_window_raw'], row['place'], row['actors'], row['event'], row['tier']])


def build():
    keys_all = {}
    corrections, rows = [], []
    searches = {}
    for row in D.ROWS:
        used = []
        for sub in row['subs']:
            for k in sub[3]:
                if k not in used:
                    used.append(k)
        for sc in row.get('scenarios') or []:
            for k in sc['citations']:
                if k not in used:
                    used.append(k)
        cites = []
        for k in used:
            if k not in keys_all:
                keys_all[k] = make_citation(k)
            cites.append(dict(keys_all[k]))
        subs = []
        for n, (claim, tier, supp, ck, note) in enumerate(row['subs'], 1):
            s = {'n': n, 'claim': claim, 'tier': tier, 'support': supp, 'citations': list(ck)}
            if note:
                s['note'] = note
            subs.append(s)
        scen = [{'id': s['id'], 'value': s['value'], 'basis': s['basis'], 'tier': s['tier'], 'citations': list(s['citations'])} for s in (row.get('scenarios') or [])]
        srch = []
        for sid in row['searched_ids']:
            if sid not in searches:
                searches[sid] = run_search(sid)
            srch.append(searches[sid])
        ru = list(row['gaps_open'])
        for s in subs:
            if s['support'] == 'unsupported':
                ru.append('sub-claim %d (%s) is %s and unsupported by the held OR27 text' % (s['n'], s['claim'], s['tier']))
        text_raw = _text_raw(row)
        corr = {
            'id': row['id'], 'shard': SHARD,
            'seed': {'page': None, 'tier': row['tier'], 'time_window_raw': row['time_window_raw']},
            'before': {'status_effective': 'new_row_not_in_pdf_ledger', 'shard_verdict': None, 'shard_tier': None, 'shard_status': None, 'or_recheck': None, 'or_claim_check_verdict': None},
            'verdict': 'new_row',
            'corrected_claim': {'text': row['event'], 'tier': row['tier'], 'place': row['place'], 'unit': row['actors'], 'time_window': {'text': row['time_window_raw'], 'basis': 'printed in the cited quotes; no hour is derived'},
                                'marking': 'tier glyph on every sub-claim that is not documented; unsupported parts shown as open gaps'},
            'sub_claims': subs, 'citations': cites, 'scenarios': scen, 'default': None,
            'remains_unsupported': ru, 'searched': srch,
            'register_proposed': row['register'], 'register_related': [],
            'recheck_applied': 'Every quote was found again by tools/bt/or27_find.py inside the record it names, exactly once; offsets and printed page are those of that search; a sub-claim states no more than its quotes say.',
        }
        m = M.SEED_NOTE.search(text_raw)
        if m:
            raise SystemExit('%s: row text carries the seed-note word %r; reword' % (row['id'], m.group(0)))
        seed = {'id': row['id'], 'page': None, 'tier': row['tier'], 'time_window_raw': row['time_window_raw'], 'text_raw': text_raw}
        promote, block = M.evaluate(corr, seed, {}, {'hits': 0, 'misses': 0}, [])
        seed['status'] = 'verified' if promote else 'seeded_unverified'
        seed['verification'] = block
        seed['proposed'] = True
        seed['note'] = 'new row from the held OR27 text; not in the PDF ledger; not in timeline_seed.jsonl; not merged into the overlay'
        corrections.append(corr)
        rows.append(seed)
    conflicts = {'_doc': "Source conflicts between OR27 reports about Law's brigade (2 July 1863). Every scenario is carried; no default is chosen (Law cl. 6). status PENDING OWNER means no owner or delegated decision exists on a view.",
                 'conflicts': []}
    by_id = {c['id']: c for c in corrections}
    for k in D.CONFLICTS:
        c = by_id[k['row']]
        conflicts['conflicts'].append({
            'id': k['id'], 'topic': k['topic'], 'row': k['row'], 'related_conflicts': k['related'], 'note': k['note'],
            'scenarios': [dict(s) for s in c['scenarios']], 'default': None, 'status': 'PENDING OWNER (no default picked)'})
    verify = {'_doc': 'Re-location of every citation of every correction; computed by tools/bt/law_lrt.py.', 'citations': [], 'searches': list(searches.values())}
    for c in corrections:
        for ci in c['citations']:
            ok, why = relocate(ci)
            verify['citations'].append({'row': c['id'], 'key': ci['key'], 'report_id': ci['report_id'], 'page': ci['printed_page'], 'ok': ok, 'why': why})
    for sc in D.STOP_DRAFTS:
        if sc['quote_key'] not in keys_all:
            keys_all[sc['quote_key']] = make_citation(sc['quote_key'])
    stops = stop_candidates(keys_all)
    return {'corrections': corrections, 'rows': rows, 'conflicts': conflicts, 'verify': verify, 'stop_candidates': stops}


def _jl(items):
    return ''.join(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n' for x in items)


def _js(x):
    return json.dumps(x, ensure_ascii=False, indent=1, sort_keys=True) + '\n'


def render(out):
    return {'corrections.jsonl': _jl(out['corrections']), 'rows.jsonl': _jl(out['rows']), 'conflicts.json': _js(out['conflicts']), 'verify.json': _js(out['verify']), 'stop-candidates.json': _js(out['stop_candidates'])}


def _read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def check_files(out):
    bad = []
    for name, txt in render(out).items():
        p = os.path.join(OUT, name)
        if not os.path.isfile(p):
            bad.append('missing %s' % name)
        elif _read(p) != txt:
            bad.append('%s differs from the build' % name)
    return bad


def main():
    out = build()
    if '--check' in sys.argv:
        bad = check_files(out) + ['citation %s %s: %s' % (v['row'], v['key'], v['why']) for v in out['verify']['citations'] if not v['ok']]
        print('law_lrt --check:', 'OK' if not bad else 'FAIL')
        for b in bad:
            print('  ', b)
        sys.exit(1 if bad else 0)
    os.makedirs(OUT, exist_ok=True)
    for name, txt in render(out).items():
        with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(txt)
    n = sum(len(c['citations']) for c in out['corrections'])
    print('wrote %d corrections, %d citations, %d conflicts to %s' % (len(out['corrections']), n, len(out['conflicts']['conflicts']), OUT))
    for r in out['rows']:
        print(' ', r['id'], r['status'], '|', '; '.join(r['verification'].get('gaps', []))[:110])
    for s in out['verify']['searches']:
        print('  search:', s['what'][:70], '->', s['result'][:150])
    print('  citations not re-found:', [v for v in out['verify']['citations'] if not v['ok']])


if __name__ == '__main__':
    main()
