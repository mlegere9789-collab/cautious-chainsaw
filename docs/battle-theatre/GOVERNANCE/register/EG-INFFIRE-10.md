# EG-INFFIRE-10: Windows the layer does not play: regiments not drawn, and the layer's own marches inside a window

| Field | Content |
|---|---|
| ID | EG-INFFIRE-10 |
| Requirement IDs | R13, R03 |
| Category | evidence missing (position of the regiment) |
| Description | Windows of regiments that the layer does not draw (status not_drawn: the 70th New York and the 1st Massachusetts of the Third Corps) are recorded and not played; a window cut by a march of the layer (the 5th Michigan marches 17:15 to 17:30 inside its window of 16:30 to 18:30) fires again where the unit stands when the march ends. The reports of those regiments are documented; the positions of the layer come from other claims. |
| Why literal 100% is not possible or blocked | The placement of the regiment and the report of its fire come from different sources and are not reconciled. |
| Evidence searched | Searched with tools/bt/infantry_fire_extract.py and tools/bt/build_infantry_record.py: the 401 reports of regiments, brigades, divisions and corps of the Official Records vol. 27 parts 1 and 2 (series main) were read by the rules of the extractor (a fire verb, a clock, a day, a subject), every candidate was read in its report by the reviewer (tools/bt/infantry_fire_review.py) and every quote is found again by or27_find.verify at its raw offsets. Part 3 (correspondence), the regimental and state histories of the library and Bachelder were NOT read for infantry fire (EG-INFFIRE-08). |
| Autonomous substitute applied | The window plays where the unit stands. |
| Strongest evidence-based reconstruction | None. |
| Confidence tier | inferred |
| Competing values | None. |
| Product marking | Activity events with the resumed flag. |
| Visual and audio impact | A firing line may fire from a place the report does not name. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None. |
| Agent recommendation | Reconcile the position claims of these regiments with the reports of their fire. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
