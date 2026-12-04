# Group C (tl-09, tl-10, tl-11, tl-12) verification log, 2026-12-04

Tools: tools/bt/tl_rank_group.py (ranking, C-RANK.md; the rank reads timeline_seed.jsonl, which the orchestrator has not merged yet, so the five rows below still show as not verified there), tools/bt/tl_group_edit.py (OR27 citation builder from a regex hit, atomic row rewrite, dry run of the merge rule v3 on a scratch copy). Only tl-09, tl-10, tl-11 correction files were edited; timeline_seed.jsonl was not touched. A dry run of merge_timeline_verification.build() on the edited files gives these five rows as verified (every quote re-found at its offsets).

## Completed (verdict confirmed, all sub-claims documented, OR27 verbatim quotes)
- T3-028 (tl-09): Greene p857 rotation passage; Ireland p867 03:00 relief of the 147th NY.
- T3-068 (tl-10): Merritt p943 (12 m. on the 3d); Pleasonton p915 "ordered up from Emmitsburg".
- T3-076 (tl-10): Eshleman p434-435 (battalion, order of line, Dearing and five Cabell guns, Apps, signal) and Cabell p375-376 (brick house, fire opened about 1 p.m., two hours).
- T3-130 (tl-11): Cabell p376 (ammunition nearly exhausted, about 4 p.m.), p378 (killed 12, wounded 4+26, horses 67 and 13 disabled, digits cross-checked by battery sums 13+23+13+18 and 7+2+4); Alexander p430 (afternoon positions, 19/114/6/139, 19+114+6 = 139).
- T3-206 (tl-12): Carter p603 (cover the pontoon crossing, sharpshooters); Lee p303 and Rodes p558 for the date.

## Worked, not completed (missing item)
- T3-155: French dispatches (OR27-3-D1080 p524, D1117 p538, D1185 p567) date the destruction of the Falling Waters/Williamsport pontoon to Jul 3-4, but they show the expedition sent from Frederick, not Harpers Ferry (seed place); needs an owner-visible correction (verdict corrected), not promoted.
- T3-212: Vollum p26-27 gives 11,425 sent by the 22d (7,608+3,817); Cuyler p25 gives 16,125 only after the "?5th instant" (report dated Jul 27), so "by Jul 24" is not supported; page image of "35th" unreachable (archive image host blocked by the proxy).
- T3-032: battery list and losses cited in OR (Alexander p430), but "spends most of the morning deploying artillery" is in no OR passage.
- T3-047: OR shows Ruger himself authorised two regiments if the skirmishers found the works weak, and the 13th NJ held the breastworks and fired afterwards (not "watches"): seed claim differs.
- T3-104, T3-105: Hunt p238-240 (Cowan six 3-inch vs seed five guns; Rittenhouse on "Round Top"; McGilvery ordered to take the enemy in flank) read, Osborn p750 passage not located; seed details (Little Round Top, five guns, last four reserve batteries) not matched.
- T3-181: no OR or B&L passage for "wounded who could fire".
- T3-163, T3-147, T3-200, T3-209, T3-210, T3-174, T3-197, T3-193: searched OR27 (Guild, Lee, Meade, Heth, Pettigrew) ; the seed carries inferred items, internal timing conflicts, or details (five/six-mile line, Fitz Lee/Chambliss at Shepherdstown, Humphreys scouting, Pettigrew died Jul 17) absent from OR.
- T3-048, T3-072, T3-081, T3-095, T3-102, T3-164, T3-173: Jacobs weather table is not in the local text of "Notes on the Rebel Invasion" (only a thunder-storm sentence); no primary found.

## Blocked classes (not worked)
- T2-247, T3-036: confirmed, but conflict C-028 is irreducible in the overlay; with scenarios they remain unpromotable until the owner settles it.
- 111 rows skipped by the ranking (scenarios carried, verdict corrected, open overlay conflict, non-documented tier).
- Gap rows whose only source is a lead (hospital, civilian and Camp Letterman detail, Taney farm, Meade to Powers Hill, council of war Jul 4): no primary text in the local library.
