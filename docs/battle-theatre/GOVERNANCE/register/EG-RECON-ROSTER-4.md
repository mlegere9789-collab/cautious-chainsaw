# EG-RECON-ROSTER-4: Open items of the roster merge: units confirmed in the group files that are not merged, and conflicts between the roster and the table that are carried

| Field | Content |
|---|---|
| ID | EG-RECON-ROSTER-4 |
| Requirement IDs | R01, R04, R07 |
| Category | evidence missing / source conflict |
| Description | (1) CS.SCSSBN is Haskell's sharpshooter battalion of McGowan's brigade (Perrin, R557, documented) but is not linked: its kit evidence line (army-hq:0151) stands in a group that does not hold McGowan's brigade, so the link would orphan it; a new line in the group cs-pender is owed first. (2) The roster's 3rd Georgia Sharpshooters under Wofford has no support in the table, which prints the 3d Georgia Battalion under Wright (gap record of cs-1c-mclaws). (3) The 102d Pennsylvania: the text layer does not show which footnote its mark points to (gap record of us-6c-3d-art); no absence is recorded. (4) The company of Minnesota sharpshooters stands in Smyth's brigade in the table and with the 1st Minnesota in the Minnesota texts. (5) Lockwood's brigade (unassigned during the battle), the 1st Maryland Battalion (with Ewell's corps) and the 1st Massachusetts Cavalry (with the Sixth Corps) are printed with another formation than the roster gives them. (6) 31 `add` records of the group files (headquarters escorts and guards, the Sumter Battalion companies, Poague's four batteries, Jackson's battery, the 93d New York group, the two Richmond Howitzers) confirm units that are not merged: the verified table holds no row of its own for them, so a roster unit would stand in the layer without one.(7) 63 units are confirmed by unit records and not merged: 37 batteries under nine battalions whose fire windows, gun counts and cannonade scenes (the gun lane's files: gun-fire-record.json, battery-guns.json) are keyed by the battalion as a leaf unit (merged, they turn red cannonade-play, gun-detachment, guns-by-date and guns-inferred and move gate Q14), and 25 batteries whose formation a road conflict of the arrivals lane names as a leaf unit (CF-ROAD-2C-RESERVE and CF-ROAD-2C-JONES in placement.json, CF-ROAD-STUART-FLEE and CF-ROAD-CAV-ART in reconstructions.json: the loader refuses a conflict on a unit with children). and 1 unit, Blackford's sharpshooter battalion, because app/data/infantry-fire-record.json (the infantry-fire lane's generated data) must list every infantry unit on the field and is not rebuilt. All three sets are the other lanes' data; `kit-links.json` `deferred` lists them. |
| Why literal 100% is not possible or blocked | Each item needs either a new evidence line, a text that prints the missing word, or an owner choice between two readings. |
| Evidence searched | The gap and unit records of the group files named; no new search beyond those recorded there. |
| Autonomous substitute applied | The roster keeps what it has for items 2 to 5; items 1, 6 and 7 are not added. |
| Strongest evidence-based reconstruction | The records of the group files carry the strongest statement the held texts support, with their tier. |
| Confidence tier | inferred |
| Competing values | Minnesota company: Smyth's brigade (table position) against Harrow's (kit and Minnesota texts); Lockwood: unassigned (table) against the First Division (roster). |
| Product marking | The unit cards that exist carry the gap or the conflict; the units not merged have none. |
| Visual and audio impact | Items 1, 6 and 7: some units of the tables are not drawn (the eleven batteries of item 7 keep their battalion drawn as one unit). |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (work continues); the owner decides the Minnesota company's parent and Lockwood's parent if the two readings are to be a scenario |
| Agent recommendation | Write the cs-pender evidence line (item 1) and the table rows (item 6) in the next evidence pass; make the two road conflicts name the batteries (item 7) and merge the eleven. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
