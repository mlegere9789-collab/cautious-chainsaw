"""Batch 2: 14 timeline rows of the march / arrival kind whose shard record already holds two or more documented, supported sub-claims, cut by hand into atomic elements
(DEC-TLV-ELEMENTS). Chosen by the rule in the README (partially_supported, at least one documented/supported sub-claim, at most two other sub-claims, no scenario, arrival or
march words, tier documented, row shorter than 460 characters)."""
from decomp_lib import R

DOC, INF, X, SUP = 'documented', 'inferred', 'unsupported', 'supported'


def T1_174():
    r = R('T1-174', tags='ART-Wheeler')
    r.el('time', 'Jul 1 afternoon-evening', 'Wheeler marched from Emmitsburg with the Second Division (Steinwehr) on Jul 1 and was ordered to move forward at double-quick when about 5 miles from Gettysburg', base=1, note="the passage dates the march to Jul 1; the hours of the row's window are not printed (Wheeler p.752)")
    r.el('place', 'Through town, then Cemetery Hill', 'On arrival he took position on the right of the town, then moved through the town to the front to support Dilger\'s battery; he later moved through the town and was assigned a position on Cemetery Hill', DOC, SUP, ['w_arr', 'w_dil', 'w_hill'])
    r.el('unit', 'Wheeler’s 13th NY Battery (3-inch guns)', "Hunt lists Wheeler's Thirteenth New York (three 3-inch) among Osborn's batteries of the Eleventh Corps", base=4, tier=DOC, support='conflict', note="Hunt p.232 gives three 3-inch guns, Osborn p.747 four: a count conflict not carried as a scenario by the record")
    r.el('action', 'Moves through town supporting Dilger,', "On arrival he took position on the right of the town, then moved through the town to the front to support Dilger's battery and took up position on Dilger's right", base=2)
    r.el('action', 'then goes into position on Cemetery Hill', 'He later moved through the town and was assigned a position on Cemetery Hill on the left wing of the corps batteries', base=3)
    r.el('plan note', 'Exact times not given; on Jul 2 it fires from ≈14:00', 'On Jul 2 the battery threw a few shells at the rebel train in the morning, and at about 2 p.m. replied to the rebel batteries that opened along the front and on the right', base=5)
    return r


def T3_068():
    r = R('T3-068', tags='HN')
    r.el('time', 'Jul 3 12:00', "On Jul 3 Merritt's Reserve Brigade marched at about 12 m. to attack the enemy's right and rear", DOC, 'partial', ['c1'], note="'12 m.' is noon or twelve miles in the report's usage: ambiguous; no second source gives an hour")
    r.el('place', 'Emmitsburg', "Merritt's brigade was ordered up from Emmitsburg to the field on Jul 3 (Pleasonton)", base=2)
    r.el('unit', 'Merritt’s column', "Merritt's Reserve Brigade", base=1, tier=DOC, support=SUP)
    r.el('action', 'Leaves for the battlefield.', "Merritt's Reserve Brigade marched on Jul 3 to attack the enemy's right and rear; the brigade was ordered up from Emmitsburg to the field", DOC, SUP, ['c1', 'c2'])
    return r


def T3_206():
    r = R('T3-206', tags='CARTER')
    r.el('time', 'Jul 14', 'The troops crossed the Falling Waters bridge until 1 p.m. on the 14th (Lee p.303); Rodes sends Carter\'s artillery to cross there', DOC, SUP, ['c2', 'c3'], note="Carter's own report carries no date; the date is from Lee's report, which does not mention Carter")
    r.el('place', 'Falling Waters', "Carter's battalion took position at Falling Waters", base=1)
    r.el('unit', 'Carter’s battalion (CS)', "Carter's battalion", base=1)
    r.el('action', 'Covers the pontoon crossing and fires at sharpshooters.', "Carter's battalion took position at Falling Waters to cover the crossing on the pontoon bridge and fired a few rounds at the enemy's line of sharpshooters", base=1)
    r.gap('plan note', 'Hour not given.', "The hour is not given", note="the plan's own note; Rodes sends Carter off 'early in the afternoon' on a day he dates differently")
    return r


