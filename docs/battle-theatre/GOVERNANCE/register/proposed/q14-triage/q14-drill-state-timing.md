# q14-drill-state-timing: Timing of the states of a gun detachment is inferred (plan B.6.14.3)

| Field | Content |
|---|---|
| ID | q14-drill-state-timing |
| Requirement IDs | R13 |
| Category | timing inferred (no documented seconds per state) |
| Description | The plan lists the states of one gun detachment (the kit holds twelve) and calls their timing inferred; the manuals print the sequence of commands and the motion counts for sponging and ramming, not seconds per state. The gate compares the twelve states with a machine list derived from the product's own clip set (app/src/anim3d/gun-drill-states.mjs): seven are stepped through by the crowd driver and five (unlimber, recoil, canister variant, prolonge retire, casualty / melee) are not (gate Q14.7); the canister variant needs a round and a range that no fire plan carries (owner decision). |
| Why literal 100% is not possible or blocked | No manual read prints the duration of each state; Gibbon and the Instruction give only a cycle (two shot or three canister a minute). |
| Evidence searched | No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | The product's clips follow the printed sequence with the cycle from the fire plan (30 to 60 s). |
| Strongest evidence-based reconstruction | The cycle is marked inferred. |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | Card: gun cycle tier inferred. |
| How it would be closed | The crowd driver playing the five missing states (product work); a round and range choice for the fire plan (owner); documented timing only if a report gives it. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |
