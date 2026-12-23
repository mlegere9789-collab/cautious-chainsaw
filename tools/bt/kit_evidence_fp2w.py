"""FP3 fix lane W mechanical rules of the kit evidence checker (groups us-3c-1d and us-2c-1d), hooked in kit_evidence_check.py beside kit_evidence_fp2s.py (file name per the fix prompt: kit_evidence_fp2w).

FP3 read 531 lines that the FP2 fix lanes had changed, the 1,516 untouched lines a risk model ranked highest and 200 random control lines; the second readers' rulings on the lines of lane W
(fp3/second/s??.verdicts.jsonl) named these families, which were probed over every line of the 26 groups (hits outside us-2c-1d and us-3c-1d: fp3/fix/FAMILIES-OTHER-W.json):

    FP3W_NAME_QUOTE_LAYER       a line whose note says that the text layer / OCR reads a word ('"Hem-y"', '"Greorge"', '"AJford"') and whose quote still holds that word, where the word is a misprint of a word the
                                line itself states (a word of value.name or of value.rank_printed) and the quote is not corrected with image_read (DEC-FP1A-NAMELETTER: a misprinted letter of a name is corrected on
                                the scan where the value states the name; us-2c-1d:0188, 0041, 0051, us-3c-1d:0023, 0055, 0056, 0157, 0158, 0173, 0177, 0198, 0225, 0259, 0326 were corrected)
    FP3W_SPLIT_DIGIT_TOKEN      a quote of a text line that holds a figure split by the layer ('1 8th', '15 9th'): a digit that the layer misprints enters a line only through the scan reading (DEC-FP1C-DIGITS;
                                us-2c-1d:0336, 0337 'On the 1 8th of January' for the printed '18th')
    FP3W_FALSE_SENTENCE         a note, value note or waiver that holds one of the sentences that the second readers of FP3 found false and that were rewritten (the table FALSE_SENTENCES below names each sentence and
                                what the source prints)
    FP3W_SUPERSEDE_OTHER_EVENT  a commander line that supersedes a line carrying another non-null change.event of the same man ('other' -> 'assumed_command'): the old line states another printed fact and stays live
                                (DEC-FP1A-SUPERSEDE, DEC-FP2P-SUPERSEDE; kit_evidence_fp2p.supersede_findings reads value.event only, and commander lines carry the event in value.change.event)

FP3W_FALSE_SENTENCE and FP3W_SPLIT_DIGIT_TOKEN stand at error. FP3W_NAME_QUOTE_LAYER (7 lines of us-2c-2d3d, us-3c-2d and us-6c: the layer's word is a misprint of a name or rank word the line states) and
FP3W_SUPERSEDE_OTHER_EVENT (cs-anderson:0230, 'other' -> 'wounded') stand at warning while a line of a group that lane W does not own holds a hit (FAMILIES-OTHER-W.json); the coordinator promotes them
by emptying FP3W_WARNING_CODES once those lines are fixed."""
import difflib
import re

CODES = ('FP3W_NAME_QUOTE_LAYER', 'FP3W_SPLIT_DIGIT_TOKEN', 'FP3W_FALSE_SENTENCE', 'FP3W_SUPERSEDE_OTHER_EVENT')
LINE_CODES = CODES
GROUP_CODES = ()
FP3W_WARNING_CODES = ()

NOTE_LAYER_RE = re.compile(r'(?:OCR|text layer|layer)[^."]{0,40}?(?:reads|prints|has|spells|misprints)\s+(?:\u201c|")([^"\u201d]{2,40})(?:"|\u201d)')
SPLIT_RE = re.compile(r'(?<![\d,.])\d \d{1,2}(?:st|nd|rd|th|d)\b|(?<![\d,.])\d{1,2} \d(?:st|nd|rd|th|d)\b')

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP3 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"\(a 1900 volume\)"), "the title page of New York at Gettysburg vol. 2 prints 'Albany: J. B. Lyon Company, Printers. 1902'"),
    (re.compile(r"the OCR of the history runs the words together after"), "the text layer and the scan of Smith p. 14 print 'this gallant regiment, now reduced to about two hundred and fifty effective men' with ordinary spacing"),
    (re.compile(r"is printed only in the sentence that names the three days"), "the address of the 148th Pennsylvania prints the 2d beside the quote ('the heaviest loss occurring on the 2d') and the assault of the 3d on the regiment's front"),
    (re.compile(r"The sentence before the quote dates only the drawing of ammunition"), "Mulholland p. 8: the sentence that dates the drawing of ammunition is the first sentence of the quote; the sentence before it is the Fort Craig sentence"),
    (re.compile(r"the front of the regiment's monument"), "Maine at Gettysburg p. 190: 'Upon two sides are the following inscriptions'; no side is called the front"),
    (re.compile(r"The 57th Pennsylvania's address names a Lieutenant Crossley who escaped"), "a man the list prints killed at Gettysburg is not the lieutenant of another regiment who escaped in 1864; the 105th's own sources settle the regiment"),
    (re.compile(r"so no loss of the 3d"), "neither De Trobriand (p. 521: officers and men of the brigade wounded by artillery on the 3d) nor Pulford prints that the 5th Michigan lost no one on the 3d"),
    (re.compile(r"dates the regiment's fight to the second day and has it"), "Pennsylvania at Gettysburg vol. 2 p. 708 prints only 'The third day's fight finds the One hundred and forty-fifth ... preparing to resist the greatest charge'"),
    (re.compile(r"who also gave the address of 1904"), "Strouss's address was delivered at the dedication of 11 September 1889 and is printed in the 1904 volume (p. 345 head, p. 356)"),
    (re.compile(r"PA-GB-1914a p\. 350"), "the sentence 'In April, 1863, when \"Corps Badges\" were adopted by that army' stands under the head '352' of Pennsylvania at Gettysburg vol. 4"),
    (re.compile(r"A page break stands between the two \(the quote is the second sentence"), "Official Records p. 528: the folio break falls inside the first sentence, after 'well sustained'; the quote lies wholly on p. 528"),
    (re.compile(r"dates are of one exchange of one arm"), "Muffly p. 760 does not say that Company I's April exchange is the winter exchange of p. 74; the dates are a source conflict"),
    (re.compile(r"after Cold Harbor \(June 1864\)"), "Mulholland pp. 279-280 print 'on July 11th' and 'The Regiment remained here for two weeks and during this time was transferred ... The arms of the Regiment were changed at this time': July 1864"),
]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def _core(w):
    return re.sub(r'^[^A-Za-z]+|[^A-Za-z]+$', '', w)


