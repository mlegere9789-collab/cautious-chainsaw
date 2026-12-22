# Moon phase 1-3 July 1863 and the night-light constants: check of 2026-12-20

Scope: (1) is the moon's phase and altitude on the nights of 1, 2 and 3 July 1863 right in what the renderer reads; (2) which constants of `app/src/environment.mjs` (night illuminance) can be checked against sources this session can reach, and what stays plausible-procedural. Script: `tools/bt/check_moon_phase.mjs` (output `moon_phase_check_1863.json` next to this file). No new data file is read by the product; nothing here changes a constant.

## 1. Phase and altitude by computation

Three routes that share no table:

- **A** the project's per-minute table (`ephemeris_1863.json`, astropy builtin ephemeris), through `Environment.sample`, which is what the renderer uses on these days.
- **B** `app/src/astro.mjs` (Meeus, Astronomical Algorithms 2nd ed., ch. 47 abbreviated and ch. 25), evaluated at the same minute (the renderer uses it only for 7 to 14 July).
- **C** the principal-phase times held in `data-src/environment/astro_by_day.json` (recorded there as NASA/GSFC Espenak, "Phases of the Moon 1801 to 1900", minutes in UT: first quarter 24 Jun 10:32, **full moon 1 Jul 06:46**, last quarter 7 Jul 22:29), with the elongation taken linear in time between them and k = (1 - cos elongation) / 2. Linear is a rough model (the moon's elongation rate varies by about 10 percent over a month), so C bounds A and B; it does not replace them.

| LMT | A table illuminated % | B astro.mjs % | C held phases % | moon altitude A / B (deg) |
|---|---|---|---|---|
| 1 Jul 21:00 | 98.89 | 98.89 | 99.09 | 9.96 / 9.97 |
| 1 Jul 23:30 | 98.61 | 98.61 | 98.85 | 27.99 / 28.00 |
| 2 Jul 21:00 | 94.91 | 94.90 | 95.52 | 3.07 / 3.09 |
| 2 Jul 22:00 | 94.68 | 94.68 | 95.31 | 13.05 / 13.06 |
| 2 Jul 23:00 | 94.45 | 94.44 | 95.10 | 21.95 / 21.96 |
| 2 Jul 23:30 | 94.33 | 94.33 | 95.00 | 25.83 / 25.84 |
| 3 Jul 21:00 | 88.32 | 88.30 | 89.42 | -3.76 / -3.74 (below the horizon) |
| 3 Jul 22:00 | 87.99 | 87.97 | 89.11 | 7.10 / 7.12 |
| 3 Jul 23:30 | 87.50 | 87.48 | 88.65 | 22.16 / 22.18 |
| 4 Jul 01:00 | 87.00 | 86.98 | 88.18 | 34.20 / 34.21 |

Result: A and B agree to 0.02 percentage points of illuminated fraction and 0.02 degrees of altitude over all ten minutes; C is 0.2 to 1.2 points higher (the linear model's known bias), so the phase is not in doubt: the moon was a waning gibbous of about 99 percent on 1 July, 95 percent on 2 July and 88 percent on 3 July, rising about 21:00 to 21:30 LMT on 2 July (3 degrees up at 21:00) and between 21:00 and 22:00 on 3 July (below the horizon at 21:00, 7 degrees up at 22:00). The full moon itself fell at 01:37 LMT on 1 July (06:46 UT; `ENV-NOTES.md`: A 06:45:56, B 06:46:01 UT against the printed 06:46). This matches the plan's own statement (B.10.2: "moonlight began about 21:00 on July 2 and about 22:00 on the night of July 3-4"). It supersedes nothing: `ENV-NOTES.md` and `ephemeris_agreement.json` already carry the A/B comparison for the whole table; this adds the route C and the renderer-side read.

Known disagreement that is not ours to settle here: the plan's printed end-of-night illuminations (99 to 93, 95 to 86, 88 to 77, 80 to 68 percent) are lower than the computed values at the next moonset (97.7, 92.3, 84.3, 74.5); the start-of-night values agree. This was found by `check_environment.py` (ENV-NOTES finding 1) and stays recorded there.

What the phase check does not cover: the independence caveat of `ENV-NOTES.md` stands (the moon series in ERFA and in Meeus both descend from ELP); and the NASA minutes in `astro_by_day.json` are quoted from that file. **A re-fetch of the NASA page and of the USNO API was attempted from this session and refused by the network settings (HTTP 403 from the proxy for eclipse.gsfc.nasa.gov, aa.usno.navy.mil and articles.adsabs.harvard.edu; DNS failure for the same host through the fetch tool). Those hosts would have to be allowed for a live re-check; no circumvention was tried.**

## 2. The night-light constants of `environment.mjs`: what could be checked

Their header says they were written from memory and not re-checked. Checked here only against what the repository holds (the plan text) and by arithmetic; the papers and almanacs were not reachable (hosts above, plus specsim.readthedocs.io, which carries the Krisciunas and Schaefer formulas as code: DNS failure).

| Constant or rule | Where | Check against what is held | Result and tier |
|---|---|---|---|
| Illuminated fraction k = (1 + cos i) / 2 and i = acos(2k - 1) | `moonLux` | Geometry; the same definition the table uses for `moon_illum_pct` (the phase angle from the Earth-Moon-Sun triangle, `ephemeris_1863.json` quantities) | Verified by arithmetic; computed |
| Full moon at the zenith about 0.26 lux (magnitude -12.73, illuminance 10^(-0.4 (m + 14.18))) | `moonLux` | The code gives 0.263 lux outside the air; the plan (B.10.5, p. 114) states "about 0.26 lux for a zenith moon" and "full moon at 0.26 lux" (quoting Epic's documentation, which was not read) | Agrees with the plan's printed figure. The two constants -12.73 and 14.18 are not re-checked against the paper. plausible-procedural |
| Phase function 0.026 a + 4e-9 a^4 (a = phase angle in degrees) | `moonLux` | Not checkable here (paper not reachable). By arithmetic it makes a 90 percent moon 0.41 of a full moon and an 88 percent moon 0.37 | plausible-procedural; not re-checked |
| Extinction 0.21 mag per air mass, air mass 1 / (sin h + 0.025 exp(-11 sin h)) | `moonLux` | Not checkable here | plausible-procedural; not re-checked |
| Moonlight on the ground at 30 to 40 degrees and 90 to 99 percent: plan 0.1 to 0.2 lux (the plan calls it inferred, "includes phase and altitude scaling") | `moonLux` | Model: 99 percent at 35 degrees 0.082 lux, 90 percent at 35 degrees 0.044 lux; full moon at 35 degrees 0.108 lux | **Disagrees** with the plan's range: the model is under its lower bound (18 percent under at 99, 56 percent under at 90). The plan's own number is labelled inferred. Not changed (see register entry); owner/delegated choice |
| Twilight illuminance 400, 3.4, 0.008, 0.0005 lux at sun altitude 0, -6, -12, -18 degrees, log-linear between | `twilightLux` | No source held (the plan has none); not reachable | plausible-procedural; no source; open gap |
| Starlight and airglow 0.001 lux | `LUX_STAR` | No source held | plausible-procedural; no source; open gap |
| Cloud takes up to 0.55 of the light: factor 1 - 0.55 cloud | `nightLux` | Plan: "Under 7/10 cumulus or overcast, a factor of 3 to 10 less" (inferred, not measured). Model: 1.6 times less at cloud 0.7, 2.2 times less at 1.0 | **Disagrees** with the plan (milder than the plan's bound). Not changed (see register entry) |
| Log map of lux to render luminance, 0.05 to 0.35 (-3.2 to +0.4 in log10 lux) | `nightLum` | The plan calls the readability boost "artistic, not physical" (p. 114) and recommends a moon boost of 5 to 20 times; the mapping is a look choice and is declared so | plausible-procedural by definition |
| Night floor setting default 0.34 | `config.mjs` | The plan: the default is "the readable setting required by the owner" (p. 114); Q10.8 | The gate's own proxy for "readable" is mean luminance at least 24 of 255 (DD-G03, a delegated value, not in the plan). See the Q10 section of the round 3 critique for what that meant on the first night |

Nothing in this table was changed. The constants stay plausible-procedural render parameters; the two disagreements with the plan and the missing sources are registered (`GOVERNANCE/register/proposed/cinema3/cinema3-night-model-constants.md`).
