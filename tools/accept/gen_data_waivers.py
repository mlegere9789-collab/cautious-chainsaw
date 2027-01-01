#!/usr/bin/env python3
"""Verify, one defect at a time, the data-regressed / file-shrank defects of tools/accept/regress_static.py against the DATA group's own
patch record (docs/data-audit/fixes.json), and write one narrowly scoped `data-key` waiver per (file, cause) into
tools/accept/regression_waivers.json. Nothing is waived that this script cannot account for: an unverified defect is printed and the
script exits 1 (it is then a real loss to restore, not to waive). Entries it owns have ids starting W-R1h-; re-running replaces them.

  python3 tools/accept/gen_data_waivers.py --baseline baseline/dist --candidate deliver/<PRODUCTION>.zip [--write]

Causes (each entry names its cause and, where a patch explains it, the patch ids of fixes.json):
  patch       a DATA patch (fixes.json, find/repl) rewrote the object and its replacement deliberately omits the key or the row.
  moved       NOT a loss: the comparator pairs array elements by index; DATA patches removed or added rows above, so the same row sits
              at another index. The identical value is present in the candidate file (same key, same text, same row).
  row-kept    NOT a loss: a DATA note patch (regex find/repl) rewrote the note text of the row; the row keeps a `notes` value.
  rows        a DATA patch (pos-del / pre / cav3-del / chr-del) deleted the row: arithmetic of deletions minus additions equals the
              shrink, and each deleted row is a dated, sourced patch with its own `before` and `src`.
"""
import argparse, collections, io, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regress_static as rs

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIX = os.path.join(REPO, 'docs/data-audit/fixes.json')
WAIV = os.path.join(REPO, 'tools/accept/regression_waivers.json')
BASIS = ('A: owner decision 2026-10-05 item 3 (each displayed time, place, number and name is verified against a cited source, labelled '
         'as an estimate or Contested, or removed; nothing is invented), applied as group DATA; every patch is in docs/data-audit/fixes.json '
         'with class, source and the text it replaced; recorded in DEC-REGRESS-DATA-1 (decision_log.md)')


def ws(s): return re.sub(r'\s+', '', s)
def jd(v): return ws(json.dumps(v, ensure_ascii=False, separators=(',', ':')))
def jd2(v): return ws(json.dumps(v, ensure_ascii=True, separators=(',', ':')))


