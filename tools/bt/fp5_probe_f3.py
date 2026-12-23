"""FP5 probe family F3: a note or waiver that cites a page or page range ('OR27-1-R096 pp. 413-415', 'PA-GB-1914-v2 p. 616') that is not where the cited passage stands.
Two tests (candidates only; every hit is read on the scan):
  a) the cited pages of a report citation (OR27-n-Rnnn p. N) must lie inside the extent of the report (first and last printed page of the record);
  b) a quotation in the same sentence of the citation is located in the cited source and the printed page of the quoted offset must lie in the cited pages (a citation of a range counts every page of the range).
    python -I tools/bt/fp5_probe_f3.py [--json OUT]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import kit_evidence_lib as K

REG = K.registry()
PG = r"pp?\.\s*(\d{1,4})(?:\s*(?:-|–|to)\s*(\d{1,4}))?"
OR_RX = re.compile(r"\b(OR27-[123])(?:-(R\d{3}))?([^.;()\[\]]{0,40}?)\b" + PG)
ID_RX = re.compile(r"\b(%s)\b([^.;()\[\]]{0,40}?)\b" % '|'.join(re.escape(i) for i in sorted(REG, key=len, reverse=True) if not i.startswith('OR27') and ':' not in i and i != 'OR-25-1') + PG)
DQ = re.compile(r'"([^"]{10,}?)"')
SQ = re.compile(r"(?<![A-Za-z0-9])'((?:[^']|'(?=[A-Za-z]))+?)'(?![A-Za-z0-9])")


def report_extent(src, rid):
    """(first page, last page) of the report record of an Official Records source, or None"""
    if src.kind != 'or27' or not src.P:
        return None
    for r in src.P.records:
        if r.get('id') == rid:
            a, b = r.get('start_page'), r.get('end_page')
            if isinstance(a, int) and isinstance(b, int) and r.get('start_page_conf') == 'head' and r.get('end_page_conf') == 'head':
                return a, b                                             # an interpolated bound (the tables of organization) is not a page that the volume prints
            return None
    return None


def sentence_around(t, pos, span=(0, 0)):
    a = max(t.rfind('. ', 0, pos), t.rfind('; ', 0, pos), -1) + 1
    cands = [i for i in (t.find('. ', span[1]), t.find('; ', span[1])) if i >= 0]
    b = min(cands) if cands else len(t)
    return a, b


def quotes_in(s):
    """[(start, end, text)] of the quotations of 4 or more words"""
    out = []
    for rx in (DQ, SQ):
        for m in rx.finditer(s):
            q = m.group(1).strip()
            if len(q.split()) >= 4:
                out.append((m.start(), m.end(), q))
    return out


def report_span(src, rid):
    if src.kind != 'or27' or not src.P:
        return None
    for r in src.P.records:
        if r.get('id') == rid:
            return r['start_offset'], r['end_offset']
    return None


def locate_pages(src, q, span=None):
    """printed pages of the occurrences of the quotation (ellipsis pieces of 3 or more words; the longest piece) in the source"""
    pieces = [p.strip(' .,;:') for p in re.split(r'\.\.\.|…|\[[^\]]*\]', q)]
    pieces = [p for p in pieces if len(p.split()) >= 3]
    if not pieces:
        return []
    p = max(pieces, key=len)
    hits = src.locate(p, limit=40)
    if span:
        hits = [h for h in hits if span[0] <= h['start'] < span[1]]
    elif len(hits) > 1:
        return []                                           # a quotation that stands in several places of the volume says nothing about the page
    pages = []
    for h in hits:
        pg = src.page_at(h['start'])[0]
        if pg is not None:
            pages.append(pg)
    return pages


def cites(t):
    """[(start, end, source id, report id, first page, last page)] of the citations of a text"""
    out = []
    for rx, kind in ((OR_RX, 'or'), (ID_RX, 'id')):
        for m in rx.finditer(t):
            if kind == 'or':
                sid, rid, a, b = m.group(1), m.group(2), int(m.group(4)), (int(m.group(5)) if m.group(5) else None)
            else:
                sid, rid, a, b = m.group(1), None, int(m.group(3)), (int(m.group(4)) if m.group(4) else None)
            hi = b if (b is not None and b >= a) else a
            out.append((m.start(), m.end(), sid, rid, a, hi))
    return out


def probe(want_ids=None):
    hits = []
    for g, ln, o in C.lines(None):
        if want_ids and o['id'] not in want_ids:
            continue
        for w, t in C.texts(o):
            cl = cites(t)
            if not cl:
                continue
            for (c0, c1, sid, rid, a, hi) in cl:
                try:
                    src = K.get_source(sid)
                except Exception:
                    continue
                if rid:
                    ext = report_extent(src, rid)
                    if ext and (a < ext[0] or hi > ext[1]):
                        hits.append({'id': o['id'], 'where': w, 'test': 'report_extent', 'cite': t[c0:c1][:100], 'pages': [a, hi], 'report': rid, 'extent': list(ext)})
            for (q0, q1, q) in quotes_in(t):
                # the citation nearest to the quotation, in the same sentence (no full stop between the two)
                best = None
                for (c0, c1, sid, rid, a, hi) in cl:
                    if c0 >= q1:
                        seg = t[q1:c0]                          # the citation follows the quotation: '... 'quote' (OR27-1-R096 p. 414)'
                        bad = re.search(r'[.;]\s|[()]', seg.rstrip(' (,'))
                        d = len(seg)
                    elif c1 <= q0:
                        seg = t[c1:q0]                          # the citation precedes it: 'OR27-1-R096 p. 414: 'quote''; a closed parenthesis between them ends the citation's reach
                        bad = re.search(r'[.;]\s|[()]', seg)
                        d = len(seg)
                    else:
                        continue
                    if bad or d > 140:
                        continue
                    if best is None or d < best[0]:
                        best = (d, sid, rid, a, hi, t[c0:c1])
                if not best:
                    continue
                d, sid, rid, a, hi, ctext = best
                try:
                    src = K.get_source(sid)
                except Exception:
                    continue
                pg = locate_pages(src, q, report_span(src, rid) if rid else None)
                if pg and not any(a <= p <= hi for p in pg):
                    hits.append({'id': o['id'], 'where': w, 'test': 'quote_page', 'cite': ctext[:100], 'pages': [a, hi], 'quote': q[:100], 'quote_pages': sorted(set(pg))})
    return hits


if __name__ == '__main__':
    h = probe()
    print(len(h), len({x['id'] for x in h}))
    for x in h:
        print(json.dumps(x, ensure_ascii=False)[:420])
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
