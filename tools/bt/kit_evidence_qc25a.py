"""QC-25 mechanical rules of the kit evidence checker, lane D: the OCR figure-token family (hooked in kit_evidence_check.py beside the QC-24 rules, under --strict).

QC-24 part B read every leaf of OR27-1, OR27-2 and OR27-3 with a second engine and found that the text layer misprints day digits ('3' for '2', '13.45' for '12.45'). The evidence also carries FIGURES (strengths,
casualties, rounds, horses, guns, numbers engaged, page numbers of the notes), read in exact mode from the same layer; only a line with image_read, ocr_corrected or image_row had its digits read on a scan.
Lane D (tools/bt/kit_ocr_figuretoken.py) read every figure token of the quote, the anchors and the as_of_basis texts of every Official Records line of the 26 groups against the scan and wrote the table
GOVERNANCE/horde/ws-kit/qc25/FIGURETOKENS.json (line, token, text layer, scan reading, status). The rules below read that table (both ERROR, in RULE_CODES so that a line can carry a reasoned waiver; without the table
they find nothing):

    FIGURE_TOKEN_MISREAD    a quote, anchor, as_of_basis text or context that holds, at its place in the source, a figure token of the text layer that the table marks misread-by-text-layer (the scan prints another figure),
                            or a value that carries the layer's figure where the quote prints the scan's: the quote is corrected with image_read (quote_mode ocr_corrected), the anchor or the basis text is cut short of
                            the figure, or another passage carries the claim (DEC-QC25A-FIGURETOKENS)
    NOTE_FIGURE_MISREAD     a note, waiver or distinct_basis that cites, in quotation marks or after a verb of printing, a figure of the text layer that the table marks misread in a report or on a page the line cites,
                            when the sentence does not say that the layer misprints it: the figure a source prints is the scan's
"""
import bisect
import difflib
import json
import os
import re

import kit_evidence_qc24b as Q24B
import kit_ocr_figuretoken as FT

CODES = ('FIGURE_TOKEN_MISREAD', 'NOTE_FIGURE_MISREAD', 'CONTEXT_FIGURE_MISREAD')
TABLE = FT.TABLE_PATH

_STATE = {}


def reset():
    _STATE.clear()


def _table(path=None):
    """{part: [(offset, rawlen, leaf, printed_page, layer, layer_sig, scan, status)]} of the places of the table (every status), sorted by offset; {} when the table is not there"""
    p = path or TABLE
    if p in _STATE:
        return _STATE[p]
    out = {}
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = None
    if d:
        seen = set()
        cols = d['columns']
        ix = {c: i for i, c in enumerate(cols)}
        for r in d['rows']:
            key = (r[ix['part']], r[ix['offset']])
            if key in seen or 'image_row locator' in (r[ix['evidence']] or ''):
                continue                  # an image_row quote is a locator (the row is value.row, read on the image): its figures are not relied upon
            seen.add(key)
            layer = r[ix['layer']]
            f = FT.find_figures(layer)
            lsig = f[0][3] if f else FT.signature(layer)
            out.setdefault(r[ix['part']], []).append((r[ix['offset']], r[ix['rawlen']], r[ix['leaf']], r[ix['printed_page']], layer, lsig, r[ix['scan']], r[ix['status']]))
        for m in d.get('misread') or []:                  # the places the table marks misread whatever lines hold them now (a passage cut short of the figure no longer has a row)
            part, off, rawlen, leaf, pr, layer, scan, status = m
            if (part, off) in seen:
                continue
            seen.add((part, off))
            f = FT.find_figures(layer)
            out.setdefault(part, []).append((off, rawlen, leaf, pr, layer, f[0][3] if f else FT.signature(layer), scan, status))
        for k in out:
            out[k].sort()
    _STATE[p] = out
    return out


def misread_index(part, path=None):
    """({offset: row}, sorted offsets) of the places of a part that the table marks misread-by-text-layer"""
    key = ('mis', part, path or TABLE)
    if key not in _STATE:
        rows = [r for r in _table(path).get(part, []) if r[7] == FT.MISREAD_TEXT]
        _STATE[key] = ({r[0]: r for r in rows}, [r[0] for r in rows])
    return _STATE[key]


def _text(part):
    key = ('text', part)
    if key not in _STATE:
        _STATE[key] = FT.DT.text_of(str(part))
    return _STATE[key]


def _norm(t):
    return re.sub(r'\s+', ' ', t or '').strip()


