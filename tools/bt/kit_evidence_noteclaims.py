"""QC 24, part A: the mechanical verifier of the claims of a note (DEC-QC24A-NOTECLAIMS).

A note of an evidence line (and the value.note / value.*.note / value.detail of the line) makes claims about what a source prints: a phrase in quotation marks, a page, a day or an hour that a named report
gives, a place or a name that a passage names. QC 24 found that 13 of its 24 main-sample defects were notes that state what the source does not print ('a loyal gentleman here', 'the first heading of the
page', 'Hagerstown', 'the same page', 'July 3' for a report that prints July 2). Sampling and family fixes did not close that tail, so this module extracts every checkable claim of every note and checks it
against the held texts. Four kinds of claim:

  quote    a phrase in quotation marks (double, or single where the quotation is plainly a quotation) that is neither the line's own quote nor a label of the line's own value: after normalisation (case,
           whitespace, punctuation, line-end hyphenation, OCR-equivalent letters) it must occur in the line's own text (quote, anchors, value strings), in the window of the line's quote in the cited source
           (the report that holds the quote, or 8,000 characters either side), in the text of a report the note cites (R079, OR27-1-R013 ...), or in a held text the group cites. Otherwise the note
           attributes to the source words that no held text prints.                                                                   (NOTE_QUOTE_UNPRINTED)
  page     'p. N' / 'pp. N-M' beside a figure or a quotation that the note attaches to a report (or to the line's own source where the page model is exact): the figure or the phrase must stand on one of the
           cited pages; if it stands on other pages of the report only, the citation is of another page than the passage's. The line's own printed_page is always accepted.          (NOTE_PAGE_OF_CLAIM)
  dayhour  a day ('the 2d', '2 July', 'July 3') or an hour ('9 a. m.') that a sentence of the note attributes to a cited report must be a day or an hour that the held text of that report prints.      (NOTE_DAYHOUR_UNPRINTED)
  name     a place or a person named in a sentence of the form 'the passage / the report / the page names|prints|says X' must occur in the window of the quote, the anchors, the quote or the line's own text.   (NOTE_NAME_UNPRINTED)

Every rule is an error in kit_evidence_qc24a.py and can carry a reasoned waiver (waive_rules). The rules never decide which of two sources is right: they say that a claim of a note is not in the text it is attached to.
CLI:   python -I tools/bt/kit_evidence_noteclaims.py <group>... [--rule CODE] [--limit N]      lists the hits of a group (all groups with --all), one per line."""
import bisect, collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('NOTE_QUOTE_UNPRINTED', 'NOTE_PAGE_OF_CLAIM', 'NOTE_DAYHOUR_UNPRINTED', 'NOTE_NAME_UNPRINTED', 'NOTE_DISTANCE_OF_CLAIM')

# ---------------------------------------------------------------------------------------------------------------------------------- the free text of a line
_NOTE_KEYS = ('note', 'detail')


