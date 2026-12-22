# EG-INFFIRE-05: Reports of one regiment or brigade print different clocks for the same event: carried, none picked

| Field | Content |
|---|---|
| ID | EG-INFFIRE-05 |
| Requirement IDs | R13, R03 |
| Category | source conflict (clock of an infantry event) |
| Description | Conflicts between windows: 0 (each alternative is a window of its own with a verified quote; the scenario panel lists them as CF-INF-...; an unset choice takes the rule range_end of C-028, the latest printed start and, of those, the earliest end: no regiment fires before any report has it begin or after any report has it stop; no report is the default; the default view is PENDING OWNER). Conflicts between events with no window to choose between: 1 (EC-5C-1D-VINCENT-83PA-D3-END: 1-R201 10 a. m. against 1-R202 9 a. m.). The mechanism is tested with constructed alternatives (tests/infantry-fire-layer.test.mjs). |
| Why literal 100% is not possible or blocked | Reports were written weeks apart from memory; watches were not synchronised. |
| Evidence searched | Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the 401 reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor (a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08). |
| Autonomous substitute applied | Every alternative selectable. |
| Strongest evidence-based reconstruction | Both positions selectable; none preferred. |
| Confidence tier | documented |
| Competing values | Per conflict: see the record. |
| Product marking | Scenario panel (conflict list) and the activity event (window id). |
| Visual and audio impact | Which clock a regiment fires at. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | The default view of each conflict is the owner's (Law cl. 6). |
| Agent recommendation | Owner decision; no further report is expected to settle them. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
