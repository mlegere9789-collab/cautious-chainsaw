# Final-acceptance pass 1: DEFECTS

Candidate `deliver/gettysburg-R1h-69b0ea3c-PRODUCTION.zip` sha256 `0e53784e2607f15ca4f6527d64ef149ee4b020d392353256cccc840aab9b22a5`. Consecutive clean passes after this one: **0 of 8**.

A pass is CLEAN only if every item PASSES; a DEFECT or a NOT-RUN part sets the counter to 0. This file records what ran and what did not; it is not a claim of zero errors.

| Item | Status | Defects | Parts not run |
|---|---|---|---|
| P0 Governance integrity (gates never edited or lowered) | PASS | 0 | 0 |
| 1 Candidate identity | NOT-RUN | 0 | 1 |
| 2 Static hygiene (local half) | NOT-RUN | 0 | 1 |
| 3 Regression vs published build (static half) | DEFECT | 181 | 1 |
| 4 Input matrix, desktop and phone | NOT-RUN | 0 | 1 |
| 5 Performance and 10-minute soak | NOT-RUN | 0 | 1 |
| 6 Accuracy (data checks, suites, clock oracle) | NOT-RUN | 0 | 1 |
| 7 Visual QA at 360-1920 | NOT-RUN | 0 | 1 |
| 8 Copy audit (local half) | NOT-RUN | 0 | 1 |
| T Tutorial PDF built, byte-stable and metadata-clean | NOT-RUN | 0 | 1 |

## P0 Governance integrity (gates never edited or lowered): PASS
- note: gate verdicts themselves are not judged here: a FAIL in gate_results is the project state, listed in REQUIREMENTS-STATUS.md; the Section Z milestone claim needs the gates run

## 1 Candidate identity: NOT-RUN
- NOT RUN: rebuild from source with the deterministic packer (tools/ship/pack_zip.py) and hash comparison: pass --rebuilt-zip <zip packed in a clean checkout>

## 2 Static hygiene (local half): NOT-RUN
- NOT RUN: console errors/warnings on load, failed requests, JS parse and unresolved globals, service-worker install/update path: browser check 2 of run_pass.mjs (import with --browser-pass)
- note: 26 html pages parsed

## 3 Regression vs published build (static half): DEFECT
- DEFECT `data-regressed` data/casualty_apportionment.json: /notable_intensity_notes/highest_single_regiment_rate: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[4]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[5]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[6]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[11]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[12]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[13]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[15]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[18]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[19]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[23]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[25]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[26]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[28]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[29]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[30]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[32]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[33]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[34]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[35]/flag: key removed
- DEFECT `data-regressed` data/chronology_day1.json: /events[41]/narrative: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events: array shrank 49 -> 46
- DEFECT `data-regressed` data/chronology_day2.json: /events[3]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[5]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[7]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[8]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[13]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[14]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[15]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[16]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[17]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[18]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[19]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[20]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[24]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[25]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[26]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[27]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[28]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[29]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[30]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[31]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[32]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[35]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[39]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[41]/flag: key removed
- DEFECT `data-regressed` data/chronology_day2.json: /events[44]/units_involved: array shrank 3 -> 2
- DEFECT `data-regressed` data/chronology_day2.json: /events[45]/narrative: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[0]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[2]/units_involved: array shrank 2 -> 1
- DEFECT `data-regressed` data/chronology_day3.json: /events[2]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[5]/units_involved: array shrank 4 -> 2
- DEFECT `data-regressed` data/chronology_day3.json: /events[7]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[10]/narrative: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[11]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[12]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[19]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[21]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[23]/flag: key removed
- DEFECT `data-regressed` data/chronology_day3.json: /events[26]/flag: key removed
- NOT RUN: routes/features/screenshot and text diffs against the published build: browser check 3 of run_pass.mjs
- note: 9 waived by tools/accept/regression_waivers.json (read only); 1897 files only in the candidate

## 4 Input matrix, desktop and phone: NOT-RUN
- NOT RUN: every control/key/drag/wheel/pinch with latency: browser check 4 (run_pass.mjs), plus real phones are not covered

## 5 Performance and 10-minute soak: NOT-RUN
- NOT RUN: Lighthouse-style metrics, frame time at 1x/4x, 10-minute soak: browser check 5 (run_pass.mjs); GPU frame times need real_gpu_kit

## 6 Accuracy (data checks, suites, clock oracle): NOT-RUN
- NOT RUN: tools/t0/run_suites.mjs, verify_release.mjs, clock oracle, monuments checks: browser/node check 6 (run_pass.mjs)

## 7 Visual QA at 360-1920: NOT-RUN
- NOT RUN: six widths, contrast, clipped text, layout shift: browser check 7 (run_pass.mjs)

## 8 Copy audit (local half): NOT-RUN
- NOT RUN: full byte-class copy audit (JS string literals via acorn, images EXIF/XMP, source maps, fonts, audio tags): tools/accept/copy_audit.mjs, check 8 of run_pass.mjs (import with --browser-pass)

## T Tutorial PDF built, byte-stable and metadata-clean: NOT-RUN
- NOT RUN: that the tutorial text matches every changed control, screen and feature of the candidate (page-by-page read against the shipped UI, current screenshots, links click-tested, accessibility tags) needs a person or the browser lane
- note: 9 pages, sha256 def07763e9fed8341da97161a7b3679b18dada44f4754a75e7cecb6a37984d26

## Not covered by any pass

- real devices
- Safari and Firefox unless a browser pass states them
- human ear (audio), historian review
