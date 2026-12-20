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
