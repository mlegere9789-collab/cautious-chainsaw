# Round 15 evidence (2026-12-22)

Software GL (SwiftShader, system Chrome headless), 1440 x 900, thresholds unchanged, nothing deployed. The machine is shared (two job slots under `tools/horde/bench.sh`, four vCPUs, load 10 to 19 from other lanes): every browser and gate job of this round waited for a slot or ran at about a third of a core. Real-GPU confirmation and the listening review are owed. Decisions DEC-CIN15-1 to DEC-CIN15-9 (`decision_log.md`), critique `../../CINEMA-CRITIQUE-2026-12-20.md` "Round 15", proposed register entry `../../../register/proposed/cinema15/` (already on main).

## What is in the folders

- `frames-a/`: the first pass of the round's changes (the whole shot list, with the first version of the cover margin: the whole distance margin along the ray); `frames-b/` the second version (the final decal shader; partial: the job was stopped for the gate cache fill's slot); `frames-c/` the last pass (steep cover, dusk, smoke, night). `probe-rim/default/`: the pale-rim frames with the final margin. Each with `render.log` and `stats.json` (frames looked at one by one; round 14's are in `../round14/critique-c/`).
- `gates/`: `run-gates15.sh` (cache fill, Q03, Q23, Q06, the Q10 spec, then Q05 and the dense Q04 in chunks), `finish15.sh` (item differences, compress, commit, push from a separate worktree), logs and outputs as they arrive (`pipeline.log`, `pipeline-slow.log`, `warm0.log`, `warm1.log`, `q03|q23|q06|q05|q04/`, `mem/gates.jsonl`, `item-diff*.txt`), `node-suite15.py`.
- `mutate15.py`, `mutation15.log`; `wgsl-fx.log` (the smoke WGSL compiled by the browser's WebGPU, negative control).

## Results so far (see the end of this file for the gate counts when `finish15.sh` has written them)

| What | Result |
|---|---|
| Round 14's Q05 and dense Q04 over the 46,331 scenarios | NO RESULT: both killed at the 21,600 s limit of the node child (exit 3, 19:48 and 19:52); nothing is claimed; last measured: round 13's (15,515 scenarios) |
| New tests | 8 (vegetation-shell 2, overlay-marks 1, cinema15-smoke 2, cinema15-decal 2, cinema15-chip 1); the 36 test files that import the changed code: 346 tests, 0 fail once the changed file is committed (the one guard test, `cinema-trees`, compares mesh.mjs with the last commit) |
| Mutation (`mutate15.py`, on a frozen copy) | 10 of 10 killed (`mutation15.log`) |
| WGSL of the smoke renderer and compute pass | compiles in the browser's WebGPU, 0 messages; the negative control is refused (`wgsl-fx.log`) |
| Vegetation GLSL on a real GLES 3 context (Mesa llvmpipe) | `vegetation-glsl.py`: RESULT ok (run before the 0.3 curvature factor; run again at the end) |
| Ground cover mesh | 694,073 to 944,480 triangles (1.36 times); area kept to 1e-3; no T-junction (tested); 40 m from the eye the share of samples with ground more than 0.1 m above the cover 0.41 percent to 0.09; the share of cover lifted more than 0.5 m 13 percent to 9 |
| Q05.5 | proposed register entry and dated search log; no number invented; no check changed |

## Frames looked at (all by eye, one at a time)

- `mass-cemetery-ridge` (a, b): plates lighter, the ground between the ranks shows; the pale rims of the woodlot floors gone in b.
- `mass-charge` (a, probe-rim): rim gone with the final margin (crop against round 14's: the white line along the north edge of the floor and the dashes are gone).
- `pk-1520-wall` (a, b): a: two white ovals (the first margin version: worse at a grazing view); b: one speck of 4 pixels left (round 14: two).
- `pk-1512-from-angle` (a, b): specks gone (b).
- `smoke-cannonade-film`, `smoke-cannonade-high` (a): the column has a dark core and a lit side; from above a hazy bank, not a disc. Still a sprite cloud.
- `day-close-front` (a): no slab, the road is the narrow ribbon.
- `dusk-a/b/c/old` (a): `dusk-a` (120 m, 22 m up) shows the brigade's lines; the ground is the modern aerial photograph, smeared (open).
- `steep-cover-1/2` (a): on a 6 m scarp wedges of the terrain still show through the cover (a was the first version of the margin and the 0.9 curvature factor); `frames-c` has them with the final shader: see the critique.

## State of the gate pipeline when this file was written (22:30 UTC, 22 December)

Running detached from the private worktree `scratchpad/wt15` (frozen: its `app/src` is identical to the pushed tree): `gates/run-gates15.sh all` started 21:10; the cache fill had written about 25 and 20 of the 181 blocks at 250 s a block (machine load 10 to 19; two parts, a reverse process of part 0 is queued for when part 1 ends); then Q03, Q23, Q06, the Q10 spec, then Q05 and the dense Q04 in four chunks each (limit 24 h a chunk). `gates/finish15.sh fast|slow` waits for each phase, writes `item-diff*.txt` (round 14's outputs for Q03, Q23, Q06; round 13's for Q05 and Q04, because round 14's own runs left none), compresses, commits and pushes from `scratchpad/wtP`. `gates/after15.sh` then draws the frames of the steep scarps, dusk, smoke and night with the final shader (`frames-d/`) and runs the whole node suite on the final tree (`gates/node-suite15-summary.txt`). Until those commits exist NOTHING is claimed for the gates, the node suite on the final tree, or the Q10 spec on it.
