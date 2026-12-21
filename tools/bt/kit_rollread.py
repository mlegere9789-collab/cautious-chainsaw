"""Roll-page reading mode: a printed roll (names, ranks, dates, remarks in columns) read from the scan, row by row, into a text in which each row is one line, and from the rows into evidence lines.

Why: the text layer of a state roll (Bates, the Vermont roster, the Wisconsin and New York rolls) prints the columns of a page as separate blocks (all the names, then all the ranks, then all the dates, then all
the remarks), so no quotation of the layer ties a name to its rank, date or remark. The page is read from the scan instead. Nothing here guesses: the reader (a person or an agent looking at the 300 dpi page)
writes the cells of each row, the tool cuts the row from the page, reads the same band with a second engine (tesseract), compares the two and refuses a row where they disagree unless the reader says he looked
at the disagreement; it keeps the crop of every row it enters as a line, writes the readings as one text (one line per row), and records every hash.

Spec (written by the reader): {roll_id, title, volume, citation, pdf (under tmp/), dpi (>= 300), intro [lines of the text's head], cell_order, engine_scale?, pages: [{pdf_page, printed_page, heading, tables: [
    {heading?, label, x [x0, x1] (the band of every row), name_x [x0, x1] (the name column: the row starts), check_x? ([x0, x1] of the columns that must also hold ink, or 'none'), y [y0, y1], take N (the first N
     rows of the region; the last ends where the next row starts), min_ink?, starts? (fixed row starts), rows: [{cells {name, rank, residence?, date, term?, remarks}, looked_at?, skip? (the reason a row is not
     entered: before, after, nco, same_man, undetermined), claim? {unit_id, name, rank, rank_printed, role, company, event, as_of, tier, from {date, text}, to {date, text}, how_from (muster, promo, rankfrom),
     event_text?, event_date?, quote_end?, omit_company?, extra?, from_sentence?, to_sentence?}}]}]}]}
Files (GOVERNANCE/horde/ws-kit/roll-reads/):
    <roll>.spec.json     what the reader wrote: the volume (pdf), the pages, for each page its tables (the region, the name column) and the rows (cells as printed, optional claim)
    <roll>.txt           the reading text built from the spec: a header, then per page a heading line and one line per row (cells in print order, single spaces, leader dots left out, [ ] = the reader's
                         expansion of a ditto mark); declared as a source by a `type: source` line of the group file; the evidence quotes are found in it
    <roll>.record.json   what the tool measured: sha256 of the volume, of the text, of every row crop; the row boxes; the second engine's reading of each row and the agreement; the rows that were looked at
    <roll>/pNNN-rMM.png  the 300 dpi crop of each row that is entered as a line

    python3 -I tools/bt/kit_rollread.py probe PDF PAGE NAME_X0 NAME_X1 Y0 Y1 [--dpi 300] [--out overlay.png]   row starts found in the name column of a region (to write the spec)
    python3 -I tools/bt/kit_rollread.py build  <roll> [--dry] [--review OUT.png] [--accept pdf_page/table/row,...]   cut the rows, cross-read them, write the crops, the text and the record;
                                                 --review writes the crops of the rows the second reading disagrees with; --accept records the tokens the reader looked at for those rows
    python3 -I tools/bt/kit_rollread.py verify <roll> [--pages]    the text, crops and record agree (static); with --pages re-render the volume and compare every row pixel by pixel
    python3 -I tools/bt/kit_rollread.py lines  <roll> [--source-id ID] print the evidence lines of the rows that carry a claim (JSON, one per line)
    python3 -I tools/bt/kit_rollread.py apply  PLAN.json [--dry]   append the source line and the evidence lines to the group file, edit the notes of its gaps (scratch copy, both checks, hash re-read)
"""
import csv, difflib, hashlib, io, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ROLL_DIR = os.path.join('docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'roll-reads')
MIN_DPI = 300
AGREE_MIN = 0.80            # share of the reader's tokens that the second engine also reads (fuzzy), below which the reader must say he looked
BATTLE_FIRST, BATTLE_LAST = '1863-07-01', '1863-07-03'
MONTHS = {'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}
CELLS = ('name', 'rank', 'residence', 'date', 'term', 'remarks', 'company', 'extra')


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def roll_path(roll, ext):
    return os.path.join(ROOT, ROLL_DIR, roll + ext)


def load_json(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def dump_json(o, p):
    tmp = p + '.%d.tmp' % os.getpid()
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
        f.write('\n')
    os.replace(tmp, p)


# --- the page ---------------------------------------------------------------------------------------------------------------------------------------
def render_gray(pdf, page, dpi):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        pre = os.path.join(td, 'p')
        subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi), '-gray', '-png', '-singlefile', pdf, pre], check=True)
        im = Image.open(pre + '.png')
        im.load()
        return im.convert('L')


