#!/usr/bin/env python3
"""Register entry EG-UI-0003 of DEC-UI-LEAVE-1 (idempotent): the end of presence of the 620 units with no documented departure (OG-UI-1 of final-passes/ui-defects-2027-01-02.md).

    python3 -I tools/bt/register_ui_leave.py            writes register/EG-UI-0003.md, its search log and its row of register_index.json
    python3 -I tools/bt/register_ui_leave.py --check    exit 1 when a file or a row is not what this tool writes now
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG, SL = os.path.join(G, 'register'), os.path.join(G, 'register', 'search_logs')
DATE = '2027-01-02'
sys.path.insert(0, os.path.dirname(__file__))
from register_recon_roster import md, S  # noqa: E402

E = dict(
    id='EG-UI-0003', title='End of presence of the units with no documented departure: drawn to the end of the July chapter (15 July 00:00), a reconstructed end (OG-UI-1)',
    rids=['R01', 'R04'], cat='evidence missing (departure of a unit from the field)',
    desc='The layer places 625 units; the record gives a documented leave for 5 of them (the last on 5 July 17:49). For the other 620 the history layer printed an open end (the unit on the field with no end), while the stage ended them at the end of the campaign chapter (15 July 00:00) so that none is drawn in the epilogue chapter of 18 and 19 November 1863. The two disagreed (Q01.6: 626 items). The layer now prints the end the product draws as a leave event marked reconstructed.',
    why='No held report or ledger cell that was read states a time at which each of these units left the field; the arrival ledger\'s left-or-moved cells describe many withdrawals in words only, and reading each departure from a non-lead source is the open work of OG-UI-1. The record does put the armies away from Gettysburg by the epilogue dates, so an open end would be wrong.',
    searched='No new search: the measured facts are those of final-passes/ui-defects-2027-01-02.md (finding 4, OG-UI-1): 625 placed units, 5 with a documented leave, 620 without. Nothing in the layer (placement.departures) names a departure for them.',
    subst='The leave event of each of the 620 units is printed at the end of the campaign chapter (clock BATTLE.to, 15 July 00:00), with reconstructed=true, tier plausible-procedural, the basis text "Departure not documented; drawn to the end of the July chapter" and this entry. The unit card shows the same words in its "Leaves the field" row. DEC-UI-LEAVE-2: so that the unit does not vanish where it stands, the layer also prints a march off the field for it (path and march activity, tier plausible-procedural, source the road geometry only): from where it last stood, along its road of approach to where that road leaves the loaded ground (the way in reversed where the mapped road ends inside the ground), at the march rate, timed to end at that minute. The hour the march starts is the reconstruction\'s. Until then the unit stands at its last placed position.',
    recon='The end of the chapter is the last minute the record covers; a unit the record does not move off stays where it last stood until the march off that ends at that minute (its start, up to about 2.5 hours before, is the reconstruction\'s), and not beyond. This is a convention, not a finding that the unit stayed: the true departures are between 5 July and the end of the chapter and are not stated here.',
    tier='plausible-procedural', competing='Any earlier departure a non-lead source prints for a unit replaces this end for that unit (open gap OG-UI-1); none is guessed.',
    marking='Every affected unit card says "Leaves the field", names the end as RECONSTRUCTED (plausible-procedural) and links this entry; the leave event carries reconstructed, basis and register, and the march off before it is a path of tier plausible-procedural.',
    impact='Q01.6: 626 items fail (the stage window ended before the layer\'s open end) and pass after; the stage and the epilogue chapter are unchanged (the stage draws no July army unit on 18 and 19 November; the November escort and wounded soldiers are the epilogue scene\'s own marked reconstruction).',
    owner_q='none (work continues); the owner may supply a departure text for any unit or choose another convention (DEC-UI-LEAVE-1 is reversible)',
    rec='Read each unit\'s departure from a non-lead source (the ledger\'s left-or-moved cells, the reports) and print it as a documented or inferred leave; this entry then narrows to the units still without one.', status='open')
LOG = [S('docs/battle-theatre/GOVERNANCE/final-passes/ui-defects-2027-01-02.md', 'finding 4 and OG-UI-1', 'found', 'Measured: 625 placed units, 5 documented leaves, 620 without; no departure is stated for them in the layer.', date=DATE)]


def build():
    idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
    files = {os.path.join(REG, E['id'] + '.md'): md(E), os.path.join(SL, E['id'] + '.json'): json.dumps(LOG, indent=1, ensure_ascii=False) + '\n'}
    row = {k: E[k] for k in ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')}
    row['source_file'] = 'tools/bt/register_ui_leave.py'
    at = next((i for i, x in enumerate(idx) if x.get('id') == E['id']), None)
    idx = idx + [row] if at is None else idx[:at] + [row] + idx[at + 1:]
    files[os.path.join(G, 'register_index.json')] = json.dumps(idx, indent=1, ensure_ascii=False)
    return files


def main(argv):
    files = build()
    stale = [p for p, t in files.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != t]
    if '--check' in argv:
        print('%d file(s) stale' % len(stale))
        return 1 if stale else 0
    for p in stale:
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(files[p])
    print('register_ui_leave: %d file(s) written' % len(stale))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
