"""FP3 fix lane Z mechanical rules of the kit evidence checker (groups us-cav, us-5c, us-11c, us-6c, us-art-corps, us-art-reserve-horse),
hooked in kit_evidence_check.py beside kit_evidence_fp2s.py.

FP3 read 531 lines that the FP2 fix lanes changed, the 1,516 untouched lines that a risk model ranked highest and 200 control lines; the second readers confirmed defects and borderline lines in the six groups
of lane Z. The families below repeat as a template and were probed over every line of the 26 groups (hits outside the six groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp3/fix/FAMILIES-OTHER-Z.json):

    FP2Z_DEDICATION_READ          a note that says a sketch, notes or account was 'read at' or 'written for' the monument dedication: the volumes print the heading of the dedication and the heading of the sketch
                                  ('HISTORICAL SKETCH', 'HISTORICAL NOTES'), not that the text was read or written for the occasion (DEC-QC22-NOTEPRINT, DEC-QC24A-NOTECLAIMS)
    FP2Z_EMPTY_QUOTED_WAIVER      a waiver or note that says the printed figure is the bound ('') with nothing between the quotation marks
    FP2Z_NOTE_QUOTE_PRINTS_KILLED a note that says the quote prints men 'killed' where no word of the quote is 'killed' (a loss set against a wounding is read as killed: inferred, DEC-FP1B-KINDS)
    FP2Z_BADGE_ASOF_START         a line of Toombs, New Jersey Troops in the Gettysburg Campaign (NJ-TOOMBS-1888) whose as_of opens on 1 June 1863: the title page prints 'from June 5 to July 31, 1863'
    FP2Z_TOTAL_FAIRFIELD_CAVEAT   a total row of the return of casualties (OR27-1-R013 p. 185) that includes the 6th United States (Total Reserve Brigade, Total First Division, Total Cavalry Corps) and does not carry the
                                  footnote '* Losses occurred at Fairfield, Pa.' (DEC-FP1C-CAVEAT)
    FP2Z_NAME_LETTER_QUOTE        a commander line of an organization-table row whose quote keeps the layer's 'II.' for the initial H. of the name that value.name states, without the scan reading (DEC-FP1A-NAMELETTER)
    FP2Z_PAGE_NULL_SCAN_HELD      a line of a source whose scan is held under tmp/ (the table HELD_PAGE_SOURCES) with printed_page null: the running heads of the scan give the page
    FP2Z_FALSE_SENTENCE           a note, value note, value.exchange, value.place, value.detail or waiver that holds one of the sentences that the second readers of FP3 found false and that were rewritten (the table FALSE_SENTENCES below)

Seven of the eight stand at error with no hit in the 26 groups. FP2Z_BADGE_ASOF_START stands at warning (FP2Z_WARNING_CODES and RU.ADVISORY) while one line of us-12c, a group that lane Z does not own, holds a hit
(FAMILIES-OTHER-Z.json); the coordinator promotes it by emptying FP2Z_WARNING_CODES once that line is fixed."""
import re

