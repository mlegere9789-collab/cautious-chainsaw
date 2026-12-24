"""FP7b fix lane B mechanical rules of the kit evidence checker, hooked in kit_evidence_check.py beside kit_evidence_fp2f3.py.

FP7b re-read the 800 lines edited since the FP6 draw (second readers: 73 confirmed defects, 72 of them fidelity). The families that lane B found in its thirteen groups (cs-cav, cs-johnson, cs-art-1c,
cs-art-2c, cs-art-3c, cs-mclaws, cs-pickett, cs-rodes, cs-heth, cs-anderson, cs-early, cs-hood, cs-pender) and probed over the 26 groups:

    FP7BB_FALSE_SENTENCE         a note, value note or waiver that holds a sentence that the FP7b second readers found false against the held text or the scan and that was rewritten (table FALSE_SENTENCES):
                                 the inclosures of Stuart's report stand on pp. 712-715 and not 712-714 (cs-cav:0120-0147); the held text of OR-25-1 p. 635 prints 'batteryw-Has' with a hyphen
                                 (it prints an em dash; cs-art-1c:0123, 0125); the Johnson brigade return of OR27-3 p. 1015 is 'not the sum of the five regiment rows' (the table has a General staff row and adds,
                                 cs-johnson:0242-0244); the paragraph after Rodes' 2,500 opens 'On July 2' (the second one does, cs-rodes:0198); the quote of cs-cav:0184 says 'his command' (it does not)
    FP7BB_LAYER_DASH_CLAIM       a note that says the held text of OR-25-1 has a hyphen after a word where the layer prints an em dash (U+2014): 27 lines of us-11c carried it (FAMILIES-OTHER-B.json; lane A rewrote them), none is left
    FP7BB_ANCHOR_MISPRINT_SILENT an anchor that keeps a place or name misprint of the text layer that the FP7b second readers found against the scan ('Oettysburg' for Gettysburg, 'Kershaw^s', 'Barksdale^s',
                                 'Geoigia') where no text of the line names the token (DEC-FP1B-ANCHORMISPRINT; the older ANCHOR_LAYER_MISPRINT table does not hold them)
    FP7BB_ROW_LETTER_SILENT      an image_row quote that carries a lone letter between figures (the layer's reading of a figure, 'Total M 356 317 731' for the killed 58 of Kemper's brigade) where no text of
                                 the line names the letter: the note says what the layer prints and what the scan prints there (cs-pickett:0117)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('FP7BB_FALSE_SENTENCE', 'FP7BB_LAYER_DASH_CLAIM', 'FP7BB_ANCHOR_MISPRINT_SILENT', 'FP7BB_ROW_LETTER_SILENT')
LINE_CODES = CODES
GROUP_CODES = ()
# FP7BB_ROW_LETTER_SILENT fires on 12 lines of us-1c, us-2c-1d, us-3c-2d and us-6c (groups of other lanes, FAMILIES-OTHER-B.json): a warning until those lanes have fixed them. FP7BB_LAYER_DASH_CLAIM fired on 27 lines of
# us-11c until lane A rewrote them (6728a63d): the 26 groups hold no hit, error
FP7BB_WARNING_CODES = ()          # promoted to error by FP7b residual lane R2 (DEC-FP7BR2-PROMOTE): the 12 lines of us-1c, us-2c-1d, us-3c-2d and us-6c name the layer's letter; the 26 groups hold no hit

# (pattern, what the source prints): sentences that the FP7b second readers found false and that lane B rewrote
FALSE_SENTENCES = [
    (re.compile(r"\(OR27-2-R565, pp\. 712-714\)"),
     "the three inclosures to Stuart's report begin on pp. 712, 713 and 714 and the return of the battle of Gettysburg (Inclosure No. 3) runs on to p. 715 ('Return of Casualties in the Cavalry Division, &c. - Continued', Inclosure No. 4 begins there): pp. 712-715"),
    (re.compile(r"held text prints 'batteryw-Has'|the held text prints a hyphen there"),
     "the held text of OR-25-1 (offsets 1681535 and 1683122) prints an em dash (U+2014) after 'battery', as the page does: 'batteryw\u2014Has' and 'battery.\u2014Has'"),
    (re.compile(r"Where the print does not add: the printed total \(80 officers, 723 in the aggregate\) is not the sum of the five regiment rows"),
     "the table of OR27-3 p. 1015 prints a General staff row (1 officer, aggregate 1) above the five regiment rows; with it the printed total (80, 633, 723) adds exactly"),
    (re.compile(r"and the paragraph that follows opens \"On July 2\""),
     "in OR27-2 p. 555 the paragraph that follows the 2,500 paragraph opens 'My skirmishers were promptly thrown out'; 'On July 2, nothing of importance transpired' opens the second paragraph after it"),
    (re.compile(r"the quote says only 'Captain Graham' and 'his command'"),
     "the quote of cs-cav:0184 reads 'Captain Graham, as officer commanding, had a force of forty men'; 'his command' stands in the next sentence"),
]

DASH_CLAIM = re.compile(r"dash after '([^']{2,40})' is the page's em dash \((?:the )?(?:held text|text layer) (?:has|prints) a hyphen")

# anchor tokens of the text layer that the FP7b second readers found misprinted against the scan: (token, what the scan prints)
ANCHOR_TOKENS = [
    ('Oettysburg', 'Gettysburg'),       # OR27-2 p. 365 (Patterson's list of the wounded left at Gettysburg)
    ('Kershaw^s', "Kershaw's"),         # OR27-2 p. 338 heading
    ('Barksdale^s', "Barksdale's"),     # OR27-2 p. 338 heading
    ('Geoigia', 'Georgia'),             # OR27-2 p. 283 footnote ('Fiftieth Georgia')
    ('ARTILLERT', 'ARTILLERY'),         # OR27-2 p. 342 ('RESERVE ARTILLERY.')
    ('Hupp^s', "Hupp's"),               # OR27-2 p. 342
    ('Virerinia', 'Virginia'),          # OR27-2 p. 342 (Carter's battery)
]
_ANCHOR_RX = [(w, s, re.compile(re.escape(w))) for w, s in ANCHOR_TOKENS]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


def row_letter_tokens(quote):
    """lone letters of an image_row quote that stand beside a figure ('Total M 356 317 731'): the text layer's reading of a figure"""
    toks = (quote or '').split()
    out = []
    for i, t in enumerate(toks):
        if not re.fullmatch(r'[A-Za-z]', t):
            continue
        prev = toks[i - 1] if i else ''
        nxt = toks[i + 1] if i + 1 < len(toks) else ''
        if re.fullmatch(r'[\d,.]+', nxt) or re.fullmatch(r'[\d,.]+', prev):
            out.append(t)
    return out


