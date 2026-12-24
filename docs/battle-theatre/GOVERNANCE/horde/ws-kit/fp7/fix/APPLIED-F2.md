# FP7 fix lane F2: applied

Groups: us-2c-1d, us-3c-2d, us-5c, us-6c, us-12c, army-hq, us-11c. Input: fp7/fix/IDS-F2.json (18 confirmed defects, 5 confirmed borderline, 0 unreadable).
Base: origin/main-2hmypf at de641a7e. Result: 63 lines changed (CHANGED-IDS-F2.json), one verify row per changed id (APPLIED-F2-VERIFY.jsonl, re-read after every edit), kept decisions in APPLIED-F2-KEPT.jsonl, ids of other groups in FAMILIES-OTHER-F2.json.

## The 23 ids
| id | ruling | what was done |
|---|---|---|
| us-2c-1d:0099, 0107, 0110, 0112 | defect: McKeen cited for 1 July | the sentence rewritten with what R076, R082, R087 and R092 print (31 lines, see the family) |
| us-2c-1d:0231 | defect: edit history in the note | '(it was 2 July before this review)' deleted, the two day sentences merged |
| us-2c-1d:0064 | borderline | '1.10 o'clock (the afternoon, since he arrived at 3 p. m.)'; whole note re-worded to pp. 367-370; note reading with crop |
| us-2c-1d:0082 | borderline | image_read (E. -> R., name) with its 300 dpi crop, value.note, scan record entry |
| us-3c-2d:0076 | borderline | last sentence softened |
| us-3c-2d:0085 | defect | the layer's full stop for the comma named; crop |
| us-3c-2d:0121 | defect | tier inferred; note rewritten; 'per cent,' named; crop |
| us-3c-2d:0131 | defect | tier inferred; note says the day is read from other sentences |
| us-3c-2d:0155 | defect | note rewritten (wagon train of the Second Division, the 84th has no row, Opp prints no figure); 'viz.' named; crop |
| us-5c:0007 | borderline | designation without '(Pennsylvania Reserves)', note says so |
| us-5c:0161 | defect | quote extended to the retirement and the command; the stray mark named; change.detail to the quote; crop |
| us-5c:0163 | defect | note: arrival 'about 1 p. m. of the 2d instant' (layer 3d) and 5 p. m.; no 'evening', no casualty return; crop |
| us-6c:0014 | defect | the nine-months sentence replaced (Stannard's brigade of the Third Division, First Army Corps); '(the Vermont Brigade)' out of the designation |
| us-6c:0124 | defect | the layer's '2 1 1 3' described as the wounded-enlisted cells and a stray 3; crop |
| us-6c:0158 | defect | note rewritten (3 July: own brigade plus the Third Brigade, co-operation with Crawford; the arrival sentence opens the paragraph) |
| us-6c:0166 | borderline | note rewritten; the page's dashes and the layer's spacing named; crop |
| us-12c:0016 | defect | bracket and comma of the layer named; crop (sibling us-12c:0014 the same) |
| us-12c:0063 | defect | follows 0064: quote 'Lieut. Col.', image_read of the same crop |
| us-12c:0106 | defect | the Baltimore sentence of 0108 (Lockwood two regiments; Wallace 'yesterday' = 3 July) |
| army-hq:0222 | defect | engaged 'partly'; detail names the Twentieth Maine and Chamberlain's report, carried by a new anchor on the report heading |

## Families (probed over every line of the seven groups; the rules over the 26 groups)
| family | found / fixed / kept | rule |
|---|---|---|
| McKeen (R078) cited with Brooke and Mulholland for a halt of 1 July that his report does not print; 'south' | 31 / 31 / 0 (us-2c-1d: 26 + 5 of the variant 'Brooke, McKeen, Mulholland reports') | FP7F2_FALSE_SENTENCE: 31 hits before, 0 after |
| layer's mark, comma, letter or spacing kept in a quote, note silent | 19 / 19 / 0 (us-12c:0014, 0016, 0063; us-3c-2d:0085, 0121, 0155; us-5c:0161, 0222-0224, 0226; us-6c:0166; us-2c-1d:0082, 0248-0250, 0320, 0332; us-11c:0178) | FP7F2_SAME_ROW_LAYER_SILENT (warning: 6 lines of other groups; 4 hits in us-5c before, 0 after) and FP7F2_QUOTE_MARK_SILENT (warning: cs-pender:0141; 6 hits in my groups before, 0 after) |
| false or unsupported sentences of other kinds (nine-months' brigade; 'runs the aggregates together'; 'evening' and the casualty return; 'corps trains'; Carr's table 'states no loss'; 'sixth entry is the second spell'; Wallace and Baltimore; 'which came from Baltimore'; Bartlett's Reserves 'under his orders'; 'the sentence before the quote'; 'about 1.10 p.m.'; 'Moody counts ...') | 12 / 12 / 0 | FP7F2_FALSE_SENTENCE |
| edit history in a note | 1 / 1 / 0 | FP7F2_NOTE_EDIT_HISTORY (0 hits in the 26 groups after) |
| documented tier with a unit or a day read from other sentences | 2 / 2 / 0 (us-3c-2d:0121, 0131); us-2c-1d:0175 kept (anchor prints the day) | none (an anchor decides; not a mechanical check) |
| nickname from another passage in a table designation | 3 / 3 / 0 (us-5c:0007, us-6c:0014, us-2c-1d:0009); 5 in other groups listed | none (the checker exempts a note that names the source) |
| 'not_stated' beside a printed engagement | 1 / 1 / 2 (army-hq:0212, 0228 kept) | FP7F2_ENGAGED_PRINTED (0 hits in the 26 groups) |
| the OR27-1 p. 450 figure (killed 21 on the scan, 31 in the layer) | 0 lines of the seven groups cite pages 449-451 (probed by printed_page) | listed in FAMILIES-OTHER-F2.json: us-2c-2d3d:0301 and the page's other lines |
| 'scan not held' waivers, 'July 3' for Lockwood's 'July 2', dpi/page errors, name-letter I./J. | probed over the seven groups: no new hit (the existing rules stand at error with 0 hits) | existing |

## Not done / limits
- army-hq:0212 and 0228 keep value.detail without the regiment's name (CLAIM_TOKENS_IN_SUPPORT) and engaged 'not_stated'; their notes state the scope.
- The seven groups were not re-read line by line beyond the ids and the probes above; the rate of fresh faults in lines that were not sampled is the business of the next control sample.
