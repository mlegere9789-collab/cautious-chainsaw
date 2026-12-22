"""Data of tools/bt/law_lrt.py: Law's brigade (4th, 15th, 44th, 47th, 48th Alabama; Hood's division, Longstreet's corps) from the held Official Records, vol. 27.

Follow-up (DEC-LAW2, 2026-12-20): the rows also cite Law's own 'The Struggle for Round Top' (Battles and Leaders vol. 3: the participant's postwar account, plan Tier 3, single source) and Norton (1913, secondary)
under their own source class (SOURCES below). A sub-claim or scenario that rests only on them is `inferred`, marked single source, never `documented`.

Every quote is copied from the OCR text of tmp/library/or27 (OCR errors kept, never corrected in a quote: 'Now Guilford', 'toot of the mountain', '2i miles', 'tlie', 'lialted'); law_lrt.py finds each one again in its record, once,
and stores the offsets and the printed page it finds. Nothing else is a source here: no memoir, regimental history, forum or plan row is cited, and the plan's own rows (T2-xxx) are named only to say which ones this fills.

A sub-claim says exactly what its quotes say (tier documented, support supported). What no single quote says, and what the reports leave out, is written as a sub-claim of tier inferred and support unsupported,
or as `gaps_open`; it is never filled from memory. Conflicts between reports are `scenarios`: no scenario is marked, no default is chosen (Law cl. 6; the plan's recommended defaults are PENDING OWNER).
"""

# key -> (record id, exact quote, note)
CITES = {
    # --- Longstreet (OR27-2-R430), the corps commander's report: the only report above brigade level in the held volume for this division
    'lo_order': ('OR27-2-R430', "General Hood was ordered to put a brigade and a battery on picket at New Guilford, on the road leading toward Emmitsburg", 'written 27 July 1863, Culpeper'),
    'lo_left': ('OR27-2-R430', "On the next day, the troops set out for Gettysburg, excepting Pickett's division, not yet relieved from duty at Chambersburg, and Law's brigade, left by Hood on picket at New Guilford", ''),
    'lo_noon': ('OR27-2-R430', "Law's brigade was ordered forward to its division during the day, and joined about noon on the 2d", ''),
    'lo_delay': ('OR27-2-R430', "I delayed until General Law's brigade joined its division", ''),
    'lo_4pm': ('OR27-2-R430', "McLaws' division got into position opposite the enemy's left about 4 p. m. Hood's division was moved on farther to our right", ''),
    'lo_hood': ('OR27-2-R430', "General Hood received a severe wound soon after getting under fire", ''),
    # --- the 3rd South Carolina (Kershaw's brigade), relieved at New Guilford
    'ma_relief': ('OR27-2-R433', "our regiment and the South Carolina were ordered on picket duty at New Guilford, remaining until relieved next day by General Law, of Hood's division", 'Maj. R. C. Maffett, 3rd South Carolina'),
    # --- 4th Alabama (Scruggs)
    'sc_march': ('OR27-2-R443', "On the morning of the 2d, we took up the line of march from Now Guilford in the direction of Gettysburg", "OCR 'Now Guilford' for New Guilford"),
    'sc_330': ('OR27-2-R443', "After a rapid and fatiguing march of about 24 miles, arrived at the scene of action at 3.30 p. m.", ''),
    'sc_left': ('OR27-2-R443', "immediately taking our assigned position on the left of the brigade", ''),
    'sc_order': ('OR27-2-R443', "The order was then given to move forward", ''),
    'sc_dq': ('OR27-2-R443', "double-quick across a plowed field for half a mile", ''),
    'sc_foot': ('OR27-2-R443', "having reached the foot of the mountain, the command lialted a few minutes to reform the line", "OCR 'lialted' for halted"),
    'sc_up': ('OR27-2-R443', "We advanced up the mountain under a galling fire, driving the enemy before us until we arrived at a second line, where a strong force was posted behind another stone fence", ''),
    'sc_imposs': ('OR27-2-R443', "we found it impossible to carry this position", ''),
    'sc_night': ('OR27-2-R443', "Having received a fresh supply of cartridges [J about dark, we remained in the enemy's front, some 200 yards distant, during the night", ''),
    # --- 15th Alabama (Oates; the index and the OCR heading of the volume print 'Dates')
    'oa_center': ('OR27-2-R444', "My regiment occupied the center of the brigade when the line of battle was formed", ''),
    'oa_flank': ('OR27-2-R444', "During the advance, the two regiments on my right were moved by tlie left flank across my rear, which threw me on the extreme right of the whole line", "OCR 'tlie' for the"),
    'oa_up': ('OR27-2-R444', "I was rapidly advancing up the mountain, and in my front I discovered a heavy force of the enemy", ''),
    'oa_top': ('OR27-2-R444', "my right passing over the top of the mountain, on the right of the line", ''),
    'oa_foot': ('OR27-2-R444', "On reaching the toot of the mountain below, I found the enemy in heavy force, posted in rear of large rocks upon a slight elevation beyond a depression of some 300 yards in width between the base of the mountain and the open plain beyond", "OCR 'toot' for foot"),
    'oa_five': ('OR27-2-R444', "Receiving re-enforcements, he charged me five times", ''),
    'oa_flanked': ('OR27-2-R444', "I discovered that the enemy had flanked me on the right", ''),
    'oa_retreat': ('OR27-2-R444', "I ordered a retreat", ''),
    # --- 44th Alabama (Perry)
    'pe_heights': ('OR27-2-R445', "the brigade on the heights, which ran parallel with and fronting the enemy's position", ''),
    'pe_slope': ('OR27-2-R445', "Having advanced with the brigade down the i long slope and through the intervening meadow", ''),
    'pe_left': ('OR27-2-R445', "was brought to the extreme left of the brigade", ''),
    'pe_miles': ('OR27-2-R445', "marched without interruption 2i miles to reach the battle-field", "OCR '2i miles': 21, 24 or another figure; the OCR cannot say"),
    'pe_took': ('OR27-2-R445', "took possession of the heights, capturing 40 or 50 prisoners around the battery and among the cliffs", ''),
    'pe_5': ('OR27-2-R445', "General Benning's brigade of Georgians advanced gallantly into action. His extreme right, lapping upon my left, swarmed over the cliff's and mingled with my men. It was now past .5 p. m. The conflict continued to rage with great fury until dark", "OCR '.5 p. m.' read as 5 p. m. (the sentence follows Benning's brigade lapping the regiment's left)"),
    # --- 47th Alabama (Campbell)
    'ca_road': ('OR27-2-R446', "Before our line was formed, three companies were detached from my regiment, and placed in rear of our right, to guard a road", ''),
    'ca_seven': ('OR27-2-R446', "The other seven companies went into the fight in line with the brigade", ''),
    'ca_right': ('OR27-2-R446', "after the first repulse bf the brigade, in obedien(5e to orders, I deployed a part of my men on the right of the brigade, where they remained until the close of the fight", ''),
    'ca_skirm': ('OR27-2-R446', "After the firing ceased, in obedience to orders from Colonel [James L.] Sheffield, commanding brigade, I threw my regiment out as", "the word 'skirmishers' is cut by the OCR (skii'- mishers) and is quoted in the next key"),
    'ca_skirm2': ('OR27-2-R446', "mishers on our right, where they remained until morning", "OCR 'skii'- mishers' for skirmishers"),
    # --- 48th Alabama (Sheffield)
    'sh_march': ('OR27-2-R447', "On the morning of the 2d ultimo, this regiment, with the brigade, marched from New Guilford to the field, a distance of 20 miles", ''),
    'sh_open': ('OR27-2-R447', "where we were placed in line of battle in the open field, where Companies A and H were ordered on picket", ''),
    'sh_half': ('OR27-2-R447', "After lying in line of battle a half hour, we were ordered forward, and advanced a distance of 1 mile over a very rough and rugged road", ''),
    'sh_hour': ('OR27-2-R447', "After the contest had continued for an hour and a half, and my whole regiment had been brought to the front the third time, only to be driven back", ''),
    'sh_night': ('OR27-2-R447', "reformed and carried it to the front, where the battle-ground was held during the night, bringing off our wounded", ''),
    'sh_pickets': ('OR27-2-R447', "24 men were taken prisoners, with Captain Edwards and Lieutenant [T. L.] Christian (of General Law's staff), while posting pickets after night on the 2d ultimo", ''),
    'sh_cmd': ('OR27-2-R447', "I ordered them to reform in the rear of their advanced position. While doing this, I was ordered to take command of the brigade", ''),
    # --- Texas Brigade (on Law's left): their words about Law's brigade and their clocks
    'ro_left': ('OR27-2-R452', "I was ordered to keep my right well closed on Brigadiei'-General Law's left, and to let my left rest on the Emmitsburg pike", "OCR 'Brigadiei'-General'"),
    'ro_key': ('OR27-2-R452', "a mountain held by the enemy in heavy force with artillery to the right of General Law's center was the key to the enemy's left", ''),
    'ro_right': ('OR27-2-R452', "As we approached the base of the mountain. General Law moved to the right, and I was moving obliquely to the right to close on him", ''),
    'ro_center': ('OR27-2-R452', "reported my two regiments (the Fourth and Fifth Texas) in the center of General Law's brigade", ''),
    'wo_4': ('OR27-2-R454', "ordered forward to the attack about 4 p. m.", 'Lieut. Col. P. A. Work, 1st Texas'),
    'ma_4': ('OR27-2-R453', "About 4 o'clock on the evening of July 2, I was ordered to move against the enemy", 'Col. Van H. Manning, 3rd Arkansas'),
    'ba_430': ('OR27-2-R455', "About 4.30 p. m. the 2d instant, we were ordered to advance on the enemy", 'Maj. John P. Bane, 4th Texas'),
    # --- the Union side (OR27 part 1): the 20th Maine's report and the brigade's
    'ch_4': ('OR27-1-R196', "Somewhere near 4 p. m. a sharp cannonade, at some distance to our left and front, was the signal for a sudden and rapid movement of our whole division", 'Chamberlain, 20th Maine, 6 July 1863'),
    'ch_south': ('OR27-1-R196', "Passing to the southern slope of Little Round Top, Colonel Vincent indicated to me the ground my regiment was to occupy", ''),
    'ch_sugar': ('OR27-1-R196', "which is known as Sugar Loaf, or Round Top", ''),
    'ch_foot': ('OR27-1-R196', "passing from the direction of the foot of Great Round Top through the valley toward the front of my left", ''),
    'ch_slope': ('OR27-1-R196', "Having thus cleared the valley and driven the enemy up the -western slope of the Great Round Top", "OCR '-western' for western"),
    'ch_pris': ('OR27-1-R196', "Four hundred prisoners, including two field and several line officers, were sent to the rear. These were mainly from the Fifteenth and Forty-seventh Alabama Regiments, with some of the Fourth and Fifth Texas", ''),
    'ch_fisher': ('OR27-1-R196', "Colonel Fisher's brigade was to advance and seize the western slope of Great Round Top, where the enemy had shortly before been driven", ''),
    'ch_9': ('OR27-1-R196', "It was now 9 p. m.", ''),
    'ch_staff': ('OR27-1-R196', "In the silent advance in the darkness we laid hold of 25 prisoners, among them a staff officer of General [E. M. ] Law", 'the sentence continues: commanding the brigade immediately opposed to us during the fight'),
    'ch_opposed': ('OR27-1-R196', "a staff officer of General [E. M. ] Law, commanding the brigade immediately opposed to us during the fight", ''),
    'ch_words': ('OR27-1-R196', "support to our right, which was very near the enemy, their movements and words even being now distinctly heard by us", ''),
    'ri_4': ('OR27-1-R195', "The brigade, under the command of the late Colonel Vincent, was detached from the division and ordered into position at about 4 p. m. of the 2d instant, on the extreme left of our line of battle", 'Col. J. C. Rice, 44th New York, commanding the brigade, 31 July 1863'),
    'ri_brig': ('OR27-1-R195', "Passing one brigade of his forces by the right flank in three columns, he pushed through the ravine toward the left of our brigade, came immediately to a \"front,\" and charged upon the Twentieth Maine", ''),
    'ri_hood': ('OR27-1-R195', "The brigade had scarcely formed line of battle and pushed forward its skirmishers when a division of the enemy's forces, under General Hood, made a desperate attack along the entire line of the brigade", ''),
    'ba_46': ('OR27-1-R189', "Between 4 and 6 o'clock in the afternoon, orders were received from General Sykes to move toward the left and to the front", 'Brig. Gen. J. Barnes, commanding the division'),
    'ba_warren': ('OR27-1-R189', "General Warren, of the staff of General Meade, came up, riding rapidly from the left, and, pointing out the position of the elevation known as the Round Top, not far off and toward the left, urged the importance of assistance in that direction", "Warren's own report is not in the held volume; this is Barnes's account of him"),
}


