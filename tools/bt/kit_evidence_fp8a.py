"""FP8 fix lane A rules of the kit evidence checker (groups us-11c, army-hq, us-12c, us-1c, us-5c, us-art-corps, us-art-reserve-horse), hooked in kit_evidence_check.py beside kit_evidence_fp7bR2.py.

FP8 read a uniform sample of 1,000 lines of the final tree (05c320ce); its second readers confirmed 35 defects (19 substantive, 16 fidelity) and 27 borderline lines. Lane A fixed the ids of its seven groups
(fp8/fix/APPLIED-A.md) and probed every line of the 26 groups for the families below (hits outside the seven groups: fp8/fix/FAMILIES-OTHER-A.json):

    FP8A_FALSE_SENTENCE             a note, value note or waiver that holds a sentence that the FP8 second readers found false against the scan and that lane A rewrote (the table FALSE_SENTENCES names each
                                    and what the source prints): the Black Hats of the Twenty-fourth Michigan given to 'the regiment' of a Wisconsin or Indiana line (Curtis p. 142), the footnote of the
                                    Twelfth Corps table said to mark Slocum's command of the right wing 'as disputed'
    FP8A_LAYER_WORD_SILENT          a quote that keeps a word or a mark that the text layer damaged ('diiring' for during, 'ofl&cer' for officer, 'wbo' for who, 'Tery' for very, 'pecuhar' for peculiar,
                                    'isoth' for 150th, "mai'ch" for march, 'colorhearer' for color-bearer, '4i-inch' for 4 1/2-inch, 'TOE' for THE, 'knap sacks' and 'con trasted' for the hyphenated line
                                    ends, the letter j for a closing bracket, 'Gradu ally') where no text of the line names the word (the table LAYER_WORDS; DEC-FP7F2-LAYERNOTES, DEC-FP7F3-LAYERTOKENS)
    FP8A_BRACKET_MISPRINT_SILENT    a quote with an opening bracket that no closing bracket follows within 50 characters (the layer printed the closing bracket as j, J or a dot: '[Frederick M. j Hallock',
                                    '[Clinton H.J Meneely') where no text of the line speaks of a bracket or names the segment
    FP8A_ENGAGED_UNSUPPORTED        a documented line (not a table row) whose value.state is 'engaged' while neither the quote nor an anchor holds a word of an engagement (engaged, fired, opened, fought,
                                    engagement, duel, cannonade, shelled, replied, silenced ...): the state is read from another sentence of the report (cs-cav:0262, us-art-corps:0278)
    FP8A_COLUMN_ORDER_CLAIM         a note that says that the OCR of the page misprints 'the order of its two columns' (the stock sentence of 90 lines of cs-cav, false for OR27-2 p. 291, whose layer reads
                                    the two columns in the printed order; true only of p. 290)

FP8A_FALSE_SENTENCE and FP8A_LAYER_WORD_SILENT have no hit in the 26 groups after the lane's edits. The other three have hits in groups of other lanes (FAMILIES-OTHER-A.json): warnings until those
lanes have fixed them, then to be promoted by the coordinator (FP8A_WARNING_CODES)."""
import re

CODES = ('FP8A_FALSE_SENTENCE', 'FP8A_LAYER_WORD_SILENT', 'FP8A_BRACKET_MISPRINT_SILENT', 'FP8A_ENGAGED_UNSUPPORTED', 'FP8A_COLUMN_ORDER_CLAIM')
LINE_CODES = CODES
GROUP_CODES = ()
FP8A_WARNING_CODES = ('FP8A_BRACKET_MISPRINT_SILENT', 'FP8A_ENGAGED_UNSUPPORTED', 'FP8A_COLUMN_ORDER_CLAIM')

# (pattern, what the source prints): sentences found false by the second readers of FP8 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"The same book prints \(p\. 142\) that the regiment was furnished with the 'Black Hats'"),
     "Curtis (History of the Twenty-fourth Michigan, p. 142) prints 'The regiment was this day furnished with the \"Black Hats\" peculiar to the Iron Brigade' in the narrative of the Twenty-fourth Michigan "
     "(May 1863, before 'On May 28'): 'the regiment' is the Twenty-fourth Michigan, not the Second, Sixth or Seventh Wisconsin or the Nineteenth Indiana"),
    (re.compile(r"\(the table itself marks the command of the right wing as disputed\)"),
     "OR27-1 p. 165 prints the footnote 'Exercised command of the right wing of the army during a part of the battle. But see Slocum to Meade ... p. 763, and Meade to Slocum ... p. 769': a 'But see' "
     "reference to two letters, never the word disputed or contested"),
]

