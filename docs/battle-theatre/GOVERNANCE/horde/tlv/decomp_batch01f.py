"""Batch 1 (part f): the 22 timeline rows that carry an EG-TL lead (horde/tlv/egtl-22.proposals.jsonl) cut into atomic elements (DEC-TLV-ELEMENTS).
Tier 3 witnesses (memoirs, letters and addresses written years later) stay `inferred`; modern guides and studies are secondary; scenarios of the proposal records are linked to the elements they concern."""
from decomp_lib import R

DOC, INF, X, SUP = 'documented', 'inferred', 'unsupported', 'supported'
NOT_A_CLAIM = "a note of the plan about its own reading of the sources, not a historical claim"


def T2_018():
    r = R('T2-018', tags='SS-THOMP; W-D1')
    r.el('time', 'Jul 1 evening [DUSK]', 'Lee\'s headquarters were taken on the evening of Wednesday 1 July (Jacobs, 1864); the morning scenario is carried', INF, 'conflict', ['jac_hq'], scenario=['A', 'B'], note='a single Tier 3 witness; an NPS article gives the morning (that text is not in this checkout)')
    r.el('place', 'Lee’s headquarters near the Thompson house, Seminary Ridge', "Lee's headquarters were taken at the stone house of Mrs. Thompson on the crest of Seminary Ridge where the Chambersburg turnpike crosses it", INF, SUP, ['jac_hq', 'clr_thompson'])
    r.el('unit', 'Lee, staff', "The house was selected by General Lee and his staff as his head-quarters (Jacobs)", INF, SUP, ['jac_hq'])
    r.gap('action', 'Headquarters established north of the Chambersburg Pike.', 'The headquarters stood north of the Chambersburg Pike', note="the quoted sources say the turnpike crosses the crest at the house, not on which side the house stood")
    r.notclaimed('Establishment date not stated; July 1 evening is the usual reading.', NOT_A_CLAIM)
    return r


def T2_048():
    r = R('T2-048', tags='FREE; EPP')
    r.el('time', 'Jul 2 ~03:00 [NIGHT]', 'Law moved at 3 o\'clock on the morning of the 2d (Law 1887); Longstreet left about three o\'clock (Cullen 1875); EPP has 06:00', INF, 'conflict', ['law_3am', 'cullen_3am', 'alex_law'], scenario=['A', 'B', 'C'], note='Tier 3 witnesses; the held OR27 has no report by Law or Hood')
    r.gap('place', 'Longstreet’s camp', "Longstreet's camp is the place of departure", note='no held text names the camp')
    r.el('unit', 'Longstreet; Law’s brigade (Hood)', "Law's brigade was ordered forward to its division during the day and joined about noon on the 2d (Longstreet's report)", base=1)
    r.el('action', 'Longstreet leaves camp at 03:00 (Dr. Cullen via Freeman);', 'About three o\'clock in the morning Longstreet left his headquarters and rode to General Lee\'s (Cullen 1875)', INF, SUP, ['cullen_3am'], note='a Tier 3 letter written 12 years later; the scenarios carry the other hours')
    r.el('action', 'Law’s brigade starts its march at 03:00 (B&L p.319 via Freeman).', "At 3 o'clock on the morning of the 2d, under orders from General Longstreet, Law moved as rapidly as possible toward Gettysburg (Law 1887; Alexander 1907 follows him)", INF, SUP, ['law_3am', 'alex_law'], note="Law says he made no report at the time; Tier 3, one witness")
    r.gap('plan note', 'EPP has Law at New Guilford at 06:00 and starting then;', 'EPP has Law at New Guilford at 06:00 and starting then', note='EPP is a lead; its source is not held')
    r.el('plan note', 'Law arrives at Hood about noon (rows below).', "Law's brigade joined about noon on the 2d (Longstreet's report)", base=1)
    return r


