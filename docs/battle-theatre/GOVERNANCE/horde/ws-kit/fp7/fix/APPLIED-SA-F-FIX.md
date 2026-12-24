# FP7 scan-apply lane SA, batch F, fix pass (Haskell, Bruce): applied

Input: the second reader's two findings on lines of APPLIED-SA-F (army-hq:0136, us-2c-2d3d:0354). Both lines were re-read on the held scans at 300 dpi (battleofgettysbu01hask.pdf pdf pages 100, 101 and 86; twentiethregimen00bruc.pdf pdf page 23; pages viewed in full, text lines cropped). Record: this file, `APPLIED-SA-F-FIX.jsonl` (4 re-read rows), `CHANGED-IDS-SA-F-FIX.json`. Decisions: DEC-SCANAPPLY2-F-FIX-HASKELLMARKS, -F-FIX-BRUCEEXCHANGE. Base: origin/main-2hmypf at 4495c2c5.

| finding | confirmed on the print | fix |
|---|---|---|
| army-hq:0136 note under-describes the punctuation divergence | confirmed: p. 84 prints 'asylums; and there they gathered in numbers, a great army: a mutilated, bruised mass of humanity'; the quote has 'asylums, and there they gathered, in numbers a great army, a mutilated' | the note names all four marks (semicolon/comma after 'asylums', added comma after 'gathered', dropped comma after 'numbers', colon/comma after 'army'); no word differs; quote unchanged |
| us-2c-2d3d:0354 value.exchange asserts 'before the orders of 2 September' | confirmed: p. 9 prints the exchange sentence after the 30 August presentation and in the paragraph before 'On September 2 we received orders'; no sentence says the exchange came before the orders | value.exchange says 'soon afterwards' after the presentation, text order only, no date printed, the print does not say it came before 2 September; also shortened under the checker's 300-character limit |

Probe (same source, same defect): army-hq:0135 (p. 85: the reprint's comma after 'surgeons' is not in the print; the note's wording was ambiguous, now explicit) and us-2c-1d:0265 (p. 70: the note named the capitals only; the missing comma after 'corps' is now named). No other line cites HASKELL-1908 (probe by source id) and no other line of us-2c-2d3d carries the 'before the orders of 2 September' text (grep).

Rejected: none. No quote, tier, page, value figure or as_of changed; no image_read added (no digit, ordinal, number word or name corrected), so no CROPTOKENS entry and nothing for --verify-images.

## Checks (one at a time, on the worktree)
kit_evidence_check.py army-hq, us-2c-1d, us-2c-2d3d with --coverage --require-complete: 0 errors each; --strict: 0 errors each; kit_evidence_selftest.py: 666 checks, 0 failed; check_governance.py: ok true (check_report.json restored); pytest test_kit_evidence_qc26a.py and test_kit_evidence_qc27a.py: 52 passed.
