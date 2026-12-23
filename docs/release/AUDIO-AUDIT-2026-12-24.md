# Audio audit, 2026-12-24

Objective measurement of every audio asset of the product (the Battle Theatre and the main site). It stands in for a listening review that no script can do by ear; section 11 says what it cannot settle. Produced by `tools/audio/audio_audit.py` (test: `tools/audio/test_audio_audit.py`), data in `docs/release/AUDIO-AUDIT-2026-12-24.json`. Nothing here was deployed; the fixes are in source and take effect in the next build the owner publishes.

Audited commit `8b3d3f1b` plus the fixes of this session. Rendering browser: `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.8127.88 Safari/537.36`. Offline renders: 48 kHz, stereo, 32-bit float.

## 1. Result

| group | assets measured | PASS | WARN | FAIL |
|---|---|---|---|---|
| recordings | 42 | 8 | 31 | 3 |
| dry | 155 | 155 | 0 | 0 |
| scenes | 36 | 34 | 2 | 0 |
| site | 7 | 7 | 0 | 0 |

A further 1 bank buffer produced no audio (`signal.bugle`: no transcribed bugle notation exists, so the bank returns nothing by design, gap AUD-G02; recorded, not hidden).

Counts are after the fixes of this session. The "before" columns in section 5 are the same audit on the audited source without them: before the fixes the scene group had 6 FAIL and 3 WARN of 36 scenes, and the procedural bank 6 FAIL and 9 WARN of 155 buffers.

WARN is a measured deviation from the thresholds in section 2 that a person should look at; FAIL is a defect. Recordings are third-party files and cannot be repaired in the repository, so their FAIL and WARN are reported, not fixed.

## 2. Method and thresholds

Every recording is decoded with `ffmpeg` to float samples at its own rate and channel count, loudness is read from `ffmpeg -af ebur128=peak=true` (integrated LUFS, loudness range, true peak), the rest is computed in numpy on the decoded samples. Procedural audio is rendered offline in headless Chromium (`tools/audio/render_scenes.mjs`, `tools/audio/harness.mjs`) through the shipped modules `src/audio3d/*`: `createAudio3D` with an `OfflineAudioContext`, events pumped once per battle second as the page does, listener at 1.6 m, atmosphere from the documented Jacobs readings (87 F on 3 July 14:00 for the gunfire scenes, 81 F on 2 July for day, 76 F for night; `environment/weather_timeline.json`, secondary source). The main site's `immersive.html` functions and the map bundle's cannon button are extracted from the files in `legacy/dist` and `baseline/dist` (identical: True) and run with a seeded random generator.

Thresholds (chosen by this audit; the plan gives none except that delay equals distance over speed of sound "within tolerance"):

| check | threshold | level |
|---|---|---|
| clipping | 3 or more consecutive identical full-scale samples, or at least 0.1 percent of samples at or above 0.999 | FAIL |
| over full scale | any sample with |x| above 1.0 in a rendered output; in a decoded lossy recording | FAIL; WARN |
| true peak | above -1 dBTP (EBU R128 / ITU-R BS.1770 ceiling); not judged for dry source buffers | WARN |
| DC offset | mean above 0.005 of full scale (warn) or 0.02 (fail), or above 25 percent of RMS | WARN; FAIL |
| one-shot end | last sample above -40 dB re peak (warn) or -26 dB (fail): the sound is cut off | WARN; FAIL |
| one-shot silence | leading above 0.5 s or trailing above 2.0 s (at -60 dB re peak) | WARN |
| loop seam | second difference at the join above the 99.9th percentile elsewhere (ratio above 1.0); level step above 3.0 dB in both 20 ms and 400 ms windows; silence across the join longer than the longest gap inside the loop + 0.1 s; level dip above 2.5 dB in the first 0.6 s | FAIL; WARN; WARN; WARN |
| delay (pulse probe) | arrival at distance / c(T) plus a constant latency of -1 to 20 ms; slope of arrival time against distance equals 1 / c within 0.2 percent | FAIL |
| delay (synthesized shot) | onset within 15 ms of distance / c plus the shot's own attack offset | WARN |

Leading and trailing silence use a threshold of 60 dB under the file's own peak. Third-octave levels are a Welch estimate (Hann, 16384 points) in dBFS, a full-scale sine reads 0 dB; they are in the JSON for every asset, the tables show the share of energy in five groups.

## 3. What is audited, and what ships

* Recordings: 42 files under `docs/battle-theatre/audio/pilot*/` (ledgered Freesound previews, Wikimedia Commons public-domain US Army calls, one Internet Archive Taps). `sources.json` marks 40 of 42 `shippable`.
* None of them is loaded by any page: `loadRecordings()` has no caller outside `loader.mjs` (callers found: 0), the staged Battle Theatre build holds 0 audio files and `legacy/dist` holds none. The shipped Battle Theatre sound is entirely procedural; the recordings are ledgered stand-ins used for the spectral comparison in `audio3d.test.mjs` and for a future opt-in load.
* Battle Theatre procedural audio: 40 sound ids in `catalog.mjs`, all variants (156 buffers; the bugle returns none), plus the scenes of section 5. The staged copy `deliver/bt-staging/dist` is older than `docs/battle-theatre/app/src` (its `audio3d` files differ), so none of this session's fixes is in a staged build yet.
* Main site: `immersive.html` (55 Hz drone, `cannonBoom`, `musketCrackle`) and the cannon button of the map (`jk` in the bundle). No other page of `legacy/dist` creates an `AudioContext` or loads an audio file (searched).

## 4. Findings

### F1 [FAIL] The master chain overloads: loud scenes leave the engine above full scale

Status: **FIXED**.

The graph ends `trim (+22 dB) -> DynamicsCompressor (threshold -10 dB, knee 6, ratio 12) -> destination`. A DynamicsCompressor is not a limiter: ratio 12, automatic make-up gain, no ceiling. Measured at the engine output (host master 1.0):

| scene | peak dBFS before | samples over 1.0 before | peak dBFS after | samples over 1.0 after |
|---|---|---|---|---|
| napoleon-single-500m | 0.3 | 4 | -1.7 | 0 |
| volley-300men-100m | 0.8 | 9 | -1.6 | 0 |
| near-musket-10m | 1.0 | 11 | -1.6 | 0 |
| near-napoleon-30m | 2.9 | 481 | -1.5 | 0 |
| near-battery-12guns-30m | 4.6 | 1211 | -1.5 | 0 |
| near-volley-1000men-30m | 3.7 | 152 | -1.5 | 0 |

A single Napoleon at 500 m already exceeded full scale. The device or the OS clamps those samples: flat-topped distortion on close batteries. The host mixer's master sits after this stage with a default of 0.8 (squared taper, 3.9 dB down), so at the defaults `near-battery-12guns-30m` would still have been over full scale; the master slider goes to 1.0, where all of the rows above were.

Fix: In `webaudio.mjs` a `WaveShaper` ceiling after the compressor (identity below 0.56, tanh knee to a ceiling of 0.841 = -1.5 dBFS), no oversampling (2x and 4x add 2.7 and 4 ms of delay and, in Chromium, silenced a quiet pulse). New node test `output ceiling curve` and a Python test that renders three of these scenes in Chromium and asserts every sample is at or under 0.8414.

### F2 [WARN] Every noise loop breathes: a 3 to 6 dB level dip once per loop

Status: **FIXED**.

The loops are joined with `makeLoop`, a linear cross-fade. Two uncorrelated noises cross-faded linearly lose 3 dB in the middle of the fade, so each of the loops dipped about 0.2 s after its start, every 10 to 14 s. Level dip inside the first 0.6 s (100 ms RMS against the median), dB:

| loop (buffers flagged before) | dip dB before | at s | dip dB after | verdict after |
|---|---|---|---|---|
| flight.smoothbore#0 | 3.6 | 0.15 | 1.7 | PASS |
| flight.smoothbore#1 | 3.8 | 0.15 | 1.4 | PASS |
| flight.rifled#0 | 2.9 | 0.15 | 1.1 | PASS |
| flight.rifled#1 | 3.4 | 0.15 | 1.2 | PASS |
| amb.insects#0 | 2.7 | 0.20 | 0.3 | PASS |
| amb.rain#0 | 3.1 | 0.20 | 0.5 | PASS |

Loops with a deep window in their first 0.6 s that is not their quietest window (`move.wheels#0`, `move.wheels#1`, `amb.wind#0`) are not flagged: their own gust and beat modulation moves the level by as much, and the audit cannot separate the two there. The seam itself had no click in any loop (second-difference ratio at the join under 1.0 for all of them).

Fix: In `dsp.mjs` `makeLoop` cross-fades with equal power (sine and cosine gains), for every loop that uses it. New node test `makeLoop cross-fades with equal power`.

### F3 [FAIL] Hoof and marching-feet textures carry a DC offset and are cut off at the end; the wind loop carries a small DC offset

Status: **FIXED**.

Worst variant of each. DC is the mean sample value (full scale = 1.0); "end" is the last sample against the buffer peak (anything above -40 dB is a click when the voice stops):

| sound | DC before | end re peak dB before | DC after | end re peak dB after |
|---|---|---|---|---|
| move.hooves | 0.0271 | -9.9 | 0.0000 | -inf |
| move.feet | 0.0199 | -17.0 | 0.0000 | -inf |
| amb.wind | 0.0064 | -30.4 | 0.0005 | -32.2 |