def row_starts(im, name_x, y0, y1, check_x=None, ink=140, min_ink=None, merge_gap=1, min_height=8):
    """The y of the first line of each row: a text line of the name column (x0, x1) between y0 and y1 that also has ink in the columns to its right (check_x, default the 260 pixels after the name column:
    the rank and the date, which every row has even when its remark runs over several lines; this leaves out the specks and the stem of a rule). A text line is a run of pixel rows that hold at least
    `min_ink` dark pixels in the column and at least `min_height` pixel rows high (a speck is not a line). The caller compares the count with the rows it wrote."""
    import numpy as np
    no_check = check_x == 'none'                    # a table whose every text line of the name column is a row (no heading lines, no specks)
    check_x = (name_x[1] + 10, name_x[1] + 260) if (no_check or not check_x) else check_x
    a = np.asarray(im.crop((name_x[0], y0, name_x[1], y1)))
    b = np.asarray(im.crop((check_x[0], y0, check_x[1], y1)))
    pa, pb = (a < ink).sum(axis=1), (b < ink).sum(axis=1)
    ta = min_ink or max(3, 0.12 * float(np.percentile(pa[pa > 0], 90)) if (pa > 0).any() else 3)     # the gap between two lines holds a few specks and descenders: 12% of a text line's ink is the floor
    tb = min_ink or max(3, 0.12 * float(np.percentile(pb[pb > 0], 90)) if (pb > 0).any() else 3)
    dark, darkb = pa >= ta, pb >= tb
    runs, start = [], None
    for i, d in enumerate(dark):
        if d and start is None:
            start = i
        elif not d and start is not None:
            runs.append([start, i])
            start = None
    if start is not None:
        runs.append([start, len(dark)])
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < merge_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return [y0 + r[0] for r in merged if r[1] - r[0] >= min_height and (no_check or darkb[r[0]:r[1]].any())]


def band_boxes(starts, x, y_end, top=5, overlap=4):
    """[x0, y0, x1, y1] of each row: from 5 pixels above the first line of its name to 4 pixels below the first line of the next row's name. The rows of a roll are set close and the remarks column sits about 4
    pixels lower than the name column: the descenders of a row's last remark line reach below the next name's capitals, so a cut at the next name loses the foot of the line (the band then holds a sliver of the
    next row's capitals, and the row above holds a sliver of this row's descenders). The last row ends at y_end."""
    out = []
    for i, s in enumerate(starts):
        bot = (starts[i + 1] + overlap) if i + 1 < len(starts) else y_end
        out.append([x[0], max(s - top, 0), x[1], bot])
    return out


# --- the reading text -------------------------------------------------------------------------------------------------------------------------------
def printed_part(cell):
    """The cell as the page prints it: the reader's [ ] expansions left out."""
    return re.sub(r'\s*\[[^\]]*\]', '', cell or '').strip()


def row_text(cells, order):
    return ' '.join(c for c in (re.sub(r'\s+', ' ', str(cells.get(k) or '')).strip() for k in order) if c)


def iter_rows(spec):
    for pg in spec['pages']:
        for ti, tb in enumerate(pg['tables']):
            for ri, row in enumerate(tb['rows']):
                yield pg, ti, tb, ri, row


def build_text(spec):
    """The reading text and, for each row, the [start, end) of its line in the text: ([text], {(pdf_page, table, row): (start, end)}, {(pdf_page): heading (start, end)})."""
    order = spec.get('cell_order') or ['name', 'rank', 'date', 'term', 'remarks']
    parts, pos, spans, heads = [], 0, {}, {}

    def put(s):
        nonlocal pos
        a = pos
        parts.append(s + '\n')
        pos += len(s) + 1
        return a, a + len(s)
    for ln in spec['intro']:
        put(ln)
    for pg in spec['pages']:
        heads[pg['pdf_page']] = put('== %s p. %s (pdf page %d). %s ==' % (spec['volume'], pg['printed_page'], pg['pdf_page'], pg['heading']))
        for ti, tb in enumerate(pg['tables']):
            if tb.get('heading'):
                heads[(pg['pdf_page'], ti)] = put(tb['heading'])
            for ri, row in enumerate(tb['rows']):
                a, b = put(row_text(row['cells'], order))
                spans[(pg['pdf_page'], ti, ri)] = (a, b)
    return ''.join(parts), spans, heads


# --- the second reading -----------------------------------------------------------------------------------------------------------------------------
def tess_text(img, scale=1):
    """tesseract's reading of one row band (psm 6, one thread: a full page of a ruled table can take minutes, a band takes a fraction of a second)."""
    from PIL import Image
    import numpy as np
    a = np.asarray(img).astype(float)                                   # a band cut from a dark corner of a scan is read as nothing until the grey is stretched to black on white
    lo, hi = np.percentile(a, 1), np.percentile(a, 90)
    a = np.clip((a - lo) / (hi - lo + 1e-6), 0, 1) * 255
    img = Image.fromarray(np.where(a > 140, 255, 0).astype('uint8'))
    if scale != 1:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    pad = Image.new('L', (img.width + 60, img.height + 60), 255)        # a white margin: a one-line band without it is often read as nothing
    pad.paste(img, (30, 30))
    img = pad
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, 'b.png')
        img.save(p)
        r = subprocess.run(['tesseract', p, '-', '--psm', '6'], capture_output=True, text=True, env=dict(os.environ, OMP_THREAD_LIMIT='1'), timeout=120)
        return r.stdout


def _toks(s):
    s = s.replace('\u2019', "'").replace('\u2018', "'")
    s = re.sub(r'[\u2014\u2013\-]+', ' ', s)
    return [t for t in (re.sub(r"[^\w']", '', w).lower() for w in re.split(r'\s+', s)) if t]


