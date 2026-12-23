# Battle Theatre: independent visual review at software GL, 2026-12-24

What this is: 14 frames of the Battle Theatre captured and looked at one by one, what is wrong in them, what was fixed in the repository's own source, what is left, and what only a real GPU can settle. Nothing was deployed. No threshold was changed.

## Machine and method

- No GPU and no user computer is attached to the session (`list_computer_folders` returned nothing). Chrome 158 (Playwright's Chromium build, `channel: chrome`) with software GL: `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`. Renderer string: `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`. WebGPU adapter: `google swiftshader` (a fallback adapter).
- Served with the repository's own server (`docs/battle-theatre/app/tools/serve.mjs` through `tests/lib.mjs`), 1440 x 900, deviceScaleFactor 1, the real history layer (131,097 figures on 3 July, one instance per figure). A frame took 3.0 to 5.1 s, so nothing here says anything about speed.
- Frames: `tools/accept/lib/gpu_shots.mjs` (the same 14 shots the real-GPU kit takes). Every picture was opened and looked at; crops were made where something needed a closer look. The full-size frames (about 1.5 MB each) live in the scratch area of the session and are not committed; eight reduced copies (960 px wide, under 220 KB each) are in `docs/accept/frames/`, with the before/after pairs of the two defects that were fixed.
- Luminance numbers below are taken over the picture only (the film view's black bars of 90 px above and below are excluded).

## The frames

| Frame | View | Picture mean luma | p5 | p95 | Soldiers | Triangles | Trees drawn |
|---|---|---|---|---|---|---|---|
| day-mass-ridge | film, 3 Jul 12:50, 650 m up | 132.8 | 27 | 191 | 131,097 | 1.54 M | 13,443 |
| dusk-early | film, 2 Jul 19:25 | 116.3 | 24 | 185 | 123,989 | 3.25 M | 1,304 |
| night-9jul | film, 9 Jul 22:00 | 39.2 | 14 | 81 | 131,597 | 5.66 M | 11,989 |
| night-lrt | film, 2 Jul 22:00, Little Round Top | 38.0 | 13 | 76 | 125,539 | 7.24 M | 14,396 |
| smoke-cannonade | film, 3 Jul 13:12 | 137.3 | 48 | 204 | 131,097 | 4.83 M | 28,917 |
| smoke-high | film, same, 420 m up | 139.2 | 26 | 212 | 131,097 | 1.63 M | 26,662 |
| dense-line-distance | film, 3 Jul 15:08, 700 m | 128.2 | 26 | 189 | 132,997 | 1.52 M | 6,821 |
| close-crowd | film, 2 Jul 17:05, 40 m | 118.9 | 24 | 210 | 119,873 | 3.04 M | 15,453 |
| far-horizon | film, 2.2 km, 90 m up | 157.1 | 43 | 215 | 131,097 | 1.73 M | 10,972 |
| monument | normal view, a later memorial flown to and selected | 109.9 | 23 | 208 | 131,097 | 2.13 M | 29,219 |
| map-overlay | normal view, 3 Jul 13:30 | 107.1 | 25 | 188 | 131,097 | 1.47 M | 23,886 |
| gap-tray | normal view, 1 Jul 12:00 | 104.8 | 24 | 181 | 18,124 | 1.47 M | 23,886 |
| g6-steep-cover | film, 3 Jul, 30 m from a 6 m scarp | 110.3 | 19 | 195 | 131,097 | 1.52 M | 7,868 |
| g6-november-fields | film, 19 Nov, Evergreen Cemetery | 115.4 | 17 | 217 | 131,597 | 3.65 M | 19,556 |

No browser console error, page error or failed request in the whole run; the only messages are the driver's own "GPU stall due to ReadPixels".

Night is night but never black: the two night frames hold a picture mean of 39.2 and 38.0 (gate Q10's mean is 24), p5 of 14 and 13 (gate 6), near-black share 0.01 and 0.19 percent (gate 2 percent), Michelson contrast 0.71 (gate 0.2). These are film-view frames, not the gate's own fixture (`sky.spec.mjs`), so they are an observation, not a gate result.

## Defects found

| # | Frame | What is wrong | Where | Status |
|---|---|---|---|---|
| D1 | map-overlay, gap-tray, monument | The Open-gap tray (the visible marked gap the Law requires) is overpainted by the structure marks: dashed outlines, "H" hospital badges and diamond marks run through its sentence. Cause: `drawStructureMarks` paints on the overlay canvas after `Overlay.draw` has painted the tray. | `src/theatre.mjs` line 268, `src/overlay.mjs` | FIXED |
| D2 | day-mass-ridge, far-horizon and every film frame | The film view's gap banner is only 64 percent opaque (fill .78 under a global alpha .82), so a route line strikes through the words ("work on the record", "not drawn"). | `src/overlay.mjs` `drawGapTray` | FIXED |
| D3 | g6-steep-cover | On a 6 m scarp wedges of terrain show through the ground cover (dark navy and pale grey shards). The cover refinement split nothing under 6 m, so 6 m cover triangles stood up to 5 m under the ground. This is the item round 15 listed as "owed". | `src/ext/vegetation/mesh.mjs` | IMPROVED, residual left (below) |
| D4 | night-9jul, g6-november-fields, dense-line-distance | G6: hard-edged dark polygons (woodlot floors and ploughed fields) with straight seams between two grounds; at night one reads as a black slab under a wood (centre of night-9jul); in November a large dark-brown mass with a hard tan wedge. | vegetation ground layer | LEFT (known, DEC-CIN10-7: the seams need the neighbour's colour in the decal mesh) |
| D5 | night-9jul, dusk-early, monument | Map labels run through by outlines and are cut: "Low stone wall at the foot of Cemetery..." crossed by dashed outlines; "Wall on Oak Ridge (Baxter's brigade, about 14..." is cut before its own number; an "H" badge sits over the "15th & 50th New York Engineers Monument" label. | `src/ui` labels, structures overlay | LEFT |
| D6 | dense-line-distance, smoke-high | Distant men: at 700 m the advancing division shows as hollow dashed outline strips with nothing visible in them; at 420 m the strips are flat dark slabs with white speckle. People are not readable at these distances. | crowd far level of detail | LEFT (what a far group looks like on hardware is a real-GPU look: LOOK-BILLBOARDS) |
| D7 | day-mass-ridge, dusk-early | A pale lilac-grey blotch in the middle of the fields (round 13's list); at low sun the near ground smears into streaks. The streaking depends on texture filtering, which software GL does not do as a desktop driver does. | ground shader | LEFT (blotches known; the streak needs a hardware look) |
| D8 | close-crowd | Screen-door dither pattern on a man's shirt and on hair fringes at the near/mid hand-over; a saturated green glow at the left edge (an out-of-focus flag under the film view's depth of field). | crowd hand-over, lens | LEFT (look at 60 frames a second on hardware) |
| D9 | WebGPU run of the kit's plumbing test | On WebGPU the theatre draws no vegetation at all ("Vegetation of 1863 NOT drawn on this renderer (WebGL2 only)" is on the page, marked, as the source says) and on the SwiftShader adapter the device is lost and only a sky gradient and the overlay are drawn. | `src/ext/vegetation/index.mjs`, software WebGPU | LEFT (kit rows GPU-27 and GPU-28 score it) |

Not defects, looked at and found right: the smoke is a soft grey volume with no visible slice or plane (smoke-cannonade, smoke-high); the horizon fades into haze with ground to the edge (far-horizon); the memorial is labelled "later memorial" and its card says it is not part of the 1863 scene (monument); the first rank in close-crowd is individual men with one figure per file; night keeps a floor (above).

## Fixes made (repository source, tested, committed)

1. **D1, gap tray painted last.** `Overlay.repaintGapTray()` paints the tray once more after the structure marks (the first paint stays: it claims its box so labels keep off it; the claim is not made twice). `theatre.mjs` calls it right after `drawStructureMarks`. Tests in `tests/overlay-marks.test.mjs` (the repaint covers what was drawn after `draw`, makes no second claim, does nothing without a tray or with the overlay off; the call order in `theatre.mjs`). Negative control: with the source change reverted three of those tests fail. Frame check: `docs/accept/frames/gap-tray-before.png` against `gap-tray.png`; the line that crossed "Open gap: 93 units" is gone.
2. **D2, film banner opaque.** The fill is drawn at alpha .9 with no global alpha (effective 0.64 before, 0.9 now); the outline keeps its alpha. Test: effective fill alpha at least 0.85 (it failed on the old code). Frame check: day-mass-ridge banner crop before (a dashed line through "work on the record") and after (clean).
3. **D3, cover under the scarp.** `REFINE_MIN_EDGE` 1.2 (was 3): the third refinement round may now cut a 3 m edge. Measured on the real terrain and cover with the vertex stage's own lift, over 100 m round each of the two scarp places of the shot list: ground above the cover plane up to **5.06 m and 2.93 m** (3.4 and 2.3 percent of samples) before, **0.94 m and 0.08 m** (0.4 and 0.1 percent) after, for **8.3 percent more cover triangles** (944,480 to 1,023,251; the trees draw 1.2 to 7.8 million a frame). A finer setting (edge 1, tolerance .15) reaches 0.94 and 0.06 m but costs 57 percent more triangles; that trade needs a GPU timing and was not taken. Tests: `tests/cinema16-scarp.test.mjs` (4 tests, one of them the control that shows the old setting leaves more than 2 m). Placement and census of trees are untouched (`buildTrees` is not in the diff).
   **Residual:** `g6-steep-cover` after the fix still shows navy wedges at the lower left and bottom of the frame (the middle and right shards are gone). The numbers above say the cover now follows the height field; the remaining wedges are most probably the terrain's own level-of-detail meshes (96, 48 and 24 vertices a chunk, `render/prototype/src/webgl2.mjs`) standing above the height field the cover follows, which this machine cannot separate from a driver effect. Not confirmed; listed as open.

Tests run (all green unless stated): `overlay-marks` (22), `cinema16-scarp` (4), the 13 overlay, label, cue, night and holding-strip tests that import `overlay.mjs` or `theatre.mjs`, and the 13 vegetation and tree tests (95 tests, 94 pass). The one that did not pass is `cinema-trees.test.mjs` "placement and census are not touched": it compares `mesh.mjs` with `git diff HEAD` and so cannot pass while the file has an uncommitted edit; it passes once the change is committed (run again after the commit). Six tests of `ext-site-data` fail in this sparse checkout only because the site's own data trees are not in it.

## What the kit checks (and what its plumbing test showed)

`tools/accept/real_gpu_kit.mjs` (`.ps1` for Windows PowerShell, `.sh` for Linux and macOS, `real_gpu_kit.selftest.mjs`: 22 tests with negative controls) prints PASS or FAIL per check and writes `docs/accept/REAL-GPU-RUN-<date>.json`. 27 scored checks: the renderer is hardware (GPU-01), a real WebGPU adapter (GPU-02), WebGL2 facts (GPU-03); on WebGL2 and on WebGPU the same 14 shots captured, not blank (and the 3D canvas alone holds a picture), p95 frame time within `thresholds.json` (20 ms), no stutter (p99 within 100 ms), night within the Q10 numbers, console clean, no shader or validation message (GPU-10 to 16, 20 to 26); vegetation drawn on WebGPU as on WebGL2 (GPU-27); WebGPU picture within 6 of 255 of WebGL2 (GPU-28, the repository's own limit); six repository specs on the hardware with none skipped as NEEDS_GPU (GPU-60 to 65); the weather and effects layers' own real-GPU harness (GPU-70). Seven LOOK rows (G6 seams, far crowns, smoke volume, WebGPU vegetation, group billboards, label legibility, light) are listed with their question and a contact sheet; they are never reported as passed.

Plumbing test under software GL (`--allow-software --shots day-mass-ridge,night-lrt --perf-frames 3`, specs and weather skipped): the kit ran from start to report. GPU-00, 03, 10, 11, 14, 15, 16, 20, 21, 24 passed; GPU-01 (SwiftShader is not a GPU), GPU-02 (fallback adapter), GPU-12 and 13 (p95 5,083 and 4,067 ms on WebGL2 against 20 ms), GPU-22 and 23 (1,017 ms on the software WebGPU adapter), GPU-25 and 26 ("device lost"), GPU-27 (trees drawn on WebGL2 in 2 shots, on WebGPU in none) failed, so OVERALL: FAIL, as it must. The performance rows fail here because a frame takes 3 to 5 seconds on this machine; no threshold was touched. The first version of GPU-21 let the software WebGPU frame (a sky gradient and the overlay, no scene) through; GPU-28 catches it (mean absolute difference 64 and 87 of 255 against the limit 6, measured on the plumbing test's frames), and GPU-21 now reads the 3D canvas alone.

## What only a real GPU can settle

Software GL (SwiftShader, Vulkan) runs the same shader arithmetic at full float precision, so what is above in geometry, seams, ordering and the missing or doubled things (D1 to D3, the cover wedges, gap tray and labels) is a real fault on any GPU. It does not settle:

1. **Frame time, long tasks, stutter** (every row GPU-12, 13, 22, 23, 60 and the 600-frame timing of GPU-70). Software frames take 3 to 5 s against 20 ms.
2. **Vendor and driver differences:** texture filtering (D7's streaking depends on anisotropic filtering), depth precision and z-fighting at the cover margins, derivative and dithering behaviour, MSAA, sRGB handling, the order in which a driver rasterises coplanar layers. One machine's pass is not another vendor's.
3. **Mobile:** every shader declares highp, so mediump is not used, but a phone GPU's highp, thermal throttling, tile-based rendering and memory are untested. The kit reads the highp precision of the machine it runs on (GPU-03) and says a phone is not covered.
4. **WebGPU parity:** on the SwiftShader adapter the device is lost and no scene is drawn; vegetation is WebGL2 only by design. Whether WebGPU draws the theatre as WebGL2 does, and its compute smoke pass and its timing, is GPU-20 to 28 and GPU-70 on hardware.
5. **Looks that are motion:** popping and shimmer of far crowns and billboards, the dither hand-over of D8 at 60 frames a second, the smoke's evolution, the flag cloth. A still cannot show them.
6. **The far-crown, marked-smoke-volume, group-billboard and G6 seam items of Cinema rounds 13 to 16** as sets of numbers: the triangle counts above (up to 7.2 M a frame) are known; what a real GPU takes to draw them is not.

Not covered by the kit either: Safari and Firefox, other vendors than the machine it runs on, the listening review, a 10-minute soak on hardware.

## Files

`tools/accept/real_gpu_kit.mjs`, `real_gpu_kit.ps1`, `real_gpu_kit.sh`, `real_gpu_kit.selftest.mjs`, `tools/accept/lib/gpu_shots.mjs`; `docs/accept/README.md` (section "Real-GPU kit"); `docs/accept/frames/` (8 reduced frames); fixes in `docs/battle-theatre/app/src/{overlay,theatre}.mjs`, `src/ext/vegetation/mesh.mjs`, tests `overlay-marks.test.mjs`, `cinema16-scarp.test.mjs`.
