"""Printed entries that stand for ONE consolidated battery but are credited to several roster units.

The order of battle of the Official Records prints some batteries as one entry ("1st Pennsylvania Light, Batteries F and G, Capt. R. Bruce Ricketts") and the roster expands the printed token into one
unit per battery (flag `expanded_from_printed_token`). A figure that a report prints once for the entry (Hunt: "Ricketts' (F and G, First Pennsylvania, six 3-inch)", the captain's own "I expended
1,200 rounds") belongs to the entry; the evidence files hold it once per roster unit. Credited to each unit it is counted once per unit: twelve guns, 2,400 rounds. This module finds those entries,
so that the builders carry the figure once, with the members named, and the layer shares it between the members (never a second copy).

An entry group is a set of two or more roster units whose `roster` evidence lines have the same citation (report, page, offset) and the same quote and whose designations differ only in the
parenthesised battery of the expansion ("... (Battery F)", "... (Battery G)"). A figure line is SHARED when every member holds a line of the same field with the same citation, date, quote and value.
Nothing is decided here about how the members divide the figure: that is a plausible-procedural split that the layer marks."""
import collections
import json
import re

SUFFIX = re.compile(r'\s*\((?:Battery|Batteries)\b[^)]*\)\s*$')


def _cite(o):
    return (o.get('source_id'), o.get('report_id'), o.get('printed_page'), o.get('offset'))


def entry_groups(lines):
    """unit id -> sorted tuple of the units of its printed entry (only entries of two or more roster units). `lines`: accepted evidence lines (dicts with unit_id, field, designation in value for roster)."""
    by = collections.defaultdict(set)
    for o in lines:
        if o.get('field') != 'roster' or not o.get('unit_id') or not isinstance(o.get('value'), dict) or not o['value'].get('designation'):
            continue
        base = SUFFIX.sub('', str(o['value']['designation']))
        if base == o['value']['designation']:
            continue                                            # a designation with no expansion suffix is a unit of its own
        by[(_cite(o), o.get('quote'), base)].add(o['unit_id'])
    out = {}
    for members in by.values():
        if len(members) > 1:
            t = tuple(sorted(members))
            for u in t:
                out[u] = t
    return out


def entries(lines):
    """The printed entries of two or more roster units, once each: [{units, printed, quote, cite, evidence_ids{unit: roster line id}}], sorted by units. `printed` is the designation without the battery of the expansion."""
    by = collections.defaultdict(dict)
    for o in lines:
        if o.get('field') != 'roster' or not o.get('unit_id') or not isinstance(o.get('value'), dict) or not o['value'].get('designation'):
            continue
        base = SUFFIX.sub('', str(o['value']['designation']))
        if base != o['value']['designation']:
            by[(_cite(o), o.get('quote'), base)][o['unit_id']] = o
    out = []
    for (cite, quote, base), us in by.items():
        if len(us) > 1:
            out.append({'units': sorted(us), 'printed': base, 'quote': quote, 'cite': {k: v for k, v in zip(('source_id', 'report_id', 'printed_page', 'offset'), cite) if v is not None}, 'evidence_ids': {u: us[u]['id'] for u in sorted(us)}})
    return sorted(out, key=lambda e: e['units'])


def _sig(o):
    return (_cite(o), o.get('as_of'), o.get('quote'), json.dumps(o.get('value'), sort_keys=True, ensure_ascii=False))


def shared_lines(lines, field, groups=None):
    """line id -> sorted tuple of the units that hold the identical `field` line of one printed entry. Only lines of units of one entry group, held identically by every member of it."""
    groups = groups if groups is not None else entry_groups(lines)
    by = collections.defaultdict(list)
    for o in lines:
        if o.get('field') == field and o.get('unit_id') in groups:
            by[(groups[o['unit_id']], _sig(o))].append(o)
    out = {}
    for (grp, _), os_ in by.items():
        units = sorted({o['unit_id'] for o in os_})
        if len(units) > 1 and set(units) == set(grp):
            for o in os_:
                out[o['id']] = tuple(units)
    return out


def split(total, k, at):
    """The share of member number `at` (0-based) of k members of a figure of `total`: even, one more to each of the first members while a remainder is left (for two members the rule of the structure plan, `combined_entry_split`)."""
    return total // k + (1 if at < total % k else 0)