def T1_009():
    r = R('T1-009', tags='ABT-Early')
    r.gap('time', 'Jun 26 midday', 'The retreat is at midday on Jun 26', note="Jacobs puts the Rebels in force at about 3 p.m.; no held text says midday")
    r.el('place', 'Marsh Creek, Knoxlyn / Wisler Ridge', 'The regiment halted and was driven from the Chambersburg pike at Marsh Creek, where a shot or two was fired and pickets were lost', base=3, tier=DOC, support='partial', note="Knoxlyn and Wisler Ridge are not in the passages")
    r.el('unit', 'Jennings’ militia; Bell’s cavalry vs White’s battalion', "The militia moved a short distance out the Cashtown road and fled on the first approach of White's cavalry", base=1, tier=DOC, support='partial', note="Jennings and Bell's cavalry are not named in this passage")
    r.el('action', 'Militia picket Marsh Creek and camp in a clover field,', 'The regiment halted about three miles west, camped and threw out pickets; at about 3 p.m. the Rebels in force appeared and captured nearly all the pickets, 40 in number', DOC, 'partial', ['jac_3mi', 'jac_3pm'], note="the camp is stated; 'in a clover field' is not")
    r.el('action', 'then retreat when White’s cavalry is sighted ≈2 mi off', "The militia fled on the first approach of White's cavalry; Colonel Jennings divided the regiment into three squads to look like a large body", base=1, tier=DOC, support='partial', cites=['jac_squads'], note="'about 2 miles off' is not in the passages")
    return r


def T2_078():
    r = R('T2-078', tags='SS-NY')
    r.gap('time', 'Jul 2 09:00', 'Smith\'s battery arrives at 09:00', note='no held report gives the hour')
    r.el('place', 'Devil’s Den area', "Smith placed two sections on a hill near the Devil's Cave, one section with caissons 150 yards in the rear", base=2)
    r.el('unit', 'Smith’s 4th New York Battery (six 10-pdr Parrotts, 135 men)', "Smith's battery (Fourth New York, six 10-pounders) on the extreme left (Hunt)", base=1, tier=DOC, support='partial', note="'Parrotts' and '135 men' are not in the passage")
    r.gap('action', 'Arrives.', "The battery arrives")
    r.gap('action', 'Four guns are placed above Devil’s Den at 14:00 (see below).', "Four guns are placed above Devil's Den at 14:00")
    r.gap('plan note', 'Piece type per monument; counts of guns captured vary.', 'The piece type is per the monument; the counts of guns captured vary', note="the plan's own note; the monument is not held")
    return r


def T2_131():
    r = R('T2-131', tags='CWN-9MA; STONE-RES')
    r.el('time', 'Jul 2 ~16:00', 'At 4 o\'clock Phillips was ordered into action', base=1)
    r.gap('place', 'Peach Orchard', 'The battery is at the Peach Orchard')
    r.el('unit', 'Phillips’s 5th Massachusetts Battery', 'Phillips (his own report)', DOC, SUP, ['ph_4'])
    r.el('action', 'Arrives about 16:00.', 'At 4 o\'clock Phillips was ordered into action', base=1)
    r.gap('action', 'Only three guns are usable east of Plum Run;', 'Only three guns are usable east of Plum Run')
    r.el('action', 'Phillips drags one piece away after his five-horse limber team is shot.', 'The horses on the left piece were shot before limbering and the piece was brought off by hand, leaving the limber', base=2, tier=DOC, support='partial', note="a piece brought off by hand after the horses were shot; 'five-horse' and 'Phillips drags' are not in the passage")
    r.el('plan note', 'Civil War News calls the battery Napoleons; the Stone Sentinels order of battle gives 3-inch rifles (conflict).', 'The battery is Napoleons (CWN) or 3-inch rifles (Stone Sentinels)', INF, 'conflict', [], note='two leads; the OR27 pieces are not read here')
    return r


def T2_035():
    r = R('T2-035', tags='W-STU; ABT-CAV; STUART')
    r.el('time', 'Jul 1 evening to night [NIGHT]', 'During the night Stuart received a dispatch from General Lee that the army was at Gettysburg, and started himself that night', base=2)
    r.el('place', 'Carlisle, then the road to Gettysburg', 'At Carlisle Stuart was forced to shell the place; his advance reached Gettysburg on Jul 2', DOC, SUP, ['s_shell', 's_jul2'])
    r.el('unit', 'Stuart’s three brigades (Hampton, F. Lee, ... Chambliss)', "The three brigades were Hampton's, Fitz Lee's and Chambliss's", INF, X, (), note="Stuart's report names the movement, not the three brigades in this passage")
    r.el('action', 'Stuart is at Carlisle (shelled the town, burned ... the barracks), receives word that the army is at Gettysburg and marches for it overnight.', 'At Carlisle Stuart shelled the place; only the United States cavalry barracks were burned, by his order; during the night he received a dispatch from General Lee that the army was at Gettysburg and started that night', DOC, SUP, ['s_shell', 's_night'])
    r.gap('plan note', 'Departure hour from Carlisle and route timing: ... not found.', 'The departure hour from Carlisle and the route timing', note="the plan's own admission: not found")
    r.gap('plan note', 'Arrival at Lee conflicts (see Jul 2 12:00 row).', "The arrival at Lee's headquarters conflicts between sources", note='carried by the Jul 2 12:00 row')
    return r


