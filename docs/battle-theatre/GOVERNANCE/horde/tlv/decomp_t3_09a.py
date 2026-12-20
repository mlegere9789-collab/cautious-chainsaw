"""T3 series, second lane, table 09a (T3-173, 176, 177, 178, 179, 181, 182): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
BL3 = 'tmp/library/misc/battlesleadersof03cent_djvu.txt'
BL3W = 'Battles and Leaders of the Civil War, vol. 3 (New York 1888): J. D. Imboden, The Confederate Retreat from Gettysburg'
BL3B = 'running heads of the scan ("THE CONFEDERATE RETREAT FROM GETTYSBURG" with the page number); the page was not read on the page image'
MEM = 'Tier 3: account written years later (one witness, carried at inferred)'


def imb(r, key, pieces, page):
    """a quotation of Imboden's article in Battles and Leaders (a memoir of 1887: one witness)"""
    return r.cite_file(key, BL3, pieces, 'BL3-IMBODEN-1888', BL3W, str(page), BL3B, author='J. D. Imboden', evidence_class=MEM)


def T3_173():
    r = R('T3-173', tags='TF-WX; STRAT-MET; CWM-JACOBS')
    r.cite_re('lee_rain', 2, r"A heavy rain continued throughout the night, and so much impeded its progress that Ewell.s corps, which brought up the rear, did not leave Gettysburg until late in the forenoon of the following day", expect='R426')
    r.cite_re('lee_imb', 2, r"the trains, with such of the wounded as could bear removal, were ordered to Williamsport on July 4, part moving through Cashtown and Greencastle, escorted by General Imboden, and the remainder by the Fairfield road", expect='R426')
    r.cite_re('wet5', 1, r"July 5\. . encamped on a slight elevation near by, to avoid the ground, saturated by an exceedingly heavy rain")
    s_tf = r.look_lib('TeachersFirst showers at 04:00 on Jul 5, and the weather record of Jacobs for Jul 4 to 8 (never above 76 F)', r"teachersfirst|Jacobs.{0,300}(July\s+[4-8]|76\s*(degrees|F))|(never|not)\s+(above|over|exceed\w*)\s+76", read='no hit about the weather of Jul 4 to 8; the only Jacobs hits are index entries and a note of the Southern Historical Society Papers about Dr. Jacobs (Howard, Atlantic Monthly 1876), which is not a weather record')
    s_rain = r.look('rain on the morning of Jul 5 and rain that helped the retreat', r"(heavy|exceedingly heavy|severe|incessant)\s+rain.{0,150}(retreat|withdraw|pursu)", read="read the hits: they are rain on the retreat of the Confederates (Lee: heavy rain through the night; Lee: rain stopped the army's progress) and the Union march of Jul 8; none says the rain on Jul 5 favoured the Confederate retreat")
    r.el('time', 'Jul 5 morning (weather)', 'Lee: the army was put in motion at dark on Jul 4 and a heavy rain continued throughout the night; Ewell did not leave Gettysburg until late in the forenoon of the following day', DOC, PART, ['d_lee_rain'], note='the rain is reported for the night of Jul 4 to 5; no passage read gives the weather of the morning of Jul 5 at an hour')
    r.el('place', 'Gettysburg and Cashtown', 'Lee: Ewell left Gettysburg on Jul 5; the trains moved through Cashtown and Greencastle under Imboden', DOC, SUP, ['d_lee_rain', 'd_lee_imb'])
    r.el('action', 'Rain continues', 'Lee: a heavy rain continued throughout the night of Jul 4 to 5; a Union report: the ground of Jul 5 was saturated by an exceedingly heavy rain', DOC, PART, ['d_lee_rain', 'd_wet5'], note="'continues' into the morning of Jul 5 is not stated at an hour", search=[s_rain])
    r.gap('action', '(TeachersFirst: showers at 04:00 Jul 5);', 'The TeachersFirst weather page: showers at 04:00 on Jul 5', search=[s_tf], tier=INF, note='a web page the plan names; no held text of it')
    r.el('action', 'morning rain aids Lee’s retreat;', "The morning rain aids Lee's retreat", INF, CONF, ['d_lee_rain'], search=[s_rain], note="Lee says the rain so much impeded the army's progress that Ewell's corps left late in the forenoon; no passage read says it helped the retreat (a reading of the plan, not of a report)")
    r.gap('action', 'Jacobs never above 76 F on Jul 4-8.', 'Jacobs recorded no temperature above 76 F on Jul 4 to 8', search=[s_tf], tier=INF, note="Jacobs's weather table is not held; the Slyder guide extract held gives Jul 3 only")
    return r


