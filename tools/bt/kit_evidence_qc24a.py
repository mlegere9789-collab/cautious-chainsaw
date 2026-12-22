"""QC-24 mechanical rules of the kit evidence checker, part A: the claims of a note, verified against the held texts (hooked in kit_evidence_check.py beside the QC-13 to QC-23 rules, under --strict).

QC 24 read 300 lines independently (two readers): main sample 8.0% (24 of 300), changed lines 3.3% (5 of 150), image-read 0% (0 of 60); target 2%. Thirteen of the 24 main-sample defects were NOTE defects: a note
states what the source does not print (a quoted phrase, a page, a place, an hour, a report name, a chapter). Notes are a long tail that sampling and family fixes do not close, so the claims of every note are
extracted and checked mechanically over the 26 groups (tools/bt/kit_evidence_noteclaims.py; DEC-QC24A-NOTECLAIMS). Five rules, all ERROR, in RULE_CODES so that a line can carry a reasoned waiver:

    NOTE_QUOTE_UNPRINTED     a phrase that a note puts in quotation marks (and that is not the line's own quote, an anchor or a printed form of its value) occurs, after normalisation (case, spacing, punctuation,
                             hyphenation, OCR-equivalent letters, an approximate reading of damaged words), in no held text that the note can mean: the window of the quote, the reports it cites, the group's sources
                             ('a loyal gentleman here', 'in the evening of 2 July')
    NOTE_PAGE_OF_CLAIM       'R### p. N' beside a figure that the report prints on another page of it: the page cited is not the page on which the figure stands (OR27-1-R013 p. 176 for the 714 of p. 177)
    NOTE_DAYHOUR_UNPRINTED   a day ('the 2d', 'July 3') or an hour ('9 a. m.') that a sentence gives, after a verb of saying, as what a cited report prints, when the held text of that report prints no such day or hour
    NOTE_NAME_UNPRINTED      a place or a name that a note says the passage names ('the passage names Hagerstown') and that neither the quote, the anchors nor the window of the quote in the source prints
    NOTE_DISTANCE_OF_CLAIM   'a heading ... two pages before', 'about 5,300 characters before the quote', 'the 6,000 characters before the quote name only 2 July': the words stand on that side of the quote, about that far
                             from it (an anchor of the line is read at its own offset), and the window names no other day

The measure on the 26 groups as they stood at the QC-24 snapshot, the reading of every hit, the fixes and the waivers are in QC-SWEEP-4-LOG.md ('QC-24 fixes, part A') and qc24/APPLIED-PART-A.md."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_noteclaims as NC

CODES = NC.CODES
LINE_CODES = CODES
GROUP_CODES = ()


def line_findings(o, src=None, start=None, end=None, lines=None, declared=None):
    """[(code, message)] for one evidence line: the claims of its notes against the held texts"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    if src is None:
        return []
    try:
        return NC.claim_findings(o, src, start, end, lines, declared)
    except (KeyError, OSError):                                             # a source that cannot be read is the finding of the source rules, not of this one
        return []
