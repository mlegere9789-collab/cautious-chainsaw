# Final-acceptance pass 3: DEFECTS

Candidate `deliver/gettysburg-R1h-69b0ea3c-tip0fd1064c-PRODUCTION.zip` sha256 `967a7f3524668adf9b4083c02d0e7882db82618ebbc15a9b4db2859bf96e78c9`. Consecutive clean passes after this one: **0 of 8**.

A pass is CLEAN only if every item PASSES; a DEFECT or a NOT-RUN part sets the counter to 0. This file records what ran and what did not; it is not a claim of zero errors.

| Item | Status | Defects | Parts not run |
|---|---|---|---|
| P0 Governance integrity (gates never edited or lowered) | PASS | 0 | 0 |
| 1 Candidate identity | DEFECT | 1 | 0 |
| 2 Static hygiene (local half) | DEFECT | 1 | 0 |
| 3 Regression vs published build (static half) | PASS | 0 | 0 |
| 4 Input matrix, desktop and phone | DEFECT | 1 | 0 |
| 5 Performance and 10-minute soak | DEFECT | 1 | 0 |
| 6 Accuracy (data checks, suites, clock oracle) | NOT-RUN | 0 | 1 |
| 7 Visual QA at 360-1920 | DEFECT | 1 | 0 |
| 8 Copy audit (local half) | PASS | 0 | 0 |
| T Tutorial PDF built, byte-stable and metadata-clean | NOT-RUN | 0 | 1 |

## P0 Governance integrity (gates never edited or lowered): PASS
- note: gate verdicts themselves are not judged here: a FAIL in gate_results is the project state, listed in REQUIREMENTS-STATUS.md; the Section Z milestone claim needs the gates run

## 1 Candidate identity: DEFECT
- DEFECT `hash-changed` /home/user/wt-pass3/deliver/gettysburg-R1h-69b0ea3c-tip0fd1064c-PRODUCTION.zip: 0e53784e2607f15ca4f6527d64ef149ee4b020d392353256cccc840aab9b22a5 in the previous pass, 967a7f3524668adf9b4083c02d0e7882db82618ebbc15a9b4db2859bf96e78c9 now

## 2 Static hygiene (local half): DEFECT
- DEFECT `browser-check` check 2: 8 defects in docs/battle-theatre/GOVERNANCE/final-passes/browser-lane-pass-3.json
- note: 26 html pages parsed

## 3 Regression vs published build (static half): PASS
- note: 190 waived by tools/accept/regression_waivers.json (read only); 1897 files only in the candidate

## 4 Input matrix, desktop and phone: DEFECT
- DEFECT `browser-check` check 4: 220 defects in docs/battle-theatre/GOVERNANCE/final-passes/browser-lane-pass-3.json

## 5 Performance and 10-minute soak: DEFECT
- DEFECT `browser-check` check 5: 105 defects in docs/battle-theatre/GOVERNANCE/final-passes/browser-lane-pass-3.json

## 6 Accuracy (data checks, suites, clock oracle): NOT-RUN
- NOT RUN: tools/t0/run_suites.mjs, verify_release.mjs, clock oracle, monuments checks: browser/node check 6 (run_pass.mjs)

## 7 Visual QA at 360-1920: DEFECT
- DEFECT `browser-check` check 7: 24 defects in docs/battle-theatre/GOVERNANCE/final-passes/browser-lane-pass-3.json

## 8 Copy audit (local half): PASS

## T Tutorial PDF built, byte-stable and metadata-clean: NOT-RUN
- NOT RUN: that the tutorial text matches every changed control, screen and feature of the candidate (page-by-page read against the shipped UI, current screenshots, links click-tested, accessibility tags) needs a person or the browser lane
- note: 21 pages, sha256 e95fed568a87e1d2db2f36a694b44b345cfe78138714a627cc4b78b94c45c0f9

## Not covered by any pass

- real devices
- Safari and Firefox unless a browser pass states them
- human ear (audio), historian review
