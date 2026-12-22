# Infantry fire record, 2026-12-21 (DEC-INFFIRE-1 to 6, delegated under DEC-DELEG-K; EG-INFFIRE-01 to 10)

Task: build the infantry fire record the way the gun fire record was built (K8, K9), integrate it with the layer, test it, show it in frames. Round 7 finding G7: the real layer had no infantry fire event, so infantry never fired in the film view.

## 1. What was built

| piece | file |
|---|---|
| rules of reading (verbs, clocks, day, subject; one rule set for every report) | `tools/bt/infantry_fire_extract.py` |
| review of the candidates (ACCEPT by quote prefix, ADD by hand with a verbatim quote, REJECTED_READ with the reason), cartridge lines | `tools/bt/infantry_fire_review.py` |
| generator with `--check` | `tools/bt/build_infantry_record.py` |
| the record | `docs/battle-theatre/app/data/infantry-fire-record.json` |
| the layer (`fire` / `stand` events tagged OR27-INF, tier and window id; `infantryFireWindows`, `infantryGapOf`) | `app/src/history/real.mjs`, `fire-windows.mjs` (a dawn window may carry a printed end) |
| the crowd plan (pace, stock, spread, volley) | `app/src/crowd/anim.mjs` |
| scenario panel conflicts | `app/src/data.mjs` |
| tests | `app/tests/infantry-fire-record.test.mjs` (7), `infantry-fire-layer.test.mjs` (14), `tests/governance/test_infantry_record.py` (19) |
| frames | `app/tests/infantry-fire-shots.mjs`, `horde/infantry-fire-2026-12-21/frames*/` |
| mutation check | `tools/bt/mutation_infantry_fire.py`, `horde/infantry-fire-2026-12-21/mutation.log`, `mutation.json` |
| register | `tools/bt/register_infantry_fire.py`: EG-INFFIRE-01 to 10 |

Reading: the 401 reports of regiments (266), brigades (72), divisions (2) and corps (61) of the Official Records vol. 27 parts 1 and 2 (series main). The rules found 92 candidate sentences (a fire verb of the lexicon: opened fire, engaged, ceased firing, fired by volley, fixed bayonets, charged, ammunition exhausted, fell back or was relieved, continued firing; a clock within 90 characters and no semicolon away; a day fixed by the report; a subject that is the author's unit or a named regiment, never the enemy or artillery). A candidate is not an event until it is read in its report (21 accepted) or written in by hand with its verbatim quote (25 added: an elided subject, an hour with no meridian, a start that is the clock of the sentence before). The automatic day was wrong in about one candidate in five (a diary entry of a later date, a narrative that runs on past midnight, a brigade commander who is also a regiment's colonel), so nothing enters the record by the rules alone. Every quote is found again by `or27_find.verify` at its raw offsets; the builder stops if one is not.

## 2. Counts (the record as built)

