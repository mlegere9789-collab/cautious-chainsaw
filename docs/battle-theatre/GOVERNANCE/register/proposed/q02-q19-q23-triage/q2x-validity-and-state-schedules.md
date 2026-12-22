# q2x-validity-and-state-schedules: Kit items without valid_from / valid_to and state changes without a state_schedule

| Field | Content |
|---|---|
| ID | q2x-validity-and-state-schedules |
| Requirement IDs | R03, R13 |
| Category | evidence missing (validity dates and schedules) |
| Description | 8317 member(s) in 9 gate item(s) of the records 20261204T161746Z-Q02, by cause kit-no-validity, state-change-no-schedule. Items (gate class, members): Q02 data.structures3d (447); Q02 data.vegetation (1101); Q02 data.works3d (2); Q02 kit.kit_specs (628); Q02 layer.kit_items (5894); Q02 layer.objects (18); Q02 structures.state_schedule (88); Q02 structures.structures (130); Q02 structures.works_stages (9). |
| Why literal 100% is not possible or blocked | A kit item needs the dates between which it is valid, a state change of a structure needs a state_schedule; the data carries neither for these members. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q02.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The member shows its validity window or "window not recorded". |
| How it would be closed | Dates and schedules from the sourced window of each item (kit evidence; structures schedule), never from memory. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