Fix: In `synth-voice.mjs` (20 Hz high-pass and a 60 ms fade-out on `hoofTexture` and `marchingFeet`) and `synth-ambient.mjs` (`removeMean` on the wind bed); helpers `dcBlock` and `removeMean` in `dsp.mjs`.

### F4 [WARN] The birdsong loop had a systematic gap at every repeat

Status: **FIXED**.

Phrases were only started in the first `seconds - 2` s of the 14 s buffer, so the last 2 s were always empty and the loop repeated a lull of at least 2 s. Silence at the end of the loop before: 1.81 s; after: 0.03 s. The 1.5 s of silence at the start that remains is inside the range of the gaps between phrases within the buffer (the audit compares the join with the longest internal gap).

Fix: In `synth-ambient.mjs` phrases start anywhere in the loop and wrap round its end.

### F5 [WARN] The statistical bed of folded shots carried a DC offset

Status: **FIXED**.

The 2 s white-noise loop behind `scheduleFoldedBed` had a mean of about 0.2 percent of full scale; the bed gain turned that into an offset on one channel of the output whenever voices were folded into the bed (volleys of a few hundred men and up). Largest channel mean (full scale = 1.0), before and after:

| scene | voices folded | DC before | DC after |
|---|---|---|---|
| volley-300men-100m | 140 | 0.0096 | 0.0049 |
| volley-300men-500m | 140 | 0.0041 | 0.0021 |
| near-volley-1000men-30m | 840 | 0.0090 | 0.0061 |
| cannonade-150guns-1500m | 0 | 0.0062 | 0.0062 |

The scene with no folded voices (`cannonade-150guns-1500m`) is unchanged; what remains is the shots themselves (finding F13).

Fix: In `webaudio.mjs` the mean of the noise buffer is removed.

### F6 [WARN] The calibration puts the ambient beds at the edge of audibility and the guns into the limiter

Status: **REPORTED (owner/hearing decision)**.

Full scale is mapped to 140 dB SPL with +22 dB of trim (`FULL_SCALE_DB_SPL`, `trimDb`), that is 0 dBFS = 118 dB SPL at the listener. Physically right levels then give:

| bed scene | steady RMS dBFS | peak dBFS |
|---|---|---|
| ambience-day | -90.3 | -71.5 |
| ambience-day-windy | -73.4 | -57.6 |
| ambience-dawn | -84.3 | -65.6 |
| ambience-night | -82.9 | -68.6 |
| ambience-rain | -72.7 | -58.3 |

A bed at -83 to -90 dBFS RMS sits 60 dB or more under the loudest gunfire and, once the user sets the volume so that a volley is comfortable, below the noise of a quiet room. The documented ambient sound that requirement R06 and gate Q13 keep in the empty woods exists in the signal but is very probably not heard. The opposite end: the planner puts a Napoleon at 500 m at 124.9 dB SPL, which is 6.9 dB above full scale before the limiter; the limiter and the ceiling then flatten the drop with distance (measured peak drop 500 m to 2 km 4.2 dB against 12.5 dB planned). Ordering with distance stays monotonic (checked), the magnitude of the fall-off does not for close, loud guns.

Not changed: raising the beds or lowering the guns is a mix decision (it departs from the physical level scale the planner computes) and the PDF leaves it open. Options for the owner: a bed trim of about +30 dB (beds then at about -55 dBFS RMS), a gentler master compressor, or a user-facing loudness/dynamic range setting. Only a listening session can set it; the numbers above are the starting point.

### F7 [INFO] Sound delay is exact in slope; there is a constant processing latency of about 7.0 ms

Status: **REPORTED**.

Pulse probes at 50 m to 5 km at 87 F, and at 50 F and 68 F (section 5.2): the arrival time against distance has a slope of 1 / c within 0.0049 percent at 87 F, and c recovered from the slope is 349.32 m/s against 349.34 m/s modelled; the other two temperatures agree. On top there is a constant offset of about 7.0 ms, the DynamicsCompressor's fixed 6 ms look-ahead plus panner and filter delay. It is the same for every distance, so relative timing between sources is untouched; it is 2.4 m of sound travel and below one video frame. `battleHeard()` already adds the context's output latency but not this look-ahead.

Not changed. If the owner wants the picture to follow the sound to the millisecond, add 6 ms to `outputLatencyS` in `webaudio.mjs`.

### F8 [INFO] A synthesized shot's measured onset is later than its marked main moment by the length of its own attack

Status: **REPORTED**.

The 5 percent-of-peak onset of the dry musket and cannon buffers lies before and after their `mainAtSamples` marker by several milliseconds (section 5.2, second table); after taking out the attack offset and the constant latency every single-shooter scene is within 15 ms of distance / c, except where noted in the table. The engine aligns the marker, not the onset; this is as designed.


### F9 [WARN] The HRTF panner cannot be measured offline

Status: **REPORTED (cannot be settled by this audit)**.

Section 5.5. With HRTF voices on, the same scene rendered in Chromium's `OfflineAudioContext` gave silence, 3 percent or full level on successive runs (the equal-power path is stable). The product uses HRTF for the nearest 40 voices under 900 m, so the near, loud tier of a live session was not measured. Whether the live context has the same start-up gap (the first voices after the HRTF database loads) needs a real-time check: it is on `BROWSER-VERIFICATION-LIST-AUDIO.md`.


### F10 [WARN] 3 of the 42 recordings fail, 31 warn; the set spans 26.8 LU

Status: **REPORTED (third-party files)**.

Failing: `fs347647_fennelliott_musket.mp3` (CLIP-HEAVY, OVER-FS, TRUE-PEAK, DC); `fs662875_alppdcjr12_musket-shots.mp3` (CLIP-HEAVY, OVER-FS, TRUE-PEAK); `fs125347_adeluc4_civil-war-fife-drum.mp3` (CLIP-SAMPLES, OVER-FS, TRUE-PEAK, ABRUPT-END). The two musket recordings are brick-walled (integrated loudness -7.7 and -2.6 LUFS, 143 and 3204 samples beyond full scale in the 128 kbps preview decode) and one carries a DC offset of 4.9 percent; most of the Commons bugle calls carry 2 to 5 s of trailing silence and about 0.2 to 0.8 s of leading silence; two reenactment WAVs are 8 kHz (4 kHz bandwidth). The Freesound files are the site's 128 kbps previews, not the lossless originals (ledger `BL-FS-ORIGINALS`). The loudest and quietest files differ by 26.8 LU. Nothing loads them today, so no visitor hears any of this; if the opt-in load is ever switched on, each needs a loudness normalisation and trimming, which the slicer does for onsets and peak only.

Not changed: the files are third-party and unmodified; 42 of 42 match the sha256 in their ledger row (0 differ).

### F11 [WARN] Immersive page: no limiter, and what it plays is mostly below the range of small speakers

Status: **REPORTED (deferred by an earlier decision)**.

Default slider (55): drone alone -38.7 dBFS peak and 100 percent of its energy below 100 Hz; `cannonBoom` -29.1 dBFS peak (the Tranche 0 note estimated about -26 dBFS), 90 percent of its energy below 100 Hz; `musketCrackle(6)` -19.2 dBFS peak, 99 percent above 900 Hz. Worst overlap the page can schedule (three cannons and three crackles inside four seconds) peaks at -18.0 dBFS at the default slider and -12.8 dBFS at slider 100, true peak -11.9 dBTP: no clipping in any case, so the missing limiter is not an overload risk at these settings. The balance is the finding: the crackle is about 9.9 dB louder in peak than the cannon, and a phone or laptop speaker barely reproduces what is under about 150 Hz, so the cannon and the drone are likely to be close to inaudible there.

Not changed: the Tranche 0 decision (O-T0-7) defers the limiter, ceiling, fade-in and content warning, and the page is part of the published baseline that must stay identical until the owner decides. The pause fix of that tranche (`audioCtx.suspend()`) cuts the signal without a fade: a click on pause is possible and only an ear can say whether it is audible.

### F12 [INFO] Map cannon button: a 60 to 20 Hz sawtooth sweep and a 0.15 s noise burst, straight to the output

Status: **REPORTED**.

Peak -4.7 dBFS, true peak -2.6 dBTP, 82 percent of the energy below 100 Hz; the 1.8 s sweep runs below the range of most speakers, so what is heard on small speakers is the 0.15 s noise burst. It fires every 4 s while any Union and Confederate units are within 40 px. No ceiling or limiter; peak is under full scale.

Not changed (published baseline).

### F13 [INFO] The synthesized shots have a small net positive area (a pressure step by design)

Status: **REPORTED**.

The musket, cannon and burst models include a low-frequency thump described as a pressure step (PDF S.1: "low-frequency thump"); each shot has a net area of about 0.1 to 0.2 percent of its peak times its length, and many overlapping shots add up to a mean offset of 0.5 to 0.6 percent of full scale on the output of the 150-gun and 1000-man scenes (WARN `DC`). It costs no audible headroom (-46 dBFS), but it is infrasonic energy a speaker spends excursion on. It follows from the documented synthesis recipe, so it is left as designed; a 15 Hz high-pass on the dry shots would remove it.


### F14 [INFO] The bugle returns no sound, by design

Status: **REPORTED (gap already registered)**.

