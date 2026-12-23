"""FP5 probe family F1: a note that says the text layer lacks, lost or misreads a row label of a return of casualties (image_row lines) where the layer prints that label (exact or damaged) in the block
of the quote. Candidates only: every hit is read against the layer and the scan (DEC-FP5P-F1).
    python -I tools/bt/fp5_probe_f1.py [--json OUT]"""
import difflib, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C

CLAIM_RX = re.compile(r"(?:lack|lost|loses|lose|misread|misreads|misprint|does not print|do not print|not print|nearest|no label|keeps no|unlabell?ed|without (?:its|a|the) label)", re.I)
ORD_RX = re.compile(r"^(\d+)(st|d|nd|rd|th)\b\s*(.*)$")
EXPECTED_SKIP = re.compile(r"^(?:total|staff|aggregate|grand)", re.I)


def claim_sentences(o):
    """sentences of note, value.note and value.scope that say the layer lacks/loses/misreads a row label"""
    out = []
    for w, t in C.texts(o):
        if w not in ('note', 'value.note', 'value.scope', 'value.detail'):
            continue
        for s in re.split(r'(?<=[.;])\s+', t):
            if re.search(r'\blabels?\b', s, re.I) and CLAIM_RX.search(s):
                out.append(s)
    return out


def _letters(s):
    return re.sub(r'[^a-z]', '', s.lower())


def window(src, o, before=150, after=2600):
    """the layer from just before the quote to the second 'Total' row after it (or `after` characters): the block of the brigade or division"""
    off = o['offset']
    raw = src.raw
    end = min(len(raw), off + after)
    tot = [m.start() for m in re.finditer(r'(?<![A-Za-z])Total(?![A-Za-z])', raw[off:end])]
    if len(tot) >= 2:
        end = off + tot[1] + 300
    return raw[max(0, off - before): end]


def _norm_label(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def find_label(win, label):
    """[(kind, printed)] label printed by the layer in the window. The label is split into its first token (the ordinal, or the first word of a name) and the rest; the layer's tokens must match the rest at 0.75
    or more and the first token at 0.5 or more with the digits of an ordinal agreeing. kind: exact | damaged"""
    lab = label.strip()
    words = lab.split()
    if len(words) < 2 or len(_norm_label(lab)) < 6:
        return []
    first, rest = words[0], ' '.join(words[1:])
    fn, rn = _norm_label(first), _norm_label(rest)
    if len(rn) < 3:
        return []
    k = len(words)
    toks = [(t.group(), t.start()) for t in re.finditer(r'\S+', win)]
    out = []
    for i in range(0, len(toks) - k + 1):
        seg = [t for t, _p in toks[i:i + k]]
        sf, sr = _norm_label(seg[0]), _norm_label(' '.join(seg[1:]))
        if not sr or not sf and not seg[0]:
            continue
        if sf == fn and sr == rn:
            out.append(('exact', ' '.join(seg)))
            continue
        if sf.isalpha() and len(sf) > len(fn) + 2:
            continue                                                    # a word, not a damaged ordinal
        if abs(len(sr) - len(rn)) > 3 or abs(len(sf) - len(fn)) > 3:
            continue
        rr = difflib.SequenceMatcher(None, sr, rn).ratio()
        fr = difflib.SequenceMatcher(None, sf, fn).ratio() if sf else 0
        if rr < 0.75 or fr < 0.5:
            continue
        d1, d2 = re.match(r'\d+', fn), re.match(r'\d+', sf)
        if d1 and d2 and d1.group() != d2.group():
            continue                                                    # another row's label
        out.append(('damaged', ' '.join(seg)))
    return out


def probe():
    hits = []
    for g, ln, o in C.lines():
        if o.get('quote_mode') != 'image_row':
            continue
        cl = claim_sentences(o)
        if not cl:
            continue
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        lab = v.get('label_read')
        if not isinstance(lab, str) or EXPECTED_SKIP.match(lab):
            continue
        src = C.source(o)
        if src is None or not isinstance(o.get('offset'), int):
            continue
        found = find_label(window(src, o), lab)
        if found:
            hits.append({'id': o['id'], 'label_read': lab, 'claim': cl[0][:200], 'printed': found[:6], 'kinds': sorted({k for k, _p in found})})
    return hits


if __name__ == '__main__':
    h = probe()
    import collections
    print(len(h), collections.Counter(k for x in h for k in x['kinds']))
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
