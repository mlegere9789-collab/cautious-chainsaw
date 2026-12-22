"""QC-19 mechanical rules of the kit evidence checker, part B: days, tiers, supersessions and conventions (hooked in kit_evidence_check.py beside the QC-18 rules, under --strict).

QC 19 read 300 lines independently (two readers) and confirmed 87 defective or borderline lines. The classes of them that a token check can see are rules here (all ERROR, in RULE_CODES so that a line can
carry a reasoned waiver). Each was measured on the lines of the 26 groups as they stood before the QC-19 fixes (the snapshot 21c4f8ee) and on the groups after them (QC-SWEEP-4-LOG.md, 'QC-19 fixes, part B'):

    SUPERSEDE_DAY          (group) a line supersedes a documented line and its as_of shares no day with the as_of of the superseded line: the documented fact (the table's days, the name as printed) would leave the
                           active set (DEC-QC19-SUPERSEDE). The report line is kept beside the table line; the checker reads two commander lines of one order whose dated windows share no day as two moments
    LIST_DAY_WIDER         (group) an officer line from a list of casualties that prints no day, whose as_of is wider than one day, while another line of the same unit, surname and event (a report, a roll, a history)
                           dates the event to one day inside it (DEC-QC19-LISTDAY)
    RETURN_SPAN_NARROWED   a row of a table or return (a basis dated by its heading) whose note says that as_of or period begin on the unit's own first day instead of the printed span (DEC-QC19-HEADING)
"""
import datetime
import re

import kit_evidence_rules as RU

# ------------------------------------------------------------------------------------------------------------------------------
# SUPERSEDE_DAY (group)


def _win(o):
    a = RU.parse_asof(o.get('as_of'))
    return (a[0], a[1]) if a else None


def disjoint(a, b):
    """True when two as_of windows are both dated and share no day"""
    wa, wb = _win(a), _win(b)
    return bool(wa and wb and (wa[1] < wb[0] or wb[1] < wa[0]))


def supersede_day(lines):
    """{id: message} over the live lines of a group (id, obj); the superseded line is read from the file's own lines (a superseded line is not in the live set), so the caller passes all lines"""
    by = {lid: o for lid, o in lines}
    out = {}
    for lid, o in lines:
        sup = o.get('supersedes')
        if not sup:
            continue
        for t in (sup if isinstance(sup, list) else [sup]):
            T = by.get(t)
            if T is None or T.get('tier') != 'documented' or T.get('type') != 'evidence':
                continue
            if disjoint(o, T):
                out[lid] = 'supersedes the documented line %s but its as_of %s shares no day with %s of that line: the printed days and name of the documented line would leave the active set; keep both lines (remove supersedes, keep derived_from), the checker reads two commander lines whose dated windows share no day as two moments' % (t, o.get('as_of'), T.get('as_of'))
    return out


def disjoint_parts(field, members):
    """members of one identity [(id, obj)] split into the parts that can be rivals: for a commander, lines whose dated windows share no day (even through a chain of lines) are different moments, not rivals"""
    if field != 'commander' or len(members) < 2:
        return [members]
    n = len(members)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(n):
        for j in range(i + 1, n):
            if not disjoint(members[i][1], members[j][1]):
                parent[find(i)] = find(j)
    parts = {}
    for i in range(n):
        parts.setdefault(find(i), []).append(members[i])
    return list(parts.values())


# ------------------------------------------------------------------------------------------------------------------------------
# RETURN_SPAN_NARROWED
_NARROWED = re.compile(r"as_of (?:and period )?(?:run|runs|start|starts|begin|begins) (?:from|on) (?:2|3) July|first day of the unit's action \(below\)|not on the first day of the return's printed span", re.I)


def narrowed_findings(o):
    if o.get('type') != 'evidence' or o.get('basis') not in RU.TABLE_BASES or o.get('field') != 'casualties':
        return []
    n = o.get('note')
    if isinstance(n, str):
        m = _NARROWED.search(n)
        if m:
            return [('RETURN_SPAN_NARROWED', 'the row of a return is dated by the heading of the return: the note says %r, but as_of and period are the printed span; the unit\'s first day goes in the note only (DEC-QC19-HEADING)' % m.group(0))]
    return []


def line_findings(o):
    """All line rules of this file for one evidence line"""
    return narrowed_findings(o)


# ------------------------------------------------------------------------------------------------------------------------------
# LIST_DAY_WIDER (group)
def _surname(n):
    w = re.sub(r'[^A-Za-z ]', ' ', n or '').split()
    return w[-1].lower() if w else ''


def _person_event(o):
    """(event, name) of an officer line (value.event) or of a commander line (value.change.event)"""
    v = o.get('value') if isinstance(o.get('value'), dict) else {}
    if o.get('field') == 'officer' and v.get('event'):
        return v.get('event'), v.get('name')
    if o.get('field') == 'commander' and isinstance(v.get('change'), dict) and v['change'].get('event'):
        return v['change']['event'], v.get('name')
    return None, None


def list_day_wider(lines):
    """{id: message}: an officer line from a list of casualties (a list that prints no day) whose as_of is wider than one day while another line of the same unit, surname and event, from a report, a roll or a
    history, dates the event to one day inside it: the record gives the day (DEC-QC19-LISTDAY). The list line carries that day, the other line's passage named in its note.
    QC 20 (DEC-QC20-LISTDAY): the other line may be an officer line or a commander line of the same man (value.change.event), not only a line of the same field: the commander line of Lieutenant-Colonel Steele's fall
    in his regiment's report dated the event to 3 July while the list line carried 2-3 July."""
    key = {}
    for lid, o in lines:
        ev, name = _person_event(o)
        if o.get('type') == 'evidence' and ev:
            key.setdefault((o.get('unit_id'), _surname(name), ev), []).append((lid, o))
    out = {}
    for ms in key.values():
        for lid, o in ms:
            a = RU.parse_asof(o.get('as_of'))
            if o.get('basis') != 'casualty_list' or not a or a[0] == a[1]:
                continue
            for lid2, o2 in ms:
                b = RU.parse_asof(o2.get('as_of'))
                if lid2 != lid and o2.get('basis') != 'casualty_list' and b and b[0] == b[1] and a[0] <= b[0] <= a[1]:
                    out[lid] = 'the list line has as_of %s but %s (%s) dates the same event of the same man to the one day %s: carry that day and name the passage in the note, or say in a waiver why the list line stands wider' % (o.get('as_of'), lid2, o2.get('basis'), o2.get('as_of'))
                    break
    return out


CODES = ('SUPERSEDE_DAY', 'RETURN_SPAN_NARROWED', 'LIST_DAY_WIDER')
LINE_CODES = ('RETURN_SPAN_NARROWED',)
GROUP_CODES = ('SUPERSEDE_DAY', 'LIST_DAY_WIDER')
