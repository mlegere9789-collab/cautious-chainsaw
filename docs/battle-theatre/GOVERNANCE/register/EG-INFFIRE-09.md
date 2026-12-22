# EG-INFFIRE-09: Conventions of the clocks: "daylight", "dark", the meridian of an o'clock

| Field | Content |
|---|---|
| ID | EG-INFFIRE-09 |
| Requirement IDs | R13, R03 |
| Category | precision (words and hours with no printed clock) |
| Description | "At daybreak" / "daylight" with no clock is the civil dawn of the date from the ephemeris of the app (as for the guns, EG-GUN-06; inferred, never documented). "Until dark" and "at dark" are the labelled convention dusk 19:32 (history/placement.mjs PERIODS; plausible-procedural). An hour printed with "o'clock" and no a. m. or p. m. is read from the paragraph and marked inferred (the basis is in the event); where it cannot be read the clock is not placed. |
| Why literal 100% is not possible or blocked | The words have no hour. |
| Evidence searched | Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the 401 reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor (a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08). |
| Autonomous substitute applied | Civil dawn, dusk convention, meridian from the paragraph. |
| Strongest evidence-based reconstruction | Convention. |
| Confidence tier | inferred |
| Competing values | Civil dawn 04:03 or sunrise 04:36 on 3 July; dusk 19:32 or sunset. |
| Product marking | The basis of each clock is in the event (clock_basis) and the window (start_basis, end_basis). |
| Visual and audio impact | Windows of 3 July start up to 33 minutes early or late. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None. |
| Agent recommendation | None. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
