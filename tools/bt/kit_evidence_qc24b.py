"""QC-24 mechanical rules of the kit evidence checker, part B: the OCR day-token family (hooked in kit_evidence_check.py beside the QC-24 rules, under --strict).

QC 24's second reader (qc24/second/s4.families.json, family 1) found that the text layer of OR27-1 prints '3' for the scan's '2' in a recurring pattern ('July 3' for 'July 2', 'the 3d' for 'the 2d', 'July 3 and 3'
for 'July 2 and 3') and that fifteen evidence lines rested on such a token; two decisions (DEC-QC23C-NOLOSSDAY, DEC-QC23-ONEDAYREGT) used two of them as premises. Part B read EVERY leaf of OR27-1, OR27-2 and OR27-3
with a second engine (tools/bt/kit_ocr_daytoken.py), settled the tokens that the engines disagreed on or that the second engine could not parse by re-reads and by eye, and wrote the table to
GOVERNANCE/horde/ws-kit/qc24/DAYTOKENS.json (leaf, token, text layer, scan reading, status). The rules below read that table (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver; without the table
they find nothing):

    NOTE_DAYTOKEN_MISREAD     a note, waiver or distinct_basis that cites, in quotation marks or after a verb of printing ('prints', 'reads', 'gives', 'dates'), a day token of the text layer that the table marks as misread
                              in a report the line cites or holds (the report of its own quote, a report named by its id, a page named by number), when the sentence does not say that the layer misprints it
                              ('the OCR prints', 'the scan reads', 'text layer'): the day a source prints is the scan's (DEC-QC24B-DAYTOKENS)
    SUPPORT_DAYTOKEN_MISREAD  a quote, anchor, as_of_basis text or context that holds a token of the text layer that the table marks as misread, at its place in the source: the quote is corrected with image_read
                              (quote_mode ocr_corrected), the anchor or the context is cut short of the token, or another passage carries the claim (DEC-QC24B-DAYTOKENS)
"""
import os
import re

import kit_evidence_rules as RU

CODES = ('NOTE_DAYTOKEN_MISREAD', 'SUPPORT_DAYTOKEN_MISREAD', 'CONTEXT_DAYTOKEN_MISREAD')

# a sentence that names the misprint is no citation of the wrong day
ACKNOWLEDGED = re.compile(r"(?i)\b(?:scan|scanned|OCR|text layer|misprint\w*|misread\w*|misprinted|reads? (?:for|as)|printed as)\b")
PRINT_VERB = re.compile(r"(?i)\b(?:prints?|printed|reads?|gives?|dates?|dated|states?|says?|names?|puts?|has|have|show(?:s|ed)?)\b")
_QUOTED = [re.compile(r'"([^"]{2,400})"'), re.compile(r"(?<![\w])'([^']{2,300})'(?![\w])"), re.compile(r'\u201c([^\u201d]{2,400})\u201d')]
_PAGE = re.compile(r"(?i)\b(?:OR27-(?P<part>[123])\b[^.;()]{0,25}?)?\bpp?\.\s*(?P<a>\d{1,4})(?:\s*[-\u2013]\s*(?P<b>\d{1,4}))?")
_REPORT = re.compile(r"\b(?:OR27-(?P<part>[123])-)?R(?P<n>\d{3})\b")

_STATE = {}


def _dt():
    if 'dt' not in _STATE:
        import kit_ocr_daytoken as DT
        _STATE['dt'] = DT
    return _STATE['dt']


def _probe():
    if 'P' not in _STATE:
        import kit_day_probe as P
        _STATE['P'] = P
        _STATE['rec'] = {}
        for part, L in P.or27_records().items():
            for s, e, rid, title, toc, kind in L:
                _STATE['rec'][rid] = (part, s, e)
    return _STATE['P']


def _norm(t):
    return re.sub(r'\s+', ' ', t or '').strip()


# ------------------------------------------------------------------------------------------------------------------------------
def free_texts(o):
    """[text]: the free text of a line that states what a source prints: note, waiver reasons, distinct_basis, and the note or detail of its value"""
    out = []
    for k in ('note', 'distinct_basis', 'waive_numbers'):
        if isinstance(o.get(k), str):
            out.append(o[k])
    wr = o.get('waive_rules')
    if isinstance(wr, dict):
        out.extend(v for v in wr.values() if isinstance(v, str))

    def walk(x):
        if isinstance(x, dict):
            for k, y in x.items():
                if k in ('note', 'detail') and isinstance(y, str):
                    out.append(y)
                else:
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(o.get('value'))
    return out


def sentences(text):
    return [s for s in re.split(r'(?<=[.;])\s+(?=[A-Z"\u201c\'])', text) if s.strip()]


def cited_spans(o, text):
    """[(part, start, end)] offset ranges of the text layer that the line cites: the report of its own quote (OR27 sources), the reports it names by id, and the pages (printed) it names"""
    P = _probe()
    out = []
    sid = o.get('source_id') or ''
    own_part = int(sid[5]) if re.match(r'^OR27-[123]$', sid) else None
    if own_part and isinstance(o.get('offset'), int):
        r = P.record_at(own_part, o['offset'])
        if r:
            out.append(('report', own_part, r[0], r[1]))
    for m in _REPORT.finditer(text):
        part = int(m.group('part')) if m.group('part') else own_part
        rid = 'OR27-%d-R%s' % (part, m.group('n')) if part else None
        if rid and rid in _STATE['rec']:
            pt, s, e = _STATE['rec'][rid]
            out.append(('report', pt, s, e))
    for m in _PAGE.finditer(text):
        part = int(m.group('part')) if m.group('part') else own_part
        if not part:
            continue
        a = int(m.group('a'))
        b = int(m.group('b') or a)
        out.append(('page', part, a, b))
    return out


