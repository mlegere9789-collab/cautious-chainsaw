# EG-INFFIRE-07: Pace and volley behaviour of the infantry fire: procedural, inside the manuals' limit

| Field | Content |
|---|---|
| ID | EG-INFFIRE-07 |
| Requirement IDs | R13, R03 |
| Category | precision (rate of fire of a real unit at a real minute) |
| Description | Inside a window each man loads and fires once in 20 to 30 s (2 to 3 rounds a minute, "at will"): plausible-procedural, inside the training standard of three a minute of the manuals held (Casey 1862 drill_infantry.json INF-RATE-01, the nine times of loading; Hardee 1855 drill_hardee.json). No man fires faster than three a minute in any minute (tested). A window with a printed volley ("fired by volley") plays as a volley; no window in the record prints one. The tempo of a regiment at a minute is not documented (G-ANIM-01). |
| Why literal 100% is not possible or blocked | No report prints a rate. |
| Evidence searched | Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the 401 reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor (a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08). |
| Autonomous substitute applied | The manual's limit as the ceiling, a mid-range pace as the pace. |
| Strongest evidence-based reconstruction | Plausible-procedural pace. |
| Confidence tier | plausible-procedural |
| Competing values | The manuals print 3 a minute for training; real fire was slower and uneven. |
| Product marking | Plan tier plausible-procedural on the plan; the basis text names the manuals. |
| Visual and audio impact | The firing line fires evenly; real fire came in bouts. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None. |
| Agent recommendation | Read memoirs for the pace; model bouts. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
