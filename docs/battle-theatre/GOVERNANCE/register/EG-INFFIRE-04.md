# EG-INFFIRE-04: Cartridge stock of the infantry: the box allowance, no resupply

| Field | Content |
|---|---|
| ID | EG-INFFIRE-04 |
| Requirement IDs | R13, R03 |
| Category | precision (stock per man and resupply) |
| Description | A man fires no more rounds in a window than the box holds: the Union 40 (kit/kit_specs.json cartridge box, right hip, 40 rounds, tin-lined; Ordnance Manual 1861 ORD-OM-ROUNDS-SMALL in drill/ordnance_tables.json: 100 rounds a man, 40 in the box, 60 in the parks of reserve; the "40" is an OCR reading of "10", confidence medium) and the Confederate lower figure of 30 to 40 (kit/kit_specs.json, a copy of the US pattern). Where a report prints the rounds a man fired, that is the cap: the 111th Pennsylvania "We expended 160 rounds to the man" (R306 p. 855). The reports also print 60 rounds a man supplied (Newton for the First Corps R030, Wister R062, Dana R063) and resupply from the trains (the 20th Connecticut "proceeded forthwith to the ammunition train, replenished", R276; the 111th Pennsylvania relieved "for the purpose of renewing our ammunition", R306). The plan does not model resupply: a man stops when his stock is spent and stands to the end of the window. |
| Why literal 100% is not possible or blocked | The reports print stock and expenditure for a few units only; no per-unit stock exists for the others. |
| Evidence searched | Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the 401 reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor (a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08). Searched: "rounds per man" and its variants in parts 1 and 2 (the lines are in the record `ammunition`). |
| Autonomous substitute applied | Box allowance as the cap, documented expenditure where printed. |
| Strongest evidence-based reconstruction | Stock from the manual and the kit specification (inferred), expenditure from the report (documented). |
| Confidence tier | inferred |
| Competing values | Union 40 against the 60 per man that three reports print (the product stays at the box: a man that carried 60 would fire longer). |
| Product marking | The plan's stockBasis names the figure; the card shows it. |
| Visual and audio impact | In windows longer than about 20 minutes the men stop firing (stock spent) while the report has the fire go on. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None. |
| Agent recommendation | Model the documented resupplies (20th Connecticut, 111th Pennsylvania) and the 60 rounds of the First Corps where the unit is known. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