CODES = ('FP2Z_DEDICATION_READ', 'FP2Z_EMPTY_QUOTED_WAIVER', 'FP2Z_NOTE_QUOTE_PRINTS_KILLED', 'FP2Z_BADGE_ASOF_START', 'FP2Z_TOTAL_FAIRFIELD_CAVEAT', 'FP2Z_NAME_LETTER_QUOTE', 'FP2Z_PAGE_NULL_SCAN_HELD', 'FP2Z_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2Z_WARNING_CODES = ('FP2Z_BADGE_ASOF_START',)

DEDICATION_RX = re.compile(r"\b(?:read at|written for|read on|delivered at the writing of)\s+(?:the\s+|its\s+)?(?:monument\s+)?dedication\b", re.I)
EMPTY_WAIVER_RX = re.compile(r"\((?:''|\"\")\)")
KILLED_CLAIM_RX = re.compile(r"the quote prints (?:a |an |the )?(?:corporal|private|sergeant|officer|man|men)\b[^.]{0,80}?\bkilled\b", re.I)
FAIRFIELD_LABELS = ('Total Reserve Brigade', 'Total First Division', 'Total Cavalry Corps')
# (group, source id) of the lines whose scan is held (the volume is under tmp/digits2/pdf) and whose printed page the running heads of the scan give
HELD_PAGE_SOURCES = {('us-cav', 'us-cav:0001'), ('us-cav', 'us-cav:0002'), ('us-cav', 'us-cav:0003'), ('us-cav', 'us-cav:0288'), ('us-5c', 'us-5c:0214'), ('us-5c', 'us-5c:0217'), ('us-5c', 'us-5c:0218'),
                     ('us-11c', 'us-11c:0284'), ('us-11c', 'OH-DED-1887'), ('us-art-corps', 'us-art-corps:0002'), ('us-art-reserve-horse', 'us-art-reserve-horse:0001')}

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP3 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"the 44th Regiment oration of 3 July 1893"),
     "the sentence on the Zouave uniforms stands in the Historical Sketch that is printed after the oration of the 44th Regiment dedication (3 July 1893, NY at Gettysburg vol. 1 p. 368), not in the oration, which ends on p. 367"),
    (re.compile(r"The date is the middle of that winter"),
     "the history prints 'During the following winter' and no day: the line's as_of is the whole winter and the note cannot say that the date is its middle"),
    (re.compile(r"printed page 915"),
     "leaf 500 of the held volume New York at Gettysburg vol. 2 prints the running head 917; page 915 is another leaf"),
    (re.compile(r"exchanged for the Harper's Ferry muskets"),
     "Pennsylvania at Gettysburg vol. 1 pp. 311-312 prints that the Harper's Ferry muskets were exchanged for Austrian rifles of .54 caliber, not the rifles for the muskets"),
    (re.compile(r"the head of p\. 59 is not printed in the layer"),
     "the text layer of Parker's Twenty-second Massachusetts prints 'SECOND SHARPSHOOTERS AND THIRD BATTERY. 59' (letters damaged, folio intact) before the passage"),
    (re.compile(r"The row prints neither the word Infantry"),
     "the row prints '4th New Jersey (three companies)' without the word Infantry; the designation adds the arm word, as every regiment row of the table does, and the note cannot say that the designation is the row's own words"),
    (re.compile(r"twelve years after the war"),
     "Rodenbough's From Everglade to Canon was printed in 1875: ten years after the war, twelve after the battle"),
    (re.compile(r"the one case of a man bayoneted that he finds on record"),
     "Bachelder prints 'there is only one which now occurs to me ... on record, in the reports of the battle of Gettysburg': the only case that occurs to him, not one that he finds on record"),
    (re.compile(r"as 'the Seventeeth Pennsylvania Cavalry' \(the heading is damaged\)"),
     "the scan of p. 1148 prints 'Seventeeth' (a misprint of the volume): the heading is not damaged and the layer's reading is the print"),
    (re.compile(r"part of them returned later in the day"),
     "the report prints the leaving of the 100 enlisted men and 3 officers on the morning of 1 July; the return of a part of them is a later sentence that no quote or anchor of the detachment line carries"),
    (re.compile(r"Fifth Corps, until May 1863"),
     "General Order No. 99 (4 May 1863) says that a portion of the 5th New York is to leave the army: nothing in it ends the regiment's place in the Fifth Corps"),
    (re.compile(r"the page says that 34 men of that company reached Smethport"),
     "Thomson prints 'collecting by the evening of the 21st, 34 men went with them to Smethport': the men had collected by the 21st, and the page does not say that they reached Smethport that evening"),
    (re.compile(r"first three figures were read from the scan and checked against the columns of the printed totals"),
     "only the officers (5,145) and the men (80,923) of the block of 31 July close on the printed totals; the aggregate column adds to more than its printed total 100,152"),
    (re.compile(r"The quote prints a corporal and a private killed"),
     "Smith's sentence prints 'the loss of 2 brave men ... and the wounding of 10 privates': the word killed is not printed there (the kinds are read from the contrast and the return)"),
]


def _texts(o):
    """[text] of the note, the value note, detail, exchange and place, the waivers and the distinct basis"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail', 'exchange', 'place', 'statement'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    for k in ('distinct_basis', 'waive_numbers'):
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
    if DEDICATION_RX.search(all_text):
        out.append(('FP2Z_DEDICATION_READ', "the text says that a sketch or account was 'read at' or 'written for' the monument dedication: the volume prints the heading of the dedication and the heading of the sketch (HISTORICAL SKETCH, HISTORICAL NOTES), not the occasion of the text; say what the heading prints"))
    if EMPTY_WAIVER_RX.search(all_text):
        out.append(('FP2Z_EMPTY_QUOTED_WAIVER', "the text holds empty quotation marks ('') where it should say what the source prints"))
    if isinstance(o.get('note'), str) and KILLED_CLAIM_RX.search(o['note']) and 'killed' not in quote.lower():
        out.append(('FP2Z_NOTE_QUOTE_PRINTS_KILLED', "the note says the quote prints men killed but no word of the quote is 'killed': say what the sentence prints (loss, wounding) and that killed is read from the contrast or the return, and make the line inferred"))
    if o.get('source_id') == 'NJ-TOOMBS-1888' and isinstance(o.get('as_of'), str) and o['as_of'].startswith('1863-06-01'):
        out.append(('FP2Z_BADGE_ASOF_START', "as_of opens on 1 June 1863: the title page of Toombs prints 'from June 5 to July 31, 1863', so the declared bound is 5 June"))
    if o.get('report_id') == 'OR27-1-R013' and v.get('label_read') in FAIRFIELD_LABELS and o.get('printed_page') in (185, 186):
        if 'Fairfield' not in (o.get('note') or '') or 'Fairfield' not in str(v.get('scope') or ''):
            out.append(('FP2Z_TOTAL_FAIRFIELD_CAVEAT', "the total row includes the 6th United States row, whose footnote prints '* Losses occurred at Fairfield, Pa.': say so in the note and in value.scope (DEC-FP1C-CAVEAT)"))
    if o.get('field') == 'commander' and o.get('basis') == 'organization_table' and o.get('quote_mode') != 'ocr_corrected' and isinstance(v.get('name'), str):
        m = re.search(r"(\w+) II\.", quote)
        if m and re.search(r"\b%s H\." % re.escape(m.group(1)), v['name']):
            out.append(('FP2Z_NAME_LETTER_QUOTE', "the quote keeps the layer's 'II.' for the initial H. of %r that value.name states: correct the letter to the scan with an image_read of kind name (DEC-FP1A-NAMELETTER)" % v['name']))
    if o.get('printed_page') is None and o.get('id') and (str(o['id']).split(':')[0], o.get('source_id')) in HELD_PAGE_SOURCES:
        out.append(('FP2Z_PAGE_NULL_SCAN_HELD', "printed_page is null although the scan of the source is held: read the printed page from the running heads of the scan"))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2Z_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    return out
