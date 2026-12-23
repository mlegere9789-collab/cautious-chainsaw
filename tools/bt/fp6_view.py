"""FP6 probe lane: reading aid. Renders the scan page of an evidence line at 300 dpi and crops the line(s) around a token, using the word boxes of the PDF's own text layer (pdftotext -bbox).
    python -I tools/bt/fp6_view.py OUTDIR ID[:TOKEN] [ID[:TOKEN] ...]      one PNG per id (OUTDIR/ID-TOKEN.png)
    python -I tools/bt/fp6_view.py --sheet OUT.png OUTDIR ID[:TOKEN] ...    crops stacked into one labelled sheet
A reading aid only: the stored crops of image_read lines are made by kit_evidence_digitread."""
import json, os, re, subprocess, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fp5_probe_common as C
import kit_evidence_lib as K

INV = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'qc25', 'HELD-INVENTORY.json')
_PAGES = {}


def inventory():
    with open(INV, encoding='utf-8') as f:
        return json.load(f)['sources']


def pdf_of(o):
    sid = o.get('source_id')
    rec = K.registry().get(sid)
    if rec and rec.get('pdf') and os.path.exists(os.path.join(K.ROOT, rec['pdf'])):
        return os.path.join(K.ROOT, rec['pdf'])
    inv = inventory().get(sid)
    if inv and inv.get('pdf') and os.path.exists(os.path.join(K.ROOT, inv['pdf'])):
        return os.path.join(K.ROOT, inv['pdf'])
    return None


def pdf_page(o, pdf):
    """PDF page number of the line"""
    im = o.get('image')
    if isinstance(im, dict) and isinstance(im.get('pdf_page'), int):
        return im['pdf_page']
    src = K.get_source(o['source_id'], C.declared())
    if src.kind == 'or27' and src.leafmap and isinstance(o.get('offset'), int):
        r = src.leafmap.at(o['offset'])
        if r:
            return r['leaf'] + 1
    return None


def words(pdf, page):
    key = (pdf, page)
    if key not in _PAGES:
        out = subprocess.run(['pdftotext', '-bbox', '-f', str(page), '-l', str(page), pdf, '-'], capture_output=True, text=True).stdout
        ws = [(html.unescape(m.group(5)), float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)))
              for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', out)]
        pg = re.search(r'<page width="([\d.]+)" height="([\d.]+)"', out)
        _PAGES[key] = (ws, float(pg.group(1)), float(pg.group(2)))
    return _PAGES[key]


def render(pdf, page, outdir, dpi=300):
    pre = os.path.join(outdir, 'pg-%s-%d-%d' % (re.sub(r'\W', '', os.path.basename(pdf))[:24], page, dpi))
    if not os.path.exists(pre + '.png'):
        subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi), '-png', '-singlefile', pdf, pre], check=True)
    return pre + '.png'


def crop(o, token, outdir, dpi=300, pad_lines=1.2, whole_width=True, label=None):
    """crop around the first occurrence of `token` (word of the PDF text layer containing it; case-insensitive) or, with no token, around the first word of the quote. Returns (path, note)"""
    from PIL import Image
    pdf = pdf_of(o)
    if not pdf:
        return None, 'no scan held'
    page = pdf_page(o, pdf)
    if page is None:
        return None, 'page not located'
    ws, W, H = words(pdf, page)
    key = (token or (o.get('quote') or '').split()[0]).lower()
    hit = [w for w in ws if key in w[0].lower()] or [w for w in ws if re.sub(r'\W', '', key)[:5] and re.sub(r'\W', '', key)[:5] in re.sub(r'\W', '', w[0].lower())]
    if not hit:
        img = Image.open(render(pdf, page, outdir, dpi))
        return None, 'token %r not among the page words (page %d)' % (key, page)
    # nearest to the offset's reading is not known: take the first; for repeated tokens the caller passes a longer token
    w = hit[0]
    h = max(w[4] - w[2] if False else (w[4] - w[2]), 8.0)
    img = Image.open(render(pdf, page, outdir, dpi))
    s = dpi / 72.0
    h = w[4] - w[2]
    y0 = max(0, (w[2] - pad_lines * h) * s)
    y1 = min(img.height, (w[4] + pad_lines * h) * s)
    if whole_width:
        x0, x1 = 0, img.width
    else:
        x0, x1 = max(0, (w[1] - 250) * s), min(img.width, (w[3] + 450) * s)
    c = img.crop((int(x0), int(y0), int(x1), int(y1)))
    name = '%s-%s.png' % (o['id'].replace(':', '_'), re.sub(r'\W', '', key)[:12])
    p = os.path.join(outdir, name)
    c.save(p)
    return p, 'pdf page %d, box %s' % (page, [int(x0), int(y0), int(x1), int(y1)])


def sheet(paths_labels, out, width=1500):
    from PIL import Image, ImageDraw
    ims = []
    for p, lab in paths_labels:
        im = Image.open(p).convert('L')
        if im.width > width:
            im = im.resize((width, int(im.height * width / im.width)))
        ims.append((im, lab))
    H = sum(i.height + 26 for i, _ in ims)
    sh = Image.new('L', (width, H), 255)
    d = ImageDraw.Draw(sh)
    y = 0
    for im, lab in ims:
        d.text((4, y + 4), lab, fill=0)
        sh.paste(im, (0, y + 22))
        y += im.height + 26
    sh.save(out)


if __name__ == '__main__':
    args = sys.argv[1:]
    sheet_out = None
    if args and args[0] == '--sheet':
        sheet_out, args = args[1], args[2:]
    outdir, specs = args[0], args[1:]
    os.makedirs(outdir, exist_ok=True)
    L = {o['id']: o for g, n, o in C.lines(None)}
    got = []
    for sp in specs:
        i, _, tok = sp.partition(':')
        i = sp if re.match(r'^[\w-]+:\d+', sp) is None else None
        m = re.match(r'^([\w-]+:\d{4})(?::(.*))?$', sp)
        lid, tok = m.group(1), m.group(2)
        p, note = crop(L[lid], tok, outdir)
        print(lid, tok, p, note)
        if p:
            got.append((p, '%s  %s  q=%s' % (lid, tok, (L[lid].get('quote') or '')[:90])))
    if sheet_out and got:
        sheet(got, sheet_out)
        print('sheet', sheet_out)
