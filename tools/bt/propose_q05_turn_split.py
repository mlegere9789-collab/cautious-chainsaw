"""Proposes the register entries for two reconstructions of the Q05 movement model that no entry covered:
  q05-gait-split-order  a leg whose documented time needs a speed between quick time and the double quick is a march leg and then a double-quick leg (real.mjs SPEED.march / SPEED.double_quick)
  q05-turn-time         the time a formation takes to turn at a change of heading (stage.mjs: wheel time of the far end, the gate's far-end rule, the 25 s floor, the 600 s ceiling)

    python3 -I tools/bt/propose_q05_turn_split.py

Output: GOVERNANCE/register/proposed/q05-turn-split/*.md, the shape of the other proposals (integrate with register_from_proposed.py). Nothing here is a measured value: every figure named is read from
app/src/stage.mjs, app/src/history/real.mjs or app/data/anim3d/drill-timing.json. No source search has been made for these entries and the entries say so."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'docs', 'battle-theatre', 'GOVERNANCE', 'register', 'proposed', 'q05-turn-split')
NOSEARCH = 'No source search has been made for this entry: the manuals in the library (Hardee 1861, Casey 1862) were not read for a time or an order of gaits. The dated search log of GATE-SPEC 1.4 is owed.'
E = [
 ('q05-gait-split-order', 'The order and the join point of a march leg followed by a double-quick leg are a reconstruction (Q05.1)',
  ['R17', 'evidence missing (no source for the order of gaits within a leg)',
   'A leg whose documented arrival time needs a mean speed between quick time (110 x 28 in., 1.3039 m/s) and the double quick (165 x 33 in., 2.30505 m/s) is drawn as two legs of the same route: a march leg at SPEED.march (1.25 m/s) over the first dm metres, then a double_quick leg at SPEED.double_quick (4000 yd in 25 min, 2.4384 m/s, Hardee 114) over the rest, joined at one waypoint at one instant (app/src/history/real.mjs, gate Q05.1: each leg stays inside its documented gait). Departure, arrival, route and total distance are those of the unsplit leg. Nothing in the sources says that a column marched first and ran later, or where it changed gait; the split exists because no single documented gait gives the mean speed. The order (march first) and the join point are ours.',
   'The records give a place and a time, not the gaits between; a mean speed between two documented gaits cannot be shown as one gait without relabelling it (Law 4).',
   NOSEARCH + ' The 2.5146 m/s urgent double quick bound is tier inferred in drill-timing.json (step 33 in. is the double-quick step applied to 180 steps a minute).',
   'Both legs carry the event field gait_split (part, order, dm_m, tier plausible-procedural, this register id) and the weakest tier of the leg; report().gait_splits lists every split of a scenario.',
   'The two-leg reconstruction shown in the layer, with the join point at the distance that makes the documented time exact.',
   'plausible-procedural',
   'Read the drill and march-order sources for a documented practice of pushing a column at the double quick late or early in a march, then set the order and join point from that; or the owner decides the order.',
   'Whether the order march-then-double-quick (or double-quick-then-march, or an interleaving) stands as the default reconstruction.']),
 ('q05-turn-time', 'The time a formation takes to come round at a change of heading is a reconstruction (Q05.3)',
  ['R17', 'evidence missing (no source for the time of a formation turning on the march)',
   'At each change of heading of a path the block turns as a rigid body about its origin over T = min(7200 s, max(25 s, dA r / 1.303867 m/s, 1.5 dA r / sqrt(2.5146^2 - v^2), the exact corner-speed time of the block)) (app/src/stage.mjs): dA the angle, r the radius of the farthest figure (soldiers, gun pieces, crews), v the speed of the unit on that leg. The second term is the time the wheeling flank needs at the full 28 in. step at 110 a minute (Hardee 382; drill-timing.json wheel_flank_quick, documented step and cadence; the geometry of a block about its centre is ours: tier inferred). The third is the rule of gate Q05.3 (DD-G-Q05-03): the far end moving with the unit never exceeds the urgent double quick (2.5146 m/s, tier inferred) at the peak of the smoothstep turn. The exact corner-speed time (a wide front or a line of guns adds its swing to the unit's own speed) is kinematics, not a source. The 25 s floor and the 7200 s ceiling are tuning values. A turn that the third term, the floor or the ceiling sets is longer than a drill wheel; a unit on a double-quick leg (v about 2.44 m/s) has about 0.6 m/s of room, so its turn takes minutes and its heading lags its direction of travel by that long (default scenario: median 25 s, p90 about 165 s, p99 about 2600 s, longest about 3960 s: about 7 percent of turns exceed ten minutes, wide fronts on sharp bends at double-quick speed).',
   'No source gives how long a regiment or a battery takes to change direction on the march; a column in fact follows its head round a bend, which the rigid-turn model approximates.',
   NOSEARCH,
   'Every turn of the stage carries turnTier: inferred where the wheel time sets it, plausible-procedural otherwise (stage.turnTier of the unit record); positions and arrival times are unaffected.',
   'A rigid turn bounded by the documented wheel step and the gate rule, never longer than the ceiling (two hours; none reaches it in the default scenario).',
   'plausible-procedural',
   'Read Hardee/Casey for a column changing direction (the head wheels or turns and the rest follow over the length of the column) and model the turn as following the path; then replace the rigid turn.',
   'Whether a following-the-head turn replaces the rigid turn once derived, and whether a ceiling other than two hours is wanted.']),
]
os.makedirs(OUT, exist_ok=True)
for pid, title, f in E:
    reqs, cat, desc, why, searched, marking, recon, tier, closed, ownerq = f
    rows = [('ID', pid), ('Requirement IDs', reqs), ('Category', cat), ('Description', desc), ('Why literal 100% is not possible or blocked', why), ('Evidence searched', searched),
            ('Autonomous substitute applied', recon), ('Strongest evidence-based reconstruction', recon), ('Confidence tier', tier), ('Competing values', '-'), ('Product marking', marking),
            ('How it would be closed', closed), ('Owner decision requested', ownerq), ('Status', 'open (proposed by tools/bt/propose_q05_turn_split.py; not yet in register/); search log owed')]
    with open(os.path.join(OUT, pid + '.md'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('# %s: %s\n\n| Field | Content |\n|---|---|\n' % (pid, title) + ''.join('| %s | %s |\n' % r for r in rows))
print('wrote', len(E), 'proposals to', OUT)