def T2_053():
    r = R('T2-053', tags='STRAT; TEACH; ECW-WX')
    r.gap('time', 'Jul 2 dawn (about 04:30-06:00) [DAWN]', 'Dawn on Jul 2 is about 04:30-06:00', note='the plan\'s window; no held statement of an hour of dawn')
    r.notclaimed('All of the field (environment)', 'the scope label of an environment row')
    r.el('weather', 'Foggy dawn,', 'McAllister (OR27) a heavy fog in the morning at a bivouac; Haskell (1908) a mist', DOC, 'conflict', ['mca_fog', 'has_mist'], scenario=['S1', 'S2', 'S3'], note='the accounts of the dawn differ: carried as scenarios, none chosen')
    r.el('weather', 'overcast,', 'The sky still covered at 8:00 a.m. on 2 July (Jacobs, as printed in the NPS guide)', base=2)
    r.el('weather', 'humid,', 'Haskell (1908): sultry', base=4)
    r.el('weather', '74 F at 07:00;', '74 F at 7:00 a.m. on 2 July (Jacobs\'s thermometer, as printed in the NPS guide)', base=1)
    r.gap('weather', 'gentle south breeze.', 'A gentle south breeze', search=[])
    r.el('weather', 'Low fog in the valleys.', 'A heavy fog at one bivouac (McAllister)', DOC, 'partial', ['mca_fog'], note='McAllister is one bivouac, not the valleys in general')
    r.notclaimed('Strategypage: foggy dawn; Jacobs reading 07:00 = 74 F, ‘overcast’ at 08:00.', NOT_A_CLAIM + ' (Strategypage is a lead; the Jacobs readings are the 74 F and overcast elements)')
    return r


def T2_068():
    r = R('T2-068', tags='STRAT; TEACH; ECW-WX; ENV-WX')
    r.el('time', 'Jul 2 07:00', '7:00 a.m. on 2 July (the guide prints 74 F at 7:00)', INF, SUP, ['slyder_jul2'])
    r.notclaimed('Gettysburg thermometer (Jacobs) (environment)', 'the scope label of an environment row')
    r.el('weather', '74 F;', '74 F at 7:00 a.m. on 2 July (Jacobs, as printed in the NPS guide)', base=1)
    r.el('weather', 'overcast;', 'The sky still covered at 8:00 a.m. (the guide gives 8:00, the row 07:00)', base=2)
    r.el('weather', 'wind S/SSW light.', 'The wind is light from S/SSW (the row), or the air is calm (a second account), or 12 mph / about 2 mph (two modern pages)', INF, 'conflict', [], scenario=['A', 'B', 'C'], note='no held 1863 statement of the wind; the scenarios carry the competing readings')
    r.el('weather', 'Dust: roads dry after June 28-30, so columns raise dust (inferred).', 'Columns raise dust on dry roads', 'plausible-procedural', 'procedural', [], note='a procedural reconstruction marked inferred by the plan')
    r.gap('plan note', 'Wind speed conflict: 12 mph (Emerging CW) vs about 2 mph (TeachersFirst); use 2-6 mph for rendering.', 'The wind speed is 12 mph (Emerging CW) or about 2 mph (TeachersFirst); 2-6 mph is used for rendering', note='two leads; the rendering value is a decision of the plan, not a source')
    return r


def T2_073():
    r = R('T2-073', tags='STRAT; TEACH')
    r.el('time', 'Jul 2 08:00', 'The sky still covered at 8:00 a.m. on 2 July (Jacobs)', base=1)
    r.notclaimed('All of the field (environment)', 'the scope label of an environment row')
    r.el('weather', 'Overcast,', 'The sky still covered (overcast) at 8:00 a.m. on 2 July', base=1)
    r.el('weather', 'humid,', 'Haskell (1908): sultry', base=4)
    r.el('weather', 'foggy dawn burning off slowly;', 'A fog at one bivouac (McAllister); how fast it burned off is not stated', DOC, 'conflict', ['mca_fog'], scenario=['S1', 'S3'], note="'burning off slowly' is in no held text; one account has a pleasant morning with the sun shining through haze")
    r.el('weather', 'temperature rising toward 81 F at 14:00.', 'Temperature 81 F at 2:00 p.m. on 2 July (Jacobs, as printed in the NPS guide)', base=2)
    return r


