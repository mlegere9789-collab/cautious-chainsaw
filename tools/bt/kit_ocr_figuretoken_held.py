"""QC-25 part B (DEC-QC25C-HELDVOLUMES): the figure-token and name-token check over every evidence line whose source is a volume of which a scan PDF is held (the held-PDF volumes).

Lane D (kit_ocr_figuretoken.py) read OR27-1, OR27-2, OR27-3 and nine held PDFs; the lists of scan-less volumes (qc23/SCANLESS.json, qc25/SCANLESS-FIGURES.json) were made before the other PDFs were fetched
(tmp/digits2/pdf: the state volumes, the regimental histories, Fox, Fremantle, SHSP, Alexander, the Maine, New York, New Jersey, Pennsylvania, Michigan, Minnesota, Indiana and Ohio books, Kepler, Floyd, Vautier ...) and
stayed stale. This tool takes the inventory of every PDF and leaf image held under tmp/, maps each to the sources of the evidence (the archive identifier of the source record, or the stem of its text), builds the
printed-page-to-leaf map of each book (the printed page numbers that the PDF's own text layer prints at the head and the foot of each leaf), finds the leaf of every passage of every line (quote, anchors, as_of_basis texts
and contexts), reads the leaf at 300 dpi with a second engine (tesseract, two page-segmentation modes) and compares, token by token, the figures and the letters of the words of a name with the text layer of the source:

    figure token   a word that holds a digit (kit_ocr_figuretoken.find_figures); its key is the digit signature
    name token     a capitalised word of three letters or more, or an initial ('R.'): its key is its letters; the words of the passage that the engine reads otherwise in both modes are compared on the crop
    status         agree | misread-by-text-layer (settled by eye on a 300 dpi crop: the page prints another reading than the source's text layer) | misread-by-engine | unsettled (the eye could not tell, or the place
                   could not be read) | engine-differs (the engine reads another word in one mode only: not read by eye, listed)

Stages (heavy ones run under tools/horde/bench.sh and tools/horde/memcap.py, one at a time):
    python -I tools/bt/kit_ocr_figuretoken_held.py inventory        every PDF and leaf image under tmp/ -> qc25/HELD-INVENTORY.json (and the source map used by the other stages)
    python -I tools/bt/kit_ocr_figuretoken_held.py pages            pdftotext of every needed book, the printed-page-to-leaf model of each -> tmp/figuretoken/held/pages/, qc25/held-pagemodels.json
    python -I tools/bt/kit_ocr_figuretoken_held.py locate           the leaf of every passage of every line of a held source -> tmp/figuretoken/held/spans.json
    python -I tools/bt/kit_ocr_figuretoken_held.py read [--worker I/N]   render and read the leaves (psm 4 and 6) -> tmp/figuretoken/held/read/
    python -I tools/bt/kit_ocr_figuretoken_held.py compare          figure and name tokens against the engine -> tmp/figuretoken/held/table.json
    python -I tools/bt/kit_ocr_figuretoken_held.py sheets           crops of the disagreements for the eye -> tmp/figuretoken/held/sheets/
    python -I tools/bt/kit_ocr_figuretoken_held.py build            table + dispositions -> qc25/FIGURETOKENS-HELD.json
    python -I tools/bt/kit_ocr_figuretoken_held.py scanless         rewrite qc23/SCANLESS.json and qc25/SCANLESS-FIGURES.json so that they list only the volumes of which no scan is held
Nothing under docs/ is written except by inventory, pages, build and scanless (and the dispositions by hand)."""
import argparse, bisect, collections, glob, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import kit_ocr_figuretoken as FT
import kit_ocr_daytoken as DT
import kit_digit_scan_all as D
import kit_evidence_lib as K

Q25 = FT.Q25
WORK = os.path.join(ROOT, 'tmp', 'figuretoken', 'held')
INV_PATH = os.path.join(Q25, 'HELD-INVENTORY.json')
MODEL_PATH = os.path.join(Q25, 'held-pagemodels.json')
TABLE_PATH = os.path.join(Q25, 'FIGURETOKENS-HELD.json')
DISP_PATH = os.path.join(Q25, 'figuretoken-held-dispositions.json')
DPI = 300
ENV = FT.ENV
jload, jsave = FT.jload, FT.jsave
find_figures = FT.find_figures


# ------------------------------------------------------------------------------------------------------------------------------
# inventory
def _walk_pdfs():
    out = []
    for base, dirs, files in os.walk(os.path.join(ROOT, 'tmp')):
        if os.sep + '.git' in base or os.path.islink(base):
            dirs[:] = []
            continue
        for fn in files:
            if fn.lower().endswith('.pdf'):
                out.append(os.path.join(base, fn))
    return sorted(out)


def evidence_lines():
    """{line id: (group, line)} of every evidence line of the 26 groups"""
    return FT.load_lines()


def source_map(pdfs):
    """({source id: (archive id, pdf path relative to the root, local text path)} for every source of the evidence that has a held PDF, {source id: n lines}, {source id: record})"""
    recs = FT.source_records()
    stems = collections.defaultdict(list)
    for p in pdfs:
        stems[os.path.splitext(os.path.basename(p))[0].lower()].append(os.path.relpath(p, ROOT).replace('\\', '/'))
    cnt = collections.Counter()
    for _lid, (_g, o) in evidence_lines().items():
        if o.get('source_id'):
            cnt[o['source_id']] += 1
    out = {}
    for sid in cnt:
        if sid in FT.PARTS:
            continue
        r = recs.get(sid)
        if not r:
            continue
        pdf = FT.held_pdf_of(r)
        if pdf:
            out[sid] = (D.archive_id(r) or os.path.splitext(os.path.basename(pdf))[0], pdf, r.get('local_path'))
            continue
        aid = (D.archive_id(r) or '').lower()
        lp = os.path.basename(r.get('local_path') or '').lower()
        cand = stems.get(aid) or [v[0] for s, v in stems.items() if s and (s in lp)]
        if cand:
            out[sid] = (D.archive_id(r) or os.path.splitext(os.path.basename(cand[0]))[0], cand[0], r.get('local_path'))
    # a scan of another digitisation of the same volume (a different archive identifier or no text stem in common): the manifest names the sources it serves
    # (docs/battle-theatre/GOVERNANCE/library/acquired-scans.json, key 'serves_sources'); the line then reads against that scan like any held volume
    man = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'library', 'acquired-scans.json')
    if os.path.isfile(man):
        for _sha, e in (json.load(open(man, encoding='utf-8')).get('scans') or {}).items():
            rel = re.sub(r'\s*\(.*$', '', e.get('local_path') or '').strip()
            if not rel or not os.path.isfile(os.path.join(ROOT, rel)):
                continue
            for sid in e.get('serves_sources') or []:
                r = recs.get(sid)
                if sid in cnt and r and sid not in out:
                    out[sid] = (os.path.splitext(os.path.basename(rel))[0], rel, r.get('local_path'))
    return out, cnt, recs


