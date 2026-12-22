# q2x-extracts-and-spans: Documented members and ledger claims with no usable extract or span in the stored text

| Field | Content |
|---|---|
| ID | q2x-extracts-and-spans |
| Requirement IDs | R03 |
| Category | evidence missing (extract, span or page) |
| Description | 4446 member(s) in 33 gate item(s) of the records 20261204T161746Z-Q02, 20261204T163456Z-Q19, by cause claim-no-span, extract-missing, extract-not-found, extract-too-long, extract-wrong-page, ledger-claims-no-refindable-span, number-not-in-span. Items (gate class, members): Q02 data.audio_commands (30); Q02 data.battery_guns (74); Q02 data.conflict_defaults (331); Q02 data.fx_fires (4); Q02 data.fx_params (18); Q02 data.fx_weapons (12); Q02 data.placement_claims (1); Q02 data.site_memorial_years (3); Q02 data.structures3d (3); Q02 data.vegetation (444); Q02 env.weather (26); Q02 gov.timeline (306); Q02 kit.artillery_batteries (211); Q02 kit.cavalry_units (88); Q02 kit.kit_specs (90); Q02 kit.weapons (33); Q02 layer.arrivals (30); Q02 layer.kit_items (14); Q02 layer.objects (12); Q02 layer.unit.guns (51); Q02 layer.unit.strength (119); Q02 layer.units (1); Q02 ledger.positions (1200); Q02 ledger.troopmaps (194); Q02 structures.hospitals (13); Q02 structures.state_schedule (48); Q02 structures.structures (64); Q19 claims-have-spans (0); Q19 data.placement_claims (256); Q19 data.vegetation (512); Q19 gov.timeline (182); Q19 ledger.positions (76); Q19 section-p-ledger-spans (0). |
| Why literal 100% is not possible or blocked | A documented member needs an extract of at most 14 words found again in the stored text at the cited report and page, and a ledger claim needs a span (a quote with a report or source). Where the extract is absent, too long, not on the cited page or lacks a number of the claim, the tier `documented` is not shown by the record. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q02.json, Q19.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Members without an extract show tier inferred until the extract exists. |
| How it would be closed | Read the stored text at the cited place, write the extract and page from it (the Official Records index gives the printed page); a number is never changed from memory; where the text is not on this machine the item stays NOT-RUN. |
| Owner decision requested | Whether members whose extract cannot be found are lowered to inferred (Law cl.6). |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
