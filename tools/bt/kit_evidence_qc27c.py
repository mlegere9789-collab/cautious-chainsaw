"""QC-27 mechanical rule of the kit evidence checker, part C (the page of a quote in a state volume), hooked in kit_evidence_check.py beside kit_evidence_qc26a.py under --strict.

QC 27 read 300 lines independently (two readers) and found that 294 lines of the 26 groups carried, as printed_page, the string "a-b" that the page model of a state volume gives where the OCR lost the
running heads (qc27/second/s4.families.json, family 4: 'quote on one page, page determinable on the scan, not a contract violation but a missed reading'). Part C read every one of them on the held scan
(tmp/digits2/pdf, the page rendered at 300 dpi, the running head or the page number read) and gave the one page, or the page pair where the quote runs over a break (printed_page_end).

    PAGE_RANGE_DETERMINABLE     an evidence line whose printed_page is a range string "a-b" (a < b). The contract (PLAN section 6) allows the range only 'where the page model of the volume knows no better';
                                the held scan of every state volume knows better (the page that the quote stands on is printed on it, in the running head or the folio), so the line gives the integer, and
                                printed_page_end when the quote runs over the page break. A range may stay only on a line whose page cannot be read on any held scan, with a waive_rules reason that says why
                                (DEC-QC27C-RANGE): the reason is read by a reviewer like every other waiver

The measure on the 26 groups at the QC-27 snapshot, the reading of every line and the waivers are in QC-SWEEP-4-LOG.md ('QC-27 fixes, part C'), qc27/APPLIED-C.md and qc27/APPLIED-C-VERIFY.jsonl.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('PAGE_RANGE_DETERMINABLE',)
LINE_CODES = CODES
GROUP_CODES = ()
RANGE = re.compile(r'^\s*(\d+)\s*[-\u2013]\s*(\d+)\s*$')
_STATE = {}


def reset():
    _STATE.clear()


def page_range(pg):
    """(lo, hi) of a printed_page that is a range string with lo < hi, else None"""
    if not isinstance(pg, str):
        return None
    m = RANGE.match(pg)
    if not m or int(m.group(1)) >= int(m.group(2)):
        return None
    return int(m.group(1)), int(m.group(2))


def range_findings(o):
    r = page_range(o.get('printed_page'))
    if r is None:
        return []
    return [('PAGE_RANGE_DETERMINABLE', 'printed_page is the range "%d-%d" of the page model: the quote stands on one page, which the running head or the folio of the held scan prints; give that page as the integer (and printed_page_end where the quote runs over the page break), or waive the rule with the reason that no held scan shows the page (DEC-QC27C-RANGE)' % r)]


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    return range_findings(o)
