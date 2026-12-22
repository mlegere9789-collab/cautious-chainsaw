# EG-GUN-04: Range between a battery and the nearest enemy unit is an estimate of two uncertain positions

| Field | Content |
|---|---|
| ID | EG-GUN-04 |
| Requirement IDs | R13, R03 |
| Category | precision (positional uncertainty of the range basis) |
| Description | The old range basis was the distance between the guns on the stage and the nearest enemy unit centre. The XII Corps batteries are placed at the gazetteer place "Culp's Hill" with an uncertainty (sigma) of 490 m and the 32nd NC (Daniel's brigade, 125 m) stands 101 to 135 m from the guns, so the distance is far below the combined uncertainty of about 506 m: the computed range was an artefact and every round came out canister or double canister for six hours. The rule now: a documented range of a window (600 to 800 yd for the XII Corps batteries) wins; otherwise the computed range counts only when it exceeds the combined sigma of the two positions; inside the sigma the range is marked unresolved, no round is named by the range and no melee is drawn. The sigma values are the stage's own (unitSegments). The shape of the uncertainty is an assumption (plausible-procedural). |
| Why literal 100% is not possible or blocked | The record places the batteries on a hill and a brigade on a slope, not at metres. |
| Evidence searched | Searched with tools/bt/or27_find.py (the pinned text of Official Records vol. 27 part 1) for the passages named in the description; every quoted string was verified by or27_find.verify in tools/bt/build_gun_record.py. The Official Records parts 2 and 3, the battery histories and the ledgers positions_A..E were not read line by line for firing times (see the open list). |
| Autonomous substitute applied | Range from the window where one is documented; "unresolved" otherwise. |
| Strongest evidence-based reconstruction | Combined sigma (root of the sum of squares) as the resolution limit. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | Card: range basis (documented / computed / unresolved) with the sigma. |
| Visual and audio impact | Guns with an unresolved range keep the cycle but name no round. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None. |
| Agent recommendation | Refine the gun placements from the positions ledgers and the Culp's Hill batteries' own reports. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
