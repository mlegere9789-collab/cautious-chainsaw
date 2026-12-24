# Regression triage of all test suites, 2026-12-24

First step of the site-wide regression phase (`docs/battle-theatre/GOVERNANCE/FINAL-ACCEPTANCE.md`: every suite green, regression against the published build 6abd6d62). Nothing was deployed, published or written to `deliver/`; nothing under `docs/battle-theatre/kit/evidence` was touched. Decisions: DEC-REGRESS-1 to DEC-REGRESS-8 in `docs/battle-theatre/GOVERNANCE/decision_log.md` (all delegated, reversible, none an owner decision).

## Method

* Clean worktree of `origin/main-2hmypf` (`bash tools/horde/mkwt.sh`, cone widened to `tests tools ops legacy src data-src baseline candidates deliver historian-src docs/{accept,basemap1863,battle-theatre/*,release,data,decisions,facts,guide,historian,plan,time,...}`; `docs/pitch/PITCH.md` added by `git archive`, the 1.2 GB of pitch images left out). `npm ci` (the repository's own `package.json` already lists `@axe-core/playwright`, `@playwright/test`, `ajv`, `terser`, `acorn`, `axe-core`; the shared `node_modules` of the main checkout is an older install with ajv 6 and no axe, which is why `ajv/dist/2020.js` and axe were "missing"). Python extras (`pymupdf`, `pypdf`, `opencv-python-headless`, `pyproj`, `shapely`) in a scratch prefix, never in the repository.
* Machine: cloud container, Linux, 4 vCPU, software GL (SwiftShader), Chrome 158 at `/usr/bin/google-chrome` (`T0_CHROME`), shared with other lanes (load average 9 to 14 throughout). Heavy jobs through `tools/horde/bench.sh` (two slots, shared with every other lane, so some of them waited an hour for a slot).
* Every test file is run alone (`node --test <file>`, `python3 -m pytest <file>`, selftests as scripts); the Tranche-0 browser suites through `tools/t0/run_suites.mjs` on trains built here (`python tools/t0/build.py --all`, with the 1863 tile pyramid staged by `stage_assets.py`: R1h builds as release id 69b0ea3c, tile directory `v1-22e20fb7`, identical to DEC-TILES-ADOPT-1).
* "Before" is the state of `origin/main-2hmypf` at 8619cd50 (73acb0c2 for the three files that moved while this ran); "after" is the same tree with the fixes of this commit. A suite that no fix touched keeps its before result as its after result unless it was run again.
* Per-suite rows (every file, with counts and seconds, before and after): `docs/release/REGRESSION-2026-12-24.suites.json`.

## Result

| group | files | before: pass / fail / skip | red files before | after: pass / fail / skip | red files after |
|---|---:|---|---:|---|---:|
| app tests (node, no browser) | 116 | 2161 / 1 / 3 | 1 | 2162 / 0 / 3 | 0 |
| app specs (browser) | 1 | 0 / 0 / 0 | 1 | 0 / 0 / 0 | 1 |
| tests/historian/eval.mjs | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 |
| tools/bt gates (check_governance, check_arrivals, check_structures) | 3 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 |
| tests/bt-pack | 3 | 97 / 4 / 0 | 1 | 102 / 0 / 0 | 0 |
| tests/copy | 6 | 87 / 17 / 2 | 4 | 180 / 0 / 10 | 0 |
| tests/data | 11 | 206 / 0 / 1 | 0 | 206 / 0 / 1 | 0 |
| tests/environment | 6 | 69 / 18 / 2 | 3 | 86 / 1 / 2 | 1 |
| tests/governance (node) | 4 | 73 / 0 / 0 | 1 | 85 / 6 / 0 | 1 |
| tests/historian | 35 | 390 / 1 / 87 | 1 | 391 / 0 / 87 | 0 |
| tests/ledger | 4 | 51 / 9 / 1 | 2 | 60 / 0 / 1 | 0 |
| tests/photomatch.test.mjs | 1 | 2 / 3 / 1 | 1 | 5 / 0 / 1 | 0 |
| tests/sources-qc | 1 | 39 / 0 / 0 | 0 | 39 / 0 / 0 | 0 |
| tests/t0 | 1 | 0 / 0 / 0 | 1 | 11 / 0 / 2 | 0 |
| tests/time | 26 | 638 / 0 / 0 | 0 | 638 / 0 / 0 | 0 |
| tools/accept | 2 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 |
| tools/t0/anim/src/engine/skins | 1 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 |
| tools/t0/tests | 1 | 21 / 0 / 1 | 1 | 21 / 0 / 1 | 0 |
| npm run data:check, time:check, data:emit | 3 | 0 / 0 / 0 | 0 | 0 / 0 / 0 | 0 |
| docs/basemap1863/maps/tools | 1 | 0 / 0 / 0 | 1 | 0 / 0 / 0 | 1 |
| docs/basemap1863/modern/scripts | 1 | 0 / 0 / 0 | 1 | 0 / 0 / 0 | 1 |
| tests/governance (python) | 123 | 2424 / 9 / 2 | 9 | 2567 / 1 / 3 | 3 |
| tests/release (python) | 1 | 56 / 0 / 0 | 0 | 56 / 0 / 0 | 0 |
| tools/audio | 1 | 18 / 0 / 0 | 0 | 18 / 0 / 0 | 0 |
| tools/b1863 | 2 | 0 / 0 / 0 | 2 | 0 / 0 / 0 | 2 |
| tools/bt/acw | 1 | 7 / 0 / 0 | 0 | 7 / 0 / 0 | 0 |
| tools/bt/conflicts/tests | 1 | 21 / 1 / 0 | 1 | 21 / 1 / 0 | 1 |
| tools/bt/photomatch | 1 | 0 / 0 / 0 | 1 | 0 / 0 / 0 | 1 |
| selftests (tools/**, ops) | 12 | 36 / 0 / 0 | 4 | 36 / 0 / 0 | 1 |
| tools/t0 checks (verify_release, gate, hygiene, build_selftest) | 4 | 0 / 0 / 0 | 1 | 0 / 0 / 0 | 1 |
| **total** | 374 | 6396 / 63 / 100 | 37 | 6691 / 9 / 111 | 14 |


Reading the table: "files" is the number of test files (or selftest scripts, or check commands) of the group; the counts are test cases as the file's own runner prints them (`node --test` TAP totals, pytest totals). A file that timed out or had no countable output has counts of 0 and is counted in "red files". The 14 red files after are listed with their causes in "What stays red" (six of them are scripts that are not suites, `t0:build_selftest` never ran: its 1,800 s limit was spent waiting for a bench slot, and `arrival.spec` did not finish in 1,500 s). The Tranche-0 browser suites (`tools/t0/run_suites.mjs`) are in the second table; the browser specs of the Battle Theatre app are in the third.

### Tranche-0 browser and release suites on the candidate R1h (`tools/t0/run_suites.mjs --r1-dist release/R1h/dist --no-red --no-network`)

| suite | result | seconds | failing tests / note |
|---|---|---:|---|
| `r1.anim` | FAIL 21/29 (+1 skipped) | 1224.1 |  T0-ANIM-B4   no teleports in real playback at three zooms (1x and 4x): the same drive, the;  T0-ANIM-B5   reversing time: the same moment gives the same positions after a jump away an;  T0-ANIM-B7   jumps: a short jump glides in under 650 ms, a long one cross-fades once, the ;  T0-ANIM-B8   reduced motion: the clock steps, nothing glides, nothing fades |
| `r1.base1863` | PASS 12/12 | 314.6 |  |
| `r1.clock` | PASS 18/18 | 1140.6 |  |
| `r1.data` | PASS 18/18 | 71.8 |  |
| `r1.images` | PASS 12/13 (+1 skipped) | 29.7 |  |
| `r1.monuments` | FAIL 18/20 (+1 skipped) | 363.2 |  T0-MONL-12   the Walkthrough is untouched: its code and data are byte-identical to the sam |
| `r1.verifymon` | PASS 16/16 | 512.5 |  |

Run directly (no browser, light) because the shared bench slots were taken by other lanes for hours (each of these also appears in the runner as the suite named):

| runner id | command | result |
|---|---|---|
| `static.overlap` | `python3 tools/t0/overlap.py` | PASS (9 trains, 0 problems) |
| `static.baselinelock` | `python3 tools/t0/baseline.py verify` | PASS (119 files, tree d2b126e9...) |
| `static.legal` | `node ops/legal-drafts/verify-facts.mjs --dist release/R1c/dist` | PASS: no FAIL, 2 WARN |
| `static.verify` | `node tools/t0/verify_release.mjs` | PASS: all checks (manifest, crawl, names, identity vs the baseline, cumulative trains) |
| `static.gates` | `node tools/t0/gate.mjs` | PASS |
| `static.hygiene` | `python3 tools/t0/hygiene.py` | PASS |
| `static.baseline`, `static.overlap.selftest`, `static.ship`, `static.fixes`, `static.runner` | the selftests of `tools/t0/tests`, `tools/ship`, `ops` | PASS (runner 21/21 after the RUN-21 update; ship 13/13) |
| `static.lib` | `tests/t0/lib_selftest.mjs --no-map` with `T0_CHROME` | see the group table (selftest) |
| `prod-probe` against production | `node tests/t0/prod-probe.mjs --base https://gettysburginteractivemap.com --train legacy` | 9 pass, 0 FAIL, 14 known-red (not yet due), 2 ERROR (the default `*.netlify.app` host does not resolve here), 2 skipped |

Notes on the table above:

* `r1.base1863`: **12/12** on R1h (the run before it had 10/12: B63-11 was STALE, fixed; B63-07 failed once under load 11 and passed in the 01-07 re-run). The 2026-12-04 findings "B63-11 and headers HDR-11: the tile directory name is not the hash of its files" are closed by DEC-TILES-ADOPT-1 as that decision predicted.
* `r1.monuments`: 18/20 (+1 skipped). The one failure, **T0-MONL-12**, is STALE: its control train for R1h was not named (the same gap as B63-11); the spec now lists R1h (`tests/t0/monuments.spec.mjs`, and `prod-probe.mjs` maps R1h to the R1c rows). Its re-run was queued behind other lanes' jobs and had not started when this report was written; the 505 Mapbox requests of the run are inside the 3,000 cap of the runner.
* `r1.anim`: 21/29 (+1 skipped); B4, B5, B7, B8, B9, B11 and B17 are real-playback and frame-rate measurements taken at a load average of 9 to 13 under software GL; the 2026-12-04 triage, at a lower load, had only B11 failing. They are timing evidence and no evidence either way: they need `bench.sh --timing` and a real GPU.
* `r1.images`: 12/13 (+1 skipped by design). `r1.clock` 18/18 and `r1.data` 18/18 (the first took 19 minutes, most of it waiting for the machine), `r1.verifymon` 16/16.


## The reds, one by one

Cause classes: **ENV** (this machine, its network or a missing dependency), **STALE** (test or harness: the code or data legitimately changed), **REAL** (a defect of the product, data or tool), **PINNED** (an adversarial verifier suite that was written red on purpose and goes green when its defect is fixed; not a regression).

### Named by the earlier audits

| Suite | Before | Cause | Fix | After |
|---|---|---|---|---|
| `tests/bt-pack/pack.test.mjs` tests 9, 12, 13 | 3 of 65 red | REAL (packer): `app/src/ui/scene-marks.mjs`, the About panel's "Marks on the scene", loads `fx3d/TIERS.json`, `fx3d/GAPS.json` and `anim3d/clips.json`; the packer listed the first two in `EXCLUDE` ("not requested by any page"), so the shipped theatre answered 404 and the panel said "data not read" about files that exist. Not caused by the tile-adopt work (red since the panel was added on 2026-12-04). | The two files ship (removed from `EXCLUDE`); `GAPS.json` carried the sentence "Rule for this round: no browser, no GPU", which the copy audit rightly refuses once the file ships, so it now reads "Checked without a browser and without a GPU: ..." (generator and data together; its other two hits, `tmp/library/misc` paths and "wetness model", are reworded the same way); `clips.json` ships because a module names it (test 9 now asserts exactly that file). | 66/66 |
| `tests/bt-pack/pack.test.mjs` test 58 (named "58" by the audit: the 4th red) | red since 2026-11-16 | REAL (data, copy audit): `rosters/data2/INDEX.json` said "Built from the unit files ... by pipeline2/build_index.py" (a how-it-was-made sentence in a file that ships with the roster section; open request note since 2026-11-14), and six unit files print the OCR token `AI` in a name (`Heury AI. Eddy`, `Johu AI`, `AI'Vev, James`, `Jesse AI. Walker`; five of them garbled around it). | The sentence is gone (builder `pipeline2/build_index.py` and the file, nothing else in the index changes); one narrow allowance for `AI` inside the name field of a roster row or one normalised name (DEC-REGRESS-1; ten test cases, the same token in remarks, headers, indexes or pages stays a hit). The page images were not read: the roster owner can still correct the names. | 66/66; `verify.test.mjs` 31/31 (two fixtures that used GAPS.json and `AI` as their sample hit were moved to other samples) |
| `tests/governance/conflicts/test_readers.py::test_existing_resolutions_cover_computed_list` | 5 of 7 (the second red was `test_validator_passes_untouched`, same cause) | REAL (data): the computed list of what names a conflict grew when 26 register entries `EG-TL-T2-*` were filed on 2026-12-20 (their gap searches cite `tmp/library/conflicts/C-0xx/...` source texts); 33 resolutions lacked 107 readers, not only the four the test checks. | All 107 read in place and added with dated notes (DEC-REGRESS-2): 100 are library-folder mentions, dependency lists or the same value and tier; **seven readers are `must_change: true`** because the text states the first delegated default and the v2 resolution differs: EG-0550 (C-038), EG-0548 (C-039), EG-0451 (C-040), EG-0470 (C-042), EG-0495 (C-043), EG-0982 (C-046 and C-047). Those register entries are not edited here; a dated update line is owed by their owner. No default, class or tier of a resolution changed. `validate_resolution.py --all`: 46 of 47 pass (C-012 needs a library text, see ENV below). | 7/7 |
| real-Chrome `r1.base1863` (stopped at axe) | "@axe-core/playwright not installed" | ENV: the shared `node_modules` of the main checkout is stale against `package.json` (axe, ajv 8 absent); the repository already lists the packages, so `npm ci` in the worktree (not committed) is the fix, no dependency was added | `npm ci`; then two further reds: **B63-11** STALE (the control train for R1h was not named: it fell through to a control build that cannot be made; R1h joins R1d to R1g), **B63-07** passes alone and in the 01-07 run, failed once in the whole-suite run under load 11 (software GL) | see the T0 table |

### Found by running everything

| Suite | Before | Cause | Fix | After |
|---|---|---|---|---|
| `tests/copy/trust-pages.test.mjs`, `guide.test.mjs` (stopped at start) | 0 of 1, 13 of 14 | STALE (request `main-site-copy-suite-anchor-states`, open since 2026-11-13): both generators threw because 25 of 33 time anchors are `reviewed` and 4 `contested` since ADJ-2026-10-18; three more guards were stale for legitimate reasons: the wording of the R1c notes, the passage count of `CORPUS.md` (8,414 since the rebuild, not 8,232), and two commits (`838b311`, `f348b34`) that the 2026-12 history rewrite removed from the repository | the claim is now "no anchor is signed and no decision names a person"; pages and guide state the anchor counts of the file (none signed, no historian has checked any); the accessibility table reads the release notes and the test files instead of the two commits (and drops "412 and 768 px", which no file records); candidate pages regenerated (DEC-REGRESS-3) | 69/69 and 29/29 + 1 opt-in skip |
| `tests/copy/verify-claims.test.mjs`, `verify-lint.test.mjs` | 0 of 11, 0 of 4 | PINNED (candidate copy and lint rules), all fixed in the generators and the rules (DEC-REGRESS-8) | see the decision | 11/11, 4/4 |
| `tests/environment/verify-astro.test.mjs` | 3 of 6 | PINNED | the validator recomputes the weekday, the moon phase name and the six pitch checks (DEC-REGRESS-4) | 6/6 |
| `tests/environment/verify-docs.test.mjs` | 0 of 2 | PINNED (README said 24 quotes from the 1885 article: 23, and the 11.15 of Reynolds's death is Howard's despatch, not a time of learning) | `docs/facts/README.md` corrected against the data and the ledger | 2/2 |
| `tests/environment/verify-weather.test.mjs` | 0 of 14 (13 red, 1 skip) | PINNED | rules for quote and observation dates, wind direction, temperature unit, contested block, weekday, rights and tier of a source, invented page, PC1 (W1 to W11); the garbled rain figure is `null`, badge Reported (W14, 34 to 33 Measured in `weather.test.mjs`). **W12** skips (the MRCC page is not cached here) and **W13** stays red: it asks that the tier of the 1885 article not be A1 while its page is unknown, and no other tier word is defined for "a published work known only from transcriptions" (owner choice) | 12/14 + W12 skip, W13 red |
| `tests/ledger/verify-ledger.test.mjs` | 0 of 8 | PINNED | validator: integer page on a printed A1 value, summary recomputed; data: WSD-15 v4 page 385, `weather-by-day` tier S, the Meade inclosure named, two unsupported explanations replaced (DEC-REGRESS-6) | 8/8 |
| `tests/ledger/ledger.test.mjs` test 6 | 38 of 40 | STALE: pins tick 518 at 13:07 and tick 28 `proposed`; ADJ-2026-10-18 gave 13:00 and `reviewed`; no prose names 13:07 | expectations follow the adjudication | 40/40 |
| `tests/photomatch.test.mjs` | 2 of 6 (3 red) | STALE: anchors are `GZ-`, `STR-` or `MON-` ids (schema 2), photographs live in three catalogue files, the ledger documents two fetch routes (archive.org, Library of Congress), verdicts are `pose_verdicts` | test reads what `run.mjs` reads | 5/6 + 1 opt-in skip |
| `tests/governance/gates/test_oob_adopt.py` | 35 of 36 | REAL (generated file behind its builder): four units' adoption record differed from the verified table | `python tools/bt/build_arrivals.py` (only `history/units.json` changes), `HISTORY-LAYER-NOTES.md` regenerated | 36/36 |
| `tools/bt/law_lrt_selftest.py` | 18 of 19 | REAL (generated file behind its builder): `rows.jsonl` lacked the element-level verification the builder now writes | `python3 -I tools/bt/law_lrt.py` | 19/19 |
| `tests/governance/gates/test_q23_app.py` | 27 of 30 | STALE: three mutation tests patch strings of `overlay.mjs` that the software-GL fixes of 2026-12-23 rewrote | mutations follow the code (`_trayGaps`, the footprint dash, both tray branches) and still must be caught | 30/30 |
| `tests/governance/test_copy_audit.py` | 74 of 75 | REAL, a consequence of the first fix: the two fx3d files that now ship held three hits (a `tmp/library/misc` path twice, "wetness model", all in `GAPS.json` and `TIERS.json`; the generators had drifted from the data) | reworded in generator and data; generator output equals the data again | 75/75 |
| `tests/governance/test_q23_triage_fixes.py` | 24 of 25 | STALE: the test pins that the panels print the plan-row count by the pattern `${th.timeline.length}`; since the row-count marking (EG-0006) the count is printed through `rowCountNote(RC, ...)` and `rowCountAbout(rowCounts(th.timeline))` of `ui/tl-elements.mjs` | the test pins those two calls (the fact it guards, that the count is printed, is unchanged) | 25/25 |
| `docs/battle-theatre/app/tests/history.test.mjs` | 27 of 28 | an artefact of the order of work, not a regression: the notes file `HISTORY-LAYER-NOTES.md` is computed from the layer, and the layer's `units.json` was rebuilt (see `test_oob_adopt.py`) while the suite ran | `node docs/battle-theatre/app/tools/history-notes.mjs` | 28/28 |
| `tools/t0/mon/selftest.py` | 4 of 5 | STALE: `mon_build.py` passed `--with MON`, refused since MON is a registered group | the wrapper moves the group's first train in memory for R1a to R1c | 5/5 |
| `tools/t0/tests/runner_selftest.mjs` RUN-21 | 19 of 21 | STALE: `tools/accept/real_gpu_kit.mjs` (new, runs on the owner's GPU machine) also starts processes | named, with a check that it hands its child the whole parent environment | 21/21 + 1 skip (`--online`) |
| `tools/t0/images/selftest.py`, `tests/t0/lib_selftest.mjs` | 17 of 18; died | ENV: the harness default Chrome is a Windows path | `T0_CHROME=/usr/bin/google-chrome` | 18/18 |
| `tests/t0/base1863.spec.mjs` B63-11 | red on R1h | STALE (see above) | R1h uses the R1c control; passes with the rebuilt pyramid, as DEC-TILES-ADOPT-1 says it would | pass |
| `tests/historian/engine.test.mjs` latency | p95 35.7 ms against 30 | ENV: a timing test measured at load 10 to 14 | re-run alone with `bench.sh --timing` | red here (p95 35.7 ms at load 14 against 30 ms); the exclusive `--timing` slot was requested and never granted while other lanes held the machine |
| `tests/governance/realize-inputs.test.mjs`, `gates/test_q14.py`, `test_q14_triage.py`, `test_claim_ledger.py` | timeout (900 s) or killed | ENV: heavy, run at load 10 to 14 beside other lanes' kit checks | re-run alone through `bench.sh` | `test_q14.py` alone: 135 passed, 1 skipped (29 minutes); `test_q14_triage.py` and `test_claim_ledger.py` were killed again (exit 137, out of memory, see below); `realize-inputs` see below |
| `tests/governance/conflicts/test_validate_resolution.py::test_ledger_hashes`, `tools/bt/conflicts/tests/test_validate_resolution.py`, `validate_resolution.py --all` (C-012) | 1 red each | ENV: 11 NPS page texts of the source library are empty (`nps.gov` answered HTTP 500 at the restore of 2026-12-21; the library is git-ignored); the resolution C-012 cites one of them | none possible here: the texts must be fetched on a machine that nps.gov answers (`tools/bt/restore_members_slow.py run --retry-failed`), and a changed live page is adopted under a new dated id, not restored | red |
| `tools/bt/acw/selftest_render.py`, `tools/b1863/test_pm.py`, `test_synth.py`, `tools/bt/photomatch/skyline_test.py`, `docs/basemap1863/maps/tools/tm_test.py`, `modern/scripts/inpaint_test.py` | no result | not suites: experiment or render scripts whose names start with `test_` (required arguments; `numba` or `skimage` missing; images under git-ignored `tmp/photomatch`); `tm_test.py` exits 0 | listed, not counted as suites | n/a |


## What stays red, and why

| Suite | State | Why it stays red (or unrun) | What closes it |
|---|---|---|---|
| `tests/environment/verify-weather.test.mjs` VERIFY-W13 | red | PINNED, owner choice: the 1885 article is tier A1 ("public-domain published work quoted verbatim", the ledger's own definition) while its printed page is unknown and every quotation comes from two blog transcriptions and a 291-pixel image. A1 overstates it; no other tier word is defined for "a published work known only from transcriptions" (A2 is allowed by the schema and defined nowhere). Inventing one is the owner's decision (Law cl. 6). | the owner names the tier (or the field is renamed to say it is a rights tier); then one line of `build-weather.mjs` and the data |
| `tests/environment/verify-weather.test.mjs` VERIFY-W12 | skip | ENV: needs the cached MRCC page (`tmp/env-cache/mrcc-forts-stations.html`); the note says ten Pennsylvania stations, the page may list twelve | fetch the page (`tools/environment/fetch.mjs`) on a machine with the cache, then correct the note |
| `tests/governance/conflicts/test_validate_resolution.py::test_ledger_hashes`; `tools/bt/conflicts/tests/test_validate_resolution.py`; `validate_resolution.py --all` for C-012 | red (1 test each; 46 of 47 resolutions pass) | ENV: eleven NPS page texts of the git-ignored source library are empty (HTTP 500 from nps.gov at the restore of 2026-12-21); C-012 cites one of them | the texts re-fetched where nps.gov answers (`restore_members_slow.py run --retry-failed`); a page that changed is adopted under a new dated id, never restored under the old one |
| `candidates/user-guide/*.pdf` | stale against their HTML | ENV (Windows fonts): the PDF gate `fonts_embedded` fails here, so the two PDFs of the candidate guide were not regenerated; the guide tests pass today without regenerating them (how loosely they compare the PDF text to the HTML was not examined) | `COPY_CHROME=<chrome> node tools/guide/build-guide.mjs` on the Windows machine |
| `tests/historian/engine.test.mjs` latency test | red (35.7 ms) | ENV (timing) | `bash tools/horde/bench.sh --timing node --test tests/historian/engine.test.mjs` on an empty machine |
| the Battle Theatre browser specs (`appspec:*`) | `arrival.spec` and `ui.spec` did not finish in 1,500 s (the limit includes the wait for a bench slot); the others were not started | software GL: the real layer draws 131,097 figures and a frame takes 3 to 5 s here | a real GPU (`tools/accept/real_gpu_kit.mjs`); see the next section |
| Tranche-0 suites older than R1h (`r0.*`, `journeys.*`, `desktop.*`, `mobile*.*`, `perf.*`, `a11y.*`, `pagescore.*`, `pagesmaps.*`, `pagesfix.*`, `walkguard.*`, `headers.R1c`, `staging.*`) | not run in this pass | they test the frozen trains R0 to R1c, which nothing in this pass changed; the last full results are `docs/accept/R1G-SUITES.json` and `R1G-TRIAGE-2026-12-04.md`; the whole runner is about 3 hours on a quiet machine and this one was shared | `node tools/t0/run_suites.mjs --r1-dist release/R1h/dist --no-red --no-network` (with `T0_CHROME`, `T0_TILE_CAP=3000`) |
| `r1.perf*`, `perf.*`, `r1.anim` B11 | not run | timing suites: need an empty machine and a real GPU (`bench.sh --timing`) | the owner's machine |
| `tests/governance/gates/test_q14_triage.py`, `tests/governance/test_claim_ledger.py` | killed (exit 137) | ENV (memory): each holds about 10 GB resident (the kernel log shows `oom-kill ... anon-rss:10005472kB` of one of them) on a 16 GB container shared with the other lanes; the file `tools/horde/memcap.py` records the same finding for the dense Q04 and Q05 gates. | an empty machine with 16 GB, or `bench.sh --timing` |
| `tests/governance/realize-inputs.test.mjs` | red here (12 of 18), case 7 alone passes in the main checkout; the whole file was still running there when this report was written | ENV of the worktree: six digest cases build scratch copies of the tree under `tmp/realize/`; in this worktree `tmp` is a symlink to the main checkout's `tmp`, and the scratch copy's `check.mjs --digests` prints nothing (`Unexpected end of JSON input`). Run in the main checkout, case 7 passes | run the file in a full checkout (`node --test tests/governance/realize-inputs.test.mjs`) |
| `static.selftest` (`tests/t0/build_selftest.py`), `static.determinism`, `static.controls`, `r1.seo`, `r1.wtpeer`, `r1.ztail`, `r1.polish` and the rest of the `static.*` browser-free runner suites | not reached | queued behind other lanes' heavy jobs on the two shared slots for hours (the first of them had waited 80 minutes for a slot when this report was written) | `node tools/t0/run_suites.mjs --r1-dist release/R1h/dist --no-red --no-network --only static,r1.seo,r1.wtpeer,r1.ztail,r1.polish` |
| `tools/bt/acw/selftest_render.py`, `tools/b1863/test_pm.py`, `test_synth.py`, `tools/bt/photomatch/skyline_test.py`, `docs/basemap1863/maps/tools/tm_test.py`, `modern/scripts/inpaint_test.py` | no result | not suites (see the table above) | nothing to close; rename them so a runner does not pick them up |


## What only a real device or a real GPU can run

* **Real GPU**: `tools/accept/real_gpu_kit.mjs` (GPU-01 to GPU-26: hardware renderer, WebGPU adapter, 14 shots on WebGL2 and WebGPU, frame time against `tools/accept/thresholds.json`, Q10 night numbers); the Battle Theatre browser specs `perf.spec`, `leak.spec`, `night-sweep.spec`, `structures3d.spec`, `real.spec`, `scrub.spec`, `arrival.spec`, `casualties.spec`, `q23-frames.spec`, `holding-strip.spec` (a frame takes 3 to 5 s under SwiftShader with the full layer: `arrival.spec` did not finish in 1,500 s; nothing about speed is evidence here, see `docs/accept/SOFTWARE-GL-REVIEW-2026-12-24.md`); the timing suites `r1.perf2`, `r1.perf4`, `r1.perf5`, `r1.perf6`, `perf.*`, `r1.anim` T0-ANIM-B11 (each needs `tools/horde/bench.sh --timing`, an empty machine and a real GPU; measured at load 10 to 14 they would be noise); `PHOTOMATCH_RENDER=1` (SwiftShader determinism of the photo-match render).
* **Windows**: the candidate guide PDFs (`candidates/user-guide/*.pdf`: the gate `fonts_embedded` fails with this machine's fonts; they are regenerated on the Windows machine with `COPY_CHROME` set and `node tools/guide/build-guide.mjs`, and until then their text is older than their HTML by the two edits of DEC-REGRESS-3 and the Esc order), the Windows zip behaviour beyond `tools/release/windows_zip_audit.py`.
* **Real devices and other browsers**: iOS/WebKit, Firefox, Samsung Internet, real touch, safe-area insets (`tests/t0/journeys-manual.md`); a real mouse on the live site; a screen reader; Lighthouse (there is no runner in the repository).
* **A network that can reach Google**: `walkguard.*` WG-12 (the real Street View embed; `www.google.com` and `www.gstatic.com` are refused by this session's proxy), the deploy-preview host check of `prod-probe` (`*.netlify.app` does not resolve here).
* **An owner**: the real pyramid of the Windows build (`v1-65d491b8`), the page images behind the six `AI` names, the tier vocabulary for a published work known only from transcriptions (VERIFY-W13), the register update lines of the seven `must_change` readers, W12's MRCC cache.

## Regression against the published build

`node tests/t0/prod-probe.mjs --base https://gettysburginteractivemap.com --train legacy` (read-only HTTP, no browser) on 2026-12-24: 9 pass, 0 FAIL, 14 known-red (not yet due), 2 ERROR that are this network (the default `*.netlify.app` host does not resolve), 2 skipped; `ops/headers-probe.mjs --profile baseline`: 18 of 19 as expected, 0 unexpected. Production still serves the baseline (the 2026-09-30 build, deploy 6abd6d62). The candidate against the baseline is the job of `static.verify`, `baseline.drift` and the walkthrough guard, in the T0 table.

## How to run it again

```
bash tools/horde/mkwt.sh <dir> && cd <dir> && git sparse-checkout add tests tools ops legacy src data-src baseline candidates deliver historian-src docs/accept docs/basemap1863 docs/release docs/battle-theatre/{app,terrain,rosters,audio,assets,drill,environment,fidelity,life,medical,sim,town,render,structures} docs/{data,decisions,facts,guide,historian,plan,time}
git archive HEAD docs/pitch/PITCH.md | tar -x            # the one pitch file the copy tests read
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci                 # the repository's own dependencies
python tools/t0/base1863/stage_assets.py --out <stage>    # 3 minutes; copy <stage>/tiles1863 to tools/t0/overlay/R1d/tiles1863
python tools/t0/build.py --all                            # release/R0..R1h
T0_CHROME=/usr/bin/google-chrome T0_TILE_CAP=3000 bash tools/horde/bench.sh node tools/t0/run_suites.mjs --r1-dist release/R1h/dist --no-red --no-network
node --test <each file of tests/**, docs/battle-theatre/app/tests/*.test.mjs>;  python3 -m pytest <each tests/governance/**/test_*.py>
```