def T3_176():
    r = R('T3-176', tags='W-RET')
    r.cite_re('couch', 2, r"on July 5, Captain Jones, First New York Cavalry, attacked Lee.s wagon train near Greencastle, and brought off .{1,6} prisoners, 300 of whom were wounded, 90 wagons, and 1 piece of artillery", expect='R406')
    r.cite_re('pierce', 2, r"I sent 200 select cavalry of First New York and Twelfth Pennsylvania, in command of Captain Jones, First New York Cavalry, in the direction of Williamsport\. He \S+ near Greencastle 100 wagons, 3 pieces of artillery, and 500 prisoners", expect='R421')
    r.cite_re('pierce6', 3, r"Prisoners taken near Greencastle, 653.{0,300}Wagons, 100\. Horses and mules, 300", expect='D1212')
    r.cite_re('idx', 1, r"skirmish near Greencastle, Pa\. Skirmish at Cunningham.s Cross.?.oads, Pa")
    s_aj = r.look("the first name 'Abram' of Captain Jones of the First New York Cavalry", r"abram\s+jones|abraham\s+jones|capt(ain|\.)\s+a(bram|braham|\.)\s+jones", read="no hit in the held text of the Official Records")
    s_134 = r.look('134 wagons and 600 animals taken on Jul 5', r"134\s+wagons|600\s+(horses|mules|animals)", read="read the hits: no hit joins 134 wagons or 600 animals with the capture near Greencastle (hits, if any, are other actions)")
    r.el('time', 'Jul 5 afternoon', "Couch: on July 5 Captain Jones attacked Lee's wagon train near Greencastle; Pierce's dispatch is dated Mercersburg, July 5", DOC, PART, ['d_couch', 'd_pierce'], note='the day is stated; the afternoon is not')
    r.el('place', 'Cunningham’s Cross | Roads', "Couch and Pierce place the capture near Greencastle; the list of the skirmishes of Jul 5 names 'near Greencastle' and 'Cunningham's Cross-Roads' separately", DOC, CONF, ['d_couch', 'd_pierce', 'd_idx'], scenario=['A', 'B', 'C', 'D'], note="no passage read places Jones's capture at Cunningham's Cross-Roads")
    r.el('unit', 'Abram Jones', 'Couch and Pierce: Captain Jones, First New York Cavalry, with 200 select cavalry of the First New York and Twelfth Pennsylvania; the first name is in no report read', DOC, PART, ['d_couch', 'd_pierce'], search=[s_aj])
    r.el('action', 'Captures 134 wagons,', 'Wagons taken: 90 (Couch), 100 (Pierce, Jul 5), 100 (Pierce, Jul 6); none says 134', DOC, CONF, ['d_couch', 'd_pierce', 'd_pierce6'], scenario=['A', 'B', 'C', 'D'], search=[s_134])
    r.el('action', '600 | animals', 'Animals: Pierce of Jul 6 has 300 horses and mules; none says 600', DOC, CONF, ['d_pierce6'], scenario=['A', 'B', 'C', 'D'], search=[s_134])
    r.el('action', 'and 645 prisoners.', "Prisoners: Couch's figure reads '(J45' in the scan (645 if read as a damaged 6), Pierce 500, Pierce on Jul 6 653", DOC, CONF, ['d_couch', 'd_pierce', 'd_pierce6'], scenario=['A', 'B', 'C', 'D'], note='the scan of the Couch figure is damaged; the reading 645 is not certain')
    return r


