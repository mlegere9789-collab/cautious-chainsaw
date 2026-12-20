"""Second-source data of tools/bt/law_lrt.py (2026-12-20, DEC-LAW3): the read of the witnesses that could be a SECOND source for the clocks and places of Law's brigade on 2 July 1863.

law_lrt_data.py merges this module at its end (SOURCES, CITES, FCITES, ROWS, CONFLICTS, STOP_DRAFTS), so the original data above it stays as DEC-LAW1/2 left it and every change that DEC-LAW3 makes
to a row is written here, where it can be read in one place.

The plan's ledger rule (PDF D.7, E.1): a claim is `documented` with two INDEPENDENT sources or one Tier 1 source; a later account that copies an earlier one is linked and does not count; corroboration
counts only independent witnesses (two accounts copying the same report are one). A placement stop needs a printed clock and a gazetteer place that is not a road, the unit AT the place.
The witness groups (WITNESS below) say which accounts are one witness:
  oates       Oates's report of 1863 (OR27-2-R444), his article of 1878 (SHSP vol. 6) and his book of 1905 (the book repeats and revises the article): ONE witness
  law         Law, Battles and Leaders vol. 3 (1886); Norton (1913) copies him for the report: ONE witness
  longstreet  Longstreet's report of 1863 (R430), his paper of 1878 (SHSP vol. 5) and his book of 1896: ONE witness
  hood        Hood's letter of 1875 (SHSP vol. 4) and the same letter reprinted in 'Advance and Retreat' (1880): ONE witness
  scruggs, perry, campbell, sheffield, work, manning, bane, bryan, benning, chamberlain, rice, barnes: each one witness (OR27 reports of 1863)
  maine1898   the compiler of 'Maine at Gettysburg' (1898): one witness, derivative in part of the reports it cites
Every quote is copied from the OCR text (errors kept); law_lrt.py finds each again exactly once at stored offsets and on the printed page of the running heads.
No default is chosen anywhere (Law cl. 6).
"""

D, I, S, U = 'documented', 'inferred', 'supported', 'unsupported'

# ---- OR27 quotes added (record id, exact quote, note)
CITES2 = {
    'br_4': ('OR27-2-R456', "About 4 p. m. on the 2d instant, General Hood's division was drawn up in line of battle, fronting the heights occupied by the enemy", 'Lieut. Col. K. Bryan, Fifth Texas'),
    'br_law': ('OR27-2-R456', "The Fifth Texas Regiment occupied the right of the brigade, resting on General Law's left, whose brigade was the one of direction", ''),
    'be_23': ('OR27-2-R458', "Aljout 2 or 3 p. m. on July 2, ultimo, I was informed by", "OCR 'Aljout' for About; Brig. Gen. H. L. Benning; the sentence continues after a line break 'Major- Cleneral Hood' (next key)"),
    'be_hood': ('OR27-2-R458', "Cleneral Hood that his division, as the right of Lieutenant-Geueral Longstreet's corps, was about to attack the left of the enemy's line", "OCR 'Cleneral' for General, 'Geueral' for General"),
    'be_follow': ('OR27-2-R458', "in the attack my brigade would follow Law's hrigade at the distance of about -400 yards", "OCR 'hrigade' for brigade, '-400' for 400"),
}

HEADS_NOTE = ("printed page: the number of the nearest numbered running head before the quote (a quote before the first numbered head of its article is on the page before that head); "
              "tools/bt/law_lrt.py head_page checks that the numbered heads of the article follow each other by one")

SOURCES2 = {
    'SHSP-4-HOOD': dict(source_id='SHSP-4-HOOD', file='tmp/library/ws9/SHSP-04__southernhistoricv4sout_djvu.txt', ledger='acquired_2.json', sha256_ledger='6bb81a6a226d7af38a2061f4512c4c894495423b738de723ef1a132ab10d2a94', page='heads',
                        heads=dict(start=r'Letter\s+from\s+General\s+John\s+B\.\s+Hood\.\s*\n', span=16000, rx=r"^(?=[^\n]*\d{2,3})[^\n]*(?:Southern\s+Historical\s+Society\s+Papers|Causes\s+of\s+Le\S*\s+Defeat\s+at\s+Gettysburg)[^\n]*$"),
                        work="Southern Historical Society Papers, vol. 4 (Richmond, 1877): 'Letter from General John B. Hood', New Orleans, 28 June 1875, pp. 145-150",
                        author='Maj. Gen. John B. Hood, C. S. A. (commanded the division until he was wounded on 2 July)', page_basis=HEADS_NOTE, group='hood',
                        source_class=("participant's letter of 28 June 1875 to General Longstreet, written twelve years after the event 'from memory' in the Gettysburg controversy (plan E.1 Tier 3: letters and memoirs written years later, "
                                      "Southern Historical Society Papers; Lost Cause material, tagged for distortion risk); not a lead; one witness (his book 'Advance and Retreat', 1880, reprints the same letter and is not a second witness); "
                                      "the letter never names Law or his brigade")),
    'SHSP-6-OATES': dict(source_id='SHSP-6-OATES', file='tmp/library/ws9/SHSP-06__southernhistoricv6sout_djvu.txt', ledger='acquired_2.json', sha256_ledger='366be018544b81d50dcff7f3c965394a5c520c335da9f687a2b28307c0e3c51a', page='heads',
                         heads=dict(start=r'Gettysburg\S*\s+The\s+Battle\s+on\s+the\s+Right\.\s*\n\s*\n\s*By\s+Colonel\s+Wm\.\s+C\.\s+Oates', span=32000, rx=r"^(?=[^\n]*\d{2,3})[^\n]*(?:Southern\s+Historical\s+Society\s+Papers|Battle\s+on\s+the\s+Right)[^\n]*$"),
                         work="Southern Historical Society Papers, vol. 6 (Richmond, 1878): Col. Wm. C. Oates, 'Gettysburg—The Battle on the Right', pp. 172-182",
                         author="Col. William C. Oates, C. S. A., commanding the 15th Alabama (the regiment in the center of Law's brigade)", page_basis=HEADS_NOTE, group='oates',
                         source_class=("participant's account written about fifteen years after the event for the Society's Gettysburg controversy (plan E.1 Tier 3: Southern Historical Society Papers; Lost Cause context, tagged); "
                                       "the same witness as his report of 1863 (OR27-2-R444) and as his book of 1905, which repeats and revises this article, so it counts with them as ONE witness; not a lead")),
    'OATES-1905': dict(source_id='OATES-1905', file='tmp/library/law3/01897724_3053_djvu.txt', ledger='acquired_4.json', sha256_ledger='8e2957485e58aeed57c01ad63f49f3cd198ad6298ffd41581df6c22d35f594e3', page='heads',
                       heads=dict(start=r'BATTLE\s+OF\s+GETTYSBURG\s+SECOND\s+DAY\s*\n\s*\n\s*The\s+Fifteenth\s+Arrives\s+Upon\s+the\s+Field', span=70000, rx=r"^[^\n]*BATTLE\s+OF\s+GETTYSBURG\s*[\u2014-]?\s*SECOND\s+DAY[^\n]*$"),
                       work="William C. Oates, The War Between the Union and the Confederacy and Its Lost Opportunities (New York: Neale, 1905), chapter 'Battle of Gettysburg: Second Day', pp. 206-219",
                       author="Col. William C. Oates, C. S. A., commanding the 15th Alabama", page_basis=HEADS_NOTE, group='oates',
                       source_class=("participant's memoir published 42 years after the event (plan E.1 Tier 3: postwar memoirs); it repeats and revises the author's article of 1878 (SHSP vol. 6) and so is the same witness: it counts with SHSP-6-OATES "
                                     "and OR27-2-R444 as ONE witness (a later account that copies an earlier one is linked, not independent); not a lead")),
    'LONG-1896': dict(source_id='LONG-1896', file='tmp/library/ws9/LONGSTREET-1896__frommanassastoap00longuoft_djvu.txt', ledger='acquired_2.json', sha256_ledger='1eba027506ab4ec71d07cea178e14af314246cba9aa6760b581b8efb97bd4df6', page='heads',
                      heads=dict(start=r'CHAPTER\s+XXVI[IL1]\.?\s+GETTYSBURG\s+SECOND\s+DAY\.', span=15000, rx=r"^(?=[^\n]*\d{2,3})[^\n]*(?:GETTYSBURG\s*[\u2014-]*\s*SECOND\s+DAY\.|FROM\s+MANASSAS\s+TO\s+APPOMATTOX\.)[^\n]*$"),
                      work="James Longstreet, From Manassas to Appomattox (Philadelphia: Lippincott, 1896), chapter XXVII 'Gettysburg, Second Day', pp. 361-",
                      author='Lieut. Gen. James Longstreet, C. S. A. (commanded the First Corps)', page_basis=HEADS_NOTE, group='longstreet',
                      source_class=("corps commander's memoir published 33 years after the event (plan E.1 Tier 3); not an eye-witness of Law's march (he gives the orders he issued and the march as he learnt it); the same witness as his report of 1863 "
                                    "(OR27-2-R430) and his paper in SHSP vol. 5, so ONE witness with them; not a lead")),
    'SHSP-5-LONG': dict(source_id='SHSP-5-LONG', file='tmp/library/ws9/SHSP-05__southernhistoricv5sout_djvu.txt', ledger='acquired_2.json', sha256_ledger='67a558806b831ca38de5fd863f80d4fb163cb3df92e19736a4cace489d949ae2', page='heads',
                        heads=dict(start=r'I\s+sincerely\s+regret\s+that\s+I\s+cannot\s+still\s+rest\s+upon\s+that\s+letter', span=30000, rx=r"^(?=[^\n]*\d{2,3})[^\n]*(?:Southern\s+Historical\s+Society\s+Papers|Causes\s+of\s+Le\S*\s+Defeat\s+at\s+Gettysburg)[^\n]*$"),
                        work="Southern Historical Society Papers, vol. 5 (Richmond, 1878): the paper signed by Lieut. Gen. James Longstreet under the running head 'Causes of Lee's Defeat at Gettysburg' (here pp. 58-63)",
                        author='Lieut. Gen. James Longstreet, C. S. A. (first-person text of the paper)', page_basis=HEADS_NOTE, group='longstreet',
                        source_class=("corps commander's paper of 1878, fifteen years after the event, in the Society's Gettysburg controversy (plan E.1 Tier 3; Lost Cause context, tagged); the same witness as his report of 1863 (OR27-2-R430) and "
                                      "his book of 1896, so ONE witness with them; not a lead")),
    'BL-3-LONG': dict(source_id='BL-3-LONG', file='tmp/library/misc/battlesleadersof03cent_djvu.txt', ledger='acquired.json', sha256_ledger='f42a03bbd58faf8934063662f892771115c5dee5ac4be631ca8f55d5543bcfcf', page='anchors',
                      anchors=[(r"LEE'S\s+RIGHT\s+\S+\s+AT\s+GETTYSBURG\.\s*\n+\s*341\b", '341'), (r"\n\s*342\s*\n+\s*LEE'S\s+RIGHT\s+WING", '342'), (r"LEE'S\s+RIGHT\s+\S+\s+AT\s+GETTYSBURG\.\s+343\b", '343')],
                      work="Battles and Leaders of the Civil War, vol. 3 (New York: Century, [1887-1888]): James Longstreet, 'Lee's Right Wing at Gettysburg', pp. 339-354",
                      author='Lieut. Gen. James Longstreet, C. S. A. (commanded the First Corps)',
                      page_basis="printed page: the page of the last running head whose number the OCR kept (341, 342, 343) before the quote; tools/bt/law_lrt.py anchor_page",
                      group='longstreet',
                      source_class=("corps commander's article of 1886 in the Century series, 23 years after the event (plan E.1 Tier 3: Century articles written years later); the same witness as his report of 1863 (OR27-2-R430), his paper of 1878 and his book of 1896, "
                                    "so ONE witness with them; independent of Oates and of Law; not a lead")),
    'ME-GB-1898': dict(source_id='ME-GB-1898', file='tmp/library/misc/maineatgettysbu01commgoog_djvu.txt', ledger='acquired.json', sha256_ledger='6543c84d612b6f9b3889d86351f634ee1377ec44a732ab98949148d311758fd9', page='heads',
                       heads=dict(start=r'Meanwhile,\s+Hood\s+being\s+wounded', span=9000, rx=r"^(?=[^\n]*\d{2,3})[^\n]*(?:MAINE\s+AT\s+GETT\S+|FOURTH\s+REGIMENT\s+\S+)[^\n]*$"),
                       work="Maine at Gettysburg: Report of Maine Commissioners (Portland: Lakeman, 1898), narrative of the Fourth Maine Infantry at Devil's Den, pp. 161-164",
                       author='the Maine Gettysburg Commissioners (compiler of the narrative; Union side)', page_basis=HEADS_NOTE, group='maine1898',
                       source_class=("state monument-commission volume published 35 years after the event (plan E.1 Tier 3: state monument volumes written 1889 to 1914), a compiler's narrative that draws on the official reports it cites "
                                     "(Ward, Bane) and on the 4th Maine's own account: derivative in part, so its clock is not independent of those reports; Union side; not a lead; single source")),
}

