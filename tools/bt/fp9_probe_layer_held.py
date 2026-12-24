"""FP9 fix lane probe: a quote that keeps a word of the text layer that differs from the page while the note is silent, for the lines whose source is a held volume that is not a volume of the Official Records.

The FP8 probe (fp8a_probe_layer.py) read the pages of OR27 with a second engine; the other held volumes (the state books, the regimental histories, Fox, the Southern Historical Society Papers, the
Confederate Military History ...) were read only by dictionary probes, which see a token that is no word and miss the layer's own errors that are words (FP9: 'nurse' for 'curse' in us-5c:0287,
'oi' for of). This probe reads the SCAN a second time with a second engine and aligns the quote with it:

  1. locate    each evidence line whose source has a held PDF (qc25/HELD-INVENTORY.json 'sources', not OR27) is found in the PDF's own page texts (pdftotext of the whole volume, once) by the
               alphanumerics of its first and last words; a line that is not found, a table row (an image_row quote or a table basis) and a corrected quote (ocr_corrected) are skipped
  2. read      `--ocr` runs tesseract (300 dpi, one thread, psm 3) once on each page and keeps the text under tmp/fp9-tess/ (a page that is there is not read again); `--worker I/N` takes the
               pages of the volumes I mod N
  3. align     the tokens of the quote are aligned with the page's tokens (difflib); a replacement or an insertion of at most three tokens is a candidate unless a text of the line names the quote's token

    python3 -I tools/bt/fp9_probe_layer_held.py plan [--json OUT]            the pages to read
    python3 -I tools/bt/fp9_probe_layer_held.py ocr [--worker I/N] [--plan PLAN.json]   read the pages (the plan json written by `plan --json`; fp9/fix/PROBE-PLAN.json)
    python3 -I tools/bt/fp9_probe_layer_held.py report [--plan PLAN.json] [--json OUT]   the candidates: line id, kind (nonword, swap, extra), the quote's word, the engine's

Every candidate is read on a 300 dpi crop before a line is changed; most are the engine's own errors (small type, two columns, damaged print). Needs pdftotext, pdftoppm, tesseract and a word list
(FP9_DICT, default tmp/fp6_dict.txt)."""
import difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

INV = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc25', 'HELD-INVENTORY.json')
TESS = os.path.join(K.ROOT, 'tmp', 'fp9-tess')
TABLE_BASES = ('casualty_return', 'organization_table', 'strength_return', 'corrected_return', 'abstract_return', 'ordnance_return', 'return')
OR27 = ('OR27-1', 'OR27-2', 'OR27-3')
_PAGES = {}


def alnum(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def tok(s):
    s = s.replace('\u2014', ' ').replace('\u2013', ' ').replace('-\n', '').replace('\u2019', "'")
    out = []
    for w in re.split(r'\s+', s):
        w = re.sub(r"^[^\w]+|[^\w]+$", '', w)
        w = re.sub(r"'s$", '', w)
        if w:
            out.append(w)
    return out


def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())


def pages_of(pdf):
    """[normalised alphanumerics of each page] of a PDF, from its own text layer"""
    if pdf not in _PAGES:
        r = subprocess.run(['pdftotext', '-layout', os.path.join(K.ROOT, pdf), '-'], capture_output=True, text=True, errors='replace')
        _PAGES[pdf] = [alnum(p) for p in r.stdout.split('\f')]
    return _PAGES[pdf]


def locate(pdf, quote):
    pg = pages_of(pdf)
    a = alnum(quote)
    if len(a) < 30:
        return None
    head, tail = a[:28], a[-28:]
    for i, p in enumerate(pg):
        if head in p:
            if tail in p:
                return (i + 1, i + 1)
            for j in range(i + 1, min(i + 3, len(pg))):
                if tail in pg[j]:
                    return (i + 1, j + 1)
            return (i + 1, i + 1)
    return None


def texts(o):
    out = [o.get('note') or '']
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    out += [v[k] for k in ('note', 'detail', 'statement', 'scope', 'place') if isinstance(v.get(k), str)]
    for k, t in o.items():
        if k.startswith('waive'):
            out.append(t if isinstance(t, str) else json.dumps(t))
    return ' '.join(out).lower()


def held_sources():
    inv = json.load(open(INV, encoding='utf-8'))
    return {sid: v for sid, v in inv['sources'].items() if sid not in OR27}


def plan():
    """[(group, line, pdf, first page, last page)] and the lines that were not found"""
    src = held_sources()
    # sources declared by a group: the inventory keys them by the source id of the line (group-local ids such as 'us-5c:0219' or global ids such as 'NY-GB-1900-v2')
    out, missing = [], []
    by_pdf = {}
    rows = []
    for fn in sorted(os.listdir(K.EV)):
        if not fn.endswith('.jsonl') or fn.startswith('examples'):
            continue
        with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
            for l in f:
                if not l.strip():
                    continue
                o = json.loads(l)
                if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str) or o.get('source_id') not in src:
                    continue
                if o.get('quote_mode') in ('image_row', 'ocr_corrected') or o.get('basis') in TABLE_BASES:
                    continue
                rows.append((fn[:-6], o))
    for g, o in rows:
        pdf = src[o['source_id']]['pdf']
        loc = locate(pdf, o['quote'])
        if loc is None:
            missing.append(o['id'])
        else:
            out.append((g, o['id'], pdf, loc[0], loc[1]))
    return out, missing


