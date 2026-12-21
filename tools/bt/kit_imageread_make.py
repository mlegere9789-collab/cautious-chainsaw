"""Make the image_read block and the scan-record entry of one line (DEC-OCR-DIGIT, DEC-OCR-NAME).

Renders a page of a held volume at the stated dpi (pdftoppm, grey), cuts the crop that was read, keeps it under GOVERNANCE/horde/ws-kit/digit-reads/ and prints (or applies) the two pieces a line needs:

    python3 -I tools/bt/kit_imageread_make.py SPEC.json [--apply]

SPEC.json: {"id": "cs-mclaws:0172", "pdf": "tmp/kit-plan/or27-pdf/cu31924077728255.pdf", "pdf_page": 289, "dpi": 300, "box": [x0, y0, x1, y1],
            "ocr_reading": "<the text layer's words, copied exactly>", "printed_reading": "<what the page prints: the quote>", "page": 283, "source_id": "OR27-2",
            "reading": "visual+tesseract", "method": "<how it was read>", "kinds": {"<ocr tokens of a change>": "name"|"numberword"|"digit"}}   (kinds optional: a change that is not a digit token is kind name)
Without --apply the block is printed. With --apply the crop is written and the entry is added to digit-scan-record.json (atomic replace, the file hash re-read before it); the line itself is written
into the group file by the caller (the block under "image_read" of the output)."""
import hashlib, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_digitread as DR
import kit_evidence_qc12 as Q12


def render(pdf, page, dpi):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        pre = os.path.join(td, 'p')
        subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi), '-gray', '-png', '-singlefile', pdf, pre], check=True)
        im = Image.open(pre + '.png')
        im.load()
        return im


def build(spec, write):
    lid = spec['id']
    pdf = os.path.join(K.ROOT, spec['pdf'])
    dpi = spec.get('dpi', 300)
    pg = render(pdf, spec['pdf_page'], dpi)
    box = spec['box']
    if not (0 <= box[0] < box[2] <= pg.width and 0 <= box[1] < box[3] <= pg.height):
        raise SystemExit('the box %s is outside the page (%d x %d)' % (box, pg.width, pg.height))
    crop = pg.crop(tuple(box)).convert('L')
    rel = os.path.join(DR.READ_DIR, lid.replace(':', '-') + '.png').replace('\\', '/')
    full = os.path.join(K.ROOT, rel)
    if write:
        os.makedirs(os.path.dirname(full), exist_ok=True)
        crop.save(full, optimize=True)
        sha = K.sha256_file(full)
    else:
        import io
        b = io.BytesIO()
        crop.save(b, format='PNG', optimize=True)
        sha = hashlib.sha256(b.getvalue()).hexdigest()
    kinds = spec.get('kinds', {})
    changes = []
    for a, b, tag in DR.token_diff(spec['ocr_reading'], spec['printed_reading']):
        if tag != 'replace':
            raise SystemExit('a %s of tokens (%r -> %r) cannot be an image_read change' % (tag, a, b))
        c = {'ocr': a, 'printed': b}
        k = kinds.get(a) or ('digit' if DR.change_ok(a, b) else 'name')
        if k != 'digit':
            c['kind'] = k
        changes.append(c)
    ir = {'pdf_page': spec['pdf_page'], 'dpi': dpi, 'pdf': spec['pdf'], 'pdf_sha256': K.sha256_file(pdf), 'crop': {'file': rel, 'sha256': sha, 'box': box},
          'ocr_reading': spec['ocr_reading'], 'printed_reading': spec['printed_reading'], 'changes': changes}
    import re
    entry = {'sha': Q12.quote_sha(spec['printed_reading']), 'page': spec.get('page'), 'source_id': spec['source_id'], 'pdf_page': spec['pdf_page'], 'dpi': dpi, 'reading': spec.get('reading', 'visual+tesseract'),
             'verdict': 'corrected', 'numbers': re.findall(r'\d[\d,]*', spec['printed_reading']), 'corrections': changes, 'crop_sha256': sha, 'crop_file': rel,
             'method': spec['method']}
    return ir, entry


def add_entry(lid, entry):
    p = Q12.SCAN_RECORD
    for _ in range(3):
        h = K.sha256_file(p)
        with open(p, encoding='utf-8') as f:
            doc = json.load(f)
        doc['lines'][lid] = entry
        tmp = p + '.%d.tmp' % os.getpid()
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write('\n')
        if K.sha256_file(p) != h:
            os.remove(tmp)
            continue
        os.replace(tmp, p)
        return True
    return False


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    spec = json.load(open(argv[0], encoding='utf-8'))
    apply = '--apply' in argv[1:]
    specs = spec if isinstance(spec, list) else [spec]
    out = {}
    for sp in specs:
        ir, entry = build(sp, apply)
        out[sp['id']] = ir
        if apply and not add_entry(sp['id'], entry):
            raise SystemExit('digit-scan-record.json changed under the write (three tries)')
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