def T2_171():
    r = R('T2-171', tags='ABT-WF1; ABT-WF3; W- D2; HN-SPG')
    r.gap('time', 'Jul 2 ~18:00', 'The fight is about 18:00')
    r.gap('place', 'Wheatfield', 'The place is the Wheatfield', note="the cited passages do not name it")
    r.el('unit', 'Caldwell: Cross (5th NH, anchored on the stone wall at the east edge), Kelly (Irish Brigade), Zook, Brooke', "Caldwell: two of his brigade commanders, Brigadier-General Zook and Colonel Cross, of the Fifth New Hampshire Volunteers, fell mortally wounded", DOC, 'partial', ['ca_zook'], note="names Zook and Cross; Kelly, Brooke and the stone wall are not in the passage")
    r.gap('action', 'Zook and Kelly drive Kershaw off Stony Hill; Cross regains the east end.', 'Zook and Kelly drive Kershaw off Stony Hill; Cross regains the east end')
    r.cite_re('semmes', 2, r"Generals Pender and Semmes died after their removal to Virginia", expect='Lee')
    r.el('action', 'Cross and Zook mortally wounded; Semmes mortally wounded.', 'Zook and Colonel Cross fell mortally wounded (Caldwell); General Semmes died after his removal to Virginia (Lee)', DOC, SUP, ['ca_zook', 'semmes'], note="Longstreet says Semmes severely wounded; Lee says he died")
    r.gap('action', 'Wheat trampled.', 'The wheat is trampled')
    r.gap('plan note', 'Zook examined and Cross died at the Granite Schoolhouse hospital (II Corps).', 'Zook was examined and Cross died at the Granite Schoolhouse hospital (II Corps)')
    return r


def T2_181():
    r = R('T2-181', tags='HMDB13997; GD219')
    r.gap('time', 'Jul 2 ~18:30', 'The line is thin about 18:30')
    r.gap('place', 'Culp’s Hill', "Culp's Hill", note="Greene's passage names the intrenchments, not the hill")
    r.el('unit', 'Greene’s brigade (about 1,400) after the departure of Geary and Kane', "Greene: the troops were ordered from his right, leaving the intrenchments of Kane's brigade and Williams' division unoccupied", base=1, tier=DOC, support='partial', note="the strength about 1,400 is not in the passage")
    r.gap('action', 'Thin single line of about 800 yards;', 'A thin single line of about 800 yards')
    r.el('action', 'works on the lower hill left empty.', "The intrenchments of Kane's brigade and Williams' division were left unoccupied (Greene)", base=1)
    r.gap('plan note', 'Greene had only a foot or several feet between men.', 'Greene had only a foot or several feet between men')
    r.el('plan note', 'Works on the lower hill are intact but empty from 18:30 until Steuart enters them after dark.', "Johnson: Steuart's brigade, on the left, carried a line of breastworks", DOC, 'partial', ['jo_steu'], note="states that Steuart carried a line of breastworks; 'intact', '18:30' and 'after dark' are not in it")
    return r


def T2_183():
    r = R('T2-183', tags='NPS10; SS2')
    r.gap('time', 'Jul 2 ~18:30', 'The division arrives about 18:30')
    r.gap('place', 'Cemetery Ridge, Union left', 'The place is Cemetery Ridge, Union left')
    r.el('unit', 'Williams’s division (XII Corps)', "Williams: Lockwood's brigade reported on the 2d and 3d", base=1, tier=DOC, support='partial', note="names Lockwood's brigade, not the division's move")
    r.gap('action', 'Arrives from Culp’s Hill; repulses the 21st Mississippi', "The division arrives from Culp's Hill and repulses the 21st Mississippi")
    r.el('action', 'and recaptures Bigelow’s guns.', 'Hancock: by the advance of these regiments the artillery which had been left on the field in the Third Corps line was recaptured from the enemy', DOC, 'partial', ['ha_rec'], note="Hancock credits 'these regiments' (not named here) and does not name Bigelow's guns in this passage")
    r.gap('plan note', '18:00-19:00.', 'The window is 18:00-19:00')
    return r