def ocr_page(pdf, pg):
    aid = os.path.splitext(os.path.basename(pdf))[0]
    out = os.path.join(TESS, '%s_%d' % (aid, pg))
    if os.path.exists(out + '.txt') and os.path.getsize(out + '.txt'):
        return
    os.makedirs(TESS, exist_ok=True)
    subprocess.run(['pdftoppm', '-r', '300', '-gray', '-f', str(pg), '-l', str(pg), '-png', '-singlefile', os.path.join(K.ROOT, pdf), out + '.img'], check=True)
    subprocess.run(['tesseract', out + '.img.png', out, '-l', 'eng', '--psm', '3'], check=True, capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT='1'))
    os.remove(out + '.img.png')


def load_plan():
    if '--plan' in sys.argv:
        d = json.load(open(sys.argv[sys.argv.index('--plan') + 1], encoding='utf-8'))
        return [tuple(x) for x in d['lines']], d['missing']
    return plan()


def report():
    words = set(x.strip().lower() for x in open(os.environ.get('FP9_DICT', os.path.join(K.ROOT, 'tmp', 'fp6_dict.txt')), errors='replace'))
    pl, _missing = load_plan()
    lines = {}
    for fn in sorted(os.listdir(K.EV)):
        if fn.endswith('.jsonl') and not fn.startswith('examples'):
            with open(os.path.join(K.EV, fn), encoding='utf-8') as f:
                for l in f:
                    if l.strip():
                        o = json.loads(l)
                        lines[o['id']] = o
    res = []
    for g, lid, pdf, a, b in pl:
        o = lines[lid]
        aid = os.path.splitext(os.path.basename(pdf))[0]
        tt = []
        for pg in range(a, b + 1):
            p = os.path.join(TESS, '%s_%d.txt' % (aid, pg))
            if not os.path.exists(p):
                tt = None
                break
            tt += tok(open(p, encoding='utf-8', errors='replace').read())
        if tt is None:
            continue
        q = tok(o['quote'])
        if len(q) < 4:
            continue
        qn, tn = [norm(w) for w in q], [norm(w) for w in tt]
        blocks = [bl for bl in difflib.SequenceMatcher(None, tn, qn, autojunk=False).get_matching_blocks() if bl.size >= 3]
        if not blocks:
            continue
        lo, hi = min(bl.a for bl in blocks), max(bl.a + bl.size for bl in blocks)
        win = tn[max(0, lo - 3):hi + 3]
        sm = difflib.SequenceMatcher(None, win, qn, autojunk=False)
        if sm.ratio() < 0.6:
            continue
        named = texts(o)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal' or (i2 - i1) > 3 or (j2 - j1) > 3 or any(w and w in named for w in qn[j1:j2] if len(w) >= 2):
                continue
            A, B = ' '.join(win[i1:i2]), ' '.join(q[j1:j2])
            aw, bw = re.sub(r"[^A-Za-z']", '', A).lower(), re.sub(r"[^A-Za-z']", '', B).lower()
            if tag == 'replace' and bw and aw and bw not in words and aw in words and len(A.split()) == 1:
                res.append((lid, 'nonword', A, B, os.path.basename(pdf), a))
            elif tag == 'replace' and bw in words and aw in words and bw != aw and len(A.split()) == len(B.split()) == 1 and abs(len(bw) - len(aw)) <= 1:
                res.append((lid, 'swap', A, B, os.path.basename(pdf), a))
            elif tag == 'insert' and len(B) <= 2 and not B.isdigit():
                res.append((lid, 'extra', A, B, os.path.basename(pdf), a))
    return res


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    if cmd == 'plan':
        pl, missing = plan()
        pages = sorted({(p, n) for _g, _l, p, a, b in pl for n in range(a, b + 1)})
        print(len(pl), 'lines located;', len(missing), 'not found;', len(pages), 'pages;', len({p for p, _n in pages}), 'volumes')
        if out:
            json.dump({'lines': pl, 'missing': missing, 'pages': pages}, open(out, 'w'), indent=0)
    elif cmd == 'ocr':
        i, n = 0, 1
        if '--worker' in sys.argv:
            i, n = [int(x) for x in sys.argv[sys.argv.index('--worker') + 1].split('/')]
        pl, _m = load_plan()
        vols = sorted({p for _g, _l, p, a, b in pl})
        mine = {v for k, v in enumerate(vols) if k % n == i}
        pages = sorted({(p, x) for _g, _l, p, a, b in pl if p in mine for x in range(a, b + 1)})
        for k, (p, x) in enumerate(pages):
            ocr_page(p, x)
            if k % 25 == 0:
                print(i, k, len(pages), flush=True)
    elif cmd == 'report':
        h = report()
        for r in h:
            print(*r, sep=' | ')
        print(len(h), 'candidates')
        if out:
            json.dump(h, open(out, 'w'), indent=1, ensure_ascii=False)
    else:
        print(__doc__)