def T3_177():
    r = R('T3-177', tags='W-RET')
    r.cite_re('sed1', 1, r"On July 5, Wright.s division, supported by the rest of my command, was sent forward to determine the position of the enemy, who was discovered to be in retreat through Fairfield in the direction of Hagerstown", expect='R223')
    r.cite_re('sed2', 1, r"in the evening a brisk artillery fire was opened upon his wagon trains in the vicinity of Fairfield, while the infantry pursued the rear guard, which was posted to protect the passage of the trains", expect='R223')
    r.cite_re('sed_hd', 1, r"John Sedgwick, U\. S\. Army, commanding.{1,3} Sixth Arm.{1,3}y Corps", expect='R223')
    r.cite_re('gordon', 2, r"in the afternoon of July 5.{0,6}on the retreat from Gettysburg, my brigade, acting as rear guard, was \S+ by the enemy near Fairfield")
    r.cite_re('john', 2, r"At 2 o.clock on the morning of the 5th, under orders from General Ewell, my division moved back on the road toward Fairfield, following in the rear of the corps, and constituting the rear guard of the whole army")
    r.cite_re('mead', 1, r"Major-General Sedgwick, commanding the Sixth Corps, having pushed the pursuit of the enemy as far as the Fairfield pass, in the mountains", expect='R006')
    s_gh = r.look("the name 'Granite Hill' in the reports of the pursuit near Fairfield", r"granite\s+hill", read="no hit in the held text of the Official Records")
    r.el('time', 'Jul 5 late afternoon', "Sedgwick: the rear guard was pursued in the evening of Jul 5; a Confederate brigade (Gordon): in the afternoon of July 5 it was pressed by the enemy near Fairfield", DOC, PART, ['d_sed2', 'd_gordon'], note='the reports say afternoon and evening; no report read gives an hour')
    r.gap('place', 'Granite Hill', "The place name 'Granite Hill'", search=[s_gh], tier=INF, note='not a name of the reports of the action')
    r.el('place', 'near Fairfield', 'Sedgwick: his artillery fired on the wagon trains in the vicinity of Fairfield; Gordon: pressed near Fairfield', DOC, SUP, ['d_sed2', 'd_gordon'])
    r.el('unit', 'Sedgwick (VI Corps)', 'Sedgwick, commanding the Sixth Army Corps, sent Wright\'s division forward on July 5', DOC, SUP, ['d_sed_hd', 'd_sed1'])
    r.el('action', 'Reconnaissance strikes', "Sedgwick: Wright's division, supported by the rest of the corps, was sent forward to determine the position of the enemy; in the evening a brisk artillery fire was opened on his wagon trains and the infantry pursued the rear guard", DOC, SUP, ['d_sed1', 'd_sed2'])
    r.el('unit', 'Ewell’s rear guard.', "Johnson (Ewell's corps): his division constituted the rear guard of the whole army on Jul 5, under the orders of General Ewell; Gordon (Early's division) was rear guard near Fairfield in the afternoon of Jul 5; Sedgwick does not name the corps", DOC, PART, ['d_john', 'd_gordon'], note="two Confederate reports of Ewell's corps place a rear guard at Fairfield on Jul 5; Sedgwick names no unit")
    return r