def T2_186():
    r = R('T2-186', tags='W-D2; SS2')
    r.gap('time', 'Jul 2 ~18:30', 'The event is about 18:30')
    r.gap('place', 'Cemetery Ridge', 'The place is Cemetery Ridge')
    r.el('unit', 'Posey, Mahone', "Mahone: the brigade took no special or active part beyond that of its line of skirmishers; Posey: ordered to advance two regiments and deploy them closely as skirmishers", DOC, SUP, ['ma_skm', 'po_skm'])
    r.el('action', 'Did not join;', 'Mahone: the brigade took no special or active part in the actions beyond that which fell to the lot of its line of skirmishers', base=1)
    r.gap('action', 'Mahone refuses an order;', 'Mahone refuses an order')
    r.gap('action', 'Posey never crosses the Emmitsburg Road.', 'Posey never crosses the Emmitsburg Road', note="Posey's report has two regiments deployed as skirmishers; no passage on crossing the road")
    r.gap('plan note', 'NPS section 10 renders Posey’s name ‘Pusey’.', "NPS section 10 renders Posey's name 'Pusey'", note="a note about a modern text; not an 1863 claim")
    return r


def T2_197():
    r = R('T2-197', tags='CHAM')
    r.el('time', 'Jul 2 evening', 'At dusk Colonel Rice informed Chamberlain of the fall of Colonel Vincent', base=1)
    r.el('place', 'Behind the line east of the Round Tops', 'Colonel Fisher had come up with a brigade to their support; these troops were massed in their rear', DOC, 'partial', ['c_fish', 'c_rear'], note="'in their rear' is stated; 'east of the Round Tops' is not")
    r.el('unit', 'Chamberlain; Rice', 'Colonel Rice informed Chamberlain of the fall of Colonel Vincent, which had devolved the command of the brigade on him', base=1)
    r.el('action', 'Rice tells Chamberlain Vincent has fallen;', 'At dusk Colonel Rice informed Chamberlain of the fall of Colonel Vincent', base=1)
    r.el('action', 'Fisher’s brigade arrives.', 'Colonel Fisher had come up with a brigade to their support', base=2)
    r.el('plan note', 'Dusk.', 'At dusk Colonel Rice informed Chamberlain', base=1)
    return r


def T2_067():
    r = R('T2-067', tags='FREE; ALEXR')
    r.gap('time', 'Jul 2 ~07:00', 'At 07:00 the battalion is approaching', note="Alexander prints 9 a.m. for the arrival; 07:00 is not in a held text")
    r.gap('place', 'One mile west of Seminary Ridge', 'One mile west of Seminary Ridge')
    r.el('unit', 'Alexander’s artillery battalion (I Corps)', 'Alexander: the battalion arrived at 9 a. m. on July 2', base=1, tier=DOC, support='partial', note="the battalion is Alexander's; 'I Corps' is not in the quotation")
    r.gap('action', 'Approaching;', 'The battalion is approaching')
    r.el('action', 'reaches the ridge about 09:00 (OR 27/2 p.429).', 'The battalion arrived at 9 a. m. on July 2', base=1)
    r.el('plan note', 'Alexander’s own report says the battalion arrived 09:00.', 'The battalion arrived at 9 a. m. on July 2', base=1)
    return r


def T2_079():
    r = R('T2-079', tags='FREE; ALEXR')
    r.el('time', 'Jul 2 ~09:00', 'The battalion arrived at 9 a. m. on July 2', base=1)
    r.gap('place', 'Seminary Ridge', 'The place is Seminary Ridge', note="the quotation says 'arrived', without a place")
    r.gap('unit', 'Alexander’s artillery battalion (Huger’s four batteries, Eshleman’s Washington Artillery)', "Alexander's battalion: Huger's four batteries and Eshleman's Washington Artillery", note="the report's passage names the battalion, not its batteries here")
    r.el('action', 'Reaches the ridge (OR 27/2 p.429; Alexander’s report).', 'The battalion arrived at 9 a. m. on July 2', base=1, tier=DOC, support='partial', note="'the ridge' is the row's; the quotation has the hour only")
    return r


ROWS = [T1_174, T3_068, T3_206, T1_009, T2_078, T2_131, T2_035, T2_171, T2_181, T2_183, T2_186, T2_197, T2_067, T2_079]
