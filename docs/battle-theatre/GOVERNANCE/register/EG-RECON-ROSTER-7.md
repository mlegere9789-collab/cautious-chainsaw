# EG-RECON-ROSTER-7: Places and roads of units that the roster merge added and no report places: read from the words of a report about the formation or the commander they stand with, plausible-procedural

| Field | Content |
|---|---|
| ID | EG-RECON-ROSTER-7 |
| Requirement IDs | R01, R03, R04, R06 |
| Category | evidence missing (place and road of a unit) |
| Description | Eight units of the roster had a road and no place on the ground, or neither (Q06.3): the 4th New Jersey (three companies), the provost guard of Wright's First Division of the Sixth Corps; Jackson's (Virginia) Battery of Jenkins' brigade; the two headquarters guards (8th New York, one company, Eleventh Corps; 12th New York, Companies D and E, Fifth Corps); Gen. Hancock as the commander at the front on 1 July; the chief of artillery of the First Corps (Walton); and the two army headquarters with the command of the provost-marshal-general and the Signal Corps under the Union one. No held report prints a place for any of them. |
| Why literal 100% is not possible or blocked | The records of the units are the organization tables (a name, a commander, a place in the order of battle). The reports that name where the formation or the commander they belong to stood name it in words (Wright: with Russell's brigade on the extreme left; Nevin: the extreme left was to the left of Rocky Hill; Howard: his headquarters near the cemetery; Sykes: the corps massed near the bridge over Rock Creek; Hancock: arrived at 3 p. m., line on Cemetery Hill; Longstreet: Walton posted the batteries; Pendleton: Lee took position near the crest of an eminence west of the town; Norton: Meade's headquarters near Cemetery Hill) and no report names the unit itself. |
| Evidence searched | The reports of the formations on their line of command, read in the held Official Records text (OR27-1 R224, R234, R243, R187, R076, R017, R009; OR27-2 R428, R430, R424) for a place, a road and an hour of each unit and of its commander; every phrase quoted is found again in the held text by tools/bt/verify_recon_words.py (119 of 119). |
| Autonomous substitute applied | app/tools/build-reconstructions.mjs: a place named in words (rule 2 amended by DEC-ARRIVALS-RULE2-1: the centre and the uncertainty are a gazetteer place's own, never less than the tuning minimum), a stop with a window that the reports bound, and, for Hancock, the Eleventh Corps' guard and Jackson's battery, a road (RR-05, RR-06 reconstructed; CF-ROAD-STUART-WLEE takes the battery in Jenkins' brigade). The others use the printed or sibling road of their corps. |
| Strongest evidence-based reconstruction | Each place is the place the report names for the formation or commander, taken as the place of the unit that stands with it (a guard at its headquarters, a division's provost guard with the division commander); the identification of the words with the gazetteer place is stated on the place and is the builder's. The hour of each stop is an arbitrary pick inside the window that the reports bound. |
| Confidence tier | plausible-procedural |
| Competing values | Lee's eminence west of the town: Seminary Ridge (taken) against Herr Ridge (the other ridge on the Cashtown road); the V Corps' massing place: the bridge itself is no gazetteer place, the point a mile east of it is taken with the mile as uncertainty. |
| Product marking | The card of each unit says RECONSTRUCTED, not documented, names the register entry and the report words. |
| Visual and audio impact | Eight units that were open gaps are drawn at a place from the first minute of their stop; none is drawn before its gate (arrival is a march). |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (work continues); the owner may veto the placeholders (a unit of the roster that is not drawn) or ask for a text that would replace one |
| Agent recommendation | Replace a place when a report or a map names the unit itself. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
