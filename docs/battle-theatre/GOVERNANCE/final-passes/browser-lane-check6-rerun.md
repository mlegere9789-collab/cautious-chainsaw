# Acceptance pass 2: DEFECTS (incomplete)

Started 2027-01-02T00:47:01.348Z, finished 2027-01-02T01:10:46.538Z.

| | |
|---|---|
| Candidate | `deliver/gettysburg-R1h-69b0ea3c-copyfix-PRODUCTION.zip` (zip) |
| Candidate SHA-256 | `7e9d668d5f935b9dd4ddf12f644cb1b74044ed36abfc8c92d29a0d749137ed6f` |
| Tree digest (sha256 of path+hash list) | `0570b33d8c4bdc99df31a2e6aab24304a8794d701d193865ce52c12134ff8808` |
| Files | 2013 |
| Baseline (published build) | `baseline/dist` |
| Harness digest | `44b9f5dab58776cdff50b07a475dd75aece6f04f5a963ed9ff5591df96a3f1a9` (45 files) |
| Node / Python | v22.24.0 / Python 3.13.18 |
| Chrome | n/a |
| Playwright-core / axe-core | 1.63.0 / 4.13.0 |
| OS / CPU | Linux 6.18.44-fc-v5796 x64; 4 x Intel(R) Xeon(R) Processor @ 2.10GHz; 17 GB |
| Repo HEAD | b1e149371b13bbb0c619f6428d2b4a184515695b |
| Mapbox tile requests | 0 of cap 20000 (cap-blocked 0) |
| Soak | 120 s |
| Load average (1 min) | 4.95 at the start, 6.47 at the end of the pass |

A pass is CLEAN only if all eight checks RAN and found zero defects. A check that did not run is never a pass.

## Summary

| # | Check | Status | Defects | Notes | Time | Load (1 min) start > end |
|---|---|---|---|---|---|---|
| 6 | Accuracy (verify_release + test subset) | RAN, DEFECTS | 7 | 2 | 1424 s | 4.87>6.47 |

## Check 6: Accuracy (verify_release + test subset)

Status: **RAN**. Defects: 7. Notes: 2.

Commands:

- `/opt/node22/bin/node tools/t0/verify_release.mjs --train R1h --release-dir <scratch>/release-dir --port 9000 --json /tmp/claude-0/s/201895248362/scratchpad/run-c6/pass-2-artifacts/verify_release.json` -> exit 0 in 0.5 s, load 4.87>4.87 (candidate bytes substituted for release/R1h/dist)
- `node tests/t0/r0.mjs --dist <candidate>` -> exit 0 in 48.8 s, load 4.87>3.96 (r0-acceptance: 12/13 passed, 1 skipped|r0-acceptance|12|13|1|)
- `node tests/t0/journeys-desktop.spec.mjs --dist <candidate>` -> exit 1 in 233.8 s, load 3.96>4.18 (journeys-desktop: 40/41 passed, 1 FAILED|journeys-desktop|40|41||1)
- `node tests/t0/deeplinks.spec.mjs --dist <candidate>` -> exit 0 in 183.1 s, load 4.18>6.65 (deeplinks: 12/12 passed|deeplinks|12|12||)
- `node tests/t0/desktop-fixes.spec.mjs --dist <candidate>` -> exit 0 in 112.1 s, load 6.65>4.83 (desktop-fixes: 10/10 passed|desktop-fixes|10|10||)
- `node tests/t0/walkthrough-guard.spec.mjs --dist <candidate>` -> exit 1 in 141.4 s, load 4.83>4.73 (walkthrough-guard: 16/18 passed, 1 skipped, 1 FAILED|walkthrough-guard|16|18|1|1)
- `node tests/t0/copy.spec.mjs --dist <candidate>` -> exit 0 in 51.8 s, load 4.73>4.39 (copy-truthful-subset: 4/4 passed|copy-truthful-subset|4|4||)
- `node tests/t0/acc.spec.mjs --dist <candidate>` -> exit 0 in 7.9 s, load 4.39>4.02 (acc: 6/6 passed|acc|6|6||)
- `node tests/t0/headers.spec.mjs --dist <candidate> --no-browser` -> exit 0 in 10.9 s, load 4.02>4.16 (headers: 14/18 passed, 4 skipped|headers|14|18|4|)
- `node tests/t0/pages-maps.spec.mjs --dist <candidate>` -> exit 0 in 82.3 s, load 4.16>4.34 (T0-PG (map pages, og/manifest): 34/34 passed|T0-PG (map pages, og/manifest)|34|34||)
- `node tests/t0/perf-fixes.spec.mjs --dist <candidate>` -> exit 0 in 41.9 s, load 4.34>4.36 (perf-fixes: 9/10 passed, 1 skipped|perf-fixes|9|10|1|)
- `node tests/t0/pages-core.spec.mjs --dist <candidate>` -> exit 0 in 319.9 s, load 4.36>3.08 (pages-core: 28/28 passed|pages-core|28|28||)
- `node tools/data/manifest.mjs verify` -> exit 0 in 0.1 s, load 3.08>3.08
- `node tools/data/validate.mjs` -> exit 0 in 3.4 s, load 3.08>3.15
- `node tools/data/unit_registry.mjs --check` -> exit 0 in 0.2 s, load 3.15>3.15
- `node tools/data/facts.mjs --check` -> exit 0 in 3.3 s, load 3.15>3.14
- `node tools/data/rights_audit.mjs --check` -> exit 1 in 3.6 s, load 3.14>3.13
- `node --test tests/data/*.test.mjs` -> exit 1 in 108.4 s, load 3.13>4.95
- `node tools/time/build.mjs --check` -> exit 0 in 0.6 s, load 4.95>4.95
- `node tools/time/validate.mjs --check` -> exit 1 in 1.1 s, load 4.95>4.79
- `node tools/time/surfaces.mjs --check` -> exit 0 in 4.6 s, load 4.79>4.79
- `node --test tests/time/*.test.mjs` -> exit 1 in 59.0 s, load 4.79>6.34
- `node --test tests/historian/*.test.mjs` -> exit 1 in 5.0 s, load 6.34>6.47

