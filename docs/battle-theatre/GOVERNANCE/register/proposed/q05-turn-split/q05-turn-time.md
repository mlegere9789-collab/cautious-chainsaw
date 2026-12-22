# q05-turn-time: The time a formation takes to come round at a change of heading is a reconstruction (Q05.3)

| Field | Content |
|---|---|
| ID | q05-turn-time |
| Requirement IDs | R17 |
| Category | evidence missing (no source for the time of a formation turning on the march) |
| Description | At each change of heading of a path the block turns as a rigid body about its origin over T = min(7200 s, max(25 s, dA r / 1.303867 m/s, 1.5 dA r / sqrt(2.5146^2 - v^2), the exact corner-speed time of the block)) (app/src/stage.mjs): dA the angle, r the radius of the farthest figure (soldiers, gun pieces, crews), v the speed of the unit on that leg. The second term is the time the wheeling flank needs at the full 28 in. step at 110 a minute (Hardee 382; drill-timing.json wheel_flank_quick, documented step and cadence; the geometry of a block about its centre is ours: tier inferred). The third is the rule of gate Q05.3 (DD-G-Q05-03): the far end moving with the unit never exceeds the urgent double quick (2.5146 m/s, tier inferred) at the peak of the smoothstep turn. The exact corner-speed time (a wide front or a line of guns adds its swing to the unit own speed) is kinematics, not a source. The 25 s floor and the 7200 s ceiling are tuning values. A turn that the third term, the floor or the ceiling sets is longer than a drill wheel; a unit on a double-quick leg (v about 2.44 m/s) has about 0.6 m/s of room, so its turn takes minutes and its heading lags its direction of travel by that long (default scenario: median 25 s, p90 about 165 s, p99 about 2600 s, longest about 3960 s: about 7 percent of turns exceed ten minutes, wide fronts on sharp bends at double-quick speed). |
| Why literal 100% is not possible or blocked | No source gives how long a regiment or a battery takes to change direction on the march; a column in fact follows its head round a bend, which the rigid-turn model approximates. |
| Evidence searched | No source search has been made for this entry: the manuals in the library (Hardee 1861, Casey 1862) were not read for a time or an order of gaits. The dated search log of GATE-SPEC 1.4 is owed. |
| Autonomous substitute applied | A rigid turn bounded by the documented wheel step and the gate rule, never longer than the ceiling (two hours; none reaches it in the default scenario). |
| Strongest evidence-based reconstruction | A rigid turn bounded by the documented wheel step and the gate rule, never longer than the ceiling (two hours; none reaches it in the default scenario). |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Every turn of the stage carries turnTier: inferred where the wheel time sets it, plausible-procedural otherwise (stage.turnTier of the unit record); positions and arrival times are unaffected. |
| How it would be closed | Read Hardee/Casey for a column changing direction (the head wheels or turns and the rest follow over the length of the column) and model the turn as following the path; then replace the rigid turn. |
| Owner decision requested | Whether a following-the-head turn replaces the rigid turn once derived, and whether a ceiling other than two hours is wanted. |
| Status | open (proposed by tools/bt/propose_q05_turn_split.py; not yet in register/); search log owed |