def note_texts(o):
    """[(path, text)]: the note of the line and every 'note' / 'detail' string inside its value"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(('note', o['note']))

    def walk(x, p):
        if isinstance(x, dict):
            for k, y in x.items():
                if k in _NOTE_KEYS and isinstance(y, str):
                    out.append(('%s.%s' % (p, k), y))
                else:
                    walk(y, '%s.%s' % (p, k))
        elif isinstance(x, list):
            for n, y in enumerate(x):
                walk(y, '%s[%d]' % (p, n))
    if isinstance(o.get('value'), (dict, list)):
        walk(o['value'], 'value')
    return out


def own_strings(o):
    """every string of the line that is not a note: the quote, the anchors, the printed forms of the value (what the line itself prints)"""
    out = []
    if isinstance(o.get('quote'), str):
        out.append(o['quote'])
    for a in o.get('anchor') or []:
        if isinstance(a, dict) and isinstance(a.get('text'), str):
            out.append(a['text'])
    im = o.get('image_read')
    if isinstance(im, dict):
        for k in ('ocr_reading', 'printed_reading'):
            if isinstance(im.get(k), str):
                out.append(im[k])

    def walk(x, key=None):
        if isinstance(x, str):
            if key not in _NOTE_KEYS:
                out.append(x)
        elif isinstance(x, dict):
            for k, y in x.items():
                walk(y, k)
        elif isinstance(x, list):
            for y in x:
                walk(y, key)
    walk(o.get('value'))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the skeleton of a text (case, space, punctuation, hyphenation, OCR letters)
_OCR = str.maketrans({'1': 'l', 'i': 'l', 'j': 'l', '0': 'o', 'c': 'e', '5': 's', 'v': 'u', 'y': 'u'})
_HYPH = re.compile(r'(?<=[A-Za-z])-\s*\n\s*(?=[a-z])|(?<=[A-Za-z])-\s+(?=[a-z])')


def sk(t):
    t = t.translate(K.FOLD)
    t = _HYPH.sub('', t).lower()
    t = re.sub(r'[^a-z0-9]', '', t)
    t = t.replace('rn', 'm').replace('vv', 'w')
    return t.translate(_OCR)


_SKC = collections.OrderedDict()
_SKC_CAP = 160 * 1000 * 1000


def source_raw(sid, declared=None):
    """the text of a held source read from its file (no page or offset model: the cheap view)"""
    rec = K.registry().get(sid) or (declared or {}).get(sid)
    if not rec or not rec.get('local_path'):
        return None
    p = os.path.join(K.ROOT, rec['local_path'])
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


def sk_of(sid, declared=None):
    """skeleton of a whole held source (kept while the total stays under the cap)"""
    if sid in _SKC:
        _SKC.move_to_end(sid)
        return _SKC[sid]
    raw = source_raw(sid, declared)
    if raw is None:
        return None
    v = sk(raw)
    _SKC[sid] = v
    while sum(len(x) for x in _SKC.values()) > _SKC_CAP and len(_SKC) > 1:
        _SKC.popitem(last=False)
    return v


_WORD = re.compile(r'\S+')


def words_sk(text):
    return [(m.start(), sk(m.group())) for m in _WORD.finditer(text)]


def _sim(a, b):
    if a == b:
        return 1.0
    if not a or not b:
        return 0.0
    import difflib
    return difflib.SequenceMatcher(None, a, b).ratio()


def fuzzy_words(piece, text, floor=0.86, skip=2, gap=11):
    """True when the words of the piece align, in order, with words of the text: each word at least 0.6 alike to the next `skip` words of the text (an OCR splitting of a word), the mean at least `floor`;
    one word may follow after a gap of up to `gap` words of the text (a running head, a page number) when it is 0.9 alike"""
    pw = [x for x in (sk(w) for w in piece.split()) if x]
    if len(pw) < 2:
        return False
    tw = [w for _o, w in words_sk(text)]
    tw = [w for w in tw if w]
    first = pw[0]
    n = len(tw)
    for i in range(n):
        if _sim(first, tw[i]) < 0.6:
            continue
        scores = [_sim(first, tw[i])]
        j = i + 1
        ok = True
        gaps = 0
        for w in pw[1:]:
            best = None
            for k in range(j, min(n, j + skip)):
                sc = _sim(w, tw[k])
                if sc >= 0.6:
                    best = (k, sc)
                    break
            if best is None and gaps < 1:
                for k in range(j + skip, min(n, j + gap + 1)):
                    sc = _sim(w, tw[k])
                    if sc >= 0.9:
                        best = (k, sc)
                        gaps += 1
                        break
            if best is None:
                ok = False
                break
            scores.append(best[1])
            j = best[0] + 1
        if ok and sum(scores) / len(scores) >= floor:
            return True
    return False


def approx_end(p, text, k):
    """the index just after the first stretch of `text` that is within k edits of p (Myers' bit-vector algorithm, the search variant, in Python integers), or -1"""
    m = len(p)
    if m == 0:
        return 0
    peq = {}
    for i, ch in enumerate(p):
        peq[ch] = peq.get(ch, 0) | (1 << i)
    mask = (1 << m) - 1
    hi = 1 << (m - 1)
    Pv, Mv, score = mask, 0, m
    for j, ch in enumerate(text):
        Eq = peq.get(ch, 0)
        Xv = Eq | Mv
        Xh = (((Eq & Pv) + Pv) ^ Pv) | Eq
        Ph = Mv | (~(Xh | Pv) & mask)
        Mh = Pv & Xh
        if Ph & hi:
            score += 1
        elif Mh & hi:
            score -= 1
        if score <= k:
            return j + 1
        Ph = (Ph << 1) & mask
        Mh = (Mh << 1) & mask
        Pv = Mh | (~(Xv | Ph) & mask)
        Mv = Ph & Xv
    return -1


def approx_in(p, text, k):
    """True when some stretch of `text` is within k edits (substitutions, insertions, deletions) of p"""
    return approx_end(p, text, k) >= 0


def approx_phrase(p, text, rate=0.15, cap=36, reach=500, floor=0.65):
    """the skeleton of a phrase is within `rate` edits per letter of a stretch of the text (OCR damage). A phrase over `cap` letters is read in pieces of about 16 letters, each found approximately within `reach`
    letters after the one before it; `floor` of the pieces must be found, so that a footnote or a page head between two words (and the piece it cuts) does not break the match, and a clause that the text does not
    print does"""
    if len(p) <= cap:
        return approx_end(p, text, max(2, int(len(p) * rate))) >= 0
    n = max(2, len(p) // 16)
    size = -(-len(p) // n)
    pieces = [p[i:i + size] for i in range(0, len(p), size)]
    # the first piece that is found anchors the chain
    for first in range(0, min(3, len(pieces))):
        pos = 0
        e = approx_end(pieces[first], text, max(2, int(len(pieces[first]) * rate)))
        if e < 0:
            continue
        pos = e
        found = 1
        for pc in pieces[first + 1:]:
            e = approx_end(pc, text[pos:pos + reach + size], max(2, int(len(pc) * rate)))
            if e >= 0:
                found += 1
                pos += e
        if found / (len(pieces) - first) >= floor and found >= 2:
            return True
    return False


def approx_near_chunks(p, text, per_chunk=24):
    """the phrase is within the edit bound of a stretch of a whole source that is found by one of its chunks (8 to 10 letters, exact): the neighbourhood of each place where a chunk stands is read approximately"""
    if len(p) < 24:                                                              # a short phrase is found exactly or not at all in a whole source: an approximate reading of 19 letters matches by chance
        return False
    c = 8 if len(p) < 48 else 10
    span = int(len(p) * 1.3) + 12
    for i in range(0, len(p) - c + 1, c):
        ch = p[i:i + c]
        pos = text.find(ch)
        n = 0
        while pos >= 0 and n < per_chunk:
            n += 1
            lo = max(0, pos - i - span // 4)
            if approx_phrase(p, text[lo:lo + span + i], rate=0.09):
                return True
            pos = text.find(ch, pos + 1)
    return False


def chunk_cover(p, text, reach=420, floor=0.85):
    """True when the skeleton p of a phrase is covered, chunk by chunk, by a stretch of the skeleton of a text: the chunks (8 to 10 letters) follow one another in the text, each within `reach` letters of the one before, and at
    least `floor` of them are there. A running head or a page number between two chunks, a hyphenation, one damaged letter per chunk do not break the match; a word that the text does not print does."""
    if len(p) < 8:
        return p in text
    c = 8 if len(p) < 48 else 10
    chunks = [p[i:i + c] for i in range(0, len(p), c)]
    if len(chunks[-1]) < 4 and len(chunks) > 1:
        last = chunks.pop()
        chunks[-1] += last
    n = len(chunks)
    for first in (0, 1):
        if first >= n or (first == 1 and n < 3):
            break
        pos = text.find(chunks[first])
        tries = 0
        while pos >= 0 and tries < 300:
            tries += 1
            found, at = 1, pos + len(chunks[first])
            for ch in chunks[first + 1:]:
                k = text.find(ch, at, at + reach)
                if k >= 0:
                    found += 1
                    at = k + len(ch)
            if found / (n - first) >= floor and found >= 2 and (found == n - first or found >= 3):
                return True
            pos = text.find(chunks[first], pos + 1)
    return False


# ---------------------------------------------------------------------------------------------------------------------------------- phrases
_QUOTE = re.compile(r"""(?:(?<=[\s(\[;:,])|^)"([^"\n]{6,300}?)"(?=[\s,;:.)\]?!]|$)|(?:(?<=[\s(\[;:,])|^)'([^'\n]{6,300}?)'(?=[\s,;:.)\]?!]|$)""")


def phrases(t):
    """[(start, end, [pieces])] of the quotations of a note; a piece is a run of 2 or more words between ellipses and square brackets"""
    out = []
    for m in _QUOTE.finditer(t):
        q = m.group(1) or m.group(2)
        q2 = re.sub(r'\[[^\]]*\]', '...', q)
        pieces = [x.strip(" .,;:!?") for x in re.split(r'\.\.\.|\u2026', q2)]
        pieces = [x for x in pieces if len(x.split()) >= 2 and len(re.sub(r'[^A-Za-z]', '', x)) >= 6]
        if pieces:
            out.append((m.start(), m.end(), pieces))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the texts
_RECS = {}


def or27_records(part):
    if part not in _RECS:
        import or27_find as F
        P = F.get_part(part)
        _RECS[part] = ({r['id']: r for r in P.records}, P)
    return _RECS[part]


def report_text(part, rid):
    recs, P = or27_records(part)
    r = recs.get('OR27-%d-%s' % (part, rid)) or recs.get(rid)
    if not r:
        return None
    return P.text[r['start_offset']:r['end_offset']], r


_CITE = re.compile(r"(?:OR27-(\d)-R(\d{3})|\bR(\d{3})\b)")
_CITE_P = re.compile(r"(?:OR27-(\d)-R(\d{3})|OR27-(\d)(?!-R)|\bR(\d{3})\b)[^;()'\"]{0,40}?\bpp?\. ?(\d{1,4})(?:\s?(?:[-\u2013]|to)\s?(\d{1,4}))?")


def cited_reports(t, default_part=None):
    """[(part, 'R079')] of the Official Records reports that a text names"""
    out = []
    for m in _CITE.finditer(t):
        part = int(m.group(1)) if m.group(1) else default_part
        rid = m.group(2) or m.group(3)
        out.append((part, 'R' + rid))
    return out


def part_of_report(rid):
    """the part (1, 2, 3) of a report id named without its part: R079 of part 1 or R427 of part 2, by the index"""
    found = []
    for part in (1, 2, 3):
        try:
            recs, _P = or27_records(part)
        except Exception:
            continue
        if 'OR27-%d-%s' % (part, rid) in recs:
            found.append(part)
    return found


class Ctx:
    """the texts a line's note can quote: built once per line"""

    def __init__(self, o, src, start, end, lines=None, declared=None):
        self.o, self.src, self.start, self.end = o, src, start, end
        self.lines = lines or {}
        self.declared = declared or {}
        self._win = None
        self._own = None

    def own_sk(self):
        if self._own is None:
            self._own = sk(' '.join(own_strings(self.o)))
        return self._own

    def window_sk(self):
        """skeleton of the window of the quote: the report (or section) that holds it and 8,000 characters either side, and 1,500 around each anchor"""
        if self._win is None:
            raw = self.src.raw if self.src is not None else ''
            spans = []
            if isinstance(self.start, int):
                s, e = self.start, self.end if isinstance(self.end, int) else self.start
                spans.append((max(0, s - 8000), e + 8000))
                try:
                    rid, rs, re_ = self.src.record_at(s)
                    if rid is not None and isinstance(rs, int):
                        spans.append((rs, re_))
                except Exception:
                    pass
            for a in self.o.get('anchor') or []:
                if isinstance(a, dict) and isinstance(a.get('offset'), int):
                    spans.append((max(0, a['offset'] - 1500), a['offset'] + 1500))
            spans.sort()
            merged = []
            for a, b in spans:
                if merged and a <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], b)
                else:
                    merged.append([a, b])
            self._win = ' '.join(sk(raw[a:b]) for a, b in merged)
        return self._win

    def source_ids(self):
        """the cited source first, then every source the group cites or declares"""
        sids = []
        sid = self.o.get('source_id')
        if sid:
            sids.append(sid)
        for l in self.lines.values():
            s2 = l.get('source_id') if isinstance(l, dict) else None
            if s2 and s2 not in sids:
                sids.append(s2)
        for s2 in self.declared:
            if s2 not in sids:
                sids.append(s2)
        for s2 in list(sids):                                                    # the other volumes of a series that the group cites (SHSP-04 and -05: SHSP-06): a note names the volume it quotes
            m = re.match(r'^(.+)-(\d{1,3})$', s2)
            if m and not s2.startswith('OR'):
                for k2 in K.registry():
                    if re.match(r'^%s-\d{1,3}$' % re.escape(m.group(1)), k2) and k2 not in sids:
                        sids.append(k2)
        return sids

    def window_text(self):
        """the raw text of the window of the quote (see window_sk), for the approximate reading: the report (or section) that holds the quote, or 8,000 characters either side, and the anchors"""
        if getattr(self, '_wt', None) is None:
            raw = self.src.raw if self.src is not None else ''
            s = self.start if isinstance(self.start, int) else 0
            lo, hi = max(0, s - 8000), s + 8000
            try:
                rid, rs, re_ = self.src.record_at(s)
                if rid is not None and isinstance(rs, int) and re_ - rs < 400000:
                    lo, hi = min(lo, rs), max(hi, re_)
            except Exception:
                pass
            self._wt = raw[lo:hi] + ' ' + ' '.join(a.get('text', '') for a in self.o.get('anchor') or [] if isinstance(a, dict))
        return self._wt

    def in_any_source_chunks(self, piece_sk, note=''):
        extra = []
        for tok in re.findall(r"[A-Za-z][A-Za-z0-9]*(?:[-:][A-Za-z0-9]+)+", note or ''):
            if (tok in K.registry() or tok in self.declared) and tok not in extra:
                extra.append(tok)
        for sid in self.source_ids() + extra:
            v = sk_of(sid, self.declared)
            if v is not None and (chunk_cover(piece_sk, v) or approx_near_chunks(piece_sk, v)):
                return sid
        return None

    def in_any_source(self, piece_sk, note=''):
        extra = []
        for tok in re.findall(r"[A-Za-z][A-Za-z0-9]*(?:[-:][A-Za-z0-9]+)+", note or ''):
            if (tok in K.registry() or tok in self.declared) and tok not in extra:
                extra.append(tok)
        for sid in self.source_ids() + extra:
            v = sk_of(sid, self.declared)
            if v is not None and piece_sk in v:
                return sid
        return None


# ---------------------------------------------------------------------------------------------------------------------------------- (a) a quotation of a note
_SCANWORD = re.compile(r"\b(?:scan|scanned|OCR|text layer|the page prints|page prints|misread|misprint\w*|damaged|garbled)\b", re.I)


def cited_page_texts(t):
    """[text] of the pages of the Official Records that a note cites ('OR27-2 p. 288', 'R424 p. 284'), for the approximate reading of a damaged line"""
    out = []
    for cm in _CITE_P.finditer(t):
        part = int(cm.group(1) or cm.group(3) or 0) or None
        rid = cm.group(2) or cm.group(4)
        lo = int(cm.group(5))
        hi = int(cm.group(6)) if cm.group(6) else lo
        if hi < lo or hi - lo > 6:
            continue
        if rid:
            for pp in ([part] if part else part_of_report('R' + rid)):
                per = page_text(pp, 'R' + rid, None)
                for pg in range(lo, hi + 1):
                    if per and pg in per:
                        out.append(per[pg])
        elif part:
            lm = or27_pages(part)
            if not lm:
                continue
            leaves = lm.rec['leaves']
            for k, (_leaf, st, pg) in enumerate(leaves):
                if isinstance(pg, int) and lo <= pg <= hi:
                    out.append(lm_text(part, st, leaves[k + 1][1] if k + 1 < len(leaves) else st + 6000))
    return out


def quote_findings(o, cx, ts):
    out = []
    for path, t in ts:
        for a, b, pieces in phrases(t):
            near = t[max(0, a - 200):b + 200]
            for pc in pieces:
                p = sk(pc)
                if len(p) < 8:
                    continue
                if p in cx.own_sk() or p in cx.window_sk():
                    continue
                if _SCANWORD.search(near):                                      # the note says that it quotes the scan (or what the text layer damages): an image reading, not a reading of the text layer
                    continue
                if any(p in sk(r[0]) for r in (report_text(part or pp, rid) for part, rid in cited_reports(t, None) for pp in (part_of_report(rid) or [None]) if (part or pp)) if r):
                    continue
                if cx.in_any_source(p, t):
                    continue
                if fuzzy_words(pc, cx.window_text()) or fuzzy_words(pc, ' '.join(own_strings(o))):
                    continue
                if chunk_cover(p, cx.window_sk()) or chunk_cover(p, cx.own_sk()):
                    continue
                cpt = cited_page_texts(t)
                if any(fuzzy_words(pc, pt) or chunk_cover(p, sk(pt)) for pt in cpt):
                    continue
                if approx_phrase(p, cx.window_sk()) or approx_phrase(p, cx.own_sk()) or any(approx_phrase(p, sk(pt)) for pt in cpt):
                    continue
                if cx.in_any_source_chunks(p, t):
                    continue
                out.append(('NOTE_QUOTE_UNPRINTED', "%s quotes %r, and no held text of the line's source, of the reports it cites or of the group's sources prints those words (after case, spacing, punctuation, hyphenation and OCR letters are set aside): "
                            "a note puts in quotation marks only words that a source prints; say what the source prints, or drop the quotation marks" % (path, pc[:90])))
                return out
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- pages
def or27_pages(part):
    import kit_or27_leafmap as L
    return L.load(part)


def page_text(part, rid, pages):
    """(text of the cited pages of a report, text of the report outside them, {page: text}) for the report of the Official Records"""
    got = report_text(part, rid)
    if not got:
        return None
    text, r = got
    lm = or27_pages(part)
    if not lm:
        return None
    base = r['start_offset']
    per = collections.defaultdict(str)
    leaves = lm.rec['leaves']
    starts = lm.starts
    i = max(0, bisect.bisect_right(starts, base) - 1)
    while i < len(leaves) and leaves[i][1] < r['end_offset']:
        lo = max(base, leaves[i][1])
        hi = min(r['end_offset'], leaves[i + 1][1] if i + 1 < len(leaves) else r['end_offset'])
        pg = leaves[i][2]
        if isinstance(pg, int) and lo < hi:
            per[pg] += ' ' + lm_text(part, lo, hi)
        i += 1
    return per


_PT = {}


def lm_text(part, lo, hi):
    import or27_find as F
    return F.get_part(part).text[lo:hi]


_FIG = re.compile(r'(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d{2,4})(?![\d]|,\d)')


def figures(clause, exclude=()):
    out = []
    for m in _FIG.finditer(clause):
        s = m.group(1)
        v = int(s.replace(',', ''))
        if 1861 <= v <= 1865 and ',' not in s:
            continue
        if s in exclude or str(v) in exclude:
            continue
        if re.search(r'\bOR$|\bSer\.? ?[IVX]+, ?(?:vol\.? ?)?$', clause[max(0, m.start() - 8):m.start()]):
            continue
        before = clause[max(0, m.start() - 12):m.start()].lower()
        after = clause[m.end():m.end() + 14].lower()
        if re.match(r'[^()]{0,24}\(\s*\d[\d,]*\s*\+', clause[m.end():m.end() + 40]) or re.search(r'(?:sum of|total of|adds? to|adding|makes|equals?)\s*$', clause[max(0, m.start() - 12):m.start()]):
            continue
        if re.search(r'(?:july|june|august|may|sept\w*|p\.|pp\.|pdf|leaf|offset|vol\.|\br|or27-\d-r|no\.|chapter|ch\.|series)\s*$', before):
            continue
        if re.match(r'\s*(?:july|june|august|a\. ?m|p\. ?m|o.clock|th |d |st |nd |rd |per ?cent|%|miles?|yards?|paces)', after):
            continue
        if re.match(r'(?:th|st|nd|rd|d)\b', after):
            continue
        out.append(s)
    return out


def fig_on(text, s):
    digits = s.replace(',', '')
    if len(digits) >= 4:
        rx = r'(?<![\d])' + r'[,. ]?\s?'.join(re.escape(digits[i]) for i in range(len(digits)))
        rx = r'(?<![\d])' + re.escape(digits[:-3]) + r'[,. ]?\s?' + re.escape(digits[-3:]) + r'(?!\d)'
    else:
        rx = r'(?<![\d,.])' + re.escape(digits) + r'(?![\d])'
    return re.search(rx, text) is not None


_SENT_END = re.compile(r"(?<![\bA-Z])(?<!\bp)(?<!\bpp)(?<!\ba)(?<!\bm)(?<!\bLieut)(?<!\bCol)(?<!\bGen)(?<!\bCapt)(?<!\bMaj)(?<!\bno)(?<!\bSt)(?<!\bvol)(?<!\bMr)(?<!\bDr)(?<!\bJr)\. (?=[A-Z\"'(])|; ")


def sentence_bounds(t, pos):
    """[start, end) of the sentence of t that holds pos; sentences end at '. ' before a capital, and at ';'"""
    s = 0
    e = len(t)
    for m in _SENT_END.finditer(t):
        if m.end() <= pos:
            s = m.end()
        elif m.start() >= pos:
            e = m.start()
            break
    return s, e


def page_findings(o, cx, ts):
    out = []
    own_pp = set()
    pp = o.get('printed_page')
    ppe = o.get('printed_page_end')
    if isinstance(pp, int):
        own_pp.add(pp)
    elif isinstance(pp, str):
        m = re.match(r'^(\d+)-(\d+)$', pp)
        if m:
            own_pp.update(range(int(m.group(1)), int(m.group(2)) + 1))
    if isinstance(ppe, int):
        own_pp.add(ppe)
    for path, t in ts:
        for cm in _CITE_P.finditer(t):
            part = int(cm.group(1) or cm.group(3) or 0) or None
            rid = cm.group(2) or cm.group(4)
            if not rid:
                continue
            rid = 'R' + rid
            lo = int(cm.group(5))
            hi = int(cm.group(6)) if cm.group(6) else lo
            if hi < lo or hi - lo > 8:
                continue
            cited = set(range(lo, hi + 1))
            end_cite = cm.end()
            ex = re.match(r'((?:\s?(?:,|and|&)\s?\d{1,4}(?:\s?[-\u2013]\s?\d{1,4})?)+)', t[cm.end():])
            hedge = re.match(r'\s+or\s+(\d{1,4})\b', t[cm.end():])
            if hedge:                                                            # 'p. 183 or 182': the second page is not a figure of the claim
                end_cite = cm.end() + hedge.end()
                cited_x = {int(hedge.group(1))}
            else:
                cited_x = set()
            if ex:                                                               # 'pp. 367, 370': more pages of the same report
                end_cite = cm.end() + ex.end()
                for a2 in re.finditer(r'(\d{1,4})(?:\s?[-\u2013]\s?(\d{1,4}))?', ex.group(1)):
                    x1 = int(a2.group(1))
                    x2 = int(a2.group(2)) if a2.group(2) else x1
                    if x1 <= x2 <= x1 + 8:
                        cited.update(range(x1, x2 + 1))
            if cited & own_pp:
                continue
            parts = [part] if part else part_of_report(rid)
            if len(parts) != 1:
                continue
            per = page_text(parts[0], rid, cited)
            if not per:
                continue
            if not (set(per) & cited):
                continue                                  # the cited page is not a page of that report: another rule's business (the citation of the report itself)
            s, e = sentence_bounds(t, cm.start())
            clause = t[s:cm.start()]
            # the quotation or the figure the citation is attached to: the clause before the citation, back to a parenthesis that opens the citation's own group
            k = clause.rfind('(')
            if 0 <= k and len(clause) - k < 120 and not re.search(r'\b\d', clause[k:]):
                clause = clause[:k]
            after = t[end_cite:e]
            after = re.split(r'[;.]|, (?:so|and|which|but)\b', after)[0][:90] if not re.match(r'\s*[;.]', after) else ''
            excl = {str(x) for x in cited} | {str(x) for x in own_pp} | {str(x) for x in cited_x}
            toks = figures(clause, exclude=excl) + figures(after, exclude=excl)
            if not toks:
                continue
            on_cited = ' '.join(per[x] for x in cited if x in per)
            if any(fig_on(on_cited, f) for f in toks):
                if cited_x and all(x in per for x in cited_x) and not any(fig_on(' '.join(per[x] for x in cited_x), f) for f in toks):
                    out.append(('NOTE_PAGE_OF_CLAIM', "%s names two pages of %s ('p. %d or %d') for %s, which the held text prints on p. %s only: a row is on one page, cite it"
                                % (path, rid, lo, min(cited_x), ', '.join(toks[:3]), '-'.join(sorted({str(lo), str(hi)}, key=int)))))
                    return out
                continue
            elsewhere = {}
            for f in toks:
                pgs = sorted(x for x, tx in per.items() if x not in cited and fig_on(tx, f))
                if pgs:
                    elsewhere[f] = pgs
            if len(elsewhere) == len(toks):
                f0 = toks[0]
                out.append(('NOTE_PAGE_OF_CLAIM', "%s cites %s p. %s for %s, which the held text of that report prints at p. %s and not on the cited page: cite the page on which it stands"
                            % (path, rid, '-'.join(sorted({str(lo), str(hi)}, key=int)), ', '.join(toks[:3]), ', '.join(str(x) for x in elsewhere[f0][:4]))))
                return out
    return out


_CITE_SRC = re.compile(r"\b([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+)\s*,?\s*pp?\. ?(\d{1,4})(?:\s?[-\u2013]\s?(\d{1,4}))?")


def source_page_findings(o, cx, ts):
    """'<source id> p. N' beside a quotation: the words stand on that page of the line's own source (where the page model of the source is exact)"""
    out = []
    sid = o.get('source_id')
    if cx.src is None or not sid or sid.startswith('OR27'):
        return out
    for path, t in ts:
        for cm in _CITE_SRC.finditer(t):
            if cm.group(1) != sid:
                continue
            lo = int(cm.group(2))
            hi = int(cm.group(3)) if cm.group(3) else lo
            if hi < lo or hi - lo > 6:
                continue
            tail = t[cm.end():cm.end() + 14]
            lead = re.match(r"[\s):,;]*", tail).end()
            qs = [(a, b, pc) for a, b, pc in phrases(t[cm.end():cm.end() + 400]) if a - 0 <= lead + 8 + 2]
            if not qs:
                continue
            a, b, pieces = qs[0]
            cited = set(range(lo, hi + 1))
            pg_own = o.get('printed_page')
            if isinstance(pg_own, int) and pg_own in cited:
                continue
            if isinstance(pg_own, str) and re.match(r'^(\d+)-(\d+)$', pg_own):
                x, y = re.match(r'^(\d+)-(\d+)$', pg_own).groups()
                if cited & set(range(int(x), int(y) + 1)):
                    continue
            pieces = [x for x in pieces if len(x.split()) >= 3]
            if not pieces:
                continue
            piece = max(pieces, key=len)
            try:
                hits = cx.src.locate(piece, limit=20)
            except Exception:
                continue
            near = [h for h in hits if isinstance(cx.start, int) and abs(h['start'] - cx.start) <= 60000]
            pages = set()
            for h in near:
                pg = cx.src.page_at(h['start'])[0]
                pg2 = cx.src.page_at(max(h['start'], h['end'] - 1))[0]
                for x in (pg, pg2):
                    if isinstance(x, int):
                        pages.add(x)
            if near and pages and not (pages & cited):
                out.append(('NOTE_PAGE_OF_CLAIM', "%s quotes %r and cites it at %s p. %s, but the held text prints those words at p. %s: cite the page on which the passage stands"
                            % (path, piece[:60], sid, '-'.join(sorted({str(lo), str(hi)}, key=int)), ', '.join(str(x) for x in sorted(pages)))))
                return out
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- (c) days and hours that a note attributes to a report
_ORD = r'(\d{1,2})(?:st|nd|rd|th|d)\b(?!\s+(?:[A-Z]|regiment|battery|corps|division|brigade|infantry|cavalry|artillery|volunteers|militia))'
_DAY_RX = (re.compile(r'\bJuly,? (\d{1,2})\b(?!\s?(?:a\.|p\.|o))'), re.compile(r'\b(\d{1,2}) July\b'), re.compile(r'\b' + _ORD), re.compile(r'\b(\d{1,2})\s*(?:d|st|nd|rd|th) (?:of )?July\b'))
_DAY_LIST = re.compile(r'\b(?:July|Jul\.?|the) (\d{1,2})(?:st|nd|rd|th|d)?((?:\s?(?:,|and|to|&|-)\s?\d{1,2}(?:st|nd|rd|th|d)?)+)')
_HOUR_RX = re.compile(r"\b(\d{1,2})(?:[.:](\d{2}))?\s*([ap])\.? ?m\b|\b(\d{1,2})(?:[.:](\d{2}))? ?o.? ?clock\b", re.I)


def day_hour_tokens(t):
    t = ' '.join(t.translate(K.FOLD).split())
    t = re.sub(r'\b[Il]st\b', '1st', t)
    t = re.sub(r'\b(July|June) [lIi]\b', r'\1 1', t)
    t = re.sub(r'\b(\d)cl\b', r'\1d', t)
    d = set()
    for rx in _DAY_RX:
        for m in rx.finditer(t):
            n = int(m.group(1))
            if 1 <= n <= 31:
                d.add(('d', n))
    for m in re.finditer(r'\b([JI][a-z]{2,4})\.?,? (\d{1,2})\b', t):                 # 'Juhj 2.' for 'July 2.': a month that the text layer damages
        if m.group(1).lower() not in ('june', 'jun') and _sim(m.group(1).lower(), 'july') >= 0.5 and 1 <= int(m.group(2)) <= 31:
            d.add(('d', int(m.group(2))))
    for m in _DAY_LIST.finditer(t):                                              # 'July 2 and 3', 'the 2d and 3d'
        for x in re.findall(r'\d{1,2}', m.group(2)):
            if 1 <= int(x) <= 31:
                d.add(('d', int(x)))
    h = set()
    for m in _HOUR_RX.finditer(t):
        if m.group(1):
            h.add(('h', int(m.group(1)), int(m.group(2) or 0), m.group(3).lower()))
        else:
            h.add(('h', int(m.group(4)), int(m.group(5) or 0), 'o'))
    return d, h


_ATTR = re.compile(r"\b(?:prints?|puts?|gives?|has|have|dates?|says?|names?|states?|reads?|heads?|records?|places?|writes?|describes?|shows?|counts?|calls?)\b", re.I)
_OWN = re.compile(r"\b(?:as_of|is read as|the line carries|the line stands|the line takes|no day|not stated|not printed|(?:gives|prints|names|has) no day)\b", re.I)


def dayhour_findings(o, cx, ts):
    """a day or an hour that a sentence of the note gives, outside quotation marks, after a verb of saying, as the content of a cited report: it must be one that the report prints"""
    out = []
    for path, t in ts:
        seen = set()
        for cm in _CITE.finditer(t):
            s, e = sentence_bounds(t, cm.start())
            if (s, e) in seen:
                continue
            seen.add((s, e))
            sent = t[s:e]
            reps = [(p or None, r) for p, r in cited_reports(sent, None)]
            va = _ATTR.search(sent)
            if not reps or not va:
                continue
            tail = re.split(r'\(| \[|, so |, and the |: |, which |, hence |, therefore |\b(?:no|not|nor|neither|never|without|nothing)\b', sent[va.end():])[0]
            tail = re.sub(r"'[^'\n]{3,}'|\"[^\"\n]{3,}\"", ' ', tail)           # a quotation is read by the quote rule
            tail = re.sub(_CITE.pattern + r'|\bpp?\. ?\d+|\([^)]*\)', ' ', tail)
            sd, sh = day_hour_tokens(tail)
            nxt = t[e:e + 160]                                                                # the sentence after may say that the report gives the day in no words
            if not (sd or sh) or _OWN.search(sent) or re.search(r'\b(?:gives|prints|names|has) no day\b', nxt, re.I):
                continue
            texts = []
            for part, rid in reps:
                for pp in ([part] if part else part_of_report(rid)):
                    got = report_text(pp, rid)
                    if got:
                        texts.append(got[0])
            if not texts:
                continue
            d, h = set(), set()
            for tx in texts:
                a2, b2 = day_hour_tokens(tx)
                d |= a2
                h |= b2
            miss_d = sorted(x for x in sd if x not in d)
            miss_h = sorted(x for x in sh if x not in h and not any(y[1] == x[1] and y[3] == x[3] for y in h))
            if miss_d or miss_h:
                toks = ['the %dd' % x[1] if x[1] in (2, 3) else 'day %d' % x[1] for x in miss_d] + ['%d%s %s. m.' % (x[1], '.%02d' % x[2] if x[2] else '', x[3]) if x[3] in 'ap' else "%d o'clock" % x[1] for x in miss_h]
                out.append(('NOTE_DAYHOUR_UNPRINTED', "%s gives %s as what %s prints, and the held text of that report has no such day or hour: say what the report prints"
                            % (path, ', '.join(toks), ', '.join(sorted({r for _p, r in reps})))))
                return out
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- (d) a place or a name that a note says the passage names
_NAMES_VERB = re.compile(r"(?i:\b(?:the (?P<subj>passage|report|page|source|text|volume|sentence|dispatch|paragraph|letter|heading)|it) (?:\w+ )?(?:names|prints|says|gives|puts|calls|mentions)\b\s+(?:(?:the|a|an|that|Col\.|Colonel|Capt\.|Captain|Gen\.|General|Lieut\.|Lieutenant|Maj\.|Major|town|place|village|city|field|hill|house|of) )*)(?P<name>[A-Z][a-z]{3,}\b[^.;:]{0,60})")
_NAMES_ROLE = re.compile(r"\b(?:an?|the) ([A-Z][a-z]{3,}(?: [A-Z][a-z]{3,})?) (?:informant|correspondent|dispatch|witness|writer|letter|scout|deserter|prisoner)\b")
_STOP = set('''the a an of in on at to by for from and or but with without as is are was were be been it its this that these those which who whom whose not no nor july june august may april march september october november december
monday tuesday wednesday thursday friday saturday sunday first second third fourth fifth sixth seventh eighth ninth tenth day days night morning evening noon afternoon east west north south
army corps division brigade regiment battalion battery company infantry cavalry artillery volunteers militia state states united america american confederate union federal rebel rebels general colonel lieutenant
major captain sergeant private chaplain surgeon adjutant colonel colonel's report reports official records series part chapter page pages note quote anchor line unit units line's
maryland pennsylvania virginia ohio york jersey massachusetts michigan wisconsin indiana illinois carolina georgia alabama florida mississippi texas maine vermont hampshire connecticut delaware'''.split())


def name_tokens(s):
    out = []
    for m in re.finditer(r"\b([A-Z][a-z]{3,})\b", s):
        w = m.group(1)
        if w.lower() in _STOP or m.start() == 0:
            continue
        out.append(w)
    return out


def tight_window_sk(cx, radius=700):
    """skeleton of the raw text within `radius` characters of the quote of the line, with the anchors and the quote"""
    raw = cx.src.raw if cx.src is not None else ''
    s = cx.start if isinstance(cx.start, int) else 0
    e = cx.end if isinstance(cx.end, int) else s
    return sk(raw[max(0, s - radius):e + radius] + ' ' + ' '.join(own_strings(cx.o)))


def name_findings(o, cx, ts):
    """a place or a name that a note attributes to the passage (after 'the passage names ...', or in 'a Hagerstown informant'): it is in the quote, the anchors, or the text within 700 characters of the quote
    (or, where the sentence cites a report of the Official Records, in that report)"""
    out = []
    tw = None
    for path, t in ts:
        t2 = re.sub(r"'[^'\n]{3,}'|\"[^\"\n]{3,}\"", ' ', t)       # a quoted phrase is read by the quote rule
        cands = []
        role_only = {}
        for m in _NAMES_VERB.finditer(t2):
            if re.match(r"\s*(?:no|not|neither|nothing|none|only the)\b", m.group('name'), re.I) or re.search(r"\b(?:not|never|nor|neither|or)\s*$", t2[max(0, m.start() - 12):m.start()]):
                continue
            if re.search(r'\bby (?:the )?(?:context|heading|anchor|report heading)', t2[m.start():m.end() + 80]):
                continue
            wide = (m.group('subj') or '').lower() in ('report', 'heading', 'source', 'volume', 'text')
            for w0 in name_tokens(' ' + m.group('name')):
                role_only[w0] = False
            cands += [(w, m.start(), wide) for w in name_tokens(' ' + re.split(r'\(| \[|, so |, and the |: |, which |, hence |, therefore |, but ', m.group('name'))[0])]
        for m in _NAMES_ROLE.finditer(t2):
            cands += [(w, m.start(), False) for w in name_tokens(' ' + m.group(1))]
        for w, pos, wide in cands:
            pw = sk(w)
            if pw.endswith('s') and len(pw) > 5:
                pw = pw[:-1]
            s0, e0 = sentence_bounds(t2, pos)
            reps = cited_reports(t2[s0:e0], None)
            if reps:
                texts = []
                for part, rid in reps:
                    for pp in ([part] if part else part_of_report(rid)):
                        got = report_text(pp, rid)
                        if got:
                            texts.append(got[0])
                if texts:
                    if any(pw in sk(x) for x in texts) or pw in cx.own_sk():
                        continue
                    out.append(('NOTE_NAME_UNPRINTED', "%s says that the report names %s, and the held text of the report it cites does not print it: a note names only what the source prints" % (path, w)))
                    return out
            if wide and pw in cx.window_sk():
                continue
            if role_only.get(w) is False and pw in tight_window_sk(cx, 3000):          # 'the passage names X': the passage may run over a few pages of the volume
                continue
            if tw is None:
                tw = tight_window_sk(cx)
            if pw in tw:
                continue
            out.append(('NOTE_NAME_UNPRINTED', "%s names %s as the passage's, and neither the quote, the anchors nor the 700 characters around the quote print it: a note names only what the source prints" % (path, w)))
            return out
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- (e) how far a passage stands from the quote
_DIST = re.compile(r"(?<!the )(?P<hedge>about |some |roughly |nearly |over |almost )?(?P<n>\d{1,3}(?:,\d{3})+|\d{2,6})(?: to (?P<n2>\d{1,3}(?:,\d{3})+|\d{2,6}))? characters (?P<dir>before|after) (?:the (?:quote|quotation|sentence|passage|figure)|it)\b", re.I)
_PAGES = re.compile(r"\b(?P<n>one|two|three|four|five|\d) pages? (?P<dir>before|after)\b", re.I)
_NUMW = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}


def _flex(phrase):
    ws = [re.escape(w) for w in re.sub(r'\[[^\]]*\]', ' ', phrase).replace('\u2019', "'").split() if w]
    return re.compile(r'[\s\-]*'.join(ws), re.I) if len(ws) >= 2 else None


def _phrase_for(t, m):
    """the quotation that the distance clause `m` is about: the one that follows it directly ("begins 480 characters before it ('words')"), or the one before it with at most three plain words between"""
    after = re.match(r"\s*\(?\s*(?:'([^'\n]{8,300}?)'|\"([^\"\n]{8,300}?)\")", t[m.end():m.end() + 330])
    if after and t[m.end():m.end() + after.start() + 12].lstrip().startswith(('(', "'", '"')):
        return after.group(1) or after.group(2)
    base = max(0, m.start() - 340)
    best = None
    for a, b, _pieces in phrases(t[base:m.start()]):
        best = (base + a, base + b)
    if best is None:
        return None
    gap = t[best[1]:m.start()]
    if re.search(r'[.;:]\s|\b(?:and|but|next|then|names|prints)\b', gap) or len(gap) > 70 or len(re.findall(r"[A-Za-z]+", gap)) > 3:
        return None
    return t[best[0] + 1:best[1] - 1]


def distance_findings(o, cx, ts):
    """'<quoted words> (about 5,300 characters before the quote)': the words stand before (after) the quote of the line, about that far from it (an anchor of the line is read at its own offset)"""
    out = []
    if cx.src is None or not isinstance(cx.start, int):
        return out
    raw = cx.src.raw
    s0, e0 = cx.start, (cx.end if isinstance(cx.end, int) else cx.start)
    anch = [a for a in o.get('anchor') or [] if isinstance(a, dict) and isinstance(a.get('offset'), int) and isinstance(a.get('text'), str)]
    for path, t in ts:
        for mw in re.finditer(r"the (?P<n>\d{1,3}(?:,\d{3})+|\d{3,6}) characters (?P<dir>before|after) the (?:quote|quotation|sentence) (?:name|print|give|date)s? only (?P<what>[^.;,)]{1,50})", t, re.I):
            n = int(mw.group('n').replace(',', ''))
            seg = raw[max(0, s0 - n):s0] if mw.group('dir').lower() == 'before' else raw[e0:e0 + n]
            days, _h = day_hour_tokens(seg)
            claimed, _h2 = day_hour_tokens(mw.group('what'))
            extra = sorted(d for d in days if d not in claimed)
            if claimed and extra:
                out.append(('NOTE_DISTANCE_OF_CLAIM', "%s says that the %d characters %s the quote name only %s, and that text also prints the day%s (of the month) %s: a window that names more days is not 'only' one"
                            % (path, n, mw.group('dir').lower(), mw.group('what').strip()[:30], 's' if len(extra) > 1 else '', ', '.join(str(d[1]) for d in extra[:6]))))
                return out
        for m in list(_DIST.finditer(t)) + list(_PAGES.finditer(t)):
            ph = _phrase_for(t, m)
            if not ph or len(ph) < 12:
                continue
            is_pages = m.re is _PAGES
            if is_pages:
                n = _NUMW.get(m.group('n').lower()) or int(m.group('n'))
                lo, hi = n * 1500, n * 4500
                exact = False
            else:
                n = int(m.group('n').replace(',', ''))
                n2 = int(m.group('n2').replace(',', '')) if m.group('n2') else n
                exact = not m.group('hedge') and not m.group('n2')
                lo, hi = min(n, n2), max(n, n2)
                tol = max(25, int(0.03 * hi)) if exact else max(300, int(0.2 * hi))
                lo, hi = lo - tol, hi + tol
            before = m.group('dir').lower() == 'before'
            occ = []
            pn = sk(ph)
            for a in anch:
                if len(pn) >= 8 and (pn in sk(a['text']) or sk(a['text']) in pn):
                    occ.append((a['offset'], a['offset'] + len(a['text'])))
            if not occ:
                rx = _flex(ph)
                if rx is None:
                    continue
                w = max(3 * hi, 4000)
                seg_lo = max(0, s0 - w)
                for mm in rx.finditer(raw[seg_lo:e0 + w]):
                    occ.append((seg_lo + mm.start(), seg_lo + mm.end()))
            if not occ:
                continue
            ok = False
            dirs_ok = False
            for a, b in occ:
                if before and b <= s0 + 2:
                    dirs_ok = True
                    ds = (s0 - a, s0 - b, e0 - a, e0 - b)
                elif not before and a >= e0 - 2:
                    dirs_ok = True
                    ds = (a - e0, b - e0, a - s0, b - s0)
                else:
                    continue
                if any(lo <= d <= hi for d in ds):
                    ok = True
                    break
            if ok:
                continue
            if len(pn) >= 8:                                                      # the words are damaged in the text layer: read the expected region approximately before saying that they are elsewhere
                if before:
                    seg = raw[max(0, s0 - hi - len(ph) - 200):max(0, s0 - max(lo, 0) + 200)]
                else:
                    seg = raw[e0 + max(lo, 0) - 200:e0 + hi + len(ph) + 200]
                if approx_phrase(pn, sk(seg)):
                    continue
            if not dirs_ok:
                out.append(('NOTE_DISTANCE_OF_CLAIM', "%s says that %r stands %s the quote (%s), and the source prints it %s the quote: the words are on the other side of the quote" % (path, ph[:60], m.group('dir').lower(), m.group(0)[:60], 'after' if before else 'before')))
                return out
            near = min(((abs(d), d) for a, b in occ for d in ((s0 - a, s0 - b) if before else (a - e0, b - e0)) if d >= 0), default=None)
            out.append(('NOTE_DISTANCE_OF_CLAIM', "%s says that %r stands %s (%s), and it stands %s characters %s the quote: say how far it is" % (path, ph[:60], m.group(0)[:60], '' if not is_pages else 'a page is about 1,500 to 4,500 characters', near[1] if near else '?', m.group('dir').lower())))
            return out
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the line
def claim_findings(o, src, start, end, lines=None, declared=None, only=None):
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    ts = note_texts(o)
    if not ts:
        return []
    cx = Ctx(o, src, start, end, lines, declared)
    out = []
    if only is None or 'NOTE_QUOTE_UNPRINTED' in only:
        out += quote_findings(o, cx, ts)
    if only is None or 'NOTE_PAGE_OF_CLAIM' in only:
        out += page_findings(o, cx, ts) or source_page_findings(o, cx, ts)
    if only is None or 'NOTE_DAYHOUR_UNPRINTED' in only:
        out += dayhour_findings(o, cx, ts)
    if only is None or 'NOTE_NAME_UNPRINTED' in only:
        out += name_findings(o, cx, ts)
    if only is None or 'NOTE_DISTANCE_OF_CLAIM' in only:
        out += distance_findings(o, cx, ts)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- command line
def scan_group(group, only=None, limit=0):
    path = os.path.join(K.EV, group + '.jsonl')
    lines, declared, order = {}, {}, []
    with open(path, encoding='utf-8') as f:
        for l in f:
            l = l.strip()
            if not l:
                continue
            o = json.loads(l)
            if o.get('type') == 'source':
                declared[o['id']] = {'title': o.get('title'), 'local_path': o.get('local_path'), 'index': None, 'part': o.get('part'), 'sha256': o.get('sha256')}
            elif o.get('type') == 'evidence' and o.get('id'):
                lines[o['id']] = o
                order.append(o['id'])
    hits = []
    for lid in order:
        o = lines[lid]
        sid = o.get('source_id')
        if not sid or not isinstance(o.get('offset'), int) or not isinstance(o.get('quote'), str):
            continue
        try:
            src = K.get_source(sid, declared)
        except Exception:
            continue
        start = o['offset']
        end = start + len(o['quote'])
        for code, msg in claim_findings(o, src, start, end, lines, declared, only):
            hits.append((lid, code, msg))
    return hits


def main(argv):
    only = None
    limit = 0
    groups = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--rule':
            only = {argv[i + 1]}
            i += 1
        elif a == '--all':
            groups = sorted(f[:-6] for f in os.listdir(K.EV) if f.endswith('.jsonl') and f not in ('examples.jsonl',))
        elif a == '--limit':
            limit = int(argv[i + 1])
            i += 1
        else:
            groups.append(a)
        i += 1
    tot = collections.Counter()
    for g in groups:
        for lid, code, msg in scan_group(g, only, limit):
            tot[code] += 1
            print('%s\t%s\t%s' % (lid, code, msg))
    print('TOTAL', dict(tot), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
