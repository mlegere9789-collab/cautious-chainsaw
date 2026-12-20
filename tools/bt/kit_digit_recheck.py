"""Second-OCR digit recheck of the kit evidence lines whose quote comes from the Official Records text layer (OR27).

QC 5 found that the quote of a line written in the plain (exact) mode is matched mechanically against the archive.org
text layer, so a digit the text layer misread passes the checker (cs-rodes:0198: the scan of OR27-2 p. 555 prints
2,500, the text layer 3,600). This tool reads every such digit a second time from the scanned page with a different
engine (tesseract), and lists the numbers the two readings do not agree on. It does not decide which is right: a
discrepancy is a lead that a person settles by looking at the crop it writes.

What is checked: every evidence line of docs/battle-theatre/kit/evidence/*.jsonl (not examples.jsonl) with a source id
OR27-1/2/3, quote_mode absent or exact (image_row and ocr_corrected lines were read from the page image by their
writer) and at least one digit in the quote (a figure, an ordinal such as "19th", a day such as "July 3d"). Every
number token of the stored quote is compared; the numbers of `value` and the day of `as_of` are in the quote by the
checker's NUMBERS rule, so they are covered. Spelled-out numbers ("six guns") have no digit to misread and are skipped.

Method (deterministic: fixed renders, fixed tesseract arguments, one OpenMP thread, results cached by content hash):
  1. the scan page is rendered once at 400 dpi (pdftoppm, gray) and cached; a 300 dpi copy goes through a full-page
     tesseract pass (psm 4, TSV) that is cached by the sha256 of the image;
  2. the quote is located on the page by a fuzzy token alignment (words are matched by similarity, every number by
     "is a number"); the region around it is cropped at 400 dpi with a margin and written to tmp/digit-recheck/crops/;
  3. each number token of the quote is read from the page pass (reading A), from a tight crop of its word with a digit
     whitelist (reading B, only for a purely numeric token), and from the same crop without whitelist, digits extracted
     (reading C). The votes are compared with the stored number;
  4. all votes agree with the stored number: ok. No vote agrees: DISCREPANCY (confidence high when two or more votes
     agree with each other, medium when one confident vote, low otherwise). Stored number agrees with a minority while
     two others agree on one other value: DISCREPANCY medium. A split with no majority is counted as weak, not listed.

Usage:
    python -I tools/bt/kit_digit_recheck.py [--ids ID,ID] [--group G] [--limit N] [--json] [--write] [--check]
      --modes M comma list of quote modes to read (default exact; ocr_corrected reads the corrected quote against the scan, QC 8)
      --json    print the full result as JSON on stdout
      --write   write GOVERNANCE/horde/ws-kit/DIGIT-RECHECK-<date>.md and .json (--date YYYY-MM-DD, default 2026-12-05)
      --check   exit 1 when a discrepancy of confidence high or medium has no disposition in
                GOVERNANCE/horde/ws-kit/digit-recheck-dispositions.json, or a CONFIRMED-MISREAD still stands in the evidence
                (the disposition's "stored" value is still the stored one); exit 0 otherwise
Heavy (hundreds of tesseract runs): start through tools/horde/bench.sh, one heavy job at a time.
Reads kit/evidence read-only; writes only under tmp/digit-recheck/ and (with --write) GOVERNANCE/horde/ws-kit/."""
import argparse, collections, difflib, glob, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
WS = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit')
WORK = os.path.join(ROOT, 'tmp', 'digit-recheck')
DISP = os.path.join(WS, 'digit-recheck-dispositions.json')
TOOL_VERSION = 1
RENDER_DPI = 400
PAGE_DPI = 300
ENV = dict(os.environ, OMP_THREAD_LIMIT='1', LC_ALL='C')

NUM_RE = re.compile(r'\d[\d,]*(?:\.\d+)?')


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    with open(p, 'rb') as f:
        return sha_bytes(f.read())


def digits_of(s):
    """Digit string of one printed number: separators dropped ("3,600" -> "3600")."""
    return re.sub(r'\D', '', s)


def numbers_in(text):
    """Number tokens of a text, in order, as (printed, digit_string)."""
    out = []
    for m in NUM_RE.finditer(text):
        p = m.group(0).rstrip(',.')
        d = digits_of(p)
        if d:
            out.append((p, d))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# tesseract
