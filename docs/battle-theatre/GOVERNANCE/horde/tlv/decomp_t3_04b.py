"""T3 series, batch 4 part b (T3-163, 172, 174, 180, 205, 210): atomic elements of the printed rows; the old locator-only citations are re-cut (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T3_163():
    r = R('T3-163', tags='GUILD; CWN-CL')
    r.cite_re('gu_2r', 2, r"on the evening of the 4th, our ambulance trains to.{1,3}k up their line of march by two routes, guarded as well as could be by our broken-down and inefficient cavalry\. One train went by Cashtown, the other by Fairfield", expect='R427')
    r.cite_re('gu_att', 2, r"latter train was attacked by a body of the enemy.s cavalry, who destroyed many wagons and paroled the wounded private soldiers, but taking with them all of the officers who fell into their hands", expect='R427')
    r.cite_re('gu_wp', 2, r"Those who could be removed from the battle-field and infirmaries were concentrated at Williamsport, and transferred to the Virginia bank of the river, by rafts and ferry-boats, as rapidly as the swollen condition of the stream would permit", expect='R427')
    s_s = r.look("Confederate surgeons staying behind with the wounded, requisitioned vehicles and an ambulance shortage", r"surgeons.{0,200}(remain|left|stay).{0,100}(behind|with\s+the\s+wounded)|requisition.{0,100}(wagon|vehicle|carriage)", files=[decomp_t3_lib.D.OR3], read="no hit in part 2 of the Official Records")
    r.el('time', 'Jul 4 NIGHT (Guild)', 'Guild: on the evening of the 4th our ambulance trains took up their line of march by two routes', DOC, SUP, ['gu_2r'])
    r.el('place', 'Cashtown and Fairfield columns', 'Guild: one train went by Cashtown, the other by Fairfield', DOC, SUP, ['gu_2r'])
    r.el('unit', 'Confederate ambulance trains, ‘broken-down’ cavalry escort, requisitioned vehicles (inferred)', "Guild: our ambulance trains, guarded by our broken-down and inefficient cavalry; every available means of transportation was called into requisition", DOC, PART, ['gu_2r'], note="requisitioned vehicles are stated in the sentence before; the row's 'inferred' for improvised wagons stays an inference")
    r.el('action', 'Trains leave by two routes; both columns are attacked by Union cavalry (wagons destroyed, privates paroled, officers captured);', "Guild: the Fairfield train was attacked by the enemy's cavalry, who destroyed many wagons and paroled the wounded private soldiers, taking all the officers; the Cashtown train was also attacked and met with some little loss in wagons and prisoners", DOC, SUP, ['gu_2r', 'gu_att'])
    r.el('action', 'wounded concentrate at Williamsport and cross the swollen Potomac by raft and ferry.', 'Guild: those who could be removed were concentrated at Williamsport, and transferred to the Virginia bank of the river by rafts and ferry-boats as the swollen stream would permit', DOC, SUP, ['gu_wp'])
    r.gap('action', 'Some Confederate surgeons stay behind with the wounded.', 'Some Confederate surgeons stay behind with the wounded', search=[s_s], tier=INF, note="not in the passages of Guild read for this row")
    r.gap('plan note', 'The ‘ambulance shortage’ claim is not in Guild’s own report; Confederate wagons shown as improvised (inferred).', "The ambulance shortage is not in Guild's report; the Confederate wagons are shown as improvised", search=[s_s], tier=INF, note="the plan's own flag: Guild speaks of every available means of transportation called into requisition")
    return r


def T3_172():
    r = R('T3-172', tags='HN-SPANG; W-PC; LETT')
    r.cite_re('le_tents', 1, r"the tents and other appliances, which are as necessary, were not available until Ju.{1,3} 5\. .{1,6} supply of Dr\. Brinton reached the field on the evening of July 4", expect='R016')
    r.cite_re('we_arm', 1, r"General Armistead was left, mortally wounded, within my lines", expect='R104')
    s_d = r.look("the date and place of Armistead's death in the Official Records", r"Armistead.{0,200}(died|death|expired).{0,100}(July|hospital|Spangler)", read="no hit in the held text")
    r.el('time', 'Jul 5 morning', "Letterman: the tents and other appliances were not available until July 5; Armistead's death is not dated in the reports", DOC, CONF, ['le_tents', 'we_arm'], scenario=['Jul 4 (NPS)', 'Jul 5 (row)'], search=[s_d], note="two readings of the date of his death are carried (the day after his wounding, Jul 4; two days after, Jul 5); none chosen")
    r.el('place', 'Spangler farm summer kitchen', "Webb: General Armistead was left, mortally wounded, within my lines; the Spangler farm and its summer kitchen are not in the passage", DOC, PART, ['we_arm'], search=[s_d])
    r.el('unit', 'Brig. Gen. Lewis Armistead', 'Webb: General Armistead was left, mortally wounded, within my lines', DOC, SUP, ['we_arm'])
    r.el('action', 'Dies.', "Armistead was mortally wounded and left within Webb's lines; his death is not described in the reports read", DOC, PART, ['we_arm'], search=[s_d])
    r.el('action', 'Tents and equipment arrive on the field the same day.', "Letterman: the tents and other appliances were not available until July 5; the supply of Dr. Brinton reached the field on the evening of July 4", DOC, SUP, ['le_tents'])
    r.el('plan note', 'Wikipedia: died two days after Jul 3.', "The date of his death is two days after Jul 3 on a secondary page and the day after his wounding on another; no report states it", DOC, CONF, ['we_arm'], scenario=['Jul 4 (NPS)', 'Jul 5 (row)'], note='carried, none chosen')
    return r


def T3_174():
    r = R('T3-174', tags='W-FF')
    r.cite_re('st_jm', 2, r"whose two brigades \(his own and .{1,8}\) were now on .{1,4} right, near Fairfield, Pa\., that it was essentially .{1,10} for him to hold the Jack Mountain passes", expect='R565')
    s_r = r.look("Jones guarding the rear at Fairfield Gap in a heavy rainstorm on Jul 5", r"(rain|rainstorm|storm).{0,200}(Fairfield|Jones).{0,200}(rear|guard)", files=[decomp_t3_lib.D.OR3], read="4 hits, all read: Lee (Jan 1864): an unimportant demonstration upon our rear in the afternoon near Fairfield, part of the train moving through Fairfield; a division report: falling back by Fairfield on the night of the 4th, bivouacking on the night of the 5th after a most wearisome march in mud and rain 2 miles west of Fairfield; a regiment's report of the night of Jul 4 with the 11th regiment ordered to Fairfield; one report of the pursuit by Union cavalry. None says that Jones guarded the rear at Fairfield Gap in a heavy rainstorm on Jul 5")
    r.el('time', 'Jul 5 morning-afternoon', "Stuart: Robertson's two brigades (his own and Jones') were on the right near Fairfield and were to hold the Jack Mountain passes; the hour of Jul 5 is not in the passage", DOC, PART, ['st_jm'], search=[s_r])
    r.el('place', 'Fairfield Gap', 'Stuart: near Fairfield, the Jack Mountain passes', DOC, PART, ['st_jm'], note='Fairfield Gap is not named')
    r.el('unit', 'Jones', "Stuart: Robertson's two brigades (his own and Jones')", DOC, SUP, ['st_jm'])
    r.el('action', 'Guards the rear in a heavy rainstorm.', "Stuart: it was essentially necessary for Robertson to hold the Jack Mountain passes; the rainstorm is not in the passage", DOC, PART, ['st_jm'], search=[s_r])
    return r


def T3_180():
    r = R('T3-180', tags='W-RET; W-WMP; CWN-STU')
    r.cite_re('ki_snyder', 1, r"Captains Snyder, Dahlgren, and Chauncy, the first killed, the last two wounded, leading a daring charge through the streets of Hagerstown", expect='R359')
    r.cite_re('st_ive', 2, r"A small body of infantry, under Brigadier-.{1,6}eral Iverson.{1,3} also held the north edge of the town, aided by the c.{1,3}valry of Robertson and Chamb.{1,6}", expect='R565')
    s_m = r.look("Meade shifting toward Middletown by noon on Jul 6", r"Middletown.{0,200}(noon|July\s+6|6th)", files=[decomp_t3_lib.D.OR1], read="11 hits, all read: regimental and corps itineraries of the marches through Middletown on Jul 7 to 9 (the army at Middletown on Jul 8 at about 4 p. m., on Jul 9 beyond it) and of the march of Jun 28 to 29; none has Meade's headquarters shifting toward Middletown by noon on Jul 6")
    r.el('time', 'Jul 6 morning', 'Kilpatrick and Stuart report the fight at Hagerstown of Jul 6 without an hour in these passages', DOC, PART, ['ki_snyder', 'st_ive'], note="the morning is not stated in the passages quoted")
    r.el('place', 'Hagerstown', "Kilpatrick: a daring charge through the streets of Hagerstown; Stuart: Iverson's infantry held the north edge of the town", DOC, SUP, ['ki_snyder', 'st_ive'])
    r.el('unit', 'Kilpatrick vs Iverson’s infantry and Stuart', "Kilpatrick's division; Stuart: a small body of infantry under Brigadier-General Iverson aided by the cavalry of Robertson and Chambliss", DOC, SUP, ['ki_snyder', 'st_ive'])
    r.el('action', 'Kilpatrick is driven back (house-to-house fighting);', "Kilpatrick: a daring charge through the streets of Hagerstown (Captain Snyder killed); Stuart: the enemy's dismounted skirmishers fought from street to street; Kilpatrick was later forced back toward Williamsport (the record's reading of his report)", DOC, PART, ['ki_snyder', 'st_ive'], note="the driving back is in the report of Kilpatrick (p. 995) and is not quoted here beyond the charge")
    r.el('action', 'Meade shifts toward Middletown by noon.', "Meade's dispatch of Jul 6 (2 p. m., Gettysburg) resumed the movement to Middletown; the itinerary has headquarters at Frederick on Jul 7 and Middletown on Jul 8; 'by noon' on Jul 6 is not supported", DOC, CONF, ['st_ive'], scenario=['row', 'OR'], search=[s_m], note="the row's Meade clause conflicts with the itinerary; carried")
    return r


def T3_205():
    r = R('T3-205', tags='W-WMP; W-RET; W-PET; ABT-FW; ECW-WEBER; MI-BRIG')
    r.cite_re('ki_730', 1, r"came up with the rear guard of the enemy at 7\.30 a\. m\., at a point 2 miles distant from Falling .{1,3}aters\. We pressed on, driving them before us, capturing many prisoners and one gun\. When within a mile and a half of Falling .{1,3}aters, the enemy was found in large force, drawn up in line of battle", expect='R359')
    r.cite_re('ki_weber', 1, r"This charge, led by Major Weber, was the most gallant ever made", expect='R359')
    r.cite_re('bu_500', 1, r"over 500 prisoners, and about 300 muskets", expect='R')
    r.cite_re('le_pet', 2, r"Brigadier-General Pettigrew, an officer of great merit and promise, was mortally wounded in the encounter", expect='R426')
    s_p = r.look("Custer wanting skirmishers while Kilpatrick ordered a mounted charge uphill, Pettigrew shot in the abdomen by a Michigan cavalryman, and a Michigan site's 125 killed and 1,500 prisoners", r"Pettigrew.{0,200}(abdomen|stomach|bowels)|1,500\s+prisoners.{0,200}(Falling|three\s+flags)", read="no hit in the held text")
    r.el('time', 'Jul 14 morning', "Kilpatrick: I came up with the rear guard of the enemy at 7.30 a. m. at a point 2 miles from Falling Waters", DOC, SUP, ['ki_730'])
    r.el('place', 'About 1.5 mi from Falling Waters', "Kilpatrick: when within a mile and a half of Falling Waters, the enemy was found in large force, drawn up in line of battle", DOC, SUP, ['ki_730'])
    r.el('unit', 'Kilpatrick, Buford vs Heth’s rear guard (Pettigrew’s brigade with Archer’s);', "Kilpatrick came up with the rear guard of the enemy; Buford reports the prisoners; Lee: Brigadier-General Pettigrew was mortally wounded in the encounter", DOC, PART, ['ki_730', 'bu_500', 'le_pet'], note="Heth's rear guard and Archer's brigade are in other passages")
    r.el('unit', 'Cos. B and F, 6th Mich (Maj. Peter Weber, killed); 1st Mich and 8th NY (Gamble’s bde)', "Kilpatrick: this charge, led by Major Weber, was the most gallant ever made", DOC, PART, ['ki_weber'], note="the companies, the 1st Michigan and the 8th New York are in other passages")
    r.el('action', 'Custer wants skirmishers but Kilpatrick orders a mounted charge uphill against entrenched men; Weber is killed;', "Kilpatrick: the enemy found drawn up in line of battle on the crest of a hill; this charge, led by Major Weber, was the most gallant ever made; Custer's wish for skirmishers is not in the passages", DOC, PART, ['ki_730', 'ki_weber'], search=[s_p])
    r.el('action', 'Pettigrew is shot in the abdomen by a Michigan cavalryman (dies Jul 17 at Bunker Hill);', "Lee: Brigadier-General Pettigrew was mortally wounded in the encounter; he survived his removal to Virginia only a few days; the abdomen, the Michigan cavalryman and Bunker Hill are not in the passage", DOC, PART, ['le_pet'], search=[s_p])
    r.el('action', '1st Mich and 8th NY help throw back Heth’s counterattack; Buford arrives later; last of Heth across about noon.', "Heth's counter-attack and the hour of the crossing are in other passages (the record has the last across about 13:00)", DOC, CONF, ['ki_730'], scenario=['row', 'OR'], note="about noon (row) against about 13:00 (the record's reading of the reports); carried")
    r.el('count', 'Prisoners: over 500 (W- WMP; ABT-FW) vs 1,000-2,000 (W-RET); a Michigan site claims 125 killed, 1,500 prisoners, 3 flags (unsupported elsewhere).', "Buford: over 500 prisoners and about 300 muskets; the values of 1,000 to 2,000 and of 1,500 are secondary", DOC, CONF, ['bu_500'], scenario=['A', 'B'], search=[s_p], note="over 500 (Buford) against 1,000 to 2,000 and 1,500 (secondary pages); carried")
    return r


def T3_210():
    r = R('T3-210', tags='W-RET; W-PET')
    r.cite_re('it_17', 1, r"July 17\. .{1,3} The Third Corps moved from near Sandy Hook, crossed the Potomac at Harper.s Ferry, and proceeded to a point 3 miles south of the Ferry; the Fifth Corps moved from near Berlin to Lovettsville, crossing the Potomac at Berlin", expect='R007')
    r.reuse('le_pet')
    s_b = r.look("Pettigrew dying at Bunker Hill on Jul 17", r"Pettigrew.{0,200}(died|death).{0,100}(Bunker\s+Hill|July\s+17)", read="no hit in the held text")
    r.el('time', 'Jul 17-18', "Itinerary: on Jul 17 the Third Corps crossed the Potomac at Harper's Ferry and the Fifth Corps at Berlin", DOC, PART, ['it_17'], note='Jul 17 is stated; Jul 18 is not in the passage')
    r.el('place', 'Harpers Ferry and Berlin', "Itinerary: the Third Corps crossed at Harper's Ferry; the Fifth Corps crossed the Potomac at Berlin", DOC, SUP, ['it_17'])
    r.el('unit', 'Union army', 'The Third and Fifth Corps and the cavalry divisions of the Army of the Potomac', DOC, PART, ['it_17'])
    r.el('action', 'Crosses the Potomac.', "Itinerary: the Third Corps crossed the Potomac at Harper's Ferry; the Fifth Corps crossed the Potomac at Berlin", DOC, SUP, ['it_17'])
    r.el('action', 'Pettigrew dies at Bunker Hill on Jul 17.', "Lee: Pettigrew survived his removal to Virginia only a few days; the date and Bunker Hill are not in the Official Records", DOC, PART, ['le_pet'], search=[s_b], note="a state agency page (not held) is the source of Jul 17")
    return r


ROWS = [T3_163, T3_172, T3_174, T3_180, T3_205, T3_210]
