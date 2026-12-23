"""FP6 probe family G1: a quote (or a text quoted in a note) that keeps a text-layer misprint while the note is silent about it.
('behwiging', 'woimded', 'Cliristie', 'PhiUips', 'Cajit.', 'Lysandbr', 'jnen', 'imder', 'EUegood', 'llth Georgia', '13thGeorgia', 'Heney', 'Watnwrioiit', 'Cctler', 'Mrst', 'Gten.')

Method (candidates only; every hit is read against the held text and the scan):
  1. vocabulary: token frequencies over every held text of the registry and of the sources declared by the 26 groups (fp6_probe_common.vocabulary);
  2. a token of the quote (and of a quotation of 4 or more words in the note, waiver or value.note) is SUSPECT when
       - a frequent token (count >= MIN_F) stands at edit distance 1 (tokens of 4 letters or fewer) or 1 to 2 (longer) and is RATIO times as frequent as the token itself  (misprints are rare next to the word), or
       - it is an ordinal or number damaged by the layer's digit confusions (l, I, O, S, B, Z for 1, 1, 0, 5, 8, 2: 'llth', 'lst', '2cl'), or
       - it is a run of two frequent tokens with the space lost ('13thGeorgia', 'Brig.Gen'), or
       - it carries a stray character inside a word (a letter followed by '>', '}', '|', ';' inside the word: 'howitzer>s');
  3. a suspect is dropped when the token is a name that the line states (value, unit ids, report author) or when the note NAMES it: a sentence of a text of the line that holds the token and a word of
     misprint talk (OCR, layer, scan, prints, printed, reads, misprint, spelled, sic, garbled, damaged ...);
  4. a line whose quote_mode is ocr_corrected is tested on its quote like any other (the corrected quote should hold no misprint token), and a line is a candidate once.
    python -I tools/bt/fp6_probe_g1.py [--json OUT] [--show-named]
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp6_probe_common as PC
import fp5_probe_common as C
import fp5_probe_f4 as F4

CACHE = os.environ.get('FP6_VOCAB', '/tmp/fp6_vocab.pkl')
DICT = os.environ.get('FP6_DICT', '/tmp/fp6_dict.txt')      # an English and names word list: tesseract's eng.traineddata, combine_tessdata -u, dawg2wordlist eng.lstm-unicharset eng.lstm-word-dawg OUT
MIN_F = 30
RATIO = 8
RARE = 3                                                  # a token that stands at most this often in the held texts and is no English word and no name that the line states
TALK_RX = re.compile(r"\b(?:OCR|layer|scan|misprint\w*|prints?|printed|reads?|spell\w*|sic|garbled|damaged|typo\w*|mis-?read\w*|corrupt\w*|blotted|reading)\b", re.I)
STRAY_RX = re.compile(r"[A-Za-z][>}{|;\]\[~^*_=][A-Za-z]|[A-Za-z]{2,}[>}|~^_][a-z]?\b")
CONF = {'l': '1', 'I': '1', 'i': '1', 'O': '0', 'o': '0', 'S': '5', 'B': '8', 'Z': '2', 'z': '2', 'T': '7', 'G': '6', 'g': '9', 'q': '9'}
ORD_OK = re.compile(r"^\d+(?:st|nd|rd|d|th)$", re.I)
ORD_SUF = re.compile(r"^(.*?)(st|nd|rd|d|th)$", re.I)
STOP_SHORT = {'the', 'and', 'for', 'of', 'to', 'in', 'on', 'at'}


_DICT = None


def english():
    global _DICT
    if _DICT is None:
        with open(DICT, encoding='utf-8') as f:
            _DICT = {w.strip().lower() for w in f}
    return _DICT


def words_of(s):
    """tokens of a text with the position of the apostrophe splits kept simple: alphanumeric runs"""
    return PC.toks(s.translate(PC.FOLD))


def ordinal_damage(tok):
    """'llth' -> '11th', 'lst' -> '1st', '2cl' -> '2d': the digit-confused reading of an ordinal (an ordinal that is not a word)"""
    if ORD_OK.match(tok):
        return None
    m = re.match(r"^([lIiOoSBZzTGgq0-9]{1,3})(st|nd|rd|th|d|cl|tli|tb|lh|ih|tn)$", tok)
    if not m:
        return None
    num = ''.join(CONF.get(ch, ch) for ch in m.group(1))
    if not num.isdigit() or num == m.group(1):
        return None
    return num + m.group(2)


def split_frequent(tok, vocab, minc=60):
    """('13thgeorgia' -> ('13th', 'georgia')): the token is two frequent tokens run together, the first an ordinal or word of 3+ letters"""
    t = tok.lower()
    if len(t) < 7:
        return None
    for i in range(3, len(t) - 2):
        a, b = t[:i], t[i:]
        if vocab.get(a, 0) >= minc and vocab.get(b, 0) >= minc and vocab.get(t, 0) < 5 and (len(a) >= 3 and len(b) >= 3):
            return (a, b)
    return None


def line_names(o):
    """lower-case tokens that the line states as names: value, unit ids, report author fields"""
    s = json.dumps(o.get('value'), ensure_ascii=False) if o.get('value') is not None else ''
    s += ' ' + ' '.join(str(o.get(k) or '') for k in ('unit_id', 'parent_unit_id', 'label', 'name'))
    s += ' ' + ' '.join(str(x) for x in (o.get('unit_ids') or []))
    return {w.lower() for w in PC.toks(s)}


def named_tokens(o):
    """lower-case tokens that a sentence of a text of the line (not the quote) names with a word of misprint talk"""
    out = set()
    for w, t in C.texts(o):
        for s in re.split(r'(?<=[.;])\s+', t):
            if TALK_RX.search(s):
                out |= {x.lower() for x in PC.toks(s)}
    # the image_read readings carry the layer's reading by definition
    ir = o.get('image_read')
    if isinstance(ir, list):
        for r in ir:
            if isinstance(r, dict):
                for k in ('ocr_reading', 'ocr', 'layer_reading'):
                    if isinstance(r.get(k), str):
                        out |= {x.lower() for x in PC.toks(r[k])}
    return out


def suspects(text, vocab, index):
    """[(token, kind, detail)] suspect tokens of a text"""
    out = []
    seen = set()
    for raw in PC.toks(text.translate(PC.FOLD)):
        t = raw.lower()
        if t in seen:
            continue
        seen.add(t)
        c = vocab.get(t, 0)
        if len(t) < 3 or t.isdigit():
            continue
        od = None if t in english() else ordinal_damage(raw)
        if od:
            out.append((raw, 'ordinal', od))
            continue
        if ORD_OK.match(raw):
            continue
        sp = split_frequent(raw, vocab)
        if sp:
            out.append((raw, 'run_together', '%s %s' % sp))
            continue
        if t in english():
            continue
        nb = [(w, n, d) for (w, n, d) in index.neighbours(t) if (d == 1 or len(t) > 4) and n >= max(MIN_F, RATIO * c) and w in english() and not (w.isdigit() or t.isdigit())]
        if not nb and c <= RARE and len(t) >= 5 and not t.isdigit() and not re.search(r'\d', t):
            out.append((raw, 'unknown_rare', 'count %d, not in the word list' % c))
            continue
        if nb:
            out.append((raw, 'near_frequent', ', '.join('%s(%d,%d)' % x for x in nb[:3]) + ' | own count %d' % c))
    return out


def text_stray(text):
    return [m.group() for m in STRAY_RX.finditer(text)]


def probe(vocab=None, index=None, include_named=False):
    if vocab is None:
        vocab = PC.vocabulary(CACHE)
    if index is None:
        index = PC.Index(vocab, min_count=MIN_F)
    hits = []
    for g, ln, o in C.lines():
        names = line_names(o)
        named = named_tokens(o)
        items = []
        q = o.get('quote')
        if isinstance(q, str):
            items.append(('quote', q))
        for w, t in C.texts(o):
            if w not in ('note', 'value.note', 'value.scope', 'value.detail'):
                continue
            for qq in F4.quoted(t):
                items.append(('note-quote', qq))
        found = []
        for w, t in items:
            for tok, kind, det in suspects(t, vocab, index):
                low = tok.lower()
                if low in names:
                    continue
                is_named = low in named and w == 'quote' or (low in named and w == 'note-quote' and sum(1 for ww, tt in C.texts(o) if low in tt.lower()) and _named_outside_quote(o, tok))
                if is_named and not include_named:
                    continue
                found.append({'where': w, 'token': tok, 'kind': kind, 'detail': det, 'named': bool(is_named)})
            if w == 'quote':
                for s in text_stray(t):
                    if s.lower() not in named:
                        found.append({'where': w, 'token': s, 'kind': 'stray', 'detail': '', 'named': False})
        if found:
            hits.append({'id': o['id'], 'quote_mode': o.get('quote_mode'), 'quote': (q or '')[:140], 'found': found})
    return hits


def _named_outside_quote(o, tok):
    """True when a sentence of a text of the line that holds the token has talk of the misprint AND the token stands there outside the quotation that was tested"""
    low = tok.lower()
    for w, t in C.texts(o):
        for s in re.split(r'(?<=[.;])\s+', t):
            if low in s.lower() and TALK_RX.search(s):
                return True
    return False


if __name__ == '__main__':
    h = probe(include_named='--show-named' in sys.argv)
    print(len(h), 'candidate lines')
    for x in h:
        print(x['id'], x['quote_mode'], '|', x['quote'][:80], '|', '; '.join('%s[%s %s%s]' % (f['token'], f['kind'], f['detail'][:50], ' NAMED' if f['named'] else '') for f in x['found'][:4]))
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
