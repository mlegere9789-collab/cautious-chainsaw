"""FP1 fix lane G rules of the kit evidence checker (the cs artillery, cavalry, Anderson and Early groups), hooked in kit_evidence_check.py beside kit_evidence_qc27c.py under --strict.

FP1 read all 7,032 evidence lines (FP1 plus QC-28) and confirmed 614 defects (8.7 per cent). Lane G fixed the lines of cs-art-1c, cs-art-2c, cs-art-3c, cs-cav, cs-anderson and cs-early and turned the families
that a check can see into rules (fp1/fix/APPLIED-G.md, QC-SWEEP-4-LOG.md 'FP1 fixes, lane G', DEC-FP1G-*):

    NOTE_FALSE_CORRECTION_CLAIM   a note that says 'the corrected quote was read from the scan' where the line carries no quote_mode ocr_corrected or image_row: a correction is claimed that the quote does not
                                  make (cs-art-3c:0046 and 0047 kept the layer's \\'irginia). ERROR: no hit in the 26 groups after the fixes
    LABEL_READ_ORDINAL            a casualty or return row whose value.label_read of an Official Records source reads an ordinal as 2nd, 3rd, 22nd where the page prints 2d, 3d, 22d (the returns print
                                  'd' for every second and third): label_read is the label as the scan prints it (cs-anderson: eight rows). ADVISORY (warning): other groups hold hits
    VALUE_PRINTED_LAYER_MISPRINT  a weapon or piece whose value 'printed' carries the text layer's lO or l0 for 10 ('two lO-pounder Parrotts'): the field named printed holds what the page prints
                                  (cs-art-1c:0095). ADVISORY (warning): another group holds a hit
    DAMAGED_QUOTE_NOTE_SILENT     a line whose quote keeps layer damage (a backslash, caret, angle bracket or square, a digit inside a word) in exact mode where neither the note nor a value note says that the
                                  layer is damaged (cs-art-3c:0099, 0100, 0105; cs-art-2c:0117). ADVISORY (warning): other groups hold hits

The measure on the 26 groups at the FP1 snapshot and the fixes are in QC-SWEEP-4-LOG.md ('FP1 fixes, lane G'); the coordinator can promote an advisory code to error once the other lanes have landed.
"""
import re

CODES = ('NOTE_FALSE_CORRECTION_CLAIM', 'LABEL_READ_ORDINAL', 'VALUE_PRINTED_LAYER_MISPRINT', 'DAMAGED_QUOTE_NOTE_SILENT')
ADVISORY_CODES = ('LABEL_READ_ORDINAL', 'DAMAGED_QUOTE_NOTE_SILENT')          # VALUE_PRINTED_LAYER_MISPRINT promoted to error by FP2 lane R (DEC-FP2R-PROMOTE)
LINE_CODES = CODES
GROUP_CODES = ()
_STATE = {}


def reset():
    _STATE.clear()


def note_text(o):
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
    return ' '.join(out)


def correction_findings(o):
    n = o.get('note')
    if isinstance(n, str) and 'corrected quote was read from the scan' in n and o.get('quote_mode') not in ('ocr_corrected', 'image_row'):
        return [('NOTE_FALSE_CORRECTION_CLAIM', 'the note says the corrected quote was read from the scan, but the line has no quote_mode ocr_corrected or image_row: the quote is the text layer as it stands; correct it (image_read where a name or a digit is corrected) or say what the layer prints and what the scan prints (DEC-FP1G-CORRECTION)')]
    return []


_ORD = re.compile(r'\b\d+(?:nd|rd)\b')


def label_findings(o):
    v = o.get('value')
    src = o.get('source_id')
    if not isinstance(v, dict) or not isinstance(v.get('label_read'), str) or not isinstance(src, str) or not src.startswith('OR27'):
        return []
    m = _ORD.search(v['label_read'])
    if not m:
        return []
    return [('LABEL_READ_ORDINAL', 'value.label_read %r reads the ordinal %r where the page prints the form with d (2d, 3d, 22d): label_read is the label as the scan prints it (DEC-FP1G-LABELORD)' % (v['label_read'], m.group(0)))]


_LO = re.compile(r'\b[lI][O0]\b|\b[lI][O0]-|\bO0\b')


def printed_findings(o):
    v = o.get('value')
    if not isinstance(v, dict):
        return []
    out = []
    for key in ('pieces', 'weapons'):
        for it in v.get(key) or []:
            p = it.get('printed') if isinstance(it, dict) else None
            if isinstance(p, str) and _LO.search(p):
                out.append(('VALUE_PRINTED_LAYER_MISPRINT', 'value.%s printed %r carries the text layer\'s letter for a digit (lO for 10): the field holds what the page prints; read it on the scan (DEC-FP1G-PRINTED)' % (key, p)))
    return out


_GARBLE = re.compile(r"[\\^<>\u25a0~]|\b[a-z]+[0-9][a-z]+\b")
_SAYS = re.compile(r'layer|ocr|scan|misprint|misread|damaged', re.I)


def damaged_findings(o):
    q = o.get('quote')
    if not isinstance(q, str) or o.get('quote_mode') in ('ocr_corrected', 'image_row') or o.get('image_read'):
        return []
    m = _GARBLE.search(q)
    if not m or _SAYS.search(note_text(o)):
        return []
    return [('DAMAGED_QUOTE_NOTE_SILENT', 'the quote keeps text-layer damage (%r) and neither the note nor a value note says that the layer is damaged or what the scan prints: say it (DEC-FP1G-DAMAGE)' % m.group(0))]


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    return correction_findings(o) + label_findings(o) + printed_findings(o) + damaged_findings(o)
