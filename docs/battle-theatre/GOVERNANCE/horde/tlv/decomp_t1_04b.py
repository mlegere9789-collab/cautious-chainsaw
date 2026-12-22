"""T1 series, batch 4 part b: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_TABLE = "a table of the plan (conflicts, gaps and sources to acquire) which the page extraction ran into this row; its entries are claims of other rows and of the conflict register, not of this row"
NC_DUP = "the printed row repeats a fragment of itself (a duplicate of the extraction); the claim is carried by the first copy and the full copy"
S = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']


def T1_118():
    r = R('T1-118', tags='SS; OR-Rodes; ART-Carter')
    s_f = look(r, "a loss of Fry's battery at Oak Hill", r"fry'?s battery.{0,200}(killed|wounded|loss)|(killed|wounded|loss).{0,100}fry'?s battery")
    r.gap('time', 'Jul 1 ≈12:30', 'The artillery duel started at 12:30', search=[look(r, "an hour of 12:30 for Carter's guns opening", r"carter.{0,250}(12|twelve)[: .]?30")], note="Carter: his battalion was ordered forward and soon opened fire; the National Park Service has the guns on Oak Hill by noon (an inference)")
    r.el('place', 'Oak Hill', base=5, note=None)
    r.el('unit', 'Rodes’ division (Carter’s guns; Carter’s and Fry’s batteries enfilade)', base=1, search=[s_f])
    r.el('action', 'Forms on Oak Hill;', base=6)
    r.el('action', 'artillery duel starts;', base=4)
    r.el('action', 'Page’s battery takes heavy loss (2 killed, 2 mortally wounded, 26 wounded, 17 horses);', base=3)
    r.el('action', 'Carter’s battery 4 killed and 7 wounded', base=2)
    r.el('plan note', 'Time 12:30 (SS) vs 12:30- 13:00;', 'The hour of the artillery duel: by noon (NPS cultural landscape report); Rodes\' troops reached Oak Hill at 1 o\'clock (NPS handbook, 1954); Doles formed about 1', INF, CONF, ['nps_noon', 'nps_1', 'doles1'], scenario=['A', 'B', 'C'])
    r.el('plan note', 'casualty values are from Carter’s report', base=2, note=None)
    return r


def T1_119():
    r = R('T1-119', tags='W-FD')
    s_t = look(r, "an arrival of Pettigrew's and Brockenbrough's brigades at about 12:30", r"(pettigrew|brockenbrough).{0,250}(12|twelve)[: .]?30|(12|twelve)[: .]?30.{0,250}(pettigrew|brockenbrough)")
    r.gap('time', 'Jul 1 ≈12:30', 'Pettigrew and Brockenbrough arrived at Herr Ridge at about 12:30', search=[s_t], note='the brigade of Pettigrew stood about half an hour behind the batteries and advanced later (Jones); no hour of arrival')
    r.el('place', 'Herr Ridge', 'The names Buford\'s Ridge, McPherson\'s Ridge and Herr\'s Ridge for the three undulations west of the town (Bachelder); Pettigrew\'s brigade deployed about 2.5 miles from the town', DOC, SUP, ['bach_r1', 'bach_r3', 'j_dep'])
    r.el('unit', 'Pettigrew; Brockenbrough', "Pettigrew's brigade moved down the pike early on Jul 1 and was held in reserve; Hill: Heth's whole division was thrown into line", DOC, SUP, ['j_early', 'h_res', 'hill_line'])
    r.el('action', 'Arrive', 'Pettigrew\'s brigade stood about half an hour behind the batteries, advanced half a mile to a skirt of woods (Jones); Brockenbrough also named', DOC, PART, ['j_half', 'j_brock'], note='the minute of arrival of each brigade is not stated')
    return r


def T1_120():
    r = R('T1-120', tags='SS; Beale; W-FD')
    s_a = look(r, "Howard expecting the corps 'a little after one'", r"a little after (1|one)")
    r.el('time', 'Jul 1 ≈12:30-13:00', "About 12.30 p. m. (Buford's message) the head of the Eleventh Corps entered the town (Howard); the 75th Ohio about 1 p. m.; the 17th Connecticut between 1 and 2", DOC, CONF, ['h1230', 'harris1', 'brady12'], scenario=['A', 'B', 'C'])
    r.el('place', 'Town, Baltimore Pike / Emmitsburg Rd', "The Third Division left camp near Emmitsburg at 7 a. m. for Gettysburg by Horner's Mills; the head of the column through the town", DOC, PART, ['s7', 'h_route', 'h_head'], note='the route is not by the Baltimore pike in the passages; the plan puts the streets')
    r.el('unit', 'XI Corps (Barlow, Schurz)', base=2)
    r.el('action', 'Head arrives, marching through the streets;', base=5)
    r.el('action', 'Howard’s report: “about twelve-thirty”;', base=5)
    r.gap('action', 'Howard expected the corps “a little after one”', 'Howard expected the corps a little after one', search=[s_a], note="Howard's report gives the orders at 3.30 a. m. and 8 a. m. and the head of column about 12.30")
    r.el('plan note', '“Before noon” (W-FD); 12:30 (Howard via Beale); 12:30-13:00 (SS)', 'Dilger arrived about 10 a. m.; Bancroft\'s battery reached the town at 11 a. m.; the head of column about 12.30', DOC, CONF, ['dil10', 'ban11', 'h1230'], scenario=['A', 'B', 'C'])
    nc_tail(r, 'Rodes’ attack', NC_TABLE)
    return r


def T1_121():
    r = R('T1-121', tags='OR-Doles')
    recut(r, 'T1-121', 'd1pm', ['This brigade was formed into line of battle about 1 p. m. July 1, in front of Gettysburg, Pa. We occupied the left of', "General Rodes' division"], 'd1')
    s_m = look(r, "a move of Doles' brigade at about 15:30", r"doles.{0,250}(3\.30|half past three|3:30)|(3\.30|3:30).{0,150}doles")
    r.el('time', 'Jul 1 ≈13:00', 'The brigade was formed into line of battle about 1 p. m. on Jul 1', DOC, SUP, ['d1', 'w13'])
    r.el('place', 'Rodes’ left, in front of Gettysburg', base=4)
    r.el('unit', 'Doles’ brigade (4th, 12th, 21st, 44th GA)', base=3)
    r.el('action', 'Forms battle line', 'The brigade was formed into line of battle in front of Gettysburg', DOC, SUP, ['d1'])
    r.el('plan note', 'Doles formed ≈13:00', 'The brigade was formed into line of battle about 1 p. m. on Jul 1 (Doles)', DOC, SUP, ['d1', 'w13'])
    r.el('plan note', 'and moved ≈15:30', "Doles: the enemy's cavalry picket appeared in force on the brigade's front and left flank (3.30); Mercer: at about 4 o'clock the brigade was drawn up in line", DOC, PART, ['d_cav', 'd330', 'm4'], search=[s_m], note='no report gives a move of the brigade as a whole at about 15:30')
    return r


def T1_122():
    r = R('T1-122', tags='OR-Doubleday')
    r.el('time', 'Jul 1 ≈13:00-13:30', "About 12.30 p. m. the firing became general along the whole line (Coulter); Baxter's brigade reached the front about 11", DOC, CONF, ['c1230', 'b11'], scenario=['A', 'B', 'C'])
    r.el('place', 'Oak Ridge', 'Baxter formed on the right of Wadsworth\'s division on the ridge', DOC, SUP, ['d_baxter'])
    r.el('unit', 'Baxter’s and Paul’s brigades (Robinson)', "Baxter's brigade; Robinson sent for and brought up the First Brigade (Paul's)", DOC, SUP, ['d_baxter', 'r_first', 'd_paul'])
    r.el('action', 'Move to the right of Wadsworth', base=3)
    return r


def T1_123():
    r = R('T1-123', tags='WHN-Hancock')
    r.el('time', 'Jul 1 ≈13:10', base=1, note=None)
    r.el('place', 'Taneytown', base=5)
    r.el('unit', 'Butterfield (Meade’s staff)', 'The dispatch signed for the headquarters of the army (Butterfield)', DOC, SUP, ['d_sign'])
    r.el('action', 'Dispatch orders Hancock to take command at the front', base=2)
    return r


def T1_124():
    r = R('T1-124', tags='SS; NPS-Sem; W-FD')
    s_i = look(r, "Lee learning on arrival that the restriction on a general engagement had been ignored", r"lee.{0,300}(arrived|reached).{0,300}(general engagement).{0,200}(brought on|ignored|against)")
    r.el('time', 'Jul 1 ≈13:30', 'Lee on the ridge with Hill when Fremantle came in sight at 4.30 p. m.; Pendleton: Lee arrived about two P. M.; Longstreet (1896): from about three o\'clock', DOC, CONF, ['fre', 'pend', 'long'], scenario=['A', 'B', 'C', 'D', 'E', 'F'])
    r.el('place', 'Herr Ridge', "Lee on the ridge with Hill (Fremantle)", DOC, PART, ['fre'], note='Herr Ridge by name is not in the passage')
    r.el('unit', 'Lee', base=1)
    r.gap('action', 'Arrives and learns the restriction on bringing on a general engagement was ignored;', 'Lee, on arriving, learned that the restriction on bringing on a general engagement had been ignored', search=[s_i], note="Lee had told Ewell that he did not want a general engagement till the rest of the army came up; Hill, not Lee, ordered Heth to advance (Lee's report)")
    r.el('action', 'Heth’s request to attack refused, then allowed', base=5)
    r.el('plan note', 'LEE ARRIVAL: 13:30 (SS; NPS-Sem) vs ≈14:30 (W- FD; W-BG implied) vs Hill OR gives no arrival time', "Lee's arrival: about 2 p. m. (Pendleton), about 3 o'clock (Longstreet), the evening hour of Fremantle's arrival; the report of Hill gives none", DOC, CONF, ['pend', 'long', 'fre'], scenario=['A', 'B', 'C', 'D', 'E', 'F'])
    r.el('plan note', 'Clock offset of about 20 min between Union and Confederate sources may explain part of this spread (inferred; no source states the reconciliation).', 'A clock offset of about 20 minutes explains part of the spread', INF, X, (), note='no source states it (the plan\'s own note)')
    nc_tail(r, 'Hancock’s arrival', NC_TABLE)
    return r


def T1_125():
    r = R('T1-125', tags='NPS-Sem')
    recut(r, 'T1-125', 'e_barlow', ['consisting of a diviision of the Eleventh Corps,', 'by Brigadier-General Barlow, of the Federal army'], 'eb')
    r.gap('time', 'Jul 1 ≈13:30', 'The deployment began about 13:30', note='Hays: a little after 2 o\'clock; Gordon: about 3 p. m.; Early gives no hour', search=[look(r, "an hour for Early's deployment opposite the Eleventh Corps", r"early.{0,300}(deploy|line of battle).{0,200}(1|one|half past one)[ .]?30")])
    r.el('place', 'Opposite XI Corps', 'The Union force first engaged was a division of the Eleventh Corps commanded by Barlow, on the hill west of Rock Creek (Early)', DOC, SUP, ['eb', 'e_hill', 'e_wood'])
    r.el('unit', 'Early’s division', base=1)
    r.el('action', 'Begins deploying opposite XI Corps', 'Early formed his line across the Heidlersburg road: Gordon on the right, Hoke\'s brigade; Jones\' battalion in a field on the left of the road', DOC, CONF, ['e_line', 'e_art', 'h_2', 'g_3'], scenario=['A', 'B'], note="Hays formed a little after 2 o'clock; Gordon was ordered forward about 3 p. m.")
    return r


def T1_126():
    r = R('T1-126', tags='NPS-Sem; W-FD; SS; OR-')
    r.el('time', 'Jul 1 ≈13:30-14:00', "Ewell's forces advanced about 1.30 p. m. (Doubleday); 26th Alabama engaged about 12 m.; Lee, Hill, Howard: about 2.30 or 2.45 p. m.; Rodes's order to attack at 2:30 (Battles and Leaders)", DOC, CONF, ['d130', 'good12', 'lee230', 'hill230', 'how245', 'bl230'], scenario=['A', 'B', 'C', 'D', 'E', 'F'])
    r.el('place', 'Oak Ridge', 'Rodes\' division on the right flank of the First Corps', DOC, PART, ['r_conf'], note='Oak Ridge by name is not in the passages')
    r.el('unit', 'Rodes’ division', base=5, note=None)
    r.el('action', 'Launches an ... uncoordinated attack on I Corps’ right flank', base=5)
    r.el('plan note', 'RODES ATTACK: shortly ... after 13:30 (NPS-Sem) / ≈14:00 (W-FD) / ≈14:30 (SS) / “about 1:30” (Doubleday on Ewell’s attacks)', 'Doubleday: about 1.30; Lee and Hill: about 2.30; Rodes at 2:30 (B&L); a Pennsylvania regiment (90th)', DOC, CONF, ['d130', 'lee230', 'bl230', 'pa230'], scenario=['A', 'B', 'C', 'D', 'E', 'F'])
    r.el('plan note', 'Clock offset of about 20 min between Union and Confederate sources may explain part of this spread (inferred; no source states the reconciliation).', 'A clock offset of about 20 minutes explains part of the spread', INF, X, (), note="the plan's own inference; no source states it")
    for sp in ('Jul 1 ≈13:30-14:00', 'Oak Ridge', 'Rodes’ division', 'Launches an', 'RODES ATTACK: shortly', 'NPS-Sem; W-FD; SS; OR-', 'documented'):
        r.notclaimed(sp, NC_DUP)
    r.notclaimed('Doubleday', "the end of the tag 'OR-Doubleday', wrapped to a later line of the printed row")
    return r


def T1_127():
    r = R('T1-127', tags='SS; W-FD; EARTH-CH')
    s_d = look(r, "the dimensions of the Cemetery Hill works of Jul 1", r"(cemetery hill|batter(y|ies)).{0,200}(earthwork|breastwork|epaulement).{0,100}(feet|inches|height|thick)")
    r.el('time', 'Jul 1 ≈14:00', 'At about 2 o\'clock Steinwehr arrived with his division near Gettysburg; at dusk the batteries were placed under the hill; digging begins at dusk (Wiedrich)', DOC, CONF, ['st_2', 'w_dusk'], scenario=['A', 'B'], note='arrival about 14:00; the digging of the batteries at dusk')
    r.el('place', 'Cemetery Hill', base=2, note=None)
    r.el('unit', 'Steinwehr’s division (Coster’s brigade; Wiedrich’s battery; two batteries per W-FD)', base=2)
    r.el('action', 'Arrives', base=1, note=None)
    r.el('action', 'and begins digging (earthwork start, Cemetery Hill)', 'Each gun of those batteries had a small earthwork thrown up in its front for partial shelter (Hunt); at dusk the batteries were placed; infantry and a second battery also built works on or near Cemetery Hill on Jul 1, after the engagement (Roath; Whittier)', DOC, CONF, ['hunt_ew', 'w_dusk', 'roath', 'whit'], scenario=['A', 'B'], note="the works were dug at dusk and in the night, not at 14:00 on arrival")
    r.el('plan note', 'W-FD: held as the rallying point;', 'Howard established his headquarters near the cemetery on the highest point north of the town', DOC, SUP, ['h_hq'])
    r.gap('plan note', 'dimensions of work not documented', 'The dimensions and profile of the works', search=[s_d], note="Hunt: a small earthwork for each gun; no dimensions")
    return r


def T1_128():
    r = R('T1-128', tags='W-FD')
    r.el('time', 'Jul 1 ≈14:00', base=3)
    r.el('place', 'Oak Ridge / plain north of town', 'The two divisions advanced through the town to the plain north of it', DOC, SUP, ['s_sch', 's_first'])
    r.el('unit', 'XI Corps (Schurz’s division under Schimmelfennig;', base=1)
    r.el('unit', 'Barlow’s right on the knoll)', base=2)
    r.el('action', 'Deploys north of town', base=2, note=None)
    r.el('action', 'after Rodes takes Oak Hill first;', 'The deployment follows Rodes\' taking of Oak Hill', DOC, X, (), note='the reports give the hours of both; the order is not stated', search=[look(r, "the Eleventh Corps deploying after Rodes took Oak Hill", r"(oak hill|oak ridge).{0,200}(before|first).{0,200}(eleventh corps|schurz|barlow)")]) 
    r.el('action', 'Barlow occupies Barlow’s (Blocher’s) Knoll', base=5)
    return r


def T1_129():
    r = R('T1-129', tags='W-FD; SS; OR-Rodes')
    borrow(r, 'T1-130', 'r_wall')
    borrow(r, 'T1-130', 'i_wall')
    borrow(r, 'T1-130', 'pat_fence')
    s_s = look(r, "Iverson advancing without scouting", r"iverson.{0,300}(without|no).{0,40}(scout|reconnoi|skirmish)")
    r.el('time', 'Jul 1 ≈14:00-14:30', "Rodes: Iverson's brigade caused to advance as O'Neal received the order; hours of the attack 1.30 to 2.30", DOC, CONF, ['r_cause', 'r_hand'], scenario=['A', 'B'])
    r.el('place', 'Mummasburg Rd, Oak Ridge', "Iverson's line 'as straight as a dress parade' (the dead and wounded)", DOC, PART, ['i_500'], note='the Mummasburg road is not in the passage')
    r.el('unit', 'Iverson’s brigade (NC) vs Baxter’s six regiments', 'Iverson\'s brigade; Baxter\'s brigade (the 88th Pennsylvania, 97th New York and others)', DOC, PART, ['r_cause', 'i_wall', 'pat_fence'], note='six regiments are not counted in the passages')
    r.gap('action', 'Iverson advances without scouting;', 'Iverson advanced without scouting', search=[s_s], note="Iverson had been instructed to wait until his skirmishers were hotly engaged before moving forward (Iverson)")
    r.el('count', '≈800 casualties of 1,350', "Iverson: 500 of his men were left lying dead and wounded on a line as straight as a dress parade; the casualty return gives the brigade's total", DOC, CONF, ['i_500', 'tab820'], scenario=['A', 'B'], note='500 (Iverson) and the return of the army; the strength 1,350 is not in the passages')
    r.el('plan note', 'Rodes OR: Iverson first; W-FD: O’Neal first', "Rodes caused Iverson's brigade to advance and at the same moment gave O'Neal the order; Iverson: learning that the Alabama brigade on his left was moving, he advanced at once", DOC, CONF, ['r_cause', 'i_learn'], scenario=['A', 'B'])
    return r


def T1_130():
    r = R('T1-130', tags='EARTH-Sem; W-FD')
    r.el('time', 'Jul 1 ≈14:00-15:00', "Iverson suffered from the fire from behind a stone wall (Rodes; Iverson)", DOC, PART, ['r_wall'], note='no hour in the passage')
    r.el('place', 'Oak Ridge', 'A stone fence along the eastern boundary of the Forney farm on Oak Ridge (NPS study)', INF, SUP, ['nps_forney', 'nps_used'])
    r.el('unit', 'Baxter’s brigade', 'The 88th Pennsylvania (Baxter\'s brigade) in line along a stone fence; the 97th New York behind a wall', DOC, SUP, ['pat_fence', 'wh_wall'])
    r.el('action', 'Lies behind a stone wall on Oak Ridge', base=1)
    r.el('plan note', 'The sources do not describe this wall as built during the battle (presumed pre-existing, inferred)', "A stone fence ran along the eastern property boundary of the Forney farm on Oak Ridge; troops used it (NPS); the passages do not say the wall was built in the battle", INF, SUP, ['nps_forney', 'nps_used', 'nps_bp'])
    return r


def T1_131():
    r = R('T1-131', tags='W-FD; OR-ONeal; OR-Rodes')
    r.el('time', 'Jul 1 ≈14:00-15:00', "O'Neal's brigade went into action in some confusion; the hour is not stated", DOC, PART, ['r_three'])
    r.el('place', 'Oak Ridge', 'The Alabama brigade attack; Rodes\' line', DOC, PART, ['r_three'], note='Oak Ridge is not named in the passage')
    r.el('unit', 'O’Neal’s brigade (3 regiments; 5th AL held back)', base=1)
    r.el('action', 'Attacks piecemeal,', 'The Alabama brigade went into action in some confusion with only three regiments (Rodes); O\'Neal: ordered forward with the Sixth, Twelfth and Twenty-sixth', DOC, SUP, ['r_three', 'o_fwd'])
    r.el('action', 'repulsed', base=4)
    r.el('plan note', 'held back', base=2, note=None)
    return r


def T1_132():
    r = R('T1-132', tags='ENV-Strategy; ENV-BG')
    s_t = look(r, "temperatures of Jul 1 at 14:00", r"thermometer|fahrenheit|meteorolog")
    s_b = look(r, "a warm southern breeze on Jul 1", r"(southern|south) breeze|breeze.{0,60}south|gentle.{0,40}breeze")
    r.notclaimed('Environment', "the plan's label of the actor of a weather row (the weather of the area), not a claim")
    r.el('time', 'Jul 1 14:00', 'Schurz: the weather was sultry when the Third Division double-quicked into the town; Davis: the men were exhausted by the heat and the severity of the engagement', DOC, PART, ['sch_sultry', 'dav_heat'], note='the afternoon of Jul 1')
    r.el('place', 'Gettysburg area', 'The town and the field north of it', DOC, SUP, ['sch_sultry', 'dav_heat'])
    r.el('count', '76 F;', 'The temperature was 76 F at 14:00', PP, PROC, (), search=[s_t], note='a value of the weather model; no held text gives a reading for Jul 1')
    r.el('event', 'very cloudy,', 'The sky was very cloudy', DOC, CONF, ['will_rain', 'koe_rain', 'prey_show'], scenario=['A', 'B'], note='rain in the morning (119th New York, 58th New York), a shower (104th New York); Jacobs\' words are not in the held text')
    r.el('event', 'warm S breeze;', 'A warm southern breeze', DOC, X, (), search=[s_b], note='sultry weather (Schurz); no breeze is stated')
    r.el('event', 'mostly dry ground', 'The ground was mostly dry', DOC, CONF, ['will_rain', 'koe_stop'], scenario=['A', 'B'], note="the rain ceased (58th New York); the roads were muddy in the morning")
    return r


def T1_133():
    r = R('T1-133', tags='OR-Hill')
    r.el('time', 'Jul 1 ≈14:30', "About 2.30 o'clock the right wing of Ewell's corps appeared on Hill's left (Hill; Lee); about 3 p. m. (Davis); about 3 o'clock (Engelhard)", DOC, CONF, ['h230', 'l230', 'd3', 'eng3'], scenario=['A', 'B'])
    r.el('place', 'Hill’s left', base=1)
    r.el('unit', 'Ewell’s right wing', base=1, note=None)
    r.el('action', 'Appears on Hill’s left,', base=1, note=None)
    r.el('action', 'forming a right angle', base=2)
    return r


ROWS = [T1_118, T1_119, T1_120, T1_121, T1_122, T1_123, T1_124, T1_125, T1_126, T1_127, T1_128, T1_129, T1_130, T1_131, T1_132, T1_133]
