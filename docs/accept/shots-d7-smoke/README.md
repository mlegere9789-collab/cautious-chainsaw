# Before / after panels for the staged patch D7-smoke (software GL, 2026-12-24)

Small crops (under 80 KB each), the top half "before" (the base commit `2c252fef`, no staged patch applied), the bottom half "after" (the same tree with the patch of `docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round16/staging/visual-d7-smoke/`, nothing else). Same camera, same clock, same session type: `tools/accept/lib/gpu_shots.mjs` (`day-mass-ridge`, `smoke-high`), and two cameras flown to the Bliss farm with `viewFor` (350 m, 90 m up; 1,500 m, 50 m up, fov 34).

| panel | what to look at |
|---|---|
| `d7s-day-mass-ridge.jpg` | day-mass-ridge, 3 Jul 12:50: the pale lilac-grey blotch over the middle of the fields (the field is grey: saturation 0.01 where it lies) before; the pasture and the tan field in their own colours after (saturation 0.28, the same as the frame with every effect sprite switched off to within 1 to 2 of 255) |
| `d7s-smoke-high.jpg` | smoke-high, 3 Jul 13:12: the same grey volume stood in the middle of the fields before (the smoke the review had called "a soft grey volume, right"); after, the middle is clear |
| `d7s-bliss-350.jpg` | the Bliss farm, labelled "Bliss house (burned 3 July 1863)" and "Bliss barn (large stone barn, burned 3 July ...)": before, no smoke and no flame at it; after, a dark plume rises from it, billowed, dark grey, fading at its top and edges (the plume the old code already drew, now over its farm) |
| `d7s-bliss-1500.jpg` | the same farm from 1.5 km and low: nothing before; the plume as a smoke column against the haze after |

Numbers (the picture's own 3D canvas, `*.scene.png`, same camera and clock): the pixels that differ by more than 24 of 255: day-mass-ridge 5.1 percent, all inside the box x 224 to 855, y 270 to 516 (the blotch); smoke-high 2.0 percent inside x 501 to 815, y 261 to 439; dusk-early 0.0000 percent (mean absolute difference 0.016); night-9jul 0.0000 (0.000); night-lrt 0.0015 (0.007). Soldiers drawn identical in every frame (131,097 / 123,989 / 131,597 / 125,539; 131,097 in smoke-high); triangles identical except smoke-high, which is wall-clock driven (1,657,834 before, 1,627,370 after; the earlier lane saw the same two values the other way round). Mean luminance of the picture: day-mass-ridge 131.78 to 132.34, smoke-high 137.93 to 137.85, night-9jul 39.147 to 39.147, night-lrt 37.7025 to 37.7029 (Q10 numbers of the night frames unchanged: p5 14 and 13, near black 0.01 and 0.19 percent, Michelson 0.705 and 0.708). No console error and no page error in either run.

What these panels do NOT show: a real GPU. The plume's own look (LOOK-SMOKE) is the kit's row and was not changed.
