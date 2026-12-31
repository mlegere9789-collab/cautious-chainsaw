#!/usr/bin/env python3
"""Attaches the kit evidence lines that were written for a unit the plan did not hold (`unit_id` null with `unit_name` and `parent_unit_id`) to the roster unit that the roster merge made of it (DEC-RECON-ROSTER-3).

    python3 -I tools/bt/roster_attach_pending.py            re-key the lines (idempotent)
    python3 -I tools/bt/roster_attach_pending.py --check    exit 1 when a listed line still has no unit_id, or names another unit than the table below

The kit pass read the guns, casualties, roster entry and commander of units that the roster lacked (Sumter Battalion Companies A, B and C, Poague's four batteries, Jackson's battery, the 4th New Jersey,
the 8th New York company, Companies D and E of the 12th New York, the 10th Maine's four companies, the section of Battery H of the 3d Pennsylvania Heavy Artillery) and kept the lines with `unit_id` null. Once
the roster holds the unit the lines are its own. Only the `unit_id` token changes: no quote, value, tier, offset, note or other member is touched (the same rule as `roster_rekey_evidence.py`).

Nothing is guessed: ATTACH below names, for each roster unit, the group file, the `parent_unit_id` and the printed `unit_name` of the lines and the reason they are the same unit (the same printed
designation under the same parent). A line is attached only when the group, the parent and the name all agree exactly; a name that matches no line, or a line that matches two units, stops the run (exit 1).
The 13 cavalry companies of the headquarters escorts and guards stay as they are (the lines of those units are the cavalry lane's: Q20)."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')

# roster id -> (group file, parent_unit_id of the lines, [unit_name of the lines], reason)
_SAME = 'the printed designation of the unit record of the group file and of the evidence lines is the same, under the same parent'
ATTACH = {
    'cs-3c-anderson-cutts-coa': ('cs-art-3c', 'cs-3c-anderson-cutts', ['Company A (Ross), Sumter Battalion'], _SAME),
    'cs-3c-anderson-cutts-cob': ('cs-art-3c', 'cs-3c-anderson-cutts', ['Company B (Patterson), Sumter Battalion'], _SAME),
    'cs-3c-anderson-cutts-coc': ('cs-art-3c', 'cs-3c-anderson-cutts', ['Company C (Wingfield), Sumter Battalion'], _SAME),
    'cs-3c-pender-poague-albemarle': ('cs-art-3c', 'cs-3c-pender-poague', ['Albemarle (Virginia) Artillery (Wyatt)'], _SAME),
    'cs-3c-pender-poague-charlottenc': ('cs-art-3c', 'cs-3c-pender-poague', ['Charlotte (North Carolina) Artillery (Graham)'], _SAME),
    'cs-3c-pender-poague-madisonms': ('cs-art-3c', 'cs-3c-pender-poague', ['Madison (Mississippi) Light Artillery (Ward)'], _SAME),
    'cs-3c-pender-poague-brooke': ('cs-art-3c', 'cs-3c-pender-poague', ['Virginia Battery (Brooke)'], _SAME),
    'cs-cav-jenkins-jacksonbattery': ('cs-cav', 'cs-cav-jenkins', ["Jackson's (Virginia) Battery"], _SAME),
    'us-6c-1d-provost-4nj': ('us-6c', 'us-6c-1d', ['4th New Jersey Infantry (three companies)'], _SAME),
    'us-11c-hq-8ny-co': ('us-11c', 'us-11c', ['8th New York Infantry, one company'], _SAME),
    'us-5c-hq-12ny-d-e': ('us-5c', 'us-5c', ['12th New York Infantry, Companies D and E'], _SAME),
    'us-12c-provost-10me': ('us-12c', 'us-12c', ['10th Maine Infantry (four companies), Provost Guard'], _SAME),
    'us-cav-2d-mcintosh-3paheavy-h': ('us-cav', 'us-cav-2d-mcintosh', ['3d Pennsylvania Heavy Artillery, section of Battery H'], _SAME),
}


# a line that the rule FP7P_ORGROW_MAN_ONLY of kit_evidence_rules.py refuses once it names a unit (the row of the organization table holds only the names of men: the unit is named by the heading above it)
# gets that heading as an anchor (the text and its offset in the held text; the checker re-finds both). Added only where the line has no anchor of that text already.
ANCHOR_ADD = {
    'cs-art-3c:0100': {'text': 'Artillery. Maj.', 'offset': 1105312},
}


def load(group):
    p = os.path.join(EV, group + '.jsonl')
    return p, open(p, encoding='utf-8').read().split('\n')


def run(write=True, ev_dir=None):
    """returns (changed line ids, problems)"""
    global EV
    if ev_dir:
        EV = ev_dir
    changed, problems = [], []
    by_group = {}
    for rid, (group, parent, names, _why) in sorted(ATTACH.items()):
        by_group.setdefault(group, []).append((rid, parent, set(names)))
    for group, wanted in sorted(by_group.items()):
        path, lines = load(group)
        used = {rid: 0 for rid, _p, _n in wanted}
        for i, ln in enumerate(lines):
            if not ln.strip():
                continue
            o = json.loads(ln)
            if o.get('type') != 'evidence':
                continue
            hits = [rid for rid, parent, names in wanted if o.get('parent_unit_id') == parent and o.get('unit_name') in names]
            if not hits:
                continue
            if len(hits) > 1:
                problems.append('%s %s matches %d roster units: %s' % (group, o['id'], len(hits), hits))
                continue
            rid = hits[0]
            used[rid] += 1
            if o['id'] in ANCHOR_ADD and not any(a.get('text') == ANCHOR_ADD[o['id']]['text'] for a in (o.get('anchor') or [])):
                o2 = json.loads(ln, object_pairs_hook=__import__('collections').OrderedDict)
                o2['anchor'] = list(o2.get('anchor') or []) + [ANCHOR_ADD[o['id']]]
                if o2.get('unit_id') is None:
                    o2['unit_id'] = rid
                lines[i] = json.dumps(o2, ensure_ascii=False) if ': ' in ln else json.dumps(o2, ensure_ascii=False, separators=(',', ':'))
                changed.append(o['id'])
                continue
            if o.get('unit_id') == rid:
                continue
            if o.get('unit_id') is not None:
                problems.append('%s %s is attached to %s already, not to %s' % (group, o['id'], o['unit_id'], rid))
                continue
            old = '"unit_id": null' if '"unit_id": null' in ln else '"unit_id":null'
            if old not in ln:
                problems.append('%s %s: no unit_id token to replace' % (group, o['id']))
                continue
            lines[i] = ln.replace(old, old.split(':')[0] + (': ' if ': ' in old else ':') + json.dumps(rid), 1)
            changed.append(o['id'])
        for rid, n in used.items():
            if n == 0:
                problems.append('%s: no evidence line of group %s names the unit printed %s under %s' % (rid, group, ATTACH[rid][2], ATTACH[rid][1]))
        if write and any(c.startswith(group + ':') for c in changed):
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write('\n'.join(lines))
    return changed, problems


def main(argv):
    changed, problems = run(write='--check' not in argv)
    for p in problems:
        print('PROBLEM', p)
    if '--check' in argv:
        print('%d line(s) still unattached' % len(changed))
        return 1 if (changed or problems) else 0
    print('roster_attach_pending: %d line(s) attached to %d roster units' % (len(changed), len(ATTACH)))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
