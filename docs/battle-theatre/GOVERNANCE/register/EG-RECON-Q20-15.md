# EG-RECON-Q20-15: Three headquarters escort companies stay out of the roster: the 1st New Jersey Co L, the 1st Pennsylvania Co H (Sixth Corps) and the Pennsylvania cavalry regiment of Col. R. Butler Price (Provost Marshal General)

| Field | Content |
|---|---|
| ID | EG-RECON-Q20-15 |
| Requirement IDs | R01, R04 |
| Category | evidence missing (place on the ground) |
| Description | The three units are confirmed by unit records of the organization table (kit-links.json `added_deferred`). Each has a road of approach and no place on the loaded ground, so the layer would show it only where its road leaves the ground; the rule of DEC-GROUND-EXTEND-1 is that no unit stands at the edge of the ground. |
| Why literal 100% is not possible or blocked | No held text prints a place for a Sixth Corps or provost escort on the ground; the 4th New Jersey is held for the same reason (EG-RECON-ROSTER-4). |
| Evidence searched | history/arrivals.json, app/data/sibling-approach.json, app/data/placement.json; the unit records; no new text read. |
| Autonomous substitute applied | None: the units are not merged, each with its reason in kit-links.json `added_deferred` (tools/bt/write_roster_out.py EDGE_COMPANIES). They are NOT dropped: they are listed here and in the register of the roster. [DEC-RECON-Q20-3] 2026-12-31 the three companies are merged into the roster and drawn as of DEC-RECON-Q20-3: place, stop and road in EG-RECON-Q20-18, a marked card each in EG-RECON-Q20-20 to -22. |
| Strongest evidence-based reconstruction | Merge them when a report gives their place; their cards are built then (the kit_src_cavalry table names their commanders as the table prints them: Capt Craft for both Sixth Corps companies, Col Price). [DEC-RECON-Q20-2] 2026-12-31 a place and a road are read for the three companies and staged (EG-RECON-Q20-18, DEC-RECON-Q20-2); the merge waits for a lane that may run the kit_verified build. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Listed in kit-links.json and here; not drawn. |
| Visual and audio impact | Three units of the Official Records table are missing from the roster (visible gap). |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (work continues); the owner may veto a reconstruction or supply a text that replaces it |
| Agent recommendation | Read a place for each headquarters escort in the arrivals lane, then merge. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
