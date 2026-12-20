"""T3 series, batch 3 part a (T3-061 to T3-074): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'


def T3_061():
    r = R('T3-061', tags='NPS-H1; W-BG; ABT-JULY')
    r.cite_re('sl_1030', 1, r"The engagement continued until 10\.30 a\. m\., and resulted in our regaining possession of our entire line of intrenchments", expect='R271')
    r.cite_re('ge_66', 1, r"At 5\.45 a\. m\. the Sixty-sixth Ohio was ordered to advance outside of Greene.s intrenchments.{1,260}holding the ground until recalled .{1,3}y an order at 11 a\. m\.", expect='R293')
    r.cite_re('ma_12', 1, r"it did until the enemy.s fire wholly ceased, about 12 m\.", expect='R283')
    s_p = r.look_lib("Pfanz on the Union line intact and stronger than before", r"(Pfanz).{0,300}(intact|stronger)", read=None)
    r.el('time', 'Jul 3 ~11:00', "Slocum: the engagement continued until 10.30 a. m.; Geary: the 66th Ohio held the ground until recalled by an order at 11 a. m.; Maulsby: the enemy's fire wholly ceased about 12 m.", DOC, CONF, ['sl_1030', 'ge_66', 'ma_12'], scenario=['A', 'B', 'C'], note='10:30, 11:00 and 12:00 are all in reports of 1863; carried, none chosen')
    r.el('place', 'Rock Creek / Spangler’s Spring', "Slocum: our entire line of intrenchments; Geary: outside of Greene's intrenchments", DOC, PART, ['sl_1030', 'ge_66'], note="Rock Creek and the Spring are not named in the passages")
    r.el('unit', 'Confederates on Ruger’s and Geary’s front; XII Corps', "Slocum: the Twelfth Corps regained its line of intrenchments and drove the enemy back", DOC, SUP, ['sl_1030'])
    r.el('action', 'Confederates give way and withdraw across Rock Creek; Union troops reoccupy their earthworks.', "Slocum: the engagement resulted in our regaining possession of our entire line of intrenchments and driving the enemy back of the position originally held by him", DOC, PART, ['sl_1030'], note="'across Rock Creek' is not in the passage")
    r.el('action', 'Culp’s Hill fighting ends (~7 hours since 04:30).', "Slocum: until 10.30 a. m.; Maulsby: about 12 m.; the dawn start is carried in row T3-039", DOC, CONF, ['sl_1030', 'ma_12'], scenario=['A', 'B', 'C'])
    r.gap('action', 'Pfanz: Union line intact and stronger than before.', 'Pfanz: the Union line intact and stronger than before', search=[s_p], tier=INF, note="a modern book; not held")
    return r


def T3_062():
    r = R('T3-062', tags='W-CH')
    r.cite_re('jo_tot', 2, r"The casualties in my division during the operations around Gettysburg were : Killed, 219 ; wounded, 1,229 ; missing, 375 ; total, 1,823", expect='R481')
    s_x = r.look("losses of the reinforcing brigades (about 800), of the Twelfth Corps (about 1,000) and of Greene (about 300)", r"Greene.{0,200}(killed|wounded|loss).{0,100}(300|three hundred)|Twelfth\s+Corps.{0,200}(loss|casualties).{0,100}(1,0\d\d)", read=None)
    r.el('time', 'Jul 3 (totals)', "Johnson: the casualties in my division during the operations around Gettysburg (both days, no split by day)", DOC, PART, ['jo_tot'], note='no split by day')
    r.el('place', 'Culp’s Hill', "Johnson's division at Gettysburg", DOC, PART, ['jo_tot'])
    r.el('unit', 'Johnson’s division; Greene’s brigade; 137th NY; XII Corps', "Johnson's division; the others are not in the passage", DOC, PART, ['jo_tot'])
    r.el('count', 'Johnson loses about 2,000 (nearly one third)', "Johnson: killed 219, wounded 1,229, missing 375, total 1,823 for the operations around Gettysburg; the row has about 2,000 for Jul 3", DOC, CONF, ['jo_tot'], scenario=['A', 'B'], note='1,823 (the report, whole battle) against about 2,000 (a secondary page, Jul 3 only); carried as two values')
    r.gap('count', 'plus about 800 from reinforcing brigades; XII Corps about 1,000 over both days; Greene about 300.', 'About 800 lost by the reinforcing brigades, about 1,000 by the Twelfth Corps over both days and about 300 by Greene', search=[s_x], tier=INF, note="the casualty tables are in the reports but were not extracted for this row")
    return r


def T3_063():
    r = R('T3-063', tags='W-ECF; HN-CAV')
    r.cite_re('ki_998', 1, r"At 10 a\. m\. moved out, and met the enemy on the right", expect='R')
    s_s = r.look("Stuart firing four signal guns, one in each compass direction, alerting Gregg", r"(four|4).{0,40}(guns|shots).{0,200}(signal).{0,200}(Stuart|Gregg|Cress)|signal.{0,200}(four|4)\s+(guns|shots)", read=None)
    s_h = r.look("the Union horse artillery winning the duel at Cress Ridge", r"Cress.{0,200}(duel|artillery)|(horse\s+artillery).{0,200}(Cress|Stuart)", read="3 hits, all read: Lowell's report of the fight at Brandy Station (Jun 9) in which the camp of the Stuart Horse Artillery was captured; the index entry for the Stuart horse artillery; a Stuart order of June giving two brigades two batteries of horse artillery. None is a duel at Cress Ridge")
    r.gap('time', 'Jul 3 ~11:00 (HistoryNet: just before noon)', 'About 11:00 on Jul 3, or just before noon', search=[s_s], tier=INF, note="the decision record of conflict C-032 puts the start between about 13:00 and 14:00; no report gives the signal guns an hour")
    r.gap('place', 'Cress Ridge', 'Cress Ridge', search=[s_s], tier=INF, note="the name is in no held report")
    r.el('unit', 'Stuart', 'Stuart commanded the cavalry on the Confederate left', DOC, PART, ['ki_998'], note="Kilpatrick's report names the enemy cavalry; Stuart's own report is quoted in rows T3-001 and T3-043")
    r.gap('action', 'Fires four signal guns, one per compass direction, alerting Gregg;', 'Stuart fires four signal guns, one per compass direction, alerting Gregg', search=[s_s], tier=INF)
    r.gap('action', 'the Union horse artillery wins the ensuing duel.', 'The Union horse artillery wins the ensuing duel', search=[s_h], tier=INF)
    r.el('plan note', 'Start of ECF conflict: Stuart on Cress Ridge ~11:00; fight begins ~13:00 (W-ECF), ‘just before noon’ (HN-CAV), ~14:00-15:00 (ST-GREGG, W-D3).', "The start of the East Cavalry Field fight is carried in rows T3-079 and T3-085 with the values 13:00, just before noon, and 14:00 to 15:00", DOC, CONF, ['ki_998'], scenario=['W-ECF', 'HN-CAV', 'ST-GREGG', 'W-D3'], note='no default; Kilpatrick: at 10 a. m. moved out')
    return r


def T3_064():
    r = R('T3-064', tags='W-ECH; W-CH-CEM; GD-HOUSCH; W-EVERGREEN')
    r.cite_re('wa_dusk', 1, r"At dusk, no attack having been made, the batteries on the hill outside the cemetery gate were posted as follows, and light earthworks thrown up in front of each gun to protect the men from the fire of the enemy.s sharpshooters", expect='R071')
    r.cite_re('hu_232', 1, r"Each of the guns in these batteries had a small earthwork thrown up in its front", expect='R')
    s_g = r.look_lib("the Evergreen Cemetery gatehouse damage, knocked-down fences and monuments and photographs of Jul 7", r"gate.?house.{0,300}(damage|shell|ruin)|(tombstones|monuments).{0,200}(knocked|overturned|laid\s+flat).{0,200}(Cemetery\s+Hill|cannon)", read="1 hit in 1 file, read: a National Park Service landscape report naming the prominent brick gatehouse along the Baltimore Pike and saying that much of the landscape had been damaged; it does not say moderate damage to the gatehouse on Jul 2, fences and monuments knocked down, tombstones laid flat or photographs of Jul 7")
    s_c = r.look("canister used because the steep slope limits the depression of the guns", r"(canister).{0,200}(depress|slope|steep)|(depress).{0,200}(canister)", read="2 hits, both read: a battery report of canister fired at a column about 350 yards off at 6.30 p. m., which sought shelter behind the slope of a hill; a Confederate report of grape and canister fired on a retreat down a slope. Neither says that the steep slope limited the depression of the guns on Cemetery Hill")
    s_b = r.look_lib("the stone walls on Brickyard Lane as pre-existing farm walls", r"Brickyard\s+Lane|Brickyard\s+road", read="6 hits in 3 files, all read: captions of modern National Park Service reports on the stone wall and the stone and rider fence panels along the east side of Brickyard Lane, and a list of enclosures naming the lane; they describe the present walls; none says the walls are pre-existing farm walls of 1863")
    r.el('time', 'Jul 3 morning-noon', "Wainwright: at dusk (Jul 1) light earthworks were thrown up in front of each gun; the batteries on the hill were in action on Jul 2 and 3", DOC, PART, ['wa_dusk'], note="the morning and noon of Jul 3 are not in the passage quoted for the earthworks")
    r.el('place', 'East Cemetery Hill and Cemetery Hill', "Wainwright: the batteries on the hill outside the cemetery gate", DOC, SUP, ['wa_dusk'])
    r.el('unit', 'Stewart’s Btry B 4th US (lunette near the gatehouse);', "Wainwright: four guns of Battery B, Fourth U. S. Artillery, across the road, among the batteries on the hill outside the cemetery gate", DOC, PART, ['wa_dusk'], note="the lunette near the gatehouse is not named")
    r.el('unit', 'Wiedrich; Ricketts; Reynolds/Breck’s Btry L 1st NY; Wainwright commanding', "Wainwright commands the artillery of the First Corps and the batteries on the hill; the batteries of Wiedrich, Ricketts and Reynolds (Breck) are in his report", DOC, PART, ['wa_dusk'], note="the individual batteries are named in other passages of the report")
    r.el('action', 'Lunettes (existing since about 16:00 Jul 2) protect guns;', "Wainwright: at dusk on Jul 1 light earthworks were thrown up in front of each gun to protect the men from sharpshooters; Hunt: each of the guns in these batteries had a small earthwork thrown up in its front", DOC, CONF, ['wa_dusk', 'hu_232'], scenario=['row', 'OR'], note="the reports date the small earthworks to the dusk of Jul 1, earlier than the row's about 16:00 on Jul 2; 'lunette' is not the word of the reports")
    r.gap('action', 'steep slope limits depression, so canister is used.', 'The steep slope limits depression, so canister is used', search=[s_c], tier=INF)
    r.gap('action', 'Evergreen Cemetery gatehouse (XI Corps HQ) took ‘moderate damage’ on Jul 2;', 'The Evergreen Cemetery gatehouse (XI Corps headquarters) took moderate damage on Jul 2', search=[s_g], tier=INF)
    r.gap('action', 'cemetery fences, iron fences and monuments are knocked down; tombstones laid flat.', 'Cemetery fences, iron fences and monuments are knocked down; tombstones laid flat', search=[s_g], tier=INF)
    r.gap('action', 'Photographs of the gatehouse and lunette area are dated Jul 7.', 'Photographs of the gatehouse and lunette area are dated Jul 7', search=[s_g], tier=INF)
    r.gap('plan note', 'Builders and dimensions of the lunettes unknown (gap).', 'The builders and dimensions of the lunettes', tier=INF, note="the plan's own gap statement; Wainwright and Hunt give small earthworks in front of each gun, no size")
    r.gap('plan note', 'Stone walls on Brickyard Lane are pre-existing farm walls (inferred).', 'The stone walls on Brickyard Lane are pre-existing farm walls', search=[s_b], tier=INF)
    return r


def T3_065():
    r = R('T3-065', tags='NPS-H2')
    s_m = r.look("Meade finishing his plan, Hunt placing a battery line, Meade riding to Little Round Top with Warren on the late forenoon of Jul 3", r"Meade.{0,200}(Warren).{0,200}(Little\s+Round\s+Top|Round\s+Top).{0,200}(batter|guns)|Hunt.{0,100}(line\s+of\s+batter)", read=None)
    r.notclaimed('documented', "the plan's tier mark (a separate audit)")
    r.gap('time', 'Jul 3 late forenoon', 'The late forenoon of Jul 3', search=[s_m], tier=INF)
    r.gap('place', 'Cemetery Ridge; Little Round Top', 'Cemetery Ridge and Little Round Top', search=[s_m], tier=INF)
    r.gap('unit', 'Meade, Hunt, Warren', 'Meade, Hunt and Warren', search=[s_m], tier=INF)
    r.gap('action', 'Meade finishes his defensive plan; Hunt places a battery line; Meade inspects the wall, rides to Little Round Top with Warren and sees massed Confederate batteries.', 'Meade finishes his defensive plan; Hunt places a battery line; Meade inspects the wall, rides to Little Round Top with Warren and sees massed Confederate batteries', search=[s_m], tier=INF)
    return r


def T3_066():
    r = R('T3-066', tags='NPS-H2; W-BG; W-D3')
    r.cite_re('lo_359', 2, r"the commanding general joined me, and ordered a column of attack to be formed of Pickett.s, Heth.s, and part of Pender.s divisions, the assault to be made directly at the enemy.s main position, the Cemetery Hill", expect='R430')
    s_c = r.look("a morning conference of Lee with Longstreet on Pickett plus six brigades and 30,000 men asked, 13,000 available", r"(30,000|thirty thousand).{0,300}(13,000|15,000)|(six\s+brigades).{0,200}(Hill|Pickett)", read="3 hits, all read: an English officer's conversation reported in a dispatch (Lee's mistake: 30,000 men instead of 15,000); a general's estimate of Ewell's force (30,000 in June, 13,000 beyond Williamsport); a June estimate of the numbers of the enemy (Longstreet 30,000). None is Longstreet asking for 30,000 with 13,000 available, or six brigades of Hill's corps")
    r.el('time', 'Jul 3 forenoon', "Longstreet: a few moments after my orders were given, the commanding general joined me and ordered a column of attack", DOC, PART, ['lo_359'], note='no hour in the passage')
    r.el('place', 'Seminary Ridge', 'Longstreet: the assault to be made directly at the enemy\'s main position, the Cemetery Hill', DOC, PART, ['lo_359'], note='Seminary Ridge is not named')
    r.el('unit', 'Lee', 'Longstreet: the commanding general', DOC, SUP, ['lo_359'])
    r.el('action', 'Lee organizes attack formations and orders batteries forward.', "Longstreet: the commanding general ordered a column of attack to be formed of Pickett's, Heth's and part of Pender's divisions", DOC, PART, ['lo_359'], note='the batteries ordered forward are in the same report, the next passage')
    r.gap('action', 'Morning conference: Lee gives Longstreet Pickett plus six brigades of Hill’s corps; Longstreet says he asked for at least 30,000 men and about 13,000 were available (Lee cited 15,000).', "At the morning conference Lee gives Longstreet Pickett plus six brigades of Hill's corps; Longstreet asked for at least 30,000 men and about 13,000 were available (Lee cited 15,000)", search=[s_c], tier=INF, note="Longstreet's report names Pickett's, Heth's and part of Pender's divisions; the numbers are of the postwar accounts")
    r.gap('plan note', 'Conference hour not found.', 'The hour of the conference', tier=INF, note="the plan's own statement")
    return r


def T3_067():
    r = R('T3-067', tags='SS-THOMPSON; SS-SEMINARY')
    s_t = r.look_lib("Mary Thompson's fences burned for firewood and the Seminary as a hospital with about 700 patients and 70 deaths", r"Thompson.{0,300}(fence|firewood)|Seminary.{0,300}(700\s+(patients|wounded)|70\s+deaths)", roots=('tmp/library/town', 'tmp/library/medical', 'tmp/library/ws9', 'tmp/library/web/nps'), read="no hit in the held library")
    s_s = r.look("the Seminary used as a Confederate hospital with over 400 wounded recovered", r"Seminary.{0,300}(hospital|wounded)", files=[decomp_t3_lib.D.OR1, decomp_t3_lib.D.OR3, decomp_t3_lib.D.OR2], read="11 hits, all read: reports of the fighting of Jul 1 at the Seminary and Seminary Ridge (Wadsworth, Cutler, regiments, batteries), the Seminary hospital where a colonel of the First Corps lay and 173 wounded of one regiment were collected by Jul 6, and cavalry on the ridge; none is the Confederate hold of the building for two days, 700 patients, 70 deaths or 400 Confederate wounded")
    r.gap('time', 'Jul 3 forenoon', 'The forenoon of Jul 3', search=[s_t], tier=INF)
    r.gap('place', 'Thompson house (Lee HQ), Chambersburg Pike; Seminary', 'The Thompson house (Lee headquarters) on the Chambersburg Pike, and the Seminary', search=[s_t, s_s], tier=INF)
    r.gap('unit', 'Lee’s staff; hospital staff', "Lee's staff and the hospital staff", search=[s_t], tier=INF)
    r.gap('action', 'Mary Thompson’s fences are burned for firewood;', "Mary Thompson's fences are burned for firewood", search=[s_t], tier=INF)
    r.gap('action', 'the Seminary (Schmucker Hall) is an I Corps hospital with about 700 patients and ~70 deaths over two months, with cracked walls and broken glass.', 'The Seminary (Schmucker Hall) is an I Corps hospital with about 700 patients and about 70 deaths over two months, with cracked walls and broken glass', search=[s_t, s_s], tier=INF)
    r.gap('plan note', 'Confederates held the Seminary about two days; over 400 Confederate wounded recovered there.', 'The Confederates held the Seminary about two days; over 400 Confederate wounded were recovered there', search=[s_s], tier=INF)
    return r


def T3_069():
    r = R('T3-069', tags='NPS-H2; CWT-HUNT')
    r.cite_re('mg_140', 1, r"At about 12\.30 o.clock the enemy opened a terrific fire upon our lines with at least one hundred and forty guns", expect='R318')
    r.cite_re('lo_arr', 2, r"Pickett.s division was arranged, two brigades in the front line, supported by his third brigade, and Wilcox.s brigade was ordered to move in rear of his right flank, to protect it.{1,260}Heth.s division, under the command of Brigadier-General Pettigrew, was arranged in two lines, and these supported by part of Major-General Pender.s division, under Major-General Trimble", expect='R430')
    s_n = r.look("a Confederate force of nearly 10,000 men and Lang's brigade on Pickett's right", r"(10,000|ten\s+thousand).{0,200}(Pickett|Pettigrew|assault)|Lang.{0,200}(Wilcox|Pickett)", read="1 hit, read: a report of June on 10,000 rebels under General Pickett at Newtown, Virginia; not the assaulting column of Jul 3")
    r.el('time', 'Jul 3 by noon', "McGilvery: at about 12.30 o'clock the enemy opened a terrific fire; the positions before the cannonade are described by Longstreet without an hour", DOC, PART, ['mg_140', 'lo_arr'], note="'by noon' is not an hour of the reports")
    r.el('place', 'Peach Orchard to Seminary buildings', "Longstreet: the batteries of the First and Third Corps were put into the best positions; Pickett's line; the Peach Orchard and the Seminary buildings are not named in the passage", DOC, PART, ['lo_arr'])
    r.el('unit', 'About 140 Confederate guns;', "McGilvery: at least one hundred and forty guns (an observer's estimate at 12.30); other reports give 100 to 120, 115 to 150 and nearly 150", DOC, CONF, ['mg_140'], scenario=['A', 'B'], note="the gun count is carried as a range in the cannonade rows; none chosen")
    r.el('unit', 'Pickett’s 3 brigades (Kemper, Armistead, Garnett) west of Emmitsburg Rd;', "Longstreet: Pickett's division was arranged, two brigades in the front line, supported by his third brigade", DOC, PART, ['lo_arr'], note="the three brigade commanders are named in other reports; west of the Emmitsburg road is not in the passage")
    r.el('unit', 'Pettigrew (for wounded Heth) and Trimble (for Pender), nearly 10,000 men; Wilcox and Lang on Pickett’s right', "Longstreet: Heth's division under the command of Brigadier-General Pettigrew, supported by part of Pender's division under Major-General Trimble; Wilcox's brigade was ordered to move in rear of Pickett's right flank", DOC, PART, ['lo_arr'], search=[s_n], note="Lang's brigade and the figure of nearly 10,000 men are in no held report read")
    r.gap('action', 'Positions before the cannonade. Hunt at noon sees the Confederate line covering the whole two- mile front.', 'Hunt at noon sees the Confederate line covering the whole two-mile front', tier=INF, note="the positions before the cannonade are in Longstreet's arrangement; Hunt's sight at noon is the plan's account (see row T3-084)")
    r.el('plan note', 'Gun count at noon about 140 (NPS-H2) vs 115-170 (see cannonade rows).', "McGilvery: at least 140 at 12.30; other reports 100 to 120, 115 to 150, nearly 150", DOC, CONF, ['mg_140'], scenario=['A', 'B'], note='carried as a range')
    return r


def T3_070():
    r = R('T3-070', tags='SS-WARFIELD')
    s_w = r.look_lib("the Warfield house and claim", r"Warfield.{0,300}(house|claim|blacksmith|\$\s*(410|516))", roots=('tmp/library/web/nps', 'tmp/library/town', 'tmp/library/ws9'), read="3 hits in 3 files, read: Pierce (1914) places Wilcox's brigade near the Warfield farm house; Alexander in Battles and Leaders puts 18 guns at Warfield's house within 500 yards of the Peach Orchard; a list of National Park Service reports names a Historic Structure Report on the Warfield farmhouse; none gives the claim amounts, the blacksmith or the damage")
    r.gap('time', 'Jul 3 midday', 'Midday on Jul 3', search=[s_w], tier=INF, note="the plan's own note: the date within Jul 2 to 3 is not stated")
    r.gap('place', 'Peach Orchard to Warfield Ridge', 'The Peach Orchard to Warfield Ridge', search=[s_w], tier=INF)
    r.gap('unit', 'Confederate gun lines; Warfield house (free Black blacksmith James Warfield)', 'The Confederate gun lines and the Warfield house of the free Black blacksmith James Warfield', search=[s_w], tier=INF)
    r.gap('action', 'Artillery east of the Warfield house drew counterbattery fire; orchard, garden and buildings badly damaged;', 'Artillery east of the Warfield house drew counterbattery fire; the orchard, garden and buildings were badly damaged', search=[s_w], tier=INF)
    r.el('plan note', 'Date within Jul 2-3 not stated. SS-WARFIELD claim paid $410.', "The claim of $410 (a web page) against $516 (a National Park Service page); neither is the claim file", INF, CONF, (), scenario=['A', 'B'], search=[s_w], note="two values carried, none chosen; no held text states either")
    return r


def T3_071():
    r = R('T3-071', tags='')
    r.notclaimed('open gap', "the plan's own tier mark for the row")
    r.notclaimed('(none: gap)', "the plan's note that no source tag was given")
    r.notclaimed('Source: regimental histories and OR vol. 27 reports (Gibbon, Webb, Hays, Hall, Kemper, Garnett, Armistead); soldier letters in the primary-source library plan.', "the plan's list of where to look; not a claim of this row")
    r.cite_re('hy_11', 1, r"About 11 a\. m\. an entire lull occurred, which was continued until nearly 2 p\. m\.", expect='R115')
    s_c = r.look("what the infantry did between 11:00 and 13:00 (cooking, resting, ammunition, shade)", r"(cook(ed|ing)|rest(ed|ing)|shade|lunch|dinner).{0,200}(lull|quiet).{0,200}(11|noon|2\s*p\.\s*m)|(lull).{0,200}(cook|rest|shade|dinner)", read="1 hit, read: a regiment's report of Jul 1 to 2 that it rested behind a railroad embankment until the next day; not the lull of Jul 3")
    r.el('time', 'Jul 3 midday', "Hays: about 11 a. m. an entire lull occurred, which was continued until nearly 2 p. m.", DOC, SUP, ['hy_11'])
    r.el('place', 'Seminary Ridge and Cemetery Ridge', "Hays's division on Cemetery Ridge; the Confederate ridge is not named in the passage", DOC, PART, ['hy_11'])
    r.el('unit', 'Both armies', "Hays: our front; the enemy is silent in the lull", DOC, PART, ['hy_11'])
    r.gap('action', 'Pre-cannonade quiet and what the infantry on both ridges were doing between 11:00 and 13:00 (cooking, resting, ammunition, shade): not in any fetched source.', 'What the infantry on both ridges were doing between 11:00 and 13:00 (cooking, resting, ammunition, shade)', search=[s_c], tier=INF, note="the quiet itself is stated by Hays (an entire lull from about 11 a. m.); what the men did is not")
    return r


def T3_072():
    r = R('T3-072', tags='HN-HEAT; COASTAL; AMS; TF-WX')
    r.cite_file('jac3', SL, ['Thermometer readings: 7:00 a.m. 2:00 p.m. 9:00 p.m. 73 87 76'], 'NPS-SLYDER-GUIDE', "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3", 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.cite_file('jac3c', SL, ['at 2:00 p.m., only 4/ 10 of heavens are covered'], 'NPS-SLYDER-GUIDE', "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3", 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    s_h = r.look_lib("a heat index of 98 to 105 F during the charge and dust on the roads", r"heat\s+index|dust.{0,100}(road|choking|cloud).{0,200}(July\s+3|charge)", roots=('tmp/library/web', 'tmp/library/ws9', 'tmp/library/town'), read="1 hit, read: a newspaper of Jun 29 using the words 'the heat index' for an index of a table; no heat index and no dust of Jul 3")
    r.el('time', 'Jul 3 midday', "The guide quoting Jacobs: the thermometer at 2:00 p. m. read 87", INF, PART, ['d_jac3'], note="the reading is at 2 p. m.")
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('place', 'Whole field', "Jacobs's record is the record of Pennsylvania College at Gettysburg", INF, PART, ['d_jac3'], note="one thermometer in the town stands for the field")
    r.el('action', 'Heat building: 87 F shade at 14:00;', "The guide quoting Jacobs: 87 at 2:00 p. m. on Jul 3", INF, SUP, ['d_jac3'], note="a modern guide quoting a record not held")
    r.gap('action', 'heat index about 98-105 F during the charge; direct sun adds 10-15 F; muggy, nearly calm;', 'Heat index about 98 to 105 F during the charge; direct sun adds 10 to 15 F; muggy, nearly calm', search=[s_h], tier=INF, note="no held text states a heat index; humidity was never measured at Gettysburg (the plan's own note)")
    r.el('action', '4/10 cloud at 14:00.', "The guide quoting Jacobs: at 2:00 p. m. only 4/10 of the heavens are covered", INF, SUP, ['d_jac3c'])
    r.gap('action', 'Dusty dry roads (inferred; no direct dust accounts).', 'Dusty dry roads', search=[s_h], tier=INF, note="inferred by the plan; no direct dust account found")
    r.gap('plan note', 'Heat index from Harrisburg observers (humidity never measured at Gettysburg). AMS says Jul 1-3 slightly below average; Nese/Harding 87 F; resolution: 87 F shade is the figure to use.', 'The heat index comes from Harrisburg observers; the AMS says Jul 1 to 3 were slightly below average; 87 F shade is the figure to use', search=[s_h], tier=INF, note="the plan's own note; 87 F is Jacobs's reading")
    return r


def T3_073():
    r = R('T3-073', tags='W-PC; W-ACOUSTIC')
    r.cite_file('al_as', 'tmp/library/ws9/ALEXANDER-1907__militarymemoirso00alex_djvu.txt', ['Such phenomena, called acoustic shadows, are of common occurrence and are to be expected upon every battle-field, in some direction; especially in wooded localities'], 'ALEXANDER-1907', 'E. P. Alexander, Military Memoirs of a Confederate (1907)', None, 'the printed page of this scan was not found; the footnote is in the chapter on Second Manassas', evidence_class='Tier 3: account written years later (one witness, carried at inferred)')
    s_a = r.look_lib("audibility distances at Gettysburg", r"(heard|audible).{0,100}(\d+|several|many)\s+miles.{0,200}(Gettysburg|cannonade)", roots=('tmp/library/web', 'tmp/library/ws9', 'tmp/library/town', 'tmp/library/misc'), read=None)
    r.gap('time', 'Jul 3 (cannonade onward)', 'From the cannonade onward on Jul 3', search=[s_a], tier=INF)
    r.gap('place', 'Whole field, audible radius', 'The whole field and the audible radius', search=[s_a], tier=INF)
    r.notclaimed('Sound', "the plan's unit cell: the subject of the row")
    r.el('action', 'Sound carries best downwind (north/north- northeast) under a light S- SSW wind; humid stratified air can enhance propagation;', 'Sound carries best downwind under a light south-southwest wind; humid stratified air can enhance propagation', PROC, 'procedural', (), note="a physical reasoning of the plan, marked as such; no held text states the wind for this day")
    r.el('action', 'acoustic shadows occurred at other Civil War battles;', "Alexander (1907): such phenomena, called acoustic shadows, are of common occurrence and are to be expected upon every battle-field, in some direction, especially in wooded localities", INF, SUP, ['d_al_as'], note="a memoir of 1907, one witness; the passage describes acoustic shadows at other battles")
    r.el('action', 'smoke drifts NNE and pools in low ground.', 'Smoke drifts north-northeast and pools in low ground', PROC, 'procedural', (), note="a physical reasoning of the plan, marked as such")
    r.gap('action', 'No sourced audibility distances at Gettysburg.', 'Audibility distances at Gettysburg', search=[s_a], tier=INF, note="the plan's own statement")
    r.el('plan note', 'Distances for audibility: gap (B.10 will use ray/occlusion model). Symonds: possibly loudest man-made sound on the continent.', 'Distances for audibility are a gap; the plan will compute them with a ray and occlusion method; Symonds: possibly the loudest man-made sound on the continent', PROC, 'procedural', (), note="a design statement and a quotation of a modern author; not a held source")
    return r


def T3_074():
    r = R('T3-074', tags='NPS-H3; ESH; HN-THUNDER')
    r.cite_re('es_sig', 2, r"en 1 and 2 p\. m\. you ordered me to give the signal for opening along the entire .{1,3}line\. Two g.{1,4}s in quick succession were fired from Captain Miller.s battery", expect='R466')
    r.cite_re('fu_sig', 2, r"On the signal being given on our right \(two\.? guns fired in quick succession\)", expect='R438')
    r.el('time', 'Jul 3 ~13:00', "Eshleman: between 1 and 2 p. m. you ordered me to give the signal", DOC, SUP, ['es_sig'], note="the report gives the range between 13:00 and 14:00")
    r.el('place', 'Peach Orchard', "Eshleman: Miller's battery, about 100 yards to the left of the peach orchard (row T3-030)", DOC, PART, ['es_sig'], note="the Peach Orchard is not in this passage")
    r.el('unit', 'Two guns of Miller’s battery (Washington Artillery, Eshleman)', "Eshleman: two guns in quick succession were fired from Captain Miller's battery", DOC, SUP, ['es_sig'])
    r.el('action', 'Fire in quick succession as the signal for the cannonade.', "Eshleman: two guns in quick succession were fired from Captain Miller's battery, immediately followed by all the battalions along the line opening; Furlong: on the signal being given on our right (two guns fired in quick succession)", DOC, SUP, ['es_sig', 'fu_sig'])
    r.el('plan note', 'Conflict: HN-THUNDER says Whitworths on Oak Ridge fired the signal. Eshleman puts the signal between 13:00 and 14:00.', "Eshleman: between 1 and 2 p. m. the signal of two guns from Miller's battery; Whitworths on Oak Ridge are in no held report", DOC, CONF, ['es_sig'], scenario=['Eshleman', 'HN-THUNDER'], note="the web page's Whitworth signal is an unsupported alternative; carried, none chosen")
    return r


ROWS = [T3_061, T3_062, T3_063, T3_064, T3_065, T3_066, T3_067, T3_069, T3_070, T3_071, T3_072, T3_073, T3_074]
