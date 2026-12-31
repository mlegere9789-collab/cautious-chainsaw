#!/usr/bin/env python3
"""Moves the kit evidence line of CS.SCSSBN to the group that holds the unit it is the line of (DEC-RECON-ROSTER-2).

    python3 -I tools/bt/roster_relink_scssbn.py [--check]

The kit record CS.SCSSBN is Haskell's select battalion of sharpshooters of McGowan's brigade (Perrin, OR27-2-R557 p. 663; unit record U-cs-3c-pender-resart-0014). Its one evidence line, army-hq:0151, stood in the group
army-hq, which does not hold McGowan's brigade (group cs-pender does), so linking the record to the roster unit would have left the line in a group that does not hold its unit. This tool writes the SAME line
into kit/evidence/cs-pender.jsonl under the next free id of that group (cs-pender:0215), with the unit id of the roster unit (cs-3c-pender-mcgowan-haskell) and one added sentence in its note naming the move, and removes
army-hq:0151. Quote, offset, value, tier, as_of, anchor and waive_rules are copied byte for byte (json round trip, key order kept). Idempotent: a second run finds the line moved and does nothing. `--check` exits 1 when the
move is still to be made. Nothing is searched, nothing is invented; the evidence is the one line it was.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
OLD_ID, OLD_UNIT, NEW_UNIT, NEW_FILE, OLD_FILE = 'army-hq:0151', 'CS.SCSSBN', 'cs-3c-pender-mcgowan-haskell', 'cs-pender.jsonl', 'army-hq.jsonl'
MOVED = ' Moved from army-hq:0151 to this group (DEC-RECON-ROSTER-2): the kit record CS.SCSSBN is this roster unit, and the group army-hq does not hold McGowan\'s brigade; quote, offset and tier are unchanged.'


def lines(name):
    return [l for l in open(os.path.join(EV, name), encoding='utf-8', newline='').read().split('\n') if l.strip()]


def run(check):
    old = lines(OLD_FILE)
    hit = [i for i, l in enumerate(old) if json.loads(l).get('id') == OLD_ID and json.loads(l).get('unit_id') == OLD_UNIT]
    if not hit:
        print('roster_relink_scssbn: nothing to move (the line is not in %s under %s)' % (OLD_FILE, OLD_UNIT))
        return 0
    if check:
        print('roster_relink_scssbn: %s still stands in %s' % (OLD_ID, OLD_FILE))
        return 1
    row = json.loads(old[hit[0]])
    new = lines(NEW_FILE)
    nid = 'cs-pender:%04d' % (max(int(json.loads(l)['id'].split(':')[1]) for l in new) + 1)
    row2 = dict(row, id=nid, unit_id=NEW_UNIT, note=row['note'] + MOVED)
    new.append(json.dumps(row2, ensure_ascii=False, separators=(',', ':')))
    del old[hit[0]]
    for name, ls in ((OLD_FILE, old), (NEW_FILE, new)):
        open(os.path.join(EV, name), 'w', encoding='utf-8', newline='').write('\n'.join(ls) + '\n')
    print('roster_relink_scssbn: %s -> %s (unit %s)' % (OLD_ID, nid, NEW_UNIT))
    return 0


if __name__ == '__main__':
    sys.exit(run('--check' in sys.argv))
