# SCANAPPLY2 batch C, fix pass: second-reader defects in the Polley lines (cs-hood) and the Longstreet crops (cs-pickett:0077)

Base: origin/main-2hmypf 784f8072. Record: this file, `APPLIED-SA-C-FIX.jsonl` (re-read rows: 5 changed lines, 4 lines whose crop was replaced, cs-pickett:0077), `CHANGED-IDS-SA-C-FIX.json` (the five lines whose text changed), the note readings `scanapply2c-*` of `digit-scan-record.json` (crops re-cut, one reading added), decisions `DEC-SCANAPPLY2-CFIX-*` in `decision_log.md`. Each defect below was re-read on a fresh 300 dpi render of the leaf (Polley leaves 172-175, Longstreet leaf 374) and confirmed on the print; none was rejected.

## Defects confirmed and fixed
| defect | what the print shows | fix |
|---|---|---|
| cs-hood:0215 note says 'the page prints the quote as it stands, with the dashes joined to the words' while the quote has spaced hyphens | p. 139 prints 'conscripts\u2014young' and 'men\u2014dressed' (em dashes joined to the words) | the quote stays in the form the text layer matches (the layer reads ' \u2014 ', the checker folds the em dash to a hyphen and the spaces cannot be dropped); the note now says the spaced hyphens are the dashes normalised and that no word differs |
| cs-hood:0220-0223 quote keeps the layer's capital 'Inventive' | p. 141 prints 'inventive'; the dashes are joined, one running onto the next line ('genius' / '\u2014a member') | quote corrected to 'inventive': quote_mode ocr_corrected, image {pdf_page 175, dpi 300}, no image_read (a plain word is outside what an image reading may carry; the plain mode is the route the checker documents for it); note names the layer's word and the print's and states the dash normalisation |
| cs-hood:0220-0223 value.items[0].printed 'hats were not to be had until the train scheme' is a paraphrase | 'Hats, however, were not to be had until some inventive genius' | printed set to that print string |
| crop scanapply2c-polley-p139-homespun began at 'transpired, they were stirred to mirth' and its reading and the 0215 note also gave 'Out of range of the cannon, as a rule ... passive ...' | the first lines of p. 139 are 'cannon, as a rule, the men ... stood pas-/sive ...'; 'Out of range of the' is the last line of p. 138 | crop re-cut from the first line of p. 139 to 'appearance.'; its reading now says the page begins mid-sentence; new reading scanapply2c-polley-p138-lastline holds the last two lines of p. 138; the 0215 note puts the words on the right sides of the page break |
| crop scanapply2c-polley-p141-inventive clipped 'passed through the brigade camp.' | the line is the fifth of the passage | crop re-cut to end below it |
| crop scanapply2c-polley-p140-fifteenth ended at 'halting on' while the readings and the eight notes cite 'the Texas Brigade, on Falling Creek, four miles south of Richmond' and 'Hood's passing through Richmond' | all on p. 140, lower lines of the paragraph | crop re-cut from the first line of the paragraph to 'four miles south of Richmond.' |
| cs-pickett:0077 crop scanapply2c-longstreet-p314-fresh ended at 'was only'; -compared clipped its last line | 'fifteen thousand strong.' and 'circumstances do not justify the comparison.' are the next lines | both crops re-cut to hold the whole lines; the line itself is unchanged |

## Probes (same defect elsewhere in the group)
- Other lines of cs-hood citing cs-hood:0154 (0190, 0216-0219): 0190's quote and 0216-0219 carry no dash and no layer capital against the print; their 'printed' strings are print text ('the bare-footed shod', 'a beautiful Lone Star flag made from her wedding dress'); their notes do not claim joined dashes. Nothing to change. Other lines of cs-pickett citing LONGSTREET-1896: 0077 only.
- Other lines of the group with the layer's 'Inventive' or a paraphrase in `printed` next to a spaced-hyphen quote: grepped `cs-hood.jsonl` for ' - ' in quotes of the source (0215, 0220-0223 only) and for 'printed' not found in quote or anchors in these ten lines (0220-0223 only).

## Checks run (one at a time)
`kit_evidence_check.py cs-hood --coverage --require-complete` and `--strict` (0 errors), `--verify-images` (9 image_read lines verified, 0 failed; none of the changed lines carries image_read, so qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json are untouched), `cs-pickett --strict` (0 errors), `kit_evidence_selftest.py` (666 checks, 0 failed), `check_governance.py`, pytest qc26a and qc27a.

## Limits
- The quote of 0215 keeps spaced hyphens for the print's joined em dashes: the checker matches a quote against the text layer, which reads the dashes spaced, and an em dash joined to the words is not a token any correction mode may carry. The note says so.
