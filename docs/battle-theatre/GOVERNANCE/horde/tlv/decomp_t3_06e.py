"""T3 series, second lane, batch 6 part e (T3-164 to T3-171): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '164p': "no hit in the held library",
    '166n': "2 hits, both read: a general sentence on Lee deciding on the night of the 4th to withdraw because his ammunition was exhausted, and a New Hampshire battery's wheel and axle replaced during the night of the 4th from the field; neither describes fires in the rain, burial details or resupply of the Union army",
    '167n': "no hit in the held library",
    '167c': "2 distinct hits, both read: a Conewago parish history of 1885 (St. Francis Xavier's was used as a hospital during the battle, first occupied before noon of Jul 1, 1863 and used for several weeks; cited below) and a hospital note; no pews removed and boards laid across the rest",
    '168g': "no hit in the held text",
    '169w': "6 hits in 6 files, all read: Duncan's history of the medical department (Kilpatrick reported capturing 37 wagons and 15 ambulances loaded with wounded and several hundred on foot, more than a thousand in all; cited below), a Mississippi action of 1864 with 250 wagons and ambulances (Oates, Brice's Cross Roads), a Minnesota regimental history with 250 wagons and ambulances of another action, and a train of thirty-seven wagons of medical supplies in the Medical and Surgical History; only Duncan concerns Monterey Pass and he is secondary",
    '170a': "no hit in the held text of vol. 27 for civilians with axes; the Greencastle passages of the reports (Couch, p. 214) are the attack of Captain Jones's cavalry",
}
BL3 = 'tmp/library/misc/battlesleadersof03cent_djvu.txt'
BL3W = 'Battles and Leaders of the Civil War, vol. 3 (New York 1888): J. D. Imboden, The Confederate Retreat from Gettysburg'
BL3B = 'running heads of the scan ("THE CONFEDERATE RETREAT FROM GETTYSBURG" with the page number); the page was not read on the page image'


def imb(r, key, pieces, page):
    return r.cite_file(key, BL3, pieces, 'BL3-IMBODEN-1888', BL3W, str(page), BL3B, author='J. D. Imboden', evidence_class=MEM)


def T3_164():
    r = R('T3-164', tags='STRAT-MET; STATECOLLEGE')
    r.cite_re('le_rain', 2, r"A heavy rain continued throughout the night, and so much impeded its progress", expect='R426')
    r.cite_re('le_unf', 2, r"the rains that have interfered so much with our general movements have so swollen the Potomac as to render it unfordable", expect='R426')
    imb(r, 'i_10ft', ['the tremendous rains had raised the river more than ten feet above the fording stage'], 425)
    s_p = r.look_lib("Plum Run flooded and the Potomac rising above 15 feet on Jul 4", r"(Plum\s+Run).{0,300}(flood|overflow|overran)|(Potomac).{0,200}(15|fifteen)\s+feet", read=RD.get('164p'))
    r.el('time', 'Jul 4 21:00 NIGHT', "Lee: a heavy rain continued throughout the night (of Jul 4); no hour of 21:00 in the passage", DOC, PART, ['le_rain'])
    r.el('place', 'Whole region', "Lee: the rains had so swollen the Potomac as to render it unfordable; Imboden: at Williamsport", DOC, PART, ['le_unf', 'd_i_10ft'])
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Very heavy rain (Strategypage);', "Lee: a heavy rain continued throughout the night and so much impeded the army's progress; very heavy from 21:00 (Strategypage) is not stated", DOC, PART, ['le_rain'], note="the qualitative part is documented; the 21:00 start is a weather page's")
    r.el('action', 'Potomac rises above 15 ft;', "Lee: the rains had so swollen the Potomac as to render it unfordable; Imboden (1887, one witness): the tremendous rains had raised the river more than ten feet above the fording stage at Williamsport", INF, CONF, ['le_unf', 'd_i_10ft'], scenario=['row', 'Imboden'], search=[s_p], note="more than ten feet above the fording stage (Imboden) against above 15 ft in the row; the stages are not the same measure")
    r.gap('action', 'Plum Run flooded.', 'Plum Run is flooded', search=[s_p], tier=INF, note="a weather page's summary of Jacobs; no held text of 1863 states it")
    return r


def T3_165():
    r = R('T3-165', tags='ENV-ASTRO; STRAT-MET')
    r.cite_re('le_rain', 2, r"A heavy rain continued throughout the night, and so much impeded its progress", expect='R426')
    r.el('time', 'Jul 4 21:50 moonrise', 'Moonrise at 21:50 local mean time on Jul 4 1863', PROC, 'computed', (), note=EPH)
    r.notclaimed('NIGHT', "the plan's night marker")
    r.el('place', 'Whole region (alt 1 deg az 97 at 22:00)', 'At 22:00 the moon altitude is 1 degree and the azimuth 97 degrees', PROC, 'computed', (), note=EPH)
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Moon 80%-68% lit;', "Illumination of the moon: 80 to 68 percent (printed) against 79.3 at 22:00 and about 75 at the next moonset (recomputed)", PROC, CONF, (), scenario=['A', 'B'], note="the row's end value 68 percent is not reproduced; both values carried, none chosen")
    r.el('action', 'clouds and rain largely hide it;', "Lee: a heavy rain continued throughout the night; that clouds and rain largely hide the moon is the plan's inference", INF, PART, ['le_rain'], note="the rain is documented; the hiding of the moon is not stated")
    r.gap('action', 'Strategypage says little moonlight during the retreat of Jul 5.', 'Strategypage says there was little moonlight during the retreat of Jul 5', tier=INF, note="a web page, a lead; no held text of 1863 describes the moonlight of the retreat")
    r.notclaimed('Computed.', "the plan's own statement of how the values were obtained")
    return r


def T3_166():
    r = R('T3-166', tags='ENV-NIGHT')
    s_n = r.look("night activity of the Union army on Jul 4 (fires in rain, burial details, ammunition resupply)", r"(night\s+of\s+the\s+4th).{0,300}(fires?|burying|buried|ammunition|supplied|rations)", read=RD.get('166n'))
    r.gap('time', 'Jul 4 night NIGHT', 'Jul 4 at night', search=[s_n], tier='plausible-procedural')
    r.gap('place', 'Union camps, Gettysburg', 'The Union camps at Gettysburg', search=[s_n], tier='plausible-procedural')
    r.gap('unit', 'Union Army of the Potomac', 'The Union Army of the Potomac', search=[s_n], tier='plausible-procedural')
    r.el('action', 'Night activity of the Union army on Jul 4 (fires in rain, burial details, ammunition resupply): not documented.', "Night activity of the Union army on Jul 4 (fires in rain, burial details, ammunition resupply) is not documented", PROC, 'procedural', (), search=[s_n], note="the plan's own statement; the search found no report that describes it")
    r.el('action', 'Plausible-procedural fill.', 'Plausible-procedural fill', PROC, 'procedural', (), note="a design hypothesis of the plan, marked in the product")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_167():
    r = R('T3-167', tags='ALETEIA; HN-AFTER')
    r.cite_file('so_sc', 'tmp/library/medical/SOUDER-LEAVES-1864/leavesfrombattle00soud_djvu.txt', ['six Sisters of Charity with a priest, just opposite to us, going to nurse the sick'], 'SOUDER-LEAVES-1864', "Mrs. Edmund A. Souder, Leaves from the Battle-field of Gettysburg: a series of letters from a field hospital (Philadelphia 1864), the letter dated July 15, 1863", '15', 'the page number 15 printed in the text before the passage', author='Souder', evidence_class='Tier 3: letter of Jul 15 1863 printed in 1864 (one witness, carried at inferred)')
    r.cite_file('cn_hosp', 'tmp/library/town/CONEWAGO-REILY-1885/ConewagoACollection_djvu.txt', ['In common with the other churches of the town', 'was first occupied as such before noon of July 1, 1863'], 'CONEWAGO-REILY-1885', "F. X. Reily, Collections of the parishes of Conewago (a parish history of 1885), the account of St. Francis Xavier's, Gettysburg", '(page not determined)', 'the printed page was not determined in the held text', author='Reily', evidence_class='Tier 4 / secondary: parish history of 1885')
    s_n = r.look_lib("the 14 Sisters of Charity from Emmitsburg, the Philadelphia Ladies' Aid nurse Ellen Harris, Eliza Farnham, Emily Souder at Gettysburg", r"(fourteen|14)\s+Sisters\s+of\s+Charity|Ellen\s+Harris|Eliza\s+(W\.\s+)?Farnham", read=RD.get('167n'))
    s_c = r.look_lib("St. Francis Xavier church filled with wounded, pews removed and boards laid across the rest", r"(pews?).{0,200}(removed|taken\s+out|torn\s+out).{0,300}(wounded|boards?)|St\.?\s+Francis\s+Xavier.{0,300}(wounded|hospital)", read=RD.get('167c'))
    r.gap('time', 'Jul 4 evening NIGHT', 'Jul 4 evening', search=[s_n, s_c], tier=INF)
    r.el('place', 'St. Francis Xavier Catholic church; town churches', "The Conewago parish history of 1885: in common with the other churches of the town St. Francis Xavier's was used as a hospital during the battle", INF, PART, ['d_cn_hosp'], search=[s_c], note="a parish history of 1885 (secondary); the church is named, the hospital use began before noon of Jul 1")
    r.el('unit', '14 Sisters of Charity from Emmitsburg; Phila. Ladies’ Aid nurse Ellen Harris, Eliza Farnham, Emily Souder', "Souder (letter of Jul 15, 1863): six Sisters of Charity with a priest on the train, going to nurse the sick; the fourteen from Emmitsburg, Ellen Harris and Eliza Farnham are in no held text; Souder's own arrival is Jul 14", INF, PART, ['d_so_sc'], search=[s_n], note="a letter of a nurse, one witness; the Sisters named by Souder are six on the train of Jul 14")
    r.el('action', 'Churches are filled with wounded; pews removed and boards laid across the rest; nurses arrive after the fighting.', "The Conewago parish history: St. Francis Xavier's was first occupied as a hospital before noon of Jul 1, 1863 and used for several weeks; Souder: six Sisters of Charity with a priest on the train of Jul 14 going to nurse the sick; the pews removed and the boards are in no held text", INF, PART, ['d_cn_hosp', 'd_so_sc'], search=[s_c], note="the churches were hospitals from Jul 1 (not filled on Jul 4 evening); nurses are found arriving on Jul 14 to 15")
    r.gap('plan note', 'Exact arrival days of the nurses: gap.', 'The exact arrival days of the nurses', search=[s_n], tier=INF, note="the plan's own statement; Souder's letter dates one arrival to Jul 14")
    return r


def T3_168():
    r = R('T3-168', tags='W-MP')
    r.cite_re('cp_chg', 1, r"he \(Major Capehart\) was ordered to charge upon the wagon train, and, if possible, take it", expect='R367')
    r.cite_re('cp_ink', 1, r"The night was one of inky darkness; nothing was discernible a half dozen paces ahead", expect='R367')
    r.cite_re('cp_hand', 1, r"Onward they dashed, and a hand-to-hand conflict ensued", expect='R367')
    r.cite_re('cp_300', 1, r"the whole train was taken.{1,4} 300 wagons, 15 ambulances, together with all the horses and mules attached\. The number of prisoners taken was 1,300, including 200 commissioned officers", expect='R367')
    s_g = r.look("Capehart's charge seizing guns, with sabers and revolvers, at about 03:00 on Jul 5", r"Capehart.{0,400}(sabers?|revolvers?).{0,300}(guns?|artillery)|(03:00|3\s+a\.\s*m\.).{0,200}Capehart", read=RD.get('168g'))
    r.gap('time', 'Jul 5 ~03:00 NIGHT', 'Jul 5 about 03:00', search=[s_g], tier=INF, note="Capehart gives no hour; Kilpatrick has the whole command through by daylight of Jul 5; the 03:00 is the plan's")
    r.el('place', 'Monterey Pass', "Capehart: from Emmitsburg up through a mountain gap to Monterey Springs, where a body of the enemy was found guarding a wagon train; the road lay down a mountain side", DOC, SUP, ['cp_chg', 'cp_hand'])
    r.el('unit', 'Capehart’s 1st W.Va', "Capehart: Major Capehart was ordered to charge upon the wagon train with his regiment; the only assistance was 40 men of the First Ohio cavalry under Captain Jones", DOC, SUP, ['cp_chg'])
    r.el('action', 'Charge with sabers and revolvers seizes guns.', "Capehart: the regiment dashed down upon the train in inky darkness, a hand-to-hand conflict ensued, the whole train was taken, 300 wagons and 15 ambulances, 1,300 prisoners; sabers, revolvers and guns are not named", DOC, PART, ['cp_ink', 'cp_hand', 'cp_300'], search=[s_g], note="the report describes a charge on the wagon train, not the seizing of guns")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_169():
    r = R('T3-169', tags='W-MP')
    r.cite_re('cp_300', 1, r"the whole train was taken.{1,4} 300 wagons, 15 ambulances, together with all the horses and mules attached\. The number of prisoners taken was 1,300, including 200 commissioned officers", expect='R367')
    r.cite_re('ki_1360', 1, r"Ewell.s large train was entirely destroyed, save eight forges, thirty wagons, and a few ambulances", expect='R359')
    r.cite_re('ki_1360b', 1, r"the command reached Smithsburg with 1,360 prisoners", expect='R359')
    r.cite_re('st_40', 2, r"further informed t.{1,3}at not more than 40 wagons accompanied t.{1,3}em", expect='R565')
    r.cite_file('dn_37', 'tmp/library/conflicts/C-044/duncan_cu31924030749588_djvu.txt', ["Kilpatrick reported capturing 37 wagons and 15 ambulances loaded with wounded, and several hundred on foot, more than a thousand in all"], 'DUNCAN-1914', 'L. C. Duncan, The Medical Department of the United States Army in the Civil War (Medical Corps, U. S. Army)', '(page not determined)', 'the printed page was not determined in the held text', author='Duncan', evidence_class='Tier 4 / secondary: modern history')
    s_w = r.look_lib("about 250 wagons and ambulances lost plus 37 of Rodes's wagons, prisoners mostly wounded, and the estimates of 40, 150, 300, 400 to 500 and about 250", r"(37|thirty-seven)\s+(of\s+Rodes.{0,10}\s+)?wagons|Rodes.{0,100}(37|thirty-seven)\s+wagons|(250)\s+wagons\s+and\s+ambulances", read=RD.get('169w'))
    r.el('time', 'Jul 4-5 night NIGHT', "Capehart: the charge on the train in the night; Kilpatrick: at 9 a. m. on the 5th the command reached Smithsburg with 1,360 prisoners", DOC, PART, ['cp_300', 'ki_1360'])
    r.el('place', 'Monterey Pass', "Capehart: the road was interspersed with wagons and ambulances for a distance of 8 miles", DOC, PART, ['cp_300'])
    r.el('unit', 'Kilpatrick’s column; Confederate train', "Kilpatrick: Ewell's large train was entirely destroyed, save eight forges, thirty wagons and a few ambulances", DOC, SUP, ['ki_1360', 'ki_1360b'])
    r.el('action', 'About 250 wagons and ambulances lost plus 37 of Rodes’s wagons;', "Capehart: 300 wagons and 15 ambulances; Kilpatrick: the train destroyed save eight forges, thirty wagons and a few ambulances, no count; Stuart: a citizen said not more than 40 wagons accompanied the party; Duncan (a modern history): Kilpatrick reported capturing 37 wagons and 15 ambulances loaded with wounded; the row's about 250 and 37 of Rodes's wagons are in no report", DOC, CONF, ['cp_300', 'ki_1360', 'st_40', 'd_dn_37'], scenario=['A', 'B', 'C', 'D'], search=[s_w], note="the reports differ among themselves (300 and 15, no count, not more than 40); the row's 250 and the 37 have no source read; no default")
    r.el('action', 'prisoners over 1,300 (mostly wounded).', "Capehart: the number of prisoners taken was 1,300, including 200 commissioned officers; Kilpatrick: 1,360 prisoners; Duncan (secondary): wagons loaded with wounded and several hundred on foot, more than a thousand in all", DOC, PART, ['cp_300', 'ki_1360b', 'd_dn_37'], note="1,300 and 1,360 agree with 'over 1,300'; 'mostly wounded' rests on Duncan, a modern history")
    r.el('plan note', 'Wagon estimates 40, 150, 300, 400-500, ~250.', "The estimates of the wagons: 40 (Stuart's citizen, Lee's hearsay), 150 (Huey), 300 (Capehart), 400 to 500 (Kilpatrick's claim as Stuart heard it) and about 250 (the row)", DOC, CONF, ['cp_300', 'st_40'], scenario=['A', 'B', 'C', 'D'], note="Stuart's page has the claim of 400 or 500 wagons as Kilpatrick's; Huey's 150 is in the record's list and was not found in a held report here")
    return r


def T3_170():
    r = R('T3-170', tags='W-RET')
    imb(r, 'i_ax', ['the citizens to the number of thirty or forty attacked the train with axes, cutting the spokes out of ten or a dozen wheels and dropping the wagons in the streets'], 425)
    imb(r, 'i_dawn', ['where daybreak on the morning of the 5th of July found the head of our column'], 425)
    r.cite_re('co_jones', 2, r"On July 5, Captain Jones, First New York Cavalry, attacked Lee.s wagon train near Greencastle", expect='R406')
    s_a = r.look("civilians attacking the wagon train with axes at Greencastle in the Official Records", r"(axes?|axe).{0,200}(wagon|train)|Greencastle.{0,300}(citizens|civilians|inhabitants).{0,200}(wheels?|wagons?)", read=RD.get('170a'))
    r.el('time', 'Jul 5 dawn NIGHT/TWILIGHT', "Imboden (1887): daybreak on the morning of the 5th of July found the head of our column at Greencastle", INF, SUP, ['d_i_dawn'], note="a memoir (one witness)")
    r.el('place', 'Greencastle', "Imboden: the head of our column at Greencastle; Couch: Captain Jones, First New York Cavalry, attacked Lee's wagon train near Greencastle on July 5", DOC, SUP, ['d_i_dawn', 'co_jones'])
    r.el('unit', 'Civilians', "Imboden: the citizens to the number of thirty or forty", INF, SUP, ['d_i_ax'], note="a memoir (one witness); no report of vol. 27 names civilians in the attack")
    r.el('action', 'Attack the wagon train wheels with axes.', "Imboden: after the advance had passed perhaps a mile beyond the town, the citizens to the number of thirty or forty attacked the train with axes, cutting the spokes out of ten or a dozen wheels and dropping the wagons in the streets", INF, SUP, ['d_i_ax'], search=[s_a], note="the plan's row is supported by one witness of 1887; the reports of vol. 27 name only Captain Jones's cavalry attack near Greencastle")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_171():
    r = R('T3-171', tags='W-RET; STRAT-MET')
    r.reuse('me_rain')
    r.cite_re('me_sed', 1, r"Yesterday I sent General Sedgwick with the Sixth Corps in pursuit of the enemy toward Fairfield", expect='R006')
    r.cite_re('le_rain', 2, r"A heavy rain continued throughout the night, and so much impeded its progress that Ewell.s corps, which brought up the rear, did not leave Gettysburg until late in the forenoon of the following day", expect='R426')
    r.cite_re('ba_5', 1, r"July 5\. .{1,3} At daylight discovered that the enemy had retreated", expect='R046')
    r.el('time', 'Jul 5 morning', "Meade's dispatch headed Jul 5, 8.30 a. m.: the enemy retired under cover of the night and heavy rain; Batchelder: at daylight on Jul 5 discovered that the enemy had retreated", DOC, SUP, ['me_rain', 'ba_5'])
    r.el('place', 'Gettysburg', "Meade's headquarters at Gettysburg; the enemy retired in the direction of Fairfield and Cashtown", DOC, SUP, ['me_rain'])
    r.el('unit', 'Meade', "Meade: the enemy retired; all my available cavalry are in pursuit; yesterday I sent General Sedgwick with the Sixth Corps in pursuit", DOC, SUP, ['me_rain', 'me_sed'])
    r.el('action', 'Learns Lee has left.', "Meade (Jul 5, 8.30 a. m.): the enemy retired, under cover of the night and heavy rain, in the direction of Fairfield and Cashtown; Batchelder: at daylight discovered that the enemy had retreated", DOC, SUP, ['me_rain', 'ba_5'])
    r.el('action', 'Morning rain aids Lee’s retreat.', "Meade: the enemy retired under cover of the night and heavy rain; Lee: a heavy rain continued throughout the night and so much impeded the army's progress that Ewell's corps did not leave Gettysburg until late in the forenoon of the following day", DOC, CONF, ['me_rain', 'le_rain'], scenario=['row', 'Lee'], note="Meade has the rain covering the retreat; Lee has it impeding the retreat; the row has the morning rain aiding it; both readings carried, none chosen")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_118():
    r = R('T3-118', tags='NPS- H5')
    r.reuse('hall_20', 'hall_f', 'we_rd2')
    r.el('time', 'Jul 3 after the peak', "Hall: the crowd of the enemy's column that had passed the fence threw down their arms and were taken, while the remainder broke and fled in great disorder (after the peak of the assault); no hour", DOC, PART, ['hall_f'], note="the old record of the row verified the flags and the flight; the time of the row ('after the peak') has no hour in the report")
    r.el('place', 'Fields between the ridges', "Hall: the fence and his line; Webb: the enemy formed in the hollow in our immediate front; the phrase fields between the ridges is the plan's", DOC, PART, ['hall_f', 'we_rd2'], note="the old record did not test the place of the row")
    r.el('unit', 'Surviving columns', "Hall: that part of the enemy's column that had passed the fence was taken and the remainder broke and fled", DOC, SUP, ['hall_f'])
    r.el('action', 'Fall back;', "Hall: the remainder broke and fled in great disorder", DOC, SUP, ['hall_f'])
    r.el('action', 'about 20 flags lie in a space about 100 yd square at the Union line.', "Hall: Twenty battle-flags were captured in a space of 100 yards square", DOC, SUP, ['hall_20'])
    r.notclaimed('-', "the plan's empty note cell")
    return r


ROWS = [T3_118, T3_164, T3_165, T3_166, T3_167, T3_168, T3_169, T3_170, T3_171]
