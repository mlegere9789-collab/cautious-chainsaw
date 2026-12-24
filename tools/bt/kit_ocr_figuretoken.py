"""QC-25 lane D (DEC-QC25A-FIGURETOKENS): the OCR figure-token family, closed over every figure of the evidence of the 26 groups that rests on a held scan.

QC-24 part B (kit_ocr_daytoken.py) read every leaf of OR27-1, OR27-2 and OR27-3 with a second engine and found that the text layer misprints the DAY digits ('3' for '2', '13.45' for '12.45', 'June 38', 'the 20th'
for 'the 29th'). The evidence lines also carry FIGURES (strengths, casualties, rounds, horses, guns, numbers engaged, page numbers of the notes) that were read in exact mode from the same text layer: only a line with
image_read, ocr_corrected or image_row had its digits read on a scan (DEC-OCR-DIGIT). This tool generalises the day-token tool to every figure of every evidence line:

    figure token   a whitespace-delimited word of the text layer that holds a digit ('1,100', '6.30', '2d', '16th', '3-inch', '1SG3', 'G84'), trimmed of enclosing punctuation. The comparison key is its digit signature:
                   the digits with the thousands commas and decimal points that stand between digits ('1,100', '6.30'); the letters of the word do not decide.
    regions        for a line of an Official Records source (OR27-1, OR27-2, OR27-3: the three volumes of which a scan PDF is held and that the page tools render): the span of the text layer that the quote covers
                   (for an image_read line: the text layer's own words that the quote corrects), the spans of its anchors, the spans of the texts and contexts of its as_of_basis. The notes (note, value.note, value.detail,
                   waivers) and value.* are the line's own words: their figures are tied to the regions' tokens by digits, and what they cite that no region holds is listed as 'cited' (not located), not read.
    reading        the leaf is rendered at 300 dpi (grey) and the region's lines are cropped (box found from the second engine's cached full-leaf read, kit_ocr_daytoken.py read) and read with tesseract (psm 6 at
                   two scales); the engine's words are aligned with the layer's by their letters and digits (difflib on the compact strings) and each layer token gets the engine word that stands at its place
    status         agree                   the engine reads the same digits at the same place
                   misread-by-text-layer   the page prints another figure than the layer (settled by eye on a 300 dpi crop, or, machine only, by the engine and two re-reads against the layer)
                   misread-by-engine       the engine and the layer disagree and the page prints the layer's figure (settled by eye, or by two re-reads that give the layer's figure)
                   unsettled               neither (the eye could not tell, or the place could not be read)
    A disagreement or an unsettled token that a line's value depends on (a number of value.*, of as_of, or that a note cites) is read by eye on a 300 dpi crop (qc25/figuretoken-dispositions.json: id -> [verdict,
    reading]); machine-only agreement counts as settled.

Usage (heavy; one process at a time, under tools/horde/memcap.py):
    python -I tools/bt/kit_ocr_figuretoken.py spans                 regions and layer tokens of every line of the 26 groups -> tmp/figuretoken/spans.json
    python -I tools/bt/kit_ocr_figuretoken.py read   [--worker I/N]  the second engine's reading of every region -> tmp/figuretoken/read/
    python -I tools/bt/kit_ocr_figuretoken.py compare               tokens vs engine words -> tmp/figuretoken/table.json
    python -I tools/bt/kit_ocr_figuretoken.py triage                disagreements re-read at other scales and crops
    python -I tools/bt/kit_ocr_figuretoken.py sheets                contact sheets of the crops to settle by eye -> tmp/figuretoken/sheets/
    python -I tools/bt/kit_ocr_figuretoken.py build                 table + dispositions -> qc25/FIGURETOKENS.json
    python -I tools/bt/kit_ocr_figuretoken.py verify                recompute the text-layer side of FIGURETOKENS.json from the source texts
Nothing under docs/ is written except by `build` (and the dispositions by hand)."""
import argparse, bisect, collections, glob, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import kit_ocr_daytoken as DT
import kit_evidence_lib as K

EV = K.EV
WS = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit')
Q25 = os.path.join(WS, 'qc25')
WORK = os.path.join(ROOT, 'tmp', 'figuretoken')
TABLE_PATH = os.path.join(Q25, 'FIGURETOKENS.json')
DISP_PATH = os.path.join(Q25, 'figuretoken-dispositions.json')
DPI = 300
ENV = dict(os.environ, OMP_THREAD_LIMIT='1', LC_ALL='C')
PARTS = {'OR27-1': '1', 'OR27-2': '2', 'OR27-3': '3'}
MISREAD_TEXT = 'misread-by-text-layer'
MISREAD_ENGINE = 'misread-by-engine'
STATUSES = ('agree', MISREAD_TEXT, MISREAD_ENGINE, 'unsettled')

jload, jsave = DT.jload, DT.jsave


# ------------------------------------------------------------------------------------------------------------------------------
# figure tokens
_WORD = re.compile(r'\S+')
_TRIM = '()[]{}"\'\u2018\u2019\u201c\u201d;:!?*|'


def trim_word(w):
    """(word trimmed of enclosing punctuation and of a trailing full stop or comma, offset of the trimmed word's first character in w)"""
    a, b = 0, len(w)
    while a < b and w[a] in _TRIM + '.,-':
        a += 1
    while b > a and w[b - 1] in _TRIM + '.,-':
        b -= 1
    return w[a:b], a


def signature(word):
    """the digit signature of a word: its digits, with the commas, full stops and hyphens that stand between two digits ('1,100', '6.30', '2-3'); '' when the word holds no digit"""
    out, n = [], len(word)
    for i, ch in enumerate(word):
        if ch.isdigit():
            out.append(ch)
        elif ch in ',.-\u2013\u2014' and 0 < i < n - 1 and word[i - 1].isdigit() and word[i + 1].isdigit() and out:
            out.append('-' if ch in '\u2013\u2014' else ch)
    return ''.join(out)


def find_figures(text):
    """[(start, end, shown, sig)] the figure tokens of a text: a whitespace-delimited word that holds a digit, trimmed of enclosing punctuation. A word that runs two figures together with a hyphen or a dash
    ('2-3', '1861-65') is one token. Only the digits decide the comparison."""
    out = []
    for m in _WORD.finditer(text):
        w = m.group(0)
        if not re.search(r'\d', w):
            continue
        t, a = trim_word(w)
        if not re.search(r'\d', t):
            continue
        out.append((m.start() + a, m.start() + a + len(t), t, signature(t), w))
    merged = []
    for tok in out:
        if merged:
            ps, pe, pt, psig, pw = merged[-1]
            s, e, t, sig, w = tok
            gap = text[pe:s]
            # '6. 30 p. m.' and '1, 100' are one figure that the layer (or the engine) breaks after the stop or the comma
            if gap in ('. ', ', ') and pw.endswith(gap[0]) and re.fullmatch(r'\d{1,2}', psig) and ((gap[0] == '.' and re.fullmatch(r'\d{2}', sig)) or (gap[0] == ',' and re.fullmatch(r'\d{3}', sig))) and re.fullmatch(r'\d+', t):
                merged[-1] = (ps, e, text[ps:e], psig + gap[0] + sig, w)
                continue
        merged.append(tok)
    return [(s, e, t, sig) for (s, e, t, sig, _w) in merged]


# ------------------------------------------------------------------------------------------------------------------------------
# stage spans: the regions of every line
def group_files():
    for f in sorted(glob.glob(os.path.join(EV, '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        yield os.path.basename(f)[:-6], f


def _locate_exact(src, text, off):
    for h in src.locate(text):
        if h['start'] == off:
            return h['start'], h['end']
    return None


def line_regions(o, src):
    """[{'kind': quote|anchor|as_of_basis|context, 'start', 'end', 'text'}] the spans of the text layer that a line rests on (raw offsets of the source text); [] where a region cannot be located"""
    out = []
    q, off = o.get('quote'), o.get('offset')
    mode = o.get('quote_mode') or 'exact'
    sp = None
    if isinstance(q, str) and isinstance(off, int):
        if isinstance(o.get('image_read'), dict) and isinstance(o['image_read'].get('ocr_reading'), str):
            sp = _locate_exact(src, o['image_read']['ocr_reading'], off)
        elif mode == 'ocr_corrected':
            sp = _locate_exact(src, q, off)
            if sp is None:
                fz = src.fuzzy(q, off)
                if fz and abs(fz['start'] - off) <= 80:
                    sp = (fz['start'], fz['end'])
        else:
            sp = _locate_exact(src, q, off)
    if sp:
        out.append({'kind': 'quote', 'start': sp[0], 'end': sp[1]})
    for a in o.get('anchor') or []:
        if isinstance(a, dict) and isinstance(a.get('text'), str) and isinstance(a.get('offset'), int):
            s = _locate_exact(src, a['text'], a['offset'])
            if s:
                out.append({'kind': 'anchor', 'start': s[0], 'end': s[1]})
    for b in o.get('as_of_basis') or []:
        if not isinstance(b, dict):
            continue
        if isinstance(b.get('text'), str) and isinstance(b.get('offset'), int):
            s = _locate_exact(src, b['text'], b['offset'])
            if s:
                out.append({'kind': 'as_of_basis', 'start': s[0], 'end': s[1]})
        c = b.get('context')
        if isinstance(c, dict) and isinstance(c.get('text'), str) and isinstance(c.get('offset'), int):
            s = _locate_exact(src, c['text'], c['offset'])
            if s:
                out.append({'kind': 'context', 'start': s[0], 'end': s[1]})
    return out


def stage_spans(a):
    """regions of the lines of the 26 groups: tmp/figuretoken/spans.json {line id: {group, source_id, regions: [...], located: n of m}}"""
    res = {}
    skipped = collections.Counter()
    for g, f in group_files():
        srcs = {}
        declared = {}
        lines = []
        for ln in open(f, encoding='utf-8'):
            if ln.strip():
                lines.append(json.loads(ln))
        for o in lines:
            if o.get('type') == 'source':
                declared[o['id']] = o
        for o in lines:
            if o.get('type') != 'evidence':
                continue
            sid = o.get('source_id')
            if not sid:
                skipped['no source (derived or procedural)'] += 1
                continue
            if sid not in PARTS:
                skipped['source %s' % ('declared' if sid in declared else sid)] += 1
                continue
            if sid not in srcs:
                srcs[sid] = K.get_source(sid)
            regs = line_regions(o, srcs[sid])
            n_expected = 1 + len(o.get('anchor') or []) + sum(1 + (1 if isinstance(b, dict) and isinstance(b.get('context'), dict) else 0) for b in o.get('as_of_basis') or [])
            res[o['id']] = {'group': g, 'source_id': sid, 'regions': regs, 'expected': n_expected}
    jsave(os.path.join(WORK, 'spans.json'), res)
    nreg = sum(len(v['regions']) for v in res.values())
    miss = sum(v['expected'] - len(v['regions']) for v in res.values())
    print('lines %d, regions %d (not located %d), skipped %s' % (len(res), nreg, miss, dict(skipped)))


# ------------------------------------------------------------------------------------------------------------------------------
# stage read: the second engine over the regions
def leaf_starts(part):
    lt = DT.leaf_texts(part)
    ls = sorted((v[0], l) for l, v in lt.items())
    return lt, [o for o, _l in ls], [l for _o, l in ls]


def segments_of(part, start, end, lt, starts, leaves):
    """[(leaf, abs start, abs end)] the pieces of the span [start, end) of the text layer, one per leaf"""
    out = []
    a = bisect.bisect_right(starts, start) - 1
    b = bisect.bisect_right(starts, max(start, end - 1)) - 1
    for k in range(max(0, a), b + 1):
        leaf = leaves[k]
        lo, txt = lt[leaf][0], lt[leaf][1]
        s, e = max(start, lo), min(end, lo + len(txt))
        if e > s:
            out.append((leaf, s, e))
    return out


def window_of(txt, s, e):
    """[ws, we) the span widened to whole lines of the leaf's layer text (offsets relative to the leaf)"""
    ws = txt.rfind('\n', 0, s) + 1
    we = txt.find('\n', e)
    we = len(txt) if we < 0 else we
    # two lines more on each side give the aligner something to hold on to at the edges
    ws2 = txt.rfind('\n', 0, max(0, ws - 1)) + 1
    we2 = txt.find('\n', min(len(txt), we + 1))
    we2 = len(txt) if we2 < 0 else we2
    return ws2, we2


def crop_box(part, leaf, ws, we, cd, lt):
    """pixel box (300 dpi grey render) of the printed lines that hold the layer window [ws, we) of the leaf: the engine's cached full-leaf read locates the place; the crop takes whole lines"""
    box = DT.locate_box(part, leaf, ws, max(1, we - ws))
    if not box:
        return None
    sc = DPI / float(cd.get('dpi') or DPI)
    ymid = [((w[3] + w[5] / 2.0) * sc, w) for w in cd['words']]
    y0, y1 = box[1], box[3]
    xs = [w[2] * sc for yy, w in ymid if y0 - 3 <= yy <= y1 + 3] + [(w[2] + w[4]) * sc for yy, w in ymid if y0 - 3 <= yy <= y1 + 3]
    if xs:
        box = [int(min(xs + [box[0]])), box[1], int(max(xs + [box[2]])), box[3]]
    return [int(v) for v in box]


VARIANTS = (('A', 6, 1.5), ('B', 6, 2.5), ('C', 4, 2.0))      # (name, tesseract psm, scale): A is the first reading; B and C are read for a segment where A and the layer disagree


def is_table(wtxt, res):
    """True for a window of tabular text: most of its characters belong to figure tokens or the first reading cannot place most of its tokens"""
    toks = find_figures(wtxt)
    nchar = sum(t[1] - t[0] for t in toks)
    bad = sum(1 for r in res if r[2] != 'agree')
    return len(res) >= 3 and (nchar > 0.35 * max(1, len(wtxt.replace('\n', '').replace(' ', ''))) or bad > 0.5 * len(res))


def read_crop(im, box, psm, scale, pad=14):
    from PIL import Image
    W, H = im.size
    x0, y0, x1, y1 = box
    c = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)))
    c = c.resize((max(1, int(c.size[0] * scale)), max(1, int(c.size[1] * scale))), Image.LANCZOS)
    return DT._tess_words(c, psm)