# ---- Law's own account (Battles and Leaders vol. 3, pp. 318-330), Norton (1913) and the printed indexes of OR27: quotes found in their files by law_lrt.locate_file (normalised, exactly once).
# A key is (spec): src = key of SOURCES; quote = the text (OCR errors kept), or span = (first words, last words) of a contiguous passage; note.
SOURCES = {
    'BL-3': dict(source_id='BL-3', file='tmp/library/misc/battlesleadersof03cent_djvu.txt', ledger='acquired.json', sha256_ledger='f42a03bbd58faf8934063662f892771115c5dee5ac4be631ca8f55d5543bcfcf', page='bl3',
                 work="Battles and Leaders of the Civil War, vol. 3 (New York: Century, [1887-1888]): E. M. Law, 'The Struggle for \"Round Top\"', pp. 318-330", author='Maj. Gen. E. M. Law, C. S. A. (commanded the brigade, then Hood\'s division, on 2 July)',
                 page_basis="printed page of the running head of the article in the OCR text (the title page is 318; each running head opens the next page, 319 to 330); tools/bt/law_lrt.py bl3_heads checks the digits the OCR kept",
                 source_class="participant's postwar account written some 24 years after the event (Century series; plan E.1 Tier 3: letters, memoirs and Century articles written years later); not a lead; single source: the claim is what Law prints, not a documented fact (ledger rule: two independent sources or one Tier 1 source; the plan names memoir times and roles as material to test, not trust)"),
    'NORTON-1913': dict(source_id='NORTON-1913', file='tmp/library/law2/littleroundtop00nortrich_djvu.txt', ledger='acquired_4.json', sha256_ledger='426705cf9589606d21125c8ba3a2a76ee17bfeb1ac72bc1dff5c56970107ed19', page='norton',
                        work='Oliver Willcox Norton, The Attack and Defense of Little Round Top, Gettysburg, July 2, 1863 (New York: Neale, 1913)', author='Oliver Willcox Norton (Union participant, 1913)',
                        page_basis="printed page: the running heads of the OCR text open their page, so the page of a quote is the number of the next head less one",
                        source_class="secondary account of 1913 by a Union participant (plan E.1 Tier 4, later compilation); for the statement about Law and Hood it cites Law's own paper, so it is not independent of Law; not a lead; single source"),
    'OR27-IX2': dict(source_id='OR27', file='tmp/library/or27/cu31924077728255_djvu.txt', ledger='acquired_4.json', sha256_ledger=None, page_const='general index of part 2 (page not modelled by tools/bt/or27_pages.py)',
                     work='Official Records of the Union and Confederate Armies, Ser. I, vol. 27, part 2: general index', author='compilers of the Official Records (index)',
                     page_basis='the general index follows the last report; its leaves carry no page the project models',
                     source_class="printed general index of the Official Records (plan E.1 Tier 2: the Official Records, vol. 27); not a lead; the index states what the compilers printed, so an absent 'Report' line is a printed absence"),
    'OR27-IX1': dict(source_id='OR27', file='tmp/library/or27/cu31924077699761_djvu.txt', ledger='acquired_4.json', sha256_ledger=None, page_const='general index of part 1 (page not modelled by tools/bt/or27_pages.py)',
                     work='Official Records of the Union and Confederate Armies, Ser. I, vol. 27, part 1: general index', author='compilers of the Official Records (index)',
                     page_basis='the general index follows the last report; its leaves carry no page the project models',
                     source_class="printed general index of the Official Records (plan E.1 Tier 2: the Official Records, vol. 27); not a lead"),
}
SINGLE = 'single source (Law, B&L-3, plan Tier 3)'
FCITES = {
    # --- Law: why there is no report; Hood's wound and Law's command
    'bl_hood_wounded': dict(src='BL-3', quote="General Hood was wounded early in the engagement on the 2d of July, and, relinquishing the command of the division, could not report its subsequent operations"),
    'bl_succeeded': dict(src='BL-3', quote="As senior brigadier, I succeeded to the command of Hood's division, and directed its movements during the engagements of the 2d and 3d of July"),
    'bl_prevented': dict(src='BL-3', quote="I was only able to obtain the reports of brigade commanders a very short time previous to being ordered to the army of General Bragg at Chickamauga. This prevented me from making a report at the time, and it was afterward neglected"),
    # --- Law: the march and the arrival
    'bl_newguilford': dict(src='BL-3', quote="My own brigade, with Bachman's battery, was at New Guilford, some miles south of Greenwood, watching our right flank"),
    'bl_3am': dict(src='BL-3', quote="At 3 o'clock on the morning of the 2d, under orders from General Longstreet, I moved as rapidly as possible toward Gettysburg, and arrived there shortly before noon, having marched the intervening distance of twenty-four miles in that time"),
    'bl_found': dict(src='BL-3', quote="On my arrival I found the other brigades of Hood's division resting about a mile from the town, on the Chambersburg road"),
    'bl_moved': dict(src='BL-3', quote="In a short time after my brigade came up, the division was moved to our right (south), traversing the angle between the Chambersburg and Emmitsburg", note="the sentence continues after a page head: 'roads, following McLaws' (next key)"),
    'bl_follow': dict(src='BL-3', quote="roads, following McLaws, who was in advance"),
    'bl_slow': dict(src='BL-3', quote="We moved very slowly, with frequent halts and deflections"),
    'bl_conceal': dict(src='BL-3', quote="being necessary to conceal our movements from the Federal signal station on Little Round Top"),
    # --- Law: the line of battle and the clock of the position
    'bl_reached': dict(src='BL-3', quote="Hood's division was pushed forward until it uncovered McLaws, and soon reached the Emmitsburg road in front of Round Top"),
    'bl_formed': dict(src='BL-3', quote="Here our line of battle was formed at an acute angle with the road, the right being in advance of it, between the road and the mountain, and the left extending across and in rear of the road"),
    'bl_two': dict(src='BL-3', quote="The formation was in two lines, Law's Alabama and Robertson's Texas brigades in front, supported, at a distance of about 200 yards, by the Georgia brigades of Benning and Gr. T. Anderson", note="OCR 'Gr.' for G."),
    'bl_kern': dict(src='BL-3', quote="a regiment was detached from Anderson's brigade and stationed at Kern's house, half a mile down the road toward Emmitsburg"),
    'bl_past4': dict(src='BL-3', quote="It was now past 4 o'clock in the afternoon and our troops were in position for the attack"),
    'bl_order': dict(src='BL-3', quote="General Longstreet orders that you begin the attack at once"),
    'bl_assault': dict(src='BL-3', quote="I at once moved my brigade to the assault"),
    'bl_ten': dict(src='BL-3', quote="Hamilton rode off at once, but in about ten minutes returned"),
    # --- Law: the attack
    'bl_near5': dict(src='BL-3', quote="It was near 5 o'clock p. M. when we advanced to the attack", note="OCR 'p. M.' for p. m."),
    'bl_artillery': dict(src='BL-3', quote="The artillery on both sides had been warmly engaged for about fifteen minutes, and continued to fire heavily until we became engaged with the Federal infantry"),
    'bl_woundedarm': dict(src='BL-3', quote="Greneral Hood was severely wounded in the arm by a shot from the Federal artillery as we moved into action", note="OCR 'Greneral' for General"),
    'bl_first_line': dict(src='BL-3', quote="running along the lower slopes of the hills known as Devil's Den"),
    'bl_plum': dict(src='BL-3', quote="separated from the latter by Plum Run valley", note="'the latter' is Round Top (the OCR has 'Round TojD' at the end of the line before)"),
    'bl_extended': dict(src='BL-3', quote="In order to secure my right flank, I extended it well up on the side of Round Top, and my brigade, in closing to the right, left a considerable interval between its left and the right of the Texas brigade of Robertson"),
    'bl_benning': dict(src='BL-3', quote="Into this interval I threw Benning's Georgia brigade"),
    'bl_hour': dict(src='BL-3', quote="In less than an hour from the time we advanced to the attack, the hill l)y Devil's Den opposite our center was taken, with three pieces of the artillery that had occupied it", note="OCR 'l)y' for by"),
    'bl_swept': dict(src='BL-3', quote="In the meantime my brigade, on the right, had swept over the northern slope of Round Top, cleared it of the enemy, and then, making a partial change of front to the left, advanced upon Little Round Top, which lay in rear of the spur on which the battery had been taken"),
    'bl_vincent': dict(src='BL-3', quote="This change of direction soon exposed it to a flank attack on the right by fresh troops (Vincent's brigade), rendering it necessary to retire it to the general line"),
    'bl_halted': dict(src='BL-3', quote="I therefore halted my line, which had become broken and disorganized by the roughness of the ground over which it had been fighting"),
    # --- Law: the close of the day and the night
    'bl_held': dict(src='BL-3', quote="At the close of the engagement Hood's division held the hill where the battery had been taken and the ridge to its left"),
    'bl_right': dict(src='BL-3', quote="our right extending across Devil's Den and well up on the north-western", note="the quote stops before the OCR 'sloi3e' (slope)"),
    'bl_breastwork': dict(src='BL-3', quote="During the night this line was strengthened by the construction of a breastwork of the loose stones that abounded all along the positions occupied by the troops"),
    'bl_seesaw': dict(src='BL-3', quote="the fighting continued in \"see-saw\" style \u2014 first one side and then the other gaining ground or losing it, with small advantage to either, until dark"),
    # --- spans (a contiguous passage, as one ledger quote would have to be)
    'bl_span_noon': dict(src='BL-3', span=("arrived there shortly before noon", "resting about a mile from the town, on the Chambersburg road")),
    'bl_span_past4': dict(src='BL-3', span=("soon reached the Emmitsburg road in front of Round Top", "our troops were in position for the attack")),
    'bl_span_near5': dict(src='BL-3', span=("It was near 5 o'clock p. M. when we advanced to the attack", "the woods about the base of Round Top")),
    'bl_span_swept': dict(src='BL-3', span=("In less than an hour from the time we advanced to the attack", "advanced upon Little Round Top")),
    'bl_span_night': dict(src='BL-3', span=("At the close of the engagement Hood's division held the hill", "well up on the north-western")),
    # --- Norton (1913)
    'no_rep': dict(src='NORTON-1913', quote="Neither Law nor Hood made any official report of his part in the battle of Gettysburg"),
    'no_rep_law': dict(src='NORTON-1913', quote="Several years after the battle Law explains why, in a paper contributed to the Century Magazine, and published in \" Battles and Leaders", note="Norton names Law's paper as his source for the reason: derivative of Law"),
    'no_rep_warren': dict(src='NORTON-1913', quote="He made no official report, and died in 1882"),
    # --- the printed indexes of OR27 (OCR errors kept)
    'ix_law': dict(src='OR27-IX2', quote="Law, E.M. Meutioned 284,330,339,358,362,", note="OCR 'Meutioned'; the entry continues with page numbers to 426 and has no Report line"),
    'ix_hood': dict(src='OR27-IX2', quote="Hood,JohnB. Mentioned 173,", note="OCR 'Hood,JohnB.'; the entry continues with page numbers to 608 and has no Report line"),
    'ix_warren': dict(src='OR27-IX1', quote="Gouvemeur K. Correspondence with Humphreys, Andrew A 931 Meade, George G 378 Mentioned", note="OCR 'Gouvemeur'; the entry's page numbers follow and it has no Report line; the Warren who reports in part 1 is Col. Warren W. Packer (R275)"),
}

