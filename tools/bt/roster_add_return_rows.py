#!/usr/bin/env python3
"""Adds the kit evidence lines for the strength of two units of Army headquarters that the roster merge added (DEC-RECON-ROSTER-3), read from the Abstract from returns of the Army of the Potomac, 30 June 1863 (OR27-1-R008, p. 151).

    python3 -I tools/bt/roster_add_return_rows.py            append the lines (idempotent: a line whose id exists is left alone)
    python3 -I tools/bt/roster_add_return_rows.py --check    exit 1 when a line is missing

The abstract prints, for 30 June, one row for the "Provost-guard (Patrick)" (84 officers and 1,445 men present for duty, aggregate present 1,787) and one for the "Signal Corps (Norton)" (6 officers, aggregate present 6), beside the
rows of the corps that the kit pass read from the same page (us-art-reserve-horse:0187 to 0189, us-1c:0138, ...). The text layer detaches the figures from the rows, so they were read from the scan (pdf page 175, 300 dpi, checked by eye); the officers column of the block sums to the printed total of 6,629 (50 + 84 + 40 + 2 + 6 + 759 + 968 + 831 + 837 + 1,031 + 603 + 541 + 773 + 104), which is the identity of the lines. The lines have the form of the lines of the corps rows: a men figure
(enlisted only, the officers a member of the value), an officers-only figure, the aggregate present. Each row has the same date, source, page and anchor as the corps rows of the same block (the heading "JUNE 30, 1863."). Nothing is invented: a
number that the scan does not print is not in a line (the Signal Corps' men cell and the General Headquarters' men cell print dots)."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FILE = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', 'army-hq.jsonl')
ANCHOR = [{'text': 'JUNE 30, 1863.', 'offset': 525516}]
COLS = ['present_for_duty_officers', 'present_for_duty_men', 'aggregate_present']
IDENT = {'sum': 'officers column of the block: 50 + 84 + 40 + 2 + 6 + 759 + 968 + 831 + 837 + 1,031 + 603 + 541 + 773 + 104', 'equals': 6629}


def lines():
    out = []
    n = 231
    for unit, label, label_read, scope, officers, men, agg, offset, quote in (
        ('us-aop-hq-provost', 'Provost-guard (Patrick)', 'Provost-guard (Patrick)', 'Provost-guard (Patrick), the command of the Provost-Marshal-General', 84, 1445, 1787, 525790, 'Provost-guard (Patrick)'),
        ('us-aop-hq-signal', 'Signal Corps (Norton)', 'Signal Corps (Norton)', 'Signal Corps (Norton)', 6, None, 6, 525790, 'Provost-guard (Patrick)'),
    ):
        row = [officers, men, agg]
        note_row = ('Abstract from returns of the Army of the Potomac (OR27-1-R008, p. 151), the row "%s" of the return of 30 June. The OCR detaches the figures from the rows, so they were read from the scan (pdf page 175, 300 dpi); the columns are present '
                    'for duty (officers, men) and aggregate present. The officers column of the block adds up to the printed total 6,629. ' % label)
        if men is None:
            note_row += 'The men cell of the row prints dots (no figure): only the officers present for duty and the aggregate present are lines. The text layer does not print the label of this row in the block of 30 June (it prints the label in the blocks of 10 and 20 June and the figures detached): the quote is the label of the row above it in the block (which the scan prints directly above), the anchor is the label of the same row in the block of 20 June, and the row is read from the scan.'
        anchor = ANCHOR + ([{'text': 'Signal Corps (Norton)', 'offset': 524723}] if unit == 'us-aop-hq-signal' else [])
        base = {'type': 'evidence', 'unit_id': unit, 'field': 'strength', 'tier': 'documented', 'as_of': '1863-06-30', 'source_id': 'OR27-1', 'part': 1, 'report_id': 'OR27-1-R008', 'printed_page': 151, 'offset': offset, 'quote': quote,
                'quote_mode': 'image_row', 'image': {'pdf_page': 175, 'dpi': 300}, 'anchor': anchor}
        specs = []
        if men is not None:
            specs.append(('present_for_duty', {'low': men, 'high': men, 'men': 'enlisted_only', 'scope': scope, 'row': row, 'row_columns': COLS, 'label_read': label_read, 'enlisted': men, 'officers': officers}, 'The figure is the printed cell of men present for duty (officers are a separate cell).'))
        specs.append(('present_for_duty', {'low': officers, 'high': officers, 'men': 'officers_only', 'scope': scope, 'row': row, 'row_columns': COLS, 'label_read': label_read, 'officers': officers}, 'The figure is the printed cell of officers present for duty.'))
        specs.append(('aggregate_present', {'low': agg, 'high': agg, 'men': 'aggregate' if men is not None else 'officers_and_men', 'scope': scope, 'row': row, 'row_columns': COLS, 'label_read': label_read}, 'The figure is the printed aggregate present' + ('.' if men is not None else ' (of a row whose men cell is empty: the officers are all that is present).')))
        for basis, value, tail in specs:
            o = dict(base, id='army-hq:%04d' % n, basis=basis, value=value, note=note_row + tail)
            out.append(o)
            n += 1
    return out


def main(argv):
    have = set()
    for ln in open(FILE, encoding='utf-8'):
        if ln.strip():
            have.add(json.loads(ln).get('id'))
    miss = [o for o in lines() if o['id'] not in have]
    if '--check' in argv:
        print('%d line(s) missing' % len(miss))
        return 1 if miss else 0
    if miss:
        text = open(FILE, encoding='utf-8').read()
        if not text.endswith('\n'):
            text += '\n'
        text += '\n'.join(json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in miss) + '\n'
        with open(FILE, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    print('roster_add_return_rows: %d line(s) added' % len(miss))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
