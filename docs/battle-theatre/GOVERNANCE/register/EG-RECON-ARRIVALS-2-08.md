# EG-RECON-ARRIVALS-2-08: The 32d Massachusetts and Taft's 1st Connecticut Heavy Artillery: partly on the field, their only sub-units are not: the present part is a leaf of the strength pool (DEC-GROUND-EXTEND-1)

| Field | Content |
|---|---|
| ID | EG-RECON-ARRIVALS-2-08 |
| Requirement IDs | R04, R10, R16 |
| Category | engine missing (built) |
| Description | us-5c-1d-sweitzer-32ma (a regiment, partly on the field: Company C was a reserve guard company) and us-art-reserve-taft-1ctheavy (partly on the field: batteries B and M were at Westminster; which batteries were present is not stated) have children that are all never_on_field. The strength allocator (app/src/history/strength.mjs allocateStrengths) took only units with no children as leaves of a pool, so the present part had no figure, was not drawn and Q01.5 read 'no leaf unit under it has a place and a road' (2 items). |
| Why literal 100% is not possible or blocked | The record prints no figure for the absent sub-units, so no subtraction is possible without inventing one. The 32d Massachusetts has a documented regimental strength in the verified table (242 present for duty before 2 July, 174 after 4 July, OR27-1-R193 p. 613; the regiment, Company C included): it is carried, not subtracted from. The 1st Connecticut Heavy has no verified strength (table field gap), so it draws one procedural pool share. |
| Evidence searched | register/search_logs/EG-RECON-ARRIVALS-2-08.json: history/units.json, kit/verified_oob.json (the 32d Massachusetts row: strength 242 and 174; the 1st Connecticut Heavy: gap), the strength allocator. |
| Autonomous substitute applied | Built: strength.mjs `presentPart` (a unit of leaf level on or partly on the field whose sub-units are all off the field is a leaf of the pool; its absent sub-units stay claimed and not on the field); real.mjs treats it as a leaf (children [] in the layer record, `present_part` carried); kit.mjs gives it a kit; tools/bt/oob_adopt.py `present_part` adopts the table's range for it (history/units.json: the 32d Massachusetts gets the documented 242, drawn at the top of its range). |
| Strongest evidence-based reconstruction | Taft's battalion draws one pool share (103 figures), marked plausible-procedural, the basis naming the present part and the absent sub-units; no gun is drawn for it (which batteries were present is not stated). Sibling shares change from pool/n to pool/(n+1) in the two pools that hold the two units and nowhere else (tests/present-part-strength.test.mjs). |
| Confidence tier | plausible-procedural |
| Competing values | Whether the present part is drawn at the pool share (as now for Taft), at the share less one company, at the full table figure (as now for the 32d Massachusetts) or not at all. |
| Product marking | The card says that part of the unit was on the field and that no strength is printed for the absent sub-units; the strength basis names them. |
| Visual and audio impact | Two units (a regiment and a battalion of heavy artillery acting as batteries) are drawn; Q01.5 6 to 4 items; Q01.3 the 32d Massachusetts PASS (documented 242), Taft BLOCKED-INPUT (no verified strength). |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (reversible: revert the allocator, the layer, kit.mjs and oob_adopt.py changes and restore history/units.json). |
| Agent recommendation | Accept; a regimental strength for the 1st Connecticut Heavy would replace its pool share. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
