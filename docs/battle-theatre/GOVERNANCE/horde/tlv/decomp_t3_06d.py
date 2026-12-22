"""T3 series, second lane, batch 6 part d (T3-158 to T3-162): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '158l': "3 hits in 3 files, all read: a note in the Annals of the War on those forty miles of a wagon train (a writer on the Confederate train's risk), a newspaper line on a marching column of some forty miles, and a military annals book on trains said to be forty miles long passing through Lancaster (the invasion of June); none dates the assembly to the afternoon of Jul 5 or gives Imboden leaving at 20:00",
    '159c': "no hit in the held library",
    '160e': "no hit in the held text",
    '161o': "no hit in the held text of vol. 27",
    '162h': "4 hits, all read: a dispatch about Ewell's corps crossing the mountains from Carlisle, a captured aide of Rodes, a June passage on General Hill's command north of the Rappahannock and an index of reports of the action at Manassas Gap; none gives the order of march of Jul 4 or Lee riding with Hill",
}
BL3 = 'tmp/library/misc/battlesleadersof03cent_djvu.txt'
BL3W = 'Battles and Leaders of the Civil War, vol. 3 (New York 1888): J. D. Imboden, The Confederate Retreat from Gettysburg'
BL3B = 'running heads of the scan ("THE CONFEDERATE RETREAT FROM GETTYSBURG" with the page number); the page was not read on the page image'
JCCW = 'tmp/library/conflicts/C-012/jccw-1865_djvu.txt'
JCCWW = "Report of the Joint Committee on the Conduct of the War, 38th Congress, 2d session (Washington 1865), testimony of Major General Daniel Butterfield, Washington, March 25, 1864"
JCCWC = 'Tier 3: sworn testimony of 1864 reading minutes kept at the time (one witness, carried at inferred)'


def imb(r, key, pieces, page):
    return r.cite_file(key, BL3, pieces, 'BL3-IMBODEN-1888', BL3W, str(page), BL3B, author='J. D. Imboden', evidence_class=MEM)


def T3_158():
    r = R('T3-158', tags='W-BG; W-RET')
    r.reuse('lee_imb', 'gu_2r')
    imb(r, 'b4pm', ['About 4 P. M. the head of the column was put in motion near Cashtown, and began the ascent of the mountain in the direction of Chambersburg. I remained at Cashtown'], 423)
    imb(r, 'bdark', ['After dark I set out from Cashtown to gain the head of the column during the night'], 424)
    imb(r, 'b17', ['that the entire column was seventeen miles long when drawn out on the road and put in motion'], 423)
    s_l = r.look_lib("a wagon train of 15 to 20 miles or about 40 miles, and the assembly lasting until the late afternoon of Jul 5 with Imboden leaving about 20:00", r"(train|column|wagons).{0,100}(forty|40)\s+miles|(fifteen|15)\s+(to|or)\s+(twenty|20)\s+miles.{0,100}(train|wagons)|late\s+(in\s+the\s+)?afternoon\s+of\s+(the\s+)?(5th|July\s+5).{0,200}(train|Imboden)", read=RD.get('158l'))
    r.el('time', 'Jul 4 late afternoon', "Imboden (1887): about 4 p. m. the head of the column was put in motion near Cashtown; Lee: the trains were ordered to Williamsport on July 4; Guild: the ambulance trains took up their line of march on the evening of the 4th", INF, CONF, ['d_b4pm', 'lee_imb', 'gu_2r'], scenario=['A', 'B'], note="the head of the column about 16:00 (Imboden), the trains leaving the evening of Jul 4 (Lee, Guild) against the row's assembly to the afternoon of Jul 5; Imboden himself leaves after dark; carried, none chosen")
    r.el('place', 'Cashtown, Chambersburg Pike', "Imboden: the head of the column began the ascent of the mountain near Cashtown in the direction of Chambersburg; Lee: part moving through Cashtown and Greencastle, escorted by General Imboden", INF, SUP, ['d_b4pm', 'lee_imb'])
    r.el('unit', 'Imboden; wagon train of wounded (15-20 mi long; 17 in another account; Monterey Pass summary ~40)', "Imboden: the entire column was seventeen miles long when drawn out on the road; the other lengths (15 to 20 miles, about 40) are in no held text", INF, CONF, ['d_b17'], scenario=['A', 'B'], search=[s_l], note="17 miles is Imboden's; the plan's other values are carried; no default")
    r.el('action', 'The non-combat part of the army is sent south.', "Lee: the trains, with such of the wounded as could bear removal, were ordered to Williamsport on July 4, part moving through Cashtown and Greencastle escorted by Imboden and the remainder by the Fairfield road", DOC, SUP, ['lee_imb'])
    r.el('action', 'Assembly takes until the late afternoon of Jul 5 on one account; Imboden personally leaves about 20:00 per another.', "Imboden: the head of the column was put in motion about 4 p. m. on Jul 4 and he himself set out after dark; the row's late afternoon of Jul 5 and 20:00 are in no held text", INF, CONF, ['d_b4pm', 'd_bdark'], scenario=['A', 'B'], search=[s_l], note="the plan's own text, carried as the record's second scenario; the C-033 note puts the head of the column at about 16:00 Jul 4 and Imboden after dark Jul 4")
    r.el('plan note', 'Imboden departure garbled: orders for evening Jul 4; start late Jul 4 or afternoon/evening Jul 5.', "The departure: orders for the evening of Jul 4 (Lee, Guild); the head of the column at about 4 p. m. and Imboden after dark of Jul 4 (Imboden); the late Jul 4 or afternoon and evening of Jul 5 is the plan's", INF, CONF, ['lee_imb', 'gu_2r', 'd_b4pm', 'd_bdark'], scenario=['A', 'B'], note="carried, none chosen")
    r.el('plan note', 'Animation: wounded train begins Jul 4 evening and has the road by Jul 5.', "Animation: the wounded train begins on the evening of Jul 4 and has the road by Jul 5", PROC, 'procedural', (), note="a design choice of the plan; the owner's decision on defaults is pending")
    return r


def T3_159():
    r = R('T3-159', tags='W-CL; HN-AFTER; LETT; ABT-CC')
    r.cite_re('le_brin', 1, r"supply of Dr\. Brinton reached the field on the evening of July 4", expect='R016')
    r.cite_re('le_30k', 1, r"By the exertions of Colonel .{1,3}Henry F\.. Clarke, chief commissary, 30,000 rations were brought up on July 4 and distributed to the hospitals", expect='R016')
    r.reuse('le_tents')
    r.ussc('us_w', ['On Saturday, July 4, two wagons reported to me from Washington', 'The first wagon safely reached Gettysburg, the second was seized by a party of the enemy\'s cavalry, in or near Emmittsburg'], 12)
    r.cite_re('cu_cc', 1, r"I cannot close this brief report without acknowledging the immense aid afforded by the Sanitary and Christian Commissions", expect='R003')
    s_c = r.look_lib("the delegates of the Christian Commission arriving on Jul 4 and 5, eight delegates and five tents", r"Christian\s+Commission.{0,300}(delegates?).{0,200}(arriv|reach).{0,200}(July\s+[45]|4th|5th)|(eight|8)\s+delegates.{0,200}(five|5)\s+tents", read=RD.get('159c'))
    r.el('time', 'Jul 4 evening', "Letterman: the supply of Dr. Brinton reached the field on the evening of July 4; 30,000 rations were brought up on July 4", DOC, SUP, ['le_brin', 'le_30k'])
    r.el('place', 'Gettysburg', "Letterman: Dr. Brinton's supply reached the field; the Sanitary Commission report: the first wagon safely reached Gettysburg", DOC, SUP, ['le_brin', 'd_us_w'])
    r.el('unit', 'Surgeon Brinton; Col. Clarke; Sanitary Commission wagons', "Letterman: Dr. Brinton's supply; Colonel Henry F. Clarke, chief commissary; the Sanitary Commission report of 1863: two wagons reported on Saturday, July 4", DOC, SUP, ['le_brin', 'le_30k', 'd_us_w'])
    r.el('action', 'Brinton’s supplies reach the field; 30,000 rations are issued to hospitals;', "Letterman: the supply of Dr. Brinton reached the field on the evening of July 4; by the exertions of Colonel Clarke 30,000 rations were brought up on July 4 and distributed to the hospitals", DOC, SUP, ['le_brin', 'le_30k'])
    r.el('action', 'Sanitary Commission sends two wagons Jul 4 (one captured);', "The Sanitary Commission report of 1863: on Saturday, July 4, two wagons reported from Washington; the first reached Gettysburg safely, the second was seized by a party of the enemy's cavalry in or near Emmitsburg", DOC, SUP, ['d_us_w'], note="a report of 1863 by the Commission's own secretary (not an official report)")
    r.el('action', 'Christian Commission delegates arrive Jul 4-5 (eight delegates, five tents).', "Cuyler (Medical Inspector): the immense aid afforded by the Sanitary and Christian Commissions; the arrival of delegates on Jul 4 to 5, eight delegates and five tents are in no passage read", DOC, PART, ['cu_cc'], search=[s_c])
    r.el('action', 'Tents and extra equipment reach the field Jul 5.', "Letterman: the tents and other appliances, which are as necessary, were not available until July 5", DOC, SUP, ['le_tents'])
    r.el('plan note', 'Christian Commission arrival date: gap.', "The arrival date of the Christian Commission", DOC, X, (), search=[s_c], note="the plan's own statement of the gap")
    return r


def T3_160():
    r = R('T3-160', tags='W-MP')
    r.cite_re('ki_rain', 1, r"To add to this unpleasant position, it was raining in torrents", expect='R359')
    r.cite_re('ki_pen', 1, r"Pennington, always ready, always willing, quickly came into position, and returned the enemy.s fire\. General Custer.s brigade was ordered to move forward, clear the road, and attack the train\. The attack was successful", expect='R359')
    r.cite_re('ki_huey', 1, r"the rear, under Colonel Huey, was attacked by Stuart.s cavalry", expect='R359')
    r.cite_re('cp_ink', 1, r"The night was one of inky darkness; nothing was discernible a half dozen paces ahead", expect='R367')
    r.cite_re('jo_ev', 2, r"I was allowed the Sixth and Seventh Regiments and Chew.s battery; but the Seventh was afterward ordered back, and Colonel Ferebee.{1,4}regiment", expect='R580')
    r.cite_re('st_em', 2, r"\[G\. M\.\] Emack, Maryland cavalry, with his arm in a sling, came to us, and reported that he had been in the fight of the night b.{1,3}fore", expect='R565')
    s_e = r.look("Emack's detachment delaying Kilpatrick nearly five hours, friendly fire, barricades, and the 20 dismounted and 8 mounted charge", r"Emack.{0,400}(five\s+hours|5\s+hours|barricad|dismounted)|(friendly\s+fire).{0,200}(Monterey|Kilpatrick)", read=RD.get('160e'))
    r.el('time', 'Jul 4 evening (rain)', "Kilpatrick: it was raining in torrents (on the night of Jul 4 to 5); Capehart: the night was one of inky darkness; Stuart: Emack reported that he had been in the fight of the night before", DOC, PART, ['ki_rain', 'cp_ink', 'st_em'], note="the reports say night and rain; the hour of the beginning is not stated")
    r.el('place', 'Monterey Pass', "Capehart: from Emmitsburg up through a mountain gap to Monterey Springs; Kilpatrick: on his left a deep ravine, on his right a steep rugged mountain, a road too narrow to reverse even a gun", DOC, PART, ['cp_ink', 'ki_rain'])
    r.el('unit', 'Kilpatrick, Custer (Michigan Brigade), Capehart (1st W.Va), Alger (5th Mich), Huey; Emack’s 1st Md Cav detachment', "Kilpatrick: Custer's brigade ordered to clear the road and attack the train; the rear under Colonel Huey attacked by Stuart's cavalry; Capehart's regiment charged the train; Stuart: Captain Emack, Maryland cavalry; Alger is not named in these passages", DOC, PART, ['ki_pen', 'ki_huey', 'cp_ink', 'st_em'])
    r.el('action', 'Fight in heavy rain and darkness;', "Kilpatrick: it was raining in torrents; Capehart: the night was one of inky darkness; a hand-to-hand fight followed", DOC, SUP, ['ki_rain', 'cp_ink'])
    r.el('action', 'the Maryland detachment delays Kilpatrick nearly 5 hours; barricades, friendly fire;', "The Maryland detachment delays Kilpatrick nearly 5 hours; barricades; friendly fire", DOC, X, (), search=[s_e], note="Stuart says Emack had been in the fight of the night before; the delay and the friendly fire are in no report read")
    r.el('plan note', 'Evening vs night: sources say evening/night of Jul 4- 5.', "Evening against night of Jul 4 to 5: Kilpatrick and Capehart have the night", DOC, PART, ['ki_rain', 'cp_ink'], note="the hour is not stated; the plan's own conflict between evening and night")
    r.el('plan note', '(20 dismounted, 8 mounted charge);', "Emack's detachment: 20 dismounted and a charge of 8 mounted", DOC, X, (), search=[s_e])
    r.el('plan note', 'Jones, Robertson (4th NC, 6th and 7th Va, Chew’s, Courtney’s batteries)', "Jones: I was allowed the Sixth and Seventh Regiments and Chew's battery, the Seventh afterward ordered back, and Colonel Ferebee's regiment (4th North Carolina) allowed to take its place; Robertson's brigade and Courtney's battery are not in the passage", DOC, PART, ['jo_ev'])
    r.el('plan note', 'Pennington’s battery shells rear wagons.', "Kilpatrick: Pennington came into position and returned the enemy's fire; General Custer's brigade was ordered to clear the road and attack the train", DOC, PART, ['ki_pen'], note="Kilpatrick does not say Pennington shelled the rear wagons")
    return r


def T3_161():
    r = R('T3-161', tags='W-RET; W-GC')
    r.cite_file('bf_cou', JCCW, ['No council was held on the night of the 3d of July. On the night of the 4th of July a council was called. I have with me the minutes of that council as I kept them at the time'], 'JCCW-1865', JCCWW, '(page not determined)', 'the printed page was not determined in the held text', author='Butterfield', evidence_class=JCCWC)
    r.cite_file('bf_vote', JCCW, ['Those in favor : Birney, Sedgwick, Sykes, Hays, and Warren. Opposed : Newton, Pleasonton, and Slocum. Doubtful : Howard'], 'JCCW-1865', JCCWW, '(page not determined)', 'the printed page was not determined in the held text', author='Butterfield', evidence_class=JCCWC)
    r.cite_file('bf_war', JCCW, ['General Warren, as to the first question, whether we should remain there, answered, Yes, until we see what they are doing'], 'JCCW-1865', JCCWW, '(page not determined)', 'the printed page was not determined in the held text', author='Butterfield', evidence_class=JCCWC)
    r.cite_re('or_517', 3, r"The major-general commanding directs that you hold your corps in readiness to cover a reconnaissance by Brigadier-General Warren, such portions of it to be used as may be necessary, the object of the reconnaissance being to find out the position and movements of the enemy\. Be ready at 4\. ?30 a\. m\. to-morrow", expect='D1070')
    s_o = r.look("a council of war of Jul 4 in the Official Records (vol. 27)", r"council\s+of\s+(war|corps\s+commanders).{0,300}(July\s+4|4th|night\s+of\s+the\s+4th)", read=RD.get('161o'))
    r.el('time', 'Jul 4 late (hour not given)', "Butterfield (testimony of 1864): on the night of the 4th of July a council was called; no council was held on the night of the 3d", INF, PART, ['d_bf_cou'], search=[s_o], note="the hour is not given in the row or in the testimony; one witness reading minutes kept at the time")
    r.el('place', 'Gettysburg', "Butterfield: the council was held at the headquarters of General Neill, who gave up his headquarters to General Meade", INF, PART, ['d_bf_cou'], note="the testimony names the headquarters, not the town")
    r.el('unit', 'Meade, Warren, corps commanders', "Butterfield: the corps commanders gave their opinions, among them Slocum, Sedgwick, Howard, Newton, Sykes, Birney, Pleasonton, Hays and Warren", INF, SUP, ['d_bf_vote', 'd_bf_war'])
    r.el('action', 'Council of war: corps commanders agree to stay at Gettysburg;', "Butterfield's summary of the answers to the question whether the army should remain at Gettysburg: in favor Birney, Sedgwick, Sykes, Hays and Warren; opposed Newton, Pleasonton and Slocum; doubtful Howard", INF, CONF, ['d_bf_vote'], scenario=['row', 'minutes'], search=[s_o], note="the minutes show a majority of those who answered for remaining, not agreement of all the corps commanders; carried both, none chosen; the Official Records have no council of Jul 4")
    r.el('action', 'Warren to probe.', "Warren answered that the army should remain until we see what they are doing; the order to the Sixth Corps of Jul 4: be ready at 4.30 a. m. to-morrow to cover a reconnaissance by Brigadier-General Warren", DOC, PART, ['or_517', 'd_bf_war'], note="the order is a document of Jul 4; it puts the reconnaissance on the morning of Jul 5")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_162():
    r = R('T3-162', tags='W-RET; W-BG; W-GC')
    r.reuse('le_dark')
    r.cite_re('lo_361', 2, r"After night, I received orders to make all the needful arrangements for our retreat\. The orders for preparation were given, and the work was begun before daylight on the 4th\. On the night of the 4th, the troops were withdrawn from our line, and my command took up the line of march", expect='R430')
    r.cite_re('le_ew', 2, r"A heavy rain continued throughout the night, and so much impeded its progress that Ewell.s corps, which brought up the rear, did not leave Gettysburg until late in the forenoon of the following day", expect='R426')
    s_h = r.look("Lee riding with Hill and the order of march of Hill, Longstreet and Ewell on the night of Jul 4", r"(Hill.{0,200}(advance|leading|first).{0,300}Longstreet.{0,200}Ewell)|(Lee).{0,100}(rode|accompanied).{0,100}Hill", read=RD.get('162h'))
    r.el('time', 'Jul 4 after dark NIGHT', "Lee: the army retained its position until dark, when it was put in motion for the Potomac; Longstreet: on the night of the 4th the troops were withdrawn from our line; Lee: Ewell's corps, which brought up the rear, did not leave Gettysburg until late in the forenoon of the following day", DOC, CONF, ['le_dark', 'lo_361', 'le_ew'], scenario=['row', 'Lee'], note="the army at dark of Jul 4, Ewell's corps late in the forenoon of Jul 5; carried, none chosen")
    r.el('place', 'Fairfield Road', "Lee: the army put in motion for the Potomac by the Fairfield road; Longstreet: his command took up the line of march", DOC, SUP, ['le_dark', 'lo_361'])
    r.el('unit', 'Hill’s Third Corps, then Longstreet, then Ewell; Lee rides with Hill', "Lee: Ewell's corps brought up the rear; Longstreet: his command took up the line of march on the night of the 4th; that Hill led and that Lee rode with Hill are not in these passages", DOC, PART, ['le_ew', 'lo_361'], search=[s_h])
    r.el('action', 'The infantry march in pouring rain;', "Lee: a heavy rain continued throughout the night and so much impeded the army's progress", DOC, SUP, ['le_ew'])
    r.el('action', 'Lee begins his retreat ‘late in the evening’.', "Lee: the army retained its position until dark, when it was put in motion for the Potomac", DOC, PART, ['le_dark'], note="'late in the evening' is not Lee's phrase; dark of Jul 4")
    r.el('plan note', 'Routes: Chambersburg Pike through Cashtown to Greencastle for the train; Fairfield Road and Monterey Pass for infantry (inferred).', "Lee: part of the trains moving through Cashtown and Greencastle and the remainder by the Fairfield road; the army by the Fairfield route; Monterey Pass is the route of the cavalry's fight, not of the infantry", INF, PART, ['le_dark', 'lo_361'], note="Monterey Pass for the infantry is the plan's inference")
    r.gap('plan note', 'Order of march unit-by-unit: gap.', 'The order of march unit by unit', search=[s_h], tier=INF, note="the plan's own statement of the gap")
    return r


ROWS = [T3_158, T3_159, T3_160, T3_161, T3_162]
