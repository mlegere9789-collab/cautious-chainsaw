# q14-drill-state-timing: Timing of the states of a gun detachment is inferred (plan B.6.14.3)

| Field | Content |
|---|---|
| ID | q14-drill-state-timing |
| Requirement IDs | R13 |
| Category | timing inferred (no documented seconds per state) |
| Description | The plan lists the states of one gun detachment (the kit holds twelve) and calls their timing inferred; the manuals print the sequence of commands and the motion counts for sponging and ramming, not seconds per state. The gate compares the twelve states with a machine list derived from the product's own clip set AND with what the pieces of the real scenario play (app/src/anim3d/gun-drill-states.mjs, app/src/crowd/gun-play.mjs): the 14 guns of XII Corps that serve on 3 July play states 1 to 10 (unlimber, the cycle steps, the recoil, the canister slice chosen by the range to the nearest enemy unit, inferred); the product can also play state 11 (prolonge retire) and state 12 (casualty, melee) but no piece of the real layer retires, is overrun or loses a man (the layer holds no such event; the plan documents Bigelow at Trostle's and the fight with the 21st Mississippi), so both stay FAIL (gate Q14.7). The double canister band is a source conflict: the manual prints 150 to 160 yd as an emergency use, the plan about 100 (the product uses the manual's figure until the owner decides). |
| Why literal 100% is not possible or blocked | No manual read prints the duration of each state; Gibbon and the Instruction give only a cycle (two shot or three canister a minute). |
| Evidence searched | No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | The product's clips follow the printed sequence with the cycle from the fire plan (30 to 60 s). |
| Strongest evidence-based reconstruction | The cycle is marked inferred. |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | Card: gun cycle tier inferred. |
| How it would be closed | Dated retreat and loss events for a detachment from the sources (Bigelow at Trostle's, the 21st Mississippi), so that a real piece plays states 11 and 12; the owner's default view of the double canister band (150 or about 100 yd); documented timing only if a report gives it. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |
