"""QC-27 mechanical rules of the kit evidence checker, part A (a quotation of a scan reading, the end of a report, the dpi of a note, the crop of a corrected token, the span of a template sentence, the dateline of a context),
hooked in kit_evidence_check.py beside kit_evidence_qc26a.py under --strict.

QC 27 read 300 lines independently (two readers) and confirmed 21 of the main sample (7.0%), 14 of the 141 lines that the QC-26 fix lanes had changed (9.9%) and 5 of the 60 image-read lines (8.3%); target 2%.
Part A (the note-, citation-, anchor- and crop-class lines) turned the families that the second reader's probes (qc27/second/s4.families.json) and the population probes of the lane found into rules, all ERROR
and in RULE_CODES, so that a line can carry a reasoned waiver (DEC-QC27A-MEADE, -REPORTEND, -DPI, -CROPS, -SPAN, -CONTEXT):

    NOTE_MEADE_MISQUOTE         a note that quotes General Meade's report (OR27-1-R006 p. 116) as 'At 3 p. m. the Sixth Corps arrived, after a march of 33 miles': the scan prints 2 p. m. and 32 miles (the text layer
                                misreads both; read at 300 dpi and again at 600 dpi); 48 lines of us-6c repeated the layer's words. The table MISQUOTES holds the scan-contradicted sentences that the layer prints and a
                                note may not quote; add a row when a further one is found
    NOTE_PAGE_BEYOND_REPORT     a note that cites a report of the Official Records as 'R### pp. A-B' (or 'OR27-n-R### pp. A-B') where B lies beyond the last page that holds text of the report: the index
                                (library/or27_index.json) ends a record at the next report's title, and when the title stands under the running head of a new page the record's end_page is that page
                                (20 notes cited it: the report ends on the page before). qc27/REPORT-LAST-PAGES.json holds, for each record whose last leaf has no text of the report, the last page that has
    NOTE_DPI_RECORD             a note or value note that names the resolution of a scan reading ('read at 400 dpi', '(300 dpi)') where the line's own records carry no reading at that dpi: image.dpi, image_read.dpi, the
                                entry of digit-scan-record.json (lines: the dpi in its method; note_readings: dpi or dpis and the lines it lists). 55 notes named 400 where the record and the crop were 300, 150 where
                                400 was named, 250 and 260 for 300, and 11 had no record at all
    CROP_TOKEN_ABSENT           an image_read line whose stored crop does not show a changed token of its reading: every printed side of `changes` must be among the words that either engine reads in the crop
                                (tesseract at three page-segmentation modes, qc26/CROPTOKENS.json, and tesseract on the crop enlarged 2x to 4x and thresholded at several levels, qc27/CROPTOKENS2.json). A token
                                that neither engine reads (small ordinals such as 2d, 55th, 71st on a worn print) is excused by a waiver that says the crop was viewed at 300 dpi and shows it
    NOTE_SPAN_ONE_DATE          the template sentence 'The quoted passage and its anchors give no day; N July 1863 are the span the statement describes' with one date where as_of is a span of two or more days (the sentence
                                was truncated in 17 lines: '3 July 1863 are the span' for 2 to 3 July)
    AS_OF_CONTEXT_AFTER         an as_of_basis item of an Official Records line whose context (the dateline that supplies the year) lies after the item's text: the dateline of a report heads its text, and a context that
                                follows the item by pages is the dateline of another report of the same record (cs-heth: the first report of Heth's two reports cited the dateline of the second; us-1c:0678)

The measure on the 26 groups at the QC-27 snapshot, the reading of every hit, the fixes and the waivers are in QC-SWEEP-4-LOG.md ('QC-27 fixes, part A') and qc27/APPLIED-PART-A.md.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_qc24c as Q24C
import kit_evidence_qc26a as Q26A

CODES = ('NOTE_MEADE_MISQUOTE', 'NOTE_PAGE_BEYOND_REPORT', 'NOTE_DPI_RECORD', 'CROP_TOKEN_ABSENT', 'NOTE_SPAN_ONE_DATE', 'AS_OF_CONTEXT_AFTER')
LINE_CODES = CODES
GROUP_CODES = ()

WSKIT = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit')
QC27 = os.path.join(WSKIT, 'qc27')
CROP_TABLE2 = os.path.join(QC27, 'CROPTOKENS2.json')
LAST_PAGES = os.path.join(QC27, 'REPORT-LAST-PAGES.json')
SCAN_RECORD = os.path.join(WSKIT, 'digit-scan-record.json')
OR27_INDEX = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'library', 'or27_index.json')
_STATE = {}


def reset():
    _STATE.clear()


def note_strings(o):
    """[(where, text)] of the note, the distinct_basis and every note inside the value"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(('note', o['note']))
    if isinstance(o.get('distinct_basis'), str):
        out.append(('distinct_basis', o['distinct_basis']))
    if isinstance(o.get('value'), dict):
        out += Q24C._value_notes(o['value'])
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- NOTE_MEADE_MISQUOTE
# (pattern of the layer's misreading, what the scan prints, where): the sentence is quoted by a note in the layer's words
MISQUOTES = [
    (re.compile(r'At 3 p\. ?m\.,? the Sixth Corps arrived|Sixth Corps arrived, after a march of 33 miles|march of 33 miles, accomplished from 9 p\. ?m\.'),
     "'At 2 p. m. the Sixth Corps arrived, after a march of 32 miles' (OR27-1-R006, Meade, p. 116: the text layer prints 3 p. m. and 33 miles)"),
]


