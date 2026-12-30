# Re-anchor of the NPS texts, 2026-12-30 (DEC-REANCHOR-NPS-1)

Why: the successor container lacked the 8 NPS text files that evidence lines cite as `type:source` records (`tmp/library/web/nps/<id>/<id>.txt`); the old byte-exact texts cannot be reproduced.

Fetch (plain GET, `library-research-client/1.0`, one request per 2 s, no 403/429/challenge met; each download kept in its own scratchpad directory, title page read): all 8 PDFs from npshistory.com, the URLs being the `url` fields of the records (COMMON-PRIDE-1/2/3, SLAUGHTER-PEN, HS-MCPHERSON, CLR-ROT-V1, CLR-1STDAY) and, for NPS-HB9-1962, `https://www.npshistory.com/handbooks/historical/9-1962.pdf` (named in the repository's own notes; the record has no url). Three attempts ended in "connection reset" by the proxy (COMMON-PRIDE-1 twice, HS-MCPHERSON three times); these are transport failures, not refusals, and the same URL succeeded on retry. The Slaughter Pen PDF is byte-identical to the old one (sha256 f7a98c4b... equals `image_read.pdf_sha256` in cs-hood). Text: `pdftotext -layout` into the `local_path` of the records; the PDFs sit beside the texts (the qc25 HELD-INVENTORY names them). tmp/ is not committed.

Re-anchor (script kept in the scratchpad, mechanical): for each evidence line citing one of the 8 sources, the quote is located with `Source.locate` (the checker's normalisation). Only `offset`, anchor offsets, `as_of_basis` offsets (and their context offsets) and the source `sha256` were written; a diff shows no other field changed. A quote with several hits in an `image_row` line was resolved only by the line's own `image.pdf_page` (form-feed count of the layout text); anchors and as_of_basis texts by the unique hit or else the hit nearest the old quote-to-anchor distance (at most 600 characters). Anything else is left untouched.

| source | re-anchored | failed (untouched) |
|---|---|---|
| NPS-COMMON-PRIDE-1 | 4 | 0 |
| NPS-COMMON-PRIDE-2 | 4 | 1 |
| NPS-COMMON-PRIDE-3 | 11 | 3 |
| NPS-SLAUGHTER-PEN | 5 | 1 |
| NPS-HB9-1962 | 4 | 0 |
| NPS-HS-MCPHERSON | 1 | 0 |
| NPS-CLR-ROT-V1 | 1 | 0 |
| NPS-CLR-1STDAY | 0 lines cite it (the record's sha256 only) | 0 |

Failed lines (listed, not guessed): cs-pickett:0144, :0150, :0151 (the row label has two hits on its pdf page); cs-pickett:0173 (the `as_of_basis` passage is not found as one run in the new layout order); cs-hood:0208 (`ocr_corrected`; its `image_read.ocr_reading` "20.tb Georgia" is not in the new text layer).

Checker (`--coverage --require-complete --strict`, ERROR lines, before the texts / after):
army-hq 17 / 12; cs-heth 2 / 0; cs-hood 9 / 3; cs-pickett 22 / 4; us-12c 2 / 0; us-1c 8 / 0. Every error that came from these 8 sources is gone except the five failed lines above, which the checker could not see before (their source was undeclared) and which now report OFFSET or IMAGE_READ; no other new error. The rest are the other missing texts (Ross, Dickert, Chronicling America pages) and their dependent lines. `kit_evidence_selftest.py`: 714 checks, 0 failed.

Open: the 5 failed lines need a hand reading of the held PDF (the line stays as it was).
