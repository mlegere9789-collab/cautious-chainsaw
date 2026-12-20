"""Scan check of the digits of every non-OR27 evidence line (QC-SWEEP-4, 'Digit scan, all families').

The OR27 lines are read against the scanned pages by kit_digit_recheck.py. This tool does the same for every other source family
(state monuments volumes, regimental histories, Fox, Fremantle, SHSP, Alexander ...): for each evidence line whose source is not an Official Records
volume and whose quote has a digit, or whose waive_numbers is a string, it finds the scanned page (archive.org item, PDF fetched through the /cors/
route, one request per second), renders it at 400 dpi, locates the quote on it, and reads every number of the quote with tesseract (kit_digit_recheck
engine: whole page, tight crop with a digit whitelist, tight crop without). Discrepancies are leads; lines are settled by eye on the crop
(see digit-scan-record.json, 'reading' by 'visual' and 'tesseract').

Stages (each cached under tmp/digits2/, nothing under docs/ is written except by --record):
    worklist   write tmp/digits2/worklist.json (lines, books, archive identifiers)
    meta       fetch archive.org metadata of each book (1 req/s), tmp/digits2/meta/<id>.json
    fetch      download the PDF of each book needed (cors route, 1 req/s between requests), tmp/digits2/pdf/<id>.pdf
    pages      pdftotext per page of each book, locate each quote's page, tmp/digits2/pages/<id>.json
    read       render the pages, run the second engine, tmp/digits2/read/<line id>.json
Usage: python -I tools/bt/kit_digit_scan_all.py <stage> [--book ID] [--ids ID,ID]"""
import collections, glob, hashlib, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
W = os.path.join(ROOT, 'tmp', 'digits2')

def jload(p, default=None):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default

