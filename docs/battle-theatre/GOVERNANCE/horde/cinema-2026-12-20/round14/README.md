# Round 14 evidence (2026-12-22)

Software GL (SwiftShader, system Chrome headless), 1440 x 900, thresholds unchanged, nothing deployed. The machine is shared (two job slots under `tools/horde/bench.sh`, four vCPUs, other lanes): round 13's Q05 and dense Q04 held both slots until 09:30, then the cache fill for the new S* took them, so every browser job of this round waited for a slot (the frames of a batch came one to two hours after they were asked for). Real-GPU confirmation and the listening review are owed. Decisions DEC-CIN14-1 to DEC-CIN14-9 (`decision_log.md`), critique `../../CINEMA-CRITIQUE-2026-12-20.md` "Round 14", register proposal `../../../register/proposed/cinema14/`.

## What is in the folders

- `gates/`: `run-gates14.sh` (cache fill, Q03, Q23, Q06, the Q10 spec), `run-gates14-slow.sh` (Q05 and the dense Q04), `finish14.sh` (item differences against round 13, compress, commit, push), `pipeline.log`, `pipeline-slow.log`, `warm0.log`, `warm1.log`, `node-suite14.py`/`.jsonl`, `item-diff.py`, `item-diff*.txt`, `mem/gates.jsonl`, `q03|q23|q06|q05|q04/` (the outputs, `--out`: the committed `gate_results` are never written). The outputs of round 13's own Q05, dense Q04 and Q10 are in `../round13/gates/` (committed by that round's `finish13.sh`).
- `blotch/`, `blotch-b/`, `blotch-c/`, `blotch-d/`: how the pale patches of the fields were found (section 2 below).
- `critique/` (the first pass: stars, marks, plates, dusk shot), `critique-b/` (the second, with the two look changes that were then reverted: not the cause), `critique-c/` (the final tree's frames, each looked at), each with `render.log` and `stats.json`.
- `webgpu/`: the probes (`t3` to `t7`), see section 3.
- `night/`: the 12 darkest minutes measured again after the star change (`night-stars-after.jsonl`) and on the final tree (`night-final-a.jsonl`), the continued scan of the 1,395 minutes predicted under 33.75 (`night-dark14.jsonl`, `list-1395.txt`, `run-night-r14.sh`, `driver-dark14.log`, `scan.log`).

## Results

### 1. The gates of round 13 on the tree HEAD 91cb9491 (the tree this round started from), finished this round

| Gate | Verdict | Items | Round 11 / round 9 | Differences | Peak memory | Time |
|---|---|---|---|---|---|---|
| Q05 over the whole of S* (15,515) | FAIL | 10,845: PASS 10,344, FAIL 4, BLOCKED-INPUT 497 | Q05 round 11: 6,995 items, 6,494 / 4 / 497 | 0 verdict differences among the common items; 3,964 new items; the 4 FAILs are the same (the three speed classes gun-piece, limber, caisson: Q05.5, and the factorisation) | 2,076 MB | 7,646 s |
| Q04 dense over the whole of S* | FAIL | 6,270: PASS 6,269, FAIL 1 | round 9: 5,120 items, 5,119 / 1 | the one FAIL is the factorisation item | 2,232 MB | 11,567 s |

(The `finish13.sh` of round 13 compresses and commits these with the item differences; the Q10 line of round 13's `q10-sky-spec.log` was run at 09:30 on the tree of this round, not on round 13's: see 4.)

### 2. Q06 factorisation: unitDeps made truthful (DEC-CIN14-1)

The factorisation FAIL of Q04, Q05 and Q06 had one cause: the eight gun-fire conflicts (`CF-GUN-*`) and any conflict of the infantry fire record change the fire windows of 15 units and were not in `unitDeps`. The check was right; the list was incomplete. `unitDeps` now reads the `conflict` of every window of `gunRecord` and `infantryRecord` that names the unit (`tests/q456-deps14.test.mjs`: every window's conflict is in each named unit's list; and measured on the layer: for every linked conflict and every option, every unit whose behaviour changes has that conflict in its list). The check is not weakened. The group {C-005, C-007, C-021, C-030} joins `CF-GUN-WASH-3JUL` (a unit depends on both): 46,200 scenarios from 15,399; S* is 46,342 (from 15,515), 181 blocks of the behaviour cache. The three speed-class FAILs of Q05.5 (gun-piece 3.802, limber 4.350, caisson 4.214 m/s against the foot bound 2.515 m/s: no documented range of movement for them) have another cause and are untouched: a source for the march rates of limbers and caissons is owed (the plan gives none; the manual of field artillery has not been read in this repository).

Final tree gate results (S* = 46,342): see `gates/` and the critique, section 4. Nothing is claimed here that `gates/pipeline.log` does not show.

### 3. The pale patches and the road slab (the largest find of the round, DEC-CIN14-3)

`blotch/`: the frame `mass-cemetery-ridge` drawn with the overlay off (1), the ground cover off (2: the terrain under it is a pale beige-grey, the modern aerial), the apron, the feather and the vegetation off (3 to 5). `blotch-b/probe.json`: the patches at pixels (790, 615) and (915, 595) lie inside the hay field V-0301, whose outline contains them and whose coverage raster is 255 there. `blotch-c/mask.jpg`: the decal drawn as masks: the patches are not decal pixels at all (pale, not black or red): the terrain shows through. `blotch-d/lift4-mass.jpg`: with the decal lifted four times higher the patches are gone and the field is continuous, and `lift4-close.jpg`: the "road slab" of `day-close-front` (a 50 m wide grey ground under 40 men) is not a road (the roads are 3 to 6.5 m wide) and is not fixed by it alone. Cause: the ground cover is a plane per 40 m square lifted over the height field at its vertices by 0.03 m + 0.0011 m per metre; the terrain the renderer draws is the height field itself, so a swell inside a square rose through the cover. Measured over the central 3.6 km (`tests/vegetation-shell.test.mjs`, round 14 test): 5 percent of the ground more than 0.6 m above the plane of its square, 1 percent more than 1.3 m. Fix: 12 m squares (the cover mesh has 694,073 triangles instead of 147,623; 95 percent of the ground within 0.14 m of its plane) and a lift by the curvature of the ground in the vertex shader. `critique-c/mass-cemetery-ridge.jpg`, `pk-1520-wall.jpg`, `day-close-front.jpg`: patches and slab gone (a few specks of 1 to 2 m remain in `pk-1520-wall.jpg`, tuned afterwards: the lift is 0.05 m + 0.9 x the curvature term; not looked at again).

### 4. WebGPU (DEC-CIN14-7)

Probe by probe (`webgpu/`): `t3` (the product): the device is requested at 7.8 s, the canvas configured, and the device is lost, "A valid external Instance reference no longer exists", at the first submit (29.1 s, 1 submit, 39 textures, 73 buffers, 342 MB requested). `t4` (a page with no product code): a device survives 22 s of a blocked main thread, of waiting, and of blocking in slices: the product's 20 s of synchronous set-up is not the cause. `t5` (no product code): a clear pass into an off-screen texture is read back correctly; the first or second frame into a configured canvas loses the device ("Device was destroyed") within 20 to 70 ms, with `rgba8unorm` and with `rgba16float`. So the loss is the software adapter's canvas presentation of this browser, not the product. `t6`: with `configure` and `getCurrentTexture` replaced in the page by an ordinary texture (the product's code untouched), the product on `api=webgpu` DRAWS: `webgpu-readback.jpg` shows the terrain, the units, the structures, the smoke and the distant fires and flags (not the vegetation: the layer is WebGL2 only, and says so in its panel). `t7`: the recipe of the earlier lane (headed Chrome under Xvfb, `--use-vulkan=swiftshader --disable-vulkan-surface`): see the critique.

### 5. Night (DEC-CIN14-6)

After the star change the 12 darkest measured minutes of round 13 were measured again: differences 0.00 to -0.03 (`night/night-stars-after.jsonl`), darkest 56392 still 29.35. After the ground-cover fix they were measured again (`night-final-a.jsonl`): see the critique. The scan of the 1,395 minutes predicted under 33.75 runs on a frozen copy of this tree (`run-night-r14.sh`, resumable, table committed by chunk).
