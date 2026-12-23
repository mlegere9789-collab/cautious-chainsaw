"""FP2 fix lane R rules of the kit evidence checker (us-art-corps, us-art-reserve-horse, army-hq, us-5c, us-6c, us-cav), hooked in kit_evidence_check.py beside kit_evidence_fp1h.py under --strict.

FP2 re-read the 1,417 lines that the FP1 fix lanes changed and 300 untouched control lines; 83 changed lines (5.9 per cent) and 9 control lines (3.0 per cent) were confirmed defects. Lane R fixed the lines of
the six groups above and turned the families that a check can see into rules (fp2/fix/APPLIED-R.md, QC-SWEEP-4-LOG.md 'FP2 fixes, lane R', DEC-FP2R-*):

    NOTE_REPORT_TITLE_WRONG   a note, value note or waiver that names the report of the cemetery volume as the 'Revised Report of the Select Committee on the Soldiers' National Cemetery': the held book prints
                              no 'Select Committee'; its title is 'Revised report made to the Legislature of Pennsylvania, relative to the Soldiers' National Cemetery at Gettysburg' (army-hq:0101, 0118)
    NOTE_OR_PART_WRONG        a note that names OR vol. 25 part 1 for the held file OR-25-1: the file is the volume whose title block reads 'PART II-CORRESPONDENCE, ETC.' (us-5c:0251)
    SIDEARM_LONG_ARM          a line of kit_field sidearm_sword whose weapons list a shoulder arm (carbine, musket, rifle): the compile would apply it as the unit's sidearm (us-cav:0269)
    ANCHOR_OTHER_BATTERY      an anchor sentence that stands in the paragraphs of another battery of the report (the nearest paragraph that opens 'Battery X,' within 1,500 characters before it names a letter
                              that is not the unit's): the sentence belongs to another battery (us-art-corps:0208, 0230, 0286)
    ASOF_END_CALENDAR         a note or waiver that gives 'the last day of <month>' as the reason for the end of an as_of window: a calendar convenience, not a day the source prints (us-5c:0242 to 0244)
    NOTE_LINE_ID_POINTER      (ADVISORY: us-1c holds a hit) a note or value note that points at another evidence line by id ('0113 and 0166', 'line 0275', 'us-art-reserve-horse:0155'): a shipped note says what the
                              passage says or nothing (DEC-FP1D-NOTEPOINTER; us-6c:0114, us-art-reserve-horse:0243)
    SHARE_NOT_PRINTED         (ADVISORY: six other groups hold hits) a dress or arms item whose share is some, minority, few or rare where the quote prints no word of quantity: the share is the line's reading,
                              not the source's, and the item's share is null (army-hq:0105, 0106, 0108 to 0111, 0141, 0142, 0146, 0145)
    DOC_NOTE_SEQUENCE_DAY     a documented line whose note says that its day is read from the sequence of the report: a day read from the sequence is inferred (DEC-QC19-TIER,
                              DEC-FP1C-TIERDAY; us-art-corps:0142, us-art-reserve-horse:0211, 0212)

The measure on the 26 groups at the FP2 snapshot and the fixes are in QC-SWEEP-4-LOG.md ('FP2 fixes, lane R'); the coordinator can promote an advisory code to error once the other lanes have fixed their hits.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('NOTE_REPORT_TITLE_WRONG', 'NOTE_OR_PART_WRONG', 'SIDEARM_LONG_ARM', 'ANCHOR_OTHER_BATTERY', 'ASOF_END_CALENDAR', 'NOTE_LINE_ID_POINTER', 'DOC_NOTE_SEQUENCE_DAY', 'SHARE_NOT_PRINTED')
ADVISORY_CODES = ('SHARE_NOT_PRINTED',)       # NOTE_LINE_ID_POINTER promoted to error (DEC-PROMOTE-FP2): the 26 groups hold no hit
LINE_CODES = CODES
GROUP_CODES = ()
_STATE = {}


def reset():
    _STATE.clear()


def note_strings(o, waivers=True):
    """[text] of the note, the notes and details inside value, and (optionally) the waiver reasons of a line"""
    out = [o.get('note') if isinstance(o.get('note'), str) else '']

    def walk(x):
        if isinstance(x, dict):
            for k, y in x.items():
                if k in ('note', 'detail') and isinstance(y, str):
                    out.append(y)
                else:
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(o.get('value'))
    if waivers and isinstance(o.get('waive_rules'), dict):
        out += [v for v in o['waive_rules'].values() if isinstance(v, str)]
    return out


TITLE = re.compile(r"Select\s+Committee\s+on\s+the\s+Soldiers['\u2019]\s+National\s+Cemetery", re.I)
PART1 = re.compile(r"(?:\bOR(?:[ -]?vol(?:ume|\.)?)?[ ,]*25[ ,.]*part (?:1|one)\b|\bvol(?:ume|\.) 25,? part (?:1|one)\b|\bOR-25-1\b[^.;]{0,60}\bpart (?:1|one)\b)", re.I)


def title_findings(o):
    for t in note_strings(o):
        if TITLE.search(t):
            return [('NOTE_REPORT_TITLE_WRONG', "the text names the 'Select Committee on the Soldiers' National Cemetery': the held book prints no Select Committee; its title is 'Revised report made to the Legislature of Pennsylvania, relative to the Soldiers' National Cemetery at Gettysburg' (1867), and the report of the superintendent of the exhuming is Samuel Weaver's (DEC-FP2R-REPORTNAME)")]
    return []


def part_findings(o):
    for t in note_strings(o):
        if PART1.search(t):
            return [('NOTE_OR_PART_WRONG', "the text names part 1 of volume 25 of the Official Records: the held file OR-25-1 is part 2 (its title block reads 'PART II-CORRESPONDENCE, ETC.'); name volume 25 part 2 (DEC-FP2R-REPORTNAME)")]
    return []


LONG_ARM = re.compile(r'\b(?:carbines?|muskets?|rifles?|rifle-?muskets?|shotguns?)\b', re.I)


def sidearm_findings(o):
    v = o.get('value')
    if o.get('kit_field') != 'sidearm_sword' or not isinstance(v, dict):
        return []
    out = []
    for w in v.get('weapons') or []:
        p = w.get('printed') if isinstance(w, dict) else None
        if isinstance(p, str) and LONG_ARM.search(p):
            out.append(('SIDEARM_LONG_ARM', "value.weapons printed %r is a shoulder arm on a line of kit_field sidearm_sword: carry it on its own line of kit_field weapon with the same quote (DEC-FP2R-KITFIELD)" % p))
    return out


def unit_letters(unit_id):
    """(battery letters of the unit's plan name and printed name) of a unit that is an artillery battery, else an empty set"""
    if 'units' not in _STATE:
        import kit_evidence_lib as K
        try:
            _STATE['units'] = {u['unit_id']: u for g in K.groups_doc()['groups'] for u in g['units']}
        except Exception:
            _STATE['units'] = {}
    u = _STATE['units'].get(unit_id)
    if not u or u.get('arm') != 'artillery' or u.get('level') != 'battery':
        return set()
    out = set()
    for n in (u.get('name') or '', u.get('name_printed') or ''):
        out |= set(re.findall(r'\b[A-Z]\b', n.split(' ', 2)[-1] if n else ''))
    return out


UNIT_HEAD = re.compile(r'(?:^|\n\n)\s*(?:\d+\s+)?Batter(?:y|ies)\s+([A-Z])\b[ ,]')
NOT_A_SENTENCE = re.compile(r'^\s*(?:Revised|Report|Sir\b|Captain\b|Major\b|Colonel\b|General\b|of\s+(?:Company|Battery)|Respectfully|Very respectfully)', re.I)
BACK = 1500


def battery_findings(o, raw):
    """an anchor sentence that stands in the paragraphs of another battery of the same report: the nearest paragraph that opens with 'Battery X,' within 1,500 characters before the anchor names a letter that is not the unit's"""
    if not isinstance(raw, str) or not o.get('anchor') or not o.get('unit_id'):
        return []
    ls = unit_letters(o['unit_id'])
    if not ls:
        return []
    out = []
    for i, a in enumerate(o.get('anchor') or []):
        t = a.get('text') if isinstance(a, dict) else None
        off = a.get('offset') if isinstance(a, dict) else None
        if not isinstance(t, str) or not isinstance(off, int) or NOT_A_SENTENCE.match(t):
            continue
        last = None
        for m in UNIT_HEAD.finditer(raw[max(0, off - BACK):off + 1]):
            last = m
        if last is not None and last.group(1) not in ls:
            out.append(('ANCHOR_OTHER_BATTERY', "anchor[%d] stands in the paragraphs of Battery %s (the nearest paragraph that opens with a battery before it) and not of the unit's own battery (%s): the sentence belongs to another battery of the report; anchor the unit's own sentence (DEC-FP2R-ANCHOR)" % (i, last.group(1), '/'.join(sorted(ls)))))
    return out


MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
CALENDAR = re.compile(r"(?:end|bound|window)[^.;]{0,80}\bis the last day of (?:%s)\b" % MONTHS, re.I)


def calendar_findings(o):
    for t in note_strings(o):
        if CALENDAR.search(t):
            return [('ASOF_END_CALENDAR', "the end of the as_of window is given as 'the last day of <month>': a calendar convenience, not a day the source prints; end the window on the printed day or give the printed reason (DEC-FP2R-ASOFEND)")]
    return []


POINTER = re.compile(r"\b(?:us|army|cs)-[a-z0-9]+(?:-[a-z0-9]+)*:\d{4}\b|\blines?\s+0\d{3}\b|\(0\d{3}(?:,?\s*(?:and\s+)?0\d{3})*\)|\blines?\s+\(0\d{3}\)")


def pointer_findings(o):
    for t in note_strings(o, waivers=False):
        m = POINTER.search(t)
        if m:
            return [('NOTE_LINE_ID_POINTER', "the note points at another evidence line by id (%r): a shipped note says what the passage says or nothing (DEC-FP1D-NOTEPOINTER, DEC-FP2R-POINTER)" % m.group(0))]
    return []


SEQUENCE = re.compile(r"(?:day|date)[^.;]{0,80}read from (?:that|the|its|this)[^.;]{0,30}sequence|read from (?:that|the) sequence|day[^.;]{0,40}by the sequence of", re.I)


def sequence_findings(o):
    if o.get('tier') != 'documented':
        return []
    for t in note_strings(o, waivers=False):
        if SEQUENCE.search(t):
            return [('DOC_NOTE_SEQUENCE_DAY', "the line is documented but its note says that the day is read from the sequence of the report: a day read from the sequence is inferred (DEC-QC19-TIER, DEC-FP2R-SEQUENCE)")]
    return []


QUANTITY = re.compile(r"\b(?:some|few|occasion\w*|sometimes?|a number|several|part of|certain|rare\w*|exceptional|minority|detach\w*|a company|compan(?:y|ies)|portion|half|third|fraction|partl?y?|in part|many|one|two|three|four|five|six|seven|eight|nine|ten|\d+|other|others|also|besides|additional|odd|here and there|a few|mixed|mingled|among|most|generally|mostly)\b", re.I)


def share_findings(o):
    v = o.get('value')
    if o.get('field') not in ('dress', 'arms', 'flags') or not isinstance(v, dict) or not isinstance(o.get('quote'), str):
        return []
    if QUANTITY.search(o['quote']):
        return []
    out = []
    for it in (v.get('items') or v.get('weapons') or []):
        if isinstance(it, dict) and it.get('share') in ('some', 'minority', 'few', 'rare'):
            out.append(('SHARE_NOT_PRINTED', "the item %r carries share %s but the quote prints no word of quantity: a share the source does not print is null (DEC-FP2R-SHARE)" % (str(it.get('printed'))[:60], it['share'])))
    return out


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    return title_findings(o) + part_findings(o) + sidearm_findings(o) + battery_findings(o, getattr(src, 'raw', None)) + calendar_findings(o) + pointer_findings(o) + sequence_findings(o) + share_findings(o)