Metrics:

```json
{
 "train": "R1h",
 "candidateEqualsBuiltDist": true,
 "subsetNote": "fast subset only; use --full for tools/t0/run_suites.mjs"
}
```

Defects by code: suite-failed x7

| code | where | detail |
|---|---|---|
| suite-failed | journeys-desktop | exit 1; journeys-desktop: 40/41 passed, 1 FAILED\|journeys-desktop\|40\|41\|\|1; FAIL  T0-J3        J3 pan by real mouse drag, wheel zoom, pinch zoom (CDP touch): camera changes each time (X4) |
| suite-failed | walkthrough-guard | exit 1; walkthrough-guard: 16/18 passed, 1 skipped, 1 FAILED\|walkthrough-guard\|16\|18\|1\|1; FAIL  T0-WG-12     one run with real Mapbox tiles and the REAL Google Street View embed: the first-party console stays clean (known third-party Google noise is listed, not ignored silently) |
| suite-failed | data-check: tools/data/rights_audit.mjs --check | exit 1: STALE: docs/data/rights-audit.md (run node tools/data/rights_audit.mjs)  |
| suite-failed | data-test: --test tests/data/*.test.mjs | exit 1: ...rd) a truncated JSON file on disk is reported by S001 through the real loader (the seeded S001 test injects .error by hand)   ---   duration_ms: 291.616514   type: 'test'   ... # Subtest: VQ-14 (guard) two edits to the same value are refused as overlapping ok 207 - VQ-14 (guard) two edits |
| suite-failed | time-check: tools/time/validate.mjs --check | exit 1: ...er/tools/time/validate.mjs:18:13     at ModuleJob.run (node:internal/modules/esm/module_job:343:25)     at process.processTicksAndRejections (node:internal/process/task_queues:103:5)     at async onImport.tracePromise.__proto__ (node:internal/modules/esm/loader:681:26)     at async asyncR |
| suite-failed | time-test: --test tests/time/*.test.mjs | exit 1: ...time/verify-time-module.test.mjs:94:52)     SuiteContext.<anonymous> (file:///home/user/wt-browser/tests/time/verify-time-module.test.mjs:95:16)     Suite.runInAsyncScope (node:async_hooks:214:14)     Suite.createBuild (node:internal/test_runner/test:1402:13)     new Suite (node:internal/ |
| suite-failed | historian-test: --test tests/historian/*.test.mjs | exit 1: ...he page it starts on ("610 N. C., Both officers and men behaved...") ok 220 - VI-TX-5 a passage does not begin with the page number and running head of the page it starts on ("610 N. C., Both officers and men behaved...") # SKIP SKIPPED LOUDLY: historian-src/raw/or27 is not built here; ru |

<details><summary>Notes (information, not defects)</summary>

- subset @ -: ran 16 suites; NOT in the subset: a11y.spec; pages-fixes.spec; mobile-matrix.spec / mobile-fixes.spec; red-first proofs and build self-tests (see accuracy_subset.json for why)
- claims @ -: Passing these suites shows the machinery is consistent with its own expectations; it does not prove the historical anchors are correct (that needs the named reviewer).

</details>

Raw outputs: the machine-readable `raw` sections of the JSON file of this pass, and the files in `pass-2-artifacts/` (screenshots, diffs, tool output).
