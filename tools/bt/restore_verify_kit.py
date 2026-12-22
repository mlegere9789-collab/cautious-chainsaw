"""Check that every kit evidence line's quote re-locates at its stored offset in the restored source text (the test that the rebuilt tmp/library
is the text the evidence was cut from). Uses the matcher of tools/bt/kit_evidence_lib.py (Source.locate: the normalized view the checker uses),
so a line passes exactly when kit_evidence_check.py would find the quote at that offset.

    python -I tools/bt/restore_verify_kit.py [--json OUT]

Per line: ok (quote found starting at the stored offset), ok_fuzzy (quote_mode ocr_corrected: matched within 80 characters by the fuzzy matcher),
wrong_offset (quote found elsewhere), not_found, source_missing (the source text is not on disk), skipped (not an evidence line or no quote).
Prints the success rate overall and per source; exit code 1 when any evidence line fails."""
import collections, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K


def main(argv):
    out = argv[argv.index('--json') + 1] if '--json' in argv else None
    declared = {}
    per = collections.defaultdict(collections.Counter)
    detail = []
    srcs = {}
    files = sorted(glob.glob(os.path.join(K.EV, '*.jsonl')))
    for f in files:                                   # declarations first (a line may cite a source that is declared further down or in another file)
        for l in open(f, encoding='utf-8'):
            if l.strip().startswith('{"type": "source"') or l.strip().startswith('{"type":"source"'):
                o = json.loads(l)
                declared[o['id']] = {'title': o.get('title'), 'class': o.get('class'), 'lead': False, 'local_path': o.get('local_path'), 'sha256': o.get('sha256'), 'part': o.get('part'),
                                     'index': None, 'page_model': 'none', 'url': o.get('url')}
    for f in files:
        for n, l in enumerate(open(f, encoding='utf-8'), 1):
            l = l.strip()
            if not l:
                continue
            o = json.loads(l)
            if o.get('type') == 'source':
                # the same record the checker builds for a declared source (kit_evidence_check.declare)
                declared[o['id']] = {'title': o.get('title'), 'class': o.get('class'), 'lead': False, 'local_path': o.get('local_path'), 'sha256': o.get('sha256'), 'part': o.get('part'),
                                     'index': None, 'page_model': 'none', 'url': o.get('url')}
                continue
            if o.get('type') != 'evidence' or not o.get('quote') or not isinstance(o.get('offset'), int):
                continue
            sid = o.get('source_id')
            try:
                src = srcs[sid] = srcs.get(sid) or K.get_source(sid, declared)
            except Exception as e:
                per[sid]['source_missing'] += 1
                detail.append({'file': os.path.basename(f), 'line': n, 'id': o.get('id'), 'source_id': sid, 'result': 'source_missing', 'error': str(e)[:160]})
                continue
            q, off = o['quote'], o['offset']
            if isinstance(o.get('image_read'), dict) and isinstance(o['image_read'].get('ocr_reading'), str):
                q = o['image_read']['ocr_reading']       # a digit or an ordinal corrected to the scan (DEC-OCR-DIGIT): the text layer's own words stand exactly at the offset
            hits = src.locate(q)
            mode = o.get('quote_mode') or 'exact'
            if any(h['start'] == off for h in hits):
                res = 'ok'
            elif mode not in ('exact', 'image_row'):
                fz = src.fuzzy(q, off)
                res = 'ok_fuzzy' if fz and abs(fz['start'] - off) <= 80 else 'not_found'
            elif hits:
                res = 'wrong_offset'
            else:
                res = 'not_found'
            per[sid][res] += 1
            if res not in ('ok', 'ok_fuzzy'):
                detail.append({'file': os.path.basename(f), 'line': n, 'id': o.get('id'), 'source_id': sid, 'result': res, 'offset': off, 'mode': mode, 'quote': q[:120],
                               'found_at': [h['start'] for h in hits[:4]]})
    tot = collections.Counter()
    for sid, c in sorted(per.items()):
        tot.update(c)
        print('%-16s %s' % (sid, dict(c)))
    n = sum(tot.values())
    good = tot['ok'] + tot['ok_fuzzy']
    print('TOTAL %d evidence lines with a quote; ok %d (exact %d, fuzzy %d); %.2f %%; failures %s' % (n, good, tot['ok'], tot['ok_fuzzy'], 100.0 * good / max(n, 1), {k: v for k, v in tot.items() if k not in ('ok', 'ok_fuzzy')}))
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        json.dump({'total': n, 'ok': good, 'by_source': {k: dict(v) for k, v in per.items()}, 'failures': detail}, open(out, 'w', encoding='utf-8'), indent=1)
    return 0 if good == n else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
