# Battle Theatre: cinematic critique and first cinema round (2026-12-20)

Scope: look at the running Theatre the way a viewer would, say candidly what is not yet cinematic, then do the highest-value work that stays inside the Law (PDF Part E) and the existing architecture. Nothing here lowers a gate, drops a requirement or invents a historical fact.

## Method and limits (read first)

- Headless Chromium, software GL (SwiftShader), 1440 x 900 CSS px at deviceScaleFactor 2 (2880 x 1800 PNG), real data layer, frozen-tree snapshot for the browser specs. Capture script: `app/tests/cinema-shots.mjs`; luminance stats: `app/tests/cinema-lum.py`.
- **No real-GPU measurement was made and none is claimed.** Software GL runs at roughly 0.6 to 1.7 frames per second here, so "performance feel", motion smoothness and the camera film were judged from stills and from the arithmetic of the code, not from playback.
- **Nothing was listened to.** The sound findings come from reading the mixer and engine and from unit tests that inspect the audio graph and gains. A listening review is owed.
- The shots are single moments chosen by the capture script (its own camera placements), not the product's default views. Where a shot looks poor, part of that is my test camera (e.g. the 3 July cannonade shot sits inside tree canopy).
- Before images: `tmp/cinema/before/`, `before2/`. Final after images: `tmp/cinema/af-a/` and the film shots. Selected pairs are copied under `cinema-2026-12-20/` next to this file.

## Candid critique, by area

**Composition.** By day the frame is competently lit but not composed: the default and test views look across flat terrain at a thin line of units on the horizon, and the foreground is empty grass or the camera is inside a tree. The HUD (clock card, vegetation notice, legend, gap tray, top bar, dock, timeline) takes about a third of the picture. None of that is wrong for a research tool, but it is the opposite of cinema. The cure is not to hide marks; it is a separate cinema view in which the furniture steps back while the tier marks, the legend and the open-gap notice stay on screen.

**Camera and cut system.** Before this round there was one move: `flyTo` with a cubic ease and an arc. No cuts, no shot language, no pacing, no way to see the battle as a sequence. Both a great deal of the value and the main risk sit here: any shot is a director's choice, so it is marked plausible-procedural every time it is shown.

**Lighting and colour grade.** Dusk was already the best frame in the product (warm sun, long shadows). Day was flat and slightly grey: the grade was a single multiply layer, which can only darken and tint, never lift. Night was the weakest frame: near-black foreground patches (11 percent of pixels below the floor at 23:30 in my shot, 92 percent at 22:00 in the sweep) with the sky carrying all the detail, which is exactly what the Law forbids ("night is night but never black").

**Atmosphere (smoke, haze, dust, fog).** Distance haze is present and reads well on the horizon. Gun smoke on the 3 July cannonade reads as a faint grey veil, not as banks of smoke. I did not change this: the smoke is a physical model tied to guns fired (and to an fx density budget), so making it "look bigger" would be a cosmetic claim about quantity, and the thin look is largely down to how few gun mounts the data places and how many are open gaps. Volumetric smoke needs GPU goldens to tune honestly. Dust and fog: not captured in a way I can judge from stills.

**Sound mix and ducking.** Strengths already in the engine: arrival time = distance / speed of sound, low-pass fitted by distance, reverb, a limiter. Missing: any masking behaviour. The quiet beds (wind, birds, camp noise) played at full level under a gun that was audible. Added in this round (see below). Not audited by ear.

**Pacing.** There is none; time runs at the viewer's speed and nothing paces attention. The film (below) now gives one reviewed pace per shot (16 to 20 s of film, 1 to 2 minutes of battle time per second at most), but those numbers are a director's choice, not a record.

**Typography and overlay design.** Overlay labels were the worst offender: unit labels, structure labels and object labels were drawn independently, so they piled up into unreadable stacks (night and epilogue frames), long structure labels ran off the picture, and white text had no halo on bright ground. The rest of the type system (serif clock and title, gold small caps, sans for chrome) is good and consistent; the cinema caption follows it.

**Tier-marking legibility.** Marks are strong (purple triangles, dashed outlines, green documented rings), but their labels were the thing that suffered from the pile-ups. In the cinema view the legend and gap tray remain, so the tiering is never hidden for the sake of the picture. A residual weakness: the "Vegetation of 1863 shown" notice is large and always on; it is correct to show it, but its footprint is bigger than its information.

