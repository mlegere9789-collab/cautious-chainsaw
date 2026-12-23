# Adoption of the rebuilt 1863 base-map pyramid, 2026-12-24 (DEC-TILES-ADOPT-1)

Scope: the tile pyramid under `/tiles1863/`, as shipped by the R1h train, and the packers and the audit that guard its name. Nothing was deployed or published, nothing was written to `deliver/`, the Netlify account was not touched. The zips below are throw-away packs in a git-ignored scratch folder.

## The rule and why

`/tiles1863/*` is `Cache-Control: public, max-age=31536000, immutable` (`_headers`, written by `tools/t0/base1863/config_hook.mjs`). That is safe only because every directory is named after the hash of its own files: `stage_assets.py` names its output `v1-` + the first 8 hex of the sha256 of the sorted lines `path sha256` of every file but `index.json`. A name must therefore never carry other bytes than the ones it was minted for.

Two pyramids exist and they are not the same:

| Name | What it is | Where its bytes are |
|---|---|---|
| `v1-65d491b8` | the pyramid of the owner's Windows build (trains R1d to R1g) | only on the owner's machine; here only its file list (`deliver/gettysburg-R1d..R1f-*.zip.files.tsv`: path, bytes, sha256) |
| `v1-22e20fb7` | the pyramid this repository builds with `stage_assets.py` from committed sources | rebuilt here, deterministic; file list `docs/basemap1863/REBUILD-2026-12-24.pyramid-v1-22e20fb7.tsv` |

Against the Windows file list only 96 of 1,885 files are byte-identical (87 of them the blank transparent tile, 9 z16 copy tiles); 1,789 differ (`docs/basemap1863/REBUILD-2026-12-24.md` section 3). **This pyramid is not claimed to equal the Windows one and no accuracy figure is claimed for either.** The R1g pack and the first R1h audit pack put the rebuilt files in a directory named `v1-65d491b8` whose own `index.json` said `v1-22e20fb7`: an inconsistent name for different bytes. The live site answers 404 for `/tiles1863/v1-65d491b8/` (probe 2026-12-23), so no browser holds anything under either name.

Decision (DEC-TILES-ADOPT-1, `docs/battle-theatre/GOVERNANCE/decision_log.md`, reversible): the rebuilt pyramid ships under the name the stager computes from its bytes, `v1-22e20fb7`; `v1-65d491b8` stays the name of the Windows pyramid and is not in this pack.

## What changed (every reference to the old name decided)

Constants that had to follow the stager (now derived or refused, with tests):