def T2_113():
    r = R('T2-113', tags='STRAT; TEACH; COASTAL; HN-HEAT')
    r.el('time', 'Jul 2 14:00', 'Jacobs\'s reading 81 F at 2:00 p.m. on 2 July', base=1)
    r.notclaimed('Whole field (environment)', 'the scope label of an environment row')
    r.el('weather', 'Jacobs reading 81 F;', "Jacobs's reading 81 F at 2:00 p.m. on 2 July (NPS guide)", base=1)
    r.el('weather', 'afternoon cloud 3/10 or less;', "At 2:00 p.m. 'sky 3/10 clear' in the guide's words: read as 3/10 cloud or as 3/10 clear (7/10 cloud)", INF, 'conflict', ['slyder_jul2'], scenario=['A', 'B'], note='the two readings are carried; none is chosen')
    r.gap('weather', 'Strategypage notes afternoon drizzle (‘mizzling’).', 'Strategypage notes afternoon drizzle (mizzling)', note='a lead; the original is not held')
    r.el('weather', 'Heat index at least 90 F, about 100 F in sun.', 'The heat index is at least 90 F, about 100 F in the sun', 'plausible-procedural', 'procedural', [], note='a computed value from temperature and humidity, marked as such')
    r.gap('plan note', 'Drizzle vs clearing conflict; B.2.5 default: brief drizzle possible around midday, clearing late afternoon, cirrus by evening.', 'Brief drizzle possible around midday, clearing late afternoon, cirrus by evening (the plan\'s B.2.5 default)', note="the plan's recommended default is logged as pending the owner; cirrus at 9 p.m. is the guide's, the rest is not held")
    return r


def T2_072():
    r = R('T2-072', tags='EPP; FREE')
    r.el('time', 'Jul 2 ~08:00', 'The head of McLaws\'s division reached Seminary Ridge before 8 A. M. (McLaws, 1896); 08:00-08:30 (Freeman)', INF, 'conflict', ['mclaws_8am'], scenario=['C-007-P1', 'C-007-P2', 'C-007-P4', 'C-007-P6'], note='one Tier 3 address; the scenarios carry the other values')
    r.el('place', 'Behind Seminary Ridge', 'The head of the division reached Seminary Ridge, where General Lee was in person (McLaws)', INF, SUP, ['mclaws_8am'])
    r.el('unit', 'McLaws’s division', "McLaws: his division's head reached Seminary Ridge", INF, SUP, ['mclaws_8am'])
    r.el('action', 'Arrives (EPP);', 'Not long after sunrise McLaws moved forward and before 8 A. M. the head of his division reached Seminary Ridge', INF, SUP, ['mclaws_8am'])
    r.gap('action', 'Freeman estimates the second division by 08:00-08:30.', 'Freeman estimates the second division by 08:00-08:30', note="Freeman's estimate is a secondary computation")
    return r


def T2_064():
    r = R('T2-064', tags='EPP; FREE')
    r.el('time', 'Jul 2 ~06:30', 'Hood arrived shortly after daybreak (Hood); Longstreet\'s infantry arrived between 6 and 8 a.m. (Alexander); 05:30-08:00 in the scenarios', INF, 'conflict', ['hood_daybreak', 'alex_6to8'], scenario=['C-005-P1', 'C-005-P2', 'C-005-P3', 'C-005-P5', 'C-005-P6'], note='Tier 3 witnesses; the plan\'s 06:30 is carried as one scenario of five')
    r.el('place', 'Behind Seminary Ridge', 'Hood arrived with his staff in front of the heights of Gettysburg and his division filed into a field near him', INF, SUP, ['hood_daybreak'])
    r.el('unit', 'Hood’s division', "Hood's division soon began filing into a field near him", INF, SUP, ['hood_daybreak'])
    r.el('action', 'Arrives.', 'Hood arrived shortly after daybreak on the morning of the 2d', INF, SUP, ['hood_daybreak'])
    r.gap('plan note', 'Freeman computes the head about 05:30 and the whole division 07:00- 07:30.', 'Freeman computes the head about 05:30 and the whole division 07:00-07:30', note='a secondary computation')
    return r