`signal.bugle` has no transcribed notation (AUD-G02), so the bank returns null and the planner would stay silent; only the drum, and the recordings if loaded, make a signal. This is the visible gap the Law requires, not a defect.


### F15 [INFO] The staged Battle Theatre build is older than the source

Status: **REPORTED**.

`deliver/bt-staging/dist/app/src/audio3d` differs from `docs/battle-theatre/app/src/audio3d` in `catalog.mjs`, `dsp.mjs`, `index.mjs` and `provenance.mjs` (and has no `far.mjs`), so the staged zip neither has this session's fixes nor the later engine work. The next staged build picks both up.


## 5. Procedural audio: scenes through the shipped graph

### 5.1 Engine scenes through the shipped Web Audio graph (headless Chromium, OfflineAudioContext, 48 kHz stereo float)

| scene | s | peak dBFS (after) | peak dBFS (before the fixes) | true peak dBTP | LUFS | RMS dBFS | samples over 1.0 (after) | over 1.0 (before) | DC | status before | status after | flags after |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| probe-delay-50m-87F | 1.7 | -2.0 | -1.1 | -2.0 | -27.1 | -32.5 | 0 | 0 | 0.0013 | PASS | PASS |  |
| probe-delay-100m-87F | 1.9 | -3.4 | -3.3 | -3.4 | -31.5 | -37.4 | 0 | 0 | 0.0007 | PASS | PASS |  |
| probe-delay-500m-87F | 3.0 | -19.8 | -19.8 | -19.8 | -48.3 | -56.4 | 0 | 0 | 0.0001 | PASS | PASS |  |
| probe-delay-1000m-87F | 4.5 | -28.8 | -28.8 | -28.8 | -57.4 | -67.2 | 0 | 0 | 0.0000 | PASS | PASS |  |
| probe-delay-2000m-87F | 7.3 | -38.0 | -38.0 | -38.0 | -66.0 | -78.6 | 0 | 0 | 0.0000 | PASS | PASS |  |
| probe-delay-5000m-87F | 15.9 | -47.4 | -47.4 | -47.4 | n/a | -91.0 | 0 | 0 | 0.0000 | PASS | PASS |  |
| probe-delay-500m-50F | 3.1 | -18.5 | -18.5 | -18.5 | -47.1 | -55.2 | 0 | 0 | 0.0001 | PASS | PASS |  |
| probe-delay-500m-68F | 3.1 | -18.7 | -18.7 | -18.7 | -47.3 | -55.4 | 0 | 0 | 0.0001 | PASS | PASS |  |
| probe-delay-2000m-50F | 7.5 | -34.7 | -34.7 | -34.7 | -63.4 | -75.6 | 0 | 0 | 0.0000 | PASS | PASS |  |
| probe-delay-2000m-68F | 7.4 | -36.4 | -36.4 | -36.4 | -64.4 | -77.0 | 0 | 0 | 0.0000 | PASS | PASS |  |
| musket-single-100m | 6.3 | -3.9 | -3.8 | -3.8 | -26.5 | -37.4 | 0 | 0 | 0.0000 | PASS | PASS |  |
| musket-single-500m | 7.4 | -20.3 | -20.3 | -20.3 | -43.3 | -55.1 | 0 | 0 | 0.0000 | PASS | PASS |  |
| musket-single-2000m | 11.7 | -39.4 | -39.4 | -39.4 | -61.0 | -75.4 | 0 | 0 | 0.0000 | PASS | PASS |  |
| volley-300men-100m | 6.7 | -1.6 | 0.8 | -1.6 | -9.1 | -14.6 | 0 | 9 | 0.0049 | FAIL | PASS |  |
| volley-300men-500m | 7.8 | -3.7 | -3.6 | -3.7 | -19.1 | -23.9 | 0 | 0 | 0.0021 | PASS | PASS |  |
| volley-300men-2000m | 12.1 | -21.7 | -21.6 | -21.7 | -42.9 | -48.3 | 0 | 0 | 0.0002 | PASS | PASS |  |
| napoleon-single-500m | 7.4 | -1.7 | 0.3 | -1.7 | -17.1 | -23.7 | 0 | 4 | 0.0018 | FAIL | PASS |  |
| napoleon-single-2000m | 11.7 | -5.9 | -5.9 | -5.9 | -25.1 | -32.7 | 0 | 0 | 0.0000 | PASS | PASS |  |
| napoleon-single-5000m | 20.3 | -13.9 | -13.9 | -13.9 | -31.5 | -42.3 | 0 | 0 | 0.0000 | PASS | PASS |  |
| parrott20-single-1000m | 8.9 | -2.1 | -1.3 | -2.1 | -18.1 | -24.3 | 0 | 0 | 0.0002 | PASS | PASS |  |
| battery-12guns-1000m | 9.5 | -2.0 | -0.8 | -2.0 | -16.4 | -22.2 | 0 | 0 | 0.0005 | WARN | PASS |  |
| cannonade-150guns-1500m | 35.3 | -2.4 | -1.9 | -2.4 | -15.0 | -16.2 | 0 | 0 | 0.0062 | WARN | WARN | DC |
| near-musket-10m | 6.0 | -1.6 | 1.0 | -1.6 | -13.8 | -22.5 | 0 | 11 | 0.0014 | FAIL | PASS |  |
| near-musket-30m | 6.1 | -1.9 | -0.5 | -1.9 | -17.6 | -27.1 | 0 | 0 | 0.0000 | WARN | PASS |  |
| near-napoleon-30m | 6.1 | -1.5 | 2.9 | -1.5 | -13.1 | -15.3 | 0 | 481 | 0.0042 | FAIL | PASS |  |
| near-battery-12guns-30m | 6.4 | -1.5 | 4.6 | -1.4 | -11.4 | -14.0 | 0 | 1211 | 0.0046 | FAIL | PASS |  |
| near-volley-1000men-30m | 6.6 | -1.5 | 3.7 | -1.3 | -11.8 | -16.8 | 0 | 152 | 0.0061 | FAIL | WARN | DC |
| ambience-day | 32.0 | -71.5 | -72.0 | -71.5 | n/a | -90.3 | 0 | 0 | 0.0000 | PASS | PASS |  |
| ambience-day-windy | 32.0 | -57.6 | -58.1 | -57.6 | n/a | -73.4 | 0 | 0 | 0.0000 | PASS | PASS |  |
| ambience-dawn | 32.0 | -65.6 | -65.7 | -65.5 | n/a | -84.3 | 0 | 0 | 0.0000 | PASS | PASS |  |
| ambience-night | 32.0 | -68.6 | -68.6 | -68.5 | n/a | -82.9 | 0 | 0 | 0.0000 | PASS | PASS |  |
| ambience-rain | 32.0 | -58.3 | -58.8 | -58.2 | -67.6 | -72.7 | 0 | 0 | 0.0000 | PASS | PASS |  |
| thunder-3000m | 17.0 | -40.8 | -40.8 | -40.8 | -58.0 | -63.4 | 0 | 0 | 0.0000 | PASS | PASS |  |
| signal-drum-300m | 7.9 | -53.0 | -53.0 | -53.0 | -67.4 | -75.5 | 0 | 0 | 0.0000 | PASS | PASS |  |
| crowd-cheer-500-men-400m | 8.1 | -24.7 | -24.7 | -24.7 | -38.7 | -48.6 | 0 | 0 | 0.0000 | PASS | PASS |  |
| horse-whinny-100m | 5.3 | -51.8 | -51.8 | -51.8 | -62.7 | -71.8 | 0 | 0 | 0.0000 | PASS | PASS |  |

Beds (`ambience-*`, `thunder-*`) are analysed from 8 s on, past the 1 s fade-in of the bed gain; LUFS is blank for them because they sit under the -70 LUFS gate. "Before the fixes" is the same audit run on the source at the audited commit with this session's changes removed. Scenes are measured at the engine output, that is at host master 1.0; the host mixer's default master of 0.8 (squared taper 0.64) lowers everything by 3.9 dB after this point.

### 5.2 Sound delay = distance / speed of sound (a 2 ms pulse replaces the shot, so the arrival is measurable)

| probe | distance m | deg F | c(T) m/s | distance / c s | measured arrival s | offset ms | verdict |
|---|---|---|---|---|---|---|---|
| probe-delay-50m-87F | 50 | 87 | 349.34 | 0.1431 | 0.1501 | 7.02 | ok |
| probe-delay-100m-87F | 100 | 87 | 349.34 | 0.2863 | 0.2933 | 7.02 | ok |
| probe-delay-500m-87F | 500 | 87 | 349.34 | 1.4313 | 1.4383 | 7.06 | ok |
| probe-delay-1000m-87F | 1000 | 87 | 349.34 | 2.8625 | 2.8697 | 7.12 | ok |
| probe-delay-2000m-87F | 2000 | 87 | 349.34 | 5.7251 | 5.7323 | 7.17 | ok |
| probe-delay-5000m-87F | 5000 | 87 | 349.34 | 14.3127 | 14.3205 | 7.72 | ok |
| probe-delay-500m-50F | 500 | 50 | 337.31 | 1.4823 | 1.4894 | 7.10 | ok |
| probe-delay-500m-68F | 500 | 68 | 343.21 | 1.4568 | 1.4639 | 7.08 | ok |
| probe-delay-2000m-50F | 2000 | 50 | 337.31 | 5.9293 | 5.9365 | 7.26 | ok |
| probe-delay-2000m-68F | 2000 | 68 | 343.21 | 5.8273 | 5.8344 | 7.18 | ok |

