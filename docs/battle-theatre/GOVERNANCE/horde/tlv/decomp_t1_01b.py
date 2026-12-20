"""T1 series, batch 1 part b: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'


def m26(r):
    """Early's report p. 465: the morning of the 26th, the march toward Gettysburg."""
    return r.cite('m26', 2, ['on the morning of the 2', 'I moved toward Gettysburg'], 'OR27-2-R470', 'Maj. Gen. Jubal A. Early', '465')


NC_ACTOR = "the plan's label of the actor of a weather row (the weather of the area), not a claim"


def T1_003():
    r = R('T1-003', tags='ENV-Strategy; ENV- Teachers')
    r.cite_re('cold_harr', 2, r"no other preparation for a cold, drenching rain which had been falling during the day")
    s_th = look(r, "the temperatures of Jun 26 (the readings the plan attributes to Jacobs)", r"thermometer|fahrenheit|degrees? (above|below)|\b6[0-9] ?(f\b|degrees)", names=['jacobs'], read="no hit in Jacobs 1864 (the diary of the days of Jun 25 to 27 is read: rain and mud, no reading)")
    s_th2 = look(r, "thermometer readings in the three volumes of the Official Records for the days Jun 25 to 30", r"thermometer|fahrenheit|meteorolog", read="no hit in the three volumes of the Official Records")
    s_int = look(r, "'intermittent' or 'showers' for Jun 26 at Gettysburg", r"intermittent|showers", names=['jacobs'], read="no hit in Jacobs 1864")
    s_cold = look(r, "'cold' with the rain of Jun 25 to 27", r"cold.{0,60}rain|rain.{0,60}cold", read="1 hit, read: a Union regiment's report of its journey to Harrisburg (11 p. m., about Jun 26): Camp Curtin, no preparation for 'a cold, drenching rain which had been falling during the day'; the place is Harrisburg, 35 miles from Gettysburg, not Gettysburg or the Cashtown road")
    r.el('time', 'Jun 26 all day', base=1)
    r.el('place', 'Gettysburg area', 'Rain fell at Gettysburg (Jacobs: the rain which had fallen during the most of the day) and on the Cashtown road (Early: the day was rainy)', DOC, SUP, ['jac_wet', 'rainy'])
    r.notclaimed('Environment', NC_ACTOR)
    r.el('event', 'Intermittent rain', 'The rain of Jun 26 was intermittent', INF, PART, ['jac_wet', 'rainy', 'ptl_rain'], search=[s_int],
         note='Jacobs: rain during most of the day; Early: a rainy day; Harrisburg dispatch: rained all day. No held text calls the rain intermittent or gives breaks in it')
    r.el('event', '(began 08:00 Jun 25,', 'The rain began at 08:00 on Jun 25', INF, PART, ['jac_night', 'fre_rain', 'whig_18h'], search=[s_th2],
         note='Jacobs: heavy rain on the night of Jun 25; a Maryland Heights letter: raining from about 2 p. m. on Jun 25; a Harrisburg dispatch: eighteen hours of rain by the evening of Jun 26 (regional, none for Gettysburg); no hour of 08:00')
    r.gap('event', 'ended 07:00 Jun 27)', 'The rain ended at 07:00 on Jun 27', note='no held text gives the end of the rain at Gettysburg; the camp ground at Harrisburg on the morning of Jun 27 was very muddy from late heavy rains (Forbes)', search=[s_th2])
    r.el('event', 'cold;', 'The weather was cold', INF, PART, ['cold_harr', 'her_xii'], search=[s_cold],
         note="Harrisburg (about Jun 26): a cold, drenching rain; the Twelfth Corps on Jun 26: 'the day was cool' (a newspaper letter): both regional; no held text says cold for Gettysburg")
    r.el('event', 'roads wet,', 'The roads were wet: Early: the roads very muddy; the infantry march considerably delayed by the muddy condition of the roads', DOC, SUP, ['rainy', 'mud'])
    r.el('event', 'not dusty;', 'The roads were not dusty', INF, SUP, ['rainy', 'mud'], note='follows from very muddy roads; no text speaks of dust on Jun 26')
    r.el('count', '60 F at 07:00, 63 F at 14:00, 62 F at 21:00', 'The temperature was 60 F at 07:00, 63 F at 14:00 and 62 F at 21:00', PP, PROC, (), search=[s_th, s_th2],
         note='values of the weather model; the readings the plan attributes to Jacobs are in no held text')
    r.gap('plan note', 'Rain timing from secondary summaries of Jacobs’ readings; original table not read', "The original table of Jacobs' readings (the source of the rain times and the temperatures)", search=[s_th, s_th2],
          note="the table is not in the held Jacobs 1864 (diary, no readings); the later publication of the readings (1885) is not held")
    return r


