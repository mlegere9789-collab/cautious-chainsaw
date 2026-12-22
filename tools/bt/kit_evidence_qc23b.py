"""QC-23 mechanical rules of the kit evidence checker, part B: days, tiers and one-day regiments (hooked in kit_evidence_check.py beside the QC-22 rules, under --strict).

QC 23 read 300 lines independently (two readers) and confirmed 15 of the main sample (5.0%), 8 of the 150 changed lines (5.3%) and none of the 60 image-read lines; the target is 2%. The defects of the day and
tier classes were: the nine report lines of the 68th Pennsylvania (Tippin's closing paragraph) that kept 2 to 3 July although the regiment's own report prints its only fight on 2 July (the QC-22 probe of the
unit's own report matched the OCR title 'Sioety-eighth' and never saw them), a badge dated from Hooker's assumption of command two months before the circular that created it (us-2c-2d3d:0408), the strength of
a brigade 'at the commencement of the action' carried on the two days of its fight (us-3c-2d:0158), and a documented battery line whose quote and anchors name the regiment but not the battery (us-art-corps:0297).
The families were probed over the 26 groups, every hit was read against the source, the true ones were fixed, and the classes a check can see are the rules below (all ERROR, in RULE_CODES so that a line can carry
a reasoned waiver). Measured on the groups as they stood before the QC-23 part B fixes and after them (QC-SWEEP-4-LOG.md, 'QC-23 fixes, part B'):

    BADGE_BEFORE_CIRCULAR   a dress line of a corps or division badge of the system of Hooker's circular of 21 March 1863 (item_id badge_I_ ... badge_XII_, or a badge line that prints trefoil, lozenge, crescent, Maltese
                            cross, clover-leaf) whose as_of begins before that day: the badge cannot have been worn before the first order respecting corps badges (DEC-QC23-BADGE)
    DOC_BATTERY_UNNAMED     a documented line (not a table row) of a battery that is one of the batteries of a regiment ('1st RI B') whose quote and anchors print neither the battery's letter, nor its commander's
                            name, nor a search term of the unit that belongs to it alone: the quote and the anchors name the regiment, or another battery, and the battery is read from another passage, which makes the line
                            inferred (DEC-QC19-TIER, DEC-QC23-BATTERYNAME)
    MOMENT_SPAN_WIDE        a strength line whose quote prints a figure at one moment ('at the commencement of the action', 'on going into the fight', 'when the battle commenced') while as_of spans more than one day:
                            the state is of the day on which the unit went in (DEC-QC23-MOMENT)
    ONEDAY_REPORT_WIDE      an officer, commander or casualty-list line of a person event (killed, wounded, captured, command assumed ...) whose as_of spans more than one day while the held report of the man's regiment
                            (an OR27 record whose clean title names the regiment) prints the regiment's only fight on one of those days and, for another day of the span, two words of fight or fewer
                            (kit_day_probe.report_candidate, tier R, matched on the index's toc_text, DEC-QC23-ONEDAYREGT; DEC-QC22-ONEDAYREPORT is the rule it follows)
"""
import datetime
import re

import kit_evidence_rules as RU

CODES = ('BADGE_BEFORE_CIRCULAR', 'DOC_BATTERY_UNNAMED', 'MOMENT_SPAN_WIDE', 'ONEDAY_REPORT_WIDE')

CIRCULAR = datetime.date(1863, 3, 21)          # Headquarters Army of the Potomac, circular of 21 March 1863: the first order respecting corps badges (Davis, Three Years in the Army; OR-25-1 p. 152)
TABLE_LIKE = set(RU.TABLE_BASES) | {'derived', 'organization_table'}
PERSON_EVENTS = {'killed', 'wounded', 'mortally_wounded', 'captured', 'missing', 'died', 'assumed_command', 'relieved'}


# ------------------------------------------------------------------------------------------------------------------------------
# BADGE_BEFORE_CIRCULAR
_CORPS_BADGE_ID = re.compile(r'^badge_(?:I|II|III|V|VI|XI|XII)_')
_BADGE_WORDS = re.compile(r'(?i)\b(?:tre?e?foil|lozenge|crescent|maltese|clover[- ]?leaf)\b')


