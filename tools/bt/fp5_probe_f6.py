"""FP5 probe family F6: a note or waiver that names the wrong rank, division, brigade or report for a man or a unit. Candidates only (every hit is read on the scan).
  a) 'Colonel Young's letter': the rank before the surname of the author of the line's own report (the record of the Official Records names rank and author) differs from the printed rank;
  b) 'Third Brigade of the Second Division': the ordinal of the division (or corps) named after a brigade (division) differs from the division (corps) that the unit id of the line carries (us-2c-1d-... = Second Corps, First Division).
    python -I tools/bt/fp5_probe_f6.py [--json OUT]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import kit_evidence_lib as K

RANKS = [('Brigadier-General', 'gen'), ('Brigadier General', 'gen'), ('Brig. Gen.', 'gen'), ('Major-General', 'gen'), ('Major General', 'gen'), ('Maj. Gen.', 'gen'), ('Lieutenant-General', 'gen'), ('Lieut. Gen.', 'gen'),
         ('General', 'gen'), ('Gen.', 'gen'), ('Lieutenant-Colonel', 'ltcol'), ('Lieutenant Colonel', 'ltcol'), ('Lieut. Col.', 'ltcol'), ('Lieut.-Col.', 'ltcol'), ('Colonel', 'col'), ('Col.', 'col'),
         ('Major', 'maj'), ('Maj.', 'maj'), ('Captain', 'capt'), ('Capt.', 'capt'), ('First Lieutenant', 'lt'), ('Second Lieutenant', 'lt'), ('Lieutenant', 'lt'), ('Lieut.', 'lt'), ('Surgeon', 'surg'), ('Surg.', 'surg')]
RANK_RX = '|'.join(re.escape(r) for r, _c in sorted(RANKS, key=lambda x: -len(x[0])))
RANK_CLASS = dict(RANKS)
ORD = {'first': 1, '1st': 1, 'second': 2, '2d': 2, '2nd': 2, 'third': 3, '3d': 3, '3rd': 3, 'fourth': 4, '4th': 4, 'fifth': 5, '5th': 5, 'sixth': 6, '6th': 6, 'seventh': 7, '7th': 7,
       'eighth': 8, '8th': 8, 'ninth': 9, '9th': 9, 'tenth': 10, '10th': 10, 'eleventh': 11, '11th': 11, 'twelfth': 12, '12th': 12}
ORD_RX = '|'.join(sorted(ORD, key=len, reverse=True))


def rank_class(s):
    s = (s or '').strip()
    for r, c in sorted(RANKS, key=lambda x: -len(x[0])):
        if s.lower().startswith(r.lower()):
            return c
    return None


def report_author(src, rid):
    if src is None or src.kind != 'or27' or not src.P:
        return None
    for r in src.P.records:
        if r.get('id') == rid:
            return r.get('rank'), r.get('author')
    return None


def rank_hits():
    hits = []
    for g, ln, o in C.lines():
        rid = o.get('report_id')
        if not rid or not str(rid).startswith('OR27'):
            continue
        src = C.source(o)
        ra = report_author(src, rid)
        if not ra or not ra[1]:
            continue
        rank, author = ra
        rc = rank_class(rank)
        sur = re.sub(r'[^A-Za-z\' -]', '', author.split()[-1]) if author.split() else ''
        if not rc or len(sur) < 3:
            continue
        for w, t in C.texts(o):
            for m in re.finditer(r"\b(%s)\s+(?:[A-Z]\.\s*)*%s\b" % (RANK_RX, re.escape(sur)), t):
                c2 = RANK_CLASS.get(m.group(1))
                if c2 and c2 != rc and not (rc == 'gen' and c2 == 'gen'):
                    ctx = t[max(0, m.start() - 60): m.end() + 60].replace('\n', ' ')
                    hits.append({'id': o['id'], 'where': w, 'test': 'rank', 'text': m.group(0), 'report_rank': rank, 'author': author, 'context': ctx})
    return hits


def unit_div_corps(uid):
    """(corps, division) numbers from a unit id like us-2c-1d-zook-...; None when the id does not carry them"""
    m = re.match(r'^(?:us|cs)-(\d+)c-(\d+)d-', uid or '')
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def division_hits():
    hits = []
    rx = re.compile(r"\b(%s)\s+Brigade,?\s+(?:of\s+)?(?:the\s+)?(%s)\s+Division" % (ORD_RX, ORD_RX), re.I)
    for g, ln, o in C.lines():
        if not g.startswith(('us-', 'army-')):
            continue
        uids = [o.get('unit_id'), o.get('parent_unit_id')] + list(o.get('unit_ids') or [])
        dcs = {(unit_div_corps(u) or (None, None)) for u in uids if u} - {(None, None)}
        if len(dcs) != 1:
            continue
        dc = next(iter(dcs))
        uid = [u for u in uids if u and unit_div_corps(u)][0]
        for w, t in C.texts(o):
            for m in rx.finditer(t):
                d = ORD.get(m.group(2).lower())
                if d and d != dc[1]:
                    hits.append({'id': o['id'], 'where': w, 'test': 'division', 'text': m.group(0), 'unit': uid, 'context': t[max(0, m.start() - 80): m.end() + 80].replace('\n', ' ')})
    return hits


if __name__ == '__main__':
    h = rank_hits() + division_hits()
    print(len(h), len({x['id'] for x in h}))
    for x in h:
        print(x['id'], x['test'], '|', x['text'], '|', x.get('report_rank') or x.get('unit'), x.get('author') or '', '|', x['context'][:170])
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)


# ---- c) '<Name>'s report (OR27-1-R109 p. 436)': the surname before the citation must be the author of the cited report (or the unit or place of its heading)
CITE_RX = re.compile(r"([A-Z][A-Za-z'\u2019-]+)(?:'s|\u2019s|')?\s+(?:own\s+|first\s+|second\s+|supplemental\s+|brigade\s+|regimental\s+|battalion\s+|division\s+|battery\s+|letter\s+)?(?:report|reports|letter|statement|dispatch)\b[^.;()\[\]]{0,50}?\(?\b(OR27-[123])-(R\d{3})\b")


def report_hits():
    hits = []
    for g, ln, o in C.lines(None):
        for w, t in C.texts(o):
            for m in CITE_RX.finditer(t):
                sur, sid, rid = re.sub(r"(?:'s|\u2019s|'|\u2019)$", '', m.group(1)), m.group(2), m.group(3)
                try:
                    src = K.get_source(sid)
                except Exception:
                    continue
                ra = report_author(src, '%s-%s' % (sid, rid))
                if not ra or not ra[1]:
                    continue
                if sur in ('The', 'This', 'That', 'His', 'Its', 'Their', 'Same', 'Each', 'No', 'One', 'Second', 'First', 'Supplemental', 'Brigade', 'Division', 'Regiment', 'Colonel', 'General', 'Captain', 'Major', 'Lieutenant'):
                    continue
                rec = None
                for r in src.P.records:
                    if r.get('id') == '%s-%s' % (sid, rid):
                        rec = r
                        break
                hay = ' '.join(str(rec.get(k) or '') for k in ('author', 'toc_text', 'body_title', 'unit_scope')).lower()
                key = re.sub(r"[^a-z]", '', sur.lower())
                if key and key not in re.sub(r"[^a-z ]", '', hay).replace(' ', ''):
                    hits.append({'id': o['id'], 'where': w, 'test': 'report', 'text': m.group(0)[:100], 'surname': sur, 'record': '%s %s' % (ra[0], ra[1]), 'context': t[max(0, m.start() - 40): m.end() + 40].replace('\n', ' ')})
    return hits


if __name__ == '__main__' and '--reports' in sys.argv:
    hh = report_hits()
    print(len(hh), len({x['id'] for x in hh}))
    for x in hh:
        print(x['id'], '|', x['text'], '| record:', x['record'])