def tesseract(img_path, psm, whitelist=None, dpi=300, fmt='tsv'):
    cmd = ['tesseract', img_path, 'stdout', '--psm', str(psm), '--dpi', str(dpi), '-l', 'eng']
    if whitelist:
        cmd += ['-c', 'tessedit_char_whitelist=' + whitelist]
    cmd += [fmt]
    r = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    return r.stdout


def parse_tsv(tsv):
    words = []
    for ln in tsv.splitlines()[1:]:
        p = ln.split('\t')
        if len(p) < 12:
            continue
        try:
            conf = float(p[10])
        except ValueError:
            continue
        txt = p[11].strip()
        if conf < 0 or not txt:
            continue
        words.append({'text': txt, 'conf': conf, 'x': int(p[6]), 'y': int(p[7]), 'w': int(p[8]), 'h': int(p[9]), 'line': (int(p[2]), int(p[3]), int(p[4]))})
    return words


def page_words(png_path, cache_dir):
    """Full-page tesseract pass on a PAGE_DPI copy of the 400 dpi render; words in 400 dpi pixel coordinates. Cached by image hash."""
    from PIL import Image
    key = sha_file(png_path)[:24] + '_v%d' % TOOL_VERSION
    os.makedirs(cache_dir, exist_ok=True)
    cp = os.path.join(cache_dir, key + '.json')
    if os.path.exists(cp):
        with open(cp, encoding='utf-8') as f:
            return json.load(f)
    im = Image.open(png_path).convert('L')
    k = PAGE_DPI / RENDER_DPI
    small = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    tmp = os.path.join(cache_dir, key + '.%d.300.png' % os.getpid())
    small.save(tmp)
    words = parse_tsv(tesseract(tmp, 4, dpi=PAGE_DPI))
    os.remove(tmp)
    for w in words:
        for a in ('x', 'y', 'w', 'h'):
            w[a] = round(w[a] / k)
    os.makedirs(cache_dir, exist_ok=True)
    with open(cp + '.%d.tmp' % os.getpid(), 'w', encoding='utf-8') as f:
        json.dump(words, f)
    os.replace(cp + '.%d.tmp' % os.getpid(), cp)
    return words


# ---------------------------------------------------------------------------------------------------------------------
# locating a quote on the OCR words of a page
def tok_norm(t):
    return re.sub(r'^[^\w]+|[^\w]+$', '', t).lower()


def is_numtok(t):
    return bool(re.search(r'\d', t))


LOOKALIKE = set('lIO|oSsBZ')


def numlike_word(t):
    """A word the engine may have made out of a number: digits, or short digit/lookalike mix."""
    if re.search(r'\d', t):
        return True
    s = re.sub(r'[,.\-]', '', t)
    return 1 < len(s) <= 7 and all(c in LOOKALIKE for c in s)


_ratio_cache = {}


def ratio(a, b):
    k = (a, b)
    r = _ratio_cache.get(k)
    if r is None:
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        r = sm.ratio() if sm.real_quick_ratio() >= 0.7 and sm.quick_ratio() >= 0.7 else 0.0
        _ratio_cache[k] = r
    return r


def sim(qt, wt):
    """Alignment score of a quote token and a page word."""
    qn, wn = is_numtok(qt), numlike_word(wt)
    if qn:
        if wn:
            return 2.0
        return -1.0
    if wn:
        return -1.0
    a, b = tok_norm(qt), tok_norm(wt)
    if not a or not b:
        return -0.5
    if a == b:
        return 2.0
    r = ratio(a, b)
    return 1.0 + r if r >= 0.75 else -1.0


