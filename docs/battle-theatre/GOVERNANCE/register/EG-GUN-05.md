# EG-GUN-05: Reports disagree on when a battery fired: seven conflicts carried as selectable alternatives

| Field | Content |
|---|---|
| ID | EG-GUN-05 |
| Requirement IDs | R13, R03 |
| Category | source conflict (clock of a fire) |
| Description | Seven fires have different clocks in different reports of the Official Records (app/data/gun-fire-record.json `conflicts`): the 3 July XII Corps first fire at Culp's Hill (Geary R293 3.30 a. m. for ten minutes; Candy R294 3.45 a. m., one battery; Slocum R271 4 a. m.; Williams R272 at daylight for fifteen minutes; Muhlenberg R314, Hunt R028 and Ruger R273 4.30 a. m. for fifteen minutes; the plan's register row C-028); the First Corps duel on Cemetery Hill on 2 July (Breck R074 about four hours; Cooper R075 two and a half hours of heavy fire and occasional shots to about 7 p. m.; Wainwright R071 an hour and a half); the end of the peach orchard fire (the batteries' own reports against McGilvery R318 "about a quarter to 6"); the Sixth Maine on the evening of 2 July (Dow R331 about 6 to 7.30 p. m. against McGilvery R318 "just before sundown" to "about 8 o'clock"); Rigby on the morning of 3 July (Rigby R332 and Tyler R315 at daylight, about three hours; Hunt R028 with all the batteries from 5.30 a. m. to 10 a. m.); the Washington Artillery signal (Eshleman R466 "between 1 and 2 p. m."); and Andrews' battalion on 2 July (Brown R468 and Andrews R505 about 4 o'clock until near night; Ewell R467 about 5 p. m. for an hour). Each is a selectable value of the scenario panel (CF-GUN-XII-START, CF-GUN-1C-2JUL-DUEL, CF-GUN-PEACH-END, CF-GUN-6ME-2JUL, CF-GUN-RIGBY-3JUL, CF-GUN-WASH-3JUL, CF-GUN-ANDREWS-2JUL). No default is picked: an unset choice takes the rule range_end of the delegated resolution of C-028 (the latest printed start and, of those, the earliest end). |
| Why literal 100% is not possible or blocked | The reports were written by different officers weeks apart, from memory and from watches that were not synchronised; no report fixes the hour of another. |
| Evidence searched | Searched with tools/bt/or27_find.py (the pinned text of Official Records vol. 27 part 1) for the passages named in the description; every quoted string was verified by or27_find.verify in tools/bt/build_gun_record.py. The Official Records parts 2 and 3, the battery histories and the ledgers positions_A..E were not read line by line for firing times (see the open list). |
| Autonomous substitute applied | Every alternative is a window with its own quotes; the scenario choice selects it (src/history/fire-windows.mjs); the rule view is the conservative one (no battery fires before any report has it begin or after any report has it stop). |
| Strongest evidence-based reconstruction | Both positions selectable; none preferred. |
| Confidence tier | documented |
| Competing values | Per conflict: see the description. |
| Product marking | Scenario panel (conflict list), the gun card (window id and alternative). |
| Visual and audio impact | Which batteries fire at which minute; the smoke and the sound follow. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | The default view of each (the rule view or one report) is the owner's (Law cl. 6). |
| Agent recommendation | Owner decision; no further report is expected to settle them. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