| fit | points | c from the slope m/s | c of the model m/s | slope error | constant latency (intercept) ms | verdict |
|---|---|---|---|---|---|---|
| 50F | 2 | 337.30 | 337.31 | 0.0035 % | 7.05 | ok |
| 68F | 2 | 343.21 | 343.21 | 0.0023 % | 7.05 | ok |
| 87F | 6 | 349.32 | 349.34 | 0.0049 % | 6.98 | ok |

Synthesized shots, onset of the rendered sound against distance / c plus the shot's own attack offset (its first 5 percent of peak against its marked main moment):

| scene | distance m | distance / c s | own attack offset s | measured onset s | error ms (after the attack offset and the constant latency) | verdict |
|---|---|---|---|---|---|---|
| musket-single-100m | 100 | 0.2863 | -0.0062 | 0.2861 | -1.1 | ok |
| musket-single-500m | 500 | 1.4313 | -0.0074 | 1.4301 | -0.9 | ok |
| musket-single-2000m | 2000 | 5.7251 | -0.0074 | 5.7315 | 6.7 | ok |
| napoleon-single-500m | 500 | 1.4313 | 0.0001 | 1.4376 | -0.9 | ok |
| napoleon-single-2000m | 2000 | 5.7251 | 0.0001 | 5.7330 | 0.7 | ok |
| napoleon-single-5000m | 5000 | 14.3127 | 0.0001 | 14.3211 | 1.2 | ok |
| parrott20-single-1000m | 1000 | 2.8625 | 0.0001 | 2.8693 | -0.5 | ok |
| near-musket-10m | 10 | 0.0286 | -0.0046 | 0.0301 | -1.1 | ok |
| near-musket-30m | 30 | 0.0859 | -0.0032 | 0.0888 | -1.0 | ok |
| near-napoleon-30m | 30 | 0.0859 | 0.0001 | 0.0920 | -1.1 | ok |
| signal-drum-300m | 300 | 0.8588 | 0.0001 | 0.8649 | -1.0 | ok |
| crowd-cheer-500-men-400m | 400 | 1.1450 | 0.0207 | 1.1833 | 10.5 | ok |
| horse-whinny-100m | 100 | 0.2863 | 0.0112 | 0.3131 | 8.5 | ok |

### 5.3 Level fall-off with distance

| series | distances m | peak dBFS | active RMS dBFS | measured peak drop between steps dB | planner drop (SPL) dB | spherical spreading alone dB | monotonic |
|---|---|---|---|---|---|---|---|
| musket-single | 100, 500, 2000 | -3.9, -20.3, -39.4 | -33.2, -50.2, -68.7 | 16.4, 19.2 | 17.6, 18.5 | 14.0, 12.0 | yes |
| napoleon-single | 500, 2000, 5000 | -1.7, -5.9, -13.9 | -21.9, -27.7, -35.1 | 4.2, 8.0 | 12.5, 8.2 | 12.0, 8.0 | yes |
| volley-300men | 100, 500, 2000 | -1.6, -3.7, -21.7 | -16.6, -26.7, -50.5 | 2.1, 18.0 | n/a, n/a | 14.0, 12.0 | yes |

The planner's SPL is the physics (spreading, air absorption, ground effect); the measured peak is what leaves the engine after the limiter and the ceiling. Where the two drops differ, the output chain is compressing the loud scenes (finding F6).

### 5.4 Ambience beds, day and night (steady state, 8 s on)

| scene | beds on (level the engine sets) | ambient floor dB SPL | RMS dBFS | peak dBFS | RMS above the 16-bit quantisation noise (-96.3 dBFS) dB | seam click ratio at each loop join (limit 1.0) |
|---|---|---|---|---|---|---|
| ambience-day | birds 40 dB SPL | 35 | -90.3 | -71.5 | 6.0 | birds: 0.02, 0.01 |
| ambience-day-windy | birds 40 dB SPL, wind 51 dB SPL | 41 | -73.4 | -57.6 | 22.9 | birds: 0.02, 0.02; wind: 0.09, 0.01, 0.02 |
| ambience-dawn | insects 22 dB SPL, birds 46 dB SPL | 30 | -84.3 | -65.6 | 12.0 | insects: 0.10, 0.01, 0.02; birds: 0.02, 0.01 |
| ambience-night | insects 44 dB SPL | 30 | -82.9 | -68.6 | 13.4 | insects: 0.42, 0.36, 0.58 |
| ambience-rain | birds 40 dB SPL, rain 54 dB SPL | 42 | -72.7 | -58.3 | 23.6 | birds: 0.18, 0.27; rain: 0.39, 0.51, 0.37 |
| thunder-3000m | none | 42 | -63.4 | -40.8 | 32.9 | n/a |

### 5.5 HRTF panner in an offline render: not reproducible

| distance m | peak (linear) with the equal-power panner (stable) | peak (linear) over six renders with HRTF voices |
|---|---|---|
| 50 | 0.78987 | 0.03408, 0, 0.03408, 0, 0.03408, 0 |
| 100 | 0.67816 | 0.71869, 0, 0.71869, 0.71869, 0.71869, 0.72134 |
| 500 | 0.10268 | 0, 0.00139, 0, 0, 0.00139, 0 |

Same scene, same plan, same code; Chromium's offline HRTF path returns silence, a few percent, or full level from one render to the next. Every scene above is therefore rendered with the equal-power panner (`hrtfVoices: 0`); the HRTF voices (the near, loud tier of the live product) cannot be measured this way. See finding F9.

## 6. Recordings: every file

### 6.1 Recordings: format, loudness, clipping

