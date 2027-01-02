# Proposed Evidence-Gap Register changes for R22 (staged 2027-01-02; not applied)

Register files under `register/` are not edited by this lane (other lanes append there); ids below are proposals, numbering is assigned at merge. Evidence ids refer to `evidence.json`; every quote there is re-found in its held text by `verify_evidence.py`. Tier words are proposals.

## Updates to existing entries (each currently says no non-lead source was read)
| Entry | What the held non-lead sources now show | Proposed status |
|---|---|---|
| EG-0022 (Lincoln clothing, voice, wording, platform, weather) | wording: three printings, two identical (EV-18..EV-20), the 1863 Sentinel with applause marks (EV-21); weather: "unclouded sky", "November mists" (EV-14, EV-32); platform "in the centre" of the grounds (EV-13); clothing, voice, seat: searched, not found (F-02, F-08, F-10) | stays open; evidence searched list extended; Lincoln attire stays `reconstruction` |
| EG-0120 (epilogue conflicts not in the register) | carries ten conflicts (below) with sources | open until the scenarios exist in `conflict_register.json` |
| EG-0127 (E-002 Harper house, E-005 troops saluting, E-008 Marine Band, E-014 church; E-001 hour, McDougall, Seward address) | E-005 supported (EV-06); E-008 supported (EV-02, EV-07, EV-32); E-014 supported (EV-22); E-002 and the 18:00 hour not found (F-01, F-05); Seward's remarks on the evening are printed in EV64 (page 20-22) and Bartlett, McDougall not searched by name | narrow to E-002, the E-001 hour and McDougall |
| EG-0900 (E-009) | "nearly 2 hours" (EV-05), Lamon introduces Everett (EV-15); 13,607 not found (F-04); held printing measured at 14,426 alphabetic tokens upper bound | narrow to the word count |
| EG-0901 (E-011) | applause marks (EV-21); duration not found (F-04); six governors and the reporters: the Sentinel list is OCR-garbled (names partly legible: Seymour, Tod, Morton, Bradford, Curtin), needs the page image | narrow to duration, reporter names, governors list |
| EG-0917 (S-080) | acres, price per lot, total $2,475.87, "until August" (EV-26) | close for price and acres once the page is image-checked; "late July" is the proposal |
| EG-0918 (S-081) | 3,512 total (EV-27), pace (EV-28), table exists (EV-29) | narrow to the count on 19 Nov and the start date |
| EG-0919 (S-087) | range of estimates (EV-11, EV-12) and named groups (EV-09, EV-17) | keep as a conflict with scenarios; composition by group still lacks dress |
| EG-0920 (S-088) | not found (F-13) | unchanged |
| EG-0953 (no civilian dress class, no Lincoln record in the kit) | the marshals' prescribed dress exists (EV-30); nothing for the crowd or Lincoln | narrow; the dress classes become the new entries below |

## New entries (proposed ids r22-2027-eg-NN)
- **r22-2027-eg-01 crowd and civilian dress (evidence missing).** No held text describes what the crowd, the widows or the boys wore (F-12). Substitute: plausible-procedural period-correct classes, listed in the product; acquisition target: dated fashion plates/museum catalogues of 1863 (owner may supply). Tier plausible-procedural. Marking: each group carries its class and the marker "dress not documented".
- **r22-2027-eg-02 photographs not held as pixels (evidence missing).** Q28 requires photo-match; the Bachrach rostrum photograph is named by HB9 (EV-12) but no image is in the library. Needs acquisition (owner act for licences).
- **r22-2027-eg-03 Lincoln's likeness, height, gait, voice (evidence missing).** None in held text (F-02, F-08). Substitute: likeness from 1863 photographs under B.4/B.5 once acquired; synthesized voice, labeled; never a recording.
- **r22-2027-eg-04 reporter texts (Hale, AP, Philadelphia Press) not held (evidence missing).** PDF primary targets, F-03. The 1863 Adams Sentinel and Gettysburg Compiler print the address (EV-21) and are held.
- **r22-2027-eg-05 page-image read of the 1863 papers (method gap).** The text layers interleave columns and garble digits (EV-09, EV-11, EV-29); every number and name taken from them needs the leaf read before it enters data.

## Conflict-register scenarios to add (EG-0120 content; none has a default)
1. Arrival of the President's train: "afternoon" (EV64/Bartlett) / "dusk" (HB9) / "about 18:00" (PDF, lead). 2. Lodging on the evening of 18 Nov: Wills house on Center Square (HB9, PDF lead) / serenaded at D. Wills' (Compiler, OCR) / Seward "at his lodgings in the Square" (Sentinel). 3. Start of the exercises: as planned after a 10:00 procession (programme prints none) / noon after an hour's delay (HB9) / about 11:00 (PDF lead). 4. Dirge order: dirge then prayer (HB9) / prayer then dirge (Compiler) / printed programme has no opening dirge. 5. Platform position: centre of the grounds (Sentinel) / Evergreen side of the fence (PDF, secondary authors not held). 6. Weather: clear sky at dawn with distant mist (Sentinel) / cloudy clearing at the prayer (PDF) / "perfect" (PDF, GC-COMP). 7. Reaction: applause marks (Sentinel, GC-COMP) / muted (EWH). 8. Crowd: 15,000 (photograph, HB9) / at least 20,000 at the stand (Sentinel) / 20,000-40,000 in town (Sentinel). 9. Address wording: EV64 = Bartlett / NPS 1962 / the 1863 newspaper printings (OCR). 10. Hymn author initials C. B. vs B. B. French, and Stockton's office (Senate vs House).
