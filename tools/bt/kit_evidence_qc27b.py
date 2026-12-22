"""QC-27 mechanical rules of the kit evidence checker, part B (hooked in kit_evidence_check.py beside the QC-26 part B rules, under --strict).

QC 27 read 300 lines independently (two readers) and confirmed 21 of the main sample (7.0%), 14 of the 141 lines that the QC-26 fix lanes had changed (9.9%) and 5 of the 60 image-read lines (8.3%); the
target is 2%. Part B took the day, tier, value and conflict-key lines and made four families a rule (all ERROR, in RULE_CODES so that a line can carry a reasoned waiver; QC-SWEEP-4-LOG.md, 'QC-27 fixes,
part B'; the fixture tests/governance/fixtures/qc27b_defect_lines.json holds the lines as HEAD held them before the fixes):

    ASOF_BEFORE_LEDGER_ARRIVAL   a line that is not a row of a table or return (any field: dress, arms, officer, commander, roster, flag or colour, strength, casualties ...) whose as_of begins on a day before the
                                 gate day of its unit in the arrival ledger (PDF B.2.4, docs/battle-theatre/history/arrivals.json: gates of the kinds printed_clock, date_floor and children_min; the gate of
                                 the longest unit prefix), and whose quote, anchors and as_of_basis do not print that first day: the line states the unit on the field on a day before it arrived
                                 (QC-27: us-5c:0279, the colours of the 20th Maine on Little Round Top dated from 1 July; the 140th Pennsylvania's one-fight officer lines) (DEC-QC27B-ARRIVALLEDGER)
    WEAPONS_COMPANIES_UNCARRIED  an arms line whose quote prints companies ('company A', 'four of the companies', 'the other six companies') and whose weapons items carry no companies member
                                 (us-cav:0268, us-5c:0248, us-12c:0193, us-2c-2d3d:0418) (DEC-QC27B-VALUES)
    SUPERSEDE_CAVEAT_LOST        a line that supersedes another line of its group and whose notes carry none of the caveat that the superseded line's notes or value.note state of the source's own figure ('per the
                                 volume', 'the volume says elsewhere', 'according to ...', 'present for duty at the last roll-call'): the caveat travels with the figure (us-1c:0463 against 0398)
                                 (DEC-QC25C-VALUES, DEC-QC27B-CAVEAT)
    ANCHOR_AFTER_SIGNATURE       an anchor that stands after the signature of the report of the quote (a closing formula, a signature line and the next dateline between them): the sentence belongs to another report of the
                                 same record number and does not date the quote (cs-heth:0145, 0148: the anchor of Davis's second report) (DEC-QC22-PRINTEDDAY, DEC-QC27B-ANCHORSIGNATURE)
"""
import datetime
import json
import os
import re

import kit_evidence_rules as RU

CODES = ('ASOF_BEFORE_LEDGER_ARRIVAL', 'WEAPONS_COMPANIES_UNCARRIED', 'SUPERSEDE_CAVEAT_LOST', 'ANCHOR_AFTER_SIGNATURE')

HERE = os.path.dirname(os.path.abspath(__file__))
ARRIVALS = os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'history', 'arrivals.json')
GATE_KINDS = ('printed_clock', 'date_floor', 'children_min')
_gates = {}


def gates():
    if not _gates:
        try:
            with open(ARRIVALS, encoding='utf-8') as f:
                g = json.load(f).get('gates', {})
        except (OSError, ValueError):
            g = {}
        for k, v in g.items():
            if isinstance(v, dict) and v.get('kind') in GATE_KINDS and isinstance(v.get('earliest'), str):
                _gates[k] = datetime.date.fromisoformat(v['earliest'][:10])
        _gates['_loaded'] = None
    return _gates


def gate_of(unit_id):
    """(gate key, gate day) of the longest unit prefix that has a gate, or (None, None)."""
    best = None
    for k in gates():
        if k != '_loaded' and (unit_id == k or unit_id.startswith(k + '-')) and (best is None or len(k) > len(best)):
            best = k
    return (best, gates()[best]) if best else (None, None)


def _texts(o):
    out = [o.get('quote')]
    out += [a.get('text') for a in (o.get('anchor') or []) if isinstance(a, dict)]
    for b in o.get('as_of_basis') or []:
        if isinstance(b, dict):
            out.append(b.get('text'))
            if isinstance(b.get('context'), dict):
                out.append(b['context'].get('text'))
    return [t for t in out if isinstance(t, str)]


def arrival_findings(o):
    if o.get('type') != 'evidence' or o.get('basis') in RU.TABLE_BASES or not isinstance(o.get('unit_id'), str):
        return []
    a = RU.parse_asof(o.get('as_of'))
    if not a:
        return []
    key, gd = gate_of(o['unit_id'])
    if key is None or not (datetime.date(1863, 7, 1) <= a[0] < gd):
        return []
    for t in _texts(o):
        pts, _multi = RU.day_mentions(t)
        if any(mo in (None, 7) and d == a[0].day for mo, d in pts):
            return []                                           # the line prints its own first day (an event of the march, a heading that names the span)
    return [('ASOF_BEFORE_LEDGER_ARRIVAL', 'as_of begins %s, before %s, the gate day of %s in the arrival ledger (PDF B.2.4), and neither the quote, an anchor nor an as_of_basis item prints that first day: begin '
             'as_of on the day the unit reached the field, or waive the rule with the printed reason that the line is of the march or of the list that carries the battle\'s span (DEC-QC27B-ARRIVALLEDGER; waive_rules)'
             % (a[0].isoformat(), gd.isoformat(), key))]


