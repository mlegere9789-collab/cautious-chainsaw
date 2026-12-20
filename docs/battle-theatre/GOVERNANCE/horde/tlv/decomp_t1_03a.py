"""T1 series, batch 3 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_NEXTDAY = "the heading of the next period of the plan, which the extraction ran into this row; it is the claim of that period's own rows, not of this row"
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_LABEL = "the plan's label of the place or actor of an environment row, not a claim"


def comp(r, facet, span, claim, cites, note=None):
    """a computed (sun, moon, twilight) value: plausible-procedural, marked as computed"""
    return r.el(facet, span, claim, PP, 'computed', cites, note=note)


def T1_070():
    r = R('T1-070', tags='ENV-Astro')
    s_o = look(r, "overcast skies on the morning of Jul 1", r"overcast", names=['jacobs'])
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 1 02:33-04:02', 'Astronomical twilight begins 02:33 LMT and civil twilight 04:02 LMT', ['tw_astro', 'tw_civil'])
    comp(r, 'event', 'Astronomical twilight begins 02:33,', 'Astronomical twilight begins 02:33:01 LMT (project ephemeris 02:33.02)', ['tw_astro', 'repo_tw'])
    comp(r, 'event', 'nautical 03:21,', 'Nautical twilight begins 03:20:54 LMT (project ephemeris 03:20.90)', ['tw_naut', 'repo_tw'])
    comp(r, 'event', 'civil 04:02 (LMT)', 'Civil twilight begins 04:02:10 LMT (project ephemeris 04:02.17)', ['tw_civil', 'repo_tw'])
    comp(r, 'plan note', 'Computed, not cross- checked against USNO;', 'The twilight times are computed by two methods that agree within 0.1 minute; no comparison with the Naval Observatory tables', ['tw_astro', 'repo_tw'])
    r.el('plan note', 'overcast skies make the sky gradient subdued', 'Overcast skies made the sky gradient subdued; the Illinois monument volume (1891 recollection): the sun rose in splendor, no cloud dimmed the sky', INF, CONF, ['bev_dawn'], scenario=['S1', 'S2'], search=[s_o])
    return r


def T1_071():
    r = R('T1-071', tags='A-Gaps')
    r.el('time', 'Jul 1 pre-dawn NIGHT', 'Gamble: the squadron on picket in front gave notice of the enemy about 3 miles out; the picket posts east of Marsh Creek (Illinois monument volume)', DOC, PART, ['gam_notice', 'bev_pick'], note='the night itself is not described; pickets are stated for the morning of Jul 1')
    r.el('place', 'Buford’s vedette lines west of Gettysburg (Marsh Creek,', 'The 8th Illinois squadron two miles out on the pike and the ridge east of Marsh Creek picketed', DOC, SUP, ['bev_pick'])
    r.el('place', 'Chambersburg Pike,', 'Strong cavalry pickets about a mile and a half out; the enemy\'s pickets within 4 miles on the Cashtown road; Gamble deployed across the Chambersburg road', DOC, SUP, ['cal_pick', 'buf_pick', 'bates_dep71'])
    r.el('place', 'Fairfield Rd,', "The 12th Illinois and 3d Indiana picketed the ridge to the right of the 8th Illinois pickets; the 8th New York sent a party", DOC, PART, ['bev_pick2'], note='the Fairfield road is not named in the passages')
    r.el('place', 'Mummasburg Rd)', 'Devin was deployed across the Mummasburg and Carlisle roads; Devin\'s brigade picketed to the north and the north-east', DOC, SUP, ['bates_dep71', 'bev_devin'])
    r.el('unit', 'Buford’s brigades (Gamble, Devin)', base=6)
    r.el('event', 'Vedette and picket positions, Lt. Marcellus Jones’ post: not found', 'Posts of the 8th Illinois: one in the pike, three south of the pike, two north, one in advance at the blacksmith shop; Lt. Jones commanded the picket line and stood in the pike; the advance post on the Chambersburg road a corporal and three men (Cheney)', DOC, PART,
          ['bev_pick', 'bev_jones', 'chen_post'], scenario=['S1', 'S2'], note='found in part: posts of the 8th Illinois and the post of Jones; coordinates of individual vedettes are not stated; the place of the advance post differs by account')
    r.notclaimed('Source to acquire: Buford OR report, Gamble OR report, Michigan/Illinois regimental histories', NC_SRC)
    return r


def T1_072():
    r = R('T1-072', tags='OR-Heth; NPS-Sem')
    r.el('time', 'Jul 1 pre-dawn NIGHT', 'The picket line east of Marsh Creek stood on the morning of Jul 1 (Illinois monument volume); the night is not described', DOC, PART, ['bev_pick'])
    r.el('place', 'Marsh Creek crossing and Chambersburg Pike, about 3 mi west of town', 'Contact with the enemy advance about 3 miles from Gettysburg (Hill; Gamble); the 8th Illinois squadron two miles out on the pike picketing the ridge east of Marsh Creek; the 9th New York advance post at the bridge over Willoughby Run (Cheney)', DOC, CONF, ['hill_3mi', 'gam_3mi', 'bev_pick', 'chen_run'], scenario=['S1', 'S2'])
    r.el('unit', 'Buford’s pickets (Gamble’s brigade)', 'Gamble: the squadron on picket in front; the 8th Illinois picket line', DOC, SUP, ['gam_3mi', 'bev_pick'])
    r.el('event', 'Fallback placement of vedettes along Marsh Creek and the pike', 'A fallback placement of vedettes along Marsh Creek and the pike', PP, PROC, (), note='a design placement, marked as such')
    r.el('event', 'so that the 07:30 contact has a visible picket line', 'A visible picket line at the contact of 07:30', PP, PROC, (), note='a design purpose, marked as such')
    r.el('plan note', 'Anchored only by the documented contact about 3 mi out and the Marsh Creek crossing;', 'The documented contact about 3 miles out and the picket line east of Marsh Creek', DOC, SUP, ['hill_3mi', 'gam_3mi', 'bev_pick'])
    r.notclaimed('not a claim about individual post positions', "the plan's own declaration that no individual post position is claimed")
    return r


def T1_073():
    r = R('T1-073', tags='A-Gaps')
    s_c = look(r, "civilian activity at dawn: lights, sentries, burials, fires", r"(citizens|civilians|inhabitants).{0,150}(dawn|daybreak|before sunrise|early (in the )?morning)", names=['jacobs', 'pierce', 'compiler'])
    r.el('time', 'Jul 1 pre-dawn NIGHT', 'The Pierce household woke early on the morning of Jul 1', DOC, PART, ['tp_early'], note='early morning; the pre-dawn night is not described')
    r.el('place', 'Gettysburg town', 'Washington Street (soldiers and wagons passing); the Pierce house', DOC, SUP, ['tp_pass', 'tp_early'])
    r.el('unit', 'Civilians', 'The Pierce household and sisters; citizens conversing with troopers of Gamble\'s brigade', DOC, SUP, ['tp_early', 'bev_town'])
    r.el('event', 'Civilian activity before and at dawn: not found', 'The Pierce household woke early and breakfasted and the sisters prepared bouquets; soldiers and wagons passed along Washington Street; troopers conversed with friends in the town; the firing was first noticed between nine and ten o\'clock', DOC, PART,
          ['tp_early', 'tp_bf', 'tp_boq', 'tp_pass', 'bev_town', 'tp_fire'], search=[s_c], note='found for the morning; lights, sentries, burials, fires and activity before dawn are not stated')
    r.notclaimed('Diaries (Broadhead, Myers, McCreary, Pierce) in the primary-source library', NC_SRC)
    return r


def T1_074():
    r = R('T1-074', tags='SS')
    s_h = look(r, "Reynolds receiving Meade's orders at about 04:00", r"reynolds.{0,200}(4 a\. ?m|four o.?clock|4\.00)|(4 a\. ?m|four o.?clock).{0,200}reynolds")
    r.gap('time', 'Jul 1 ≈04:00', 'Reynolds received Meade\'s orders at about 04:00', search=[s_h], note='Howard received orders at 3.30 a. m.; Weld: Reynolds woke his staff on the morning of Jul 1')
    r.el('place', 'Moritz’s Tavern (≈6 mi south of town)', 'Moritz Tavern, about 7 miles from Gettysburg on the road from Emmitsburg (Weld); about 6 miles (the plan)', DOC, CONF, ['rey_hq', 'weld_7mi', 'weld_tav'], scenario=['A', 'B'], note='6 miles (the plan) against 7 miles (Weld, a diary printed in 1912)')
    r.el('unit', 'I Corps (Reynolds)', base=3)
    r.el('action', 'Reynolds receives Meade’s orders to march on Gettysburg', 'The army order of Jun 30: First Corps to Gettysburg; Reynolds woke his staff on the morning of Jul 1', DOC, PART, ['meade_ord', 'weld_wake'], search=[s_h], note='the receipt of the orders at an hour is not stated')
    r.el('action', 'with XI Corps in close support', base=2)
    r.notclaimed('Wikipedia says only “early morning”', "the plan's statement of what a lead says; not a claim of this row")
    return r


def T1_075():
    r = R('T1-075', tags='ENV-Astro; ENV-Strategy; ENV-ECW')
    s_c = look(r, "'very cloudy' on Jul 1", r"very cloudy|cloudy", names=['jacobs'])
    s_b = look(r, "a gentle warm southern breeze on the morning of Jul 1", r"(southern|south) breeze|breeze.{0,60}south|gentle.{0,40}breeze")
    s_b2 = look(r, "a gentle warm southern breeze on the morning of Jul 1", r"breeze", names=['jacobs', 'compiler'])
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 1 04:35', 'Sunrise 04:34:48 LMT on Jul 1 (project ephemeris 04:34.77)', ['sunrise', 'repo_sun'])
    comp(r, 'event', 'Sunrise (LMT).', 'Sunrise 04:34:48 LMT', ['sunrise', 'repo_sun'])
    r.el('event', 'Overcast all day (Jacobs: “very cloudy”);', 'The sky of Jul 1: clear at sunrise (Illinois monument volume, 1891: no cloud dimmed the sky); muggy and disagreeable at 8 a. m. with wet roads (Weld); very cloudy all day (Jacobs); rain on the Second Vermont Brigade\'s march (Stannard)', DOC, CONF,
          ['bev_dawn', 'weld_8', 'weld_rain', 'x3_stan_rain'], scenario=['S1', 'S2', 'S3', 'S4'], search=[s_c], note="Jacobs' words 'very cloudy' are not in the held text")
    r.gap('event', 'gentle warm southern breeze;', 'A gentle warm southern breeze', search=[s_b, s_b2])
    r.gap('event', 'shadows soft, no direct sun', 'Shadows soft, no direct sun', search=[s_c], note='the clear dawn of the Illinois volume and the muggy weather of Weld are the only statements')
    r.el('plan note', 'Sunrise computed;', 'Sunrise computed 04:34:48 LMT; the project ephemeris 04:34.77', PP, 'computed', ['sunrise', 'repo_sun'])
    r.el('plan note', 'sky documented', 'The sky of Jul 1 is documented: clear at sunrise (1891), muggy at 8 a. m. (Weld), rain on the Vermont brigade\'s march', DOC, CONF, ['bev_dawn', 'weld_8', 'x3_stan_rain'], scenario=['S1', 'S2', 'S4'])
    return r


def T1_076():
    r = R('T1-076', tags='OR-Heth; OR-Hill; SS; W- BG; ART-ConfOOB')
    r.el('time', 'Jul 1 ≈05:00', 'On July 1, at 5 a. m., Heth took up the line of march (Hill); ordered to move at 5 a. m. (Heth)', DOC, SUP, ['hill_5', 'heth_5'])
    r.el('place', 'Cashtown to Gettysburg, Chambersburg Pike', 'Heth took up the line of march from Cashtown on the pike toward Gettysburg', DOC, SUP, ['hill_5', 'heth_5'])
    r.el('unit', 'Heth’s division with Pegram’s artillery battalion (Crenshaw, Fredericksburg, Letcher, Pee Dee, Purcell);', base=3)
    r.el('unit', 'Archer’s and Davis’s brigades lead;', base=2)
    r.el('unit', 'Pender with McIntosh’s battalion follows;', 'Pender followed, with McIntosh\'s battalion of artillery', DOC, SUP, ['hill_5'])
    r.el('unit', 'Walker’s remaining artillery with Anderson', 'Walker\'s remaining artillery', DOC, PART, ['hill_5'], note="the passage gives Pegram's and McIntosh's battalions; Walker's remaining artillery with Anderson is not in it")
    r.el('action', 'Division begins the march;', base=1)
    r.el('action', 'foot columns on the pike', 'Foot columns on the pike', PP, PROC, (), note='a design rendering of the march of the division')
    r.el('plan note', 'W-FD/W-BG name two leading brigades;', base=2)
    r.el('plan note', 'W-GC wording “about 5 a.m. … advance” is sometimes misread as first contact', 'Heth took up the line of march at 5 a. m. (the start of the march); Archer\'s advance brigade encountered the enemy\'s advance later (Hill)', DOC, SUP, ['hill_5', 'hill_adv'])
    return r


def T1_077():
    r = R('T1-077', tags='OR-Hill')
    borrow(r, 'T1-076', 'hill_5')
    borrow(r, 'T1-029', 'anderson')
    r.el('time', 'Jul 1 morning', 'Anderson was directed to move in the same direction on the morning of Jul 1', DOC, SUP, ['hill_and'])
    r.el('place', 'Cashtown to Fayetteville road', 'The division halted at Fayetteville until Jul 1; Wright\'s brigade was within about 1 mile of Cashtown on the turnpike at about 10 a. m.', DOC, SUP, ['anderson', 'wri_10'])
    r.el('unit', 'Anderson’s division (Hill’s corps);', 'Anderson\'s division of Hill\'s corps', DOC, SUP, ['hill_and', 'anderson'])
    r.el('unit', 'Pender’s division', 'Pender followed Heth, with McIntosh\'s battalion, on Jul 1 (Hill)', DOC, SUP, ['hill_5'])
    r.el('action', 'Anderson ordered to march the same way in the morning', base=1, note=None)
    r.el('action', '(bivouacks about 2 mi behind the front that evening)', base=2)
    r.el('plan note', 'Start time not stated', 'The report states no hour for the start of Anderson\'s march; his Wright\'s brigade was stopped about 1 mile from Cashtown at about 10 a. m. and marched again at about 1 p. m.', DOC, SUP, ['hill_and', 'wri_10', 'wri_1'])
    return r


def T1_078():
    r = R('T1-078', tags='SS; OR-Doubleday')
    recut(r, 'T1-078', 'wad_order', ['the second brigade, brifcadier-general cutler, led the column, followed by the second maine battery, captain hall, the first brigade, brigadier-', 'meredith., bringing up the rear.'], 'wo')
    r.el('time', 'Jul 1 ≈05:00-07:00', 'The First Division moved from Marsh Creek on Gettysburg at 8 a. m. (Wadsworth); the artillery brigade received orders about 8 o\'clock; the staff moved off at 8 a. m.', DOC, CONF, ['wad_8', 'wain_8', 'weld_8', 'far_6', 'whe_7'], scenario=['S1', 'S2', 'S3'], note='the camp stirs at 05:00-07:00 (the plan, an inference); regiments began the march at 6, 7 and 8 o\'clock')
    r.el('place', 'Marsh Creek bivouacs, Emmitsburg Rd', 'The First Division moved from Marsh Creek on Gettysburg', DOC, SUP, ['wad_8'])
    r.el('unit', 'I Corps (Wadsworth’s 1st Division,', 'Wadsworth\'s First Division; the First Division: Cutler\'s brigade led, Hall\'s battery, Meredith\'s brigade in the rear', DOC, SUP, ['wad_8', 'wo'])
    r.el('unit', 'Rowley’s and Robinson’s divisions,', 'Doubleday remained to bring up the rest of the corps', DOC, PART, ['dbl_gap'], note="Rowley's (Third) and Robinson's (Second) divisions are not named in the passage")
    r.el('unit', 'Wainwright’s artillery brigade)', 'The artillery brigade received orders to march about 8 o\'clock on the morning of the 1st', DOC, SUP, ['wain_8', 'wain_order'])
    r.el('action', 'Corps camp stirs;', 'The camp stirs between 05:00 and 07:00', INF, X, (), note='no held text; Reynolds woke the staff early (Weld)')
    r.el('action', 'Doubleday is left to bring up the rest of the corps;', base=4)
    r.el('action', 'ordering of units on the road not documented', 'The First Division: Cutler\'s brigade led, then Hall\'s battery and Meredith\'s brigade; the corps marched in order', DOC, SUP, ['wo', 'wain_order'])
    r.el('plan note', 'Inferred from Reynolds’ 04:00 orders and 08:00 march', 'Reynolds\' staff woke on the morning of Jul 1 and moved off at 8 a. m. (Weld)', INF, SUP, ['weld_wake', 'weld_8'])
    return r


def T1_079():
    r = R('T1-079', tags='OR-Rodes; A-Gaps')
    r.el('time', 'Jul 1 morning', "Rodes' column by sunrise (Ewell; Rodes); Jones's brigade left camp at 7 a. m. (Johnson's division); by 10 a. m. Rodes and Early had moved from Heidlersburg (Jacobs)", DOC, CONF, ['ew_mid', 'rod_mid', 'jon_7', 'jac_10'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'Heidlersburg to Middletown road', 'Rodes\' division marched from Heidlersburg and turned toward Gettysburg on arriving at Middletown (Rodes); before reaching Middletown (Ewell)', DOC, CONF, ['ew_turn79', 'rod_mid'], scenario=['S4'])
    r.el('unit', 'Rodes’ division, Ewell’s II Corps', "Ewell moved with Rodes' division", DOC, SUP, ['ew_mid'])
    r.el('action', 'Marches toward Gettysburg;', 'Ewell moved with Rodes\' division toward Cashtown on the morning of Jul 1 and turned its head toward Gettysburg on word that Hill was advancing', DOC, CONF, ['ew_mid', 'ew_turn79', 'rod_mid'], scenario=['S4'])
    r.el('action', 'Early’s division route from its Jun 30 camp unconfirmed', 'Early determined on the morning of Jul 1 to march by the way of Heidlersburg and then toward the Mummasburg road', DOC, SUP, ['early_route'])
    r.el('plan note', 'Start time not stated;', 'The start of the columns: by sunrise (Ewell); 7 a. m. (Jones\'s brigade of Johnson\'s division); by 10 a. m. at the right of the Union line (Jacobs)', DOC, CONF, ['ew_mid', 'jon_7', 'jac_10'], scenario=['S1', 'S2', 'S3'])
    r.gap('plan note', 'hears the cannonade ≈11:00 about 4 mi out (see below)', 'Rodes hears the cannonade at about 11:00 about 4 miles out', search=[look(r, "Rodes hearing the cannonade at about 11 o'clock four miles out", r"(heard|hearing).{0,80}(cannon|firing|guns).{0,200}(rodes|middletown)|(rodes|middletown).{0,200}(heard|hearing).{0,80}(cannon|firing|guns)")], note='Rodes: on arriving at Middletown he turned toward Gettysburg on word of Hill; the held passages do not give the hour of the cannonade or the distance')
    return r


def T1_080():
    r = R('T1-080', tags='ENV-BG; ENV-Strategy')
    s_t = look(r, "temperatures of Jul 1", r"thermometer|fahrenheit|meteorolog")
    s_d = look(r, "dew or mist in the low ground on Jul 1", r"(dew|mist|fog).{0,100}(1st|july 1)|(1st|july 1).{0,100}(dew|mist|fog)", names=['jacobs', 'compiler'])
    s_o = look(r, "a Union/Confederate clock offset of about 20 minutes", r"(clock|watch(es)?).{0,100}(minutes|differ|faster|slower)|(differ|variation).{0,60}(time|watch|clock).{0,80}(minutes)")
    r.notclaimed('Environment', NC_LABEL)
    r.el('time', 'Jul 1 pre-dawn to morning', 'Jun 30 morning mizzly, misty rain; Jul 1 at 8 a. m. muggy and disagreeable, roads very bad in some places (Weld)', DOC, CONF, ['weld_rain', 'weld_8'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'Gettysburg and surrounding region', 'Marsh Creek and the road to Gettysburg (Weld); the pike at Cashtown (a cloud of dust)', DOC, PART, ['weld_8', 'bev_dust'], note='regional statements')
    r.el('event', 'Ground mostly dry;', 'The ground was mostly dry on Jul 1', DOC, CONF, ['weld_8', 'bev_dust'], scenario=['S1', 'S2'], note="wet roads and muggy weather (Weld) against a cloud of dust on the pike at Cashtown (Illinois volume, 1891)")
    r.el('event', 'roads dusty under marching columns (dust is inferred);', 'A cloud of dust rose at the foot of the mountains over Cashtown as Heth\'s division marched down the pike', INF, CONF, ['bev_dust', 'weld_8'], scenario=['S1', 'S2'])
    r.gap('event', 'possible dew or mist in low ground (inferred);', 'Dew or mist in low ground', search=[s_d])
    r.el('count', '72 F at 07:00', 'The temperature was 72 F at 07:00', PP, PROC, (), search=[s_t], note='a value of the weather model; no held text gives a reading for Jul 1')
    r.el('plan note', 'Temperature documented; dust and dew inferred', 'The temperature is documented by a reading', DOC, X, (), search=[s_t], note='the readings the plan attributes to Jacobs are in no held text')
    r.notclaimed('July 1, DAY: first contact to the Confederate victory. Overcast, 72 F at 07:00 rising to 76 F at 14:00.', NC_NEXTDAY)
    r.gap('plan note', 'Times are as stated by sources; the Union/Confederate clock offset is about 20 minutes (unnamed estimate).', 'The Union and Confederate clocks differed by about 20 minutes', search=[s_o], note='the plan names no source for the estimate')
    return r


def T1_081():
    r = R('T1-081', tags='OR-Doubleday')
    borrow(r, 'T1-087', 'wad_8')
    borrow(r, 'T1-067', 'how_jun30')
    r.el('time', 'Jul 1 07:00-08:00', base=1)
    r.el('place', 'I Corps camp (Marsh Creek)', 'The First Division moved from Marsh Creek on Gettysburg at 8 a. m. (Wadsworth); on the evening of Jun 30 the First Corps lay near Marsh Run (Howard)', DOC, SUP, ['wad_8', 'how_jun30'])
    r.el('unit', 'Reynolds; Doubleday', "Reynolds sent for Doubleday (Doubleday's report)", DOC, SUP, ['dbl_78'])
    r.el('action', 'Reynolds briefs Doubleday: enemy at Cashtown and Mummasburg;', base=2)
    r.el('action', 'Doubleday stays to bring up the rest of the corps (1.5-2 h gap behind Wadsworth)', base=3)
    return r


def T1_082():
    r = R('T1-082', tags='SS; W-FD; OR-Heth; NPS- Sem')
    borrow(r, 'T1-076', 'hill_adv')
    s_13 = look(r, "the 13th Alabama as the lead regiment of Archer's brigade at the contact", r"13th alabama.{0,200}(skirmish|lead|advance|front|marsh creek)|(skirmish|marsh creek).{0,200}13th alabama")
    r.el('time', 'Jul 1 ≈07:30', 'The hour of first contact: 5.30 (Cheney), 7.30 (Jones), 8 (Gamble, Calef), 8.30 (Buck), between 8 and 9 (New York commission), 9.30 (Jacobs, Buford)', DOC, CONF, ['chen_530', 'jones_730', 'gam_8', 'cal_8', 'buck_830', 'ny_89', 'buf_930', 'jac_930'], scenario=['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7'])
    r.el('place', 'Marsh Creek, ≈3 mi west of town, Chambersburg Pike', 'Contact about 3 miles from Gettysburg (Hill; Gamble); 4 miles (NPS handbook of 1954); about four and one-half miles (NPS study)', DOC, CONF, ['hill_3mi', 'gam_3mi', 'x3_hb9_4mi', 'x3_mc_45'], scenario=['S8', 'S9'])
    r.el('unit', 'Buford’s pickets (Gamble’s brigade) vs', 'The squadron on picket in front of Gamble\'s brigade (Gamble); the 8th Illinois (Beveridge)', DOC, SUP, ['gam_3mi', 'bev_arch'])
    r.el('unit', '13th Alabama (Archer’s brigade, lead)', "Archer's brigade, Heth's advance brigade, encountered the advance of the enemy (Hill); the 13th Alabama as the lead regiment is not stated", DOC, PART, ['hill_adv', 'bev_arch'], search=[s_13], note="Archer's brigade is the advance brigade (Hill, T1-076); the lead regiment is not named in the passages")
    r.el('action', 'Pickets spot Heth’s column crossing Marsh Creek;', 'Archer\'s brigade crossed the Marsh Creek bridge first and deployed skirmishers on the right of the pike; Davis crossed after', DOC, SUP, ['bev_arch'])
    r.el('action', 'first contact', 'The hour of the first contact differs by account (see the time element)', DOC, CONF, ['chen_530', 'jones_730', 'gam_8', 'buf_930'], scenario=['S1', 'S2', 'S3', 'S6'])
    r.el('plan note', '“7:30” in W-FD, SS, W-BG, NPS-Sem;', 'First contact at 7.30 a. m. (Lt. Jones of the 8th Illinois, the stone at the place)', DOC, CONF, ['jones_730'], scenario=['S2'])
    r.el('plan note', 'Heth OR places it “about 3 miles” out', "Hill: Heth's advance brigade encountered the advance of the enemy about 3 miles from Gettysburg", DOC, SUP, ['hill_3mi'])
    return r


def T1_083():
    r = R('T1-083', tags='W-FD; CAV-Bilby')
    borrow(r, 'T1-071', 'bev_bridge')
    s_s = look(r, "the first-shot claim called largely symbolic", r"first shot.{0,150}(symbolic|largely)|(symbolic).{0,150}first shot")
    r.el('time', 'Jul 1 ≈07:30', 'Jones\'s stone gives 7:30 a. m.; the NPS Wisler House page: at 7:30 am Union cavalrymen detected the advance of Heth\'s division', DOC, CONF, ['stone', 'x3_wisler'], scenario=['S1', 'S2'])
    r.el('place', 'Chambersburg Pike west of Marsh Creek', "Jones's stone stands about 700 feet east of Marsh Creek and 3 miles from Gettysburg; Jones fired as the enemy crossed the Marsh Creek bridge (Illinois monument)", DOC, SUP, ['stone_loc', 'il_mon'])
    r.el('unit', 'Lt. Marcellus E. Jones, 8th Illinois Cavalry (Gamble’s brigade)', base=2)
    r.el('action', 'Credited with the first shot,', base=4)
    r.el('action', 'at an unidentified rider;', 'Jones took Sergeant Shafer\'s carbine and fired at an officer riding at the head of the column', DOC, SUP, ['bev_jones', 'bev_bridge'])
    r.el('plan note', 'the source calls the claim largely symbolic', "The NPS landscape report of 2021 calls the Wisler-house shot 'the purported first shot of the battle'", DOC, PART, ['x3_nps_purp'], search=[s_s], note="the wording 'largely symbolic' is not found; 'purported' is")
    r.el('plan note', 'Claim also carried by Civil War News (CAV-Bilby);', "Jones's claim is carried by the 8th Illinois monument and Beveridge; the rival claims are Hodges (9th New York), Roder (Calef) and Pegram's guns", DOC, CONF, ['il_mon', 'bev_inv', 'hall_530', 'cal_gun'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'], note="the lead 'Civil War News' is not a source")
    r.el('plan note', 'Jones’ exact site is a gap', "Jones's stone about 700 feet east of Marsh Creek (erected 1886); on the pike (Beveridge)", DOC, PART, ['stone_loc', 'bev_jones'], note='the stone marks the place; the exact site of his post is not otherwise stated')
    return r


def T1_084():
    r = R('T1-084', tags='SS; W-FD')
    s_f = look(r, "guns that failed to move the cavalry before Archer and Davis deployed", r"(guns|artillery|battery).{0,150}(fail|unable).{0,100}(cavalry|vedettes?)")
    r.el('time', 'Jul 1 ≈07:30-08:00', "Archer and Davis deployed at about 08:00 (a scenario); the hour of first contact differs by account", DOC, CONF, ['heth_arch', 'heth_dav'], scenario=['S3'])
    r.el('place', 'Chambersburg Pike', "Marye's battery on the Chambersburg pike on the first ridge west of Marsh Creek (New York commission); Archer's brigade in line on the right of the pike", DOC, SUP, ['ny_marye', 'heth_arch'])
    r.el('unit', 'Archer’s and Davis’s brigades;', base=1, note=None)
    r.el('unit', 'Pegram’s battalion (Fredericksburg Artillery, Marye’s battery per SS)', "A few shots from Pegram's battalion (Marye's battery) scattered the cavalry vedettes", DOC, SUP, ['heth_marye', 'ny_marye'])
    r.el('action', 'Archer and Davis deploy', base=3)
    r.gap('action', 'after the guns fail to move the cavalry;', 'The guns failed to move the cavalry before Archer and Davis deployed', search=[s_f], note='Heth: a few shots from Pegram\'s battalion scattered the cavalry vedettes; Hill: Archer and Davis thrown into line')
    r.el('action', 'Heth’s skirmishers advance in line', "Archer and Davis were directed to advance to feel the enemy, as a forced reconnaissance", DOC, SUP, ['heth_recon'])
    r.el('plan note', 'Heth also leads with Pegram and no cavalry (W-FD)', "Heth led with Pegram's battalion and the brigades of Archer and Davis; no cavalry of Heth's is named", DOC, SUP, ['heth_marye', 'heth_arch', 'heth_dav'])
    return r


ROWS = [T1_070, T1_071, T1_072, T1_073, T1_074, T1_075, T1_076, T1_077, T1_078, T1_079, T1_080, T1_081, T1_082, T1_083, T1_084]
