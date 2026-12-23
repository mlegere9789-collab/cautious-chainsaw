"""FP6 probe family G6: a time of day ('evening', 'morning', 'afternoon', 'night', "o'clock", an hour) in a note, waiver or scope that the quote, the anchors and the report text near the quote do not print
(cs-rodes:0198 'evening of 1 July'; cs-art-corps:0129; cs-cav:0262). The words that the note itself puts inside quotation marks are the source's and are not tested; every other time word of the note,
the value's note/scope/place and the waivers is tested against (1) the quote, the anchors and the window of 1500 characters round the quote, (2) the whole report record of the line (strong: the word stands nowhere in the report).
    python -I tools/bt/fp6_probe_g6.py [--json OUT] [--weak]
"""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5_probe_common as C
import fp5_probe_f4 as F4
import kit_evidence_lib as K

TIME_RX = re.compile(r"\b(evening|morning|afternoon|night|midnight|noon|noontide|dusk|dawn|daybreak|sunrise|sunset|twilight|o'clock|o\u2019clock|p\. ?m\.?|a\. ?m\.?)", re.I)
FAMILY = {'evening': ('evening', 'eve', 'night', 'dark', 'sunset', 'sundown', 'dusk', 'twilight', 'p. m', 'p.m'), 'morning': ('morning', 'a. m', 'a.m', 'dawn', 'daybreak', 'sunrise', 'daylight', 'forenoon'),
          'afternoon': ('afternoon', 'p. m', 'p.m', 'noon'), 'night': ('night', 'midnight', 'dark', 'evening'), "o'clock": ("o'clock", 'o\u2019clock', 'a. m', 'p. m', 'a.m', 'p.m', 'hour')}


def strip_quoted(t):
    """the text with its quotation marks' contents removed (what the note says in its own voice)"""
    t = re.sub(r'"[^"]*"', ' ', t)
    t = re.sub(r"(?:(?<=\s)|^|(?<=[(\[]))'[^']{6,}?'(?=[\s.,;:)\]]|$)", ' ', t)
    return t


CITE_RX = re.compile(r"OR\d+-\d-R\d+|\bR\d{2,3}\b|\bp{1,2}\. ?\d+|\b(?:report|reports|account|letter|diary|history|narrative|memoir|return|says|prints|reads|has|names|gives|states|writes)\b", re.I)
STRICT_FIELDS = ('value.scope', 'value.place', 'value.detail', 'distinct_basis', 'as_of_basis')


def own_voice(o):
    """[(field, sentence)] of the line's own claims: the scope, place, detail and basis fields and the waivers whole, and the sentences of the note that carry no citation or attribution (a sentence that says what another report prints is that report's)"""
    out = []
    for w, t in C.texts(o):
        t = re.sub(r"(?<=\w)'(?=\w)", "\u2019", t)                  # apostrophes inside words (o'clock) are not quotation marks
        t = strip_quoted(t)
        if w in STRICT_FIELDS or w.startswith('waive'):
            out.append((w, t))
        elif w in ('note', 'value.note'):
            for sn in re.split(r'(?<=[.;])\s+', t):
                if not CITE_RX.search(sn):
                    out.append((w, sn))
    return out


def report_text(o):
    sid, rid = o.get('source_id'), o.get('report_id')
    try:
        src = K.get_source(sid, C.declared())
        r = src.record_at(o['offset']) if isinstance(o.get('offset'), int) else (None, None, None)
    except Exception:
        return None, None
    if r and r[1] is not None:
        return src.raw[r[1]:r[2]], src
    return None, src


HOUR_RX = re.compile(r"(?<![\d.])(\d{1,2})(?:[.:](\d\d))?\s*(a\.?\s?m\b|p\.?\s?m\b|o['\u2019]?\s?clock)", re.I)
WORD_RX = re.compile(r"\b(evening|morning|afternoon|night|midnight|noon|dusk|dawn|daybreak|sunrise|sunset|twilight)\b", re.I)
WORD_FAMILY = {'evening': r"even(?:ing|tide)|dusk|sunset|sundown|twilight|nightfall|p\.?\s?m\b", 'morning': r"morning|a\.?\s?m\b|dawn|daybreak|sunrise|daylight|forenoon", 'afternoon': r"afternoon|p\.?\s?m\b|noon",
               'night': r"night|midnight|dark|evening|dusk", 'midnight': r"midnight|night|12 o", 'noon': r"noon|12 ?m|midday|o['\u2019]?\s?clock", 'dusk': r"dusk|dark|evening|night|twilight|sunset", 'dawn': r"dawn|daybreak|morning|sunrise|daylight|a\.?\s?m\b",
               'daybreak': r"daybreak|dawn|morning|daylight|sunrise", 'sunrise': r"sunrise|dawn|morning|daybreak", 'sunset': r"sunset|dusk|dark|evening|sundown|twilight|night", 'twilight': r"twilight|dusk|dark|evening|sunset|night"}


def claims(t):
    """[(kind, key, regex that the source must match)] of the time claims of a text: an hour with its suffix (4 a.m. -> digit 4 and a.m.) and the time-of-day words"""
    out = []
    for m in HOUR_RX.finditer(t):
        n, suf = m.group(1), re.sub(r'[\s.]', '', m.group(3).lower().replace('\u2019', "'"))
        suf_rx = {'am': r"a\.?\s?m\b", 'pm': r"p\.?\s?m\b"}.get(suf, r"o['\u2019]?\s?clock")
        out.append(('hour', m.group(0).strip(), re.compile(r"(?<![\d])%s(?:[.:]\d\d)?\s*%s" % (re.escape(n), suf_rx), re.I)))
    for m in WORD_RX.finditer(t):
        out.append(('word', m.group(1).lower(), re.compile(WORD_FAMILY.get(m.group(1).lower(), re.escape(m.group(1).lower())), re.I)))
    return out


def probe(weak=False):
    hits = []
    seen = set()
    for g, ln, o in C.lines():
        voice = own_voice(o)
        cl = []
        for w, t in voice:
            for kind, key, rx in claims(t):
                cl.append((kind, key, rx, w, t[:200].replace('\n', ' ')))
        if not cl:
            continue
        near = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        src = C.source(o)
        win = ''
        if src is not None and isinstance(o.get('offset'), int) and getattr(src, 'raw', None):
            win = src.raw[max(0, o['offset'] - 3000): o['offset'] + 3000]
        rep, _ = report_text(o)
        for kind, key, rx, w, ctx in cl:
            if (o['id'], key) in seen:
                continue
            seen.add((o['id'], key))
            if rx.search(near) or rx.search(win):
                continue
            in_rep = None if rep is None else bool(rx.search(rep))
            if kind == 'word' and key in ('evening', 'night', 'afternoon', 'morning'):
                hits.append({'id': o['id'], 'word': key, 'kind': kind, 'where': w, 'context': ctx, 'tier': 'near' + ('' if in_rep else '+report')})
            elif in_rep is False or (weak and in_rep is None):
                hits.append({'id': o['id'], 'word': key, 'kind': kind, 'where': w, 'context': ctx, 'tier': 'strong'})
            elif weak:
                hits.append({'id': o['id'], 'word': key, 'kind': kind, 'where': w, 'context': ctx, 'tier': 'weak (in the report, not near the quote)'})
    return hits


if __name__ == '__main__':
    h = probe(weak='--weak' in sys.argv)
    print(len(h), collections.Counter(x['tier'] for x in h))
    for x in h:
        print(x['id'], x['word'], x['tier'][:6], '|', x['where'], '|', x['context'][:130])
    if '--json' in sys.argv:
        json.dump(h, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