def badge_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'dress':
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    items = [i for i in v.get('items') or [] if isinstance(i, dict)]
    corps = any(_CORPS_BADGE_ID.match(i.get('item_id') or '') for i in items)
    if not corps and o.get('kit_field') == 'badge':
        corps = any(_BADGE_WORDS.search(i.get('printed') or '') for i in items)
    if not corps:
        return []
    a = RU.parse_asof(o.get('as_of'))
    if not a or a[0] >= CIRCULAR:
        return []
    return [('BADGE_BEFORE_CIRCULAR', 'as_of begins on %s, before Hooker\'s circular of 21 March 1863, the first order respecting corps badges (Davis, Three Years in the Army; OR-25-1 p. 152): a badge of that system cannot have been worn '
             'before it; begin the span on 21 March 1863 and say in the note that the passage gives no day for the badge (DEC-QC23-BADGE)' % a[0].isoformat())]


# ------------------------------------------------------------------------------------------------------------------------------
# DOC_BATTERY_UNNAMED
_NOT_NAMES = {'wounded', 'killed', 'mortally', 'captured', 'missing', 'battery', 'artillery'}
_ORD_RX = r'(?:1st|first|2d|2nd|second|3d|3rd|third|4th|fourth|5th|fifth|ist|1 st)'


def _letter(entry):
    m = re.search(r'\b([A-Z])$', entry.get('name') or '')
    return m.group(1) if m else None


def _battery_names(entry, lines):
    """the surnames that belong to the battery: the possessive search terms of the plan ('Perrin's'), the commanders of the plan's current record and the commanders that the group's own commander and officer lines give"""
    out = set()
    for t in entry.get('search_terms') or []:
        m = re.match(r"^(.+?)'s?$", t)
        if m and m.group(1).lower() not in _NOT_NAMES:
            out.add(RU.nt(m.group(1)))
    cur = (entry.get('current') or {}).get('commander')
    if isinstance(cur, str):
        out.update(w.lower() for w in re.findall(r"\b[A-Z][a-z]{3,}\b", cur) if w.lower() not in _NOT_NAMES)
    for _i, x in (lines or {}).items():
        if isinstance(x, dict) and x.get('type') == 'evidence' and x.get('unit_id') == entry.get('unit_id') and x.get('field') in ('commander', 'officer') and isinstance(x.get('value'), dict):
            n = x['value'].get('name')
            if isinstance(n, str) and RU.surname(n) and RU.surname(n) not in _NOT_NAMES:
                out.add(RU.surname(n))
    return out


def battery_findings(o, entry, lines=None):
    if o.get('type') != 'evidence' or o.get('tier') != 'documented' or not isinstance(entry, dict) or entry.get('level') != 'battery' or o.get('basis') in TABLE_LIKE:
        return []
    letter = _letter(entry)
    if not letter:
        return []                                                  # a battery that is its own unit by name: TIER_UNIT reads it
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    text = (o.get('quote') or '') + ' ' + ' '.join(a.get('text', '') for a in o.get('anchor') or [] if isinstance(a, dict))
    if isinstance(v.get('label_read'), str):
        text += ' ' + v['label_read']
    n = RU.nt(text)
    for s in _battery_names(entry, lines):
        if s and RU.has_word(n, s):
            return []
    pats = [r"\b(?i:battery|batteries|bat\W{0,2}ery|company|companies|co\.|comp\.)\s+(?:[A-Z]\b[,\s]+(?:and\s+)?)*%s\b" % letter,
            r"(?:\b[A-Z]\b[,\s]+(?:and\s+)?)*\b%s\b(?:[,\s]+(?:and\s+)?\b[A-Z]\b)*[,.]?\s+(?:the\s+)?(?i:%s)\b" % (letter, _ORD_RX),
            r"\(%s," % letter]
    if any(re.search(p, text) for p in pats):
        return []
    return [('DOC_BATTERY_UNNAMED', 'tier documented, but neither the quote nor an anchor prints the battery (%s: its letter %s or its commander): the passage names the regiment or another battery; anchor the sentence or heading '
             'that names the battery, or make the line inferred (DEC-QC19-TIER, DEC-QC23-BATTERYNAME)' % (entry.get('name'), letter))]


