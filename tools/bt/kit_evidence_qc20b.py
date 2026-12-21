"""QC-20 mechanical rules of the kit evidence checker, part B: days, tiers, conflicts and the first day of a return row (hooked in kit_evidence_check.py beside the QC-19 rules, under --strict).

QC 20 read 300 lines independently (two readers) and confirmed 91 defective or borderline lines (main sample 7.7%, changed lines 10.5%, target 2%); five of the main classes were 'a day too wide where a held
text of the same unit gives one day'. The population probe (tools/bt/kit_day_probe.py, horde/ws-kit/qc20/day-probe.json) searched every held text for the 251 officer and commander lines of a person event
with a span of two or more days. The classes that a token check can see are rules here (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver). Each was measured on the lines of the 26
groups as they stood before the QC-20 fixes (the snapshot 21bd7538) and on the groups after them (QC-SWEEP-4-LOG.md, 'QC-20 fixes, part B'):

    LIST_DAY_WIDER (extended in kit_evidence_qc19b.py)   the other line of the man may be a commander line (value.change.event) as well as an officer line (DEC-QC20-LISTDAY)
    DERIVED_BADGE_NO_ASOF   a derived badge line (field dress, kit_field badge, basis derived) with no as_of: the 69 other derived badge lines of the groups carry 2 July 1863, the day the unit came into the
                            fight, as a declared choice; the 11 of the First Division of the Second Corps had none (DEC-QC20-BADGE)
    RETURN_ROW_FIRST_DAY    a row of the Union return of casualties (basis casualty_return, as_of the printed span 1-4 July) of a unit of a corps or division that was not on the field on 1 July
                            (the Second Corps divisions, the Third Corps, the Fifth and the Sixth Corps), whose note does not say that the unit was not on the field or not engaged on 1 July: the row
                            carries the printed span and the first day of the unit goes in the note (DEC-QC19-HEADING, DEC-QC20-ROWDAY)
    FOOTNOTE_DAY_DOCUMENTED a documented line whose note says that its date follows a footnote of the page that neither the quote nor an anchor carries: a day read from another passage is inferred
                            (DEC-QC19-TIER, DEC-QC20-FOOTNOTE)
"""
import re

import kit_evidence_rules as RU

# ------------------------------------------------------------------------------------------------------------------------------
# DERIVED_BADGE_NO_ASOF


def badge_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'dress' or o.get('kit_field') != 'badge' or o.get('basis') != 'derived':
        return []
    if o.get('as_of') in (None, ''):
        return [('DERIVED_BADGE_NO_ASOF', 'a derived badge line carries as_of 1863-07-02, the day the unit came into the fight, as a declared choice (the note says so): the badge lines of every other group carry it')]
    return []


# ------------------------------------------------------------------------------------------------------------------------------
# RETURN_ROW_FIRST_DAY
LATE_GROUPS = ('us-2c-1d', 'us-2c-2d3d', 'us-3c-1d', 'us-3c-2d', 'us-5c', 'us-6c')      # groups whose units were not on the field on 1 July (the corps of the reserve and the Second Corps' divisions)
UNION_SPAN = '1863-07-01/1863-07-04'
_FIRST_DAY = re.compile(r'not (?:on the field|engaged) on 1 July|reached (?:Gettysburg|the field|the ground)|arrived (?:on the field|at Gettysburg)|no loss of (?:it|this unit) is dated 1 July|first day on the field', re.I)


def return_row_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'casualties' or o.get('basis') != 'casualty_return' or o.get('as_of') != UNION_SPAN:
        return []
    if str(o.get('id') or '').split(':')[0] not in LATE_GROUPS:
        return []
    n = o.get('note')
    if isinstance(n, str) and _FIRST_DAY.search(n):
        return []
    return [('RETURN_ROW_FIRST_DAY', 'a row of the Union return carries the printed span 1-4 July, and the unit was not on the field on 1 July: the note says when the unit reached the field and that no loss of it is dated 1 July (DEC-QC19-HEADING)')]


# ------------------------------------------------------------------------------------------------------------------------------
# FOOTNOTE_DAY_DOCUMENTED
_FOOTNOTE_DATE = re.compile(r'date of this line follows the footnote|as_of runs from [^.]{0,40} because the footnote|the span is read from the footnote', re.I)


def footnote_findings(o):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented':
        return []
    n = o.get('note')
    if isinstance(n, str) and _FOOTNOTE_DATE.search(n):
        return [('FOOTNOTE_DAY_DOCUMENTED', 'the note says that the date of the line follows a footnote that neither the quote nor an anchor carries: a day read from another passage of the page is inferred (anchor the footnote, or make the line inferred)')]
    return []


def line_findings(o):
    """All line rules of this file for one evidence line"""
    return badge_findings(o) + return_row_findings(o) + footnote_findings(o)


CODES = ('DERIVED_BADGE_NO_ASOF', 'RETURN_ROW_FIRST_DAY', 'FOOTNOTE_DAY_DOCUMENTED')
LINE_CODES = CODES
GROUP_CODES = ()