def T2_058():
    r = R('T2-058', tags='FREE')
    r.el('time', 'Jul 2 ~05:15', 'Longstreet went to Lee\'s headquarters at daylight (1879); about three o\'clock (Cullen 1875); 08:00 (Taylor); 05:15 (Freeman)', INF, 'conflict', ['long_daylight', 'cullen_3am'], scenario=['C-006-P1', 'C-006-P2', 'C-006-P4'], note='Tier 3 witnesses; all values carried')
    r.el('place', 'Lee’s headquarters, Seminary Ridge', "Longstreet went to Lee's headquarters (Longstreet 1879; Cullen 1875)", INF, SUP, ['long_daylight', 'cullen_3am'], note="the headquarters' place on Seminary Ridge is the T2-018 row's claim")
    r.el('unit', 'Lee, Longstreet', "Cullen found Longstreet with Lee", INF, SUP, ['cullen_3am'])
    r.el('action', 'Conference.', 'Longstreet went to Lee\'s headquarters at daylight and conferred', INF, SUP, ['long_daylight'])
    r.gap('plan note', 'Arrival time conflicts: Taylor 08:00; ‘daylight’; before dawn (Longstreet memoir); Hood ‘shortly after daybreak’; Fremantle after 05:00; Freeman’s estimate about 05:15.', 'The arrival time conflicts: Taylor 08:00; daylight; before dawn (Longstreet memoir); Hood shortly after daybreak; Fremantle after 05:00; Freeman about 05:15', note='the values are carried as scenarios; Fremantle and Taylor are not quoted here')
    r.notclaimed('Multi-way conflict; B.2.5 carries all values.', NOT_A_CLAIM)
    return r


def T2_060():
    r = R('T2-060', tags='PHIF')
    r.el('time', 'Jul 2 dawn to mid-morning', 'Lee ordered Johnston to reconnoitre the enemy\'s left early on the morning of the 2d; he left army headquarters about 4 a.m.', INF, SUP, ['johnston_4am'], note='a Tier 3 account (SHSP 1877)')
    r.gap('place', 'Emmitsburg Road', 'The reports concern the Emmitsburg Road')
    r.el('unit', 'Confederate scouts (Capt. Johnston, Lee’s engineer)', 'McLaws: Johnston was the only officer ordered to reconnoitre the left', INF, SUP, ['johnston_4am', 'shsp07_mclaws'])
    r.gap('action', 'Report one Union regiment and a battery on the Emmitsburg Road;', 'Johnston reports one Union regiment and a battery on the Emmitsburg Road', note="Johnston's own reports or a staff record of them are not held")
    r.gap('action', 'a mid-morning report of no large formations on the Union left follows (inaccurate).', 'A mid-morning report of no large formations on the Union left follows (inaccurate)')
    return r


def T2_178():
    r = R('T2-178', tags='HMDB17936; HMDB13265; PAROOTS; WIKI-RCWR')
    r.gap('time', 'Jul 2 afternoon and evening', 'The hospitals are set up on the afternoon and evening of 2 July', note='no held report gives when each hospital was set up')
    r.el('place', 'Hospitals: I, II, XII Corps', 'The Second Corps hospital stood on the banks of Rock Creek, about 80 rods north of Schriever\'s house; the Twelfth Corps hospital around the house of George Bushman', base=2, tier=DOC, support='partial', cites=['ussc_12c'], note='USSC 1863 (secondary: a report of 1863 written for the Sanitary Commission)')
    r.el('unit', 'I Corps (White Church, 2,379 wounded);', 'The First Corps hospital at the White Church and neighbouring houses on the Baltimore pike held 2,379 wounded (260 Confederate)', base=1)
    r.el('unit', 'II Corps (both sides of Rock Creek east of the Bushman house);', 'The Second Corps hospital stood on the banks of Rock Creek, about 80 rods north of Schriever\'s house', base=2, tier=DOC, support='partial', note="'east of the Bushman house' is not in the passage")
    r.el('unit', 'XII Corps (west of the Bushman house);', 'The Twelfth Corps hospital was around the house of George Bushman', base=3, tier=DOC, support='partial', note="'west of' is not in the passage")
    r.el('unit', 'VI Corps (north of the Trostle house near Goulden Road)', 'The Sixth Corps hospitals near the house of John Trostle on the east side of Rock Creek', base=4, tier=INF, support=SUP, note="Duncan 1914; a different Trostle house and a different side of the creek than the row")
    r.gap('action', 'Corps hospitals set up in the Rock Creek / White Run belt as the wounded arrive.', 'Corps hospitals set up in the Rock Creek / White Run belt as the wounded arrive', note='no held report of the afternoon and evening of 2 July')
    r.gap('plan note', 'The ‘Trostle house’ of VI Corps differs from Peter Trostle’s farm on the Taneytown side (name conflict). Some HMDB tablets give second-day hospital sites; the II, VI, XI, XII tablets were not retrieved in full.', "The 'Trostle house' of VI Corps differs from Peter Trostle's farm on the Taneytown side (name conflict); the HMDB tablets were not retrieved in full", note="the plan's own admission; HMDB is a lead")
    return r