def meade_findings(o):
    out = []
    for path, t in note_strings(o):
        for rx, scan in MISQUOTES:
            m = rx.search(t)
            if m:
                out.append(('NOTE_MEADE_MISQUOTE', '%s quotes %r, which the scan of the report does not print: the page prints %s; quote the scan (DEC-QC27A-MEADE)' % (path, m.group(0), scan)))
                break
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- NOTE_PAGE_BEYOND_REPORT
CITE = re.compile(r'(OR27-(\d)-R(\d+)|\bR(\d{3,4}))[^.;]{0,25}?\bpp\. ?(\d+)\s*(?:-|\u2013|to)\s*(\d+)')


def last_pages():
    if 'last' not in _STATE:
        try:
            with open(LAST_PAGES, encoding='utf-8') as f:
                _STATE['last'] = json.load(f).get('reports', {})
        except (OSError, ValueError):
            _STATE['last'] = {}
    return _STATE['last']


def report_ids(o, m):
    """the report ids that a citation can name: OR27-n-Rnnn, or R### in the part of the line (else any part that has it)"""
    if m.group(2):
        return ['OR27-%s-R%s' % (m.group(2), m.group(3).zfill(3))]
    n = m.group(4).zfill(3)
    part = o.get('part')
    cands = ['OR27-%d-R%s' % (p, n) for p in (1, 2, 3)]
    if part in (1, 2, 3):
        cands = ['OR27-%d-R%s' % (part, n)]
    return cands


def report_end_findings(o):
    out = []
    tab = last_pages()
    if not tab:
        return out
    for path, t in note_strings(o):
        for m in CITE.finditer(t):
            b = int(m.group(6))
            for rid in report_ids(o, m):
                rec = tab.get(rid)
                if rec and b > rec['last_page']:
                    out.append(('NOTE_PAGE_BEYOND_REPORT', '%s cites %s as pp. %s-%s: the report ends on p. %d (the index ends the record at the running head of p. %d, which holds only the title of the next report); cite p. %d%s (DEC-QC27A-REPORTEND)' %
                                (path, rid, m.group(5), b, rec['last_page'], rec['index_end_page'], rec['last_page'], '' if int(m.group(5)) < rec['last_page'] else ' alone')))
    return out