def stage_inventory(a):
    pdfs = _walk_pdfs()
    smap, cnt, recs = source_map(pdfs)
    by_pdf = collections.defaultdict(list)
    for sid, (aid, pdf, lp) in smap.items():
        by_pdf[pdf].append(sid)
    leaf_imgs = collections.defaultdict(list)
    for base in (os.path.join(ROOT, 'tmp', 'digits2', 'img'), os.path.join(ROOT, 'tmp', 'kit-plan', 'img')):
        if not os.path.isdir(base):
            continue
        for fn in sorted(os.listdir(base)):
            m = re.match(r'^(.+?)-(?:L|P)(\d+)-d(\d+)\.png$', fn)
            if m:
                leaf_imgs[m.group(1)].append(int(m.group(2)))
    rows = []
    for p in pdfs:
        rel = os.path.relpath(p, ROOT).replace('\\', '/')
        n = None
        r = subprocess.run(['pdfinfo', p], capture_output=True, text=True)
        m = re.search(r'Pages:\s+(\d+)', r.stdout)
        if m:
            n = int(m.group(1))
        sids = sorted(by_pdf.get(rel, []))
        rows.append({'pdf': rel, 'bytes': os.path.getsize(p), 'pages': n, 'archive_id': os.path.splitext(os.path.basename(p))[0], 'sources': sids, 'lines': sum(cnt[s] for s in sids),
                     'leaf_images': len(leaf_imgs.get(os.path.splitext(os.path.basename(p))[0], []))})
    doc = {'_doc': 'QC-25 part B (DEC-QC25C-HELDVOLUMES): every PDF held under tmp/ (the scans of the volumes), the sources of the evidence that each holds (matched by the archive identifier of the source record or by the stem of its text), the number of '
                   'evidence lines of those sources, and the leaf images held (tmp/digits2/img: renders at 400 dpi of the leaves the digit scan read). A PDF with no source is held for no evidence line (a reference or an unrelated study).',
           'pdfs': rows, 'leaf_images': {k: v for k, v in sorted(leaf_imgs.items())}, 'sources': {sid: {'archive_id': aid, 'pdf': pdf, 'text': lp, 'lines': cnt[sid]} for sid, (aid, pdf, lp) in sorted(smap.items())},
           'totals': {'pdfs': len(rows), 'pdfs_with_lines': sum(1 for r in rows if r['sources']), 'sources_with_pdf': len(smap), 'lines_with_pdf': sum(cnt[s] for s in smap), 'lines_non_or27': sum(v for k, v in cnt.items() if k not in FT.PARTS)}}
    jsave(INV_PATH, doc)
    print(json.dumps(doc['totals']))


# ------------------------------------------------------------------------------------------------------------------------------
# pages: pdftotext per book and the page model
def _alnum(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


def _pages_path(aid):
    return os.path.join(WORK, 'pages', aid + '.json')


def book_pages(aid, pdf):
    """{'n': pages, 'alnum': [compact text of leaf k+1], 'head': [first 3 non-empty lines], 'tail': [last 3 non-empty lines]} (cached)"""
    p = _pages_path(aid)
    d = jload(p)
    if d:
        return d
    r = subprocess.run(['pdftotext', '-q', os.path.join(ROOT, pdf), '-'], capture_output=True, text=True, errors='replace')
    pages = r.stdout.split('\f')
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    how = 'pdftotext'
    if sum(1 for t in pages if len(t.strip()) > 80) < 0.05 * max(1, len(pages)):
        # a scan without a text layer (a Google scan): the page texts are those of the item's hOCR search text, leaf for leaf when the counts are equal
        hp = D.hocr_pages(aid)
        if hp and len(hp) == len(pages):
            pages, how = hp, 'hocr'
        elif hp:
            how = 'hocr-count-differs(%d, %d)' % (len(hp), len(pages))
            pages = hp
        else:
            how = 'no text'
    d = {'n': len(pages), 'how': how, 'alnum': [], 'head': [], 'tail': []}
    for t in pages:
        d['alnum'].append(_alnum(t))
        ls = [x.strip() for x in t.split('\n') if x.strip()]
        d['head'].append(ls[:3])
        d['tail'].append(ls[-3:])
    jsave(p, d, indent=None)
    return d


_NUM = re.compile(r'(?<![\d,.\-])(\d{1,4})(?![\d,\-]|\.\d)')


def page_model(d):
    """[[leaf_from, leaf_to, offset]] with printed page = leaf - offset: the printed numbers that the PDF's text layer prints in the first and last lines of each leaf, voted over a window of leaves"""
    n = d['n']
    cand = {}
    for k in range(n):
        votes = collections.Counter()
        for ls in (d['head'][k], d['tail'][k]):
            for line in ls:
                if len(line) > 90:
                    continue
                if len(re.findall(r'\d+', line)) > 3:
                    continue
                for m in _NUM.finditer(line):
                    v = int(m.group(1))
                    if 1 <= v <= 3000:
                        votes[(k + 1) - v] += 1
        cand[k + 1] = votes
    segs = []
    cur = None
    for leaf in range(1, n + 1):
        win = collections.Counter()
        for l2 in range(max(1, leaf - 12), min(n, leaf + 12) + 1):
            win.update(cand[l2])
        off = None
        # the offset of the window that this leaf's own votes agree with, else the window's mode
        own = [o for o in cand[leaf] if win[o] >= 3]
        if own:
            off = max(own, key=lambda o: win[o])
        elif win:
            o, c = win.most_common(1)[0]
            off = o if c >= 3 else None
        if off is None:
            continue
        if cur and cur[2] == off and leaf - cur[1] <= 6:
            cur[1] = leaf
        else:
            cur = [leaf, leaf, off]
            segs.append(cur)
    return segs


def leaf_of_printed(model, printed):
    out = []
    for a, b, off in model:
        leaf = printed + off
        if a <= leaf <= b:
            out.append(leaf)
    return out


def printed_of_leaf(model, leaf):
    best = None
    for a, b, off in model:
        if a <= leaf <= b:
            return leaf - off
        d = min(abs(leaf - a), abs(leaf - b))
        if best is None or d < best[0]:
            best = (d, leaf - off)
    return best[1] if best and best[0] <= 8 else None


def stage_pages(a):
    inv = jload(INV_PATH)
    books = {}
    for sid, s in inv['sources'].items():
        books.setdefault(s['archive_id'], s['pdf'])
    models = jload(MODEL_PATH, {}) or {}
    for k, (aid, pdf) in enumerate(sorted(books.items())):
        if a.book and aid not in a.book:
            continue
        d = book_pages(aid, pdf)
        models[aid] = {'pdf': pdf, 'pages': d['n'], 'segments': page_model(d)}
        print('%d/%d %s: %d leaves, %d segments' % (k + 1, len(books), aid, d['n'], len(models[aid]['segments'])), flush=True)
        jsave(MODEL_PATH, models)


# ------------------------------------------------------------------------------------------------------------------------------
# locate: the leaf of every passage
def passages_of(o):
    """[(kind, text, offset)] the passages of a line that copy its source"""
    out = []
    if isinstance(o.get('quote'), str) and isinstance(o.get('offset'), int):
        q = o['quote']
        ir = o.get('image_read')
        if isinstance(ir, dict) and isinstance(ir.get('ocr_reading'), str):
            q = ir['ocr_reading']
        out.append(('quote', q, o['offset']))
    for an in o.get('anchor') or []:
        if isinstance(an, dict) and isinstance(an.get('text'), str) and isinstance(an.get('offset'), int):
            out.append(('anchor', an['text'], an['offset']))
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict):
            if isinstance(b.get('text'), str) and isinstance(b.get('offset'), int):
                out.append(('as_of_basis', b['text'], b['offset']))
            c = b.get('context')
            if isinstance(c, dict) and isinstance(c.get('text'), str) and isinstance(c.get('offset'), int):
                out.append(('context', c['text'], c['offset']))
    return out