def T2_022():
    r = R('T2-022', tags='HMDB17939; HMDB17936; ALETEIA; W-SEMRIDGE')
    r.el('time', 'Jul 1 evening into night [NIGHT]', 'Most of the wounded of 1 July were carried into the churches and public buildings of the town and were prisoners at the close of the day', DOC, SUP, ['ussc_wounded_town'], note="'close of the day' is the report's; the night hours are not")
    r.gap('place', 'Town hospitals and Seminary', "Town hospitals and the Seminary", note='the Seminary as a hospital on 1 July is not in the held reports found')
    r.el('unit', 'Cavalry Corps (First Division) and I Corps', 'The wounded were carried into the town under the First and cavalry corps organizations', DOC, SUP, ['ussc_wounded_town'])
    r.el('place', 'hospitals in the Presbyterian church, Seminary, college, courthouse;', 'A portion of the First Corps hospital was in the town, occupying several churches and the Court-House (400 to 450 including private houses)', DOC, 'partial', ['ussc_fc_town'], note='names churches and the Court-House; the Presbyterian church, Seminary and college are not named')
    r.gap('place', 'St. Francis Xavier church', 'St. Francis Xavier church is a hospital')
    r.el('action', 'Hospitals fall into Confederate hands on the evening of July 1;', 'Most of the wounded of 1 July were prisoners at the close of the day', DOC, SUP, ['ussc_wounded_town'])
    r.gap('action', 'Union surgeons stay with the wounded.', 'Union surgeons stay with the wounded')
    r.gap('action', 'The Seminary’s Old Dorm is used as hospital (last patient leaves Sept. 16, 1863).', "The Seminary's Old Dorm is used as hospital (last patient leaves Sept. 16, 1863)")
    r.gap('action', 'St. Francis Xavier has been taking amputations since about noon.', 'St. Francis Xavier has been taking amputations since about noon')
    r.gap('plan note', 'Counts per site are in B.8 hospital schedule.', 'Counts per site are in the plan\'s B.8 hospital schedule', note="a pointer to another table of the plan; not a claim of this row")
    return r


def T2_069():
    r = R('T2-069', tags='HN-WEI; NPS-ESS5; LET; HMDB17934')
    r.el('time', 'Jul 2 morning (time unstated)', 'The Sanitary Commission\'s wagons issued stores at the corps hospitals as they were formed (afternoon of 2 July)', DOC, 'conflict', ['ussc_hoag'], scenario=['A', 'B'], note='one account has surgeons operating from the morning of 2 July; another has the hospital set up after the corps was called out at four in the afternoon')
    r.el('place', 'Weikert farm (V Corps 2nd Division hospital) and Taneytown Road', 'The Second Division hospital of the V Corps was established at the house of Jacob Weikert, back of the Round Tops on the Taneytown road', base=1)
    r.el('unit', 'Surgeons of V Corps; Sanitary Commission supplies', "The Second Division hospital of the V Corps (Duncan 1914); the Sanitary Commission's wagons issued stores at the corps hospitals", INF, SUP, ['duncan_weikert', 'ussc_hoag'])
    r.gap('action', 'Surgeons arrive the morning of July 2 and begin operating; amputated limbs pile outside a window; hospital serves up to about 950 including some Confederates.', 'Surgeons arrive the morning of July 2 and begin operating; amputated limbs pile outside a window; the hospital serves up to about 950 including some Confederates', note='no held text states the morning, the 950 or the limbs')
    r.el('action', 'Sanitary Commission supplies reach the army.', "The Sanitary Commission's wagons issued stores at the corps hospitals as they were formed", base=2)
    r.gap('plan note', 'Union supply trains were sent about 25 miles to the rear July 1-2; medicine wagons came with ambulances, tents and extra equipment not until July 5. Which Weikert (George vs Jacob) is a name conflict in sources.', 'Union supply trains were sent about 25 miles to the rear July 1-2; medicine wagons came not until July 5; which Weikert (George vs Jacob) is a name conflict', note="the plan's own notes; the supply-train and July 5 claims are not quoted here")
    return r