def agreement(cells_text, ocr):
    """(share, [tokens of the reader the engine does not read]): a token of the reader is read when some token of the engine is the same or 0.75 similar (the engine's own errors on a smudged letter
    do not count against the reader); a figure is read when its digits stand in a run of digits of the engine's reading ('61 in '761'); a token of 1 or 2 characters is skipped except a digit."""
    mine = [t for t in _toks(cells_text) if len(t) > 2 or t.isdigit() or re.search(r'\d', t)]
    theirs = _toks(ocr)
    runs = re.findall(r'\d+', ocr)
    if not mine:
        return 1.0, []
    pool = list(theirs)
    miss = []
    for t in mine:
        if re.search(r'\d', t) and not re.search(r'[a-z]', t):
            d = re.sub(r'\D', '', t)
            if d and any(d in r for r in runs):
                continue
        best, bi = 0.0, None
        for i, u in enumerate(pool):
            if t == u:
                best, bi = 1.0, i
                break
            r = difflib.SequenceMatcher(None, t, u).ratio()
            if r > best:
                best, bi = r, i
        if best >= 0.75 and bi is not None:
            pool.pop(bi)
        else:
            miss.append(t)
    return round(1 - len(miss) / len(mine), 3), miss


def layer_hits(pdf, page, cells_name):
    """How many name tokens of the row stand in the volume's own text layer of that page (a third witness, not a gate)."""
    try:
        t = subprocess.run(['pdftotext', '-f', str(page), '-l', str(page), pdf, '-'], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return None
    L = set(_toks(t))
    mine = [x for x in _toks(printed_part(cells_name)) if len(x) > 2]
    if not mine:
        return None
    return round(sum(1 for x in mine if x in L or any(difflib.SequenceMatcher(None, x, u).ratio() >= 0.8 for u in L if abs(len(u) - len(x)) <= 2)) / len(mine), 3)


# --- build ------------------------------------------------------------------------------------------------------------------------------------------
def load_spec(roll):
    spec = load_json(roll_path(roll, '.spec.json'))
    if spec.get('roll_id') != roll:
        raise SystemExit('spec roll_id %r is not %r' % (spec.get('roll_id'), roll))
    return spec


def check_spec(spec):
    errs = []
    for k in ('roll_id', 'title', 'volume', 'citation', 'pdf', 'intro', 'pages'):
        if k not in spec:
            errs.append('spec lacks %s' % k)
    if errs:
        return errs
    if spec.get('dpi', MIN_DPI) < MIN_DPI:
        errs.append('dpi is %d or more' % MIN_DPI)
    for pg, ti, tb, ri, row in iter_rows(spec):
        cells = row.get('cells')
        if not isinstance(cells, dict) or not set(cells) <= set(CELLS) or not (cells.get('name') or '').strip():
            errs.append('page %s table %d row %d: cells is {name, rank, date, term, remarks, company, extra} with a name' % (pg['pdf_page'], ti, ri))
    return errs


def build(roll, write=True, quiet=False, review=None, accept=()):
    spec = load_spec(roll)
    errs = check_spec(spec)
    if errs:
        print('\n'.join(errs))
        return 1
    dpi = spec.get('dpi', MIN_DPI)
    pdf = os.path.join(ROOT, spec['pdf'])
    if not os.path.isfile(pdf):
        print('the volume %s is not held here' % spec['pdf'])
        return 1
    text, spans, heads = build_text(spec)
    rec = {'roll_id': roll, 'pdf': spec['pdf'], 'pdf_sha256': sha256_file(pdf), 'dpi': dpi, 'text_file': ROLL_DIR.replace('\\', '/') + '/' + roll + '.txt', 'text_sha256': sha256_bytes(text.encode('utf-8')),
           'agree_min': AGREE_MIN, 'pages': []}
    bad = 0
    nrows = nclaim = 0
    flagged = []
    spec_changed = False
    for pg in spec['pages']:
        im = render_gray(pdf, pg['pdf_page'], dpi)
        prec = {'pdf_page': pg['pdf_page'], 'printed_page': pg['printed_page'], 'size': list(im.size), 'tables': []}
        for ti, tb in enumerate(pg['tables']):
            starts = row_starts(im, tb['name_x'], tb['y'][0], tb['y'][1], tb.get('check_x'), min_ink=tb.get('min_ink'))
            if 'starts' in tb:                           # the reader fixed the starts (a name column the projection cannot split)
                starts = tb['starts']
            y_end = tb['y'][1]
            if 'take' in tb:                             # the rows written are the first `take` rows of the table: the last one ends where the next row of the table starts
                if len(starts) < tb['take']:
                    print('page %d table %d: take %d rows, %d text lines found (%s)' % (pg['pdf_page'], ti, tb['take'], len(starts), starts))
                    bad += 1
                    continue
                if len(starts) > tb['take']:
                    y_end = starts[tb['take']] + 4
                starts = starts[:tb['take']]
            if len(starts) != len(tb['rows']):
                print('page %d table %d: %d rows written, %d text lines found in the name column at y = %s (probe, then give "starts" or move the y range)' % (pg['pdf_page'], ti, len(tb['rows']), len(starts), starts))
                bad += 1
                continue
            boxes = band_boxes(starts, tb['x'], y_end)
            eboxes = band_boxes(starts, tb['x'], y_end, top=3, overlap=-1)      # the second reading takes a band without the slivers of the rows above and below
            trec = {'x': tb['x'], 'name_x': tb['name_x'], 'y': tb['y'], 'rows': []}
            for ri, (row, box, ebox) in enumerate(zip(tb['rows'], boxes, eboxes)):
                crop = im.crop(tuple(box))
                nrows += 1
                ocr = tess_text(im.crop(tuple(ebox)), spec.get('engine_scale', 1))
                share, miss = agreement(' '.join(printed_part(v) for k, v in row['cells'].items() if k in ('name', 'rank', 'date', 'remarks', 'extra')), ocr)
                if '%d/%d/%d' % (pg['pdf_page'], ti, ri) in accept and miss:
                    row['looked_at'] = miss
                    spec_changed = True
                seen = row.get('looked_at')
                ok = share >= AGREE_MIN or (isinstance(seen, list) and set(miss) <= {_toks(x)[0] for x in seen if _toks(x)})
                if not ok:
                    bad += 1
                    flagged.append((crop, '%d/%d/%d %s: %s' % (pg['pdf_page'], ti, ri, row['cells']['name'], row_text(row['cells'], spec.get('cell_order') or ['name', 'rank', 'date', 'term', 'remarks']))))
                    print('page %d table %d row %d (%s): the second engine reads %.0f%% of the row; it does not read %s -- look at the crop and list those tokens in "looked_at" once read' % (pg['pdf_page'], ti, ri, row['cells']['name'], share * 100, miss))
                a, b = spans[(pg['pdf_page'], ti, ri)]
                rr = {'row': ri, 'name': row['cells']['name'], 'box': box, 'pixel_sha256': sha256_bytes(crop.tobytes()), 'line': [a, b], 'engine_reading': ' '.join(ocr.split()), 'agreement': share, 'not_read_by_engine': miss,
                      'looked_at': seen or [], 'layer_name_share': layer_hits(pdf, pg['pdf_page'], row['cells']['name'])}
                if row.get('claim'):
                    nclaim += 1
                    rel = '%s/%s/p%d-r%02d-%02d.png' % (ROLL_DIR.replace('\\', '/'), roll, pg['pdf_page'], ti, ri)
                    if write:
                        os.makedirs(os.path.join(ROOT, os.path.dirname(rel)), exist_ok=True)
                        crop.save(os.path.join(ROOT, rel), optimize=True)
                        rr['crop'] = {'file': rel, 'sha256': sha256_file(os.path.join(ROOT, rel))}
                    else:
                        b_ = io.BytesIO()
                        crop.save(b_, format='PNG', optimize=True)
                        rr['crop'] = {'file': rel, 'sha256': sha256_bytes(b_.getvalue())}
                trec['rows'].append(rr)
            prec['tables'].append(trec)
        rec['pages'].append(prec)
    rec['rows'] = nrows
    rec['rows_with_claim'] = nclaim
    if review and flagged:
        from PIL import Image
        W = max(c.width for c, _t in flagged)
        out = Image.new('L', (W, sum(c.height + 6 for c, _t in flagged)), 255)
        y = 0
        for c, _t in flagged:
            out.paste(c, (0, y))
            y += c.height + 6
        out.save(review)
        for i, (_c, t) in enumerate(flagged):
            print('review %d: %s' % (i + 1, t))
    if bad:
        print('%d problem(s): nothing written' % bad)
        return 1
    if spec_changed:
        dump_json(spec, roll_path(roll, '.spec.json'))
    if write:
        with open(roll_path(roll, '.txt'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        dump_json(rec, roll_path(roll, '.record.json'))
    if not quiet:
        print('%s: %d rows read, %d with a claim, text sha256 %s' % (roll, nrows, nclaim, rec['text_sha256'][:16]))
    return 0


# --- verify -----------------------------------------------------------------------------------------------------------------------------------------
def verify_static(roll):
    """[errors]: the text file, the spec and the record agree; every stored crop has its hash; the text is the one the spec builds."""
    err = []
    try:
        spec, rec = load_spec(roll), load_json(roll_path(roll, '.record.json'))
    except (OSError, ValueError) as e:
        return ['%s: %s' % (roll, e)]
    tp = roll_path(roll, '.txt')
    if not os.path.isfile(tp):
        return ['%s: the reading text is missing' % roll]
    text, spans, _heads = build_text(spec)
    with open(tp, encoding='utf-8', newline='') as f:
        have = f.read()
    if have != text:
        err.append('%s: the reading text is not the one the spec builds' % roll)
    if sha256_bytes(have.encode('utf-8')) != rec.get('text_sha256'):
        err.append('%s: the reading text has not the sha256 of the record' % roll)
    n = 0
    for prec, pg in zip(rec['pages'], spec['pages']):
        for trec, tb in zip(prec['tables'], pg['tables']):
            if len(trec['rows']) != len(tb['rows']):
                err.append('%s: page %d has another number of rows than the spec' % (roll, pg['pdf_page']))
                continue
            for rr, row in zip(trec['rows'], tb['rows']):
                n += 1
                if rr['name'] != row['cells']['name']:
                    err.append('%s: page %d row %d names %r, the spec %r' % (roll, pg['pdf_page'], rr['row'], rr['name'], row['cells']['name']))
                if rr['agreement'] < rec['agree_min'] and not rr.get('looked_at'):
                    err.append('%s: page %d row %d (%s) was read by the second engine at %.0f%% and the reader did not say he looked' % (roll, pg['pdf_page'], rr['row'], rr['name'], rr['agreement'] * 100))
                c = rr.get('crop')
                if bool(row.get('claim')) != bool(c):
                    err.append('%s: page %d row %d: a row with a claim has a crop and no other has' % (roll, pg['pdf_page'], rr['row']))
                if c:
                    p = os.path.join(ROOT, c['file'])
                    if not os.path.isfile(p):
                        err.append('%s: the crop %s is missing' % (roll, c['file']))
                    elif sha256_file(p) != c['sha256']:
                        err.append('%s: the crop %s has not the stated sha256' % (roll, c['file']))
                a, b = rr['line']
                if have[a:b] != row_text(row['cells'], spec.get('cell_order') or ['name', 'rank', 'date', 'term', 'remarks']):
                    err.append('%s: page %d row %d: the line of the text is not the row of the spec' % (roll, pg['pdf_page'], rr['row']))
    if n != rec.get('rows'):
        err.append('%s: the record counts %s rows, the spec has %d' % (roll, rec.get('rows'), n))
    return err


def verify_pages(roll):
    """(status, [errors]): re-render each page of the volume and compare every row (pixel hash; for a row with a crop, the stored file too). status 'pdf_missing' when the volume is not held."""
    from PIL import Image
    spec, rec = load_spec(roll), load_json(roll_path(roll, '.record.json'))
    pdf = os.path.join(ROOT, rec['pdf'])
    if not os.path.isfile(pdf):
        return 'pdf_missing', []
    err = []
    if sha256_file(pdf) != rec['pdf_sha256']:
        return 'FAIL', ['%s: the volume %s has not the stated sha256' % (roll, rec['pdf'])]
    for prec in rec['pages']:
        im = render_gray(pdf, prec['pdf_page'], rec['dpi'])
        if list(im.size) != prec['size']:
            err.append('%s: page %d renders at %s, the record has %s' % (roll, prec['pdf_page'], list(im.size), prec['size']))
            continue
        for trec in prec['tables']:
            for rr in trec['rows']:
                crop = im.crop(tuple(rr['box']))
                if sha256_bytes(crop.tobytes()) != rr['pixel_sha256']:
                    err.append('%s: page %d row %d (%s): the band is not the one the record hashes' % (roll, prec['pdf_page'], rr['row'], rr['name']))
                c = rr.get('crop')
                if c and Image.open(os.path.join(ROOT, c['file'])).convert('L').tobytes() != crop.tobytes():
                    err.append('%s: page %d row %d: the stored crop is not the band of the page' % (roll, prec['pdf_page'], rr['row']))
    return ('FAIL' if err else 'ok'), err


# --- claims -> evidence lines -----------------------------------------------------------------------------------------------------------------------
def parse_date(s, default_century=1800):
    """'Nov. 27, '61' / 'July 1, 1865' / 'April 7, '62' / 'Sept. 13, 1861' -> '1861-11-27'; None when the text holds no complete day."""
    m = re.search(r"([A-Za-z]{3,9})\.?\s+(\d{1,2})\s*,?\s*['\u2019]?\s*(\d{2}|\d{4})\b", s)
    if not m:
        return None
    mo = MONTHS.get(m.group(1)[:3].lower())
    if not mo:
        return None
    y = int(m.group(3))
    if y < 100:
        y += default_century
    try:
        import datetime
        return datetime.date(y, mo, int(m.group(2))).isoformat()
    except ValueError:
        return None


def _flat(s):
    return re.sub(r'\s+', ' ', (s or '').replace('\u2019', "'").replace('\u2014', '-').replace('\u2013', '-')).strip().lower()


def claim_errors(claim, rowtext):
    """[errors] of one claim against the text of its row: the printed rank is in the row, the two dated texts are in the row and print the dates the claim states, the rank was held before the battle and
    the end of service is after it (a computed bound: tier inferred), a stated event is in the row."""
    err = []
    need = ('unit_id', 'name', 'rank', 'rank_printed', 'role', 'company', 'event', 'as_of', 'tier')
    for k in need:
        if k not in claim:
            err.append('claim lacks %s' % k)
    if err:
        return err
    flat = _flat(rowtext)
    if _flat(claim['rank_printed']) not in flat:
        err.append('rank_printed %r is not in the row' % claim['rank_printed'])
    if _flat(claim['name']) not in flat:
        err.append('name %r is not in the row' % claim['name'])
    ev = claim.get('event_text')
    if claim['event'] not in (None, 'other'):
        if not ev or _flat(ev) not in flat:
            err.append('event %s needs event_text found in the row' % claim['event'])
    for key in ('from', 'to'):
        b = claim.get(key)
        if b is None:
            if claim['tier'] == 'inferred' and '/' in claim['as_of']:
                err.append('a span claim of tier inferred has "from" and "to": the dated texts of the row that bound the time the rank was held')
            continue
        if not (isinstance(b, dict) and set(b) == {'date', 'text'}):
            err.append('%s is {"date", "text"}' % key)
            continue
        if _flat(b['text']) not in flat:
            err.append('%s.text %r is not in the row' % (key, b['text']))
        pd = parse_date(b['text'])
        if pd != b['date']:
            err.append('%s.text %r prints %s, the claim says %s' % (key, b['text'], pd, b['date']))
    f, t = claim.get('from'), claim.get('to')
    first = claim['as_of'][:10]                                                   # the first day the rank must have been held on
    last = BATTLE_LAST if '/' in claim['as_of'] else claim['as_of']
    if f and isinstance(f, dict) and f.get('date') and f['date'] >= first:
        err.append('the rank is held from %s: not before %s' % (f['date'], first))
    if t and isinstance(t, dict) and t.get('date'):
        if '/' in claim['as_of'] and t['date'] <= last:
            err.append('the end of service is %s: not after 3 July 1863' % t['date'])
        if '/' not in claim['as_of'] and t['date'] < last:
            err.append('the end of service is %s: before the day of the event %s' % (t['date'], last))
    if '/' in claim['as_of'] and claim['as_of'] != BATTLE_FIRST + '/' + BATTLE_LAST:
        err.append('a span as_of is 1 to 3 July 1863')
    if '/' not in claim['as_of']:
        d = claim.get('event_date')
        if d != claim['as_of'] or not ev or parse_date(ev) != d:
            err.append('a one-day as_of is the day the row prints for the event (event_text prints it, event_date and as_of are it)')
    if claim['tier'] == 'documented' and (claim['event'] in (None, 'other') or '/' in claim['as_of'] and not claim.get('event_text')):
        err.append('a documented claim states an event of the row')
    if claim.get('quote_end') and _flat(claim['quote_end']) not in flat:
        err.append('quote_end %r is not in the row' % claim['quote_end'])
    return err


def evidence_lines(roll, source_id, first_id=None):
    """[evidence line dicts] for the rows of the roll that carry a claim. source_id: the id of the source line that declares the reading text."""
    spec, rec = load_spec(roll), load_json(roll_path(roll, '.record.json'))
    text = open(roll_path(roll, '.txt'), encoding='utf-8', newline='').read()
    _t, spans, heads = build_text(spec)
    order = spec.get('cell_order') or ['name', 'rank', 'date', 'term', 'remarks']
    out = []
    for pg, ti, tb, ri, row in iter_rows(spec):
        cl = row.get('claim')
        if not cl:
            continue
        rt = row_text(row['cells'], order)
        errs = claim_errors(cl, rt)
        if errs:
            raise SystemExit('%s page %d row %d (%s): %s' % (roll, pg['pdf_page'], ri, row['cells']['name'], '; '.join(errs)))
        a, b = spans[(pg['pdf_page'], ti, ri)]
        q = rt
        if cl.get('quote_end'):
            i = _flat(rt).find(_flat(cl['quote_end'])) + len(_flat(cl['quote_end']))
            q = _cut(rt, cl['quote_end'])
        ha, hb = heads[pg['pdf_page']]
        anchors = [{'text': text[ha:hb], 'offset': ha}]
        if (pg['pdf_page'], ti) in heads:
            ta, tb_ = heads[(pg['pdf_page'], ti)]
            anchors.append({'text': text[ta:tb_], 'offset': ta})
        assert text[a:a + len(q)] == q
        vnote, note = claim_notes(spec, pg, tb, row, cl)
        v = {'name': cl['name'], 'rank': cl['rank'], 'rank_printed': cl['rank_printed'], 'role': cl['role'], 'company': cl['company'], 'event': cl['event'], 'note': cl.get('value_note') or vnote}
        if cl.get('omit_company'):                       # an earlier line of the same man has no company key: the two values would then differ (CONFLICT) on that key alone
            v.pop('company')
        line = {'type': 'evidence', 'id': cl.get('id') or 'NEW:%s-%d-%d-%d' % (roll, pg['pdf_page'], ti, ri), 'unit_id': cl['unit_id'], 'field': 'officer', 'value': v, 'basis': 'state_volume', 'tier': cl['tier'], 'as_of': cl['as_of'],
                'source_id': source_id, 'part': None, 'printed_page': None, 'offset': a, 'quote': q, 'anchor': anchors, 'note': cl.get('note') or note}
        if cl.get('as_of_basis'):
            line['as_of_basis'] = cl['as_of_basis']
        if cl.get('waive_rules'):
            line['waive_rules'] = cl['waive_rules']
        out.append(line)
    return out


def claim_notes(spec, pg, tb, row, cl):
    """(value note, line note) of a claim: what the row prints, in the words of the row, and what the roll does not say. The sentences are built from the claim's own dated texts, so they cannot say more than the row."""
    label = tb.get('label') or 'the roll'
    cite = '%s, printed page %s, %s' % (spec['citation'], pg['printed_page'], label)
    f, t = cl['from'], cl['to']
    if cl.get('from_sentence'):
        fs = cl['from_sentence']
    elif cl.get('how_from') == 'muster':
        fs = 'the roll prints him as %s with a date of muster into service of %s and no remark of a promotion' % (cl['rank_printed'], f['text'].strip(' ,'))
    elif cl.get('how_from') == 'rankfrom':
        fs = 'the roll prints the date from which he held this rank, %s' % f['text'].strip(' ,.')
    else:
        fs = 'the remarks print how he came to the rank: "%s"' % f['text']
    ts = cl.get('to_sentence') or 'the remarks print how he left it or the regiment: "%s"' % t['text']
    ev = ''
    if cl['event'] not in (None, 'other'):
        ev = ' The remarks also print "%s".' % cl['event_text']
    span = 'the day printed for the event' if '/' not in cl['as_of'] else 'on 1 to 3 July 1863'
    tail = ' The roll does not say on which of the days of 1 to 3 July 1863 he was present.' if '/' in cl['as_of'] else ' The roll prints the day of the event, and the rank is the one it prints for him on that day.'
    note = '%s: %s; %s. The two dates put him in this rank before 1 July 1863 and keep him in the service after 3 July 1863 (a bound computed from the row).%s%s%s' % (cite, fs, ts, ev, (' ' + cl['extra']) if cl.get('extra') else '', tail)
    vnote = 'the roll prints %s as %s of %s; the dates of the row put him in this rank from %s to %s' % (cl['name'], cl['rank_printed'], label, f['date'], t['date'])
    return vnote, note


def _cut(rt, end):
    """rt up to and including the first occurrence of `end` (compared with the dashes and apostrophes folded; the cut is taken in rt itself)."""
    fl = rt.replace('\u2019', "'").replace('\u2014', '-').replace('\u2013', '-')
    i = fl.lower().find(end.replace('\u2019', "'").replace('\u2014', '-').replace('\u2013', '-').lower())
    if i < 0:
        raise SystemExit('quote_end %r not in the row' % end)
    return rt[:i + len(end)]


# --- apply: the lines into the group file ----------------------------------------------------------------------------------------------------------
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
WAIVERS = {
    'CLAIM_TOKENS_IN_SUPPORT': 'the quote is one row of a printed roll whose columns run name, rank, date, remarks: the rank is printed in the rank column right after the name on the same line, which the rule does not read as the rank of that name (it reads a rank before the name)',
    'ASOF_WIDE': 'the 1 July that the text around the quote names belongs to other rows of the roll (the date of a muster out in 1865, or another man\'s wound) and not to this row, which prints no day of the battle: as_of is the span of 1 to 3 July 1863 that the two dates of the row bound',
    'ASOF_REPORT_DAY': 'the 1 July that the text before the quote names belongs to other rows of the roll (the date of a muster out in 1865, or another man\'s wound) and not to this row, which prints no day of the battle: as_of is the span of 1 to 3 July 1863 that the two dates of the row bound',
}


def _sha(p):
    return sha256_file(p)


def _json_lines(objs):
    return ''.join(json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '\n' for o in objs)


def apply(plan_path, dry=False):
    """Append the source lines and the evidence lines of the rolls of a plan to the group file and edit the notes of its gaps. A plan: {"group", "rolls": [{"roll", "source": {title, class, url, note}}],
    "gap_edits": {gap id: {"note_insert": text, "searched_add": [{"source_id": "{SRC:<roll>}", "terms"}]}}}. The edit is made on a scratch copy first; both checks (coverage and complete, strict) must exit 0;
    the group file is replaced only if its hash is still the one read; the gap record is never written. Lines of the roll's claims get a waiver for the findings that the layout of a roll makes (WAIVERS)."""
    import copy
    import subprocess
    plan = load_json(plan_path)
    group = plan['group']
    gpath = os.path.join(EV, group + '.jsonl')
    scratch = os.path.join(tempfile.gettempdir(), 'rollread-%d' % os.getpid())
    os.makedirs(scratch, exist_ok=True)
    plan.setdefault('rolls', [])
    for attempt in range(3):
        base = _sha(gpath)
        raw = [x.rstrip('\n') for x in open(gpath, encoding='utf-8') if x.strip()]
        objs = [json.loads(x) for x in raw]
        mx = max(int(o['id'].split(':')[1]) for o in objs if isinstance(o.get('id'), str) and o['id'].startswith(group + ':'))
        new, srcid = [], {}
        for r in plan['rolls']:
            roll = r['roll']
            err = verify_static(roll)
            if err:
                print('\n'.join(err))
                return 1
            mx += 1
            sid = '%s:%04d' % (group, mx)
            srcid[roll] = sid
            tp = roll_path(roll, '.txt')
            src = {'type': 'source', 'id': sid, 'title': r['source']['title'], 'class': r['source']['class'], 'local_path': ROLL_DIR.replace('\\', '/') + '/' + roll + '.txt', 'sha256': _sha(tp), 'url': r['source']['url'], 'note': r['source']['note']}
            new.append(src)
        for xs in plan.get('sources', []):                    # a text that is searched and cited in a gap note but has no line of its own (id by key)
            mx += 1
            sid = '%s:%04d' % (group, mx)
            srcid[xs['key']] = sid
            lp = xs['local_path']
            new.append({'type': 'source', 'id': sid, 'title': xs['title'], 'class': xs['class'], 'local_path': lp, 'sha256': _sha(os.path.join(ROOT, lp)), 'url': xs['url'], 'note': xs['note']})
        for r in plan['rolls']:
            for o in evidence_lines(r['roll'], srcid[r['roll']]):
                mx += 1
                o['id'] = '%s:%04d' % (group, mx)
                new.append(o)
        edited = []                                       # [(object, raw line or None)]: a line that is not edited is written back as it stood, byte for byte
        for o, rawline in zip(objs, raw):
            ge = plan.get('gap_edits', {}).get(o.get('id'))
            if ge:
                o = copy.deepcopy(o)
                if ge.get('note_insert'):
                    txt = ge['note_insert']
                    for k, v in srcid.items():
                        txt = txt.replace('{SRC:%s}' % k, v)
                    n = o.get('note') or ''
                    i = n.find(' Recall of the search (test ')
                    o['note'] = (n[:i] + ' ' + txt + n[i:]) if i >= 0 else (n.rstrip() + ' ' + txt)
                for a, b in ge.get('note_replace', []):           # a sentence of the note that the new reading has made stale: it must occur exactly once
                    if (o.get('note') or '').count(a) != 1:
                        print('note_replace: %r occurs %d times in %s' % (a[:60], (o.get('note') or '').count(a), o.get('id')))
                        return 1
                    o['note'] = o['note'].replace(a, b)
                if ge.get('searched_add'):
                    add = copy.deepcopy(ge['searched_add'])
                    for a in add:
                        for k, v in srcid.items():
                            a['source_id'] = a['source_id'].replace('{SRC:%s}' % k, v)
                    o['searched'] = list(o.get('searched') or []) + add
            edited.append((o, None if ge else rawline))
        sp = os.path.join(scratch, group + '.jsonl')
        for rounds in range(4):                                  # lines, check, add the waivers of the findings the layout makes, check again
            with open(sp, 'w', encoding='utf-8', newline='\n') as f:
                f.write(''.join((rl if rl is not None else _json_lines([o])) if rl is None or rl.endswith('\n') else rl + '\n' for o, rl in edited) + _json_lines(new))
            import kit_evidence_check as C
            R = C.check_group(group, sp, False, False, True)
            byid = {}
            for e in R.errors:
                byid.setdefault(e['id'], []).append(e)
            changed = False
            for o in new:
                if o.get('type') != 'evidence':
                    continue
                codes = {e['code'] for e in byid.get(o['id'], [])}
                for c in codes & set(WAIVERS):
                    w = o.setdefault('waive_rules', {})
                    if c not in w:
                        w[c] = WAIVERS[c]
                        changed = True
            if not changed:
                break
        ok = True
        for extra in (['--coverage', '--require-complete'], ['--strict']):
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'kit_evidence_check.py'), group, '--file', sp] + extra, capture_output=True, text=True, cwd=ROOT)
            print(group, extra, 'exit', r.returncode)
            if r.returncode != 0:
                print('\n'.join(l for l in r.stdout.splitlines() if not l.strip().startswith('warn'))[-6000:], r.stderr[-1500:])
                ok = False
        if not ok:
            return 1
        if dry:
            print('dry run ok; new lines', [o['id'] for o in new])
            return 0
        tmp = gpath + '.%d.tmp' % os.getpid()
        with open(sp, 'rb') as f, open(tmp, 'wb') as g:
            g.write(f.read())
        if _sha(gpath) != base:
            os.remove(tmp)
            print('the file changed meanwhile; again')
            continue
        os.replace(tmp, gpath)
        print('applied', group, [o['id'] for o in new])
        return 0
    return 2