def build_last_pages(quiet=False):
    """the last page that holds text of each report whose index record ends under the running head of a new page (the leaf of the record's last character holds under 70 letters of it)"""
    import kit_or27_leafmap as L
    import or27_lib
    with open(OR27_INDEX, encoding='utf-8') as f:
        idx = json.load(f)
    texts, rep = {}, {}
    for r in idx['records']:
        if 'end_offset' not in r:
            continue
        p = r['part']
        if p not in texts:
            texts[p] = or27_lib.load_text(p)
        lm = L.load(p)
        e = r['end_offset']
        a = lm.at(e - 1)
        if a is None or a['page'] is None:
            continue
        seg = texts[p][a['leaf_start']:e]
        letters = len(re.sub(r'[^A-Za-z]', '', seg))
        if letters < 70 and r.get('end_page') == a['page'] and r.get('start_page') is not None and a['page'] - 1 >= r['start_page']:
            rep[r['id']] = {'last_page': a['page'] - 1, 'index_end_page': a['page'], 'letters_on_last_leaf': letters}
    os.makedirs(QC27, exist_ok=True)
    with open(LAST_PAGES, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_doc': 'For each Official Records report of library/or27_index.json whose record ends on a leaf that holds only the running head (and the title of the next report), the last page that holds text of the report '
                           '(tools/bt/kit_evidence_qc27a.py --reports; rule NOTE_PAGE_BEYOND_REPORT). letters_on_last_leaf = the letters of the record on the leaf of its last character (under 70).', 'reports': rep}, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write('\n')
    if not quiet:
        print('wrote', LAST_PAGES, len(rep), 'reports')
    return rep


# ---------------------------------------------------------------------------------------------------------------------------------- NOTE_DPI_RECORD
DPI = re.compile(r'(\d{2,4})\s*dpi', re.I)


def scan_record():
    if 'rec' not in _STATE:
        try:
            with open(SCAN_RECORD, encoding='utf-8') as f:
                _STATE['rec'] = json.load(f)
        except (OSError, ValueError):
            _STATE['rec'] = {'lines': {}, 'note_readings': {}}
    return _STATE['rec']


def record_dpis(o):
    s = set()
    for k in ('image', 'image_read'):
        v = o.get(k)
        if isinstance(v, dict) and isinstance(v.get('dpi'), int):
            s.add(v['dpi'])
    rec = scan_record()
    e = (rec.get('lines') or {}).get(o.get('id'))
    if isinstance(e, dict):
        s |= {int(x) for x in DPI.findall(e.get('method') or '')}
        if isinstance(e.get('dpi'), int):
            s.add(e['dpi'])
    for v in (rec.get('note_readings') or {}).values():
        if isinstance(v, dict) and o.get('id') in (v.get('lines') or []):
            if isinstance(v.get('dpi'), int):
                s.add(v['dpi'])
            s |= {d for d in (v.get('dpis') or []) if isinstance(d, int)}
    return s


def dpi_findings(o):
    named = {}
    for path, t in note_strings(o):
        for m in DPI.finditer(t):
            named.setdefault(int(m.group(1)), path)
    if not named:
        return []
    have = record_dpis(o)
    out = []
    for d, path in sorted(named.items()):
        if d not in have:
            out.append(('NOTE_DPI_RECORD', '%s names a reading at %d dpi but the records of the line carry %s: read the scan again at %d dpi and record it (digit-scan-record.json: the entry of the line, or note_readings with the crop), or say the dpi of the recorded reading (DEC-QC27A-DPI)' %
                        (path, d, ', '.join('%d dpi' % x for x in sorted(have)) or 'no reading', d)))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- CROP_TOKEN_ABSENT
def crop_table2():
    if 'crops2' not in _STATE:
        try:
            with open(CROP_TABLE2, encoding='utf-8') as f:
                _STATE['crops2'] = json.load(f).get('crops', {})
        except (OSError, ValueError):
            _STATE['crops2'] = {}
    return _STATE['crops2']


