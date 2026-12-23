"""Re-checks every quote of items/*.json against the held texts. Exit 0 only if every quote segment is found where its record says.
    python3 -I verify_quotes.py [--fix-report]
modes: or27 (tools/bt/or27_find.py --verify: report id and printed page must match), txt (whitespace collapsed, end-of-line hyphenation joined, soft hyphens dropped; case-sensitive),
pdfcols (two-column NPS page rebuilt from the PDF text layer with pdftotext -bbox: left column then right column)."""
import glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, 'tools', 'bt')):
    ROOT = os.path.dirname(ROOT)
LIB = os.path.join(ROOT, 'tmp', 'library')
sys.path.insert(0, HERE)
import existence_data as D

def norm(s):
    s = s.replace('\u00ad', '')
    s = re.sub(r'(?<=[A-Za-z])-[ \t]*\n[ \t]*', '', s)
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip()

_cache = {}
def text_of(rel):
    if rel not in _cache:
        raw = open(os.path.join(LIB, rel), encoding='utf-8', errors='replace').read()
        _cache[rel] = (norm(raw), raw)
    return _cache[rel][0]

def page_marker(rel, pos_in_norm):
    t = text_of(rel)
    last = None
    for m in re.finditer(r'=== PAGE (\d+) ===', t):
        if m.start() > pos_in_norm:
            break
        last = int(m.group(1))
    return last

def line_of(rel, quote_words):
    raw = _cache[rel][1]
    pat = r'\s+'.join(re.escape(w) for w in quote_words[:7])
    m = re.search(pat.replace("'", "[\u2019']"), raw)
    return raw.count('\n', 0, m.start()) + 1 if m else None

def check_or27(q, v):
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'or27_find.py'), '--verify', q], capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        return False, 'NOT FOUND by or27_find --verify'
    heads = [l for l in r.stdout.splitlines() if l.startswith('[OR Ser.I')]
    def page_ok(h):
        m = re.search(r', p\. ~?(\d+)(?:-(\d+))?(?: \((\d+)-(\d+)\))?\]', h)
        if not m:
            return False
        lo = int(m.group(3) or m.group(1)); hi = int(m.group(4) or m.group(2) or m.group(1))
        return lo <= v['page'] <= hi
    ok = any(v['report'] in h and page_ok(h) for h in heads)
    return ok, '; '.join(heads)[:200]

def check_txt(q, v, rel):
    t = text_of(rel)
    nq = norm(q)
    pos = t.find(nq)
    if pos < 0:
        return False, 'not found in ' + rel
    pg = page_marker(rel, pos)
    ln = line_of(rel, nq.split())
    msg = 'found at file line %s%s' % (ln, (', pdf page marker %s' % pg) if pg else '')
    if v.get('pdf_page') and pg and v['pdf_page'] != pg:
        return False, msg + ' (expected pdf p. %s)' % v['pdf_page']
    return True, msg

def pdfcols(pdf, page):
    r = subprocess.run(['pdftotext', '-f', str(page), '-l', str(page), '-bbox', pdf, '-'], capture_output=True, text=True)
    html = r.stdout
    w = float(re.search(r'<page width="([\d.]+)"', html).group(1))
    words = [(float(a), float(b), x) for a, b, x in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">([^<]*)</word>', html)]
    cols = []
    for sel in (lambda x: x < w * 0.49, lambda x: x >= w * 0.49):
        ws = sorted((y, x, t) for x, y, t in words if sel(x))
        lines, cur, y0 = [], [], None
        for y, x, t in ws:
            if y0 is None or y - y0 > 5:      # a superscript sits 3-4 pt higher than its line
                if cur:
                    lines.append(cur)
                cur, y0 = [], y
            cur.append((x, t))
        if cur:
            lines.append(cur)
        cols.append(' '.join(t for ln in lines for x, t in sorted(ln)))
    html_un = lambda s: s.replace('&amp;', '&').replace('&quot;', '"').replace('&apos;', "'").replace('&lt;', '<').replace('&gt;', '>')
    return html_un(cols[0]), html_un(cols[1])

def check_pdfcols(q, v, rel):
    pdf = os.path.join(LIB, rel.replace('.txt', '.pdf'))
    if not os.path.isfile(pdf):
        return False, 'pdf missing'
    left, right = pdfcols(pdf, v['pdf_page'])
    both = re.sub(r'(?<=[a-z])- (?=[a-z])', '', norm(left + ' ' + right))
    nq = norm(q)
    # the page column text carries superscript 'st' as a separate word; accept a match after removing a lone 'st' word
    both2 = re.sub(r' st(?= )', '', both)
    ok = nq in both or nq in both2 or nq.replace('1st', '1') in both2
    return ok, 'pdftotext -bbox page %s columns' % v['pdf_page']

def main():
    bad = 0
    n = 0
    for f in sorted(glob.glob(os.path.join(HERE, 'items', '*.json'))):
        it = json.load(open(f, encoding='utf-8'))
        for r in it.get('records', []):
            v = r.get('verify')
            if not v:
                print('NO-VERIFY', it['id'], r['source_id'])
                bad += 1
                continue
            for q in r['quote']:
                n += 1
                if v['mode'] == 'or27':
                    ok, msg = check_or27(q, v)
                else:
                    rel = D.SRC[r['source_id']]['file']
                    ok, msg = (check_pdfcols(q, v, rel) if v['mode'] == 'pdfcols' else check_txt(q, v, rel))
                print('%s %-8s %-18s %s | %s' % ('OK  ' if ok else 'FAIL', it['id'], r['source_id'], msg, q[:70]))
                bad += 0 if ok else 1
    print('%d quote segments, %d problems' % (n, bad))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
