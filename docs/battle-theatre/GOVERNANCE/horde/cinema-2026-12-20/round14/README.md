# Round 14 evidence (2026-12-22)

Software GL (SwiftShader, system Chrome headless), 1440 x 900, thresholds unchanged, nothing deployed. The machine is shared (two job slots under `tools/horde/bench.sh`, four vCPUs, other lanes): round 13's Q05 and dense Q04 held both slots until 09:30, then the cache fill for the new S* took them, so every browser job of this round waited for a slot (the frames of a batch came one to two hours after they were asked for). Real-GPU confirmation and the listening review are owed. Decisions DEC-CIN14-1 to DEC-CIN14-9 (`decision_log.md`), critique `../../CINEMA-CRITIQUE-2026-12-20.md` "Round 14", register proposal `../../../register/proposed/cinema14/`.

## What is in the folders

- `gates/`: `run-gates14.sh` (cache fill, Q03, Q23, Q06, the Q10 spec), `run-gates14-slow.sh` (Q05 and the dense Q04), `finish14.sh` (item differences against round 13, compress, commit, push), `pipeline.log`, `pipeline-slow.log`, `warm0.log`, `warm1.log`, `node-suite14.py`/`.jsonl`, `item-diff.py`, `item-diff*.txt`, `mem/gates.jsonl`, `q03|q23|q06|q05|q04/` (the outputs, `--out`: the committed `gate_results` are never written). The outputs of round 13's own Q05, dense Q04 and Q10 are in `../round13/gates/` (committed by that round's `finish13.sh`).
- `blotch/`, `blotch-b/`, `blotch-c/`, `blotch-d/`: how the pale patches of the fields were found (section 2 below).
- `critique/` (the first pass: stars, marks, plates, dusk shot), `critique-b/` (the second, with the two look changes that were then reverted: not the cause), `critique-c/` (the final tree's frames, each looked at), each with `render.log` and `stats.json`.
- `webgpu/`: the probes (`t3` to `t7`), see section 3.
- `night/`: the 12 darkest minutes measured again after the star change (`night-stars-after.jsonl`) and on the final tree (`night-final-a.jsonl`), the continued scan of the 1,395 minutes predicted under 33.75 (`night-dark14.jsonl`, `list-1395.txt`, `run-night-r14.sh`, `driver-dark14.log`, `scan.log`).

## Results

### 1. Round 13's Q05 and dense Q04, finished this round (tree HEAD 91cb9491, S\* of 15,515 scenarios)

| Gate | Verdict | Items | Earlier | Differences | Peak memory | Time |
|---|---|---|---|---|---|---|
| Q05 over the whole of S\* | FAIL | 10,845: PASS 10,344, FAIL 4, BLOCKED-INPUT 497 | round 11: 6,995 items, 6,494 / 4 / 497 | 0 verdict differences among the common items; 3,964 new items; the 4 FAILs are the same (Q05.5 gun-piece, limber, caisson; the factorisation) | 2,076 MB | 7,646 s |
| Q04 dense over the whole of S\* | FAIL | 6,270: PASS 6,269, FAIL 1 | round 9: 5,120 items, 5,119 / 1 | the FAIL is the factorisation item | 2,232 MB | 11,567 s |

Committed by round 13's `finish13.sh` (`../round13/gates/`). The Q10 spec of that script ran at 09:30 on the tree of this round (not on round 13's): PASS, 10 of 10 night frames, lowest mean 31.94.

### 2. The final tree (S\* = 46,331 scenarios in 16 interaction groups; the group of C-005, C-007, C-021, C-030 and CF-GUN-WASH-3JUL holds 46,200)

| Gate | Verdict | Items | Round 13 | Differences | Peak memory | Time |
|---|---|---|---|---|---|---|
| Q03 | FAIL | 1,423: PASS 965, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1 | the same | 0 verdict, 0 reason differences | 273 MB | 96 s |
| Q23 | FAIL | 108: PASS 81, FAIL 19, NOT-RUN 2, N/A 6 | the same | 0, 0 | 252 MB | 14 s |
| Q06 over the whole of S\* | FAIL | 9,708: PASS 9,580, FAIL 114, N/A 14 | 9,699: 9,570 / 115 / 14 | 1 verdict difference: `Q06/S*/factorisation` FAIL to PASS; item ids of the grown scenario set differ (87 only in round 13, 96 only now; no FAIL is new) | 3,715 MB (cap 6,000) | 150 s |
| Q10 (`sky.spec.mjs`) | PASS | 10 of 10 night frames, lowest mean 31.94 (floor 24) | round 13's file: PASS 31.94 | exit 0, run twice (09:30 and 12:30) | | 79 min |
| Q05 and the dense Q04 | RUNNING since 13:48 (`gates/pipeline-slow.log`): nothing is claimed; `finish14b.sh --slow` commits their outputs and item differences against round 13's when the log ends with `done` | | | | | |

