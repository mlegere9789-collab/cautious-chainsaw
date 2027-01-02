"""Makes deliver/Battle-Theatre-Tutorial.pdf from docs/battle-theatre/app/docs/TUTORIAL.md: a tagged, accessible PDF.
   python tools/bt/tutorial_pdf.py [out.pdf]
The Markdown is turned into one HTML page (document language set, real headings, lists, tables with header cells, figures with alt text) and printed to PDF by the
system Chrome, which writes the tag structure (StructTreeRoot, Lang, Alt text of every figure) and the outline. The file's own information (title, author, creator,
producer) is then set and the dates removed, so that two builds of the same source are byte-identical.
Handles the Markdown the tutorial uses: headings, paragraphs, bullets (and check boxes), numbered lists (nested by indent), tables, images `![alt](path)`, **bold**, *italic*, `code`.
Images are read from the folder of TUTORIAL.md (tutorial-shots/), whose shots.json carries the caption of each. Chrome: $BT_PDF_CHROME, else google-chrome / chromium on the path,
else the usual Windows place."""
import base64, hashlib, html, json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(REPO, 'docs/battle-theatre/app/docs/TUTORIAL.md')
TITLE = 'Battle Theatre: owner tutorial'; AUTHOR = 'Gettysburg Interactive Map'; SUBJECT = 'How to open, use, test and deploy the Battle Theatre staging build'

CSS = """
@page { size: A4; margin: 16mm 18mm 18mm 18mm;
  @bottom-left { content: "Battle Theatre: owner tutorial"; font: 8pt 'Liberation Sans', Arial, sans-serif; color: #5a5f6e; }
  @bottom-right { content: "Page " counter(page); font: 8pt 'Liberation Sans', Arial, sans-serif; color: #5a5f6e; } }
html { font-family: 'Liberation Sans', Arial, Helvetica, sans-serif; font-size: 9.6pt; line-height: 1.42; color: #14161f; }
body { margin: 0; }
h1 { font-size: 20pt; line-height: 1.2; margin: 0 0 6pt; color: #1d2740; }
h2 { font-size: 14pt; line-height: 1.25; margin: 14pt 0 5pt; color: #1d2740; break-after: avoid; }
h3 { font-size: 11pt; line-height: 1.3; margin: 9pt 0 3pt; color: #1d2740; break-after: avoid; }
p { margin: 0 0 4.5pt; } ul, ol { margin: 0 0 5pt; padding-left: 15pt; } li { margin: 0 0 2pt; } li > p { margin: 0 0 2pt; }
code { font-family: 'DejaVu Sans Mono', Consolas, monospace; font-size: 8.4pt; background: #eef0f5; padding: 0 1.5pt; word-break: break-all; }
table { border-collapse: collapse; width: 100%; margin: 2pt 0 7pt; font-size: 8.6pt; line-height: 1.3; }
th, td { border: 0.4pt solid #8d94a6; padding: 2.5pt 4pt; text-align: left; vertical-align: top; } thead th { background: #e3e8f3; } tr { break-inside: avoid; }
td:first-child, tbody th { width: 28%; }
div.fig { margin: 6pt 0 9pt; break-inside: avoid; } div.fig img { width: 100%; height: auto; border: 0.4pt solid #8d94a6; display: block; }
p.cap { font-size: 8.4pt; color: #3b4050; margin: 2pt 0 0; }
"""


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', lambda m: '<code>' + m.group(1) + '</code>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*([^*\n]+)\*(?![\w*])', r'<em>\1</em>', t)
    return t


LI = re.compile(r'^(\s*)(-|\d+\.) (.*)')
IMG = re.compile(r'^!\[([^\]]*)\]\(([^)]+)\)\s*$')


def image_html(alt, rel, folder, caps, n):
    path = os.path.join(folder, rel)
    if not os.path.exists(path):
        raise SystemExit('missing figure file: ' + path)
    b = open(path, 'rb').read(); mime = 'image/png' if path.endswith('.png') else 'image/jpeg'
    cap = caps.get(os.path.basename(rel), '')
    return ('<div class="fig"><img alt="%s" src="data:%s;base64,%s"><p class="cap">Figure %d. %s</p></div>'
            % (html.escape(alt, quote=True), mime, base64.b64encode(b).decode('ascii'), n, inline(cap or alt.split('. ')[0])))