_STOP = {'the', 'and', 'of', 'in', 'at', 'to', 'on', 'by', 'for', 'with', 'from', 'was', 'were', 'had', 'has', 'that', 'this', 'which', 'one', 'two', 'men', 'out', 'all', 'but', 'not', 'are', 'its', 'his', 'her', 'who', 'killed', 'wounded', 'missing', 'total', 'aggregate'}


def _alpha_words(text):
    return [w for w in re.findall(r'[a-z]+', text.lower()) if len(w) > 2 and w not in _STOP]


def _ctx(text, s, e):
    """(the content word before, the content word after) a span of a text, lower case ('' where there is none within 40 characters)"""
    before = _alpha_words(text[max(0, s - 40):s])[-1:]
    after = _alpha_words(text[e:e + 40])[:1]
    return (before[0] if before else ''), (after[0] if after else '')


def _sim(a, b):
    if not a or not b:
        return 0.0
    import difflib
    return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()


class Aligned:
    """a layer text and an engine reading of it, aligned once by their letters and digits; tokens of the layer are then looked up at their place. Where the page sets its text in columns, or in a table, the
    engine's order of the words is not the layer's: a token is then looked up by the words that stand beside it (the two words before and the two after) before its place is used"""

    def __init__(self, wtxt, words):
        self.wtxt = wtxt
        self.stext, self.soffs = DT.scan_text(words)
        self.la, self.lidx = DT.compact(wtxt)
        self.sa, self.sidx = DT.compact(self.stext)
        self.blocks = DT.align_map(self.la, self.sa)
        self.stoks = find_figures(self.stext)
        self.sstarts = [bisect.bisect_left(self.sidx, t[0]) for t in self.stoks]
        self.sends = [bisect.bisect_left(self.sidx, t[1]) for t in self.stoks]
        self._sctx = None
        self.wsigs = collections.Counter(t[3] for t in find_figures(wtxt))

    def _engine_ctx(self):
        if self._sctx is None:
            self._sctx = [_ctx(self.stext, t[0], t[1]) for t in self.stoks]
        return self._sctx

    def _neighbours_ok(self, cs, ce, k):
        """True when the letters and digits beside the engine token k are those beside the layer token (compact positions cs..ce): at least one side (4 to 10 characters) is alike at 0.7; a candidate that stands among other
        words is another place (a column of the page, another row), not the layer token's reading"""
        lb, la_ = self.la[max(0, cs - 10):cs], self.la[ce:ce + 10]
        eb, ea = self.sa[max(0, self.sstarts[k] - 10):self.sstarts[k]], self.sa[self.sends[k]:self.sends[k] + 10]
        sides = []
        for x, y in ((lb[-10:], eb[-10:]), (la_, ea)):
            n = min(len(x), len(y))
            if n >= 4:
                sides.append(_sim(x[:n] if x is la_ else x[-n:], y[:n] if y is ea else y[-n:]))
        return (not sides) or max(sides) >= 0.7

    def compare(self, rel_tokens):
        """for the layer tokens [(start, end, shown, sig)] (offsets in the layer text): [(engine shown, engine sig, state)], state 'agree' / 'diff' / 'unparsed'"""
        out = []
        sctx = self._engine_ctx()
        for (s, e, shown, sig) in rel_tokens:
            cs, ce = bisect.bisect_left(self.lidx, s), bisect.bisect_left(self.lidx, e)
            bs, be = DT.map_pos(self.blocks, cs), DT.map_pos(self.blocks, ce)
            best = None
            for k, (ts, te, tshown, tsig) in enumerate(self.stoks):
                if self.sends[k] < bs - 2 or self.sstarts[k] > be + 2:
                    continue
                d = abs(self.sstarts[k] - bs) + abs(self.sends[k] - be)
                if best is None or d < best[0]:
                    best = (d, tshown, tsig, k)
            # the words beside the token: where one engine token stands beside the same word as the layer's token, that token is the layer token's reading
            lb, la_ = _ctx(self.wtxt, s, e)
            cands = []
            if lb or la_:
                for k, (ts, te, tshown, tsig) in enumerate(self.stoks):
                    eb, ea = sctx[k]
                    sc = (1 if _sim(lb, eb) >= 0.88 else 0) + (1.5 if _sim(la_, ea) >= 0.88 else 0)
                    if sc:
                        cands.append((sc, abs(self.sstarts[k] - bs), tshown, tsig, k))
            pick = None
            if cands:
                cands.sort(key=lambda c: (-c[0], c[1]))
                top = [c for c in cands if c[0] == cands[0][0]]
                same = [c for c in top if c[3] == sig]
                if same:                                                           # one of the engine tokens that stand beside the same word reads the layer's figure (a page set in columns: two rows of one word)
                    pick = same[0]
                elif len({c[3] for c in top}) == 1:
                    pick = top[0]
                elif best is not None and any(c[3] == best[2] for c in top):          # several engine tokens stand beside the same word: the positional one, if it is among them
                    pick = (0, 0, best[1], best[2], best[3])
                else:
                    pick = top[0]                                                      # else the one of them nearest to the layer token's place
            elif best is not None:
                pick = (0, 0, best[1], best[2], best[3])
            if pick is None or not self._neighbours_ok(cs, ce, pick[4]):
                out.append((None, None, 'unparsed'))
            elif pick[3] != sig and self.wsigs.get(pick[3], 0) >= 1:
                out.append((None, None, 'unparsed'))            # the engine's token is the figure of another token of the layer's window: it landed on a neighbour (a page in columns), not on this token
            else:
                out.append((pick[2], pick[3], 'agree' if pick[3] == sig else 'diff'))
        return out

    def scan_only(self, lo, hi, layer_tokens, leaf_sigs=frozenset()):
        """[(engine shown, engine sig, layer position, layer word there)] the engine's figure tokens that stand inside the layer window [lo, hi) where the layer has no figure token: the layer damages the figure (a letter for a digit, a lost digit)"""
        rblocks = [(b0, b1, a0, a1) for (a0, a1, b0, b1) in self.blocks]
        out = []
        for k, (ts, te, tshown, tsig) in enumerate(self.stoks):
            c0, c1 = self.sstarts[k], self.sends[k]
            p0, p1 = DT.map_pos(rblocks, c0), DT.map_pos(rblocks, max(c0 + 1, c1))
            if not self.lidx:
                continue
            q0 = self.lidx[min(max(p0, 0), len(self.lidx) - 1)]
            q1 = self.lidx[min(max(p1 - 1, 0), len(self.lidx) - 1)] + 1
            if not (lo <= q0 and q1 <= hi):
                continue
            if any(q0 < le and q1 > ls for (ls, le, _sh, _sg) in layer_tokens):
                continue
            if tsig in leaf_sigs or len(tsig) < 2:
                continue                       # the layer holds this figure elsewhere on the leaf (a table whose cells the layer detaches from their rows), or it is a lone digit: not a figure the layer lost
            out.append((tshown, tsig, q0, q1))
        return out


def compare_window(wtxt, rel_tokens, words):
    return Aligned(wtxt, words).compare(rel_tokens)


def stage_read(a):
    import tempfile
    sp = jload(os.path.join(WORK, 'spans.json'))
    # the places: (part, start, end) -> read once, whatever the number of lines that cite it
    places = collections.defaultdict(set)
    for lid, v in sp.items():
        part = PARTS[v['source_id']]
        for r in v['regions']:
            places[part].add((r['start'], r['end']))
    tmp = tempfile.mkdtemp(prefix='figtoken-')
    jobs = []
    for part in sorted(places):
        lt, starts, leaves = leaf_starts(part)
        byleaf = collections.defaultdict(set)
        for (s, e) in places[part]:
            for leaf, ss, ee in segments_of(part, s, e, lt, starts, leaves):
                byleaf[leaf].add((ss, ee))
        for leaf in sorted(byleaf):
            jobs.append((part, leaf, sorted(byleaf[leaf])))
    if a.part:
        jobs = [j for j in jobs if j[0] == a.part]
    if a.worker:
        i, n = [int(x) for x in a.worker.split('/')]
        jobs = [j for k, j in enumerate(jobs) if k % n == i]
    todo = []
    for part, leaf, segs in jobs:
        cp = os.path.join(WORK, 'read', 'p%s' % part, '%04d.json' % leaf)
        if not os.path.exists(cp) or a.redo:
            todo.append((part, leaf, segs, cp))
    from concurrent.futures import ThreadPoolExecutor
    done = 0
    with ThreadPoolExecutor(max_workers=a.threads or 3) as ex:         # the work is in tesseract and pdftoppm children: one process tree, three engines at a time
        futs = [ex.submit(read_leaf_regions, part, leaf, segs, cp, tmp) for part, leaf, segs, cp in todo]
        for f in futs:
            f.result()
            done += 1
            if done % 25 == 0:
                print('read %d/%d leaves' % (done, len(todo)), flush=True)
    print('read: %d leaves new of %d' % (done, len(jobs)))


