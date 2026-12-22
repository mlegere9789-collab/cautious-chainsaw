"""T1 series, batch 3 part b: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_LEAD = "the plan's statement of what a lead says; not a claim of this row"


def T1_085():
    r = R('T1-085', tags='W-FD; CAV-HN; CAV- Buford-OR; CAV-Bilby; CAV-OOB')
    r.cite_re('burns_c', 3, r"I have distributed the Burnside carbines, in place of Merrill carbines, to the Eighteenth Pennsylvania Cavalry")
    s_m = look(r, "men of the 3rd Indiana lacking muskets who borrowed weapons", r"(3d|third) indiana.{0,300}(without|lacking|no).{0,40}(musket|carbine|arms)|(musket|carbine).{0,100}borrow")
    s_sp = look(r, "Spencer carbines on Buford's line", r"spencer.{0,120}(carbine|rifle)")
    s_pd = look(r, "the per-day presence of each regiment of Gamble's brigade on Jul 1", r"(8th|eighth) new york.{0,200}(july 1|1st instant|first day)")
    r.el('time', 'Jul 1 ≈07:30-09:00', 'Gamble: the skirmishers retarded the enemy several hours', DOC, PART, ['gam_hours'], note='the hours are Gamble\'s own words, not clock times')
    r.el('place', 'Ridges west of town (Herr Ridge to McPherson Ridge),', 'Gamble\'s line about 1 mile in front of the seminary (T1-086)', DOC, PART, ['gam_fence'], note='the ridges are named in the other rows of the day; here the fights are under cover of trees and fences')
    r.el('place', 'behind fence posts and rail fences along the pike', 'The skirmishers fought under cover of trees and fences (Gamble); a low stone fence gave partial shelter (Buford)', DOC, SUP, ['gam_fence', 'buf_fence'], note='post-and-rail fences along the pike are not specified; trees, fences and a low stone fence are')
    r.el('unit', 'Gamble’s 1st Brigade (3rd Indiana, 6 cos; 8th Illinois; 8th NY; 12th Illinois, 4 cos)', base=2)
    r.el('unit', 'dismounted with carbines;', 'The pickets, when dismounting, sent their horses to the rear and fought on foot; the Federal cavalry generally armed with the Sharps carbine (a study of 1910)', DOC, PART, ['bev_foot', 'ny_carb'], note='dismounted is stated; carbines in general, not the brigade on Jul 1')
    r.el('unit', 'every fourth man a horse holder', base=6)
    r.el('action', 'Fights the delaying action;', base=4)
    r.el('action', 'every fourth trooper holds his own horse plus three others;', base=6)
    r.el('action', 'breechloaders reload under cover;', 'The skirmishers fought under cover of trees and fences (Gamble)', DOC, PART, ['gam_fence'], note="'breechloaders reload' is the plan's reading")
    r.gap('action', 'part of the 3rd Indiana lacking muskets borrows weapons', 'Part of the 3rd Indiana lacked muskets and borrowed weapons', search=[s_m])
    r.gap('plan note', 'OOB listing is for the battle; per-day presence of each regiment on Jul 1 is not verified (gap).', 'The presence of each regiment of the brigade on Jul 1', search=[s_pd], note="the held reports give the brigade's composition (Gamble) and organization; the regiments' presence on Jul 1 is not itemised")
    r.el('plan note', 'Carbines: Sharps, Burnside, Gallager, Smith, Merrill mixes', 'Burnside carbines distributed in place of Merrill carbines to the 18th Pennsylvania Cavalry (a dispatch); the cavalry generally armed with the Sharps (1910 study)', DOC, PART, ['burns_c', 'ny_carb'], note='Burnside, Merrill and Sharps are named; Gallager and Smith are not in the passages read')
    r.el('plan note', '(not Spencers) per CAV-Bilby', 'Spencer carbines were not on Buford\'s line on Jul 1', DOC, PART, ['ny_carb'], search=[s_sp], note="no held text names Spencers on Buford's line; the 1910 study names the Sharps")
    return r


def T1_086():
    r = R('T1-086', tags='W-McP; CAV-HN; CAV- ABT; BFR-Sem')
    s_g = look(r, "Buford's horse named Grey Eagle", r"\bgrey eagle\b|gray eagle")
    s_7 = look(r, "a dismounted line of about 7 miles total front", r"(front|line) of (about )?(seven|7) miles|(seven|7) miles (of|in) (front|line)")
    r.el('time', 'Jul 1 ≈08:00', 'Buford watched the advance of the Confederates from the seminary cupola, then came down and met Reynolds (Bachelder; Jerome; the New York volume); Devin held the line for two hours', DOC, PART, ['bach_cup', 'ny_belfry', 'dev_two'], note="'some time that morning'; no clock hour for the cupola")
    r.el('place', 'McPherson Ridge / Seminary Ridge; line from Fairfield Rd to ... Mummasburg Rd', "Gamble's line about 1 mile in front of the seminary, right on the railroad track, left near the Middletown or Fairfield road; Devin on the crest on the right with his right on the road to Mummasburg", DOC, SUP, ['gam_line', 'dev_right'])
    r.el('unit', 'Buford’s division (Gamble left/center; Devin holding the roads on the ... right/north);', base=3, note=None)
    r.el('action', 'Dismounted line stretched about 7 mi total front per ABT;', 'A dismounted line about 7 miles in total front', DOC, X, (), search=[s_7], note="the lines of Gamble and Devin are given in the first elements; no total of 7 miles")
    r.el('action', 'slow withdrawal ≈2 ... h;', 'The cavalry dismounted and held their position for two hours against superior numbers (NPS); Devin held the rebel line in check for two hours', DOC, SUP, ['x3_nps_two', 'dev_two'])
    r.el('action', 'Buford on his old white horse', 'Buford rode an old white horse (regimental address, 1908)', DOC, SUP, ['hall_white'])
    r.gap('action', '“Grey Eagle”', "The horse was named 'Grey Eagle'", search=[s_g], note='the regimental address of 1908 says an old white horse and gives no name')
    r.el('action', 'Buford observes from the Seminary cupola at some time that morning', base=4)
    r.el('plan note', 'Cupola time not stated;', 'The hour of Buford\'s cupola observation is not stated (Bachelder; Jerome)', DOC, SUP, ['bach_cup', 'jer_glass'])
    r.el('plan note', 'Buford/Reynolds cupola meeting is called ... “plausible”', "Jerome (1865): Buford came up and looked through his glass; the signal officer in the belfry saw the First Corps flag, Buford climbed into the tower and Reynolds came up (New York); editors' caption: Buford and Reynolds used the cupola on the first day", DOC, SUP, ['jer_glass', 'ny_belfry', 'bl3_cup'])
    return r


def T1_087():
    r = R('T1-087', tags='SS')
    r.el('time', 'Jul 1 ≈08:00', base=1, note=None)
    r.el('place', 'Moritz’s Tavern, Emmitsburg Rd', 'The tavern lay on the road from Emmitsburg to Gettysburg, 7 miles from the latter (Weld)', DOC, SUP, ['weld_hq', 'weld_tav'])
    r.el('unit', 'Wadsworth’s 1st Division, I Corps;', "Wadsworth's division moved from Marsh Creek on Gettysburg", DOC, SUP, ['wad_8'])
    r.el('unit', 'Reynolds rides with it', "Reynolds' staff moved off from Moritz Tavern at 8 a. m.", DOC, PART, ['weld_8'], note='the staff left at 8 a. m.; riding with the division is not stated')
    r.el('action', 'Marches north toward Gettysburg', base=1, note=None)
    return r


def T1_088():
    r = R('T1-088', tags='UD')
    recut(r, 'T1-088', 'wis_knap', ['the brigade arriving at or near the Gettysburg Seminary at about 13 m. Colonel', 'there ordered the men to unsling and pile'], 'wk')
    s_97 = look(r, "the 97th New York ordered to leave packs under a hill", r"(97th|ninety-seventh) new york.{0,200}(pack|knapsack)|(pack|knapsack).{0,100}(97th|ninety-seventh)")
    s_d = look(r, "dust-gray, sweat-dark men in full march order", r"dust.?gray|sweat.?dark")
    r.el('time', 'Jul 1 ≈08:00-10:00', 'Hours at which the divisions reached the field: toward 11 (Rowley), about 11.30 (150th Pennsylvania), about 12 (Wister\'s brigade at the seminary)', DOC, CONF, ['row_11', 'mcf_1030', 'wis_12'], scenario=['S1', 'S2', 'S3'], note='the march began at 8; the arrivals are at 10.30 to 12')
    r.el('place', 'Emmitsburg Rd and Taneytown Rd approaches', "The 150th Pennsylvania left camp near Emmitsburg in the morning and arrived about noon; the 143rd halted in a field with the Lutheran Seminary on its right front", DOC, PART, ['hui_knap', 'x3_nps143'], note='the Taneytown road is not named in the passages')
    r.el('unit', 'I Corps column; later XI Corps column', "Rowley's division of the First Corps (Stone's brigade: 143rd, 149th, 150th Pennsylvania)", DOC, PART, ['wk', 'hui_143'], note='the Eleventh Corps column is not in the passages')
    r.el('action', 'Marching columns in full march order (haversack, canteen, rolled blanket or gum blanket; some knapsacks),', 'Knapsacks were unslung and left (Stone\'s brigade, 143rd, 150th, 151st Pennsylvania)', DOC, PART, ['wk', 'dana_knap', 'mcf_knap', 'hui_knap'], note='the knapsacks were left before the fight; full march order and rolled blankets are the plan\'s inference')
    r.gap('action', 'dust-gray and sweat-dark from forced marching', 'The men were dust-gray and sweat-dark from forced marching', search=[s_d])
    r.el('plan note', 'Appearance from the union_dress inference;', 'The appearance of the columns', INF, X, (), search=[s_d], note="an inference of the plan (its table of Union dress), not a statement of a source")
    r.el('plan note', 'knapsacks: 97th NY ordered to leave packs under a hill Jul 1,', 'The 97th New York was ordered to leave its packs under a hill on Jul 1', DOC, X, (), search=[s_97])
    r.el('plan note', '143rd PA stacked packs under guard', '143rd Pennsylvania left knapsacks and blankets behind agreeably to orders (Dana); knapsacks unslung and left', DOC, PART, ['dana_knap', 'x3_nps143'], note="'under guard' is not in the passages")
    return r


def T1_089():
    r = R('T1-089', tags='SS; OR-Heth')
    recut(r, 'T1-062', 'cal_600', ['about 600 yards', 'front of the one held during the night'], 'c600')
    r.el('time', 'Jul 1 ≈09:00', "Heth at 9 o'clock supposed cavalry supported by a brigade or two (Heth); Calef: the alarm at about 8 a. m.", DOC, CONF, ['heth_9', 'cal_8'], scenario=['S1', 'S2'])
    r.el('place', 'Heth’s line / ridge west of Willoughby Run', "Calef moved up about 600 yards in front of the position of the night; Heth's second ridge west of the town", DOC, PART, ['cal_8', 'c600'], note='Willoughby Run is not named in the passages')
    r.el('unit', 'Heth; Calef’s battery', base=1)
    r.el('action', 'Heth believes he faces cavalry plus perhaps a brigade or two;', base=1)
    r.el('action', 'Calef’s battery joins the fight;', 'Calef: enemy reported advancing in heavy columns on the Carlisle pike (about 8 a. m.); he moved up 600 yards and Lt. Roder fired the first gun', DOC, SUP, ['cal_8', 'c600', 'cal_gun'])
    r.el('action', 'Buford warns Reynolds', 'Buford kept General Reynolds informed of all that transpired', DOC, PART, ['buf_rey'], note='an hour of 09:00 is not stated')
    r.el('plan note', 'SS lists 09:00 for Calef;', "Calef's own report puts the alarm about 8 a. m.", DOC, CONF, ['cal_8'], scenario=['S1', 'S2'])
    r.el('plan note', 'Heth: “about 9 a.m.” belief', base=1)
    return r


def T1_090():
    r = R('T1-090', tags='ART-Calef; SS')
    recut(r, 'T1-062', 'cal_600', ['about 600 yards', 'front of the one held during the night'], 'c600')
    s_a = look(r, "Archer seen advancing about 1,000 yards away", r"archer.{0,200}(1,000|thousand) yards|(1,000|thousand) yards.{0,200}archer")
    r.el('time', 'Jul 1 ≈09:00-09:55', 'The alarm about 8 a. m. (Calef); at 10 A.M. the artillery was brought into play (Jacobs); 09:00 (SS), about 09:55 (a forum estimate)', DOC, CONF, ['cal_8', 'jac_art'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('place', 'West of McPherson Ridge', 'The battery moved to a position about 600 yards in front of the night position', DOC, PART, ['c600', 'cal_8'], note='west of McPherson Ridge is the plan\'s description')
    r.el('unit', 'Calef’s Battery A, 2nd US (six 3-inch rifles;', 'Calef\'s battery (A, 2nd U. S., six 3-inch)', DOC, SUP, ['cal_gun'])
    r.el('unit', 'sections under Lt. Roder (right), 1st Sgt. Newman (center), Sgt. Pergel (left))', 'Roder\'s section on the right; Pergel\'s (centre) section', DOC, PART, ['cal_gun', 'cal_sect', 'cal_200'], note="Sgt. Newman is not in the passages")
    r.el('action', 'Right and center sections about 600 yd from the hollow;', 'The battery moved to a position about 600 yards in front of the night position', DOC, PART, ['c600'], note='from the night position; a hollow is in no held text')
    r.el('action', 'right section fires the first Union gun of the battle (monument claim);', 'Lieutenant Roder fired the first gun on the head of a column of rebel cavalry', DOC, SUP, ['cal_gun', 'meade_roder'])
    r.gap('action', 'Archer’s brigade seen advancing about 1,000 yd away at ≈09:55 (estimate);', "Archer's brigade seen advancing about 1,000 yards away at about 09:55", search=[s_a])
    r.el('action', 'left section pulled back because woods come within 200 yd', "Pergel's (centre) section was withdrawn because the woods held by the enemy came within 200 yards of its right", DOC, SUP, ['cal_200'], note='the section withdrawn is the centre section in the report; the plan says left')
    r.el('plan note', 'Time conflict: 09:00 (SS) vs ≈09:55 (forum estimate);', 'The hour of Calef\'s fire: about 8 a. m. (Calef); about 10 a. m. (Jacobs)', DOC, CONF, ['cal_8', 'jac_art'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('plan note', 'the “first shot” marker location is unverified', "Calef: Lieutenant Roder's section fired the first gun; Meade (1913) agrees", DOC, PART, ['cal_gun', 'meade_roder'], note='the place of the marker is not in the passages')
    return r


def T1_091():
    r = R('T1-091', tags='SS; NPS-CWS')
    r.el('time', 'Jul 1 ≈09:00-09:30', 'Weld delivered the message at 11.20 a. m., an hour and twenty minutes on the road (so left about 10:00); Jacobs: at 10 a. m. the artillery was brought into play', DOC, CONF, ['weld_1120', 'meade_10', 'jac_art'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('place', 'Gettysburg to McPherson Ridge', 'Reynolds went into and through the town and found Buford and the cavalry engaging the enemy', DOC, SUP, ['weld_found'])
    r.el('unit', 'Reynolds', base=1)
    r.el('action', 'Rides ahead to Buford;', base=1)
    r.el('action', 'sends Meade a message promising to hold as long as possible', 'He sent Weld to Meade to say the enemy were coming on in strong force and he feared they would get the heights; the OR holds no message promising to hold, but Meade\'s instruction of Jul 1', DOC, PART, ['weld_msg0', 'weld_msg', 'meade_hold'], note="'promising to hold' is Weld's later (1912) wording")
    return r


def T1_092():
    r = R('T1-092', tags='BFR-Cupola')
    r.el('time', 'Jul 1 ≈09:30-10:20', 'Reynolds and Buford talked two or three minutes in a field (Weld); Jerome: Buford held on half an hour before Reynolds came', DOC, PART, ['jer_half', 'weld_conf92'], note='the hour of 09:30-10:20 is the plan\'s inference (the row is inferred)')
    r.el('place', 'Lutheran Seminary cupola', 'Buford and Reynolds ascended to the cupola of the Lutheran seminary (New Jersey volume); used the seminary cupola for observations on the first day (editors\' caption; survey record)', DOC, CONF, ['nj_cup', 'bl3_cup', 'x3_habs', 'weld_conf92'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('unit', 'Buford; Reynolds;', base=7)
    r.el('unit', 'Buford’s signal officer Aaron Jerome', base=5)
    r.el('action', 'Buford/Reynolds meeting in the cupola is possible, not proven', 'Jerome (1865): Buford held on half an hour until Reynolds came; the New York volume: Reynolds came to the tower; Weld: they talked in a field on the right of the road', DOC, CONF, ['jer_half', 'ny_belfry', 'weld_conf92'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('plan note', 'Jerome wrote (1865) of meeting Buford in the cupola;', base=1)
    r.gap('plan note', 'a ladder led from the attic to the cupola in 1863', 'A ladder led from the attic to the cupola in 1863', search=[look(r, "a ladder from the attic to the cupola of the seminary in 1863", r"ladder", names=['bl3', 'ny'])], note='the survey record of the building (HABS) is not held in this checkout')
    return r


def T1_093():
    r = R('T1-093', tags='SS')
    s_c = look(r, "a clock hour of about 10:00 for the sighting of the First Corps", r"(belfry|steeple|tower).{0,300}(10 ?o.?clock|10 a\. ?m|ten o.?clock)")
    r.el('time', 'Jul 1 ≈10:00', 'The sighting came about half an hour before Reynolds rode up (Jerome), the fight having raged over an hour (New York)', INF, PART, ['jer_half93', 'ny_belfry'], search=[s_c], scenario=['S1', 'S2'], note='the hour is an inference from the half hour before Reynolds')
    r.el('place', 'Emmitsburg Rd', 'Looking toward Emmitsburg he called Buford\'s attention to an army corps advancing some two miles distant (Jerome)', DOC, SUP, ['jer_flag'])
    r.el('unit', 'I Corps head; signalman Aaron Jerome', "The signal officer in the belfry saw the corps flag of Reynolds' troops; Jerome kept Buford advised; the roster lists Jerome with Gen. Buford at Gettysburg", DOC, SUP, ['ny_belfry', 'buf_jer', 'brown_roster'])
    r.el('action', 'Sees I Corps advancing', base=2)
    return r


def T1_094():
    r = R('T1-094', tags='ART-Calef; ART-StoneSent')
    s_r = look(r, "Calef's battery resupplied with ammunition after the relief", r"calef.{0,300}(resupplied|ammunition.{0,60}(replenish|supplied))")
    s_3 = look(r, "Calef bivouacking near the Third Corps", r"(calef|battery).{0,200}(third corps).{0,200}(bivouac|night)")
    r.el('time', 'Jul 1 ≈10:00', 'Hall marched at 9 a. m. and was ordered into position by Reynolds; opened fire at 10.45 a. m. (Hall); about 10.15 a. m. ordered into action (Hunt)', DOC, CONF, ['hall_9', 'hall_1045', 'hun_1015', 'wad_10'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'McPherson Ridge', 'Hall was ordered into position on the right of the Cashtown road some 400 yards beyond the town; Hall occupied the first position held by Roder\'s section', DOC, SUP, ['hall_9', 'cal_hall'])
    r.el('unit', 'Calef’s battery; Hall’s 2nd Maine Battery', base=3)
    r.el('action', 'Hall relieves Calef;', base=3)
    r.gap('action', 'Calef resupplied,', 'Calef was resupplied with ammunition after the relief', search=[s_r])
    r.el('action', 'later returns to a line in front of Cemetery Ridge;', "Calef's left and centre sections were ordered up again by Wadsworth to reoccupy the ground; later he held a position nearly on his former line until relieved", DOC, PART, ['cal_reoc', 'cal_wheat'], search=[s_3], note="a line in front of Cemetery Ridge is not in the passages; Calef returned to his former line first")
    r.el('action', 'at night about a mile left near the Third Corps;', 'Toward evening the battery moved about a mile to the left to bivouac', DOC, PART, ['cal_biv'], search=[s_3], note='the Third Corps is not named in the passage')
    r.el('count', 'losses 12 wounded, 13 horses', base=5)
    r.el('plan note', 'Relief unit named “Hall’s 2nd Maine” on one monument, “Battery B, 1st Maine” on another', 'The monuments name the unit differently', DOC, CONF, ['hall_name'])
    return r


def T1_095():
    r = R('T1-095', tags='NPS-CWS; W-FD')
    r.el('time', 'Jul 1 ≈10:00-10:20', 'Buford at 10.10 a. m. reports Hill\'s force advancing and driving his pickets and skirmishers very rapidly; the artillery was brought into play at 10 a. m. (Jacobs)', DOC, CONF, ['buf_1010', 'jac_art'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('place', 'Herr Ridge', 'The Confederate section advanced to Herr\'s Ridge and fired the first Confederate gun from the tavern; the second ridge west of the town (Heth; Jacobs)', DOC, SUP, ['bach_herr', 'heth_ridge', 'x3_jac_ridge'])
    r.el('unit', 'Heth’s brigades (Pegram’s guns)', 'The rest of Pegram\'s battalion came up (Bachelder); a few shot from Pegram\'s battalion (Heth)', DOC, SUP, ['bach_peg', 'heth_ridge'])
    r.el('action', 'Reach Herr Ridge about 2 mi west;', 'The distance of Herr\'s Ridge from the town', DOC, X, (), note='no held passage gives the distance of about 2 miles', search=[look(r, "Herr Ridge about two miles west of the town", r"herr.{0,60}(ridge|tavern).{0,100}(2|two) miles")])
    r.el('action', 'Gamble forms on McPherson Ridge;', base=4)
    r.el('action', 'Confederates push the cavalry back', 'Hill\'s force advancing and driving my pickets and skirmishers very rapidly (Buford, 10.10 a. m.)', DOC, SUP, ['buf_1010h', 'buf_1010'])
    r.el('plan note', '10:00 (NPS-CWS) vs 10:20 (W-FD)', 'The hour of the guns at Herr\'s Ridge: about 10:00 (Jacobs); 10:10 Buford\'s report', DOC, CONF, ['jac_art', 'buf_1010'], scenario=['S1', 'S2', 'S3', 'S4'])
    return r


def T1_096():
    r = R('T1-096', tags='W-FD')
    r.el('time', 'Jul 1 ≈10:00-10:30', "The First Division struck the Cashtown road at about 10 a. m. (Wadsworth); regiments reached the field about 9 a. m. (24th Michigan), 10 a. m., 10.30 a. m. (76th New York)", DOC, CONF, ['wad_10', 'mor_9', 'man_10', 'coo_1030'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'])
    r.el('place', 'McPherson Ridge', 'The 1st Division struck the Cashtown road about three-quarters of a mile west of Gettysburg', DOC, SUP, ['wad_10'])
    r.el('unit', 'Wadsworth’s division, I Corps vanguard', base=1)
    r.el('action', 'Arrives;', base=1)
    r.el('action', 'Reynolds confers with Buford, rides back for more', base=2)
    r.el('plan note', 'Pfanz-style estimate for first infantry about 10:00-10:30 (as relayed in the notes)', base=4)
    return r


def T1_097():
    r = R('T1-097', tags='W-FD; NPS-CWS; W-RRcut')
    r.el('time', 'Jul 1 ≈10:00-10:30', "The 1st Division struck the road at about 10 a. m. (Wadsworth)", DOC, PART, ['cut_reg'], note='see T1-096')
    r.el('place', 'McPherson Ridge, north and south of the pike', 'The 95th New York and 14th Brooklyn between the McPherson buildings and the woods (south); the 147th crossed the old railroad to the north', DOC, SUP, ['ny_left', 'ny_147'])
    r.el('unit', 'Cutler’s brigade (76th NY, 147th NY, 56th PA north of pike; 84th NY (14th Brooklyn) and 95th NY south);', base=1)
    r.el('unit', 'Hall’s 2nd Maine Battery;', base=5)
    r.el('unit', 'Iron Brigade (Meredith; 2nd, 6th, 7th WI, 19th IN, 24th MI; black hats)', "The Iron Brigade order from right to left: 2nd Wisconsin, 7th Wisconsin, 19th Indiana, 24th Michigan, the 6th Wisconsin with Cutler; the black hats ('Midwest men in black hats', NPS study)", DOC, SUP, ['dbl_order', 'x3_nps_hats'])
    r.el('action', 'Reynolds positions them;', 'Hall was ordered into position by Reynolds; the Iron Brigade deployed', DOC, PART, ['cal_hall', 'dbl_order'])
    r.el('action', 'Hall replaces Calef', base=5)
    r.el('plan note', 'Three regiments north of the pike and two south', 'The 76th NY, 147th NY and 56th PA north; the 95th NY and 14th Brooklyn south', DOC, SUP, ['cut_reg', 'cut_det'])
    return r


def T1_098():
    r = R('T1-098', tags='OR-Doubleday; W-Herbst; SS')
    r.el('time', 'Jul 1 ≈10:00-10:30', 'The attack began about 10.15 a. m. (Doubleday); Reynolds attacked the enemy about 10.45 a. m. (Howard)', DOC, CONF, ['dbl_1015', 'how_1045'], scenario=['S1', 'S2'])
    r.el('place', 'Herbst Woods (McPherson Woods), south of pike', 'The woods are called Herbst Woods by the National Park Service; McPherson\'s woods by the older accounts', DOC, CONF, ['x3_nps_hw', 'x3_ussm_mcp'], scenario=['S3', 'S4'])
    r.el('unit', 'Iron Brigade (right to left: 2nd WI, 7th WI, 19th IN, 24th MI)', base=1)
    r.el('unit', 'vs Archer’s brigade (1st/7th/14th TN, 13th AL)', base=6)
    r.el('action', 'Iron Brigade hits Archer;', base=2)
    r.el('action', 'crosses Willoughby Run', base=4)
    r.el('action', 'and outflanks his right', base=5)
    r.el('plan note', 'Regiment order from Doubleday', base=1)
    return r


def T1_099():
    r = R('T1-099', tags='OR-Doubleday; SS; W-Rey; W-Herbst')
    r.el('time', 'Jul 1 ≈10:15 (see conflict range)', 'Reynolds killed about 10.15 a. m. (Doubleday, Wadsworth); about 10 a. m. (Beveridge); 11.15 a. m. (Howard, news at 11.30)', DOC, CONF, ['dbl_1015', 'wad_1015', 'bev_10', 'how_1115'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'])
    r.el('place', 'East end of Herbst Woods', 'In the grove (Reynolds\' Grove, the McPherson woods) to the left of the Hagerstown-road viewpoint', DOC, PART, ['bach_grove', 'mi_grove'], note='east versus west of the McPherson Ridge crest is not settled by the passages')
    r.el('unit', 'Reynolds; 2nd Wisconsin (or 19th IN)', 'Nearest regiment: the 2nd Wisconsin, the leading regiment of the charge (Bates 1875); the 19th Indiana (New York volume)', DOC, CONF, ['bates_lead', 'bates_2wi', 'ny1_19in'], scenario=['S9', 'S10'])
    r.el('action', 'Reynolds is shot behind the head/neck and dies almost instantly;', 'Shot in the back of the neck by a volley, killed almost instantly (Weld); shot through the head (Bachelder)', DOC, CONF, ['weld_neck', 'bach_head', 'meade_head'], scenario=['S6', 'S8'])
    r.el('action', 'Doubleday takes I Corps', base=5)
    r.el('plan note', 'TIME: 10:15 (Doubleday OR; W-Rey estimate) / 10:30 (SS; NPS-CWS caption range 10:30-11:30) / 10:40-10:50 (W-Rey).', 'The hour of Reynolds\' death: 10.15 (Doubleday); about 10 (Beveridge); 11.15 (Howard); 10:15 (Cheney)', DOC, CONF, ['dbl_1015', 'bev_10', 'how_1115', 'chen_1015'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'])
    r.el('plan note', 'SHOOTER: sharpshooter / stray round / friendly fire; Heth OR says a shell.', 'Cause: a volley (Weld); a shell (Heth); a sharp-shooter in the woods', DOC, CONF, ['weld_neck', 'heth_shell'], scenario=['S6', 'S7', 'S11'], note='friendly fire is in no held text', search=[look(r, "friendly fire as the cause of Reynolds' death", r"reynolds.{0,300}(friendly|own (men|troops)|accident)")])
    r.el('plan note', 'LOCATION: east vs west McPherson Ridge', 'East versus west of the McPherson Ridge crest', DOC, X, (), note='the grove is named; no passage states east or west of the crest')
    r.el('plan note', 'Clock offset of about 20 min between Union and Confederate sources may explain part of this spread (inferred; no source states the reconciliation).', 'A clock offset of about 20 minutes between the sources explains part of the spread of hours', INF, X, (), note='the plan states that no source states it')
    nc_tail(r, 'Reynolds’ death, place and cause', "the plan's conflict-table entry for Reynolds' death, which the extraction ran into this row (its recommended default is a pending owner decision, kept apart from the sources); its items are carried as scenarios in the elements above")
    return r


def T1_100():
    r = R('T1-100', tags='BFR-Burns')
    r.el('time', 'Jul 1 ≈10:15-10:30', 'Burns with the 150th Pennsylvania about noon (Eustice: about noon); the plan\'s 10:15-10:30; Doubleday (1887): in the field east of the seminary', DOC, CONF, ['eus_noon', 'hui_noon', 'dbl_art', 'pa150_12'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'Chambersburg Pike, McPherson farm', 'Burns fought beside the McPherson woods (a rendering); Doubleday met him in the field east of the seminary', DOC, PART, ['dbl_art', 'dbl_three'], note='the place of the fighting is not stated exactly')
    r.el('unit', 'John Burns (civilian, Chambersburg St);', base=1)
    r.el('unit', 'I Corps/Iron Brigade', 'He fought with the Iron Brigade when the troops retired', DOC, SUP, ['dbl_three'])
    r.el('action', 'Burns fights beside McPherson Woods', base=2)
    r.el('action', 'and is wounded', 'Wounded in three places (Doubleday); five times (a newspaper)', DOC, CONF, ['dbl_three', 'x3_burns_news'], scenario=['S4'])
    r.el('plan note', 'Time not stated', 'About noon (Eustice, 150th Pennsylvania); 11.30 to 12 (the 1914 address); earlier while Doubleday brought up the rear', DOC, CONF, ['eus_noon', 'pa150_1130', 'pa150_12'], scenario=['S1', 'S2', 'S3'])
    return r


def T1_101():
    r = R('T1-101', tags='W-RRcut; W-FD')
    s_l = look(r, "the regiment list of Davis's brigade (11th and 42nd MS and 55th NC)", r"davis.{0,100}(11th|42d|55th)")
    r.el('time', 'Jul 1 ≈10:30', "Cutler's brigade in action from 10 a. m. until 4 p. m. (Cutler); the 76th New York reached the field about 10.30; the 56th Pennsylvania engaged about 11", DOC, CONF, ['cut_10', 'coo_1030', 'hof_11'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'North of pike, McPherson Ridge', "Davis' brigade on the left of the road (the Confederate left, north of the pike); the 147th New York crossed the old railroad to the north side", DOC, SUP, ['heth_dav', 'cut_147'])
    r.el('unit', 'Davis’s brigade (2nd MS named; 11th and 42nd MS and 55th NC from background, regiment list not confirmed in sources read)', base=2, note=None)
    r.el('unit', 'vs Cutler’s three right regiments', base=3)
    r.el('action', 'Davis overlaps Cutler’s right;', base=5)
    r.el('action', 'Wadsworth orders withdrawal', base=6)
    return r


ROWS = [T1_085, T1_086, T1_087, T1_088, T1_089, T1_090, T1_091, T1_092, T1_093, T1_094, T1_095, T1_096, T1_097, T1_098, T1_099, T1_100, T1_101]
