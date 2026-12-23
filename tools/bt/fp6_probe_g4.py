"""FP6 probe family G4: an offset or a quote that sits in the wrong row or the wrong entry of a table (cs-johnson:0063: the offset is the '1' inside Hoke's '21st North Carolina' where the line is Steuart's
1st North Carolina; us-5c:0143, us-art-reserve-horse:0119; cs-art-2c:0103: the quote starts with the figure of the row above).
Three tests (candidates only; each is read against the layer block and the scan):
  T1 the offset starts inside a word (the character before it is a letter or a digit that the quote's first character continues: '1st' inside '21st'),
  T2 an image_row quote that is a row label (an ordinal, a name, no figures) whose label differs from value.label_read: another ordinal (after the layer's digit confusions) or a different name,
  T3 an image_row quote that starts with a bare figure group before its label (the aggregate of the row above run into this row's label).
    python -I tools/bt/fp6_probe_g4.py [--json OUT]
"""
import difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import fp6_probe_g2 as G2

ORD = re.compile(r"^(\S{1,5}?)(st|nd|rd|th|d)\b\s+(.*)$", re.I)


def t1(o, src):
    off = o.get('offset')
    q = o.get('quote') or ''
    if not isinstance(off, int) or off < 1 or not q or not getattr(src, 'raw', None):
        return None
    prev = src.raw[off - 1]
    if prev.isalnum() and q[0].isalnum():
        return 'the offset starts inside a word: %r before %r' % (src.raw[max(0, off - 12):off], q[:20])
    return None


def _num(tok):
    t = tok.translate(G2.OCR_DIGIT)
    return t if t.isdigit() else None


def t2(o):
    if o.get('quote_mode') != 'image_row':
        return None
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lab, q = v.get('label_read'), (o.get('quote') or '').strip()
    if not isinstance(lab, str) or re.match(r'(?i)^(total|aggregate|grand)', lab) or re.search(r'\d{2,}\s+\d', q):
        return None
    ml, mq = re.match(r"^(\d+)(?:st|nd|rd|th|d)\b\s*(.*)$", lab), ORD.match(q)
    if not (ml and mq) or len(q.split()) > 6:
        return None
    nl, nq = ml.group(1), _num(mq.group(1))
    if nq is None:
        return None
    rest_l, rest_q = re.sub(r'[^a-z]', '', ml.group(2).lower()), re.sub(r'[^a-z]', '', mq.group(3).lower())
    same_name = difflib.SequenceMatcher(None, rest_l, rest_q).ratio() >= 0.7
    if same_name and nq != nl and abs(int(nq) - int(nl)) >= 1 and not (len(nq) == len(nl) and sum(a != b for a, b in zip(nq, nl)) <= 1 and mq.group(1) != nq):
        return 'quote label %r is %s of the same name, the line says %r' % (q[:40], nq, lab)
    if not same_name and len(rest_l) >= 5 and len(rest_q) >= 5:
        return 'quote label %r names another unit than label_read %r' % (q[:40], lab)
    return None


def t3(o):
    if o.get('quote_mode') != 'image_row':
        return None
    q = (o.get('quote') or '').strip()
    m = re.match(r"^(\d[\d,.]*)\s+(?:\d[\d,.]*\s+)*(?=[A-Za-z])", q)
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    lab = v.get('label_read')
    if m and isinstance(lab, str) and not re.match(r'(?i)^total', q):
        rest = q[m.end():]
        if re.match(r"^(?:\d+(?:st|nd|rd|th|d)|[A-Z][a-z]+)\b", rest) and not re.match(r"^\d+(?:st|nd|rd|th|d)\b", q):
            return 'the quote starts with the figures %r of the row above, then %r' % (m.group().strip(), rest[:30])
    return None


def probe():
    hits = []
    for g, ln, o in C.lines():
        src = C.source(o)
        r = []
        if src is not None:
            a = t1(o, src)
            if a:
                r.append(('T1', a))
        for name, fn in (('T2', t2), ('T3', t3)):
            a = fn(o)
            if a:
                r.append((name, a))
        if r:
            hits.append({'id': o['id'], 'tests': r, 'quote': (o.get('quote') or '')[:70]})
    return hits


if __name__ == '__main__':
    h = probe()
    print(len(h))
    for x in h:
        print(x['id'], x['tests'], '|', x['quote'])
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