def _pairs(item_text, layer_text):
    """{layer token index: item token index} the figure tokens of an item (quote, anchor, basis text) against those of the layer span it copies, by their digit signatures"""
    it, lt = FT.find_figures(item_text), FT.find_figures(layer_text)
    out = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [t[3] for t in lt], [t[3] for t in it], autojunk=False).get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                out[i1 + k] = j1 + k
    return it, lt, out


def _items(o):
    """[(what, text, offset, layer text or None)]: the passages of a line that copy the text layer"""
    items = []
    q, off = o.get('quote'), o.get('offset')
    if isinstance(q, str) and isinstance(off, int):
        ir = o.get('image_read')
        items.append(('quote', q, off, ir.get('ocr_reading') if isinstance(ir, dict) and isinstance(ir.get('ocr_reading'), str) else None))
    for a in o.get('anchor') or []:
        if isinstance(a, dict) and isinstance(a.get('text'), str) and isinstance(a.get('offset'), int):
            items.append(('anchor', a['text'], a['offset'], None))
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict):
            if isinstance(b.get('text'), str) and isinstance(b.get('offset'), int):
                items.append(('as_of_basis', b['text'], b['offset'], None))
            c = b.get('context')
            if isinstance(c, dict) and isinstance(c.get('text'), str) and isinstance(c.get('offset'), int):
                items.append(('as_of_basis context', c['text'], c['offset'], None))
    return items


def _value_ints(o):
    """the numbers that the quote must carry for the value (kit_evidence_lib.value_numbers) and the other numbers of value.* of three digits or more (a count of men, a strength, a year); a small number of the value
    (an order, a count of companies) is not the quote's figure"""
    s = set()
    try:
        for n in FT.K.value_numbers(o.get('field'), o.get('value')):
            s.add(str(n))
    except Exception:
        pass
    other = set()
    FT._ints(o.get('value'), other)
    return s | {x for x in other if len(x.replace('.', '')) >= 3}


def _located_end(o, text, off):
    """the end offset of an anchor or basis text in its source: the checker's own location of the text at its offset (line-end hyphens and spacing as the source has them); None where the source is not at hand"""
    try:
        import kit_evidence_lib as K
        for h in K.get_source(o.get('source_id')).locate(text):
            if h['start'] == off:
                return h['end']
    except Exception:
        return None
    return None


def support_findings(o, path=None, start=None, end=None):
    """FIGURE_TOKEN_MISREAD for the quote, anchors, basis texts and contexts of an Official Records line (and the value of a corrected quote). start, end: the span of the text layer that the checker found for the quote
    (for an image_read line, that of its ocr_reading; for a plain ocr_corrected line, the fuzzy match)"""
    if o.get('type') != 'evidence':
        return []
    sid = o.get('source_id') or ''
    if not re.match(r'^OR27-[123]$', sid):
        return []
    part = int(sid[5])
    mis, offs = misread_index(part, path)
    if not mis:
        return []
    src = _text(part)
    vals = None
    for what, text, off, layer_override in _items(o):
        if what == 'quote' and (o.get('quote_mode') or 'exact') == 'image_row':
            continue
        layer_text = layer_override
        qend = None
        if what == 'quote' and start is not None and end is not None:
            layer_text = src[start:end]
            off, qend = start, end
        elif layer_text is None:
            qend = _located_end(o, text, off)
            if qend is None:
                qend = Q24B._span_end(src, text, off)
            layer_text = src[off:qend]
        else:
            qend = off + len(layer_text)
        lo, hi = bisect.bisect_left(offs, off), bisect.bisect_left(offs, qend)
        if lo == hi:
            continue
        it, lt, pr = _pairs(text, layer_text)
        for k, (ts, te, shown, sig) in enumerate(lt):
            row = mis.get(off + ts)
            if row is None:
                continue
            j = pr.get(k)
            if j is None:
                continue
            qsig = it[j][3]
            scan = row[6]
            if qsig == sig and sig != scan:
                code = 'CONTEXT_FIGURE_MISREAD' if what.endswith('context') else 'FIGURE_TOKEN_MISREAD'
                return [(code, 'the %s holds "%s" as the text layer prints it at OR27-%d p. %s, but the scan prints "%s" there (qc25/FIGURETOKENS.json, leaf %s, offset %d): %s (DEC-QC25A-FIGURETOKENS)'
                         % (what, shown, part, row[3], scan, row[2], row[0], 'correct the quote with image_read (ocr_corrected)' if what == 'quote' else 'the context is there for the month and the year of a bare day, the figure of the dateline is not used' if code.startswith('CONTEXT') else 'cut the passage short of the figure, or carry the claim by another passage'))]
            if what == 'quote' and qsig == scan and sig != scan:
                if vals is None:
                    vals = _value_ints(o)
                if FT.norm_sig(sig) in vals and FT.norm_sig(scan) not in vals:
                    return [('FIGURE_TOKEN_MISREAD', 'the value carries "%s", the text layer\'s figure at OR27-%d p. %s, but the scan prints "%s" (qc25/FIGURETOKENS.json, leaf %s): the value follows the page (DEC-QC25A-FIGURETOKENS)'
                             % (shown, part, row[3], scan, row[2]))]
    return []


