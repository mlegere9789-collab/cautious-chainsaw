# QC-16: independent read of the kit evidence (snapshot df748518)

Snapshot: HEAD of main-2hmypf at the start of the lane, `df74851865fc1bbe6fa7f87ac11ca3d30c2eebc0` (also origin/main and origin/main-2hmypf at that moment). The lines were taken with `git show df748518:docs/battle-theatre/kit/evidence/<group>.jsonl` (27 files, byte-identical to a detached worktree of the commit used to run the checker's own helpers); no line was read from the working tree. Population: the 6,919 `type: evidence` lines of the 26 group files (examples.jsonl, gap and source lines excluded; 6,480 was the figure in the task, the committed count is 6,919 because the gap lanes added lines).

Seed 20261221 written to `seed.json` before the draw, one draw per sample. Files: `seed.json`, `sample.json` (every id of every sample in draw order, with the stratum definitions and population sizes), `verdicts.jsonl` (first reader, one verdict for each of the 711 distinct lines), `verdicts2.jsonl` (second, adversarial reader, 18 lines), `stats.json`, `dispositions.json`, `watch-list.json`, `population-checks.json`. No evidence file, rule or code was touched.

## Who read

One reader read all 711 distinct lines (the agent of this lane). The task asked for sub-agents in parallel batches; this lane has no Agent tool, so none were used, and the lines were not read by independent readers. The second, adversarial read of the 14 defects and 4 borderline lines was done by the same agent, from the source text again, trying to refute each flag; all 14 stood (two with moderate confidence, three minor). QC-15 was also one reader. The rate below is therefore one reader's, and a reader who flags less than another shows a lower rate; an independent second reader of the 'ok' lines is the open step (see "Not done").

Each line was read against the held text layer at its offset (350 characters before, 250 after, the anchors, the as_of_basis items) and every field was judged. For each `image_row`, `ocr_corrected` or `image_read` line whose figures the OCR did not carry, the scan page of the volume was rendered and the row read by eye (OR27 volumes; 47 digit-read crops read for stratum b). Rules the checkers enforce (names in the value, hours, hedges, repeated sentences, process wording of the QC-15 list, superseded-name shortening, day stubs) were not re-flagged.

## Samples and results

| sample | definition | n | defects | rate | Wilson 95% | borderline | with borderline |
|---|---|---|---|---|---|---|---|
| main | uniform over all 6,919 lines | 300 | 5 | 1.7% | 0.7-3.8% | 3 | 2.7% (1.4-5.2) |
| (a) | added/changed since the QC-15 snapshot 6127ccbf by gap, context-card, commander-and-name and person-field commits (589 lines) | 150 | 2 | 1.3% | 0.4-4.7% | 1 | 2.0% (0.7-5.7) |
| (a) literal | the 23 such lines of 8b16acb4~..HEAD, all read | 23 | 0 | 0% | 0-14.3% | 0 | - |
| (b) | every line with an image_read block (47) | 47 | 4 | 8.5% | 3.4-19.9% | 0 | - |
| (c) free text | inferred, day carried by the note alone (ASOF_NOTE_DAY_ONLY; 1,439) | 100 | 3 | 3.0% | 1.0-8.5% | 0 | - |
| (c) structured | inferred with as_of_basis (525) | 50 | 1 | 2.0% | 0.4-10.5% | 0 | - |
| (d) | documented, as_of not the default window and every end day printed in quote, anchor or verified basis ('confirmed' bucket as the checker reads it; 865) | 100 | 2 | 2.0% | 0.6-7.0% | 0 | - |

711 distinct lines read in all; 14 distinct lines defective (2.0% of the 711, not a population figure: the strata overlap and are drawn by different rules).

Target (main at 2% or lower, strata clean): the point estimate of the main sample is under 2% for the first time (1.7%, interval 0.7-3.8%, so an upper end still above 2%); with the three borderline lines it is 2.7%. The strata are not clean: (b) 4 of 47, (c) free text 3 of 100, (d) 2 of 100. The target is met on the point estimate of the main sample only.

Notes on the definitions. Stratum (a) is the population of lines added by (466) or changed in a field other than as_of_basis or waive_rules by (123) any commit of the gap, context-card, commander-and-name or person-field lanes since 6127ccbf: the literal range 8b16acb4~..HEAD holds only 23 such lines (commits 8b16acb4 and 214f4399), so it could not give 150; the 23 were read in full as their own sample. 'Confirmed' in (d) is not a defined bucket in the repository; it is read as: the day (both ends of as_of) stands as a day token in the quote, an anchor or a verified as_of_basis item, the form the checker's ASOF_DAY_IN_SUPPORT reads. Stratum (c) 'free text' is the checker's ASOF_NOTE_DAY_ONLY (1,439 lines in this snapshot; the QC-15 part 2 log counted 1,418).

## The 14 defects by class (compare QC-15 main, 19 of 300)

| class | QC-16 lines | QC-15 main |
|---|---|---|
| fact in value not in quote or anchor | 4: army-hq:0043, us-art-corps:0045, us-2c-1d:0471, cs-art-1c:0100 | 1 |
| tier too high | 4: us-art-reserve-horse:0175, us-1c:0471, us-1c:0472, us-3c-1d:0286 (as_of bounds from other sources) | 0 |
| wrong as_of (report date for the event day) | 3: cs-cav:0253, cs-cav:0254, army-hq:0222 | 1 |
| process word in a note | 3: us-2c-2d3d:0469, 0482, 0485 (20 lines carry it) | 3 |
| corrupted name / given names lost | 0 | 6 |
| cut or garbled note | 0 | 4 |
| note wrong or stale | 0 | 3 |
| anchor not supporting (OCR ordinal) | 0 | 1 |

The classes the QC-12 to QC-15 work turned into rules (names shortened by a supersede, cut notes, stale notes, process wording of the listed kinds, repeated sentences) are 0 of 711 here: the mechanical rules hold. What is left is what a rule cannot read: a unit whose tier no rule tests (units not in the plan: unit_id null; consolidated batteries), a value item whose source sentence is outside the quote, a day taken from the dateline, and one new process phrase ('the campaign window the Battle Theatre models') that the QC-15 word list does not contain.

Four lines whose quote is the label of another row of a scrambled table (QC-15 'watch class a': cs-pickett:0086, cs-hood:0072, cs-rodes:0116, cs-art-2c:0108) are carried as borderline, not as defects, as QC-15 did; the values of all four are right on the scan. In the main sample three of them; in stratum (a) one.

## What was checked and found right

Of the 96 image_row lines and 85 more ocr_corrected/image_read lines in the 711 (181 lines whose figures rest on a scan), 103 were rendered and read on the scan or crop; every row read agrees with its value (no wrong digit among them). The 47 image_read crops were read: all 47 corrections are the printed readings. The OCR-corrected ordinals and names read from the scan (us-1c:0039 '2d' Wisconsin, cs-cav:0042 '2d' Virginia, the four OR27-2 p.283 Barksdale/Wofford names of the image_read crops) are right. QC-15 repairs that fell in the sample held (cs-hood:0148, cs-cav:0184 Graham Jr.).

## Not read, or read less than fully

- Three lines of the table of the Pennsylvania commission (PA1B p.173: us-cav:0261, 0262, 0264) are image_row lines of a state volume whose scan is not held here; their figures were not checked on the scan (the AG-return arithmetic in the notes agrees).
- 37 image_row lines were not rendered for their own row: the page had been rendered for a sibling row, or the OCR text agrees with the value and the identity of the row holds (cs-art-1c:0072, cs-pickett:0111, cs-cav:0155, us-6c:0190, 0191, 0196, us-11c:0161, us-12c:0135, 0139, 0160, us-5c:0167, us-art-corps:0300 and the Rodes/Johnson/Early/McLaws/Hood abstract rows whose page was read for another row); three of the 37 are the state-volume rows above.
- Other readers' work: none. A second independent reader of the 697 lines passed as 'ok' was not done.
- The population-wide counts for the new classes (documented lines with unit_id null: 97; other quotes with 'yesterday': us-1c:0133, us-2c-2d3d:0158, 0164) were counted, not read.

## Watch list (14 lines kept OK with a watch; `watch-list.json`)

Group roster lines of musicians whose detail gives one regiment's strength without naming it (army-hq:0196, 0223); badge lines whose as_of is the day of the next sentence (us-1c:0229, 0235, stated in the note) or whose quote describes the monument (us-2c-1d:0315); 'nearly 400' carried as 400 without a hedge field (us-1c:0170); a three-figure sentence assigned to two regiments (cs-cav:0203, declared); us-1c:0450 (documented line whose day rests on an anchor 5,300 characters away); the designation 'Andrews' battalion' that the table does not print (cs-art-2c:0015, declared); us-2c-2d3d:0327 (1863 brigade as place of a statement of 1862); three PA1B table rows (see above).

## Proposed corrections

`dispositions.json`: id, group, class, what is wrong, proposed correction with the source passage (offsets of the held text), second-reader verdict, the samples the line is in. Nothing was applied.
