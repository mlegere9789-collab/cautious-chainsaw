# EG-RECON-ROSTER-9: The fire windows of Cutts' and Poague's battalions are re-read for their batteries: the pieces each report names play, a number printed for two batteries together is divided by the rule of the gun lane

| Field | Content |
|---|---|
| ID | EG-RECON-ROSTER-9 |
| Requirement IDs | R01, R03, R04, R13 |
| Category | evidence missing (division of a printed figure among units) |
| Description | Lane's report prints the pieces of two of the Sumter companies at the position (Wingfield's five; Ross' five, the sixth, a howitzer, sent with Patterson's battery to Wilcox) and Poague's report prints ten of the battalion's sixteen guns in position (three of Wyatt's, two of Graham's, five Napoleons of Ward's and Brooke's together) and six howitzers in rear that fired no shot. |
| Why literal 100% is not possible or blocked | Neither report prints a clock for the 3 July fire of a battery (Walker prints it for the battalions); Poague prints no per-battery total or the division of the five Napoleons between Ward and Brooke; Lane prints no place for Patterson's battery on the 3d; Patterson's own report is "Not found". |
| Evidence searched | OR27-2-R548 (Lane, p. 635, read on the scan), R562 (Poague, pp. 673-674), R535 (Walker, p. 610), R424 p. 288 and 290 (the tables); the kit evidence lines cs-art-3c:0059 to 0061 (the three companies' guns), read in the pass of the kit and attached to their units by tools/bt/roster_attach_pending.py. |
| Autonomous substitute applied | tools/bt/gun_fire_windows.py: one window pair (1 p. m. and 2 p. m., conflict CF-GUN-WASH-3JUL) per battery that has pieces at the position: Ross (select type_not 12pdr_howitzer: the five pieces that are not the howitzer), Wingfield (all present), Wyatt (3 of the battery's pieces), Graham (2), Brooke (3) and Ward (2) (count_first, plausible-procedural; the five Napoleons divided 3 and 2 by the unit order); Patterson's battery has no window (a gap record of its own); the battalions' gaps are kept per battery. app/src/history/fire-windows.mjs piecesOf: select type_not. |
| Strongest evidence-based reconstruction | The ten pieces that played for each battalion are the ten that play now, by battery; no piece is added to the fire. The battalions' totals are the batteries' (the Sumter companies by Lane's printed counts: 5, 6 and 5, 16 of the battalion's 17; the Poague batteries by the shares of EG-RECON-ROSTER-5: 4 each). |
| Confidence tier | plausible-procedural |
| Competing values | Poague: the six howitzers are drawn as part of the four shares (they belong to no battery that the report names); Ross' sixth piece, the howitzer, was attached to Patterson's battery on 2 July and is drawn by no battery (one gun of the battalion's printed 17 is not drawn). |
| Product marking | The window card of each battery says RECONSTRUCTED, not documented where the pieces are a stand-in and names the report words. |
| Visual and audio impact | Thirteen windows (alternatives of one conflict) replace four of the battalions; the pieces played by the two battalions are unchanged (10 and 10). |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (work continues); the owner may veto the placeholders (a unit of the roster that is not drawn) or ask for a text that would replace one |
| Agent recommendation | Read a report of Poague's batteries' captains if one is acquired; attach Ross' howitzer to Patterson's battery in a line of the table. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
