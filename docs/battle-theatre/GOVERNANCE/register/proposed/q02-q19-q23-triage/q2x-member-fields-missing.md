# q2x-member-fields-missing: Provenance fields missing on members of visible data classes (source id, reasoning, procedural block, tier)

| Field | Content |
|---|---|
| ID | q2x-member-fields-missing |
| Requirement IDs | R03, R18 |
| Category | evidence missing (field not recorded) |
| Description | 4339 member(s) in 28 gate item(s) of the records 20261204T161746Z-Q02, by cause documented-no-source-id, inferred-no-source-or-reasoning, no-tier, procedural-no-block. Items (gate class, members): Q02 data.artillery_train (3); Q02 data.audio_calls (1); Q02 data.conflict_defaults (394); Q02 data.engagements (32); Q02 data.fx_fires (2); Q02 data.fx_params (164); Q02 data.fx_weapons (51); Q02 data.placement (102); Q02 data.placement_claims (247); Q02 data.sibling_approach (8); Q02 data.skeleton (1); Q02 data.structures3d (3); Q02 data.vegetation (466); Q02 data.works3d (2); Q02 env.weather (47); Q02 gov.register (707); Q02 kit.artillery_batteries (266); Q02 kit.cavalry_units (88); Q02 kit.kit_specs (165); Q02 kit.weapons (39); Q02 layer.kit_items (1411); Q02 layer.unit.approach (92); Q02 layer.unit.strength (10); Q02 structures.hospitals (4); Q02 structures.state_schedule (1); Q02 structures.structures (23); Q02 structures.works_stages (9); Q02 terrain.ground (1). |
| Why literal 100% is not possible or blocked | The member states a tier but not what the tier needs (a source id for documented, a source or reasoning for inferred, the procedural block for plausible-procedural), or states none. The repository holds the data but not the record that would fill the field; nothing is filled from memory. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q02.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The tier mark of the member shows this id on its card. |
| How it would be closed | Per class: read the member's own record (builder inputs, ledgers) for the source or reasoning; where none exists, lower nothing silently: the member stays marked by this entry until a source, reasoning or block is written, or the owner decides the tier. |
| Owner decision requested | Whether a member that cannot be sourced is kept at its tier or lowered (Law cl.6). |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