def _sig_spans(sentence):
    """[(shown, sig)] the figure tokens that a sentence puts in quotation marks or after a verb of printing"""
    spans = []
    for rx in Q24B._QUOTED:
        for m in rx.finditer(sentence):
            spans.append(m.group(1))
    for m in Q24B.PRINT_VERB.finditer(sentence):
        spans.append(sentence[m.end():m.end() + 90])
    out, seen = [], set()
    for sp in spans:
        for (_s, _e, shown, sig) in FT.find_figures(sp):
            if sig and (len(FT.norm_sig(sig).replace('.', '')) >= 3 or any(ch in sig for ch in ',.-')) and (sig, shown) not in seen:       # a figure of one or two digits stands for too many readings of a sentence (a brigade's number, a day): three digits or a separator
                seen.add((sig, shown))
                out.append((_norm(shown), sig))
    return out


def _own_places(o, tab, start=None, end=None):
    """the places of the table inside the passages the line itself copies (its quote, anchors, basis texts): a figure that a note cites is the figure of one of them"""
    sid = o.get('source_id') or ''
    if not re.match(r'^OR27-[123]$', sid):
        return []
    part = int(sid[5])
    rows = tab.get(part, [])
    offs = [r[0] for r in rows]
    src = _text(part)
    out = []
    for what, text, off, layer_override in _items(o):
        if what == 'quote' and start is not None and end is not None:
            lo_off, hi_off = start, end
        elif layer_override is not None:
            lo_off, hi_off = off, off + len(layer_override)
        else:
            hi_off = _located_end(o, text, off)
            if hi_off is None:
                hi_off = Q24B._span_end(src, text, off)
            lo_off = off
        out.extend(rows[bisect.bisect_left(offs, lo_off):bisect.bisect_left(offs, hi_off)])
    return out


def note_findings(o, path=None, start=None, end=None):
    """NOTE_FIGURE_MISREAD: a sentence of a note that cites, as printed, a figure of three digits or more (or with a separator) that the table marks misread at every place of that figure in the passages the line copies"""
    if o.get('type') != 'evidence':
        return []
    tab = _table(path)
    if not tab:
        return []
    texts = [t for t in Q24B.free_texts(o) if re.search(r'\d', t)]
    out = []
    own = None
    for text in texts:
        for sent in Q24B.sentences(text):
            if Q24B.ACKNOWLEDGED.search(sent) or not re.search(r'\d', sent):
                continue
            toks = _sig_spans(sent)
            if not toks:
                continue
            if own is None:
                own = _own_places(o, tab, start, end)
            for shown, sig in toks:
                same = [r for r in own if r[5] == sig]
                bad = [r for r in same if r[7] == FT.MISREAD_TEXT and r[6] != sig]
                if bad and len(bad) == len(same):
                    off, rawlen, leaf, pr, layer, lsig, scan, st = bad[0]
                    out.append(('NOTE_FIGURE_MISREAD', 'the note cites "%s" as printed at OR27-%s p. %s, but the scan prints "%s" there (qc25/FIGURETOKENS.json, leaf %s, offset %s): cite what the scan prints, or say that the text layer misprints it (DEC-QC25A-FIGURETOKENS)'
                                % (shown, (o.get('source_id') or '')[5:], pr, scan, leaf, off)))
                    return out
    return out


def line_findings(o, raw=None, start=None, end=None):
    """All line rules of this file for one evidence line: [(code, message)]"""
    if o.get('type') != 'evidence':
        return []
    return note_findings(o, None, start, end) + support_findings(o, None, start, end)