def val_at(o, path):
    for m in re.finditer(r'\[(\d+)\]|/([^/\[]+)', path):
        o = o[int(m.group(1))] if m.group(1) else o[m.group(2)]
    return o


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--baseline', required=True); ap.add_argument('--candidate', required=True); ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    base, cand = rs.Tree(a.baseline), rs.Tree(a.candidate)
    allw = json.load(open(WAIV, encoding='utf8'))
    keep = [w for w in allw['waivers'] if not str(w.get('id', '')).startswith('W-R1h-')]
    defects, _, _ = rs.compare(base, cand, keep)
    fixes = json.load(open(FIX, encoding='utf8'))['fixes']
    byf = collections.defaultdict(list)
    for x in fixes: byf[x['target']].append(x)
    cache = {}
    def load(t, n):
        k = (id(t), n)
        if k not in cache: cache[k] = json.loads(t.read(n))
        return cache[k]
    def cname(n):
        m = {rs.unhash(x): x for x in cand.names}; return m[rs.unhash(n)]
    groups = collections.defaultdict(list)   # (file, cause) -> [(detail, patch ids)]
    bad = []
    shrunk_ok = {}
    for x in defects:
        f, det = x['where'], x['detail']
        if f == 'manifest.json':
            continue   # two hand-written entries below, each with its recorded basis
        if not f.endswith('.json'):
            bad.append((f, det, 'not a DATA-group file')); continue
        B, C = load(base, f), load(cand, cname(f))
        ctext = ws(json.dumps(C, ensure_ascii=False, separators=(',', ':')))
        if x['code'] == 'file-shrank':
            continue   # settled below, with the array shrink of the same file
        path, _, what = det.partition(': ')
        if what == 'key removed':
            parent, _, key = path.rpartition('/')
            pv = val_at(B, parent); v = pv[key]
            pair = ws('"%s":' % key) + jd(v)
            ident = {k: pv[k] for k in ('name', 'regiment_id', 'unit_id', 'tick', 'time', 'event', 'battery_id', 'id') if isinstance(pv, dict) and k in pv}
            if not ident and parent.endswith('/commander'):
                gp = val_at(B, parent.rsplit('/', 1)[0]); ident = {'_gp': gp.get('regiment_id') or gp.get('brigade_id') or gp.get('battery_id') or gp.get('name')}
            def _walk(o):
                if isinstance(o, dict):
                    yield o
                    for y in o.values(): yield from _walk(y)
                elif isinstance(o, list):
                    for y in o: yield from _walk(y)
            if pair in ctext and ident and any(isinstance(D, dict) and D.get(key) == v and all(D.get(k) == iv for k, iv in ident.items() if k != '_gp') for D in _walk(C)):
                groups[(f, 'moved')].append((det, [])); continue
            ids = [p['id'] for p in byf[f] if (pair in ws(p['find']) or ws('"%s":' % key) + jd2(v) in ws(p['find'])) and pair not in ws(p['repl'])]
            if ids:
                groups[(f, 'patch')].append((det, ids[:3])); continue
            # a regex note patch that rewrote the note of the same row: the row (unit_id, tick) keeps the key in the candidate
            m = re.match(r'(.*)\[(\d+)\]$', parent)
            if m and key == 'notes':
                row = val_at(B, parent)
                same = [e for e in val_at(C, m.group(1)) if e.get('tick') == row.get('tick') and (e.get('unit_id') == row.get('unit_id') or (e.get('lat'), e.get('lng')) == (row.get('lat'), row.get('lng'))) and 'notes' in e]
                ids = [p['id'] for p in byf[f] if p['cls'] and row.get('unit_id') in p['id'] and p['id'].endswith('-%s' % row.get('tick')) and 'note' in p['id']]
                if not same:   # a wrong-tick patch moved the row to another tick; the row keeps its place and its note
                    same = [e for e in val_at(C, m.group(1)) if e.get('unit_id') == row.get('unit_id') and (e.get('lat'), e.get('lng')) == (row.get('lat'), row.get('lng')) and e.get('notes') == row.get('notes')]
                    ids = [p['id'] for p in byf[f] if p['id'].startswith('DATA-pos-tick-') and row.get('unit_id') in p['id'] and '-%s-to-' % row.get('tick') in p['id']]
                if same and ids:
                    groups[(f, 'row-kept')].append((det, ids[:2])); continue
            bad.append((f, det, 'no patch accounts for it and the value is not in the candidate'))
        elif what.startswith('array shrank'):
            m = re.match(r'(.*)\[(\d+)\]/units_involved$', path)
            if m:
                i = int(m.group(2)); be = val_at(B, m.group(1) + '[%d]' % i)
                ce = [e for e in val_at(C, m.group(1)) if e.get('tick') == be.get('tick')]
                if ce and ce[0].get('units_involved') == be.get('units_involved'):
                    groups[(f, 'moved')].append((det, [])); continue
                ids = [p['id'] for p in byf[f] if ('"tick":%d,' % be['tick']) in ws(p['find']) and ('"units_involved":' + jd(be['units_involved'])) in ws(p['find']) and ('"units_involved":' + jd(be['units_involved'])) not in ws(p['repl'])]
                if ids:
                    groups[(f, 'patch')].append((det, ids[:2])); continue
                bad.append((f, det, 'units_involved shrink unexplained')); continue
            nb, nc = len(val_at(B, path) if path else B), len(val_at(C, path) if path else C)
            ids_pref = lambda pr: [p['id'] for p in byf[f] if re.match(pr, p['id'])]
            dels = ids_pref(r'DATA-(pos-del|pre|cav3-del?|chr-d\d-del)-') + [p['id'] for p in byf[f] if p['id'].startswith('DATA-cav3-de')]
            dels = sorted(set(dels))
            adds = sorted(set(ids_pref(r'DATA-(pos-add|rejoin-add)-')))
            if nb - nc == len(dels) - len(adds) and dels:
                groups[(f, 'rows')].append((det + '  [%d -> %d = %d deleting patches - %d adding patches]' % (nb, nc, len(dels), len(adds)), dels)); shrunk_ok[f] = True
            else:
                bad.append((f, det, 'shrink %d -> %d, deleting patches %d, adding %d' % (nb, nc, len(dels), len(adds))))
        else:
            bad.append((f, det, 'unclassified'))
    for x in defects:
        if x['code'] == 'file-shrank':
            if shrunk_ok.get(x['where']):
                groups[(x['where'], 'rows')].append((x['detail'], []))
            else:
                bad.append((x['where'], x['detail'], 'file shrank and its row shrink is not verified'))
    why = {
        'patch': 'A DATA patch (docs/data-audit/fixes.json, ids in patch_ids) rewrote the published object and its replacement deliberately omits this key (an unsupported or wrong statement removed, or the event replaced by a sourced one). No text of the candidate is invented.',
        'moved': 'NOT a loss. The comparator pairs array elements by index; DATA patches deleted or added rows above this one, so the published value sits at another index of the same file; the identical key and value were verified present in the candidate file.',
        'row-kept': 'NOT a loss. The row shifted index (see cause moved) and its note was rewritten by a DATA note patch (regex find/replace in fixes.json, ids in patch_ids); the row keeps a `notes` value.',
        'rows': 'Rows deleted on purpose by DATA patches (pos-del: impossible or contradicted position; pre: unit shown before its documented arrival; cav3-del / chr-del: wrong day or time), each with its source in docs/data-audit/fixes.json. The arithmetic (shrink = deleting patches minus adding patches) was verified; the patch ids are listed.',
    }
    new = []
    for (f, cause), items in sorted(groups.items()):
        ids = sorted({i for _, l in items for i in l})
        new.append({
            'id': 'W-R1h-%s-%s' % (re.sub(r'[^a-z0-9]+', '-', f[5:-5].lower()), cause), 'kind': 'data-key', 'target': f,
            'detail_re': '|'.join(re.escape(d) if cause != 'rows' else re.escape(d.split('  [')[0]) + r'(?:  \[.*)?' if False else re.escape(d) for d, _ in items) if cause != 'rows' else '|'.join(re.escape(d.split('  [')[0]) for d, _ in items),
            'cause': cause, 'reason': why[cause], 'class': 'INTENTIONAL' if cause in ('patch', 'rows') else 'NOT-A-LOSS', 'approvalBasis': BASIS,
            'patch_ids': ids, 'count': len(items), 'date': '2027-01-01',
            'approvedBy': 'applied 2027-01-01 by tools/accept/gen_data_waivers.py after it verified each listed defect one by one against the baseline, the candidate and docs/data-audit/fixes.json; owner sign-off of the basis is the decision of 2026-10-05 item 3 already recorded for group DATA',
        })
    for n, d_, cl, reason in (
        ('orientation', '/orientation: key removed', 'INTENTIONAL', 'Same change as the existing entry W-data-manifest: the published "orientation": "landscape" locks an installed PWA to landscape (WCAG 1.3.4); removed on purpose, basis B plan default WP-T0-14 / D-SHELL, deviation row 8.'),
        ('screenshots', '/screenshots: key removed', 'INTENTIONAL', 'The two listed images (screenshots/day1.png, day3.png) are corrupt files that production named in the manifest; they are waived as files (W file entries, group IMG, owner decision 2026-10-19 item 2) and replaced by og/gettysburg-card.jpg, so the manifest no longer lists them.')):
        new.append({'id': 'W-R1h-manifest-' + n, 'kind': 'data-key', 'target': 'manifest.json', 'detail_re': re.escape(d_), 'cause': 'deliberate', 'reason': reason, 'class': cl,
                    'approvalBasis': 'see reason; recorded in DEC-REGRESS-DATA-1', 'date': '2027-01-01', 'approvedBy': 'applied 2027-01-01; basis as stated on the existing entries it follows'})
    print('verified defects:', sum(len(v) for v in groups.values()), 'unverified:', len(bad))
    for b in bad: print('UNVERIFIED', b)
    for w in new: print(' ', w['id'], w['count'] if 'count' in w else 1)
    if a.write:
        allw['waivers'] = keep + new
        open(WAIV, 'w', encoding='utf8').write(json.dumps(allw, indent=1, ensure_ascii=False) + '\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
