"""FP3 fix lane T rules of the kit evidence checker (group us-1c, ids 0000 to 0399), hooked in kit_evidence_check.py beside kit_evidence_fp2p.py under --strict.

FP3 re-read 531 lines that the FP2 lanes changed, the 1,516 untouched lines that a risk model ranked highest and 200 random control lines. Lane T fixed the 12 defects and 8 borderline lines of us-1c ids 0000 to 0399,
probed the families of the second readers over every line of those 400 ids (and, for the advisory codes, over the 26 groups) and turned the families that a check can see into rules
(fp3/fix/APPLIED-T.md, QC-SWEEP-4-LOG.md 'FP3 fixes, lane T', DEC-FP3T-*):

    FP3T_FALSE_SENTENCE        a note, value note or waiver that holds one of the sentences that the second readers of FP3 found false and that were rewritten (the table FALSE_SENTENCES names each and what the
                               source prints). ERROR
    FP3T_NEG_DAY_CLAIM         a note that says that the report names no later / no other day (before the quote) where the held text of the same report prints another day of the battle before the quote (or,
                               when the note speaks of the whole text, anywhere in the report): us-1c:0028, 0349, 0350 ('July 1, 2, and 3' opens the report), 0113 (Dana prints 'July 2' and 'July 3' before the
                               quoted commendation). A note that names the opening scope sentence ('scope', 'opening sentence') is not a hit. Official Records reports only. ERROR
    FP3T_NO_DAY_BUT_PRINTED    a note that says the quote prints / gives no day where the quote itself prints an ordinal day of the battle ('the second and third days of the battle', us-1c:0107). ERROR
    FP3T_ENGAGED_FROM_ROLLS    a strength line of Fox's Regimental Losses whose value.note says that the engaged figure is 'a compilation from the rolls': the passage of the chapter of famous brigades does not say where the
                               engaged figure comes from; Fox names the muster-out rolls for the killed counts of his Fredericksburg table (pp. 34-35) and the official reports for the engaged figures of his
                               list of percentages (pp. 28-29) (us-1c:0150). ERROR
    FP3T_SCOPE_NAMES_DAY       a note that gives 'the scope of this line names the day' as the reason of as_of: the scope is the line's own wording, not a printing; give the passage that fixes the day (us-1c:0361).
                               ADVISORY (warning): lines of us-1c ids 0400 and above (lane U) and of other groups still carry the sentence (fp3/fix/FAMILIES-OTHER-T.json)
    FP3T_MARKER_NOT_MONUMENT   a note of a line on the 16th Maine's inscription 'KILLED 11, WOUNDED 62, CAPTURED 159 OUT OF 275 ENGAGED' that calls the stone 'the monument': Maine at Gettysburg p. 42 prints
                               'MARKER OF SIXTEENTH MAINE REGIMENT' for the stone near the Mummasburg Road (its monument stands elsewhere). ADVISORY: us-1c:0410 (lane U) still says 'monument'
    FP3T_DATELINE_LAYER_13     an as_of_basis context that stores the text layer's 'September 13, 1863' of Wister's (OR27-1-R062) or Dwight's report (R065): the scans print 'September 12, 1863'; quote the year only.
                               ADVISORY: us-1c:0591 to 0593, 0670 and 0671 (lane U) still store it

The measure on the 26 groups, the fixes and the waivers are in QC-SWEEP-4-LOG.md ('FP3 fixes, lane T') and fp3/fix/APPLIED-T.md; the coordinator can promote an advisory code once the other lane has landed.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('FP3T_FALSE_SENTENCE', 'FP3T_NEG_DAY_CLAIM', 'FP3T_NO_DAY_BUT_PRINTED', 'FP3T_ENGAGED_FROM_ROLLS', 'FP3T_SCOPE_NAMES_DAY', 'FP3T_MARKER_NOT_MONUMENT', 'FP3T_DATELINE_LAYER_13')
LINE_CODES = CODES
GROUP_CODES = ()
ADVISORY_CODES = ()          # promoted to error by the coordinator after the FP4 clean-up lanes (DEC-FP4-PROMOTE)

# (pattern, what is false, what the source prints): sentences that the second readers of FP3 found false in lane T's lines and that were rewritten
FALSE_SENTENCES = [
    (re.compile(r"the report of the Third Brigade \(OR27-1\) names 'Captain Flagg"),
     "no report of a Third Brigade prints the words: 'Captain Flagg, assistant inspector-general (killed on July 3)' is Rowley's report of the Third Division (OR27-1-R055 p. 314); McCalmont's report of the 142d (R059 p. 326) says that he was killed by a shell on the evening of the 3d"),
    (re.compile(r"Rowley: Captain Flagg, acting assistant inspector-general of the division, killed on 3 July by a shell"),
     "Rowley prints neither 'acting' nor 'of the division' nor 'by a shell': the words are three reports' (Rowley p. 314, Doubleday p. 255, McCalmont p. 326)"),
    (re.compile(r"and the regiment 'lost but slightly' on the remaining days"),
     "'lost but slightly' is Lieut. Col. Dwight's of the 149th Pennsylvania (OR27-1-R065 p. 343), not Musser's report of the 143d (R064), which prints for 2 July 'No casualties occurred to my command during the day'"),
    (re.compile(r"cartridges for 82 men were received after the battle"),
     "the 121st received the cartridges on Cemetery Hill after the retreat of 1 July, the evening of the first day (PA-GB-1914 vol. 2 pp. 665-666), not after the battle"),
    (re.compile(r"the quote's 'this gallant regiment' is the 147th"),
     "the quote ('207 out of 380 men and officers within half an hour') does not hold the words 'this gallant regiment'; they open the sentence that holds it (Cutler, OR27-1-R037 p. 282)"),
]
FOX_ROLLS = re.compile(r"compilation from the rolls", re.I)
SCOPE_SENTENCE = re.compile(r"the scope of this line names the day", re.I)
NEG_CLAIM = re.compile(r"(?:names|prints|states) no (?:later|other) day|no (?:later|other) day (?:of the battle |before the quote)|the text names no other day", re.I)
NEG_BEFORE = re.compile(r"before the quote|earlier", re.I)
NEG_SCOPE_OK = re.compile(r"\bscope\b|opening sentence", re.I)
NO_DAY = re.compile(r"(?:give|gives|print|prints|state|states|names?) no day|no day is (?:printed|given|named|stated)", re.I)
ORD_DAYS = re.compile(r"\b(?:first|second|third)(?: and (?:first|second|third))? days?\b", re.I)
# a day of the battle named in the Official Records: 'July 2', 'July 1, 2, and 3', 'the second day', 'the 2d instant'
OTHER_DAY = re.compile(r"\bJuly\s+(?P<list>\d{1,2}\s*,\s*\d{1,2}\s*,?\s*and\s+\d{1,2})\b|\bJuly\s+(?P<one>[2-5])\b|\b(?P<ord>second\s+and\s+third|second|third)\s+days?\b|\b(?P<inst>2d|3d|4th)\s+(?:inst|instant)\b", re.I)
ORD_N = {'second': {2}, 'third': {3}, 'second and third': {2, 3}}


def _days_of(m):
    """the day numbers of July that a match of OTHER_DAY names"""
    if m.group('list'):
        return {int(x) for x in re.findall(r'\d+', m.group('list'))}
    if m.group('one'):
        return {int(m.group('one'))}
    if m.group('ord'):
        return ORD_N[' '.join(m.group('ord').lower().split())]
    return {int(re.match(r'\d+', m.group('inst')).group(0))}


def _asof_days(o):
    """the day numbers of July inside the as_of of the line"""
    a = o.get('as_of')
    if not isinstance(a, str):
        return set()
    ds = re.findall(r'1863-07-(\d\d)', a)
    if not ds:
        return set()
    lo, hi = int(ds[0]), int(ds[-1])
    return set(range(lo, hi + 1))


def _texts(o):
    """[text] of the note, the value note and detail, and the waivers"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for k in ('note', 'detail'):
        if isinstance(v.get(k), str):
            out.append(v[k])
    w = o.get('waive_rules')
    if isinstance(w, dict):
        out.extend(str(t) for t in w.values())
    return out