- **Units with a documented window: 13 regiments of the 411 on the field in the roster** (all Union): 15 windows, 27 sources. By tier of the window: documented 1 (the 5th Michigan, 2 July 16:30 to 18:30: "I opened fire from the battalion reserve about 4.30 p. m." and "We continued firing until 6.30 p. m.", Pulford, R155), inferred 7, plausible-procedural 7 (the end is a bound or the dusk convention). By day: 2 July 6, 3 July 9. Start tiers: documented 1, inferred 14; end tiers: documented 2, inferred 6, plausible-procedural 7.
- Windows played in the layer: **13 of 15, by 11 regiments**. The 70th New York and the 1st Massachusetts (Third Corps) are `not_drawn` in the layer and their windows are recorded and not played (EG-INFFIRE-10).
- **Conflicts: 0 between windows** (no regiment has two reports that each print a start and an end); **1 between events**: the 83rd Pennsylvania's relief on 3 July, 10 a. m. (Woodward R201) against about 9 a. m. (Lamont R202), no window to choose between (EG-INFFIRE-05). The mechanism (selectable alternatives, unset choice = the rule `range_end` of C-028, no report picked, the default view logged PENDING OWNER) is the guns' function and is tested with constructed alternatives.
- **Gaps: 398 regiments with no window**, each with its search log in the record `gaps`: 181 own report read and no clocked fire event of the regiment; 116 no report of the regiment and none of its brigade among the reports read; 86 no report of its own (the brigade's was read, no brigade statement built); 13 an end without a start; 2 a start without an end. Registered by kind in EG-INFFIRE-02, -03, -06 with the per-regiment table (reports read, sentences, sentences with a fire verb, with a verb and a clock).
- Cartridge lines (documented, per man): 5 (111th Pennsylvania "We expended 160 rounds to the man", 13th Vermont about 10, 60 rounds supplied: Wister, Dana, Newton).
- Reviewed and not used: 9 passages with the reason (e.g. the Second Massachusetts' "Firing was kept up until 5.30 o'clock", whose digits the OCR may misread and whose scan is not held).

## 3. Layer and crowd behaviour

- `fire` at the window start and `stand` at its end for a drawn regiment, tagged `OR27-INF` with the tier of each end and the window id. A window before the unit enters or after it leaves plays nothing and says so (tested with constructed windows); a window that begins inside a march waits for the march to end; a march of the layer inside a window interrupts the fire and the fire resumes where the unit stands (`resumed`); a placement clause activity inside a window does not play over the fire. A regiment with no window never fires (tested over every infantry event of the real layer).
- Pace: at will, 20 to 30 s a round (2 to 3 a minute), inside the training standard of three a minute of the manuals held (Casey 1862 `drill_infantry.json` INF-RATE-01, Hardee 1855 `drill_hardee.json`), plausible-procedural, marked on the plan. Never faster than three a minute in any minute (tested for the real windows and a short constructed one).
- Stock: the Union cartridge box 40 (`kit/kit_specs.json`; Ordnance Manual 1861 ORD-OM-ROUNDS-SMALL, the "40" an OCR reading of "10", confidence medium), the Confederate lower figure of 30 to 40; the unit's own printed expenditure where there is one (111th Pennsylvania 160). **Spread**: where the stock would be spent before the window ends, every cycle is multiplied by f = playable seconds / (stock x 20 s) so that the stock lasts the window (found in the first frames, section 5).
- Smoke and sound: no new code. Every round of the plan is a `fire` event of the animation bus; the effects host draws smoke for it and the audio planner delays its report by distance / speed of sound (tested: 900 m, 2.6 s; fire events with `long_arm`; smoke sprites exist).
- One soldier, one figure: the plan has n = the drawn strength (5th Michigan 283); nothing is sampled or capped.

## 4. Tests and gates

- Node: `infantry-fire-record.test.mjs` 7, `infantry-fire-layer.test.mjs` 14 (all written red first against the code before `real.mjs`, `fire-windows.mjs` and `anim.mjs` read the record: 9 of 9 failed), Python `test_infantry_record.py` 19, `check` mode of the generator. The whole app suite (`node --test tests/*.test.mjs`, 1,889 results) passes except `timeline-overlay.test.mjs` "the seeded, unverified pill is only for rows the seed file still has unverified": **it fails the same on a clean worktree of HEAD without my files** (not from this lane).
- Mutation check of the new code: **40 mutants, 39 killed, 1 survivor**; the survivor, "a spent stock keeps a plan", is equivalent (with the spread the stock is never spent before a window ends). First pass 39 mutants, 28 killed, 8 survivors, 3 not applied; each survivor named a branch the real record does not reach and got a test with constructed events (window after the unit left, window inside a march, clause inside a window, brigade rule, two starts of one clock, end not after start, spread); three patterns that did not apply were fixed. `mutation-first-pass.log` and `mutation.log` are both kept.
- Q03: 1,408 items, PASS 950, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1; **0 item differences** against a clean worktree of HEAD before the layer code (`gates/item-diff.json`; measured on the final tree).
- Q10 gate `sky.spec.mjs` (`tools/horde/bench.sh node --test`): **PASS 7 of 7** (log `gates/q10-run.log`) on the tree before the spread patch; the re-run on the final tree is noted in section 7.
- Q23: 108 items, PASS 81, FAIL 19, NOT-RUN 2, N/A 6, **0 verdict differences**; one item (`layer.events`) has 27 more members (the new events, all with a tier: `failing 0`).
- Q14: 576 items without the infantry record (PASS 493, COVERED 11, FAIL 53, BLOCKED-INPUT 19) against 590 with it (PASS 493, **COVERED 25**, FAIL 53, BLOCKED-INPUT 19): **no verdict changed; 14 new Q14.4 items** (one per infantry plan: "within the plan's typical figure (3) but no maximum is documented (W.1 gap); covered by an L3 register entry"), COVERED, not PASS: the product cannot say more than the musket's maximum is not documented. Both measured on this tree (the record file moved aside for the baseline), not on a worktree, because a worktree lacks the manuals' OCR (174 NOT-RUN items there).
- `check_governance.py`: ok. Copy audit: see section 7.

## 5. The frames (software GL, 1440 x 900; real-GPU look owed)

`frames/` is the first pass (before the spread), `frames-after/` the pass after it. Read by eye:

1. `five-mi-before` (2 July 16:20): control. The 5th Michigan is a column on the march; no fire. Correct.
2. `five-mi-fire-close` (16:40, 55 m, first pass): the line stands in a long strip beside the 40th New York and the 3rd Maine; white haze hangs over its left half and a second cloud at the right end. It reads as a firing line.
3. `five-mi-fire-side` (16:45, 90 m): one small cloud at the left end of a thin strip; at this distance the firing line cannot be told from a standing line except by that cloud. **Wrong-looking**: musket smoke is faint beyond about 60 m.
4. `five-mi-fire-wide` (16:50, 260 m up): no smoke and no visible fire; the Third Corps lines are strips among the trees. **Wrong-looking**: nothing marks the regiment as firing at film height.
5. `seven-mi-fire` (17:10, 7th Michigan, first pass): the regiment stands in line with **no smoke near it**; the grey column in the distance is artillery. The 7th Michigan's window runs 16:00 to 19:32 and at 17:10 the 40 rounds of the box were already spent: the line is idle. This and frame 10 were the reason for the spread.
6. `seven-mi-after` (19:50): control after the window: stands. Correct.
7. `culps-0430` (3 July 04:30, 111th Pennsylvania, 29th Pennsylvania, 109th Pennsylvania, 5th and 7th Ohio): the lines are drawn as long strips under a dim sky, **several cross each other at odd angles** (the 111th Pennsylvania, the 5th and the 7th Ohio meet in the middle of the frame): a placement result of the layer, not of this lane (EG-INFFIRE-10). No smoke visible in the dim light.
8. `culps-1005` (3 July 10:05, 29th Ohio): a grey haze over the line at the 29th Ohio; a tree crown fills the right half of the frame (the camera is inside the wood).
9. `culps-line` (06:00, 240 m up): the oak canopy hides the lines of the 12th Corps; no fire, no smoke. As the woods of Culp's Hill were: the film height cannot show this fight.
10. `five-mi-ground` (17:05, 22 m, first pass): the men stand upright with their pieces at the shoulder, **not in the firing cycle**: the stock of the box is spent (idle for 100 of the 120 minutes of the window, which says the opposite of the report). **Fixed by the spread**; `frames-after/five-mi-ground` shows the same minute afterwards: the men are in different phases of the load and fire cycle (arms raised, hands to the face, pieces at the ready), one cloud at the end of the line, a flag in the line.
11. `frames-after/five-mi-fire-close` (16:40, 55 m): **much less haze than the first pass**: the spread puts a man's round every three minutes instead of every 25 s, so the line is quieter. This is the cost of the spread: the pace is procedural either way (EG-INFFIRE-07), and which one the owner wants (a burst of fire and then silence, an even slow fire, or fire in bouts) is open.
12. `frames-after/five-mi-ground-front` (17:05, 40 m, from the front, 3 m high): the camera sits inside the unit's ground plate: a translucent violet rectangle covers the lower half of the frame and the men behind it are not readable. A film-view artefact of the unit plate for low cameras, not caused by this lane (recorded, not fixed).

What looks wrong, in order: (a) at 90 m and more a firing regiment is not distinguishable from a standing one; the smoke is the only sign and it is faint; there is no muzzle flash at this distance; (b) the spread makes the line quiet; (c) the film height hides the woods fights; (d) the placements of the 12th Corps lines cross; (e) the plate hides the men for a low front camera; (f) the tier of the fire is on the activity event and the card, not on the per-man mark (the mark is the tier of the position).

## 6. What stays open

- Real-GPU look and the listening review of the smoke and the delayed report: owed (software GL, no audio device).
- The sources not read for infantry fire: Part 3, the regimental and state histories of the library (tier 3, inferred at best; no segmentation by regiment), Bachelder (EG-INFFIRE-08). The scans of the OCR pages are not held, so a digit cannot be checked against the page.
- Confederate infantry: no window. Two Confederate events are in the record (the 32nd North Carolina's fall back about 5 p. m. on 1 July, the 5th Alabama Battalion's opening of fire at daybreak on 3 July) and neither has its other end; the other Confederate reports read print no clocked start and end of a regiment's fire that survived the review (several print "until dark" or "until 12 o'clock at night" with no start).
- Brigade statements (rule P3, inferred for the regiments of a brigade with no window): the rule is built and tested with constructed events; the record holds none, because the brigade reports read print no brigade statement with both a start and an end (the brigade of a regiment that is also its colonel's report, e.g. R044 and R246, is not separable).
- Resupply (reports print it), the pace in bouts, the owner's default view of the conflicts (PENDING OWNER).