def dash_claims(o, src, start=None, end=None):
    """[(word)] of the note's claims 'the held text has a hyphen' after a word where the held text (OR-25 volumes, offset window of the quote) prints an em dash and no hyphen"""
    n = o.get('note')
    if not (isinstance(n, str) and src is not None and isinstance(o.get('offset'), int)):
        return []
    out = []
    raw = getattr(src, 'raw', None)
    if not raw:
        return []
    off = o['offset']
    win = raw[max(0, off - 300): off + len(o.get('quote') or '') + 300]
    for m in DASH_CLAIM.finditer(n):
        w = m.group(1)
        rx_em = re.compile(re.escape(w) + r'\s*\u2014')
        rx_hy = re.compile(re.escape(w) + r'\s*-(?!-)')
        if rx_em.search(win) and not rx_hy.search(win):
            out.append(w)
    return out


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP7BB_FALSE_SENTENCE', 'the text holds a sentence that FP7b found false against the source (%s)' % why))
    for w in dash_claims(o, src, start, end):
        out.append(('FP7BB_LAYER_DASH_CLAIM', "the note says the held text has a hyphen after %r, but the held text prints an em dash (U+2014) there, as the page does: say that the dash is the page's and the layer's" % w))
    for a in o.get('anchor') or []:
        t = a.get('text') if isinstance(a, dict) else None
        if not isinstance(t, str):
            continue
        for w, s, rx in _ANCHOR_RX:
            if rx.search(t) and not any(w in x for x in texts):
                out.append(('FP7BB_ANCHOR_MISPRINT_SILENT', "an anchor keeps the text layer's %r where the scan prints %r and no note, value note or waiver names the layer's token: name both, or cut the anchor short of the word (DEC-FP1B-ANCHORMISPRINT)" % (w, s)))
    if o.get('quote_mode') == 'image_row' and isinstance(o.get('quote'), str):
        for t in row_letter_tokens(o['quote']):
            named = re.compile(r"['\"\u2018\u201c]%s['\"\u2019\u201d]|\bprints %s\b|\b%s for\b" % (re.escape(t), re.escape(t), re.escape(t)))
            if not any(named.search(x) for x in texts):
                out.append(('FP7BB_ROW_LETTER_SILENT', "the image_row quote holds the lone letter %r beside figures (the text layer's reading of a figure) and no text of the line names it: say what the layer prints there and what the scan prints" % t))
    return out