| # | file | ledger id | codec | Hz | ch | s | LUFS (I) | LRA | true peak dBTP | sample peak dBFS | samples >= 0.999 / flat runs / over 1.0 | status | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | fs125346_adeluc4_civil-war-battle-noise.mp3 | FS-125346 | mp3 | 48000 | 2 | 10.08 | -27.8 | 6.0 | 0.5 | 0.4 | 8 / 0 / 7 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK, ABRUPT-END |
| 2 | fs162628_richardemoore_CW_Battle_Nearby.mp3 | FS-162628 | mp3 | 44100 | 2 | 273.58 | -23.6 | 12.5 | 1.2 | 1.1 | 300 / 0 / 286 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK |
| 3 | fs442293_electra_civil-war-gunfire-distant.~ | FS-442293 | mp3 | 48000 | 2 | 89.74 | -29.4 | 19.0 | -5.0 | -5.1 | 0 / 0 / 0 | PASS |  |
| 4 | wc_Civil_War_reenactment_battle4_audio_8k.w~ | WC-BATTLE4 | pcm_s16le | 8000 | 1 | 26.60 | -14.7 | 2.3 | 2.2 | 0.0 | 15 / 0 / 0 | WARN | CLIP-SAMPLES, TRUE-PEAK |
| 5 | wc_Civil_War_reenactment_battle_clip3_audio~ | WC-BATTLE-CLIP3 | pcm_s16le | 8000 | 1 | 21.66 | -14.5 | 2.2 | 2.6 | 0.0 | 30 / 0 / 0 | WARN | CLIP-SAMPLES, TRUE-PEAK |
| 6 | fs125348_adeluc4_civil-war-cannon.mp3 | FS-125348 | mp3 | 48000 | 2 | 2.54 | -19.2 | 0.0 | 0.3 | 0.3 | 12 / 0 / 11 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK |
| 7 | fs182822_qubodup_artillery-shots-blackpowde~ | FS-182822 | mp3 | 48000 | 1 | 41.28 | -16.3 | 8.9 | 0.6 | 0.2 | 2 / 0 / 1 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK |
| 8 | fs187767_qubodup_cannon-shot-usgov.mp3 | FS-187767 | mp3 | 48000 | 2 | 12.38 | -13.3 | 21.4 | 1.0 | 0.6 | 160 / 0 / 156 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK |
| 9 | fs18229_dobroide_horse-neigh.mp3 | FS-18229 | mp3 | 44100 | 1 | 10.63 | -24.6 | 23.0 | -10.9 | -10.9 | 0 / 0 / 0 | PASS |  |
| 10 | fs361482_FunWithSound_two-swords-clash.mp3 | FS-361482 | mp3 | 44100 | 2 | 10.08 | -9.9 | 23.0 | 2.4 | 1.0 | 62 / 0 / 60 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK |
| 11 | fs486026_craigsmith_cannon-shot-and-shell-w~ | FS-486026 | mp3 | 48000 | 1 | 8.45 | -27.5 | 5.4 | -13.1 | -13.1 | 0 / 0 / 0 | PASS |  |
| 12 | fs234869_mlsulli_musket-shot.mp3 | FS-234869 | mp3 | 48000 | 1 | 2.42 | -16.8 | 0.0 | 0.3 | 0.2 | 6 / 0 / 6 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK |
| 13 | fs347647_fennelliott_musket.mp3 | FS-347647 | mp3 | 44100 | 2 | 2.09 | -7.7 | 0.0 | 2.3 | 1.4 | 146 / 0 / 143 | FAIL | CLIP-HEAVY, OVER-FS, TRUE-PEAK, DC |
| 14 | fs538795_bruno.auzet_old-musket-bangs.mp3 | FS-538795 | mp3 | 48000 | 2 | 3.60 | -19.4 | 21.8 | -3.1 | -3.1 | 0 / 0 / 0 | PASS |  |
| 15 | fs662875_alppdcjr12_musket-shots.mp3 | FS-662875 | mp3 | 44100 | 2 | 8.91 | -2.6 | 25.7 | 2.3 | 1.4 | 3334 / 0 / 3204 | FAIL | CLIP-HEAVY, OVER-FS, TRUE-PEAK |
| 16 | fs675623_craigsmith_musket-volley.mp3 | FS-675623 | mp3 | 48000 | 1 | 10.15 | -17.3 | 2.5 | -5.8 | -5.8 | 0 / 0 / 0 | PASS |  |
| 17 | wc_3_Volley_Salute_US_Army_Funeral.ogg | WC-VOLLEY-SALUTE | vorbis | 22050 | 1 | 30.64 | -18.9 | 21.2 | 0.5 | 0.1 | 3 / 0 / 3 | WARN | CLIP-SAMPLES, OVER-FS, TRUE-PEAK |
| 18 | fs125347_adeluc4_civil-war-fife-drum.mp3 | FS-125347 | mp3 | 48000 | 2 | 26.47 | -17.8 | 5.9 | 0.0 | 0.0 | 2 / 0 / 2 | FAIL | CLIP-SAMPLES, OVER-FS, TRUE-PEAK, ABRUPT-END |
| 19 | fs438633_craigsmith_bugle-cavalry-charge.mp3 | FS-438633 | mp3 | 48000 | 1 | 18.26 | -27.3 | 6.8 | -13.0 | -13.0 | 0 / 0 / 0 | PASS |  |
| 20 | ia_TapsBugleCall_taps.ogg | IA-TAPS | vorbis | 44100 | 2 | 60.92 | -16.1 | 10.2 | -6.0 | -6.0 | 0 / 0 / 0 | WARN | LEAD-SILENCE |
| 21 | wc_Assembly_bugle_call.ogg | WC-ASSEMBLY-USMB | vorbis | 44100 | 2 | 7.90 | -12.3 | 1.7 | -0.2 | -0.3 | 0 / 0 / 0 | WARN | TRUE-PEAK |
| 22 | wc_Recall_bugle_call.ogg | WC-RECALL-USMB | vorbis | 44100 | 2 | 8.21 | -12.6 | 1.4 | -2.0 | -2.0 | 0 / 0 / 0 | PASS |  |
| 23 | wc_01_Salute_Cannon_Reveille.ogg | WC-SALUTE-CANNON | vorbis | 44100 | 2 | 30.25 | -22.0 | 4.8 | -1.7 | -1.7 | 0 / 0 / 0 | WARN | TRAIL-SILENCE |
| 24 | wc_Assembly.mp3 | WC-ASSEMBLY | mp3 | 44100 | 2 | 12.00 | -15.4 | 9.7 | -4.9 | -4.9 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 25 | wc_Attention.mp3 | WC-ATTENTION | mp3 | 22050 | 2 | 9.89 | -14.7 | 9.8 | -5.1 | -5.2 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 26 | wc_ChurchCall.mp3 | WC-CHURCHCALL | mp3 | 44100 | 2 | 38.97 | -12.0 | 5.6 | -2.3 | -2.4 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 27 | wc_Double_Time.ogg | WC-DOUBLETIME | vorbis | 44100 | 2 | 3.92 | -13.1 | 1.0 | -0.6 | -0.7 | 0 / 0 / 0 | WARN | TRUE-PEAK |
| 28 | wc_DrillCall.mp3 | WC-DRILLCALL | mp3 | 44100 | 2 | 10.46 | -16.8 | 10.1 | -5.2 | -5.2 | 0 / 0 / 0 | WARN | TRAIL-SILENCE |
| 29 | wc_FatigueCall.mp3 | WC-FATIGUECALL | mp3 | 44100 | 2 | 13.68 | -11.2 | 4.1 | -1.9 | -1.9 | 0 / 0 / 0 | PASS |  |
| 30 | wc_Fire_Call.ogg | WC-FIRECALL | vorbis | 44100 | 2 | 17.63 | -11.7 | 4.0 | -0.1 | -0.2 | 0 / 0 / 0 | WARN | TRUE-PEAK |
| 31 | wc_FirstCall.mp3 | WC-FIRSTCALL | mp3 | 44100 | 2 | 9.23 | -19.4 | 7.1 | -5.4 | -5.5 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 32 | wc_MessCall.mp3 | WC-MESSCALL | mp3 | 44100 | 2 | 13.52 | -16.9 | 9.3 | -5.0 | -5.0 | 0 / 0 / 0 | WARN | TRAIL-SILENCE |
| 33 | wc_OfficersCall.mp3 | WC-OFFICERSCALL | mp3 | 44100 | 2 | 8.58 | -17.8 | 9.7 | -6.0 | -6.0 | 0 / 0 / 0 | WARN | TRAIL-SILENCE |
| 34 | wc_Recall.mp3 | WC-RECALL | mp3 | 44100 | 2 | 10.30 | -16.5 | 5.1 | -5.7 | -5.7 | 0 / 0 / 0 | WARN | TRAIL-SILENCE |
| 35 | wc_Retreat.mp3 | WC-RETREAT | mp3 | 44100 | 2 | 29.63 | -16.0 | 2.3 | -4.0 | -4.2 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 36 | wc_Reveille.mp3 | WC-REVEILLE | mp3 | 44100 | 2 | 25.77 | -18.7 | 2.2 | -4.7 | -4.8 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 37 | wc_SchoolCall.mp3 | WC-SCHOOLCALL | mp3 | 44100 | 2 | 18.43 | -11.2 | 3.8 | -3.1 | -3.1 | 0 / 0 / 0 | WARN | TRAIL-SILENCE |
| 38 | wc_SickCall.ogg | WC-SICKCALL | vorbis | 44100 | 2 | 13.11 | -17.3 | 7.3 | -6.9 | -7.0 | 0 / 0 / 0 | WARN | TRAIL-SILENCE |
| 39 | wc_Taps.mp3 | WC-TAPS | mp3 | 44100 | 2 | 60.95 | -16.1 | 10.2 | -6.0 | -6.0 | 0 / 0 / 0 | WARN | LEAD-SILENCE |
| 40 | wc_Tattoo.mp3 | WC-TATTOO | mp3 | 44100 | 2 | 59.99 | -16.4 | 2.2 | -5.7 | -5.8 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 41 | wc_ToTheColor.mp3 | WC-TOCOLOR | mp3 | 44100 | 2 | 42.38 | -17.3 | 2.6 | -5.8 | -5.9 | 0 / 0 / 0 | WARN | LEAD-SILENCE, TRAIL-SILENCE |
| 42 | wc_To_Arms.ogg | WC-TOARMS | vorbis | 44100 | 2 | 20.52 | -10.1 | 3.9 | -0.6 | -0.7 | 0 / 0 / 0 | WARN | TRUE-PEAK |

LUFS is blank where the file is under 400 ms or under the -70 LUFS gate. Flat runs are 3 or more identical full-scale samples (true digital clipping); lossy decoders turn a clipped master into overshoot, which the third count shows.

### 6.2 Recordings: silence, DC, spectrum, provenance

| # | file | lead s | trail s | DC (abs) | active RMS dBFS | crest dB | % energy <250 / 250-1k / 1-4k / 4-10k / >10k Hz | centroid Hz | last sample re peak dB | licence | shippable | sha256 vs ledger |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | fs125346_adeluc4_civil-war-ba~ | 0.00 | 0.00 | 0.0001 | -29.9 | 28.3 | 25 / 56 / 16 / 3 / 0 | 375 | -33.9 | CC0 1.0 | yes | sha ok |
| 2 | fs162628_richardemoore_CW_Bat~ | 0.00 | 0.00 | 0.0006 | -22.3 | 28.8 | 71 / 14 / 10 / 5 / 0 | 103 | -82.7 | CC BY 4.0 | yes | sha ok |
| 3 | fs442293_electra_civil-war-gu~ | 0.00 | 0.00 | 0.0003 | -30.9 | 30.3 | 71 / 13 / 15 / 2 / 0 | 57 | -80.7 | CC0 1.0 | yes | sha ok |
| 4 | wc_Civil_War_reenactment_batt~ | 0.00 | 0.97 | 0.0037 | -15.5 | 15.6 | 2 / 44 / 54 / 0 / 0 | 1236 | -60.5 | CC BY-SA 3.0 | no | sha ok |
| 5 | wc_Civil_War_reenactment_batt~ | 0.00 | 0.96 | 0.0038 | -15.5 | 15.7 | 1 / 42 / 57 / 0 / 0 | 1074 | -inf | CC BY-SA 3.0 | no | sha ok |
| 6 | fs125348_adeluc4_civil-war-ca~ | 0.00 | 0.00 | 0.0018 | -16.6 | 18.7 | 77 / 11 / 9 / 2 / 0 | 99 | -71.9 | CC0 1.0 | yes | sha ok |
| 7 | fs182822_qubodup_artillery-sh~ | 0.13 | 0.56 | 0.0000 | -16.3 | 19.2 | 25 / 46 / 22 / 6 / 1 | 989 | -91.0 | CC0 1.0 | yes | sha ok |
| 8 | fs187767_qubodup_cannon-shot-~ | 0.02 | 1.10 | 0.0001 | -16.1 | 20.8 | 35 / 46 / 16 / 2 / 0 | 583 | -93.2 | CC0 1.0 | yes | sha ok |
| 9 | fs18229_dobroide_horse-neigh.~ | 0.00 | 0.00 | 0.0000 | -30.2 | 19.9 | 13 / 5 / 78 / 4 / 0 | 932 | -49.6 | CC BY 4.0 | yes | sha ok |
| 10 | fs361482_FunWithSound_two-swo~ | 0.01 | 0.00 | 0.0000 | -17.3 | 25.9 | 0 / 0 / 21 / 74 / 5 | 3508 | -58.0 | CC0 1.0 | yes | sha ok |
| 11 | fs486026_craigsmith_cannon-sh~ | 0.00 | 0.00 | 0.0000 | -29.4 | 16.7 | 15 / 4 / 79 / 1 / 0 | 209 | -64.5 | CC0 1.0 | yes | sha ok |
| 12 | fs234869_mlsulli_musket-shot.~ | 0.17 | 0.11 | 0.0001 | -13.8 | 23.7 | 31 / 25 / 35 / 8 / 1 | 1160 | -89.2 | CC0 1.0 | yes | sha ok |
| 13 | fs347647_fennelliott_musket.m~ | 0.00 | 0.00 | 0.0488 | -10.9 | 12.5 | 58 / 26 / 12 / 2 / 1 | 210 | -43.3 | CC0 1.0 | yes | sha ok |
| 14 | fs538795_bruno.auzet_old-musk~ | 0.17 | 1.04 | 0.0007 | -25.2 | 29.7 | 25 / 21 / 25 / 19 / 9 | 2492 | -93.3 | CC0 1.0 | yes | sha ok |
| 15 | fs662875_alppdcjr12_musket-sh~ | 0.00 | 0.00 | 0.0002 | -6.7 | 14.9 | 19 / 41 / 26 / 11 / 3 | 1469 | -55.8 | CC0 1.0 | yes | sha ok |
| 16 | fs675623_craigsmith_musket-vo~ | 0.00 | 0.05 | 0.0000 | -17.7 | 12.0 | 11 / 54 / 34 / 1 / 0 | 896 | -149.9 | CC0 1.0 | yes | sha ok |
| 17 | wc_3_Volley_Salute_US_Army_Fu~ | 0.00 | 0.00 | 0.0000 | -18.7 | 23.4 | 3 / 65 / 25 / 7 / 0 | 700 | -43.5 | Public domain (US federal government work) | yes | sha ok |
| 18 | fs125347_adeluc4_civil-war-fi~ | 0.00 | 0.00 | 0.0000 | -20.1 | 20.0 | 71 / 22 / 7 / 1 / 0 | 580 | -17.4 | CC0 1.0 | yes | sha ok |
| 19 | fs438633_craigsmith_bugle-cav~ | 0.00 | 0.00 | 0.0000 | -28.2 | 16.5 | 1 / 49 / 47 / 2 / 0 | 536 | -57.7 | CC0 1.0 | yes | sha ok |
| 20 | ia_TapsBugleCall_taps.ogg | 0.87 | 1.67 | 0.0000 | -20.0 | 14.3 | 0 / 31 / 69 / 0 / 0 | 1144 | -inf | Public domain (Internet Archive licence URL: creativecommons.org/licenses/publicdomain) | yes | sha ok |
| 21 | wc_Assembly_bugle_call.ogg | 0.09 | 0.38 | 0.0000 | -16.9 | 17.3 | 0 / 11 / 87 / 2 / 0 | 1503 | -81.4 | Public domain (US federal government work) | yes | sha ok |
| 22 | wc_Recall_bugle_call.ogg | 0.08 | 0.00 | 0.0000 | -17.2 | 15.5 | 0 / 8 / 91 / 1 / 0 | 1604 | -65.8 | Public domain (US federal government work) | yes | sha ok |
| 23 | wc_01_Salute_Cannon_Reveille.~ | 0.34 | 3.08 | 0.0000 | -25.8 | 24.4 | 19 / 36 / 45 / 0 / 0 | 214 | -inf | Public domain | yes | sha ok |
| 24 | wc_Assembly.mp3 | 0.53 | 2.17 | 0.0010 | -19.1 | 15.8 | 0 / 24 / 76 / 0 / 0 | 1023 | -inf | Public domain | yes | sha ok |
| 25 | wc_Attention.mp3 | 0.58 | 4.96 | 0.0000 | -19.9 | 19.1 | 0 / 3 / 92 / 6 / 0 | 1939 | -inf | Public domain | yes | sha ok |
| 26 | wc_ChurchCall.mp3 | 0.57 | 2.57 | 0.0000 | -16.0 | 14.1 | 0 / 47 / 53 / 0 / 0 | 998 | -inf | Public domain | yes | sha ok |
| 27 | wc_Double_Time.ogg | 0.08 | 0.00 | 0.0000 | -18.1 | 17.9 | 0 / 9 / 89 / 2 / 0 | 1776 | -52.1 | Public domain | yes | sha ok |
| 28 | wc_DrillCall.mp3 | 0.20 | 2.11 | 0.0007 | -20.5 | 16.8 | 0 / 22 / 78 / 0 / 0 | 1148 | -inf | Public domain | yes | sha ok |
| 29 | wc_FatigueCall.mp3 | 0.37 | 1.53 | 0.0000 | -15.9 | 14.6 | 0 / 20 / 79 / 1 / 0 | 1405 | -inf | Public domain | yes | sha ok |
| 30 | wc_Fire_Call.ogg | 0.08 | 0.00 | 0.0000 | -16.3 | 16.4 | 0 / 7 / 91 / 2 / 0 | 1664 | -52.0 | Public domain | yes | sha ok |
| 31 | wc_FirstCall.mp3 | 0.53 | 2.07 | 0.0003 | -23.0 | 19.4 | 0 / 26 / 73 / 0 / 0 | 1174 | -inf | Public domain | yes | sha ok |
| 32 | wc_MessCall.mp3 | 0.20 | 2.16 | 0.0006 | -20.4 | 16.8 | 0 / 18 / 82 / 0 / 0 | 1098 | -inf | Public domain | yes | sha ok |
| 33 | wc_OfficersCall.mp3 | 0.20 | 2.08 | 0.0006 | -21.5 | 17.5 | 0 / 24 / 76 / 0 / 0 | 1198 | -inf | Public domain | yes | sha ok |
| 34 | wc_Recall.mp3 | 0.20 | 2.09 | 0.0008 | -20.3 | 16.2 | 0 / 27 / 73 / 0 / 0 | 1156 | -inf | Public domain | yes | sha ok |
| 35 | wc_Retreat.mp3 | 0.80 | 3.29 | 0.0000 | -20.1 | 16.8 | 0 / 20 / 77 / 3 / 0 | 1361 | -inf | Public domain | yes | sha ok |
| 36 | wc_Reveille.mp3 | 0.78 | 3.07 | 0.0000 | -23.1 | 19.3 | 0 / 14 / 82 / 4 / 0 | 1476 | -inf | Public domain | yes | sha ok |
| 37 | wc_SchoolCall.mp3 | 0.39 | 2.09 | 0.0000 | -15.5 | 13.0 | 0 / 27 / 73 / 0 / 0 | 1110 | -inf | Public domain | yes | sha ok |
| 38 | wc_SickCall.ogg | 0.20 | 2.10 | 0.0006 | -21.1 | 15.3 | 0 / 23 / 77 / 0 / 0 | 1347 | -inf | Public domain | yes | sha ok |
| 39 | wc_Taps.mp3 | 0.89 | 1.68 | 0.0000 | -20.0 | 14.3 | 0 / 31 / 69 / 0 / 0 | 1132 | -inf | Public domain | yes | sha ok |
| 40 | wc_Tattoo.mp3 | 0.74 | 3.22 | 0.0000 | -20.5 | 15.3 | 0 / 18 / 81 / 1 / 0 | 1219 | -inf | Public domain | yes | sha ok |
| 41 | wc_ToTheColor.mp3 | 0.68 | 2.88 | 0.0000 | -21.4 | 16.1 | 0 / 18 / 80 / 2 / 0 | 1275 | -inf | Public domain | yes | sha ok |
| 42 | wc_To_Arms.ogg | 0.08 | 0.00 | 0.0000 | -14.7 | 14.1 | 0 / 8 / 90 / 1 / 0 | 1601 | -58.0 | Public domain | yes | sha ok |

### 6.3 Recordings: loudness spread (integrated LUFS) by folder

| group | n | min | max | range LU | median | stdev |
|---|---|---|---|---|---|---|
| battle-bed | 5 | -29.4 | -14.5 | 14.9 | -23.6 | 6.3 |
| cannon | 4 | -22.0 | -13.3 | 8.7 | -17.8 | 3.2 |
| misc | 3 | -27.5 | -9.9 | 17.6 | -24.6 | 7.7 |
| rifle-musket | 6 | -19.4 | -2.6 | 16.8 | -17.1 | 6.3 |
| signals | 24 | -27.3 | -10.1 | 17.2 | -16.1 | 3.6 |
| ALL 42 | 42 | -29.4 | -2.6 | 26.8 | -16.4 | 5.4 |

The spread is the set as it stands. Nothing normalises these files to a common loudness (the slicer in `loader.mjs` normalises each slice to peak 1.0, which is not loudness).

## 7. Procedural bank: every sound id

### 7.1 Procedural bank: every sound id, all variants, dry (before the plan gain, filters and output chain)

| sound id | variants | loop | longest s | peak dBFS | active RMS dBFS (min to max over variants) | variant spread dB | max lead s | max trail s | max DC | % energy <250 / 250-1k / 1-4k / 4-10k / >10k | centroid Hz (variant 0) | status | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arms.rifle_musket | 6 |  | 1.11 | 0.0 | -25.5 to -20.2 | 5.3 | 0.00 | 0.03 | 0.0015 | 22 / 38 / 34 / 5 / 1 | 685 | PASS |  |
| arms.smoothbore_musket | 6 |  | 1.31 | 0.0 | -23.3 to -20.1 | 3.2 | 0.00 | 0.02 | 0.0020 | 29 / 30 / 35 / 5 / 1 | 666 | PASS |  |
| arms.carbine | 6 |  | 0.81 | 0.0 | -23.0 to -19.7 | 3.3 | 0.00 | 0.03 | 0.0011 | 11 / 38 / 43 / 6 / 1 | 938 | PASS |  |
| arms.breechloader | 6 |  | 0.85 | 0.0 | -23.1 to -20.4 | 2.6 | 0.00 | 0.03 | 0.0007 | 16 / 37 / 39 / 7 / 1 | 834 | PASS |  |
| arms.repeater | 6 |  | 0.70 | 0.0 | -22.4 to -20.8 | 1.6 | 0.00 | 0.05 | 0.0008 | 17 / 39 / 39 / 4 / 1 | 905 | PASS |  |
| arms.revolver | 6 |  | 0.50 | 0.0 | -23.9 to -20.1 | 3.9 | 0.00 | 0.02 | 0.0009 | 10 / 32 / 49 / 7 / 2 | 1258 | PASS |  |
| gun.napoleon_12pdr | 4 |  | 3.40 | 0.0 | -20.1 to -18.4 | 1.7 | 0.00 | 0.06 | 0.0006 | 78 / 12 / 8 / 2 / 0 | 225 | PASS |  |
| gun.rifle_3in | 4 |  | 3.00 | 0.0 | -19.8 to -19.0 | 0.8 | 0.00 | 0.06 | 0.0004 | 79 / 10 / 9 / 2 / 0 | 178 | PASS |  |
| gun.parrott_10pdr | 4 |  | 3.00 | 0.0 | -19.7 to -19.1 | 0.7 | 0.00 | 0.08 | 0.0005 | 75 / 13 / 10 / 2 / 1 | 225 | PASS |  |
| gun.parrott_20pdr | 4 |  | 3.60 | 0.0 | -20.6 to -18.9 | 1.7 | 0.00 | 0.05 | 0.0003 | 74 / 14 / 10 / 2 / 0 | 257 | PASS |  |
| gun.howitzer_12pdr | 4 |  | 3.00 | 0.0 | -19.0 to -18.3 | 0.7 | 0.00 | 0.05 | 0.0008 | 83 / 9 / 6 / 1 / 0 | 151 | PASS |  |
| gun.howitzer_24pdr | 4 |  | 3.60 | 0.0 | -17.3 to -16.6 | 0.7 | 0.00 | 0.05 | 0.0003 | 80 / 11 / 7 / 1 / 0 | 165 | PASS |  |
| flight.smoothbore | 2 | loop | 1.70 | 0.0 | -14.3 to -13.4 | 0.9 | 0.00 | 0.00 | 0.0000 | 0 / 8 / 66 / 16 / 10 | 3864 | PASS |  |
| flight.rifled | 2 | loop | 1.70 | 0.0 | -11.7 to -11.1 | 0.6 | 0.00 | 0.00 | 0.0000 | 0 / 66 / 29 / 3 / 2 | 1304 | PASS |  |
| burst.common_shell | 3 |  | 1.80 | 0.0 | -13.5 to -12.6 | 0.8 | 0.00 | 0.65 | 0.0008 | 98 / 0 / 1 / 0 / 0 | 234 | PASS |  |
| burst.spherical_case | 3 |  | 2.00 | 0.0 | -18.3 to -18.1 | 0.2 | 0.00 | 0.06 | 0.0014 | 19 / 28 / 44 / 8 / 1 | 1143 | PASS |  |
| burst.canister | 3 |  | 0.90 | 0.0 | -18.3 to -17.1 | 1.2 | 0.00 | 0.41 | 0.0011 | 1 / 2 / 49 / 44 / 3 | 3790 | PASS |  |
| burst.caisson | 2 |  | 3.20 | 0.0 | -13.4 to -13.0 | 0.3 | 0.00 | 0.54 | 0.0006 | 95 / 2 / 1 / 1 / 2 | 904 | PASS |  |
| impact.earth | 4 |  | 0.90 | 0.0 | -12.7 to -11.7 | 1.1 | 0.00 | 0.14 | 0.0024 | 88 / 1 / 1 / 3 / 7 | 3991 | PASS |  |
| impact.wood | 4 |  | 0.90 | 0.0 | -17.6 to -15.1 | 2.5 | 0.00 | 0.65 | 0.0001 | 0 / 17 / 83 / 0 / 0 | 1279 | PASS |  |
| impact.stone | 4 |  | 0.90 | 0.0 | -19.8 to -18.6 | 1.2 | 0.00 | 0.38 | 0.0000 | 0 / 0 / 99 / 1 / 0 | 1360 | PASS |  |
| impact.iron | 4 |  | 0.90 | 0.0 | -17.5 to -16.4 | 1.1 | 0.00 | 0.00 | 0.0001 | 0 / 71 / 28 / 1 / 0 | 1041 | PASS |  |
| impact.man | 4 |  | 0.90 | 0.0 | -13.0 to -11.7 | 1.3 | 0.00 | 0.62 | 0.0016 | 97 / 2 / 1 / 0 / 0 | 99 | PASS |  |
| impact.horse | 4 |  | 0.90 | 0.0 | -12.7 to -11.7 | 1.0 | 0.00 | 0.62 | 0.0013 | 97 / 2 / 1 / 0 / 0 | 74 | PASS |  |
| impact.water | 4 |  | 0.90 | 0.0 | -18.0 to -17.2 | 0.8 | 0.00 | 0.01 | 0.0000 | 0 / 8 / 56 / 28 / 7 | 3649 | PASS |  |
| impact.air | 4 |  | 0.90 | 0.0 | -18.5 to -17.3 | 1.3 | 0.00 | 0.76 | 0.0000 | 0 / 1 / 43 / 48 / 9 | 4627 | PASS |  |
| handle.tear | 3 |  | 0.25 | 0.0 | -19.2 to -17.8 | 1.4 | 0.00 | 0.01 | 0.0000 | 0 / 0 / 14 / 42 / 43 | 10160 | PASS |  |
| handle.rammer | 3 |  | 0.50 | 0.0 | -16.6 to -16.4 | 0.2 | 0.00 | 0.01 | 0.0001 | 0 / 0 / 97 / 3 / 0 | 2145 | PASS |  |
| handle.ram | 3 |  | 0.25 | 0.0 | -13.7 to -12.8 | 0.9 | 0.00 | 0.05 | 0.0041 | 100 / 0 / 0 / 0 / 0 | 88 | PASS |  |
| handle.cap | 3 |  | 0.25 | 0.0 | -23.6 to -22.1 | 1.5 | 0.00 | 0.24 | 0.0001 | 0 / 0 / 20 / 62 / 18 | 6187 | PASS |  |
| crowd.cheer | 3 |  | 3.20 | 0.0 | -16.4 to -13.7 | 2.7 | 0.02 | 1.76 | 0.0002 | 4 / 65 / 23 / 2 / 5 | 1847 | PASS |  |
| crowd.yell | 3 |  | 3.20 | 0.0 | -14.3 to -13.8 | 0.6 | 0.05 | 1.16 | 0.0002 | 0 / 14 / 70 / 11 / 4 | 2446 | PASS |  |
| crowd.roar | 3 |  | 3.20 | 0.0 | -15.4 to -14.5 | 0.9 | 0.04 | 0.52 | 0.0001 | 5 / 64 / 23 / 2 / 6 | 1943 | PASS |  |
| voice.command | 3 |  | 3.06 | 0.0 | -11.9 to -11.0 | 1.0 | 0.00 | 0.20 | 0.0005 | 29 / 45 / 5 / 6 / 15 | 2168 | PASS |  |
| horse.whinny | 3 |  | 1.80 | 0.0 | -9.7 to -9.7 | 0.1 | 0.00 | 0.01 | 0.0004 | 0 / 2 / 87 / 4 / 7 | 2246 | PASS |  |
| horse.snort | 3 |  | 0.50 | 0.0 | -17.1 to -16.2 | 0.9 | 0.00 | 0.00 | 0.0000 | 0 / 33 / 65 / 1 / 0 | 1287 | PASS |  |
| move.hooves | 4 |  | 4.00 | 0.0 | -13.0 to -11.1 | 1.9 | 0.10 | 0.00 | 0.0000 | 99 / 1 / 0 / 0 / 0 | 109 | PASS |  |
| move.wheels | 2 | loop | 5.60 | 0.0 | -14.6 to -14.1 | 0.5 | 0.00 | 0.00 | 0.0031 | 80 / 13 / 2 / 2 / 3 | 565 | PASS |  |
| move.feet | 3 |  | 5.00 | 0.0 | -15.9 to -14.9 | 0.9 | 0.03 | 0.00 | 0.0000 | 43 / 51 / 6 / 0 / 0 | 352 | PASS |  |
| signal.drum | 2 |  | 2.50 | 0.0 | -15.3 to -15.2 | 0.1 | 0.00 | 0.00 | 0.0036 | 51 / 5 / 14 / 17 / 13 | 3370 | PASS |  |
| amb.insects | 1 | loop | 11.50 | 0.0 | -14.3 to -14.3 | 0.0 | 0.00 | 0.00 | 0.0000 | 0 / 0 / 0 / 100 / 0 | 4522 | PASS |  |
| amb.birds | 1 | loop | 13.60 | 0.0 | -13.7 to -13.7 | 0.0 | 1.48 | 0.03 | 0.0000 | 0 / 0 / 28 / 70 / 2 | n/a | PASS |  |
| amb.rain | 1 | loop | 9.60 | 0.0 | -14.7 to -14.7 | 0.0 | 0.00 | 0.00 | 0.0000 | 0 / 17 / 45 / 34 / 3 | 3263 | PASS |  |
| amb.wind | 1 | loop | 11.50 | 0.0 | -13.7 to -13.7 | 0.0 | 0.00 | 0.00 | 0.0005 | 75 / 24 / 1 / 0 / 0 | 92 | PASS |  |
| amb.thunder | 3 |  | 9.00 | 0.0 | -25.7 to -23.1 | 2.6 | 0.00 | 0.04 | 0.0010 | 70 / 12 / 12 / 6 / 1 | 696 | PASS |  |

