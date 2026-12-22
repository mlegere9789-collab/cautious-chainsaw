"""FP1 fix lane B mechanical rules of the kit evidence checker (groups us-2c-2d3d), hooked in kit_evidence_check.py beside kit_evidence_qc27c.py under --strict.

The full-population read of all 7,032 kit evidence lines (FP1 plus QC-28; fp1/confirmed.json) confirmed 614 defects. Lane B fixed the 81 defects, 37 borderline lines and 3 unreadable lines of us-2c-2d3d and probed
every family that the second readers named over all 580 lines of the group (and the 26 groups for the families a check can see). Five of the families are mechanical and became rules, all in RULE_CODES
and in the contract table of kit_evidence_lib.py, so that a line can carry a reasoned waiver (DEC-FP1B-*):

    NOTE_OTHER_UNIT_SENTENCE    a note, waiver, anchor or basis text that cites, as the dating of a unit's state, a sentence that the source prints of ANOTHER unit: the sentence of Banes (History of the
                                Philadelphia Brigade, p. 15) 'The regiment was organized ... between the 14th of August and the 31st of September, 1861' is the 106th Pennsylvania's (Colonel Morehead's
                                regiment, 'known at first as the Fifth California Regiment'); five lines of the 72d, the 71st and the 69th used it as their own dating bound (0392-0401). The table OTHER_UNIT holds
                                the sentences and their owners; add a row when a further one is found
    NOTE_FOX_STATE_VOLUME       a note that calls Fox's Regimental Losses (FOX-1889) 'the <State> volume' ('the Ohio volume (FOX-1889 p. 312-313)', 'the Delaware volume', 'the New Jersey volume'): Fox is one
                                national book whose state sections are not volumes; name it 'Fox, Regimental Losses (FOX-1889 p. N)' with the page of the passage (DEC-QC25B-NOTES, DEC-QC27C-NOTEPAGE)
    ANCHOR_LAYER_MISPRINT       an anchor that copies a known misprint of the text layer where the scan prints the word ('WILLAKD'S' for WILLARD'S, 'WILLAED'): an anchor is cut short of the damaged word or waived
                                with the scan reading (DEC-QC25B-NAMETOKENS, DEC-QC25C-HELDVOLUMES); the table MISPRINTS holds the tokens, add a row when a further one is found
    ORGTABLE_DIVISION_CLAUSE    an organization-table line of a Second Division unit (unit_id us-2c-2d...) whose note dates the arrival by Hays's report (R115, the Third Division), or of a Third Division unit
                                (us-2c-3d...) by Harrow's (R099, the Second): the template clause of one division copied onto the other (0065 and 0015)
    COMBINED_KINDS_UNPRINTED    a casualty value with a `combined` entry whose kinds name 'killed', 'wounded' or 'missing' where the quote does not print one of those words and the note does not say that the kinds are
                                not printed: a value carries the kinds that the print gives (DEC-QC26B-VALUES, DEC-QC27B-VALUES). At the FP1 snapshot it fires on three lines of other groups (us-2c-1d:0346,
                                us-3c-1d:0126, 0127), listed in fp1/fix/FAMILIES-OTHER-B.json, so it is advisory (a warning) until the coordinator promotes it

Hits on the 26 groups at the snapshot of lane B, the readings and the fixes are in fp1/fix/APPLIED-B.md and QC-SWEEP-4-LOG.md ('FP1 fixes, lane B').
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('NOTE_OTHER_UNIT_SENTENCE', 'NOTE_FOX_STATE_VOLUME', 'ANCHOR_LAYER_MISPRINT', 'ORGTABLE_DIVISION_CLAUSE', 'COMBINED_KINDS_UNPRINTED')
LINE_CODES = CODES
GROUP_CODES = ()
ADVISORY_CODES = ('COMBINED_KINDS_UNPRINTED',)

# (pattern of the sentence, suffix of the unit_id that owns it, what it is)
OTHER_UNIT = [
    (re.compile(r'between\s+the\s+14th\s+of\s+August\s+and\s+the\s+31st\s+of\s+September,?\s+1861', re.I), '106pa',
     "the sentence of Banes (p. 15) on the organization of Colonel Morehead's regiment, the 106th Pennsylvania ('known at first as the Fifth California Regiment')"),
]
FOX_LABEL = re.compile(r'\bthe\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\s+volume\b[^.;]{0,30}?FOX-1889')
MISPRINTS = [
    (re.compile(r"WILLAKD|WILLAED"), "WILLARD (the scan of Fox p. 223 prints WILLARD'S BRIGADE)"),
]
KIND_WORDS = ('killed', 'wounded', 'missing')
KINDS_STATED = re.compile(r'(?:no kinds?\b|kinds?\b[^.]{0,80}\b(?:not printed|not stated|unprinted|rest on)|prints no kind|names no kind|without (?:its |their )?kinds?)', re.I)
HAYS = re.compile(r"Hays,\s+R115|Hays's\s+supplement")
HARROW = re.compile(r'Harrow,\s+R099')


def reset():
    pass


def _texts(o):
    """[(where, text)] of the note, the waivers, the anchors and the as_of_basis texts"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(('note', o['note']))
    for k, v in (o.get('waive_rules') or {}).items():
        if isinstance(v, str):
            out.append(('waive_rules.%s' % k, v))
    for i, a in enumerate(o.get('anchor') or []):
        if isinstance(a, dict) and isinstance(a.get('text'), str):
            out.append(('anchor[%d]' % i, a['text']))
    for i, b in enumerate(o.get('as_of_basis') or []):
        if isinstance(b, dict) and isinstance(b.get('text'), str):
            out.append(('as_of_basis[%d]' % i, b['text']))
    return out


