# q2x-register-marking: Non-documented register entries with no product marking

| Field | Content |
|---|---|
| ID | q2x-register-marking |
| Requirement IDs | R03, R17 |
| Category | product marking missing in the register |
| Description | 0 member(s) in 1 gate item(s) of the records 20261204T161801Z-Q23, by cause register-entries-no-marking. Items (gate class, members): Q23 register (0). |
| Why literal 100% is not possible or blocked | Every non-documented register entry must say how the product marks it (Q23.7). |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q23.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The entry itself. |
| How it would be closed | Fill the Product marking field of each entry from its own tier and description. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