def T2_121():
    r = R('T2-121', tags='HESS')
    r.gap('time', 'Jul 2 after 15:00', 'The order was given after 15:00 on 2 July', note='no held text gives the hour')
    r.gap('place', 'Emmitsburg Road', 'The division stood on the Emmitsburg Road')
    r.el('unit', 'Humphreys’s division', 'Humphreys received an order directly from Meade to move his division at once to Little Round Top (Norton 1913; Meade 1913)', INF, SUP, ['norton_hum', 'meade_ll'], note='a modern/compiled account (Norton 1913; Meade, Life and Letters): secondary; no report of 1863 states it')
    r.el('action', 'Ordered toward Little Round Top, then recalled.', 'The division started by the left flank but the order was recalled (Norton 1913)', INF, SUP, ['norton_hum', 'meade_ll'])
    return r


def T2_133():
    r = R('T2-133', tags='SS2; W-LRT')
    r.gap('time', 'Jul 2 afternoon', 'The event is on the afternoon of 2 July')
    r.gap('plan note', 'Warren sent about 16:00 (SS2); no clock time in the cited account.', 'Warren sent about 16:00 (a lead, SS2)', note="the plan itself says the cited account has no clock time")
    r.el('place', 'Little Round Top', 'There were no troops on Little Round Top and it was used as a signal station (Warren, Battles and Leaders)', INF, SUP, ['warren_signal'], note='a Tier 3 account; Warren made no report of Gettysburg (see the register entry)')
    r.el('unit', 'Warren (chief engineer)', 'Warren is the witness of the signal station (Battles and Leaders)', INF, SUP, ['warren_signal'])
    r.el('action', 'Finds only the signal station,', 'There were no troops on Little Round Top and it was used as a signal station', INF, SUP, ['warren_signal'])
    r.gap('action', 'sees Confederate bayonets to the southwest,', 'Warren sees Confederate bayonets to the southwest')
    r.el('action', 'sends Roebling and others for help.', 'Warren sent the 140th New York to the crest under Lieutenant Roebling (Norton 1913)', INF, 'partial', ['norton_roe'], note='Norton says the 140th New York under Roebling; "others for help" is not in the passage')
    return r


def T2_148():
    r = R('T2-148', tags='AR; W-3DCAV')
    r.gap('time', 'Jul 2 ~16:30', 'The fight at Hunterstown is about 16:30', note='the quoted account (Kidd 1908) is about the fight, not the hour')
    r.el('place', 'Hunterstown', 'The dismounted men on the right of the road at Hunterstown kept up a fusillade with their Spencer carbines', INF, SUP, ['kidd_hunt'])
    r.el('unit', 'Michigan Brigade (Custer); 6th Michigan Co. A', 'The Fifth Michigan and Troop A of the Sixth, under Captain H. E. Thompson, held their own at Hanover with the Spencer repeating rifles (Kidd 1908)', INF, SUP, ['kidd_hanover'])
    r.el('action', 'Arms: the 5th Michigan and part of the 6th carried Spencer rifles on July 3, and the 6th Michigan reportedly used them at Hanover June 30;', 'The Fifth Michigan and Troop A of the Sixth held their own at Hanover by use of the Spencer repeating rifles with which they were armed (Kidd 1908, a memoir of 45 years later)', INF, SUP, ['kidd_hanover'])
    r.gap('action', 'arms at Hunterstown are not stated.', 'The arms at Hunterstown are not stated', note="Kidd (1908) says Spencer carbines at Hunterstown; the plan says not stated: the two disagree and no report of 1863 settles it")
    r.gap('plan note', 'Buford’s July 1 men did not have Spencers.', "Buford's July 1 men did not have Spencers")
    r.gap('plan note', 'Spencer rifle vs carbine model and the October 1863 production date is flagged for verification.', 'The Spencer was a rifle or a carbine model and the production date was October 1863', note='flagged by the plan itself for verification')
    return r