def T3_178():
    r = R('T3-178', tags='W-RET')
    r.cite_re('lee_imb', 2, r"the trains, with such of the wounded as could bear removal, were ordered to Williamsport on July 4, part moving through Cashtown and Greencastle, escorted by General Imboden, and the remainder by the Fairfield road", expect='R426')
    r.cite_re('guild', 2, r"on the evening of the 4th, our ambulance trains t.{1,4}k up their line of march by two routes", expect='R427')
    r.cite_re('pend1', 2, r"were detailed to report to General Imboden, at Cashtown, and aid in guarding the main wagon train back to Williamsport", expect='R428')
    r.cite_re('pend2', 2, r"the batteries accompanying General Imboden arrived with the train at Williamsport late on the 5th", expect='R428')
    imb(r, 'b4pm', ['About 4 P. M. the head of the column was put in motion near Cashtown, and began the ascent of the mountain in the direction of Chambersburg. I remained at Cashtown'], 423)
    imb(r, 'bdawn', ['It was found from the position of the head of the column west of the mountain at dawn of the 5th'], 423)
    imb(r, 'bdark', ['After dark I set out from Cashtown to gain the head of the column during the night'], 424)
    imb(r, 'b9', ['It was apparent by 9 o\'clock that the wagons, ambulances, and wounded could not be collected and made ready to move till late in the afternoon'], 422)
    imb(r, 'bwm', ['nearly the whole of the immense train reached Williamsport on the afternoon of the 5th'], 425)
    s_20 = r.look_lib('Imboden or the train leaving Cashtown about 20:00 (8 p.m.) on Jul 5', r"Imboden.{0,300}(8\s*(p\.?\s*m|o.clock)|eight\s+o.clock|20:00)", read='no hit that places a departure of Imboden from Cashtown on the evening of Jul 5; the hits for Imboden near an eight-oclock hour are about other days (the Hagerstown road of Jul 6 and the pontoons of Jul 9)')
    r.el('time', 'Jul 5 ~20:00 NIGHT', "Lee: the trains were ordered to Williamsport on Jul 4, part through Cashtown and Greencastle under Imboden; Guild: the ambulance trains took up their march on the evening of the 4th; Pendleton: the batteries with Imboden reached Williamsport with the train late on the 5th", DOC, CONF, ['d_lee_imb', 'd_guild', 'd_pend2'], scenario=['A', 'B'], search=[s_20], note="the row's evening of Jul 5 has no support in the reports read; Lee, Guild and Pendleton put the departure on Jul 4 (Imboden's memoir, carried in the element of the action: head of the column about 16:00 of Jul 4, he himself after dark, the rear at Cashtown at dawn of the 5th)")
    r.el('place', 'Cashtown', 'Imboden: the head of the column was put in motion near Cashtown; Pendleton: batteries ordered to report to Imboden at Cashtown on Jul 4', DOC, SUP, ['d_pend1', 'd_b4pm'])
    r.el('unit', 'Imboden', 'Lee: the trains escorted by General Imboden; Imboden: he remained at Cashtown giving directions, then set out after dark to gain the head of the column', DOC, SUP, ['d_lee_imb', 'd_b4pm'])
    r.el('action', 'Leaves per one account', "Imboden's account (Battles and Leaders, 1888): the head of the column moved at about 4 p. m. of Jul 4; he set out after dark; the head was at Greencastle at daybreak of the 5th and nearly the whole train reached Williamsport on the afternoon of the 5th", INF, CONF, ['d_b4pm', 'd_bdark', 'd_bdawn', 'd_bwm'], scenario=['A', 'B'], note="the account that 'one account' may mean is not named by the plan; Imboden's memoir gives Jul 4 for the start and dawn of Jul 5 for the rear of the column at Cashtown")
    r.el('plan note', 'Conflict with the Jul 4 | evening departure above.', "The plan marks the conflict with the Jul 4 evening departure of the row above; Guild: the trains left on the evening of the 4th; Lee: ordered to Williamsport on Jul 4", DOC, CONF, ['d_guild', 'd_lee_imb'], scenario=['A', 'B'])
    r.el('action', '(train assembly took until | the late afternoon).', 'Imboden: it was apparent by 9 o\'clock that the wagons, ambulances and wounded could not be made ready to move till late in the afternoon (of Jul 4)', INF, PART, ['d_b9', 'd_b4pm'], note="the late afternoon of the assembly is in Imboden's memoir for Jul 4; the row places it before a Jul 5 departure")
    return r


def T3_179():
    r = R('T3-179', tags='')
    r.cite_re('lee_rain', 2, r"A heavy rain continued throughout the night, and so much impeded its progress that Ewell.s corps, which brought up the rear, did not leave Gettysburg until late in the forenoon of the following day", expect='R426')
    r.cite_re('lee_herb', 2, r"we arrived at Hagerstown in the afternoon of the .{1,4} and morning of July 7", expect='R426')
    imb(r, 'bnight', ['The storm continued, and the darkness was appalling'], 424)
    imb(r, 'bcamps', ['there were few camp-fires, and the weary soldiers were lying in groups'], 420)
    s_d = r.look_lib('unit-level data of the night marches, camps, fires and burials on the roads of the retreat of Jul 5', r"(burie[ds]|burial).{0,200}(on the march|along the road|retreat)|camp.?fires.{0,200}(retreat|march)", read="read the hits: burials of a few who died on the march (Imboden, B&L p. 425) and burials of soldiers of the Union army; no hit gives a unit's night march, camp or fires on Jul 5 on the retreat roads")
    r.el('time', 'Jul 5 night NIGHT', 'Lee: the night of Jul 4 to 5 under heavy rain; Ewell left Gettysburg late in the forenoon of Jul 5; the army arrived at Hagerstown on the afternoon of Jul 6 and the morning of Jul 7', DOC, PART, ['d_lee_rain', 'd_lee_herb'], note="Lee's night of rain and march is the night of Jul 4 to 5; the night of Jul 5 to 6 is not described")
    r.el('place', 'Retreat roads, Hagerstown | and Williamsport roads', 'Lee: the retreat by the Fairfield road; the arrival at Hagerstown and Williamsport', DOC, PART, ['d_lee_rain', 'd_lee_herb'])
    r.el('unit', 'Lee’s army and train', "Lee: the army and the trains of the wounded under General Imboden", DOC, SUP, ['d_lee_rain', 'd_lee_herb'])
    r.el('action', 'Night marches in rain and | mud, camps, fires and | burials en route: only | broad outlines; no unit- | level data.', "Imboden (memoir): the storm continued and the darkness was appalling during the night march of the train; Lee: heavy rain impeded the army; no report read gives camps, fires or burials by unit", INF, PART, ['d_lee_rain', 'd_bnight'], search=[s_d], note="the plan states the gap itself: it stays a marked gap")
    r.notclaimed('Source: Hill, Longstreet, | Ewell, Imboden narratives; | regimental histories. | (none: gap)', "the plan's list of the sources it expects to find: leads, not citations")
    return r


