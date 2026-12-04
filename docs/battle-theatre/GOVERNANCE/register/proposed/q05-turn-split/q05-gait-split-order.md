# q05-gait-split-order: The order and the join point of a march leg followed by a double-quick leg are a reconstruction (Q05.1)

| Field | Content |
|---|---|
| ID | q05-gait-split-order |
| Requirement IDs | R17 |
| Category | evidence missing (no source for the order of gaits within a leg) |
| Description | A leg whose documented arrival time needs a mean speed between quick time (110 x 28 in., 1.3039 m/s) and the double quick (165 x 33 in., 2.30505 m/s) is drawn as two legs of the same route: a march leg at SPEED.march (1.25 m/s) over the first dm metres, then a double_quick leg at SPEED.double_quick (4000 yd in 25 min, 2.4384 m/s, Hardee 114) over the rest, joined at one waypoint at one instant (app/src/history/real.mjs, gate Q05.1: each leg stays inside its documented gait). Departure, arrival, route and total distance are those of the unsplit leg. Nothing in the sources says that a column marched first and ran later, or where it changed gait; the split exists because no single documented gait gives the mean speed. The order (march first) and the join point are ours. |
| Why literal 100% is not possible or blocked | The records give a place and a time, not the gaits between; a mean speed between two documented gaits cannot be shown as one gait without relabelling it (Law 4). |
| Evidence searched | No source search has been made for this entry: the manuals in the library (Hardee 1861, Casey 1862) were not read for a time or an order of gaits. The dated search log of GATE-SPEC 1.4 is owed. The 2.5146 m/s urgent double quick bound is tier inferred in drill-timing.json (step 33 in. is the double-quick step applied to 180 steps a minute). |
| Autonomous substitute applied | The two-leg reconstruction shown in the layer, with the join point at the distance that makes the documented time exact. |
| Strongest evidence-based reconstruction | The two-leg reconstruction shown in the layer, with the join point at the distance that makes the documented time exact. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Both legs carry the event field gait_split (part, order, dm_m, tier plausible-procedural, this register id) and the weakest tier of the leg; report().gait_splits lists every split of a scenario. |
| How it would be closed | Read the drill and march-order sources for a documented practice of pushing a column at the double quick late or early in a march, then set the order and join point from that; or the owner decides the order. |
| Owner decision requested | Whether the order march-then-double-quick (or double-quick-then-march, or an interleaving) stands as the default reconstruction. |
| Status | open (proposed by tools/bt/propose_q05_turn_split.py; not yet in register/); search log owed |