# (pattern of the word as the text layer prints it, what the page prints): words and marks that quotes kept silently; the line's own text must name the layer's word
LAYER_WORDS = [
    (re.compile(r"\bdiiring\b"), 'diiring', 'during (OR27-1 p. 901)'),
    (re.compile(r"ofl&cer"), 'ofl&cer', 'officer (OR27-1 p. 305)'),
    (re.compile(r"\bwbo\b"), 'wbo', 'who (OR27-1 p. 324)'),
    (re.compile(r"\bTery\b"), 'Tery', 'very (OR27-1 p. 271)'),
    (re.compile(r"\bhear me when I was wounded"), 'hear', 'near (OR27-1 p. 271)'),
    (re.compile(r"\bpecuhar\b"), 'pecuhar', 'peculiar (NY at Gettysburg vol. 2 p. 687)'),
    (re.compile(r"\bisoth\b"), 'isoth', '150th (Chamberlin p. 119)'),
    (re.compile(r"\bmai'ch\b"), "mai'ch", 'march (Pennsylvania at Gettysburg 1904 p. 566)'),
    (re.compile(r"\bcolorhearer\b"), 'colorhearer', 'color-bearer (OR27-2 p. 555)'),
    (re.compile(r"\b4i-inch\b"), '4i-inch', '4 1/2-inch (OR27-1 p. 872)'),
    (re.compile(r"\bTOE ENGAGEMENT\b"), 'TOE', 'THE (84th New York monument, souvenir p. 6)'),
    (re.compile(r"\bknap sacks\b"), 'knap sacks', 'knap-sacks at a line end (Cook p. 22)'),
    (re.compile(r"\bcon trasted\b"), 'con trasted', 'con-trasted at a line end (Cook p. 22)'),
    (re.compile(r"\bGradu ally\b"), 'Gradu ally', 'Gradu-ally at a line end (Quint p. 24)'),
    (re.compile(r"\baiul the ground\b"), 'aiul', 'and (the layer of the Medical and Surgical History)'),
    (re.compile(r"\blorce presenting\b"), 'lorce', 'force (the layer of the Evening Star page)'),
]

_BRACKET_OPEN = re.compile(r"\[")
_TALK = re.compile(r"(?i)\bbracket")


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope', 'exchange'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for it in (v.get('items') or v.get('weapons') or v.get('pieces') or []):
        if isinstance(it, dict) and isinstance(it.get('note'), str):
            out.append(it['note'])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    out.extend(c for c in (o.get('checks') or []) if isinstance(c, str))
    return out


# the words of an engagement (a strong sentence of the report, not a heading that mentions a battle)
_ENGAGE = re.compile(r"(?i)\b(?:engag\w*|fir(?:ed|ing|e)\b|opened|fought|fight(?:ing)?|duel|cannonad\w*|shell(?:ed|ing)|replied|silenced|returned the fire|poured|played upon|exchange of|assault\w*|charg(?:ed|e)\b|repuls\w*|attack\w*|skirmish\w*|exhausted)")
_TABLE_LIKE = ('organization_table', 'casualty_return', 'strength_return')


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    alltext = ' '.join(texts)
    for rx, why in FALSE_SENTENCES:
        if rx.search(alltext) and not ('Black Hats' in rx.pattern and '24mi' in str(o.get('unit_id'))):     # for the Twenty-fourth Michigan itself the sentence is right
            out.append(('FP8A_FALSE_SENTENCE', 'the text holds a sentence that the FP8 second readers found false against the scan (%s)' % why))
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if q and o.get('quote_mode') not in ('ocr_corrected',):
        for rx, word, prints in LAYER_WORDS:
            if rx.search(q) and word not in alltext:
                out.append(('FP8A_LAYER_WORD_SILENT', "the quote keeps the text layer's %r where the page prints %s, and no text of the line names it: say what the layer prints and what the scan prints, with the 300 dpi crop as a note reading (DEC-FP7F2-LAYERNOTES)" % (word, prints)))
    if q:
        for m in _BRACKET_OPEN.finditer(q):
            rest = q[m.end():m.end() + 50].split('[')[0]
            if ']' not in rest and len(q) - m.end() > 10:
                seg = q[m.start():m.start() + 12].lower()
                if not _TALK.search(alltext) and seg not in alltext.lower():
                    out.append(('FP8A_BRACKET_MISPRINT_SILENT', "the quote has an opening bracket (%r) that no closing bracket follows within 50 characters: the text layer printed the closing bracket as a letter; say what the layer prints and what the scan prints" % q[m.start():m.start() + 24]))
                break
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if v.get('state') == 'engaged' and o.get('tier') == 'documented' and o.get('basis') not in _TABLE_LIKE and o.get('quote_mode') != 'image_row':
        support = q + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        if not _ENGAGE.search(support):
            out.append(('FP8A_ENGAGED_UNSUPPORTED', "value.state is 'engaged' at tier documented, but neither the quote nor an anchor holds a word of an engagement: anchor the sentence that says the guns fought, or set the state to 'present'"))
    if re.search(r"misprints some names and the order of its two columns", alltext):
        out.append(('FP8A_COLUMN_ORDER_CLAIM', "the note says the OCR misprints 'the order of its two columns': the layer of OR27-2 p. 291 reads its two columns (Jones's brigade, W. H. F. Lee's brigade) in the printed order; only p. 290 is out of order"))
    return out
