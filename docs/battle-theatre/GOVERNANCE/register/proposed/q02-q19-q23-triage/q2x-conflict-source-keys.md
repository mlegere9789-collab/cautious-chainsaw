# q2x-conflict-source-keys: Conflict values without source keys, and conflicts C-046 and C-047 with fewer than two selectable values

| Field | Content |
|---|---|
| ID | q2x-conflict-source-keys |
| Requirement IDs | R03, R22 |
| Category | source conflict (record incomplete) |
| Description | 144 member(s) in 3 gate item(s) of the records 20261204T161746Z-Q02, 20261204T163456Z-Q19, by cause conflict-defaults-incomplete, conflict-support-not-computable, conflict-value-no-source-key. Items (gate class, members): Q02 conflicts (22); Q19 defaults-recorded (2); Q19 value-support (120). |
| Why literal 100% is not possible or blocked | The values of 44 conflicts name no source key (times such as 05:30, noon), so the support of each value cannot be computed, and C-046/C-047 have fewer than two selectable values. The default view of every conflict stays PENDING OWNER. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q02.json, Q19.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Each selectable value shows its sources; the conflict shows "default pending owner". |
| How it would be closed | Source keys from conflicts_structured.json's own dossiers; the two missing values from the conflict records of C-046 and C-047. |
| Owner decision requested | The default view of each conflict (PENDING OWNER; unchanged). |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
