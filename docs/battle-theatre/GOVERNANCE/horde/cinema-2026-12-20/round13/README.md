# Round 13 evidence (2026-12-22)

Software GL (SwiftShader, system Chrome headless), 1440 x 900, thresholds unchanged, nothing deployed. The machine was shared with other lanes (evidence checkers, OCR; load 7 to 9 on 4 vCPUs): every frame took 1 to 3 minutes, the cache fill 51 minutes. Real-GPU confirmation and the listening review are owed. Decisions DEC-CIN13-1 to DEC-CIN13-9 (`decision_log.md`), critique `../../CINEMA-CRITIQUE-2026-12-20.md` "Round 13", register proposal `../../../register/proposed/cinema13/`.

## What is in the folders

- `gates/`: `run-gates13.sh` (the order), `pipeline.log`, `warm0.log`, `warm0r.log`, `warm1.log` (the behaviour cache fill), `q03|q23|q06|q05|q04/` (the gate outputs, `--out`: the committed `gate_results` are never written), `q10-sky-spec.log`, `item-diff.txt` (verdicts against round 11; the dense Q04 against round 9's, the last complete one), `mem/gates.jsonl` (peak memory and time of every job, from `tools/horde/memcap.py`), `equiv/` (old library against new on the same scenarios: `q06-equiv.txt`, `q04-equiv.txt`), `equiv13.py`, `node-suite13.py` and `node-suite13.jsonl` (the node suite in chunks, one process per test file), `finish13.sh`.
- `critique/`: 16 frames (the charge from behind the line, from the Union line, wide, at the wall; the mass shots; night; the round-10 list: day close, dusk, night, rain, wide, smoke, Culp's Hill, firing line) with `render.log`; `critique/*-nooverlay.jpg` is the same frame with the 2D overlay hidden.
- `webgpu/`: the WebGPU attempt (`pk-1507-from-seminary.jpg`: no 3D; `B/`, `D/` stats of two other flag sets, their frames were identical and deleted), `probe-flagsets.mjs`, `stats.json`.
- `night/`: the scan continued: `night-dark13.jsonl` (the 200 minutes predicted darkest and not yet measured, measured at full resolution), `night-dark13b.jsonl` (the next chunk), `model13.json` (refit), `dark-list-*.txt`, `run-night-r13.sh`, `driver-*.log`, `scan.log`, `mem.jsonl`.
- `mutate13.py`, `mutation13.log`: 11 mutants of the Round 13 code and tests, 11 killed.

## Results

### Gates on the final tree (`--out` under `tools/horde/bench.sh` and `memcap.py`; nothing written to `gate_results`)

The tree: HEAD 89e01317 plus the documents of later commits (no source or data file changed after the cache was filled: the cache key is the content of every source and input file, and Q03, Q23, Q06 and Q05 read the same tree). S\* = 15,515 scenarios in 18 interaction groups (the group {C-005, C-007, C-021, C-030} holds 15,399); the behaviour cache was filled once (`warm*.log`, 61 blocks, 51 minutes) and read by the gates.

| Gate | Verdict | Items | Round 11 | Differences | Peak memory | Time |
|---|---|---|---|---|---|---|
| Q03 | FAIL | 1,423: PASS 965, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1 | 950 / 453 / 3 (1,408 items) | 0 verdict differences; 15 new items (Pickett's regiments) PASS | 267 MB | 126 s |
| Q23 | FAIL | 108: PASS 81, FAIL 19, NOT-RUN 2, N/A 6 | 81 / 19 | 0 verdict differences; 4 reasons differ (member counts of the tier checks) | 238 MB | 14 s |
| Q06 over the whole of S* | FAIL | 9,699: PASS 9,570, FAIL 115, N/A 14, NOT-RUN 0 | 5,790 / 130 (5,934 items) | 0 verdict differences among the common items; 15 items of the round-11 list are gone (the 15 regiments of Pickett's division FAILed as undrawn, they are drawn now), 3,780 new items; FAIL 130 to 115 | 1,873 MB (node and judge, cap 6,000) | 110 s |
| Q05 over the whole of S* | NOT FINISHED when this was committed: started 05:35 (node at 1.6 GB after one hour of CPU); the output and its item differences are committed by `gates/finish13.sh` into `gates/q05/` | | 6,494 / 4 / 497 (BLOCKED-INPUT) | | node 1.7 GB | |
| Q04 dense over the whole of S* | NOT FINISHED when this was committed: started 06:17 beside Q05 (node at 1.5 GB after 20 minutes of CPU); as above into `gates/q04/` | | 5,119 / 1 | | node 1.5 GB | |
| Q10 (`sky.spec.mjs`) | NOT RUN: it is the last step of the pipeline (`run-gates13b.sh`) | | | | | |

Nothing is claimed for Q05, the dense Q04 and the Q10 spec on this tree until `gates/pipeline.log` ends with `done` and `finish13.sh` has committed their outputs. What changed against round 12: the three heavy gates run over the whole of S* at all (round 12: killed at 4.2 to 4.7 GB after 73, 119 and 174 minutes); Q06 took 110 s and 1.9 GB.

**Q06 `S*/factorisation` is FAIL (one of the 115), and was in round 11:** `unitDeps` (q456_lib.mjs) lists a unit's dependencies from its arrival gate and its legs; the eight gun-fire conflicts (`CF-GUN-*`, linked into the layer by the gun-fire record of 20 December) change the fire windows of 14 artillery units (e.g. `us-1c-art-1nyl` and `us-1c-art-1pab` under `CF-GUN-1C-2JUL-DUEL=own`) and are not in that list, so the gate reports units that change "without depending on a conflict the scenario varies". The joint check (the four named scenarios against the product of the groups) has 0 mismatches. NOT changed: adding the conflicts to the declared dependencies would make the check weaker by the gate's own definition (GATE-SPEC 1.5), a decision for the owner or the gate's reviewer; registered in the proposal `cinema13`.

The other 114 FAILs of Q06 are Q06.3, "the layer does not draw unit X: it has no path at all": the 93 units that are registered open gaps and not drawn (`../round12/unplaced/UNPLACED-108.md`, unchanged: Wofford's six and Semmes's four need a label order that no held report gives; the rest are routes the repository cannot place, cavalry with no documented road, roads outside the loaded ground) and 21 units the layer shows only where their road leaves the loaded ground (Neill's and Wheaton's brigades of the 6th Corps, Hampton's and Merritt's cavalry); each with its reason on its card.

### Equivalence of the gate library (`gates/equiv/`)

Old library (HEAD 699d521b, every scenario's full hash map kept) against the new one (delta hashes, stored behaviours), same tree, same scenarios: Q06 over 166 scenarios of S*: the node dump has 0 differences (wall clock and the list of files read apart) and the judge's 7,123 items have 0 verdict and 0 reason differences; Q04 (coarse grid, five named scenarios): 0 dump differences, 2,738 items, 0 verdict and 0 reason differences.

### Node suite and mutation

110 test files in chunks: 2,139 tests, 2,136 pass, 3 skipped, 0 fail (`gates/node-suite13.jsonl`). 11 of 11 mutants of the Round 13 code and tests killed (`mutation13.log`). `tests/q456-cache.test.mjs` is new (4 tests); `cinema12-reconstruction`, `overlay-marks` gained tests; `timeline-overlay`, `cinema8-trees` were repaired at their cause.

### Night (`night/`)

283 minutes measured at full resolution this round (the 200 predicted darkest and 83 of the next chunk): lowest mean 29.35 at minute 56392 (03:52 on 10 July): margin 5.35, none under 5. After the refit 836 minutes are measured (553 before) and 4,081 are not; the lowest estimate of an unmeasured one is 31.29, the model's leave-one-out maximum on dark minutes 4.83: 1,395 unmeasured minutes are predicted under 33.75 and stay open. The scan is resumable from the tables (`run-night-r13.sh`, `night-dark13b.jsonl`).

### Pickett (DEC-CIN13-1, -5)

The three brigades stand in echelon at the line of the Union position (Garnett on the label, Kemper 54.9 m and Armistead 66 m behind theirs, inside 90 percent of the labels' uncertainty); crossing pairs 15 to 14, cap untouched. Step-off 15:00 (C-030), arrival 15:12 to 15:17; the fences and halts are untimed in every held report and the fence state is a source conflict without a default, so none is drawn. Rodes's group at PO-56 is not moved (Rodes's own report puts his troops elsewhere than the plan's place; no coordinate is held): 7 of the 14 remaining pairs, marked unresolved.

### WebGPU, critique

`webgpu/` and the critique's section 3: no 3D scene on the software adapter under five flag sets; owed on a real GPU. The ten worst things of the frames are in the critique, section 2; two are fixed or lightened (the crossing at the wall, the plate weight at distance), the rest registered with their routes (smoke volume, G6 seams, far crowns, the pale blotches on the fields, the violet band of marks, WebGPU, stars, the firing pose, the road slab, the dusk shot).

### Far crowns (measured in the 16 frames, `critique/stats.json`; not changed)

Trees drawn per frame 6,821 to 29,018 (the dusk frame 0: it looks away from the ground), of which 85 to 99 percent are far crowns (`treesFar`: 6,561 to 28,686 per frame; near crowns 231 to 3,822), and 1.2 to 7.8 million tree triangles per frame (the wide frame `wide-angle-film`: 17,414 trees, 14,448 far, 6.35 M triangles; the rain frame 29,018 trees, 7.81 M triangles; `mass-charge` 6,821 trees, 1.20 M). The far crowns are the large share of the count and a small share of the triangles (the frames with few near crowns, `smoke-cannonade-film`, hold 28,686 far crowns in 4.53 M triangles; `rain-4jul-film`, with 3,822 near crowns, holds 7.81 M). The cost per frame was not timed on a GPU (the software renderer's frame time, 0.2 to 1.7 s in the renders' own probes, moved with the load of the shared machine and says nothing about the tree count). NOT improved this round (the far crown is lobed past 100 m since round 11); the measure is the baseline for a GPU frame-time budget.
