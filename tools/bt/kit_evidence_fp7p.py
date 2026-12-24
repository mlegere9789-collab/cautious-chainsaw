"""FP7 probe lane P (tier probe) mechanical rules of the kit evidence checker (all 26 groups), hooked in kit_evidence_check.py beside kit_evidence_fp6p.py.

FP7a re-read the 958 lines that no reader had seen since the first full pass and found five substantive faults, all of them overclaims of the tier documented: us-3c-2d:0121 and us-art-corps:0205
(a unit named only by a heading or by an officer's name), us-3c-2d:0131 and us-art-corps:0151 (a day read from another sentence or from a fragment of another passage), army-hq:0222 (a value that the quote
does not state). Lane P read every documented line that carries a waiver of TIER_UNIT, QUOTE_NAMES_UNIT, ASOF_*, ANCHOR_* or of the day-note family (164 lines in the families of fp7/fix/FAMILIES-TIER-P.json), every documented line whose
note admits that the quote prints no day (68), every documented line of a battery, regiment or battalion whose quote and anchors match the plan's search terms only through an officer's surname (151) and every
documented line of a unit that the plan does not carry (83), against the held texts (DEC-FP7P-FAMILIES records each family and why it stands or was lowered). The three rules below are the part of that
reading that can be said exactly; each fires on lines of the 26 groups as they stood before the fixes (tests/governance/fixtures/fp7p_defect_lines.json) and on none after them, except the two ids of the
fix lane F1 (us-art-corps:0151 and 0205), which the rule that reads them keeps at warning until F1 has fixed them (fp7/fix/PROBE-TIER-HANDOVER.json, DEC-FP7P-RULES).

    FP7P_REPORT_UNIT_UNDESIGNATED   a documented line of a battery, regiment or battalion whose basis is the text of a report or a history (not a table) where neither the quote, an anchor nor the
                                    row label read from the scan prints a designation of the unit (an ordinal with a state or an arm, 'Battery K', 'Report of ...', 'Smith's battery', '(C, ...') and no distinctive word of the
                                    unit's name: the unit is then named by an officer's surname or by the heading of the report that no anchor carries (us-art-corps:0205, 0139, 0227, 0204, 0226, 0266)
    FP7P_ORGROW_MAN_ONLY            a documented commander or officer line of a regiment, battery or company whose basis is the organization table, where the quote and the anchors hold no digit, no spelled
                                    ordinal, no state or arm word and no unit noun: the row names men, and the unit is named by the entry heading above it (us-art-corps:0047, 0048, us-cav:0057, 0115)
    FP7P_WAIVER_PLAN_NAME           a waiver text that says what the plan calls the unit ("the plan's short name 'X'", "the plan names this regiment by the surname of its colonel") where the plan's record
                                    says otherwise (army-hq:0029, cs-cav:0095, 0096, 0121, 0144 named 'Engineer Brigade', 'McNeill' and a colonel's surname that the plan does not carry)"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('FP7P_REPORT_UNIT_UNDESIGNATED', 'FP7P_ORGROW_MAN_ONLY', 'FP7P_WAIVER_PLAN_NAME')
LINE_CODES = CODES
GROUP_CODES = ()
# the rule that fires on an id of the fix lane F1 (fp7/fix/IDS-F1.json) stays at warning until that lane has fixed the id
FP7P_WARNING_CODES = ()          # promoted to error by FP7 lane R (DEC-FP7R-PROMOTE): the 26 groups hold no hit

_UNITS = {}


def _entry(o):
    if not _UNITS:
        _d, idx = K.unit_index()
        _UNITS['idx'] = idx
    uid = o.get('unit_id')
    hit = _UNITS['idx'].get(uid) if uid else None
    return hit[1] if hit else None


_UNIT_WORDS = r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|nineteenth)"
_TENS = r"(?:twentieth|thirtieth|fortieth|fiftieth|sixtieth|seventieth|eightieth|ninetieth|hundredth|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[- ]?%s?|one hundred(?: and)? ?[\w-]*)" % _UNIT_WORDS
_ORD = r"(?:\d+(?:st|nd|rd|th|d)\b|%s|%s)" % (_UNIT_WORDS, _TENS)
_NOUN = (r"(?:battery|batteries|battalion|regiment|regt|infantry|cavalry|artillery|volunteers|vols|legion|sharpshooters|rangers|zouaves|rifles|howitzers|horse|light|heavy|u\.? ?s\.?|united states|maine|new york|"
         r"new jersey|pennsylvania|massachusetts|rhode island|ohio|illinois|indiana|michigan|wisconsin|connecticut|vermont|new hampshire|virginia|north carolina|south carolina|georgia|alabama|mississippi|"
         r"louisiana|texas|florida|tennessee|maryland|delaware|minnesota|kentucky|missouri|iowa|west virginia|california)")
# a designation: 'Battery K', 'Company A', an ordinal with a state or an arm within four capitalised words ('Fortieth New York', '1st Rhode Island Light Artillery', 'Fourth U. S. Artillery'), 'Report of ...'
_DESIG = re.compile(r"\b(?:Battery|Company|Co\.|Batteries)\s+[A-Z]\b|\b(?i:%s)(?:[\s,.-]+(?:[A-Z][\w.'()-]*|U\.|S\.|and|of)){0,4}[\s,.-]+(?i:%s)\b|\b[Rr]eports?\s+of\s+(?:Capt\.?|Captain|Lieut\.?|Lieutenant|Maj\.?|Major|Col\.?|Colonel|Brig\.?|Gen\.?|General|Sergt\.?|Surg\.?|[A-Z][a-z]+\.?\s+[A-Z])|\bNo\.\s*\d+\.\s*(?i:reports?|beport)" % (_ORD, _NOUN))
# a unit named by its captain as a report names it ("Cooper's battery", "Walcott's (C, Massachusetts Artillery ...")
_POSS = re.compile(r"[A-Z][a-z]+'s?\s+(?:\([^)]*\)\s+)?(?:battery|batteries|brigade|battalion|regiment|guns?|section)\b|[A-Z][a-z]+'s\s+\(\s*[A-Z]+[,\s]")
# a heading anchor that ends on an ordinal and the damaged words of the state ('of Capt. Andrew Cowan, First Netv YorTc')
_TAIL = re.compile(r"\b(?i:%s)(?:\s+[A-Z]\w+){1,3}\W*$" % _ORD)
_GENERIC = ('battery', 'light', 'artillery', 'cavalry', 'infantry', 'regiment', 'battalion', 'maine', 'virginia', 'georgia', 'carolina', 'north', 'south', 'jersey', 'york', 'massachusetts', 'pennsylvania',
            'west', 'legion', 'company', 'heavy', 'independent', 'volunteers', 'horse')
REPORT_BASES = ('report_text', 'report_statement', 'estimate_in_report', 'taken_into_action', 'state_volume', 'regimental_history')


def _ws(t):
    return re.sub(r'\s+', ' ', t or '')


def _anchors(o):
    return [_ws(a['text']) for a in (o.get('anchor') or []) if isinstance(a, dict) and isinstance(a.get('text'), str)]


def _report_unit_findings(o):
    if o.get('tier') != 'documented' or o.get('basis') not in REPORT_BASES:
        return []
    e = _entry(o)
    if not e or e.get('level') not in ('battery', 'regiment', 'battalion', 'company'):
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    anc = _anchors(o)
    t = _ws(o.get('quote') + ' ' + (v.get('label_read') if isinstance(v.get('label_read'), str) else '')) + ' ' + ' '.join(anc)
    if _DESIG.search(t) or _POSS.search(t) or any(_TAIL.search(x) for x in anc):
        return []
    toks = [w for w in re.findall(r"[A-Za-z]{4,}", (e.get('name_printed') or e.get('name') or '')) if w.lower() not in _GENERIC]
    if toks and any(re.search(r'(?i)\b%s' % re.escape(w), t) for w in toks):
        return []
    return [('FP7P_REPORT_UNIT_UNDESIGNATED', "tier documented, but neither the quote nor an anchor prints a designation of the unit (%s): the unit is named by an officer's name or by the heading of the report, which no anchor carries "
             "(DEC-QC19-TIER, DEC-FP1B-TIERUNIT, DEC-FP7P-UNITNAMED): anchor the heading of the report (or the sentence that names the unit) or make the line inferred" % (e.get('name') or e.get('name_printed')))]


_ORGWORD = re.compile(r"\d|(?i:\b(?:battery|batteries|company|companies|regiment|battalion|cavalry|infantry|artillery|legion|light|heavy|volunteers|rangers|guard|rifles|sharpshooters|zouaves)\b)|(?i:\b%s\b)|(?i:\b%s\b)" % (_UNIT_WORDS, _NOUN))


def _orgrow_findings(o):
    if o.get('tier') != 'documented' or o.get('basis') != 'organization_table' or o.get('field') not in ('commander', 'officer'):
        return []
    e = _entry(o)
    if not e or e.get('level') not in ('regiment', 'battery', 'company'):
        return []
    t = _ws(o.get('quote')) + ' ' + ' '.join(_anchors(o))
    if _ORGWORD.search(t):
        return []
    return [('FP7P_ORGROW_MAN_ONLY', "tier documented, but the quote and the anchors of this organization-table row hold only the names of men (no number, ordinal, state, arm or unit noun): the unit (%s) is named by the heading of the entry above the row; "
             "anchor that heading (as the other rows of the entry do) or make the line inferred (DEC-FP7P-UNITNAMED, DEC-QC25C-SIBLINGTIER)" % (e.get('name') or e.get('name_printed')))]


_PLAN_NAME = re.compile(r"plan's (?:short )?name(?: of the unit)?(?: is)?\s+'((?:[^']|'s\b)+)'")
_COLONEL = re.compile(r"plan names this (?:regiment|unit|legion|battery|company) by the surname of its colonel|search term that is its colonel's name")


def _fold(t):
    return re.sub(r'[^a-z0-9]+', ' ', (t or '').lower().replace('\u2019', "'").replace("'", '')).strip()


def _waiver_findings(o):
    w = o.get('waive_rules')
    if not isinstance(w, dict):
        return []
    e = _entry(o)
    if not e:
        return []
    names = {_fold(x) for x in [e.get('name'), e.get('name_printed')] + list(e.get('search_terms') or []) if x}
    out = []
    for k, txt in w.items():
        if not isinstance(txt, str):
            continue
        for m in _PLAN_NAME.finditer(txt):
            if _fold(m.group(1)) not in names:
                out.append(('FP7P_WAIVER_PLAN_NAME', "the waiver of %s says that the plan's name of the unit is %r, but the plan's record names it %r (search terms %s): say what the plan holds" % (k, m.group(1), e.get('name'), e.get('search_terms'))))
        if _COLONEL.search(txt) and not [t for t in (e.get('search_terms') or []) if _fold(t) not in ('printed', '')]:
            out.append(('FP7P_WAIVER_PLAN_NAME', "the waiver of %s says that the plan names the unit by the surname of its colonel, but the plan's search terms are %s: say what the plan holds" % (k, e.get('search_terms'))))
    return out


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    return _report_unit_findings(o) + _orgrow_findings(o) + _waiver_findings(o)
