# q14-drill-state-timing: Timing of the states of a gun detachment is inferred (plan B.6.14.3)

| Field | Content |
|---|---|
| ID | q14-drill-state-timing |
| Requirement IDs | R13 |
| Category | timing inferred (no documented seconds per state) |
| Description | The plan lists the states of one gun detachment (the kit holds twelve) and calls their timing inferred; the manuals print the sequence of commands and the motion counts for sponging and ramming, not seconds per state. The gate item that compares the product's detachment states with the kit's is NOT-RUN: the runner has no machine list of the product's states (gate Q14.7). |
| Why literal 100% is not possible or blocked | No manual read prints the duration of each state; Gibbon and the Instruction give only a cycle (two shot or three canister a minute). |
| Evidence searched | No source search has been made for this entry by the proposing tool: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed. The gate record states what the checker found in the repository, not what a source says. |
| Autonomous substitute applied | The product's clips follow the printed sequence with the cycle from the fire plan (30 to 60 s). |
| Strongest evidence-based reconstruction | The cycle is marked inferred. |
| Confidence tier | inferred |
| Competing values | - |
| Product marking | Card: gun cycle tier inferred. |
| How it would be closed | A machine list of the product's states (from clips-artillery.mjs) and the comparison in the runner; documented timing only if a report gives it. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q14_gaps.py; not yet in register/); search log: see Evidence searched |
