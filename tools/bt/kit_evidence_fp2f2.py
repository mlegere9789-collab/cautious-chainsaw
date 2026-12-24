"""FP7 fix lane F2 mechanical rules of the kit evidence checker (groups us-2c-1d, us-3c-2d, us-5c, us-6c, us-12c, army-hq, us-11c),
hooked in kit_evidence_check.py beside kit_evidence_fp2e3.py.

FP7 re-read the 427 lines that the FP5 fix lanes had edited (27 confirmed defects) and 800 fresh control lines (33 confirmed defects, 4.12 %). The faults of lane F2 are almost all faults of a note or of a quote
against the text layer or the scan. The families below repeat across the lines of the groups and were probed over every line of the 26 groups (the hits outside the seven groups are in
docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp7/fix/FAMILIES-OTHER-F2.json):

    FP7F2_FALSE_SENTENCE         a note, value note, value.detail or waiver that holds a sentence that the second readers of FP7 found false or unsupported and that was rewritten (the table FALSE_SENTENCES names
                                 each and what the source prints): McKeen cited for a halt of 1 July that his report does not print (31 lines of us-2c-1d), a nine-months' term that neither cited report prints,
                                 'runs the aggregates together' for the cells of a row, 'evening' for a fall that the report dates by no hour, a corps train for the division's train, an inference printed as fact
    FP7F2_NOTE_EDIT_HISTORY      a note that narrates an earlier version of its own line ('(it was 2 July before this review)'); DEC-QC23-EDITHISTORY, whose rule NOTE_EDIT_HISTORY missed this wording
    FP7F2_ENGAGED_PRINTED        a roster line whose value.engaged is 'not_stated' where its quote prints that the men went into the ranks or into the fight (the contract has yes / partly / no for a passage
                                 that says it; 'not_stated' is for a passage that says nothing of engagement)
    FP7F2_SAME_ROW_LAYER_SILENT  a line whose quote keeps a token of the text layer that a line of the same row (same source, same offset) corrects in its own ocr_corrected quote, where the note of the line names
                                 neither the layer's token nor the scan's (the pair us-12c:0063 and 0064: 'Cpl.' kept in one, corrected in the other, one note silent)
    FP7F2_QUOTE_MARK_SILENT      an exact-mode quote (no ocr_corrected, image_row or image_read) that keeps a glyph that the text layer reads for a printed mark inside or against a word ('t!ie' for the, 'wa!l' for was,
                                 two asterisks for an opening quotation mark, an asterisk and an apostrophe for a closing one) where no note, value note or waiver names the token (us-2c-1d:0248-0250, 0320, 0332, us-11c:0178)
"""
import difflib
import re

CODES = ('FP7F2_FALSE_SENTENCE', 'FP7F2_NOTE_EDIT_HISTORY', 'FP7F2_ENGAGED_PRINTED', 'FP7F2_SAME_ROW_LAYER_SILENT', 'FP7F2_QUOTE_MARK_SILENT')
LINE_CODES = CODES
GROUP_CODES = ()
FP7F2_WARNING_CODES = ('FP7F2_SAME_ROW_LAYER_SILENT', 'FP7F2_QUOTE_MARK_SILENT')          # six lines (SAME_ROW) and one line (QUOTE_MARK: cs-pender:0141) of other groups hold a hit (fp7/fix/FAMILIES-OTHER-F2.json); the coordinator promotes the rule by emptying this tuple and the ADVISORY entry of kit_evidence_rules.py