def rows_in(spans, dt):
    """the table rows (any status) inside the cited spans"""
    rows = []
    seen = set()
    for kind, part, a, b in spans:
        for r in dt.table().get(part, []):
            off, rawlen, leaf, pr, cls, layer, scan, st, key = r
            if kind == 'report':
                ok = off is not None and a <= off < b
            else:
                ok = isinstance(pr, int) and a <= pr <= b
            if ok and (part, off, layer) not in seen:
                seen.add((part, off, layer))
                rows.append((part,) + r)
    return rows


def quoted_tokens(sentence, dt):
    """[(shown, key, cls)] the day tokens that a sentence puts in quotation marks or after a verb of printing"""
    spans = []
    for rx in _QUOTED:
        for m in rx.finditer(sentence):
            spans.append(m.group(1))
    for m in PRINT_VERB.finditer(sentence):
        spans.append(sentence[m.end():m.end() + 90])
    out, seen = [], set()
    for sp in spans:
        for s, e, cls, key, shown in dt.find_tokens(sp):
            if (key, shown) not in seen:
                seen.add((key, shown))
                out.append((_norm(shown), key, cls))
    return out


def note_findings(o):
    if o.get('type') != 'evidence':
        return []
    dt = _dt()
    if not dt.table():
        return []
    texts = [t for t in free_texts(o) if re.search(r'\d', t)]
    if not texts:
        return []
    out = []
    for text in texts:
        sents = sentences(text)
        spans = None
        for sent in sents:
            if ACKNOWLEDGED.search(sent) or not re.search(r'\d', sent):
                continue
            toks = quoted_tokens(sent, dt)
            if not toks:
                continue
            if spans is None:
                spans = cited_spans(o, text)
            if not spans:
                continue
            rows = rows_in(spans, dt)
            for shown, key, cls in toks:
                same = [r for r in rows if r[9] == key]
                bad = [r for r in same if r[8] in dt.MISREAD]
                if bad and len(bad) == len(same):
                    p, off, rawlen, leaf, pr, c, layer, scan, st, _k = bad[0]
                    out.append(('NOTE_DAYTOKEN_MISREAD', 'the note cites "%s" as printed at OR27-%d p. %s, but the scan prints "%s" there (qc24/DAYTOKENS.json, leaf %d, offset %s): cite what the scan prints, or say that the text layer misprints it (DEC-QC24B-DAYTOKENS)'
                                % (shown, p, pr, scan, leaf, off)))
                    return out
    return out


def support_findings(o):
    """SUPPORT_DAYTOKEN_MISREAD: a quote, an anchor, an as_of_basis text or context of an OR27 line that holds a misread token at its place"""
    if o.get('type') != 'evidence':
        return []
    sid = o.get('source_id') or ''
    if not re.match(r'^OR27-[123]$', sid):
        return []
    dt = _dt()
    if not dt.table():
        return []
    part = int(sid[5])
    mis = dt.misread_rows(part)
    if not mis:
        return []
    import bisect
    offs = [r[0] if r[0] is not None else -1 for r in mis]
    items = []
    if isinstance(o.get('quote'), str) and isinstance(o.get('offset'), int):
        items.append(('quote', o['quote'], o['offset']))
    for a in o.get('anchor') or []:
        if isinstance(a, dict) and isinstance(a.get('text'), str) and isinstance(a.get('offset'), int):
            items.append(('anchor', a['text'], a['offset']))
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict):
            if isinstance(b.get('text'), str) and isinstance(b.get('offset'), int):
                items.append(('as_of_basis', b['text'], b['offset']))
            c = b.get('context')
            if isinstance(c, dict) and isinstance(c.get('text'), str) and isinstance(c.get('offset'), int):
                items.append(('as_of_basis context', c['text'], c['offset']))
    src = dt.text_of(str(part))
    for what, text, off in items:
        n = _norm(text)
        end = _span_end(src, text, off)
        lo = bisect.bisect_left(offs, off)
        hi = bisect.bisect_right(offs, end)
        for r in mis[lo:hi]:
            if r[0] is None or r[0] + (r[1] or 0) > end + 1 or not _norm(r[5]):
                continue
            if re.search(r'(?<![\w])' + re.escape(_norm(r[5])) + r'(?![\w])', n):
                code = 'CONTEXT_DAYTOKEN_MISREAD' if what.endswith('context') else 'SUPPORT_DAYTOKEN_MISREAD'
                return [(code, 'the %s holds "%s" as the text layer prints it at OR27-%d p. %s, but the scan prints "%s" (qc24/DAYTOKENS.json, leaf %d): %s (DEC-QC24B-DAYTOKENS)'
                         % (what, _norm(r[5]), part, r[3], r[6], r[2], 'the context quotes the dateline for the month and the year only; the day of the dateline is not used' if code.startswith('CONTEXT') else
                            'correct the quote with image_read (ocr_corrected), cut the anchor or the basis text short of the token, or carry the claim by another passage'))]
    return []


def _span_end(src, text, off):
    """the offset at which the text of a quote, an anchor or a basis item ends in the source: the text is matched whitespace-flexibly (and across a line-end hyphen) from its offset"""
    parts = []
    t = _norm(text)
    for i, ch in enumerate(t):
        if ch == ' ':
            parts.append(r'\s+')
        else:
            parts.append(re.escape(ch))
            if i + 1 < len(t) and ch.isalpha() and t[i + 1].isalpha():
                parts.append(r'(?:-\s+)?')
    m = re.compile(''.join(parts)).match(src, off)
    return m.end() if m else off + int(len(text) * 1.5) + 80


def line_findings(o):
    """All line rules of this file for one evidence line: [(code, message)]"""
    if o.get('type') != 'evidence':
        return []
    return note_findings(o) + support_findings(o)
