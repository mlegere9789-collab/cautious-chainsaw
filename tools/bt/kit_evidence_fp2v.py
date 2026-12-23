"""FP3 fix lane V mechanical rules of the kit evidence checker (group us-2c-2d3d), hooked in kit_evidence_check.py beside the other lanes' rules (module kit_evidence_fp2v).

FP3 read 531 lines that the FP2 lanes changed, the 1,516 untouched lines a risk model ranked highest and 200 control lines. The families below repeat as a template in the lines of lane V and were probed over
every line of the 26 groups (hits outside us-2c-2d3d are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp3/fix/FAMILIES-OTHER-V.json):

    FP2V_COMPANY_UNDECLARED         an officer line whose value.company is empty and whose note names 'Company X' without saying that the company stays out of value.company (DEC-QC27B-VALUES: a value carries the
                                    company only where the quote or an anchor prints it); the reader sees the note name a company beside company null
    FP2V_NOTE_NEXT_LINE_POINTER     a note, value note or waiver that points at a neighbouring evidence line '(next line)', '(next lines)', '(line below)': the shipped text says what the passage says (DEC-FP1D-NOTEPOINTER)
    FP2V_SHARE_MAJORITY_NOT_PRINTED a dress or arms item whose share is majority or most where the quote prints no word of quantity: the share is the line's reading of 'the men' (DEC-FP2R-SHARE, extended)
    FP2V_QUOTE_OTHER_ENTRY          a casualty-list officer line whose quote lacks the man's own printed rank and carries the next officer's entry: the quote is the man's own entry
    FP2V_NOTE_INTACT_DAMAGED_QUOTE  a note that says 'the words quoted are intact' where the quote holds a character that no word of the page has (< > | ^ ~ [ ] { }): the layer's misprint stands in the quote
    FP2V_FOX_TABLE_CAVEAT           a casualties line from Fox's table of Harrow's brigade (FOX-S002) whose text does not carry the footnote of the wounded column, 'Including the mortally wounded' (DEC-FP1C-CAVEAT)
    FP2V_FALSE_SENTENCE             a note, value note or waiver that holds one of the sentences that the second readers of FP3 found false and that were rewritten (the table FALSE_SENTENCES below)

FP2V_COMPANY_UNDECLARED, FP2V_NOTE_NEXT_LINE_POINTER, FP2V_SHARE_MAJORITY_NOT_PRINTED and FP2V_QUOTE_OTHER_ENTRY stand at warning (FP2V_WARNING_CODES) while lines of groups that lane V does not own hold hits
(fp3/fix/FAMILIES-OTHER-V.json); the coordinator promotes them by emptying FP2V_WARNING_CODES once those lines are fixed. The other three rules are errors with no hit in the 26 groups."""
import re

CODES = ('FP2V_COMPANY_UNDECLARED', 'FP2V_NOTE_NEXT_LINE_POINTER', 'FP2V_SHARE_MAJORITY_NOT_PRINTED', 'FP2V_QUOTE_OTHER_ENTRY', 'FP2V_NOTE_INTACT_DAMAGED_QUOTE', 'FP2V_FOX_TABLE_CAVEAT', 'FP2V_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2V_WARNING_CODES = ('FP2V_COMPANY_UNDECLARED', 'FP2V_NOTE_NEXT_LINE_POINTER', 'FP2V_SHARE_MAJORITY_NOT_PRINTED', 'FP2V_QUOTE_OTHER_ENTRY')

COMPANY = re.compile(r'\b(?:Company|Co\.) ([A-K])\b')
COMPANY_DECLARED = re.compile(r'stays out of value\.company|value\.company (?:stays|is|remains) (?:null|empty)|company stays (?:null|out)|value\.company stays out')
POINTER = re.compile(r'\((?:the )?(?:next|following|previous) lines?\b|\(lines? (?:above|below)\b', re.I)
QUANTITY = re.compile(r"\b(?:most|majority|generally|chiefly|mostly|largely|nearly all|almost all|all of|usually|ordinar\w*|general|thirds?|fourths?|every|each|the rest|the remainder|remain\w*|except\w*|exception|compan(?:y|ies)|predominat\w*)\b", re.I)
ENTRY_END = re.compile(r'\b(?:Infantry|Cavalry|Artillery|Battery|Sharpshooters)\.')
DAMAGED = re.compile(r'[<>|^~\[\]{}]')
INTACT = re.compile(r'words quoted are intact|quoted words are intact', re.I)
FOX_CAVEAT = 'mortally'

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP3 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"where it first names the colonel of the 19th Maine"),
     "the book first names Colonel Heath by his surname in the passage and prints the full name 'Francis E. Heath' later (MN-1ST-1916 offsets 662059 and 671126)"),
    (re.compile(r"no passage of the report names both"),
     "Bull's report (OR27-1-R128 p. 472) prints 'Colonel Sherrill, One hundred and twenty-sixth New York Volunteers'"),
    (re.compile(r"Held texts of the regiment give no day for the Lieutenant Colonel"),
     "the Massachusetts roll (vol. 2, field and staff of the 19th Infantry) prints of Wass 'wounded July 3, 1863, at Gettysburg, Penna.'"),
    (re.compile(r"boxes of Zouave uniforms were destroyed at White House Landing in June 1862"),
     "Cowtan p. 83 prints that the boxes arrived at the Landing and were consigned to destruction when the base was abandoned, with no month"),
    (re.compile(r"R103 pp\. 425-426"),
     "Darrow's report (OR27-1-R103) is on p. 426 only"),
    (re.compile(r"PA-GB-1904 p\. 415-416"),
     "the sentence of the regiment's address stands on p. 415 of Pennsylvania at Gettysburg (1904)"),
    (re.compile(r"names the regiment by number without the state"),
     "the letter (PA-GB-1914 vol. 2 p. 1087) prints 'the Seventy-second Pennsylvania Infantry' in full"),
    (re.compile(r"the sentence that follows the quote says the loss was 'in the two days of battle'"),
     "in the History of the First Minnesota the sentence after the quote is the muster of the end of July; 'the two days of battle' is the second sentence after it"),
    (re.compile(r"the sentence before the quote gives 'When mustered, September 2, 1861"),
     "Ford prints the muster sentence two sentences before 'They were armed with heavy telescopic rifles'"),
    (re.compile(r"1 August 1862 and 31 August 1862 are the month read from that sequence"),
     "Page prints 'By August 22d the last man had enlisted' before the passage and 'August 23d the regiment was mustered' after it"),
    (re.compile(r"the regiment's line on the afternoon and evening of 2 July"),
     "Smith's Adams passage prints 'This was late in the afternoon' and no evening"),
    (re.compile(r"the share is 'majority' for the text's 'the men'|The share is 'majority' for the text's 'the men'|the share 'majority' is the text's 'the men'"),
     "a text that says 'the men' prints no share"),
]