# (pattern, what the source prints): sentences found false or unsupported by the second readers of FP7 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"reports of Brooke, McKeen and Mulholland|Brooke, McKeen, Mulholland reports|miles south of Gettysburg that evening"),
     "McKeen's report (OR27-1-R078 pp. 381-382) prints nothing of 1 July; the '2 or 3 miles' of the evening of the 1st is Kelly's (R082 p. 386), Brooke prints 'about 3 miles from Gettysburg about 9.30 p. m.' (R092), Mulholland "
     "'within about 3 miles of Gettysburg' (R087) and Hancock 'about 3 miles in rear of the town' (R076); no report prints 'south'"),
    (re.compile(r"is the nine-months'? brigade of the First Corps"),
     "R069 (Stannard) and R070 (Randall) print 'Second Vermont Brigade' and 'First Army Corps', 'Third Div.' and no nine months' term"),
    (re.compile(r"runs the aggregates of the three rows together"),
     "the layer's '2 1 1' are the wounded-enlisted cells of the 121st New York and the 95th and 96th Pennsylvania (OR27-1 p. 181); the aggregates 2, 2, 1 are not in line in the layer"),
    (re.compile(r"the evening of 2 July, as the report and the casualty return put it"),
     "McCandless prints arrival 'about 1 p. m. of the 2d instant' and a position 'at 5 p. m.'; the sentence of Taylor's fall prints no hour and no 'evening', and the casualty return prints no day (OR27-1 p. 657)"),
    (re.compile(r"it guarded the corps trains"),
     "Opp prints 'detailed to guard wagon train of the Second Division, Third Corps' (OR27-1-R168 p. 557)"),
    (re.compile(r"Carr's table of the brigade \(p\. 545\) and Opp's report \(R168\) state no loss for the battle"),
     "Carr's table (p. 545) has no row for the 84th Pennsylvania and Opp's report prints no casualty figure: they are silent, they do not state 'no loss'"),
    (re.compile(r"The table's sixth entry for him is the second spell"),
     "the table does not say whether one man or two are meant (us-3c-2d:0028); the second spell is a reading, not a print"),
    (re.compile(r"but came from Baltimore: Col\. Wallace's report"),
     "Wallace's report (OR27-1-R284 p. 808) prints no Baltimore: 'yesterday' is 3 July and the First Eastern Shore reached the field then; the Baltimore march is Lockwood's for two other regiments (R282 p. 804)"),
    (re.compile(r"three regiments of Lockwood's brigade, which came from Baltimore"),
     "Lockwood's report has two regiments of the brigade marching from Baltimore (OR27-1-R282 p. 804); the First Eastern Shore reached the field on 3 July (R284 p. 808)"),
    (re.compile(r"with the Pennsylvania Reserves and the Third Brigade, Third Division, under his orders"),
     "Bartlett prints that he took command of the Third Brigade, Third Division, with his own and was to co-operate with Crawford, commanding Pennsylvania Reserves (OR27-1-R226 p. 671); the Reserves were not under his orders"),
    (re.compile(r"the sentence before the quote has the brigade arriving on the field"),
     "the sentence before 'Our loss was 2 privates wounded.' is about the Third Brigade masking his troops; the arrival ('a little after 5 p. m.') opens the paragraph (OR27-1-R226 p. 671)"),
    (re.compile(r"He left the corps on 1 July about 1\.10 p\.m\."),
     "Hancock prints 'at 1.10 o'clock I was on the road to Gettysburg' (OR27-1-R076 p. 368), with neither 'about' nor 'p. m.'"),
    (re.compile(r"Moody counts the two enlisted men who died of wounds among the wounded"),
     "Moody prints '17 wounded, two of whom have since died' and no killed; the return's 1 killed and 16 wounded enlisted men are also 17, so the difference of 20 against 19 is not explained by the two who died (OR27-1 pp. 182, 688)"),
]
EDIT_HISTORY = re.compile(r"\((?:it )?was [^)]{0,80}before this review[^)]*\)|\bbefore this review\b", re.I)
MARK = re.compile(r"[A-Za-z][!*~|^_][A-Za-z]|\*\*|[A-Za-z]\*['\"]|[A-Za-z]!\b")
WENT_IN = re.compile(r"\bwent into (?:the )?(?:ranks|fight|battle|action)\b", re.I)


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    ch = v.get('change')
    if isinstance(ch, dict) and isinstance(ch.get('detail'), str):
        out.append(ch['detail'])
    if isinstance(o.get('distinct_basis'), str):
        out.append(o['distinct_basis'])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    if isinstance(o.get('waive_numbers'), str):
        out.append(o['waive_numbers'])
    return out