# ------------------------------------------------------------------------------------------------------------------------------
# MOMENT_SPAN_WIDE
MOMENT = re.compile(r"(?i)commencement of (?:the )?(?:action|battle|engagement|fight)|(?:on|upon|when|before|in) going into (?:the )?(?:action|fight|battle)|(?:^|[ ,;])going into (?:the )?(?:action|fight|battle)|"
                    r"at the opening of (?:the )?(?:action|battle|fight)|when the (?:battle|action|fight|engagement) (?:commenced|began|opened)|before the (?:battle|action|fight|engagement) (?:commenced|began)|"
                    r"at the beginning of the (?:battle|action|fight)|(?:on|upon) entering (?:the )?(?:action|fight|battle)")


def moment_findings(o):
    if o.get('type') != 'evidence' or o.get('field') != 'strength' or not isinstance(o.get('quote'), str):
        return []
    a = RU.parse_asof(o.get('as_of'))
    if not a or a[0] == a[1] or not MOMENT.search(o['quote']):
        return []
    return [('MOMENT_SPAN_WIDE', 'the quote gives a strength at one moment ("%s") and as_of spans %s to %s: the figure is the state of the day on which the unit went in; give as_of that day (tier inferred where the quote prints no day) '
             'or say in a waiver why the passage counts the unit over the span (DEC-QC23-MOMENT)' % (MOMENT.search(o['quote']).group(0).strip(), a[0].isoformat(), a[1].isoformat()))]


# ------------------------------------------------------------------------------------------------------------------------------
# ONEDAY_REPORT_WIDE
_PROBE = {}


def _probe():
    if not _PROBE:
        import kit_day_probe as P
        cache = {}

        def text_of(path):
            if path not in cache:
                import os
                with open(os.path.join(P.ROOT, path), encoding='utf-8', newline='') as f:
                    cache[path] = P.scan_corrected(path, f.read())
            return cache[path]
        _PROBE.update({'P': P, 'sources': P.load_sources(), 'text_of': text_of})
    return _PROBE


def oneday_findings(o):
    if o.get('type') != 'evidence' or o.get('basis') in ('organization_table',) or o.get('tier') not in ('documented', 'inferred'):
        return []
    if o.get('field') not in ('officer', 'commander') and o.get('basis') != 'casualty_list':
        return []
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    ev = v.get('event') or (v.get('change') or {}).get('event')
    a = RU.parse_asof(o.get('as_of'))
    if ev not in PERSON_EVENTS or not a or a[0] == a[1] or not (datetime.date(1863, 7, 1) <= a[0] and a[1] <= datetime.date(1863, 7, 4)):
        return []
    st = _probe()
    P = st['P']
    if not P.surname(v.get('name')):
        return []
    c = P.report_candidate(o, a, None, st['text_of'], st['sources'], unit_only=True)
    if not c:
        return []
    return [('ONEDAY_REPORT_WIDE', 'as_of spans %s to %s, but the held report of the man\'s regiment prints the regiment\'s only fight on 1863-07-%02d (%s): the line that names no day takes that day at tier inferred, with the passage named '
             'in the note, or carries a waiver that says where the report prints a fight on the other day (DEC-QC22-ONEDAYREPORT, DEC-QC23-ONEDAYREGT)' % (a[0].isoformat(), a[1].isoformat(), c['days'][0], c['snippet'][:120]))]


def line_findings(o, entry=None, lines=None):
    """All line rules of this file for one evidence line: [(code, message)]; entry: the plan's record of the unit; lines: the group's lines by id"""
    if o.get('type') != 'evidence':
        return []
    return badge_findings(o) + battery_findings(o, entry, lines) + moment_findings(o) + oneday_findings(o)
