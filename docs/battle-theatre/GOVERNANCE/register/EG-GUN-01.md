# EG-GUN-01: Double canister range: the manual prints 150 or 160 yd, the plan about 100 yd

| Field | Content |
|---|---|
| ID | EG-GUN-01 |
| Requirement IDs | R13 |
| Category | source conflict (range band of a round) |
| Description | Two positions on the range inside which a piece fires double canister: the Instruction for Field Artillery 1863 prints "150 or 160 yards" (the manual itself gives two figures) and the plan, B.6.14, says about 100 yd. The product carries the conflict as the selectable scenario value CF-GUN-DOUBLE-CANISTER (app/data/gun-conflicts.json; options recommended = the plan's about 100 yd, opt0 = manual 150 yd, opt1 = manual 160 yd, opt2 = plan 100 yd). Decision K8: no default is picked; an unset choice draws the plan's figure, which is the convention of every other carried conflict (the plan's recommended value, logged PENDING OWNER). NOTE: commit 18d9e829 had drawn the manual's 150 yd; K8 replaces that with the unset = plan convention, so a viewer who never opens the panel now sees 100 yd. |
| Why literal 100% is not possible or blocked | The two sources differ by 50 to 60 yd and no report names the range at which a given battery changed to double canister. |
| Evidence searched | Searched with tools/bt/or27_find.py (the pinned text of Official Records vol. 27 part 1) for the passages named in the description; every quoted string was verified by or27_find.verify in tools/bt/build_gun_record.py. The Official Records parts 2 and 3, the battery histories and the ledgers positions_A..E were not read line by line for firing times (see the open list). |
| Autonomous substitute applied | chooseRound(rangeYd, pieceId, {doubleInsideYd}) reads the choice; the layer lists CF-GUN-DOUBLE-CANISTER among linkedConflicts. |
| Strongest evidence-based reconstruction | Both positions selectable; none preferred. |
| Confidence tier | documented |
| Competing values | recommended (plan, 100 yd) PENDING OWNER; opt0 150; opt1 160; opt2 100. |
| Product marking | Scenario panel (conflict list) and the gun card show the round basis and the band source. |
| Visual and audio impact | Which gun switches from canister to double canister, and when. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | The default view of the band (150, 160 or about 100 yd) is the owner's (Law cl. 6). |
| Agent recommendation | Owner decision; no report is expected to settle it. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
