# q2x-inference-premises-and-procedural-blocks: Inferred and plausible-procedural members without premises, reasoning or procedural block

| Field | Content |
|---|---|
| ID | q2x-inference-premises-and-procedural-blocks |
| Requirement IDs | R03, R17 |
| Category | evidence missing (reasoning not recorded) |
| Description | 64260 member(s) in 42 gate item(s) of the records 20261204T161746Z-Q02, by cause no-premise-claim-ids, no-procedural-block, no-reasoning, no-register-id-for-gap, premise-not-documented-claim, register-id-not-open. Items (gate class, members): Q02 data.artillery_train (15); Q02 data.audio_calls (2); Q02 data.audio_commands (16); Q02 data.audio_woods (2); Q02 data.battery_guns (10); Q02 data.conflict_defaults (992); Q02 data.daypositions (39); Q02 data.engagements (64); Q02 data.fx_fires (8); Q02 data.fx_params (375); Q02 data.fx_weapons (82); Q02 data.gazetteer (78); Q02 data.placement (523); Q02 data.placement_claims (88); Q02 data.sibling_approach (22); Q02 data.site_memorial_years (2); Q02 data.skeleton (2); Q02 data.structures3d (882); Q02 data.vegetation (1044); Q02 data.works3d (4); Q02 env.weather (44); Q02 gov.timeline (216); Q02 kit.artillery_batteries (362); Q02 kit.cavalry_units (214); Q02 kit.kit_specs (888); Q02 kit.weapons (328); Q02 layer.arrivals (907); Q02 layer.events (42930); Q02 layer.kit_items (10399); Q02 layer.objects (6); Q02 layer.provenance.claims (8); Q02 layer.unit.approach (267); Q02 layer.unit.casualties (1128); Q02 layer.unit.guns (2); Q02 layer.unit.strength (1021); Q02 layer.units (795); Q02 ledger.positions (238); Q02 ledger.troopmaps (78); Q02 structures.hospitals (5); Q02 structures.state_schedule (78); Q02 structures.structures (78); Q02 structures.works_stages (18). |
| Why literal 100% is not possible or blocked | An inferred member needs reasoning and premise claim ids that resolve to documented claims; a plausible-procedural member needs generator, seed, distribution, documented context, substitute and an open register id. The classes (structures3d, events, strengths, artillery train, vegetation, audio) carry the tier without the block. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q02.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The tier mark shows plausible-procedural and the entry id. |
| How it would be closed | The block is written from the builder that generates the member (its generator and seed are known to the builder); premise claim ids are taken from the ledger claims the builder used. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