def _words_in(page_alnum, text):
    """the share of the long words (six letters or more) of the passage that stand in the leaf's compact text"""
    ws = [w.lower() for w in re.findall(r"[A-Za-z]{6,}", text)]
    if not ws:
        return 1.0
    return sum(1 for w in ws if w in page_alnum) / len(ws)


def find_leaf(d, text, hint):
    """(leaf, how): the leaf whose text layer holds the passage: its first or last thirty letters and digits, else three twenty-letter windows; the leaf nearest the relative position hint when several hold it"""
    key = _alnum(text)
    if len(key) < 12:
        return None, 'short'
    pages = d['alnum']
    n = len(pages)
    expect = int(hint * n) + 1
    tries = [('head', key[:30]), ('tail', key[-30:]), ('mid', key[len(key) // 2 - 15:len(key) // 2 + 15]), ('w1', key[:20]), ('w2', key[-20:])]
    for how, w in tries:
        if len(w) < 12:
            continue
        hits = [i + 1 for i, p in enumerate(pages) if w in p]
        if how not in ('head',):
            hits = [L for L in hits if _words_in(pages[L - 1], text) >= 0.7]      # a part of the passage that other leaves repeat (a sentence of a form letter): the leaf must hold the passage's other words
        if len(hits) > 1:
            # a sentence that many leaves print (the same inscription over many regiments): the leaves that also hold the other end of the passage, then those that hold its digits in order
            both = [L for L in hits if key[:30] in pages[L - 1] and key[-30:] in pages[L - 1]]
            hits = both or hits
            dig = re.sub(r'\D', '', text)
            if len(hits) > 1 and len(dig) >= 4:
                hd = [L for L in hits if dig in re.sub(r'\D', '', pages[L - 1])]
                hits = hd or hits
        if hits:
            hits.sort(key=lambda L: abs(L - expect))
            if how == 'tail' and len(hits) == 1 and hits[0] > 1 and key[:12] in pages[hits[0] - 2]:
                return hits[0] - 1, 'tail-prev'
            d.setdefault('_cands', {})[key[:40]] = hits
            return hits[0], how + ('' if len(hits) == 1 else '-of-%d' % len(hits))
    # a table: the passage's digits in sequence against the digits of each leaf (the words of a scrambled table are in no order, its figures are)
    dig = re.sub(r'\D', '', text)
    if len(dig) >= 8:
        hits = [i + 1 for i, p in enumerate(pages) if dig in re.sub(r'\D', '', p)]
        if hits:
            hits.sort(key=lambda L: abs(L - expect))
            return hits[0], 'digits' + ('' if len(hits) == 1 else '-of-%d' % len(hits))
    # fuzzy: a snippet of the passage against the leaves near the expected place
    import difflib
    snip = key[:60]
    best = None
    for L in range(max(1, expect - 25), min(n, expect + 25) + 1):
        p = pages[L - 1]
        if not p:
            continue
        sm = difflib.SequenceMatcher(None, snip, p, autojunk=False)
        m = sm.find_longest_match(0, len(snip), 0, len(p))
        if m.size >= 18 and (best is None or m.size > best[0]):
            best = (m.size, L)
    if best:
        return best[1], 'fuzzy'
    return None, 'not found'


def stage_locate(a):
    inv = jload(INV_PATH)
    smap = inv['sources']
    lines = evidence_lines()
    books = {}
    res = {}
    n_p = n_ok = 0
    raws = {}
    for lid, (g, o) in sorted(lines.items()):
        sid = o.get('source_id')
        s = smap.get(sid)
        if not s:
            continue
        aid = s['archive_id']
        if aid not in books:
            books[aid] = book_pages(aid, s['pdf'])
        d = books[aid]
        lp = os.path.join(ROOT, s['text'])
        if lp not in raws:
            with open(lp, encoding='utf-8', newline='') as fh:
                raws[lp] = len(fh.read())
        regs = []
        for kind, text, off in passages_of(o):
            n_p += 1
            leaf, how = find_leaf(d, text, off / max(1, raws[lp]))
            if leaf:
                n_ok += 1
            regs.append({'kind': kind, 'text': text, 'offset': off, 'leaf': leaf, 'how': how, 'cands': d.get('_cands', {}).get(_alnum(text)[:40]) if '-of-' in how else None})
        sure = [r['leaf'] for r in regs if r['leaf'] and '-of-' not in r['how']]
        if sure:
            for r in regs:
                if r['cands'] and len(r['cands']) > 1:
                    near = min(r['cands'], key=lambda L: min(abs(L - x) for x in sure))
                    if near != r['leaf']:
                        r['leaf'], r['how'] = near, r['how'] + ' (nearest the leaf of the line\'s other passage)'
        qleaf = next((r['leaf'] for r in regs if r['kind'] == 'quote' and r['leaf']), None)
        for r in regs:
            if not r['leaf'] and qleaf and r['how'] in ('short', 'not found'):
                r['leaf'], r['how'] = qleaf, 'leaf of the quote (' + r['how'] + ')'
        res[lid] = {'group': g, 'source_id': sid, 'book': aid, 'regions': regs}
    jsave(os.path.join(WORK, 'spans.json'), res, indent=None)
    leaves = {(v['book'], r['leaf']) for v in res.values() for r in v['regions'] if r['leaf']}
    print('lines %d, passages %d, located %d, unique leaves %d' % (len(res), n_p, n_ok, len(leaves)))


# ------------------------------------------------------------------------------------------------------------------------------
# read: render and read the leaves
def leaf_png(aid, pdf, leaf, dpi=DPI):
    import tempfile
    td = tempfile.mkdtemp(prefix='heldleaf-')
    base = os.path.join(td, 'p')
    subprocess.run(['pdftoppm', '-r', str(dpi), '-gray', '-f', str(leaf), '-l', str(leaf), '-png', '-singlefile', os.path.join(ROOT, pdf), base], check=True, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return base + '.png'


def stage_read(a):
    """mode A (psm 4) for every leaf of the work list; with --second the leaves that the table of stage compare lists in tmp/figuretoken/held/need_b.json are read in mode B (psm 6) as well"""
    from PIL import Image
    inv = jload(INV_PATH)
    spans = jload(os.path.join(WORK, 'spans.json'))
    pdf_of = {s['archive_id']: s['pdf'] for s in inv['sources'].values()}
    todo = sorted({(v['book'], r['leaf']) for v in spans.values() for r in v['regions'] if r['leaf']})
    if a.second:
        need = {tuple(x) for x in (jload(os.path.join(WORK, 'need_b.json'), []) or [])}
        todo = [t for t in todo if t in need]
    if a.book:
        todo = [t for t in todo if t[0] in a.book]
    if a.worker:
        i, n = [int(x) for x in a.worker.split('/')]
        todo = todo[i::n]
    os.makedirs(os.path.join(WORK, 'read'), exist_ok=True)
    done = 0
    for k, (aid, leaf) in enumerate(todo):
        cp = os.path.join(WORK, 'read', '%s-%04d.json' % (aid, leaf))
        have = jload(cp)
        if have and not a.redo and (('B' in have['words']) or not a.second):
            continue
        png = leaf_png(aid, pdf_of[aid], leaf)
        im = Image.open(png)
        im.load()
        words = have['words'] if have else {}
        if a.second:
            words['B'] = DT._tess_words(im, 6)
        else:
            words['A'] = DT._tess_words(im, 4)
        jsave(cp, {'book': aid, 'leaf': leaf, 'size': list(im.size), 'words': words}, indent=None)
        os.remove(png)
        done += 1
        if done % 20 == 0:
            print('read %d (%d/%d)' % (done, k + 1, len(todo)), flush=True)
        if a.limit and done >= a.limit:
            break
    print('read: %d leaves' % done)


# ------------------------------------------------------------------------------------------------------------------------------
# compare
_NAMEW = re.compile(r"[A-Z][A-Za-z'\u2019\-]{2,}|\b[A-Z]\.")


def name_words(text):
    """[(start, end, word)] the capitalised words of three letters or more and the initials of a passage (a word at the start of a sentence is a word like another: the comparison is of letters)"""
    out = []
    for m in _NAMEW.finditer(text):
        w = m.group(0)
        out.append((m.start(), m.end(), w))
    return out


def _letters(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())


def _box(A, words, s, e):
    """[x0, y0, x1, y1] of the engine words that stand at the layer span [s, e) of the passage, widened by two words on the line (None when the span cannot be placed)"""
    cs, ce = bisect.bisect_left(A.lidx, s), bisect.bisect_left(A.lidx, max(e, s + 1))
    bs, be = DT.map_pos(A.blocks, cs), DT.map_pos(A.blocks, ce)
    if not A.sidx or bs >= len(A.sidx):
        return None
    be = max(bs + 1, min(be, len(A.sidx)))
    c0, c1 = A.sidx[bs], A.sidx[be - 1]
    w0 = max(0, bisect.bisect_right(A.soffs, c0) - 1)
    w1 = max(w0, bisect.bisect_right(A.soffs, c1) - 1)
    w0, w1 = max(0, w0 - 2), min(len(words) - 1, w1 + 2)
    ws = words[w0:w1 + 1]
    return [min(w[2] for w in ws), min(w[3] for w in ws), max(w[2] + w[4] for w in ws), max(w[3] + w[5] for w in ws)]


def context_agree(text, s, e, sig, stext):
    """True when the engine's text holds the layer token's figure beside the same word as the layer (the word before it, or the word after it, of two letters or more): a short figure (a day, an ordinal) in a passage that the aligner cannot place"""
    pw = re.findall(r"[A-Za-z]{2,}", text[max(0, s - 24):s])
    nw = re.findall(r"[A-Za-z]{2,}", text[e:e + 24])
    ew = re.findall(r"[A-Za-z]{2,}|\S*\d\S*", stext)
    for i, w in enumerate(ew):
        if not re.search(r'\d', w):
            continue
        tk = find_figures(w)
        if not tk or tk[0][3] != sig:
            continue
        if pw and i > 0 and ew[i - 1].lower() == pw[-1].lower():
            return True
        if nw and i + 1 < len(ew) and ew[i + 1].lower() == nw[0].lower():
            return True
    return False


def context_agree2(text, s, e, sig, stext):
    """True when the engine's text holds the layer token's figure with the same words round it: the compact text (letters and digits) of thirty characters before and twenty after the token against the engine's at every place where it reads that figure, ratio 0.85 (a page that repeats one sentence for many regiments: the figure beside the right words is the token's reading)"""
    import difflib
    lw = ''.join(ch.lower() for ch in text[max(0, s - 40):s] if ch.isalnum())[-30:] + '|' + ''.join(ch.lower() for ch in text[e:e + 30] if ch.isalnum())[:20]
    if len(lw) < 14:
        return False
    for t in find_figures(stext):
        if t[3] != sig:
            continue
        ew = ''.join(ch.lower() for ch in stext[max(0, t[0] - 40):t[0]] if ch.isalnum())[-30:] + '|' + ''.join(ch.lower() for ch in stext[t[1]:t[1] + 30] if ch.isalnum())[:20]
        if difflib.SequenceMatcher(None, lw, ew).ratio() >= 0.85:
            return True
    return False


def window_check(A, words, s, e, sig):
    """(state, engine shown, box): the passage is matched to the window of the engine's compact text that resembles it most (a page that repeats a sentence for many regiments, a table); the token is read at its place in that window. state: agree, diff, or None"""
    import difflib
    la, sa = A.la, A.sa
    L = len(la)
    if L < 12 or len(sa) < L:
        return None, None, None
    step = max(4, L // 8)
    cand = []
    for i in range(0, len(sa) - L + 1, step):
        sm = difflib.SequenceMatcher(None, la, sa[i:i + L], autojunk=False)
        cand.append((sm.quick_ratio(), i))
    cand.sort(reverse=True)
    best = None
    for q, i in cand[:4]:
        lo, hi = max(0, i - 40), min(len(sa), i + L + 40)
        blocks = DT.align_map(la, sa[lo:hi])
        matched = sum(b[1] - b[0] for b in blocks)
        if best is None or matched > best[0]:
            best = (matched, lo, blocks)
    if best is None or best[0] < 0.7 * L:
        return None, None, None
    _m, lo, blocks = best
    cs, ce = bisect.bisect_left(A.lidx, s), bisect.bisect_left(A.lidx, max(e, s + 1))
    bs, be = DT.map_pos(blocks, cs) + lo, DT.map_pos(blocks, ce) + lo
    be = max(bs + 1, be)
    if bs >= len(A.sidx):
        return None, None, None
    c0, c1 = A.sidx[bs], A.sidx[min(be, len(A.sidx)) - 1]
    # the engine's figure at that place: the figure token of the engine's text that holds the characters
    shown, esig = None, None
    for t in find_figures(A.stext):
        if t[0] <= c1 and t[1] >= c0:
            shown, esig = t[2], t[3]
            break
    w0 = max(0, bisect.bisect_right(A.soffs, c0) - 1)
    w1 = max(w0, bisect.bisect_right(A.soffs, c1) - 1)
    w0, w1 = max(0, w0 - 2), min(len(words) - 1, w1 + 2)
    ws = words[w0:w1 + 1]
    box = [min(w[2] for w in ws), min(w[3] for w in ws), max(w[2] + w[4] for w in ws), max(w[3] + w[5] for w in ws)]
    if esig is None:
        return 'diff', None, box
    return ('agree' if esig == sig else 'diff'), shown, box


def compare_region(text, words_by_mode, skip=0):
    """{'fig': [[shown, sig, engine A, engine B, status]], 'names': [[word, engine A, engine B, status]]} for one passage against the two readings of its leaf; text may begin with context (the characters before the passage: the first skip of them are not read)"""
    toks = [t for t in find_figures(text) if t[0] >= skip]
    nw = [w for w in name_words(text) if w[0] >= skip]
    res = {'fig': [], 'names': []}
    al = {}
    for mode, words in words_by_mode.items():
        al[mode] = FT.Aligned(text, words)
    fr = {m: (al[m].compare([(t[0], t[1], t[2], t[3]) for t in toks]) if toks else []) for m in al}
    nob = (None, None, 'none')
    for i, t in enumerate(toks):
        a_, b_ = fr['A'][i], (fr['B'][i] if 'B' in fr else nob)
        if a_[2] != 'agree':
            st_w, shown_w, box_w = window_check(al['A'], words_by_mode['A'], t[0], t[1], t[3])
            if st_w == 'agree':
                res['fig'].append([t[2], t[3], t[3], None, 'agree', None])
                continue
            if st_w == 'diff':
                res['fig'].append([t[2], t[3], shown_w, None, 'unsettled', box_w])
                continue
        if a_[2] != 'agree' and (context_agree2(text, t[0], t[1], t[3], al['A'].stext) or (a_[2] == 'unparsed' and context_agree(text, t[0], t[1], t[3], al['A'].stext))):
            res['fig'].append([t[2], t[3], t[3], None, 'agree', None])
            continue
        if a_[2] == 'agree' or b_[2] == 'agree':
            res['fig'].append([t[2], t[3], a_[1], b_[1], 'agree', None])
        else:
            same_other = a_[2] == 'diff' and b_[2] == 'diff' and a_[1] == b_[1]
            res['fig'].append([t[2], t[3], a_[1], b_[1], 'differs' if same_other else 'unsettled', _box(al['A'], words_by_mode['A'], t[0], t[1])])
    for (s, e, w) in nw:
        eng = {}
        for mode, A in al.items():
            cs, ce = bisect.bisect_left(A.lidx, s), bisect.bisect_left(A.lidx, e)
            bs, be = DT.map_pos(A.blocks, cs), DT.map_pos(A.blocks, ce)
            eng[mode] = A.sa[max(0, bs):max(bs, be)]
        lw = _letters(w)
        ok = [m for m, x in eng.items() if x == lw]
        if ok:
            res['names'].append([w, eng.get('A'), eng.get('B'), 'agree', None])
        else:
            both = eng.get('A') == eng.get('B') and eng.get('A')
            res['names'].append([w, eng.get('A'), eng.get('B'), 'differs' if both else 'unsettled', _box(al['A'], words_by_mode['A'], s, e) if (both or 'B' not in eng) else None])
    return res


_VOC = {}
_RAW = {}


def rawtext(sid, inv):
    if sid not in _RAW:
        if len(_RAW) > 6:
            _RAW.clear()
        with open(os.path.join(ROOT, inv['sources'][sid]['text']), encoding='utf-8', newline='') as fh:
            _RAW[sid] = fh.read()
    return _RAW[sid]


def vocab(sid, inv):
    """Counter of the lower-case alphabetic words of the text of a source"""
    if sid not in _VOC:
        with open(os.path.join(ROOT, inv['sources'][sid]['text']), encoding='utf-8', errors='replace') as fh:
            t = fh.read()
        _VOC[sid] = collections.Counter(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']*[A-Za-z]|[A-Za-z]", t))
    return _VOC[sid]


def _lev1(a, b):
    """True when two strings differ by at most two single-letter edits"""
    import difflib
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.7 and abs(len(a) - len(b)) <= 2


def classify_names(res, voc):
    """a name token that the engine reads otherwise is a suspect (to look at on the crop) when the engine's word is a word that the source prints often and the layer's word is rare in it ('Kice' for 'Rice'), else noise of the engine"""
    for t in res['names']:
        if t[3] == 'agree':
            continue
        lw = _letters(t[0])
        ew = t[1] or t[2] or ''
        if t[3] == 'unsettled' and not t[1] and not t[2]:
            t[3] = 'noise'
            continue
        lc, ec = voc.get(t[0].lower().strip(".'"), 0), voc.get(ew, 0)
        if len(lw) <= 2 and len(t[0]) == 2:                                     # an initial: the letter alone
            suspect = bool(ew) and len(ew) == 1 and ew != lw[:1].lower() and voc.get(ew, 0) >= 0
        else:
            suspect = bool(ew) and _lev1(lw, ew) and ec >= max(3, 3 * lc) and lc <= 3
        t[3] = 'suspect' if suspect else 'noise'


def stage_compare(a):
    spans = jload(os.path.join(WORK, 'spans.json'))
    inv = jload(INV_PATH)
    out = []
    cache = {}
    leaf_sigs = {}
    for lid, v in sorted(spans.items()):
        for ri, r in enumerate(v['regions']):
            if not r['leaf']:
                out.append({'line': lid, 'region': r['kind'], 'ri': ri, 'book': v['book'], 'leaf': None, 'how': r['how'], 'fig': [[t[2], t[3], None, None, 'unsettled', None] for t in find_figures(r['text'])], 'names': []})
                continue
            key = (v['book'], r['leaf'])
            if key not in cache:
                cp = os.path.join(WORK, 'read', '%s-%04d.json' % key)
                cache[key] = jload(cp)
            d = cache[key]
            if d is None:
                out.append({'line': lid, 'region': r['kind'], 'ri': ri, 'book': v['book'], 'leaf': r['leaf'], 'how': 'not read', 'fig': [], 'names': []})
                continue
            ctx = ''
            raw_ = rawtext(v['source_id'], inv)
            if raw_ and r['offset'] >= 0:
                ctx = raw_[max(0, r['offset'] - 260):r['offset']]
                ctx = ctx[ctx.find(' ') + 1:] if ' ' in ctx[:40] else ctx
            res = compare_region(ctx + r['text'], d['words'], len(ctx))
            classify_names(res, vocab(v['source_id'], inv))
            lc = leaf_sigs.get(key)
            if lc is None:
                stext = DT.scan_text(d['words']['A'])[0]
                lc = leaf_sigs[key] = collections.Counter(t[3] for t in find_figures(stext))
            for t in res['fig']:
                # a token that the aligner cannot place (a table, a page in columns): agreed where the engine reads that figure on the leaf as often as the passages of the leaf print it (three digits or more, or with a separator)
                if t[4] != 'agree' and t[2] is None and t[3] is None and (len(re.sub(r'\D', '', t[1])) >= 3 or any(ch in t[1] for ch in ',.-')) and lc.get(t[1], 0) >= 1:
                    t[4] = 'agree-leaf'
            out.append({'line': lid, 'region': r['kind'], 'ri': ri, 'book': v['book'], 'leaf': r['leaf'], 'how': r['how'], 'fig': res['fig'], 'names': res['names']})
        if len(cache) > 400:
            cache.clear()
    jsave(os.path.join(WORK, 'table.json'), out, indent=None)
    c = collections.Counter(t[4] for x in out for t in x['fig'])
    n = collections.Counter(t[3] for x in out for t in x['names'])
    print('regions %d; figure tokens %s; name tokens %s' % (len(out), dict(c), dict(n)))


# ------------------------------------------------------------------------------------------------------------------------------
# need_b, sheets, record, build
def place_key(book, leaf, box):
    return '%s:%d:%d:%d' % (book, leaf, int(box[0]) // 12, int(box[1]) // 12)


def triage_agrees(place, texts):
    """True when a re-read of the crop reads the text layer's figure (its digit signature) or its word at the place"""
    if not texts:
        return False
    for it in place['items']:
        if it[2] == 'fig':
            sigs = {t[3] for x in texts for t in find_figures(x)}
            if it[4] not in sigs:
                return False
        else:
            letters = {_letters(w) for x in texts for w in re.findall(r"[A-Za-z][A-Za-z'\u2019\-]*", x)}
            if _letters(it[3]) not in letters:
                return False
    return True


def eye_places(table):
    """{place key: {'book', 'leaf', 'box', 'items': [(line, region, kind, word, layer sig, engine A, engine B, status)]}} the places whose reading is to settle by eye: a token that the engine does not agree with in the mode(s) read"""
    out = {}
    for r in table:
        if not r.get('leaf'):
            continue
        for kind, rows in (('fig', r['fig']), ('name', r['names'])):
            for t in rows:
                st = t[4] if kind == 'fig' else t[3]
                box = t[5] if kind == 'fig' else t[4]
                if st in ('agree', 'agree-leaf', 'none', 'noise') or not box or (kind == 'fig' and t[2] is None) or (kind == 'name' and not t[1]):
                    continue
                k = place_key(r['book'], r['leaf'], box)
                d = out.setdefault(k, {'book': r['book'], 'leaf': r['leaf'], 'box': box, 'items': []})
                d['items'].append((r['line'], r['region'], kind, t[0], t[1] if kind == 'fig' else None, t[2], t[3] if kind == 'fig' else t[2], st))
    return out


def stage_needb(a):
    table = jload(os.path.join(WORK, 'table.json'))
    need = sorted({(r['book'], r['leaf']) for r in table if r.get('leaf') and (any(t[4] not in ('agree', 'agree-leaf') for t in r['fig']) or any(t[3] == 'suspect' for t in r['names']))})
    jsave(os.path.join(WORK, 'need_b.json'), need, indent=None)
    print('leaves with a token the first reading does not agree with: %d' % len(need))


def stage_triage(a):
    """the places that the first readings do not agree with, read again on a crop of the line (psm 7 and 6 at 2.5 times; a digits-only reading for a figure): {place key: [texts]} -> tmp/figuretoken/held/triage.json"""
    from PIL import Image
    table = jload(os.path.join(WORK, 'table.json'))
    inv = jload(INV_PATH)
    pdf_of = {s['archive_id']: s['pdf'] for s in inv['sources'].values()}
    places = eye_places(table)
    tp = os.path.join(WORK, 'triage.json')
    tri = jload(tp, {}) or {}
    bylf = collections.defaultdict(list)
    for k, v in places.items():
        if k not in tri:
            bylf[(v['book'], v['leaf'])].append(k)
    n = 0
    items = sorted(bylf.items())
    if a.worker:
        i, m = [int(x) for x in a.worker.split('/')]
        items = items[i::m]
    for (aid, leaf), ks in items:
        png = leaf_png(aid, pdf_of[aid], leaf)
        im = Image.open(png).convert('L')
        im.load()
        os.remove(png)
        for k in ks:
            x0, y0, x1, y1 = places[k]['box']
            c = im.crop((max(0, x0 - 24), max(0, y0 - 14), min(im.size[0], x1 + 24), min(im.size[1], y1 + 14)))
            c = c.resize((int(c.size[0] * 2.5), int(c.size[1] * 2.5)), Image.LANCZOS)
            texts = [' '.join(w[0] for w in DT._tess_words(c, 7)), ' '.join(w[0] for w in DT._tess_words(c, 6))]
            if any(i_[2] == 'fig' for i_ in places[k]['items']):
                texts.append(FT._tess_digits(c, 7))
            tri[k] = texts
            n += 1
        if n % 40 < len(ks):
            jsave(tp if not a.worker else tp + '.%s' % a.worker.replace('/', 'of'), tri, indent=None)
    jsave(tp if not a.worker else tp + '.%s' % a.worker.replace('/', 'of'), tri, indent=None)
    print('triage: %d places read' % n)


def stage_sheets(a):
    from PIL import Image, ImageDraw, ImageFont
    table = jload(os.path.join(WORK, 'table.json'))
    inv = jload(INV_PATH)
    pdf_of = {s['archive_id']: s['pdf'] for s in inv['sources'].values()}
    disp = jload(DISP_PATH, {}) or {}
    places = eye_places(table)
    tri = jload(os.path.join(WORK, 'triage.json'), {}) or {}
    places = {k: v for k, v in places.items() if not triage_agrees(v, tri.get(k))}
    keys = sorted(k for k in places if k not in disp and ((a.names or not all(i[2] == 'name' for i in places[k]['items']))))
    if a.figures_only:
        keys = [k for k in keys if any(i[2] == 'fig' for i in places[k]['items'])]
    if a.keys:
        want = set(jload(a.keys))
        keys = [k for k in keys if k in want]
    os.makedirs(os.path.join(WORK, 'sheets'), exist_ok=True)
    per = a.per or 10
    bylf = collections.defaultdict(list)
    for k in keys:
        bylf[(places[k]['book'], places[k]['leaf'])].append(k)
    crops = {}
    for (aid, leaf), ks in sorted(bylf.items()):
        png = leaf_png(aid, pdf_of[aid], leaf)
        im = Image.open(png).convert('L')
        im.load()
        os.remove(png)
        for k in ks:
            x0, y0, x1, y1 = places[k]['box']
            c = im.crop((max(0, x0 - 30), max(0, y0 - 24), min(im.size[0], x1 + 30), min(im.size[1], y1 + 24)))
            if c.size[0] > 1300:
                c = c.resize((1300, int(c.size[1] * 1300 / c.size[0])))
            crops[k] = c
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
    except OSError:
        font = ImageFont.load_default()
    index = {}
    for n in range(0, len(keys), per):
        chunk = keys[n:n + per]
        h = sum(crops[k].size[1] + 34 for k in chunk) + 10
        W = max(crops[k].size[0] for k in chunk) + 20
        sh = Image.new('L', (max(W, 900), h), 255)
        d = ImageDraw.Draw(sh)
        y = 5
        sid = n // per + 1
        for j, k in enumerate(chunk):
            it = places[k]['items'][0]
            d.text((6, y), '%d. %s  layer %r  engine A %r B %r  [%s]' % (j + 1, 'figure' if it[2] == 'fig' else 'name', it[3], it[5], it[6], it[7]), fill=0, font=font)
            y += 28
            sh.paste(crops[k], (10, y))
            y += crops[k].size[1] + 6
        sh.save(os.path.join(WORK, 'sheets', 'sheet-%03d.png' % sid))
        index[sid] = chunk
    jsave(os.path.join(WORK, 'sheets', 'index.json'), index)
    print('%d places, %d sheets' % (len(keys), len(index)))


def stage_record(a):
    """record --sheet N --v 'L L E=2,x X=word U ...': one verdict per item of the sheet (L the page prints the text layer's reading, E the engine's, X another reading, U not settled; E and X take =reading)"""
    idx = jload(os.path.join(WORK, 'sheets', 'index.json'))
    keys = idx[str(a.sheet)]
    vl = a.v.split()
    if len(vl) != len(keys):
        raise SystemExit('sheet %s has %d items, %d verdicts given' % (a.sheet, len(keys), len(vl)))
    d = jload(DISP_PATH, {}) or {}
    for k, v in zip(keys, vl):
        verdict, _, reading = v.partition('=')
        d[k] = [verdict, reading or None, 'eye, sheet %s' % a.sheet]
    jsave(DISP_PATH, d, indent=0)
    print('recorded %d (the file holds %d)' % (len(keys), len(d)))


def _abs_offset(raw, text, start, word, off):
    """the offset in the source text of the word that stands at index start of the passage text (the n-th occurrence of the word from the passage's offset on), or None"""
    n = text[:start].count(word)
    pos = max(0, off - 3)
    for _ in range(n + 1):
        pos = raw.find(word, pos)
        if pos < 0 or pos > off + len(text) * 1.3 + 12:
            return None
        pos += 1
    return pos - 1


def _resolve(st, box, key, disp, eng_a, eng_b):
    """(status, scan reading, evidence) of a token: agree by the machine, else the reading by eye"""
    if st == 'agree':
        return 'agree', None, 'machine: the second engine reads the same at the same place'
    if st == 'agree-leaf':
        return 'agree', None, 'machine: the second engine reads the figure on the leaf as often as the passages print it (the place cannot be aligned: a table or a page in columns)'
    d = disp.get(key) if key else None
    if not d:
        return 'unsettled', None, 'machine: the second engine reads %r (A) and %r (B), not read by eye' % (eng_a, eng_b)
    v, reading = d[0], d[1]
    if v == 'L':
        return 'misread-by-engine', None, 'eye: the page prints the text layer\'s reading (300 dpi crop)'
    if v in ('E', 'X'):
        return 'misread-by-text-layer', reading or eng_a, 'eye: the page prints another reading than the text layer (300 dpi crop)'
    return 'unsettled', None, 'eye: the crop does not show the token, or cannot tell'


def stage_build(a):
    table = jload(os.path.join(WORK, 'table.json'))
    spans = jload(os.path.join(WORK, 'spans.json'))
    inv = jload(INV_PATH)
    models = jload(MODEL_PATH, {}) or {}
    disp = jload(DISP_PATH, {}) or {}
    tri = jload(os.path.join(WORK, 'triage.json'), {}) or {}
    raws = {}
    ALL_LINES = FT.load_lines()
    rows, misread, names_rows, names_mis = [], {}, [], {}
    counts, names_counts = collections.Counter(), collections.Counter()
    by_book = collections.defaultdict(collections.Counter)
    page_check = []
    unlocated = collections.Counter()
    for r in table:
        v = spans[r['line']]
        sid = v['source_id']
        s_ = inv['sources'][sid]
        if sid not in raws:
            with open(os.path.join(ROOT, s_['text']), encoding='utf-8', newline='') as fh:
                raws[sid] = fh.read()
        raw = raws[sid]
        reg = v['regions'][r['ri']]
        text, off = reg['text'], reg['offset']
        leaf = r['leaf']
        pr = printed_of_leaf(models.get(r['book'], {}).get('segments', []), leaf) if leaf else None
        if not leaf:
            unlocated[sid] += 1
        toks = find_figures(text)
        for i, t in enumerate(r['fig']):
            tk = toks[i]
            key = place_key(r['book'], leaf, t[5]) if (leaf and t[5]) else None
            st, scan, ev = _resolve(t[4] if t[4] != 'none' else 'unsettled', t[5], key, disp, t[2], t[3])
            if st != 'agree' and key and tri.get(key) and tk[3] in {x[3] for tx in tri[key] for x in find_figures(tx)}:
                st, scan, ev = 'agree', None, 'machine: a re-read of the crop of the line (psm 7, 6 at 2.5 times, digits only) reads the same'
            if not leaf:
                st, ev = 'unsettled', 'the passage was not found on a leaf of the PDF'
            ab = _abs_offset(raw, text, tk[0], tk[2], off)
            rows.append([r['line'], r['region'], sid, r['book'], leaf, pr, ab, tk[2], tk[3], scan if st == 'misread-by-text-layer' else (tk[3] if st in ('agree', 'misread-by-engine') else None), st, ev])
            counts[st] += 1
            by_book[r['book']][st] += 1
            if st == 'misread-by-text-layer' and ab is not None:
                misread[(sid, ab)] = [sid, ab, tk[2], scan, leaf, pr]
        nw = name_words(text)
        for i, t in enumerate(r['names']):
            w = nw[i]
            key = place_key(r['book'], leaf, t[4]) if (leaf and t[4]) else None
            if t[3] == 'noise':
                names_counts['engine-differs (not suspect)'] += 1
                continue
            st, scan, ev = _resolve(t[3] if t[3] not in ('none', 'suspect') else 'unsettled', t[4], key, disp, t[1], t[2])
            if st != 'agree' and key and tri.get(key) and _letters(w[2]) in {_letters(x) for tx in tri[key] for x in re.findall(r"[A-Za-z][A-Za-z'\u2019\-]*", tx)}:
                st, scan, ev = 'agree', None, 'machine: a re-read of the crop of the line reads the same word'
            names_counts[st] += 1
            if st == 'agree':
                continue
            ab = _abs_offset(raw, text, w[0], w[2], off)
            names_rows.append([r['line'], r['region'], sid, r['book'], leaf, pr, ab, w[2], scan, st, ev])
            if st == 'misread-by-text-layer' and ab is not None and scan:
                names_mis[(sid, ab)] = [sid, ab, w[2], scan, leaf, pr]
        # the line's own printed page against the page model at the leaf of its quote
        if r['region'] == 'quote' and leaf and pr is not None:
            from_line = None
            ln = ALL_LINES.get(r['line'])
            if ln:
                pp = ln[1].get('printed_page')
                if isinstance(pp, int):
                    from_line = pp
                elif isinstance(pp, str) and re.match(r'^\d+', pp):
                    from_line = int(re.match(r'^\d+', pp).group(0))
                if from_line is not None and abs(from_line - pr) > 1:
                    page_check.append([r['line'], pp, pr, leaf, r['book']])
    reasons = collections.Counter()
    dep_left = collections.defaultdict(list)
    for x in rows:
        if x[10] != 'unsettled':
            continue
        e = x[11]
        reasons['passage not located on a leaf' if e.startswith('the passage was not found') else ('read by eye: the crop does not show the token or cannot tell' if e.startswith('eye:') else 'the second engine reads another figure or none at the place; not read by eye')] += 1
        g_o = ALL_LINES.get(x[0])
        if g_o:
            o = g_o[1]
            deps = set()
            try:
                for n in K.value_numbers(o.get('field'), o.get('value')):
                    deps.add(str(n))
            except Exception:
                pass
            ints = set()
            FT._ints(o.get('value'), ints)
            deps |= {str(i) for i in ints if len(str(i).replace('.', '')) >= 3}
            if x[8] in deps or FT.norm_sig(x[8]) in deps:
                dep_left[x[0]].append(x[7])
    doc = {'_doc': 'QC-25 part B (DEC-QC25C-HELDVOLUMES): every figure token (a word that holds a digit) and every name token (a capitalised word of three letters or more, an initial) of the quote, the anchors and the as_of_basis texts and contexts of the evidence lines '
                   'whose source is a volume of which a scan PDF is held (HELD-INVENTORY.json), against the scan read with a second engine at 300 dpi (kit_ocr_figuretoken_held.py). columns: line, region (quote, anchor, as_of_basis, context), source_id, book (archive identifier of the PDF), '
                   'leaf (PDF page), printed_page (from the printed-page-to-leaf model of the book: held-pagemodels.json), offset (the token in the text of the source), layer (the text layer\'s token), layer_sig, scan (the page\'s reading of a figure: its digit signature), status: agree | '
                   'misread-by-text-layer (the page prints another reading than the layer) | misread-by-engine (the engine read it wrongly; the page prints the layer\'s) | unsettled, evidence. misread and names_misread list each place where the page prints otherwise, once '
                   '[source id, offset, the layer\'s word, the page\'s word, leaf, printed page]; the rules FIGURE_TOKEN_MISREAD, CONTEXT_FIGURE_MISREAD and NAME_TOKEN_MISREAD read them for the lines of these sources. names holds only the name tokens that are not agreed by the machine. '
                   'page_cite_check lists the lines whose printed_page differs by more than one page from the printed page that the model gives at the leaf of the quote.',
           'sources': {sid: {'archive_id': x['archive_id'], 'pdf': x['pdf'], 'lines': x['lines']} for sid, x in sorted(inv['sources'].items())},
           'columns': ['line', 'region', 'source_id', 'book', 'leaf', 'printed_page', 'offset', 'layer', 'layer_sig', 'scan', 'status', 'evidence'],
           'rows': rows, 'misread_columns': ['source_id', 'offset', 'layer', 'scan', 'leaf', 'printed_page'], 'misread': sorted(misread.values(), key=lambda x: (x[0], x[1])),
           'names_columns': ['line', 'region', 'source_id', 'book', 'leaf', 'printed_page', 'offset', 'layer', 'scan', 'status', 'evidence'], 'names': names_rows,
           'names_misread': sorted(names_mis.values(), key=lambda x: (x[0], x[1])), 'counts': {'figures': dict(counts), 'names': dict(names_counts)},
           'by_book': {k: dict(v) for k, v in sorted(by_book.items())}, 'passages_not_located': dict(unlocated), 'page_cite_check': page_check,
           'unsettled_by_reason': dict(reasons), 'unsettled_value_dependent': {k: v for k, v in sorted(dep_left.items())}}
    jsave(a.out or TABLE_PATH, doc)
    print('unsettled by reason %s; value-dependent unsettled: %d lines' % (dict(reasons), len(dep_left)))
    print('figures %s; names %s; misread places %d (figures) %d (names); page cites off by more than one: %d; passages not located %d' % (dict(counts), dict(names_counts), len(misread), len(names_mis), len(page_check), sum(unlocated.values())))


# ------------------------------------------------------------------------------------------------------------------------------
# scanless: the two lists keep only the volumes of which no scan is held
def stage_scanless(a):
    inv = jload(INV_PATH)
    held = set(inv['sources'])
    out = {}
    # qc25/SCANLESS-FIGURES.json
    p = os.path.join(Q25, 'SCANLESS-FIGURES.json')
    d = jload(p)
    n0l, n0v = len(d['lines']), len(d['volumes'])
    gone_l = {k: v for k, v in d['lines'].items() if v['source_id'] in held}
    d['lines'] = {k: v for k, v in d['lines'].items() if v['source_id'] not in held}
    gone_v = [k for k in d['volumes'] if k in held]
    d['volumes'] = {k: v for k, v in d['volumes'].items() if k not in held}
    cls = collections.Counter(v.get('class') for v in d['volumes'].values())
    d['counts'] = {'lines': len(d['lines']), 'volumes': len(d['volumes']), 'volumes_by_class': dict(cls), 'volumes_with_pdf_held': 0,
                   'removed_by_qc25_part_b': {'lines': n0l - len(d['lines']), 'volumes': n0v - len(d['volumes'])}}
    d['about'] = d['about'] + ' UPDATE (QC-25 part B, DEC-QC25C-HELDVOLUMES): the scan PDFs of %d of these volumes are held (tmp/digits2/pdf and others: HELD-INVENTORY.json); their %d lines were read against the scan by kit_ocr_figuretoken_held.py (FIGURETOKENS-HELD.json) and are no longer listed: this list holds the %d lines of the %d volumes of which no scan at all is held.' % (len(gone_v), n0l - len(d['lines']), len(d['lines']), len(d['volumes']))
    jsave(p, d)
    out['figures'] = (n0l, len(d['lines']), n0v, len(d['volumes']))
    # qc23/SCANLESS.json
    p2 = os.path.join(WS_QC23, 'SCANLESS.json')
    e = jload(p2)
    nl0 = len(e['lines'])
    held_vol = {k for k in e['volumes'] if k in held}
    e['lines'] = {k: v for k, v in e['lines'].items() if v.get('source_id') not in held}
    e['volumes'] = {k: v for k, v in e['volumes'].items() if k not in held}
    c = collections.Counter(v.get('class') for v in e['lines'].values())
    e['counts'] = dict(c)
    e['volumes_scan_held'] = []
    if isinstance(e.get('day_ordinals_qc24b'), dict):
        dd = e['day_ordinals_qc24b']
        n_dd = len(dd.get('lines') or {})
        dd['lines'] = {x: y for x, y in (dd.get('lines') or {}).items() if y.get('source_id') not in held}
        dd['counts'] = {'lines': len(dd['lines']), 'by_source': dict(collections.Counter(y.get('source_id') for y in dd['lines'].values()).most_common()), 'removed_by_qc25_part_b': n_dd - len(dd['lines'])}
    e['about'] = e['about'] + ' UPDATE (QC-25 part B): the volumes of which a scan PDF is held (%d volumes, %d lines) are no longer listed; the lines of the held volumes were read against the scan (qc25/FIGURETOKENS-HELD.json).' % (len(held_vol), nl0 - len(e['lines']))
    jsave(p2, e)
    out['qc23'] = (nl0, len(e['lines']))
    print(out)


WS_QC23 = os.path.join(FT.WS, 'qc23')
STAGES = {}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('stage', choices=['inventory', 'pages', 'locate', 'read', 'compare', 'needb', 'triage', 'sheets', 'record', 'build', 'scanless'])
    ap.add_argument('--book', nargs='*')
    ap.add_argument('--worker')
    ap.add_argument('--redo', action='store_true')
    ap.add_argument('--second', action='store_true')
    ap.add_argument('--names', action='store_true')
    ap.add_argument('--figures-only', action='store_true')
    ap.add_argument('--per', type=int)
    ap.add_argument('--keys')
    ap.add_argument('--sheet', type=int)
    ap.add_argument('--v')
    ap.add_argument('--limit', type=int)
    ap.add_argument('--out')
    a = ap.parse_args()
    fn = globals().get('stage_' + a.stage)
    sys.exit(fn(a) or 0)


if __name__ == '__main__':
    main()