def read_leaf_regions(part, leaf, segs, cp, tmp):
    from PIL import Image
    lt = DT.leaf_texts(part)
    off, txt, printed = lt[leaf]
    cd = jload(DT.cache_path(part, leaf))
    base = os.path.join(tmp, 'p%s_%d' % (part, leaf))
    subprocess.run(['pdftoppm', '-r', str(DPI), '-gray', '-f', str(leaf + 1), '-l', str(leaf + 1), '-png', '-singlefile', DT.pdf_of(part), base], check=True, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(base + '.png')
    im.load()
    out = []
    # the engine's full-leaf reading of part B is another witness (read at 300 dpi for OR27-1 and at 220 dpi for OR27-2 and OR27-3), aligned once
    leaf_al = None
    leaf_toks = find_figures(txt)
    leaf_sigs = {t[3] for t in leaf_toks}
    for (s, e) in segs:
        ws, we = window_of(txt, s - off, e - off)
        wtxt = txt[ws:we]
        toks = [(ts, te, sh, sg) for (ts, te, sh, sg) in find_figures(wtxt) if ws + ts >= s - off and ws + te <= e - off]
        rec = {'s': s, 'e': e, 'ws': off + ws, 'we': off + we, 'tokens': [[off + ws + ts, off + ws + te, sh, sg] for (ts, te, sh, sg) in toks], 'box': None, 'variants': {}}
        # the cached full-leaf reading is the first witness (it costs nothing); a region is read again at 300 dpi where it holds a figure token or where the full-leaf reading finds a figure the layer does not hold
        if leaf_al is None:
            leaf_al = Aligned(txt, cd['words'])
        res = leaf_al.compare([(ws + ts, ws + te, sh, sg) for (ts, te, sh, sg) in toks])
        pso = leaf_al.scan_only(s - off, e - off, leaf_toks, leaf_sigs)
        rec['variants']['P'] = {'res': [[r[0], r[1], r[2]] for r in res], 'scan_only': [[sh, sg, off + q0, off + q1] for (sh, sg, q0, q1) in pso]}
        if toks or pso:
            box = crop_box(part, leaf, ws, we, cd, lt)
            rec['box'] = box
            lo_rel, hi_rel = s - off - ws, e - off - ws
            if box:
                lay = find_figures(wtxt)
                for name, psm, scale in VARIANTS:
                    words = read_crop(im, box, psm, scale)
                    al = Aligned(wtxt, words)
                    res = al.compare(toks)
                    so = al.scan_only(max(0, lo_rel), hi_rel, lay, leaf_sigs)
                    rec['variants'][name] = {'words': [[w[0], w[1]] for w in words], 'res': [[r[0], r[1], r[2]] for r in res], 'scan_only': [[sh, sg, off + ws + q0, off + ws + q1] for (sh, sg, q0, q1) in so]}
                    if name == 'A' and all(r[2] == 'agree' for r in res) and not so:
                        break
                    if name == 'A' and is_table(wtxt, res):
                        rec['table'] = True            # the layer detaches the cells of a table from their rows: the engine's rows cannot be set against the layer's text by place (see stage rows)
                        break
        out.append(rec)
    os.remove(base + '.png')
    jsave(cp, {'part': part, 'leaf': leaf, 'printed_page': printed, 'dpi': DPI, 'segments': out, 'leaf_layer_sigs': dict(collections.Counter(t[3] for t in leaf_toks)),
               'leaf_engine_sigs': dict(collections.Counter(t[3] for t in leaf_al.stoks)) if leaf_al else {}})




# ------------------------------------------------------------------------------------------------------------------------------
# lines, and what a line depends on
def load_lines():
    """{line id: (group, line object)} of every evidence line of the 26 groups"""
    out = {}
    for g, f in group_files():
        for ln in open(f, encoding='utf-8'):
            if ln.strip():
                o = json.loads(ln)
                if o.get('type') == 'evidence':
                    out[o['id']] = (g, o)
    return out


def norm_sig(sig):
    return (sig or '').replace(',', '')


def _ints(x, out):
    if isinstance(x, bool):
        return
    if isinstance(x, int):
        out.add(str(x))
    elif isinstance(x, float):
        out.add('%g' % x)
    elif isinstance(x, dict):
        for k, y in x.items():
            if k in ('note', 'detail', 'text_figure', 'label_read', 'printed', 'rank_printed'):
                continue
            _ints(y, out)
    elif isinstance(x, list):
        for y in x:
            _ints(y, out)


def note_texts(o):
    """the free text of a line that states a figure of the source: note, waivers, distinct_basis, basis_note and the note or detail of its value"""
    out = []
    for k in ('note', 'distinct_basis', 'basis_note', 'waive_numbers'):
        if isinstance(o.get(k), str):
            out.append(o[k])
    wr = o.get('waive_rules')
    if isinstance(wr, dict):
        out.extend(v for v in wr.values() if isinstance(v, str))

    def walk(x):
        if isinstance(x, dict):
            for k, y in x.items():
                if k in ('note', 'detail', 'text_figure', 'label_read', 'printed') and isinstance(y, str):
                    out.append(y)
                else:
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(o.get('value'))
    return out


def dependencies(o):
    """{'value': digit strings of the numbers a value rests on, 'as_of': the day's digit string, 'note': digit strings of the figures a note cites}: what a line's value, date and notes depend on.
    value: the numbers that the quote must contain (kit_evidence_lib.value_numbers) and every other number of value.* of three digits or more; note: the figures of the notes of three digits or more or with a separator
    ('6.30', '1,100': a page, a strength, an hour); a figure of one or two digits stands for a count the value states, and is the value's"""
    val = set()
    try:
        for n in K.value_numbers(o.get('field'), o.get('value')):
            val.add(str(n))
    except Exception:
        pass
    other = set()
    _ints(o.get('value'), other)
    val |= {x for x in other if len(x.replace('.', '')) >= 3}
    asof = set()
    for m in re.finditer(r'(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)', str(o.get('as_of') or '')):
        asof.add(str(int(m.group(3))))
    note = set()
    for t in note_texts(o):
        for (_s, _e, _sh, sg) in find_figures(t):
            if sg and (len(norm_sig(sg).replace('.', '')) >= 3 or any(ch in sg for ch in ',.-')):
                note.add(norm_sig(sg))
    return {'value': val, 'as_of': asof, 'note': note}


_MONTH_BEFORE = re.compile(r'(?i)(?:jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)[a-z]*\.?\s*$')


def row_deps(dep, sig, shown, before, region):
    """the kinds of dependence of a region token: value (in the quote any number the value states; in an anchor or a basis text a figure of three digits or more), as_of (a day written as an ordinal or after a month),
    note (a figure of three digits or more, or with a separator, that a note cites)"""
    out = []
    n = norm_sig(sig)
    if n in dep['value'] and (region == 'quote' or len(n.replace('.', '')) >= 3):
        out.append('value')
    if n in dep['as_of'] and (re.search(r'(?i)\d(?:st|nd|rd|th|d)$', shown) or _MONTH_BEFORE.search(before)):
        out.append('as_of')
    if n in dep['note']:
        out.append('note')
    return out


# ------------------------------------------------------------------------------------------------------------------------------
# stage compare: the readings of the regions -> the places (one per figure token of the text layer) and their machine status
def load_reads(part):
    out = {}
    d = os.path.join(WORK, 'read', 'p%s' % part)
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            out[int(f[:-5])] = jload(os.path.join(d, f))
    return out


def classify(rd, sig=None, leafsigs=None, table=False):
    """(status, scan reading sig, evidence text) from the readings of a place: rd = {'A': [[shown, sig, state]...], 'B': ..., 'C': ..., 'D': ..., 'E': ..., 'P': ...}; leafsigs = (layer counts, engine counts) of the figure
    signatures of the whole leaf. A: the first reading (300 dpi crop); B, C: other scales and page-segmentation modes; D, E: the digits only; P: the full-leaf reading of QC-24 part B"""
    if rd.get('A') and all(x[2] == 'agree' for x in rd['A']):
        return 'agree', rd['A'][0][1], 'A'
    if not rd.get('A') and rd.get('P') and all(x[2] == 'agree' for x in rd['P']):
        return 'agree', None, 'P'
    layer_votes = 0
    other = collections.Counter()
    for v in ('A', 'B', 'C', 'D', 'E', 'P'):
        for sh, sg, st in rd.get(v) or []:
            if st == 'agree' and v != 'A':
                layer_votes += 1
            elif st == 'diff':
                other[sg] += 1
    top = other.most_common(1)
    ev = '; '.join('%s %s' % (v, ','.join('=' if x[2] == 'agree' else (x[1] or '?') for x in rd[v]) or '-') for v in ('A', 'B', 'C', 'D', 'E', 'P') if v in rd)
    if layer_votes >= 2 and (not top or layer_votes > top[0][1]):
        return MISREAD_ENGINE, None, ev
    if top and top[0][1] >= 2 and layer_votes == 0 and not table:
        return MISREAD_TEXT, top[0][0], ev
    if table and leafsigs and sig:
        lay, eng = leafsigs
        # a table: the layer detaches the cells from their rows, so the engine's rows cannot be set against the layer's text by place; a figure of three digits or more (or with a separator) that the engine reads
        # as often on the leaf as the layer prints it is read ('multiset'); a short figure cannot be placed that way and is left to the eye (where a value rests on it)
        if (len(sig) >= 3 or any(ch in sig for ch in ',.-')) and eng.get(sig, 0) >= lay.get(sig, 0) >= 1:
            return 'agree', sig, 'multiset'
        return 'unsettled', (top[0][0] if top else None), 'table cell: ' + ev
    return 'unsettled', (top[0][0] if top else None), ev


def stage_compare(a):
    """the places: every figure token of the text layer that a region holds, with the engine's readings of it (A, B, C: the crops; P: the full-leaf reading of part B), recomputed from the stored words with the current matcher"""
    places, scanonly = {}, {}
    for part in '123':
        reads = load_reads(part)
        lt = DT.leaf_texts(part)
        for leaf, d in reads.items():
            off, txt, printed = lt[leaf]
            cd = jload(DT.cache_path(part, leaf))
            pal = Aligned(txt, cd['words'])
            for seg in d['segments']:
                V = seg['variants']
                wtxt = txt[seg['ws'] - off:seg['we'] - off]
                rel = [(t[0] - seg['ws'], t[1] - seg['ws'], t[2], t[3]) for t in seg['tokens']]
                ress = {}
                for v in ('A', 'B', 'C'):
                    if v in V:
                        ress[v] = Aligned(wtxt, [[w[0], w[1], 0, 0, 0, 0, 0, 0, 0] for w in V[v]['words']]).compare(rel) if rel else []
                if V.get('P') is not None:
                    ress['P'] = pal.compare([(seg['ws'] - off + r[0], seg['ws'] - off + r[1], r[2], r[3]) for r in rel]) if rel else []
                for v in ('D', 'E'):
                    if v in V and V[v].get('dtoks') is not None:
                        allt = find_figures(wtxt)
                        idx = {t[0]: i for i, t in enumerate(allt)}
                        ress[v] = seq_compare(allt, V[v]['dtoks'], [idx.get(r[0], -1) for r in rel])
                tbl = bool(rel) and 'A' in ress and is_table(wtxt, ress['A'])
                for k, tok in enumerate(seg['tokens']):
                    key = '%s:%d' % (part, tok[0])
                    pl = places.setdefault(key, {'part': int(part), 'leaf': leaf, 'printed_page': d['printed_page'], 'off': tok[0], 'end': tok[1], 'layer': tok[2], 'sig': tok[3], 'rd': {}, 'table': False,
                                                 'leafsigs': [d.get('leaf_layer_sigs') or {}, d.get('leaf_engine_sigs') or {}]})
                    if tbl or sum(d.get('leaf_layer_sigs', {}).values()) >= 100:
                        pl['table'] = True                  # a table, or a page of tables (100 figure tokens or more on the leaf): the engine's rows cannot be set against the layer's text by place
                    for v in ('A', 'B', 'C', 'D', 'E', 'P'):
                        if v in ress and k < len(ress[v]):
                            pl['rd'].setdefault(v, []).append(list(ress[v][k]))
                for v in ('A', 'B', 'C', 'P'):
                    for sh, sg, q0, q1 in (V.get(v) or {}).get('scan_only', []):
                        scanonly.setdefault('%s:%d' % (part, leaf), []).append([v, sh, sg, q0, q1])
    out = {}
    for key, pl in places.items():
        st, scan, ev = classify(pl['rd'], pl['sig'], pl['leafsigs'], pl['table'])
        pl['status'], pl['scan_sig'], pl['evidence'] = st, scan, ev
        pl.pop('leafsigs', None)
        out[key] = pl
    # scan-only: the engine reads a figure where the layer has none (readings agree on the figure at overlapping places)
    so_out = []
    for lk, items in scanonly.items():
        part, leaf = lk.split(':')
        items.sort(key=lambda x: x[3])
        used = set()
        for i, x in enumerate(items):
            if i in used:
                continue
            grp = [x]
            for j in range(i + 1, len(items)):
                y = items[j]
                if j not in used and y[2] == x[2] and y[3] < x[4] + 6 and y[4] > x[3] - 6:
                    grp.append(y)
                    used.add(j)
            vs = sorted({g[0] for g in grp})
            so_out.append({'part': int(part), 'leaf': int(leaf), 'start': min(g[3] for g in grp), 'end': max(g[4] for g in grp), 'engine': x[1], 'sig': x[2], 'variants': vs, 'n': len(vs)})
    jsave(os.path.join(WORK, 'places.json'), {'places': out, 'scan_only': so_out})
    c = collections.Counter(p['status'] for p in out.values())
    print('places %d: %s; scan-only candidates %d (2+ readings: %d)' % (len(out), dict(c), len(so_out), sum(1 for x in so_out if x['n'] >= 2)))


# ------------------------------------------------------------------------------------------------------------------------------
# dispositions: the readings by eye (the one place a person's reading enters the table)
#   place key 'part:offset' -> [verdict, reading, note]   verdict  L  the page prints the layer's figure (the engine misread it)
#                                                                  E  the page prints the engine's figure (the layer misprints it)
#                                                                  X  the page prints another figure, 'reading' (the layer misprints it)
#                                                                  U  not settled (the crop cannot tell)
def disp():
    return jload(DISP_PATH, {}) or {}


def places_doc():
    return jload(os.path.join(WORK, 'places.json'))


def place_final(pl, key, d, recs=None, dependent=False):
    """(status, scan sig, evidence, needs_eye) of a place after the readings of a person (the dispositions), the machine's readings (pl) and the readings that the lines themselves record as made on the scan (recs: the digit
    signatures of the lines' recorded readings, a set; image_row and ocr_corrected lines). A place that the machine settles as agree stands; a disagreement or an unsettled place that a recorded reading of the line settles
    together with one machine reading is settled; the rest is read by eye where a line's value, date or note depends on it or where it is marked misread-by-text-layer (the rules read it)"""
    if key in d:
        v, reading = d[key][0], (d[key][1] if len(d[key]) > 1 else None)
        if v == 'L':
            return (MISREAD_ENGINE if pl['status'] != 'agree' else 'agree'), pl['sig'], 'eye', False
        if v == 'E':
            return MISREAD_TEXT, pl.get('scan_sig') or reading, 'eye', False
        if v == 'X':
            return MISREAD_TEXT, reading, 'eye', False
        if v == 'U':
            return 'unsettled', reading, 'eye (the crop cannot tell)', False
    st, S, ev = pl['status'], pl.get('scan_sig'), pl['evidence']
    L = pl['sig']
    recs = {x for x in (recs or set()) if x}
    R = next(iter(recs)) if len(recs) == 1 else None
    conflict = len(recs) > 1
    if st == 'agree':
        if R is not None and R != L:
            return st, L, 'machine: %s; the line records %s' % (ev, R), True          # the engine and the layer agree, the line's own reading differs
        return st, L, ev if ev in ('A', 'P', 'multiset') else ev, False
    ev = 'machine: ' + ev
    if st == MISREAD_ENGINE:
        if R == L:
            return st, L, ev + '; the line records the layer\'s figure', False
        return st, L, ev, bool(dependent or conflict or R is not None)
    if st == MISREAD_TEXT:
        if R is not None and R == S:
            return st, S, ev + '; the line records %s' % R, False
        if R is not None and R == L:
            return MISREAD_ENGINE, L, ev + '; the line records the layer\'s figure (read on the scan)', False
        return st, S, ev, True
    # unsettled
    if R is not None and R == L and (not S or S == L):
        return 'agree', L, ev + '; the line records the layer\'s figure (read on the scan)', False
    if R is not None and S is not None and R == S and R != L:
        return MISREAD_TEXT, S, ev + '; the line records %s' % R, False
    return st, S, ev, bool(dependent or R is not None or conflict)


def regions_of_lines():
    return jload(os.path.join(WORK, 'spans.json'))


def quote_pairs(o, layer_tokens):
    """[(layer token index, quote token sig or None)]: the figure tokens of the line's quote set against the layer's tokens of its region, by the sequence of their digit signatures"""
    import difflib
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    qt = find_figures(q)
    a = [t[3] for t in layer_tokens]
    b = [t[3] for t in qt]
    out = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                out[i1 + k] = qt[j1 + k][3]
    return out


def needs_eye(status, dep):
    return status in (MISREAD_TEXT, MISREAD_ENGINE, 'unsettled') and dep


def recorded_sigs(o, layer_tokens):
    """{layer token index: digit signature that the line itself records as read on the scan}: an ocr_corrected line (with image_read or without) prints in its quote what it read on the page; an image_row line records the figures of
    the row it read on the image (value.row, in print order) and its label (value.label_read)"""
    out = {}
    mode = o.get('quote_mode') or 'exact'
    if mode == 'ocr_corrected':
        return {i: s for i, s in quote_pairs(o, layer_tokens).items()}
    if mode == 'image_row':
        import difflib
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        row = v.get('row')
        a = [t[3] for t in layer_tokens]
        cands = []
        if isinstance(row, list) and row:
            cands.append([str(x) for x in row if isinstance(x, int) and not isinstance(x, bool)])
        lr = v.get('label_read')
        if isinstance(lr, str):
            cands.append([t[3] for t in find_figures(lr)])
        for b in cands:
            res = {}
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
                    for k in range(i2 - i1):
                        res[i1 + k] = b[j1 + k]
            if res:
                out.update({i: x for i, x in res.items() if i not in out})
    return out


def stage_table(a):
    """lines x regions x tokens -> tmp/figuretoken/linerows.json (the rows before the dispositions are applied are the machine status; dependence and quote pairs are computed here)"""
    pd = places_doc()
    places = pd['places']
    sp = regions_of_lines()
    lines = load_lines()
    texts = {p: DT.text_of(p) for p in '123'}
    pidx = {}
    for key, pl in places.items():
        pidx.setdefault(pl['part'], []).append((pl['off'], key))
    for p in pidx:
        pidx[p].sort()
    rows, nores = [], 0
    for lid, v in sp.items():
        g, o = lines[lid]
        part = int(PARTS[v['source_id']])
        dep = dependencies(o)
        offs = [x[0] for x in pidx.get(part, [])]
        for ri, r in enumerate(v['regions']):
            lo, hi = bisect.bisect_left(offs, r['start']), bisect.bisect_left(offs, r['end'])
            keys = [pidx[part][k][1] for k in range(lo, hi)]
            layer_toks = find_figures(texts[str(part)][r['start']:r['end']])
            if len(layer_toks) != len(keys):
                nores += 1
            qp = quote_pairs(o, layer_toks) if r['kind'] == 'quote' else {}
            rec = recorded_sigs(o, layer_toks) if r['kind'] == 'quote' else {}
            by_off = {places[k]['off']: k for k in keys}
            for ti, (ts, te, sh, sg) in enumerate(layer_toks):
                key = by_off.get(r['start'] + ts)
                rows.append({'id': lid, 'group': g, 'region': r['kind'], 'ri': ri, 'part': part, 'off': r['start'] + ts, 'end': r['start'] + te, 'layer': sh, 'sig': sg, 'place': key,
                             'quote_sig': qp.get(ti) if r['kind'] == 'quote' else None, 'rec': rec.get(ti),
                             'loc': bool(r['kind'] == 'quote' and (o.get('quote_mode') or 'exact') == 'image_row'),
                             'dep': [] if (r['kind'] == 'quote' and (o.get('quote_mode') or 'exact') == 'image_row') else row_deps(dep, sg, sh, texts[str(part)][max(0, r['start'] + ts - 14):r['start'] + ts], r['kind'])})
    jsave(os.path.join(WORK, 'linerows.json'), rows)
    print('line rows %d, regions whose token count differs from the reads %d' % (len(rows), nores))


# ------------------------------------------------------------------------------------------------------------------------------
# stage sheets: the tokens that a person reads, as contact sheets of 300 dpi crops
def place_context():
    """{place key: [set of recorded signatures, dependent?, set of line ids, locator only?]} over the line rows. An image_row quote is the text layer's run of a row of a return, a locator: the row's figures are the
    value's (read on the image), the quote's figures are not relied upon"""
    rows = jload(os.path.join(WORK, 'linerows.json'))
    ctx = {}
    for r in rows:
        if not r['place']:
            continue
        c = ctx.setdefault(r['place'], [set(), False, set(), True])
        if r.get('rec'):
            c[0].add(r['rec'])
        if r['dep']:
            c[1] = True
        c[2].add(r['id'])
        if not r.get('loc'):
            c[3] = False
    return ctx


def target_places(pd=None, d=None):
    """[(place key, place, line ids)]: the places that a person reads"""
    pd = pd or places_doc()
    d = d if d is not None else disp()
    ctx = place_context()
    out = []
    for key, pl in pd['places'].items():
        recs, dep, ids, loc = ctx.get(key, (set(), False, set(), False))
        if key in d:
            continue
        st, scan, ev, eye = place_final(pl, key, d, recs, dep)
        if eye and not loc:
            out.append((key, pl, sorted(ids)))
    out.sort(key=lambda x: (x[1]['part'], x[1]['off']))
    return out


def render_cached(part, leaf, dpi=DPI):
    out = os.path.join(WORK, 'render', 'p%s_%04d_%d.png' % (part, leaf, dpi))
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp = out[:-4] + '.w%d' % os.getpid()
        subprocess.run(['pdftoppm', '-r', str(dpi), '-gray', '-f', str(leaf + 1), '-l', str(leaf + 1), '-png', '-singlefile', DT.pdf_of(part), tmp], check=True, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.replace(tmp + '.png', out)
    return out


_LOC = {}


def token_box(part, leaf, off, end):
    """pixel box (300 dpi grey render) of the engine's words that stand where the layer's span [off, end) stands (the leaf's alignment is made once)"""
    key = (str(part), leaf)
    if key not in _LOC:
        lo, txt, printed = DT.leaf_texts(str(part))[leaf]
        cd = jload(DT.cache_path(str(part), leaf))
        words = cd['words']
        stext, soffs = DT.scan_text(words)
        la, lidx = DT.compact(txt)
        sa, sidx = DT.compact(stext)
        _LOC.clear()
        _LOC[key] = (lo, la, lidx, sa, sidx, DT.align_map(la, sa), words, soffs, DPI / float(cd.get('dpi') or DPI))
    lo, la, lidx, sa, sidx, blocks, words, soffs, sc = _LOC[key]
    c0, c1 = bisect.bisect_left(lidx, off - lo), bisect.bisect_left(lidx, max(off + 1, end) - lo)
    b0, b1 = DT.map_pos(blocks, c0), DT.map_pos(blocks, c1)
    b0, b1 = max(0, min(b0, len(sidx) - 1)), max(0, min(b1, len(sidx) - 1))
    box = DT.word_box_of(words, soffs, sidx[b0], sidx[b1] + 1)
    if not box:
        return None
    y0, y1 = box[1], box[3]
    xs = [w[2] for w in words if y0 - 4 <= w[3] + w[5] / 2.0 <= y1 + 4] + [w[2] + w[4] for w in words if y0 - 4 <= w[3] + w[5] / 2.0 <= y1 + 4]
    if xs:
        box = [min(xs + [box[0]]), box[1], max(xs + [box[2]]), box[3]]
    return [int(round(v * sc)) for v in box]


def make_items(targets):
    """clusters of targets that stand on one printed row (same leaf, vertical centres within 22 px): [{'part', 'leaf', 'box', 'targets': [(key, pl, ids)]}]"""
    boxed = []
    for key, pl, ids in targets:
        box = token_box(pl['part'], pl['leaf'], pl['off'], pl['end'])
        boxed.append((pl['part'], pl['leaf'], box, key, pl, ids))
    boxed.sort(key=lambda x: (x[0], x[1], (x[2][1] + x[2][3]) / 2 if x[2] else 0, x[4]['off']))
    items = []
    for part, leaf, box, key, pl, ids in boxed:
        yc = (box[1] + box[3]) / 2 if box else None
        if items and box and items[-1]['part'] == part and items[-1]['leaf'] == leaf and items[-1]['yc'] is not None and abs(items[-1]['yc'] - yc) <= 22:
            it = items[-1]
            it['box'] = [min(it['box'][0], box[0]), min(it['box'][1], box[1]), max(it['box'][2], box[2]), max(it['box'][3], box[3])]
            it['targets'].append((key, pl, ids))
        else:
            items.append({'part': part, 'leaf': leaf, 'box': box, 'yc': yc, 'targets': [(key, pl, ids)]})
    return items


def make_sheets(items, prefix, per=6, padx=20, pady=34):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 19)
    except OSError:
        font = ImageFont.load_default()
    os.makedirs(os.path.join(WORK, 'sheets'), exist_ok=True)
    manifest = {}
    cur = (None, None)
    im = None
    for k in range(0, len(items), per):
        grp = items[k:k + per]
        parts = []
        for n, it in enumerate(grp):
            png = render_cached(str(it['part']), it['leaf'])
            if png != cur[0]:
                im = Image.open(png)
                im.load()
                cur = (png, im)
            W, H = im.size
            box = it['box']
            if box:
                x0, y0, x1, y1 = box
                c = im.crop((max(0, x0 - padx), max(0, y0 - pady), min(W, x1 + padx), min(H, y1 + pady)))
            else:
                c = Image.new('L', (700, 40), 255)
            if c.size[0] > 1500:
                c = c.resize((1500, max(1, int(c.size[1] * 1500 / c.size[0]))), Image.LANCZOS)
            lab1 = '#%d p.%s  ' % (n + 1, it['targets'][0][1]['printed_page']) + ' | '.join('%s: layer %s, engine %s' % (chr(97 + i), pl['layer'], pl.get('scan_sig') or '?') for i, (key, pl, ids) in enumerate(it['targets']))
            lab = Image.new('L', (max(c.size[0], 1500), 26), 225)
            ImageDraw.Draw(lab).text((4, 2), lab1[:150], fill=0, font=font)
            parts.append((lab, c))
        wmax = max(max(l.size[0], c.size[0]) for l, c in parts)
        hh = sum(l.size[1] + c.size[1] + 10 for l, c in parts)
        sheet = Image.new('L', (wmax, hh), 255)
        y = 0
        for l, c in parts:
            sheet.paste(l, (0, y)); y += l.size[1]
            sheet.paste(c, (0, y)); y += c.size[1] + 10
        name = '%s-%03d.png' % (prefix, k // per)
        sheet.save(os.path.join(WORK, 'sheets', name))
        manifest[name] = [[[key for key, pl, ids in it['targets']], [pl['layer'] for key, pl, ids in it['targets']], [(ids[:2]) for key, pl, ids in it['targets']]] for it in grp]
    jsave(os.path.join(WORK, 'sheets', '%s-manifest.json' % prefix), manifest, indent=0)
    return manifest


def stage_sheets(a):
    t = target_places()
    if a.ids:
        want = set(a.ids)
        t = [x for x in t if x[0] in want]
    items = make_items(t)
    m = make_sheets(items, a.prefix or 'eye', per=a.per or 6)
    print('sheets: %d places in %d rows on %d sheets' % (len(t), len(items), len(m)))


def stage_record(a):
    """record the readings of a sheet: --prefix NAME --ids "1:L*" "2:L,E,X=138" (the item number, then one verdict per target in the order of the sheet's labels; L* is L for every target)"""
    man = jload(os.path.join(WORK, 'sheets', '%s-manifest.json' % (a.prefix or 'eye')))
    sheet = a.sheet
    items = man[sheet]
    d = disp()
    n = 0
    for spec in a.ids:
        num, vs = spec.split(':', 1)
        keys = items[int(num) - 1][0]
        vl = [v.strip() for v in vs.split(',')]
        if len(vl) == 1 and vl[0].endswith('*'):
            vl = [vl[0][:-1]] * len(keys)
        if len(vl) != len(keys):
            raise SystemExit('item %s has %d targets, %d verdicts given' % (num, len(keys), len(vl)))
        for key, v in zip(keys, vl):
            verdict, _, reading = v.partition('=')
            d[key] = [verdict, reading or None, 'eye, sheet %s item %s' % (sheet, num)]
            n += 1
    jsave(DISP_PATH, d, indent=0)
    print('recorded %d readings (%d in the file)' % (n, len(d)))


# ------------------------------------------------------------------------------------------------------------------------------
# stage build: FIGURETOKENS.json
COLUMNS = ['line', 'region', 'part', 'leaf', 'printed_page', 'offset', 'rawlen', 'layer', 'scan', 'status', 'evidence', 'depends', 'quote']
MISREAD_COLUMNS = ['part', 'offset', 'rawlen', 'leaf', 'printed_page', 'layer', 'scan', 'status']


def sha_of(path):
    return K.sha256_file(path)


def held_rows():
    """the figure tokens of the lines of a source that is not an Official Records volume but of which a scan PDF is held (stage heldpdf): the page is found by the words of the passage, read at 300 dpi and compared"""
    held = jload(os.path.join(WORK, 'held.json'), []) or []
    out = []
    for x in held:
        for t in x['tokens']:
            out.append([x['line'], x['region'], x['source_id'], x['pdf'], x['pdf_page'], t[0], t[1], t[2] if t[4] != 'agree' else t[1], t[3], t[4] if t[4] == 'agree' else ('unsettled' if t[4] == 'unsettled' else MISREAD_TEXT)])
    return out


def stage_build(a):
    pd = places_doc()
    places = pd['places']
    d = disp()
    rows = jload(os.path.join(WORK, 'linerows.json'))
    ctx = place_context()
    src = DT.sources()
    lines = load_lines()
    fin = {}
    for key, pl in places.items():
        recs, dep, ids, loc = ctx.get(key, (set(), False, set(), False))
        fin[key] = place_final(pl, key, d, recs, dep) + (loc,)
    out, counts, byvol = [], collections.Counter(), collections.defaultdict(collections.Counter)
    mis, cross, eye_left = {}, [], collections.Counter()
    for r in rows:
        key = r['place']
        pl = places.get(key)
        if pl is None:
            st, scan, ev, leaf, pr, eye, loc = 'unsettled', None, 'not read', None, None, False, r.get('loc')
        else:
            st, scan, ev, eye, loc = fin[key]
            leaf, pr = pl['leaf'], pl['printed_page']
        if st in ('agree', MISREAD_ENGINE):
            scan = r['sig']
        if r.get('loc'):
            ev = (ev + '; ' if ev else '') + 'image_row locator: the row\'s figures are value.row, read on the image'
        elif eye and st != 'agree':
            eye_left[st] += 1
        out.append([r['id'], r['region'], r['part'], leaf, pr, r['off'], r['end'] - r['off'], r['layer'], scan, st, ev, ','.join(r['dep']), r['quote_sig']])
        counts[st] += 1
        byvol['OR27-%d' % r['part']][st] += 1
        if st == MISREAD_TEXT and key:
            mis[key] = [r['part'], r['off'], r['end'] - r['off'], leaf, pr, r['layer'], scan, st]
        # the cross-check of the lines that record their own reading of the page (image_read, ocr_corrected, image_row): where the line's reading and the table's differ
        if r.get('rec') and pl is not None and st != 'unsettled':
            want = r['sig'] if st in ('agree', MISREAD_ENGINE) else scan
            if norm_sig(r['rec']) != norm_sig(want):
                cross.append({'line': r['id'], 'region': r['region'], 'offset': r['off'], 'layer': r['layer'], 'line_reading': r['rec'], 'table_status': st, 'table_scan': want, 'mode': lines[r['id']][1].get('quote_mode') or 'exact', 'image_read': isinstance(lines[r['id']][1].get('image_read'), dict)})
    for key, pl in places.items():
        st, scan, ev, eye, loc = fin[key]
        if st == MISREAD_TEXT and key not in mis:
            mis[key] = [pl['part'], pl['off'], pl['end'] - pl['off'], pl['leaf'], pl['printed_page'], pl['layer'], scan, st]
    doc = {'_doc': 'QC-25 lane D (DEC-QC25A-FIGURETOKENS): every figure token (a word of the text layer that holds a digit) of the quote, the anchors and the as_of_basis texts and contexts of the evidence lines of the 26 groups that cite OR27-1, OR27-2 or OR27-3, '
                   'against the scan read with a second engine at 300 dpi (kit_ocr_figuretoken.py). columns: line (evidence line id), region (quote, anchor, as_of_basis, context), part, leaf (PDF page = leaf + 1), printed_page, offset and rawlen (the token in the text layer of the part), '
                   'layer (the text layer token), scan (the digit signature of what the page prints), status: agree | misread-by-text-layer (the page prints another figure than the layer) | misread-by-engine (the engine read it wrongly; the page prints the layer\'s figure) | unsettled, '
                   'evidence (A the engine\'s first reading agrees; machine: the readings of the re-reads A, B, C, D, E and of the full-leaf reading P (= agrees, a figure = the engine reads that); eye: read on a 300 dpi crop, qc25/figuretoken-dispositions.json; the line records: the line\'s own reading of the page, image_read, ocr_corrected or image_row), '
                   'depends (value, as_of, note: what the line\'s value, date or note rests on), quote (the digit signature of the line\'s quote at that place, null where the quote does not print it). misread lists each place the table marks misread-by-text-layer once (the rules read it); '
                   'an image_row quote is the text layer\'s run of a row (a locator): its figures are not relied upon (the row is value.row, read on the image), the rules do not read them, but the places stay in misread (an anchor or a note may hold them). crosscheck lists the tokens where a line\'s own reading of the page and the table\'s differ.',
           'sources': {k: {'source_id': k, 'sha256': src[k]['sha256'], 'pdf': src[k]['pdf']} for k in ('OR27-1', 'OR27-2', 'OR27-3')},
           'counts': dict(counts), 'by_volume': {k: dict(v) for k, v in sorted(byvol.items())}, 'to_read_by_eye_left': dict(eye_left),
           'columns': COLUMNS, 'rows': out, 'misread_columns': MISREAD_COLUMNS, 'misread': sorted(mis.values(), key=lambda x: (x[0], x[1])), 'crosscheck': cross, 'scan_only': pd['scan_only'],
           'held_pdf_columns': ['line', 'region', 'source_id', 'pdf', 'pdf_page', 'token', 'layer_signature', 'scan_reading', 'evidence', 'status'], 'held_pdf': held_rows()}
    jsave(a.out or TABLE_PATH, doc)
    print('table: %d rows %s; misread places %d; cross-check %d; eye left %s; by volume %s' % (len(out), dict(counts), len(mis), len(cross), dict(eye_left), {k: dict(v) for k, v in byvol.items()}))


# ------------------------------------------------------------------------------------------------------------------------------
# stage scanless: the lines whose figures rest on a volume of which no scan is held (or that the page tools do not render)
SCANLESS_PATH = os.path.join(Q25, 'SCANLESS-FIGURES.json')


def source_records():
    """{source id: record} of the registry and of the sources declared by the groups (type 'source' lines)"""
    reg = K.registry()
    out = dict(reg)
    for g, f in group_files():
        for ln in open(f, encoding='utf-8'):
            # a source line starts with its type, or (keys sorted, as in cs-hood.jsonl) carries it at the end: the cheap substring test keeps the parse to source lines
            if ln.startswith('{"type":"source"') or ln.startswith('{"type": "source"') or ('"type": "source"' in ln and ln.rstrip().endswith('"type": "source"}')) or ('"type":"source"' in ln and ln.rstrip().endswith('"type":"source"}')):
                o = json.loads(ln)
                if o.get('type') == 'source':
                    out.setdefault(o['id'], o)
    return out


def held_pdf_of(rec):
    """the path of the scan PDF held for a source (a PDF with the stem of its text, or the registry's pdf), or None"""
    if rec.get('pdf') and os.path.exists(os.path.join(ROOT, rec['pdf'])):
        return rec['pdf']
    lp = rec.get('local_path') or ''
    stem = os.path.splitext(os.path.join(ROOT, lp))[0]
    if lp and os.path.exists(stem + '.pdf'):
        return os.path.relpath(stem + '.pdf', ROOT).replace('\\', '/')
    return None


def line_figures(o):
    """{'quote': [shown], 'anchor': [...], 'as_of_basis': [...], 'note': [...]} the figure tokens of the passages of a line"""
    out = {'quote': [], 'anchor': [], 'as_of_basis': [], 'note': []}
    if isinstance(o.get('quote'), str):
        out['quote'] = [t[2] for t in find_figures(o['quote'])]
    for a in o.get('anchor') or []:
        if isinstance(a, dict) and isinstance(a.get('text'), str):
            out['anchor'] += [t[2] for t in find_figures(a['text'])]
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict):
            for k in ('text',):
                if isinstance(b.get(k), str):
                    out['as_of_basis'] += [t[2] for t in find_figures(b[k])]
            c = b.get('context')
            if isinstance(c, dict) and isinstance(c.get('text'), str):
                out['as_of_basis'] += [t[2] for t in find_figures(c['text'])]
    for t in note_texts(o):
        out['note'] += [x[2] for x in find_figures(t)]
    return out


def stage_scanless(a):
    recs = source_records()
    lines = load_lines()
    held = jload(os.path.join(WORK, 'held.json'), []) or []
    covered = {x['line'] for x in held if x['pdf_page'] is not None and all(t[4] == 'agree' for t in x['tokens'])}
    vols, lns = {}, {}
    for lid, (g, o) in lines.items():
        sid = o.get('source_id')
        if not sid or sid in PARTS:
            continue
        fg = line_figures(o)
        if not any(fg[k] for k in fg):
            continue
        rec = recs.get(sid)
        if rec is None:
            continue
        pdf = held_pdf_of(rec)
        dep = dependencies(o)
        qsig = [t[3] for t in find_figures(o.get('quote') or '')]
        depends = sorted({t[2] for t in find_figures(o.get('quote') or '') if norm_sig(t[3]) in dep['value'] | dep['as_of'] | dep['note']})
        if pdf and lid in covered:
            continue
        v = vols.setdefault(sid, {'title': rec.get('title') or rec.get('cite'), 'class': rec.get('class'), 'text': rec.get('local_path'), 'archive_identifier': rec.get('archive_identifier'), 'scan_pdf_held': pdf, 'lines': 0, 'figures_in_quote': 0})
        v['lines'] += 1
        v['figures_in_quote'] += len(fg['quote'])
        if pdf:
            reason = 'the scan PDF of the volume is held (%s) but the page tools render the Official Records only: the text layer of the page was not read against the scan by this lane' % pdf
        else:
            reason = 'no scan of the volume is held; the text layer (archive.org djvu text or a local text) is the only reading of its figures'
        if isinstance(o.get('image_read'), dict):
            reason += '; the line carries a recorded scan reading of its corrected digits (image_read), which is not repeatable here without the volume'
        lns[lid] = {'group': g, 'source_id': sid, 'volume': v['title'], 'figures_in_quote': fg['quote'], 'figures_in_anchors_or_basis': fg['anchor'] + fg['as_of_basis'], 'figures_cited_in_notes': len(fg['note']),
                    'value_depends_on': depends, 'quote_mode': o.get('quote_mode') or 'exact', 'reason': reason}
    byc = collections.Counter(v['class'] for v in vols.values())
    doc = {'about': 'QC-25 lane D (DEC-QC25A-FIGURETOKENS), item 4: the evidence lines of the 26 groups whose quote, anchors, notes or as_of_basis hold a figure and whose source is not an Official Records volume read against a scan by kit_ocr_figuretoken.py. '
                    'Their figures rest on the text layer of a volume of which no scan is held (state volumes, regimental and other histories, rolls, newspapers, local texts), or of a PDF that is held but that the page tools do not render. '
                    'The owner can supply the scan PDFs (the archive.org route is refused by the agent proxy, HTTP 403: qc23/SCANLESS.json, fetch), and a volume with its PDF path in sources.json would be read by the same tool. '
                    'The classes say what a figure rests on, not that it is wrong.',
           'counts': {'lines': len(lns), 'volumes': len(vols), 'volumes_by_class': dict(byc), 'volumes_with_pdf_held': sum(1 for v in vols.values() if v['scan_pdf_held'])},
           'volumes': dict(sorted(vols.items(), key=lambda kv: -kv[1]['lines'])), 'lines': lns}
    jsave(a.out or SCANLESS_PATH, doc, indent=1)
    print('scanless: %d lines in %d volumes (pdf held: %d)' % (len(lns), len(vols), doc['counts']['volumes_with_pdf_held']))


# ------------------------------------------------------------------------------------------------------------------------------
# stage verify: the text-layer side of the table is the text layer
def stage_verify(a):
    d = jload(TABLE_PATH)
    if not d:
        raise SystemExit('no table')
    ix = {c: i for i, c in enumerate(d['columns'])}
    texts = {p: DT.text_of(p) for p in '123'}
    src = DT.sources()
    bad = n = 0
    for k in ('OR27-1', 'OR27-2', 'OR27-3'):
        got = hashlib.sha256(texts[k[-1]].encode('utf-8')).hexdigest()
        if d['sources'][k]['sha256'] != src[k]['sha256']:
            print('the table names another text for %s' % k)
            bad += 1
    for r in d['rows']:
        off, rawlen, layer = r[ix['offset']], r[ix['rawlen']], r[ix['layer']]
        n += 1
        seg = texts[str(r[ix['part']])][off:off + rawlen]
        if re.sub(r'\s+', ' ', seg).strip() != layer:
            bad += 1
            if bad <= 10:
                print('mismatch', r[:9], repr(seg))
    for m in d['misread']:
        seg = texts[str(m[0])][m[1]:m[1] + m[2]]
        if re.sub(r'\s+', ' ', seg).strip() != m[5]:
            bad += 1
            print('mismatch (misread list)', m, repr(seg))
    print('verify: %d layer tokens checked, %d mismatches' % (n, bad))
    return 1 if bad else 0


# ------------------------------------------------------------------------------------------------------------------------------
# stage reread: the segments that the first reading did not settle (tables, blotted print) are read again at other scales, and a window of figures only is read with the digits as the only characters
DIGIT_VARIANTS = (('D', 6, 2.0), ('E', 6, 3.0))      # tesseract with tessedit_char_whitelist=0123456789,. (psm 6 at two scales)


def _tess_digits(img, psm):
    import tempfile
    with tempfile.TemporaryDirectory(prefix='ftd-') as td:
        p = os.path.join(td, 'c.png')
        img.save(p)
        r = subprocess.run(['tesseract', p, 'stdout', '--psm', str(psm), '-l', 'eng', '-c', 'tessedit_char_whitelist=0123456789,.'], env=ENV, capture_output=True, text=True)
    return r.stdout


def figures_only(wtxt):
    """True when a layer window is made of figures (and the dots and rules of a table) with few letters: a whitelist reading of it keeps its shape"""
    letters = sum(1 for ch in wtxt if ch.isalpha())
    figs = sum(t[1] - t[0] for t in find_figures(wtxt))
    return figs >= 3 and letters <= 0.15 * max(1, figs + letters)


def seq_compare(all_toks, eng_sigs, pick):
    """[(engine shown or None, engine sig or None, state)] for the layer tokens at the indices of `pick` among all_toks: the sequences of digit signatures are aligned (difflib); a replaced run of equal length compares pairwise"""
    import difflib
    a = [t[3] for t in all_toks]
    b = [x[1] for x in eng_sigs]
    m = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                m[i1 + k] = (eng_sigs[j1 + k][0], eng_sigs[j1 + k][1], 'agree')
        elif tag == 'replace' and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                x = eng_sigs[j1 + k]
                m[i1 + k] = (x[0], x[1], 'agree' if x[1] == a[i1 + k] else 'diff')
    return [m.get(i, (None, None, 'unparsed')) for i in pick]


def stage_reread(a):
    import tempfile
    from PIL import Image
    tmp = tempfile.mkdtemp(prefix='figreread-')
    jobs = []
    for part in ([a.part] if a.part else ['1', '2', '3']):
        reads = load_reads(part)
        lt = DT.leaf_texts(part)
        for leaf, d in sorted(reads.items()):
            off, txt, printed = lt[leaf]
            todo = []
            for si, seg in enumerate(d['segments']):
                V = seg['variants']
                if not seg['tokens'] or not seg.get('box') or 'A' not in V:
                    continue
                wtxt = txt[seg['ws'] - off:seg['we'] - off]
                rel = [(t[0] - seg['ws'], t[1] - seg['ws'], t[2], t[3]) for t in seg['tokens']]
                resA = Aligned(wtxt, [[w[0], w[1], 0, 0, 0, 0, 0, 0, 0] for w in V['A']['words']]).compare(rel)
                if all(r[2] == 'agree' for r in resA):
                    continue
                if 'D' in V and not a.redo:
                    continue
                if len(find_figures(wtxt)) > 60:           # a whole table: not a row
                    continue
                todo.append(si)
            if todo:
                jobs.append((part, leaf, todo))
    print('reread: %d leaves, %d segments' % (len(jobs), sum(len(j[2]) for j in jobs)), flush=True)
    from concurrent.futures import ThreadPoolExecutor

    def run(job):
        part, leaf, todo = job
        cp = os.path.join(WORK, 'read', 'p%s' % part, '%04d.json' % leaf)
        d = jload(cp)
        off, txt, printed = DT.leaf_texts(part)[leaf]
        base = os.path.join(tmp, 'p%s_%d' % (part, leaf))
        subprocess.run(['pdftoppm', '-r', str(DPI), '-gray', '-f', str(leaf + 1), '-l', str(leaf + 1), '-png', '-singlefile', DT.pdf_of(part), base], check=True, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(base + '.png')
        im.load()
        for si in todo:
            seg = d['segments'][si]
            V = seg['variants']
            box = seg['box']
            wtxt = txt[seg['ws'] - off:seg['we'] - off]
            for name, psm, scale in VARIANTS:
                if name not in V:
                    words = read_crop(im, box, psm, scale)
                    V[name] = {'words': [[w[0], w[1]] for w in words], 'scan_only': []}
            if figures_only(wtxt):
                from PIL import Image as I
                x0, y0, x1, y1 = box
                W, H = im.size
                c = im.crop((max(0, x0 - 14), max(0, y0 - 14), min(W, x1 + 14), min(H, y1 + 14)))
                for name, psm, scale in DIGIT_VARIANTS:
                    cc = c.resize((max(1, int(c.size[0] * scale)), max(1, int(c.size[1] * scale))), I.LANCZOS)
                    text = _tess_digits(cc, psm)
                    V[name] = {'dtoks': [[t[2], t[3]] for t in find_figures(text)]}
            else:
                V.setdefault('D', {'dtoks': None})
        os.remove(base + '.png')
        jsave(cp, d)
        return 1
    n = 0
    with ThreadPoolExecutor(max_workers=a.threads or 3) as ex:
        for _ in ex.map(run, jobs):
            n += 1
            if n % 20 == 0:
                print('reread %d/%d leaves' % (n, len(jobs)), flush=True)
    print('reread: done %d leaves' % n)


# ------------------------------------------------------------------------------------------------------------------------------
# stage heldpdf: the lines of a source that is not an Official Records volume but of which a scan PDF is held (NPS studies, one regimental history): the page is found by the words of the quote, read at 300 dpi and compared
def _alnum(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


_PDFPAGES = {}


def pdf_pages(pdf):
    """[normalised text of page n] of a PDF (pdftotext; its own text layer, or the OCR of the scan)"""
    if pdf not in _PDFPAGES:
        r = subprocess.run(['pdftotext', '-q', os.path.join(ROOT, pdf), '-'], capture_output=True, text=True, errors='replace')
        _PDFPAGES[pdf] = [_alnum(p) for p in r.stdout.split('\f')]
    return _PDFPAGES[pdf]


def find_pdf_page(pdf, text):
    """the PDF page (1-based) whose text holds the first and the last 30 letters and digits of the passage; None if no page or several pages do"""
    key = _alnum(text)
    if len(key) < 25:
        return None
    pages = pdf_pages(pdf)
    head, tail = key[:30], key[-30:]
    hits = [i + 1 for i, p in enumerate(pages) if head in p]
    if len(hits) > 1:
        hits = [i for i in hits if tail in pages[i - 1]] or hits
    if len(hits) == 1:
        return hits[0]
    # a passage that runs across a page: the head on one page and the tail on the next
    h2 = [i + 1 for i, p in enumerate(pages) if head in p]
    return h2[0] if h2 else None


def stage_heldpdf(a):
    import tempfile
    from PIL import Image
    recs = source_records()
    lines = load_lines()
    out = []
    tmp = tempfile.mkdtemp(prefix='figheld-')
    cache = {}
    for lid, (g, o) in sorted(lines.items()):
        sid = o.get('source_id')
        if not sid or sid in PARTS:
            continue
        rec = recs.get(sid)
        pdf = held_pdf_of(rec) if rec else None
        if not pdf:
            continue
        passages = []
        if isinstance(o.get('quote'), str):
            passages.append(('quote', o['quote'], o.get('offset')))
        for an in o.get('anchor') or []:
            if isinstance(an, dict) and isinstance(an.get('text'), str):
                passages.append(('anchor', an['text'], an.get('offset')))
        for kind, text, poff in passages:
            toks = find_figures(text)
            if not toks:
                continue
            lp = os.path.join(ROOT, rec['local_path'])
            if lp not in cache:
                with open(lp, encoding='utf-8', newline='') as fh:
                    cache[lp] = fh.read()
            raw = cache[lp]
            ctx = raw[max(0, poff - 90):poff + len(text) + 90] if isinstance(poff, int) else text
            page = find_pdf_page(pdf, ctx) or find_pdf_page(pdf, text)
            if page is None:
                out.append({'line': lid, 'region': kind, 'source_id': sid, 'pdf': pdf, 'pdf_page': None, 'tokens': [[t[2], t[3], None, None, 'unsettled'] for t in toks], 'note': 'the passage was not found on one page of the PDF'})
                continue
            ck = (pdf, page)
            if ck not in cache:
                base = os.path.join(tmp, 'pg')
                subprocess.run(['pdftoppm', '-r', str(DPI), '-gray', '-f', str(page), '-l', str(page), '-png', '-singlefile', os.path.join(ROOT, pdf), base], check=True, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                im = Image.open(base + '.png')
                im.load()
                words = {}
                for name, psm in (('A', 4), ('B', 6)):
                    words[name] = DT._tess_words(im, psm)
                os.remove(base + '.png')
                cache[ck] = words
            res = {}
            for name, words in cache[ck].items():
                res[name] = Aligned(text, words).compare([(t[0], t[1], t[2], t[3]) for t in toks])
            rows = []
            for i, t in enumerate(toks):
                ra, rb = res['A'][i], res['B'][i]
                if ra[2] == 'agree' or rb[2] == 'agree':
                    rows.append([t[2], t[3], ra[1] or rb[1], 'A' if ra[2] == 'agree' else 'B', 'agree'])
                else:
                    other = ra[1] if ra[2] == 'diff' else rb[1]
                    rows.append([t[2], t[3], other, 'A %s; B %s' % (ra[1] or '?', rb[1] or '?'), 'unsettled' if (ra[2] != 'diff' or rb[2] != 'diff' or ra[1] != rb[1]) else MISREAD_TEXT])
            out.append({'line': lid, 'region': kind, 'source_id': sid, 'pdf': pdf, 'pdf_page': page, 'tokens': rows})
    jsave(os.path.join(WORK, 'held.json'), out, indent=0)
    c = collections.Counter(t[4] for x in out for t in x['tokens'])
    print('held-PDF passages %d: %s' % (len(out), dict(c)))


# ------------------------------------------------------------------------------------------------------------------------------

# ------------------------------------------------------------------------------------------------------------------------------
# QC-25 part A (DEC-QC25B-NAMETOKENS): the same comparison for the LETTERS of names. Lane D compared figures; a letter that the text layer misprints in a name ('Kice' for Rice, 'Boiling' for Bolling,
# 'E.' for the initial R.) was copied by quotes and anchors whose value was already corrected. Every alphabetic word of the quote, the anchors and the as_of_basis texts of every Official Records line is compared with
# the second engine's full-leaf reading (tmp/daytoken/read) at its aligned place; a disagreement is classed by the vocabulary of the volume (a layer word that occurs rarely in the volume while the engine's occurs often is
# a layer garble to look at; a layer word that the volume prints often is the page's) and the ones that remain are read by eye on a 300 dpi crop (contact sheets of the printed row).
NAME_WORK = os.path.join(ROOT, 'tmp', 'nametoken')
NAME_TABLE = os.path.join(Q25, 'NAMETOKENS.json')
NAME_DISP = os.path.join(Q25, 'nametoken-dispositions.json')
_ALPHA = re.compile(r"[A-Za-z][A-Za-z'\u2019\-]*[A-Za-z]|[A-Za-z]")


def _ncompact(w):
    return ''.join(ch.lower() for ch in w if ch.isalnum())


def _vocab(part):
    p = os.path.join(NAME_WORK, 'vocab%s.json' % part)
    if os.path.exists(p):
        return jload(p)
    txt = DT.text_of(part)
    c = collections.Counter(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'\u2019]*[A-Za-z]|[A-Za-z]", txt))
    c = {w: n for w, n in c.items()}
    os.makedirs(NAME_WORK, exist_ok=True)
    jsave(p, c, indent=None)
    return c


def stage_names(a):
    """every alphabetic word of the regions of the OR27 lines against the second engine's full-leaf reading -> tmp/nametoken/places-<part>.json"""
    sp = jload(os.path.join(WORK, 'spans.json'))
    parts = [a.part] if a.part else ['1', '2', '3']
    for part in parts:
        lt, starts, leaves = leaf_starts(part)
        raw = DT.text_of(part)
        per_leaf = {}
        for lid, rec in sp.items():
            if PARTS.get(rec['source_id']) != part:
                continue
            for r in rec['regions']:
                for (leaf, s, e) in segments_of(part, r['start'], r['end'], lt, starts, leaves):
                    per_leaf.setdefault(leaf, []).append((lid, r['kind'], s, e))
        voc = _vocab(part)
        out = {}
        for n, (leaf, regs) in enumerate(sorted(per_leaf.items())):
            lo, txt, printed = lt[leaf]
            cp = DT.cache_path(part, leaf)
            if not os.path.exists(cp):
                continue
            cd = jload(cp)
            stext, soffs = DT.scan_text(cd['words'])
            la, lidx = DT.compact(txt)
            sa, sidx = DT.compact(stext)
            blocks = DT.align_map(la, sa)
            for (lid, kind, s, e) in regs:
                seg = raw[s:e]
                for m in _ALPHA.finditer(seg):
                    w = m.group(0)
                    off = s + m.start()
                    key = off
                    pl = out.get(key)
                    if pl is None:
                        cs, ce = bisect.bisect_left(lidx, off - lo), bisect.bisect_left(lidx, off - lo + len(w))
                        b0, b1 = DT.map_pos(blocks, cs), DT.map_pos(blocks, ce)
                        b0, b1 = max(0, min(b0, len(sidx) - 1)), max(0, min(b1, len(sidx)))
                        if not sidx or b1 <= b0:
                            eng, st = None, 'unparsed'
                        else:
                            c0, c1 = sidx[b0], sidx[b1 - 1] + 1
                            while c0 > 0 and not stext[c0 - 1].isspace():
                                c0 -= 1
                            while c1 < len(stext) and not stext[c1].isspace():
                                c1 += 1
                            eng = stext[c0:c1].replace('\n', ' ')
                            ec = {_ncompact(x) for x in eng.split()}
                            ec |= {_ncompact(x) for y in eng.split() for x in re.split(r'[-\u2013]', y)}
                            st = 'agree' if (_ncompact(w) in ec or (off > 0 and raw[off - 1].isdigit())) else 'diff'
                        pl = {'part': part, 'leaf': leaf, 'page': printed, 'off': off, 'end': off + len(w), 'layer': w, 'engine': eng, 'status': st, 'ids': []}
                        out[key] = pl
                    if lid not in pl['ids'] and len(pl['ids']) < 12:
                        pl['ids'].append(lid)
            if n % 100 == 0:
                print(part, n, len(per_leaf), len(out), flush=True)
        rows = []
        cnt = collections.Counter()
        for pl in out.values():
            cnt[pl['status']] += 1
            if pl['status'] == 'agree':
                continue
            lw, ew = pl['layer'].lower(), (pl['engine'] or '')
            ewords = [x for x in re.findall(r"[A-Za-z][A-Za-z'\u2019\-]*[A-Za-z]|[A-Za-z]", ew)]
            pl['lfreq'] = voc.get(lw.strip("'-"), 0)
            best = max(ewords, key=lambda x: _sim(x.lower(), lw)) if ewords else None
            pl['ebest'] = best
            pl['esim'] = round(_sim(best.lower(), lw), 3) if best else 0
            pl['efreq'] = voc.get(best.lower(), 0) if best else 0
            rows.append(pl)
        jsave(os.path.join(NAME_WORK, 'places-%s.json' % part), {'counts': cnt, 'rows': rows}, indent=None)
        print('part %s: %d places, %s' % (part, len(out), dict(cnt)))



_STOPNAME = {'the', 'and', 'for', 'was', 'were', 'his', 'her', 'its', 'not', 'with', 'from', 'that', 'this', 'which', 'had', 'has', 'are', 'but', 'who', 'one', 'two', 'all', 'out', 'men', 'our', 'their', 'there', 'then',
             'brigade', 'division', 'regiment', 'corps', 'infantry', 'battery', 'artillery', 'cavalry', 'colonel', 'captain', 'major', 'general', 'lieutenant', 'report', 'killed', 'wounded', 'missing'}


def _free_strings(o):
    """the free text of a line that is not its own quote or anchors: note, value.* strings, unit_name, distinct_basis, waivers"""
    out = []

    def walk(x, k=None):
        if isinstance(x, str):
            if k not in ('quote', 'text', 'id', 'unit_id', 'source_id', 'report_id', 'parent_unit_id', 'derived_from', 'supersedes', 'conflict', 'image_read', 'crop', 'file'):
                out.append(x)
        elif isinstance(x, dict):
            for kk, y in x.items():
                if kk in ('anchor', 'as_of_basis', 'image_read', 'image', 'conflict'):
                    continue
                walk(y, kk)
        elif isinstance(x, list):
            for y in x:
                walk(y, k)
    walk(o)
    return out


def _initials_mismatch(o, raw_by_region):
    """[(token in the region, expected initial, offset)] where the value's name has surname S and the initials I1 I2 before it, and a region prints S with other initials before it"""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    nm = v.get('name') if isinstance(v.get('name'), str) else None
    out = []
    if not nm:
        return out
    toks = [t for t in re.split(r'\s+', nm.strip()) if t]
    if len(toks) < 3:
        return out
    sur = toks[-1].strip(',.').lower()
    inits = [t for t in toks[:-1] if re.fullmatch(r'[A-Z]\.?', t)]
    if not inits or len(sur) < 3:
        return out
    for (s, text) in raw_by_region:
        for m in re.finditer(r'((?:[A-Za-z]\.\s*){1,3})' + re.escape(toks[-1].strip(',.')) + r'\b', text):
            got = re.findall(r'[A-Za-z]', m.group(1))
            want = [t[0] for t in toks[:-1] if t[0].isalpha()]
            if len(got) == len(want) and any(g.upper() != w.upper() for g, w in zip(got, want)) and all(w.isupper() for w in want):
                # the initial that differs
                for k, (g, w) in enumerate(zip(got, want)):
                    if g.upper() != w.upper() and re.fullmatch(r'[A-Za-z]', g):
                        pos = [mm for mm in re.finditer(r'[A-Za-z](?=\.)', m.group(1))]
                        if k < len(pos):
                            out.append((g, w, s + m.start(1) + pos[k].start()))
    return out


def stage_namecand(a):
    """the name tokens that matter: (a) a token of a quote or anchor that is near (letters) a name word of the line's own value or note but not equal to it (the line corrects it in the value and copies it in the quote), (b) an initial of the quote that differs
    from the initial of value.name beside the same surname, (c) a token of value.name that the engine reads otherwise -> tmp/nametoken/cands.json"""
    sp = jload(os.path.join(WORK, 'spans.json'))
    lines = {}
    for g, f in group_files():
        for ln in open(f, encoding='utf-8'):
            if ln.strip():
                o = json.loads(ln)
                if o.get('type') == 'evidence' and o.get('id') in sp:
                    lines[o['id']] = o
    vocs = {p: _vocab(p) for p in '123'}
    raws = {p: DT.text_of(p) for p in '123'}
    places = {}
    for p in '123':
        pj = jload(os.path.join(NAME_WORK, 'places-%s.json' % p))
        for r in pj['rows']:
            places[(p, r['off'])] = r
    out = []
    for lid, rec in sp.items():
        o = lines.get(lid)
        if not o:
            continue
        part = PARTS.get(rec['source_id'])
        raw = raws[part]
        voc = vocs[part]
        pool = set()
        v0 = o.get('value') if isinstance(o.get('value'), dict) else {}
        for t in (v0.get('name'), v0.get('designation'), v0.get('place'), v0.get('label_read'), o.get('unit_name')):
            for w in re.findall(r"[A-Za-z][A-Za-z'\u2019]*[A-Za-z]", t if isinstance(t, str) else ''):
                if len(w) >= 4:
                    pool.add(re.sub(r"['\u2019]s$", '', w.lower()).strip("'"))
        regs = []
        for r in rec['regions']:
            regs.append((r['start'], raw[r['start']:r['end']], r['kind']))
        seen = set()
        for (s0, text, kind) in regs:
            for m in _ALPHA.finditer(text):
                w = m.group(0)
                wl = re.sub(r"['\u2019]s$", '', w.lower()).strip("'-")
                if len(wl) < 4 or wl in pool or wl in _STOPNAME:
                    continue
                best = None
                for n in pool:
                    if n == wl or abs(len(n) - len(wl)) > 2 or n in _STOPNAME:
                        continue
                    sim = _sim(n, wl)
                    if sim >= 0.72 and (best is None or sim > best[0]):
                        best = (sim, n)
                pl0 = places.get((part, s0 + m.start()))
                if best and (voc.get(wl, 0) <= 30 or voc.get(best[1], 0) >= 8 * voc.get(wl, 0)) and pl0 and pl0['status'] in ('diff', 'unparsed'):
                    off = s0 + m.start()
                    if (off, 'a') in seen:
                        continue
                    seen.add((off, 'a'))
                    pl = places.get((part, off))
                    out.append({'id': lid, 'kind': 'a', 'part': part, 'off': off, 'end': off + len(w), 'layer': w, 'expect': best[1], 'sim': round(best[0], 3), 'region': kind,
                                'engine': pl['engine'] if pl else None, 'estatus': pl['status'] if pl else 'agree-or-absent'})
        for (g, w, off) in _initials_mismatch(o, [(s0, t) for (s0, t, k) in regs]):
            out.append({'id': lid, 'kind': 'b', 'part': part, 'off': off, 'end': off + 1, 'layer': g, 'expect': w, 'sim': 0, 'region': 'quote/anchor', 'engine': None, 'estatus': ''})
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        if isinstance(v.get('name'), str):
            nms = {x.lower().strip("'.,") for x in re.findall(r"[A-Za-z][A-Za-z'\u2019]*[A-Za-z]", v['name']) if len(x) >= 4}
            for (s0, text, kind) in regs:
                for m in _ALPHA.finditer(text):
                    w = m.group(0)
                    if w.lower().strip("'-") in nms:
                        off = s0 + m.start()
                        pl = places.get((part, off))
                        if pl and pl['status'] == 'diff' and pl['ebest'] and pl['esim'] >= 0.6 and (off, 'c') not in seen:
                            seen.add((off, 'c'))
                            out.append({'id': lid, 'kind': 'c', 'part': part, 'off': off, 'end': off + len(w), 'layer': w, 'expect': pl['ebest'], 'sim': pl['esim'], 'region': kind, 'engine': pl['engine'], 'estatus': 'diff'})
    os.makedirs(NAME_WORK, exist_ok=True)
    jsave(os.path.join(NAME_WORK, 'cands.json'), out, indent=0)
    c = collections.Counter(x['kind'] for x in out)
    print('candidates: %d (%s) in %d lines' % (len(out), dict(c), len({x['id'] for x in out})))



# the initials that the second reader of QC-25 saw copied from the layer by eye (qc25/second/s4.families.json): the place is found by the line's own quote or anchor
EXTRA_NAMES = {'cs-hood:0137': (r'(Caminhell)', 'Campbell'), 'us-1c:0329': (r'(WiUiam)', 'William')}
S4_INITIALS = {'cs-art-2c:0121': (r'\b(E)\.\s+SNOWDEN', 'R'), 'cs-johnson:0137': (r'\b(E)\.\s+H\.\s+Dungan', 'R'), 'cs-johnson:0162': (r'\b(E)\.\s+H\.\s+Dungan', 'R'), 'us-1c:0187': (r'Gabriel\s+(E)\.', 'R'),
               'us-1c:0198': (r'Gabriel\s+(E)\.', 'R'), 'us-2c-1d:0025': (r'Col\.\s+(E)\.\s+Byrnes', 'R'), 'us-2c-1d:0082': (r'Col\.\s+(E)\.\s+C\.\s+Bentley', 'R'), 'us-2c-1d:0115': (r'John\s+(E)\.\s+Brooke', 'R'),
               'us-art-corps:0051': (r'James\s+(B)\.\s+Smith', 'E')}


def _ack(o, token):
    """True when a note, value.note or detail of the line names the layer's token (the line says what the layer prints) or the quote carries a recorded scan reading of it"""
    for t in _free_strings(o):
        if token in t:
            return True
    ir = o.get('image_read')
    return isinstance(ir, dict) and any(token in (c.get('ocr') or '') for c in ir.get('changes') or [])


def stage_nameeye(a):
    """the places to be read by eye -> tmp/nametoken/eye.json: the candidates of kind a whose expected word is a word of value.name, kind b, kind c whose engine word is a plausible word, and the initials that the second reader saw"""
    cands = jload(os.path.join(NAME_WORK, 'cands.json'))
    sp = jload(os.path.join(WORK, 'spans.json'))
    lines = {}
    for g, f in group_files():
        for ln in open(f, encoding='utf-8'):
            if ln.strip():
                o = json.loads(ln)
                if o.get('type') == 'evidence':
                    lines[o['id']] = o
    vocs = {p: _vocab(p) for p in '123'}
    out = {}
    for x in cands:
        o = lines[x['id']]
        v = o.get('value') if isinstance(o.get('value'), dict) else {}
        nm = v.get('name') if isinstance(v.get('name'), str) else ''
        nw = [re.sub(r"['\u2019]s$", '', w.lower()) for w in re.findall(r"[A-Za-z'\u2019]+", nm)]
        keep = False
        if x['kind'] == 'a' and x['expect'] in nw:
            keep = True
        elif x['kind'] == 'b':
            keep = True
        elif x['kind'] == 'c':
            ef = vocs[x['part']].get(re.sub(r'[^a-z]', '', (x['expect'] or '').lower()), 0)
            keep = ef >= 3 and x['sim'] >= 0.7
        if not keep:
            continue
        key = '%s:%d' % (x['part'], x['off'])
        e = out.setdefault(key, dict(x, ids=[]))
        e['ids'].append(x['id'])
    # tokens that the reading of a line found by hand (the heading of a report whose name the line corrects)
    for lid, (rx, want) in EXTRA_NAMES.items():
        rec = sp.get(lid)
        if not rec or lid not in lines:
            continue
        part = PARTS[rec['source_id']]
        raw = DT.text_of(part)
        for r in rec['regions']:
            m = re.search(rx, raw[r['start']:r['end']])
            if m:
                off = r['start'] + m.start(1)
                key = '%s:%d' % (part, off)
                e = out.setdefault(key, {'id': lid, 'kind': 'a', 'part': part, 'off': off, 'end': off + len(m.group(1)), 'layer': m.group(1), 'expect': want, 'sim': 0, 'region': r['kind'], 'engine': None, 'estatus': '', 'ids': []})
                if lid not in e['ids']:
                    e['ids'].append(lid)
    # the initials of the second reader
    for lid, (rx, want) in S4_INITIALS.items():
        rec = sp.get(lid)
        if not rec or lid not in lines:
            continue
        part = PARTS[rec['source_id']]
        raw = DT.text_of(part)
        for r in rec['regions']:
            seg = raw[r['start']:r['end']]
            m = re.search(rx, seg)
            if m:
                off = r['start'] + m.start(1)
                key = '%s:%d' % (part, off)
                e = out.setdefault(key, {'id': lid, 'kind': 'b', 'part': part, 'off': off, 'end': off + 1, 'layer': raw[off], 'expect': want, 'sim': 0, 'region': r['kind'], 'engine': None, 'estatus': '', 'ids': []})
                if lid not in e['ids']:
                    e['ids'].append(lid)
    jsave(os.path.join(NAME_WORK, 'eye.json'), out, indent=0)
    print('places to read by eye: %d' % len(out))


def stage_namesheets(a):
    eye = jload(os.path.join(NAME_WORK, 'eye.json'))
    done = jload(NAME_DISP) if (a.part == 'missing' and os.path.exists(NAME_DISP)) else {}
    eye = {k: x for k, x in eye.items() if k not in done}
    targets = []
    for key, x in sorted(eye.items(), key=lambda kv: (kv[1]['part'], kv[1]['off'])):
        lt, starts, leaves = leaf_starts(x['part'])
        leaf = segments_of(x['part'], x['off'], x['end'], lt, starts, leaves)[0][0]
        pl = {'part': x['part'], 'leaf': leaf, 'off': x['off'], 'end': x['end'], 'printed_page': lt[leaf][2], 'layer': '%s>%s' % (x['layer'], x['expect']), 'scan_sig': (x['engine'] or '?')[:18], 'layer_word': x['layer']}
        targets.append((key, pl, x['ids']))
    items = make_items(targets)
    m = make_sheets(items, a.prefix or 'name', per=a.per or 10)
    print('name sheets: %d places in %d rows on %d sheets' % (len(targets), len(items), len(m)))


def stage_namerecord(a):
    """--prefix name --sheet name-000.png --ids "1:P" "2:L" "3:P=Rice": item number, verdict P (the page prints the expected word / the engine's word), L (the page prints the layer's), U (not settled) with an optional reading"""
    man = jload(os.path.join(WORK, 'sheets', '%s-manifest.json' % (a.prefix or 'name')))
    items = man[a.sheet]
    d = jload(NAME_DISP) if os.path.exists(NAME_DISP) else {}
    n = 0
    for spec in a.ids:
        num, vs = spec.split(':', 1)
        keys = items[int(num) - 1][0]
        vl = [v.strip() for v in vs.split(',')]
        if len(vl) == 1 and vl[0].endswith('*'):
            vl = [vl[0][:-1]] * len(keys)
        if len(vl) != len(keys):
            raise SystemExit('item %s has %d targets, %d verdicts given' % (num, len(keys), len(vl)))
        for key, v in zip(keys, vl):
            verdict, _, reading = v.partition('=')
            d[key] = [verdict, reading or None, 'eye, sheet %s item %s' % (a.sheet, num)]
            n += 1
    jsave(NAME_DISP, d, indent=0)
    print('recorded %d readings (%d in the file)' % (n, len(d)))



def _case_like(layer, word):
    """the expected word in the case of the layer's token ('HAREIS' -> 'HARRIS', 'Kice' -> 'Rice', 'E' -> 'R')"""
    if len(layer) > 1 and layer.isupper():
        return word.upper()
    if layer[:1].isupper():
        return word[:1].upper() + word[1:]
    return word


def stage_namebuild(a):
    """tmp/nametoken + the dispositions by eye -> qc25/NAMETOKENS.json: the counts of the comparison, every place read by eye (line, token, expected word, scan reading, status) and the 'misread' list that the rule NAME_TOKEN_MISREAD reads"""
    eye = jload(os.path.join(NAME_WORK, 'eye.json'))
    d = jload(NAME_DISP)
    counts = {}
    for p in '123':
        pj = jload(os.path.join(NAME_WORK, 'places-%s.json' % p))
        counts['OR27-' + p] = dict(pj['counts'])
    lt = {p: leaf_starts(p) for p in '123'}
    rows, mis = [], []
    for key, x in sorted(eye.items(), key=lambda kv: (kv[1]['part'], kv[1]['off'])):
        verdict, reading, how = d.get(key, ['unread', None, ''])
        part = x['part']
        leaf = segments_of(part, x['off'], x['end'], lt[part][0], lt[part][1], lt[part][2])[0][0]
        page = lt[part][0][leaf][2]
        status = {'P': MISREAD_TEXT, 'L': 'agree', 'U': 'unsettled'}.get(verdict, 'unsettled')
        scan = reading or (_case_like(x['layer'], x['expect']) if verdict == 'P' else (x['layer'] if verdict == 'L' else None))
        rows.append([x['ids'][0], x['region'], x['kind'], int(part), leaf, page, x['off'], x['end'] - x['off'], x['layer'], x['expect'], x['engine'], scan, status, len(x['ids'])])
        if status == MISREAD_TEXT:
            mis.append([int(part), x['off'], x['end'] - x['off'], leaf, page, x['layer'], scan, status])
    doc = {'_doc': 'QC-25 part A (DEC-QC25B-NAMETOKENS): the letters of the names of the text layer of OR27-1, OR27-2 and OR27-3 against the second engine and the scan. counts: the alphabetic words of the quotes, anchors and basis texts of the 4,951 Official Records '
                   'lines of the 26 groups compared with the second engine\'s full-leaf reading of tmp/daytoken at their aligned place (agree / diff / unparsed: a table, a column or a page the alignment cannot place). A diff is a candidate when it is a word near a word of '
                   'value.name (or of the designation, the place, the label) of the same line that the line gives corrected, or an initial that differs from the initial of value.name beside the same surname, or a word of value.name that the engine reads otherwise; '
                   'every candidate was read by eye on a 300 dpi crop of the printed row (tools/bt/kit_ocr_figuretoken.py nameeye, namesheets, namerecord; verdict P: the page prints the expected word, the layer misprints it; L: the page prints the layer\'s; U: the crop does not '
                   'show the token). rows: [line, region, kind, part, leaf, printed page, offset, length, layer, expected, engine, scan, status, lines]; misread: the places that the scan prints otherwise than the layer [part, offset, rawlen, leaf, printed page, layer, scan, status].',
           'counts': counts, 'columns': ['line', 'region', 'kind', 'part', 'leaf', 'printed_page', 'offset', 'rawlen', 'layer', 'expected', 'engine', 'scan', 'status', 'lines'], 'rows': rows,
           'misread': mis, 'by_verdict': dict(collections.Counter(r[12] for r in rows))}
    jsave(NAME_TABLE, doc, indent=0)
    print('NAMETOKENS.json: %d places read by eye, %d misread by the text layer, %s' % (len(rows), len(mis), doc['by_verdict']))


def stage_held(a):
    """QC-25 part B (DEC-QC25C-HELDVOLUMES): the figure and name tokens of every line of a volume of which a scan PDF is held (the state volumes, the regimental histories, Fox, Fremantle, SHSP ...): the stages are those of
    tools/bt/kit_ocr_figuretoken_held.py (inventory, pages, locate, read, compare, needb, triage, sheets, record, build, scanless); the first argument after 'held' names the stage"""
    import kit_ocr_figuretoken_held as H
    sub = (a.ids or ['inventory'])[0]
    sys.argv = [sys.argv[0], sub] + [x for x in sys.argv[3:]]
    return H.main()


STAGES = {}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('stage', choices=['spans', 'names', 'namecand', 'nameeye', 'namesheets', 'namerecord', 'namebuild', 'read', 'reread', 'compare', 'table', 'sheets', 'record', 'build', 'verify', 'scanless', 'heldpdf', 'held'])
    ap.add_argument('--part')
    ap.add_argument('--worker')
    ap.add_argument('--redo', action='store_true')
    ap.add_argument('--threads', type=int)
    ap.add_argument('--first', type=int)
    ap.add_argument('--last', type=int)
    ap.add_argument('--per', type=int)
    ap.add_argument('--out')
    ap.add_argument('--prefix')
    ap.add_argument('--covered', nargs='*')
    ap.add_argument('--sheet')
    ap.add_argument('--ids', nargs='*')
    a = ap.parse_args()
    fn = globals().get('stage_' + a.stage)
    sys.exit(fn(a) or 0)


if __name__ == '__main__':
    main()