FCITES2 = {
    # --- Hood's letter of 28 June 1875 (SHSP vol. 4)
    'ho_noreport': dict(src='SHSP-4-HOOD', quote="I failed to make a report of the operations of my division around Suffolk, Va., and of its action in the battle of Gettysburg, in consequence of a", note="the sentence continues after a page head: 'wound winch I received in this engagement' (next key)"),
    'ho_noreport2': dict(src='SHSP-4-HOOD', quote="wound winch I received in this engagement", note="OCR 'winch' for which"),
    'ho_noreport3': dict(src='SHSP-4-HOOD', quote="prevented me from submitting, subsequently, a report"),
    'ho_sunrise': dict(src='SHSP-4-HOOD', quote="which, after a hard march, we reached before or at sunrise on the 2d of July"),
    'ho_two_hours': dict(src='SHSP-4-HOOD', quote="my troops were allowed to halt and rest only about two hours, during the night from the 1st to the 2d of July"),
    'ho_three': dict(src='SHSP-4-HOOD', span=("afternoon— about three o'clock — it was decided to no longer await Pickett's division", "McLaws moved off, and I followed with my division"), note="the OCR prints 'afternoon— about three o'clock — it was decided'"),
    'ho_emmet': dict(src='SHSP-4-HOOD', quote="As soon as I arrived upon the Emmettsburg road I placed one or two batteries in position and opened fire"),
    'ho_peach': dict(src='SHSP-4-HOOD', quote="In about twenty minutes after reaching the peach orchard I was severely wounded in the arm, and borne from the field"),
    # --- Oates, SHSP vol. 6 (1878)
    'o78_span_move': dict(src='SHSP-6-OATES', span=("we were ordered to cook rations and be ready to move at 4 o'clock A. M.", "between twenty and twenty-five miles")),
    'o78_span_arr': dict(src='SHSP-6-OATES', span=("it arrived on the field within sight of Gettysburg", "on an eminence in our front")),
    'o78_crest': dict(src='SHSP-6-OATES', quote="Finally, Hood marched across the rear of McLaws and went into line on the crest of a little ridge, with Benning's brigade in rear of his centre, constituting a second line"),
    'o78_span_line': dict(src='SHSP-6-OATES', span=("This line was in the general direction of the Emmettsburg road", "Law's brigade constituted the right of Hood's line")),
    'o78_span_34': dict(src='SHSP-6-OATES', span=("Thus formed, between three and four o'clock", "Then our whole line advanced in quick time")),
    'o78_foot': dict(src='SHSP-6-OATES', quote="When crossing the little run we received the first fire from the Federal infantry, posted behind a stone fence near the foot of Round Top mountain"),
    'o78_top': dict(src='SHSP-6-OATES', quote="I pressed forward until I reached the top and the highest point on top of Round Top"),
    'o78_halt': dict(src='SHSP-6-OATES', quote="During my halt, which continued less than ten minutes"),
    'o78_47': dict(src='SHSP-6-OATES', span=("seventh Alabama regiment was on my immediate left", "halted in line with my regiment on Round Top"), note="the quote begins after the line break of 'Forty-' / 'seventh'"),
    # --- Oates, 1905
    'o05_span_move': dict(src='OATES-1905', span=("ordered to CDnk rations and to be ready to move at three o'clock A. M.", "having marched twenty-five miles")),
    'o05_span_arr': dict(src='OATES-1905', span=("it arrived on the field within sight of Gettysburg", "on Seminary Ridge")),
    'o05_span_line': dict(src='OATES-1905', span=("This line crossed the Emmitsburg Road", "Great Round Top Mountain")),
    'o05_span_330': dict(src='OATES-1905', span=("Thus formed, about 3.30 o'clock P M., both battalions of artillery opened fire", "within a few minutes our line advanced in quick time")),
    'o05_span_formed': dict(src='OATES-1905', span=("The extreme right of Hood's line was considerably in advance", "both battalions of artillery opened fire")),
    'o05_plum': dict(src='OATES-1905', span=("through an open field about three or four hundred yards", "the open valley of Plum Run")),
    'o05_den': dict(src='OATES-1905', quote="the Forty-fourth Alabama was directed to the left to attack the Devil's Den"),
    'o05_obs': dict(src='OATES-1905', quote="My right lay exactly where the observatory now stands, and the line extended down the slope westward"),
    'o05_vincent10': dict(src='OATES-1905', quote="reached this position ten minutes before my arrival"),
    # --- Longstreet, From Manassas to Appomattox (1896) and SHSP vol. 5 (1878)
    'lg96_eleven': dict(src='LONG-1896', quote="It was eleven o'clock when General Lee's order was issued, but he had ordered Law's brigade to its division, and a wait of thirty minutes was necessary for it to get up"),
    'lg96_span_law': dict(src='LONG-1896', span=("Law had received his orders at three in the morning", "to reach the field of Gettysburg")),
    'lg96_two': dict(src='LONG-1896', quote="Hood's division was in two lines, \u2014 Law's and Robertson's brigades in front, G. T. Anderson's and Benning's in the second line"),
    'ls78_eleven': dict(src='SHSP-5-LONG', quote="It was fully 11 o'clock when General Lee arrived at this conclusion and ordered the movement"),
    'ls78_law': dict(src='SHSP-5-LONG', quote="Law's brigade, which had been put upon picket duty, was ordered to rejoin my command"),
    'ls78_forty': dict(src='SHSP-5-LONG', quote="We awaited about forty minutes for these troops and then moved forward"),
    'lg_bl3_330': dict(src='BL-3-LONG', quote="the advance was ordered \u2014 at half-past 3 o'clock in the afternoon", note="the sentence begins 'As soon as the troops were in position, and we could find the points against which we should march'; the OCR dash is kept"),
    # --- Oates (1878; 1905): the end of the fight and the night
    'o78_sunset': dict(src='SHSP-6-OATES', quote="This was just about sunset, and the fighting all along our line had pretty well ceased"),
    'o78_span_night': dict(src='SHSP-6-OATES', span=("carried back near to the point from which our advance commenced", "bivouacked for the night")),
    'o05_retire': dict(src='OATES-1905', quote="with directions to retire to the open field at the foot of the mountain on the line of our advance"),
    'o05_bivouac': dict(src='OATES-1905', quote="It was dark when my regiment reached the valley, and here we bivouacked for the night"),
    # --- Maine at Gettysburg (1898), the Fourth Maine at Devil's Den
    'mn_span_44': dict(src='ME-GB-1898', span=("the two regiments moved by their left flank to a point about two hundred yards from Devil's Den", "appeared the 44th Alabama, its right upon the flank of Colonel Walker")),
}

