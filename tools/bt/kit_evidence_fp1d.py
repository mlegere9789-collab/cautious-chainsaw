"""FP1 fix lane D mechanical rules of the kit evidence checker (families of the full-population read of the kit evidence lines), hooked in kit_evidence_check.py beside kit_evidence_qc27c.py.

The full-population read (FP1 plus QC-28, fp1/confirmed.json) found defects that repeat as templates; the lane that fixed us-3c-1d, us-3c-2d and us-2c-1d probed each template over the 26 groups
(fp1/fix/FAMILIES-OTHER-D.json lists the hits outside those three groups) and added the rules a check can see:

    NOTE_LINE_POINTER      a free-text member (note, value.note, an item note, waive_numbers, a waiver reason) that points at another evidence line with '(next line)', '(previous line)', '(line above)',
                           '(line below)' or 'see its note': the shipped text is read without the file order, so the pointer points at nothing; say what the other line says, or drop the pointer
    NOTE_REANCHORED        a note that says the line was 're-anchored to the re-fetched text of the source (see the source line)': an edit history that also points at a line of the file (DEC-QC23-EDITHISTORY)
    NOTE_TITLE_CUT         a note that cites a work by a title cut in the middle of a word or of the title ('a History of the 148th Pennsylvan p. 760', 'Pennsylvania Volunteers in t p. 126'): the citation
                           cannot be followed

The measure over the 26 groups at the snapshot, the lines fixed and the families probed are in QC-SWEEP-4-LOG.md ('FP1 fixes, lane D') and fp1/fix/APPLIED-D.md. The rules are errors that a waiver can excuse
(waive_rules with the reason); the hits outside the three groups of lane D are listed in fp1/fix/FAMILIES-OTHER-D.json for the coordinator.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODES = ('NOTE_LINE_POINTER', 'NOTE_REANCHORED', 'NOTE_TITLE_CUT')
LINE_CODES = CODES
GROUP_CODES = ()
POINTER = re.compile(r"\((?:the )?(?:next|previous|preceding) line(?:, \d{4})?\)|, (?:previous|next) line\)|\((?:the )?line (?:above|below)\)|, see its note\)|\bsee its note\b")
REANCHORED = re.compile(r'(?i)re-anchored to the re-fetched text')
TITLE_CUT = re.compile(r"\b(?:Pennsylvan|Pennsylvani|Massachusett|Hampshir|Regimen)(?: in t)? p\. \d|\b(?:Volunteers|Regiment) in t p\. \d")
SKIP_KEYS = ('quote', 'id', 'type', 'unit_id', 'unit_ids', 'parent_unit_id', 'supersedes', 'derived_from', 'anchor', 'as_of_basis', 'source_id', 'report_id', 'image_read', 'conflict')


def reset():
    pass


def strings(o, path=''):
    """(path, text) of the free-text members of a line (the quote, the anchors and the structured members are not read)"""
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP_KEYS:
                continue
            for p, s in strings(v, path + '.' + k if path else k):
                yield p, s
    elif isinstance(o, list):
        for i, v in enumerate(o):
            for p, s in strings(v, '%s.%d' % (path, i)):
                yield p, s


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    seen = set()
    for p, s in strings(o):
        m = POINTER.search(s)
        if m and 'NOTE_LINE_POINTER' not in seen:
            seen.add('NOTE_LINE_POINTER')
            out.append(('NOTE_LINE_POINTER', '%s says "%s": a pointer at another evidence line of the file reads as nothing in the shipped text; say what that line says, or drop the pointer' % (p, m.group())))
        m = REANCHORED.search(s)
        if m and 'NOTE_REANCHORED' not in seen:
            seen.add('NOTE_REANCHORED')
            out.append(('NOTE_REANCHORED', '%s narrates the re-anchoring of the line and points at "the source line": a note carries source reasoning only (DEC-QC23-EDITHISTORY)' % p))
        m = TITLE_CUT.search(s)
        if m and 'NOTE_TITLE_CUT' not in seen:
            seen.add('NOTE_TITLE_CUT')
            out.append(('NOTE_TITLE_CUT', '%s cites a work by a title cut in the middle ("%s"): give the title whole, then the page' % (p, m.group())))
    return out