**Loading and transitions.** The loading card ("Preparing the field", gold progress line) is calm and fits the product; its text block is left-aligned inside a centred box, so it sits slightly off-centre. Entry takes 8 to 25 s on software GL (real-GPU figure owed). Transitions between views were hard jumps or a long flight; the cinema film now cuts through a dark veil (max 55 percent opacity, so night frames never go black).

**Performance feel.** Not measurable here (see limits). The additions are cheap: the label placer is an O(n) rectangle claim per frame, the grade is three CSS layers (no extra GL pass), the director is a handful of arithmetic per frame.

## What was changed (all presentation, no data touched)

| Part | Files | Test |
|---|---|---|
| Label placement: first claim wins, off-picture or overlapping labels are skipped (the mark itself is never skipped), long names ellipsised, dark halo | `app/src/label-placer.mjs`, `overlay.mjs`, `structures/overlay.mjs` | `label-placer.test.mjs` (7), `overlay-marks.test.mjs` (7, 2 new: marks identical with and without cinema; no overlaps, every unit keeps its mark) |
| Time-of-day grade: the old multiply formula is unchanged; added a "lift" layer (cool at night, warm at golden hour) and a vignette (capped 12 percent, 16 percent in cinema) | `app/src/grade.mjs`, `theatre.mjs`, `index.html`, `styles.css` | `grade.test.mjs` (5) |
| Cinema view (key C, Esc leaves): letterbox 2:1, furniture hidden, **legend, tier marks, vegetation notice and open-gap tray stay** | `app/src/ui/cinema.mjs`, `theatre.mjs`, `styles.css`, `index.html` | screenshots; `overlay-marks.test.mjs` |
| Director's film: 8 shots, each anchored to a timeline row (id, tier and status shown in the caption) and to a gazetteer place; eased camera path, crane lift, 62 to 54 degree push-in, dark-veil cuts; any viewer input stops it; reduced-motion honoured; a shot whose place is missing is skipped, never guessed | `app/src/director.mjs`, `controls.mjs` | `director.test.mjs` (6): every shot time inside its row's printed window; every place in the gazetteer; camera above ground; deterministic |
| Masking duck of quiet beds while a loud shot or burst reaches the listener (by arrival time, i.e. after the distance / c delay), floor 0.4, attack 50 ms, release 0.9 s | `app/src/audio-host.mjs` (commit ae9dcf9e) | `audio-duck.test.mjs` (3); `audio-host.test.mjs` assertion relaxed deliberately (beds now reach the effects bus through the duck gain) |

Every film caption states the framing note verbatim: "Camera, cut and pacing: the director's choice (plausible-procedural). The record gives no viewpoint for this moment." The shot times are inside each row's printed window; the timeline rows themselves stay `seeded_unverified`, and the caption says so.

## Before and after, measured

Luminance of the scene region (software GL, same machine, `cinema-lum.py`):

| Frame | Before mean / p5 / near-black | After |
|---|---|---|
| Day, close line | 119.8 / 29.9 / 0.18 % | 118.9 / 29.6 / 0.18 % (unchanged by design) |
| Dusk 2 Jul 19:25 | 78.1 / 18.5 / 0.50 % | 94.3 / 38.8 / 0.00 % (warmer, lifted shadows) |
| Night 2 Jul 23:30 | 37.0 / 6.9 / 11.0 % | 43.2 / 14.4 / 0.00 % |
| Other day frames (overview, cannonade, angle, epilogue, chrome) | | within 1 point of before |

Night sweep (`night-sweep.spec.mjs`, non-asserting; `app/tests/results/cinema-before|after/results-night-sweep.json` are scratch outputs, numbers copied here):

| Time | mean before to after | near-black before to after | Michelson before to after |
|---|---|---|---|
| 3 Jul 20:30 | 16.8 to 27.7 | 3.2 % to 0 | 0.214 to 0.289 |
| 3 Jul 22:00 | 7.1 to 17.9 | 91.6 % to 0 | 0.286 to 0.133 |
| 3 Jul 23:30 | 9.1 to 17.4 | 45.4 % to 0 | 0.250 to 0.161 |
| 4 Jul 01:00 | 16.0 to 24.2 | 21.9 % to 0 | 0.562 to 0.388 |
| 4 Jul 02:30 | 28.1 to 35.9 | 0 to 0 | 0.364 to 0.382 |
| 4 Jul 03:30 | 29.2 to 36.9 | 0 to 0 | 0.378 to 0.368 |
| 2 Jul 00:30 | 31.8 to 39.4 | 0 to 0 | 0.388 to 0.400 |
| 2 Jul 23:00 | 9.0 to 17.4 | 43.0 % to 0 | 0.125 to 0.133 |
| 6 Jul 01:30 | 9.2 to 18.6 | 54.4 % to 0 | 0.400 to 0.211 |
| 9 Jul 00:30 | 5.8 to 17.1 | 94.3 % to 0 | 0.231 to 0.125 |
| Day 3 Jul 13:30 | 38.4 to 38.2 | 0 to 0 | 0.397 to 0.419 |

