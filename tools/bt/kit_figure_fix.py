"""QC-25 lane D (DEC-QC25A-FIGURETOKENS): the correction of an evidence line whose quote holds a figure that the scan prints otherwise, per DEC-OCR-DIGIT.

A line whose quote holds, at its place in the Official Records text layer, a figure that qc25/FIGURETOKENS.json marks misread-by-text-layer carries, after the correction,

    quote_mode ocr_corrected, image {"pdf_page", "dpi": 300}, image_read {...} (the page at 300 dpi, the volume and its hash, the crop of the quote's lines, the text layer's own words, the printed reading, the changes),
    a 300 dpi crop under GOVERNANCE/horde/ws-kit/digit-reads/<line id with ':' as '-'>.png, and an entry in digit-scan-record.json (verdict corrected, hash of the quote, crop, changes).

    python -I tools/bt/kit_figure_fix.py draft <line id> <offset>=<printed figure> [<offset>=<printed figure> ...]     print the corrected line fields (no file is written); with no figure the quote is taken as it stands
    from kit_figure_fix import correct_line     correct_line(o, {offset: printed figure}, outdir) -> (patched line, scan record entry, crop path)
The printed figure replaces the digits of the layer's token at that offset (the letters and the punctuation of the token stand: '3d' and '2' give '2d'; '3,500' and '2,500' give '2,500').
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_digitread as DR
import kit_evidence_qc12 as Q12
import kit_ocr_daytoken as DT
import kit_ocr_figuretoken as FT

ROOT = K.ROOT
READ_DIR = DR.READ_DIR
_DIG = re.compile(r'\d[\d,.\-]*\d|\d')


def put_reading(token, sig):
    """the token with the first run of digits (and the separators between them) replaced by the printed figure; a reading that starts with '=' is the whole printed token ('=2d' for the layer's '2(1')"""
    if sig.startswith('='):
        return sig[1:]
    return _DIG.sub(sig, token, count=1)


def pdf_sha(part):
    p = DT.pdf_of(part)
    return K.sha256_file(p), os.path.relpath(p, ROOT).replace('\\', '/')


def correct_line(o, readings, outdir, layer_span=None):
    """readings: {offset of the layer token: printed figure}. -> (new line object, scan record entry, crop file path written under outdir, error or None)"""
    sid = o['source_id']
    part = sid[5]
    src = K.get_source(sid)
    raw = src.raw
    if layer_span is None:
        sp = FT.jload(os.path.join(FT.WORK, 'spans.json'))
        regs = [r for r in sp[o['id']]['regions'] if r['kind'] == 'quote']
        if not regs:
            return None, None, None, 'the quote of %s is not located in the text layer' % o['id']
        layer_span = (regs[0]['start'], regs[0]['end'])
    s, e = layer_span
    ocr = ' '.join(raw[s:e].split())
    old_quote = o['quote']
    if readings is None:
        new_quote = old_quote                    # the quote already prints the page's figures (a plain ocr_corrected line): the reading is recorded with image_read
    else:
        # the new quote: the old quote with the layer tokens replaced (positions by the order of the figure tokens of the layer span)
        ltoks = FT.find_figures(raw[s:e])
        qtoks = FT.find_figures(old_quote)
        if len(qtoks) != len(ltoks):
            return None, None, None, 'the quote has %d figure tokens, the layer span %d: cannot pair them' % (len(qtoks), len(ltoks))
        chars = list(old_quote)
        for (ts, te, shown, sig), (qs, qe, qshown, qsig) in sorted(zip(ltoks, qtoks), key=lambda x: -x[1][0]):
            if s + ts in readings:
                new = put_reading(qshown, readings[s + ts])
                chars[qs:qe] = list(new)
        new_quote = ''.join(chars)
    if (o.get('quote_mode') or 'exact') == 'exact' and not isinstance(o.get('image_read'), dict):
        ocr = ' '.join(old_quote.split())              # an exact quote is the text layer's words (a line-end hyphen that the matcher ignores stays as the quote has it)
    while ocr and ocr[-1] in ',.;:' and not new_quote.rstrip().endswith(ocr[-1]):         # the layer span runs on to the mark after the quote's last word
        ocr = ocr[:-1].rstrip()
    if not [h for h in src.locate(ocr) if h['start'] == o['offset']]:
        return None, None, None, 'the text layer\'s words of the quote are not found exactly at the offset of the line (a line-end hyphen or a damaged space of the layer)'
    diff = DR.token_diff(ocr, new_quote)
    changes = [{'ocr': a, 'printed': b} for a, b, t in diff]
    if not changes or any(t != 'replace' for _a, _b, t in diff):
        return None, None, None, 'the difference of the layer reading and the new quote is not a set of replaced tokens: %r' % (diff,)
    pool = DR.name_pool(o)
    for c in changes:
        if DR.change_ok(c['ocr'], c['printed']):
            continue
        if DR.change_name_ok(c['ocr'], c['printed'], pool):          # a letter that the layer prints as a digit ('S. 0. Bull' for 'S. O. Bull'): a name token that the line itself states
            c['kind'] = 'name'
            continue
        return None, None, None, 'the change %r is not a digit change that DEC-OCR-DIGIT takes' % (c,)
    leaf = DT.leaf_texts(part)
    li = None
    for lf, (lo, txt, pr) in leaf.items():
        if lo <= s < lo + len(txt):
            li = lf
            if e > lo + len(txt) + 1:
                return None, None, None, 'the quote runs over a page: cut it or read it page by page'
            break
    lo, txt, printed_page = leaf[li]
    ws0 = txt.rfind('\n', 0, s - lo) + 1
    we0 = txt.find('\n', e - lo)
    we0 = len(txt) if we0 < 0 else we0
    cd = DT.jload(DT.cache_path(part, li))
    box = FT.crop_box(part, li, ws0, we0, cd, leaf)
    if not box:
        return None, None, None, 'the lines of the quote could not be placed on the page'
    pdf = DT.pdf_of(part)
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        base = os.path.join(td, 'p')
        subprocess.run(['pdftoppm', '-f', str(li + 1), '-l', str(li + 1), '-r', '300', '-gray', '-png', '-singlefile', pdf, base], check=True)
        im = Image.open(base + '.png')
        im.load()
    W, H = im.size
    x0, y0, x1, y1 = max(0, box[0] - 12), max(0, box[1] - 12), min(W, box[2] + 12), min(H, box[3] + 12)
    crop = im.crop((x0, y0, x1, y1)).convert('L')
    fname = o['id'].replace(':', '-') + '.png'
    os.makedirs(outdir, exist_ok=True)
    cpath = os.path.join(outdir, fname)
    crop.save(cpath)
    csha = K.sha256_file(cpath)
    psha, prel = pdf_sha(part)
    rel_crop = READ_DIR.replace('\\', '/') + '/' + fname
    ir = {'pdf_page': li + 1, 'dpi': 300, 'pdf': prel, 'pdf_sha256': psha, 'crop': {'file': rel_crop, 'sha256': csha, 'box': [x0, y0, x1, y1]}, 'ocr_reading': ocr, 'printed_reading': new_quote, 'changes': changes}
    new = dict(o)
    new['quote'] = new_quote
    new['quote_mode'] = 'ocr_corrected'
    new['image'] = {'pdf_page': li + 1, 'dpi': 300}
    new['image_read'] = ir
    rec = {'sha': Q12.quote_sha(new_quote), 'page': printed_page if isinstance(printed_page, int) else o.get('printed_page'), 'source_id': sid, 'pdf_page': li + 1, 'dpi': 300, 'reading': 'visual+tesseract', 'verdict': 'corrected',
           'numbers': re.findall(r'\d[\d,]*', new_quote), 'corrections': changes, 'crop_sha256': csha, 'crop_file': rel_crop,
           'method': 'read by eye on a 300 dpi render of the scanned page (pdf page %d of %s; crop kept in digit-reads) and by a second engine (tesseract 5.3.4): %s; DEC-OCR-DIGIT, DEC-QC25A-FIGURETOKENS'
                     % (li + 1, os.path.basename(prel), '; '.join("the page prints '%s' where the text layer prints '%s'" % (c['printed'], c['ocr']) for c in changes))}
    return new, rec, cpath, None


def main(argv):
    if len(argv) < 2 or argv[0] != 'draft':
        print(__doc__)
        return 2
    lid = argv[1]
    readings = {int(a.split('=')[0]): a.split('=')[1] for a in argv[2:]} or None
    for g, f in FT.group_files():
        if lid.split(':')[0] == g:
            for ln in open(f, encoding='utf-8'):
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('id') == lid:
                        td = tempfile.mkdtemp(prefix='figfix-')
                        new, rec, cpath, err = correct_line(o, readings, td)
                        if err:
                            print('ERROR', err)
                            return 1
                        print(json.dumps({k: new[k] for k in ('quote', 'quote_mode', 'image', 'image_read')}, indent=1, ensure_ascii=False))
                        print(json.dumps(rec, indent=1, ensure_ascii=False))
                        print('crop', cpath)
                        return 0
    print('line not found')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