def T3_181():
    r = R('T3-181', tags='W-IMB')
    r.cite_re('lee_wm', 2, r"reaching \S+ on the \S+ but were unable to cross the Potomac on account of the high stage of water", expect='R426')
    r.cite_re('lee_rep', 2, r"Here they were attacked by a strong force of cavalry and artillery, which was gallantly repulsed by General Imboden", expect='R426')
    r.cite_re('buf', 1, r"July 6, the whole division \(the reserve brigade having joined the night before\) marched at 4 a\. m\. toward Williamsport, to destroy the enemy.s trains", expect='R337')
    r.cite_re('stu', 2, r"He informed me of Imboden.s arrival at Williamsport", expect='R565')
    imb(r, 'bwag', ['dismounted my own command to support them — and ordered as many of the wagoners to be formed as could be armed with the guns of the wounded that we had brought from Gettysburg'], 426)
    imb(r, 'bwounded', ['Colonel J. L. Black of South Carolina, Captain J. F. Hart commanding a battery from', 'the same State, Colonel William R. Aylett of Virginia, and other wounded officers'], 426)
    imb(r, 'bearly', ['Early on the morning of the 6th I received intelligence of the approach from Frederick of a large body of cavalry'], 426)
    imb(r, 'b130', ['The enemy appeared in our front about half -past one o\'clock on both the Hagerstown and Boonsboro\' roads, and the fight began'], 427)
    imb(r, 'b700', ['By noon about 700 wagoners were organized into companies of 100 each and officered by wounded line-officers and commissaries and quartermasters'], 427)
    imb(r, 'bguns', ['These 17 guns and McClanahan\'s 6 guns gave us 23 pieces in all for the defense of the trains'], 423)
    s_j = r.look('Jones (W. E. Jones) at Williamsport on Jul 6', r"jones.{0,300}(williamsport|imboden).{0,200}(july 6|6th|sixth)|(july 6|6th).{0,300}jones.{0,200}williamsport", read="read the 4 hits: Jones' Cross-Roads (a place near Funkstown) in the daily itineraries of Jul 14 and in two regimental reports, and the list of the actions of Jul 5 to 8; none puts General Jones in the fight at Williamsport on Jul 6")
    r.el('time', 'Jul 6', "Buford: on July 6 his division marched at 4 a. m. toward Williamsport and at about 5 p. m. found the enemy's pickets near St. James' College; Lee: the trains reached Williamsport and were attacked there", DOC, SUP, ['d_buf', 'd_lee_wm', 'd_lee_rep'], note="Lee's date reads 'the 0th' in the scan; Buford's date of Jul 6 is explicit. The hour differs by account: Imboden (memoir) has the enemy in front about half-past one (carried in T3-186)")
    r.el('place', 'Williamsport', 'Lee: the trains reached Williamsport and were attacked there', DOC, SUP, ['d_lee_wm', 'd_lee_rep'])
    r.el('unit', 'Imboden (battery plus | wounded who could fire);', "Imboden (memoir): he posted his guns and dismounted his command; as many of the wagoners as could be armed with the guns of the wounded were formed (about 700 by noon) with wounded officers (Black, Hart, Aylett), and 23 pieces defended the trains; Lee: Imboden's command was strengthened by several batteries and two regiments of infantry", INF, SUP, ['d_bwag', 'd_bwounded', 'd_b700', 'd_bguns', 'd_lee_rep'], note="'battery plus wounded who could fire' is a short form of the memoir's guns, 700 wagoners armed with the muskets of the wounded, and wounded officers: the memoir is one witness; Lee's report states the repulse and the added batteries")
    r.el('unit', 'Jones', "Stuart: General Jones, whose capture had been reported, came from the direction of Williamsport, whither he had gone with the part of the train that escaped, and informed him of Imboden's arrival at Williamsport; no passage read puts Jones in the fight at Williamsport on Jul 6", DOC, PART, ['d_stu'], search=[s_j])
    r.el('action', 'The flooded Potomac traps | the train;', 'Lee: the trains reached Williamsport but were unable to cross the Potomac on account of the high stage of water', DOC, SUP, ['d_lee_wm'])
    r.el('action', 'defense is | mounted.', "Imboden (memoir): he dismounted his own command to support the guns and moved the 18th Virginia Cavalry and the 62d Virginia Mounted Infantry to the right; a defence on foot with some mounted regiments, not a mounted defence", INF, CONF, ['d_bwag'], note="the row says the defence is mounted; the one account read says the command was dismounted at the guns")
    return r


