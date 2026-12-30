#!/usr/bin/env python3
"""Re-keys the kit evidence lines of the kit records that the roster merge made units of the roster (DEC-RECON-ROSTER-1).

    python3 -I tools/bt/roster_rekey_evidence.py [--check]

A kit record that is the same unit as a roster unit (history/undrawn/kit-links.json: the kit id, the roster id, the evidence of the link) is no longer a unit of its own in the kit plan
(`tools/bt/kit_evidence_plan.py` links it through the crosswalk), so the lines of `kit/evidence/*.jsonl` that name it in `unit_id` or in `unit_ids` must name the roster unit, as the lines of the
other aliased units do (cs-cav-hampton-cobbslegion). Only the unit id token is replaced: no quote, value, tier, offset or note changes, and the text of every other line is kept byte for byte.
Idempotent: a second run finds nothing to replace. `--check` exits 1 when a line still names a linked kit id.
"""
import glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
UND = os.path.join(ROOT, 'docs', 'battle-theatre', 'history', 'undrawn')
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
KEEP_STRAY = {'US.CAV.3WV'}      # see tools/bt/kit_evidence_plan.py KEEP_STRAY


def mapping():
    """{kit id: roster id}: the kit-links of the roster merge and the aliases of the crosswalk (a kit record that the plan holds no longer once the crosswalk links it)."""
    links = json.load(open(os.path.join(UND, 'kit-links.json'), encoding='utf-8'))['links']
    to = {}
    for lk in links:
        to.setdefault(lk['kit'], set()).add(lk['roster'])
    amb = {k: v for k, v in to.items() if len(v) != 1}
    if amb:
        raise SystemExit('a kit id with more than one roster unit cannot be re-keyed line by line: %s' % amb)
    to = {k: next(iter(v)) for k, v in to.items()}
    try:
        cw = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'kit-crosswalk.json'), encoding='utf-8'))['units']
        for hid, v in cw.items():
            if v.get('how') == 'alias' and v.get('kit') and v['kit'] not in to and v['kit'] not in KEEP_STRAY:
                to[v['kit']] = hid
    except (OSError, ValueError, KeyError):
        pass
    return to


def main(argv):
    to = mapping()
    changed, left = 0, 0
    rc = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-recall.json')      # the recall test names the kit ids of its sample lines and of the bodies it cannot name
    if os.path.exists(rc):
        t = open(rc, encoding='utf-8').read()
        t2 = t
        for kid, rid in to.items():
            t2 = t2.replace('"%s"' % kid, '"%s"' % rid)
        if t2 != t:
            json.loads(t2)
            changed += 1
            if '--check' not in argv:
                with open(rc, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(t2)
    for fn in sorted(glob.glob(os.path.join(EV, '*.jsonl'))):
        out, dirty = [], False
        for line in open(fn, encoding='utf-8'):
            new = line
            for kid, rid in to.items():
                tok = '"%s"' % kid
                if tok in new:
                    new = new.replace(tok, '"%s"' % rid)
            if new != line:
                json.loads(new)
                dirty = True
                changed += 1
            out.append(new)
            left += sum(1 for kid in to if '"%s"' % kid in new)
        if dirty and '--check' not in argv:
            with open(fn, 'w', encoding='utf-8', newline='\n') as f:
                f.writelines(out)
    if '--check' in argv:
        if changed:
            sys.stderr.write('roster_rekey_evidence --check: %d lines still name a linked kit id\n' % changed)
            return 1
        print('roster_rekey_evidence --check: no line names a linked kit id')
        return 0
    print('roster_rekey_evidence: %d lines re-keyed (%d kit ids, %d lines still name one: %d)' % (changed, len(to), left, left))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