Gate results, before (HEAD tree) and after (this tree), same runners:

- **Q10 (`sky.spec.mjs`, software GL):** before 2 FAIL / 3 PASS; after 1 FAIL / 4 PASS. The floor-parameter test (lowest setting at least 12 mean and under 8 percent near-black) now passes (before: 20.6 mean with 12.2 percent near-black). The first-night-time test **still fails** on the 22:00 frame (mean 17.9 against the gate's 24, Michelson 0.13 against 0.2). **Q10 is improved, not green.** I did not tune the lift to fit the gate's window on a software-GL fixture; that would be fitting the test, not the product. The real fix is renderer-side (moonlight and ground illumination at night with a proper tone curve) and needs real-GPU goldens. Note the lift trades contrast for floor: at the darkest hours the Michelson contrast fell (table above), which is a real cost to flag.
- **Q23 (marking):** before FAIL (PASS 67 / FAIL 33 / NOT-RUN 2 / N/A 6 of 108), after FAIL with identical per-check totals and zero item differences. No regression; the 33 pre-existing fails are untouched.
- **Q03 (anachronism):** before and after both FAIL with the same 453 failures (Q03.3: 447, plus Q03.2, Q03.4 and Q03.7 items); zero items changed verdict. The "after" run scans more files (the live tree has other work in it), so its PASS count is larger; the failures are the same set. No regression; none expected from a presentation change.

Node tests, all green: `label-placer`, `grade`, `director`, `audio-duck`, `audio-host`, `audio3d`, `audio3d-round2`, `audio-marks`, `unit`, `overlay-marks`, `scene-marks`, `structures3d`.

## Law check

- No unit, soldier, gun, wagon or earthwork was added, moved or given an earlier arrival; the film only moves the camera and the clock to times inside documented-row windows.
- Night remains lit above the floor; the film's veil is capped at 55 percent so a cut never goes black.
- Smoke, dust and the sound delay are untouched (delay still distance / speed of sound; the duck is keyed to arrival time).
- Every film shot is labelled plausible-procedural for its framing and carries the timeline row's own tier and status; no shot claims a historical viewpoint.
- Tier marks, the legend and the open-gap notice are never hidden by the cinema view.
- No gate threshold was changed. No real-GPU performance claim. No deployment.

## What is left, ranked

1. **Night (Q10).** The renderer needs real moonlit ground and sky illumination plus a tone curve so night has both floor and contrast; judge on real-GPU frames. Until then Q10 stays red on the 22:00 to 23:30 frames.
2. **Shot framing from the data.** The director aims at a gazetteer place. At McPherson Ridge (1 Jul 10:00) the units are small triangles at the horizon, so the shot is a landscape, not a line of men. The better rule is to aim at the centroid of the placed units of the named formation (tier-marked as before). Needs a unit-position lookup in the director and a review of each shot on real frames; tree clipping in the first seconds of a film shot should also be checked on GPU.
3. **Smoke.** Banks of smoke tied to guns fired, with wind drift, tuned on GPU goldens and the fx budget; this is where "cannonade" will earn its name.
4. **Listening review** of the duck (floor, attack, release) and of distance low-pass and reverb on real speakers.
5. **Real-GPU performance** (owed), including the three CSS grade layers and the film on a mid-range GPU.
6. **Furniture weight.** Shrink the vegetation notice after first view; centre the loading card; reduce the HUD footprint by default. Owner's design call.
7. **Shadow artefacts.** Large hard-edged blocky shadow polygons in the November epilogue frame (software GL, shadow map resolution); check on GPU.
8. **Depth of field and motion blur** exist in the prototype as flags and are off; enabling them is a GPU-tuning job.
9. A playlist UI for the film (skip to shot, speed), and a narrow-width review of the Film button.