def read_crop2(path):
    """the words that tesseract reads in the crop enlarged (2x to 4x), contrast-stretched and thresholded at several levels (page-segmentation modes 6, 7, 4, 11 and 13); None when the engine or PIL is missing"""
    try:
        from PIL import Image, ImageOps, ImageFilter
    except ImportError:
        return None
    try:
        im = ImageOps.expand(Image.open(path).convert('L'), border=20, fill=255)
    except OSError:
        return None
    w, h = im.size
    variants = []
    for sc, th in ((3, None), (3, 150), (2, 130), (4, 128), (4, 170), (3, 110), (2, 150)):
        v = ImageOps.autocontrast(im.resize((w * sc, h * sc), Image.LANCZOS))
        variants.append(v.point(lambda p, t=th: 255 if p > t else 0) if th else v)
    variants.append(ImageOps.autocontrast(im.resize((w * 3, h * 3), Image.BICUBIC)).filter(ImageFilter.UnsharpMask(radius=2, percent=200)))
    words = set()
    try:
        for v in variants:
            with tempfile.TemporaryDirectory() as d:
                fp = os.path.join(d, 'c.png')
                v.save(fp)
                for psm in ('6', '7', '4', '11', '13'):
                    p = subprocess.run(['tesseract', fp, 'stdout', '--psm', psm], capture_output=True, text=True, timeout=120, env=dict(os.environ, OMP_THREAD_LIMIT='1'))
                    words |= set(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.\-,\[\]]*", p.stdout))
    except (OSError, subprocess.SubprocessError):
        return None
    return sorted(words)


def crop_all_words(ir):
    """(words of both engines or None, sha) of the crop named by the image_read block; the tables first, then the engines"""
    crop = (ir or {}).get('crop') or {}
    f, sha = crop.get('file'), crop.get('sha256')
    if not (isinstance(f, str) and isinstance(sha, str)):
        return None, None
    w1 = Q26A.crop_table().get(sha)
    w2 = crop_table2().get(sha)
    if w2 is not None:                                       # the table of this rule holds the words of both engines for a crop that qc26/CROPTOKENS.json lacks
        return list(w1 or []) + list(w2), sha
    p = os.path.join(K.ROOT, f)
    if not os.path.exists(p) or K.sha256_file(p) != sha:
        return None, sha                                         # IMAGE_READ says it
    if w1 is None:
        w1 = Q26A.read_crop(p)
        if w1 is not None:
            Q26A.crop_table()[sha] = w1
    if w2 is None:
        w2 = read_crop2(p)
        if w2 is not None:
            crop_table2()[sha] = w2
    if w1 is None and w2 is None:
        return None, sha
    return list(w1 or []) + list(w2 or []), sha


def crop_absent_findings(o):
    ir = o.get('image_read')
    if not isinstance(ir, dict):
        return []
    words, sha = crop_all_words(ir)
    if words is None:
        return []
    miss = []
    for c in ir.get('changes') or []:
        if isinstance(c, dict) and isinstance(c.get('printed'), str):
            for tk in c['printed'].split():
                if not Q26A.token_in_words(tk, words):
                    miss.append(tk)
    if not miss:
        return []
    return [('CROP_TOKEN_ABSENT', 'neither engine reads the corrected token %s in the stored crop (%s): re-cut the crop to the located row of the line\'s own quote at 300 dpi, or, if the crop shows the token and the engines cannot read it (a small ordinal on a worn print), say in a waiver that the crop was viewed and what it shows (DEC-QC27A-CROPS)' %
             (', '.join(repr(m) for m in miss[:4]), ((ir.get('crop') or {}).get('file') or '?').split('/')[-1]))]


