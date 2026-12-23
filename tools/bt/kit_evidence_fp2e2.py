"""FP6 fix lane E2 rules of the kit evidence checker (groups us-2c-1d, us-3c-1d, us-3c-2d, us-5c, us-6c, us-12c, army-hq), hooked in kit_evidence_check.py beside kit_evidence_fp2d2.py.

FP6 re-read the 427 lines that the FP5 fix lanes edited and 800 fresh control lines; its second readers confirmed defects and borderline lines in the seven groups of lane E2. The families below repeat as a
template and were probed over every line of the 26 groups (hits outside the seven groups: docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp6/fix/FAMILIES-OTHER-E2.json):

    FP2E2_FALSE_SENTENCE             a note, value note, check or waiver that holds a sentence that the second readers of FP6 found false and that was rewritten (the table FALSE_SENTENCES names each and what the
                                     source prints): a report named for the wrong author or level, a chapter heading that is the previous chapter, a printed hour attached to the wrong event, a layer reading
                                     given as the print, a sum or a diagnosis that the blotted cells of a scan cannot support, a row label given to the wrong row
    FP2E2_QUOTE_LAYER_WORD_SILENT    an exact-mode or image_row quote (no ocr_corrected, no image_read) that keeps a word the text layer damaged in a heading or label (the table LAYER_WORDS: 'Cforps' for Corps,
                                     'Mrst' for First, 'McKrrn' for McKeen, 'Tldrd' for Third, "Driytuh'" for Brigade, '.jr.' for ', jr.') where no note, value note, check or waiver names the word (DEC-FP4C4-DAMAGE)

The rules stand at error with no hit in the 26 groups after the lane's edits."""
import re

CODES = ('FP2E2_FALSE_SENTENCE', 'FP2E2_QUOTE_LAYER_WORD_SILENT')
LINE_CODES = CODES
GROUP_CODES = ()
FP2E2_WARNING_CODES = ()

# the damaged words of headings and labels that exact quotes kept: the word the layer prints and the word the page prints
LAYER_WORDS = {'Cforps': 'Corps', 'Mrst': 'First', 'McKrrn': 'McKeen', 'Tldrd': 'Third', 'Driytuh': 'Brigade', '.jr.': ', jr.'}

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP6 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"Cooper's report of the brigade|the span 2 to 3 July is that of the regiment's brigade at Gettysburg"),
     "OR27-1-R178 (No. 178) is Maj. Frederick Cooper's report of the Seventh New Jersey itself: its heading, 'the part performed by this regiment during the late engagement at Gettysburg, Pa., July 2 and 3', is on p. 578"),
    (re.compile(r"it stands in Chapter XLIV, headed 'THE THIRD DAY'S BATTLE'"),
     "the passage of the 1st Minnesota history stands in Chapter XLV, 'THE FIRST MINNESOTA ON THE THIRD DAY'; Chapter XLIV ('THE THIRD DAY'S BATTLE') is the chapter before it"),
    (re.compile(r"adds to 100,202|\(perhaps the blotted Engineer Brigade 452\) is 50 out|one cell of it .{0,60} is 50 out"),
     "the aggregate-present column of the July 31 abstract (OR27-1 p. 152) does not close on its printed total (100,152) on any one reading of its blotted cells; no cell is the one that is 50 out"),
    (re.compile(r"adds to 105,673|infantry-officers column to 4,745"),
     "the aggregate (105,623) and infantry-officers (4,695) columns of the July 20 abstract (OR27-1 p. 152) close on the scan when the Engineer Brigade's smeared 426 and the Artillery Reserve's blotted 36 are read"),
    (re.compile(r"OR27-1 p\. 162: \"Col\. Kennee Gaeeaed\"\)"),
     "OR27-1 p. 162 prints 'Col. KENNER GARRARD.' under the Third Brigade heading and 'Col. Kenner Garrard.' in the 146th New York row; 'Kennee Gaeeaed' is the text layer's reading of the heading"),
    (re.compile(r"Bartlett wrote the \"additional report of the movements of the Third Division\" for 5 to 25 July"),
     "the sentence 'At 8 a. m., July 4, I was assigned to the command of the Third Division' is in Bartlett's report of 6 August 1863 (Second Brigade, First Division); the additional report of 15 August on the Third Division begins below that signature (OR27-1-R226 p. 671)"),
    (re.compile(r"The OCR prints the label as \"\]3th Pennsylvania Reserves\"\. The unit was not engaged"),
     "']3th Pennsylvania Reserves' (offset 594762) is the text layer's reading of the 12th Pennsylvania Reserves row of Fisher's Third Brigade block (OR27-1 p. 180), not the label of the 13th Pennsylvania Reserves (1st Rifles) row"),
    (re.compile(r"The OCR lost the row label of 12th Pennsylvania Reserves"),
     "the text layer prints the label of the 12th Pennsylvania Reserves row (OR27-1 p. 180) damaged, as ']3th Pennsylvania Reserves' (offset 594762)"),
    (re.compile(r"Vincent sent to Little Round Top between 4 and 5 p\.m\.|and entering the field between 4 and 5 p\.m\."),
     "Barnes' report (OR27-1 p. 600) prints 'Between 4 and 5 o'clock in the afternoon, orders were received from General Sykes to move toward the left and to the front'; the head of the column entered the field and Vincent was sent to Round Top 'soon after'"),
    (re.compile(r"\(about 250 characters after the quote\)"),
     "Walker (p. 301): 'on the second and third days' stands in the sentence directly before the quote (46 characters before it)"),
]


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement', 'scope', 'exchange'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for it in (v.get('items') or v.get('weapons') or []):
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


def _inside_narrative_false(o, text):
    """'the sentence lies inside the narrative of 2 July' of the two sentences of Birney's closing summary (OR27-1 p. 484, offsets 1693061 and 1693878), which stand after 'My division was relieved from the front line ... toward dusk'"""
    return o.get('source_id') == 'OR27-1' and o.get('offset') in (1693061, 1693878) and re.search(r'lies inside the narrative of 2 July', text) is not None


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2E2_FALSE_SENTENCE', 'the text holds a sentence that FP6 found false (%s)' % why))
    if _inside_narrative_false(o, all_text):
        out.append(('FP2E2_FALSE_SENTENCE', "the text says the sentence 'lies inside the narrative of 2 July'; on OR27-1 p. 484 the sentence stands in Birney's closing summary of the engagement, after 'My division was relieved from the front line ... toward dusk' and before the account of 3 July"))
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if o.get('quote_mode') != 'ocr_corrected' and not o.get('image_read'):
        for w, right in LAYER_WORDS.items():
            pat = re.escape(w) if w.startswith('.') else r'(?<![A-Za-z])' + re.escape(w) + r'(?![A-Za-z])'
            if re.search(pat, quote) and w not in all_text:
                out.append(('FP2E2_QUOTE_LAYER_WORD_SILENT', "the quote keeps the text layer's damaged word %r (a misprint of %r) and no note, value note, check or waiver says so: say that the layer prints it and what the scan prints" % (w, right)))
    return out
