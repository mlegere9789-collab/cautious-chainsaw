# Scan-applying lane SA, batch D, fix pass: applied

A second reader named three defects in lines that batch D changed (APPLIED-SA-D.md). Each was re-read on the 300 dpi renders of the scans (Kidd pdf leaf 91 = p. 59; Lewis pdf leaf 181 = p. 151 and leaf 211 = p. 179), viewed whole. Record: this file, APPLIED-SA-D-FIX.jsonl (7 re-read rows), CHANGED-IDS-SA-D-FIX.json, decisions DEC-SCANAPPLY2-D-FIX-*.

## Result (all three confirmed by the print)
- army-hq:0168: the 'printed' string was a paraphrase. p. 59 prints 'find some one of the green-' / 'sashed officers ready to minister to his needs'. The string is now 'some one of the green-sashed officers ready to minister to his needs'. The quote's 'greensashed' (line-end join) is kept and was already disclosed in the note, which now also says that the 'printed' string keeps the hyphen.
- us-art-corps:0367: the 'printed' string was a paraphrase and 'sewn' is not printed. p. 151 prints 'had orders to sew upon the crown of their caps a red diamond, to be known as the badge of the First division of the Third corps'; the string is now that passage. Statement ('orders to sew'), note, date (letter head p. 150), page, quote and tier were right and are unchanged.
- us-art-corps:0292-0296: p. 179 prints only 'An extract from an order read in line is as follows:' before the list, whose recipients are 'each cannoneer' (the blanket) and 'each driver' (the great coat); no 'carry' and no 'each man'. The statement, value.note and the note sentence no longer say 'what each man was to carry'; they say that the order lists articles of clothing and kit and name the two recipients the print gives. The same wording was probed over the whole group (grep 'each man'): it occurs only in these five lines. Quote, items, day, page, tier unchanged.

No quote token changed, so no image_read and no crop-table entry; qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json are untouched. No tier changed; no gap opened; no defect rejected.

## Checks (one at a time, on the worktree)
kit_evidence_check.py army-hq and us-art-corps with --coverage --require-complete: exit 0, 0 errors. --strict: no error names a changed line (remaining strict errors are FP4C3_PAGE_NULL_HELD on lines of other batches). kit_evidence_selftest.py: 666 checks, 0 failed. The qc26a/qc27a pytests and check_governance.py are recorded in the commit run.