def build_table2(evdir=None, quiet=False, only_missing=True):
    """read every stored crop of every image_read line with the second engine and write qc27/CROPTOKENS2.json {crops: {sha256: [words]}}"""
    evdir = evdir or K.EV
    tab = dict(crop_table2()) if only_missing else {}
    for fn in sorted(os.listdir(evdir)):
        if not fn.endswith('.jsonl') or fn.startswith('examples'):
            continue
        with open(os.path.join(evdir, fn), encoding='utf-8') as f:
            for l in f:
                if not l.strip() or '"image_read"' not in l:
                    continue
                o = json.loads(l)
                ir = o.get('image_read')
                if isinstance(ir, dict):
                    crop = ir.get('crop') or {}
                    p = os.path.join(K.ROOT, crop.get('file', ''))
                    if os.path.exists(p) and crop.get('sha256') not in tab:
                        w = read_crop2(p)
                        if w is None:
                            raise SystemExit('tesseract or PIL is not installed')
                        if crop['sha256'] not in Q26A.crop_table():
                            w = sorted(set(w) | set(Q26A.read_crop(p) or []))          # a crop that the first table lacks: both engines
                        tab[crop['sha256']] = w
    os.makedirs(QC27, exist_ok=True)
    with open(CROP_TABLE2, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_doc': 'The words that the second engine (tesseract 5 on the crop enlarged 2x to 4x, contrast-stretched and thresholded, page-segmentation modes 6, 7, 4, 11 and 13) reads in each stored crop of an image_read line, by the sha256 of '
                           'the crop (tools/bt/kit_evidence_qc27a.py --crops; rule CROP_TOKEN_ABSENT, which reads this table beside qc26/CROPTOKENS.json).', 'crops': tab}, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write('\n')
    _STATE.pop('crops2', None)
    if not quiet:
        print('wrote', CROP_TABLE2, len(tab), 'crops')
    return tab


# ---------------------------------------------------------------------------------------------------------------------------------- NOTE_SPAN_ONE_DATE
_SPAN = re.compile(r"The quoted passage and its anchors give no (?:single )?day; (?P<d>[^;]*?) (?:is|are) the span the statement describes")
_FULLDATE = re.compile(r'\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4}\b')


def span_findings(o):
    a = o.get('as_of')
    if not (isinstance(a, str) and '/' in a and isinstance(o.get('note'), str)):
        return []
    lo, hi = a.split('/')[:2]
    if lo == hi:
        return []
    m = _SPAN.search(o['note'])
    if not m:
        return []
    if len(_FULLDATE.findall(m.group('d'))) >= 2:
        return []
    return [('NOTE_SPAN_ONE_DATE', 'the note says that %r is the span the statement describes, but as_of is the span %s to %s: name both ends (DEC-QC27A-SPAN)' % (m.group('d'), lo, hi))]


# ---------------------------------------------------------------------------------------------------------------------------------- AS_OF_CONTEXT_AFTER
AFTER_CHARS = 400


def context_findings(o, src=None):
    if getattr(src, 'kind', None) != 'or27':
        return []
    out = []
    b = o.get('as_of_basis')
    for n, it in enumerate(b if isinstance(b, list) else []):
        if not isinstance(it, dict) or not isinstance(it.get('context'), dict):
            continue
        co, io = it['context'].get('offset'), it.get('offset')
        if isinstance(co, int) and isinstance(io, int) and co > io + AFTER_CHARS:
            out.append(('AS_OF_CONTEXT_AFTER', 'as_of_basis[%d]: the context (offset %d) lies %d characters after the text (offset %d): the dateline of a report heads its text; a context that follows it is the dateline of another report of the same record (DEC-QC27A-CONTEXT)' % (n, co, co - io, io)))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the line
def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    out += meade_findings(o)
    out += report_end_findings(o)
    out += dpi_findings(o)
    out += crop_absent_findings(o)
    out += span_findings(o)
    out += context_findings(o, src)
    return out


if __name__ == '__main__':
    if '--crops' in sys.argv[1:]:
        build_table2()
    elif '--reports' in sys.argv[1:]:
        build_last_pages()
    else:
        print(__doc__)