# witness group of every citation key that enters a matrix witness (OR27 keys by their writer)
WITNESS = {
    'lo_noon': 'longstreet', 'lo_delay': 'longstreet', 'lo_4pm': 'longstreet', 'sc_330': 'scruggs', 'sc_night': 'scruggs', 'sc_march': 'scruggs', 'sh_march': 'sheffield', 'pe_5': 'perry',
    'wo_4': 'work', 'ma_4': 'manning', 'ba_430': 'bane', 'oa_top': 'oates', 'oa_foot': 'oates', 'ch_4': 'chamberlain', 'ch_9': 'chamberlain', 'ch_slope': 'chamberlain', 'ch_pris': 'chamberlain',
    'br_4': 'bryan', 'be_23': 'benning', 'be_hood': 'benning', 'be_follow': 'benning', 'sc_night': 'scruggs',
}
for _k, _v in list(FCITES2.items()):
    WITNESS[_k] = SOURCES2[_v['src']]['group']
for _k in ('bl_3am', 'bl_span_noon', 'bl_span_past4', 'bl_near5', 'bl_span_near5', 'bl_reached', 'bl_formed', 'bl_hour', 'bl_span_swept', 'bl_span_night', 'bl_breastwork', 'bl_held', 'bl_right'):
    WITNESS[_k] = 'law'


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------
# new rows (DEC-LAW3)
SINGLE_O = "single witness (Oates: his report R444, SHSP vol. 6 and his book are one witness; plan Tier 3)"
SINGLE_L = "single witness (Longstreet: his report R430, SHSP vol. 5 and his book are one witness; plan Tier 3)"
SINGLE_H = "single witness (Hood's letter of 1875; his book reprints it; plan Tier 3)"

