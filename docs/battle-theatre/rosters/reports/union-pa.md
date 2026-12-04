# Pennsylvania (Union): rosters of the 82 units at Gettysburg (work item union-pa, OA03)

Written 16 November 2026 by the roster workstream. Evidence labels as in `PLAN.md`: **Measured** (a command run for this report produced it), **Documented** (a source text says it; the source is named), **Inferred** (a stated rule on printed text), **Not run**. Every number below is computed by `pipeline2/union_pa/pa_stats.py` and `pa_report.py` from the unit files and the work files.

## 0. Summary

* **82 unit files** under `rosters/data2/union/pa/` (68 infantry, 9 cavalry and 5 artillery units), **121,087 lines in all**, format `roster2/2` (`pipeline2/r2lib.py`), each with a flag file `<unit>.flags.json.gz` and a cells file `<unit>.cells.json.gz`. One line per printed line of the roll of the regiment or battery as the text layer of Bates prints it: name, rank, and everything else the line prints (date of muster, term digit, remarks), with the printed page and the character offset of the name in the pinned text. Raw size 12,551,483 bytes, gzip 3,128,261 bytes, flag files 1,512,010 bytes, cells files 140,722 bytes.
* **One printed source is parsed**: Bates, *History of Pennsylvania Volunteers, 1861-5*, five volumes (Harrisburg, B. Singerly, State Printer, 1869 to 1871; Internet Archive `historyofpennsyl01bate` to `04bate` and `historyofpennsyl00bate`, which is volume 5). For each unit the rolls of the three-years regiment (field and staff, band, every company) or of the battery, as the tables print them. The narrative history that opens each regiment, the Burial Record and the index of field officers at the end of each volume are not parsed (section 6).
* **Lines whose name the text layer lost: 2,879** (2.3 percent of the printed lines of the 82 rolls, 123,966 lines counted with them). The line exists on the page (rank, date and remark are in the word boxes) but no word of the name column was read. They are **not written** (no empty-name line, no invented name) and are listed with their text in `GOVERNANCE/horde/ws-rosters/union-pa/diag/<unit>.json` (gap EG-ROS-PA-01).
* **Checks run (Measured)**: the builder asserts every line against the pinned text before writing it (V1 name tokens at the recorded offset, V2 remark tokens in order inside the leaf, V3 printed page of the leaf); `pipeline2/verify_unit.py` on the 82 files: 0 of 82 ok (0 lines, name_ok 0, remark_ok 0, page_ok 0, **0 V1 and 0 V3 defects**). The lines were compared with the print on **13 pages that were looked at** (section 4); the independent sample (R-G9) is **not run**.
* **No label of presence** is written into any line (DD-ROS-01). Derived marks live in the flag files, never in the lines: `ocr_uncertain` (81,345 of 121,087 lines), `on_rolls_july_1863` (inferred from printed dates only: 18,266 yes, 33,263 no, 69,558 unknown) and the printed statements of the battle counted below. **2,463 lines print the word Gettysburg in their remark** (OCR-tolerant match; a count, not a judgement of presence: a man who "deserted at Gettysburg" is not shown present by a rule of this report) and 1,789 lines print an event dated 1 to 3 July 1863.
* **Reconciliation with the earlier family run** (`rosters/data/PA`, an independent reading of the same volumes): 37,666 of the 115,398 earlier rows of the 76 units that have an earlier file are matched to a line of the new files by leaf and name; 75,117 lines are only in the new files, 77,732 rows only in the earlier ones (`GOVERNANCE/horde/ws-rosters/union-pa/differences-<unit>.csv`; nothing resolved by guessing). 6 units have no earlier file.
* **Not parsed or not run**: the independent page-image sample of these files (R-G9, item roster-qa), a second reading of the page images for the lost names and the damaged date cells (gaps EG-ROS-PA-01 to -03), the statements of presence that no roll prints (item roster-gettysburg-lists; the Burial Record of Bates is a list of this kind, gap EG-ROS-PA-06), a browser, any timing.

## 1. Lines per unit against the strength

"Strength (baseline OOB)" is the value of the baseline order of battle (`baseline/dist/data/oob`, second hand, Busey and Martin as the earlier family recorded it). "Present at Gettysburg" is the figure of the monument inscription of *Pennsylvania at Gettysburg* vol. II (1914) that the earlier family run mapped to the unit (`data/PA/strength_present_inscriptions.csv`); this run searched the first line of each inscription again in the local copy of the book (`tmp/library/misc/pennsgettysburg02reynrich_djvu.txt`, sha256 `24b14e4292d58999...`): **56 of 56 first lines found verbatim**; the mapping of an inscription to a unit is the earlier run's reading of a heading that the text layer often damages, not re-verified here. Where two figures exist both are shown and none is chosen (Law 6). A whole-war roll is **not** comparable with the strength present on 1 to 3 July 1863 (`PLAN.md` 2.4, gap EG-ROS-010); the columns are context only.

