"""FP6 probe family G2: a sentence that says the OCR / text layer lacks, lost, misses or misreads a row label or heading where the layer prints that label (cs-cav:0152/0292/0293, cs-anderson:0077/0082/0086,
cs-heth:0061/0072/0075, cs-cav:0120-0144, us-5c:0149 ...). FP5P_ROW_LABEL_PRINTED (fp5_probe_f1) tests only the ordinal-labelled rows whose claim names THIS row; it misses
  - a label whose ordinal the layer damages ("]3th Pennsylvania Reserves" for 12th: the digits differ),
  - a row whose label is 'Total ...' (SKIP_LABEL_RX), a battery, battalion or division heading (no ordinal),
  - a claim about the page in general ('lacks most row labels', 'lost many row labels') where the layer prints most of the labels of the page,
  - the claim that the layer 'lost' a label that it prints as a fragment ('Tlllnnia').
This script lists, per line with such a claim sentence, what the layer prints in the block of the quote, and says why FP5P does not fire. Candidates only; every hit is read against the layer and the scan.
    python -I tools/bt/fp6_probe_g2.py [--json OUT] [--why]
"""
import difflib, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import fp5_probe_f1 as F1

CLAIM_RX = re.compile(r"\b(?:lacks?|lacking|lost|loses?|misses|omits?|drops?|dropped|has no|keeps no|prints no|no label|no heading|without (?:its|a|the) label|does not (?:print|keep|give)|do not print|not print\w*|misreads?|misread|no row label|illegible|unreadable)\b", re.I)
LABELWORD_RX = re.compile(r"\b(?:row labels?|labels?|headings?|division labels?|brigade headings?|captions?)\b", re.I)
LAYER_RX = re.compile(r"\b(?:OCR|text layer|layer)\b", re.I)
GENERAL_RX = re.compile(r"\b(?:most|many|some|several|three|four|five|two|first (?:four|three|rows)|labels of|row labels|division labels|the labels|these pages|runs the row labels together)\b", re.I)
OCR_DIGIT = str.maketrans({'l': '1', 'I': '1', ']': '1', '[': '1', '|': '1', '!': '1', 'i': '1', 'O': '0', 'o': '0', 'S': '5', 'B': '8', 'Z': '2', 'G': '6', 'T': '7'})
ORD_RX = re.compile(r"^(\d+)(st|d|nd|rd|th)\b\s*(.*)$")


def sentences(o):
    out = []
    for w, t in C.texts(o):
        if w not in ('note', 'value.note', 'value.scope', 'value.detail', 'waive_rules.TIER_UNIT') and not w.startswith('waive'):
            continue
        for s in re.split(r'(?<=[.;])\s+', t):
            if LAYER_RX.search(s) and CLAIM_RX.search(s) and LABELWORD_RX.search(s) and not re.search(r"\bprints (?:the )?(?:label|labels|row labels)\b", s, re.I):
                out.append((w, s))
    return out


