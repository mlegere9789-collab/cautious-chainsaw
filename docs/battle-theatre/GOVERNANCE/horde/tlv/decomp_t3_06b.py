"""T3 series, second lane, batch 6 part b (T3-140 to T3-148): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '142n': "6 hits, all read: a Union regiment of Colonel Brooke's brigade constructing breastworks during the night of the 3d; the 8th Ohio's colour captures and a horse shot on the night of the 3d; two regiments that held their ground during the night of the 3d; a Confederate note of changing position during the night of Jul 2; and a Confederate battalion whose batteries withdrew to camp in the rear on the night of the 3d. They show breastworks and withdrawals, not fires, pickets without fires, burying, dead-horse piles or lantern-lit work",
    '143n': "5 hits, all read: the same Union and Confederate passages as for the Union lines (a regiment building breastworks, the 8th Ohio, two regiments holding ground, a Confederate battalion whose batteries withdrew to camp in the rear on the night of the 3d); none describes the Confederate lines' fires, pickets, resupply or wounded before the retreat orders",
    '144c': "3 hits, all read: a dispatch of the headquarters on a council of war held on the night of the 2d (Meade's), and two passages on the council of war at Winchester in June (Milroy, McReynolds); none is a council of Lee on the night of Jul 3",
}
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'
SLW = "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3"
SLB = 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)'
SECG = 'Tier 4 / secondary: later guide quoting a source'
BL3 = 'tmp/library/misc/battlesleadersof03cent_djvu.txt'
BL3W = 'Battles and Leaders of the Civil War, vol. 3 (New York 1888): J. D. Imboden, The Confederate Retreat from Gettysburg'
BL3B = 'running heads of the scan ("THE CONFEDERATE RETREAT FROM GETTYSBURG" with the page number); the page was not read on the page image'


def imb(r, key, pieces, page):
    return r.cite_file(key, BL3, pieces, 'BL3-IMBODEN-1888', BL3W, str(page), BL3B, author='J. D. Imboden', evidence_class=MEM)


def T3_140():
    r = R('T3-140', tags='(none: gap)')
    s_w = r.look("who recovered the wounded and dead between the lines on the night of Jul 3, a truce, and where fires burned", r"(truce).{0,300}(wounded|dead).{0,200}(July\s+3|3d|night)|(night\s+of\s+the\s+3d).{0,300}(wounded).{0,200}(between\s+the\s+lines|brought\s+in|removed)", read=RD.get('140w'))
    s_l = r.look_lib("the recovery of the wounded between the lines on the night of Jul 3 and the fires of the field", r"(wounded|dead).{0,200}between\s+the\s+lines.{0,300}(night\s+of\s+(the\s+)?(third|3d|July\s+3)|July\s+3)", read=RD.get('140l'))
    r.gap('time', 'Jul 3 evening-night NIGHT', 'Jul 3 evening to night', search=[s_w], tier=INF, note="the row is an open gap by its own words")
    r.gap('place', 'Battlefield between the ridges', 'The battlefield between the ridges', search=[s_w, s_l], tier=INF)
    r.gap('unit', 'Union and Confederate burial and recovery details; wounded between the lines', 'The Union and Confederate burial and recovery details and the wounded between the lines', search=[s_w, s_l], tier=INF)
    r.gap('action', 'Who recovered the wounded and dead between the lines on the night of Jul 3, truce or no truce, and where fires burned: not found.', 'Who recovered the wounded and the dead between the lines on the night of Jul 3, with a truce or without, and where fires burned', search=[s_w, s_l], tier=INF, note="the plan's own statement that it was not found; Curtis p. 450 and Maulsby p. 806 speak of a night that is probably Jul 2 and are not used")
    r.notclaimed('Source: regimental histories, Letterman’s full report, Brinton, Guild; Coco, A Vast Sea of Misery.', "the plan's list of where to look; not a claim of this row")
    r.notclaimed('(none: gap)', "the plan's note that no source tag was given")
    return r


def T3_141():
    r = R('T3-141', tags='ENV-ASTRO; TF-WX')
    r.cite_file('jac_7', SL, ['at 9:00 p.m., 7/10 cumulus'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', SLB, evidence_class=SECG)
    r.el('time', 'Jul 3 21:16 moonrise', 'Moonrise at 21:16 local mean time on Jul 3 1863', PROC, 'computed', (), note=EPH)
    r.notclaimed('NIGHT', "the plan's night marker")
    r.el('place', 'Whole field (alt 7 deg az 110 at 22:00; 27 deg az 132 at 24:00)', 'At 22:00 the moon altitude is 7 degrees and the azimuth 110 degrees; at 24:00 the altitude is 27 degrees and the azimuth 132 degrees', PROC, 'computed', (), note=EPH)
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Moon rises 88% lit;', 'The moon rises 88 percent lit', PROC, 'computed', (), note=EPH)
    r.el('action', 'sky 7/10 cumulus at 21:00 so the moon shows through gaps;', "The guide quoting Jacobs: at 9:00 p. m., 7/10 cumulus; that the moon shows through gaps is the plan's inference", INF, PART, ['d_jac_7'], note="a modern guide quoting a record not held; the record's weather value, not the inference of the gaps")
    r.el('action', 'wet surfaces after the storm.', "Surfaces are wet after the storm of the evening (design value of row T3-133)", PROC, 'procedural', (), note="a design parameter of the plan")
    r.el('action', 'Astronomical twilight ended 21:33.', 'Astronomical twilight ended at 21:33', PROC, 'computed', (), note=EPH)
    r.notclaimed('Computed.', "the plan's own statement of how the values were obtained")
    return r


def T3_142():
    r = R('T3-142', tags='ENV-NIGHT')
    r.cite_re('br_3d', 1, r"Du.{1,3}ing the night of the 3d, my regiment was engaged in constructing breastworks", expect='R')
    s_n = r.look("night activity of the Union lines on the night of Jul 3 (fires, picket posts, resupply, burying, dead-horse piles)", r"(night\s+of\s+the\s+3d).{0,300}(pickets?|fires?|ammunition|burying|buried)|(during\s+the\s+night).{0,100}(3d|third|July\s+3).{0,300}(ammunition|supplied|replenish)", read=RD.get('142n'))
    r.gap('time', 'Jul 3 night NIGHT', 'Jul 3 at night', search=[s_n], tier='plausible-procedural')
    r.gap('place', 'Union lines, Cemetery Ridge and Culp’s Hill', 'The Union lines on Cemetery Ridge and Culp\'s Hill', search=[s_n], tier='plausible-procedural')
    r.gap('unit', 'Union infantry and artillery', 'The Union infantry and artillery', search=[s_n], tier='plausible-procedural')
    r.el('action', 'Night activity (fires, picket posts, resupply, burying, dead-horse piles) is not documented in any fetched source.', "A regimental report of Colonel Brooke's brigade says that during the night of the 3d the regiment was engaged in constructing breastworks; fires, picket posts, resupply, burying and dead-horse piles are in no report read", DOC, PART, ['br_3d'], search=[s_n], note="the same report has the regiment behind the intrenchments 'on the 3d' in the next sentence, so its 'night of the 3d' may be the night of Jul 2; the other items stay undocumented")
    r.el('action', 'Plausible-procedural fill: pickets without fires on contact lines, fires in rear camps, lantern-lit ammunition and hospital work.', 'Plausible-procedural fill: pickets without fires on contact lines, fires in rear camps, lantern-lit ammunition and hospital work', PROC, 'procedural', (), note="a design hypothesis of the plan, marked in the product")
    r.el('plan note', 'Marked ‘plausible- procedural’ (seeded, reproducible, labelled in product). Replace with sourced detail if acquired.', "The fill is marked plausible-procedural, seeded, reproducible and labelled in the product; to be replaced with sourced detail if acquired", PROC, 'procedural', (), note="the plan's own labelling rule")
    return r


def T3_143():
    r = R('T3-143', tags='ENV-NIGHT')
    r.cite_re('hu_nt', 2, r"the night of the 3d\. The batteries all withdrew to camp in the rear", expect='R')
    r.cite_re('cb_dark', 2, r"The guns remained in this position till after dark, when they were withdrawn", expect='R435')
    r.cite_re('gu_req', 2, r"Every available means of transportation was called into requisition", expect='R427')
    s_n = r.look("night activity of the Confederate lines before the retreat orders on the night of Jul 3", r"(night\s+of\s+the\s+3d).{0,300}(pickets?|fires?|ammunition|burying|buried)", read=RD.get('143n'))
    r.gap('time', 'Jul 3 night NIGHT', 'Jul 3 at night', search=[s_n], tier='plausible-procedural')
    r.gap('place', 'Confederate lines, Seminary Ridge', 'The Confederate lines on Seminary Ridge', search=[s_n], tier='plausible-procedural')
    r.el('unit', 'Confederate infantry and artillery', "Cabell: the guns remained in their position till after dark, when they were withdrawn; another battalion: the night of the 3d the batteries all withdrew to camp in the rear", DOC, PART, ['cb_dark', 'hu_nt'], note="two battalions' guns")
    r.el('action', 'Night activity before the retreat orders: not documented.', "Cabell: the guns remained in position till after dark, when they were withdrawn; the rest of the night activity before the retreat orders is not documented", DOC, PART, ['cb_dark'], search=[s_n], note="a small documented anchor of one battalion")
    r.el('action', 'Plausible-procedural fill as above;', 'Plausible-procedural fill as for the Union lines', PROC, 'procedural', (), note="a design hypothesis of the plan, marked in the product")
    r.el('action', 'ammunition resupply and wounded movement toward Cashtown are documented from the next row.', "Guild: every available means of transportation was called into requisition for the wounded; the plan refers to the next rows for the documented movement", DOC, PART, ['gu_req'], note="the movement toward Cashtown is read in rows T3-144 to T3-147")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_144():
    r = R('T3-144', tags='GUILD; W-RET')
    r.cite_re('gu_mid', 2, r"At midnight, July .{1,2}3, after the fiercest and most sanguinary battle ever fought on this continent, the general commanding gave orders for our army to withdraw from Gettysburg and fall back to Hagerstown", expect='R427')
    r.cite_re('le_dark', 2, r"The army retained its position until dark", expect='R426')
    r.cite_re('lo_361', 2, r"After night, I received orders to make all the needful arrangements for our retreat\. The orders for preparation were given, and the work was begun before daylight on the 4th", expect='R430')
    s_c = r.look("a council of war held by Lee on the night of Jul 3 before the retreat", r"council\s+of\s+war.{0,300}(Lee|retreat|withdraw)|(Lee).{0,200}council.{0,200}(retreat|withdraw|July\s+3)", read=RD.get('144c'))
    r.el('time', 'Jul 3 ~24:00 NIGHT', "Guild: at midnight, July 3, the general commanding gave orders for our army to withdraw from Gettysburg and fall back to Hagerstown; Lee: the army retained its position until dark of Jul 4; Longstreet: after night (Jul 3) I received orders to make all the needful arrangements for our retreat, the work begun before daylight on the 4th", DOC, CONF, ['gu_mid', 'le_dark', 'lo_361'], scenario=['A', 'B'], note="midnight of Jul 3 (Guild) against orders issued Jul 4 and the march at dark Jul 4 (Lee); not necessarily incompatible (a preliminary and a formal order); carried both")
    r.el('place', 'Lee’s army', "Guild: the army to withdraw from Gettysburg and fall back to Hagerstown", DOC, SUP, ['gu_mid'])
    r.el('unit', 'Lee; Dr. Lafayette Guild (medical director)', "Guild, medical director: the general commanding gave orders for our army to withdraw; Lee is the general commanding", DOC, SUP, ['gu_mid'])
    r.el('action', 'At midnight the army is ordered to withdraw (per Guild);', "Guild: at midnight, July 3, the general commanding gave orders for our army to withdraw from Gettysburg and fall back to Hagerstown", DOC, SUP, ['gu_mid'])
    r.el('action', 'Lee prepares to retreat after a council of war.', "Longstreet: after night I received orders to make all the needful arrangements for our retreat, the work begun before daylight on the 4th; a council of war of the night of Jul 3 is in no report read (Butterfield's testimony of 1864 says no council of the Union army was held that night)", DOC, PART, ['lo_361'], search=[s_c], note="the preparation is documented; the council is not")
    r.el('plan note', 'Order hour from Guild; the council hour is not found.', "The order hour is from Guild; the hour of the council is not found", DOC, PART, ['gu_mid'], search=[s_c])
    return r


def T3_145():
    r = R('T3-145', tags='ENV-ASTRO')
    r.el('time', 'Jul 4 00:00-04:00 NIGHT', 'From 00:00 to 04:00 on Jul 4', PROC, 'computed', (), note=EPH)
    r.el('place', 'Whole field (moon 27-39 deg, az 132-200)', 'The moon altitude is 27 to 39 degrees and the azimuth 132 to 200 degrees from 00:00 to 04:00', PROC, 'computed', (), note=EPH)
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Moon 88%-77% lit, sets 08:42;', "Illumination of the moon: 88 to 77 percent (printed) against 88 at 00:00 and 84.3 at the end (computed); the moon sets at 08:42", PROC, CONF, (), scenario=['A', 'B'], note="the row's end value 77 percent disagrees with the computed 84.3 percent (the plan's known printed-value discrepancy); both carried, none chosen")
    r.el('action', 'nights Jul 3-4 brightest after midnight under thinner cloud.', 'The night of Jul 3 to 4 is brightest after midnight under thinner cloud', PROC, 'procedural', (), note="a design statement of the plan; actual cloud is unknown")
    r.notclaimed('Computed; actual cloud unknown.', "the plan's own statement of how the values were obtained and what is unknown")
    return r


def T3_146():
    r = R('T3-146', tags='W-RET')
    r.dup()
    r.cite_re('le_imb', 2, r"the trains, with such of the wounded as could bear removal, were ordered to Williamsport on July 4, part moving through Cashtown and Greencastle, escorted by General Imboden", expect='R426')
    imb(r, 'i_11', ["About 11 o'clock a horseman came to summon me to General Lee"], 419)
    imb(r, 'i_1', ["he did not make his appearance until about 1 o'clock, when he came riding alone"], 419)
    imb(r, 'i_sent', ['I have sent for you, because your men and horses are fresh and in good condition, to guard and conduct our train back to Virginia'], 422)
    r.el('time', 'Jul 4 01:00 NIGHT ... Jul 4 01:00 NIGHT', "Imboden (1887): about 11 o'clock a horseman came to summon me to General Lee; Lee did not appear until about 1 o'clock; the conversation followed", INF, SUP, ['d_i_11', 'd_i_1'], note="a memoir (one witness): the summons came about 23:00 and the talk began about 01:00")
    r.el('place', 'Lee’s HQ ... Lee’s HQ', "Imboden: about two miles toward Gettysburg, a few small tents pointed out as General Lee's headquarters for the night", INF, PART, ['d_i_11'], note="the place is described, not named")
    r.el('unit', 'Lee, Imboden ... Lee, Imboden', "Lee: the trains were ordered to Williamsport on July 4 escorted by General Imboden; Imboden: General Lee told him he had sent for him to conduct the train back to Virginia", DOC, SUP, ['le_imb', 'd_i_sent'])
    r.el('action', 'Lee summons Imboden to manage the wagon train of wounded.', "Imboden (1887): I have sent for you, because your men and horses are fresh and in good condition, to guard and conduct our train back to Virginia; Lee: the trains with such of the wounded as could bear removal were ordered to Williamsport on July 4, escorted by Imboden", INF, SUP, ['d_i_sent', 'le_imb'])
    r.el('plan note', 'Imboden’s own narrative (rain, Lee’s night conversation) not retrieved.', "Imboden's own narrative in Battles and Leaders is held and read here: the summons at about 11, Lee at about 1, the conversation, and the rain that began shortly after noon of Jul 4", INF, SUP, ['d_i_11', 'd_i_1', 'd_i_sent'], note="the plan's statement that it was not retrieved is out of date; the memoir is one witness")
    r.el('plan note', 'Gap: Imboden in Battles and Leaders.', "The gap of Imboden's article in Battles and Leaders is closed by the held text (see above)", INF, SUP, ['d_i_sent'])
    return r


def T3_147():
    r = R('T3-147', tags='GUILD; CWN-CL; LETT')
    r.reuse('gu_2r')
    r.cite_re('gu_req', 2, r"Every available means of transportation was called into requisition", expect='R427')
    imb(r, 'i_gu', ['His medical director'], 421)
    s_s = r.look("Confederate surgeons ordered by Lee's medical director to stay with the wounded left at Gettysburg", r"(Guild|medical\s+director).{0,400}(remain|stay|left).{0,200}(surgeons?).{0,200}(wounded)|(surgeons?).{0,200}(left|remain).{0,200}(with\s+the\s+wounded)", read=RD.get('147s'))
    r.el('time', 'Jul 4 early NIGHT', "Guild: the ambulance trains took up their line of march by two routes on the evening of the 4th", DOC, CONF, ['gu_2r'], scenario=['A', 'B'], note="evening of Jul 4 (Guild) against the row's early Jul 4; carried both")
    r.el('place', 'Confederate hospital routes', "Guild: the trains took up their line of march by two routes; those who could be removed were concentrated at Williamsport", DOC, SUP, ['gu_2r'])
    r.el('unit', 'Dr. Lafayette Guild', "Guild: Medical Director, Army of Northern Virginia", DOC, SUP, ['gu_req'])
    r.el('action', 'Wounded are loaded for the trains;', "Guild: every available means of transportation was called into requisition", DOC, SUP, ['gu_req', 'gu_2r'])
    r.el('action', 'some Confederate surgeons are ordered by Lee’s medical director to stay with the wounded left at Gettysburg.', "Some Confederate surgeons are ordered by Lee's medical director to stay with the wounded left at Gettysburg", DOC, X, (), search=[s_s], note="not in the passages of Guild read; Guild's own report names the surgeons left behind in his addenda, not read for this row")
    r.el('plan note', 'Confederate surgeon numbers: gap.', "The number of Confederate surgeons left with the wounded", DOC, X, (), search=[s_s], note="the plan's own statement of the gap")
    return r


def T3_148():
    r = R('T3-148', tags='LETT')
    r.cite_re('le_fast', 1, r"I know of no battle-field from which wo.{1,4}ded men have been so speedily and so carefully removed", expect='R016')
    r.cite_re('le_6h', 1, r"it enabled me to remove the.{0,4}wounded from the field, shelter, feed them, and dress their wounds within six hours after the battle ended", expect='R016')
    r.cite_re('le_j1', 1, r"The wounded of July 1 fell into the hands of the enemy, and came under our control on the 4th of that month", expect='R016')
    s_w = r.look("the army-wide statement that by early morning of Jul 4 no wounded remained on the field within Union lines", r"(no\s+wounded|all\s+the\s+wounded).{0,200}(remain|left).{0,200}(field).{0,200}(July\s+4|4th|morning)", read=RD.get('148w'))
    r.el('time', 'Jul 4 dawn NIGHT/TWILIGHT', "Letterman: the wounded of July 1 came under our control on the 4th; the Twelfth Corps medical director removed its wounded within six hours after the battle ended", DOC, PART, ['le_j1', 'le_6h'], note="no hour of dawn")
    r.el('place', 'Union lines', "Letterman: the wounded removed from the field and sheltered in the hospitals of the corps", DOC, PART, ['le_fast'])
    r.el('unit', 'Letterman’s Ambulance Corps', "Letterman, medical director of the Army of the Potomac, on the Ambulance Corps", DOC, SUP, ['le_fast'])
    r.el('action', 'By early morning no wounded remain on the field within Union lines;', "Letterman: I know of no battle-field from which wo.{1,4}ded men have been so speedily and so carefully removed; the Twelfth Corps medical director: within six hours after the battle ended", DOC, PART, ['le_fast', 'le_6h'], search=[s_w], note="only a Twelfth Corps statement and a general sentence; no army-wide statement for dawn of Jul 4")
    r.el('action', 'wounded behind Confederate lines are collected Jul 4-5.', "Letterman: the wounded of July 1 fell into the hands of the enemy and came under our control on the 4th of that month", DOC, PART, ['le_j1'], note="Jul 4 is stated; Jul 5 is not")
    r.notclaimed('-', "the plan's empty note cell")
    return r


ROWS = [T3_140, T3_141, T3_142, T3_143, T3_144, T3_145, T3_146, T3_147, T3_148]