def to_html(md, folder):
    L = md.split('\n'); out = []; i = 0; para = []; nfig = 0
    caps = {}
    sj = os.path.join(folder, 'tutorial-shots', 'shots.json')
    if os.path.exists(sj):
        for s in json.load(open(sj, encoding='utf8')).get('shots', []):
            caps[s['file']] = s.get('caption', '')

    def flush():
        nonlocal para
        if para:
            out.append('<p>' + inline(' '.join(para)) + '</p>'); para = []

    def lst(i, base):
        """a list whose items start at indent `base`; returns (html, next line index)"""
        m = LI.match(L[i]); kind = 'ul' if m.group(2) == '-' else 'ol'; items = []
        while i < len(L):
            m = LI.match(L[i])
            if m and len(m.group(1)) == base and (m.group(2) == '-') == (kind == 'ul'):
                text = re.sub(r'^\[ \] ', '\u2610 ', m.group(3)); body = [text]; sub = ''; i += 1
                while i < len(L):
                    n = LI.match(L[i])
                    if n and len(n.group(1)) > base:
                        h, i = lst(i, len(n.group(1))); sub += h; continue
                    if n and len(n.group(1)) == base: break
                    if not L[i].strip():
                        j = i
                        while j < len(L) and not L[j].strip(): j += 1
                        if j < len(L) and L[j].startswith(' ' * (base + 2)) and not LI.match(L[j]): i = j; continue   # an indented paragraph continues the item
                        break
                    if L[i].startswith(' ' * (base + 2)): body.append(L[i].strip()); i += 1; continue
                    break
                items.append('<li>' + inline(' '.join(body)) + sub + '</li>')
                continue
            break
        return '<%s>%s</%s>' % (kind, ''.join(items), kind), i

    while i < len(L):
        l = L[i]
        if not l.strip(): flush(); i += 1; continue
        m = re.match(r'^(#{1,3}) (.*)', l)
        if m: flush(); out.append('<h%d>%s</h%d>' % (len(m.group(1)), inline(m.group(2)), len(m.group(1)))); i += 1; continue
        m = IMG.match(l.strip())
        if m: flush(); nfig += 1; out.append(image_html(m.group(1), m.group(2), folder, caps, nfig)); i += 1; continue
        if l.startswith('|'):
            flush(); rows = []
            while i < len(L) and L[i].startswith('|'):
                if not re.match(r'^\|[\s:|-]+\|$', L[i]): rows.append(L[i].strip().strip('|').split(' | ') if ' | ' in L[i] else L[i].strip().strip('|').split('|'))
                i += 1
            n = max(len(r) for r in rows)
            head = ''.join('<th scope="col">%s</th>' % inline(c.strip()) for c in rows[0] + [''] * (n - len(rows[0])))
            body = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c.strip()) for c in r + [''] * (n - len(r))) for r in rows[1:])
            out.append('<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (head, body)); continue
        m = LI.match(l)
        if m: flush(); h, i = lst(i, len(m.group(1))); out.append(h); continue
        para.append(l.strip()); i += 1
    flush()
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s</body></html>' % (html.escape(TITLE), CSS, '\n'.join(out))


def chrome():
    for c in (os.environ.get('BT_PDF_CHROME'), shutil.which('google-chrome'), shutil.which('google-chrome-stable'), shutil.which('chromium'), shutil.which('chromium-browser'),
              r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'):
        if c and os.path.exists(c): return c
    raise SystemExit('no Chrome found: set BT_PDF_CHROME')


def print_pdf(htm, out):
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, 'tutorial.html'); open(f, 'w', encoding='utf8').write(htm); raw = os.path.join(td, 'raw.pdf')
        cmd = [chrome(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--export-tagged-pdf', '--generate-pdf-document-outline', '--no-first-run', '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync',
               '--user-data-dir=' + os.path.join(td, 'profile'), '--print-to-pdf=' + raw, 'file:///' + f.replace('\\', '/').lstrip('/')]
        if hasattr(os, 'geteuid') and os.geteuid() == 0: cmd.insert(1, '--no-sandbox')
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if not os.path.exists(raw): raise SystemExit('the print failed: ' + (r.stderr or '')[-400:])
        return open(raw, 'rb').read()


def finish(raw, out):
    """Sets the information of the file (title, author, subject, creator, producer; no dates), the language and the title display, and writes it the same way every time."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, TextStringObject, BooleanObject, DictionaryObject
    import io
    w = PdfWriter(clone_from=PdfReader(io.BytesIO(raw)))
    w._info = None
    w.add_metadata({'/Title': TITLE, '/Author': AUTHOR, '/Subject': SUBJECT, '/Creator': AUTHOR, '/Producer': AUTHOR})
    root = w._root_object
    root[NameObject('/Lang')] = TextStringObject('en')
    vp = root.get('/ViewerPreferences') or DictionaryObject(); vp[NameObject('/DisplayDocTitle')] = BooleanObject(True); root[NameObject('/ViewerPreferences')] = vp
    if '/Metadata' in root: del root['/Metadata']
    buf = io.BytesIO(); w.write(buf); b = buf.getvalue()
    open(out, 'wb').write(b); open(out + '.sha256', 'w').write(hashlib.sha256(b).hexdigest() + '  ' + os.path.basename(out) + '\n')
    return b


if __name__ == '__main__':
    OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'deliver/Battle-Theatre-Tutorial.pdf')
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    md = open(SRC, encoding='utf8').read()
    b = finish(print_pdf(to_html(md, os.path.dirname(SRC)), OUT), OUT); print(OUT, len(b), 'bytes')