ROWS2 = [
    dict(id='LAW-011', time_window_raw='Jul 2 morning: 3 o\'clock (Law), ready at 3 and in motion near 4 o\'clock (Oates 1905), 4 o\'clock A. M. (Oates 1878), orders at three (Longstreet 1896); no hour in the reports of 1863', place='New Guilford (not in the gazetteer) toward Gettysburg',
         actors="Law's brigade (4th, 15th, 44th, 47th, 48th Alabama)",
         event="The hour at which Law's brigade left New Guilford on 2 July: the reports of 1863 print none; three later accounts print three, four and 'near 4 o'clock'.", tier=I,
         subs=[
             ["Scruggs (Fourth Alabama): on the morning of the 2d the regiment took up the line of march from Now Guilford in the direction of Gettysburg (no hour)", D, S, ['sc_march'], "OCR 'Now' for New"],
             ["Law (B&L-3): at 3 o'clock on the morning of the 2d, under orders from General Longstreet, he moved toward Gettysburg", I, S, ['bl_3am'], "single witness (Law, B&L-3, plan Tier 3)"],
             ["Oates (SHSP vol. 6, 1878): the brigade was ordered to cook rations and be ready to move at 4 o'clock A. M.; when that hour came it was put in motion", I, S, ['o78_span_move'], SINGLE_O],
             ["Oates (book, 1905): the brigade was ordered to cook rations and be ready to move at three o'clock A. M.; it was near 4 o'clock when it was put in motion", I, S, ['o05_span_move'], SINGLE_O + "; the book revises the article of 1878, which has 4 o'clock"],
             ["Longstreet (book, 1896): Law had received his orders at three in the morning", I, S, ['lg96_span_law'], SINGLE_L],
         ],
         scenarios=[
             dict(id='A', value="3 o'clock on the morning of 2 July: the brigade moves (Law)", basis="Law (B&L-3, about 24 years later): 'At 3 o'clock on the morning of the 2d ... I moved as rapidly as possible toward Gettysburg'; single witness (Law, plan Tier 3)", tier=I, citations=['bl_3am']),
             dict(id='B', value="4 o'clock A. M.: the brigade is put in motion when that hour came (Oates, 1878)", basis="Oates (SHSP vol. 6, 1878): 'be ready to move at 4 o'clock A. M. When that hour came, the brigade was put in motion'; one witness with scenario C", tier=I, citations=['o78_span_move']),
             dict(id='C', value="ready at three o'clock A. M., in motion near 4 o'clock (Oates, 1905)", basis="Oates (book, 1905): 'ready to move at three o'clock A. M. It was near 4 o'clock when the brigade was put in motion'; the book revises the article, one witness with scenario B", tier=I, citations=['o05_span_move']),
             dict(id='D', value="orders received at three in the morning (Longstreet, 1896); the hour of the departure is not printed", basis="Longstreet (book, 1896): 'Law had received his orders at three in the morning, and had marched twenty-three miles'; a corps commander's later statement of the hour of the order, not of the departure; single witness (Longstreet, plan Tier 3)", tier=I, citations=['lg96_span_law']),
             dict(id='E', value='the morning of the 2d, no hour (Scruggs, 4th Alabama; Sheffield, 48th Alabama)', basis="The two reports of 1863 that name the march print the morning of the 2d and no hour", tier=D, citations=['sc_march', 'sh_march']),
         ],
         gaps_open=["the hour of the departure in a report of 1863: none of the five Alabama reports prints one; the later accounts differ by an hour (3 o'clock, near 4 o'clock, 4 o'clock); no scenario is chosen, and the plan's row T2-048 (03:00 and 06:00) stays unsupported",
                    "Longstreet's 'orders at three in the morning' is the hour of an order, not of the departure, and Oates's two accounts of the hour differ from each other (one witness)"],
         searched_ids=['route_words', 'clocks_hood_div'], register='law-lrt-no-road-or-hour-of-the-march'),
    dict(id='LAW-012', time_window_raw="Jul 2 before or at sunrise (the division); about three o'clock (the decision to move to the right); no hour for the line", place='the heights of Gettysburg; the Emmettsburg road; the peach orchard',
         actors="Hood's division (Hood's own letter; the letter never names Law or his brigade)",
         event="Hood's own account, written in June 1875: the division reached Gettysburg before or at sunrise; about three o'clock it was decided to move to the extreme right and attack up the Emmettsburg road; he was wounded about twenty minutes after reaching the peach orchard.", tier=I,
         subs=[
             ["Hood (SHSP vol. 4, 28 June 1875): he failed to make a report of the operations of his division around Suffolk and of its action in the battle of Gettysburg in consequence of a wound received in the engagement", I, S, ['ho_noreport', 'ho_noreport2'], SINGLE_H],
             ["Hood: later wounds and duties prevented him from submitting, subsequently, a report", I, S, ['ho_noreport3'], SINGLE_H],
             ["Hood: his division reached Gettysburg 'before or at sunrise on the 2d of July' after a hard march", I, S, ['ho_sunrise'], SINGLE_H + "; the statement is of the division, not of Law's brigade"],
             ["Hood: on the march his troops were allowed to halt and rest only about two hours, during the night from the 1st to the 2d of July", I, S, ['ho_two_hours'], SINGLE_H],
             ["Hood: in the afternoon, about three o'clock, it was decided no longer to await Pickett's division but to proceed to the extreme right and attack up the Emmettsburg road; McLaws moved off and Hood followed with his division", I, S, ['ho_three'], SINGLE_H + "; a clock of the decision and of the start, not of the line"],
             ["Hood: as soon as he arrived upon the Emmettsburg road he placed one or two batteries in position and opened fire", I, S, ['ho_emmet'], SINGLE_H + "; no clock"],
             ["Hood: about twenty minutes after reaching the peach orchard he was severely wounded in the arm and borne from the field", I, S, ['ho_peach'], SINGLE_H + "; no clock"],
         ],
         gaps_open=["Hood's letter never names Law or his brigade: it is not a second witness for any clock or place of Law's brigade, only for the division's start toward the right (about three o'clock) and for its own wound",
                    "Hood's sunrise arrival of the division is his statement alone and differs from the others as to the day's order of events (Longstreet R430 has the division near general head-quarters in the morning and Law's brigade joining about noon); a letter 'from memory' twelve years later is carried as a single-witness statement, with no default",
                    "no hour for the formation of the line, for the step-off or for the places of the regiments: the letter prints none"],
         searched_ids=['hood_reports', 'place_words_hood_div'], register='law-lrt-no-law-or-hood-report'),
    dict(id='LAW-013', time_window_raw='Jul 2 (no hour printed with any statement of the summit of Round Top)', place='Big Round Top: the top, the highest point of the mountain; the western slope (Chamberlain)',
         actors="15th and 47th Alabama (Oates's own regiment and the regiment on his left); the 20th Maine opposite",
         event="The 15th Alabama (and the 47th beside it) reaches the top of Big Round Top before the fight on Vincent's spur: Oates says so in three accounts (one witness); Chamberlain puts the defeated enemy on the western slope of the Great Round Top; no printed clock goes with the summit.", tier=I,
         subs=[
             ["Oates (Fifteenth Alabama, in his report): his right passed over the top of the mountain, on the right of the line", D, S, ['oa_top'], ''],
             ["Chamberlain (Twentieth Maine): after the charge he had cleared the valley and driven the enemy up the western slope of the Great Round Top", D, S, ['ch_slope'], ''],
             ["Oates (SHSP vol. 6, 1878): he pressed forward until he reached the top and the highest point on top of Round Top, and halted there less than ten minutes", I, S, ['o78_top', 'o78_halt'], SINGLE_O],
             ["Oates (1878): the Forty-seventh Alabama was on his immediate left and halted in line with his regiment on Round Top", I, S, ['o78_47'], SINGLE_O],
             ["Oates (book, 1905): his right lay exactly where the observatory now stands, and the line extended down the slope westward", I, S, ['o05_obs'], SINGLE_O],
             ["Oates (1905): Vincent's brigade reached the ledge of rocks ten minutes before his arrival there", I, S, ['o05_vincent10'], SINGLE_O + "; a span between two of his own moments, not a clock"],
         ],
         gaps_open=["a printed clock for the summit of Big Round Top: none of Oates's three accounts, none of the Alabama reports and not Chamberlain prints one (Oates gives 'less than ten minutes' of halt and 'about five minutes' before Captain Terrell came); with no clock the pair of clock and place that a stop needs is not printed anywhere, in one source or two",
                    "the 15th Alabama on the summit is Oates's statement in three texts (one witness); the opposing report names no Alabama regiment on the summit, only the enemy driven up its western slope and prisoners 'mainly from the Fifteenth and Forty-seventh Alabama'"],
         searched_ids=['route_words'], register='law-lrt-no-clock-on-big-round-top'),
]


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------
def _row(rows, rid):
    return next(r for r in rows if r['id'] == rid)


