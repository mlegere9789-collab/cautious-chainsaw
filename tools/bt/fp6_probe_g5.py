"""FP6 probe family G5: a printed total of a return of casualties that does not equal its rows where the note is silent (DEC-QC21-PRINTSUM; cs-mclaws:0097/0102/0108; cs-hood:0100 regiment sum 498 vs 499 with the Staff row).
For every image_row line whose label_read starts with 'Total' (a brigade, division or corps total row of a return), the rows of the lines of the same report and page whose unit is a child of the total's unit
(units of groups.json: parent) are summed column by column (value.row against value.row_columns; None counts 0) and compared with the printed total row. A total is tested when every child unit that has a
line on that page has been summed (a child with no line leaves the sum incomplete: reported as 'partial'). The line is a candidate when the sums differ and its text does not say so (a sentence of the note or a waiver
with 'does not', 'differ', 'not the sum', 'add to', 'sum' and the printed or the computed figure).
    python -I tools/bt/fp6_probe_g5.py [--json OUT] [--partial]
"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import kit_evidence_lib as K

SAYS_RX = re.compile(r"\b(?:does not (?:add|equal|tally|agree)|do not (?:add|equal|tally)|not the sum|differs?|difference|disagree\w*|add(?:s|ed)? (?:to|up)|sums?\b|summing|the rows? (?:add|give)|printed total|staff|tally|exceeds?|short of)\b", re.I)


def cells(o):
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    row, cols = v.get('row'), v.get('row_columns')
    if isinstance(row, list) and isinstance(cols, list) and len(row) == len(cols):
        return dict(zip(cols, row))
    return None


def probe():
    _d, uidx = K.unit_index()
    lines = [o for g, n, o in C.lines() if o.get('quote_mode') == 'image_row']
    by_page = collections.defaultdict(list)
    for o in lines:
        by_page[(o.get('source_id'), o.get('report_id'), o.get('printed_page'))].append(o)
    kids = collections.defaultdict(list)                  # unit id -> child unit ids
    for uid, (g, u) in uidx.items():
        if u.get('parent'):
            kids[u['parent']].append(uid)
    hits = []
    for key, ls in by_page.items():
        for t in ls:
            v = t.get('value') if isinstance(t.get('value'), dict) else {}
            lab = v.get('label_read')
            if not isinstance(lab, str) or not re.match(r'(?i)^total', lab):
                continue
            tc = cells(t)
            if not tc:
                continue
            child_ids = set(kids.get(t.get('unit_id'), []))
            rows = {}
            for o in ls:
                if o is t or o.get('unit_id') not in child_ids:
                    continue
                c = cells(o)
                if c and list(c) == list(tc) and not re.match(r'(?i)^total', (o.get('value') or {}).get('label_read') or ''):
                    rows.setdefault(o['unit_id'], o)
            if len(rows) < 2:
                continue
            sums = {k: sum((cells(o).get(k) or 0) for o in rows.values()) for k in tc}
            diff = {k: (sums[k], tc[k] or 0) for k in tc if sums[k] != (tc[k] or 0)}
            complete = len(rows) == len([k for k in child_ids if (uidx.get(k) and uidx[k][1].get('leaf', True))])
            text = C.alltext(t)
            says = bool(SAYS_RX.search(text))
            if diff:
                hits.append({'id': t['id'], 'label': lab, 'rows': sorted(o['id'] for o in rows.values()), 'diff': diff, 'complete': complete, 'note_says': says})
    return hits


if __name__ == '__main__':
    h = probe()
    sel = [x for x in h if (x['complete'] and not x['note_says']) or '--partial' in sys.argv]
    print(len(h), 'differences;', len([x for x in h if x['complete']]), 'with every child summed;', len([x for x in h if x['complete'] and not x['note_says']]), 'with a silent note')
    for x in sel:
        print(x['id'], x['label'], x['diff'], 'complete' if x['complete'] else 'partial', 'says' if x['note_says'] else 'SILENT', len(x['rows']), 'rows')
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
