"""FP5 probe family F4: a text in quotation marks inside a note, waiver or value.note that is not verbatim in the held sources (normal form of fp5_probe_corpus: case, punctuation and line-end hyphens ignored).
Pieces: every quotation of 4 or more words, cut at ellipses and at square brackets, each piece of 3 or more words. A piece that stands in the line's own quote, an anchor or the text of the line is not tested.
    python -I tools/bt/fp5_probe_f4.py NORMALIZED_CORPUS_DIR [--json OUT]    (the directory is written by tools/bt/fp5_probe_corpus.py --write DIR)"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import fp5_probe_corpus as P

DQ = re.compile(r'(?:(?<=\s)|(?<=[(\[\u2014-])|^)"(?=\S)([^"]{12,}?)"(?=[\s.,;:)\]\u2014-]|$)')
# an opening single quote follows a space, a bracket or a dash; a closing one is followed by a space, a mark or the end; apostrophes inside words stay inside
SQ = re.compile(r"(?:(?<=\s)|(?<=[(\[\u2014-])|^)'(?=[A-Za-z0-9\"\[.])((?:[^']|'(?=[A-Za-z]))+?)'(?=[\s.,;:)\]\u2014-]|$)")


def pieces(q):
    out = []
    for p in re.split(r'\.\.\.|…|\[[^\]]*\]|\s-\s|\(\s*sic\s*\)', q):
        n = P.norm(p)
        if len(n.split()) >= 3 and len(n) >= 14:
            out.append((p.strip(), n))
    return out


def quoted(t):
    out = []
    for rx in (DQ, SQ):
        for m in rx.finditer(t):
            q = m.group(1).strip()
            if len(q.split()) >= 4:
                out.append(q)
    return out


def own_text(o):
    parts = [o.get('quote') or '']
    for a in o.get('anchor') or []:
        if isinstance(a, dict):
            parts.append(a.get('text') or '')
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    parts.append(json.dumps(v, ensure_ascii=False))
    return P.norm(' '.join(parts))


def collect():
    """[(line id, where, raw piece, normalized piece, quotation)] of every quotation piece that is not in the line's own text"""
    out = []
    for g, ln, o in C.lines(None):
        own = None
        for w, t in C.texts(o):
            for q in quoted(t):
                for raw, n in pieces(q):
                    if own is None:
                        own = own_text(o)
                    if n not in own:
                        out.append((o['id'], w, raw, n, q))
    return out


def rg_found(patterns, corpus_dir):
    """the subset of the normalized patterns that stand in a file of the normalized corpus (ripgrep, fixed strings; repeated in passes because -o reports non-overlapping matches only)"""
    import subprocess, tempfile
    todo, found = set(patterns), set()
    for _pass in range(8):
        if not todo:
            break
        with tempfile.NamedTemporaryFile('w', suffix='.pat', delete=False, dir=corpus_dir) as f:
            f.write('\n'.join(sorted(todo)) + '\n')
            pf = f.name
        try:
            r = subprocess.run(['rg', '-F', '-o', '--no-filename', '--no-line-number', '-f', pf, '--glob', '*.txt', corpus_dir], capture_output=True, text=True)
        finally:
            os.unlink(pf)
        got = set(r.stdout.split('\n')) & todo
        if not got:
            break
        found |= got
        todo -= got
    return found


def probe(corpus_dir):
    items = collect()
    found = rg_found({n for _i, _w, _r, n, _q in items}, corpus_dir)
    return [{'id': i, 'where': w, 'piece': r[:160], 'quote': q[:200]} for i, w, r, n, q in items if n not in found]


if __name__ == '__main__':
    h = probe(sys.argv[1])
    print(len(h), len({x['id'] for x in h}))
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)


# ---- hidden clause: a quotation of the note that the line's own source prints with words in the middle that the note leaves out without an ellipsis
WORD_RX = re.compile(r"[A-Za-z0-9]+")


def _rx(words):
    return re.compile(r"(?<![A-Za-z0-9])" + r"[^A-Za-z0-9]+".join(re.escape(w) for w in words) + r"(?![A-Za-z0-9])", re.I)


def hidden_clause(o, src, radius=12000):
    """[(quotation, left-out words)] for the quotations of the line's texts whose halves stand in the line's own source within 260 characters of each other with 2 or more left-out words between them"""
    raw = src if isinstance(src, str) else getattr(src, 'raw', None)
    if raw is None or not isinstance(o.get('offset'), int):
        return []
    win = raw[max(0, o['offset'] - radius): o['offset'] + radius]
    out = []
    for w, t in C.texts(o):
        for q in quoted(t):
            for piece in re.split(r'\.\.\.|…|\[[^\]]*\]', q):
                words = WORD_RX.findall(piece)
                if len(words) < 8:
                    continue
                if _rx(words).search(win):
                    continue
                h = len(words) // 2
                left, right = words[:h], words[h:]
                if len(left) < 4 or len(right) < 4:
                    continue
                for ml in _rx(left).finditer(win):
                    m2 = _rx(right).search(win, ml.end(), ml.end() + 260 + sum(len(x) + 1 for x in right))
                    if m2 is None:
                        continue
                    gap = win[ml.end(): m2.start()]
                    if not gap.strip(' \n\t,;:.-') and False:
                        continue
                    gw = [x for x in WORD_RX.findall(gap)]
                    if 2 <= len(gw) <= 8 and len(gap) <= 120 and not any(ch.isdigit() for ch in gap):
                        out.append((piece.strip()[:120], ' '.join(gw)[:120]))
                        break
    return out


def probe_hidden():
    hits = []
    for g, ln, o in sorted(C.lines(), key=lambda x: str(x[2].get('source_id'))):
        raw = C.raw_text(o)
        for q, gap in hidden_clause(o, raw):
            hits.append({'id': o['id'], 'quotation': q, 'left_out': gap})
    return hits


# ---- omitted bracket: a quotation that the line's own source prints with a bracketed insertion ('Captain [G. M.] Patterson's') that the quotation leaves out without a mark
def omits_bracket(o, src, radius=12000):
    """[(piece, left-out bracket)] for the quotation pieces of 4 or more words that stand in the window of the line only when the source's bracketed insertions are removed"""
    raw = src if isinstance(src, str) else getattr(src, 'raw', None)
    if raw is None or not isinstance(o.get('offset'), int):
        return []
    win = raw[max(0, o['offset'] - radius): o['offset'] + radius]
    if '[' not in win:
        return []
    nob = re.sub(r'\[[^\]]{0,40}\]', ' ', win)
    out = []
    for w, t in C.texts(o):
        for q in quoted(t):
            for piece in re.split(r'\.\.\.|…|\[[^\]]*\]', q):
                words = WORD_RX.findall(piece)
                if len(words) < 4:
                    continue
                rx = _rx(words)
                if rx.search(win):
                    continue
                m = rx.search(nob)
                if m:
                    out.append((piece.strip()[:100], 'bracketed insertion of the source'))
    return out
