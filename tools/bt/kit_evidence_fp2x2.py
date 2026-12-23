"""FP3 fix lane X2 mechanical rules of the kit evidence checker (groups army-hq, us-3c-2d and us-12c), hooked in kit_evidence_check.py beside kit_evidence_fp2s.py.

FP3 read 531 lines that the FP2 fix lanes changed, the 1,516 untouched lines that a risk model ranked highest and 200 random control lines. In army-hq, us-3c-2d and us-12c the second readers confirmed 17 defects and
19 borderline lines; the families that repeat as a template were probed over every line of the 26 groups (hits outside the three groups are in
docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp3/fix/FAMILIES-OTHER-X2.json). The families that a check on the text of a line can see:

    FP2X2_FALSE_SENTENCE            a note, value note, waiver or distinct_basis that holds one of the sentences that the second readers of FP3 found false and that were rewritten (the table FALSE_SENTENCES below)
    FP2X2_MARCH_WAIVER_AFTER_BATTLE a waiver or note that says that a diary entry 'is of the march into Pennsylvania' on a line whose as_of begins after the battle (4 July 1863 or later): Fremantle's entries of 9 July
                                    describe the drive from Hagerstown to Hancock after the battle (army-hq:0108 to 0110, 0149)
    FP2X2_SHARE_MOST_UNPRINTED      a dress or arms item whose share is most, majority or minority where the quote prints no word of quantity and no count of companies or regiments: the share is the line's own
                                    reading, and a share the source does not print is null (army-hq:0102, us-3c-2d:0184; DEC-FP2R-SHARE, DEC-FP3X2-SHARE)
    FP2X2_NAME_INITIAL_FOR_FULL     a commander or officer line whose value.name carries a middle initial ('John R. Tappen') where the quote prints the whole name ('John Rudolph Tappen'): a value follows what the quote prints
                                    (us-3c-2d:0083; DEC-QC25C-VALUES)
    FP2X2_POINT_VALUE_OPEN_NOTE     a strength line with low equal to high whose note or value note says that the figure is 'or slightly more', that 'no upper bound is printed' or that the figure is a floor: a point value
                                    states an upper bound that the line says it does not have (us-3c-2d:0179; the range is open above: high null)

FP2X2_SHARE_MOST_UNPRINTED stands at warning (FP2X2_WARNING_CODES) while lines of us-5c and us-6c, groups that lane X2 does not own, hold a hit; the coordinator promotes it by emptying FP2X2_WARNING_CODES once they are fixed."""
import re