def T1_004():
    r = R('T1-004', tags='ABT-Early')
    s_h = look(r, "the hour of Early's march from Greenwood on Jun 26", r"early.{0,200}(26th|twenty-sixth).{0,200}(o.?clock|a\. ?m\.)", read="no hit in the three volumes of the Official Records")
    s_c = look(r, "'cold' with the rain of Jun 25 to 27", r"cold.{0,60}rain|rain.{0,60}cold", read="1 hit, read: a Union regiment's report of its journey to Harrisburg about Jun 26 (a cold, drenching rain falling during the day); Harrisburg, not the Cashtown road")
    r.cite_re('cold_harr', 2, r"no other preparation for a cold, drenching rain which had been falling during the day")
    r.cite_re('ewell_early', 2, r"General Early, who held the center of my corps", expect='R467')
    m26(r)
    r.el('time', 'Jun 26 ≈08:00', 'Early moved on the morning of Jun 26 at about 08:00', DOC, PART, ['m26'], search=[s_h], note='the report says the morning of the 26th and no hour')
    r.el('place', 'Camp west of Cashtown', 'The division was in camp at Greenwood, on the turnpike from Chambersburg to Gettysburg (the 25th)', DOC, PART, ['camp'],
         note="the report puts the camp at Greenwood; its place 'west of Cashtown' is the plan's description")
    r.el('place', 'to Cashtown Pike', 'The march was on the turnpike from Chambersburg to Gettysburg', DOC, SUP, ['camp', 'm26'])
    r.el('unit', 'Early’s division (Ewell’s II Corps)', "Early's division, of the corps of Ewell ('my corps')", DOC, SUP, ['m26', 'ewell_early'])
    r.el('action', 'Marches in', 'On the morning of the 26th, the trains sent to Chambersburg (ambulances, one medical wagon a brigade, ordnance wagons, one cooking wagon a regiment and 15 empty wagons kept), Early moved toward Gettysburg', DOC, SUP, ['m26', 'morn'])
    r.el('event', 'cold', 'The rain was cold', INF, PART, ['cold_harr'], search=[s_c], note='Harrisburg about Jun 26 only; no text for the Cashtown road')
    r.el('event', 'rain toward Gettysburg', base=3)
    r.el('plan note', 'Time approximate', 'The hour of the departure is approximate (about 08:00)', DOC, PART, ['m26'], search=[s_h])
    return r