def T2_176():
    r = R('T2-176', tags='SS-SHERFY; GD-SHERFY; CWT-SHERFY; WOMENHIST-SHERFY')
    r.el('time', 'Jul 2 ~18:00', "Sherfy's barn took fire during the cannonade (Hinman 1869: a Confederate battery officer's account); burned Jul 2 evening, Jul 3 morning or Jul 3 afternoon in the scenarios", INF, 'conflict', ['hinman_sherfy', 'bach_sherfy'], scenario=['A', 'B', 'C'], note='the day of the fire is disputed; none chosen')
    r.gap('place', 'Peach Orchard / Sherfy farm', 'The place is the Peach Orchard / Sherfy farm')
    r.gap('unit', 'Union and Confederate troops,', 'Union and Confederate troops are at the farm')
    r.el('unit', 'Sherfy barn (hospital)', "Sherfy's barn was burned, and many bodies of dead Union soldiers were consumed with it (Bachelder 1873)", INF, SUP, ['bach_sherfy'])
    r.gap('action', 'The Sherfy barn, used as a hospital, is riddled with shot; about a dozen wounded die; the Compiler reports about 20 Zouaves perished.', 'The Sherfy barn, used as a hospital, is riddled with shot; about a dozen wounded die; the Compiler reports about 20 Zouaves perished')
    r.el('action', 'Barn is later burned.', "Sherfy's barn took fire during the cannonade and was burned to the ground (Hinman 1869)", INF, SUP, ['hinman_sherfy'])
    r.gap('plan note', 'Fire timing is disputed: July 2 evening (one account) vs July 3 during the afternoon artillery (most sources); a Stone Sentinels reading has the barn standing the morning of July 3. Source of ignition (shell, Union fire, Confederates) also disputed.', 'The fire timing and the source of ignition are disputed', note='the scenarios carry the three timings; the ignition source is not held')
    r.notclaimed('Show an uncertainty window July 2 evening to July 3 afternoon.', 'a display instruction of the plan')
    return r


def T2_031():
    r = R('T2-031', tags='ABT-CIV; GD-TOWN; W- BATTLEFIELD')
    r.el('time', 'Jul 1 night [NIGHT]', 'Enemy sharpshooters, who during the night had couched themselves in houses and steeples of public buildings, harassed the regiment constantly with their fire', base=1)
    r.el('place', 'Town of Gettysburg', 'The sharpshooters were in houses and steeples of public buildings (the town)', base=1)
    r.el('unit', 'Civilians', 'The people stayed in their cellars, huddled together, women and children (Souder 1864)', base=2)
    r.el('action', 'Civilians shelter in cellars;', 'The people stayed in their cellars, huddled together, women and children', base=2)
    r.gap('action', 'Confederates control the town and search houses;', 'Confederates control the town and search houses on the night of 1 July', note='the house searches at night are in no held text')
    r.el('action', 'Confederate snipers occupy buildings from dawn July 2.', 'Enemy sharpshooters, who during the night had couched themselves in houses and steeples of public buildings, harassed the regiment constantly', DOC, 'partial', ['or_sharp'], note="the passage says during the night; 'from dawn July 2' is the row's")
    r.gap('plan note', 'Night activity of civilians beyond sheltering is not sourced.', 'Night activity of civilians beyond sheltering', note="the plan's own admission of a gap")
    return r