def patch_rows(ROWS):
    """add the DEC-LAW3 sub-claims, scenarios and gaps to rows of DEC-LAW1/2 (nothing of theirs is removed except the one gap that this follow-up closes)"""
    r = _row(ROWS, 'LAW-002')
    r['subs'] += [
        ["Oates (SHSP vol. 6, 1878): the brigade arrived on the field within sight of Gettysburg at about 2 o'clock P. M., having marched, as he recollected, between twenty and twenty-five miles", I, S, ['o78_span_move'], SINGLE_O],
        ["Oates (book, 1905): the brigade arrived on the field at about 2 o'clock P M., having marched twenty-five miles", I, S, ['o05_span_move'], SINGLE_O + "; the book revises the article"],
        ["Longstreet (book, 1896): Law had marched twenty-three miles, the battle-ground was still five miles off, and Law completed his march of twenty-eight miles in eleven hours", I, S, ['lg96_span_law'], SINGLE_L],
    ]
    r['scenarios'] += [
        dict(id='E', value='between twenty and twenty-five miles (Oates, 1878); twenty-five miles (Oates, 1905)', basis="Oates (SHSP vol. 6, 1878): 'between twenty and twenty-five miles'; his book of 1905 has 'twenty-five miles': one witness, written 15 and 42 years later (plan Tier 3)", tier=I, citations=['o78_span_move', 'o05_span_move']),
        dict(id='F', value='twenty-three miles marched, twenty-eight miles in eleven hours to the field (Longstreet, 1896)', basis="Longstreet (book, 1896): 'Law ... had marched twenty-three miles ... Law completed his march of twenty-eight miles in eleven hours'; a corps commander's figures, written 33 years later (plan Tier 3); single witness", tier=I, citations=['lg96_span_law']),
    ]
    r = _row(ROWS, 'LAW-003')
    r['subs'] += [
        ["Longstreet (SHSP vol. 5, 1878): it was fully 11 o'clock when General Lee ordered the movement; Law's brigade, which had been put upon picket duty, was ordered to rejoin; the corps awaited about forty minutes for these troops and then moved forward", I, S, ['ls78_eleven', 'ls78_law', 'ls78_forty'], SINGLE_L + "; the 1878 paper has forty minutes, the book of 1896 thirty"],
        ["Longstreet (book, 1896): it was eleven o'clock when General Lee's order was issued, but he had ordered Law's brigade to its division, and a wait of thirty minutes was necessary for it to get up", I, S, ['lg96_eleven'], SINGLE_L],
        ["Oates (SHSP vol. 6, 1878): the brigade arrived on the field within sight of Gettysburg at about 2 o'clock P. M.; Generals Lee and Longstreet were together on an eminence in front", I, S, ['o78_span_arr'], SINGLE_O],
        ["Oates (book, 1905): the brigade arrived on the field within sight of Gettysburg at about 2 o'clock P M.; Generals Lee and Longstreet were together on an eminence in front, on Seminary Ridge", I, S, ['o05_span_arr'], SINGLE_O + "; the book adds 'on Seminary Ridge', for the generals, not for the brigade"],
    ]
    r['scenarios'] += [
        dict(id='D', value="about 2 o'clock P. M.: arrived on the field within sight of Gettysburg (Oates, 1878 and 1905)", basis="Oates (SHSP vol. 6, 1878): 'it arrived on the field within sight of Gettysburg at about 2 o'clock P. M.'; his book of 1905 repeats it: one witness, written 15 and 42 years later (plan Tier 3)", tier=I, citations=['o78_span_arr', 'o05_span_arr']),
        dict(id='E', value="a wait of about forty minutes (1878) or thirty minutes (1896) after an order issued at about 11 o'clock; no arrival clock is printed (Longstreet's later accounts)", basis="Longstreet (SHSP vol. 5, 1878): 'fully 11 o'clock ... We awaited about forty minutes for these troops'; (book, 1896): 'eleven o'clock ... a wait of thirty minutes'; one witness with scenario A (his report of 1863), written 15 and 33 years later", tier=I, citations=['ls78_eleven', 'ls78_forty', 'lg96_eleven']),
    ]
    r['gaps_open'].append("Law (shortly before noon) and Longstreet (about noon in 1863; an order at 11 o'clock and a wait of 30 or 40 minutes in his later accounts) are two independent witnesses on the same side of noon; Oates (about 2 p. m., his three accounts one witness) and Scruggs (3.30 p. m. 'scene of action') put it later; none of them prints a gazetteer place for the brigade (Law: a mile from the town on the Chambersburg road, a road; Oates: the generals on Seminary Ridge, not the brigade); the project's gate 'about noon' is not moved (Q04)")
    r = _row(ROWS, 'LAW-004')
    r['subs'] += [
        ["Oates (SHSP vol. 6, 1878): Hood marched across the rear of McLaws and went into line on the crest of a little ridge, with Benning's brigade in rear of his centre as a second line", I, S, ['o78_crest'], SINGLE_O],
        ["Oates (1878): the line was in the general direction of the Emmettsburg road and nearly parallel with it, the extreme right of Hood's line directly opposite to the centre of the Round Top mountain; Law's brigade constituted the right of the line", I, S, ['o78_span_line'], SINGLE_O],
        ["Oates (book, 1905): the line crossed the Emmitsburg Road and was partially parallel with it; the extreme right of Hood's line was considerably in advance and north of that road, its right directly opposite to the center of the Great Round Top Mountain", I, S, ['o05_span_line'], SINGLE_O],
        ["Hood (SHSP vol. 4, 1875): as soon as he arrived upon the Emmettsburg road he placed one or two batteries in position and opened fire", I, S, ['ho_emmet'], SINGLE_H],
        ["Longstreet (book, 1896): Hood's division was in two lines, Law's and Robertson's brigades in front, G. T. Anderson's and Benning's in the second line", I, S, ['lg96_two'], SINGLE_L],
        ["Bryan (Fifth Texas): about 4 p. m. on the 2d General Hood's division was drawn up in line of battle, fronting the heights occupied by the enemy; the Fifth Texas occupied the right of the brigade, resting on General Law's left, whose brigade was the one of direction", D, S, ['br_4', 'br_law'], 'a clock for the division drawn up in line; no place name'],
        ["Two independent participants place the right of Hood's line, which was Law's brigade, in front of Round Top across the valley and in advance of the Emmitsburg road: Law ('the Emmitsburg road in front of Round Top', 'the right being in advance of it, between the road and the mountain') and Oates ('directly opposite to the centre of the Round Top mountain'; in his book 'considerably in advance and north of that road')", D, S, ['bl_reached', 'bl_formed', 'o78_span_line', 'o05_span_line'], "two independent witnesses (Law, B&L-3, 1886; Oates, SHSP vol. 6, 1878, repeated 1905: one witness), both postwar, plan Tier 3; no evidence that either copies the other; the quotes support the relation of the line to the road and to the mountain (in front of, opposite), not a position AT a gazetteer place and not a clock, so no stop is made of it"],
    ]
    r['scenarios'] += [
        dict(id='C', value="the crest of a little ridge, the right of the line directly opposite the center of Great Round Top, in advance of and north of the Emmitsburg Road; about 3.30 p. m. (Oates 1905), between three and four o'clock p. m. (Oates 1878)", basis="Oates (SHSP vol. 6, 1878; book, 1905): 'Thus formed, about 3.30 o'clock P M., both battalions of artillery opened fire' (1905); 'between three and four o'clock P. M.' (1878); one witness, plan Tier 3; the clock agrees with the plan's 15:30 for CL-250 (clause sourced to leads), the place is not 'Biesecker's Woods' in any quote", tier=I, citations=['o05_span_formed', 'o78_span_34']),
    ]
    r['gaps_open'].append("The second participant (Oates) gives the line's clock as about 3.30 p. m. (1905) or between three and four (1878), one hour-quarter earlier than Law's 'past 4 o'clock'; the two agree that the right of the line stood in front of Round Top across the valley and name no gazetteer place at which a regiment stood, so the pair of a clock and a non-road place is printed by neither (stop-candidates.json SC-09, SC-10)")
    r = _row(ROWS, 'LAW-005')
    r['subs'] += [
        ["Oates (SHSP vol. 6, 1878): crossing the little run the brigade received the first fire from the Federal infantry, posted behind a stone fence near the foot of Round Top mountain", I, S, ['o78_foot'], SINGLE_O],
        ["Oates (book, 1905): within a few minutes of the artillery opening fire the line advanced in quick time through an open field about three or four hundred yards and then down a gentle slope for a quarter of a mile through the open valley of Plum Run", I, S, ['o05_plum'], SINGLE_O],
        ["Oates (1905): as the brigade entered the valley the Forty-fourth Alabama was directed to the left to attack the Devil's Den", I, S, ['o05_den'], SINGLE_O],
    ]
    r = _row(ROWS, 'LAW-007')
    r['subs'] += [
        ["Oates (book, 1905): about 3.30 o'clock P M. both battalions of artillery opened fire, and within a few minutes the line advanced in quick time", I, S, ['o05_span_330'], SINGLE_O],
        ["Oates (SHSP vol. 6, 1878): between three and four o'clock P. M. both battalions of artillery opened fire; then the whole line advanced in quick time", I, S, ['o78_span_34'], SINGLE_O],
        ["Bryan (Fifth Texas): about 4 p. m. on the 2d General Hood's division was drawn up in line of battle", D, S, ['br_4'], ''],
        ["Longstreet (B&L-3, 1886): as soon as the troops were in position the advance was ordered at half-past 3 o'clock in the afternoon", I, S, ['lg_bl3_330'], SINGLE_L],
        ["Two independent participants print half-past three for the opening of the First Corps' attack on the right: Longstreet ('the advance was ordered \u2014 at half-past 3 o'clock in the afternoon') and Oates ('about 3.30 o'clock P M., both battalions of artillery opened fire', and 'within a few minutes our line advanced in quick time')", D, S, ['lg_bl3_330', 'o05_span_330'], "two independent witnesses (Longstreet, B&L-3, 1886; Oates, book of 1905: the article of 1878 has 'between three and four o'clock', one witness), both postwar Tier 3 participants; it is the clock of an order and of the opening of the artillery, with no gazetteer place; it conflicts with Law's near 5 o'clock and the Texas Brigade's 4 to 4.30 (scenarios of LAW-CF-03, no default), so it is not a stop and not a default"],
        ["Benning (Georgia brigade): about 2 or 3 p. m. on July 2 he was informed by General Hood that the division was about to attack; his brigade would follow Law's brigade at about 400 yards", D, S, ['be_23', 'be_hood', 'be_follow'], "OCR figures '-400'; a clock of an order received, not of the advance"],
        ["Hood (SHSP vol. 4, 1875): in the afternoon, about three o'clock, it was decided to proceed to the extreme right; McLaws moved off and Hood followed with his division", I, S, ['ho_three'], SINGLE_H],
        ["Maine at Gettysburg (1898): it was now nearly 5 o'clock, perhaps nearer 4.45, when the 44th Alabama appeared in the edge of the wood of small pines, its right upon the flank of Colonel Walker; the 44th and 48th Alabama had moved to a point about two hundred yards from Devil's Den", I, S, ['mn_span_44'], "single source (the Maine commissioners' narrative, 1898; Union side; plan Tier 3; derivative in part of the reports it cites)"],
    ]
    r['scenarios'] += [
        dict(id='F', value="about 3.30 p. m.: both battalions of artillery open fire and the line advances within a few minutes (Oates, 1905); half-past 3: the advance is ordered (Longstreet, B&L-3); between three and four o'clock p. m. (Oates, 1878)", basis="Oates (book, 1905): 'about 3.30 o'clock P M., both battalions of artillery opened fire ... within a few minutes our line advanced in quick time'; (SHSP vol. 6, 1878): 'between three and four o'clock P. M.'; Longstreet (B&L-3, 1886): 'the advance was ordered \u2014 at half-past 3 o'clock in the afternoon'; two independent witnesses (Oates's two texts are one), written 42, 15 and 23 years later (plan Tier 3)", tier=I, citations=['o05_span_330', 'o78_span_34', 'lg_bl3_330']),
        dict(id='G', value="about 4 p. m.: the division is drawn up in line of battle, fronting the heights (Bryan, Fifth Texas)", basis="Bryan (report of 1863): 'About 4 p. m. on the 2d instant, General Hood's division was drawn up in line of battle, fronting the heights occupied by the enemy'", tier=D, citations=['br_4']),
        dict(id='H', value="about 2 or 3 p. m.: Benning is informed that the division is about to attack and will follow Law's brigade (Benning)", basis="Benning (report of 1863): 'About 2 or 3 p. m. on July 2 ... I was informed by Major-General Hood that his division ... was about to attack'; the clock of an order received", tier=D, citations=['be_23', 'be_hood']),
        dict(id='I', value="about three o'clock: it is decided to move to the extreme right and McLaws and Hood move off (Hood, 1875)", basis="Hood (SHSP vol. 4, 1875): 'in the afternoon \u2014 about three o'clock \u2014 it was decided ... to proceed to our extreme right ... McLaws moved off, and I followed with my division'; the clock of the start of the march, written twelve years later (plan Tier 3); single witness", tier=I, citations=['ho_three']),
        dict(id='J', value="nearly 5 o'clock, perhaps nearer 4.45: the 44th Alabama appears in the wood about 200 yards from Devil's Den (Maine at Gettysburg, 1898)", basis="Maine at Gettysburg (1898): 'It was now nearly 5 o'clock, perhaps nearer 4.45, when ... appeared the 44th Alabama'; the Fourth Maine's side of the Plum Run valley, a compiler's narrative (plan Tier 3), single source", tier=I, citations=['mn_span_44']),
    ]
    r['gaps_open'].append("Ten scenarios now carry the clocks printed for the Alabama regiments' attack and for the orders around it (3.30 and between three and four, about 4 twice, about 4.30, about three, about 2 or 3, nearly 5 / 4.45, near 5, past 5): they do not agree on one moment, and no two independent witnesses print the same clock with the same gazetteer place for a regiment (second-sources.json)")
    r = _row(ROWS, 'LAW-009')
    r['subs'] += [
        ["Oates (SHSP vol. 6, 1878): just about sunset, with the fighting all along the line pretty well ceased, he was carried back near to the point from which the advance commenced; it was then dark and the regiment bivouacked there for the night", I, S, ['o78_sunset', 'o78_span_night'], SINGLE_O],
        ["Oates (book, 1905): between sunset and dark he directed the regiment to retire to the open field at the foot of the mountain on the line of the advance; it was dark when the regiment reached the valley, and there it bivouacked for the night", I, S, ['o05_retire', 'o05_bivouac'], SINGLE_O + "; the place of the night differs from his article of 1878 (the point of the advance's start / the valley at the foot of the mountain)"],
    ]
    r['scenarios'] = [
        dict(id='A', value="the 15th Alabama bivouacks near the point from which its advance commenced, after dark (Oates, 1878)", basis="Oates (SHSP vol. 6, 1878): 'carried back near to the point from which our advance commenced. It was now dark, and here we bivouacked for the night'; plan Tier 3, one witness", tier=I, citations=['o78_span_night']),
        dict(id='B', value="the 15th Alabama retires to the open field at the foot of the mountain on the line of its advance and bivouacs in the valley, after dark (Oates, 1905)", basis="Oates (book, 1905): 'retire to the open field at the foot of the mountain on the line of our advance ... It was dark when my regiment reached the valley, and here we bivouacked for the night'; one witness with scenario A, written 27 years later; plan Tier 3", tier=I, citations=['o05_retire', 'o05_bivouac']),
        dict(id='C', value="the 4th Alabama remains in the enemy's front, some 200 yards distant, during the night (Scruggs)", basis="Scruggs (4th Alabama, report of 1863): 'about dark, we remained in the enemy's front, some 200 yards distant, during the night'", tier=D, citations=['sc_night']),
        dict(id='D', value="the division's right extends across Devil's Den and well up on the north-western slope of Round Top, and a breastwork of loose stones is built (Law)", basis="Law (B&L-3, 1886): 'At the close of the engagement Hood's division held the hill where the battery had been taken and the ridge to its left, our right extending across Devil's Den and well up on the north-western'; single witness (Law, plan Tier 3); the division, not a regiment", tier=I, citations=['bl_span_night', 'bl_breastwork']),
    ]
    r['gaps_open'].append("The 15th Alabama's own night is told twice by its colonel and differently (the point from which the advance began, 1878; the open field at the foot of the mountain, the valley, 1905: one witness) and differently again by Law for the division (Devil's Den and the north-western slope of Round Top); none of the places is a gazetteer place for the regiment at a printed clock ('between sunset and dark', 'dark' are no clock of the builder); no scenario is chosen (LAW-CF-07)")
    r = _row(ROWS, 'LAW-010')
    r['subs'] += [
        ["Hood (SHSP vol. 4, 28 June 1875): he failed to make a report of the action of his division in the battle of Gettysburg in consequence of a wound received in the engagement, and later wounds and duties prevented him from submitting a report afterwards", I, S, ['ho_noreport', 'ho_noreport2', 'ho_noreport3'], SINGLE_H + "; agrees with Law's statement (B&L-3) and with the printed index of OR27 that no report exists; written twelve years after the event"],
    ]
    r['gaps_open'] = [g for g in r['gaps_open'] if not g.startswith("Hood's own account: the Southern Historical Society Papers vol. 4")]
    r['gaps_open'].append("Hood's own account is his letter of 28 June 1875 (SHSP vol. 4, p. 145; transcribed in LAW-012): a participant letter of Tier 3 written from memory; it names neither Law nor his brigade")
    ROWS.extend(ROWS2)
    return ROWS