_ROWS = {}


def _row_index(lines):
    """{(source_id, offset): [line objects]} of the evidence lines of the group (cached per group dict and size)"""
    key = (id(lines), len(lines))
    if key not in _ROWS:
        _ROWS.clear()
        idx = {}
        for o in lines.values():
            if isinstance(o, dict) and o.get('type') == 'evidence' and isinstance(o.get('quote'), str) and isinstance(o.get('offset'), int):
                idx.setdefault((o.get('source_id'), o['offset']), []).append(o)
        _ROWS[key] = idx
    return _ROWS[key]


def _word(t):
    return re.sub(r'[^A-Za-z0-9]', '', t)


def same_row_findings(o, lines):
    if not lines or o.get('quote_mode') == 'ocr_corrected' or 'image_read' in o or not isinstance(o.get('quote'), str) or not isinstance(o.get('offset'), int):
        return []
    sibs = [s for s in _row_index(lines).get((o.get('source_id'), o['offset']), []) if s is not o and s.get('quote_mode') == 'ocr_corrected' and s.get('quote') != o['quote']
            and difflib.SequenceMatcher(None, o['quote'], s['quote']).ratio() > 0.85]
    if not sibs:
        return []
    note = ' '.join(_texts(o))
    out = []
    for s in sibs:
        mine = set(re.findall(r'\S+', o['quote']))
        theirs = set(re.findall(r'\S+', s['quote']))
        kept = sorted(t for t in mine - theirs if _word(t))
        silent = [t for t in kept if t.strip('.,;:') not in note and _word(t) not in re.sub(r'[^A-Za-z0-9 ]', '', note)]
        if silent:
            out.append(('FP7F2_SAME_ROW_LAYER_SILENT', "the quote keeps %s of the text layer that the line %s of the same row corrects (%s), and the note names neither the layer's word nor the scan's: say what the layer prints and what the scan prints, or correct the quote as the other line does (DEC-QC25B-NAMETOKENS)" %
                        (', '.join(repr(t) for t in silent[:4]), s.get('id'), ', '.join(repr(t) for t in sorted(theirs - mine)[:4]))))
            break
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
            out.append(('FP7F2_FALSE_SENTENCE', 'the text holds a sentence that FP7 found false or unsupported (%s)' % why))
    for t in texts:
        if EDIT_HISTORY.search(t):
            out.append(('FP7F2_NOTE_EDIT_HISTORY', "the note narrates an earlier version of its own line ('%s'): a note states source reasoning only, no edit history (DEC-QC23-EDITHISTORY)" % EDIT_HISTORY.search(t).group(0)[:60]))
            break
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'roster' and v.get('engaged') == 'not_stated' and isinstance(o.get('quote'), str) and WENT_IN.search(o['quote']):
        out.append(('FP7F2_ENGAGED_PRINTED', "the quote prints that the men %r but value.engaged is 'not_stated': the contract has yes, partly or no for a passage that says it" % WENT_IN.search(o['quote']).group(0)))
    q = o.get('quote')
    if isinstance(q, str) and o.get('quote_mode') not in ('image_row', 'ocr_corrected') and 'image_read' not in o:
        toks = sorted({m.group(0) for m in MARK.finditer(q)})
        silent = [t for t in toks if t not in all_text and t.strip("'\"") not in all_text]
        if silent:
            out.append(('FP7F2_QUOTE_MARK_SILENT', "the quote keeps %s, a glyph that the text layer reads for a printed mark or letter, and no note names it: say what the layer prints and what the scan prints (page, pdf page, 300 dpi; DEC-QC24A-SCANREADING)" % ', '.join(repr(t) for t in silent[:4])))
    out += same_row_findings(o, lines)
    return out