def locate(quote, words):
    """Align the quote tokens to a contiguous run of page words. Returns (map, first, last, score) with map[i] = word index or None, or None."""
    qt = quote.split()
    m = len(qt)
    if not m or not words:
        return None
    anchors = [(i, tok_norm(t)) for i, t in enumerate(qt) if not is_numtok(t) and len(tok_norm(t)) >= 4]
    wn = [tok_norm(w['text']) for w in words]
    n = len(words)
    hit = [set() for _ in range(n)]
    for j in range(n):
        if not wn[j]:
            continue
        for ai, a in anchors:
            if a == wn[j] or (abs(len(a) - len(wn[j])) <= 2 and ratio(a, wn[j]) >= 0.8):
                hit[j].add(ai)
    W = int(m * 1.4) + 6
    best, bs = -1, 0
    if anchors:
        for s in range(0, max(1, n - 1)):
            seen = set()
            for j in range(s, min(n, s + W)):
                seen |= hit[j]
            if len(seen) > best:
                best, bs = len(seen), s
        if best < max(1, (len(anchors) + 1) // 2):
            return None
        lo, hi = max(0, bs - 3), min(n, bs + W + 3)
    else:                                   # quote of numbers and short words only: whole page
        lo, hi = 0, n
    seg = words[lo:hi]
    L = len(seg)
    GAP = -0.6
    # semi-global DP: all quote tokens consumed, free leading and trailing page words
    S = [[0.0] * (L + 1) for _ in range(m + 1)]
    B = [[0] * (L + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        S[i][0] = S[i - 1][0] + GAP
        B[i][0] = 1
    for i in range(1, m + 1):
        for j in range(1, L + 1):
            d = S[i - 1][j - 1] + sim(qt[i - 1], seg[j - 1]['text'])
            u = S[i - 1][j] + GAP            # quote token with no page word
            l = S[i][j - 1] + GAP            # page word with no quote token
            if d >= u and d >= l:
                S[i][j], B[i][j] = d, 0
            elif u >= l:
                S[i][j], B[i][j] = u, 1
            else:
                S[i][j], B[i][j] = l, 2
    jbest = max(range(L + 1), key=lambda j: (S[m][j], -j))
    score = S[m][jbest]
    mp = [None] * m
    i, j = m, jbest
    while i > 0 and j > 0:
        b = B[i][j]
        if b == 0:
            if sim(qt[i - 1], seg[j - 1]['text']) > 0:
                mp[i - 1] = lo + j - 1
            i, j = i - 1, j - 1
        elif b == 1:
            i -= 1
        else:
            j -= 1
    idx = [x for x in mp if x is not None]
    if len(idx) < max(2, int(0.5 * m)) and m > 2 or not idx:
        return None
    return mp, min(idx), max(idx), score / (2.0 * m)


# ---------------------------------------------------------------------------------------------------------------------
# reading numbers from crops
def crop_img(im, x, y, w, h, pad):
    X0, Y0 = max(0, x - pad), max(0, y - pad)
    X1, Y1 = min(im.width, x + w + pad), min(im.height, y + h + pad)
    return im.crop((X0, Y0, X1, Y1))


def read_word_crop(im, wd, cache_dir, whitelist):
    """Tesseract psm 8 on a tight crop of one word (400 dpi pixels, border added). Returns the raw text. Cached by crop hash."""
    from PIL import Image, ImageOps
    c = crop_img(im, wd['x'], wd['y'], wd['w'], wd['h'], 6)
    c = ImageOps.expand(c, border=24, fill=255)
    tmp = os.path.join(cache_dir, 'w%d_%d.png' % (os.getpid(), hash((wd['x'], wd['y'])) & 0xffff))
    c.save(tmp)
    try:
        key = '%s|%s|%d' % (sha_file(tmp)[:24], whitelist or '-', TOOL_VERSION)
        cp = os.path.join(cache_dir, 'wc')
        os.makedirs(cp, exist_ok=True)
        cf = os.path.join(cp, hashlib.sha256(key.encode()).hexdigest()[:24] + '.txt')
        if os.path.exists(cf):
            with open(cf, encoding='utf-8') as f:
                return f.read()
        out = tesseract(tmp, 8, whitelist=whitelist, dpi=RENDER_DPI, fmt='txt').strip()
        with open(cf, 'w', encoding='utf-8') as f:
            f.write(out)
        return out
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def recheck_quote(quote, words, im, cache_dir, crop_path=None):
    """Compare every number of the stored quote with the second reading.
    Returns {'located': bool, 'numbers': [per number dict], 'region': [x,y,w,h]|None, 'score': float}."""
    loc = locate(quote, words)
    if loc is None:
        return {'located': False, 'numbers': [], 'region': None, 'score': 0.0}
    mp, first, last, score = loc
    qt = quote.split()
    seg = words[first:last + 1]
    x0 = min(w['x'] for w in seg)
    y0 = min(w['y'] for w in seg)
    x1 = max(w['x'] + w['w'] for w in seg)
    y1 = max(w['y'] + w['h'] for w in seg)
    pad = 30
    region = [max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad) - max(0, x0 - pad), min(im.height, y1 + pad) - max(0, y0 - pad)]
    if crop_path:
        os.makedirs(os.path.dirname(crop_path), exist_ok=True)
        im.crop((region[0], region[1], region[0] + region[2], region[1] + region[3])).save(crop_path)
    res = []
    for i, t in enumerate(qt):
        qnums = numbers_in(t)
        if not qnums:
            continue
        wi = mp[i]
        for k, (printed, dig) in enumerate(qnums):
            rec = {'stored': printed, 'stored_digits': dig, 'token': t, 'votes': {}, 'aligned': wi is not None}
            if wi is None:
                # QC 12: a number the aligner could not map to one page word is read against the numbers of the whole located region (us-12c:0148: the text layer printed 339, the scan prints 239, and the
                # number stayed 'unaligned' and unchecked): the stored number must stand among them, else a number one digit away is a discrepancy lead
                tail = 0
                for m_ in reversed(mp):
                    if m_ is not None:
                        break
                    tail += 1
                lead = 0
                for m_ in mp:
                    if m_ is not None:
                        break
                    lead += 1
                reg_nums = [dg for w in words[max(0, first - lead - 2):last + 1 + tail + 2] for (_p, dg) in numbers_in(w['text'])]
                if dig in reg_nums:
                    rec['votes']['R'] = dig
                    rec['verdict'] = 'ok'
                else:
                    near = [x for x in reg_nums if len(x) == len(dig) and x != dig and sum(a != b for a, b in zip(x, dig)) <= 1]
                    if near:
                        rec['votes']['R'] = near[0]
                        rec['second'] = near[0]
                        rec['verdict'] = 'discrepancy:medium'
                    else:
                        rec['verdict'] = 'unaligned'
                res.append(rec)
                continue
            wd = words[wi]
            rec['page_word'] = wd['text']
            rec['conf'] = wd['conf']
            rec['bbox'] = [wd['x'], wd['y'], wd['w'], wd['h']]
            wnums = numbers_in(wd['text'])
            if len(wnums) == len(qnums):
                rec['votes']['A'] = wnums[k][1]
            elif len(qnums) == 1 and len(wnums) >= 1:
                rec['votes']['A'] = wnums[0][1]
            pure = re.fullmatch(r'[\d,.\-]+', t.strip('()[];:"\'')) is not None and len(qnums) == 1
            if len(qnums) == 1:
                if pure:
                    r = read_word_crop(im, wd, cache_dir, '0123456789,.')
                    d = digits_of(r)
                    if d:
                        rec['votes']['B'] = d
                r = read_word_crop(im, wd, cache_dir, None)
                rn = numbers_in(r)
                if len(rn) == 1:
                    rec['votes']['C'] = rn[0][1]
            vals = list(rec['votes'].values())
            rec['verdict'] = classify(dig, vals, rec.get('conf', 0))
            if rec['verdict'].startswith('discrepancy'):
                alt = collections.Counter(v for v in vals if v != dig).most_common(1)
                rec['second'] = alt[0][0] if alt else None
            res.append(rec)
    return {'located': True, 'numbers': res, 'region': region, 'score': round(score, 3)}


def classify(stored, votes, conf):
    k = len(votes)
    if k == 0:
        return 'inconclusive'
    m = sum(1 for v in votes if v == stored)
    if m == k:
        return 'ok'
    others = [v for v in votes if v != stored]
    agree = collections.Counter(others).most_common(1)[0][1] if others else 0
    if m == 0:
        if agree >= 2:
            return 'discrepancy:high'
        if conf >= 85 and k >= 1:
            return 'discrepancy:medium'
        return 'discrepancy:low'
    if len(others) >= 2 and agree >= 2 and agree > m:
        return 'discrepancy:medium'
    return 'weak'


# ---------------------------------------------------------------------------------------------------------------------
# the evidence lines
def load_lines(ids=None, group=None, modes=('exact',)):
    out = []
    for f in sorted(glob.glob(os.path.join(EV, '*.jsonl'))):
        base = os.path.basename(f)
        if base.startswith('examples'):
            continue
        with open(f, encoding='utf-8') as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln:
                    continue
                d = json.loads(ln)
                if d.get('type') != 'evidence' or d.get('example'):
                    continue
                if not str(d.get('source_id', '')).startswith('OR27'):
                    continue
                if (d.get('quote_mode') or 'exact') not in modes:
                    continue
                if not re.search(r'\d', d.get('quote', '')):
                    continue
                if ids and d['id'] not in ids:
                    continue
                if group and not d['id'].startswith(group + ':'):
                    continue
                d['_group'] = d['id'].split(':')[0]
                out.append(d)
    return out


_leafmap = {}


def render_page(sid, page, cache_dir):
    import kit_evidence_lib as K
    reg = K.registry()
    rec = reg[sid]
    pdf = os.path.join(ROOT, rec['pdf'])
    if not os.path.exists(pdf):
        return None
    import kit_or27_leafmap as L
    leaf = L.load(rec['part']).leaf_of_page(int(page))
    if leaf is None:
        return None
    d = os.path.join(cache_dir, 'img')
    os.makedirs(d, exist_ok=True)
    pre = os.path.join(d, 'or27p%d-p%04d-d%d' % (rec['part'], int(page), RENDER_DPI))
    if not os.path.exists(pre + '.png'):
        subprocess.run(['pdftoppm', '-f', str(leaf + 1), '-l', str(leaf + 1), '-r', str(RENDER_DPI), '-gray', '-png', '-singlefile', pdf, pre], check=True)
    return pre + '.png'


def value_numbers_text(v):
    return json.dumps(v, sort_keys=True)


def run(lines, cache_dir=WORK, progress=False):
    from PIL import Image
    pages = collections.OrderedDict()
    for d in lines:
        pages.setdefault((d['source_id'], d['printed_page']), []).append(d)
    results = []
    n_pages = len(pages)
    for pi, ((sid, page), ls) in enumerate(pages.items()):
        png = render_page(sid, page, cache_dir)
        if progress:
            print('page %d/%d %s p.%s (%d lines)' % (pi + 1, n_pages, sid, page, len(ls)), file=sys.stderr, flush=True)
        if png is None:
            for d in ls:
                results.append({'id': d['id'], 'group': d['_group'], 'status': 'no_image', 'page': page, 'source_id': sid})
            continue
        im = Image.open(png).convert('L')
        words = page_words(png, os.path.join(cache_dir, 'tsv'))
        wd_cache = os.path.join(cache_dir, 'words')
        os.makedirs(wd_cache, exist_ok=True)
        for d in ls:
            crop = os.path.join(cache_dir, 'crops', d['id'].replace(':', '_') + '.png')
            r = recheck_quote(d['quote'], words, im, wd_cache, crop)
            if not r['located'] and d.get('printed_page_end') and d['printed_page_end'] != page:
                results.append({'id': d['id'], 'group': d['_group'], 'status': 'unlocated_cross_page', 'page': page, 'source_id': sid})
                continue
            results.append({'id': d['id'], 'group': d['_group'], 'unit_id': d.get('unit_id'), 'field': d.get('field'), 'status': 'located' if r['located'] else 'unlocated',
                            'source_id': sid, 'page': page, 'quote': d['quote'], 'value': d.get('value'), 'as_of': d.get('as_of'),
                            'crop': os.path.relpath(crop, ROOT) if r['located'] else None, 'region': r['region'], 'align_score': r['score'], 'numbers': r['numbers']})
    return results


def summarize(results):
    disc = []
    cnt = collections.Counter()
    for r in results:
        cnt[r['status']] += 1
        if r['status'] != 'located':
            continue
        for n in r['numbers']:
            cnt['num_' + n['verdict'].split(':')[0]] += 1
            if n['verdict'].startswith('discrepancy'):
                disc.append({'id': r['id'], 'group': r['group'], 'unit_id': r['unit_id'], 'field': r['field'], 'source_id': r['source_id'], 'page': r['page'],
                             'stored_value': r['value'], 'stored_number': n['stored'], 'second_ocr': n.get('second'), 'votes': n['votes'], 'page_word': n.get('page_word'),
                             'confidence': n['verdict'].split(':')[1], 'conf_engine': n.get('conf'), 'crop': r['crop'], 'quote': r['quote'],
                             'rank_key': rank_key(r, n)})
    disc.sort(key=lambda d: d['rank_key'])
    for i, d in enumerate(disc, 1):
        d['rank'] = i
    return cnt, disc


def rank_key(r, n):
    """Lower = a human reading of the crop settles it sooner: confident readings that agree, a short region, a figure that carries a value (not an ordinal)."""
    conf = {'high': 0, 'medium': 1, 'low': 2}[n['verdict'].split(':')[1]]
    reg_h = r['region'][3] if r.get('region') else 9999
    lines_est = max(1, round(reg_h / 90))
    consequential = 0 if r.get('field') in ('strength', 'casualties', 'guns', 'horses', 'ammunition') else 1
    return (conf, consequential, min(lines_est, 9), len(n['stored_digits']) == 1, r['id'])


def load_dispositions():
    if os.path.exists(DISP):
        with open(DISP, encoding='utf-8') as f:
            return json.load(f)
    return {}


def disp_for(disp, d):
    """Disposition of a discrepancy: keyed "<id>#<stored number>" (a line with two wrong figures) or "<id>"."""
    return disp.get('%s#%s' % (d['id'], d['stored_number'])) or disp.get(d['id'])


def check(disc, disp):
    bad = []
    for d in disc:
        e = disp_for(disp, d)
        if d['confidence'] in ('high', 'medium') and not e:
            bad.append((d['id'], 'no disposition'))
        elif e and e.get('verdict') == 'CONFIRMED-MISREAD' and str(e.get('stored')) == str(d['stored_number']):
            bad.append((d['id'], 'confirmed misread still stored: %s should be %s' % (d['stored_number'], e.get('correct'))))
    return bad


def write_reports(results, cnt, disc, disp, date):
    os.makedirs(WS, exist_ok=True)
    js = {'tool': 'tools/bt/kit_digit_recheck.py', 'tool_version': TOOL_VERSION, 'date': date, 'lines_checked': sum(1 for r in results),
          'counts': dict(cnt), 'discrepancies': disc, 'dispositions': disp,
          'unlocated': [{'id': r['id'], 'page': r['page'], 'source_id': r['source_id']} for r in results if r['status'] != 'located']}
    with open(os.path.join(WS, 'DIGIT-RECHECK-%s.json' % date), 'w', encoding='utf-8') as f:
        json.dump(js, f, indent=1, ensure_ascii=False)
        f.write('\n')
    md = ['# Digit recheck of OR27 text-layer quotes (%s)' % date, '',
          'Tool `tools/bt/kit_digit_recheck.py` (read-only on kit/evidence). Lines checked: %d (located on the scan: %d; unlocated or no image: %d). Numbers compared: %d (ok %d, weak %d, inconclusive %d, unaligned %d). Discrepancies: %d.' % (
              len(results), cnt['located'], len(results) - cnt['located'], sum(v for k, v in cnt.items() if k.startswith('num_')), cnt['num_ok'], cnt['num_weak'], cnt['num_inconclusive'], cnt['num_unaligned'], len(disc)), '',
          'A discrepancy is a lead, not a ruling: the second reading is tesseract on the scan. Verdicts below were set by reading the crop (Read tool). Rank orders by how readily a human reading of the crop settles it.', '',
          '| rank | line id | group | field | stored number | second OCR | votes | conf | page | verdict | crop |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for d in disc:
        e = disp_for(disp, d) or {}
        md.append('| %d | %s | %s | %s | %s | %s | %s | %s | %s %s | %s | %s |' % (d['rank'], d['id'], d['group'], d['field'], d['stored_number'], d['second_ocr'], ' '.join('%s=%s' % kv for kv in sorted(d['votes'].items())), d['confidence'], d['source_id'], d['page'], (e.get('verdict', '') + (' (correct ' + str(e.get('correct')) + ')' if e.get('correct') else '')), d['crop']))
    with open(os.path.join(WS, 'DIGIT-RECHECK-%s.md' % date), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md) + '\n')


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--ids')
    ap.add_argument('--group')
    ap.add_argument('--limit', type=int)
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--date', default='2026-12-05')
    ap.add_argument('--progress', action='store_true')
    ap.add_argument('--modes', default='exact', help='comma list of quote modes to read: exact (default), ocr_corrected, image_row')
    a = ap.parse_args(argv)
    lines = load_lines(set(a.ids.split(',')) if a.ids else None, a.group, tuple(a.modes.split(',')))
    if a.limit:
        lines = lines[:a.limit]
    results = run(lines, progress=a.progress)
    cnt, disc = summarize(results)
    disp = load_dispositions()
    if a.write:
        write_reports(results, cnt, disc, disp, a.date)
    if a.json:
        print(json.dumps({'lines_checked': len(results), 'counts': dict(cnt), 'discrepancies': disc}, indent=1, ensure_ascii=False))
    else:
        print('lines checked %d, located %d, numbers ok %d weak %d inconclusive %d unaligned %d, discrepancies %d' % (len(results), cnt['located'], cnt['num_ok'], cnt['num_weak'], cnt['num_inconclusive'], cnt['num_unaligned'], len(disc)))
    if a.check:
        bad = check(disc, disp)
        for b in bad:
            print('CHECK', *b, file=sys.stderr)
        return 1 if bad else 0
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
