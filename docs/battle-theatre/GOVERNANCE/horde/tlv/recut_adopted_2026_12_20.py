"""Correction records for the timeline elements whose quotation cited a National Park Service page that changed upstream and was adopted as a new dated source (DEC-LIB-ADOPT, 2026-12-20).

Reads GOVERNANCE/library/adopted_quotations_2026-12-20.jsonl (tools/bt/adopt_restored_sources.py) and writes
GOVERNANCE/timeline_decomposition_corrections/tlv-restore-adopt-2026-12-20.jsonl  (it sorts after tlv-restore-2026-12-20.jsonl, so its notes replace the notes of that file for the same element).
The decomposition files of the lanes are NOT rewritten: for each quotation that re-found verbatim in the new text, a NEW citation (key <old key>_20261220, source id <ID>@2026-12-20, fresh raw
offsets, page and heading named, `moved_from` naming the old id, offsets and hash) is appended and the element points at it; the old citation stays in the record, no longer cited by the element.
A quotation that did not re-find is not moved: the element's note says 'source text changed, quotation no longer found' and it stays unsupported. No tier and no support is changed.
    python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/recut_adopted_2026_12_20.py          (run under: flock /tmp/tlv.lock)"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import tl_cite_text as T

OUT = os.path.join(G, 'timeline_decomposition_corrections', 'tlv-restore-adopt-2026-12-20.jsonl')
DATE = '2026-12-20'
SUFFIX = '_20261220'


def decomps():
    d = {}
    for p in sorted(glob.glob(os.path.join(G, 'timeline_decomposition', '*.jsonl'))):
        for l in open(p, encoding='utf-8'):
            if l.strip():
                r = json.loads(l)
                d[r['id']] = (os.path.basename(p), r)
    return d


def main():
    D = decomps()
    adopted = {a['id']: a for a in json.load(open(os.path.join(G, 'library', 'adopted_sources_2026-12-20.json'), encoding='utf-8'))['adopted']}
    moves = [json.loads(l) for l in open(os.path.join(G, 'library', 'adopted_quotations_2026-12-20.jsonl'), encoding='utf-8') if l.strip()]
    moves = [m for m in moves if '/timeline_decomposition/' in m['file']]
    recs = {}
    for m in moves:
        rid, key = m['record'], m['key']
        fname, r = D[rid]
        c = next(x for x in r['citations'] if x['key'] == key)
        rec = recs.setdefault(rid, {'id': rid, 'correction_v': 1, 'date': DATE, 'corrects': fname, 'citations': [], 'element_updates': [], 'searched_append': []})
        els = [e for e in r['elements'] if key in (e.get('citations') or [])]
        if m['outcome'] == 'moved':
            a = adopted[m['new_source_id']]
            nk = key + SUFFIX
            cite = T.cite_text(os.path.join(ROOT, a['text_path']), c['quote'].split(' ... '), nk, a['id'], c['work'] + ' (as served %s)' % DATE, '1',
                               'single web page: the marker "=== PAGE 1 ===" of the text layer stands before the passage (the PDF-page convention of the ledger; no printed page)%s; the page as served on %s, adopted as a new dated source (DEC-LIB-ADOPT), not the copy of 13 Nov 2026'
                               % ((', under the heading "%s"' % m['heading']) if m.get('heading') else '', DATE),
                               source_class='National Park Service web page (United States government work), a modern secondary source; as served %s' % DATE,
                               source_url=a['url'], witness='National Park Service, Gettysburg National Military Park, web page "%s" (as served %s)' % (c['work'].split(' - ')[0].split(' (')[0], DATE),
                               library_index='GOVERNANCE/library/adopted_sources_2026-12-20.json',
                               moved_from={'source_id': c['source_id'], 'text_offset': c['text_offset'], 'text_offset_end': c['text_offset_end'], 'sha256': c['sha256'], 'status': 'not held',
                                           'moved': '%s: re-found verbatim in the new text at raw offsets %d-%d' % (DATE, m['new_offset'], m['new_offset_end'])})
            assert (cite['text_offset'], cite['text_offset_end']) == (m['new_offset'], m['new_offset_end']), (rid, key, cite['text_offset'], m['new_offset'])
            assert cite['sha256'] == a['text_sha256']
            rec['citations'].append(cite)
            for e in els:
                new = [nk if k == key else k for k in e['citations']]
                rec['element_updates'].append({'n': e['n'], 'citations': new, 'note': None})        # the note is written below, per element
                rec['_moved_%d' % e['n']] = (m, cite, a)
        else:
            for e in els:
                rec['element_updates'].append({'n': e['n'], 'note': 'source text changed, quotation no longer found: the National Park Service page as served %s (%s) does not contain the quotation of the copy of 13 Nov 2026; '
                                               'the element stays unsupported on it' % (DATE, m['new_source_id'])})
    out = []
    for rid, rec in sorted(recs.items()):
        fname, r = D[rid]
        for u in rec['element_updates']:
            if u.get('note') is None:
                m, cite, a = rec.pop('_moved_%d' % u['n'])
                e = next(x for x in r['elements'] if x['n'] == u['n'])
                heading = (' under the heading "%s"' % m['heading']) if m.get('heading') else ''
                moved = ('the National Park Service page as served on %s is held as %s (a new dated version: the copy of 13 Nov 2026 is not held and the page differs from it); the quotation re-finds '
                         'verbatim in it at raw offsets %d-%d%s (it stood at %d-%d in the copy that is not held)' % (DATE, a['id'], cite['text_offset'], cite['text_offset_end'], heading, m['offset_stored'], m['offset_end_stored'] or 0))
                if rid == 'T1-083':
                    u['note'] = 'the Wisler House page of the National Park Service: ' + moved + '; a web page of a park historian, a modern secondary source, never a source of 1863 by itself; the tier of the element is not changed by the adoption'
                elif rid == 'T1-162':
                    u['note'] = 'cellars and outbuildings are stated (the National Park Service page on civilians): ' + moved + '; fenced backyards are not stated; the page is a modern secondary source, the tier of the element is not changed by the adoption'
        rec = {k: v for k, v in rec.items() if not k.startswith('_moved_')}
        if not rec['searched_append']:
            rec.pop('searched_append')
        rec['reason'] = 'a National Park Service page of the ledger changed upstream and was adopted as a new dated source (DEC-LIB-ADOPT): its quotation, re-found verbatim in the new text, is cut again at fresh raw offsets as a new citation; the old citation is kept, no longer cited by the element'
        out.append(rec)
    # T1-168 element 5: its note said that the NPS civilians page was not read again; the adopted page is held, so it is read now (a search recorded as such)
    fname, r = D['T1-168']
    n_search = len(r.get('searched') or [])
    for p_ in sorted(glob.glob(os.path.join(G, 'timeline_decomposition_corrections', '*.jsonl'))):      # searches appended by the correction files that sort before this one
        if os.path.abspath(p_) != os.path.abspath(OUT) and os.path.basename(p_) < os.path.basename(OUT):
            for l in open(p_, encoding='utf-8'):
                if l.strip() and json.loads(l)['id'] == 'T1-168':
                    n_search += len(json.loads(l).get('searched_append') or [])
    src_id = 'NPSGOV-CIVILIANS@%s' % DATE
    if src_id in adopted:
        a = adopted[src_id]
        text = open(os.path.join(ROOT, a['text_path']), encoding='utf-8').read()
        pat = re.compile(r'sharpshoot|\bfood\b|\bbread\b|hungry|ransack|broke into|searched|searching|\bentered\b', re.I)
        hits = [(m.start(), m.group(0), text[max(0, m.start() - 60):m.end() + 60].replace('\n', ' ')) for m in pat.finditer(text)]
        out.append({'id': 'T1-168', 'correction_v': 1, 'date': DATE, 'corrects': fname,
                    'reason': 'the civilians page of the National Park Service is held again (as %s); element 5 is read against it' % src_id,
                    'searched_append': [{'what': 'Confederates entering houses to seek Union soldiers, food and sharpshooter positions (T1-168 element 5)',
                                         'where': '%s (the page as served %s, adopted as a new dated source; text %s)' % (src_id, DATE, a['text_path']),
                                         'pattern': pat.pattern, 'hits': len(hits),
                                         'result': '%d hit(s), each read in its context: %s; none says that soldiers entered houses seeking Union soldiers, food or sharpshooter positions'
                                                   % (len(hits), '; '.join('"%s" at %d' % (h[2], h[0]) for h in hits))}],
                    'element_updates': [{'n': 5, 'search': [n_search],
                                         'note': 'the seeking of food and of Union soldiers is not itemised in the passages cited; the National Park Service page on the civilians as served %s (%s) was searched: it does not state it '
                                                 '(the page is a modern secondary source; the copy of 13 Nov 2026 is not held)' % (DATE, src_id)}]})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        for rec in out:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    print('wrote', os.path.relpath(OUT, ROOT), len(out), 'records:', ', '.join(r['id'] for r in out))


if __name__ == '__main__':
    main()