| unit | strength (baseline OOB) | present at Gettysburg (1914 inscription) | lines | lost-name lines | ocr_uncertain | N | R | D | G | J | remark names Gettysburg | on rolls yes / no / unknown |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 11th Pennsylvania Infantry | 135 | 292 (officers 23, men 269) | 2,101 | 38 | 1,266 | 234 | 693 | 427 | 246 | 10 | 76 | 431 / 926 / 744 |
| 23rd Pennsylvania Infantry | 310 | none found by the earlier run | 1,484 | 15 | 1,094 | 203 | 778 | 457 | 155 | 4 | 2 | 415 / 390 / 679 |
| 26th Pennsylvania Infantry | 386 | 365 | 1,541 | 24 | 990 | 156 | 463 | 354 | 145 | 3 | 115 | 337 / 462 / 742 |
| 27th Pennsylvania Infantry | 284 | 324 (officers 19, men 305) | 1,328 | 60 | 920 | 145 | 250 | 599 | 200 | 17 | 23 | 215 / 264 / 849 |
| 28th Pennsylvania Infantry | 303 | 303 (officers 13, men 290) | 2,744 | 86 | 2,070 | 415 | 1,029 | 795 | 309 | 10 | 12 | 355 / 897 / 1,492 |
| 29th Pennsylvania Infantry | 357 | none found by the earlier run | 1,955 | 143 | 1,191 | 207 | 651 | 424 | 171 | 5 | 24 | 397 / 750 / 808 |
| 1st Pennsylvania Reserves | 337 | 444 (officers 26, men 418) | 1,123 | 24 | 759 | 113 | 455 | 296 | 135 | 9 | 13 | 319 / 290 / 514 |
| 2nd Pennsylvania Reserves | 232 | 273 (officers 24, men 249) | 858 | 4 | 522 | 99 | 222 | 120 | 87 | 0 | 34 | 233 / 267 / 358 |
| 5th Pennsylvania Reserves | 266 | 334 (officers 24, men 310) | 1,043 | 33 | 655 | 109 | 378 | 183 | 127 | 0 | 0 | 308 / 363 / 372 |
| 6th Pennsylvania Reserves | 254 | 380 (officers 25, men 355) | 1,076 | 7 | 750 | 92 | 405 | 249 | 108 | 8 | 4 | 240 / 312 / 524 |
| 9th Pennsylvania Reserves | 280 | 377 | 1,085 | 20 | 616 | 109 | 189 | 261 | 108 | 0 | 0 | 329 / 325 / 431 |
| 10th Pennsylvania Reserves | 401 | 420 (officers 28, men 392) | 1,175 | 10 | 822 | 142 | 513 | 315 | 119 | 4 | 2 | 290 / 308 / 577 |
| 11th Pennsylvania Reserves | 327 | 392 (officers 25, men 367) | 1,186 | 4 | 765 | 136 | 497 | 205 | 92 | 0 | 10 | 302 / 405 / 479 |
| 12th Pennsylvania Reserves | 340 | 320 (officers 26, men 294) | 1,142 | 18 | 797 | 91 | 530 | 352 | 106 | 4 | 2 | 264 / 278 / 600 |
| 13th Pennsylvania Reserves | 298 | 349 (officers 30, men 319) | 1,172 | 21 | 703 | 107 | 330 | 256 | 134 | 2 | 20 | 323 / 304 / 545 |
| Battery B, 1st Pennsylvania Light Artillery | 80 | 114 | 332 | 0 | 226 | 31 | 194 | 80 | 32 | 0 | 11 | 79 / 128 / 125 |
| Batteries F and G, 1st Pennsylvania Light Artillery | 117 | 144 (officers 3, men 141) | 665 | 21 | 452 | 56 | 316 | 270 | 42 | 0 | 7 | 87 / 177 / 401 |
| 1st Pennsylvania Cavalry | 329 | 418 (officers 30, men 388) | 1,628 | 24 | 1,048 | 148 | 711 | 396 | 163 | 1 | 2 | 446 / 420 / 762 |
| 46th Pennsylvania Infantry | no order-of-battle row | 262 | 1,843 | 34 | 1,161 | 164 | 749 | 427 | 194 | 4 | 3 | 195 / 811 / 837 |
| 49th Pennsylvania Infantry | 325 | none found by the earlier run | 1,474 | 23 | 826 | 121 | 367 | 256 | 168 | 7 | 0 | 139 / 534 / 801 |
| 53rd Pennsylvania Infantry | 135 | none found by the earlier run | 2,037 | 118 | 1,374 | 192 | 442 | 686 | 302 | 18 | 8 | 130 / 612 / 1,295 |
| 56th Pennsylvania Infantry | 252 | 252 | 1,216 | 13 | 1,065 | 111 | 237 | 594 | 195 | 26 | 14 | 54 / 414 / 748 |
| 57th Pennsylvania Infantry | 207 | 207 | 1,644 | 66 | 1,120 | 155 | 386 | 590 | 214 | 11 | 18 | 169 / 452 / 1,023 |
| 2nd Pennsylvania Cavalry | no order-of-battle row | none found by the earlier run | 1,919 | 190 | 1,207 | 204 | 264 | 544 | 351 | 22 | 0 | 99 / 605 / 1,215 |
| 3rd Pennsylvania Cavalry | 422 | none found by the earlier run | 1,998 | 86 | 1,414 | 238 | 444 | 618 | 379 | 29 | 10 | 239 / 536 / 1,223 |
| 61st Pennsylvania Infantry | no order-of-battle row | none found by the earlier run | 2,013 | 60 | 1,544 | 212 | 447 | 798 | 324 | 28 | 0 | 198 / 450 / 1,365 |
| 62nd Pennsylvania Infantry | 426 | 426 (officers 26, men 400) | 1,552 | 38 | 1,243 | 191 | 466 | 771 | 179 | 9 | 42 | 158 / 202 / 1,192 |
| 63rd Pennsylvania Infantry | 246 | 296 | 1,212 | 52 | 943 | 173 | 327 | 486 | 197 | 8 | 7 | 146 / 229 / 837 |
| 4th Pennsylvania Cavalry | no order-of-battle row | none found by the earlier run | 2,038 | 5 | 1,580 | 247 | 411 | 902 | 374 | 56 | 0 | 96 / 459 / 1,483 |
| 68th Pennsylvania Infantry | 317 | 383 | 970 | 46 | 714 | 122 | 184 | 367 | 148 | 8 | 62 | 154 / 130 / 686 |
| 69th Pennsylvania Infantry | 284 | none found by the earlier run | 1,642 | 107 | 1,267 | 316 | 395 | 451 | 259 | 17 | 109 | 165 / 460 / 1,017 |
| 6th Pennsylvania Cavalry | 299 | 365 | 2,026 | 104 | 1,422 | 220 | 244 | 912 | 309 | 51 | 3 | 143 / 476 / 1,407 |
| 71st Pennsylvania Infantry | 261 | none found by the earlier run | 1,613 | 63 | 1,290 | 179 | 214 | 820 | 195 | 14 | 38 | 122 / 248 / 1,243 |
| 72nd Pennsylvania Infantry | 380 | 458 | 1,571 | 20 | 1,227 | 186 | 453 | 377 | 175 | 12 | 57 | 222 / 314 / 1,035 |
| 73rd Pennsylvania Infantry | 263 | 332 (officers 14, men 318) | 1,223 | 52 | 881 | 137 | 307 | 467 | 176 | 4 | 7 | 155 / 177 / 891 |
| 74th Pennsylvania Infantry | 318 | 381 | 975 | 24 | 662 | 112 | 132 | 185 | 110 | 2 | 2 | 14 / 527 / 434 |
| 75th Pennsylvania Infantry | 208 | 258 | 1,241 | 42 | 834 | 106 | 294 | 439 | 146 | 4 | 63 | 207 / 240 / 794 |
| 81st Pennsylvania Infantry | 175 | 175 | 1,449 | 223 | 960 | 185 | 288 | 421 | 182 | 3 | 10 | 92 / 333 / 1,024 |
| 82nd Pennsylvania Infantry | 327 | none found by the earlier run | 2,286 | 66 | 1,723 | 299 | 775 | 833 | 259 | 19 | 0 | 184 / 552 / 1,550 |
| 83rd Pennsylvania Infantry | 295 | 308 | 2,293 | 49 | 1,717 | 253 | 645 | 702 | 461 | 64 | 41 | 216 / 816 / 1,261 |
| 84th Pennsylvania Infantry | no order-of-battle row | none found by the earlier run | 1,236 | 115 | 1,023 | 108 | 285 | 725 | 140 | 9 | 0 | 49 / 87 / 1,100 |
| 88th Pennsylvania Infantry | 274 | 296 | 2,054 | 5 | 1,271 | 195 | 348 | 617 | 233 | 7 | 14 | 198 / 668 / 1,188 |
| 8th Pennsylvania Cavalry | 300 | none found by the earlier run | 1,956 | 29 | 1,160 | 206 | 340 | 722 | 189 | 9 | 0 | 171 / 426 / 1,359 |
| 90th Pennsylvania Infantry | 209 | none found by the earlier run | 1,533 | 54 | 761 | 167 | 318 | 250 | 109 | 4 | 9 | 107 / 502 / 924 |
| 91st Pennsylvania Infantry | 224 | 258, 270 | 2,193 | 12 | 1,211 | 258 | 385 | 448 | 172 | 4 | 14 | 200 / 876 / 1,117 |
| 93rd Pennsylvania Infantry | 410 | none found by the earlier run | 1,965 | 48 | 1,104 | 127 | 508 | 236 | 189 | 9 | 6 | 327 / 978 / 660 |
| 95th Pennsylvania Infantry | 307 | 356 (officers 20, men 336) | 2,309 | 10 | 1,410 | 287 | 598 | 518 | 225 | 4 | 1 | 385 / 674 / 1,250 |
| 96th Pennsylvania Infantry | 332 | none found by the earlier run | 1,185 | 13 | 578 | 118 | 165 | 195 | 124 | 3 | 0 | 230 / 358 / 597 |
| 98th Pennsylvania Infantry | 408 | none found by the earlier run | 1,968 | 16 | 1,119 | 138 | 385 | 460 | 173 | 4 | 10 | 303 / 641 / 1,024 |
| 99th Pennsylvania Infantry | 277 | 339 | 2,169 | 3 | 1,469 | 266 | 552 | 557 | 280 | 4 | 62 | 279 / 536 / 1,354 |
| 102nd Pennsylvania Infantry | 316 | none found by the earlier run | 2,148 | 12 | 1,440 | 242 | 622 | 433 | 287 | 17 | 0 | 361 / 821 / 966 |
| 105th Pennsylvania Infantry | 274 | 274 (officers 17, men 257) | 2,043 | 20 | 1,309 | 265 | 693 | 496 | 238 | 8 | 35 | 270 / 809 / 964 |
| 106th Pennsylvania Infantry | 280 | 335 (officers 23, men 312) | 1,039 | 15 | 614 | 93 | 186 | 242 | 135 | 3 | 15 | 243 / 249 / 547 |
| 107th Pennsylvania Infantry | no order-of-battle row | 255 (officers 25, men 230) | 1,815 | 22 | 1,076 | 179 | 448 | 260 | 210 | 0 | 81 | 260 / 850 / 705 |
| 109th Pennsylvania Infantry | 149 | 149 | 1,038 | 16 | 596 | 175 | 112 | 198 | 101 | 2 | 1 | 48 / 97 / 893 |
| 110th Pennsylvania Infantry | 152 | 152 | 1,514 | 43 | 794 | 175 | 305 | 289 | 179 | 1 | 17 | 272 / 264 / 978 |
| 111th Pennsylvania Infantry | 209 | none found by the earlier run | 1,930 | 8 | 1,058 | 196 | 396 | 291 | 256 | 4 | 19 | 367 / 733 / 830 |
| 114th Pennsylvania Infantry | 259 | none found by the earlier run | 1,096 | 26 | 714 | 89 | 182 | 208 | 119 | 1 | 43 | 231 / 181 / 684 |
| 115th Pennsylvania Infantry | 209 | 182 | 836 | 29 | 563 | 138 | 149 | 194 | 105 | 0 | 11 | 53 / 51 / 732 |
| 116th Pennsylvania Infantry | 66 | 142 | 1,648 | 58 | 897 | 194 | 487 | 175 | 201 | 1 | 23 | 169 / 580 / 899 |
| 118th Pennsylvania Infantry | 232 | 332 | 1,274 | 23 | 793 | 145 | 195 | 262 | 159 | 1 | 9 | 256 / 236 / 782 |
| 119th Pennsylvania Infantry | 381 | none found by the earlier run | 1,239 | 4 | 752 | 120 | 321 | 343 | 160 | 7 | 0 | 246 / 243 / 750 |
| 121st Pennsylvania Infantry | 263 | 306 (officers 11, men 295) | 887 | 9 | 612 | 96 | 175 | 103 | 113 | 6 | 38 | 287 / 187 / 413 |
| 139th Pennsylvania Infantry | no order-of-battle row | 511 | 1,103 | 6 | 841 | 152 | 305 | 388 | 155 | 4 | 17 | 180 / 129 / 794 |
| 140th Pennsylvania Infantry | 515 | 589 | 1,162 | 6 | 789 | 130 | 304 | 251 | 152 | 3 | 146 | 277 / 151 / 734 |
| 141st Pennsylvania Infantry | 209 | 209 (officers 9, men 200) | 1,060 | 12 | 764 | 105 | 228 | 252 | 175 | 7 | 95 | 174 / 151 / 735 |
| 142nd Pennsylvania Infantry | 336 | 336 | 941 | 4 | 641 | 77 | 288 | 282 | 144 | 3 | 78 | 247 / 126 / 568 |
| 143rd Pennsylvania Infantry | 465 | 465 | 1,518 | 9 | 998 | 125 | 382 | 376 | 215 | 14 | 43 | 249 / 384 / 885 |
| 145th Pennsylvania Infantry | 203 | 228 | 1,526 | 1 | 1,112 | 165 | 456 | 324 | 245 | 17 | 35 | 140 / 378 / 1,008 |
| 147th Pennsylvania Infantry | 298 | 298 (officers 12, men 286) | 1,149 | 13 | 868 | 139 | 464 | 498 | 142 | 3 | 8 | 166 / 257 / 726 |
| 148th Pennsylvania Infantry | 392 | 468 | 1,384 | 7 | 994 | 133 | 399 | 295 | 247 | 10 | 43 | 284 / 352 / 748 |
| 149th Pennsylvania Infantry | 400 | 450 | 1,548 | 5 | 1,436 | 225 | 415 | 339 | 282 | 15 | 165 | 226 / 419 / 903 |
| 150th Pennsylvania Infantry | 400 | 397 | 1,038 | 2 | 862 | 114 | 164 | 406 | 149 | 8 | 72 | 146 / 97 / 795 |
| 151st Pennsylvania Infantry | 467 | 467 (officers 21, men 446) | 935 | 9 | 720 | 127 | 246 | 335 | 150 | 14 | 258 | 163 / 38 / 734 |
| Battery H, 3rd Pennsylvania Heavy Artillery (section) | no order-of-battle row | none found by the earlier run | 237 | 0 | 173 | 19 | 135 | 94 | 23 | 3 | 0 | 42 / 76 / 119 |
| 153rd Pennsylvania Infantry | 569 | 569 (officers 24, men 545) | 992 | 11 | 554 | 68 | 253 | 160 | 134 | 4 | 215 | 515 / 47 / 430 |
| 155th Pennsylvania Infantry | 362 | none found by the earlier run | 1,534 | 6 | 1,171 | 200 | 526 | 302 | 238 | 13 | 9 | 255 / 492 / 787 |
| 16th Pennsylvania Cavalry | 353 | none found by the earlier run | 2,693 | 11 | 2,022 | 218 | 579 | 907 | 453 | 10 | 2 | 359 / 649 / 1,685 |
| 17th Pennsylvania Cavalry | 464 | none found by the earlier run | 1,965 | 26 | 1,218 | 174 | 421 | 421 | 343 | 1 | 1 | 414 / 555 / 996 |
| 18th Pennsylvania Cavalry | 490 | none found by the earlier run | 2,105 | 46 | 1,203 | 203 | 500 | 505 | 259 | 1 | 5 | 278 / 701 / 1,126 |
| Pennsylvania Independent Batteries C and F | no order-of-battle row | none found by the earlier run | 861 | 65 | 590 | 110 | 208 | 297 | 115 | 7 | 9 | 111 / 253 / 497 |
| Pennsylvania Independent Battery E | 107 | 139 (officers 4, men 135) | 388 | 17 | 245 | 40 | 163 | 96 | 48 | 0 | 3 | 61 / 118 / 209 |
| **all 82 units** | | | **121,087** | **2,879** | **81,345** | 13,217 | 31,666 | 33,435 | 15,542 | 738 | **2,463** | 18,266 / 33,263 / 69,558 |