_COMP = re.compile(r"\bcompan(?:y|ies)\b|\bCo\.\s*[A-K]\b", re.I)


def companies_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'arms' or not isinstance(o.get('value'), dict) or not isinstance(o.get('quote'), str):
        return []
    ws = o['value'].get('weapons')
    if not isinstance(ws, list) or not ws or not _COMP.search(o['quote']):
        return []
    if any(isinstance(w, dict) and w.get('companies') for w in ws):
        return []
    return [('WEAPONS_COMPANIES_UNCARRIED', 'the quote prints companies (%r) but no item of value.weapons carries the companies member: put the printed companies on the item they arm (DEC-QC27B-VALUES; waive_rules where the '
             'companies are not those of the arms stated)' % _COMP.search(o['quote']).group(0))]


_CAV = re.compile(r"(?:per the volume|the volume says|says elsewhere|according to the (?:volume|history|book)|the (?:book|volume|history) (?:itself )?(?:says|prints|notes)|present for duty at the last roll-call)", re.I)
_STOP = {'the', 'that', 'this', 'with', 'from', 'were', 'which', 'volume', 'says', 'elsewhere', 'itself', 'book', 'history', 'inscription', 'monument', 'according', 'there', 'their', 'than', 'have', 'been', 'also',
         'regiment', 'figure', 'numbers', 'number', 'men'}


def _sentences(t):
    return [s for s in re.split(r'(?<=[.;])\s+', t) if s]


def caveat_findings(o, lines):
    sup = o.get('supersedes')
    if o.get('type') != 'evidence' or not isinstance(sup, str) or not lines:
        return []
    old = lines.get(sup)
    if not isinstance(old, dict):
        return []
    quote = (old.get('quote') or '').lower()
    mine = ' '.join(str(x) for x in ((o.get('note') or ''), (o.get('value') or {}).get('note') if isinstance(o.get('value'), dict) else '', o.get('waive_numbers') or '')).lower()
    lost = []
    for src in (old.get('note'), (old.get('value') or {}).get('note') if isinstance(old.get('value'), dict) else None):
        if not isinstance(src, str):
            continue
        for s in _sentences(src):
            if not _CAV.search(s):
                continue
            toks = {w for w in re.findall(r"[a-z][a-z-]{3,}|\d{2,}", s.lower()) if w not in _STOP and w not in quote}
            if len(toks) >= 3 and sum(1 for w in toks if w in mine) * 2 < len(toks):
                lost.append(s.strip()[:120])
    if not lost:
        return []
    return [('SUPERSEDE_CAVEAT_LOST', 'the line supersedes %s, whose note states a caveat of the source about its own figure (%r) that no note of this line carries: the caveat travels with the figure (DEC-QC25C-VALUES, '
             'DEC-QC27B-CAVEAT; waive_rules)' % (sup, lost[0]))]


_MONTH = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
_SIG = re.compile(r"(?:obedient\s+servant|respectfully\s+submitted|very\s+respectfully|respectfully,?)[^\n]{0,60}\n+\s*[A-Z][A-Za-z.'\[\] ,-]{3,60}\n[\s\S]{0,700}?(?:Head\w*qua\w*|Hdqrs\.?)[\s\S]{0,140}?" + _MONTH + r"\s+\d{1,2}", re.I)


def signature_findings(o, raw, start, end):
    """The anchor sits across a signature from the quote: offsets of anchors against the quote's span; the raw text of the source between them holds 'obedient servant' + a signature line."""
    if o.get('type') != 'evidence' or not isinstance(raw, str) or not isinstance(start, int) or not isinstance(end, int) or o.get('basis') in ('report_signature', 'report_heading'):
        return []
    for a in o.get('anchor') or []:
        if not isinstance(a, dict) or not isinstance(a.get('offset'), int):
            continue
        if a['offset'] < end:
            continue                                            # an anchor before the quote (the heading of the record, an earlier sentence) is read by the other day rules
        lo, hi = end, a['offset']
        if hi - lo <= 0 or hi - lo > 12000:
            continue
        seg = raw[lo:hi]
        if _SIG.search(seg) and not re.search(r'obedient\s+servant|respectfully', a.get('text') or '', re.I):
            return [('ANCHOR_AFTER_SIGNATURE', 'the anchor %r stands across the signature of a report from the quote (offsets %d and %d): it belongs to another report of the same record number and does not date '
                     'the quote; anchor a sentence of the quote\'s own report (DEC-QC22-PRINTEDDAY, DEC-QC27B-ANCHORSIGNATURE; waive_rules)' % ((a.get('text') or '')[:60], a['offset'], start))]
    return []


def line_findings(o, lines=None, raw=None, start=None, end=None):
    """All line rules of this file for one evidence line: [(code, message)]; lines: {id: line} of the group (for SUPERSEDE_CAVEAT_LOST)."""
    if o.get('type') != 'evidence':
        return []
    return arrival_findings(o) + companies_findings(o) + caveat_findings(o, lines) + signature_findings(o, raw, start, end)