CODES = ('FP2X2_FALSE_SENTENCE', 'FP2X2_MARCH_WAIVER_AFTER_BATTLE', 'FP2X2_SHARE_MOST_UNPRINTED', 'FP2X2_NAME_INITIAL_FOR_FULL', 'FP2X2_POINT_VALUE_OPEN_NOTE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2X2_WARNING_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

# (pattern, what is false and what the source prints): sentences found false by the second readers of FP3 and rewritten
FALSE_SENTENCES = [
    (re.compile(r"headed 'Headquarters Army of the Potomac' and signed by its chief quartermaster"),
     "the sentence about the wagon trains (OR27-1-R024 p. 221) stands in the second extract of Ingalls's report, headed 'Office of Chief Quartermaster, Armies operating against Richmond, City Point, Va., August 28, 1864'; the 'Headquarters Army of the Potomac' heading is the first extract's"),
    (re.compile(r"the first day the report prints for the corps' movement"),
     "Inclosure C of the Third Corps quartermaster's report (OR-25-1) prints 'Wednesday, 29th' for the corps' trains; the corps itself was ordered to move on the Thursday afternoon that follows"),
    (re.compile(r"Eddy then speaks of the Enfield as the regiment's rifle"),
     "Eddy (pp. 177-178) writes of the power of the Enfield on both sides and never says that the Sixtieth New York carried it"),
    (re.compile(r"fell out later"),
     "Bailey (OR27-1-R175 p. 574) prints that the 8 absent at the roll call at 4 o'clock 'had fallen out of the ranks from sunstroke and exhaustion while moving by double-quick to position'; he does not date their falling out after the report to Graham at 3 p. m."),
    (re.compile(r"killed, wounded and missing are the carried reading of \"loss\"; the kinds are not printed"),
     "Humphreys prints the kinds in the same sentence: 'the loss in killed, wounded, and missing of my division, 5,000 strong, was 2,088' (OR27-1-R158 pp. 533-534)"),
    (re.compile(r"the page after it says 'July 20 found our regiment"),
     "Hutchinson's sentence 'July 20 found our regiment bivouacked near the village of Centreville' stands on the same printed page (22) as the dress sentence"),
    (re.compile(r"The OCR text of the row is garbled \(read from the scan, p\. 160\)"),
     "the quoted row is the text layer's reading ('7Sd', '7Qth', 'Famum'), not what the scan prints ('72d', '70th', 'Farnum'): a layer reading is not put in the scan's mouth (DEC-QC24A-SCANNOTE)"),
    (re.compile(r"the first of the days that the lead-in prints"),
     "Farnum's own report (OR27-1-R169 p. 561) prints the day of the advance and of Spinola's fall, 'the 23d instant'; the lead-in 'July 23, 24, and 25' does not date the sentence"),
    (re.compile(r"the night of the 2d to the 3d \('From 9 p\. m\. till 1 a\. m\.'\)"),
     "in Hammerstein's report (OR27-1-R310 p. 864) 'From 9 p. m. till 1 a. m.' follows the 3 July narrative ('At 1 o'clock we were relieved again'): it is the night of 3 to 4 July"),
    (re.compile(r"the passage prints no year, so the line carries no day"),
     "the writer's own words print 'the 2d of July' and '4 p. m.'; a missing year is no reason to leave a printed day out of the note, and the reason for a null day must be the conflict with the record"),
]

NAME_INITIAL = re.compile(r"^(?P<first>[A-Z][a-z]+)\s+(?P<init>[A-Z])\.\s+(?P<last>[A-Z][A-Za-z'\-]+)$")
OPEN_NOTE = re.compile(r"or slightly more|no upper (?:bound|end) is printed|a floor, not a point|an open lower bound only", re.I)
QUANTITY = re.compile(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|companies|company|regiments|most|mostly|majority|generally|general|usually|nearly|almost|chiefly|mainly|principally|largely|many|few|some|several|part|portion|half|all|every|each|only|both|entire|whole|numbers?|rare|rarely|occasional|occasionally|sometimes?|often|sundry|various|certain|too)\b", re.I)


def _texts(o):
    """[text] of the note, the value note and detail, the distinct_basis and the waivers"""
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


def _value_text(v):
    out = []
    for it in (v.get('items') or []) + (v.get('weapons') or []):
        if isinstance(it, dict):
            out.append(str(it.get('printed') or ''))
    return ' '.join(out) + ' ' + str(v.get('statement') or '')


def line_findings(o):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    all_text = ' '.join(_texts(o))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP2X2_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    if re.search(r"prints no day on which the rations were carried", all_text) and 'ration' not in _value_text(v).lower():
        out.append(('FP2X2_FALSE_SENTENCE', "the text holds a sentence that FP3 found false (the sentence is that of the rations line, the eight days' marching rations; on a clothing line the inclosure prints no day on which the clothing was carried)"))
    if 'march into Pennsylvania' in all_text and re.match(r'1863-(07-(0[4-9]|[123][0-9])|0[89]|1[0-2])', str(o.get('as_of') or '')):
        out.append(('FP2X2_MARCH_WAIVER_AFTER_BATTLE', "the text says the entry 'is of the march into Pennsylvania' but the line's as_of (%s) begins after the battle: Fremantle's entries of 9 July are the drive from Hagerstown to Hancock" % o.get('as_of')))
    quote = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if quote.strip():
        for it in (v.get('items') or []) + (v.get('weapons') or []):
            if isinstance(it, dict) and it.get('share') in ('most', 'majority', 'minority') and not QUANTITY.search(quote):
                out.append(('FP2X2_SHARE_MOST_UNPRINTED', "the share %r of an item is the line's own reading: the quote prints no word of quantity and no count; a share the source does not print is null" % it.get('share')))
                break
    if o.get('field') in ('commander', 'officer') and isinstance(v.get('name'), str) and quote:
        m = NAME_INITIAL.match(v['name'].strip())
        if m and re.search(r"\b%s\s+%s[a-z]+\s+%s\b" % (re.escape(m.group('first')), m.group('init'), re.escape(m.group('last'))), quote):
            out.append(('FP2X2_NAME_INITIAL_FOR_FULL', "value.name %r gives an initial where the quote prints the whole name: carry the name as printed and say the table's form in the note" % v['name']))
    if o.get('field') == 'strength' and v.get('low') is not None and v.get('low') == v.get('high'):
        if OPEN_NOTE.search(' '.join(str(t) for t in (o.get('note'), v.get('note')) if isinstance(t, str))):
            out.append(('FP2X2_POINT_VALUE_OPEN_NOTE', "the note says the figure has no upper bound ('or slightly more', 'no upper bound is printed') but low equals high: carry the range open above (high null)"))
    return out