def T1_005():
    r = R('T1-005', tags='ABT-Early')
    cite_file(r, 'trib2', 'sent0908', ['the 23d of June. On Thursday the enemy', 'took possession of the works and told the manager that they were to be'], '2', 'printed page 2 of the issue (the running head of the held text)')
    r.el('time', 'Jun 26', 'The works were burned on Friday Jun 26 (Compiler) or began on Thursday Jun 25 (Adams Sentinel and a Tribune letter)', DOC, CONF, ['cmp_stevens', 'trib2', 'sen_french'], scenario=['A', 'B'], note='two dates carried, none chosen')
    r.el('time', 'time n/s (after ≈08:00)', base=6)
    r.el('place', 'Cashtown Pike,', base=5)
    r.el('place', '≈2 mi from camp', base=8)
    r.el('unit', 'Early’s division', "Early's letter (1886, printed by Hoke): the works were burned by his order, on his own responsibility; Col. French of Jenkins' command, with Early's division (Adams Sentinel)", DOC, SUP, ['hoke_order', 'sen_french'])
    r.el('event', 'Thaddeus Stevens’ Caledonia Furnace burned', base=1)
    r.notclaimed('(structure-fire event for the building schedule)', "the plan's statement of how the product uses the event (a design note), not a historical claim")
    r.gap('plan note', 'Time of burning not stated;', 'The hour of the burning', note='no held text states the hour', search=[look(r, "the hour of the burning of the works", r"(caledonia|iron.?works|stevens.{0,12}(iron|furnace|works)).{0,200}(o.?clock|a\. ?m\.|p\. ?m\.)", read="4 hits, all read: Antietam Iron Works (Maryland, a march of Jul 15); Pine Grove Iron Works (a Confederate march of Jul 4, heavy rain from 1 p. m.); Caledonia Springs (a scout report of Jul 7); the headquarters of a Union cavalry brigade at Caledonia Iron-works on Jul 7. None concerns the burning of Jun 25 or 26")])
    r.el('plan note', '“about 2 miles out”', base=8)
    return r


def T1_006():
    r = R('T1-006', tags='ABT-Early; OR-Gordon')
    r.cite_re('e_mil', 2, r"had encountered a regiment of militia, which fled at the first approach", expect='R470')
    s_m = look(r, "that Early knew the force at Gettysburg was militia before the column was split", r"militia.{0,120}gettysburg", read="11 hits, all read: Early p. 465 (three: the militia force pursued by French, the 26th Pennsylvania Militia of 800 or 900 men which arrived the night before and fled, the fugitive militia pursued), Ewell p. 443 (White routed the 26th Pennsylvania Militia in front of Gettysburg), a report that places about 50 of the 26th at a bridge after their retreat from Gettysburg, two reports of the 20th New York State Militia (Union, at Gettysburg July 2 and 4), two lines of the Addenda list of militia, two index lines. None puts the knowledge that it was militia before the column was split: Early learned of the regiment of militia from the prisoners taken by his cavalry after Gordon's advance had met it")
    s_1 = look(r, "Gordon's brigade strength about 1,900", r"gordon.{0,250}(1,9\d\d|1900|nineteen hundred)", read="no hit in the three volumes of the Official Records")
    s_cm = look(r, "'Comanche' as a name of White's battalion", r"comanche", read="no hit in the three volumes of the Official Records")
    s_cm2 = look(r, "'Comanche' in Hoke and the history of Adams County", r"comanche", names=['hoke', 'hist86', 'jacobs'], read="1 hit, read: a passage of the county history of 1886 on the Indian tribes of 1873 (Comanches among the Plains tribes who sent children to a school); unrelated to White's battalion")
    m26(r)
    borrow(r, 'T1-005', 'early_french')
    r.el('time', 'Jun 26 morning', 'On the morning of the 26th Early moved toward Gettysburg and at the forks sent Gordon on the pike', DOC, SUP, ['m26', 'split'])
    r.el('place', 'West of Cashtown', 'At the forks of the road about 1 1/2 miles from Cashtown Early sent Gordon on the pike through Cashtown and went himself by Hilltown', DOC, SUP, ['forks'])
    r.el('unit', 'Gordon’s brigade', 'Gordon was detached by Early from the division with his brigade (Gordon: with a battalion of cavalry under Lt. Col. White)', DOC, SUP, ['gord', 'forks'])
    r.gap('count', '(≈1,900)', "Gordon's brigade numbered about 1,900", search=[s_1], note='no strength of the brigade in the held reports')
    r.el('unit', 'with White’s 35th Va Cav Bn', "Gordon was sent with a battalion of cavalry under Lt. Col. White (Gordon); White's battalion (Early)", DOC, SUP, ['gord', 'split'], note='the number 35th is not in the passages')
    r.gap('unit', '(“Comanches”);', "White's battalion was called the Comanches", search=[s_cm, s_cm2])
    r.el('unit', 'Early with rest and French’s cavalry', "Early went with the rest of the division by Hilltown; French's cavalry (Early)", DOC, SUP, ['forks', 'early_french'])
    r.el('action', 'Early learns militia is in Gettysburg and splits column:', 'Early heard on the road that there was probably a force at Gettysburg, size unknown, and split the column at the forks; the militia regiment became known from prisoners after the encounter', DOC, PART, ['heard', 'e_mil'], search=[s_m],
         note="the report says 'probably a force', and that it was a regiment of militia from the prisoners after Gordon's advance met it")
    r.el('action', 'Gordon and White take the Cashtown (Chambersburg) Pike,', 'Gordon with White took the pike through Cashtown toward Gettysburg', DOC, SUP, ['split', 'forks'])
    r.el('action', 'Early’s main body the ... Hilltown Rd', 'Early moved with the rest of the division to the left through Hilltown to Mummasburg', DOC, SUP, ['route', 'forks'])
    r.el('plan note', 'Gordon’s own report says only that he was detached with White on a different road', base=3)
    return r