| File | Before | Now |
|---|---|---|
| `tools/t0/patches/BASE1863@R1h.json` (new, 105 lines, sha256 `db6fed72...0345`) | R1h read `BASE1863.json`, which names `v1-65d491b8` (version, ground colour `#708a6e`, attribution and a 15-entry legend of the Windows pyramid) | train variant (the per-train rule `<GROUP>@<TRAIN>.json` of `t0build/patches.py`: replaces the group for R1h and later, R1d to R1g keep the registered file). Same 11 patch records; only the runtime patch `B63:engine+roads-data` and the description differ: `v1-22e20fb7`, ground `#6d886d`, the attribution of the stager's `index.json`, a 16-entry legend (class 14, the Stevens Run channel, is in the rebuilt provenance layer) |
| `tools/t0/base1863/build-base1863.mjs` | wrote only `patches-next/BASE1863.json` from the stage | `--dest <file>`; refuses a stage whose `VERSION`, `tiles1863/<dir>` and `index.json` version disagree; `--base <registered patch>` swaps only VER and CFG in the registered runtime and **proves** it (the registered runtime with its own VER and CFG text replaced must equal the runtime the generator builds now, byte for byte; no other registered patch may name the old version). Needed because the generator has moved on: its full output has 25 patches (the later page patches of the 2026-10-19 owner requirement), the registered files 11, and those 14 must not enter R1h through this change |
| `tools/release/windows_zip_audit.py` | `IMMUTABLE_DEFAULT = 'tiles1863/v1-65d491b8/'` (one literal name) | the immutable paths are every `tiles1863/<version>/` directory of the zip (and of the references), or the one `--immutable-prefix` names. New checks, all ERROR: `I-NAMECONTENT` (directory name is not the stager's hash of its files), `I-NAMEVERSION` and `I-TREEHASH` (were WARN), `I-STRAY` (a file no pyramid holds), `I-INDEX`. A path an earlier pack carried and this zip does not carry is INFO `I-ABSENT` (the name is unclaimed), not an error |
| `tools/ship/pack_zip.py` | no look at the tiles | `check_pyramids()` (same code as the audit) refuses to write a zip whose pyramid directory is not named after its content; prints one `pyramid ...` line per pyramid. Proved against the old stand-in dist (`tmp/winzip-audit/R1h/dist`): refused with `I-NAMECONTENT ... 'v1-65d491b8' ... gives 'v1-22e20fb7'`, exit 1, no zip |
| `tests/t0/base1863.spec.mjs` (T0-B63-04) | legend must have exactly 15 entries | the number of `classes` in the `index.json` of the pyramid in the tree (16 here) |

Historical records, left as they are: `tools/t0/patches/BASE1863.json`, `tools/t0/patches-next/BASE1863.json` (frozen trains R1d to R1g, still `v1-65d491b8`; `r1e_sync`, `r1f_sync`, `r1g_sync`, `r1h_sync --check` all say "in step"), `deliver/*.files.tsv` (the earlier packs: the references), `tools/horde/workflows/r1g-acceptance.mjs`, `docs/battle-theatre/GOVERNANCE/progress.md`, `horde/CAMPAIGN.md`, `horde/requests/all-network-hosts-2026-11-13.md`, `docs/basemap1863/verification/check7-photorealism-qa.md`, `docs/basemap1863/REBUILD-2026-12-24.*`, `docs/release/WINDOWS-ZIP-AUDIT-2026-12-24.md`, and the fixtures of `tests/release/test_windows_zip_audit.py` (which now build their pyramids with the real rule). `tools/t0/base1863/compare_pyramid.py` keeps `v1-65d491b8` as the default `--ref-prefix` on purpose (it is the reference it compares against; a comment says so). `tools/t0/BASE1863-README.md` and the plan items `VER-TILES` and `VER-HDR-11` (`docs/plan/STATUS/items-A.json`) are updated; `STATUS.md` and `backlog.json` were already stale before this change (`merge_status.py --check`) and were not regenerated, because regeneration in a partial checkout rewrites about 5,000 unrelated lines.

## Commands and results (Linux container, 4 vCPU; all outputs under `tmp/tiles-adopt-wt/final/` of the main checkout, git-ignored)

```
python3 tools/t0/base1863/stage_assets.py --out tmp/tiles-adopt-wt/final/stage                 # 149 s -> v1-22e20fb7, 1,885 files, 34,439,784 bytes
node tools/t0/base1863/build-base1863.mjs --stage tmp/tiles-adopt-wt/final/stage --dest <file> --base tools/t0/patches/BASE1863.json
                                                                                              # regenerates tools/t0/patches/BASE1863@R1h.json byte for byte (cmp)
python3 tools/t0/build.py --train R1h --out tmp/tiles-adopt-wt/final/R1h --overlay tmp/tiles-adopt-wt/final/overlay
                                                                                              # overlay = hard-linked copy of tools/t0/overlay + the stage's tiles1863; gate OK, release id 69b0ea3c
python3 tools/ship/pack_zip.py --dist tmp/tiles-adopt-wt/final/R1h/dist --out <PRODUCTION zip> [--staging for the noindex copy]
node tools/bt/pack_theatre.mjs --out tmp/tiles-adopt-wt/final/bt/dist --zip-dir tmp/tiles-adopt-wt/final/bt/zip
```

The stager ran four times (twice by the earlier agent, twice here, on two checkouts) and gave the same 1,885 files each time (the list equals `REBUILD-2026-12-24.pyramid-v1-22e20fb7.tsv` line for line). The R1h build was repeated and gave the same tree and the same zip hashes.

| Pack | Files | Bytes (zip) | sha256 |
|---|---:|---:|---|
| `gettysburg-R1h-PRODUCTION.zip` (release id 69b0ea3c, tree `02b3ab0d43b4...`, 44,572,610 bytes unpacked, 1,885 of 2,013 files and 34,439,784 bytes under `tiles1863/v1-22e20fb7/`, none under `v1-65d491b8/`) | 2013 | 39,744,144 | `0e53784e2607f15ca4f6527d64ef149ee4b020d392353256cccc840aab9b22a5` |
| `gettysburg-R1h-STAGING-noindex.zip` (differs in `_headers` only) | 2013 | 39,744,159 | `92971c673f1ce030fb12fb48b47c714b77b4845733721dd71d4da928e0329a80` |
| `gettysburg-BT-staging-19eeca98.zip` (Battle Theatre; carries no tiles) | 285 | 8,859,898 | `5a79bd360cb8aa4431885922166dbd1d9528d2291992a184ec667479288f9647` |

The earlier audit pack of the same train was release id 52cec836 with the stand-in under the old name; this one differs by the tile directory name, the `index.json` inside it and the runtime constants of the patch (and so the hashed asset names).

Audit (`python3 -I tools/release/windows_zip_audit.py`, with the R1d to R1g production and staging file lists as references, `--copy-audit`; BT also `--copy-audit-pack --tree`):

* production zip: PASS, 0 errors, 0 warnings; immutable path `tiles1863/v1-22e20fb7/`: name equals the stager's hash of its 1,884 files, `index.json` version and tree hash agree; against the four earlier packs the path `v1-65d491b8/` is `I-ABSENT` (INFO): this zip does not serve it. **The immutable-path check that failed in the first audit (1,789 files changed under one name) is clean.**
* staging zip: PASS, 0 errors, 0 warnings. Battle Theatre zip: PASS, 0 errors, 0 warnings (tracked tree 27,018 files, name rules clean).
* `python3 tools/bt/copy_audit.py --pack`: 0 blocking hits (285 files, 233 allowed); the zip's own `--zip` and `node tools/accept/copy_audit.mjs` on the site zip: 0 blocking (3 informational `_ops/` files).

Tests (this commit, in the worktree at origin/main-2hmypf `de641a7e`):

| Test | Result |
|---|---|
| `python3 -m pytest tests/release` | 56 passed (new: new pyramid under its own name next to the old one, stand-in under the old name fails with `I-IMMUTABLE`, `I-NAMECONTENT`, `I-NAMEVERSION`; stray file; missing index; `pack_zip.check_pyramids`; the version in `BASE1863@R1h.json` equals the version the stager rule gives for the committed 1,885-line list, and the frozen patch still names the other pyramid) |
| `python3 tools/ship/pack_zip.selftest.py` | 13 of 13 (new case 12: right name packs; stand-in name, changed tile and stray file refused) |
| `node --test tests/bt-pack/portable.test.mjs verify.test.mjs` | 36 of 36 |
| `node --test tests/bt-pack/pack.test.mjs` | 62 of 65; the 3 reds (9 left-out files, 12 file-like literals, 13 load census: `fx3d/TIERS.json`, `GAPS.json` asked by `scene-marks.mjs:12`) are in files this change does not touch and were red before it (the audit of 2026-12-24 reports the same) |
| `python3 tests/t0/build_selftest.py` | all passed |
| `node tests/t0/headers.spec.mjs --no-browser --dist <R1h dist>` | 14 passed, 4 skipped (no browser by flag), 0 failed; **HDR-11 now passes in the container** (`content-addressed immutable directories: tiles1863/v1-22e20fb7`); it was red on the stand-in |
| `node tests/t0/base1863.spec.mjs --dist <R1h dist> --control <R1c dist>` (real Chrome headless, `--no-sandbox` wrapper; the tile loader, the toggle, the service worker, offline, immutable class) | 11 of 12: T0-B63-01 to 03, 05 to 11 and X pass (T0-B63-11 passes in the container too: it was red on the stand-in). T0-B63-04 reaches and passes its legend assertion (16 entries) and then stops because `@axe-core/playwright` is not installed in this container (`ERR_MODULE_NOT_FOUND`); the same stop occurs on the old R1h dist, so it is the container, not the pyramid. T0-B63-07 (units canvas) failed in the first full run and passed in the two repeats and in the last full run; its cause was not isolated |
| `python3 tools/bt/check_governance.py` | ok |
| `tests/governance` | not run to the end (very long); `test_readers.py::test_existing_resolutions_cover_computed_list` fails with and without this change |

Not checked here: extraction by Explorer/7-Zip on Windows, a real drag-and-drop upload, and the browser tests of the headers suite (HDR-20 to HDR-22) and T0-B63-04's accessibility part, which need a machine with those tools.

## What the owner does

Publish the R1h zip by drag and drop (production: `gettysburg-R1h-PRODUCTION.zip`; to try it first on the throw-away staging site: the `STAGING-noindex` zip). Nothing else is needed for the tiles: no pyramid has to be supplied, nothing is renamed, `v1-65d491b8` is not touched. Before the real release the usual end-of-mission acceptance (`docs/battle-theatre/GOVERNANCE/FINAL-ACCEPTANCE.md`) still applies to the R1h build as a whole: it is not run by this change.

If the owner ever wants the Windows pyramid instead: pack on the Windows machine with `tools/t0/patches/BASE1863.json` (R1g or an earlier train); `pack_zip.py` and the audit then check that its directory name is the hash of its files (the file list of R1d to R1f says it is). Never ship the two under one name.

Reversal: remove `tools/t0/patches/BASE1863@R1h.json`; R1h then reads `BASE1863.json` again and expects the Windows pyramid under `v1-65d491b8`, which this container cannot supply (the packer refuses the stand-in).
