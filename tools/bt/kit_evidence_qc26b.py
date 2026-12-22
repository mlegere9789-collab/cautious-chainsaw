"""QC-26 mechanical rules of the kit evidence checker, part B (hooked in kit_evidence_check.py beside the QC-25 part B rules, under --strict).

QC 26 read 300 lines independently (two readers) and confirmed 25 of the main sample (8.3%), 15 of the 150 lines that the QC-24/25 fix lanes had changed since the previous snapshot (10.0%) and 5 of the 60
image-read lines (8.3%); the target is 2%. Part B took the day, tier, value and conflict-key lines, read the 103 changed lines that the sample did not read, and made three families a rule (all ERROR, in
RULE_CODES so that a line can carry a reasoned waiver; QC-SWEEP-4-LOG.md, 'QC-26 fixes, part B'; the fixture tests/governance/fixtures/qc26b_defect_lines.json holds the lines as HEAD held them before the fixes):

    NULL_ASOF_DATED_NOTE          an evidence line without as_of whose note gives a full date (day, month and year) in its first 160 characters, as the date of the report, the paper or the order that the line
                                  cites, and does not say that the line carries no day (undated, 'prints no day', 'carries no as_of', 'not established'): a statement that its own note dates is dated
                                  (as_of with the printed bound, or a sentence that says why the line stays undated) (DEC-QC26B-NULLASOF)
    TIER_COMMANDER_ANCHORED       an inferred commander line of an organization table whose note says that the unit's designation is printed 'in the row just before the quote' and that the quote 'begins at the
                                  person', while an anchor of the line holds the man's name and names the unit: the anchor is the row, so the line is documented like its roster row and its siblings of the same row
                                  (DEC-QC25C-SIBLINGTIER, DEC-QC26B-ANCHORROW); a man whose name the text layer damages in the anchor has no anchor that ties him to the unit and the note says so
    ADDENDA_FOOTNOTE_OWN_REPORT   a casualties line whose note is a footnote of the Addenda return ('According to regimental reports, the total loss was') and that is documented, or whose note does not say that the
                                  footnote prints no day and that the span is read from the regiment's own report: the footnote prints no day of its own, so every line of the family is inferred and carries the days of
                                  the regiment's own report (DEC-QC23C-ADDENDAFOOTNOTE, DEC-QC26B-ADDENDAFOOTNOTE)
"""
import re

import kit_evidence_rules as RU

CODES = ('NULL_ASOF_DATED_NOTE', 'TIER_COMMANDER_ANCHORED', 'ADDENDA_FOOTNOTE_OWN_REPORT')

_MON = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
_DATE = re.compile(r'\b\d{1,2}(?:st|d|nd|rd|th)? ' + _MON + r',? 18\d\d\b|\b' + _MON + r' \d{1,2}(?:st|d|nd|rd|th)?,? 18\d\d\b')
_NODAY = re.compile(r"(?i)carries? no (?:as_of|day|date)|no as_of|prints? no (?:day|date)|gives? no (?:day|date)|no day (?:is|for|of)|not dated|undated|does not (?:date|say|give)|no date|date is not|day is not|nor a day|"
                    r"without (?:a )?(?:day|date)|not established|states nothing|says nothing|not a statement|not stated|no day|not given")
HEAD = 160


def null_asof_findings(o):
    if o.get('type') != 'evidence' or o.get('as_of') not in (None, ''):
        return []
    note = o.get('note')
    if not isinstance(note, str):
        return []
    m = _DATE.search(note[:HEAD])
    if not m or _NODAY.search(note):
        return []
    return [('NULL_ASOF_DATED_NOTE', 'the line has no as_of, but its note gives the date %r as the date of its own passage: date the line (as_of with the printed bound, as_of_basis) or say in the note why the line stays undated '
             '("the passage prints no day", "the line carries no as_of") (DEC-QC26B-NULLASOF; waive_rules)' % m.group(0))]


_ROW = re.compile(r"is printed in the row just before the quote; the quote begins at the person, so the line is inferred", re.I)


def commander_anchored_findings(o, entry):
    if o.get('type') != 'evidence' or o.get('tier') != 'inferred' or o.get('basis') != 'organization_table' or o.get('field') != 'commander' or entry is None:
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if not isinstance(v.get('name'), str) or not isinstance(o.get('note'), str) or not _ROW.search(o['note']):
        return []
    if not RU.unit_patterns(entry):
        return []
    for a in o.get('anchor') or []:
        t = a.get('text') if isinstance(a, dict) else None
        if isinstance(t, str) and RU.person_in_anchor(v['name'], t) in ('full', 'surname') and RU.names_unit(entry, t):
            return [('TIER_COMMANDER_ANCHORED', 'the line is inferred because "the designation is printed in the row just before the quote", but an anchor of the line holds the name %r beside the unit: the anchor is the row, so the line is '
                     'documented like the roster row and the commanders of the same row; say in the note that the text layer damages the man\'s name in the anchor if that is why the line stays inferred (DEC-QC26B-ANCHORROW; waive_rules)' % v['name'])]
    return []


_FOOT = re.compile(r"Footnote of the Addenda return \(p\. \d+\): 'According to regimental reports")


def addenda_footnote_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'casualties' or not isinstance(o.get('note'), str) or not _FOOT.search(o['note']):
        return []
    n = o['note']
    bad = []
    if o.get('tier') != 'inferred':
        bad.append('the line is %s' % o.get('tier'))
    if not re.search(r"footnote prints no day", n, re.I):
        bad.append('the note does not say that the footnote prints no day')
    if not re.search(r"own report|held texts? of the regiment|report of the regiment", n, re.I):
        bad.append("the note does not name the regiment's own report that gives the days")
    if not bad:
        return []
    return [('ADDENDA_FOOTNOTE_OWN_REPORT', 'a footnote line of the Addenda return prints no day of its own: it is inferred and carries the days of the regiment\'s own report, named in the note (%s) (DEC-QC23C-ADDENDAFOOTNOTE, DEC-QC26B-ADDENDAFOOTNOTE)' % '; '.join(bad))]


def line_findings(o, entry=None):
    """All line rules of this file for one evidence line: [(code, message)]"""
    if o.get('type') != 'evidence':
        return []
    return null_asof_findings(o) + commander_anchored_findings(o, entry) + addenda_footnote_findings(o)
