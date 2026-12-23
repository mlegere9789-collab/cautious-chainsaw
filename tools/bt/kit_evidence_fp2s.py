"""FP2 fix lane S mechanical rules of the kit evidence checker (groups cs-anderson, cs-art-1c, cs-art-2c, cs-art-3c, cs-cav, cs-early, cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-pender, cs-pickett, cs-rodes),
hooked in kit_evidence_check.py beside kit_evidence_fp1h.py.

FP2 re-read the 1,417 lines that the FP1 fix lanes changed and 300 untouched control lines (confirmed: 83 defects in the changed lines, 9 in the control lines, 122 borderline). The families below repeat as
a template in the lines of lane S and were probed over every line of the 26 groups (hits outside the thirteen groups are in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp2/fix/FAMILIES-OTHER-S.json):

    FP2S_EARLY_PAGE_SPAN          a waiver or note that puts Early's 4 June to 11 June account at 'p. 236 to p. 238': the sentence of 4 June is on p. 237 (folio 237 of the Autobiographical Sketch), p. 236 opens the chapter
    FP2S_NOTE_GAP_LINE_POINTER    a note that sends the reader to 'the gap line': a pointer at another line of the file reads as nothing in the shipped text (DEC-FP1D-NOTEPOINTER); say what the searches found
    FP2S_COLONEL_RANK_WORD        a note that says the table 'prints the colonel here' on a line whose value.rank is not Colonel (the row of the 18th Georgia prints the lieutenant colonel)
    FP2S_TABLE_CLAUSE_OFF_TABLE   a value.detail that opens with the organization-table clause 'Read from the table entries that follow the heading ...' on a line that is not an organization-table row
    FP2S_SURNAME_NOT_IN_QUOTE     a note that says 'The quote prints the surname' where the surname of value.name stands in no word of the quote (it is in an anchor, or nowhere; a suffix such as jr. is not the surname)
    FP2S_PAGE_NOT_GIVEN           a note that says that the text file gives no page ('the page is not given by the text file') where the running heads of the held text give it
    FP2S_FIELD_RETURN_HEADING     a note of a row of the field return of 20 July 1863 (OR27-2 p. 291) that says the heading of the row is damaged in the layer but not what the scan prints ('FIELD RETURN FOR JULY 20.')
    FP2S_EARLY_SPAN_10_JUNE       a line that quotes one of Early's three sentences of the Culpeper stay (small arms taken from the enemy, shoes, bayonets) with the span 4 to 11 June and no anchor on the division's report
                                  'of the 10th of June' (DEC-FP1H-EARLYSPAN)
    FP2S_FALSE_SENTENCE           a note, value note or waiver that holds one of the sentences that the second readers of FP2 found false and that were rewritten (the table of the sentences is FALSE_SENTENCES below)

FP2S_SURNAME_NOT_IN_QUOTE stands at warning (FP2S_WARNING_CODES) while two lines of us-2c-2d3d, a group that lane S does not own, hold a hit; the coordinator promotes it by emptying FP2S_WARNING_CODES once they are fixed."""
import re

