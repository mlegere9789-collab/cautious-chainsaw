"""ROW_ARITHMETIC (QC-SWEEP-4, digit scan of all families, part 4): figures of one value that the print adds up.

A figure that the text layer or a reader got wrong shows as a row that does not add. The rule is its own module so that the QC 12 module stays as it was."""
import re


def _int(x):
    return x if isinstance(x, int) and not isinstance(x, bool) else None


def row_arithmetic_findings(lines):
    """{id: message}: ROW_ARITHMETIC. A figure the text layer or a reader got wrong shows as a row that does not add. Every evidence line, whatever its tier or quote_mode, is checked where a printed total and its components
    are both in the value: (1) casualties: officers + enlisted = total of a kind; killed + wounded + missing = value.total (a kind with no figure counts 0, when at least one kind is stated); combined[].officers + enlisted =
    total; value.row against row_columns (aggregate = the other cells; strength identity); (2) guns: the counts of the pieces add to value.total; (3) horses: serviceable + unserviceable = present. A print that does not add
    (the OR27 tables have misprints, and a footnote may add a column the row layout lacks) is accepted when the line carries waive_numbers (image_row lines: the reason) or waive_rules.ROW_ARITHMETIC, and the line
    has then been read on the scan (DIGITS_WAIVER_NOT_SCANNED). BREAKDOWN_SUM covers strength officers + enlisted."""
    out = {}
    for lid, o in lines:
        v = o.get('value') if isinstance(o.get('value'), dict) else None
        if o.get('type') != 'evidence' or v is None:
            continue
        f, msgs = o.get('field'), []
        if f == 'casualties':
            kt, any_kind = {}, False
            for k in ('killed', 'wounded', 'missing'):
                x = v.get(k) if isinstance(v.get(k), dict) else {}
                of, en, tt = _int(x.get('officers')), _int(x.get('enlisted')), _int(x.get('total'))
                if None not in (of, en, tt) and of + en != tt:
                    msgs.append('%s: officers %d + enlisted %d = %d, the figure is %d' % (k, of, en, of + en, tt))
                if tt is not None or of is not None or en is not None:
                    any_kind = True
                kt[k] = tt if tt is not None else (of or 0) + (en or 0)
            tot = _int(v.get('total'))
            comb = [c for c in (v.get('combined') or []) if isinstance(c, dict) and _int(c.get('total')) is not None]
            covered = {k for c in comb for k in (c.get('kinds') or [])}
            if tot is not None and (any_kind or comb):
                parts = sum(x for k, x in kt.items() if k not in covered) + sum(c['total'] for c in comb)
                if parts != tot:
                    msgs.append('killed %d + wounded %d + missing %d%s = %d, value.total is %d' % (kt['killed'], kt['wounded'], kt['missing'], ' (kinds inside a combined figure replaced by it)' if comb else '', parts, tot))
            for c in v.get('combined') or []:
                of, en, tt = _int(c.get('officers')), _int(c.get('enlisted')), _int(c.get('total'))
                if None not in (of, en, tt) and of + en != tt:
                    msgs.append('combined %s: officers %d + enlisted %d = %d, the figure is %d' % ('/'.join(c.get('kinds') or []), of, en, of + en, tt))
            row, cols = v.get('row'), v.get('row_columns')
            if isinstance(row, list) and isinstance(cols, list) and len(row) == len(cols) and 'aggregate' in cols:
                agg = row[cols.index('aggregate')]
                parts = sum((c or 0) for n, c in zip(cols, row) if n != 'aggregate' and _int(c) is not None)
                if _int(agg) is not None and parts != agg:
                    msgs.append('the row cells add to %d, the printed aggregate is %d' % (parts, agg))
        elif f == 'strength':
            row, idn = v.get('row'), v.get('identity')
            if isinstance(row, list) and isinstance(idn, dict) and isinstance(idn.get('sum'), list) and isinstance(idn.get('equals'), int):
                try:
                    cells = [row[k] for k in idn['sum']]
                    eq = row[idn['equals']]
                    if all(_int(c) is not None for c in cells) and _int(eq) is not None and sum(cells) != eq:
                        msgs.append('the row cells %s add to %d, cell %d is %d' % (idn['sum'], sum(cells), idn['equals'], eq))
                except (IndexError, TypeError):
                    pass
        elif f == 'guns':
            ps = v.get('pieces') if isinstance(v.get('pieces'), list) else []
            cs = [_int(p.get('count')) if isinstance(p, dict) else None for p in ps]
            tt = _int(v.get('total'))
            if tt is not None and ps and None not in cs and sum(cs) != tt:
                msgs.append('the pieces add to %d, value.total is %d' % (sum(cs), tt))
        elif f == 'horses':
            pr, sv, un = _int(v.get('present')), _int(v.get('serviceable')), _int(v.get('unserviceable'))
            if None not in (pr, sv, un) and sv + un != pr:
                msgs.append('serviceable %d + unserviceable %d = %d, present is %d' % (sv, un, sv + un, pr))
        if msgs and not isinstance(o.get('waive_numbers'), str):
            out[lid] = 'ROW_ARITHMETIC: ' + '; '.join(msgs) + ': a figure was misread (read the scan), or the print itself does not add (waive_numbers with the reason, and a scan record)'
    return out