def _texts(o):
    """[text] of the note, the value note and detail, and the waivers"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for k in ('distinct_basis',):
        if isinstance(o.get(k), str):
            out.append(o[k])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    printed = quote + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
    if o.get('field') == 'officer' and not v.get('company') and not COMPANY_DECLARED.search(all_text):
        letters = sorted({m.group(1) for m in COMPANY.finditer(all_text) if not re.search(r'\b(?:Company|Co\.) %s\b' % m.group(1), printed)})
        if letters:
            out.append(('FP2V_COMPANY_UNDECLARED', "the note names Company %s while value.company is empty: say that the company stays out of value.company because neither the quote nor an anchor prints it (DEC-QC27B-VALUES), or carry it" % '/'.join(letters)))
    if POINTER.search(all_text):
        out.append(('FP2V_NOTE_NEXT_LINE_POINTER', "the text points at a neighbouring line ('(next lines)', '(line below)'): say what the passage says and where it stands (DEC-FP1D-NOTEPOINTER)"))
    if o.get('field') in ('dress', 'arms', 'flags') and quote and not QUANTITY.search(quote):
        for it in (v.get('items') or v.get('weapons') or []):
            if isinstance(it, dict) and it.get('share') in ('majority', 'most'):
                out.append(('FP2V_SHARE_MAJORITY_NOT_PRINTED', "the item %r carries share %s but the quote prints no word of quantity: a share the source does not print is null (DEC-FP2R-SHARE)" % (str(it.get('printed'))[:60], it['share'])))
    if o.get('field') == 'officer' and o.get('basis') == 'casualty_list' and isinstance(v.get('rank_printed'), str) and quote:
        if v['rank_printed'].strip() not in quote and len(ENTRY_END.findall(quote)) >= 2:
            out.append(('FP2V_QUOTE_OTHER_ENTRY', "the quote omits the man's own printed rank (%r) and carries the next officer's entry: quote the one entry as the list prints it" % v['rank_printed']))
    if INTACT.search(all_text) and DAMAGED.search(quote):
        out.append(('FP2V_NOTE_INTACT_DAMAGED_QUOTE', "the note says the words quoted are intact but the quote holds the layer's misprint (%r): name the misprint and what the scan prints" % DAMAGED.search(quote).group(0)))
    if o.get('report_id') == 'FOX-S002' and str(o.get('unit_id')).startswith('us-2c-2d-harrow') and o.get('field') == 'casualties' and isinstance(v.get('wounded'), dict) and v['wounded'] and FOX_CAVEAT not in all_text:
        out.append(('FP2V_FOX_TABLE_CAVEAT', "Fox's table prints 'Wounded.' with the footnote 'Including the mortally wounded': the caveat travels with the wounded figure and the total (DEC-FP1C-CAVEAT)"))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2V_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    return out