Reading the table. The lines are the roll of **everyone who served** in the regiment or battery in the whole war (a man appears once for each rank he held in some regiments, and once more in the field and staff or the band if he stood there), not the men present: for the 56 units with an inscription figure the roll has 1.7 to 11.6 times as many lines as the inscription has men present (median 3.8). The lines of the batteries of the 1st Pennsylvania Light Artillery and of the 3rd Pennsylvania Heavy Artillery are the rolls of the **batteries** (Battery B; Batteries F and G; Battery H, a section of which served at Gettysburg: Bates does not say which men; gap EG-ROS-PA-08).

Where the roll sits in the volumes (leaf = number of the page image of the Internet Archive item, 0-based, the index of the hocr page index; printed page = the item's own page-number file, **not read from an image**; for the second set of repeated leaves see section 5):

| unit | Bates regiment number | volume | leaves searched | leaves with lines | printed pages with lines | lines per leaf (min / median / max) |
|---|---|---|---|---|---|---|
| 11th Pennsylvania Infantry | 11 | 1 | 275-334 | 295-334 | 267-306 | 7 / 56.0 / 69 |
| 23rd Pennsylvania Infantry | 23 | 1 | 335-371 | 347-371 | 319-343 | 30 / 65 / 74 |
| 26th Pennsylvania Infantry | 26 | 1 | 372-409 | 382-408 | 354-380 | 14 / 60 / 74 |
| 27th Pennsylvania Infantry | 27 | 1 | 410-445 | 422-445 | 394-417 | 10 / 56.5 / 74 |
| 28th Pennsylvania Infantry | 28 | 1 | 446-511 | 465-511 | 437-483 | 20 / 60 / 74 |
| 29th Pennsylvania Infantry | 29 | 1 | 512-576 | 533-566 | 503-536 | 6 / 58.0 / 73 |
| 1st Pennsylvania Reserves | 30 | 1 | 577-606 | 586-606 | 554-574 | 7 / 54 / 73 |
| 2nd Pennsylvania Reserves | 31 | 1 | 607-640 | 622-640 | 590-608 | 12 / 48 / 63 |
| 5th Pennsylvania Reserves | 34 | 1 | 697-723 | 704-723 | 672-691 | 5 / 54.5 / 72 |
| 6th Pennsylvania Reserves | 35 | 1 | 724-751 | 733-751 | 701-719 | 5 / 57 / 72 |
| 9th Pennsylvania Reserves | 38 | 1 | 816-844 | 825-844 | 793-812 | 19 / 56.5 / 74 |
| 10th Pennsylvania Reserves | 39 | 1 | 845-876 | 855-876 | 823-844 | 8 / 56.0 / 73 |
| 11th Pennsylvania Reserves | 40 | 1 | 877-907 | 886-907 | 854-875 | 5 / 56.5 / 69 |
| 12th Pennsylvania Reserves | 41 | 1 | 908-938 | 919-938 | 887-906 | 12 / 59.5 / 74 |
| 13th Pennsylvania Reserves | 42 | 1 | 939-975 | 955-975 | 923-943 | 28 / 57 / 72 |
| Battery B, 1st Pennsylvania Light Artillery | 43 | 1 | 976-1045 | 1008-1015 | 976-983 | 13 / 47.5 / 60 |
| Batteries F and G, 1st Pennsylvania Light Artillery | 43 | 1 | 976-1045 | 1027-1037 | 995-1005 | 5 / 67 / 79 |
| 1st Pennsylvania Cavalry | 44 | 1 | 1046-1088 | 1057-1088 | 1025-1056 | 7 / 52.0 / 75 |
| 46th Pennsylvania Infantry | 46 | 1 | 1143-1181 | 1149-1181 | 1117-1149 | 36 / 57 / 72 |
| 49th Pennsylvania Infantry | 49 | 1 | 1270-1310 | 1279-1310 | 1245-1276 | 24 / 45.0 / 69 |
| 53rd Pennsylvania Infantry | 53 | 2 | 104-146 | 110-146 | 98-134 | 17 / 57 / 71 |
| 56th Pennsylvania Infantry | 56 | 2 | 228-257 | 237-257 | 225-245 | 19 / 61 / 74 |
| 57th Pennsylvania Infantry | 57 | 2 | 258-296 | 267-296 | 255-284 | 12 / 56.5 / 71 |
| 2nd Pennsylvania Cavalry | 59 | 2 | 332-371 | 338-371 | 326-359 | 5 / 57.0 / 74 |
| 3rd Pennsylvania Cavalry | 60 | 2 | 372-418 | 381-418 | 369-406 | 34 / 52.5 / 72 |
| 61st Pennsylvania Infantry | 61 | 2 | 419-464 | 428-462 | 416-450 | 33 / 60 / 74 |
| 62nd Pennsylvania Infantry | 62 | 2 | 465-502 | 474-502 | 460-488 | 10 / 58 / 72 |
| 63rd Pennsylvania Infantry | 63 | 2 | 503-535 | 511-535 | 497-521 | 11 / 49 / 71 |
| 4th Pennsylvania Cavalry | 64 | 2 | 536-581 | 545-581 | 531-567 | 8 / 59 / 69 |
| 68th Pennsylvania Infantry | 68 | 2 | 691-714 | 696-714 | 678-696 | 35 / 50 / 66 |
| 69th Pennsylvania Infantry | 69 | 2 | 715-758 | 725-758 | 707-740 | 26 / 50.0 / 65 |
| 6th Pennsylvania Cavalry | 70 | 2 | 759-805 | 771-805 | 753-787 | 20 / 62 / 75 |
| 71st Pennsylvania Infantry | 71 | 2 | 806-846 | 819-846 | 801-828 | 14 / 60.5 / 74 |
| 72nd Pennsylvania Infantry | 72 | 2 | 847-879 | 852-879 | 834-861 | 19 / 57.0 / 71 |
| 73rd Pennsylvania Infantry | 73 | 2 | 880-910 | 887-910 | 869-892 | 36 / 49.0 / 67 |
| 74th Pennsylvania Infantry | 74 | 2 | 911-932 | 916-932 | 898-914 | 11 / 63 / 75 |
| 75th Pennsylvania Infantry | 75 | 2 | 933-962 | 940-962 | 922-944 | 37 / 54 / 71 |
| 81st Pennsylvania Infantry | 81 | 2 | 1185-1219 | 1191-1219 | 1173-1201 | 17 / 48 / 74 |
| 82nd Pennsylvania Infantry | 82 | 2 | 1220-1265 | 1227-1265 | 1209-1247 | 9 / 63 / 72 |
| 83rd Pennsylvania Infantry | 83 | 2 | 1266-1326 | 1279-1326 | 1259-1306 | 16 / 50.5 / 71 |
| 84th Pennsylvania Infantry | 84 | 2 | 1327-1357 | 1333-1357 | 1313-1337 | 31 / 51 / 70 |
| 88th Pennsylvania Infantry | 88 | 3 | 87-130 | 95-130 | 75-110 | 30 / 62.0 / 74 |
| 8th Pennsylvania Cavalry | 89 | 3 | 131-170 | 138-170 | 118-150 | 35 / 63.5 / 74 |
| 90th Pennsylvania Infantry | 90 | 3 | 171-205 | 178-205 | 158-185 | 7 / 57.0 / 68 |
| 91st Pennsylvania Infantry | 91 | 3 | 206-253 | 213-253 | 193-233 | 11 / 57 / 71 |
| 93rd Pennsylvania Infantry | 93 | 3 | 304-354 | 314-354 | 294-334 | 27 / 50 / 65 |
| 95th Pennsylvania Infantry | 95 | 3 | 355-401 | 360-401 | 340-381 | 5 / 60.0 / 75 |
| 96th Pennsylvania Infantry | 96 | 3 | 402-430 | 410-430 | 390-410 | 43 / 56 / 68 |
| 98th Pennsylvania Infantry | 98 | 3 | 483-525 | 489-525 | 469-505 | 9 / 59 / 68 |
| 99th Pennsylvania Infantry | 99 | 3 | 526-574 | 533-574 | 513-552 | 9 / 59.0 / 69 |
| 102nd Pennsylvania Infantry | 102 | 3 | 669-716 | 675-716 | 653-694 | 31 / 52.5 / 67 |
| 105th Pennsylvania Infantry | 105 | 3 | 803-851 | 813-851 | 789-827 | 12 / 57 / 69 |
| 106th Pennsylvania Infantry | 106 | 3 | 852-877 | 857-877 | 833-853 | 11 / 54 / 69 |
| 107th Pennsylvania Infantry | 107 | 3 | 878-929 | 892-929 | 866-901 | 21 / 53.5 / 67 |
| 109th Pennsylvania Infantry | 109 | 3 | 981-1005 | 989-1005 | 961-977 | 40 / 61 / 74 |
| 110th Pennsylvania Infantry | 110 | 3 | 1006-1040 | 1013-1040 | 985-1012 | 8 / 56.0 / 75 |
| 111th Pennsylvania Infantry | 111 | 3 | 1041-1088 | 1052-1088 | 1022-1058 | 6 / 55 / 63 |
| 114th Pennsylvania Infantry | 114 | 3 | 1213-1237 | 1218-1237 | 1188-1207 | 37 / 54.0 / 72 |
| 115th Pennsylvania Infantry | 115 | 3 | 1238-1257 | 1243-1257 | 1213-1227 | 16 / 59 / 68 |
| 116th Pennsylvania Infantry | 116 | 3 | 1258-1296 | 1265-1296 | 1235-1266 | 34 / 51.5 / 66 |
| 118th Pennsylvania Infantry | 118 | 3 | 1340-1372 | 1346-1372 | 1316-1342 | 18 / 48 / 62 |
| 119th Pennsylvania Infantry | 119 | 4 | 25-53 | 30-53 | 6-29 | 15 / 52.5 / 65 |
| 121st Pennsylvania Infantry | 121 | 4 | 54-81 | 61-81 | 37-53 | 11 / 56 / 68 |
| 139th Pennsylvania Infantry | 139 | 4 | 410-438 | 415-438 | 383-406 | 18 / 47.0 / 64 |
| 140th Pennsylvania Infantry | 140 | 4 | 439-468 | 445-468 | 413-436 | 8 / 49.5 / 67 |
| 141st Pennsylvania Infantry | 141 | 4 | 469-495 | 474-495 | 442-463 | 25 / 52.0 / 62 |
| 142nd Pennsylvania Infantry | 142 | 4 | 496-518 | 501-518 | 469-486 | 24 / 51.0 / 67 |
| 143rd Pennsylvania Infantry | 143 | 4 | 519-549 | 524-549 | 492-517 | 29 / 59.5 / 69 |
| 145th Pennsylvania Infantry | 145 | 4 | 550-582 | 556-582 | 524-550 | 24 / 57 / 68 |
| 147th Pennsylvania Infantry | 147 | 4 | 583-608 | 589-608 | 557-576 | 29 / 61.0 / 70 |
| 148th Pennsylvania Infantry | 148 | 4 | 609-642 | 615-642 | 583-610 | 32 / 49.5 / 64 |
| 149th Pennsylvania Infantry | 149 | 4 | 643-680 | 650-680 | 618-648 | 30 / 53 / 64 |
| 150th Pennsylvania Infantry | 150 | 4 | 681-712 | 694-712 | 658-676 | 26 / 54 / 68 |
| 151st Pennsylvania Infantry | 151 | 4 | 713-733 | 717-733 | 681-697 | 13 / 57 / 68 |
| Battery H, 3rd Pennsylvania Heavy Artillery (section) | 152 | 4 | 734-807 | 773-776 | 737-740 | 16 / 71.5 / 78 |
| 153rd Pennsylvania Infantry | 153 | 4 | 808-830 | 813-830 | 777-794 | 23 / 57.0 / 68 |
| 155th Pennsylvania Infantry | 155 | 4 | 836-868 | 842-868 | 806-832 | 30 / 59 / 67 |
| 16th Pennsylvania Cavalry | 161 | 4 | 997-1038 | 997-1036 | 961-1000 | 42 / 70.0 / 78 |
| 17th Pennsylvania Cavalry | 162 | 4 | 1039-1081 | 1049-1081 | 1009-1041 | 26 / 62 / 74 |
| 18th Pennsylvania Cavalry | 163 | 4 | 1082-1129 | 1089-1129 | 1049-1083 | 8 / 63 / 73 |
| Pennsylvania Independent Batteries C and F | C | 5 | 887-896 and 915-926 | 891-926 | 869-904 | 8 / 54.0 / 77 |
| Pennsylvania Independent Battery E | E | 5 | 905-914 | 908-914 | 886-892 | 19 / 64 / 72 |

## 2. The unit files

One gzip JSON-lines file per unit, `[offset delta, name, rank, remarks, remark delta]` lines with carried state lines `co` (company) and `pg` (printed page), one **segment** (`PA-BATES-1869.<volume>`, layout `cols`). Lines are in the order of the page (company by company, line by line); offsets are therefore not increasing everywhere (the text layer lists a table column by column). `co` is `FS` (field and staff, with the non-commissioned staff), `BAND`, `UNAS` (unassigned men, recruits) or the company letter (A to P) or battery letter.

* **name** (`name_printed`): the tokens of the name column as the text layer prints them, joined by single blanks, with the printed periods and the leader dots that follow a name (`Roberts...`). A damaged name stays damaged. The printed order is not uniform (privates stand "Surname, Given", officers and non-commissioned officers mostly "Given Surname"). **A normalised name is not written into a line**: the flag file lists it (`normalised_names`, same order as the lines: Given Surname, stray marks at the ends removed, no letter changed, empty where the head is not regular).
* **rank**: the rank cell as the text layer prints it (`Private`, `...do` for the ditto mark, `Capt.`, `1st Lt...`, `Serg't..`). The ditto mark is kept as printed and is **not** resolved to the rank above it (a reading). Where the text layer lost the cell the rank is empty (flag R).
* **remarks**: every other word of the line (date of muster, term digit, remark, with the words of the continuation lines) in the order of the text layer, which is what the offsets locate. Where the text layer lists the words of a line in another order than the page does (the date cell is often cut in two, the term digit stands at the head of the page), flag O marks the line and the **cells file** gives the words of the remarks in the order of the page.
* **Cut inside a word**: where the text layer glued the name cell to the rank cell with leader dots into one word (`Ewing....j...do..,`), the line is cut at the leader dots: the part before is the last name word, the part after is the rank; flag J. The glued word stands in the pinned text; nothing else is cut.
* **Rights per name**: the segment names the source text; `data2/sources/PA-BATES-1869.json` holds the five items, their dates and their sha256; `rosters/sources/union-pa.json` is the tracked pointer file (section 3).

**Flag codes** (flag file, by row number from 0 over the whole file; `ocr_uncertain` is the union of every code except L; the rules are those of `pa_rows.py`, heuristics on the printed cells, never a change to a line):

| code | meaning | lines (all 82 units) |
|---|---|---|
| C | the company title above the line is damaged or lost in the text layer: the letter is taken from the order of the titles (or from the place that says where the company was recruited) | 6,997 |
| D | date of muster cell damaged: the month, the day or the year does not stand in the text layer as a date (the muster year is the usual loss) | 33,435 |
| G | stray marks (table rules, scanner marks) stand beside the line; they are kept in the remarks as the text layer has them | 15,542 |
| J | the name cell and the rank cell are one word of the text layer ("Ewing....j...do"): cut at the leader dots, the part before is the name, the part after is the rank (the word stands in the pinned text) | 738 |
| K | remark text damaged (a word that mixes letters and digits, or carries a mark no printed word has) | 20,185 |
| L | the line runs over more than six printed lines | 3 |
| N | name text damaged in the text layer (a digit or mark inside a name word, a lower-case start, a letter pair the print does not have, a word run into the next, or no word of two letters) | 13,217 |
| O | the text layer lists the words of the line in another order than the page does (the cells file gives the order of the page) | 2,588 |
| Q | the company letter may be wrong: a company title is missing from the text layer after the title of this line's company (a gap in the letters), and the rows of the missing company stand under this letter | 2,010 |
| R | rank cell missing or damaged: the rank word or ditto mark of the line is not in the text layer, or the cell reads as no rank | 31,666 |
| S | a name word does not follow the name in the text layer: the name was cut there and the word stands in the remarks | 141 |

The flags are generous by design and **are not a safe measure of the lines that are right**: the independent sample of the four earlier items found that only about half of the name errors stood on flagged lines (`reports/roster-qa.md` 2.3). A line without a flag is a line on which no pattern matched.

**On the rolls in July 1863 (inferred)**: from the clean printed date of muster and the separations printed in the remarks. "yes" needs a clean date of muster on or before 30 June 1863 and either no separation printed or only separations dated on or after 1 July 1863, no word of return or re-enlistment, no uncertain phrase ("not on muster-out roll", "date unknown") and no separation without a clean date; "no" needs a date of muster after 3 July 1863 or a separation with a clean date before 1 July 1863; every other line is unknown. A damaged date cell (flag D) makes the line unknown. Bates prints the **final** status of each man, never a June 1863 muster, so a "yes" says only that the printed dates do not exclude the man (EG-ROS-010).

## 3. Sources and rights (all fetched from archive.org, one request at a time, at least 1.2 s apart)

| source id | volume | Internet Archive item | printed year | imprint quoted from the text layer (offset) | item flag | rights basis | state |
|---|---|---|---|---|---|---|---|
| PA-BATES-1869 | 1 | `historyofpennsyl01bate` | 1869 | `VOL. I. HARETSBTJEG: B. SlNOEBIiY, STATE PRINTER.` (1605) | NOT_IN_COPYRIGHT | public domain (United States publication before 1929) | parsed |
| PA-BATES-1869 | 2 | `historyofpennsyl02bate` | 1869 | `VOL. II. HAEKISBCTRG: B. SINGEKLT, STATE PRINTER. 1SC9.` (1376) | blank | public domain (United States publication before 1929) | parsed |
| PA-BATES-1869 | 3 | `historyofpennsyl03bate` | 1870 | `VOL. III. nARUISBDRii: B. SINOERry, STATE PRINTE 1870.` (646) | NOT_IN_COPYRIGHT | public domain (United States publication before 1929) | parsed |
| PA-BATES-1869 | 4 | `historyofpennsyl04bate` | 1870 | `VOL. IV. nARRISBURG: E. SINGEKLT, STATE PRINTER. 1S70.` (1496) | NOT_IN_COPYRIGHT | public domain (United States publication before 1929) | parsed |
| PA-BATES-1869 | 5 | `historyofpennsyl00bate` | 1871 | `VOL. V. HAEEISBUKG: SIJJGEELY, STATE PRINTER. 1871.` (1058) | blank | public domain (United States publication before 1929) | parsed |

The files, sizes and sha256 are in `rosters/sources/union-pa.json` and `tmp/library/rosters/MANIFEST-union-pa.json`. The text layer of each volume (OCR text, leaf index, printed page numbers: 10,140,131 bytes together) was fetched in this run; the word-box file `<identifier>_djvu.xml` of each volume (476,658,977 bytes together; a transient file) was fetched once, read into the word cache and **deleted** (bytes and sha256 stay in the manifest). The item metadata names the contributor (Allen County Public Library Genealogy Center for volumes 2, 5; University of Pittsburgh Library System for volumes 1, 3, 4), gives the date for volumes 1, 2, 3, 4, 5 (all five volumes) and the flag `NOT_IN_COPYRIGHT` for volumes 1, 3, 4 only; the printed imprints read 1869 (volume 1), 1869 (volume 2), 1870 (volume 3), 1870 (volume 4), 1871 (volume 5), a state publication prepared "in compliance with acts of the legislature" and printed by the State Printer at Harrisburg. **No restricted item and no item without a text layer was used**; every file of the manifest was served with status 200 (`failed` is empty).

Read for context only, not parsed: *Pennsylvania at Gettysburg* (1904, 1914; local copies, no roll of names; the inscriptions above); the Revised Report on the Soldiers' National Cemetery (1867, lead for `roster-gettysburg-lists`).

## 4. What was checked

* **At build time (assertion)**: V1, V2 and V3 on every line written (`pa_rows.assert_row`, the rules of `r2lib.verify_rows`); a line that failed would not be written and would be listed. **verify_unit.py** (the official verifier) was run on every file by `pa_write.py` as it was written: 0 of 82 files ok; 0 lines; name_ok 0, remark_ok 0 (of which 0 needed a step over other words of the leaf), page_ok 0, page number null 0, rank_ok 0, rank empty 0, order_breaks 0. A run of `verify_unit.py --all --root data2/union/pa` through the machine lock is in `GOVERNANCE/horde/ws-rosters/union-pa/verify-union-pa.jsonl`.
* **Alignment of word boxes to the text layer (Measured)**: 5,435,238 of 5,435,238 words of the five word-box files (100.0 percent) are found in order in the pinned text; a word box that holds several words ("ed at") is shared out by character count. A line whose first name word is not in the text layer cannot be written (counted in the lost-name lines) and a remark word that is not is counted as flag W. 56 leaves have no word boxes (repeat scans of printed pages, section 5).
* **Pages compared by eye with the print (Measured; page images rendered from the item PDF through `archive.org/cors`, transient, never stored in the tree)**: 13 pages of 10 units; every printed line of each page was counted on the image and the stored lines were compared with the print. The record is `GOVERNANCE/horde/ws-rosters/union-pa/page-checks.json`.

| volume | leaf | printed page | unit | printed lines (counted on the image) | lines written | lines lost (name not in the text layer) | difference | note |
|---|---|---|---|---|---|---|---|---|
| 1 | 586 | 554 | u-pa-1st-pennsylvania-reserves | 34 | 34 | 0 | 0 |  |
| 1 | 592 | 560 | u-pa-1st-pennsylvania-reserves | 67 | 67 | 0 | 0 |  |
| 1 | 555 | 525 | u-pa-29th-pennsylvania-infantry | 74 | 53 | 21 | 0 |  |
| 1 | 1015 | 983 | u-pa-battery-b-1st-pennsylvania-light-artillery | 19 | 19 | 0 | 0 |  |
| 2 | 241 | 229 | u-pa-56th-pennsylvania-infantry | 72 | 72 | 0 | 0 |  |
| 2 | 395 | 383 | u-pa-3rd-pennsylvania-cavalry | 51 | 51 | 0 | 0 |  |
| 3 | 1360 | 1330 | u-pa-118th-pennsylvania-infantry | 56 | 56 | 0 | 0 |  |
| 3 | 155 | 135 | u-pa-8th-pennsylvania-cavalry | 54 | 54 | 0 | 0 |  |
| 4 | 662 | 630 | u-pa-149th-pennsylvania-infantry | 48 | 48 | 0 | 0 |  |
| 4 | 773 | 737 | u-pa-battery-h-3rd-pennsylvania-heavy-artillery-section | 16 | 16 | 0 | 0 |  |
| 4 | 775 | 739 | u-pa-battery-h-3rd-pennsylvania-heavy-artillery-section | 78 | 78 | 0 | 0 |  |
| 5 | 893 | 871 | u-pa-pennsylvania-independent-batteries-c-and-f | 77 | 77 | 0 | 0 |  |
| 5 | 920 | 898 | u-pa-pennsylvania-independent-batteries-c-and-f | 77 | 44 | 33 | 0 |  |

On these 13 pages the print has 723 lines; 669 were written and 54 were counted as lost-name lines; **0 lines are unaccounted for**. This is the page-level check that every printed line is a stored line or a counted loss; it is not the independent sample (the engineer who looked is the engineer who wrote the parser), and 13 pages are far fewer than the 299 to 628 lines per stratum of `PLAN.md` 4.4.

* **Reconciliation with the earlier family run (Measured; `pa_reconcile.py`)**: for each unit the new lines and the earlier rows are matched on the same leaf (or the next) and the same alphabetic words of the name. Totals: 112,783 new lines, 115,398 earlier rows, 37,666 matched, 75,117 new only, 77,732 earlier only, company differs on 3,299 matched lines. Per unit (matched / new only / earlier only):

| unit | new lines | earlier rows | matched | new only | earlier only | company differs |
|---|---|---|---|---|---|---|
| 11th Pennsylvania Infantry | 2,101 | 2,085 | 2,024 | 77 | 61 | 1 |
| 23rd Pennsylvania Infantry | 1,484 | 1,506 | 1,473 | 11 | 33 | 34 |
| 26th Pennsylvania Infantry | 1,541 | 1,553 | 1,517 | 24 | 36 | 4 |
| 27th Pennsylvania Infantry | 1,328 | 1,378 | 1,300 | 28 | 78 | 52 |
| 28th Pennsylvania Infantry | 2,744 | 2,732 | 2,619 | 125 | 113 | 282 |
| 29th Pennsylvania Infantry | 1,955 | 2,087 | 1,934 | 21 | 153 | 27 |
| 1st Pennsylvania Reserves | 1,123 | 1,154 | 1,109 | 14 | 45 | 15 |
| 2nd Pennsylvania Reserves | 858 | 871 | 849 | 9 | 22 | 18 |
| 5th Pennsylvania Reserves | 1,043 | 1,068 | 1,035 | 8 | 33 | 0 |
| 6th Pennsylvania Reserves | 1,076 | 1,078 | 1,059 | 17 | 19 | 2 |
| 9th Pennsylvania Reserves | 1,085 | 1,100 | 1,079 | 6 | 21 | 1 |
| 10th Pennsylvania Reserves | 1,175 | 1,135 | 1,108 | 67 | 27 | 19 |
| 11th Pennsylvania Reserves | 1,186 | 1,184 | 1,172 | 14 | 12 | 3 |
| 12th Pennsylvania Reserves | 1,142 | 1,103 | 1,077 | 65 | 26 | 6 |
| 13th Pennsylvania Reserves | 1,172 | 1,202 | 1,164 | 8 | 38 | 1 |
| Battery B, 1st Pennsylvania Light Artillery | 332 | 331 | 329 | 3 | 2 | 0 |
| Batteries F and G, 1st Pennsylvania Light Artillery | 665 | 266 | 250 | 415 | 16 | 0 |
| 1st Pennsylvania Cavalry | 1,628 | 1,656 | 1,612 | 16 | 44 | 40 |
| 46th Pennsylvania Infantry | 1,843 | 1,810 | 1,765 | 78 | 45 | 18 |
| 49th Pennsylvania Infantry | 1,474 | 1,511 | 1,461 | 13 | 50 | 24 |
| 53rd Pennsylvania Infantry | 2,037 | 2,262 | 1,978 | 59 | 284 | 438 |
| 56th Pennsylvania Infantry | 1,216 | 1,243 | 1,183 | 33 | 60 | 1 |
| 57th Pennsylvania Infantry | 1,644 | 1,717 | 1,611 | 33 | 106 | 717 |
| 2nd Pennsylvania Cavalry | 1,919 | none | | | | |
| 3rd Pennsylvania Cavalry | 1,998 | 2,344 | 1,911 | 87 | 433 | 317 |
| 61st Pennsylvania Infantry | 2,013 | none | | | | |
| 62nd Pennsylvania Infantry | 1,552 | 1,516 | 1,461 | 91 | 55 | 108 |
| 63rd Pennsylvania Infantry | 1,212 | 2,592 | 1,181 | 31 | 1,411 | 10 |
| 4th Pennsylvania Cavalry | 2,038 | none | | | | |
| 68th Pennsylvania Infantry | 970 | 996 | 11 | 959 | 985 | 11 |
| 69th Pennsylvania Infantry | 1,642 | 1,729 | 15 | 1,627 | 1,714 | 13 |
| 6th Pennsylvania Cavalry | 2,026 | 1,940 | 20 | 2,006 | 1,920 | 9 |
| 71st Pennsylvania Infantry | 1,613 | 2,129 | 12 | 1,601 | 2,117 | 11 |
| 72nd Pennsylvania Infantry | 1,571 | 1,316 | 10 | 1,561 | 1,306 | 10 |
| 73rd Pennsylvania Infantry | 1,223 | 1,106 | 11 | 1,212 | 1,095 | 9 |
| 74th Pennsylvania Infantry | 975 | 942 | 6 | 969 | 936 | 6 |
| 75th Pennsylvania Infantry | 1,241 | 1,353 | 10 | 1,231 | 1,343 | 10 |
| 81st Pennsylvania Infantry | 1,449 | 1,463 | 17 | 1,432 | 1,446 | 15 |
| 82nd Pennsylvania Infantry | 2,286 | 2,194 | 38 | 2,248 | 2,156 | 38 |
| 83rd Pennsylvania Infantry | 2,293 | 2,316 | 7 | 2,286 | 2,309 | 5 |
| 84th Pennsylvania Infantry | 1,236 | none | | | | |
| 88th Pennsylvania Infantry | 2,054 | 2,057 | 12 | 2,042 | 2,045 | 11 |
| 8th Pennsylvania Cavalry | 1,956 | 1,923 | 37 | 1,919 | 1,886 | 28 |
| 90th Pennsylvania Infantry | 1,533 | 1,588 | 23 | 1,510 | 1,565 | 23 |
| 91st Pennsylvania Infantry | 2,193 | 2,193 | 38 | 2,155 | 2,155 | 37 |
| 93rd Pennsylvania Infantry | 1,965 | 2,003 | 14 | 1,951 | 1,989 | 12 |
| 95th Pennsylvania Infantry | 2,309 | 2,332 | 45 | 2,264 | 2,287 | 45 |
| 96th Pennsylvania Infantry | 1,185 | 1,196 | 27 | 1,158 | 1,169 | 26 |
| 98th Pennsylvania Infantry | 1,968 | 1,973 | 17 | 1,951 | 1,956 | 17 |
| 99th Pennsylvania Infantry | 2,169 | 2,164 | 15 | 2,154 | 2,149 | 15 |
| 102nd Pennsylvania Infantry | 2,148 | 2,095 | 7 | 2,141 | 2,088 | 7 |
| 105th Pennsylvania Infantry | 2,043 | 1,990 | 16 | 2,027 | 1,974 | 16 |
| 106th Pennsylvania Infantry | 1,039 | 1,042 | 25 | 1,014 | 1,017 | 25 |
| 107th Pennsylvania Infantry | 1,815 | 1,849 | 9 | 1,806 | 1,840 | 9 |
| 109th Pennsylvania Infantry | 1,038 | 1,030 | 2 | 1,036 | 1,028 | 2 |
| 110th Pennsylvania Infantry | 1,514 | 1,563 | 9 | 1,505 | 1,554 | 9 |
| 111th Pennsylvania Infantry | 1,930 | 1,930 | 9 | 1,921 | 1,921 | 9 |
| 114th Pennsylvania Infantry | 1,096 | 1,109 | 10 | 1,086 | 1,099 | 10 |
| 115th Pennsylvania Infantry | 836 | 798 | 4 | 832 | 794 | 4 |
| 116th Pennsylvania Infantry | 1,648 | 1,703 | 51 | 1,597 | 1,652 | 51 |
| 118th Pennsylvania Infantry | 1,274 | 1,330 | 9 | 1,265 | 1,321 | 9 |
| 119th Pennsylvania Infantry | 1,239 | 1,227 | 1,209 | 30 | 18 | 128 |
| 121st Pennsylvania Infantry | 887 | 902 | 134 | 753 | 768 | 6 |
| 139th Pennsylvania Infantry | 1,103 | 1,144 | 3 | 1,100 | 1,141 | 3 |
| 140th Pennsylvania Infantry | 1,162 | 1,143 | 4 | 1,158 | 1,139 | 4 |
| 141st Pennsylvania Infantry | 1,060 | 1,067 | 3 | 1,057 | 1,064 | 3 |
| 142nd Pennsylvania Infantry | 941 | 960 | 3 | 938 | 957 | 3 |
| 143rd Pennsylvania Infantry | 1,518 | 1,534 | 7 | 1,511 | 1,527 | 7 |
| 145th Pennsylvania Infantry | 1,526 | 1,538 | 13 | 1,513 | 1,525 | 13 |
| 147th Pennsylvania Infantry | 1,149 | 1,154 | 13 | 1,136 | 1,141 | 13 |
| 148th Pennsylvania Infantry | 1,384 | 1,398 | 4 | 1,380 | 1,394 | 4 |
| 149th Pennsylvania Infantry | 1,548 | 1,554 | 6 | 1,542 | 1,548 | 5 |
| 150th Pennsylvania Infantry | 1,038 | 1,042 | 7 | 1,031 | 1,035 | 7 |
| 151st Pennsylvania Infantry | 935 | 929 | 1 | 934 | 928 | 1 |
| Battery H, 3rd Pennsylvania Heavy Artillery (section) | 237 | none | | | | |
| 153rd Pennsylvania Infantry | 992 | 918 | 10 | 982 | 908 | 10 |
| 155th Pennsylvania Infantry | 1,534 | 1,584 | 9 | 1,525 | 1,575 | 9 |
| 16th Pennsylvania Cavalry | 2,693 | 2,917 | 37 | 2,656 | 2,880 | 37 |
| 17th Pennsylvania Cavalry | 1,965 | 2,007 | 12 | 1,953 | 1,995 | 12 |
| 18th Pennsylvania Cavalry | 2,105 | 2,141 | 7 | 2,098 | 2,134 | 7 |
| Pennsylvania Independent Batteries C and F | 861 | none | | | | |
| Pennsylvania Independent Battery E | 388 | 403 | 387 | 1 | 16 | 387 |

* **Not run**: the independent sample of page images (R-G9, item roster-qa; no stratum of these files has been drawn), a second reading of any lost or damaged cell, a browser, any timing, the node tests of the page.

## 5. Anomalies seen

1. **Printed lines whose name the text layer lost: 2,879.** Largest numbers: 81st Pennsylvania Infantry 223, 2nd Pennsylvania Cavalry 190, 29th Pennsylvania Infantry 143, 53rd Pennsylvania Infantry 118, 84th Pennsylvania Infantry 115, 69th Pennsylvania Infantry 107, 6th Pennsylvania Cavalry 104, 28th Pennsylvania Infantry 86. On the 29th Pennsylvania page looked at (printed page 525) 21 of the 74 printed lines have no name in the text layer at all. On the page of Independent Battery F looked at (printed page 898) 33 of the 77 printed lines have none. They are not written; each is listed with leaf, position on the page, company, rank cell, date and remark in `diag/<unit>.json` (key `lost_name_lines`). A page image gives the name (gap EG-ROS-PA-01). Where the text layer lost the name, the rank and the date cell of a line together, the remark stands alone on its line: a remark that begins at the left edge of the remark column under a remark that ends with a full stop is counted as such a line, not as the second line of the remark above it (the rule is in `pa_page.py`; `DD-ROS-PA-07`).
2. **Rank cells lost: 31,666 lines have no rank** (flag R, 26.2 percent of the lines). On many pages the text layer has none of the ditto marks `...do` of the rank column. The rank is not guessed from the lines above (gap EG-ROS-PA-02).
3. **Date cells damaged or cut: 33,435 lines** (flag D, 27.6 percent). The muster year is the usual loss, as the earlier family run found (its README: the muster year is missing "on a large share of pages"). On the 149th Pennsylvania page looked at (printed page 630) 45 of the 48 lines have the date cell damaged: the text layer holds the month and not the day and the year. These lines are unknown for the inference "on the rolls" (gap EG-ROS-PA-03).
4. **Names damaged (flag N): 13,217 lines** (letters read as other letters, marks and digits inside names) (on the 149th Pennsylvania page looked at the print reads "John M. M'Cumber" and "Benj. B. M'Pherson", the text layer "John M. M'O'.imber" and "Btfiij. Ji. M'Fherson"). The name is printed as the layer has it; nothing is repaired. Names damaged beyond the patterns of the rule are not flagged (gap EG-ROS-PA-04).
5. **Name glued to rank: 738 lines** (flag J) were cut at the leader dots (section 2).
6. **Stray marks beside the lines: %s lines** (flag G; table rules read as `I`, `l`, `!`, `|`, `j`, scanner marks) stay in the remarks as the text layer has them; a middle initial that stands at the edge of the rank column ("Taylor, William H..") is kept in the name. A mark in front of the rank is removed from the rank field (the file would read it as a carried heading) and flagged.
7. **Order of the words of a line differs between text layer and page: 2,588 lines** (flag O); the cells file gives the page order.
8. **Company titles lost by the text layer: 9 units have a gap in the sequence of company letters** (28th Pennsylvania Infantry (after C: D missing); 56th Pennsylvania Infantry (after B: C missing); 56th Pennsylvania Infantry (after E: F missing); 74th Pennsylvania Infantry (after H: I missing); 114th Pennsylvania Infantry (after F: G missing); 115th Pennsylvania Infantry (after H: I missing); 121st Pennsylvania Infantry (after H: I missing); 149th Pennsylvania Infantry (after D: EF missing); 150th Pennsylvania Infantry (after A: B missing); 16th Pennsylvania Cavalry (after A: B missing)). The lines under the company before a gap may hold the lines of the missing company (flag Q, 2,010 lines); a damaged title whose letter was taken from the order of the titles is flagged C (6,997 lines). Company letters are not read from the page image (gap EG-ROS-PA-05).
9. **Repeat scans.** The word-box files hold no words for 56 leaves that the text layer does hold (the Internet Archive page-number file gives them no printed page): they are second scans of pages already read (for example volume 4 leaves 64 to 67 repeat leaves 62 and 63, the 121st Pennsylvania). They are not read twice. **Volume 4 holds pages 545 to 560 twice**: leaves 577-592 (the 145th and 147th Pennsylvania, in their place) and leaves 981-996 (between the 15th and the 16th Cavalry), whose printed pages in the item's page-number file read 945 to 960 while the text layer prints 545 to 560; 209 of 272 lines of leaves 982-986 and 158 of 213 lines of leaves 993-996 were found again by name on the leaves of the first set (`duplicate-leaves.json`). Only the first set is read.
10. **Pages that carry the end of the narrative above the roll**: 729 lines of narrative that stand above the first title of a roll (the last lines of the history of the regiment) are not lines of the roll and are not written; each is listed with its text in `diag/<unit>.json` (key `skipped_lines`, kind `prose`), as are the other lines that were set aside as no soldier line (footnotes, signature marks, "recruited at" lines, the heads that no head pattern recognised). A roll page that begins with narrative is the only place where lines above the first title are dropped.
11. **Three-months regiments of the same numbers.** Volume 1 first prints the three-months regiments of April 1861 (1st to 25th Regiments and the Erie Regiment) and then the three-years regiments from the Eleventh (re-organised) on. The 11th and the 23rd Pennsylvania of this work item are the three-years regiments; the three-months rolls of the same numbers (other men, other organizations) are not read (gap G-PA30). Bates numbers the Reserves 30 to 42, the First Artillery 43, the First Cavalry 44, and so on; the table in section 1 gives the number of each unit.
12. **Burial Record.** Each volume closes with a Burial Record (name, rank, date of death, place of death, grave; leaves volume 1 1350-1355; volume 2 1358-1376; volume 3 1373-1406; volume 4 1349-1355; volume 5 1366-1388) and an alphabetical index of field officers. They are not rolls of regiments and are not parsed; they name men buried at Gettysburg and elsewhere and belong to the item roster-gettysburg-lists (gap EG-ROS-PA-06; the earlier family run recorded the same as G-PA12). The ranges of the 84th and the 118th Pennsylvania end before the Burial Record of their volumes.
13. **Lines per unit and the earlier family run.** Where the earlier family run counted more rows than this run counts lines plus lost-name lines (for example the 63rd Pennsylvania: 2,592 earlier rows, 1,212 lines and 52 lost-name lines here; 62 of the earlier-only rows stand on leaves inside the leaf range of the unit and 1,349 outside it), the surplus stands on leaves outside the leaf range of the unit in Bates or on pages counted twice; `differences-<unit>.csv` lists every row. The roll of the 63rd fills 25 leaves (leaves 511 to 535): 1,264 lines on them is 51 per leaf, the 2,592 earlier rows would be 104 per leaf.
14. **Units with no row in the baseline order of battle** (46th Pennsylvania Infantry, 2nd Pennsylvania Cavalry, 61st Pennsylvania Infantry, 4th Pennsylvania Cavalry, 84th Pennsylvania Infantry, 107th Pennsylvania Infantry, 139th Pennsylvania Infantry, Battery H, 3rd Pennsylvania Heavy Artillery (section), Pennsylvania Independent Batteries C and F): the strength column is empty for them; the earlier family run recorded the 46th, 107th and 139th Pennsylvania and Thompson's Independent Battery C as absent from the repository order of battle (G-PA4).
15. **Words a copy audit by word list would meet in printed text**: see section 6 (computed from the files).

## 6. Gaps registered (proposals under `GOVERNANCE/horde/ws-rosters/proposed-register/`, lines appended to `rosters/GAPS.md`)

* **EG-ROS-PA-01** 2,879 printed lines whose name the text layer lost (not written; page-image reading needed). **EG-ROS-PA-02** the rank cell lost on 31,666 lines. **EG-ROS-PA-03** the date of muster damaged on 33,435 lines (the muster year usually); a second reading of the date column is owed. **EG-ROS-PA-04** names damaged by the text layer and not flagged; the independent sample (R-G9) of these files is not run. **EG-ROS-PA-05** company titles lost (9 units with a gap in the letters); company letters not checked on the page. **EG-ROS-PA-06** the statements of presence that no roll prints: the Burial Record of Bates (five volumes) and the 1863 casualty lists are lists of this kind (item roster-gettysburg-lists); the rolls name Gettysburg in the remark of 2,463 of 121,087 lines and print no place for the rest. **EG-ROS-PA-07** units without a baseline strength and the two sources of strength that differ (both shown, none chosen). **EG-ROS-PA-08** Battery H of the 3rd Pennsylvania Heavy Artillery served at Gettysburg as a section; Bates prints the roll of the whole battery and does not say who was in the section; the same holds for the detachment entries of the order of battle (G-PA5). **EG-ROS-PA-09** the independent sample of the 82 unit files (R-G9) has not been run.

**Copy audit (Measured, by word list over the unit files)**: 8 hits in 7 units: 107th Pennsylvania Infantry name "Claude" 1; 114th Pennsylvania Infantry name "AI" 1; 149th Pennsylvania Infantry name "AI" 1; 155th Pennsylvania Infantry name "AI" 1; 3rd Pennsylvania Cavalry name "Claude" 2; 88th Pennsylvania Infantry name "AI" 1; 95th Pennsylvania Infantry name "AI" 1. A printed word such as `Claude` in a name field is a printed given name and stays as printed (DD-STG-02); nothing in the flag files, the cells files, the pointer file or the report says how the files were made.

