"""FP2 fix lane P rules of the kit evidence checker (the groups us-1c, us-12c and us-11c), hooked in kit_evidence_check.py beside kit_evidence_fp1c.py under --strict.

FP2 re-read the 1,417 lines that the FP1 fix lanes changed and a control sample of 300 untouched lines and confirmed 83 + 9 defects and 122 borderline lines (fp2/confirmed.json). Lane P fixed the 13 defects,
21 borderline lines and 4 unreadable lines of its three groups, probed the families of the second readers over every line of the three groups and turned the families that a check can see into rules
(fp2/fix/APPLIED-P.md, QC-SWEEP-4-LOG.md 'FP2 fixes, lane P', DEC-FP2P-*):

    CITATION_YEAR_MISMATCH    a note or value note of a line that cites its source as 'Surname, YYYY' where the title of the line's own source prints the same surname with another year (us-1c:0498 said
                              'Warren, 1889' for 'Two Reunions of the 142d Regiment ... (Warren, 1890)': 1889 is only the date of the reunion the book reports). ERROR
    SUPERSEDES_OTHER_FACT     a line that supersedes a line of another unit or field, or (an officer or commander line) a line that states another event of the man: a wound is not the correction of the
                              commendation of the same man (us-1c:0648 took the commendation us-1c:0572 out of the active set; DEC-FP1A-SUPERSEDE kept 0573 live beside 0655). ERROR
    SPAN_SENTENCE_DAYS_PRINTED  the template sentence 'N and M are the span the statement describes' on a line whose as_of_basis prints both ends of the as_of span: the days come from the unit's own report and
                              not from a statement that describes a span (us-1c:0638 to 0640, us-12c:0162). ERROR
    BASIS_KIND_NOT_NAMED      a strength line of the basis taken_into_action or present_for_duty (or the like) whose quote says only 'numbered' / 'numbering' / 'marched', where neither the quote, an anchor,
                              the notes nor the value names the kind of figure: DEC-QC27B-BASISKIND says that such a statement is estimate_in_report and says so in value.note (us-12c:0167, us-1c:0272,
                              0454, 0459). ADVISORY (warning): other groups hold hits (fp2/fix/FAMILIES-OTHER-P.json)

The measure on the 26 groups at the FP2 snapshot, the fixes and the waivers are in QC-SWEEP-4-LOG.md ('FP2 fixes, lane P') and fp2/fix/APPLIED-P.md; the coordinator can promote an advisory code once the
other lanes have landed.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('CITATION_YEAR_MISMATCH', 'SUPERSEDES_OTHER_FACT', 'SPAN_SENTENCE_DAYS_PRINTED', 'BASIS_KIND_NOT_NAMED')
LINE_CODES = CODES
GROUP_CODES = ()
ADVISORY_CODES = ('BASIS_KIND_NOT_NAMED',)
_STATE = {}


def reset():
    _STATE.clear()


def note_strings(o):
    """the note and every free text inside the value (note, detail)"""
    out = []
    if isinstance(o.get('note'), str):
        out.append(o['note'])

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
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- CITATION_YEAR_MISMATCH
_TITLE_CITE = re.compile(r"\(([A-Z][A-Za-z']+),?\s+(\d{4})\)")


def _title(o, lines):
    sid = o.get('source_id')
    if not isinstance(sid, str):
        return ''
    ln = (lines or {}).get(sid)
    if isinstance(ln, dict) and ln.get('type') == 'source':
        return str(ln.get('title') or '')
    try:
        return str((K.registry().get(sid) or {}).get('title') or '')
    except Exception:
        return ''


def citation_findings(o, lines=None):
    cites = {m.group(1): m.group(2) for m in _TITLE_CITE.finditer(_title(o, lines))}
    if not cites:
        return []
    out = []
    for t in note_strings(o):
        for sur, yr in cites.items():
            for m in re.finditer(r'\b%s,\s+(1[89]\d\d)\b' % re.escape(sur), t):
                if m.group(1) != yr:
                    out.append(('CITATION_YEAR_MISMATCH', "the note cites the source as '%s, %s' but the title of the line's own source prints '(%s, %s)': cite the year of the title (a year that the book reports, such as the date of a reunion, is not its year of publication)" % (sur, m.group(1), sur, yr)))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- SUPERSEDES_OTHER_FACT
def supersede_findings(o, lines=None):
    tg = o.get('supersedes')
    if not tg or not lines:
        return []
    out = []
    for t in ([tg] if isinstance(tg, str) else list(tg)):
        p = lines.get(t)
        if not isinstance(p, dict) or p.get('type') != 'evidence':
            continue
        why = None
        if p.get('unit_id') != o.get('unit_id') or p.get('field') != o.get('field'):
            why = 'another unit or field'
        elif o.get('field') in ('officer', 'commander') and isinstance(o.get('value'), dict) and isinstance(p.get('value'), dict) and o['value'].get('event') != p['value'].get('event'):
            why = "another event of the man (%s against %s)" % (p['value'].get('event'), o['value'].get('event'))
        if why:
            out.append(('SUPERSEDES_OTHER_FACT', 'the line supersedes %s, a line of %s: a supersession corrects the same fact; two printed facts stay two live lines (DEC-FP1A-SUPERSEDE)' % (t, why)))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- SPAN_SENTENCE_DAYS_PRINTED
_SPAN = re.compile(r'(?:is|are) the span the statement describes')


def span_findings(o):
    n = o.get('note')
    a = o.get('as_of')
    if not isinstance(n, str) or not isinstance(a, str) or '/' not in a or not _SPAN.search(n):
        return []
    lo, hi = a.split('/', 1)
    days = {b.get('day') for b in (o.get('as_of_basis') or []) if isinstance(b, dict)}
    if lo in days and hi in days:
        return [('SPAN_SENTENCE_DAYS_PRINTED', "the note says that %s to %s are 'the span the statement describes', but the as_of_basis prints both days: they come from the unit's own report, say so" % (lo, hi))]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- BASIS_KIND_NOT_NAMED
_KIND_BASES = ('taken_into_action', 'present_for_duty', 'effective_total', 'aggregate_present', 'muster_or_roll')
_NUMBERED = re.compile(r'\bnumbered\b|\bnumbering\b|marched in the ranks|\bmarched to\b|began its march|\bmarched with\b', re.I)
_KIND_WORDS = re.compile(r'action|engag|duty|battle|carried|effective|equipped|aggregate|muster|roll|fight|entered', re.I)
_SAYS = re.compile(r'does not name the kind|names? no kind|kind of figure', re.I)


def kind_findings(o):
    if o.get('field') != 'strength' or o.get('basis') not in _KIND_BASES:
        return []
    q = o.get('quote') if isinstance(o.get('quote'), str) else ''
    if not _NUMBERED.search(q):
        return []
    ctx = q + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
    if _KIND_WORDS.search(ctx) or _SAYS.search(' '.join(note_strings(o))):
        return []
    return [('BASIS_KIND_NOT_NAMED', "the quote says only that the men numbered / marched and neither it nor an anchor names the kind of figure, yet basis is %s: a strength that does not name its kind is estimate_in_report and says so in value.note (DEC-QC27B-BASISKIND)" % o.get('basis'))]


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    return citation_findings(o, lines) + supersede_findings(o, lines) + span_findings(o) + kind_findings(o)


if __name__ == '__main__':
    print(__doc__)