def patch_conflicts(CONFLICTS):
    by = {c['id']: c for c in CONFLICTS}
    by['LAW-CF-01']['note'] += (" DEC-LAW3 adds two scenarios: D, about 2 o'clock P. M. at Gettysburg (Oates 1878 and 1905, one witness) and E, a wait of thirty or forty minutes after an order at about 11 o'clock (Longstreet's later accounts, one witness with A). "
                                "Law (shortly before noon) and Longstreet (about noon) are two independent witnesses on the same side of noon; Oates and Scruggs are later; no place for the brigade is printed by any of them that is a gazetteer place and not a road. No default; the gate is not moved.")
    by['LAW-CF-02']['note'] += " DEC-LAW3 adds E (between twenty and twenty-five miles, Oates 1878; twenty-five, 1905) and F (twenty-three miles marched, twenty-eight in eleven hours, Longstreet 1896); six figures, one effort, no default."
    by['LAW-CF-03']['note'] += (" DEC-LAW3 adds F (about 3.30 p. m. 1905 / between three and four 1878, Oates), G (about 4 p. m., the division drawn up in line, Bryan), H (about 2 or 3 p. m., Benning informed), I (about three o'clock, Hood's decision to move) and J (nearly 5 / 4.45, "
                                "the 44th Alabama near Devil's Den, Maine at Gettysburg 1898): the hour of the step-off is still not one hour. No default.")
    by['LAW-CF-05']['note'] += (" DEC-LAW3: Oates (1878, 1905) is a second participant for the place and for the hour: the crest of a little ridge with the right of the line directly opposite Great Round Top, about 3.30 p. m. (1905) or between three and four (1878). His clock agrees with the plan's 15:30 "
                                "and not with Law's past 4; his place is not 'Biesecker's Woods' in any quote; Law and Oates agree that the right of the line stood in front of Round Top across the valley (documented, two independent witnesses, a relation and not a position at a gazetteer place). No default.")
    CONFLICTS.append(dict(id='LAW-CF-06', topic="The hour at which Law's brigade left New Guilford (2 July)", row='LAW-011', scenarios='LAW-011', related=['T2-048'],
                          note="3 o'clock on the morning (Law), 4 o'clock A. M. (Oates 1878), ready at three and in motion near 4 o'clock (Oates 1905), orders at three (Longstreet 1896), no hour (Scruggs, Sheffield). The hour moves no stop and no gate (New Guilford is not in the gazetteer; the arrival gate is 'about noon'); it is carried so that the unit cards do not print one hour for the five. No default."))
    CONFLICTS.append(dict(id='LAW-CF-07', topic="Where the Alabama regiments lay on the night of 2 July", row='LAW-009', scenarios='LAW-009', related=['CL-255'],
                          note="Oates (1878: near the point from which the advance commenced; 1905: the open field at the foot of the mountain, the valley), Scruggs (the 4th Alabama in the enemy's front about 200 yards), Law (the division's right across Devil's Den and up the north-western slope of Round Top, a breastwork of loose stones): four places for the night, none a gazetteer place held at a printed clock. The plan's night clause CL-255 stays unresolved. No default."))
    return CONFLICTS


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------
def _w(printed, t=None, approx=True, date='1863-07-02'):
    return {'printed': printed, 'date': date, 't_iso': t, 'approx': approx}


