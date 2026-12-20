"""Law's brigade on 1-2 July 1863 from the held Official Records (OR27): corrections, rows and conflicts in the formats of the timeline chain.

    python3 -I tools/bt/law_lrt.py            # build and write docs/battle-theatre/GOVERNANCE/horde/law-lrt/*
    python3 -I tools/bt/law_lrt.py --check    # files on disk == build, every quote re-found (exit 1 otherwise)

Data: tools/bt/law_lrt_data.py (quotes copied from the OCR, claims no wider than their quotes). Test: tools/bt/law_lrt_selftest.py.
Offsets and printed pages are not typed in: each quote is searched with or27_find.verify inside the record it names and must be found exactly once.
Rows are NEW rows (ids LAW-nnn, not in timeline_seed.jsonl): they are kept in a separate file and do not enter the seed or the overlay.
Their state is computed by merge_timeline_verification.evaluate (rule v4); with scenarios, unsupported parts or an inferred sub-claim they stay seeded_unverified.
No default is chosen anywhere (Law cl. 6).
"""
import os, re, sys, json, hashlib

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


def make_citation(key):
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


def run_search(sid):
    s = D.SEARCHES[sid]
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
    return {'corrections': corrections, 'rows': rows, 'conflicts': conflicts, 'verify': verify}


def _jl(items):
    return ''.join(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n' for x in items)


def _js(x):
    return json.dumps(x, ensure_ascii=False, indent=1, sort_keys=True) + '\n'


def render(out):
    return {'corrections.jsonl': _jl(out['corrections']), 'rows.jsonl': _jl(out['rows']), 'conflicts.json': _js(out['conflicts']), 'verify.json': _js(out['verify'])}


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