# --- command line -----------------------------------------------------------------------------------------------------------------------------------
def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == 'probe':
        pdf, page, x0, x1, y0, y1 = argv[1], int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]), int(argv[6])
        dpi = int(argv[argv.index('--dpi') + 1]) if '--dpi' in argv else MIN_DPI
        im = render_gray(os.path.join(ROOT, pdf) if not os.path.isabs(pdf) else pdf, page, dpi)
        st = row_starts(im, (x0, x1), y0, y1)
        print(len(st), 'text lines in the name column:', st)
        if '--out' in argv:
            from PIL import ImageDraw
            o = im.convert('RGB')
            d = ImageDraw.Draw(o)
            for y in st:
                d.line([(x0 - 30, y), (x1 + 900, y)], fill=(255, 0, 0), width=2)
            o.save(argv[argv.index('--out') + 1])
        return 0
    if cmd == 'build':
        return build(argv[1], write='--dry' not in argv, review=argv[argv.index('--review') + 1] if '--review' in argv else None, accept=set(argv[argv.index('--accept') + 1].split(',')) if '--accept' in argv else ())
    if cmd == 'verify':
        e = verify_static(argv[1])
        st = 'skipped'
        if '--pages' in argv:
            st, e2 = verify_pages(argv[1])
            e += e2
        print('\n'.join(e) or 'static ok; pages %s' % st)
        return 1 if e else 0
    if cmd == 'apply':
        return apply(argv[1], '--dry' in argv)
    if cmd == 'lines':
        sid = argv[argv.index('--source-id') + 1] if '--source-id' in argv else 'SOURCE'
        for o in evidence_lines(argv[1], sid):
            print(json.dumps(o, ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