def T1_018():
    r = R('T1-018', tags='')
    r.el('time', 'Jun 26 NIGHT', 'Sarah Broadhead passed the night of 26-27 June alone in the town', INF, SUP, ['broadhead_27'], note='an NPS guide quoting the diary')
    r.el('place', 'Gettysburg', 'The night was passed in the town', INF, SUP, ['broadhead_27'])
    r.el('unit', 'Early’s troops; civilians', "The town was surrounded by thousands of rude, hostile soldiers (Broadhead's diary as quoted in the NPS guide)", INF, SUP, ['broadhead_27'])
    r.gap('action', 'Campfires, picket posts, lights in houses, sentries on prisoners: not documented', 'Campfires, picket posts, lights in houses and sentries on prisoners', note='the plan marks them not documented; the Myers and McCreary diaries are not held')
    r.gap('plan note', 'Source to acquire: borough civilian diaries (Broadhead, Myers, McCreary) listed in the primary-source library PSL - Saturday June 27. Weather: rain ends 07:00; 61/63/67 F.', 'Weather on Jun 27: rain ends 07:00; 61/63/67 F', note="the plan's note; no held weather record for Jun 27 read here")
    r.notclaimed('open gap', "the row's own tier word (open gap)")
    return r


def T1_138():
    r = R('T1-138', tags='BFR-McM')
    r.el('time', 'Jul 1 afternoon (time n/s)', 'On the morning of 1 July Union troops advanced across McMillan\'s land, tearing down his fences', INF, 'partial', ['cli_mcmillan'], note="the NPS report says the morning; the row says the afternoon, time not stated")
    r.el('place', 'McMillan farm, Seminary Ridge area', "Union troops advanced across McMillan's land", INF, SUP, ['cli_mcmillan'])
    r.gap('unit', 'McMillan neighbor', "A McMillan neighbour")
    r.gap('action', 'Neighbor reportedly fells his own fences for Union troops (July 1)', 'A neighbour fells his own fences for Union troops on July 1', note="the quoted NPS report has Union troops tearing down McMillan's fences, not a neighbour felling his own")
    r.gap('plan note', 'Reported through a Bliss- farm article; weak', 'Reported through a Bliss farm article; weak')
    return r


def T1_207():
    r = R('T1-207', tags='ENV-Rose')
    r.el('time', 'Jul 1 NIGHT', 'During the night after the first day Union cavalry was thrown out as pickets guarding the left flank along the Emmitsburg road', INF, SUP, ['slpen'])
    r.gap('place', 'Rose farm, edge of Ogden’s wheat field', "Rose farm, the edge of the tenant Ogden's wheat field")
    r.gap('unit', 'Cavalry (unit not named)', 'Cavalry (unit not named)', note='the unit is an open question in the plan and in the quoted passage')
    r.el('action', 'Camps at the edge of the wheat field on the night of Jul 1', 'During the night after the first day Union cavalry was thrown out as pickets guarding the left flank along the Emmitsburg road from about the Klingel farm southward', INF, 'partial', ['slpen'], note="pickets are stated; a camp at the wheat field is not")
    r.gap('plan note', 'Unit not identified in the excerpt: open question whose cavalry (Buford’s brigades withdrew by Jul 2)', "Whose cavalry (Buford's brigades withdrew by Jul 2)", note="the plan's own open question")
    return r


def T2_033():
    r = R('T2-033', tags='SB-ROSE')
    r.el('time', 'Jul 1 night [NIGHT]', 'During the night after the first day Union cavalry was thrown out as pickets guarding the left flank along the Emmitsburg road', INF, SUP, ['slpen'])
    r.gap('place', 'Wheat field edge (Ogden / Rose land)', "The edge of the tenant's wheat field on the Rose farm")
    r.gap('unit', 'Cavalry camp (unit not named)', 'A cavalry camp (unit not named)', note='whether Union or Confederate is not stated in the excerpt')
    r.el('action', 'A cavalry camp sits at the edge of the tenant’s wheat field.', 'During the night after the first day Union cavalry was thrown out as pickets guarding the left flank along the Emmitsburg road', INF, 'partial', ['slpen'], note="pickets are stated; a camp at the wheat field is not")
    r.gap('plan note', 'Which cavalry (Union or Confederate) is not named in the excerpt; Buford’s division had left the field. Treat unit as open.', "Which cavalry (Union or Confederate) is not named in the excerpt; Buford's division had left the field", note="the plan's own open question")
    return r


ROWS = [T2_018, T2_048, T2_053, T2_068, T2_073, T2_113, T2_072, T2_064, T2_058, T2_060, T2_178, T2_022, T2_069, T2_121, T2_133, T2_148, T2_176, T2_031, T1_018, T1_138, T1_207, T2_033]