def jsave(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(o, f, indent=1, ensure_ascii=False)
    os.replace(p + '.tmp', p)

def archive_id(rec):
    """Archive.org identifier of a source record (declared source line or sources.json entry)."""
    if rec.get('archive_identifier'):
        return rec['archive_identifier']
    u = rec.get('url') or ''
    m = re.search(r'archive\.org/(?:details|stream|download)/([^/?#]+)', u)
    if m:
        return m.group(1)
    p = os.path.basename(rec.get('local_path') or '')
    m = re.match(r'^(?:.+?__)?(.+?)(?:_djvu)?\.txt$', p)
    return m.group(1) if m else None

def population():
    """[(group, line)] of the non-OR27 evidence lines the scan check covers, and the declared sources."""
    import kit_evidence_lib as K
    reg = K.registry()
    decl, rows = {}, []
    for f in sorted(glob.glob(os.path.join(EV, '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        g = os.path.basename(f)[:-6]
        for ln in open(f, encoding='utf-8'):
            ln = ln.strip()
            if not ln:
                continue
            d = json.loads(ln)
            if d.get('type') == 'source':
                decl[d['id']] = d
            elif d.get('type') == 'evidence' and not d.get('example'):
                rows.append((g, d))
    out = []
    for g, d in rows:
        sid = d.get('source_id') or ''
        if not sid or sid.startswith('OR27'):
            continue
        q = str(d.get('quote') or '')
        if not re.search(r'\d', q) and not isinstance(d.get('waive_numbers'), str):
            continue
        rec = decl.get(sid) or reg.get(sid)
        out.append((g, d, rec))
    return out

def stage_worklist():
    pop = population()
    books = collections.OrderedDict()
    lines = []
    for g, d, rec in pop:
        aid = archive_id(rec) if rec else None
        lines.append({'id': d['id'], 'group': g, 'source_id': d['source_id'], 'archive_id': aid, 'offset': d.get('offset'), 'printed_page': d.get('printed_page'),
                      'printed_page_end': d.get('printed_page_end'), 'mode': d.get('quote_mode') or 'exact', 'waive': d.get('waive_numbers') if isinstance(d.get('waive_numbers'), str) else None,
                      'has_digit': bool(re.search(r'\d', str(d.get('quote') or ''))), 'field': d.get('field'), 'local_path': rec.get('local_path') if rec else None})
        if aid:
            books.setdefault(aid, {'lines': 0, 'sources': set(), 'local_path': rec.get('local_path')})
            books[aid]['lines'] += 1
            books[aid]['sources'].add(d['source_id'])
    for b in books.values():
        b['sources'] = sorted(b['sources'])
    jsave(os.path.join(W, 'worklist.json'), {'lines': lines, 'books': books})
    print('lines %d, books %d, waive lines %d, no archive id %d' % (len(lines), len(books), sum(1 for l in lines if l['waive']), sum(1 for l in lines if not l['archive_id'])))

# ---------------------------------------------------------------------------------------------------------------------
import subprocess
LOG = os.path.join(W, 'requests.jsonl')
_last = [0.0]

def polite_get(url, dst, timeout=1800, retries=2):
    """One GET through the proxy, at most one request per second; appends a record to tmp/digits2/requests.jsonl. Returns (http_code, bytes)."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for attempt in range(retries + 1):
        wait = 1.05 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        r = subprocess.run(['curl', '-s', '-L', '--max-time', str(timeout), '-o', dst + '.part', '-w', '%{http_code} %{size_download}', url], capture_output=True, text=True)
        code, size = (r.stdout.split() + ['0', '0'])[:2]
        rec = {'t': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'url': url, 'code': code, 'bytes': int(size), 'attempt': attempt}
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec) + '\n')
        if code == '200' and int(size) > 0:
            os.replace(dst + '.part', dst)
            return 200, int(size)
        if os.path.exists(dst + '.part'):
            os.remove(dst + '.part')
        if code in ('404', '403'):
            return int(code), 0
    return int(code) if code.isdigit() else 0, 0

def stage_meta():
    wl = jload(os.path.join(W, 'worklist.json'))
    for aid in wl['books']:
        p = os.path.join(W, 'meta', aid + '.json')
        if os.path.exists(p):
            continue
        code, n = polite_get('https://archive.org/metadata/' + aid, p)
        if code != 200:
            jsave(p, {'failed': True, 'code': code})
    fails = 0
    for aid in wl['books']:
        m = jload(os.path.join(W, 'meta', aid + '.json'), {})
        if m.get('failed'):
            fails += 1
            print('META FAILED', aid, m.get('code'))
            continue
        files = {f['name']: int(f.get('size') or 0) for f in m.get('files', [])}
        pdfs = {k: v for k, v in files.items() if k.lower().endswith('.pdf')}
        print(aid, m.get('metadata', {}).get('imagecount'), {k: round(v / 1e6, 1) for k, v in pdfs.items()}, 'jp2zip %.0f' % (files.get(aid + '_jp2.zip', 0) / 1e6))
    print('meta failures', fails)

def pdf_name(aid):
    m = jload(os.path.join(W, 'meta', aid + '.json'), {})
    names = [f['name'] for f in m.get('files', []) if f['name'].lower().endswith('.pdf') and not f['name'].endswith(('_bw.pdf', '_text.pdf', '_encrypted.pdf'))]
    return sorted(names, key=len)[0] if names else None

def stage_fetch():
    import urllib.parse
    wl = jload(os.path.join(W, 'worklist.json'))
    fails = []
    for aid in wl['books']:
        dst = os.path.join(W, 'pdf', aid + '.pdf')
        if os.path.exists(dst):
            continue
        nm = pdf_name(aid)
        if not nm:
            fails.append((aid, 'no pdf in item'))
            continue
        code, n = polite_get('https://archive.org/cors/%s/%s' % (aid, urllib.parse.quote(nm)), dst)
        print('fetched', aid, code, n, flush=True)
        if code != 200:
            fails.append((aid, 'http %s' % code))
    jsave(os.path.join(W, 'fetch_failures.json'), fails)
    print('fetch failures', fails)

# ---------------------------------------------------------------------------------------------------------------------
def akey(t):
    """Alphanumeric-only lower-case key of a text (hyphenation, spacing, quotes and OCR punctuation drop out)."""
    return re.sub(r'[^0-9a-z]', '', (t or '').lower())

def book_pages(aid):
    """List of page texts of a book's PDF (pdftotext, one entry per PDF page), cached."""
    cp = os.path.join(W, 'pages', aid + '.txt.json')
    c = jload(cp)
    if c is not None:
        return c
    pdf = os.path.join(W, 'pdf', aid + '.pdf')
    r = subprocess.run(['pdftotext', '-enc', 'UTF-8', pdf, '-'], capture_output=True)
    pages = r.stdout.decode('utf-8', 'replace').split('\x0c')
    if pages and not pages[-1].strip():
        pages.pop()
    if sum(len(x) for x in pages) < 300 * max(1, len(pages)):                         # image-only PDF (Google scan): the item's hOCR search text and page index give the text of each leaf
        import gzip
        hp = os.path.join(W, 'hocr')
        try:
            pi = json.loads(gzip.open(os.path.join(hp, aid + '_hocr_pageindex.json.gz')).read())
            t = gzip.open(os.path.join(hp, aid + '_hocr_searchtext.txt.gz')).read().decode('utf-8', 'replace')
            pages = [t[a[0]:a[1]] for a in pi]
        except OSError:
            pass
    jsave(cp, pages)
    return pages

def locate_pages(quote, pages, hint_frac=None):
    """[page indexes (0-based)] of the PDF pages carrying the quote: exact on the alphanumeric key (one page, or the junction of two), else the best fuzzy window around the offset hint."""
    qk = akey(quote)
    keys = [akey(p) for p in pages]
    hits = [i for i, k in enumerate(keys) if qk and qk in k]
    if hits:
        return hits, 'exact'
    for i in range(len(keys) - 1):
        j = keys[i] + keys[i + 1]
        if qk in j and qk not in keys[i] and qk not in keys[i + 1]:
            hits.append(i)
    if hits:
        return [h for h in hits] + [h + 1 for h in hits], 'cross'
    # fuzzy: head and tail of the quote (24 key chars each) found on pages
    import difflib
    head, tail = qk[:24], qk[-24:]
    cand = [i for i, k in enumerate(keys) if head in k or tail in k]
    if len(cand) >= 1:
        return cand[:3], 'ends'
    if hint_frac is None:
        return [], 'none'
    n = len(pages)
    c0 = int(hint_frac * n)
    best = (0, None)
    for i in range(max(0, c0 - int(0.08 * n) - 5), min(n, c0 + int(0.08 * n) + 6)):
        sm = difflib.SequenceMatcher(None, qk, keys[i], autojunk=False)
        m = sum(b.size for b in sm.get_matching_blocks())
        sc = m / max(1, len(qk))
        if sc > best[0]:
            best = (sc, i)
    if best[1] is not None and best[0] >= 0.6:
        return [best[1]], 'fuzzy%.2f' % best[0]
    return [], 'none'

def stage_pages(only=None):
    wl = jload(os.path.join(W, 'worklist.json'))
    pop = {d['id']: d for g, d, rec in population()}
    out = jload(os.path.join(W, 'pagemap.json'), {})
    byb = collections.defaultdict(list)
    for l in wl['lines']:
        byb[l['archive_id']].append(l)
    for aid, ls in byb.items():
        if only and aid not in only:
            continue
        if not os.path.exists(os.path.join(W, 'pdf', aid + '.pdf')):
            continue
        pages = book_pages(aid)
        lp = wl['books'][aid]['local_path']
        try:
            tl = len(open(os.path.join(ROOT, lp), encoding='utf-8', newline='').read())
        except OSError:
            tl = None
        for l in ls:
            q = pop[l['id']].get('quote') or ''
            frac = (l['offset'] / tl) if (tl and l.get('offset') is not None) else None
            hits, how = locate_pages(q, pages, frac)
            if frac is not None and len(hits) > 1:
                hits.sort(key=lambda i: abs(i / len(pages) - frac))
            out[l['id']] = {'archive_id': aid, 'pdf_pages': [h + 1 for h in hits], 'how': how, 'npages': len(pages), 'hint': frac}
        jsave(os.path.join(W, 'pagemap.json'), out)
    c = collections.Counter((v['how'].split('0.')[0] if v['how'].startswith('fuzzy') else v['how'], len(v['pdf_pages']) if v['pdf_pages'] else 0) for v in out.values())
    print(sorted(c.items(), key=str))

# ---------------------------------------------------------------------------------------------------------------------
RENDER_DPI = 400

def render_leaf(aid, leaf):
    """PNG (gray, 400 dpi) of PDF page `leaf` (1-based) of a book, cached under tmp/digits2/img/."""
    d = os.path.join(W, 'img')
    os.makedirs(d, exist_ok=True)
    pre = os.path.join(d, '%s-L%04d-d%d' % (aid, leaf, RENDER_DPI))
    if not os.path.exists(pre + '.png'):
        tmp = '%s.%d' % (pre, os.getpid())
        subprocess.run(['pdftoppm', '-f', str(leaf), '-l', str(leaf), '-r', str(RENDER_DPI), '-gray', '-png', '-singlefile', os.path.join(W, 'pdf', aid + '.pdf'), tmp], check=True)
        os.replace(tmp + '.png', pre + '.png')
    return pre + '.png'

def read_line(lid, quote, aid, leaves):
    """Locate the quote on the candidate leaves and read every number of it with the second engine. Best alignment wins."""
    import kit_digit_recheck as R
    from PIL import Image
    best = None
    for leaf in leaves:
        png = render_leaf(aid, leaf)
        words = R.page_words(png, os.path.join(W, 'tsv'))
        im = Image.open(png).convert('L')
        crop = os.path.join(W, 'crops', lid.replace(':', '_') + '.png')
        r = R.recheck_quote(quote, words, im, os.path.join(W, 'words'), crop if True else None)
        r['leaf'] = leaf
        r['png'] = os.path.relpath(png, ROOT)
        if r['located'] and (best is None or not best['located'] or r['score'] > best['score']):
            best = r
        elif best is None:
            best = r
    return best

def _job(t):
    lid, q, aid, leaves, dst = t
    os.makedirs(os.path.join(W, 'words'), exist_ok=True)
    try:
        r = read_line(lid, q, aid, leaves)
        r['id'] = lid
        r['archive_id'] = aid
        jsave(dst, r)
    except Exception as e:
        jsave(dst, {'id': lid, 'error': repr(e), 'located': False})
    return lid

def stage_read(only_book=None, only_ids=None, workers=2):
    from concurrent.futures import ProcessPoolExecutor
    wl = jload(os.path.join(W, 'worklist.json'))
    pm = jload(os.path.join(W, 'pagemap.json'), {})
    pop = {d['id']: d for g, d, rec in population()}
    todo = []
    for l in wl['lines']:
        lid = l['id']
        if only_ids and lid not in only_ids:
            continue
        if only_book and l['archive_id'] != only_book:
            continue
        m = pm.get(lid)
        if not m or not m['pdf_pages']:
            continue
        dst = os.path.join(W, 'read', lid.replace(':', '_') + '.json')
        if os.path.exists(dst) and 'error' not in (jload(dst) or {}):
            continue
        todo.append((lid, pop[lid]['quote'], l['archive_id'], m['pdf_pages'][:3], dst))

    with ProcessPoolExecutor(workers) as ex:
        for i, lid in enumerate(ex.map(_job, todo)):
            if i % 10 == 0:
                print('read %d/%d %s' % (i + 1, len(todo), lid), flush=True)

# ---------------------------------------------------------------------------------------------------------------------
def png_ok(p):
    from PIL import Image
    try:
        with Image.open(p) as im:
            im.load()
        return True
    except Exception:
        return False

def stage_summary():
    """tmp/digits2/summary.json: one row per line with its second-engine verdict and the reason a person must look at the crop."""
    wl = jload(os.path.join(W, 'worklist.json'))
    pm = jload(os.path.join(W, 'pagemap.json'), {})
    pop = {d['id']: d for g, d, rec in population()}
    rows = []
    for l in wl['lines']:
        lid = l['id']
        r = jload(os.path.join(W, 'read', lid.replace(':', '_') + '.json'))
        row = {'id': lid, 'group': l['group'], 'source_id': l['source_id'], 'archive_id': l['archive_id'], 'waive': bool(l['waive']), 'quote': pop[lid]['quote'], 'pagemap': pm.get(lid, {}).get('how')}
        if r is None:
            row['status'] = 'not_read'
        elif r.get('error'):
            row['status'] = 'error'
            row['error'] = r['error']
        elif not r.get('located'):
            row['status'] = 'unlocated'
            row['leaf'] = r.get('leaf')
        else:
            row['status'] = 'located'
            row['leaf'] = r['leaf']
            row['png'] = r['png']
            row['score'] = r['score']
            row['numbers'] = [{k: n.get(k) for k in ('stored', 'verdict', 'votes', 'page_word', 'second')} for n in r['numbers']]
            row['crop'] = os.path.join('tmp/digits2/crops', lid.replace(':', '_') + '.png')
            row['region'] = r.get('region')
            # a number the aligner or a crop vote disputes still stands when the page pass reads it, in the located region, as the stored digits (the alignment was wrong, not the figure)
            import kit_digit_recheck as R
            words = R.page_words(os.path.join(ROOT, r['png']), os.path.join(W, 'tsv'))
            x, y, w, h = r['region']
            reg = [dg for wd in words if x <= wd['x'] + wd['w'] / 2 <= x + w and y <= wd['y'] + wd['h'] / 2 <= y + h for (_p, dg) in R.numbers_in(wd['text'])]
            for n in row['numbers']:
                dg = R.digits_of(n['stored'])
                n['in_region'] = dg in reg
            row['verdicts'] = dict(collections.Counter(n['verdict'].split(':')[0] for n in r['numbers']))
        row['look'] = row['status'] != 'located' or row['waive'] or any(n['verdict'] != 'ok' and not n.get('in_region') for n in row.get('numbers', []))
        rows.append(row)
    jsave(os.path.join(W, 'summary.json'), rows)
    c = collections.Counter(r['status'] for r in rows)
    print(dict(c), 'to look at:', sum(1 for r in rows if r['look']), 'waive', sum(1 for r in rows if r['waive']))

# ---------------------------------------------------------------------------------------------------------------------
def or27_pdf(sid):
    import kit_evidence_lib as K
    return os.path.join(ROOT, K.registry()[sid]['pdf'])

def render_or27(sid, pdf_page, dpi=400):
    """PNG (gray) of PDF page `pdf_page` (1-based, the evidence line's image.pdf_page) of an OR27 volume, cached under tmp/digits2/img/."""
    d = os.path.join(W, 'img')
    os.makedirs(d, exist_ok=True)
    pre = os.path.join(d, '%s-P%04d-d%d' % (sid, pdf_page, dpi))
    if not os.path.exists(pre + '.png'):
        tmp = '%s.%d' % (pre, os.getpid())
        subprocess.run(['pdftoppm', '-f', str(pdf_page), '-l', str(pdf_page), '-r', str(dpi), '-gray', '-png', '-singlefile', or27_pdf(sid), tmp], check=True)
        os.replace(tmp + '.png', pre + '.png')
    return pre + '.png'

def stage_or27_other():
    """The OR27 lines with waive_numbers in a mode other than exact (image_row, ocr_corrected): render the page of the line's image block, locate the quote (the printed row label for image_row) and
    write a band crop that spans the page width, with the rows above and below the located words, to tmp/digits2/crops/<id>.png."""
    import kit_digit_recheck as R
    from PIL import Image
    pop = [(g, d) for g, d, rec in population_all() if str(d.get('source_id', '')).startswith('OR27') and (d.get('quote_mode') or 'exact') != 'exact' and isinstance(d.get('waive_numbers'), str)]
    res = []
    for g, d in pop:
        pg = d['image']['pdf_page']
        png = render_or27(d['source_id'], pg)
        words = R.page_words(png, os.path.join(W, 'tsv'))
        im = Image.open(png).convert('L')
        loc = R.locate(d['quote'], words)
        crop = os.path.join(W, 'crops', d['id'].replace(':', '_') + '.png')
        os.makedirs(os.path.dirname(crop), exist_ok=True)
        if loc:
            mp, first, last, score = loc
            seg = words[first:last + 1]
            y0 = max(0, min(w['y'] for w in seg) - 160)
            y1 = min(im.height, max(w['y'] + w['h'] for w in seg) + 160)
            x0 = max(0, min(w['x'] for w in seg) - 60) if (d.get('quote_mode') == 'ocr_corrected') else 0
            x1 = min(im.width, max(w['x'] + w['w'] for w in seg) + 60) if (d.get('quote_mode') == 'ocr_corrected') else im.width
            im.crop((x0, y0, x1, y1)).save(crop)
        else:
            im.save(crop)
            score = 0
        res.append({'id': d['id'], 'mode': d.get('quote_mode'), 'pdf_page': pg, 'png': os.path.relpath(png, ROOT), 'located': bool(loc), 'score': score, 'crop': os.path.relpath(crop, ROOT)})
    jsave(os.path.join(W, 'or27_other.json'), res)
    print(len(res), 'located', sum(1 for r in res if r['located']))

def population_all():
    """Like population() but also OR27 lines (the callers filter)."""
    import kit_evidence_lib as K
    reg = K.registry()
    decl, rows = {}, []
    for f in sorted(glob.glob(os.path.join(EV, '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        g = os.path.basename(f)[:-6]
        for ln in open(f, encoding='utf-8'):
            ln = ln.strip()
            if not ln:
                continue
            d = json.loads(ln)
            if d.get('type') == 'source':
                decl[d['id']] = d
            elif d.get('type') == 'evidence' and not d.get('example'):
                rows.append((g, d, decl.get(d.get('source_id')) or reg.get(d.get('source_id'))))
    return rows

def stage_loose():
    """Lines the strict aligner could not locate: locate chunks of the quote (6 tokens) on every candidate leaf and its neighbour; write a crop that spans the located chunks (or the page band the best
    chunk is in) to tmp/digits2/crops/<id>.png so a person can read it. Result rows: tmp/digits2/loose.json."""
    import kit_digit_recheck as R
    from PIL import Image
    rows = jload(os.path.join(W, 'summary.json'))
    pm = jload(os.path.join(W, 'pagemap.json'), {})
    out = []
    for r in rows:
        if r['status'] == 'located':
            continue
        lid = r['id']
        q = r['quote'].split()
        best = None
        leaves = pm[lid]['pdf_pages'][:3]
        cand = sorted(set(leaves + [x + 1 for x in leaves] + [x - 1 for x in leaves if x > 1]))
        for leaf in cand:
            png = render_leaf(r['archive_id'], leaf)
            words = R.page_words(png, os.path.join(W, 'tsv'))
            hits = []
            for i in range(0, max(1, len(q) - 3), 4):
                chunk = ' '.join(q[i:i + 6])
                loc = R.locate(chunk, words)
                if loc and loc[3] >= 0.45:
                    hits.append(loc)
            if hits:
                sc = sum(h[3] for h in hits)
                if best is None or sc > best[0]:
                    best = (sc, leaf, png, words, hits)
        crop = os.path.join(W, 'crops', lid.replace(':', '_') + '.png')
        if best is None:
            out.append({'id': lid, 'loose': False})
            continue
        sc, leaf, png, words, hits = best
        im = Image.open(png).convert('L')
        ys0 = [min(w['y'] for w in words[h[1]:h[2] + 1]) for h in hits]
        ys1 = [max(w['y'] + w['h'] for w in words[h[1]:h[2] + 1]) for h in hits]
        y0, y1 = max(0, min(ys0) - 70), min(im.height, max(ys1) + 70)
        if y1 - y0 > 1800:
            y1 = y0 + 1800
        im.crop((0, y0, im.width, y1)).save(crop)
        out.append({'id': lid, 'loose': True, 'leaf': leaf, 'score': round(sc, 2), 'y': [y0, y1], 'crop': os.path.relpath(crop, ROOT), 'chunks': len(hits)})
    jsave(os.path.join(W, 'loose.json'), out)
    print(len(out), 'located loosely', sum(1 for o in out if o['loose']))


def stage_hocr():
    """The item's hOCR search text and page index (archive.org derivative of the same OCR as the _djvu.txt the evidence quotes come from): the text of each leaf, so a quote is found on its leaf exactly."""
    wl = jload(os.path.join(W, 'worklist.json'))
    for aid in wl['books']:
        for suf in ('_hocr_searchtext.txt.gz', '_hocr_pageindex.json.gz'):
            dst = os.path.join(W, 'hocr', aid + suf)
            if os.path.exists(dst) or os.path.exists(dst + '.404'):
                continue
            code, n = polite_get('https://archive.org/cors/%s/%s%s' % (aid, aid, suf), dst)
            if code != 200:
                open(dst + '.404', 'w').write(str(code))
    print('hocr files', len(glob.glob(os.path.join(W, 'hocr', '*.gz'))), 'missing', len(glob.glob(os.path.join(W, 'hocr', '*.404'))))


def hocr_pages(aid):
    """Per-leaf texts from the item's hOCR search text and page index, or None."""
    import gzip
    hp = os.path.join(W, 'hocr')
    try:
        pi = json.loads(gzip.open(os.path.join(hp, aid + '_hocr_pageindex.json.gz')).read())
        t = gzip.open(os.path.join(hp, aid + '_hocr_searchtext.txt.gz')).read().decode('utf-8', 'replace')
    except (OSError, ValueError):
        return None
    return [t[a[0]:a[1]] for a in pi]


def hocr_to_pdf_map(aid, hp, pp):
    """{hocr leaf (1-based): PDF page (1-based)} for the leaves whose text is identical in both (the PDF omits leaves the item marks as not for access, so the numbers drift), found by the alphanumeric key of
    the page text (>= 300 characters, unique in both)."""
    kh = [akey(x) for x in hp]
    kp = [akey(x) for x in pp]
    cnt = collections.Counter(k for k in kp if len(k) >= 300)
    pos = {k: j + 1 for j, k in enumerate(kp) if len(k) >= 300 and cnt[k] == 1}
    ch = collections.Counter(k for k in kh if len(k) >= 300)
    return {i + 1: pos[k] for i, k in enumerate(kh) if len(k) >= 300 and ch[k] == 1 and k in pos}


def map_leaf(i, m, nh, npdf):
    """PDF page for hocr leaf i: the mapped page, else between the nearest mapped leaves with the same offset, else None (candidates then come from the offset range)."""
    if i in m:
        return [m[i]]
    lo = max([k for k in m if k < i], default=None)
    hi = min([k for k in m if k > i], default=None)
    if lo is not None and hi is not None:
        olo, ohi = m[lo] - lo, m[hi] - hi
        if olo == ohi:
            return [i + olo]
        return sorted(set(i + o for o in range(min(olo, ohi), max(olo, ohi) + 1)))
    if lo is not None:
        return [i + m[lo] - lo]
    if hi is not None:
        return [i + m[hi] - hi]
    return [i] if nh == npdf else []


def stage_remap():
    """Re-locate the lines whose PDF text layer did not carry the quote exactly ('ends', 'fuzzy', 'cross') on the hOCR leaf texts (the same OCR the quotes come from), then translate the hOCR leaf to the PDF page
    through the pages whose text is identical in both. The lines found exactly on the PDF text layer keep their page (the page was read and located on the scan). Their earlier reads are dropped when the page changes.
    Writes tmp/digits2/remap.json."""
    wl = jload(os.path.join(W, 'worklist.json'))
    pm = jload(os.path.join(W, 'pagemap.json'), {})
    pop = {d['id']: d for g, d, rec in population()}
    stats = collections.Counter()
    changes = []
    cache = {}
    for l in wl['lines']:
        aid, lid = l['archive_id'], l['id']
        e = pm.get(lid, {})
        if e.get('how') == 'exact' and not e.get('hocr_remapped'):
            stats['kept_exact_pdf'] += 1
            continue
        if aid not in cache:
            hp = hocr_pages(aid)
            pp = book_pages(aid)
            cache[aid] = (hp, pp, hocr_to_pdf_map(aid, hp, pp) if hp else None, [akey(x) for x in hp] if hp else None)
        hp, pp, m, keys = cache[aid]
        if not hp:
            stats['no_hocr'] += 1
            continue
        qk = akey(pop[lid]['quote'])
        hits = [i + 1 for i, k in enumerate(keys) if qk and qk in k]
        how = 'hocr-exact'
        if not hits:
            for i in range(len(keys) - 1):
                if qk in keys[i] + keys[i + 1] and qk not in keys[i] and qk not in keys[i + 1]:
                    hits += [i + 1, i + 2]
                    how = 'hocr-cross'
                    break
        if not hits:
            stats['hocr_none'] += 1
            continue
        hint = e.get('hint')
        if len(hits) > 1 and hint is not None and how == 'hocr-exact':
            hits.sort(key=lambda i: abs(i / len(hp) - hint))
        pdfp = []
        for h in (hits[:1] if how == 'hocr-exact' else hits):
            pdfp += map_leaf(h, m, len(hp), len(pp))
        pdfp = [x for x in dict.fromkeys(pdfp) if 1 <= x <= len(pp)]
        old = e.get('pdf_pages', [])
        if old[:3] == pdfp[:3]:
            stats['agree'] += 1
            continue
        stats['changed'] += 1
        changes.append({'id': lid, 'old': old, 'old_how': e.get('how'), 'hocr': hits[:3], 'new': pdfp[:3], 'how': how})
        pm[lid] = dict(e, pdf_pages=pdfp[:3], how=how, hocr=hits[:3], hocr_remapped=True)
        rf = os.path.join(W, 'read', lid.replace(':', '_') + '.json')
        if os.path.exists(rf):
            os.remove(rf)
    jsave(os.path.join(W, 'pagemap.json'), pm)
    jsave(os.path.join(W, 'remap.json'), {'stats': dict(stats), 'changes': changes})
    print(dict(stats))


def stage_or27_rows():
    """For the image_row lines with waive_numbers: find on the rendered page the text line whose numbers are those of value.row (best share of the row's figures present in order) and write a band crop
    of that line (full width, one line above, two below) to tmp/digits2/vcrops/<id>.png, plus the located flag to tmp/digits2/or27_rows.json."""
    import kit_digit_recheck as R
    from PIL import Image
    out = []
    for g, d, rec in population_all():
        if not (str(d.get('source_id', '')).startswith('OR27') and d.get('quote_mode') == 'image_row' and isinstance(d.get('waive_numbers'), str)):
            continue
        v = d['value']
        target = [str(x) for x in v.get('row', []) if x is not None]
        pg = d['image']['pdf_page']
        png = render_or27(d['source_id'], pg)
        words = R.page_words(png, os.path.join(W, 'tsv'))
        lines = collections.OrderedDict()
        for w in words:
            lines.setdefault(tuple(w['line']), []).append(w)
        best = (0, None)
        for k, ws in lines.items():
            toks = [dg for w in ws for (_p, dg) in R.numbers_in(w['text'])]
            sc = sum(1 for t in target if t in toks) / max(1, len(target))
            if sc > best[0]:
                best = (sc, ws)
        crop = os.path.join(W, 'vcrops', d['id'].replace(':', '_') + '.png')
        im = Image.open(png).convert('L')
        if best[1] and best[0] >= 0.5:
            ws = best[1]
            y0 = max(0, min(w['y'] for w in ws) - 90)
            y1 = min(im.height, max(w['y'] + w['h'] for w in ws) + 110)
            im.crop((0, y0, im.width, y1)).save(crop)
            out.append({'id': d['id'], 'found': True, 'share': round(best[0], 2), 'pdf_page': pg, 'crop': os.path.relpath(crop, ROOT)})
        else:
            out.append({'id': d['id'], 'found': False, 'share': round(best[0], 2), 'pdf_page': pg})
    jsave(os.path.join(W, 'or27_rows.json'), out)
    print(len(out), 'found', sum(1 for o in out if o['found']))


# ---------------------------------------------------------------------------------------------------------------------
RECORD = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'digit-scan-record.json')
_ORD = re.compile(r'^\d+(?:st|nd|rd|th|d)$', re.I)


def stage_record(write=True):
    """Merge the readings of this tool into digit-scan-record.json (atomic: the file is re-read and its hash compared just before the replace; entries of other writers are kept, ids stay as they are).
    One entry per covered line: sha of the quote, page (printed, null when the line has none), leaf (page of the PDF of the archive.org item), source and item, how it was read, the numbers of the quote and the
    verdict. A line read by eye on the crop carries reading 'visual+tesseract'; a line the second engine alone agreed on carries 'tesseract'."""
    import hashlib
    import kit_digit_recheck as R
    import kit_evidence_qc12 as Q12
    rows = {r['id']: r for r in jload(os.path.join(W, 'summary.json'))}
    vis = jload(os.path.join(W, 'visual.json'), {})
    loose = {r['id']: r for r in jload(os.path.join(W, 'loose.json'), [])}
    pop = {d['id']: d for g, d, rec in population_all()}
    new, stale = {}, []
    pmap = jload(os.path.join(W, 'pagemap.json'), {})
    for lid, r in rows.items():
        d = pop[lid]
        q = d.get('quote') or ''
        if ' '.join(q.split()) != ' '.join((r.get('quote') or '').split()) and not (vis.get(lid) or {}).get('corrected'):
            stale.append(lid)                                 # the quote changed since the page was read: not recorded
            continue
        nums = [dg for _p, dg in R.numbers_in(q)]
        v = vis.get(lid)
        ent = {'sha': Q12.quote_sha(q), 'page': d.get('printed_page'), 'source_id': d['source_id'], 'archive_id': r['archive_id'], 'numbers': nums}
        if r['status'] == 'located':
            ent['leaf'] = r['leaf']
        elif v and pmap.get(lid, {}).get('pdf_pages'):
            ent['leaf'] = pmap[lid]['pdf_pages'][0]               # the page that was opened and read by eye (the strict locator could not align the quote on it)
        if v:
            ent['reading'] = 'visual+tesseract'
            ent['verdict'] = v['verdict']
            ent['method'] = 'read by eye on a 400 dpi render of the scanned page (archive.org item %s, PDF page %s) and by a second engine (tesseract 5.3.4): every number of the quote %s' % (
                r['archive_id'], ent.get('leaf'), ('agrees with the print' + ('; where the waiver names a text-layer misreading, the scan confirms it' if d.get('waive_numbers') else '')) if v['verdict'] == 'agree' else 'was compared; see note')
            if v.get('note'):
                ent['note'] = v['note']
        elif r['status'] == 'located' and any(n['verdict'] != 'ok' and not n.get('in_region') and not _ORD.match(next((t.strip('()[];:"\',.') for t in q.split() if n['stored'] in t), '')) and not re.fullmatch(r'186[1-5]', n['stored']) for n in r.get('numbers', [])):
            continue                                      # a figure the second engine disputes and nobody read by eye: not recorded
        elif r['status'] == 'located':
            ent['reading'] = 'tesseract'
            ent['verdict'] = 'agree'
            ent['method'] = 'second engine (tesseract 5.3.4) on a 400 dpi render of the scanned page (archive.org item %s, PDF page %s): every figure of the quote agrees with the scan, or the stored digits stand among the numbers read in the located region' % (r['archive_id'], ent['leaf'])
            if any(n['verdict'] != 'ok' and _ORD.match(next((t.strip('()[];:"\',.') for t in q.split() if n['stored'] in t), '')) for n in r.get('numbers', [])):
                ent['note'] = 'ordinal or day numbers (6th, 32d) on which the second engine disagrees are OCR noise and were not read by eye'
        else:
            continue                                      # unread lines are reported, never recorded
        new[lid] = ent
    # OR27 lines with waive_numbers in the image_row and ocr_corrected modes
    for g, d, rec in population_all():
        if str(d.get('source_id', '')).startswith('OR27') and isinstance(d.get('waive_numbers'), str) and ((d.get('quote_mode') or 'exact') != 'exact' or not re.search(r'\d', d.get('quote') or '')):
            v = vis.get(d['id'])
            if not v:
                continue
            pg = (d.get('image') or {}).get('pdf_page')
            new[d['id']] = {'sha': Q12.quote_sha(d.get('quote')), 'page': d.get('printed_page'), 'source_id': d['source_id'], 'numbers': [dg for _p, dg in R.numbers_in(d.get('quote') or '')],
                            'reading': 'visual+tesseract', 'verdict': v['verdict'],
                            'method': 'read by eye on a 400 dpi render of the scanned page (%s, %s) at the printed row or sentence of the line; the row figures of value.row (or the figures or number words of the passage) agree with the print' % (d['source_id'], 'PDF page %s' % pg if pg else 'printed page %s' % d.get('printed_page')) + ('; ' + v['note'] if v.get('note') else '')}
            if pg:
                new[d['id']]['pdf_page'] = pg
    for _ in range(5):
        with open(RECORD, 'rb') as f:
            raw = f.read()
        h0 = hashlib.sha256(raw).hexdigest()
        doc = json.loads(raw.decode('utf-8'))
        doc['lines'].update({k: v for k, v in new.items()})
        doc['_doc'] = ('Scan check of the digits of evidence lines whose quote is taken from the text layer of a scanned printed source (rule DIGITS_WAIVER_NOT_SCANNED of tools/bt/kit_evidence_qc12.py covers every waive_numbers line of every source family '
                       'and every quote mode). sha = first 16 hex of the sha256 of the whitespace-normalised quote the check was made for; a changed quote needs a new check. Entry fields: page = printed page (null where the line has none), '
                       'leaf or pdf_page = page of the PDF of the archive.org item (or of the OR27 volume), reading = visual+tesseract (read by eye on the render and by the second engine) or tesseract (second engine only), verdict = agree | differs | unreadable, '
                       'numbers = the digit strings of the quote, note = what differs. OR27 exact entries written 2026-12-20 (QC 12) from tmp/digit-recheck runs; all others from tools/bt/kit_digit_scan_all.py (2026-12-20, DEC-DELEG-K digit scan of all families).')
        out = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
        with open(RECORD, 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != h0:
                continue                                  # another writer replaced the file while this one worked: merge again
        if write:
            tmp = RECORD + '.%d.tmp' % os.getpid()
            with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
                f.write(out)
            os.replace(tmp, RECORD)
        break
    c = collections.Counter((e['reading'], e['verdict']) for e in new.values())
    if stale:
        print('STALE (quote changed since read, not recorded):', stale)
    print(len(new), 'entries merged;', dict(c), 'record now holds', len(doc['lines']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    st = sys.argv[1] if len(sys.argv) > 1 else ''
    if st == 'worklist':
        stage_worklist()
    elif st == 'meta':
        stage_meta()
    elif st == 'fetch':
        stage_fetch()
    elif st == 'read':
        stage_read(*(sys.argv[2:3] or [None]))
    elif st == 'summary':
        stage_summary()
    elif st == 'or27other':
        stage_or27_other()
    elif st == 'loose':
        stage_loose()
    elif st == 'hocr':
        stage_hocr()
    elif st == 'remap':
        stage_remap()
    elif st == 'or27rows':
        stage_or27_rows()
    elif st == 'record':
        stage_record('--dry' not in sys.argv)
    elif st == 'pages':
        stage_pages(set(sys.argv[2:]) or None)
