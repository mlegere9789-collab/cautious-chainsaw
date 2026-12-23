"""FP2 fix lane Q mechanical rules of the kit evidence checker (groups us-2c-1d, us-2c-2d3d, us-3c-1d, us-3c-2d), hooked in kit_evidence_check.py beside kit_evidence_fp1h.py under --strict.

FP2 re-read the 1,417 lines that the FP1 fix lanes changed and 300 control lines; 83 of the changed lines and 9 control lines were confirmed defects. The families below repeat as a template in
the lines of lane Q and were probed over every line of the four groups (and of the other 22 groups; the hits there are listed in docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp2/fix/FAMILIES-OTHER-Q.json):

    FP2Q_KEY_CAPTURED_OR_MISSING  a note that glosses the double dagger of the 140th Pennsylvania roster as 'captured or missing': the key printed under each page says only 'Captured at Gettysburg'
    FP2Q_NAME_PRINTED_AND_DENIED  a note that says the quote does not print a name ('The quote does not print X; it is read from the report heading or the surrounding passage') and, in the same
                                  note, that the text layer or the scan reads the name in the quote's row ('the OCR reads "Dougli,erty"'): the row prints the name, damaged by the layer; the template
                                  sentence is false
    FP2Q_STALE_UNIT_SENTENCE      a note that carries the sentence 'The unit was not engaged on 1 July (below).' before the same sentence in full (a duplicate), or that closes with 'No loss of this unit is
                                  dated 1 July: as_of starts on 2 July ...' on a line whose as_of is the single day (the sentence belongs to a span that starts on 1 July)
    FP2Q_SHARE_DENIED_BY_NOTE     a weapon or dress item with a share word ('some', 'rare', 'all', ...) on a line whose note or value note says that the passage prints no share ('not the share',
                                  'prints no share', 'no share is printed'): a share word is given only when the passage gives one (PLAN, arms and dress rule)

The families stand at error where the 26 groups hold no hit after all lanes have landed; FP2Q_WARNING_CODES lists the codes that still fire in groups that lane Q does not own (the coordinator
promotes them by emptying the tuple)."""
import re

CODES = ('FP2Q_KEY_CAPTURED_OR_MISSING', 'FP2Q_NAME_PRINTED_AND_DENIED', 'FP2Q_STALE_UNIT_SENTENCE', 'FP2Q_SHARE_DENIED_BY_NOTE')
LINE_CODES = CODES
GROUP_CODES = ()
FP2Q_WARNING_CODES = ()

_DENIED = re.compile(r'The quote does not print ([^;]{3,80}); it is read from the report heading or the surrounding passage')
_LAYER_READS = re.compile(r'(?:the OCR|the text layer)(?: of the list)? (?:reads|has|prints) "([^"]{2,60})"', re.I)
_SHARE_DENIED = re.compile(r'\bnot the share\b|prints no share|no share is printed|the share is not (?:shown|printed|stated)', re.I)


def _texts(o):
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])
    v = o.get('value')
    if isinstance(v, dict):
        if isinstance(v.get('note'), str):
            out.append(v['note'])
        for k in ('items', 'weapons'):
            for it in v.get(k) or []:
                if isinstance(it, dict) and isinstance(it.get('note'), str):
                    out.append(it['note'])
    return out


def line_findings(o):
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    note = o.get('note') if isinstance(o.get('note'), str) else ''
    if 'a double dagger captured or missing' in note:
        out.append(('FP2Q_KEY_CAPTURED_OR_MISSING', "the note glosses the double dagger as 'captured or missing': the key printed under each page of the roster says only 'Captured at Gettysburg'"))
    if _DENIED.search(note) and _LAYER_READS.search(note):
        out.append(('FP2Q_NAME_PRINTED_AND_DENIED', "the note says the quote does not print the name and also that the text layer reads %r in the row: the row prints the name (damaged by the layer); say what the layer prints and what the scan prints" % _LAYER_READS.search(note).group(1)))
    if re.search(r'the unit was not engaged on 1 July \(below\)\.', note, re.I):
        out.append(('FP2Q_STALE_UNIT_SENTENCE', "the note says 'The unit was not engaged on 1 July (below).' before the same sentence in full: say it once"))
    elif ' No loss of this unit is dated 1 July: as_of starts on 2 July' in note and '/' not in str(o.get('as_of') or ''):
        out.append(('FP2Q_STALE_UNIT_SENTENCE', "the note closes with 'No loss of this unit is dated 1 July: as_of starts on 2 July ...' on a line whose as_of is the single day: the sentence belongs to a span that starts on 1 July"))
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    items = (v.get('weapons') or []) + (v.get('items') or []) if o.get('field') in ('arms', 'dress') else []
    if any(isinstance(it, dict) and it.get('share') for it in items) and any(_SHARE_DENIED.search(t) for t in _texts(o)):
        out.append(('FP2Q_SHARE_DENIED_BY_NOTE', "a share word is set on an item of a line whose note says that the passage prints no share: give the share null"))
    return out
