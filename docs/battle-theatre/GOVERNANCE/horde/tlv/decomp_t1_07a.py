"""T1 series, batch 7 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_LEAD = "the plan's statement of what a lead says; not a claim of this row"
NC_DUP = "the printed row repeats a fragment of itself (a duplicate of the extraction); the claim is carried by the full copy"


def T1_197():
    r = R('T1-197', tags='BFR-Evergreen')
    s_s = look(r, "the Jul 1 evening share of the damage in Evergreen Cemetery", r"(cemetery).{0,200}(night of the 1st|evening of the 1st|first day).{0,100}(damage|fence|tombstone)")
    r.el('time', 'Jul 1 NIGHT', 'Troops began to arrive on Cemetery Hill on Jul 1 when Howard posted a reserve of his corps (NPS)', DOC, PART, ['nps_arr', 'nps_late'], note='the night of Jul 1 is not separated from Jul 2 and Jul 3 in the passages')
    r.el('place', 'Evergreen Cemetery / Cemetery Hill', base=2, note=None)
    r.el('unit', 'Union gun crews and infantry', 'Lines of artillery were positioned near the summit along the northern and western borders; troops arrived on Cemetery Hill', DOC, SUP, ['nps_art', 'nps_arr'])
    r.el('action', 'Cemetery tombstones laid flat;', base=3)
    r.el('action', 'cemetery fences knocked down and iron fences and monuments damaged during the battle', 'Troops tore down wood and stone fences; iron railings were torn, tombstones knocked over and monuments demolished or overturned (newspapers); battle damage included bullet holes and cracks', DOC, SUP, ['nps_fences1', 'nps_fences2', 'news_rail', 'news_mon', 'nps_damage'])
    r.gap('plan note', '(the Jul 1 evening share of this damage is not separated from Jul 2)', 'The share of the damage that occurred on the night of Jul 1 against Jul 2 and Jul 3', search=[s_s], note="the plan's own statement of a gap")
    r.el('plan note', 'Wikipedia: fences and monuments destroyed;', base=8)
    r.el('plan note', 'NPS: gatehouse “moderate damage” on the evening of Jul 2', 'The gatehouse suffered smashed windows and several holes in the brick walls (NPS)', DOC, PART, ['nps_gate'], note="'moderate damage' and the evening of Jul 2 are not in the passage")
    return r


def T1_198():
    r = R('T1-198', tags='OR-Coulter')
    r.el('time', 'Jul 1 ≈22:00', 'About 10 p. m. the brigade was placed in position on the Emmitsburg and Gettysburg road; it was relieved at daylight on the 3d, so the 10 p. m. placement is the night of Jul 2', DOC, CONF, ['c_10pm'], scenario=['A'], note="the report's 10 p. m. is the night of Jul 2, not Jul 1")
    r.el('place', 'Emmitsburg Rd', base=1, note=None)
    r.el('unit', 'Coulter’s First Brigade', base=3, note=None)
    r.el('action', 'Moves to the Emmitsburg Rd about 22:00', base=4)
    return r


def T1_199():
    r = R('T1-199', tags='EARTH-CR')
    r.el('time', 'Jul 1 ≈22:30', 'The corps arrived on the field about 7 a. m. of the 2d (Hancock); the Second Corps marched from Taneytown at 1.30 p. m. on Jul 1 and bivouacked about 3 miles in rear of the town', DOC, CONF, ['h_7am', 'h_rear', 'mea_7am'], scenario=['S1', 'S2'])
    r.el('place', 'Cemetery Ridge', "Webb's brigade was put in position at 6.30 a. m. on the 2d", DOC, PART, ['web_630'], note='Cemetery Ridge by name is not in the passage')
    r.el('unit', 'II Corps', base=1, note=None)
    r.el('action', 'Arrives on Cemetery Ridge', base=2)
    r.el('plan note', 'inferred (weak single source)', 'The arrival at about 22:30 rests on one weak source (Wikipedia, Cemetery Ridge)', INF, CONF, ['h_rear', 'web_4mi'], scenario=['S1', 'S2'])
    r.el('plan note', 'NON-DEFAULT value: the engine uses 06:00 Jul 2 per conflict default C-004 and the ledger.', 'The engine uses 06:00 on Jul 2 (a pending default of the project)', PP, PROC, (), note='a design value of the project, not a statement of a source')
    r.el('plan note', 'Single source (Wikipedia, Cemetery Ridge); other timeline notes treat II Corps main body as arriving on the night of Jul 1-2', 'The II Corps arrived on the morning of the 2d (Gibbon; Caldwell) and about 3 miles away on the night of Jul 1 (Hays)', DOC, CONF, ['gib_morn', 'cal_morn', 'hays_3mi'], scenario=['S1', 'S2'])
    return r


def T1_200():
    r = R('T1-200', tags='EARTH-DMNA; EARTH- KotH; EARTH-HMDB')
    r.el('time', 'Jul 1 NIGHT', 'Geary: at 5 a. m. on the 2d, relieved by the Third Corps, the division moved; Greene: on the 2d the brigade took position at about 6 a. m. and had a good cover by 12; Godard: at or about 6 a. m. the regiment threw up intrenchments', DOC, CONF, ['gea_5am', 'g_6am', 'god_6', 'g_13'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'])
    r.el('place', 'Culp’s Hill', base=2, note=None)
    r.el('unit', 'Greene’s 3rd Brigade, XII Corps (60th, 78th, 102nd, 137th, 149th NY)', base=3, note=None)
    r.el('action', 'Start of the XII Corps works: DMNA says construction began the night of Jul 1-2 and was largely complete by about 10:00 Jul 2;', 'Construction began on the night of Jul 1-2 (a New York state agency page); largely complete by about 10:00 on Jul 2', DOC, CONF, ['g_jul1', 'gea_5am', 'ire_noon'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'])
    r.el('action', 'HistoryNet and HMDB say after the brigade took position at 06:00 Jul 2', base=3)
    r.el('plan note', 'START CONFLICT: night Jul 1-2 (DMNA) vs about 06:00 Jul 2 (HistoryNet King of the Hill; HMDB 13997);', base=8)
    r.gap('plan note', 'Gettysburg Daily: about 3 h, done about noon.', 'The works were done about noon after about 3 hours (the Gettysburg Daily page named in the plan)', search=[look(r, "works done about noon after three hours", r"(three|3) hours.{0,100}(breastwork|intrench|works)")], note="Greene: by 12 o'clock we had a good cover for the men; the Herald of Jul 4: for three or four hours")
    r.notclaimed('Detail continues in B.2.2', "the plan's cross-reference to another section; not a claim of this row")
    return r


def T1_201():
    r = R('T1-201', tags='EARTH-WoF')
    r.el('time', 'Jul 1 NIGHT', 'About sunset on Jul 1 the division took up a position; about 9 a. m. on Jul 2 Ruger received orders to move the division (Ruger)', DOC, CONF, ['r_sunset', 'r_9am'], scenario=['A'], note='the logs were built on arrival (Jul 1) or after the position of Jul 2 (Ruger)')
    r.el('place', 'Culp’s Hill and the Baltimore Pike', 'A position about three-quarters of a mile (Ruger); McDougall\'s brigade formed in the woods about half a mile', DOC, PART, ['r_sunset', 'm_jul2'])
    r.el('unit', 'Williams’ division', base=1, note=None)
    r.el('action', 'Builds a log breastwork on arrival (time n/s)', 'Breastworks were immediately constructed of logs, rocks and earth along the whole line (Ruger); Williams: the position was at once strengthened by log breastworks', DOC, SUP, ['r_bw', 'w_bw'])
    r.el('plan note', 'Sources confirm only a log breastwork on arrival', base=3)
    return r


def T1_202():
    r = R('T1-202', tags='EARTH-WoF')
    s_l = look(r, "lantern light at the digging on Culp's Hill", r"(lantern|lanterns).{0,100}(culp|digging|intrench|breastwork)")
    s_s = look(r, "a dozen spades shared among many men", r"(dozen|twelve|12) (spades|shovels)")
    r.el('time', 'Jul 1 NIGHT', 'The 7th Indiana took position on the hill east of Gettysburg; during the night a force of the enemy attempted to penetrate the line (Grover)', DOC, SUP, ['g_pos', 'g_night'])
    r.el('place', 'Culp’s Hill northern slope', "The 6th Wisconsin reported to its brigade 'in open field on Culp's Hill' by Wadsworth (Dawes)", DOC, PART, ['d_6wi'], note='the northern slope is not stated')
    r.el('unit', 'Wadsworth’s division; pickets', base=1)
    r.gap('action', 'Men digging by hand with a dozen spades shared among many;', 'Men dug by hand with a dozen spades shared among many', search=[s_s], note='no held text names the spades')
    r.gap('action', 'trees felled for logs;', 'Trees were felled for logs on the night of Jul 1', search=[look(r, "trees felled for logs on the night of Jul 1", r"(felled|cut down).{0,80}(trees|timber).{0,100}(night of the 1st|culp)")])
    r.el('action', 'lantern or moon light not documented', 'Moonlight: the moon stood about 10 degrees high at 21:00 and 18.5 degrees at 22:00 (computed)', PP, 'computed', ['moon21'], search=[s_l], note='lantern light: no hit; the moon is computed')
    r.el('plan note', 'Digging documented; lighting and exact hours inferred', 'The digging by Wadsworth\'s division on the evening of Jul 1 (Wadsworth)', INF, PART, ['g_pos'], note='the digging by the 6th Wisconsin and the 7th Indiana: partly stated')
    return r


def T1_203():
    r = R('T1-203', tags='HOSP-Gaps')
    s_g = look(r, "wounded left between the lines, burial parties and water details on the night of Jul 1", r"(wounded).{0,100}(between the lines|left on the field).{0,100}(night of the 1st|first day)")
    r.el('time', 'Jul 1 NIGHT', 'The medical officers were engaged assiduously, day and night, with little rest (Letterman)', DOC, SUP, ['let_day'])
    r.el('place', 'Seminary Ridge', 'The First Corps hospital in the town (several churches and the Court-House)', DOC, PART, ['ussc_fc'], note='the field between the lines on Seminary Ridge is not described')
    r.el('unit', 'Confederate prisoners and Union wounded left on the field', 'Most of the wounded of Jul 1 were carried into the churches and public buildings of the town (Sanitary Commission)', DOC, PART, ['ussc_bush'], note='the wounded left between the lines are not described')
    r.gap('event', 'Wounded left between the lines, burial parties and water details: not documented for the night of Jul 1', 'Wounded left between the lines, burial parties and water details on the night of Jul 1', search=[s_g], note='some Confederate troops remained behind the lines to bury their dead on the first-day (NPS)')
    r.notclaimed('Source: Letterman report; NPS Hospital essay; regimental histories', NC_SRC)
    return r


def T1_205():
    r = R('T1-205', tags='HOSP-Surg; HOSP- Spangler')
    r.el('time', 'Jul 1 NIGHT', 'The medical officers were engaged assiduously, day and night, with little rest, until (Letterman)', DOC, PART, ['let_day'], note='until Jul 6; the night of Jul 1 as such is not described')
    r.el('place', 'Spangler farm and other Union hospitals; town buildings', 'The Eleventh Corps hospital occupied the house and farm of Geo. Spangler (Sanitary Commission); the tablet 700 feet east of the house; the First Corps hospital in the town', DOC, SUP, ['ussc_spang', 'nps_tab', 'ussc_fc'])
    r.el('unit', 'Surgeons and staff', base=1, note=None)
    r.el('action', 'Surgeons operate “day and night” until Jul 6;', base=1)
    r.el('action', 'Spangler first wounded by ≈16:00;', 'The Spangler farm received its first wounded by about 16:00 on Jul 1', INF, X, (), note='no held text states the hour (see T1-140)', search=[look(r, "the first wounded at the Spangler farm by about 16:00", r"spangler.{0,200}(16|four|4)[: .]?(00|o.?clock|p\\. ?m)")])
    r.el('action', 'the barn forebay used for operations, with lantern light on the nights of Jul 2-3', 'The barn forebay was used for operations with lantern light on the nights of Jul 2-3', INF, X, (), note='no held text; the greater portion of the surgical labour was performed before the army left (Letterman)', search=[look(r, "operations in the barn forebay by lantern light at the Spangler farm", r"(barn|forebay).{0,100}(lantern|operat).{0,100}spangler|spangler.{0,200}(lantern|forebay)")])
    r.el('plan note', 'General statement documented; Jul 1 night specifics inferred', base=2)
    return r


def T1_206():
    r = R('T1-206', tags='BFR-Klingle')
    s_k = look(r, "14 to 16 Confederate wounded at the Klingle farm on the night of Jul 1", r"(klingle|klingel).{0,200}(wounded|confederate)")
    r.el('time', 'Jul 1 NIGHT', 'Confederate wounded sheltered at the Klingle farm on the night of Jul 1', DOC, X, (), search=[s_k])
    r.el('place', 'Klingle farm, east side of Emmitsburg Rd', 'Daniel Klingel is named among the major 1863 property owners of a central area of the field (NPS); an identification tablet for the Klingel house was erected in 1900', DOC, PART, ['nps_klingel', 'nps_ridge', 'nps_tab'], note='the east side of the Emmitsburg road is not in the passages')
    r.el('unit', 'Confederate wounded (14-16)', 'Confederate wounded at the Klingle farm', DOC, X, (), search=[s_k], note='no held text states the number')
    r.el('action', 'Sheltered at the Klingle farm on the night of Jul 1; family leaves Jul 2', 'The Confederate wounded were sheltered at the farm on the night of Jul 1 and the family left on Jul 2', DOC, X, (), search=[s_k])
    return r


def T1_208():
    r = R('T1-208', tags='HOSP-Lady')
    s_l = look(r, "a Confederate field hospital at the Daniel Lady farm", r"(lady).{0,100}(farm|hospital).{0,100}(confederate|wounded)")
    r.el('time', 'Jul 1 NIGHT', 'A Confederate field hospital at the farm was established on the night of Jul 1', DOC, X, (), search=[s_l])
    r.el('place', 'Daniel Lady farm', 'The farm of Daniel Lady', DOC, X, (), search=[s_l])
    r.el('unit', 'Confederate medical staff', 'The Confederate medical staff at the farm', DOC, X, (), search=[s_l])
    r.el('action', 'A Confederate field hospital', 'A Confederate field hospital at the Daniel Lady farm', DOC, X, (), search=[s_l])
    r.el('plan note', '(date of establishment not stated)', 'The date of establishment is not stated', DOC, X, (), search=[s_l])
    return r


def T1_209():
    r = R('T1-209', tags='OR-ONeal')
    r.el('time', 'Jul 1 NIGHT', 'The division remained in this position quietly (Rodes)', DOC, PART, ['rod_quiet'], note='the night of Jul 1: no hour')
    r.el('place', 'Oak Ridge / railroad', "O'Neal was ordered to form his brigade beyond the railroad (O'Neal)", DOC, PART, ['on_form'], note='Oak Ridge is not named in the passage')
    r.el('unit', 'O’Neal’s brigade', base=2, note=None)
    r.el('action', 'Recalled;', base=1, note=None)
    r.el('action', 'rests beyond the railroad', "O'Neal's brigade formed and rested beyond the railroad", DOC, SUP, ['on_form', 'on_rest'])
    return r


def T1_210():
    r = R('T1-210', tags='OR-Rodes; OR-Ramseur; OR-Doles')
    r.el('time', 'Jul 1 NIGHT', 'Doles was ordered to halt the column and form line of battle in the street (about 8 p. m.)', DOC, SUP, ['dol_st', 'dol_8pm'])
    r.el('place', 'East-west street in town', 'A street in Gettysburg running east and west (Doles; Ramseur)', DOC, SUP, ['dol_st', 'ram_st'])
    r.el('unit', 'Rodes, Ramseur, Doles', "Doles', Iverson's and Ramseur's brigades made the front line (Rodes)", DOC, SUP, ['rod_line'])
    r.el('action', 'Halt on the street and set up a line', base=1, note=None)
    for sp in ('Jul 1 NIGHT', 'East-west street in town', 'Rodes, Ramseur, Doles', 'Halt on the street and set', 'documented', 'OR-Rodes; OR-Ramseur;'):
        r.notclaimed(sp, NC_DUP)
    return r


def T1_211():
    r = R('T1-211', tags='CS-Blackford')
    s_s = look(r, "the 5th Alabama Battalion as skirmishers for the night of Jul 1", r"(sharpshooters|blackford).{0,200}(skirmish).{0,200}(night)")
    r.el('time', 'Jul 1 NIGHT', 'After dark Blackford reported to the colonel commanding the brigade', DOC, SUP, ['bl_dark'])
    r.el('place', 'Left of Ramseur’s brigade, near the Fairfield road', 'The command took up its position on the left; on Jul 2 about 9 o\'clock the corps was deployed in front of the Fairfield road', DOC, SUP, ['bl_pos', 'bl_fair', 'bl_jul2'])
    r.el('unit', '5th Alabama Battalion (Blackford)', base=1, note=None)
    r.el('action', 'Ends the night there as skirmishers', 'The battalion spent the night of Jul 1 there as skirmishers', INF, PART, ['bl_pos', 'bl_dark'], search=[s_s], note='the position and the report after dark are stated; skirmishers for the night are not')
    return r


def T1_212():
    r = R('T1-212', tags='OR-Hill')
    r.el('time', 'Jul 1 NIGHT', "Hill's two divisions, exhausted by some six hours' hard fighting, were not pushed forward (Hill)", DOC, SUP, ['hil_exh'])
    r.el('place', 'Front of Hill’s divisions; Anderson’s bivouac about 2 mi behind', 'Anderson was bivouacked some 2 miles in rear of the battle-ground', DOC, SUP, ['hil_and', 'hil_biv'])
    r.el('unit', 'Heth’s and Pender’s divisions; Anderson’s division', base=1, note=None)
    r.el('action', 'Two divisions stop;', base=1, note=None)
    r.el('action', 'Anderson bivouacs about 2 mi behind;', base=2)
    r.el('action', 'Hill reports 2 guns and 2,300 prisoners taken', base=3)
    return r


ROWS = [T1_197, T1_198, T1_199, T1_200, T1_201, T1_202, T1_203, T1_205, T1_206, T1_208, T1_209, T1_210, T1_211, T1_212]