def other_unit_findings(o):
    out = []
    unit = o.get('unit_id') or ''
    for rx, owner, what in OTHER_UNIT:
        if unit.endswith(owner):
            continue
        for where, t in _texts(o):
            if rx.search(t):
                out.append(('NOTE_OTHER_UNIT_SENTENCE', '%s cites %s as if it dated the unit %s: the source prints it of another unit; cite the passage that names this unit, or declare the bound as a choice' % (where, what, unit)))
                break
    return out


def fox_label_findings(o):
    t = o.get('note')
    if isinstance(t, str):
        m = FOX_LABEL.search(t)
        if m:
            return [('NOTE_FOX_STATE_VOLUME', "the note calls Fox's Regimental Losses '%s': Fox (FOX-1889) is one national book, not a state volume; name it 'Fox, Regimental Losses (FOX-1889 p. N)' with the page of the passage" % m.group(0))]
    return []


def misprint_findings(o):
    out = []
    for i, a in enumerate(o.get('anchor') or []):
        t = a.get('text') if isinstance(a, dict) else None
        if not isinstance(t, str):
            continue
        for rx, scan in MISPRINTS:
            if rx.search(t):
                out.append(('ANCHOR_LAYER_MISPRINT', 'anchor[%d] copies the text layer\'s misprint %r where the scan prints %s: cut the anchor short of the damaged word, or waive with the scan reading' % (i, rx.search(t).group(0), scan)))
    return out


def division_clause_findings(o):
    if o.get('basis') != 'organization_table':
        return []
    unit = o.get('unit_id') or ''
    t = ' '.join(x for _w, x in _texts(o) if _w == 'note' or _w.startswith('waive_rules'))
    if unit.startswith('us-2c-2d') and HAYS.search(t):
        return [('ORGTABLE_DIVISION_CLAUSE', "the organization-table line of the Second Division unit %s dates the arrival by Hays's report (R115, the Third Division): cite Harrow's report (R099 p. 419, 'upon the battle-field on the morning of the 2d')" % unit)]
    if unit.startswith('us-2c-3d') and HARROW.search(t):
        return [('ORGTABLE_DIVISION_CLAUSE', "the organization-table line of the Third Division unit %s dates the arrival by Harrow's report (R099, the Second Division): cite Hays's report (R115)" % unit)]
    return []


def combined_findings(o):
    v = o.get('value')
    if o.get('type') != 'evidence' or not isinstance(v, dict) or not isinstance(v.get('combined'), list):
        return []
    q = (o.get('quote') or '').lower()
    out = []
    for c in v['combined']:
        kinds = [k for k in (c.get('kinds') or []) if k in KIND_WORDS]
        absent = [k for k in kinds if k not in q]
        if absent:
            note = ' '.join(x for _w, x in _texts(o) if _w == 'note') + ' ' + str(v.get('note') or '')
            if not KINDS_STATED.search(note):
                out.append(('COMBINED_KINDS_UNPRINTED', 'value.combined names the kinds %s but the quote does not print the word(s) %s and the note does not say that the kinds are not printed: carry the aggregate with no kinds, or say in the note on what the kinds rest' % ('/'.join(kinds), '/'.join(absent))))
    return out


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if o.get('type') != 'evidence':
        return []
    return other_unit_findings(o) + fox_label_findings(o) + misprint_findings(o) + division_clause_findings(o) + combined_findings(o)
