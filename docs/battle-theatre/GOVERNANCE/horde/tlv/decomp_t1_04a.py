"""T1 series, batch 4 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_TABLE = "a table of the plan (conflicts, gaps and sources to acquire) which the page extraction ran into this row; its entries are claims of other rows and of the conflict register, not of this row"


def T1_102():
    r = R('T1-102', tags='W-FD; GD-Fahn')
    r.el('time', 'Jul 1 ≈10:30-12:00', 'About 11.30 a. m. by his watch intelligence of Reynolds\' death was received (Howard); about 12.30 p. m. the head of the Eleventh Corps; at 1 p. m. two divisions hurried through the town (Jacobs); Hoke: half-past eleven', DOC, CONF, ['how_1130', 'how_1230', 'jac_1pm', 'x3_hoke_1130'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'])
    r.el('place', 'Fahnestock store roof / Cemetery Hill', base=2, note=None)
    r.el('unit', 'Howard', base=1)
    r.el('action', 'Surveys from the roof,', base=1, note=None)
    r.el('action', 'picks Cemetery Hill;', base=4)
    r.el('action', 'moves XI Corps through town', 'General Schurz joined Howard before 12 m. and was instructed to make the dispositions; about 12.30 p. m. the head of the Eleventh Corps entered the town', DOC, SUP, ['how_schurz', 'how_xi_town', 'how_1230'])
    return r


def T1_103():
    r = R('T1-103', tags='W-FD; NPS-CWS; OR-')
    s_t = look(r, "the hour of the order to Cutler's brigade to withdraw (10:30-10:45)", r"(cutler|wadsworth).{0,250}(withdr|fall back).{0,150}(10|ten|11|eleven).{0,15}(a\. ?m|o.?clock)")
    s_c = look(r, "Cutler's brigade lost 454 of 1,007", r"cutler.{0,300}(454|1,007)|454.{0,200}1,007")
    r.gap('time', 'Jul 1 ≈10:30-10:45', 'The withdrawal order and the 147th New York\'s stand at about 10:30-10:45', search=[s_t], note="Cutler: in action from 10 a. m. until 4 p. m.; the hours of the withdrawal are not stated")
    r.el('place', 'Cutler’s line', "The 147th New York crossed the old railroad to the north side to cover the right of Hall's battery; Cutler's line", DOC, PART, ['cut_147'], note="the line is Cutler's; the passage says the 147th did not receive the order")
    r.el('unit', '147th NY (Lt. Col. F.C. ... Miller shot)', base=1)
    r.el('action', 'Never gets the withdrawal ... order;', base=1)
    r.el('action', 'stays and loses 207 of 380', base=2, scenario=['S1', 'S2', 'S3'])
    r.el('plan note', 'Cutler’s casualties: 454 of ... 1,007 (NPS-CWS) vs 45% (W-FD)', "Cutler's Second Brigade in the official return: aggregate 1,002 for the battle (the return does not give 454 killed and wounded, nor 45 percent)", DOC, CONF, ['ret_head', 'ret_cut', 'ret_fn'], scenario=['S1', 'S2', 'S3'], search=[s_c])
    r.notclaimed('Doubleday', "the end of the tag 'OR-Doubleday', wrapped to a later line of the printed row")
    r.notclaimed('Spangler wounded counts about 1,500, about 1,800, about 1,900, about 2,000 (sources in the hospital notes)', "a line of the hospital table (the counts at the Spangler farm) which the page extraction ran into this row; it is a claim of the hospital rows, not of this row")
    return r


def T1_104():
    r = R('T1-104', tags='HOSP-Gaps')
    s_p = look(r, "the places of regimental aid posts of the First Corps", r"(aid|dressing) (post|station)s?.{0,150}(first corps|first division|wadsworth|meredith|cutler)")
    r.el('time', 'Jul 1 morning to afternoon (time n/s)', 'The battle increased in fierceness and litter bearers, the ambulance corps and surgeons were busy; the First Corps hospital in the town', DOC, PART, ['pa_busy', 'x3_usscfc'], note='no hour is stated')
    r.el('place', 'Behind McPherson Ridge', 'The First Corps hospital in the town occupied several churches and the Court-House', DOC, PART, ['x3_usscfc', 'x3_ussc'], note='the town hospital is stated; places behind the ridge are not')
    r.el('unit', 'I Corps regimental aid posts', 'Litter bearers, the ambulance corps and surgeons of the corps were busy as the battle increased', DOC, PART, ['pa_busy'])
    r.gap('event', 'Aid posts and walking- wounded streams behind the ridge begin (location of regimental aid posts not documented)', 'Aid posts and streams of walking wounded behind the ridge begin; the places of the regimental aid posts', search=[s_p], note='the held reports do not place any regimental aid post')
    r.notclaimed('Source: regimental histories; Coco A Vast Sea of Misery (named in the hospital notes)', NC_SRC)
    return r


def T1_105():
    r = R('T1-105', tags='HOSP-Gaps')
    s_s = look(r, "stewards or bandsmen as stretcher bearers at the regimental aid stations", r"bandsm[ae]n|stewards?.{0,100}(aid|dressing station|stretcher)")
    r.el('time', 'Jul 1 morning to afternoon', 'The behaviour covers the morning to the afternoon of Jul 1', PP, PROC, (), note='a procedural fallback; no fact of time is asserted')
    r.el('place', 'Behind each engaged I Corps regiment', 'The nearest cover behind each engaged line', PP, PROC, (), note='a procedural placement')
    r.el('unit', 'Regimental details of the I Corps', 'The regiments of the First Corps engaged on Jul 1', PP, PROC, ())
    r.el('event', 'Fallback: seeded, generated aid posts in the nearest cover behind each engaged line, with walking wounded and stretcher parties; marked plausible-procedural', 'Seeded, generated aid posts with walking wounded and stretcher parties', PP, PROC, (), note='asserts no historical fact about positions, stewards or bandsmen (the row\'s own record)')
    r.gap('plan note', 'Regimental aid-station detail (stewards, bandsmen as bearers, 1863 training) is a documented gap in the hospital notes', 'Regimental aid-station detail: stewards, bandsmen as bearers, 1863 training', search=[s_s], note='no held text gives this detail')
    return r


def T1_106():
    r = R('T1-106', tags='SS; OR-Doubleday')
    r.el('time', 'Jul 1 ≈10:45', 'Hall opened fire at 10.45 a. m. (the hour of opening fire, not of the withdrawal)', DOC, PART, ['hall_1045'], note="the withdrawal followed after twenty-five minutes of fire (Hall)")
    r.el('place', 'McPherson Ridge', 'Hall\'s position on the right of the Cashtown road', DOC, SUP, ['hall_1045', 'hall_retire'])
    r.el('unit', 'Hall’s 2nd Maine Battery', base=1, note=None)
    r.el('action', 'Withdraws under pressure;', base=2)
    r.el('action', 'one gun rescued;', 'The last piece, its horses all shot, was left (Hall); Calef: leaving two pieces on the field', DOC, CONF, ['hall_last', 'cal_two'], scenario=['S1', 'S2'])
    r.el('action', 'nearly overrun', 'In twenty-five minutes a column of infantry charged within 60 yards; the right section was charged by skirmishers', DOC, SUP, ['hall_25', 'hall_retire'])
    return r


def T1_107():
    r = R('T1-107', tags='W-FD; OR-Heth; OR- Doubleday')
    s_h = look(r, "the hour of Archer's capture", r"archer.{0,250}(captur|prisoner).{0,150}(10|11|ten|eleven).{0,10}(a\. ?m|o.?clock)")
    r.gap('time', 'Jul 1 ≈10:45-11:00', 'Archer was captured at about 10:45-11:00', search=[s_h], note='the reports give the capture and no hour')
    r.el('place', 'Herbst Woods', 'Archer was brought in by Private Maloney; the Iron Brigade crossed the run and enveloped Archer\'s right', DOC, PART, ['dbl_malo', 'dbl_1000'], note='the woods are not named in the passages')
    r.el('unit', 'Archer’s brigade;', base=3)
    r.el('unit', 'Pvt. Patrick Moloney, 2nd WI', base=3, note='the Official Records print the name Maloney, Company G; the regiment is the 2nd Wisconsin (Bates)')
    r.el('action', 'Archer captured with 60-70 men', base=1)
    r.el('action', '(first Confederate general of Lee’s army captured);', base=6)
    r.el('action', 'Iron Brigade takes prisoners', base=2)
    r.el('plan note', 'Prisoners: nearly 1,000 (Doubleday) vs 60-70 (Heth, Archer’s party)', 'Nearly 1,000 prisoners, all from Archer\'s brigade (Doubleday); Archer with 60 or 70 of his men (Heth)', DOC, CONF, ['dbl_1000', 'heth_6070'], scenario=['S1', 'S2'])
    return r


def T1_108():
    r = R('T1-108', tags='W-FD; W-RRcut; OR-Doubleday')
    s_f = look(r, "a cut up to 15 feet deep", r"(15|fifteen) feet.{0,60}(cut|deep)|(cut|deep).{0,60}(15|fifteen) feet")
    s_w = look(r, "Corporal Francis Wallar capturing the 2nd Mississippi flag", r"(waller|wallar|waler).{0,100}(flag|colors)|(flag|colors).{0,100}(waller|wallar)")
    s_c = look(r, "Confederate loss of about 500 killed and wounded plus 200 captured of 1,707", r"davis.{0,200}(1,707|1707)")
    r.el('time', 'Jul 1 ≈11:00', 'Howard, a few minutes before about 11.30 a. m. by his watch, saw Wadsworth\'s division fighting near the cut; the charge about 11:00', DOC, PART, ['bid_cut', 'bid_1130c'], note='the charge is placed a few minutes before 11.30 by Howard\'s watch')
    r.el('place', 'Chambersburg Pike, unfinished railroad cut', 'The rebels sheltering in the railroad cut threw down their arms when the line reached its edge', DOC, SUP, ['daw_cut'])
    r.gap('place', '(up to 15 ft deep)', 'The cut was up to 15 feet deep', search=[s_f])
    r.el('unit', '6th WI (Lt. Col. Dawes), 95th NY, 84th NY (14th Brooklyn, Col. Fowler) vs Davis’s brigade', "The 6th Wisconsin (Dawes) charged with the 95th New York and the 14th Brooklyn; two regiments of Davis' brigade were taken", DOC, SUP, ['daw_cut', 'dbl_two'])
    r.el('action', 'Charge; cut too deep to fire from; hand-to-hand;', 'The rebels sheltering in the cut threw down their arms when the line reached its edge', DOC, PART, ['daw_cut'], note='too deep to fire from and hand-to-hand fighting are not stated in the passages cited')
    r.el('action', 'Maj. John Blair, 2nd MS surrenders;', base=1)
    r.el('action', 'Cpl. Francis Wallar captures the 2nd MS flag', base=3, search=[s_w], note='the reports and the list of medals print Waller (Corpl. F. Asbury Waller, Francis A. Waller, Company I)')
    r.el('count', 'Prisoners ≈300 (W-RRcut) / over 200 (W-FD);', 'Maj. Hauser took in charge 7 officers and about 225 men; two regiments of Davis\' brigade taken (Doubleday); nearly 300', DOC, CONF, ['daw_225', 'dbl_two'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.gap('count', 'under 30 min.', 'The fight at the cut lasted under 30 minutes', search=[look(r, "the duration of the fight at the cut", r"(cut|railroad).{0,200}(half an hour|thirty minutes|twenty minutes)")], note='no passage gives the duration of the fight at the cut')
    r.el('count', 'Losses: Union 390-440 of 1,184 (W-FD) vs 300-330 (W-RRcut);', 'The loss in the charge was not less than 160 men killed or wounded (6th Wisconsin)', DOC, CONF, ['daw_160'], scenario=['S1', 'S2', 'S3', 'S4'], note='the 6th Wisconsin alone: 160; the totals 390-440 and 300-330 are in no held report')
    r.gap('count', 'Confederate ≈500 killed/wounded plus 200+ captured of 1,707', "Davis' brigade lost about 500 killed and wounded and over 200 captured of 1,707", search=[s_c])
    nc_tail(r, 'XI Corps head in town', NC_TABLE)
    return r


def T1_109():
    r = R('T1-109', tags='SS; OR-Rodes')
    s_h = look(r, "a cannonade heard at about 11:00 four miles out", r"cannonade.{0,200}(11|eleven) ?(a\. ?m|o.?clock)|(11|eleven) ?(a\. ?m|o.?clock).{0,200}cannonade")
    r.el('time', 'Jul 1 ≈11:00', 'As early as 10 a. m. Rodes and Early had moved from Heidlersburg (Jacobs); 11 a. m. the 12th Alabama near Gettysburg (Pickens); Daniel about 12 m. within 2.5 miles', DOC, CONF, ['jac_10', 'pic_11', 'dan_12'], scenario=['S1', 'S2', 'S3', 'S4'], search=[s_h])
    r.el('place', 'Oak Ridge approaches (Heidlersburg to Middletown road)', 'Daniel marched on Gettysburg by way of Heidlersburg and arrived within 2.5 miles of the town', DOC, SUP, ['dan_12'])
    r.el('unit', 'Ewell; Rodes’ division', "Ewell turned the head of Rodes's column toward Gettysburg on Hill's notice", DOC, SUP, ['ew_turn', 'rod_mid109'])
    r.el('action', 'Hear the cannonade (about 4 mi out)', base=1)
    r.el('action', 'and turn toward Gettysburg', base=2)
    return r


def T1_110():
    r = R('T1-110', tags='OR-Coulter')
    r.el('time', 'Jul 1 ≈11:00', base=1, note=None)
    r.el('place', 'West of town, near the railroad embankment', base=1, note=None)
    r.el('unit', 'Coulter (11th PA, 97th NY), Robinson’s division', base=2)
    r.el('action', 'Massed near the embankment;', base=1, note=None)
    r.el('action', 'Coulter advances a quarter mile beyond', base=3)
    r.el('plan note', 'Doubleday places Robinson’s arrival in the afternoon', "The remainder of the First Corps, Robinson's and Rowley's divisions, came up just in time (Doubleday); the 97th New York reached Gettysburg at 1 p. m. (Wheelock); the brigade was massed at the embankment about 11 a. m.", DOC, CONF, ['dbl_rem', 'whe_1', 'cou_11'], scenario=['S1', 'S2'])
    return r


def T1_111():
    r = R('T1-111', tags='BFR-PennHall')
    s_h = look(r, "the hour at which the College cupola passed to the Confederates", r"cupola.{0,250}(confederate|rebel).{0,100}(o.?clock|p\. ?m|evening)", names=['jacobs', 'compiler', 'pierce'])
    r.el('time', 'Jul 1 (time n/s)', 'At 8:30 a. m. one of the General\'s signal officers was on the College cupola (Jacobs); the signalmen posted in the Seminary cupola all day (Pierce); the cupola used first by Union, then by Confederate officers', DOC, CONF, ['jac_cup', 'pierce_cup', 'bl3_cup', 'x3_ussm_eight'], scenario=['S1', 'S2', 'S3', 'S4'], note="Jacobs gives two hours for the talk with Howard's signal officer")
    r.el('place', 'Pennsylvania College / Seminary', 'A station of observation was established on the college (Norton); the signalmen were posted in the Seminary cupola (Pierce)', DOC, CONF, ['nor_col', 'pierce_cup'], scenario=['S1', 'S2'])
    r.el('unit', 'Prof. Jacobs with Union officers', 'Prof. Jacobs stood with one of General Howard\'s signal officers on the College cupola early on Jul 1 (Wentz 1926)', INF, SUP, ['x3_went_jac', 'jac_cup'])
    r.el('action', 'Pennsylvania Hall cupola in use on Jul 1', base=5)
    r.gap('action', '(control passes to Confederates evening of Jul 1)', 'The control of the cupola passed to the Confederates in the evening of Jul 1', search=[s_h], note='the cupola was used by Union, then by Confederate officers (editors\' caption); no hour; Lee used it on Jul 3 (College Book 1882)')
    return r


def T1_112():
    r = R('T1-112', tags='W-FD')
    r.el('time', 'Jul 1 ≈11:30', base=2, note=None)
    r.el('place', 'Gettysburg', 'Howard in Gettysburg (Fahnestock\'s observatory)', DOC, SUP, ['how_1130'])
    r.el('unit', 'Howard', base=1, note=None)
    r.el('action', 'Learns of Reynolds’ death', base=2)
    r.el('action', 'and takes command on the field', 'Howard assumed command at about 11.30 a. m. (his report); at 10.30 a. m. (Slocum); General Doubleday had the chief command until the arrival of Howard at 1 (Jacobs)', DOC, CONF, ['how_1130', 'slo_1030', 'jac_howard'], scenario=['S1', 'S2'])
    r.el('plan note', '≈11:30 (W-FD) vs 10:30 (Pfanz footnote)', 'About 11.30 a. m. by Howard\'s watch (Howard, Biddle); 10.30 a. m. (Slocum)', DOC, CONF, ['how_1130', 'bid_1130', 'slo_1030'], scenario=['S1', 'S2'])
    nc_tail(r, 'First contact', NC_TABLE)
    return r


def T1_113():
    r = R('T1-113', tags='SS; W-FD')
    r.el('time', 'Jul 1 ≈11:30-12:00', 'About 11 o\'clock the fighting ceased and for three hours (New York); all firing ceased for perhaps an hour and about noon the enemy opened (McFarland); 12.30 p. m. the skirmishers engaged (Coulter)', DOC, CONF, ['ny_lull', 'mcf_hour', 'cou_1230'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'])
    r.el('place', 'McPherson Ridge to Herr Ridge', 'After the Union successes at the railroad cut the Confederates withdrew beyond striking distance', DOC, PART, ['x3_hb9_noon'], note='McPherson Ridge and Herr Ridge as named places of the lull are not in the passages')
    r.el('unit', 'Heth', 'The division rested in line of battle for one hour or more before it was ordered to attack (Heth)', DOC, SUP, ['heth_hour'])
    r.gap('action', 'Withdraws to Herr Ridge;', 'Heth withdrew to Herr Ridge for the lull', search=[look(r, "Heth withdrawing to Herr's Ridge for the lull", r"(heth|archer|davis).{0,200}(withdr|fell back|fall back).{0,100}herr")], note='the passages say the Confederates withdrew beyond striking distance; Herr Ridge is not named')
    r.el('action', 'lull begins (about 11:30 to 13:30)', 'On the Union side all firing ceased for perhaps an hour (McFarland); the fighting ceased and for three hours (New York)', DOC, CONF, ['mcf_hour', 'ny_lull'], scenario=['S1', 'S2'], note='a lull of one hour to three hours by account; the span 11:30-13:30 is two hours')
    return r


def T1_114():
    r = R('T1-114', tags='HOSP-Aleteia')
    s_a = look(r, "the church used mostly for amputations on Jul 1", r"(catholic church|st\. francis).{0,200}amputat|amputat.{0,200}(catholic church|st\. francis)", names=['ussc', 'bl3', 'pierce', 'jacobs'])
    s_p = look(r, "alternate pews removed and boards laid on the rest", r"(pews?).{0,100}(removed|boards)|(boards).{0,100}pews?", names=['ussc', 'pierce', 'jacobs'])
    r.el('time', 'Jul 1 noon', 'St. Francis Xavier\'s was first occupied as a hospital before noon on Jul 1, 1863 (Reily; Acknowledgments)', INF, SUP, ['x3_reily', 'x3_ack'])
    r.el('place', 'Gettysburg, St. Francis Xavier Catholic church', 'The Catholic church in Gettysburg was filled with sick and wounded; Prof. Stoever found a hospital in the Roman Catholic church', DOC, SUP, ['bar_church', 'stoever'])
    r.el('unit', 'Union medical staff', 'The wounded of Jul 1 were carried into the churches and public buildings of the town (Sanitary Commission)', DOC, PART, ['x3_ussc', 'x3_usscfc'], note='a Union medical staff is not named in the passages')
    r.el('action', 'Church already in use as a hospital by noon,', base=5)
    r.gap('action', 'mostly amputations;', 'The church was used mostly for amputations', search=[s_a])
    r.gap('action', 'alternate pews removed and boards laid on the rest', 'Alternate pews were removed and boards laid on the rest', search=[s_p], note='the soldiers lay on the pew seats, under them and in every aisle (Barton)')
    r.el('plan note', '14 Sisters of Charity come from Emmitsburg after the fighting (date not stated)', 'Twelve Sisters left the Mother House at Emmitsburg (Barton); the row says fourteen', DOC, CONF, ['bar_twelve'], scenario=['S1', 'S2'])
    return r


def T1_115():
    r = R('T1-115', tags='NPS-Sem; SS')
    r.el('time', 'Jul 1 noon-13:00', 'Daniel arrived within about 2.5 miles of the town about 12 m.; Doles formed about 1 p. m.; Owens at or about 1 o\'clock; Lee: about 2.30 p. m.; Hill: about 2.30; Beveridge: about 2 p. m.', DOC, CONF, ['dan_12', 'dol_1', 'owe_1', 'lee_230a', 'hill_230', 'bev_2pm'], scenario=['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10', 'S11', 'S12', 'S13', 'S14', 'S15'])
    r.el('place', 'Oak Hill', 'Rodes\' division north of the town; Carter\'s battalion opened fire', DOC, PART, ['rod_carter'], note='Oak Hill as a name is not in the passage cited')
    r.el('unit', 'Rodes’ division (nearly 8,000 per NPS-Sem)', "Rodes' division strength 8,052 officers and men on the Carlisle return (New York); about 6,000 (SHSP); 8,454 (Alexander)", DOC, CONF, ['ny_8052', 'shsp_8052', 'shsp_6000', 'alex_8454'], scenario=['S1', 'S2'])
    r.el('action', 'Arrives on Oak Hill;', 'Daniel arrived within about 2.5 miles of the town about 12 m.; Doles was in line of battle about 1 p. m.', DOC, SUP, ['dan_12', 'dol_1'])
    r.el('action', 'Carter’s artillery goes in first', base=1)
    r.el('plan note', '≈noon (NPS-Sem) vs 12:30-13:00 (SS)', 'Hours of Rodes\'s brigades: 11 a. m. (12th Alabama), 12 (Daniel), 1 p. m. (Doles, Owens)', DOC, CONF, ['pic_11', 'dan_12', 'dol_1', 'owe_1'], scenario=['S1', 'S2', 'S3', 'S4'])
    return r


def T1_116():
    r = R('T1-116', tags='CAV-Gaps')
    r.el('time', 'Jul 1 (all day)', 'On Jul 1 Kilpatrick marched to Berlin by Abbottstown, Gregg at Hanover Junction (the Corps order at 11.55 a. m.), Merritt near Mechanicstown, the headquarters at Taneytown', DOC, SUP, ['k_div', 'g_hj', 'g_1155', 'm_camp', 'tt_k'])
    r.el('place', 'Gettysburg area', 'The cavalry of Pleasonton outside Buford\'s division was away from Gettysburg: Berlin, Abbottstown, Hanover Junction, Mechanicstown, Taneytown', DOC, SUP, ['k_div', 'g_hj', 'm_camp', 'tt_k'])
    r.el('unit', 'Pleasonton’s cavalry (non-Buford divisions)', "Kilpatrick's and Gregg's divisions and Merritt's Reserve Brigade", DOC, SUP, ['k_div', 'g_hj', 'm_camp'])
    r.el('event', 'Kilpatrick’s and Merritt’s positions on Jul 1: not found', "Kilpatrick's division to Berlin by Abbottstown to intercept Stuart; a detachment under Lt. Col. Alexander to Rossville; Merritt's brigade near Mechanicstown picketing; the headquarters at Taneytown", DOC, PART, ['k_div', 'k_div2', 'm_camp', 'm_pick', 'tt_k'], note="found in part; the hours of Kilpatrick's march and of Merritt's position and Pleasonton's own place are not stated")
    r.notclaimed('Source: OR vol. 27 pt. 1 (Pleasonton, Kilpatrick, Merritt)', NC_SRC)
    return r


def T1_117():
    r = R('T1-117', tags='W-FD; OR-Doubleday')
    r.el('time', 'Jul 1 late morning-early afternoon', 'About 10.30 a. m. Wainwright joined Doubleday; about 11 a. m. Biddle within a mile of the town; at 11 a. m. Stone posted; toward 11 the Third Division reached the field (Rowley)', DOC, SUP, ['w1030', 'b11', 's11', 'row11'])
    r.el('place', 'Seminary Ridge', 'Doubleday: Robinson in reserve at the seminary with slight intrenchments; Stone on the right of the woods; Biddle on the left', DOC, SUP, ['d_rob', 'd_stone', 'd_biddle'])
    r.el('unit', 'Wainwright’s artillery brigade; Robinson’s and Rowley’s divisions (Stone’s, Biddle’s brigades)', base=1)
    r.el('action', 'Arrive;', base=4, note=None)
    r.el('action', 'Stone on the right of the woods, Biddle on the left toward the Millerstown Rd;', base=5)
    r.el('action', 'Rowley takes command of the division;', base=7)
    r.el('action', 'Doubleday reorganizes', base=8)
    return r


ROWS = [T1_102, T1_103, T1_104, T1_105, T1_106, T1_107, T1_108, T1_109, T1_110, T1_111, T1_112, T1_113, T1_114, T1_115, T1_116, T1_117]