def _record_bounds(src, start):
    try:
        rid, a, b = src.record_at(start)
        return a, b
    except Exception:
        return None, None


def neg_day_findings(o, src, start):
    """the note says that the report names no later / no other day, and the held text of the report prints one before the quote (or anywhere in the report where the note speaks of the whole text)"""
    note = ' '.join(_texts(o))
    m = NEG_CLAIM.search(note)
    if not m or NEG_SCOPE_OK.search(note) or src is None or start is None or getattr(src, 'kind', None) != 'or27' or not isinstance(getattr(src, 'raw', None), str):
        return []
    a, b = _record_bounds(src, start)
    if a is None:
        return []
    before_only = bool(NEG_BEFORE.search(note))
    raw = src.raw
    seg = raw[a:start] if before_only else raw[a:b]
    own = _asof_days(o)
    h = next((m for m in OTHER_DAY.finditer(seg) if _days_of(m) - own), None)
    if not h:
        return []
    return [('FP3T_NEG_DAY_CLAIM', "the note says that the report names no %s day, but the held text of the report prints '%s' %s: say what the report's opening sentence gives as its scope and where the narrative stands, or name the day that the passage prints"
             % ('later' if 'later' in m.group(0).lower() else 'other', ' '.join(h.group(0).split()), 'before the quote' if before_only or a + h.start() < start else 'after it'))]


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    texts = _texts(o)
    all_text = ' '.join(texts)
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    for rx, why in FALSE_SENTENCES:
        if rx.search(all_text):
            out.append(('FP3T_FALSE_SENTENCE', 'the text holds a sentence that FP3 found false (%s)' % why))
    out.extend(neg_day_findings(o, src, start))
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    if NO_DAY.search(note) and ORD_DAYS.search(q):
        out.append(('FP3T_NO_DAY_BUT_PRINTED', "the note says that the quote gives no day, but the quote prints '%s': say which day the ordinal counts from and why as_of is what it is" % ORD_DAYS.search(q).group(0)))
    if o.get('field') == 'strength' and o.get('source_id') == 'FOX-1889' and FOX_ROLLS.search(str(v.get('note') or '')):
        out.append(('FP3T_ENGAGED_FROM_ROLLS', "the value note says that Fox's engaged figure is 'a compilation from the rolls': the passage does not say where the engaged figure comes from (Fox names the muster-out rolls for the killed counts of his Fredericksburg table, pp. 34-35); say only that the figure is Fox's"))
    if SCOPE_SENTENCE.search(all_text):
        out.append(('FP3T_SCOPE_NAMES_DAY', "the text gives 'the scope of this line names the day' as the reason of as_of: the scope is the line's own wording; name the passage that fixes the day (a printed day, or the narrative that the passage belongs to)"))
    if '275 ENGAGED' in q and re.search(r"\bmonument\b", all_text, re.I) and not re.search(r"position marker|marker", all_text, re.I):
        out.append(('FP3T_MARKER_NOT_MONUMENT', "the text calls the stone of the 16th Maine's inscription 'the monument': Maine at Gettysburg p. 42 heads it 'MARKER OF SIXTEENTH MAINE REGIMENT' (a position marker near the Mummasburg Road); the monument stands elsewhere"))
    for b in (o.get('as_of_basis') or []):
        c = b.get('context') if isinstance(b, dict) else None
        if isinstance(c, dict) and o.get('report_id') in ('OR27-1-R062', 'OR27-1-R065') and re.search(r'September\s+13,\s+1863', str(c.get('text'))):
            out.append(('FP3T_DATELINE_LAYER_13', "the context stores the text layer's 'September 13, 1863': the scans of Wister's report (OR27-1-R062, p. 331) and of Dwight's (R065, p. 341) print 'September 12, 1863'; quote the year only ('1863. Colonel: I have the honor')"))
    return out


if __name__ == '__main__':
    print(__doc__)