def _stated_words(v):
    words = []
    for k in ('name', 'rank_printed', 'rank'):
        if isinstance(v.get(k), str):
            words += [_core(x) for x in v[k].split()]
    return [w for w in words if len(w) >= 4]


def line_findings(o, lines=None):
    """[(code, message)] for one evidence line (lines: the evidence lines of the group by id, for the supersession rule)"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    corrected = o.get('quote_mode') == 'ocr_corrected' and isinstance(o.get('image_read'), dict)
    if quote and not corrected and o.get('quote_mode') != 'image_row':
        stated = _stated_words(v)
        for m in NOTE_LAYER_RE.finditer(note):
            for tok in m.group(1).split():
                w = _core(tok)
                wl = re.sub(r'[^A-Za-z]', '', w).lower()
                if len(wl) < 4 or w not in quote or w in stated:
                    continue
                if w.isupper():
                    continue        # image_read cannot carry an all-capital name (its token needs a lower-case letter): the line keeps the layer's word and the note names both readings (FP4 lane K2, DEC-FP4-RULENARROW)
                if re.search(r'\bscan\b[^.;]{0,160}' + re.escape(w), note[m.end():m.end() + 260]):
                    continue        # the scan side of the same note sentence repeats the word unchanged: it is not a misprint (FP4 lane K1, DEC-FP4-RULENARROW)
                best = max(stated, key=lambda s: difflib.SequenceMatcher(None, wl, s.lower()).ratio(), default=None)
                if best and difflib.SequenceMatcher(None, wl, best.lower()).ratio() >= 0.62:
                    out.append(('FP3W_NAME_QUOTE_LAYER', "the note says the text layer reads %r and the quote keeps it, a misprint of %r that the line states: correct the quote on the scan with image_read (kind name; DEC-FP1A-NAMELETTER)" % (w, best)))
        if o.get('image_read') is None and SPLIT_RE.search(quote):
            out.append(('FP3W_SPLIT_DIGIT_TOKEN', "the quote holds the figure %r that the layer splits: read the scan and correct the token with image_read (DEC-FP1C-DIGITS)" % SPLIT_RE.search(quote).group(0)))
    all_text = ' '.join(_texts(o))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP3W_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    if lines and o.get('supersedes') in lines and o.get('field') == 'commander':
        msg = supersede_findings({o['id']: o, o['supersedes']: lines[o['supersedes']]}).get(o['id'])
        if msg:
            out.append(('FP3W_SUPERSEDE_OTHER_EVENT', msg))
    return out


def supersede_findings(lines):
    """{id: message} over the evidence lines of a group (or of all groups): a commander line that supersedes a line of another non-null change.event"""
    def ev(x):
        vv = x.get('value') if isinstance(x.get('value'), dict) else {}
        c = vv.get('change') if isinstance(vv.get('change'), dict) else {}
        return vv.get('event') or c.get('event')
    res = {}
    for lid, o in lines.items():
        s = o.get('supersedes') if isinstance(o, dict) else None
        if s and s in lines and o.get('field') == 'commander':
            a, b = ev(lines[s]), ev(o)
            if a and b and a != b:
                res[lid] = "the line supersedes %s, which carries another event of the man (%r against %r): two printed facts stay two live lines (DEC-FP1A-SUPERSEDE, DEC-FP2P-SUPERSEDE)" % (s, a, b)
    return res
