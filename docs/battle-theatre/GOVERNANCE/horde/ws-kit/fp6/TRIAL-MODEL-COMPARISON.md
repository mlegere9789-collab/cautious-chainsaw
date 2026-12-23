# Fable against Sonnet on two FP6 first-reader batches (2026-12-23)

Question from the owner: would Fable do this job faster than Sonnet? Measured, not guessed: the same two batches (b013: 68 OR27-2 organization-table lines, b007: 68 OR27-1 organization-table lines) were read blind by a Fable agent (prompt and rules identical, no access to any earlier verdict) and compared with the Sonnet first readers' recorded run.

| Batch | Model | Wall-clock | Tokens (usage) | Tool uses | Flagged defect | Flagged borderline |
|---|---|---|---|---|---|---|
| b013 | Sonnet | 245 s | 211k | 41 | cs-rodes:0043 | 5 |
| b013 | Fable | 226 s | 181k | 42 | cs-art-1c:0041, cs-rodes:0043, cs-art-3c:0014 | 0 |
| b007 | Sonnet | 268 s | 198k | 43 | us-1c:0021, 0080, us-2c-2d3d:0025, 0095, 0107 | 3 |
| b007 | Fable | 471 s | 258k | 69 | none | 6 (us-1c:0021, 0080, us-2c-2d3d:0022, 0025, us-art-corps:0040, 0047) |
| both | Sonnet | 513 s | 409k | | | |
| both | Fable | 697 s | 439k | | | |

Speed: Fable was NOT faster on this sample (36 % more wall-clock, 7 % more tokens overall; 8 % faster on one batch, 76 % slower on the other). Two batches, one run each: indicative, not significant.

Recall: on b007 the FP6 second reader (s00) had confirmed Sonnet's five defects; Fable flagged three of them (as borderline) and missed us-2c-2d3d:0095 and 0107. An independent third ruling (trial-ruling.jsonl, 14 ids at the frozen snapshot, told only 'a defect is something a careful historian would have to change in value, tier, day or note') rejected 12 of 14 and confirmed 2 as borderline, including lines the second readers had confirmed. So the quality comparison is INCONCLUSIVE: the rulers disagree on what a defect is.

Finding that matters more: the confirmed defect rate depends on the reading of 'defect'. By the historian-facing reading (a wrong value, tier, day, unit or page, or a note that asserts something false) the sampled controls here carry almost none; the FP4-FP6 control defects are mostly fidelity gaps (a quote that keeps a layer misprint without a note naming it, a corrected token with no 300 dpi crop). Both rates are real and both are reported from FP8 on: (a) substantive defects, (b) fidelity gaps. The 2 % bar is judged on (a); (b) is driven down by rules at error and the scripted probes. Nothing is lowered: every rule stays at error.

Recommendation: keep Sonnet for the reader stages; Fable is an option for a final adversarial judging stage if the owner wants the extra cost.
