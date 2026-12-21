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

---

# Round 2 (2026-12-20, same day): framing from placed units, smoke look, night physics, lens, playlist, narrow widths, shadows

All pictures: software GL (SwiftShader), deviceScaleFactor 2 for the film frames, LOOKED AT one by one. Folder: `cinema-2026-12-20/round2/`. Real-GPU performance and the listening review remain owed on the owner's hardware. Nothing was deployed.

## What improved (with the pictures)

1. **Director shots frame the placed units (priority 2).** `director.mjs`: each shot's aim is now the centroid of the units the layer places at that minute (the formations the row's own text names, listed per shot and checked against the ledger; else the placed units within 650 m of the gazetteer place; else the place, said so in the caption). If some of the named units stand at the place and the rest are still far out, the frame takes those at the place ("clause-near"). A long line is framed in a 170 m window and the aim travels along the line. Lines are viewed broadside (turn up to 60 degrees) when the whole camera path then stays on the loaded ground. The caption says which basis was used and how many units. A shot never frames from beyond the ground: the eye is held 160 m inside the edge, and the path is sampled against the terrain and the tree crowns (the vegetation layer's tree list): **0 of 121 samples outside the ground, 0 inside a crown, 9 to 54 m above the crowns where it passes over one** (`film-path-scan-*.json`).
   - The Angle and the Copse (was a lone tree and a few specks): `film-angle.jpg` shows the 69th, 72nd and 106th Pennsylvania lines, the plume and the soft tree shadows.
   - Devil's Den, East Cemetery Hill at dusk, the cannonade, the cemetery: `film-devils-den.jpg`, `film-dusk.jpg`, `film-cannonade.jpg`, `film-cemetery.jpg` (units named by label, lines readable).
   - Little Round Top: `film-round-top.jpg`. **Honest note:** the layer places the three named regiments (20th Maine, 15th and 47th Alabama) far apart at 17:30 (spread 1,420 m), so only two small triangles are in frame. That is the layer's data at that minute, not a camera choice; it needs the march/arrival work of the history lane, not a different camera.
   - **McPherson Ridge (was a blank grey frame in my first round-2 try):** the finding is that McPherson Ridge and the Chambersburg Pike lie **outside the loaded ground** (the terrain is 6,160 by 6,123 m; the aim point is 190 m past its north-west edge). The camera cannot show terrain that is not loaded. The shot now holds the aim 60 m inside the edge, keeps the eye on the ground, looks out toward the units meeting the edge (`film-mcpherson-u50.jpg`, `film-mcpherson-u90.jpg`: the line of the placed units at the horizon, no terrain skirt), and **says so in the caption**: "This place lies at or beyond the edge of the loaded ground (no terrain there)". This is a visible gap: a terrain extent that does not cover the 1 July fight. Extending the loaded ground is the real fix (owner/data lane).
2. **Smoke look (priority 3).** `fx3d/shaders.mjs` (GLSL and the WGSL mirror): three-octave erosion noise at unit mean (same optical depth), puffs shaded as spheres (lit side and denser grey middle), colour never below the night floor. Quantity, mass, lifetime and drift are untouched (they come from the data and `params.json`; plume lifetime stays inside the plan's 15 to 25 s band; the look is plausible-procedural, wind direction S to SSW as already documented, speed still pending the owner). Before/after: `smoke-3jul-*.jpg`, `smoke-wide-*.jpg`: the bank at 13:40 is more textured and the plume at 14:10 reads as separate puffs rather than a flat grey disc. **It is a modest improvement:** with few guns placed there is little smoke to shade; the cannonade will not read as a barrage until the layer places the batteries it names (the gun lane's work). I did not raise any count.
3. **Night (priority 1).** `environment.mjs` computes the moon's illuminance from the real date (phase law, altitude, airmass extinction), the twilight and starlight floors, cloud, and maps lux to the render exposure with a log curve (`nightLux`, `nightLum`; tested in `night.test.mjs`); `grade.mjs` keeps the hue of the night multiply and lowers the blue lift so the contrast of the picture survives. 3 Jul 22:00 (moon 7 degrees up): exposure lum 0.103; 23:30 (moon 22 degrees): 0.163; 4 Jul 02:30 (moon 41 degrees): 0.177; 20:30 (sun at -10 degrees): 0.204. The constants are from memory, not re-checked against the papers, and are render parameters (marked plausible-procedural).
   - Measured on the open view (camera lifted above the crowns, `night-open-view-after.json`): 22:00 mean 23.3, p5 14, **Michelson 0.525** (was 0.133 in the in-crown fixture), 23:30 28.3 / 0.60, 02:30 36.7 / 0.53, no near-black pixels. Pictures: `night-open-2200.jpg`, `night-open-2030.jpg`, and the film's night shot `film-night.jpg` (moonlit ground, stars, labelled line, readable).
   - **Q10 is still FAIL, and I did not tune it to pass.** `sky.spec.mjs`, same runner, after: 4 PASS, 1 FAIL ("night frame not dimmer than the day: 30.1 vs 38.2" at 20:30; before it failed at 22:00 for being too dark, mean 17.9 under 24). The floor-parameter, light-direction, day/night strip and console tests pass. **Root cause found:** the gate's camera stands inside a tree crown (its eye is at 24.4 m, the crown top 34.3 m), so even the day frame is a flat green blob (Michelson 0.42 day, 0.13 to 0.16 at night, p95 minus p5 about 4 grey levels). No physical sky or tone model can give contrast to a picture of the inside of a crown. In the gate fixture the new model puts 22:00 at 15.5 (mean) and 23:30 at 15.9 (before: 17.9 and 17.4: the reduced blue lift darkens flat frames by about 2 grey levels), 02:30 at 37.1. Honest reading: the gate window (mean 24 to 28.7 at 22:00) is reachable only by raising the floor setting, which is a user dial (Settings, 0.15 to 0.6; the test shows the monotone response). Recommend the owner decides either to move the fixture camera above the crowns (a spec change, the gate stays unlowered: same thresholds) or to raise the default floor; both are recorded as owner choices, not made here. Results: `q10-after.log`, `night-gate-fixture-*.log`.
4. **Lens and playlist (priority 8).** Depth of field (focus on the director's aim, smoothed) and motion blur are on in the cinema view only (off under reduced motion; both are Settings checkboxes; they cost nothing extra in the post pass, which already runs its eight taps). DOF is visible in every film frame (distance and foreground softening). The film now has a chapter list (`cinema.mjs`): chips for each shot, `[` and `]` for the previous and next shot, `P` to pause. Narrow widths (390 x 844 phone, 768 x 1024 tablet): the 2:1 bars no longer take 40 percent of a portrait screen (capped at 12 percent of the height, 4.5 percent in portrait), the caption takes the width, the gap tray wraps instead of being cut, the tier legend (hidden on phones outside the cinema view) shows under the caption, the chips scroll sideways; no horizontal scroll at 390, 768 or 1440 px (`ui-*` jpgs; before: `ui-phone-cinema-before.jpg`, `ui-tablet-cinema-before.jpg`; after: `ui-phone-cinema-after.jpg`).
5. **Furniture (priority 6).** The vegetation notice folds to one line (tier mark and title stay) after 8 s and in the cinema view, with a "Details" button; the loading card is centred (`ui-phone-loading-centred.jpg`). The tier legend and the gap tray stay visible in the cinema view.
6. **Epilogue shadows (priority 7).** The bare November crowns no longer cast solid hexagonal blobs: the shadow pass now drops fragments by the same leaf-cover curve the colour pass dithers with (a full summer canopy casts exactly as before). Before/after: `epilogue-before.jpg`, `epilogue-after.jpg`. The one large dark region that remains is the ridge's own terrain shadow at a 31 degree sun.

## Checks

- Node tests, all green: director 16, night 5, grade 5, label-placer 7, audio-duck 3, audio-host 18, audio3d 38, overlay-marks 7, scene-marks 4, structures3d 14, fx3d 43, weather3d 16, unit 14, vegetation 43 + scene 3 + shell 7 + wind 4.
- Q23: FAIL, identical to before (PASS 67 / FAIL 33 / NOT-RUN 2 / N/A 6 of 108): no regression. Q03: FAIL, identical 453 failures (`q23.log`, `q03.log`). Q10 as above (still 1 FAIL of 5; the failing frame changed from 22:00 to 20:30; neither threshold was touched).

## Law check (round 2)

No unit, gun, horse, wagon, flag, earthwork or soldier was added, moved or given an earlier arrival; counts and masses of smoke are untouched; night is never black (floor kept: smoke colour is clamped to it; no near-black pixels measured); sound delay untouched; every source conflict still a scenario; nothing deployed; thresholds unchanged.

## What is left, ranked

1. **Loaded ground does not cover McPherson Ridge or the pike** (1 July morning). Extend the terrain extent (or say it in a map-level notice); the film's first shot then needs re-aiming.
2. **Little Round Top at 17:30:** the layer places the named regiments far apart; arrival/march data for 15th and 47th Alabama.
3. **Q10 fixture camera in a crown** (owner choice above) and the owner's call on the default night floor.
4. **Cannonade smoke quantity** waits on the batteries the layer places.
5. **Real-GPU check** of the shadow change, the smoke look, DOF/motion blur cost, the WebGPU shader path (only compiled on SwiftShader), and the **listening review**.
6. Night-model constants (moon illuminance law, twilight table) to be checked against their sources.

---

# Round 3 (2026-12-20, same day): Q10 fixture camera, night constants and the moon, the ground that is not loaded, Little Round Top, layout evidence

All pictures: software GL (SwiftShader), LOOKED AT one by one; folder `cinema-2026-12-20/round3/`. Real-GPU performance and the listening review remain owed. Nothing was deployed. Decisions: `decision_log.md` DEC-CIN3 (CIN3-1 to CIN3-7), all DELEGATED under DEC-DELEG-K and reversible. No milestone is claimed.

## 1. Q10: the gate's camera was inside a crown; with a valid camera the gate is still FAIL on two frames

**Change (`app/tests/sky.spec.mjs`).** The fixture camera (a line unit, 55 m back, 7 m up) stands in a tree crown: eye 24.4 m, crown top 34.3 m (the vegetation layer's own tree list, 124,570 trees). The sky, night and floor assertions now run from the same view with the eye 4 m above the crown top it would sit in (eye 38.3 m) and the pitch re-aimed at the same unit. **Every threshold is unchanged** (mean 24, p5 6, under 2 percent below 8, Michelson 0.2, night under 0.75 of the day, lowest floor setting at least 12). New subtest: the fixture camera is above the crown top at its position (and the original really is inside one). The in-crown frames are kept as a separate subtest, reported and not asserted (INFORMATIONAL). The failing assertions are now all collected before the test fails, so one bad time no longer hides the rest.

Result of the run (`tools/horde/bench.sh node --test docs/battle-theatre/app/tests/sky.spec.mjs`, stored as `round3/q10-run.log` and `round3/results-sky.json`): 6 subtests ok (camera above the crowns; in-crown frames reported; floor is a monotone parameter and the lowest setting stays visible; light follows the table; day/night strip; no console errors) and **1 FAIL: the night-frame assertions**, on two of the ten times, on the mean only:

| Time (LMT) | open camera: mean / p5 / Michelson | in-crown (as before): mean / p5 / Michelson | moon |
|---|---|---|---|
| 3 Jul 13:30 (day) | 85.0 / 33 / 0.73 | 38.2 / 18 / 0.42 | |
| 3 Jul 20:30 | 33.1 / 17 / 0.46 | 30.1 / 15 / 0.36 | down |
| **3 Jul 22:00** | **23.3** / 14 / 0.53 | 15.5 / 12 / 0.11 | 7 deg, 88 % |
| 3 Jul 23:30 | 28.3 / 15 / 0.60 | 15.9 / 12 / 0.14 | 22 deg, 88 % |
| 4 Jul 01:00 | 33.8 / 18 / 0.54 | 23.6 / 13 / 0.45 | 34 deg, 87 % |
| 4 Jul 02:30 | 36.7 / 19 / 0.53 | 37.1 / 17 / 0.40 | 41 deg |
| 4 Jul 03:30 | 38.3 / 20 / 0.51 | 39.0 / 18 / 0.40 | 41 deg |
| 2 Jul 00:30 | 38.2 / 19 / 0.56 | 40.3 / 18 / 0.41 | 31 deg, 98 % |
| 2 Jul 23:00 | 30.2 / 14 / 0.63 | 15.8 / 11 / 0.15 | 22 deg, 94 % |
| 6 Jul 01:30 | 26.6 / 15 / 0.55 | 16.5 / 12 / 0.29 | 33 deg, 68 % |
| **9 Jul 00:30** | **19.5** / 13 / 0.50 | 14.0 / 12 / 0.08 | 5 deg, 37 % |

The "was 30.1 against 28.7" failure of 20:30 is gone for the reason the round 2 note gave: the day frame of the crown camera was a green blob (38.2), so the night frame could not be "under 0.75 of the day"; the open day frame is 85.0 (limit 63.8) and the night frame 33.1. No near-black pixels anywhere (0.0 percent in all ten). In the crown camera the contrast of the night frames is 0.08 to 0.15 at four times and the picture is leaves; with an open view it is 0.50 to 0.63 everywhere.

**What the failing limit means.** The plan gives no number: p. 114 B.10.5 calls the readability floor "an artistic exposure choice, applied on top of a physically motivated light setup", the boost factors "artistic, not physical", the default "the readable setting required by the owner"; p. 136 Q10 asks for "minimum luminance and contrast". Mean 24 of 255 is DD-G03 (delegated, 2026-11-11, "the owner may tighten or replace; never loosened by Claude"), written first into `sky.spec.mjs`. It is a proxy for "a viewer can identify units, activity and terrain": 23.3 against 24 at 22:00 is 3 percent short with a 5th percentile of 14 and no dark pixels, and 19.5 at 9 Jul 00:30 is a moon 5 degrees up on a 37 percent crescent; both are the darkest of the ten times. I did not tune anything to make them pass. The Settings dial is a weak lever (`tests/night-floor-sweep.mjs`, panel closed, open camera; `round3/night-floor-sweep.json`):

| Time (LMT) | moon | floor 0.34 (default) | 0.38 | 0.42 | 0.46 | 0.50 |
|---|---|---|---|---|---|---|
| 3 Jul 21:15 | below horizon, 88 % | 30.4 | 31.7 | 33.0 | 34.3 | 35.5 |
| 3 Jul 22:00 | 7 deg up, 88 % | **23.3** | 24.1 | 24.9 | 25.6 | 26.4 |
| 9 Jul 00:30 | 5 deg up, 37 % | **19.5** | 20.2 | 20.9 | 21.5 | 22.2 |

(mean luma of the open-camera frame, 0 to 255; about +0.7 mean for each +0.04 of floor)

So the default 0.34 misses by 0.7 at 22:00, a setting of about 0.38 would pass it, and 9 Jul 00:30 does not pass within the dial's range (the dial's own maximum is 0.6). The darkest night minutes of the full gate (every night minute, DD-G10) are therefore not reachable by the setting; the gate stays FAIL there until the renderer lifts the floor at low moon with a tone curve (real-GPU frames to judge it). Two further observations: (a) `sky.spec.mjs`'s floor subtest measures its frames with the Settings panel open over part of the clip, so its absolute numbers (27.7 to 36.0 over the dial, against 33.8 at 0.34 with the panel closed at the same time, 4 Jul 01:00; the panel-open frame at the default is 31.5) include interface pixels; I left that test as it is (it passes either way: 27.7 against a floor of 12) and say so; (b) the same times on the in-crown fixture show the contrast collapse of round 2 (Michelson 0.08 to 0.15 at four times): a gate that measures leaves cannot measure the sky, which is why the open camera carries the assertions and the in-crown frames are only reported.

Pictures of the open fixture frames: `night-open-day-1330.jpg`, `night-open-2200.jpg`, `night-open-9jul-0030.jpg` (the gate's own camera, `tests/night-probe.mjs` with `OPEN=1`).

## 2. Moon phase and the night constants (R18)

`environment/MOON-PHASE-1863-CHECK.md` and `moon_phase_check_1863.json` (script `tools/bt/check_moon_phase.mjs`). The phase was verified by computation three ways: the table (astropy) and Meeus (`astro.mjs`) agree to 0.02 percentage points and 0.02 degrees at ten minutes of 1 to 4 July; a phase interpolation from the NASA/Espenak principal phases held in `data-src/environment/astro_by_day.json` (full moon 1 Jul 06:46 UT) is within 1.2 points (its linear model's known bias). Illuminated fraction: 98.9 percent on the night of 1 July, 94.9 to 94.3 on 2 July, 88.3 to 87.5 on 3 July; the moon rose about 21:00 on 2 July (3 degrees up at 21:00) and between 21:00 and 22:00 on 3 July (7 degrees up at 22:00), as the plan says. The constants of `environment.mjs` could not be checked against their papers: the reference hosts (NASA eclipse pages, USNO API, ADS, specsim docs) are refused by the session's network settings or do not resolve, and no circumvention was tried; they have to be allowed for a live check. What the held plan allows: the zenith full moon (0.263 lux in the code) agrees with the plan's 0.26; **two disagree**: moonlight at 30 to 40 degrees and 90 to 99 percent (plan 0.1 to 0.2 lux, model 0.044 to 0.108) and the cloud factor (plan 3 to 10 times less under 7/10 cumulus or overcast, model 1.6 at cloud 0.7 and 2.2 at 1.0). The plan calls both inferred. Nothing was changed (a change would darken the night and move Q10 the wrong way with no source behind it); the twilight table and starlight have no source held. All of it stays plausible-procedural; register proposal `cinema3-night-model-constants`.

## 3. The ground that is not loaded (McPherson Ridge and much more)

The 190 m of round 2 understated it. With the real layer (`app/tools/ground-edge-probe.mjs`): at 1 Jul 10:00 **all 33** drawn units present stand outside the loaded 6,160 x 6,123 m ground (farthest 2,698 m); at 16:00 97 of 133 (86 of them more than 500 m outside; 88 north of the edge); on 2 July 16:30, 88 of 414; on 3 July 13:00, 30 of 434. Many are marches that begin off the ground (arrival is a march), but 28 of the 78 gazetteer places have their centre outside it too: Oak Hill 1,167 m, Herr Ridge 895 m, Barlow's Knoll 841 m, the Railroad Cuts 607 m, Oak Ridge 527 m (first-day places, all north or west). **Can the held sources extend it?** Not honestly. The terrain is built from the 3DEP block cache (`tmp/look-dev/basemap/cache/dem/z15`, 327 MB), which is not in this checkout; the National Map host is refused by the session's network settings. Held beyond the box (lng -77.34 to -77.146, lat 39.758 to 39.876): the aerial photograph (could cover it), a grey hillshade with 3x to 6x vertical exaggeration (not invertible) and 10 ft contours smoothed and simplified. A surface interpolated from the contours is possible but is another method with a visible quality step at the seam (about 1 to 2 m vertical error on slopes, more on flats and summits) and would force a re-framing of every baked coordinate (124,570 trees, structures, works); that is an owner choice. Registered as `cinema3-terrain-extent-first-day` (open gap); the film shot keeps its caption "no terrain there". The route that keeps one method: allow the 3DEP host, rerun `build-terrain.py` with a wider box, re-run Q03, Q16, Q21 and the performance gate.

## 4. Little Round Top at 17:30: root cause

`app/tools/layer-probe.mjs` (real layer, default scenario): at 17:30 the 20th Maine is at x -27, z 2096 (Little Round Top) and the 15th and 47th Alabama at x -1509, z 2025 and x -1553, z 2029: 1,483 to 1,527 m apart. **Root cause is the data, not the code.** The only clause that moves Hood's division on 2 July afternoon is CL-250 "Jul 2 15:30 Biesecker's Woods" (a stop); CL-251 "16:30 step-off" has no place; CL-252 (Law commands at the base of Big Round Top) has a date and no clock; CL-255 (night) names two places and schedules none. The layer marches a unit between stops and holds it at the last one; no stop sends Law's regiments to the Round Tops. No code was changed and nothing was invented. Registered as `cinema3-law-brigade-lrt-march`: transcribe Law's brigade from OR 27 part 2 and the regimental accounts (placement lane).

## 5. After-fix cinema pictures and widths

`round3/ui-*.jpg`, `round3/ui-stats.json`; capture `tests/cinema-ui.mjs`. **No horizontal scroll at 390, 768 or 1440 px** (`scrollWidth` equals `innerWidth` in each: 390, 768, 1440; the chapter list sits inside the screen: x 10 w 370, x 23 w 722, x 270 w 900). Looking at them one by one found two layout collisions that round 2 had not caught, fixed here (CIN3-6): at 768 px outside the cinema view the open-gap tray, drawn on the canvas, ran across the evidence legend and hid part of its text; in the cinema view on a desktop the chapter list lay across the tray. The tray now stands on top of the legend when they meet and below the chapter list in the cinema view (`overlay.mjs`, `theatre.mjs`; two tests in `overlay-marks.test.mjs`, 9 pass). Still visible and not changed: on a touch tablet the on-screen joystick and the two scroll buttons lie over the legend and the right end of the tray (pre-existing touch controls); on the phone the tray sits near the line of units in the first film shot; the chapter chips are clipped at the right edge and scroll sideways (by design).

## 6. Summer canopy before and after the shadow change

`tests/cinema-canopy.mjs` renders the same views twice in the same browser build, once with the vegetation module as it stood before the shadow change (`ext/vegetation/gl.mjs` from commit 814d456f, served by a route override; the live file equals HEAD) and once with the current one, and differences the two frames pixel by pixel (`round3/canopy-stats.json`, `round3/canopy-*-before.jpg` / `-after.jpg`; software GL, so this shows the shader path, not a real GPU).

| View (date, hour, sun) | mean abs difference (0 to 255) | pixels differing by more than 6 | by more than 24 |
|---|---|---|---|
| summer, Biesecker's Woods, 2 Jul 18:45, sun 7 deg | 0.002 | 0.006 % | 0.002 % |
| summer, Pitzer's Woods, 2 Jul 18:30, sun 10 deg | 0.009 | 0.044 % | 0.007 % |
| summer, Culp's Hill, 2 Jul 18:45, sun 7 deg | 0 | 0 | 0 |
| summer, Wheatfield, 2 Jul 19:00, sun 5 deg | 0 | 0 | 0 |
| **epilogue, 19 Nov 12:00 (bare crowns), control** | **1.524** | **4.68 %** | **3.60 %** |

Result: in leaf-on summer the change is invisible (at most 0.009 of 255 on average, 0.007 % of pixels by more than 24; I looked at all eight summer frames and cannot tell them apart), so the shadow change does not touch the summer picture. The bare-crown control, which the change was meant for, differs clearly (3.6 % of pixels): the mean luma goes from 104.4 to 105.9, the crown shadows on the ground lose most of the scattered speckle and read as solid shadow shapes under the bare trees. Which of the two a real GPU shows is not known from software GL; that check stays on the real-GPU list. The camera and the sun are identical in each before/after pair (listed in the stats file), so the difference is not a moved view.

## Checks (round 3)

- Node tests, all green: overlay-marks 9 (2 new), director 16, night 5, grade 5, label-placer 7, scene-marks 4, audio-duck 3, audio-host 18, audio3d 38, fx3d 43, weather3d 16, unit 14, structures3d 14, vegetation-shell 7, vegetation-scene 3; `check_governance.py` passes.
- Q23: FAIL, identical to rounds 1 and 2 (PASS 67 / FAIL 33 / NOT-RUN 2 / N/A 6 of 108). Q03: FAIL, identical (1,408 items: PASS 950, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1). Logs `round3/q23.log`, `round3/q03.log`.
- Q10: FAIL (night frames, two of ten times, mean only), see section 1.

## Law check (round 3)

No unit, gun, horse, wagon, flag, earthwork or soldier was added, moved or given an earlier arrival; no night constant, default floor or gate threshold was changed (the Q10 camera moved, its thresholds did not, and the in-crown frames are kept in the report); no height was invented beyond the loaded ground; no number was taken from memory into a claim (the constants are labelled unsourced and the sources that could not be reached are named); no host was circumvented; nothing deployed.

## What is left, ranked (after round 3)

1. **Ground extent** (section 3): allow the 3DEP host (or decide on the contour route) and re-run the terrain build and its gates; 1 July north and west of the town is mostly off the ground.
2. **Q10 on the darkest minutes**: a renderer-side floor at low moon (tone curve), judged on real-GPU frames; then the full every-minute run of DD-G10.
3. **Law's brigade placement** (section 4): transcribe from OR 27 part 2.
4. **Night constants** (section 2): allow the reference hosts; cite or replace each constant; decide on the plan's lux and cloud figures.
5. Real-GPU check of the shadow change, smoke look, lens, the WebGPU path; the listening review.
6. Touch controls over the legend and tray on a tablet; chapter chips clipped at the right edge.

# Round 4 (2026-12-20, same day): the low-light exposure adaptation and Q10

Pictures and logs: `cinema-2026-12-20/round4/` (software GL, SwiftShader, LOOKED AT one by one; real-GPU confirmation and the listening review remain owed). Decisions: `decision_log.md` DEC-CIN4 (CIN4-1 to CIN4-3), DELEGATED under DEC-DELEG-K, reversible. Register proposal `register/proposed/cinema4/cinema4-night-adaptation.md`. No milestone is claimed; nothing was deployed.

**What was built.** A gain on the render exposure for the darkest night minutes (`environment.mjs` `NIGHT_ADAPT`, tier plausible-procedural, basis PDF p. 114 B.10.5 criterion 3 "an artistic exposure choice ... stated openly" and the readability requirement): a power law (knee 0.03 lux, exponent 0.33, cap 2.2, exposure ceiling 0.78), exactly 1 at and above the knee (day, twilight, bright moonlit night), reduced when no moon is up (the renderer's fixed high key light already reads brighter), a pure function of the minute from the cloud-free illuminance (no state, no pumping, correct when scrubbed). Settings has a switch (default on) with the tier pill and the basis note. Hue, tint, grade, `lum` and the floor dial's meaning are untouched; every gate threshold is unchanged. One continuity fix went with it: the twilight glow used to be cut to zero in one step at -18 degrees (a third of the night's light in one minute), it now fades out by -20.

**Q10 now: PASS, 7 of 7 subtests** (`round4/q10-run.log`, `round4/results-sky.json`; `tools/horde/bench.sh node --test app/tests/sky.spec.mjs`). Open-camera night means of the ten times: 33.1, **29.4** (3 Jul 22:00, was 23.3), 28.5, 33.8, 36.8, 38.3, 38.2, 30.2, 27.2, **25.7** (9 Jul 00:30, was 19.5); no near-black pixels, Michelson 0.51 to 0.63, night at most 38.3 against the day 85.0.

**Not overfitted: 22 more open frames, each with the lift off and on** (`round4/probe-off*.log`, `probe-on.log`): low-moon minutes 19.5 to 25.1 before, 25.7 to 29.8 after (8 Jul 02:00 22.5 to 26.2; 9 Jul 02:00 21.0 to 26.8; 2 Jul 21:30 25.1 to 29.5; 3 Jul 21:30 21.9 to 28.9); moonless minutes (7 Jul 23:00, 8 Jul 21:30 and 22:00) 28.5 to 28.8 before, 28.9 to 29.8 after (+0.1 to +1.2); bright night, dusk (3 Jul 20:00 to 21:15, 8 Jul 20:30 to 22:00) and day unchanged to the digit. Continuity: the evening of 3 July reads 30.4 (21:15), 28.9 (21:30), 29.4 (22:00), 28.4 (22:15), 27.6 (22:30 and 23:00), 28.5 (23:30); the dawn of 9 July 26.8 (02:00 to 03:00), 26.2 (03:15), 24.7 (03:30), 25.9 (03:45), 29.0 (04:00), 35.5 (04:15): no step at either seam.

**What still fails or looks wrong, said plainly.**
1. After each moonrise about two to three minutes stay under the 24 mean (3 Jul 21:19 21.9, 21:21 23.5, 21:22 26.1). The renderer's key light itself jumps at the moon-up flag (fixed high key to the moon: mean 28.5 to 21.9) and the lift follows the moon's altitude; the root is the key-light jump, which was not touched (owner decision requested in the register entry). The every-minute run of DD-G10 would flag those minutes.
2. The 9 July dawn bottoms at 24.7 (03:30 to 03:35), where the lift has just ended: a pass by 0.7, not a margin.
3. The gate's original in-crown camera (informational, not asserted) is still 16 to 18 mean with Michelson 0.13 to 0.17 at the lifted minutes (`incrown-*.jpg`): inside a crown the frame is leaves, and exposure cannot give it contrast.
4. The lifted pictures are dark. The look is a blue-green moonlit forest with a starry sky, crowns and unit marks identifiable (`open-*-on.jpg` against `-off.jpg`), but the shadow sides remain near navy (5th percentile 14 to 17) because a gain scales the whole picture; the gate's mean is met, comfort on a real GPU is not judged. The cinema night shot (2 Jul 22:00, lift 1.14) reads well (`film-night-on.jpg`).
5. The exposure ramps by about 0.37 in the four minutes of each moonrise and by up to 0.023 a minute through each dusk (the twilight itself falls 2.6 decades in about 25 minutes); at 60 times speed that is a visible brightening.

**Checks.** Node: night 12 (7 new), grade 6 (1 new), fx3d 43, unit 14, weather3d 94, photomatch-q16 28, director 16, overlay-marks 9, audio3d 46, label-placer 7, scene-marks 4, vegetation-shell 7, vegetation-scene 3, structures3d 14: all pass. Mutation check of the new code (`round4/mutate.py`, `mutation.log`): 22 mutants (constants, cap, ceiling, switches, moon reduction and ramp, twilight cut, kink, tier, basis text), 22 killed. Q23 FAIL 67/33/2/6 of 108 and Q03 FAIL 950/453/1/3/1 of 1,408: identical to round 3. `check_governance.py` passes.

# Round 5 (2026-12-20, same day): the night light made continuous, a shadow lift, and the every-minute scan of the nine nights

Pictures, data and logs: `cinema-2026-12-20/round5/` (software GL, SwiftShader, LOOKED AT one by one: `frames/`, `sheet1-3.jpg`, `dawn1-2.jpg`; real-GPU confirmation and the listening review remain owed). Decisions: `decision_log.md` DEC-CIN5 (CIN5-1 to CIN5-6), DELEGATED under DEC-DELEG-K, reversible. Register proposal `register/proposed/cinema5/cinema5-continuous-night-light.md`. No milestone is claimed; nothing was deployed. Commits: b3e31b5a (code and tests) and the one carrying this section.

**The four defects Round 4 left, and what was done.**
1. *After each moonrise 2 to 3 minutes under the mean of 24.* Root cause, as Round 4 said: the renderer's one key light switched between its fixed high key (55 degrees, from 200) and the moon at the moon-up flag: 72.6 to 93.5 degrees in one minute at each of the eight night moonrises of 2 to 10 July. Now the key is an arc blend by the moon's altitude (smoothstep from the horizon to 12 degrees, about 50 minutes after a moonrise, zero slope at both ends), the lift's moonless reduction follows the same weight, both pure functions of the minute. No flag enters the key. Minutes under 24 within 45 minutes of a moonrise: none; the lowest mean there is 29.9 to 30.6 (Round 4: 21.9 to 26.1); largest one-minute step of the mean from 8 minutes before to 30 after a moonrise 0.93.
2. *9 July dawn at 24.7.* The key blend does not reach it (moon 38 degrees up). The first full every-minute pass found it was worse than the sample: 24.56 at 9 Jul 03:33 and **16 minutes under 24 at 10 Jul 03:31 to 03:46 (22.81)**. Fix: a dawn exposure floor (0.54, morning twilight only, smooth), DEC-CIN5-5. Minimum now 25.05 (10 Jul 03:51). Cost: bright moonlit dawns are lifted too (4 Jul 03:30 38.3 to 42.5).
3. *Shadow sides near navy.* A bounded shadow lift (`SHADOW_LIFT` 12 of 255 at most, in the renderer's sky ambient colour, hue kept, in proportion to the gain in play, zero wherever the gain is 1): 3 Jul 22:00 mean 29.4 to 31.5, 9 Jul 00:30 25.7 to 34.4 (key blend and lift together), 9 Jul 02:00 26.8 to 30.8; 5th percentile 15 to 19 and 15 to 20, Michelson 0.51 to 0.53 (>= 0.2), night at most 45.4 against 0.75 of the day (63.8). Judged on frames: dark green hills instead of near-black navy, stars and crescent still there, nothing washed. 8 levels left the sides too dark and 14 flattened the sky; 12 is the compromise. Plausible-procedural, named in the Settings basis.
4. *Exposure ramp at fast playback.* Largest one-minute change of the exposure 0.0134 (0.1493 before; the 0.0134 is the weather record's cloud reading at midnight), of the lift's own contribution 0.0104; 99th percentile 0.0067. No smoothing needed; the dip at the lift's end is gone with the floor.

**Q10 now: PASS, 7 of 7** (`round5/q10-run.log`, `results-sky.json`). Open-camera night means of the ten times: 33.1, 31.5 (3 Jul 22:00, was 29.4), 28.5, 33.8, 36.7, 42.5 (4 Jul 03:30, was 38.3: the dawn floor), 38.2, 30.2, 27.3, 34.4 (9 Jul 00:30, was 25.7). Five are identical to Round 4 to the digit (3 Jul 20:30 and 23:30, 4 Jul 01:00, 2 Jul 00:30 and 23:00) and so is the day (85.0); 4 Jul 02:30 and 6 Jul 01:30 move by -0.01 and +0.06 (the shadow lift just under the knee); the three changed on purpose are 3 Jul 22:00, 4 Jul 03:30 and 9 Jul 00:30.

**The every-minute scan (DD-G10 style, `round5/scan-every-minute.jsonl`, `scan-analysis.txt`).** 4,917 minutes, sunset to sunrise of the nights 1/2 to 9/10 July, open camera above the crowns, thresholds unchanged. **Minutes under 24: 0** (16 before the dawn floor). Mean luma minimum 25.05 (10 Jul 03:51), maximum 81.52 (4 Jul 04:36, before sunrise); sun under -6 degrees: 25.05 to 45.44. 5th percentile at least 13, no near-black pixels, Michelson 0.39 to 0.69. Largest one-minute step: 2.12 and 1.98 at the midnight weather seams, 1.8 to 1.9 at sunrise and sunset, otherwise (dark, away from midnight) 1.89 and 1.43 with the light constant (scene events); 0.93 at moonrises. Per-night minimum means: 27.11, 28.22, 27.73, 30.53, 26.99, 26.78, 27.99, 27.01, 25.05. 4,144 minutes were measured before the dawn floor and 773 dawn minutes again after it; the light state of all 4,917 was checked against the pure function of the minute (0 mismatches).

**Still wrong or owed, said plainly.**
1. Real-GPU look at all of this; the software-GL dawn minimum has a margin of 1.05 only, on a camera that looks at the dark side of the hills.
2. A moonlit sunrise still turns the key by up to 7.3 degrees a minute (continuous, as before): the arc blend there would change 1,640 twilight minutes, which are held. One-line alternative in DEC-CIN5-1.
3. The weather record's cloud reading steps at midnight (frame mean steps of about 2 at 00:00 on some nights): record seams, not touched.
4. The in-crown camera stays informational and dark (leaves).
5. The key blend is not behind the Settings switch (a continuity fix); the "earlier formula exactly" with the switch off now means the earlier exposure, not the earlier key.

**Checks.** Node: night 24 (17 new or rewritten, red against the Round 4 code), grade 9 (4 new), fx3d 43, unit 14, weather3d 16, director 16, overlay-marks 10: all pass. Mutation check of the new code (`round5/mutate5.py`, `mutation5.log`): 34 mutants, 33 killed; the survivor (dawn floor as a hard maximum instead of the smooth positive part) differs by 0.0003 in the exposure's second difference and is not distinguishable on any frame. Q23 at HEAD against HEAD plus the key blend, shadow lift and Settings text: 108 items, zero item differences (`q23-before-HEAD.json`, `q23-after-with-round5.json`; the live count moves with the Q23 lane's own work: 78/22/2/6 at that time). Q03 FAIL 950/453/1/3/1 of 1,408, identical to Round 4 (`q03.log`).

# Round 6 (2026-12-20, same day): Q03 re-run, a fresh look at the film view on every day, and four fixes

Pictures, data and logs: `cinema-2026-12-20/round6/` (README there). Software GL (SwiftShader, headless system Chrome, 1280 x 720 and 1440 x 900 at deviceScaleFactor 1), every picture LOOKED AT; real-GPU confirmation and the listening review remain owed. Decisions: `decision_log.md` DEC-CIN6 (CIN6-1 to CIN6-5), DELEGATED under DEC-DELEG-K, reversible. Register proposal `register/proposed/cinema6/cinema6-film-view-presentation.md`. No milestone is claimed; nothing was deployed.

## 1. Q03 re-run after the Round 5 dawn exposure floor

`python3 -I tools/bt/gates/q03_anachronism.py --out round6/q03` through `tools/horde/bench.sh` on the tree at 5beb8e50 (which has the dawn floor): **FAIL, 1,408 items: PASS 950, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1** (`round6/q03.log`). Against the 950 / 453 of Round 5: identical totals, and **0 item differences** against the committed `gate_results/Q03.json` (`round6/q03-items.json` holds id and verdict of every item). So the reasoning of Round 5 ("a render exposure change cannot touch an anachronism item") is now measured, not reasoned. The 453 failures are the old ones (record gaps and owner decisions, Q03-TRIAGE.md); nothing was lowered.

## 2. The fresh critique: what still reads as a prototype, ranked

What was looked at: 23 camera moments across all days (`round6/before/`: 1 Jul dawn, McPherson Ridge, the town, Cemetery Hill dusk; 2 Jul dawn, Devil's Den, the Wheatfield, Little Round Top, the Peach Orchard, Culp's Hill at 20:30 and 23:00; 3 Jul Culp's Hill morning, the cannonade at 13:20 and 13:40, the advance at 15:00, the Angle at 15:25, dusk, night; 4 Jul dawn and afternoon; two hospital sites; the epilogue) and the director's eight shots at two points each (`round6/before-film/`). Places on the loaded ground only: **the Chambersburg Pike and the Hagerstown Road lie outside it, so the retreat of 4 to 5 July cannot be filmed on the road it took** (the script skips them and says so; known gap `cinema3-terrain-extent-first-day`). I did not get a controlled motion sheet of a regiment (my first try put the camera in a wood and picked cavalry; the script was dropped): **crowd animation variety and formation behaviour in motion are not judged here**, only from stills.

1. **The mark on every man hides the crowd at film distance (not changed).** At 100 to 200 m (`after-film/film-1-0.95.jpg`, `film-6-0.95.jpg`) the purple triangle on each man (gate Q23.5, EG-0001) is what the eye reads; the 3D men are visible only in gaps and where the mark thins. The marks are required; whether they may be thinner or fainter in the film view is an owner question (DEC-CIN6-5, register proposal).
2. **Trees (open, G2).** Faceted blob crowns of a few shapes, flat dark green, huge when the camera is near (`after-film/film-6-0.95.jpg`, the first 130 m try of the Angle put the Copse across the lens). Reads as a game prop at 20 to 60 m.
3. **The ground (open, G1).** The 2022 aerial at about 3 m a texel is soft close up and carries modern ground; large flat dark patches show in some frames. The 1863 crops are painted over it only where the vegetation layer has units.
4. **Smoke (open, G3).** One soft grey cloud per battery, no bank and no rolling (`before-film/film-5-0.7.jpg`, `before/3jul-advance-1500.jpg`). Not touched: the model is physical and tied to the guns placed; the rest are open gaps.
5. **Ground texture seams: FIXED (CIN6-1).** From 2 July the fields showed 8 m squares of trampled ground (`cmp-trample-3jul-1320.jpg`, `cmp-trample-3jul-1930.jpg`).
6. **Depth of field artefacts: FIXED (CIN6-2).** Dark ring around blurred crowns, hard blurred edges, ghosting of the horizon (`cmp-dof-lrt.jpg`).
7. **UI chrome and collisions in the film view: FIXED in part (CIN6-3).** Labels printed over the caption and the legend (`cmp-labels-dawn.jpg`, `cmp-film-angle.jpg`); the three-line open-gap tray is one line now. Still there: the legend and the vegetation notice are two stacked boxes at the lower right in every frame, and the tray is 870 px wide at 1440; they are required marks and the owner's design call.
8. **Camera (improved, CIN6-4).** The film ended 170 to 300 m out, where a man is 5 to 8 pixels; five shots now close to 110 to 190 m (`cmp-film-devils-den.jpg`, `cmp-film-angle.jpg`, `cmp-film-cannonade.jpg`). Still one move for every shot (an eased dolly, a push-in of 8 degrees, a crane lift); no cut-ins, no handheld, no rack focus.
9. **Terrain extent on 1 July (open, G4, known).** The ground ends in a cliff at McPherson Ridge (`before/1jul-mcpherson-0900.jpg`).
10. **4 July (open, G5).** Rain and haze wash the picture to near white beyond 150 m (`before/4jul-seminary-1400.jpg`); the weather record gives rain, not this much white.
11. **November shadows (open, G6).** Hard polygon shadow edges (`before/epilogue-1119.jpg`).
12. **Night and dawn.** After Round 5 the open-camera frames read as moonlit hills with stars (`before/3jul-night-2300.jpg`, `before/3jul-dusk-1930.jpg`); my in-crown test camera at 20:30 on 2 July is nearly black (`before/2jul-culps-2030.jpg`: the inside of a wood, the gate's informational in-crown fixture shows the same). Dusk and golden hour are the best frames of the product. The 4 July dawn in rain is flat grey.
13. **Not judged, said plainly:** sound-delay cues in the picture (a stills run cannot show a flash before its sound), flags and colours at their drawn size (a few pixels at film distance), fences and walls as geometry (only their marks are legible at these distances), performance dropouts (software GL draws a frame in 1.0 to 3.1 s; the first frame after a camera cut takes 11 to 265 ms of page time and means nothing about a GPU).

## 3. What was changed (all presentation; the table of first visits, the units, tiers, arrivals and gates are untouched)

| Fix | Files | Test |
|---|---|---|
| Trampled ground read smoothly (cubic blend of four cells, lattice bent by 4.5 m at most) | `app/src/ext/vegetation/gl.mjs`, `shell.mjs`, `plan.mjs` | `tests/vegetation-visit-soft.test.mjs` (7); native GLSL compile `vegetation-glsl.py` OK (llvmpipe, 4 programs linked, uniforms active) |
| Depth-aware depth of field (GLSL and WGSL) | `render/prototype/src/webgl2.mjs`, `shaders.mjs` | `tests/cinema-dof.test.mjs` (5); WGSL compiled by the browser with a negative control `tests/cinema-wgsl-post.mjs` |
| The film's caption, legend and notice are claimed first by the label placer; one-line gap tray in the film view | `app/src/overlay.mjs`, `theatre.mjs` | `tests/overlay-marks.test.mjs` (12, 2 new) |
| Closing rigs of five shots | `app/src/director.mjs` | `tests/director.test.mjs` (17, 1 new); path scan `tests/cinema-film.mjs` (0 outside the ground, 0 inside a crown on all five) |

Mutation check (`round6/mutate6.py`, `mutation6.log`): 22 mutants of the new code (ramp, bend, cubic, cell centre, fourth cell, unfiltered read, table edge, claims, tray text and flag, rigs, DOF reach, behind-tap, area weight, probes, in both shader texts), **22 killed** (a first run had one real survivor, the table edge, which got a test; one equivalent mutant is named in the script).

## 4. Checks

- **Q10, 82 minutes re-measured with the scan tool** (the eight lowest-mean minutes of each of the nine nights and the ten gate minutes, same camera, thresholds unchanged; `round6/night-rerun.jsonl`): 76 identical to the Round 5 value to the digit, 6 differ by 0.02 at most; minimum mean **25.05** (10 Jul 03:51, unchanged), 5th percentile at least 13, no near-black pixel, Michelson at least 0.39. **Not** all 4,917 minutes: the changes touch the ground cover's trampled edge (night frames) and nothing else of the night frame; the minutes with the least margin were the ones re-run.
- **Q10 gate `sky.spec.mjs`:** **PASS, 7 of 7** (`round6/q10-run.log`, `round6/results-sky.json`, run through `tools/horde/bench.sh node --test app/tests/sky.spec.mjs`); every number of the ten gate times equals the Round 5 value to 0.003 (e.g. 31.5 at 3 Jul 22:00, 42.5 at 4 Jul 03:30, 34.4 at 9 Jul 00:30; day 85.0). The mutation script was run while this gate ran; its results equal Round 5's, so no page loaded a mutant.
- **Q23:** FAIL, 108 items, PASS 81, FAIL 19, NOT-RUN 2, N/A 6 on a clean worktree of HEAD and on HEAD plus these files: **0 item differences and 0 differences in any reason** (`round6/q23-before-HEAD.json`, `q23-after-with-round6.json`). (The live count moved from Round 5's 78 / 22 with the Q23 lane's own work.)
- **Q03:** section 1, 950 / 453 unchanged.
- Node: night 24, grade 9, fx3d 43, unit 14, weather3d 16, director 17, overlay-marks 12, label-placer 7, scene-marks 4, vegetation 43, vegetation-shell 7, vegetation-scene 3, vegetation-wind 4, vegetation-visit-soft 7, cinema-dof 5, structures3d 14, ui-marks 16, holding-strip 11: all pass. `timeline-overlay.test.mjs` has one failing test ("the seeded, unverified pill ...") that fails the same way on the tree without these changes (the timeline seed file is in flux in another lane); not touched.
- Copy audit of a fresh pack: **0 blocking hits** (272 files, 230 allowed). `check_governance.py`: see the commit note.

## 5. Law check (round 6)

No unit, soldier, horse, gun, wagon, flag, earthwork, fence or tree was added, removed, moved or given an earlier arrival; the table of first visits, which ground is trampled when, is exactly the record-driven table (only the edge is drawn ragged); no tier mark was removed, made smaller or hidden (the gap tray says the same first sentence, the legend and the notice stay); no gate threshold or night constant was changed; nothing historical was written to fill a gap (G1 to G6 are listed as render-quality gaps, not filled); no host circumvented; nothing deployed.

## What is left, ranked (after round 6)

1. **Owner:** the per-man mark in the film view (DEC-CIN6-5); real-GPU look at everything in rounds 1 to 6; the listening review.
2. **Trees** (G2): crown shapes with real branch structure and variation, as a mesh and shader job in the vegetation lane, judged on a GPU.
3. **Smoke banks** (G3) once the batteries are placed; wind-sheared rolling banks tuned on GPU goldens.
4. **A controlled motion sheet of a regiment** on open ground (march, halt, fire, advance) to judge animation variety and formation behaviour; the first try failed (camera in a wood).
5. **More than one camera language:** cut-ins, a low ground-level beat, a held rack focus; each as a registered director choice.
6. **Ground close-up quality** (G1): finer texture detail or measured 1863 cover; 4 July haze (G5); November shadow resolution (G6); the first-day terrain extent (G4).

# Round 7 (2026-12-20, same day): the mark on each man, the crowns, more than one camera language, the motion sheet

Pictures, data and logs: `cinema-2026-12-20/round7/` (README there). Software GL (SwiftShader, headless system Chrome, 1280 x 720 at deviceScaleFactor 1 unless said), every picture LOOKED AT; real-GPU confirmation and the listening review remain owed. Decisions: `decision_log.md` DEC-CIN7 (CIN7-1 to CIN7-6), DELEGATED under DEC-DELEG-K, reversible. Register proposal `register/proposed/cinema7/cinema7-film-view-presentation.md`. No milestone is claimed; nothing was deployed.

## 1. The mark on each man (critique item 1)

**Method.** Seven real frames of the film view with the men 66 to 128 m from the eye (1 and 2 July by day, the Angle, Cemetery Ridge, the Wheatfield and Little Round Top; Cemetery Ridge at dusk; Cemetery Hill at night on 3 July 23:00; the 4 July haze). For each, the bare frame (overlay hidden) and the centres of the marks the real overlay drew; each candidate style is painted on the bare frame by the product's own painter and measured two ways: as isolated marks (at least 14 px apart: 7 to 113 per frame), by the peak WCAG contrast ratio of a marked pixel against the same bare pixel in a 9 x 9 window, and as the whole crowd, by the mean colour difference over the pixels near a mark. `round7/mark-final/measure.json`, `summary.md`; the picture check is `*-crops.jpg` (bare, full, film, real frame; 3x).

| frame | full: peak ratio, faintest tenth / median | film: same | film's faintest tenth as share of the full mark's | crowd colour difference, film as share of full |
|---|---|---|---|---|
| angle (day) | 2.63 / 3.26 | 2.07 / 2.64 | 79% | 82% |
| ridge (day) | 2.99 / 3.64 | 2.33 / 2.87 | 78% | 73% |
| Little Round Top (day) | 2.36 / 3.02 | 1.96 / 2.43 | 83% | 77% |
| Wheatfield (day) | 2.67 / 5.46 | 2.16 / 4.20 | 81% | 81% |
| dusk | 2.49 / 3.61 | 2.10 / 2.92 | 84% | 74% |
| **night (3 Jul 23:00)** | **4.23 / 5.34** | **3.31 / 4.14** (96% of the marks at 3:1 or more) | 78% | 81% |
| haze (4 Jul) | 2.31 / 2.55 | 1.94 / 2.07 | 84% | 78% |

**The floor.** At night the figure is the project's 3:1 for non-text parts (T-Q10-8, adopted provisionally; X-43): the faintest tenth of the isolated night marks must reach it. Opacity 0.9 gives 3.56, 0.85 (built) 3.31, 0.8 gives 3.06, 0.7 gives 2.67: the opacity may not go under 0.8. By day no figure exists, and the full mark's own faintest tenth is under 3:1 (2.3 to 3.0), so the floor taken is three quarters of the full mark's faintest tenth (built: 78 to 84 percent). **What was built** (`FILM_MARK`, DEC-CIN7-1): 85 percent opacity, fill 8 percent (was 40), underlay 1.8 px at 55 percent (was 2.4 at 60), the same 1 px outline, glyph, colour, dotted pattern and size, one per man; the key M puts the full mark back; the normal view is unchanged. **Said plainly:** 18 to 27 percent less of the crowd's own picture is replaced; that is what the night figure allows; the men stay a band at 100 to 200 m whatever the weight (1 to 2 px apart). Alternatives are measured and kept; two owner questions in the register proposal.

## 2. Trees (critique item 2)

`ext/vegetation/gl.mjs` (DEC-CIN7-2). Lobed crowns of each shape class with cluster outlines, tiers on conifers, lopsided and leaning, shaded by cluster and height, opened at the rim per species, the sun through a thin edge; three look numbers for each of the 17 species the data names (plausible-procedural), the instances, census and placement untouched. **Measured** (ten views, same cameras, `trees-before` on a frozen copy of the previous commit, `trees-after` on this tree): instances drawn 14,900 to 37,700 (near 485 to 4,627, far the rest), **identical before and after in every view; census 124,570 before and after**; triangles per frame **0.94 to 2.07 million before, 1.80 to 4.19 million after (x1.8 to x2.2)**: near mesh 154 to 384 triangles a tree, far 36 to 64. A real-GPU timing is owed (software GL draws a frame in 1 to 3 s either way and says nothing about it). **Judged on the frames** (`cmp-trees-*.jpg`, before above, after below): at 40 to 90 m the polygons are gone, the crowns have lumpy outlines and mottled shading; at dusk the sun comes through the rim (`cmp-trees-wood-dusk-80.jpg`); at 300 m the canopy has texture instead of identical balls; the orchard crowns are lumpier and slightly flatter. Still a prop at 10 to 30 m: plain trunks, no branches, no leaf cards; and the crowns are somewhat darker and more mottled than a July wood would be under an overcast sky (the night means rose by 1.1 to 2.4 and the gate's day mean by 2.3, section 7).

## 3. Camera language (critique item 8)

DEC-CIN7-3. Four beats at the same row, place and time as their chapter: `round-top-cutin` (6 s), `dusk-ech-low` (7 s, eye 2.2 m over the ground), `cannonade-cutin` (6 s), `angle-rack` (8 s, eye 2.6 m, focus pulled from the foreground onto the line). Frames: `beats-final/film-*.jpg`, `beats-final2/film-8-*.jpg`, `cmp-beats.jpg`. The best frames of the product so far are the low beat at dusk (`film-5-0.5.jpg`: a line of men in the warm light under big lit crowns) and the cannonade cut-in (`film-8-0.5.jpg`: limbers, caissons, horses and gunners at 50 m with the smoke on the horizon). Path scans: 0 outside the ground, 0 inside or over a crown on all four, lowest eye 2.2 m and 2.6 m over the ground under it. **Weak:** the Little Round Top cut-in looks into trunks and then at a field (`beats-final/film-3-0.95.jpg`): the three named units stand far apart on that slope, so the centroid is nowhere in particular; it is kept because it passes its scans, and it is the one to cut first. The rack beat pulls from open ground; nothing of the record stands in the foreground.

## 4. Smoke banks (critique item 4)

Not built (DEC-CIN7-5): Q14.5 has no place or mount for an emplacement (105 items: 60 PASS, 26 FAIL, 19 BLOCKED-INPUT; "the plan row prints no coordinates and structures.json holds dimensions null"). The cut-in shows the smoke as one cloud per battery, as before.

## 5. The motion sheet (item 4 of the round-6 list)

`tests/cinema-motion.mjs`; frames `motion/*.jpg`, `motion/contact-sheet.jpg`, numbers `motion/motion.json`, `tests/cinema-motion-analysis.mjs`. **The setup, said first:** the real layer has no infantry fire event (the activities of its 413 larger units are march, double_quick, stand, halt, rest, build_works, camp, serve_guns), so the firing spell of the sheet is a segment added in the test page only after the real halt; the march and the halt are the layer's. Regiment: the 24th Michigan (496 men) on 1 July 11:16 to 11:21 on a field inside the loaded ground; camera 30 m broadside at 3.5 m; depth of field and motion blur off for the sheet. (My first two cameras were in a wood and 70 m off the end of a column; the unit first picked stood beyond the loaded ground: `motion-run1`, `motion-run2` are kept as the record of those misses.)

**What the frames show.** March: a column of twos in step, rifles at shoulder, coats of several colours, shakos and kepis; the legs are in the same phase to a few percent, which is the drill step (Hardee) and reads as drilled; **numbers:** the phase spread of the quick-time step is 0.04 of a cycle (every man within 0.1 cycle of the mean), of the route step 0.35 (a quarter within 0.1: loose); 496 different clip times of 496. Halt: the line formed with straight ranks and files, six idle variants spread over the men (about 83 each) and a different clip time for 343 to 473 men of 496 (the longer the halt, the more they drift apart); no man is dropped or doubled. Fire (harness): smoke along the line; at will, every man fires, 2.4 rounds a minute, the first shots spread over 30 s, 271 to 317 shots in each 15 s. **Defects recorded:** (a) The recoil of a man's body at the shot is NOT judged: at 30 m, 5 to 18 s into the spell, the near men are in different phases of the cycle (the first shots are spread over 30 s) and no single man's shot can be picked out of the stills; the clip is time-warped so that its Fire step lands on the shot (the design, `unit-anim.mjs`), so a close still sequence of one man at 5 m is what is needed; not done. (b) What looks like pink and purple flat wedges at the men's feet is the tier mark of the units' footprints (evidence outlines, seen at a grazing angle): `probe/probe.json` shows the pixels vanish when only the overlay canvas is hidden; required marks, not an artefact. (c) At 30 m the men's coats are of several colours with no unit order to them; kit lane. No animation fix was found to be needed that would not invent a behaviour; none made (DEC-CIN7-4).

## 6. What was changed (all presentation; the table of first visits, the units, tiers, arrivals and gates are untouched)

| Fix | Files | Test |
|---|---|---|
| Film-view mark weight, the M key | `app/src/overlay.mjs`, `theatre.mjs`, `ui/cinema.mjs`, `ui/panels.mjs` | `tests/overlay-marks.test.mjs` (13, 1 new); measurement `tests/cinema-mark-measure.mjs`, `cinema-mark-compose.mjs` |
| Crowns | `app/src/ext/vegetation/gl.mjs`, `index.mjs` (stats) | `tests/cinema-trees.test.mjs` (5); `vegetation-glsl.py` (native GLSL compile) updated for the new uniforms |
| Beats, chapters, rack | `app/src/director.mjs`, `theatre.mjs`, `ui/cinema.mjs` | `tests/director.test.mjs` (22, 5 new); path scan `tests/cinema-film.mjs` |
| Motion sheet and numbers | `tests/cinema-motion.mjs`, `cinema-motion-analysis.mjs`, `cinema-motion-probe.mjs` | (reports) |

Mutation check (`round7/mutate7.py`): see section 7.

## 7. Checks

- **Q10, gate `sky.spec.mjs`** (run through `tools/horde/bench.sh node --test`, `round7/q10-run.log`): **PASS, 7 of 7**. Day (3 Jul 13:30, open camera) mean luminance 87.3/255 (round 6: 85.0), the ten gate nights 29.1 to 44.9 (3 Jul 22:00: 33.2, round 6 31.5; 4 Jul 03:30: 44.9, round 6 42.5; 9 Jul 00:30: 35.7, round 6 34.4), p5 at least 15, contrast at least 0.51, near-black pixels 0.0 percent, the night under 0.75 of the day at every one (highest 0.51). The thresholds are those of the gate (mean 24, p5 6, under 2 percent below 8, Michelson 0.2, night under 0.75 of the day).
- **Q10, 82 night minutes re-measured** with the scan tool (the same list as round 6: the eight lowest-mean minutes of each of the nine nights and the ten gate minutes; `round7/night-rerun.jsonl`): the crowns changed the open-camera frames, so **all 82 differ from round 6, every one brighter, by 1.10 to 2.43 (mean 2.04)**; minimum mean **27.37** (9 Jul 03:51; round 6: 25.05), 5th percentile at least 14, near-black pixels 0 in all 82, Michelson at least 0.477. Not all 4,917 minutes: the crowns are in every night frame, but they moved the means up and the minimum was re-measured at its own minutes.
- **Q03:** `python3 -I tools/bt/gates/q03_anachronism.py` through `tools/horde/bench.sh` on a clean worktree of HEAD and on this tree: **FAIL, 1,408 items: PASS 950, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1 on both; 0 verdict differences and 0 differences in any reason** (`round7/gates/q03-items.json`, `q03-head.log`, `q03-mine.log`). (The committed `Q03.json` differs from both in the reason text of six artillery items, 107 against 54 manifests: another lane's kit change, not this round's.)
- **Q23:** FAIL, 108 items, PASS 81, FAIL 19, NOT-RUN 2, N/A 6 on a clean worktree of HEAD and on this tree: **0 item differences and 0 differences in any reason** (`round7/gates/q23-head-vs-mine.json`); Q23.5 (the individual mark, `overlay_individuals`, the normal view) PASS in both.
- **Node:** overlay-marks 13 (1 new), director 22 (5 new), cinema-trees 5 (new), label-placer 7, scene-marks 4, ui-marks 16, vegetation 43, vegetation-shell 7, vegetation-scene 3, vegetation-wind 4, vegetation-visit-soft 7, cinema-dof 5, grade 9, night 24, holding-strip 11: all pass. `timeline-overlay.test.mjs`: 6 pass, 1 fails ("the seeded, unverified pill ..."), and it fails identically on a clean worktree of HEAD (the timeline seed file is in flux in another lane); not touched.
- **Browser:** `tests/cinema-mark-key.mjs` (`round7/gates/mark-key.log`): M does nothing outside the film view, toggles the full mark in it, 8 chips (one per chapter), a beat marks its chapter's chip and says "short beat" in its note, `]` and `[` step through chapters, 0 console errors. The path scans of the four beats: 0 outside the ground, 0 inside or over a crown.
- **Native GLSL compile** (`tests/vegetation-glsl.py`, Mesa llvmpipe, `round7/gates/vegetation-glsl.log`): the four programs link, every uniform the layer sets is active with its setter's type, three negative controls refused: RESULT ok.
- **Mutation check** (`round7/mutate7.py`, `mutation7.log`): 22 mutants of the new code (film mark in the normal view, the M toggle, opacity, fill, outline pattern and colour, thinning, size and underlay floors; chapter stepping, rack easing, eye height, framing share, a beat leaving its window, a beat with no rack; the look table, a missing species, the mesh size, the shadow pass and caster), **22 killed**.
- **Copy audit** of a fresh pack: **0 blocking hits** (272 files, 230 allowed; a first run had one hit, a path in a comment, which was reworded). `check_governance.py`: ok.

## 8. Law check (round 7)

No unit, soldier, horse, gun, wagon, flag, earthwork, fence or tree was added, removed, moved or given an earlier arrival (the tree census is 124,570 before and after, instance by instance); the mark of every man is on every man in the film view, in the tier's glyph, colour and outline pattern, and the normal view is unchanged; no tier mark was removed, made smaller or hidden; no gate threshold or night constant was changed (the 3:1 night figure was used as a floor, not lowered); no beat adds an event (each is at the row, place and time of its chapter, said in its caption); the firing of the motion sheet is a test-page addition that is said in the sheet, the decision, the critique and the register proposal; nothing historical was written to fill a gap (G2, G3, G7, G8 are named render-quality gaps); no host circumvented; nothing deployed.

## What is left, ranked (after round 7)

1. **Owner:** the two questions of CIN7-1 (the day figure for the mark; the band of marks at film distance), the confirmation of the crown look table, the beats and the rack; real-GPU look at everything in rounds 1 to 7 (tree triangle cost first); the listening review.
2. **Trees** (G2, smaller): branch structure, leaf cards at close range, trunks with flare and bark; measured forms of the 1863 woodlots if any source gives them.
3. **Infantry fire in the real layer** (G7): the layer has no infantry fire event; what a regiment does at the shot cannot be filmed in the product until the record gives engagement windows for infantry.
4. **Smoke banks** (G3) once Q14 gives places and mounts.
5. **The ground** (G1), **4 July haze** (G5), **November shadows** (G6), **first-day terrain extent** (G4), as before.
6. **The next critique:** a fresh walk through the whole film (twelve shots now) at 1440 x 900 on the real GPU if the owner has it; the Little Round Top cut-in; close-range crowns at 5 to 15 m; a still sequence of a man at the shot at 5 m (item 5a above).

# Round 8 (2026-12-21): the still of one man at the shot, trees at 5 to 15 m, the fire cue, the canopy reveal, the lens, rain, crossing lines

Pictures, data and logs: `cinema-2026-12-20/round8/` (README there). Software GL (SwiftShader, headless system Chrome, 1440 x 900 or 1280 x 720 at deviceScaleFactor 1 as said), every picture LOOKED AT; real-GPU confirmation and the listening review remain owed. Decisions: `decision_log.md` DEC-CIN8 (CIN8-1 to CIN8-9), DELEGATED under DEC-DELEG-K, reversible. Register proposal `register/proposed/cinema8/cinema8-film-view-presentation.md`. No milestone is claimed; nothing was deployed.

## 1. What the frames showed first (the infantry fire list, re-rendered: `round8/before/`)

Eleven frames (`tests/infantry-fire-shots.mjs`, the 5th Michigan, the 7th Michigan, the 12th Corps at Culp's Hill) on the tree of HEAD before this round, plus the one-man sequence (`round8/man-before/`) and ten tree views before (`round8/trees-before2/`): the firing line unreadable at 90 and 260 m (no smoke, nothing to tell it from a standing line); the Culp's Hill lines at 04:30 crossing (the 5th Ohio across the 111th Pennsylvania); the canopy over the 12th Corps at 240 m (only marks); the low front camera filled by violet rectangles; trees at 5 to 15 m a black crown on a stick.

## 2. What was done, item by item

| Item of the list | What was done | Test (red first) | Frames |
|---|---|---|---|
| Little Round Top cut-in | cut (CIN8-1): its three named units stand 1.5 km apart at 17:30, the centroid is no place | `cinema8-beats.test.mjs` (2; red: "the nearest placed unit is 439 m from the aim point") | `round7/beats-final/film-3-0.5.jpg` (before) |
| Tree crowns at 5 to 15 m | flared trunk with bark, 7 limbs within 60 m, leaf cards within 34 m, sun through the leaves (CIN8-5) | `cinema8-trees.test.mjs` (5 + the 5 of `cinema-trees.test.mjs` adjusted to the new rings); native GLSL compile (llvmpipe) | `trees-before2/*`, `trees-after4/*` (and `trees-after3/` for the backlit view) |
| A still sequence of one man at the shot, 5 m | `tests/cinema8-man.mjs`: the unit's own fire plan names the man's shot time; ten frames from -3 s to +3 s with the clock paused; found on the way: the lens was focused on the ground behind the man and never nearer than 8 m (CIN8-6) | `cinema8-focus.test.mjs` (7) | `man/contact-sheet.jpg`, `man/*.jpg`, `man-before/*` |
| Low front camera "inside the plate" | the diagnosis was wrong: with only the overlay hidden the rectangles stay, they are the regimental flags (CIN8-2); the plate fill now gives way when it takes much of the picture | `cinema8-overlay.test.mjs` (6) | `shots-b/five-mi-ground-front[-nooverlay].jpg`, `-broad` |
| Culp's Hill 04:30 lines crossing | the later of two day positions whose lines overlap is moved inside its own uncertainty (CIN8-8): the 5th Ohio and the 111th Pennsylvania clear; 35 units move 1.1 to 17.5 m | `cinema8-separate.test.mjs` (7), `cinema8-separate-layer.test.mjs` (2), `daypos.test.mjs` unchanged | `shots-a/culps-0430-film.jpg` against `before/culps-0430.jpg` |
| Canopy over the 12th Corps at 240 m | crowns thinned in a disc round the ground point looked at, film view (CIN8-4) | `cinema8-reveal.test.mjs` (5) | `shots-a/culps-line-film.jpg` against `before/culps-line.jpg` |
| Firing lines past 90 m; the tier of fire on the mark | a fire cue in the tier of the window, a card sentence (CIN8-3); the per-man mark stays plausible-procedural | `cinema8-overlay.test.mjs` (the same 6) | `shots-b/five-mi-fire-130.jpg`, `five-mi-fire-wide-film.jpg`, `shots-a/culps-0430-film.jpg` |
| G2 to G8 | G2 closer, G5 closed as a look parameter (CIN8-7), G6 diagnosed, G3, G4, G8 and the new G9 registered with their reasons (CIN8-9) | `cinema8-weather.test.mjs` (2) | `g5-before/`, `g5-after/`, `g6/` |

**The one man at the shot** (`man/contact-sheet.jpg`, the 5th Michigan on 2 July at 17:05, man 111 of 283, chosen as the one nearest the middle of the line that no other man stands in front of; the camera 5 m from him, 1.5 m up, 18 degrees off his front; the clock is the unit's own plan: his shot is at 17:05:01.39 on the layer's clock, his cycle is 202 s because the pace is spread over the window, DEC-INFFIRE-3). **What the stills show:** at -3 s and -1 s he holds the piece at the shoulder, cheek to the stock; at -0.4 s and -0.12 s it is levelled; at the shot the picture is the same as at -0.12 s; at +0.12 s the white smoke of the same fire event has opened over the muzzle and the piece is lower; at +0.3 s it fills the left of the frame; at +0.6 and +1.2 s it drifts and thins, and the neighbour who fires next is seen through it; at +3 s it is gone from the man. The smoke starts 0.12 s after the shot (the charge's own lead, `fx3d/emit.mjs`), as the layer says. **What they do not show:** a recoil of the body (the stills at the shot and 0.12 s before are the same pose to the eye; the muzzle drops by the next frame), and the flash of the shot (10 to 40 ms, between two samples; a small bright point at the muzzle at +0.3 s). **What is wrong in them:** the flag cloth that crosses the frame at 1 to 3 m is a flat lilac wedge with a ragged edge (G9); the figures are the product's stylised models (flat-shaded, no cloth folds on the coat); the faces are of one mould with a beard; the men's hands to the face (the loading) read well.

**Trees at 5 to 15 m** (`cmp-trees-10m.jpg`, `cmp-trees-rim-9m.jpg`, `cmp-trees-under-4m.jpg`, before on the left; the same isolated tree of 23 m with a crown radius of 6 m, 245 m from the Peach Orchard, the camera 1.7 m up on the sun's side, no depth of field). Before: a black lobed crown on a thin stick, no limbs. After: the trunk flares at the foot and shows furrows; two limbs leave it under the crown; the crown surface is of leaves (two layers of shapes with a tone and a midrib each); from below the leaves take the sun through; the edge of the crown is open at the rim. **Still wrong:** no twigs, the leaves are flat-shaded cards, the trunk is near black on its shaded side, the underside is dark, and from 20 m out the crown is the lobed ball of round 7. The cut-outs are visible as fine dots where the near and far sides of the crown line up (the sky through two layers of gaps).

**The lens.** The first still of the sequence showed the man out of focus: the film lens focused where the centre ray met the ground (30 m or more behind him) and never nearer than 8 m. It now focuses on the first rank of men the centre ray passes through (`lens-focus.mjs`), floor 3 m, and a scripted camera can name its focus. This changes every low film frame of a line of men: in `shots-b/five-mi-ground-front-broad.jpg` the near rank is soft and the line sharp, as a camera would have it.

**The plate.** The frames of the infantry fire list read the large violet rectangles as the unit's plate. With only the overlay canvas hidden (`shots-b/five-mi-ground-front-nooverlay.jpg`) they are unchanged: they are the flags. What was added (the plate fill gives way) is a guard with no effect on those frames; the frame now reads as it should from a broadside camera (`five-mi-ground-front-broad.jpg`: the line sharp, the flags upright in it, the plate an outline).

**The fire cue.** At 130 m (`shots-b/five-mi-fire-130.jpg`) and 260 m (`five-mi-fire-wide-film.jpg`) the 5th Michigan carries a green ring with rays and "firing · documented" (the tier of its window: the printed 4.30 p. m. and 6.30 p. m.); at Culp's Hill (`shots-a/culps-0430-film.jpg`) the three Pennsylvania regiments of Kane's brigade carry cues, two "firing · plausible-procedural" and one "firing · inferred" (the tiers of their windows: a printed start with a bound or the dusk convention for an end, or a printed start and end read from the report). 27 to 127 cues are drawn in a frame, one per firing regiment. It is a mark on the picture (as the tier marks are), not a thing in the scene: the smoke past 90 m stays as faint as its physics makes it.

**The canopy.** At 240 m (`shots-a/culps-line-film.jpg`; the disc 130 m across at full strength) the oak canopy over the 12th Corps is thinned: the ground, the trunk shadows and the line's marks show in a clearing round the aim; with the notice "crowns thinned where you look, so the men under them show (no tree is moved or removed)". The men are still 1 to 2 px (G8); the dither reads as dots, and in the 130 m view (`five-mi-fire-130.jpg`) it also thins the crowns between the camera and the line (a side effect that helps the shot).

**Culp's Hill at 04:30** (`shots-a/culps-0430-film.jpg`, 160 m up, film view): the Ohio regiments lie in parallel lines, the 111th Pennsylvania ends at the end of the 5th Ohio's line instead of crossing it, the fire cues stand at the Pennsylvania lines; the best frame of the product's morning. **Not done:** 13 crossing pairs remain on 3 July at 04:30 (of 45 overlapping pairs among 338 standing regiments): 9 involve a unit whose day position is not drawn (a ledger place or a formation label: for example the 7th, 76th and 84th New York of Cutler against the 71st Pennsylvania, the Biddle regiments against Gilsa's), 3 are inside one group (Nicholls' Louisiana regiments, one pack), 1 is Baxter's 90th Pennsylvania across Carroll's 14th Indiana, two day positions that did not clear inside their uncertainty: CIN8-8.

**Rain** (G5, `g5-before/` and `g5-after/4jul-seminary-1400.jpg`, 4 July 14:00, 400 m): visibility in rain 1,479 m (it was 927 m); the mid-ground band of the frame is 8 grey levels darker (mean luma 188 to 180) and the near band 10 (116 to 106) with the same contrast: modest, as the record gives rain and no visibility figure.

**November** (G6, `g6/`, `g6-after/`): the dark polygons are the vegetation layer's (gone with it); the renderer's shadow flag off leaves them (it leaves the last maps bound, so this does not decide); the far canopy mix changed nothing and was taken out again. Open: a probe with the trees alone.

## 3. What was changed (all presentation and layout; the units, tiers, arrivals and the tree census are untouched, except the 35 positions of CIN8-8, inside their uncertainty)

| Fix | Files | Test |
|---|---|---|
| Cut-in cut | `src/director.mjs` | `tests/cinema8-beats.test.mjs`, `tests/director.test.mjs` (22), `tests/cinema-mark-key.mjs` |
| Plate guard, fire cue, card sentence | `src/overlay.mjs`, `src/history/fire-windows.mjs`, `src/ui/card.mjs` | `tests/cinema8-overlay.test.mjs` (6) |
| Lens focus | `src/lens-focus.mjs`, `src/theatre.mjs` | `tests/cinema8-focus.test.mjs` (7) |
| Crowns close, canopy reveal | `src/ext/vegetation/gl.mjs`, `reveal.mjs`, `index.mjs` | `tests/cinema8-trees.test.mjs` (5), `cinema8-reveal.test.mjs` (5), `cinema-trees.test.mjs` (adjusted rings), `vegetation-glsl.py` + dump (the new uniforms) |
| Rain mist | `src/weather3d/params.mjs`, `timeline.mjs` | `tests/cinema8-weather.test.mjs` (2) |
| Crossing day positions | `src/history/separate.mjs`, `placement.mjs`, `real.mjs`, `src/ui/card-sections.mjs` | `tests/cinema8-separate.test.mjs` (7), `cinema8-separate-layer.test.mjs` (2) |
| Review scripts | `tests/cinema8-man.mjs`, `cinema8-shots.mjs`, `cinema8-trees-view.mjs`, `cinema8-g6.mjs` | (reports) |

Mutation check (`round8/mutate8.py`, `gates/mutation8.log`): **41 mutants of the new code, 41 killed** (the pass for the fire cue, the plate, the window lookup, the reveal rule, the lens focus, the crowns' shader text and constants, the rain share, the separation and its placement). The first pass killed 36: five survivors, each a test that was too weak, and each got a test or a better mutant: a footprint read in its mirror (a symmetric footprint could not tell, now an asymmetric one: the strip is entered at 25.7 m, not 28.6 m), a ridge under the aim point (the test looked at x, which a camera looking along z never changes: now z), limbs in the shadow pass (the test matched the colour pass's own line: now the exact line), a move that leaves the loaded ground (no group of the real layer reaches the edge, so the rule was taken out into `shiftedPack` and tested with constructed data), and one mutant text that did not match the code. The argument that placement.mjs gives `shiftedPack` for the box is not mutated: no real-layer test can tell it from `true`, and the rule it feeds is killed above.

## 4. Checks

- **Q03:** `python3 -I tools/bt/gates/q03_anachronism.py` through `tools/horde/bench.sh` on a clean worktree of HEAD and on this tree: **FAIL, 1,408 items: PASS 950, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1 on both; 0 verdict differences and 0 differences in any reason** (`gates/q03-base`, `gates/q03-mine`). No threshold touched.
- **Q23:** FAIL, 108 items, PASS 81, FAIL 19, NOT-RUN 2, N/A 6 on both; **0 item and 0 reason differences** (`gates/q23-base`, `gates/q23-mine`); the film's cue and the plate guard draw nothing in the run of the gate (the stage it builds has no activity table).
- **Q04 / Q05 / Q06** (arrival, speed, path; the 35 moved units change a route length by 17 m at most): **Q06** (path): 5,949 items, FAIL 130 / PASS 5,805 / N/A 14 on both, **0 verdict and 0 reason differences**. **Q04** (arrival), coarse grid: 5,125 items, PASS 4,939 / NOT-RUN 185 / FAIL 1 on both, **0 differences** (the dense grid of the committed result could not be run: the node child of the gate was killed by the container's memory limit, SIGKILL after 6 to 7 GB, three times, on both trees and with nothing else of mine running; `gates/pipeline.log`). **Q05** (speed): the same kill at the dense grid on both trees; a coarse-grid run of the base tree was stopped by me after 20 minutes at 7.4 GB without a result (`gates/pipeline2.log`): **not measured**. Instead of the missing gates, the layer's own report was compared directly (`gates/arrival-check.txt`): of 552 day-stop arrivals 40 differ, by at most 0.183 min (11 s), **none arrives before its window opens**; the 737 ledger arrivals are identical; 4 ledger offsets differ by 1 to 3 m of distance and 0 min of lateness; the layer's defects 0 on both. The item-by-item comparisons are in `gates/item-diff.txt`.
- **Q10, gate `sky.spec.mjs`** (through `tools/horde/bench.sh node --test`, `gates/q10-run.log`): **PASS, 7 of 7**. Day (3 Jul 13:30, open camera) mean luminance 83.8/255 (round 7: 87.3), the ten gate nights 30.6 to 42.6 (round 7: 29.1 to 44.9; 3 Jul 22:00: 33.8, 4 Jul 03:30: 42.6, 9 Jul 00:30: 35.5), p5 at least 16, contrast at least 0.49, near-black pixels 0.0 percent at every one, the night under 0.75 of the day at every one (highest 0.51). The thresholds are those of the gate (mean 24, p5 6, under 2 percent below 8, Michelson 0.2, night under 0.75 of the day), unchanged.
- **Q10, 82 night minutes re-measured** with the scan tool (the same list as rounds 6 and 7; the rain mist changes the nights of 4 and 5 July, the crowns' close drawing every open-camera frame a little): all 82 minutes of the list (`gates/night-rerun.jsonl`, `night-list.txt`) differ from round 7's value, by -2.33 to +2.84 (mean +1.27; the largest at 10 Jul 03:29 to 03:31 and 7 Jul 01:36 to 01:37); minimum mean **29.64** (1 Jul 20:54; round 7: 27.37 at 9 Jul 03:51), 5th percentile at least 15, near-black pixels 0 in all 82, Michelson at least 0.494. Not all 4,917 minutes: the list is the eight lowest-mean minutes of each of the nine nights and the ten gate minutes, as in rounds 6 and 7.
- **Node:** (`gates/node-suite.log`) the whole app suite on this tree: 1,997 results, 1,988 pass, 8 skipped, **1 fail** (`timeline-overlay.test.mjs` "the seeded, unverified pill ...", which fails the same on a clean worktree of HEAD). (A first run had a second failure, `history.test.mjs` "HISTORY-LAYER-NOTES.md is current": one printed distance range of the generated notes moved with the separation; the file was regenerated, 71 to 73 m became 72 to 73 m for TMJ1-047.) New files: overlay 6, focus 7, reveal 5, trees 5, beats 2, weather 2, separate 7 + 2. `timeline-overlay.test.mjs` "the seeded, unverified pill ..." fails the same on a clean worktree of HEAD (the timeline seed file is in flux in another lane); not touched.
- **Native GLSL compile** (`tests/vegetation-glsl.py`, Mesa llvmpipe, GLSL ES 3.2, `gates/vegetation-glsl.log`): the four programs link, every uniform the layer sets is active with its setter's type (the two new ones, `uReveal`, `uNearBranch`, included), the three negative controls refuse: RESULT ok.
- **Mutation check** (`round8/mutate8.py`, `gates/mutation8.log`): **41 of 41 mutants killed** (the five survivors of the first pass and what was done are in section 3, under the table).
- **Copy audit** of a fresh pack: **0 blocking hits** (276 files, 230 allowed; `gates/copy-audit.log`, `copy-audit.json`). `check_governance.py`: ok (`gates/governance.log`: no failure; coverage Q17, Q18, Q23 true; 969 sub-requirements linked, none passing without a gate).

## 5. Law check (round 8)

No unit, soldier, horse, gun, wagon, flag, earthwork, fence or tree was added, removed or given an earlier arrival (the tree census is the data's and was not touched; `model.mjs`, `mesh.mjs` and `vegetation.json` are byte-identical to HEAD); 35 regiments, batteries and the like stand 1.1 to 17.5 m from where they stood, inside the stated uncertainty of their position (at most 90 percent of its sigma), and say so on their day position and card; no unit was moved to suit a camera (the Little Round Top cut-in was cut, not fed); the tier of the fire is shown (a cue in the colour and pattern of the window's tier, and on the card), no tier mark was removed, made smaller or hidden (the plate's outline, glyph and the per-man marks are untouched; only the fill of a plate that fills the picture gives way); the canopy reveal says so on the picture; nothing historical was written to fill a gap (no muzzle flash, no smoke, no march, no flag device was invented); no gate threshold or night constant was changed; no host circumvented; nothing deployed; no file of the kit evidence, `tools/bt/kit_gap*` or the gap search record was touched.

## What is left, ranked (after round 8)

1. **Owner:** the placement rule for the remaining overlapping standing regiments (45 overlapping pairs at 04:30 on 3 July, 13 crossing: ledger places and formation labels, one group's own pack, one pair of day positions); whether the canopy reveal is also the normal view's default; the flags at close range (G9); the real-GPU look at everything in rounds 1 to 8 (the cost of the limb mesh and the leaf cards first: 280 limb triangles a near tree in chunks within reach of 60 m); the listening review of the smoke and the delayed report.
2. **Trees** (G2, smaller): twigs and a leaf with a shape of its own, bark that is not near black in shade, crowns past 20 m that are not lobed balls; measured forms of the 1863 woodlots if any source gives them.
3. **Flags** (G9): cloth with folds and edges at 1 to 3 m, still with no device that no record gives.
4. **The shot itself:** the flash of a shot (10 to 40 ms) is between two frames of a stills run; the body's recoil is not visible in the sequence; a high-frame-rate capture on a real GPU is the test.
5. **November** (G6): a probe with the trees alone to find what the dark polygons are; **smoke banks** (G3) once Q14 gives places; **first-day terrain extent** (G4), the owner's choice of method; **crowd density at film distance** (G8).
6. **The next critique:** a walk through the whole film (eleven shots) on the real GPU at 1440 x 900; the Culp's Hill and Cemetery Ridge chapters with the reveal; the low beat at East Cemetery Hill with the new lens.

# Round 9 (2026-12-21, second pass of the day): one placement rule for every standing regiment, flags with cloth, November found, the reveal as a default, twigs, the cue from the plan's shots, the recoil, the memory of the gates, the gap at Little Round Top

Pictures, data and logs: `cinema-2026-12-20/round9/` (README there). Software GL (SwiftShader, headless system Chrome, 1440 x 900 or 1280 x 720 at deviceScaleFactor 1 as said), every picture LOOKED AT; native checks of the shader text on Mesa llvmpipe (GLSL) and wgpu-native over SwiftShader (WGSL); real-GPU confirmation and the listening review remain owed. Decisions: `decision_log.md` DEC-CIN9 (CIN9-1 to CIN9-9), DELEGATED under DEC-DELEG-K, reversible. Register proposal `register/proposed/cinema9/cinema9-film-view-presentation.md`. No milestone is claimed; nothing was deployed.

## 1. What the round-8 list asked, and what was found first

The list left eight items. Counting for real, three days, every hour, the stage's own footprints of men who have been standing for ten minutes, showed that the round-8 count of 13 crossing pairs (at 04:30 on 3 July, day positions only) was the corner of a larger fact: **298 distinct overlapping pairs** (104 of them at 04:30 on 3 July alone, among 404 standing regiments). 53 were inside ONE group: the four Louisiana regiments of Nicholls stood at 308, 276, 208 and 180 degrees in a pack laid out at 274, because each unit took the heading of its own last leg while the pack's pitch of 22 m assumes one. 227 were ledger places with several clauses naming one place, packed each at its centre (four regiments on one spot). The Round-8 rule never saw them: it looked at day positions of one date.

## 2. What was done, item by item

| Item of the list | What was done | Test (red first) | Frames |
|---|---|---|---|
| 1. Crossing lines for all standing regiments | stand with the heading of the group; one pass over day positions, the hour sheet and ledger places that stand at the same time, windows instead of one date, fixed groups, ring search, never off the ground; a card note, "Lines overlap" where it cannot be cleared (CIN9-1) | `cinema9-placement.test.mjs` (4), `cinema9-separate.test.mjs` (7), `cinema9-overlap.mjs`, `cinema9-arrivals(-diff)` | `shots/culps-0430-film.jpg` (against round 8 `shots-a/culps-0430-film.jpg`) |
| 2. Flags at 1 to 3 m | cloth in the vertex program (hang, stream, ripple, normal), wind of the weather timeline, stripes, stars by date, saltire, marked GAP with hatching (CIN9-2) | `cinema9-flags-glsl.py` (27 checks on llvmpipe), `crowd-lod-naga.py` (WGSL accepted), `crowd-lod-glsl.py`, `cinema9-flags.test.mjs` (7) | `flags/*.jpg` |
| 3. G6, November | switches for the trees and the ground alone; cause found: the ground cover (CIN9-3) | probe `cinema9-g6.mjs` | `g6/` |
| 4. Canopy reveal | on in every view, acts where men stand under it, those men carry the full mark (CIN9-4) | `cinema8-reveal.test.mjs` (7), `overlay-marks.test.mjs` (+1) | `shots/culps-line-film.jpg`, `culps-line-normal.png` |
| 5. Trees | 14 twigs, a lit trunk in shade, a scalloped rim (CIN9-5) | `cinema9-trees.test.mjs` (5), native compile `vegetation-glsl.py` | `trees/` |
| 6. Fire cue and recoil | the cue from the plan's shots (rounds, powder, ring of the report at the speed of sound); the torso takes the impulse; no flash or smoke added (CIN9-6) | `cinema9-cue.test.mjs` (5), `cinema9-recoil.test.mjs` (3) | `shots/five-mi-fire-130.jpg`, `man/` |
| 7. Q04 dense and Q05 | found the memory: an unbounded memo of the arrival model (CIN9-7) | `cinema9-memo.test.mjs` | `gates/mem/` |
| 8. Little Round Top | a marked gap shot (CIN9-8) | `cinema8-beats.test.mjs` (+2) | `gap/` |

**What the frames show now.**
- **Culps Hill at 04:30** (`shots/culps-0430-film.jpg`, 160 m up): the Ohio regiments (7th, 29th, 66th) lie in parallel lines side by side, the 29th, 109th and 111th Pennsylvania and the 5th Ohio lie as separate strips, none crosses another; 104 overlapping pairs of settled regiments at this minute before the round, 1 after (a pair at Cemetery Hill that the rule marks unresolved). Each firing regiment carries the cue of round 8 and now the rounds of the last 10 s and the powder they burned ("48 rounds in 10 s, 0.19 kg of powder"); the 3 July frame is the best of the product's morning, as in round 8, with the lines no longer odd angles.
- **Canopy** (`shots/culps-line-film.jpg`, `culps-line-normal.png`): the disc is thinned where the 12th Corps stands, its men carry the full mark (the heaviest marks of the picture), the notice says so; the normal view now does the same where men stand under the disc and nothing where they do not.
- **Cue** (`shots/five-mi-fire-130.jpg`): "firing · documented, 17 rounds in 10 s, 66 g of powder" at the 5th Michigan's line, the lines parallel.
- **Flags** (`flags/`): the national colour shows its stripes (and its canton where the camera sees it), the regimental colour is the lilac gap with its hatching and folds instead of a flat wedge; the cloth stands off the staff in a breeze and hangs in a calm.
- **The man at the shot** (`man/contact-sheet.jpg`): a different man from round 8 (the same rule picks the one nearest the middle of the line that nothing stands in front of); the colour of his regiment hangs at the left of every frame as hatched cloth with folds; the torso's 1.4 cm and 1.4 degrees are what the stills show: not a gesture.
- **Little Round Top** (`gap/gap-0_5.jpg`): the 20th Maine's plate in front of the line, the 83rd Pennsylvania and the 44th New York to its left, the hatched caption "Registered gap ..." on the picture the whole shot. **Wrong in it:** the camera stands in the wood: crowns of the hill fill the foreground (dithered by the reveal); the empty slope the shot is about is behind them.
- **Trees** (`trees/`): the twigs at the fork, a lighter trunk, a scalloped rim; **wrong in it:** the trunk in the shade of its own crown is still dark (a measured 17 to 20 of 255 before the skylight term, see the checks), the leaf cards are flat, the twigs are tubes.

## 3. What was changed (all presentation and layout; the units, tiers, arrivals and the tree census are untouched, except the slots and positions of CIN9-1, inside their stated uncertainty)

| Fix | Files | Test |
|---|---|---|
| Heading, windows, ring search, one placement pass, the card note | `src/history/real.mjs`, `placement.mjs`, `separate.mjs`, `src/ui/card-sections.mjs` | `cinema9-placement.test.mjs`, `cinema9-separate.test.mjs`, `cinema8-separate.test.mjs`, `cinema8-separate-layer.test.mjs`, `daypos.test.mjs` (a moved ledger slot is a refined slot), `crowd-lod-real.test.mjs` (threshold: the unit stands with another heading) |
| Flag cloth | `src/crowd/flag-shader.mjs` (new), `shaders-gl.mjs`, `shaders-wgsl.mjs`, `gl.mjs`, `gpu.mjs`, `crowd.mjs`, `meshes.mjs`, `src/flag-wind.mjs` (new), `render-host.mjs`, `theatre.mjs` | `cinema9-flags.test.mjs`, `cinema9-flags-glsl.py`, `crowd-lod-glsl.py`, `crowd-lod-naga.py` |
| G6 switches | `src/ext/vegetation/index.mjs` | probe `cinema9-g6.mjs` |
| Reveal default, marks in the disc | `src/ext/vegetation/reveal.mjs`, `index.mjs`, `src/overlay.mjs`, `theatre.mjs` | `cinema8-reveal.test.mjs`, `overlay-marks.test.mjs` |
| Trees | `src/ext/vegetation/gl.mjs` | `cinema9-trees.test.mjs`, `cinema8-trees.test.mjs`, `vegetation-glsl.py` |
| Fire cue, recoil | `src/overlay.mjs`, `src/anim3d/fire-plan.mjs`, `recoil.mjs` (new), `musketry.mjs`, `data/anim3d/clips.json` | `cinema9-cue.test.mjs`, `cinema9-recoil.test.mjs`, `anim3d.test.mjs` |
| Gate memory | `src/history/arrivals.mjs`, `tools/horde/memcap.py` (new) | `cinema9-memo.test.mjs` |
| Little Round Top gap shot | `src/director.mjs`, `src/ui/cinema.mjs`, `index.html`, `styles.css` | `cinema8-beats.test.mjs`, `director.test.mjs` |
| Review scripts | `tests/cinema9-overlap.mjs`, `cinema9-arrivals.mjs` (+ `-diff.py`), `cinema9-flags-shots.mjs`, `cinema9-gap-beat.mjs`, `cinema9-g6.mjs` | (reports) |


## 4. Checks

- **Q03:** `python3 -I tools/bt/gates/q03_anachronism.py` through `tools/horde/bench.sh` on a clean worktree of the round-8 HEAD (with the one memory patch of the arrival model: DEC-CIN9-7) and on this tree: **FAIL, 1,408 items: PASS 950, FAIL 453, NOT-RUN 1, BLOCKED-INPUT 3, N/A 1 on both; 0 verdict differences** (one item's evidence list, the validity census of the kit's members, differs in a file path; `gates/item-diff.txt`). No threshold touched.
- **Q23:** FAIL, 108 items, PASS 81, FAIL 19, NOT-RUN 2, N/A 6 on both; **0 verdict differences**; the evidence of 3 items differs (the product's layer events scanned: 21,519 before and 21,494 now, 25 fewer events because shorter paths are simplified to fewer waypoints; a sidecar path).
- **Q06 (path):** FAIL on both, **130 FAIL**, N/A 14; items 5,949 before and 5,934 now (PASS 5,805 and 5,790): the 15 items that are gone are the Iron Brigade's five regiments' checks under C-043 = v2 (three checks each): their behaviour under that option now equals the one of another scenario, so the gate folds them into that item (an item stands for every scenario that gives a unit the same scene); **0 verdict differences**. The path lengths in the evidence differ (the slots moved).
- **Q04 and Q05, dense grid over the whole of S*, one at a time through `tools/horde/bench.sh` under `tools/horde/memcap.py`** (cap 9.5 GB, the process tree's resident set polled every second, peak logged in `gates/mem/*.jsonl`): see DEC-CIN9-7 for the cause. Measured: the hash loop of Q04 over all 1,655 scenarios, which killed the round-8 runs before the first scan, peaks at **1,250 MB** and takes 361 s (the unfixed loop: 3.9 GB after 386 scenarios, 4.6 GB after 521, in 144 s); the default scenario's dense scan alone is 19 minutes of CPU at 340 to 383 MB. The status of the full runs is in the last paragraph of this section.
- **Arrivals, the layer's own report, base against this tree** (`gates/arrival-check.txt`, `tests/cinema9-arrivals(-diff).py`): ledger arrivals 737 and 737; **586 of 586 on-time arrivals identical to the second**; of the 151 late ones 52 differ (87 s earlier to 8 s later, by the length of the route); day stops 552 and 552, 206 differ (151 s earlier to 224 s later), **none before its window opens**; defects 0 and 0; offsets 355 and 355.
- **Native shader checks:** GLSL of the figure pass on llvmpipe (`crowd-lod-glsl.py`): five programs link, `uFlagA` and `uFlagB` are active with the setters' types, RESULT ok; WGSL on wgpu-native over SwiftShader (`crowd-lod-naga.py`): the module and five pipelines are accepted, every negative control refused, ok; the flag cloth's GLSL (`cinema9-flags-glsl.py`): 29 of 29 checks; the vegetation programs (`vegetation-glsl.py`): RESULT ok.
- **Mutation check** (`round9/mutate9.py`, `gates/mutation9.log`, run on a worktree): **50 mutants of the new code, 50 killed.** The first pass killed 46; the four survivors were: the ground rule of a ledger group (now `groupAllow`, tested on its own and on the real layer), a fixed group that crosses an earlier one (the test now has one; the mutant needed both of its guards), the gap flags' hatching (now counted in colours), and the WGSL call of the cloth (now read from the shader text).
- **Copy audit** of a fresh pack: **0 blocking hits** (279 files, 230 allowed; `gates/copy-audit.log`). `check_governance.py`: ok (`gates/governance.log`: no failure; coverage Q17, Q18, Q23 true; 969 sub-requirements linked, none passing without a gate).

- **Still running or not yet measured at the time of writing:** MARKER_PENDING

## 5. Law check (round 9)

No unit, soldier, horse, gun, wagon, flag, earthwork, fence or tree was added, removed or given an earlier arrival (the tree census is the data's; `model.mjs`, `mesh.mjs` and `vegetation.json` are byte-identical to the round-8 HEAD: the layer's trees are drawn with twigs and a different bark, not placed anew); 245 of the 439 drawn units stand at a slot or a position that the placement rule moved, inside the stated uncertainty (at most 90 percent of the gazetteer's or the claim's sigma), and say so on their card; no unit was moved to suit a camera (the Little Round Top shot looks at the one unit that stands there, and the Alabama regiments stay where the layer put them, over a kilometre off); no flag device, motto, name or regimental pattern was drawn (none is in any record): the Union regimental colours keep the marked gap with hatching, the national colour has the statute's stars for the date, the battle flag the documented type; the cue draws no flash and no smoke (the fx layer's shots, from the same plan, are the only ones), the recoil is marked plausible-procedural with its inputs; the tier of every mark is as it was; no gate threshold or night constant was changed; no host circumvented; nothing deployed; no file of the kit evidence, `tools/bt/kit_evidence*` or the gap search record was touched.

## What is left, ranked (after round 9)

1. **Owner:** (a) the cap of the placement rule (90 percent of the stated uncertainty; ledger places have sigmas of 250 to 561 m, so a regiment can stand 285 m from where round 8 drew it) and the five groups that stay marked "Lines overlap" (the Louisiana position TM3-024, Herr Ridge, Cemetery Hill, TM3-161, East Cemetery Hill); (b) the reveal as the default of every view; (c) the scale of a flag seen from afar; (d) the real-GPU look at everything in rounds 1 to 9 (the cost of the cloth's vertex program, of the 21 tubes of the limbs and twigs a near tree, of the leaf cards and of the full marks), and the listening review of the smoke and the delayed report.
2. **Flags:** the Confederate battle flag's cloth did not come into the frames; only a real-GPU run shows the ripple in time; a flag at 100 m is still 1.65 by 1.9 m; the pattern of a Union regimental colour, the Irish harp and the cavalry guidon's designation are in no record, so they stay the marked gap.
3. **Trees:** twigs are 5-sided tubes, leaves flat-shaded cards, crowns past 100 m lobed shapes with a scalloped rim; a trunk under its own crown is still the darkest thing in a wood; no tree of 1863 is measured.
4. **November (G6):** the hard edges of the ploughed fields and woodlot floors need the distance to the outline in the decals' mesh (the owner's call: a change of the ground layer's data path).
5. **Little Round Top:** the gap shot's camera stands in the hill's wood; the empty slope the caption speaks of is behind the crowns. A shot from the slope's foot would need a camera on the Alabamians' side, which is the side the record does not give.
6. **The cue:** with 100 or more firing regiments in view the three lines of text collide and some are skipped (the label placer's own rule); the ring of a report is a function of the plan's shots and a still cannot show it going out.
7. **Placement:** the place of a regiment's slot inside a ledger place is plausible-procedural (a packed row), so two regiments of one brigade may stand in a different order from round 8; the heading is the bearing of the approach (facing the enemy would be a different rule for all).
8. **The next critique:** a walk through the whole film (twelve shots and four beats) on the real GPU at 1440 x 900, with the new cloth, the cue's ring and the gap shot; the dense Q04 and Q05 over S* on the final tree if they did not finish (below).
