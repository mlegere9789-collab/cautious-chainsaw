"""T2 series, batch 3 part a (T2-065 to T2-077)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_W = "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)"


def T2_065():
    r = R('T2-065', tags='EPP; SS1')
    r.el('time', 'Jul 2 ~07:00', "Birney: at 7 a. m., under orders from Sickles, I relieved Geary's division; his command reached Gettysburg at 5.30 p. m. (Jul 1)", DOC, CONF, ['b_7am', 'b_530'], scenario=['A', 'B'], note='two events in one report: the arrival of Jul 1 at 5.30 p. m. and a move at 7 a. m. on Jul 2; whether the row\'s Arrives is one or the other is carried as two scenarios')
    r.el('place', 'Little Round Top area', "Birney relieved Geary's division (Geary's division stood on the extreme left near Round Top, row T2-005)", DOC, PART, ['b_7am'], note="Birney's passage does not name Little Round Top or Round Top")
    r.el('unit', 'Birney’s division (III Corps)', 'Birney reports for his division of the Third Corps', DOC, SUP, ['b_7am'])
    r.el('action', 'Arrives.', 'At 7 a. m. Birney relieved Geary\'s division (a change of position); the arrival at Gettysburg was at 5.30 p. m. on Jul 1', DOC, CONF, ['b_7am', 'b_530'], scenario=['A', 'B'])
    r.el('plan note', 'Conflicts with SS1 (arrived at dusk July 1 on Cemetery Ridge). Possible reading: main body shifted position in the morning.', 'Birney: my command reached Gettysburg at 5.30 p. m.; at 7 a. m. I relieved Geary\'s division', DOC, CONF, ['b_530', 'b_7am'], scenario=['A', 'B'], note="the plan's possible reading (a shift in the morning) matches the 7 a. m. relief in the report")
    return r


def T2_066():
    r = R('T2-066', tags='CHAM')
    r.el('time', 'Jul 2 ~07:00', 'After an hour or two of sleep by the roadside just before daybreak, the regiment reached the heights southeasterly of Gettysburg at about 7 a. m., July 2', base=2)
    r.el('place', 'Heights southeast of town', 'The regiment reached the heights southeasterly of Gettysburg', base=2)
    r.el('unit', '20th Maine (Chamberlain; Vincent’s brigade, V Corps)', 'Chamberlain reports for the 20th Maine; Colonel Vincent commanding the brigade; Third Brigade, First Division, Fifth Army Corps', DOC, SUP, ['c_vin', 'c_corps', 'c_han'])
    r.el('action', 'Reaches the heights after a rest just before daybreak', 'After an hour or two of sleep by the roadside just before daybreak, we reached the heights southeasterly of Gettysburg', base=2)
    r.el('action', 'and a night march from Hanover.', 'On reaching Hanover, Pa., just before sunset on Jul 1, orders came to march forthwith to Gettysburg', base=1)
    return r


def T2_070():
    r = R('T2-070', tags='EPP')
    r.notclaimed('(single weak source)', NC_W)
    r.cite_re('syk_8', 1, r"reaching the field of Gettysburg, via Liberty, Union Mills.{0,30}Hanover.{0,20}about 8 a\. m\. on the latter date", expect='R187')
    r.cite_re('syk_res', 1, r"it bein.{0,3} thought too extended, they were subsequently massed near the bridge over Rock Creek, on the Baltimore and Gettysburg .{0,3}pike, and within reach of the Twelfth Army Corps", expect='R187')
    s_p = r.look("Power's Hill in the Official Records", r"powers? hill|power.s hill", read=None)
    r.el('time', 'Jul 2 ~08:00', 'Sykes: reaching the field of Gettysburg about 8 a. m. on the 2d; the massing near the bridge followed (no hour)', DOC, PART, ['syk_8', 'syk_res'], note='8 a. m. is the arrival of the corps in Sykes\'s report; the hour of the massing is not stated')
    r.gap('place', 'Power’s Hill', "The corps is at Power's Hill", search=[s_p], tier=INF, note="Sykes: massed near the bridge over Rock Creek on the Baltimore and Gettysburg pike; Power's Hill is named in no held report")
    r.el('unit', 'V Corps', 'Sykes reports for the Fifth Army Corps', DOC, SUP, ['syk_8'])
    r.el('action', 'Goes into general reserve.', 'The troops took position on the right of the line, but it being thought too extended they were subsequently massed near the bridge over Rock Creek on the pike, within reach of the Twelfth Army Corps', DOC, PART, ['syk_res'], note="massing near the pike within reach of the Twelfth Corps is stated; 'general reserve' is the plan's term")
    return r


def T2_071():
    r = R('T2-071', tags='SS2; HN-WF')
    r.cite_re('sl_unas', 1, r"reported to me as temporary commander of the corps early on the morning of July 2, while the skirmishers of the first division, still on the south side of Rock Creek, were engaged with the enemy. General Lockwood being senior to General Ruger, then commanding first division, and a stranger to the division, I directed him to take his orders directly from me as an unassigned brigade", expect='R271')
    r.cite_re('lo_bal', 1, r"After a long and painful march from Baltimore, via Frederick City, two regiments of this command", expect='R282')
    s_b = r.look("Williams's division building a log breastwork on Lockwood's arrival", r"lockwood.{0,300}(breastwork|intrench|log)|(williams).{0,300}(log breastwork|log.{0,20}breastwork).{0,300}lockwood",
                 read="13 hits, all read: Slocum's report and his letter on the credit of Lockwood's brigade (the brigade belonged to the Twelfth Corps, reported to him as an unassigned brigade early on Jul 2, went with the first division to the left that afternoon, returned to the breastworks); Williams's report (the line along the creek, the two commands returned to the breastworks); Geary's report (at 7.30 Lockwood's brigade, 1,700 strong, reported to him as a support and rested in the woods 25 yards in rear of Greene's breastworks); the index. None says that Williams's division built a log breastwork on Lockwood's arrival")
    r.el('time', 'Jul 2 ~08:00', "Lockwood: two regiments arrived and reported to the First Division, Twelfth Army Corps, at 8 a. m. July 3 (as printed); Williams: Lockwood reported on the 2d and 3d", DOC, CONF, ['lo_8', 'w_2d3d', 'sl_unas'], scenario=['A', 'B'], note="Lockwood's report prints July 3; Slocum (p. 766) says the brigade reported to him early on the morning of July 2, and Lockwood's own 5 p. m. support of the left wing is the Jul 2 action; the page image was not checked; two scenarios, none chosen")
    r.el('place', 'Culp’s Hill', "Lockwood: the regiments were posted at various places until about 5 p. m. that day", DOC, PART, ['lo_5'], note="Culp's Hill is not named in the passages read")
    r.el('unit', 'Lockwood’s brigade (from Baltimore, independent, reporting to Williams’s division, XII Corps)', 'Lockwood: after a long march from Baltimore via Frederick City, two regiments reported to the First Division, Twelfth Corps; Slocum: the 150th New York and the 1st Maryland Potomac Home Brigade, coming from Baltimore, reported to him, and Lockwood took his orders directly from Slocum as an unassigned brigade', DOC, CONF, ['lo_bal', 'lo_8', 'sl_unas'], scenario=['A', 'B'], note="Slocum's unassigned brigade supports 'independent' and does not support 'reporting to Williams's division' (Lockwood's own report says it reported to the First Division)")
    r.el('action', 'Arrives and joins Williams on Culp’s Hill;', 'The regiments reported to the First Division, Twelfth Corps (Williams), and were posted at various places until about 5 p. m.', DOC, PART, ['lo_8', 'lo_5', 'w_2d3d'], note="'on Culp's Hill' is not in the passages")
    r.gap('action', 'Williams’s division builds a log breastworks on arrival.', "Williams's division builds a log breastwork on Lockwood's arrival", search=[s_b], tier=INF, note="the breastwork of the First Division is in McDougall's report (rows T2-009, T2-045); not tied to Lockwood's arrival")
    r.gap('plan note', 'Brigade work and exact position are gaps.', "The brigade's work and exact position", tier=INF, note="the plan's own statement of the gap")
    return r


def T2_074():
    r = R('T2-074', tags='W-BATTLEFIELD; GD-TOWN')
    r.cite_re('wil_stp', 1, r"sharpshooters of the enemy, who during the night.{0,60}had couched themselves in houses and steeples of public buildings, harassed us constantly with their fire", expect='R260')
    s_b = r.look('sharpshooters in a church belfry or at the Sweney or Rupp house', r"(belfry|steeple|church|cupola).{0,250}(sharpshoot|sniper)|(sharpshoot|sniper).{0,250}(belfry|steeple|church|cupola)",
                 read="4 hits, all read: Colonel Coster's regiment in a large stone church and houses of the town on Jul 1 (against the enemy's sharpshooters); Willis's report (cited here: the enemy's sharpshooters in houses and steeples of public buildings harassed us on Jul 2); a Confederate cavalry report (a captain commanding sharpshooters, Lieutenant Church); a cavalry charge near a church with dismounted sharpshooters. None names a belfry of one church or the Sweney house as the place of fire from dawn")
    s_n = r.look('Sweney or Rupp in the Official Records', r"sweney|rupp", read=None)
    r.el('time', 'Jul 2 from dawn', 'Willis (Second Brigade, Second Division, Eleventh Corps): next day, July 2, the sharpshooters of the enemy, who during the night had couched themselves in houses and steeples of public buildings, harassed us constantly with their fire', DOC, PART, ['wil_stp'], note="'during the night' and 'constantly' are stated; the hour of dawn is not")
    r.el('place', 'Town of Gettysburg, upper windows and belfries', 'Farnham: about 9 p. m. on the hill near the town, much annoyed by the enemy\'s sharpshooters firing from the windows and houses; Willis: in houses and steeples of public buildings', DOC, SUP, ['f_sharp', 'wil_stp'])
    r.el('unit', 'Confederate sharpshooters; civilians', "The enemy's sharpshooters (Willis); the civilians are in no held report of the day", DOC, PART, ['wil_stp'])
    r.el('action', 'Confederate snipers fire from town buildings from dawn', 'Willis: sharpshooters of the enemy in houses and steeples of public buildings harassed us constantly with their fire on Jul 2', base=1)
    r.gap('action', '(church belfry, Sweney House);', 'The snipers fire from a church belfry and the Sweney House', search=[s_b, s_n], tier=INF, note='steeples of public buildings are in Willis; a particular belfry and the Sweney House are in no held report')
    r.gap('action', 'Union skirmishers hold the Rupp house; John Rupp is alone in his house on the evening of July 2 and all of July 3.', 'Union skirmishers hold the Rupp house; John Rupp is alone in his house on the evening of Jul 2 and all of Jul 3', search=[s_n], tier=INF, note='the names are not in the held text')
    r.gap('plan note', 'Sweney House south wall still shows bullet pocks. Individual rifle counts: gap.', 'The south wall of the Sweney House still shows bullet pocks; individual rifle counts', tier=INF, note="a present-day observation and the plan's own statement of the gap")
    return r


def T2_075():
    r = R('T2-075', tags='SB-ROSE; CWT-WHEAT; ENV-VEG')
    r.cite_re('w_field', 1, r"to move by the left flank through the woods across a field of wheat, in front of Captain Winslow.s battery")
    N = 'inferred from agricultural calendar knowledge (the plan\'s own statement); exact ripeness not documented'
    r.el('time', 'Jul 2 morning', 'The morning of Jul 2', PROC, 'procedural', (), note=N)
    r.el('place', 'Whole field', 'The whole field', PROC, 'procedural', (), note=N)
    r.el('unit', 'Vegetation state', 'The state of the crops and woodlots', PROC, 'procedural', (), note=N)
    r.el('action', 'Wheatfield wheat standing, golden-straw, about 3.5-4.5 ft;', 'A report of Jul 2 places the brigade across a field of wheat in front of Winslow\'s battery; height and colour are not stated', PROC, PART, ['w_field'], note='the wheat is documented; the height 3.5 to 4.5 ft and the colour are the plan\'s inference')
    r.el('action', 'some neighbouring fields may be cut and shocked; oats green-yellow about 2.5-3 ft; corn knee to waist high; hay meadows part cut.', 'Some neighbouring fields cut and shocked; oats about 2.5 to 3 ft; corn knee to waist high; hay meadows part cut', PROC, 'procedural', (), note=N)
    r.el('action', 'Woodlots in full summer leaf.', 'The woodlots are in full summer leaf', PROC, 'procedural', (), note=N)
    r.gap('plan note', 'Crop states are inferred from agricultural calendar knowledge; the standing wheat on July 2 is documented, its exact ripeness is not. 1860 Adams County agricultural census was not retrieved.', 'The 1860 Adams County agricultural census figures', tier=INF, note='the census was not retrieved; no held text')
    return r


def T2_076():
    r = R('T2-076', tags='W-BATTLEFIELD; W-LRT; W-DEN; ENV-VEG')
    r.cite_re('cr_wood', 1, r"A rocky ridge, wooded at the top, extended along the left of our position, ending in a high hill, called the Round Top, whose sides, covered with timber, terminated abruptly in the plain below", expect='R218')
    s_d = r.look("Devil's Den and the Peach Orchard in leaf with fruit", r"(devil.?s den|peach orchard).{0,200}(rock|boulder|leaf|fruit|blossom|bloom)", read=None)
    r.el('time', 'Jul 2 morning', 'The morning of Jul 2 (the landscape is the same through the day)', INF, X, (), note='the row states a landscape, not an event')
    r.el('place', 'Round Tops, Devil’s Den, Plum Run', 'Barnes: Little Round Top is an elevated and rocky hill; Hunt: a high, rocky, and broken peak', DOC, PART, ['ba_rock', 'hu_peak'], note="Little Round Top only; Big Round Top, Devil's Den and Plum Run are not in these passages")
    r.notclaimed('Landscape', "the row's category label (a landscape row has no unit)")
    r.el('action', 'Big Round Top heavily wooded;', "Crawford: a rocky ridge, wooded at the top, ending in a high hill called the Round Top, whose sides, covered with timber, ended abruptly in the plain", DOC, PART, ['cr_wood'], note='the report does not say which Round Top (Big or Little)')
    r.el('action', 'Little Round Top steep and rocky (west face bare boulder and grass, sparse trees on crest and rear slopes; sources conflict);', 'Little Round Top is an elevated and rocky hill (Barnes); a high, rocky and broken peak (Hunt); the wooding of the west face is in no 1863 report read', DOC, CONF, ['ba_rock', 'hu_peak'], note="'rocky' is documented; bare against lightly wooded is the conflict of the plan's two modern articles")
    r.gap('action', 'Devil’s Den boulder-strewn diabase; Plum Run valley rocky and broken.', "Devil's Den is boulder-strewn diabase; the Plum Run valley is rocky and broken", search=[s_d], tier=INF, note="'Devil's Den' is not in the held text")
    r.gap('action', 'Peach Orchard in leaf with orchard fruit ripening (state unsourced).', 'The Peach Orchard is in leaf with the fruit ripening', search=[s_d], tier=INF, note="the plan's own note: state unsourced")
    r.el('plan note', 'Little Round Top: unwooded (Battlefield article) vs lightly wooded summit and east/south slopes (LRT article).', "Hunt and Barnes describe the hill as rocky; neither passage states wooded or unwooded", INF, CONF, ['ba_rock', 'hu_peak'], note='two modern articles disagree; no held 1863 text settles it')
    return r


def T2_077():
    r = R('T2-077', tags='EPP')
    r.notclaimed('(single weak source)', NC_W)
    r.el('time', 'Jul 2 ~09:00', 'Ewell: "Day was now breaking" when the orders were delivered; the plan has about 09:00', DOC, CONF, ['e_day'], scenario=['A', 'B'], note='about 09:00 (EPP) or daybreak (Ewell): two scenarios')
    r.el('place', 'Meade to Ewell', "The orders reached Ewell's command (Johnson's division on the left)", DOC, PART, ['e_day'])
    r.el('unit', 'Meade/Ewell', "Ewell reports that the orders came from 'the general commanding' (his own army's commander); the plan names Meade", DOC, CONF, ['e_delay'], scenario=['A', 'B'], note='Meade commanded the Union army; Ewell was a Confederate general: the plan\'s sender is not supported')
    r.el('action', 'Ewell is told to begin his attack when he hears Longstreet’s opening.', 'Orders had come from the general commanding for Ewell to delay his attack until he heard General Longstreet\'s guns open on the right', base=1)
    return r


ROWS = [T2_065, T2_066, T2_070, T2_071, T2_074, T2_075, T2_076, T2_077]
