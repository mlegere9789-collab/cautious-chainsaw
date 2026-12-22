"""FP1 fix lane E mechanical rules of the kit evidence checker (the artillery corps, the artillery reserve and horse artillery, and army headquarters), hooked in kit_evidence_check.py beside kit_evidence_qc27a.py under --strict.

The full-population read of the 7,032 kit evidence lines (FP1 and QC-28) found 614 confirmed defects. The fix lane E (us-art-corps, us-art-reserve-horse, army-hq) turned the families that the second readers named
and that the probes over all 26 groups confirmed into rules. BADGE_COLOUR_BY_DIVISION, BADGE_START_UNPLACED, ROW_PAIR_SCOPE and NOTE_PAGE_END_NO_FIELD are errors that a reasoned waiver can excuse (0 unwaived hits in the 26 groups at the commit of the lane); the other four also fire in groups
that lane E does not own and are ADVISORY (warnings) until the lane that owns the group has fixed its hits (kit_evidence_rules.ADVISORY; FAMILIES-OTHER-E.json lists the hits):

    BADGE_COLOUR_BY_DIVISION   a badge line of a battery (kit_field badge, unit id '-art-') whose value note says that the colour is the division's by the circular: a battery stands in the corps artillery brigade, in no
                               division, so the circular of 21 March 1863 (colours by division) gives it none (36 lines of us-art-corps carried the sentence)
    BADGE_START_UNPLACED       a badge line of a battery whose as_of begins on 21 March 1863, the day of the circular, while the held organization tables of OR-25-1 for 31 January and 31 May 1863 do not list the
                               battery in the same corps on both dates (fp1/fix/BADGE-BRACKET.json lists the 27 that they do): the start is the day the held table first places it in the corps
    ROW_PAIR_SCOPE             a casualties line read from a return row that is one row for two batteries together ('Batteries F and K') whose scope says 'battery': the pair's figure stands on the line of each battery, so a reader of
                               the value alone counts it twice; the scope says 'consolidated Batteries F and K' (the strength lines of the same pairs)
    SAME_FIGURE_TWO_UNITS      (advisory) two lines of different units with the same source, offset, field and value (one count for a consolidated command stored on both lines) of which this one neither has a scope that says
                               'consolidated' nor a note that says the figure is for the two together or not additive
    NOTE_PAGE_END_NO_FIELD     a note that says where the end of the quote is ('p. 234 for the end') on a line without printed_page_end
    OCR_CORRECTED_IS_LAYER     (advisory) quote_mode ocr_corrected, no image_read, and the quote is the text layer's own text at the offset (nothing was corrected: the note's 'the OCR misprints part of the line' is false)
    NOTE_HEADING_OF_PART       (advisory) a note that says that a battery or unit 'is named by the heading of its part of the report' (DEC-QC21-TIERSENTENCE replaced the sentence on 88 lines as false; the sentence is a leftover)
    DOC_HISTORY_YEAR_UNPRINTED (advisory) a documented regimental-history line whose as_of year is printed by neither the quote, an anchor nor the context of an as_of_basis item (DEC-QC21-TIER)

The measure on the 26 groups, the reading of every hit and the fixes are in QC-SWEEP-4-LOG.md ('FP1 fixes, lane E') and fp1/fix/APPLIED-E.md.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K

CODES = ('BADGE_COLOUR_BY_DIVISION', 'BADGE_START_UNPLACED', 'ROW_PAIR_SCOPE', 'SAME_FIGURE_TWO_UNITS', 'NOTE_PAGE_END_NO_FIELD', 'OCR_CORRECTED_IS_LAYER', 'NOTE_HEADING_OF_PART', 'DOC_HISTORY_YEAR_UNPRINTED')
ADVISORY_CODES = ('SAME_FIGURE_TWO_UNITS', 'OCR_CORRECTED_IS_LAYER', 'NOTE_HEADING_OF_PART', 'DOC_HISTORY_YEAR_UNPRINTED')
LINE_CODES = CODES
GROUP_CODES = ()

BRACKET = os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'fp1', 'fix', 'BADGE-BRACKET.json')
_STATE = {}


def reset():
    _STATE.clear()


def bracketed():
    if 'br' not in _STATE:
        try:
            with open(BRACKET, encoding='utf-8') as f:
                _STATE['br'] = set(json.load(f).get('bracketed_unit_ids') or [])
        except (OSError, ValueError):
            _STATE['br'] = None
    return _STATE['br']


def value_notes(v):
    out = []
    if isinstance(v, dict):
        for k, x in v.items():
            if k == 'note' and isinstance(x, str):
                out.append(x)
            elif isinstance(x, (dict, list)):
                out += value_notes(x)
    elif isinstance(v, list):
        for x in v:
            out += value_notes(x)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the badge of a battery
COLOUR = re.compile(r"colou?rs? is the division'?s|division'?s colou?r by the circular", re.I)


def badge_findings(o):
    if o.get('field') != 'dress' or o.get('kit_field') != 'badge':
        return []
    uid = o.get('unit_id') or ''
    if '-art-' not in uid:
        return []
    out = []
    for t in value_notes(o.get('value')):
        if COLOUR.search(t):
            out.append(('BADGE_COLOUR_BY_DIVISION', "the value note says that the colour is the division's by the circular: a battery stands in the corps artillery brigade, in no division, so the circular gives it no colour (DEC-FP1E-BADGE)"))
            break
    a = str(o.get('as_of') or '')
    br = bracketed()
    if a.startswith('1863-03-21') and br is not None and uid not in br:
        out.append(('BADGE_START_UNPLACED', "as_of begins on 21 March 1863, the day of the circular, but the held organization tables of OR-25-1 (31 January and 31 May 1863) do not list %s in the corps on both dates: the start is the day the held table first places it in the corps (fp1/fix/BADGE-BRACKET.json; DEC-FP1E-BADGE)" % uid))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- one count for two batteries
PAIR = re.compile(r'\bBatter(?:y|ies)\s+[A-Z]\s+and\s+[A-Z]\b')


def pair_scope_findings(o):
    v = o.get('value')
    if o.get('field') != 'casualties' or not isinstance(v, dict):
        return []
    if PAIR.search(str(v.get('label_read') or '')) and str(v.get('scope') or '').strip().lower() == 'battery':
        return [('ROW_PAIR_SCOPE', "the row is one row for two batteries together (%r) but the scope says 'battery': say 'consolidated Batteries ...', as the strength lines of the pair do (DEC-FP1E-PAIRS)" % v.get('label_read'))]
    return []


def same_figure_findings(o, lines):
    if o.get('field') not in ('casualties', 'horses', 'ammunition') or not isinstance(o.get('value'), dict) or not lines or o.get('unit_id') is None:
        return []
    v = o['value']
    key = (o.get('source_id'), o.get('offset'), o.get('field'), json.dumps({k: x for k, x in v.items() if k not in ('scope', 'note')}, sort_keys=True))
    for lid, p in lines.items():
        if lid == o.get('id') or not isinstance(p, dict) or p.get('type') != 'evidence' or p.get('unit_id') in (None, o.get('unit_id')):
            continue
        if p.get('field') != o.get('field') or not isinstance(p.get('value'), dict):
            continue
        k2 = (p.get('source_id'), p.get('offset'), p.get('field'), json.dumps({k: x for k, x in p['value'].items() if k not in ('scope', 'note')}, sort_keys=True))
        if k2 == key:
            txt = ' '.join([str(v.get('scope') or ''), str(o.get('note') or '')] + value_notes(v))
            if re.search(r'consolidated|not additive|together|one count', txt, re.I):
                return []
            return [('SAME_FIGURE_TWO_UNITS', "%s carries the same figure from the same passage: say in the scope or the note that the figure is one count for the two together and not additive (DEC-FP1E-PAIRS)" % lid)]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- the end of a quote on the next page
END_NOTE = re.compile(r'\(p\. ?\d+ for the end\)|\bp\. ?\d+ for the end of the quote', re.I)


def page_end_findings(o):
    if not isinstance(o.get('note'), str) or o.get('printed_page_end') is not None:
        return []
    m = END_NOTE.search(o['note'])
    if m:
        return [('NOTE_PAGE_END_NO_FIELD', "the note names the page of the end of the quote (%r) but the line has no printed_page_end (DEC-QC27C-CROSSING)" % m.group(0))]
    return []


# ---------------------------------------------------------------------------------------------------------------------------------- advisory families
def ocr_layer_findings(o, src=None):
    if o.get('quote_mode') != 'ocr_corrected' or 'image_read' in o or src is None or not isinstance(o.get('quote'), str):
        return []
    try:
        hs = src.locate(o['quote'])
    except Exception:
        return []
    if any(h['start'] == o.get('offset') for h in hs):
        return [('OCR_CORRECTED_IS_LAYER', 'quote_mode is ocr_corrected but the quote is the text layer\'s own text at the offset: nothing was corrected (use the exact mode and drop the note\'s statement that the OCR misprints part of the line)')]
    return []


HEADING = re.compile(r'named by the heading of (?:its|the) (?:part|report)', re.I)


def heading_findings(o):
    if isinstance(o.get('note'), str) and HEADING.search(o['note']):
        return [('NOTE_HEADING_OF_PART', "the note says the unit is 'named by the heading of its part of the report': no such heading is printed (DEC-QC21-TIERSENTENCE replaced the sentence on 88 lines); say where the unit is named")]
    return []


def history_year_findings(o):
    if o.get('tier') != 'documented' or o.get('basis') != 'regimental_history' or not isinstance(o.get('as_of'), str) or not re.match(r'^\d{4}', o['as_of']):
        return []
    y = o['as_of'][:4]
    txt = str(o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in (o.get('anchor') or []) if isinstance(a, dict))
    for b in (o.get('as_of_basis') or []):
        if isinstance(b, dict):
            txt += ' ' + str(b.get('text') or '') + ' ' + str((b.get('context') or {}).get('text') or '')
    if y not in txt:
        return [('DOC_HISTORY_YEAR_UNPRINTED', 'documented, but the year %s of as_of is printed by neither the quote, an anchor nor the context of an as_of_basis item: anchor the sentence that prints it or make the line inferred (DEC-QC21-TIER)' % y)]
    return []


def line_findings(o, src=None, start=None, end=None, lines=None):
    """[(code, message)] for one evidence line"""
    if not isinstance(o, dict) or o.get('type') != 'evidence':
        return []
    out = []
    out += badge_findings(o)
    out += pair_scope_findings(o)
    out += same_figure_findings(o, lines)
    out += page_end_findings(o)
    out += ocr_layer_findings(o, src)
    out += heading_findings(o)
    out += history_year_findings(o)
    return out