CODES = ('FP2S_EARLY_PAGE_SPAN', 'FP2S_NOTE_GAP_LINE_POINTER', 'FP2S_COLONEL_RANK_WORD', 'FP2S_TABLE_CLAUSE_OFF_TABLE', 'FP2S_SURNAME_NOT_IN_QUOTE', 'FP2S_PAGE_NOT_GIVEN', 'FP2S_FIELD_RETURN_HEADING',
         'FP2S_EARLY_SPAN_10_JUNE', 'FP2S_FALSE_SENTENCE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2S_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

SUFFIXES = ('jr', 'sr', 'ii', 'iii', 'iv')
TABLE_CLAUSE = 'Read from the table entries that follow the heading'
EARLY_OFFSETS = (588253, 588425, 588602)                       # the bayonet, small arms and shoes sentences of Early's Autobiographical Sketch (p. 238)
EARLY_SPAN = '1863-06-04/1863-06-11'
EARLY_10_JUNE = 'tri-monthly report of my division of the 10th of June'
FIELD_RETURN_DAMAGED = 'whose own heading the text layer prints damaged'

# (pattern, what is false, what the source prints): sentences found false by the second readers of FP2 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"the division reached the field after dark on 1 July"),
     "McLaws' division reached Marsh Creek, 4 miles from Gettysburg, a little after dark on 1 July (Longstreet, OR27-2-R430 p. 358), not the field"),
    (re.compile(r"the rest of the army's arms were still the old calibre"),
     "Alexander prints that most of the army's arms were the old calibre .69 smooth-bore, not all the rest"),
    (re.compile(r"order of battle of 30 April 1863 in the same volume prints"),
     "OR-25-1 prints no Confederate order of battle of 30 April 1863; 'Latham's battery, four guns' is in Pendleton's proposed organization (p. 618), 'Latham's (North Carolina) (Branch Artillery)' in General Orders No. 20 of 15 February 1863"),
    (re.compile(r"'Brigadier' is the rank of the table \(OR27-2 pp\. 631, 633\)"),
     "OR27-2 pp. 631 and 633 are Lang's report and print no table and no rank for Perry; 'Brigadier-General Perry' is printed in CMH vol. XI p. 149"),
    (re.compile(r"R548, p\. 667"),
     "the report of Brig. Gen. J. H. Lane with 660 out of 1,355 is R558 p. 667; R548 is Major John Lane's report of the Sumter battalion"),
    (re.compile(r"met a line of Yankees at the wall of the Union position|about his own bayonet at the wall"),
     "Easley (Common Pride and Fame II p. 398) ran into the line of Yankees and lowered his bayonet before he reached the stone fence"),
    (re.compile(r"its ordinals count the regiment's days in action"),
     "the chapter's ordinals do not count the regiment's days in action: 'first day' (Moore), 'second day' (Gardner, wounded in the same charge) and 'third day' (Fleming) disagree with Lang's letter"),
    (re.compile(r"An article in Battles and Leaders \(from the Bivouac of March 1887\) on Archer's Tennessee brigade"),
     "the article is J. B. Smith, 'The Charge of Pickett, Pettigrew, and Trimble' (BL-3 p. 354); Archer's brigade is one paragraph of it"),
    (re.compile(r"The sentence that follows the quoted one reads"),
     "'With this affair the fighting on July 2 terminated' is part of the quote of cs-early:0121, not a sentence that follows it; Hoke's absence is in the last paragraph, p. 473"),
    (re.compile(r"\(the brigade inspection reports of 10 June\)"),
     "Early does not say that the brigade inspection reports of the shortage paragraph are those of 10 June; they are probably those, though the sentence does not say so"),
]


def _norm(s):
    return re.sub(r'[^a-z]', '', str(s or '').lower())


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
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if 'p. 236 to p. 238' in all_text:
        out.append(('FP2S_EARLY_PAGE_SPAN', "the text puts Early's account of 4 to 11 June at 'p. 236 to p. 238': p. 236 opens the chapter (no sentence of 4 June); the sentence of 4 June is on p. 237 and the shoe sentence on p. 238"))
    if re.search(r'\(see the gap line\)', all_text):
        out.append(('FP2S_NOTE_GAP_LINE_POINTER', "the text sends the reader to 'the gap line': say what the searches found ('in the held texts searched') (DEC-FP1D-NOTEPOINTER)"))
    if 'prints the colonel here' in note and v.get('rank') not in (None, 'Colonel'):
        out.append(('FP2S_COLONEL_RANK_WORD', "the note says the table 'prints the colonel here' but value.rank is %r: say the rank the row prints" % v.get('rank')))
    if isinstance(v.get('detail'), str) and v['detail'].startswith(TABLE_CLAUSE) and o.get('basis') != 'organization_table':
        out.append(('FP2S_TABLE_CLAUSE_OFF_TABLE', "value.detail opens with the organization-table clause on a line whose basis is %r: no table entry follows a heading here; state what the passage prints" % o.get('basis')))
    if 'The quote prints the surname' in note and isinstance(v.get('name'), str):
        parts = [w for w in v['name'].split() if _norm(w) not in SUFFIXES]
        if parts and _norm(parts[-1]) not in _norm(o.get('quote')):
            out.append(('FP2S_SURNAME_NOT_IN_QUOTE', "the note says the quote prints the surname %r, but no word of the quote does (it is in an anchor or in another passage): say where it is printed" % parts[-1]))
    if re.search(r'the page is not given by the text file|page is not given by the text', all_text):
        out.append(('FP2S_PAGE_NOT_GIVEN', "the text says the page is not given: the running heads of the held text give it; cite the printed page"))
    if FIELD_RETURN_DAMAGED in note and 'FIELD RETURN FOR JULY 20' not in note:
        out.append(('FP2S_FIELD_RETURN_HEADING', "the note says the heading of the field return of 20 July is damaged in the layer but not what the scan prints: the scan prints 'FIELD RETURN FOR JULY 20.' above the table"))
    if o.get('as_of') == EARLY_SPAN and o.get('offset') in EARLY_OFFSETS and o.get('field') in ('arms', 'dress'):
        anchors = ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
        if EARLY_10_JUNE not in anchors:
            out.append(('FP2S_EARLY_SPAN_10_JUNE', "Early's sentence is dated by the span 4 to 11 June: the page before it prints the division's tri-monthly report 'of the 10th of June'; anchor it and say that the sentence prints no day of its own (DEC-FP1H-EARLYSPAN)"))
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2S_FALSE_SENTENCE', 'the text holds a sentence that FP2 found false (%s)' % why))
    return out
