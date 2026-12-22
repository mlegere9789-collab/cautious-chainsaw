# q2x-source-manifest-entries: Source ids with no Source Manifest entry, and manifest entries without date, rights or reliability tier

| Field | Content |
|---|---|
| ID | q2x-source-manifest-entries |
| Requirement IDs | R03 |
| Category | evidence missing (manifest records) |
| Description | 4608 member(s) in 27 gate item(s) of the records 20261204T161746Z-Q02, by cause manifest-fields-missing, source-ids-unresolved, source-unresolved. Items (gate class, members): Q02 data.artillery_train (0); Q02 data.audio_commands (51); Q02 data.audio_sources (42); Q02 data.audio_woods (0); Q02 data.conflict_defaults (159); Q02 data.fx_fires (3); Q02 data.fx_params (43); Q02 data.sibling_approach (0); Q02 data.site_memorials (0); Q02 data.structures3d (34); Q02 data.vegetation (596); Q02 env.weather (0); Q02 gov.timeline (173); Q02 kit.artillery_batteries (1); Q02 kit.cavalry_units (9); Q02 kit.weapons (2); Q02 layer.objects (35); Q02 layer.provenance.claims (3); Q02 layer.unit.approach (0); Q02 ledger.positions (92); Q02 manifest-kit (126); Q02 manifest-layer (120); Q02 manifest-or27 (2830); Q02 structures.hospitals (8); Q02 structures.state_schedule (118); Q02 structures.structures (163); Q02 terrain.ground (0). |
| Why literal 100% is not possible or blocked | A source id used by a datum resolves in no Source Manifest (free-text citations, URLs, report names, short keys), and the manifest entries that exist lack date_written, rights or reliability_tier. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q02.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The source panel shows "manifest entry owed" for such ids. |
| How it would be closed | Each id is given an entry made from the source's own record (date written, rights, tier read from the work, never assigned from memory); ids that the acquisition ledgers hold already resolve. |
| Owner decision requested | The reliability tier scale for sources (who assigns it). |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
