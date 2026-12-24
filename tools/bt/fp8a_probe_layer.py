"""FP8 lane A probe: a quote that keeps a damaged word of the text layer while the note is silent ('diiring' for during, 'ofl&cer', 'wbo', 'Tery': the family of us-art-reserve-horse:0140).

The dictionary probes (fp6_probe_g1) see a token that is no word; they do not see the layer's own errors that are frequent in the held texts or that are words ('hear' for near, 'TOE' for THE) and they do not see
a stray letter ('[Frederick M. j Hallock'). This probe reads the SCAN a second time with a second engine and aligns the quote with it:

  1. pages     the OR27 leaves (pdf page = leaf + 1, docs/battle-theatre/kit/evidence/or27_leaf_pages.json) that carry the quote of an evidence line of the groups given; `--ocr` runs tesseract (300 dpi,
               one thread, psm 3) on each page once and keeps the text under tmp/fp8a-tess/ (content: p<part>_<pdf page>.txt; a page that is there is not read again)
  2. align     the tokens of the quote (alphanumerics, lower case) are aligned with the page's tokens (difflib); a replacement or an insertion of at most three tokens is a candidate unless a text of the
               line names the quote's token
  3. report    candidates only: the quote token the layer printed, what tesseract read, the kind (nonword: the quote token is no word of the list and tesseract's is; swap: both are words; extra: a short token
               that the page lacks). Every candidate is read on a 300 dpi crop before a line is changed; most are tesseract's own errors (tables, small type, two columns)

    python3 -I tools/bt/fp8a_probe_layer.py GROUP [GROUP ...] [--ocr] [--json OUT]

needs `pdftoppm`, `tesseract` and a word list (FP8A_DICT, default tmp/fp6_dict.txt: tesseract's eng.lstm-word-dawg via dawg2wordlist)."""
import bisect, difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

PDFS = {'1': 'tmp/kit-plan/or27-pdf/cu31924077699761.pdf', '2': 'tmp/kit-plan/or27-pdf/cu31924077728255.pdf', '3': 'tmp/kit-plan/or27-pdf/cu31924077700262.pdf'}
TESS = os.path.join(K.ROOT, 'tmp', 'fp8a-tess')
TABLE_BASES = ('casualty_return', 'organization_table', 'strength_return')


def leaf_index():
    d = json.load(open(os.path.join(K.EV, 'or27_leaf_pages.json'), encoding='utf-8'))
    idx = {}
    for part in '123':
        L = d['parts'][part]['leaves']
        idx[part] = ([x[1] for x in L], [x[0] for x in L])
    return idx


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


def lines_of(groups):
    idx = leaf_index()
    for g in groups:
        with open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8') as f:
            for l in f:
                if not l.strip():
                    continue
                o = json.loads(l)
                if o.get('type') != 'evidence' or not o.get('quote') or o.get('source_id') not in ('OR27-1', 'OR27-2', 'OR27-3'):
                    continue
                if o.get('quote_mode') == 'image_row' or o.get('basis') in TABLE_BASES:
                    continue
                part = o['source_id'][-1]
                offs, leaves = idx[part]
                a = leaves[bisect.bisect_right(offs, o['offset']) - 1]
                b = leaves[bisect.bisect_right(offs, o['offset'] + len(o['quote'])) - 1]
                yield g, o, part, a + 1, b + 1


def texts(o):
    out = [o.get('note') or '']
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    out += [v[k] for k in ('note', 'detail', 'statement', 'scope', 'place') if isinstance(v.get(k), str)]
    for k, t in o.items():
        if k.startswith('waive'):
            out.append(t if isinstance(t, str) else json.dumps(t))
    return ' '.join(out).lower()


def ocr_page(part, pg):
    out = os.path.join(TESS, 'p%s_%d' % (part, pg))
    if os.path.exists(out + '.txt') and os.path.getsize(out + '.txt'):
        return
    os.makedirs(TESS, exist_ok=True)
    subprocess.run(['pdftoppm', '-r', '300', '-gray', '-f', str(pg), '-l', str(pg), '-png', '-singlefile', os.path.join(K.ROOT, PDFS[part]), out + '.img'], check=True)
    subprocess.run(['tesseract', out + '.img.png', out, '-l', 'eng', '--psm', '3'], check=True, capture_output=True, env=dict(os.environ, OMP_THREAD_LIMIT='1'))
    os.remove(out + '.img.png')


def probe(groups, do_ocr=False):
    words = set(x.strip().lower() for x in open(os.environ.get('FP8A_DICT', os.path.join(K.ROOT, 'tmp', 'fp6_dict.txt')), errors='replace'))
    res = []
    todo = list(lines_of(groups))
    if do_ocr:
        for pg in sorted({(p, n) for _g, _o, p, a, b in todo for n in range(a, b + 1)}):
            ocr_page(*pg)
    for g, o, part, a, b in todo:
        tt = []
        for pg in range(a, b + 1):
            p = os.path.join(TESS, 'p%s_%d.txt' % (part, pg))
            if not os.path.exists(p):
                break
            tt += tok(open(p, encoding='utf-8', errors='replace').read())
        else:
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
                    res.append((o['id'], 'nonword', A, B))
                elif tag == 'replace' and bw in words and aw in words and bw != aw and len(A.split()) == len(B.split()) == 1 and abs(len(bw) - len(aw)) <= 1:
                    res.append((o['id'], 'swap', A, B))
                elif tag == 'insert' and len(B) <= 2 and not B.isdigit():
                    res.append((o['id'], 'extra', A, B))
    return res


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = None
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != out]
    h = probe(args, '--ocr' in sys.argv)
    for r in h:
        print(*r, sep=' | ')
    print(len(h), 'candidates')
    if out:
        json.dump(h, open(out, 'w'), indent=1, ensure_ascii=False)
