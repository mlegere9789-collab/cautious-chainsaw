#!/usr/bin/env python3
"""Writes cannonade-ledger.json: one row per battery or battalion whose report was read for the Great Cannonade of 3 July, with what the report PRINTS (quote, report, printed page, character offset in the pinned OCR text) and what the record does with it
(a played window with its tier and pieces, or a gap with its reason).  Read-only on the record: python3 -I build_ledger.py [--root DIR] [--check]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1]) if '--root' in sys.argv else os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
REC = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'gun-fire-record.json'), encoding='utf-8'))
D3 = (30 + 3 - 1) * 1440
q = lambda s: {'report_id': s['report_id'], 'printed_page': s['printed_page'], 'quote': s['quote'], 'role': s['role'], 'offset': s.get('offset'), 'part': s.get('part')}
rows = {}
for w in REC['windows']:
    if not (w['day'] == 3 and w['from_min'] is not None and w['from_min'] >= D3 + 13 * 60 and w['to_min'] <= D3 + 15 * 60 and w['sources']): continue
    u = w['units'][0]; r = rows.setdefault(u, {'unit': u, 'outcome': 'played', 'windows': [], 'quotes': {}})
    r['windows'].append({'id': w['id'], 'alt': w['alt'], 'conflict': w['conflict'], 'from': w['from_iso'], 'to': w['to_iso'], 'tier': w['tier'], 'start_tier': w['start_tier'], 'end_tier': w['end_tier'], 'start_basis': w['start_basis'], 'end_basis': w['end_basis'], 'pieces': w.get('play_pieces') or 'every piece present (whole battery)', 'partial': w.get('partial')})
    for s in w['sources']: r['quotes'][s['report_id'] + '|' + s['quote']] = q(s)
for g in REC['gaps']:
    r = rows.setdefault(g['unit'], {'unit': g['unit'], 'outcome': 'gap', 'windows': [], 'quotes': {}}); r.update({'guns_drawn': g['guns'], 'gap_kind': g['kind'], 'gap_why': g['why'], 'reports_read': g['reports_read']})
    for s in g['sources']: r['quotes'][s['report_id'] + '|' + s['quote']] = q(s)
for g in REC['gaps_inside_windowed_batteries']:
    r = rows.setdefault(g['unit'], {'unit': g['unit'], 'outcome': 'played-or-windowed', 'windows': [], 'quotes': {}}); r['gap_inside'] = g['why']
out = {'schema': 'cannonade-ledger-1', 'decision': 'DEC-CIN16-VISUAL-14', 'built_from': 'app/data/gun-fire-record.json (after step 7.95)', 'rows': [dict(r, quotes=list(r['quotes'].values())) for r in sorted(rows.values(), key=lambda r: (r['outcome'], r['unit']))]}
out['counts'] = {k: sum(1 for r in out['rows'] if r['outcome'] == k) for k in ('played', 'gap', 'played-or-windowed')}
text = json.dumps(out, indent=1, ensure_ascii=False) + '\n'; p = os.path.join(HERE, 'cannonade-ledger.json')
if '--check' in sys.argv: sys.exit(0 if os.path.exists(p) and open(p, encoding='utf-8').read() == text else 1)
open(p, 'w', encoding='utf-8', newline='\n').write(text); print('cannonade-ledger.json', len(out['rows']), 'rows', out['counts'])