Spectrum columns are for variant 0 of each id; every variant is in the JSON. Dry buffers are normalised to peak 1.0 by design (the planner sets the level from the source level at 1 m), so their true peak is not judged here.

Buffers the bank returned nothing for: `signal.bugle#0` (bank returns null (no source data for it)).

Sound ids whose variants differ by more than 6 dB in active RMS: none.

## 8. Main site

### 8.1 Main site: the product's own audio code (immersive.html and the map bundle), seeded random generator

| asset | s | peak dBFS | true peak dBTP | RMS dBFS | LUFS | samples >= 0.999 / over 1.0 | DC | % of energy below 100 Hz | status | flags |
|---|---|---|---|---|---|---|---|---|---|---|
| site-immersive-drone-only-default | 8.0 | -38.7 | -38.7 | -41.8 | -42.8 | 0 / 0 | 0.0000 | 100 | PASS |  |
| site-immersive-cannon-default | 1.1 | -29.1 | -29.1 | -40.9 | -41.9 | 0 / 0 | 0.0001 | 90 | PASS |  |
| site-immersive-musket6-default | 0.2 | -19.2 | n/a | -37.0 | n/a | 0 / 0 | 0.0001 | 99 | PASS |  |
| site-immersive-cannon-max | 1.1 | -23.9 | -23.9 | -35.7 | -36.8 | 0 / 0 | 0.0002 | 90 | PASS |  |
| site-immersive-mix-default | 6.0 | -18.0 | -17.0 | -40.3 | -38.7 | 0 / 0 | 0.0000 | 75 | PASS |  |
| site-immersive-mix-max | 6.0 | -12.8 | -11.9 | -35.1 | -33.5 | 0 / 0 | 0.0000 | 75 | PASS |  |
| site-map-cannon-button-jk | 2.5 | -4.7 | -2.6 | -26.8 | -22.5 | 0 / 0 | 0.0001 | 82 | PASS |  |

The immersive page has no limiter, no fade and no ceiling (deliberately deferred, see the Tranche 0 note in `tools/t0/patches/PG-core.json`); the numbers above are what that design produces. `site-immersive-drone-only-default` is the 55 Hz drone alone; the cannon and crackle rows are measured over the sound's own window with the drone underneath.

## 9. Requirements and gates against the audit

| requirement / gate | what was measured | result |
|---|---|---|
| Gate Q13 / PDF S.2: delay = distance / c(T) | Pulse probes 50 m to 5 km at 50, 68 and 87 F | MEASURED: slope within 0.0049 percent of 1 / c, constant latency 7.0 ms (F7) |
| Gate Q13 / PDF S.2: attenuation falls with distance | Single musket 100, 500, 2000 m; Napoleon 500, 2000, 5000 m; volleys | MEASURED: monotonic in every series; magnitude compressed for loud close guns (F6) |
| PDF S.2: air absorption, ground effect | Planner SPL against ISO 9613 inside `audio3d.test.mjs` (69 node tests); in the render, the filter cut-off per distance in the JSON | The node tests check the model against the standard; this audit checks only that what the graph outputs follows the plan (section 5.3) |
| PDF S.4 / R06: woods without events are silent except documented ambience | Bed scenes contain no events: ambience-day (0 events), ambience-night (0 events) | MEASURED: only the beds are in the output; their level is at the edge of audibility (F6) |
| PDF S.1: black-powder shots synthesized, tier-marked | Every shot family rendered dry, all variants | MEASURED for level, clipping, DC, ends, spectrum; whether it sounds like black powder is NOT measurable here |
| PDF S.3: acoustic shadows only as scenarios | Not rendered (terrain hooks need the DEM; node tests cover them) | NOT AUDITED here |
| PDF S.6: music only what the period sources document | Bugle returns nothing (F14); drum rendered | MEASURED (drum), gap visible (bugle) |
| OA05 real weapon audio per shot / DEC-001 labelling | Recordings are not loaded by any page; labelling is a flag (`AUDIO_CONFIG.labelMode`) | Not an audio-quality question; DEC-001 is not touched |
| OA01 no leaked audio on Back | Not rendered here | Covered by `audio-host.test.mjs` (`liveNodes() === 0`), which still passes with the ceiling stage |
| Q23 marking | Not an audio measurement | NOT AUDITED here |

## 10. Tests and re-measurement

* `python -m pytest tools/audio/test_audio_audit.py -q`: 18 tests (measurements against signals with known answers: ITU reference loudness, third-octave calibration, flat-top clipping against a low normalised sine, DC, silence, loop seam and level step, equal-power against linear cross-fade, delay helper, ffmpeg round trip; and two tests that render the engine in Chromium: output never above 0.8414 for the near-field scenes, delay slope equals 1 / c).
* `node --test` on `audio3d.test.mjs`, `audio-host.test.mjs`, `audio-duck.test.mjs` and `audio3d-round2.test.mjs` (in `docs/battle-theatre/app/tests`): 69 tests, all pass; two new ones (output ceiling curve and wiring, equal-power `makeLoop`); the three mock audio contexts gained `createWaveShaper` and one connection assertion in `audio-host.test.mjs` follows the new stage.
* The "after" columns above are the full audit re-run after the fixes.

## 11. What a human ear is still needed for

A script measures level, clipping, spectrum and timing. It cannot say:

* whether a synthesized musket, Napoleon, shell burst or volley sounds like black powder fired in the open (timbre, realism), or like noise with an envelope; the spectral centroid comparison against the recordings in `audio3d.test.mjs` is a proxy, not an answer;
* whether the ambience at the physically correct level can be heard at a comfortable volume, and how loud it should be relative to gunfire (F6); the audit shows the numbers, a listener sets the balance;
* whether the reverb, the echo taps and the folded "wall of fire" bed sound natural or like a processed loop, and whether a bed that is re-triggered every 10 to 14 s is noticeable as a loop;
* localisation with HRTF on headphones (F9), the Doppler of a passing shell, and whether the shell flight loop reads as a flight;
* the intelligibility and character of the command voices (formant synthesis of documented words), the crowd cheers and the rebel yell, the horses and the drum roll, and how the bugle gap (F14) feels in a scene;
* whether the equal-power cross-fades, the ceiling and the removal of DC left no audible artefact (they are below the threshold of every objective check, which is not the same as inaudible);
* the click on pause of the immersive page (`audioCtx.suspend()` without a fade), the start of each one-shot, and any pop at the moment a voice is stolen;
* comfort and hearing safety at the owner's own playback level and equipment: a 118 dB SPL full scale is a calibration, not a guarantee of what the speakers do;
* how all of it plays together through the host mixer (master, music, effects, voices, duck) in a live session, which this audit did not render (it measures the engine output at host master 1.0; the mixer scales that by 0.64 at its defaults).

The full-session listening list is `docs/battle-theatre/app/BROWSER-VERIFICATION-LIST-AUDIO.md`.

## 12. Reproduce

```
python tools/audio/audio_audit.py --repo . --render-dir <scratch dir> --json docs/release/AUDIO-AUDIT-2026-12-24.json --report docs/release/AUDIO-AUDIT-2026-12-24.md
```
Needs `ffmpeg`, `ffprobe`, numpy, Node 22 and Playwright with its Chromium (`--no-sandbox` is passed). About 6 minutes; the renders (about 600 MB of float WAV) go to `--render-dir` and are not committed. The exit status is 1 when a procedural or site asset still FAILs (the third-party recordings are reported but do not set it). Offline renders of the engine are deterministic to the sample for the equal-power path; the reverb tail varies in the last bits between runs.