# A row: id, time_window_raw (as the seed prints a window), place/actors/event (the seed's columns), tier (of the row: its weakest sub-claim), sub-claims, scenarios, gaps_open, searched, register, note
# sub-claim: [claim text, tier, support, [cite keys], note]; a documented sub-claim states only numbers its quotes carry (law_lrt_selftest.py checks it)
D, I, S, U = 'documented', 'inferred', 'supported', 'unsupported'

ROWS = [
    dict(id='LAW-001', time_window_raw='Jul 1 (the day; no hour printed)', place='New Guilford (on the road leading toward Emmitsburg)', actors="Law's brigade (Hood's division, Longstreet's corps); the 3rd South Carolina (Kershaw)",
         event="Law's brigade is left on picket at New Guilford when the rest of the corps sets out for Gettysburg, and relieves the South Carolina pickets there.", tier=D,
         subs=[
             ["Longstreet: Hood was ordered to put a brigade and a battery on picket at New Guilford, on the road leading toward Emmitsburg", D, S, ['lo_order'], ''],
             ["Longstreet: on the next day the troops set out for Gettysburg, except Pickett's division and Law's brigade, left by Hood on picket at New Guilford", D, S, ['lo_left'], ''],
             ["Maffett (Third South Carolina, by his report heading): his regiment and 'the South Carolina' were ordered on picket duty at New Guilford, remaining until relieved next day by General Law, of Hood's division", D, S, ['ma_relief'], ''],
         ],
         gaps_open=["the hour at which Law's brigade took over the picket, and which regiments of the brigade stood on it: not in the held OR27 text"],
         searched_ids=['law_reports', 'hood_reports'], register='law-lrt-no-law-or-hood-report'),
    dict(id='LAW-002', time_window_raw='Jul 2 morning (no hour printed)', place='New Guilford to the field (road not named)', actors="Law's brigade: 4th and 48th Alabama state it",
         event="Law's brigade marches from New Guilford toward Gettysburg on the morning of 2 July; the reports give three different lengths of the march.", tier=D,
         subs=[
             ["Scruggs (Fourth Alabama): on the morning of the 2d the regiment took up the line of march from Now Guilford in the direction of Gettysburg", D, S, ['sc_march'], "OCR 'Now' for New"],
             ["Sheffield (Forty-eighth Alabama): on the morning of the 2d ultimo the regiment, with the brigade, marched from New Guilford to the field, a distance of 20 miles", D, S, ['sh_march'], ''],
             ["Law (B&L-3, written about 24 years later): at 3 o'clock on the morning of the 2d, under orders from General Longstreet, he moved as rapidly as possible toward Gettysburg and arrived there shortly before noon, having marched twenty-four miles in that time", I, S, ['bl_3am'], "single source (Law, B&L-3, plan Tier 3); a clock the reports of 1863 do not print"],
             ["Law (B&L-3): on 1 July his brigade, with Bachman's battery, was at New Guilford, some miles south of Greenwood, watching the right flank", I, S, ['bl_newguilford'], "single source (Law, B&L-3, plan Tier 3)"],
         ],
         scenarios=[
             dict(id='A', value='20 miles', basis="Sheffield (48th Alabama): 'a distance of 20 miles'", tier=D, citations=['sh_march']),
             dict(id='B', value='about 24 miles', basis="Scruggs (4th Alabama): 'a rapid and fatiguing march of about 24 miles'", tier=D, citations=['sc_330']),
             dict(id='C', value="'2i miles' (OCR)", basis="Perry (44th Alabama): 'marched without interruption 2i miles to reach the battle-field'; the OCR cannot say whether the figure is 21, 24 or another", tier='open gap', citations=['pe_miles']),
             dict(id='D', value="twenty-four miles, left New Guilford at 3 o'clock in the morning (Law's own account)", basis="Law (B&L-3, about 24 years later): 'At 3 o'clock on the morning of the 2d ... I moved ... toward Gettysburg, and arrived there shortly before noon, having marched the intervening distance of twenty-four miles in that time'; single source (Law, B&L-3, plan Tier 3)", tier=I, citations=['bl_3am']),
         ],
         gaps_open=["the hour of the departure and the road taken (Emmitsburg road, Willoughby Run or other) in a report of 1863: no report of Law's regiments prints either; Law's own later account prints '3 o'clock on the morning' (inferred, single source) and names no road for the march; the plan's row T2-048 gives 03:00 and 06:00, which its correction file marks unsupported"],
         searched_ids=['route_words', 'law_reports'], register='law-lrt-no-road-or-hour-of-the-march'),
    dict(id='LAW-003', time_window_raw='Jul 2 about noon; 3.30 p. m. (two printed times, two referents)', place='the division; the scene of action (neither is named as a place)', actors="Law's brigade; the 4th Alabama",
         event="Law's brigade reaches its division, and the 4th Alabama reaches the scene of action; Longstreet delays the movement until the brigade has joined.", tier=D,
         subs=[
             ["Longstreet: Law's brigade was ordered forward to its division during the day, and joined about noon on the 2d", D, S, ['lo_noon'], ''],
             ["Longstreet: he delayed until General Law's brigade joined its division", D, S, ['lo_delay'], ''],
             ["Scruggs (Fourth Alabama): after a rapid and fatiguing march of about 24 miles the regiment arrived at the scene of action at 3.30 p. m.", D, S, ['sc_330'], ''],
             ["Longstreet: McLaws' division got into position opposite the enemy's left about 4 p. m.; Hood's division was moved on farther to our right", D, S, ['lo_4pm'], 'Longstreet gives McLaws the hour and Hood none'],
             ["Law (B&L-3): the brigade arrived at Gettysburg 'shortly before noon', and on arriving he found the other brigades of Hood's division resting about a mile from the town, on the Chambersburg road", I, S, ['bl_span_noon'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): in a short time after his brigade came up, the division was moved to the right (south), traversing the angle between the Chambersburg and Emmitsburg roads, following McLaws, who was in advance", I, S, ['bl_moved', 'bl_follow'], "single source (Law, B&L-3, plan Tier 3); the sentence is cut by a page head"],
             ["Law (B&L-3): the division moved very slowly, with frequent halts and deflections, to conceal its movements from the Federal signal station on Little Round Top", I, S, ['bl_slow', 'bl_conceal'], "single source (Law, B&L-3, plan Tier 3)"],
         ],
         scenarios=[
             dict(id='A', value='about noon: joined its division', basis="Longstreet: 'joined about noon on the 2d' (the brigade; the place of the division is not printed)", tier=D, citations=['lo_noon']),
             dict(id='B', value='3.30 p. m.: arrived at the scene of action', basis="Scruggs: 'arrived at the scene of action at 3.30 p. m.' (one regiment; the place of the scene of action is not printed)", tier=D, citations=['sc_330']),
             dict(id='C', value='shortly before noon: arrived at Gettysburg; the rest of the division on the Chambersburg road about a mile from the town (Law\'s own account)', basis="Law (B&L-3, about 24 years later): 'arrived there shortly before noon' and 'found the other brigades of Hood's division resting about a mile from the town, on the Chambersburg road'; single source (Law, B&L-3, plan Tier 3)", tier=I, citations=['bl_span_noon']),
         ],
         gaps_open=["whether the two times are two events (joining the division, reaching the line of battle) or one: the reports do not say; neither is made the arrival of the brigade", "Law's later account puts the arrival 'shortly before noon' (the same hour as Longstreet's 'about noon') with a place, but the place is a road ('on the Chambersburg road about a mile from the town') and the quote says it of the other brigades; the placement builder does not accept a road as the place of a stop (stop-candidates.json SC-02)"],
         searched_ids=['law_reports', 'hood_reports'], register='law-lrt-no-law-or-hood-report'),
    dict(id='LAW-004', time_window_raw='Jul 2 afternoon (no hour printed for the line)', place="'the heights' and 'the open field' (no place name printed)", actors="Law's brigade, front line: 4th (left), 15th (center), 44th, 47th, 48th Alabama; the Texas Brigade on its left",
         event="Law's brigade forms its line of battle on the heights facing the enemy's position, the Texas Brigade closed on its left; three companies of the 47th are detached to guard a road in rear of the right.", tier=D,
         subs=[
             ["Robertson (Texas Brigade): he was ordered to keep his right well closed on General Law's left, and to let his left rest on the Emmitsburg pike", D, S, ['ro_left'], "so Law's brigade stood on the right of the Texas Brigade"],
             ["Scruggs: the Fourth Alabama took its assigned position on the left of the brigade", D, S, ['sc_left'], ''],
             ["Oates (Fifteenth Alabama): the regiment occupied the center of the brigade when the line of battle was formed", D, S, ['oa_center'], ''],
             ["Perry (Forty-fourth Alabama): the line formed by the brigade was on the heights, which ran parallel with and fronting the enemy's position", D, S, ['pe_heights'], ''],
             ["Sheffield (Forty-eighth Alabama): the regiment was placed in line of battle in the open field, where Companies A and H were ordered on picket, and lay in line a half hour before it was ordered forward", D, S, ['sh_open', 'sh_half'], ''],
             ["Campbell (Forty-seventh Alabama): before the line was formed three companies were detached and placed in rear of the right to guard a road; the other seven companies went into the fight in line with the brigade", D, S, ['ca_road', 'ca_seven'], ''],
             ["The line stood at Biesecker's Woods", I, U, [], "the plan's ledger (CL-250, 15:30) names the place; no OR27 report of Law's regiments prints a place name for the line, only 'the heights' and 'the open field'; Law's own later account names the Emmitsburg road in front of Round Top (next sub-claims)"],
             ["Law (B&L-3): Hood's division was pushed forward until it uncovered McLaws, and soon reached the Emmitsburg road in front of Round Top", I, S, ['bl_reached'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): there the line of battle was formed at an acute angle with the road, the right being in advance of it, between the road and the mountain, and the left extending across and in rear of the road", I, S, ['bl_formed'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): the formation was in two lines, Law's Alabama and Robertson's Texas brigades in front, supported at about 200 yards by the Georgia brigades of Benning and (OCR 'Gr.') T. Anderson", I, S, ['bl_two'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): a regiment was detached from Anderson's brigade and stationed at Kern's house, half a mile down the road toward Emmitsburg", I, S, ['bl_kern'], "single source (Law, B&L-3, plan Tier 3); Anderson's, not Law's, brigade"],
             ["Law (B&L-3): 'It was now past 4 o'clock in the afternoon and our troops were in position for the attack'", I, S, ['bl_past4'], "single source (Law, B&L-3, plan Tier 3)"],
         ],
         scenarios=[
             dict(id='A', value="Biesecker's Woods, 15:30 (the project's placement ledger row, CL-250)", basis="The plan's key-position clause 'Jul 2 15:30 Biesecker's Woods' for Hood's division; its source keys are EPP, PADRE and HN-UCA (leads), not an OR27 report or Law's account; carried as the value the layer draws today, not as a source of the held texts", tier=I, citations=[]),
             dict(id='B', value="the Emmitsburg road in front of Round Top, past 4 o'clock (Law's own account)", basis="Law (B&L-3): 'soon reached the Emmitsburg road in front of Round Top. Here our line of battle was formed' and 'It was now past 4 o'clock in the afternoon and our troops were in position for the attack'; single source (Law, B&L-3, plan Tier 3)", tier=I, citations=['bl_span_past4']),
         ],
         gaps_open=["the name of the place of the line and its hour in a report of 1863: not in the held OR27 text (CL-250 'Jul 2 15:30 Biesecker's Woods' cites the plan's source keys EPP, PADRE and HN-UCA (not OR27 reports); Scruggs's 3.30 p. m. is the only clock a regiment of the brigade prints for reaching the field)", "Law's own account prints a place (the Emmitsburg road in front of Round Top) and a clock (past 4 o'clock) for the formed line, in two sentences, and the place is a road in front of a hill, not a place the unit stood at: no stop is made of it (stop-candidates.json SC-03, SC-04)"],
         searched_ids=['place_words_hood_div'], register='law-lrt-no-place-or-clock-for-the-advance'),
    dict(id='LAW-005', time_window_raw='Jul 2 (no hour printed; after the 3.30 p. m. arrival of the 4th Alabama)', place="from the line across 'the intervening meadow' to 'the foot of the mountain' (no place name printed)", actors="Law's brigade; the 4th, 15th, 44th and 48th Alabama state it",
         event="The brigade advances from its line across a plowed field and meadow at the double-quick to the foot of the mountain, Law moving to the right at its base; the 15th is thrown to the right of the line and the 44th to the left.", tier=I,
         subs=[
             ["Scruggs (Fourth Alabama): after it took its position on the left of the brigade, the order was given to move forward, at the double-quick across a plowed field for half a mile", D, S, ['sc_left', 'sc_order', 'sc_dq'], ''],
             ["Scruggs: the regiment reached the foot of the mountain and halted a few minutes to reform the line", D, S, ['sc_foot'], "OCR 'lialted' for halted"],
             ["Sheffield (Forty-eighth Alabama): after lying in line a half hour the regiment was ordered forward and advanced a distance of 1 mile over a very rough and rugged road", D, S, ['sh_half'], ''],
             ["Perry (Forty-fourth Alabama): the regiment, having advanced with the brigade down the long slope and through the intervening meadow, was detached from its place in the line", D, S, ['pe_slope'], "OCR 'the i long slope'; the quote stops at 'meadow'"],
             ["Perry: the Forty-fourth was brought to the extreme left of the brigade", D, S, ['pe_left'], ''],
             ["Oates (Fifteenth Alabama): during the advance the two regiments on his right were moved by the left flank across his rear, which threw him on the extreme right of the whole line", D, S, ['oa_flank'], ''],
             ["Robertson: as the Texas Brigade approached the base of the mountain, General Law moved to the right, and Robertson moved obliquely to the right to close on him", D, S, ['ro_right'], ''],
             ["Robertson: a mountain held by the enemy in heavy force with artillery to the right of General Law's center was the key to the enemy's left", D, S, ['ro_key'], 'Robertson does not name the mountain'],
             ["The mountain of these reports is Round Top (Big Round Top, with Little Round Top beside it)", I, U, ['ch_sugar', 'ch_foot'], "no report of Law's brigade or of the Texas Brigade prints the name Round Top; Chamberlain (Union) names the hill beyond his left 'Great Round Top' and the Alabama regiments as his opponents (LAW-006); Law's own later account calls it Round Top (below)"],
             ["Law (B&L-3): after Hood and Law had protested against a front attack, an officer of General Longstreet's staff said in Law's hearing 'General Longstreet orders that you begin the attack at once', and Law at once moved his brigade to the assault", I, S, ['bl_order', 'bl_assault'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): Captain Hamilton of Hood's staff rode off with the protest and in about ten minutes returned with Longstreet's order", I, S, ['bl_ten'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): it was near 5 o'clock p. m. when the division advanced to the attack; the artillery on both sides had been warmly engaged for about fifteen minutes and fired heavily until the infantry became engaged", I, S, ['bl_near5', 'bl_artillery'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): the front line came upon the enemy's first line of battle, running along the lower slopes of the hills known as Devil's Den, which was separated from the latter (Round Top, in the sentence before) by Plum Run valley", I, S, ['bl_first_line', 'bl_plum'], "single source (Law, B&L-3, plan Tier 3); 'the latter' is Round Top by the sentence before it, which the OCR garbles ('TojD')"],
             ["Law (B&L-3): to secure his right flank he extended it well up on the side of Round Top, his brigade leaving in closing to the right a considerable interval between its left and the right of Robertson's Texas brigade, into which he threw Benning's Georgia brigade", I, S, ['bl_extended', 'bl_benning'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): General Hood was severely wounded in the arm by a shot from the Federal artillery as the division moved into action", I, S, ['bl_woundedarm'], "single source (Law, B&L-3, plan Tier 3); Longstreet (R430): 'soon after getting under fire'"],
         ],
         gaps_open=["the hour at which the advance began in a report of 1863: the held reports of Law's regiments print none (Scruggs: after 3.30 p. m.); Law's own later account prints 'near 5 o'clock p. m.' (inferred, single source); see LAW-007 for the clocks the reports of the neighbouring brigades print"],
         searched_ids=['place_words_hood_div'], register='law-lrt-no-place-or-clock-for-the-advance'),
    dict(id='LAW-006', time_window_raw='Jul 2 (no hour printed; the fight lasts an hour and a half in the 48th Alabama report)', place="the mountain: foot, slope and top (OR27 Confederate reports); 'the foot of Great Round Top', 'the western slope of the Great Round Top' (Chamberlain)", actors="15th and 47th Alabama (also the 4th, 44th and 48th) against the 20th Maine and Vincent's brigade",
         event="The Alabama regiments fight up the mountain; the 15th is charged five times and retreats when flanked on its right; Chamberlain's 20th Maine takes 400 prisoners mainly from the 15th and 47th Alabama and drives the enemy up the western slope of Great Round Top.", tier=I,
         subs=[
             ["Oates (Fifteenth Alabama): he was rapidly advancing up the mountain, and in his front he discovered a heavy force of the enemy", D, S, ['oa_up'], ''],
             ["Oates: his right passed over the top of the mountain, on the right of the line", D, S, ['oa_top'], ''],
             ["Oates: on reaching the 'toot' (foot) of the mountain below he found the enemy in heavy force posted in rear of large rocks upon a slight elevation beyond a depression of some 300 yards in width between the base of the mountain and the open plain beyond", D, S, ['oa_foot'], "OCR 'toot'"],
             ["Oates: the enemy, receiving re-enforcements, charged him five times", D, S, ['oa_five'], ''],
             ["Oates: he discovered that the enemy had flanked him on the right, and ordered a retreat", D, S, ['oa_flanked', 'oa_retreat'], ''],
             ["Scruggs (Fourth Alabama): the regiment advanced up the mountain under a galling fire to a second line behind another stone fence, and found it impossible to carry this position", D, S, ['sc_up', 'sc_imposs'], ''],
             ["Sheffield (Forty-eighth Alabama): after the contest had continued for an hour and a half, and the whole regiment had been brought to the front the third time, it was driven back", D, S, ['sh_hour'], ''],
             ["Campbell (Forty-seventh Alabama): the other seven companies went into the fight in line with the brigade; after the first repulse of the brigade he deployed a part of his men on the right of the brigade, where they remained until the close of the fight", D, S, ['ca_seven', 'ca_right'], ''],
             ["Perry (Forty-fourth Alabama): the regiment took possession of the heights, capturing 40 or 50 prisoners around the battery and among the cliffs", D, S, ['pe_took'], "the place is 'the heights'; the OR27 report prints no name"],
             ["Chamberlain (Twentieth Maine): four hundred prisoners, including two field and several line officers, were sent to the rear; these were mainly from the Fifteenth and Forty-seventh Alabama Regiments, with some of the Fourth and Fifth Texas", D, S, ['ch_pris'], 'a Union witness identifies the opponents of the 20th Maine'],
             ["Chamberlain: a staff officer of General Law was among the prisoners of the night advance; Law commanded the brigade immediately opposed to the Twentieth Maine during the fight", D, S, ['ch_staff', 'ch_opposed'], ''],
             ["Chamberlain: a considerable body of the enemy was seen passing from the direction of the foot of Great Round Top through the valley toward the front of his left", D, S, ['ch_foot'], 'the unit of that body is not named in the sentence'],
             ["Chamberlain: after the charge he had cleared the valley and driven the enemy up the western slope of the Great Round Top", D, S, ['ch_slope'], "OCR '-western'"],
             ["Rice (commanding the brigade): the enemy, passing one brigade by the right flank in three columns, pushed through the ravine toward the left of the brigade, came to a front and charged upon the Twentieth Maine", D, S, ['ri_brig'], 'the brigade is not named in the sentence'],
             ["At the time of the charge the Fifteenth and Forty-seventh Alabama stood at the foot and on the western slope of Great Round Top", I, U, ['oa_foot', 'ch_pris', 'ch_foot', 'ch_slope'], "no report states it as one sentence: Chamberlain names the regiments of the prisoners and, in other sentences, the foot and the slope of Great Round Top; Oates names 'the mountain'; no clock is printed for any of it"],
             ["Law (B&L-3): in the meantime his brigade, on the right, had swept over the northern slope of Round Top, cleared it of the enemy and, with a partial change of front to the left, advanced upon Little Round Top, which lay in rear of the spur on which the battery had been taken", I, S, ['bl_swept'], "single source (Law, B&L-3, plan Tier 3); the brigade, not a regiment"],
             ["Law (B&L-3): the change of direction soon exposed the brigade to a flank attack on the right by fresh troops (Vincent's brigade), making it necessary to retire it to the general line", I, S, ['bl_vincent'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): in less than an hour from the time of the advance the hill by Devil's Den opposite his center was taken, with three pieces of the artillery that had occupied it", I, S, ['bl_hour'], "single source (Law, B&L-3, plan Tier 3); OCR 'l)y' for by; the center of the division, not Law's brigade"],
             ["Law (B&L-3): he halted his line, which had become broken and disorganized by the roughness of the ground, and went back to the ridge from which it had advanced", I, S, ['bl_halted'], "single source (Law, B&L-3, plan Tier 3); the quote stops before 'I hurried back to the ridge' (the claim keeps only the halt)"],
         ],
         gaps_open=["the hour of the contact and of the charge: no report of Law's regiments prints one (the delegated windows of C-011 and C-013 are the project's, not a report's); Law's own later account gives 'less than an hour' from 'near 5 o'clock' for the hill by Devil's Den, the division's center, and no hour for his own brigade on Round Top", "the name Round Top in a report of 1863 by Law's brigade: none prints it; Law's later account does (above)", "which regiment of the brigade stood where on Round Top: Law's account speaks of the brigade, Oates of his right 'over the top of the mountain'"],
         searched_ids=['place_words_hood_div'], register='law-lrt-no-place-or-clock-for-the-advance'),
    dict(id='LAW-007', time_window_raw="Jul 2 from 3.30 p. m. to past 5 p. m. (five printed clocks, five referents; one of them in Law's own account, written about 24 years later)", place='no place printed with any of the four clocks', actors="4th Alabama (Law); the Texas Brigade on Law's left (1st Texas, 3rd Arkansas, 4th Texas); 44th Alabama (Law)",
         event="The clocks that the held reports print for the Alabama regiments' attack and for their neighbours' orders to advance.", tier=D,
         subs=[
             ["Scruggs: the regiment arrived at the scene of action at 3.30 p. m., took its position on the left of the brigade, and 'the order was then given to move forward'", D, S, ['sc_330', 'sc_left', 'sc_order'], ''],
             ["Work (First Texas, Texas Brigade): the regiment was ordered forward to the attack about 4 p. m.", D, S, ['wo_4'], ''],
             ["Manning (Third Arkansas, Texas Brigade): about 4 o'clock on the evening of July 2 he was ordered to move against the enemy", D, S, ['ma_4'], ''],
             ["Bane (Fourth Texas, Texas Brigade): about 4.30 p. m. the 2d instant the regiment was ordered to advance on the enemy", D, S, ['ba_430'], "the 4th and 5th Texas closed on Law's right (Robertson); Bane's own report prints the clock"],
             ["Perry (Forty-fourth Alabama): General Benning's brigade of Georgians advanced into action, its extreme right lapping upon the regiment's left; 'It was now past .5 p. m.' and the conflict continued to rage with great fury until dark", D, S, ['pe_5'], "OCR '.5 p. m.' is read as 5 p. m."],
             ["The Texas Brigade's Fourth and Fifth Texas fought in the center of Law's brigade", D, S, ['ro_center'], 'Robertson'],
             ["General Hood received a severe wound soon after getting under fire", D, S, ['lo_hood'], 'Longstreet; no hour'],
             ["Law (B&L-3): it was near 5 o'clock p. m. when the division advanced to the attack, the artillery on both sides having been engaged for about fifteen minutes", I, S, ['bl_near5', 'bl_artillery'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): 'It was now past 4 o'clock in the afternoon and our troops were in position for the attack'", I, S, ['bl_past4'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): Captain Hamilton rode off with the protest and in about ten minutes returned with the order to begin the attack at once", I, S, ['bl_ten', 'bl_order'], "single source (Law, B&L-3, plan Tier 3)"],
         ],
         scenarios=[
             dict(id='A', value='from 3.30 p. m.: the 4th Alabama is at the scene of action and ordered forward', basis="Scruggs (4th Alabama, left of Law's brigade): arrival 3.30 p. m., then the order to move forward", tier=I, citations=['sc_330', 'sc_order']),
             dict(id='B', value='about 4 p. m.: the Texas Brigade is ordered forward', basis="Work (1st Texas) and Manning (3rd Arkansas): 'about 4 p. m.', 'about 4 o'clock'; the brigade on Law's left", tier=I, citations=['wo_4', 'ma_4']),
             dict(id='C', value='about 4.30 p. m.: the 4th Texas is ordered to advance', basis="Bane (4th Texas, which closed on Law's right): 'About 4.30 p. m.'", tier=I, citations=['ba_430']),
             dict(id='D', value='past 5 p. m.: the 44th Alabama is on the heights as Benning comes up', basis="Perry (44th Alabama): 'It was now past .5 p. m.'", tier=I, citations=['pe_5']),
             dict(id='E', value="near 5 o'clock p. m.: the division advances to the attack (Law's own account)", basis="Law (B&L-3, about 24 years later): 'It was near 5 o'clock p. M. when we advanced to the attack. The artillery on both sides had been warmly engaged for about fifteen minutes'; single source (Law, B&L-3, plan Tier 3)", tier=I, citations=['bl_near5', 'bl_artillery']),
         ],
         gaps_open=["no report prints one clock for the Alabama regiments' step-off or contact; no clock is chosen here (the project's C-011 and C-013 carry their own delegated defaults and are not changed by this row)", "Law's own account (near 5 o'clock) is one participant's clock written years later, on the Confederate clock; no correction for the difference of the two armies' clocks is applied"],
         searched_ids=['clocks_hood_div'], register='law-lrt-no-place-or-clock-for-the-advance'),
    dict(id='LAW-008', time_window_raw="Jul 2 about 4 p. m. (Rice, Chamberlain); between 4 and 6 p. m. (Barnes)", place="Little Round Top: 'the southern slope' (Chamberlain); 'the Round Top' (Barnes)", actors="Vincent's brigade (20th Maine, 83rd Pennsylvania, 44th New York, 16th Michigan); Warren; Sykes; Barnes",
         event="The defenders of Little Round Top move into position: Union clocks and places that bound the contact from the other side.", tier=D,
         subs=[
             ["Rice: the brigade, under the command of the late Colonel Vincent, was detached from the division and ordered into position at about 4 p. m. of the 2d instant, on the extreme left of our line of battle", D, S, ['ri_4'], ''],
             ["Chamberlain: somewhere near 4 p. m. a sharp cannonade at some distance to the left and front was the signal for a sudden and rapid movement of the whole division", D, S, ['ch_4'], ''],
             ["Chamberlain: passing to the southern slope of Little Round Top, Colonel Vincent indicated the ground the Twentieth Maine was to occupy", D, S, ['ch_south'], ''],
             ["Chamberlain: the line faced toward a more conspicuous eminence southwest of it, known as Sugar Loaf, or Round Top", D, S, ['ch_sugar'], ''],
             ["Rice: the brigade had scarcely formed line of battle and pushed forward its skirmishers when a division of the enemy's forces, under General Hood, made a desperate attack along the entire line of the brigade", D, S, ['ri_hood'], ''],
             ["Barnes: between 4 and 6 o'clock in the afternoon orders were received from General Sykes to move toward the left and to the front", D, S, ['ba_46'], ''],
             ["Barnes: General Warren, of the staff of General Meade, came up riding rapidly from the left, and, pointing out the position of the elevation known as the Round Top, urged the importance of assistance in that direction", D, S, ['ba_warren'], "Warren's own report is not in the held volume"],
         ],
         scenarios=[
             dict(id='A', value='about 4 p. m.', basis="Rice: 'ordered into position at about 4 p. m.'; Chamberlain: 'Somewhere near 4 p. m.' for the movement of the division", tier=D, citations=['ri_4', 'ch_4']),
             dict(id='B', value='between 4 and 6 p. m.', basis="Barnes: 'Between 4 and 6 o'clock in the afternoon, orders were received from General Sykes to move toward the left'", tier=D, citations=['ba_46']),
         ],
         gaps_open=["Warren's own report and Vincent's own report of Gettysburg are not in the held volume (OR27-1-R194 'Strong Vincent' is his report of 21 June at Upperville and is not used)"],
         searched_ids=['warren_report', 'vincent_report'], register='law-lrt-no-law-or-hood-report'),
    dict(id='LAW-009', time_window_raw='Jul 2 about dark to the night (9 p. m. for the 20th Maine)', place="in the enemy's front some 200 yards distant (4th Alabama); the battle-ground (48th); our right (47th, as skirmishers); no place name", actors="4th, 47th, 48th Alabama; the 20th Maine",
         event="The Alabama regiments hold the ground of the fight through the night and post pickets; Chamberlain records 9 p. m. and the enemy very near his right.", tier=D,
         subs=[
             ["Scruggs (Fourth Alabama): having received a fresh supply of cartridges about dark, the regiment remained in the enemy's front, some 200 yards distant, during the night", D, S, ['sc_night'], "OCR '[J' before 'about dark'"],
             ["Sheffield (Forty-eighth Alabama): the regiment reformed and was carried to the front, where the battle-ground was held during the night, bringing off our wounded", D, S, ['sh_night'], ''],
             ["Sheffield: 24 men were taken prisoners, with Captain Edwards and Lieutenant Christian (of General Law's staff), while posting pickets after night on the 2d ultimo", D, S, ['sh_pickets'], ''],
             ["Campbell (Forty-seventh Alabama): after the firing ceased, in obedience to orders from Colonel [James L.] Sheffield, commanding brigade, he threw his regiment out as skirmishers on our right, where they remained until morning", D, S, ['ca_skirm', 'ca_skirm2'], "OCR 'skii'- mishers'"],
             ["Sheffield: he ordered his regiment to reform in the rear of its advanced position; while doing this he was ordered to take command of the brigade", D, S, ['sh_cmd'], ''],
             ["Chamberlain: 'It was now 9 p. m.'; support to his right was very near the enemy, their movements and words even being distinctly heard by his regiment", D, S, ['ch_9', 'ch_words'], ''],
             ["Chamberlain: Colonel Fisher's brigade was to advance and seize the western slope of Great Round Top, where the enemy had shortly before been driven", D, S, ['ch_fisher'], ''],
             ["Law (B&L-3): at the close of the engagement Hood's division held the hill where the battery had been taken and the ridge to its left, its right extending across Devil's Den and well up on the north-western (slope of Round Top; the OCR gives 'sloi3e')", I, S, ['bl_held', 'bl_right'], "single source (Law, B&L-3, plan Tier 3); the division, not a regiment"],
             ["Law (B&L-3): during the night the line was strengthened by the construction of a breastwork of the loose stones that abounded all along the positions occupied by the troops", I, S, ['bl_breastwork'], "single source (Law, B&L-3, plan Tier 3); the only statement in the held texts that the Confederate line on the Round Top ground built stone works that night"],
             ["Law (B&L-3): the fighting continued in 'see-saw' style, first one side and then the other gaining ground or losing it, with small advantage to either, until dark", I, S, ['bl_seesaw'], "single source (Law, B&L-3, plan Tier 3)"],
         ],
         gaps_open=["a place name for any of the Alabama regiments' night positions in a report of 1863: none printed (the plan's CL-255 names 'Round Top / Devil's Den and Plum Run' without saying which part of the formation stood where); Law's later account names the division's right (across Devil's Den and well up the north-western slope of Round Top) and no regiment", "the breastwork of loose stones of the night of 2 July is Law's statement alone (inferred, single source): its length, line and hour are not printed, and no work is pre-placed or given a construction animation on this basis (the earthwork rule needs a window and a second source or the inferred marking)"],
         searched_ids=['place_words_hood_div'], register='law-lrt-no-place-or-clock-for-the-advance'),
    dict(id='LAW-010', time_window_raw="n/a (reports that were never written; Law and Norton write years later)", place='n/a', actors='Law (brigade, then Hood\'s division), Hood, Warren',
         event="Law, Hood and Warren filed no report of Gettysburg that the Official Records print; Law says why he made none; the printed index lists Law and Hood only as 'Mentioned'.", tier=I,
         subs=[
             ["Law (B&L-3): General Hood was wounded early in the engagement on the 2d of July and, relinquishing the command of the division, could not report its subsequent operations", I, S, ['bl_hood_wounded'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): as senior brigadier he succeeded to the command of Hood's division and directed its movements during the engagements of the 2d and 3d of July", I, S, ['bl_succeeded'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Law (B&L-3): he was only able to obtain the reports of brigade commanders a very short time before being ordered to the army of General Bragg at Chickamauga; this prevented him from making a report at the time, and it was afterward neglected", I, S, ['bl_prevented'], "single source (Law, B&L-3, plan Tier 3)"],
             ["Norton (1913): neither Law nor Hood made any official report of his part in the battle of Gettysburg; Law explains why, years after the battle, in a paper in the Century Magazine published in Battles and Leaders", I, S, ['no_rep', 'no_rep_law'], "single source (Norton, 1913); derivative of Law's own paper for the reason, so it is not a second witness for Law"],
             ["Norton (1913): General Warren made no official report, and died in 1882", I, S, ['no_rep_warren'], "single source (Norton, 1913, secondary)"],
             ["The printed general index of the second part of OR27 lists Law only as 'Mentioned' (OCR 'Meutioned', with page numbers)", D, S, ['ix_law'], ''],
             ["The printed general index of the second part of OR27 lists Hood only as 'Mentioned' (with page numbers)", D, S, ['ix_hood'], ''],
             ["The printed general index of the first part of OR27 lists Gouverneur K. Warren for correspondence with Humphreys and with Meade and as 'Mentioned', and has no Report line for him", D, S, ['ix_warren'], ''],
             ["No report of Gettysburg by Law, Hood or Warren is printed in OR27", I, S, ['ix_law', 'ix_hood', 'ix_warren', 'bl_prevented', 'no_rep', 'no_rep_warren'], "reasoning: the printed index gives every reporting officer a Report line and gives these three none; the printed contents of five scans (the three held parts and the two witnesses of acquired_4.json) carry no Report heading for them (verify.json, scan_absence); Law states that he made none; single-source statements (Law, Norton) support the same absence"],
         ],
         gaps_open=["a contemporaneous account of the movements of Hood's division on 2 July by Hood or Law: none exists in OR27; the reports of the Alabama regiments (R443-R447), of Longstreet (R430) and of the Texas Brigade are the only official sources", "Warren's own account of his part on Little Round Top: no report was made; his private letters printed in Norton (1913, 'The Warren Letters') are not transcribed here", "Hood's own account: the Southern Historical Society Papers vol. 4 (held, tmp/library/ws9) print 'Letter from General J. B. Hood' (1875, p. 145), a participant letter of Tier 3 that is not transcribed here"],
         searched_ids=['law_reports', 'hood_reports', 'warren_report', 'scan_p2_cornell', 'scan_p2_illinois', 'scan_p2_lee', 'scan_p1_cornell', 'scan_p1_illinois'], register='law-lrt-no-law-or-hood-report'),
]

# searches the builder runs on the held text, so that the gaps above are counted, not asserted
SEARCHES = {
    'scan_p2_cornell': dict(kind='scan_absence', part=2, file='tmp/library/or27/cu31924077728255_djvu.txt', what='OR27 part 2, held Cornell scan (cu31924077728255): a report heading for Hood, Law or Warren; contents Nos. 442 to 447; the index entries of Law and Hood'),
    'scan_p2_illinois': dict(kind='scan_absence', part=2, file='tmp/library/law2/warofrebellion272unit_djvu.txt', what='OR27 part 2, University of Illinois scan (warofrebellion272unit): the same counts'),
    'scan_p2_lee': dict(kind='scan_absence', part=2, file='tmp/library/law2/warofrebellionco272unit_djvu.txt', what='OR27 part 2, Harold B. Lee Library scan (warofrebellionco272unit): the same counts'),
    'scan_p1_cornell': dict(kind='scan_absence', part=1, file='tmp/library/or27/cu31924077699761_djvu.txt', what='OR27 part 1, held Cornell scan (cu31924077699761): a report heading for Warren (Hood, Law); the main index entry of Gouverneur K. Warren'),
    'scan_p1_illinois': dict(kind='scan_absence', part=1, file='tmp/library/law2/warofrebellion271unit_djvu.txt', what='OR27 part 1, University of Illinois scan (warofrebellion271unit): the same counts'),
    'law_reports': dict(what="a report signed by Law, or headed as Law's, in OR27 part 2 (index authors and text)", kind='index_author', pattern=r'\bLaw\b', parts=(2,)),
    'hood_reports': dict(what="a report signed by Hood, or headed as Hood's, in OR27 part 2 (index authors and text)", kind='index_author', pattern=r'\bHood\b', parts=(2,)),
    'warren_report': dict(what="a Gettysburg report by Gen. G. K. Warren (not Col. Warren W. Packer) in OR27 part 1 (index authors)", kind='index_author', pattern=r'Gouverneur|G\. ?K\. ?Warren|\bWarren\b(?! W\.)', parts=(1,)),
    'vincent_report': dict(what="a Gettysburg report by Vincent in OR27 part 1 (index authors; the record found is the report of 21 June)", kind='index_author', pattern=r'\bVincent\b', parts=(1,)),
    'route_words': dict(what="Willoughby, Black Horse, Slyder, Plum Run, Devil's Den, Round Top, Sugar Loaf in the reports of Hood's division and Longstreet's (R430, R432, R442 to R462)", kind='text', pattern=r"willoughby|slyder|plum run|devil|round[- ]?top|sugar.?loaf", records=['OR27-2-R430', 'OR27-2-R432'] + ['OR27-2-R%d' % n for n in range(442, 463)]),
    'place_words_hood_div': dict(what="Round Top, Round-Top, Devil's Den, Biesecker, Slyder, Plum Run, Willoughby in the reports of Hood's division (R442 to R462)", kind='text', pattern=r"round[- ]?top|devil|biesecker|slyder|plum run|willoughby", records=['OR27-2-R%d' % n for n in range(442, 463)]),
    'clocks_hood_div': dict(what="'p. m.' and 'o'clock' clocks in the five Alabama reports (R443 to R447)", kind='text', pattern=r"\d[\d.:]*\s*p\.\s*m\.|o'clock", records=['OR27-2-R%d' % n for n in range(443, 448)]),
}

CONFLICTS = [
    dict(id='LAW-CF-01', topic="When Law's brigade reached the field (2 July)", row='LAW-003', scenarios='LAW-003',
         related=['T2-048', 'T2-097', 'C-011'], note="Two printed times with two referents: the brigade joined its division about noon (Longstreet); the 4th Alabama reached the scene of action at 3.30 p. m. (Scruggs). Law's own account (B&L-3, about 24 years later, scenario C, inferred, single source) gives 'shortly before noon' at Gettysburg, on the same side of the day as Longstreet's noon. The project's arrival gate for the brigade is the plan ledger's 'about noon'; this conflict does not move any gate (Q04)."),
    dict(id='LAW-CF-02', topic="Length of Law's march from New Guilford", row='LAW-002', scenarios='LAW-002', related=[],
         note="20 miles (Sheffield), about 24 miles (Scruggs), '2i miles' (Perry, OCR), twenty-four miles (Law's own account, scenario D, inferred, single source). A length of march is a figure about effort, not a time, and moves no stop; it is carried so that the unit cards do not print one figure for the four."),
    dict(id='LAW-CF-03', topic="The clock of the Alabama regiments' attack on the mountain", row='LAW-007', scenarios='LAW-007', related=['C-011', 'C-013'],
         note="Five printed clocks of five referents (4th Alabama, the Texas Brigade on Law's left, the 4th Texas, the 44th Alabama, and Law's own account: the division advanced 'near 5 o'clock p. m.', scenario E, inferred, single source, written about 24 years later). The project's delegated windows C-011 (Hood's step-off) and C-013 (Chamberlain's charge) keep their own scenarios and defaults; this row adds no default and changes neither."),
    dict(id='LAW-CF-04', topic="When the defenders of Little Round Top moved into position (Union clock)", row='LAW-008', scenarios='LAW-008', related=['C-013'],
         note="About 4 p. m. (Rice, Chamberlain) or between 4 and 6 p. m. (Barnes). The Union clock and the Confederate clock were reported to differ by about 20 minutes (the plan's own note); no correction is applied."),
    dict(id='LAW-CF-05', topic="Where Hood's division stood before the advance (2 July, 15:30 to past 4 o'clock)", row='LAW-004', scenarios='LAW-004', related=['CL-250'],
         note="The layer draws the division at Biesecker's Woods from 15:30 (the plan's clause CL-250, sourced to leads); Law's own account (B&L-3, inferred, single source) prints the Emmitsburg road in front of Round Top at past 4 o'clock. The two are not shown to be one place or two: no default is chosen, and neither becomes a stop (stop-candidates.json)."),
]


# Draft stop claims: what a ledger row would say if Law's own account were read into the placement chain. Each is run through the placement builder's own stopTest (law_lrt.stop_candidates);
# `disposition` is the hand reading (curation) and must begin 'excluded: ' while no draft is admitted. The harness result is stored beside it.
def _w(printed, t=None, approx=True):
    return {'printed': printed, 'date': '1863-07-02', 't_iso': t, 'approx': approx}


STOP_DRAFTS = [
    dict(id='SC-01', unit='cs-1c-hood-law', kind='arrival_road', when=_w('shortly before noon'), place={'printed': 'Gettysburg', 'gazetteer_ref': None}, quote_key='bl_3am',
         claim="Law's brigade arrives at Gettysburg 'shortly before noon' (Law, B&L-3)",
         disposition="excluded: 'shortly before noon' is neither a printed clock nor a printed period (the builder's timeOf answers no_printed_time) and 'there' (Gettysburg) is not a gazetteer place; the ledger already carries 'about noon' for the brigade at Gettysburg from Longstreet (claim PD-1c-hood-law-02) and it makes no stop either"),
    dict(id='SC-02', unit='cs-1c-hood-law', kind='position', when=_w('shortly before noon'), place={'printed': 'on the Chambersburg road about a mile from the town', 'gazetteer_ref': 'GZ-040', 'direction_or_road': 'the Chambersburg road'}, quote_key='bl_span_noon',
         claim="Law's brigade is on the Chambersburg road about a mile from the town at 'shortly before noon' (Law, B&L-3)",
         disposition="excluded: no printed clock (no_printed_time) and the place is a road, where a stop needs a place (the position along a road is not printed); the quote also says it of 'the other brigades' resting there, Law's brigade having 'come up' after them"),
    dict(id='SC-03', unit='cs-1c-hood-law', kind='position', when=_w("past 4 o'clock", '1863-07-02T16:00:00'), place={'printed': 'the Emmitsburg road in front of Round Top', 'gazetteer_ref': 'GZ-041', 'direction_or_road': 'the Emmitsburg road'}, quote_key='bl_span_past4',
         claim="Hood's division (Law's brigade on its right) stands on the Emmitsburg road in front of Round Top, in position for the attack, past 4 o'clock (Law, B&L-3)",
         disposition="excluded: a clock and a place in one quote, but the place is the Emmitsburg road, a gazetteer line: the builder refuses a road as the place of a stop (place_is_a_road), and the quote puts the right 'between the road and the mountain', not at a point of the road"),
    dict(id='SC-04', unit='cs-1c-hood-law', kind='position', when=_w("past 4 o'clock", '1863-07-02T16:00:00'), place={'printed': 'in front of Round Top', 'gazetteer_ref': 'GZ-010'}, quote_key='bl_span_past4',
         claim="Hood's division (Law's brigade on its right) stands at Round Top, in position for the attack, past 4 o'clock (the reading that would pass the mechanical test)",
         disposition="excluded: the builder's mechanical test passes (Round Top is a gazetteer hill named in the quote, past 4 o'clock is read as 16:00) but the quote says 'in front of Round Top', the line facing the hill across the valley; reading it as AT the hill (sigma 692 m) would draw the regiments on the mountain from 16:00, an hour before the step-off the same account prints ('near 5 o'clock'), and would contradict the 'two lines' on the Emmitsburg road in the same passage. A hand reading refuses it; no stop is made"),
    dict(id='SC-05', unit='cs-1c-hood-law-15al', kind='engagement', when=_w("near 5 o'clock p. M.", '1863-07-02T17:00:00'), place={'printed': 'the base of Round Top', 'gazetteer_ref': 'GZ-010'}, quote_key='bl_span_near5',
         claim="The 15th Alabama is at the base of Round Top near 5 o'clock p. m. (the pairing the quote's words would give if read as one claim)",
         disposition="excluded: the mechanical test passes (a clock and the gazetteer hill in one quote), but the quote prints the clock of the step-off ('when we advanced to the attack') and the place where the troops were 'then' concealed, that is when they engaged the Federal infantry, after the advance; it does not put any unit at the base of Round Top at near 5 o'clock, and it speaks of the division, not of the 15th Alabama. A stop made of it would stand the regiment on the mountain at the minute the account says it set out from the Emmitsburg road line"),
    dict(id='SC-06', unit='cs-1c-hood-law', kind='movement', when=_w('In less than an hour from the time we advanced to the attack', None, False), place={'printed': 'the northern slope of Round Top', 'gazetteer_ref': 'GZ-010'}, quote_key='bl_span_swept',
         claim="Law's brigade sweeps over the northern slope of Round Top and advances on Little Round Top in the hour after the advance (Law, B&L-3)",
         disposition="excluded: the time is a span measured from another clock, not a printed clock or period (no_printed_time); deriving 'before about 18:00' is arithmetic on two figures of one participant ('near 5 o'clock', 'less than an hour'), and the 'less than an hour' belongs to the capture of the hill by Devil's Den, the division's center, while the brigade's sweep is 'in the meantime' with no figure"),
    dict(id='SC-07', unit='cs-1c-hood-law', kind='night_position', when=_w('At the close of the engagement', None, False), place={'printed': "Devil's Den and the north-western slope of Round Top", 'gazetteer_ref': 'GZ-011'}, quote_key='bl_span_night',
         claim="Hood's division holds the hill where the battery was taken and the ridge to its left, its right across Devil's Den and up the north-western slope of Round Top, at the close of the engagement (Law, B&L-3)",
         disposition="excluded: 'at the close of the engagement' is neither a printed clock nor a printed named period of the builder (no_printed_time), and the place is the division's right flank, not a place for Law's regiments; the plan's own night clause CL-255 stays unresolved for the same reason"),
    dict(id='SC-08', unit='cs-1c-hood-law', kind='march', when=_w("At 3 o'clock on the morning of the 2d", '1863-07-02T03:00:00', False), place={'printed': 'New Guilford', 'gazetteer_ref': None}, quote_key='bl_3am',
         claim="Law's brigade leaves New Guilford at 3 o'clock on the morning of 2 July (Law, B&L-3)",
         disposition="excluded: New Guilford and Greenwood are not in the gazetteer (no_gazetteer_place: no coordinate in the repository), no road of the march is named, and a departure from an unplaced village is not a stop"),
]
STOP_FIXTURE = {'claim_id': 'FIXTURE-GOOD', 'unit_id': 'fixture', 'kind': 'position', 'when': _w('about 4 p. m.', '1863-07-02T16:00:00'), 'place': {'printed': 'Little Round Top', 'gazetteer_ref': 'GZ-009'},
                'source': {'quote': 'constructed fixture, not a source: at about 4 p. m. the regiment stood on Little Round Top'}}


# ---- DEC-LAW3 (2026-12-20): the second-source read (Hood's letter, Oates's article and book, Longstreet's later accounts, Bryan and Benning, Maine at Gettysburg): data in law_lrt_second.py
import law_lrt_second as _S2  # noqa: E402

CITES.update(_S2.CITES2)
SOURCES.update(_S2.SOURCES2)
FCITES.update(_S2.FCITES2)
WITNESS = dict(_S2.WITNESS)
_S2.patch_rows(ROWS)
_S2.patch_conflicts(CONFLICTS)
STOP_DRAFTS.extend(_S2.STOP_DRAFTS2)
