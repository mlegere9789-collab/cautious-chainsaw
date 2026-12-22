# EG-GUN-06: "At daylight" has no clock: the convention is the civil dawn of the ephemeris

| Field | Content |
|---|---|
| ID | EG-GUN-06 |
| Requirement IDs | R13, R03 |
| Category | precision (convention for a word with no printed hour) |
| Description | Reports of the 3 July morning place fires "at daylight" (Rigby R332 p. 899; Tyler R315; Williams R272 p. 775) without an hour. The record places such a start at the civil dawn of that date from the ephemeris of the app (environment/ephemeris_1863.json: 04:03 on 3 July) through the layer helper civilDawn, which the arrival ledger already reads for "dawn" (history/arrivals.mjs); the end is that start plus the duration the same report prints (Rigby "about three hours", Williams "fifteen minutes"). Sunrise (04:36) is the later bound of the same word and is not used. The window is tier inferred and says in its start_basis that the clock is a convention; with no civil dawn in the helpers the window is not placed. |
| Why literal 100% is not possible or blocked | The word has no hour; first light is a physical quantity of the date and the place, not a printed time. |
| Evidence searched | Searched with tools/bt/or27_find.py (the pinned text of Official Records vol. 27 part 1) for the passages named in the description; every quoted string was verified by or27_find.verify in tools/bt/build_gun_record.py. The Official Records parts 2 and 3, the battery histories and the ledgers positions_A..E were not read line by line for firing times (see the open list). |
| Autonomous substitute applied | Civil dawn of the date from the ephemeris table of the app. |
| Strongest evidence-based reconstruction | Convention (civil dawn), tier inferred. |
| Confidence tier | inferred |
| Competing values | Civil dawn 04:03 or sunrise 04:36 on 3 July (33 minutes apart). |
| Product marking | Window start_basis names the convention; the card shows tier inferred. |
| Visual and audio impact | Rigby's battery and the Williams alternative start 27 minutes before the 04:30 window if chosen. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None; a different reading of "daylight" is a one-line change of the helper. |
| Agent recommendation | None. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
