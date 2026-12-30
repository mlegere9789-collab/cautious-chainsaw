# EG-RECON-ARRIVALS-2-08: The 32d Massachusetts and Taft's 1st Connecticut Heavy Artillery: partly on the field, their only sub-units are not, so no leaf unit carries the present part

| Field | Content |
|---|---|
| ID | EG-RECON-ARRIVALS-2-08 |
| Requirement IDs | R04, R10, R16 |
| Category | engine missing |
| Description | us-5c-1d-sweitzer-32ma (a regiment, partly on the field: Company C was a reserve guard company) and us-art-reserve-taft-1ctheavy (partly on the field: batteries B and M were at Westminster; which batteries were present is not stated) have children that are all never_on_field. The strength allocator (app/src/history/strength.mjs allocateStrengths) takes only units with no children as leaves, so the regiment's present part has no figure, is not drawn and Q01.5 reads 'no leaf unit under it has a place and a road' (2 items). |
| Why literal 100% is not possible or blocked | The present part of such a unit is the unit less its absent sub-units, and the record prints no figure for either the absent part (Company C, batteries B and M) or the present part; allocating the whole regiment's pool share to the present part would draw the absent company's men (an invented figure), and subtracting a share would invent a company strength. The rule that the present part is a leaf of the pool is a change of the strength allocator, which is the strengths lane's (DEC-RECON-STRENGTHS-1) and moves the shares of the sibling regiments (Sweitzer's brigade: three regiments share a pool of four). |
| Evidence searched | register/search_logs/EG-RECON-ARRIVALS-2-08.json: history/units.json (the notes of the two units: 'table: Company C was a reserve guard company, not on the field'; 'table: batteries B and M were not at Gettysburg (Westminster); which batteries were present is not stated'), kit/verified_oob.json, the strength allocator. |
| Autonomous substitute applied | None: the two units stay undrawn with the open gap in the card. |
| Strongest evidence-based reconstruction | Specified, not built: in allocateStrengths a unit of leaf level that is on the field or partly on it and whose children are all not on the field is itself a leaf of the pool, with a range whose basis says that the absent sub-units are subtracted at the pool share per sub-unit (a battery and a company have different strengths: the ranges must come from the verified table, not from this rule); then the regiment inherits its brigade's road (Sweitzer: the Fifth Corps' road; Taft: the Artillery Reserve's Taneytown Road AP-34) and Q01.5 passes. Tier plausible-procedural. |
| Confidence tier | plausible-procedural |
| Competing values | Whether the present part is drawn at the pool share less one company, at the full share, or not at all. |
| Product marking | The card says that part of the unit was on the field and that the layer draws no figure for the part: 'open gap'. |
| Visual and audio impact | Two units (a regiment and a battalion of heavy artillery acting as batteries) stay undrawn; the shares of the sibling units change if the rule is adopted. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | The strengths lane adopts the rule (or the owner decides to draw the present part at a range): the figure is a strength decision. |
| Agent recommendation | Adopt the rule with ranges from the verified table. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