def T1_007():
    r = R('T1-007', tags='ABT-Early')
    s_st = look(r, "arrival at a rail station", r"(depot|station).{0,100}(26th|twenty-sixth|jennings)|(26th|twenty-sixth|jennings).{0,100}(depot|station)", names=['jacobs', 'compiler'], read="no hit in Jacobs or the Compiler that puts the regiment at the Gettysburg station")
    r.el('time', 'Jun 26 ≈09:00', 'The regiment (less the detail) arrived at 9 a. m. on Jun 26 (Jacobs) or the night of Jun 25 (Early: arrived the night before; regimental monument; county history: Thursday)', DOC, CONF, ['jac_9', 'early_night', 'mon_25', 'hist_thu'], scenario=['A', 'B'])
    r.el('place', 'Gettysburg rail station', 'The regiment reached Gettysburg (Jacobs: from their camping-ground); the train was held at Swift Run, six miles below', DOC, PART, ['jac_9', 'cmp_swift', 'penny_acc'], search=[s_st],
         note='no held text puts the arrival at the station of Gettysburg')
    r.el('unit', '26th Pennsylvania', 'The Twenty-sixth Pennsylvania Militia (Early: 800 or 900 men; Jacobs: 735 men)', DOC, SUP, ['early_800', 'jac_735'])
    borrow(r, 'T1-008', 'jac_hall')
    r.el('unit', 'Emergency Militia (Col. W.W. Jennings)', 'The regiment of Pennsylvania volunteer militia under Col. Jennings (Jacobs: Jennings, Colonel of the regiment; county history: Col. Jennings and his command)', DOC, SUP, ['jac_hall', 'hist_735', 'hist_thu'])
    r.el('action', 'Arrives by train', base=6)
    return r


def T1_008():
    r = R('T1-008', tags='ABT-Early; CAV-HN')
    s_p = look(r, "the purpose of sending the regiment west (to delay the Confederates)", r"haller.{0,300}(delay|retard|check|oppose|resist|skirmish)|(delay|retard|check|oppose|resist).{0,200}haller", names=['jacobs', 'bl3', 'pa14', 'hist86', 'compiler'],
             read="1 hit, read: History of Adams County (1886): Major Haller sent to Gettysburg on Saturday Jun 20, and the earlier company 'caused some delay in the enemy's approach' (an earlier company, not the 26th, and not the order of Jun 26); no passage states the purpose of the order of Jun 26")
    r.el('time', 'Jun 26 10:30', base=2)
    r.el('place', 'Chambersburg Pike west of town', base=4)
    r.el('unit', '26th PA Militia;', 'The 26th Pennsylvania Militia was sent forward on the Chambersburg turnpike', DOC, SUP, ['jac_hall', 'rich_10'])
    r.el('unit', 'Co. B, 21st PA Cav (Adams County Cavalry, Capt. Robert Bell)', base=3)
    r.el('action', 'Maj. Haller orders Jennings west', base=1)
    r.el('action', 'to delay the Confederates', 'The order was given to delay the Confederates', INF, X, (), search=[s_p], note='no passage states the purpose')
    return r


ROWS = [T1_003, T1_004, T1_005, T1_006, T1_007, T1_008]
