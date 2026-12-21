# EG-INFFIRE-08: Sources not yet read for infantry fire: Part 3, the regimental and state histories, Bachelder, the scans

| Field | Content |
|---|---|
| ID | EG-INFFIRE-08 |
| Requirement IDs | R13, R03 |
| Category | evidence missing (sources not read) |
| Description | Read: the reports of the Official Records vol. 27 parts 1 and 2 (series main). NOT read for infantry fire clocks: Part 3 (correspondence and orders), the state and regimental histories of the library (New York at Gettysburg, Maine at Gettysburg, Pennsylvania at Gettysburg, the regimental histories: tier 3 memoir, inferred at best, no segmentation by regiment exists yet), Bachelder, the Confederate and Union historical society papers. The OCR text only was read: the scans of the report pages are not held, so a digit the OCR may misread cannot be checked against the page (the clocks of R288 "5.30 o'clock" and the "5. 55 o'clock" of R306 are read from the text; R288 is not used). |
| Why literal 100% is not possible or blocked | The work is large and was not done in this session. |
| Evidence searched | Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the 401 reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor (a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08). |
| Autonomous substitute applied | None. |
| Strongest evidence-based reconstruction | None. |
| Confidence tier | documented |
| Competing values | None. |
| Product marking | This entry. |
| Visual and audio impact | More windows would exist. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None. |
| Agent recommendation | Segment the regimental histories by regiment, extract with the same rules (tier inferred), add the scans for the digits. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
