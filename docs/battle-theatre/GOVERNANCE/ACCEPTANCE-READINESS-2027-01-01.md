# Acceptance readiness, 1 January 2027 (what FINAL-ACCEPTANCE.md items are true today)

Nothing here is a milestone claim. No acceptance pass has been recorded (`final-passes/state.json` is absent; `python3 tools/accept/accept_checklist.py --status` prints "consecutive clean: 0 of 8; passes recorded: 0; candidate None"). Gate files were read, never edited. Every line below is either a command that was run for this file, or a pointer to a file that says it.

## What was run for this file (tree a0325ce5, memory-limited lane)

| Command | Result, exactly as reported |
|---|---|
| `python3 tools/accept/tutorial_pdf_check.py --out <scratch>/T.pdf` (before the builder change below) | CLEAN, 0 defects, 9 pages, 107,126 bytes (built twice, byte-identical; Info, XMP, text, links, fonts audited; fonts embedded). |
| `node tools/accept/copy_audit.mjs` and `python3 -I tools/bt/copy_audit.py --dist` on that PDF alone | 1 and 2 blocking hits: the word-boundary rule "AI" and the "QC8/QC9" sweep matched letter runs inside the PDF's ASCII85 text-encoded streams. The decoded text, metadata and fonts were clean (previous row); these were coincidences in encoded bytes, not wording. |
| Builder change `tools/bt/tutorial_pdf.py`: `rl_config.useA85 = 0` (binary Flate streams). Rebuilt with `tutorial_pdf_check.py` | CLEAN, 0 defects, 9 pages, 101,572 bytes; the same two audits on the rebuilt PDF: 0 blocking. No PDF is committed (the tool writes `deliver/Battle-Theatre-Tutorial.pdf`, which is not tracked), so nothing is stale on disk; `tutorial_pdf.py` has no staleness test of its own, it rebuilds from `TUTORIAL.md` every time. Text of `TUTORIAL.md` unchanged. |
| `NODE_OPTIONS=--max-old-space-size=2800 python3 -I tools/bt/copy_audit.py --pack` | 295 files scanned; **0 blocking**, 235 allowed. (With a 2 GB heap the packer runs out of memory; 2.8 GB works.) |
| `python3 tools/accept/req_status.py --check` / regenerate | "REQUIREMENTS-STATUS.md is current"; regeneration left the file byte-identical ("unchanged"). It still reads the committed `gate_results`, which do not include the 1 January gate run (those result files stay in the run's private worktree). |
| `python3 tools/bt/check_governance.py` | exit 0, ok true; 969 sub-requirements, passing 0, all linked to an open register entry; timeline 23 of 691 rows verified, the rest `seeded_unverified`. |
| `python3 tools/accept/regress_static.py --baseline baseline/dist --candidate deliver/bt-staging/dist` | exit 1: **135 defects**, 9 waived, 200 additions. Every defect is a published main-site file or route (404, aftermath, ar, camera, compare, dashboard, the `data/density_*` files, bundles) that the candidate does not have. The only local candidate is the Battle Theatre staging dist (`deliver/bt-staging`, version 376bfc11), which by design does not carry the main site (`COPY-AUDIT.md`). **This is the wrong candidate, not a measured regression of a release build.** |
| `python3 tools/accept/accept_checklist.py --candidate <zip of bt-staging/dist> --baseline baseline/dist --tutorial-pdf <T.pdf> --out-dir <scratch>` (scratch state, not written to the repo) | Pass 1 DEFECTS, 135, counter 0/8. Item P0 governance integrity PASS; item 3 DEFECT (the 135 above); items 1, 2, 4, 5, 6, 7, 8 and T NOT-RUN. The T item stayed NOT-RUN because its text-against-shipped-UI part needs a person or the browser lane. Without a candidate file the runner reports 1 defect. |

No release candidate zip exists in the repository (only `.sha256` and `.files.tsv` records of earlier R1c-R1g zips under `deliver/`), so the local lane cannot be run on a real candidate today.

## FINAL-ACCEPTANCE.md item by item

| Item | State today | Basis |
|---|---|---|
| The 8 fresh consecutive clean passes | **Not done: 0 of 8.** Blocked by: no candidate zip; browser lane not run; open gate FAILs below. | `final-passes/README.md`; `accept_checklist.py --status` |
| Pass item 1, deterministic zip, identical hash between passes | **Not done.** Needs a built train, `tools/ship/pack_zip.py` run twice from clean checkouts, `--rebuilt-zip`. Not run here (heavy build, no kit_verified build allowed). | `final-passes/README.md` release spec |
| 2, static hygiene: local half (links, assets, JSON, `_headers`) | **Not run** (no candidate). Browser half (console, network, service worker) not run; needs Chrome on a real machine. | `tools/accept/checks/c2_hygiene.mjs`; accept_checklist item 2 NOT-RUN |
| 3, regression against published 6abd6d62 | **Not done.** Static half ran on the wrong candidate (135 defects, see above); it must be re-run on a real candidate. Browser half (`c3_regression.mjs`) and the owner-run production probe not run. Virtual Walkthrough and Monuments are inside this comparison. | `regress_static.py` output above |
| 4, input matrix, desktop and phone, latency | **Not run.** Needs browser lane. Human-only parts: real devices (none exist). | `c4_input.mjs`; `BROWSER-VERIFICATION-LIST-*.md` |
| 5, performance, 1x/4x frame time, 10-min soak | **Not run; and blocked by the open real-GPU look.** Q10 (sky spec, SwiftShader) PASS 7 of 7, but the real-GPU look is open. | `c5_perf.mjs`; `GATE-RUN-2027-01-01.md` |
| 6, accuracy: site data checks, suites, clock oracle, monuments | **Partly measured, not passing.** Gate verdicts of the 1 January run: Q06 PASS (16,245 items: PASS 16,222, N/A 23); Q05 FAIL (3 FAIL, 16 BLOCKED-INPUT); Q04 FAIL (1); Q03 FAIL (3 FAIL, 1 NOT-RUN, 3 BLOCKED-INPUT); Q23 INCOMPLETE (2 NOT-RUN). Plain scratch runs: Q01 FAIL 126, Q02 FAIL 160, Q14 FAIL 7, Q19 FAIL 114, Q20 FAIL 35. The node suites of `tools/t0/run_suites.mjs` and `verify_release.mjs` were not run for this file. The latest diagnosis of pre-existing red tests is `DEC-TEST-RED-1` (two real defects left open, per its commit). Nothing here says "zero errors". | `GATE-RUN-2027-01-01.md`; `gate_results/*.json` in the committed tree are older than that run (Q06 still shows FAIL (incomplete) there) |
| 7, visual QA at 360-1920 widths | **Not run; partly human-only** (design polish judgement, contrast review on real displays). | `c7_visual.mjs` |
| 8, copy audit, zip level | **Not run on a release zip** (none). Measured on the Battle Theatre shell: `copy_audit.py --pack` 0 blocking. The byte-class audit `tools/accept/copy_audit.mjs` on a release candidate is not run. | `COPY-AUDIT.md`; run above |
| Copy rules: owner-confirm markers not visible; DEC-006 label not shown | Tutorial source scanned clean by `tutorial_pdf_check.py`; shell pack audit 0 blocking. Release-wide check not run. | above |
| Tutorial PDF, rebuilt from `TUTORIAL.md`, metadata clean, fonts embedded | **Built and audited: CLEAN** (9 pages, byte-stable across two builds, Author/Creator/Producer "Gettysburg Interactive Map", no tool names, 4 fonts embedded, 0 blocking hits in both copy audits). | `tools/accept/tutorial_pdf_check.py` run above |
| Tutorial PDF, text matches the shipped UI, screenshots current, links click-tested, accessible tags | **Not done; human or browser-lane.** Checked with pypdf: 0 images, no StructTreeRoot (no accessibility tags), no /Lang; these are open. | `final-passes/README.md` release spec, item 4 |
| Regression against the published build: "nothing is worse" | **Not established** (see item 3). | |
| Hard stop: nothing is "done" while any pass finds a defect | In force. No handover is possible today. | |
| The log states what was not run (no real devices, Safari/Firefox, human ear, historian review) | All of those are not run. | |

## What blocks, in order
1. **Gate verdicts** (measured, `GATE-RUN-2027-01-01.md`): Q05, Q04, Q03 FAIL; Q23 INCOMPLETE; Q01, Q02, Q14, Q19, Q20 FAIL on the scratch runs; the other gates have no result file. Four staged gate changes are not applied and need the owner's go-ahead by the gate record (Q03.6 `never_on_field`, Q04 restriction `samples`, Q05.5 vehicle range, Q03.1 first-day dress); this file does not apply them.
2. **No candidate zip**, so the local lane and the browser lane have nothing to run on.
3. **Human-only or real-machine**: real-GPU look, audio by ear, ground audit (Q03.4), real devices, Safari and Firefox, owner publishing (drag-and-drop) and the production probe.
4. Sub-requirements: 0 of 969 pass; all linked to open register entries (`REQUIREMENTS-STATUS.md`).
