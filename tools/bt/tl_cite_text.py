"""Build a timeline citation for ANY held text (Battles and Leaders, SHSP, Annals of the War, memoirs, reports, newspapers ...), the sibling of
tl_group_edit.cite (which is OR27 only). The quote is cut from the raw file at raw-text offsets, so the merge rule's own re-read
(merge_timeline_verification.check_quote: sha256 of the file, then the quote inside txt[a-5:b+5]) passes only when the words really are there.

Search is on a normalized view of the file (same normalisation as the merge rule: soft hyphen out, curly quotes straight, a hyphen at a line end
joined to its word, whitespace collapsed, case ignored), mapped back to raw offsets. OCR errors are NOT corrected: a query must match the file's
own letters (use a tolerant piece of the passage, then print it with `show`). Several `pieces` are joined with ' ... ' and must occur in order.
No hit is an error; several hits need pick=N. Never invents a quote, a page or a date: page and page_basis are given by the caller who read the page.

    python3 -I tools/bt/tl_cite_text.py show tmp/library/misc/battlesleadersof03cent_djvu.txt "At 3 o'clock on the morning" [-C 300]"""
import hashlib, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
_CACHE = {}


def _norm_char(ch):
    return {'­': '', '’': "'", '‘': "'", '“': '"', '”': '"'}.get(ch, ch)


def view(text):
    """(ntext, nmap): ntext is the normalized text, nmap[i] the raw offset of ntext[i]."""
    out, mp = [], []
    i, n = 0, len(text)
    pending_space = False
    while i < n:
        ch = text[i]
        if ch == '-':
            m = re.compile(r'-[ \t\r]*\n\s*').match(text, i)
            if m and out and out[-1].isalpha() and m.end() < n and text[m.end()].isalpha():
                i = m.end()
                pending_space = False
                continue
        if ch.isspace():
            pending_space = bool(out)
            i += 1
            continue
        c = _norm_char(ch)
        if c == '':
            i += 1
            continue
        if pending_space:
            out.append(' ')
            mp.append(i)
            pending_space = False
        out.append(c.lower())
        mp.append(i)
        i += 1
    return ''.join(out), mp


def _read(path):
    if path not in _CACHE:
        with open(path, 'rb') as f:
            data = f.read()
        text = data.decode('utf-8', 'replace')
        _CACHE[path] = (data, text) + view(text)
    return _CACHE[path]


def _qnorm(q):
    s = ''.join(_norm_char(c) for c in q)
    s = re.sub(r'-\s*\n\s*', '', s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def _clean(raw):
    return re.sub(r'\s+', ' ', re.sub(r'-[ \t\r]*\n\s*(?=[A-Za-z])', '', raw)).strip()


def find_all(path, query):
    """All (raw_start, raw_end) spans of the query in the file."""
    data, text, nt, mp = _read(path)
    q = _qnorm(query)
    if not q:
        return []
    res, at = [], 0
    while True:
        j = nt.find(q, at)
        if j < 0:
            return res
        res.append((mp[j], mp[j + len(q) - 1] + 1))
        at = j + 1


def cite_text(path, pieces, key, source_id, work, printed_page, page_basis, root=ROOT, pick=None, **extra):
    """Citation record (the established citation format) for the passage(s) `pieces` (str or list of str, in order) in the held text `path`."""
    if isinstance(pieces, str):
        pieces = [pieces]
    path = os.path.abspath(path)
    data, text, nt, mp = _read(path)
    spans, last_end = [], -1
    for n, pc in enumerate(pieces):
        hs = [h for h in find_all(path, pc) if h[0] >= last_end]
        if not hs:
            raise ValueError('no hit (in order) for %r' % pc)
        if len(hs) > 1 and pick is None and n == 0:
            raise ValueError('%d hits for %r: pass pick=N (offsets %s)' % (len(hs), pc, [h[0] for h in hs[:6]]))
        h = hs[(pick or 0) if n == 0 else 0]
        spans.append(h)
        last_end = h[1]
    a, b = spans[0][0], spans[-1][1]
    c = {'key': key, 'source_id': source_id, 'work': work, 'part': None, 'report_id': None, 'author': extra.pop('author', None),
         'printed_page': printed_page, 'page_basis': page_basis,
         'quote': ' ... '.join(_clean(text[s:e]) for s, e in spans),
         'text_offset': a, 'text_offset_end': b,
         'source_file': os.path.relpath(path, root).replace(os.sep, '/'), 'sha256': hashlib.sha256(data).hexdigest()}
    c.update(extra)
    return c


def show(path, query, ctx=300):
    path = os.path.abspath(path)
    data, text, nt, mp = _read(path)
    hs = find_all(path, query)
    print('%d hit(s)' % len(hs))
    for a, b in hs[:12]:
        print('--- raw offsets %d-%d' % (a, b))
        print(text[max(0, a - ctx):b + ctx])


if __name__ == '__main__':
    argv = sys.argv[1:]
    if len(argv) >= 3 and argv[0] == 'show':
        show(argv[1], argv[2], int(argv[argv.index('-C') + 1]) if '-C' in argv else 300)
    else:
        print(__doc__)
