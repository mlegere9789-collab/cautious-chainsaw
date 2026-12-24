# FP7b residual lane R2: applied

Base: origin/main-2hmypf at df16f34c (lanes A, B and C merged). Input: FAMILIES-OTHER-A.json, FAMILIES-OTHER-B.json, FAMILIES-OTHER-C.json, APPLIED-A.md, APPLIED-B.md, APPLIED-C.md, and the method of fp7/fix/APPLIED-R.md. Record: this file, `CHANGED-IDS-R2.json` (64 lines changed, by family), `APPLIED-R2-VERIFY.jsonl` (86 rows: one per changed line, one per line read and left alone), the six note readings (digit-scan-record.json, crops in digit-reads/fp7br2-*.png). Decisions DEC-FP7BR2-ONLYHEADING, -NEGATIVES, -FOOTNOTES, -ROWLETTERS, -LAYERCLAIMS, -NOTEREAD, -PROBES, -RULES, -PROMOTE.

## Lines changed per family
| Family | Lines | Result |
|---|---|---|
| 'Named only by the heading' where the body names the unit (lane A family) | us-1c:0294, 0604-0614 (Doubleday R029), 0619-0622 (Newton R030); us-2c-1d:0205-0210, 0212-0214, 0279, 0280 (Hancock R076); cs-hood:0131, 0135, 0138; cs-heth:0128; us-2c-1d:0090; us-11c:0096; us-3c-1d:0228; us-3c-2d:0071; us-art-reserve-horse:0254 (36) | each sentence says where the report names the unit (first sentence, narrative, signature, earlier passage, page); tiers unchanged |
| Same, made exact (title, dateline and signature; the body says 'this regiment') | us-3c-1d:0082, 0085, 0225; us-3c-2d:0080; us-6c:0113 (5) | us-3c-1d:0082: the clause 'the one passage that carries both' dropped (no sentence holds both) |
| Layer said to print hyphens for dashes | cs-cav:0235 (1) | the layer prints em dashes set off by spaces; the page prints them joined to the words (scan p. 773, 300 dpi, note reading); cs-art-1c:0123, 0125 and us-6c:0166 (lanes B and C) read again: true |
| Layer reading kept in image_read / joined at a line end | us-3c-1d:0143 ('tlie'), us-2c-1d:0212 ('provostmarshal'), us-12c:0167, us-5c:0177, us-3c-1d:0364 (5) | notes say what the layer and the scan print and why the quote keeps the layer's word |
| Footnote a value cites, not in quote or anchor | anchors: cs-mclaws:0010, us-cav:0069, us-2c-2d3d:0065 (second anchor), army-hq:0025; notes: cs-cav:0093, us-art-reserve-horse:0055, 0057 (7) | us-1c:0085 and us-2c-1d:0068 read and kept (reasons in the verify rows) |
| ROW_LETTER (lone letter in an image_row quote) | us-1c:0194, 0381; us-2c-1d:0118, 0119; us-3c-2d:0128; us-6c:0131-0136 (11) | the rule fires 12 times on these 11 lines at the base (us-1c:0194 twice); each note names the layer's letter and what the scan prints; 'L' of us-1c:0381 and 'K' of us-2c-1d:0119 are company letters |

Total 64 distinct lines (65 entries of the table: us-2c-1d:0212 is in two families; value, tier, as_of and quote unchanged on all; anchors added on four). In CHANGED-IDS-R2.json us-2c-1d:0212 stands under layer_print_reading.

## Probes over the 26 groups (all clean unless listed above)
Layer dash/hyphen notes (21 notes naming a hyphen read); 'only in the heading' (47 notes, each against the text of its report); 'no later change' (102 notes; the 11 history negatives read by pattern over the whole narrative, the 92 badge sentences against the held OR volumes); unanchored footnotes (every value naming a footnote, dagger or asterisk: 65 lines, one more hit); layer garbles (rare-token probes over every quote, anchor and image_read printed_reading); false check sums (1,315 rows, all 'checks', 498 arithmetic expressions: none false; five printed rows that do not add say so); 'page range' (538 citations); monument caption against inscription; anchors that copy layer damage (241 anchors with rare tokens, none relied on without a note); layer claims (1,494 'the layer prints X' claims, the 68 tokens outside 3,000 characters looked up in their report: all hold, three line-end joins reworded); the lines lane C names as rejected or kept (us-3c-1d:0387 re-read against Craft p. 53: kept).

## Rules
FP7BR2_FALSE_SENTENCE (kit_evidence_fp7bR2.py, error, 0 hits). Promoted to error: FP7BA_LAYER_DASH_HYPHEN (0 hits), FP7BA_ONLY_HEADING_FIRST_SENTENCE (1 before, 0 after), FP7BB_ROW_LETTER_SILENT (12 before, 0 after): their WARNING_CODES tuples are empty and their ADVISORY entries are removed. Warnings that stay by design: ASOF_NOTE_DAY_ONLY, GAP_SEARCH_ALL_SOURCES, CONTEXT_DAYTOKEN_MISREAD, CONTEXT_FIGURE_MISREAD.

## Copy audit
`tools/bt/copy_audit.py --pack` on the base (before this lane) reported 1 blocking hit, app/src/scenario-defaults.mjs:67 (a comment naming a build tool, not a line of this lane); the comment is reworded (DEC-FP7BR2-COPYAUDIT); with the lane's files and the reworded comment the audit reports 0 blocking hits (see the exit codes in the final report).

## Not done / unreadable
Nothing unreadable. No image_read and no crop of an image_read changed: qc26/CROPTOKENS.json and qc27/CROPTOKENS2.json take no entry.
