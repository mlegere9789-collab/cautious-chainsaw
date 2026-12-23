"""FP5 probe family F5: a check string or note whose arithmetic is false: every 'a + b + c = S' and 'S (a + b + c)' of the checks[] and of the texts of a line, evaluated.
    python -I tools/bt/fp5_probe_f5.py"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C

NUM = r"\d{1,3}(?:,\d{3})+|\d+"
TERM = r"(?:%s)" % NUM
SUM = r"(%s(?:\s*\+\s*(?:%s)){1,14})" % (TERM, TERM)
EQ_RX = re.compile(SUM + r"\s*=\s*(%s)(?![\d,]*\d*\.\d)(?!\s*[+*/×x-]\s*\d)" % NUM)
REV_RX = re.compile(r"(?<![\w,.+=-])(%s)\s*=\s*" % NUM + SUM)
PAREN_RX = re.compile(r"(?<![\w,.+=-])(%s)\s*\(\s*(?:[a-zA-Z' ,.;:-]{0,40}?)%s\s*\)" % (NUM, SUM))


def _n(s):
    return int(s.replace(',', ''))


def sums(text):
    """[(expression, stated, computed)] for the false and the true sums of one text"""
    out = []
    for m in EQ_RX.finditer(text):
        if text[:m.start()].rstrip().endswith('+'):
            continue                                                    # the tail of a longer sum ('1 of the Staff row + 133 + 28 = 200')
        terms = [_n(t) for t in re.findall(NUM, m.group(1))]
        out.append((m.group(0), _n(m.group(2)), sum(terms)))
    for m in REV_RX.finditer(text):
        if text[m.end():].lstrip().startswith(('+', '=')):
            continue
        terms = [_n(t) for t in re.findall(NUM, m.group(2))]
        out.append((m.group(0), _n(m.group(1)), sum(terms)))
    return out


COL_RX = re.compile(r"\b(killed|wounded|missing|captured|aggregate|total|present)\b[ _]*(officers?|enlisted|men)?", re.I)
SUM_COL_RX = re.compile(SUM + r"(?:\s*=\s*(%s))?\s*(?:\(\s*)?(killed|wounded|missing|captured or missing)\s+(officers?|enlisted|men)" % NUM, re.I)
LABEL_SUM_RX = re.compile(r"(killed|wounded|missing|captured or missing)\s+(officers?|enlisted|men)\s+" + SUM + r"(?:\s*=\s*(%s))?" % NUM, re.I)


def cell(v, kind, who):
    """value.row cell of the column named by kind (killed / wounded / missing) and who (officers / enlisted); None when the row has no such column"""
    row, cols = v.get('row'), v.get('row_columns')
    if not (isinstance(row, list) and isinstance(cols, list) and len(row) == len(cols)):
        return 'nocol'
    kind = 'missing' if kind.lower().startswith(('captured', 'missing')) else kind.lower()
    who = 'officers' if who.lower().startswith('officer') else 'enlisted'
    for c, x in zip(cols, row):
        if c in ('%s_%s' % (kind, who),):
            return 0 if x is None else x
    return 'nocol'


def column_sums(o):
    """[(expression, sum, cell, column)] of the sums of the checks that name a kind and a column of the row"""
    out = []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for ch in (o.get('checks') or []):
        if not isinstance(ch, str):
            continue
        for m in SUM_COL_RX.finditer(ch):
            terms = [_n(t) for t in re.findall(NUM, m.group(1))]
            c = cell(v, m.group(3), m.group(4))
            out.append((m.group(0), sum(terms), c, '%s %s' % (m.group(3), m.group(4))))
        for m in LABEL_SUM_RX.finditer(ch):
            terms = [_n(t) for t in re.findall(NUM, m.group(3))]
            c = cell(v, m.group(1), m.group(2))
            out.append((m.group(0), sum(terms), c, '%s %s' % (m.group(1), m.group(2))))
    return out


def probe():
    hits = []
    for g, ln, o in C.lines(None):
        items = [('checks', c) for c in (o.get('checks') or []) if isinstance(c, str)] + [(w, t) for w, t in C.texts(o)]
        for w, t in items:
            for expr, stated, comp in sums(t):
                if stated != comp:
                    hits.append({'id': o['id'], 'where': w, 'expr': expr, 'stated': stated, 'computed': comp})
        for expr, sm, c, col in column_sums(o):
            if c != 'nocol' and sm != c:
                hits.append({'id': o['id'], 'where': 'checks/column', 'expr': expr, 'stated': c, 'computed': sm, 'column': col})
    return hits


if __name__ == '__main__':
    h = probe()
    print(len(h))
    for x in h:
        print(x['id'], x['where'], '|', x['expr'][:140], '| stated', x['stated'], 'computed', x['computed'])