def _alnum(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def _num_of(tok):
    """digits of an ordinal token read through the layer's digit confusions: ']3th' -> '13', 'llth' -> '11', 'Stith' -> None"""
    m = re.match(r"^([\]\[|!lI1-9OSBZGTt]{1,3})(?:st|nd|rd|th|d|h|lh|tli)?[,.*']?$", tok, re.I)
    if not m:
        return None
    return m.group(1).translate(OCR_DIGIT)


def _dist1(a, b):
    if not a or not b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    short, long_ = (a, b) if len(a) < len(b) else (b, a)
    return any(long_[:i] + long_[i + 1:] == short for i in range(len(long_)))


def ordinal_damaged_match(win, label):
    """[(kind, printed)] the layer prints the label with a damaged ordinal token ('llth Georgia', ']3th Pennsylvania Reserves' for 12th: a token with a non-digit character in its number part, or a number that
    is one digit off after the digit confusions), and the words after the ordinal match the label at 0.8. A clean ordinal of another number ('12th Alabama' in the block of the 10th Alabama) is another row."""
    m = ORD_RX.match(label.strip())
    if not m:
        return []
    num, suf, rest = m.group(1), m.group(2), m.group(3)
    rn = _alnum(rest)
    if len(rn) < 4:
        return []
    out = []
    toks = [t for t in re.finditer(r'\S+', win)]
    k = len(rest.split())
    for i in range(len(toks) - k):
        first = toks[i].group()
        if len(first) > 6:
            continue
        clean = re.match(r"^\d+(?:st|nd|rd|th|d)$", first)
        if clean:
            continue
        n2 = _num_of(first)
        damaged_digits = bool(re.search(r"[^0-9]", re.match(r"^[^a-z]*", first, re.I).group())) if n2 else False
        if n2 is None or not (n2 == num or _dist1(n2, num)):
            continue
        if not damaged_digits and n2 != num:
            continue
        seg = ' '.join(t.group() for t in toks[i + 1:i + 1 + k])
        sr = _alnum(seg)
        if abs(len(sr) - len(rn)) > 3:
            continue
        if difflib.SequenceMatcher(None, sr, rn).ratio() >= 0.8:
            out.append(('ordinal_damaged', first + ' ' + seg))
    return out


def window(src, o, before=200, after=3200):
    return F1.window(src, o, before, after)


def printed_in_block(src, o, lab):
    """[(kind, printed)] label printed in the block of the quote"""
    win = window(src, o)
    found = F1.find_label(win, lab) if len(lab.split()) >= 2 else []
    found = list(found) + ordinal_damaged_match(win, lab)
    return found


def labels_of_page(src, group_lines, page, rid):
    """{id: found?} for the image_row lines of one printed page of one report: does the layer (page window) print the label_read of each row"""
    res = {}
    for o in group_lines:
        if o.get('printed_page') != page or o.get('report_id') != rid or o.get('quote_mode') != 'image_row':
            continue
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        lab = v.get('label_read')
        if not isinstance(lab, str) or F1.EXPECTED_SKIP.match(lab) or not isinstance(o.get('offset'), int):
            continue
        res[o['id']] = bool(printed_in_block(src, o, lab))
    return res


HEAD_RX = re.compile(r"(?:[A-Z][\w'\u2019^`.\-]*\s+){0,2}(?:Brigade|brigade|BRIGADE|Division|division|DIVISION|Corps|CORPS)\b")
TOTAL_RX = re.compile(r"(?<![A-Za-z])Tota[lJ1I](?![a-z])")


def total_in_block(src, o):
    """the layer text from the quote to the next brigade or division heading (max 2400 characters) and the 'Total' tokens it holds: [(offset, snippet)]"""
    off = o['offset']
    raw = src.raw
    start = off + max(len(o.get('quote') or ''), 5)
    seg = raw[start:start + 420]                                # a damaged heading ('Bngade') is not found by HEAD_RX: the block of one brigade is a few hundred characters
    m = HEAD_RX.search(seg)
    cut = m.start() if m else len(seg)
    blk = seg[:cut]
    out = []
    for t in TOTAL_RX.finditer(blk):
        after = blk[t.end():t.end() + 14]
        if re.match(r"\W*(?:\d|[a-z]\d)", after):
            continue                                           # the label is followed by figures: FP2D3_TOTAL_LABEL_PRINTED reads that case
        out.append((start + t.start(), re.sub(r'\s+', ' ', blk[max(0, t.start() - 60):t.start() + 40])))
    return out, len(blk)


def probe():
    hits = []
    by_page = collections.defaultdict(list)
    allines = {}
    for g, ln, o in C.lines():
        allines[o['id']] = o
        if o.get('quote_mode') == 'image_row' and o.get('report_id'):
            by_page[(o.get('source_id'), o.get('report_id'), o.get('printed_page'))].append(o)
    pagecache = {}
    for g, ln, o in C.lines():
        ss = sentences(o)
        if not ss:
            continue
        src = C.source(o)
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        lab = v.get('label_read') if isinstance(v.get('label_read'), str) else None
        row = {'id': o['id'], 'quote_mode': o.get('quote_mode'), 'label_read': lab, 'sentences': [s[:200] for _w, s in ss][:2], 'why': []}
        if src is None or not isinstance(o.get('offset'), int) or not getattr(src, 'raw', None):
            continue
        general = any(GENERAL_RX.search(s) for _w, s in ss)
        if lab and not F1.EXPECTED_SKIP.match(lab) and not general:
            f = printed_in_block(src, o, lab)
            if f:
                row['why'].append(('specific_label_printed', f[:3]))
        if lab and re.match(r'(?i)^(?:total|aggregate|grand)', lab) and not general:
            tt, n = total_in_block(src, o)
            if tt:
                row['why'].append(('total_label_in_block', tt[0]))
        if general and o.get('quote_mode') == 'image_row':
            key = (o.get('source_id'), o.get('report_id'), o.get('printed_page'))
            if key not in pagecache:
                pagecache[key] = labels_of_page(src, by_page[key], key[2], key[1])
            pr = pagecache[key]
            if pr:
                nfound = sum(1 for x in pr.values() if x)
                most = re.search(r'\bmost\b', ' '.join(x[1] for x in ss), re.I)
                if nfound >= max(2, (0.6 if most else 0.85) * len(pr)):
                    row['why'].append(('general_claim_page_prints_most', '%d of %d labels of the page' % (nfound, len(pr))))
        if row['why']:
            hits.append(row)
    return hits


if __name__ == '__main__':
    h = probe()
    cnt = collections.Counter(w[0] for x in h for w in x['why'])
    print(len(h), 'lines', dict(cnt))
    for x in h:
        print(x['id'], x['quote_mode'], x['label_read'], '|', x['why'][0][0], str(x['why'][0][1])[:80], '|', x['sentences'][0][:110])
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
