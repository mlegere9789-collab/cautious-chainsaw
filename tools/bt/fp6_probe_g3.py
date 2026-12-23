"""FP6 probe family G3: an ocr_corrected quote with no image_read whose correction replaces a name, figure, ordinal or number word that the line states (the FP4C3 rule FP4C3_NAME_QUOTE_NO_IMAGE_READ
covers OR27-1 only: `o.get('source_id') == 'OR27-1'`). This script applies the same test (kit_evidence_fp2c3._name_image_read_ok: every change of the token diff between the layer's reading at the offset and the quote is a
change that image_read can carry) to every ocr_corrected line of the 26 groups and every source, and separates
  - lines whose note names the correction (the layer's word and the scan's, a declared exception of DEC-QC25A-FORMALISE: the plain mode with a note) from
  - lines whose note does not (a note that is silent about the correction, or the bare template).
Candidates only; each hit is read at 300 dpi.
    python -I tools/bt/fp6_probe_g3.py [--json OUT]
"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import kit_evidence_lib as K
import kit_evidence_fp2c3 as C3


def probe():
    hits = []
    for g, ln, o in C.lines():
        if o.get('quote_mode') != 'ocr_corrected' or 'image_read' in o or not isinstance(o.get('offset'), int):
            continue
        try:
            src = K.get_source(o.get('source_id'), C.declared())
        except Exception:
            src = None
        if src is None:
            continue
        try:
            ok = C3._name_image_read_ok(o, src)
        except Exception as e:
            ok = False
        if ok:
            hits.append({'id': o['id'], 'source_id': o.get('source_id'), 'quote': (o.get('quote') or '')[:100], 'note': (o.get('note') or '')[:240]})
    return hits


if __name__ == '__main__':
    h = probe()
    print(len(h), collections.Counter(x['source_id'] for x in h).most_common(12))
    for x in h:
        print(x['id'], x['source_id'], '|', x['quote'][:70], '|', x['note'][:120])
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)


def changes(o, src, radius=300):
    """[(ocr token, printed token, type)] of the token diff between the layer's reading at the offset and the corrected quote"""
    import bisect
    import kit_evidence_digitread as DR
    r = src.fuzzy(o['quote'], o['offset'], radius=radius)
    if not r:
        return None
    k = bisect.bisect_left(src.nmap, r['start'])
    e = bisect.bisect_right(src.nmap, r['end'] - 1)
    ocr = src.ntext[k:e].strip()
    return DR.token_diff(ocr, o['quote'])


def unnamed(hits_only=True):
    """the G3 hits whose note does not name every corrected token (the layer's word or the scan's, as a substring of the whole text of the line)"""
    out = []
    byid = {}
    for g, ln, o in C.lines():
        byid[o['id']] = o
    for x in probe():
        o = byid[x['id']]
        src = K.get_source(o.get('source_id'), C.declared())
        text = C.alltext(o)
        miss = []
        for a, b, t in changes(o, src) or []:
            if t != 'replace':
                continue
            if re.sub(r'[\W_]', '', a).casefold() == re.sub(r'[\W_]', '', b).casefold():
                continue
            if a not in text and b not in text:
                miss.append((a, b))
            elif a not in text or b not in text:
                miss.append((a, b, 'one side'))
        out.append({'id': o['id'], 'unnamed': miss})
    return out


def _core(t):
    return re.sub(r'^[^A-Za-z0-9]+|[^A-Za-z0-9]+$', '', t)


def _named(a, b, text):
    """the text names the correction: the layer's token or the scan's token (marks at the ends ignored, each word of a multi-word change) stands in the text of the line"""
    split = lambda t: [w for w in re.split(r'[^A-Za-z0-9]+', t) if len(w) >= 3]
    ta, tb = split(a), split(b)
    if a.rstrip().endswith('-') and re.search(r'hyphen', text, re.I):
        return True                                            # a name broken at the line end: the note says that the scan prints it across two lines
    wa = [w for w in ta if w not in tb]
    wb = [w for w in tb if w not in ta]
    if not wa and not wb:
        return True
    return all(w in text for w in wa) if wa else all(w in text for w in wb)


def unnamed_all():
    """every ocr_corrected line without image_read (any source) whose note (whole text of the line) names neither the layer's word nor the scan's for a replaced token of the token diff"""
    out = []
    for g, ln, o in C.lines():
        if o.get('quote_mode') != 'ocr_corrected' or 'image_read' in o or not isinstance(o.get('offset'), int):
            continue
        try:
            src = K.get_source(o.get('source_id'), C.declared())
            ch = changes(o, src)
        except Exception:
            ch = None
        if ch is None:
            out.append({'id': o['id'], 'unnamed': None})
            continue
        text = C.alltext(o)
        miss = []
        for a, b, t in ch:
            if t != 'replace' or re.sub(r'[\W_]', '', a).casefold() == re.sub(r'[\W_]', '', b).casefold():
                continue
            if not _named(a, b, text):
                miss.append((a, b))
        out.append({'id': o['id'], 'unnamed': miss})
    return out