Item differences: `gates/item-diff.txt`. Cache: 181 blocks, filled in 2 h 55 min on two slots (`warm0.log`, `warm1.log`, `warm1r.log`: a third process worked from the other end of part 1). Node suite on the tree: 111 files, 2,145 tests, 2,142 pass, 3 skipped, 0 fail (`gates/node-suite14.jsonl`). Mutation: 9 of 9 killed (`mutation14.log`). `check_governance.py` ok; `copy_audit.py --pack` 0 blocking hits. Not changed after the cache was filled: every file under `app/src`, the gate library and the inputs; the one source change still owed (the WebGPU chip text, `chip-webgpu.diff`) would change the cache key (it is keyed by every source file) and is to be applied when the slow gates are done.

### 3. Q06 factorisation (DEC-CIN14-1)

The factorisation FAIL of Q04, Q05 and Q06 had one cause: the eight gun-fire conflicts and any conflict of the infantry fire record change the fire windows of 15 units and were not in `unitDeps`. `unitDeps` now reads the `conflict` of every window of `gunRecord` and `infantryRecord` that names the unit (`tests/q456-deps14.test.mjs`). The check is not weakened and S\* is not cut. The three Q05.5 speed-class FAILs (gun-piece 3.802, limber 4.350, caisson 4.214 m/s against the foot bound 2.515 m/s: no documented range of movement) have another cause and are untouched: a source for the march rates of field artillery is owed (not searched this round).

### 4. The pale patches and the road slab (DEC-CIN14-3)

`blotch/`: the frame `mass-cemetery-ridge` drawn with the overlay off (1) and the ground cover off (2: the terrain under it is a pale beige-grey, the modern aerial). `blotch-b/probe.json`: the patches at pixels (790, 615) and (915, 595) lie inside the hay field V-0301, whose outline contains them and whose coverage raster is 255 there. `blotch-c/mask.jpg`: with the decal's output replaced by masks the patches are not decal pixels at all: the terrain shows through. `blotch-d/lift4-mass.jpg`: with the decal lifted four times higher the patches are gone and the field is continuous; `lift4-close.jpg`: the "road slab" of `day-close-front` (a 50 m wide grey ground under 40 men; roads are 3 to 6.5 m wide) is NOT removed by lift alone. Cause: the ground cover is a plane per 40 m square, lifted 0.03 m + 0.0011 m per metre over the height field at its corners; the terrain is the height field: 5 percent of the ground lies more than 0.6 m above the plane of its square, 1 percent more than 1.3 m (measured in `tests/vegetation-shell.test.mjs`). Fix: 12 m squares (694,073 triangles from 147,623; 95 percent of the ground within 0.14 m of its plane) and a lift by the curvature of the ground. `critique-c/mass-cemetery-ridge.jpg`, `pk-1520-wall.jpg`, `day-close-front.jpg`: patches and slab gone (the grey slab was the terrain; the road is the narrow ribbon at the left of `day-close-front.jpg`). The base lift and curvature factor were tuned (0.05 m, 0.9) after the last frames of these pictures were looked at; specks of 1 to 2 m remained in `pk-1520-wall.jpg` before; not looked at again. `critique-b/` holds the frames of the pass with the two reverted colour changes.

### 5. WebGPU (DEC-CIN14-7)

`webgpu/t3` (the product): device requested at 7.8 s, canvas configured, lost "A valid external Instance reference no longer exists" at the first submit (29.1 s; 1 submit, 39 textures, 73 buffers, 342 MB requested). `t4` (no product code): a device survives 22 s of a blocked main thread, of waiting, of blocking in slices. `t5` (no product code): a clear pass into an off-screen texture is read back correctly; the first or second frame into a configured canvas loses the device ("Device was destroyed") within 20 to 70 ms, with `rgba8unorm` and `rgba16float`: the software adapter's canvas presentation. `t6`: with `configure` and `getCurrentTexture` replaced in the page by an ordinary texture (the product untouched) the product on `api=webgpu` draws terrain, men, units, structures, smoke, distant fires and flags (`webgpu-readback.jpg`); no vegetation (WebGL2 only; the on-picture chip still says "shown": `chip-webgpu.diff`). `t7`: headed Chrome under Xvfb with `--use-vulkan=swiftshader --disable-vulkan-surface` (set H5 of the earlier lane's `xvfb-probe`): the real canvas is shown with 3D and men (`mass-cemetery-ridge.jpg`, `day-close-front.jpg`). Owed on a real GPU: frame time and the look.

### 6. Night (DEC-CIN14-4)

After the star change the 12 darkest measured minutes of round 13 were measured again: 0.00 to -0.03 (`night/night-stars-after.jsonl`), and again on the final tree (`night-final-a.jsonl`): the same; darkest 56392 = 29.35, margin 5.35. The scan of the 1,395 minutes predicted under 33.75 runs on a frozen copy of the tree (`run-night-r14.sh`, resumable, table committed by chunk): see `night/night-dark14.jsonl` for the minutes measured so far (the line count at the last commit); the refit and the rest are not done, and no minute is claimed that is not in a table.