def T3_182():
    r = R('T3-182', tags='STATECOLLEGE; W-GC; | W-BOON')
    r.cite_re('lee_wm', 2, r"unable to cross the Potomac on account of the high stage of water", expect='R426')
    r.cite_re('lee_unf', 2, r"the rains that had prevailed almost without intermission since our entrance into Maryland, and greatly interfered with our movements, had made the Potomac.{0,60}unfordable", expect='R426')
    r.cite_re('lee_13', 2, r"By the 13th, the river at Williamsport, though still dee.{1,3}, was fordable", expect='R426')
    imb(r, 'bflood', ['the tremendous rains had raised the river more than ten feet above the fording stage'], 425)
    r.cite_re('lee_8', 2, r"On July 8.{0,4} the enemy.s cavalry advanced toward Hagerstown, but was repulsed by General Stuart, and pursued as far as Boonsborough", expect='R426')
    s_15 = r.look_lib('a stage of the Potomac above 15 ft and fording impossible until about Jul 12', r"(15|fifteen)\s+feet.{0,200}(Potomac|river|ford)|(Potomac|river).{0,200}(15|fifteen)\s+feet", read="read the 4 hits: a man who fell fifteen feet into a river (Oates), and a landslide that raised the bed of the La Plata River twelve or fifteen feet (a newspaper of Sep 1863); neither is the Potomac of Jul 1863; no held text gives a stage of 15 ft")
    s_mud = r.look('mud on all roads through Jul 8 and the cavalry fight of Boonsborough dismounted in mud', r"(mud|muddy|wretched roads|bad condition).{0,300}(boonsboro|dismount)|(boonsboro|dismount).{0,300}(mud|muddy)", read="read the 1 hit: a Union regiment marching through mud and rain to Frederick on Jul 8 (infantry); it says nothing of the cavalry fight of Boonsborough")
    r.el('time', 'Jul 6', "Lee: the trains reached Williamsport on the '0th' (a damaged figure in the scan) and could not cross the Potomac on account of the high stage of water", DOC, PART, ['d_lee_wm'], note='the date figure of the scan is damaged; Buford (T3-181) dates the fight at Williamsport to Jul 6')
    r.el('place', 'Williamsport', 'Lee: the Potomac at Williamsport', DOC, SUP, ['d_lee_wm', 'd_lee_13'])
    r.el('unit', 'Potomac River', 'Lee: the Potomac was unfordable from the rains', DOC, SUP, ['d_lee_unf'])
    r.el('action', 'In flood', 'Lee: the rains had made the Potomac unfordable; the high stage of water', DOC, SUP, ['d_lee_unf', 'd_lee_wm'])
    r.el('action', '(Potomac above | 15 ft);', "Imboden (memoir): the tremendous rains had raised the river more than ten feet above the fording stage; no report or held text gives 15 ft", INF, CONF, ['d_bflood'], search=[s_15], note="a gauge of 15 ft against 'more than ten feet above the fording stage': different measures, one witness each or none; neither is carried as a default")
    r.el('action', 'fording impossible | until about Jul 12;', "Lee: unfordable after the rains; by the 13th the river at Williamsport, though still deep, was fordable", DOC, CONF, ['d_lee_unf', 'd_lee_13'], note="Lee has the river fordable by the 13th (the army crossed the night of Jul 13); the row has about Jul 12; the days between are not given by any report read")
    r.el('action', 'heavy rains; mud on all roads', "Lee: rains almost without intermission since the entrance into Maryland, greatly interfering with the movements", DOC, PART, ['d_lee_unf'], search=[s_mud], note="'mud on all roads' is not stated by Lee")
    r.el('action', 'through Jul 8 (Boonsboro | fought dismounted in | mud).', "Lee: on July 8 the enemy's cavalry advanced toward Hagerstown and was pursued as far as Boonsborough; 'mud' and 'dismounted' are in no passage read of Lee", DOC, PART, ['d_lee_8'], search=[s_mud])
    return r


ROWS = [T3_173, T3_176, T3_177, T3_178, T3_179, T3_181, T3_182]
