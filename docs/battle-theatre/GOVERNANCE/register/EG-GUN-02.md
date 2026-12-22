# EG-GUN-02: Rounds in the chest by kind: no sourced chest for the rifle, 3-inch, 12-pounder howitzer or type-open pieces

| Field | Content |
|---|---|
| ID | EG-GUN-02 |
| Requirement IDs | R13 |
| Category | evidence missing (stock by round kind) |
| Description | A per-piece total (448 for a 12-pounder Napoleon: ORD-BATT-WAR 1,344 per light-12 battery over 6 guns) cannot say how many of the rounds are canister. The product derives a per-kind stock only where a printed chest exists (drill/ordnance_tables.json: ORD-CHEST-LT12 = 12 shot, 12 case, 4 shell, 4 canister = 32; ORD-CHEST-6 = 25/20/0/5 = 50), scaled to the piece total (448 -> 168 shot, 168 case, 56 shell, 56 canister; arithmetic on documented figures, tier inferred), or from the expended-by-kind lines of a report (app/data/ordnance-expenditure.json by_type, e.g. 1st NY Light 52 canister; carried into data/battery-guns.json by tools/build-guns.mjs). A double canister round spends two canister. For the 10-pounder Parrott, the 3-inch rifle, the 12-pounder howitzer and every piece whose type the record leaves open (4th US F, 5th US K: candidates 12pdr howitzer / Napoleon; the printed "light 12-pounder" of the Muhlenberg report is an uncertain OCR reading) NO chest figure is held; the piece keeps only the total cap (gap shown on the card), and nothing is invented. |
| Why literal 100% is not possible or blocked | The ordnance manuals print chests for the 6-pounder and the light 12-pounder only; no chest of the rifled pieces is in the held texts. |
| Evidence searched | Searched with tools/bt/or27_find.py (the pinned text of Official Records vol. 27 part 1) for the passages named in the description; every quoted string was verified by or27_find.verify in tools/bt/build_gun_record.py. The Official Records parts 2 and 3, the battery histories and the ledgers positions_A..E were not read line by line for firing times (see the open list). The ordnance tables, the manuals in tmp/library and the ledgers were searched for a chest of the Parrott, 3-inch and howitzer. |
| Autonomous substitute applied | Total cap (448 for a Napoleon) with the gap marked; canister is not capped separately for those pieces. |
| Strongest evidence-based reconstruction | Per-kind stock for Napoleon and 6-pounder pieces; expended-by-kind lines where a report has them. |
| Confidence tier | inferred |
| Competing values | Chest scaling (inferred) against a report's own count (documented); where both exist the report count is the cap. |
| Product marking | Gun card: "stock by kind" row names the basis, or the gap. |
| Visual and audio impact | Pieces that are not Napoleons can still run on canister beyond a plausible chest; the card says so. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None; a sourced chest for the rifled pieces would close it. |
| Agent recommendation | Find the Ordnance Manual 1861 table of rounds per chest of the 3-inch and the 10-pounder Parrott and the howitzer, read and quote it. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