STOP_DRAFTS2 = [
    dict(id='SC-09', unit='cs-1c-hood-law', kind='position', when=_w("about 3.30 o'clock P M.", '1863-07-02T15:30:00'), place={'printed': 'directly opposite to the center of the Great Round Top Mountain', 'gazetteer_ref': 'GZ-010'}, quote_key='o05_span_formed',
         claim="Hood's division (Law's brigade on its right) stands at Great Round Top, formed, about 3.30 p. m., both battalions of artillery opening fire (Oates, 1905: the reading that passes the mechanical test)",
         disposition="excluded: the builder's mechanical test passes (a printed clock, 3.30 read as 15:30, and Round Top named in the quote) but the quote puts the right of the line 'directly opposite to the center of the Great Round Top Mountain', across the valley and 'considerably in advance and north of' the Emmitsburg road: the line faces the mountain, it does not stand on it (the reading SC-04 refused for Law); Oates's two accounts are one witness, his clock (3.30, or between three and four in 1878) differs from Law's past 4 and from the others (about 4 Bryan), so no two independent witnesses print the same clock with the same place; and the builder's own rule (same unit, same place, two hours within 90 minutes) would void both. No stop is made"),
    dict(id='SC-10', unit='cs-1c-hood-law', kind='position', when=_w("between three and four o'clock P. M.", None, True), place={'printed': 'directly opposite to the centre of the Round Top mountain', 'gazetteer_ref': 'GZ-010'}, quote_key='o78_span_34',
         claim="Hood's division stands opposite Round Top, formed, between three and four o'clock p. m. (Oates, 1878)",
         disposition="excluded: the clock is printed in words ('between three and four o'clock'), which the builder does not read as a printed clock (no_printed_time), and the place is again the line's relation to the mountain; the article of 1878 is the same witness as the book of 1905 (SC-09)"),
    dict(id='SC-11', unit='cs-1c-hood-law-15al', kind='position', when=_w(None, None, True), place={'printed': 'the top and the highest point on top of Round Top', 'gazetteer_ref': 'GZ-010'}, quote_key='o78_top',
         claim="The 15th Alabama stands on the top of Big Round Top, halted less than ten minutes (Oates, 1878; his report of 1863 and his book say the same)",
         disposition="excluded: no clock is printed with the summit in any of Oates's three accounts, in the Alabama reports or in Chamberlain (no_printed_time); the place is printed by one witness (three texts) and by Chamberlain only as the western slope of the mountain where the enemy was driven. A summit stop needs the clock first"),
    dict(id='SC-12', unit='cs-1c-hood', kind='movement', when=_w("about three o'clock", None, True), place={'printed': 'our extreme right', 'gazetteer_ref': None}, quote_key='ho_three',
         claim="Hood's division follows McLaws to the extreme right, about three o'clock in the afternoon (Hood, 1875)",
         disposition="excluded: the clock is a word clock ('about three o'clock', no_printed_time), the place is 'our extreme right' (no gazetteer place), and the letter never names Law's brigade; a start of a march is not a stop"),
    dict(id='SC-13', unit='cs-1c-hood-robertson-5tx', kind='position', when=_w('About 4 p. m.', '1863-07-02T16:00:00', True), place={'printed': 'fronting the heights occupied by the enemy', 'gazetteer_ref': None}, quote_key='br_4',
         claim="Hood's division is drawn up in line of battle, the Fifth Texas on Law's left, about 4 p. m. (Bryan, OR27 R456)",
         disposition="excluded: the report prints a clock and no place name (no_gazetteer_place: 'the heights occupied by the enemy' is not in the gazetteer); the clock is Tier 2 and independent of Law and Oates, so it is the only second witness of Law's 'past 4 o'clock' for the line, and it prints no place"),
    dict(id='SC-14', unit='cs-1c-hood-law-44al', kind='position', when=_w("nearly 5 o'clock, perhaps nearer 4.45", '1863-07-02T17:00:00', True), place={'printed': "about two hundred yards from Devil's Den", 'gazetteer_ref': 'GZ-011'}, quote_key='mn_span_44',
         claim="The 44th Alabama stands at Devil's Den, nearly 5 o'clock (Maine at Gettysburg, 1898: the reading that passes the mechanical test)",
         disposition="excluded: the mechanical test passes (a printed clock and Devil's Den in the quote) but the quote puts the regiment 'about two hundred yards from Devil's Den on its easterly approach, in the thin growth which fringed Plum Run' (Plum Run, sigma 4.6 km, is no place to stand a unit in), not at the Den; the clock is a Union commissioners' compilation of 1898 for the moment the regiment appeared, and Perry's past 5 p. m. (OR27 R445) is another moment (Benning lapping its left on the heights); a single derivative source cannot make a stop and no second witness prints the pair"),
    dict(id='SC-15', unit='cs-1c-hood-law', kind='arrival_road', when=_w("about 2 o'clock P M.", '1863-07-02T14:00:00', True), place={'printed': 'Seminary Ridge', 'gazetteer_ref': 'GZ-073'}, quote_key='o05_span_arr',
         claim="Law's brigade arrives on the field within sight of Gettysburg at about 2 o'clock p. m., Lee and Longstreet on Seminary Ridge in front (Oates, 1905: the reading that passes the mechanical test)",
         disposition="excluded: the mechanical test passes (a printed clock and Seminary Ridge in the quote) but 'on Seminary Ridge' is where Oates puts Generals Lee and Longstreet, 'in our front', not the brigade, which arrived 'within sight of Gettysburg'; his 2 p. m. is later than Law's 'shortly before noon' and Longstreet's 'about noon' and earlier than Scruggs's 3.30, so the clock is itself carried as a conflict (LAW-CF-01); arrival is a march, and the brigade is not stood on the ridge by this quote"),
]


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------
# The matrix of second sources: for each moment of 2 July, who prints a clock, who prints a gazetteer place, and whether two INDEPENDENT witnesses print the same clock with the same non-road gazetteer place
# AT which the unit stands. A witness is one group of accounts (WITNESS): Oates's report, article and book are one. `clock_printed` and `place_printed` must be words of a quote the witness cites (law_lrt.py
# checks); `clock_hhmm` is the hand reading of that clock (None where the words are no clock: 'shortly before noon', 'about dark', 'the close of the engagement'); `gz` is the gazetteer id the place words name;
# `at_place` is True only where the quote puts the unit AT the place at that clock (not in front of it, opposite it, 200 yards from it, or in the neighbourhood); `same_moment` is False where the clock is
# another unit's (McLaws's division) or an order's. law_lrt.second_sources computes the rest (kind of place from the gazetteer, qualifying witnesses, agreeing pairs, admissible).
AGREE_MIN = 15      # two clocks agree when they are within this many minutes
MOMENTS = [
    dict(id='M1', what="Law's brigade reaches the field (2 July): the hour and the place of its arrival", unit='cs-1c-hood-law', witnesses=[
        dict(group='longstreet', who='Longstreet (report 1863 R430; paper 1878; book 1896: one witness)', cites=['lo_noon', 'ls78_eleven', 'ls78_forty', 'lg96_eleven'], clock_printed='about noon', clock_hhmm='12:00', place_printed=None, gz=None, at_place=False, same_moment=True,
             note="'joined about noon on the 2d' (1863); in 1878 and 1896 an order at about 11 o'clock and a wait of 40 or 30 minutes; no place for the brigade"),
        dict(group='law', who='Law (B&L-3, 1886)', cites=['bl_span_noon'], clock_printed='shortly before noon', clock_hhmm=None, place_printed='on the Chambersburg road', gz='GZ-040', at_place=False, same_moment=True,
             note="'shortly before noon'; the other brigades were resting 'about a mile from the town, on the Chambersburg road' when he arrived, a road, and the brigade is not said to stand there"),
        dict(group='oates', who='Oates (SHSP-6 1878; book 1905: one witness)', cites=['o78_span_arr', 'o05_span_arr'], clock_printed="about 2 o'clock", clock_hhmm='14:00', place_printed='Seminary Ridge', gz='GZ-073', at_place=False, same_moment=True,
             note="'within sight of Gettysburg at about 2 o'clock'; 'on Seminary Ridge' is where Lee and Longstreet stood, in front of the brigade"),
        dict(group='scruggs', who='Scruggs (4th Alabama, report 1863 R443)', cites=['sc_330'], clock_printed='3.30 p. m.', clock_hhmm='15:30', place_printed=None, gz=None, at_place=False, same_moment=True,
             note="'arrived at the scene of action at 3.30 p. m.': the field of the fight, no place name"),
    ]),
    dict(id='M2', what="Hood's line stands formed for the attack (the right of the line is Law's brigade): the hour and the place", unit='cs-1c-hood-law', witnesses=[
        dict(group='law', who='Law (B&L-3, 1886)', cites=['bl_span_past4'], clock_printed="past 4 o'clock", clock_hhmm='16:00', place_printed='in front of Round Top', gz='GZ-010', at_place=False, same_moment=True,
             note="'the Emmitsburg road in front of Round Top' (the road is a gazetteer line; 'in front of' the hill is across the valley)"),
        dict(group='oates', who='Oates (SHSP-6 1878; book 1905: one witness)', cites=['o05_span_formed', 'o78_span_34'], clock_printed="about 3.30 o'clock", clock_hhmm='15:30', place_printed='directly opposite to the center of the Great Round Top Mountain', gz='GZ-010', at_place=False, same_moment=True,
             note="1905: about 3.30; 1878: 'between three and four o'clock'; the right of the line 'directly opposite' the mountain, 'considerably in advance and north of' the Emmitsburg road"),
        dict(group='bryan', who='Bryan (5th Texas, report 1863 R456)', cites=['br_4'], clock_printed='About 4 p. m.', clock_hhmm='16:00', place_printed=None, gz=None, at_place=False, same_moment=True,
             note="'General Hood's division was drawn up in line of battle, fronting the heights occupied by the enemy': no place name"),
        dict(group='longstreet', who='Longstreet (report 1863 R430)', cites=['lo_4pm'], clock_printed='about 4 p. m.', clock_hhmm='16:00', place_printed=None, gz=None, at_place=False, same_moment=False,
             note="the 'about 4 p. m.' is McLaws's division in position; Hood's division 'was moved on farther to our right' with no hour"),
        dict(group='hood', who="Hood (letter of 1875)", cites=['ho_three'], clock_printed="about three o'clock", clock_hhmm='15:00', place_printed=None, gz=None, at_place=False, same_moment=False,
             note="the clock of the decision to move to the extreme right and of the start of the march, not of the line; the letter names no place for the line and never names Law"),
    ]),
    dict(id='M3', what="The attack steps off: the hour and the place the regiments leave", unit='cs-1c-hood-law', witnesses=[
        dict(group='law', who='Law (B&L-3, 1886)', cites=['bl_near5', 'bl_span_near5'], clock_printed="near 5 o'clock", clock_hhmm='17:00', place_printed='the base of Round Top', gz='GZ-010', at_place=False, same_moment=True,
             note="'It was near 5 o'clock p. m. when we advanced to the attack'; the base of Round Top is where the troops were 'then' in the woods after the advance"),
        dict(group='work', who='Work (1st Texas, report 1863)', cites=['wo_4'], clock_printed='about 4 p. m.', clock_hhmm='16:00', place_printed=None, gz=None, at_place=False, same_moment=False, note="the Texas Brigade's order to advance"),
        dict(group='manning', who='Manning (3rd Arkansas, report 1863)', cites=['ma_4'], clock_printed="about 4 o'clock", clock_hhmm='16:00', place_printed=None, gz=None, at_place=False, same_moment=False, note="the Texas Brigade's order to move"),
        dict(group='bane', who='Bane (4th Texas, report 1863)', cites=['ba_430'], clock_printed='about 4.30 p. m.', clock_hhmm='16:30', place_printed=None, gz=None, at_place=False, same_moment=False, note="the 4th Texas ordered to advance"),
        dict(group='oates', who='Oates (book 1905; article 1878)', cites=['o05_span_330', 'o05_plum'], clock_printed="about 3.30 o'clock", clock_hhmm='15:30', place_printed='the open valley of Plum Run', gz='GZ-065', at_place=False, same_moment=True,
             note="'about 3.30 o'clock P M., both battalions of artillery opened fire', 'within a few minutes' the line advanced (1878: 'between three and four'); the valley of Plum Run is crossed, not stood in"),
        dict(group='longstreet', who='Longstreet (B&L-3, 1886; report 1863; paper 1878; book 1896: one witness)', cites=['lg_bl3_330'], clock_printed='half-past 3 o', clock_hhmm='15:30', place_printed=None, gz=None, at_place=False, same_moment=True,
             note="'the advance was ordered at half-past 3 o'clock in the afternoon' (the First Corps' two divisions); no gazetteer place for Law's brigade"),
    ]),
    dict(id='M4', what="The 15th and 47th Alabama on the summit of Big Round Top", unit='cs-1c-hood-law-15al', witnesses=[
        dict(group='oates', who='Oates (report 1863 R444; article 1878; book 1905: one witness)', cites=['oa_top', 'o78_top', 'o05_obs'], clock_printed=None, clock_hhmm=None, place_printed='the top and the highest point on top of Round Top', gz='GZ-010', at_place=True, same_moment=True,
             note='the regiment is at the place, in three texts of one witness; no clock is printed with it'),
        dict(group='chamberlain', who='Chamberlain (20th Maine, report 1863 R196)', cites=['ch_slope'], clock_printed=None, clock_hhmm=None, place_printed='slope of the Great Round Top', gz='GZ-010', at_place=False, same_moment=True,
             note="the enemy, not named, is driven up the western slope after the charge; prisoners were 'mainly from the Fifteenth and Forty-seventh Alabama'; no clock"),
    ]),
    dict(id='M5', what="The 44th Alabama at Devil's Den or on the heights beyond Plum Run", unit='cs-1c-hood-law-44al', witnesses=[
        dict(group='perry', who='Perry (44th Alabama, report 1863 R445)', cites=['pe_5'], clock_printed='past .5 p. m.', clock_hhmm='17:00', place_printed=None, gz=None, at_place=False, same_moment=True,
             note="the OCR prints '.5 p. m.'; 'the heights' are not named; Benning's right laps the regiment's left"),
        dict(group='maine1898', who='Maine at Gettysburg (1898, compiler)', cites=['mn_span_44'], clock_printed="nearly 5 o'clock", clock_hhmm='17:00', place_printed="Devil's Den", gz='GZ-011', at_place=False, same_moment=True,
             note="the regiment appeared in the edge of the wood about two hundred yards from Devil's Den, in the growth fringing Plum Run"),
        dict(group='oates', who='Oates (book 1905)', cites=['o05_den'], clock_printed=None, clock_hhmm=None, place_printed="the Devil's Den", gz='GZ-011', at_place=False, same_moment=True,
             note="the 44th 'was directed to the left to attack the Devil's Den'; no clock"),
    ]),
    dict(id='M6', what="The night of 2 July: where the regiments lay", unit='cs-1c-hood-law', witnesses=[
        dict(group='scruggs', who='Scruggs (4th Alabama, report 1863 R443)', cites=['sc_night'], clock_printed='about dark', clock_hhmm=None, place_printed=None, gz=None, at_place=False, same_moment=True,
             note="'remained in the enemy's front, some 200 yards distant, during the night': no place name"),
        dict(group='law', who='Law (B&L-3, 1886)', cites=['bl_span_night'], clock_printed='At the close of the engagement', clock_hhmm=None, place_printed="Devil's Den", gz='GZ-011', at_place=True, same_moment=True,
             note="the division's right 'extending across Devil's Den and well up on the north-western slope of Round Top'; no clock, and the division, not a regiment"),
        dict(group='oates', who='Oates (article 1878; book 1905: one witness)', cites=['o78_span_night', 'o05_retire', 'o05_bivouac'], clock_printed='dark', clock_hhmm=None, place_printed='the open field at the foot of the mountain', gz=None, at_place=False, same_moment=True,
             note="1878: 'near to the point from which our advance commenced'; 1905: 'the open field at the foot of the mountain on the line of our advance', 'the valley'; 'dark' is no clock of the builder and no place name is a gazetteer place"),
    ]),
]
FIXTURE_MOMENT = dict(id='FIXTURE', what='constructed: two independent witnesses print the same clock with the same non-road gazetteer place, the unit at it (not a source)', unit='fixture', witnesses=[
    dict(group='fixture-a', who='constructed witness A', cites=[], clock_printed='about 4 p. m.', clock_hhmm='16:00', place_printed='Little Round Top', gz='GZ-009', at_place=True, same_moment=True, note='constructed'),
    dict(group='fixture-b', who='constructed witness B', cites=[], clock_printed='4 o\'clock', clock_hhmm='16:05', place_printed='Little Round Top', gz='GZ-009', at_place=True, same_moment=True, note='constructed'),
])
