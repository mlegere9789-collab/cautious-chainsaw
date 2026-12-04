# q2x-open-gaps-without-register-entry: Open gaps carried by data or units with no register entry of their own

| Field | Content |
|---|---|
| ID | q2x-open-gaps-without-register-entry |
| Requirement IDs | R03, R17 |
| Category | open gap (data member marked open gap) |
| Description | 542 member(s) in 27 gate item(s) of the records 20261204T161746Z-Q02, 20261204T161801Z-Q23, by cause open-gap-no-register-entry, open-gaps-no-usable-register-entry. Items (gate class, members): Q02 data.conflict_defaults (99); Q02 data.structures3d (3); Q02 env.weather (3); Q02 gov.timeline (57); Q02 kit.cavalry_units (1); Q02 kit.kit_specs (86); Q02 kit.weapons (17); Q02 layer.kit_items (165); Q02 layer.unit.guns (32); Q02 layer.unit.strength (10); Q02 ledger.positions (63); Q02 structures.hospitals (2); Q02 structures.structures (4); Q23 data.conflict_defaults (0); Q23 data.structures3d (0); Q23 data.vegetation (0); Q23 env.weather (0); Q23 gov.timeline (0); Q23 kit.cavalry_units (0); Q23 kit.kit_specs (0); Q23 kit.weapons (0); Q23 layer.kit_items (0); Q23 layer.unit.guns (0); Q23 layer.unit.strength (0); Q23 ledger.positions (0); Q23 structures.hospitals (0); Q23 structures.structures (0). |
| Why literal 100% is not possible or blocked | A member is marked `open gap` (nothing known is drawn or stated) but no register entry names it, so the visible marker and the register do not match (Law cl.7: a concealed gap is a violation). |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q02.json, Q23.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The gap marker of the member shows the entry id. |
| How it would be closed | One register entry per gap or per family of identical gaps, written from the unit or datum record (what the record lacks, what was searched), then linked from the member (`register` field) by its builder. |
| Owner decision requested | None (the gap is owed as an entry, not a decision). |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
