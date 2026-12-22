# q456-lateness-ledger-vs-edge-carlisle-road: Lateness the inferred rate bound cannot avoid: ledger vs edge (Carlisle Road)

| Field | Content |
|---|---|
| ID | q456-lateness-ledger-vs-edge-carlisle-road |
| Requirement IDs | R04, R17 |
| Category | physics against record (a documented time the inferred rate bound cannot meet) |
| Description | 23 BLOCKED-INPUT item(s) of gate Q05.4 over 23 unit(s) and 23 (unit, stop) pair(s): a ledger time at a place that the inferred speed bound cannot reach from where the printed road enters the loaded ground. Place(s): Oak Hill; road Carlisle Road. Lateness 11 to 26 minutes; distance along the road 1541 to 3795 m. Scenario conflicts under which it appears: the default views only. Units: cs-2c-rodes-carter, cs-2c-rodes-daniel-2ncbn, cs-2c-rodes-daniel-32nc, cs-2c-rodes-daniel-43nc, cs-2c-rodes-daniel-45nc, cs-2c-rodes-daniel-53nc, cs-2c-rodes-doles-12ga, cs-2c-rodes-doles-21ga, cs-2c-rodes-doles-44ga, cs-2c-rodes-doles-4ga, cs-2c-rodes-iverson-12nc, cs-2c-rodes-iverson-20nc, cs-2c-rodes-iverson-23nc, cs-2c-rodes-iverson-5nc, cs-2c-rodes-oneal-12al, cs-2c-rodes-oneal-26al, cs-2c-rodes-oneal-3al, cs-2c-rodes-oneal-5al, cs-2c-rodes-oneal-6al, cs-2c-rodes-ramseur-14nc, cs-2c-rodes-ramseur-2nc, cs-2c-rodes-ramseur-30nc, cs-2c-rodes-ramseur-4nc. |
| Why literal 100% is not possible or blocked | The record prints a time at a place; the inferred speed bound (urgent double quick: the cadence of 180 steps a minute is Hardee para 114, the 33 in. step length is an assumption, giving 2.5146 m/s, tier inferred in drill-timing.json) from the point where the road enters the loaded ground cannot reach the place by then. Either the ground that is loaded ends too far out (the unit was nearer at that time), or the printed time is the head of a column, a later arrival of the unit or a clock of another style. No source read says which. |
| Evidence searched | No source search has been made for this entry yet: the dated search log of GATE-SPEC 1.4 (register/search_logs/<id>.json) is owed, and the gate keeps the items BLOCKED-INPUT until it exists. The gate record states what the layer computed, not what a source says. |
| Autonomous substitute applied | The layer keeps the speed bound and reports the lateness (report().offsets); the unit arrives late by the minutes above and the card says so. Nothing is drawn faster than the bound, nothing is moved earlier than its gate. |
| Strongest evidence-based reconstruction | The unit is drawn marching along the printed road at the inferred rate bound from the edge of the loaded ground, arriving late (bound tier inferred); the lateness is a visible marked figure on its card (tier plausible-procedural). |
| Confidence tier | plausible-procedural |
| Competing values | the printed time (ledger) against the time the rate allows |
| Product marking | The unit card names this id and the minutes of lateness; the tier glyph stays plausible-procedural. |
| How it would be closed | A report that places the unit nearer at an earlier time (then the entry place moves in, a march from there), or an owner decision to extend the loaded ground along the road so the march starts where the record puts it. |
| Owner decision requested | Whether the loaded ground may be extended along this road, and whether a printed time may be read as the head of the column. |
| Status | open (proposed by tools/bt/propose_q456_gaps.py; not yet in register/); search log owed |
