# q2x-independence-and-second-source: Two or more sources with no recorded independence, and no named second source or flag

| Field | Content |
|---|---|
| ID | q2x-independence-and-second-source |
| Requirement IDs | R03 |
| Category | evidence missing (independence not recorded) |
| Description | 69353 member(s) in 48 gate item(s) of the records 20261204T161757Z-Q19, by cause independence-not-recorded, no-second-source-register-entry, no-tier-no-flag, not-independent-no-flag. Items (gate class, members): Q19 data.artillery_train (10); Q19 data.audio_calls (1); Q19 data.audio_commands (68); Q19 data.audio_sources (42); Q19 data.audio_woods (1); Q19 data.battery_guns (155); Q19 data.casualty_sources (4); Q19 data.conflict_defaults (1268); Q19 data.daypositions (929); Q19 data.engagements (32); Q19 data.fx_fires (13); Q19 data.fx_params (229); Q19 data.fx_weapons (67); Q19 data.gazetteer (78); Q19 data.placement (343); Q19 data.placement_claims (435); Q19 data.sibling_approach (11); Q19 data.site_bookmarks (1056); Q19 data.site_memorial_years (149); Q19 data.site_memorials (1042); Q19 data.site_tour_stops (32); Q19 data.skeleton (1); Q19 data.structures3d (450); Q19 data.vegetation (1654); Q19 data.works3d (2); Q19 env.ephemeris (2); Q19 env.weather (79); Q19 gov.timeline (1588); Q19 kit.artillery_batteries (605); Q19 kit.cavalry_units (288); Q19 kit.kit_specs (755); Q19 kit.weapons (261); Q19 layer.arrivals (1435); Q19 layer.events (40630); Q19 layer.kit_items (6168); Q19 layer.objects (30); Q19 layer.provenance.claims (148); Q19 layer.unit.casualties (782); Q19 layer.unit.guns (186); Q19 layer.unit.strength (848); Q19 layer.units (726); Q19 ledger.positions (5869); Q19 ledger.troopmaps (484); Q19 structures.hospitals (32); Q19 structures.state_schedule (137); Q19 structures.structures (217); Q19 structures.works_stages (9); Q19 terrain.ground (2). |
| Why literal 100% is not possible or blocked | Q19 asks every visible datum for two independent sources or a flag with an open register entry naming where the second source would come from. The Source Manifest records no independence relation (independent_of / derived_from) for any of its entries, so independence is "not recorded", never assumed. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. The gate records list the members: gate_results/Q19.json and their sidecars (run ids above). |
| Autonomous substitute applied | The members stay in their tier with the gate item open; nothing was filled in. |
| Strongest evidence-based reconstruction | None beyond what each class's own builder records; see the gate records. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The single-source flag is shown on the card with this id. |
| How it would be closed | Independence is recorded per source from the sources' own records (what each one copies from); a datum that has one source keeps the single-source flag and an entry naming the second source to look for. |
| Owner decision requested | None. |
| Status | open (proposed by tools/bt/propose_q2x_gaps.py; not yet in register/); search log owed |
