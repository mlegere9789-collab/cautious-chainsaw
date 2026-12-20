"""T3 series, batch 1 part d (T3-020 to T3-028): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
CO = "the plan's label that the event began earlier"


def T3_020():
    r = R('T3-020', tags='HUNT')
    r.el('time', 'Jul 3 ~01:00 NIGHT', "Hunt: at 1 a. m. of the 3d, Muhlenberg's (F, Fourth United States) and Kinzie's batteries were posted", base=1)
    r.el('place', 'Opposite the XII Corps center, covering the Rock Creek ravine', 'The batteries were posted opposite the center of the line of the Twelfth Corps, so as to command the ravine formed by Rock Creek', base=1)
    r.el('unit', 'Muhlenberg’s and Kinzie’s batteries', "Muhlenberg's (F, Fourth United States) and Kinzie's batteries", base=1)
    r.el('action', 'Posted.', "The batteries were posted at 1 a. m. of the 3d", base=1)
    r.el('action', 'The night is spent repairing, resupplying ammunition and reorganizing batteries that lost men and horses.', 'The night of the 2d was devoted in great part to repairing damages, replenishing the ammunition chests, and reducing and reorganizing such batteries as had lost so many men and horses', base=2)
    return r


def T3_021():
    r = R('T3-021', tags='W-ECF')
    r.reuse('ha_night')
    r.cite_re('gr_dusk', 2, r"just before sunset, I was ordered to report.{1,12}my section of Parrott guns to General Hampton, at Hunters.{1,14}3 miles distant\. Arrived at dusk, and immediately engaged a battery attached to the enemy.s cavalry.{1,100}The engagement lasted until dark, when we were ordered to retire\. Fell back a mile, and took up another position", expect='R479')
    r.cite_re('ha_m3', 2, r"On the morning of July 3, 1 was ordered to move through Hunt.{0,3}erstown, and endeavor to get on the right flank of the enemy", expect='R567')
    s_c = r.look("Hampton's brigade encamped north of Gettysburg after Hunterstown", r"(Hampton|Hampton.s\s+brigade).{0,200}(camp(ed)?|bivouac).{0,100}north\s+of\s+(Gettysburg|the\s+town)", read="no hit in the held text")
    s_t = r.look("the hour of the movement of Hampton and of Custer to Gregg on the morning of Jul 3", r"Custer.{0,200}(Gregg).{0,200}(morning|a\.\s*m\.|o.clock).{0,100}(July\s+3|3d)", read="no hit in the held text")
    r.gap('time', 'Jul 3 early (hour not given) NIGHT', 'Early on Jul 3, the hour not given', search=[s_t], tier=INF, note="Hampton: on the morning of July 3 I was ordered to move through Hunterstown; no hour is given")
    r.el('place', 'North of Gettysburg, Hunterstown area', "Hampton: night coming on, I held the ground until morning, then moved through Hunterstown; Green: fell back a mile", DOC, PART, ['d_ha_night', 'd_gr_dusk', 'd_ha_m3'], note="'north of Gettysburg' is not stated; the ground held was between Hunterstown and Gettysburg (see row T3-002)")
    r.el('unit', 'Hampton’s brigade;', 'Hampton: the brigade held the ground until morning', DOC, SUP, ['d_ha_night'])
    r.el('unit', 'Union cavalry', "Hampton: the enemy had retreated from Hunterstown by morning (the Union cavalry of Kilpatrick's division)", DOC, PART, ['d_ha_night'], note='the Union cavalry is not named in the passage')
    r.el('action', 'Hampton’s brigade camps north of Gettysburg after Hunterstown.', 'Hampton: I held the ground until morning; Green: fell back a mile, took up another position and remained until morning; neither says camps, and neither says north of Gettysburg', DOC, CONF, ['d_ha_night', 'd_gr_dusk'], scenario=['Hampton', 'Green'], search=[s_c], note='held the ground (Hampton) against fell back a mile (Green): carried as two readings')
    r.gap('plan note', 'Hunterstown and Custer- to-Gregg movement times on Jul 3: gap.', "The times of the movements of Hunterstown and of Custer to Gregg on Jul 3", search=[s_t], tier=INF, note="the plan's own statement; no time found")
    return r


def T3_022():
    r = R('T3-022', tags='NPS-H1; HUNT')
    r.cite_re('mu_1', 1, r"On the morning of the 3d, at 1 a\. m\., Batteries F, Fourth U\. S\. Artillery, and K, Fifth U\. S\. Artillery, were placed in position parallel to and on the southwest side of the Baltimore pike, almost directly opposite the center of the line formed by the Twelfth", expect='R314')
    r.cite_re('mu_sh', 1, r"Knap.s Independent Pennsylvania Battery, Lieut\. Charles A\. Atwell commanding, was placed on a knob situated southwest of the.{1,3}pike 100 yards from it, and known on that day as Slocum.s Hill", expect='R314')
    r.cite_re('ri_2', 1, r"On the morning of July 2, I was ordered to place my battery in position on a hill about 1 mile south of Gettysburg and 500 yards west of the Baltimore turnpike", expect='R')
    r.cite_re('ri_3', 1, r"At daylight on the morning of the 3d, I commenced shelling the woods in my front, and continued firing slowly for about three hours", expect='R')
    r.cite_re('ty_dl', 1, r"At daylight on July 3, Captain Rigby.s battery \(A, First Maryland Artillery\) opened fire, by direction of Major-General Slocum, upon the troops across Rock Creek moving on our right", expect='R315')
    r.reuse('hu430', 'hu530')
    r.cite_re('hu_1', 1, r"At 1 a\. m\. of the 3d, Muhlenberg.s \(F, Fourth United States", expect='R028')
    r.cite_re('hu_rig', 1, r"Soon after daylight, Rigby.s battery \(A, Maryland, six 3-inch\) was also .{1,3}laced on the hill", expect='R028')
    s_p = r.look("Powers Hill and McAllister Hill as names of the guns' positions", r"powers.? hill|mcallister.?s? hill", read="no hit in the held text (the reports say Slocum's Hill, a knob southwest of the pike)")
    r.el('time', 'Jul 3 overnight NIGHT', "Muhlenberg: on the morning of the 3d, at 1 a. m., Batteries F and K were placed in position; Hunt: soon after daylight Rigby's battery was placed on the hill; Tyler: at daylight Rigby's battery opened fire; Rigby: on the hill from the morning of Jul 2", DOC, CONF, ['mu_1', 'hu_rig', 'ty_dl', 'ri_2'],
         scenario=['A (Rigby)', 'B (Hunt)', 'C (Tyler)', 'D (NPS-H1)'], note="Muhlenberg and Kinzie at 01:00 are stated; the hour of Rigby's battery has four readings: on the hill from Jul 2 about 14:00 (Rigby), soon after daylight (Hunt), at daylight (Tyler), overnight (a secondary page); none chosen")
    r.el('place', 'Baltimore Pike; Powers Hill; McAllister Hill', "Muhlenberg: southwest side of the Baltimore pike opposite the center of the Twelfth Corps; Slocum's Hill (a knob southwest of the pike); Rigby: a hill about 1 mile south of Gettysburg and 500 yards west of the turnpike", DOC, PART, ['mu_1', 'mu_sh', 'ri_2'], search=[s_p], note="the reports call it Slocum's Hill; 'Powers Hill' and 'McAllister Hill' are in no held report")
    r.el('unit', 'Muhlenberg’s batteries along the Pike;', "Muhlenberg: Batteries F, Fourth U. S. Artillery, and K, Fifth U. S. Artillery, on the Baltimore pike", DOC, SUP, ['mu_1'])
    r.el('unit', 'Rigby’s Maryland battery on Powers Hill;', "Rigby: Battery A, Maryland Artillery, on a hill about 1 mile south of Gettysburg; Hunt: Rigby's battery (A, Maryland, six 3-inch) placed on the hill", DOC, PART, ['ri_2', 'hu_rig'], search=[s_p], note="Powers Hill is not named")
    r.el('unit', 'another battery on McAllister Hill', "Muhlenberg: Knap's Independent Pennsylvania Battery on a knob known as Slocum's Hill and Battery M, First New York Artillery, on a second elevation a quarter of a mile distant", DOC, PART, ['mu_sh'], search=[s_p], note="McAllister Hill is not named")
    r.el('action', 'Guns positioned to cover the XII Corps works.', "Muhlenberg: placed opposite the center of the Twelfth Corps line and controlling the approach of the enemy along the ravine of Rock Creek; Hunt: at 4.30 a. m. they opened into the wood", DOC, SUP, ['mu_1', 'hu430'])
    r.el('plan note', 'Conflict: NPS-H1 puts Rigby on Powers Hill overnight; Hunt has Muhlenberg and Kinzie opposite the XII Corps center at 01:00 and Rigby added after daylight. Animation: Muhlenberg and Kinzie on the Pike at 01:00, Rigby by dawn. Powers Hill emplacement details: gap.',
         "Hunt: Muhlenberg and Kinzie at 1 a. m., Rigby added soon after daylight; Rigby: on the hill from Jul 2 and shelled the woods at daylight of Jul 3; Tyler: opened at daylight; a secondary page puts Rigby overnight", DOC, CONF, ['hu_1', 'hu_rig', 'ri_3', 'ty_dl'], scenario=['A (Rigby)', 'B (Hunt)', 'C (Tyler)', 'D (NPS-H1)'],
         note="the animation preference of the plan (Rigby by dawn) fits readings B and C; the choice is the owner's; the emplacement details of the hill are in no report")
    return r


def T3_023():
    r = R('T3-023', tags='NPS-H1; CWN')
    r.cite_re('ru_back', 1, r"It was ascertained that the breastworks on the right of the swale were unoccupied, and they were taken possession of, but the breastworks on the left of swale, being the whole original position of the First and of part of the Third Brigade, were found to be occupied by the enemy in force", expect='R273')
    r.cite_re('ru_night', 1, r"The Second Division came up soon after\. No change occurred during the night\. At 4.{1,4}30 o.clock on the morning of July 3, fire was opened on the position held by the enemy", expect='R273')
    r.cite_re('co_23', 1, r"They shortly returned with 23 prisoners, and reported that the enemy held our works on the left in large force\. It was also ascertained from the pris.{0,3}oners that .{1,4}John M\..{1,3} Jones. and .{1,4}George H\..{1,3} Steuart.s brigades occu.{0,3}pied our works", expect='R286')
    r.cite_re('lo_8', 1, r"two regiments of this command, namely, the First Regiment Potomac Home Brigade, Maryland Volunteers, Col\. William P, Maulsby, and the One hundred and fiftieth New York Volunteers, Col, J\. H\. Ketcham, arrived, and reported to the First Division, Twelfth Army Corps, at 8 a\. m\. July 3", expect='R282')
    r.cite_re('wa_630', 1, r"Put command in motion at 6\.30 a\. m\. on the 3d|put my command in motion at 6.{0,2}30 a\. m\.", expect='R')
    s_s = r.look("Spangler's Spring named in the reports of the return of the Twelfth Corps", r"spangler.s\s+spring", read="no hit in the held text")
    r.el('time', 'Jul 3 overnight (2-4 a.m. animation window) NIGHT', "Ruger: the breastworks on the left of the swale were found occupied by the enemy and no change occurred during the night; Colgrove: it was quite dark when the skirmishers went forward (about 22:00 on Jul 2); Candy: in position until 3.45 a. m. when the enemy were opened upon by a battery", DOC, CONF, ['ru_back', 'ru_night', 'co_23'],
         scenario=['NPS-H1', 'CWN', 'OR'], note='the row prints overnight with 02:00 to 04:00 as the window; the reports put the return about 22:00 on Jul 2 and no change in the night: carried as three readings, none chosen')
    r.el('place', 'South slope of Culp’s Hill to the works', "Ruger: marched back for its former position; the breastworks on the left of the swale were occupied by the enemy", DOC, PART, ['ru_back'], note="'south slope of Culp's Hill' is not named")
    r.el('unit', 'Ruger’s division;', 'Ruger reports for the First Division, Twelfth Corps, which returned to its line of breastworks', DOC, SUP, ['ru_back'])
    r.el('unit', 'Lockwood’s brigade', "Lockwood: two regiments of his command arrived and reported to the First Division, Twelfth Corps, at 8 a. m. July 3; the brigade was not on the hill during the night", DOC, 'contradicted', ['lo_8'], note="the reports put Lockwood's regiments on the field at 8 a. m. on Jul 3, not in the night")
    r.el('action', 'Withdraw in the dark from the south slope and return;', "Ruger: marched back as rapidly as possible for its former position and found the left of the swale occupied (the return is the evening of Jul 2); no withdrawal from the south slope in the night", DOC, PART, ['ru_back', 'ru_night'], note='the return is stated; the withdrawal from the south slope in the dark is not')
    r.el('action', 'scouts report Confederates in the works at Spangler’s Spring and a daybreak attack is planned.', "Colgrove: the skirmishers returned with 23 prisoners and reported that the enemy held our works on the left in large force; Ruger: at 4.30 on the morning of July 3 fire was opened on the position held by the enemy", DOC, PART, ['co_23', 'ru_night'], search=[s_s], note="Spangler's Spring is not named; the plan for a daybreak attack is not stated")
    r.el('plan note', 'Conflict: overnight, hour unstated (NPS-H1) vs about 04:00 (CWN). Treat 02:00-04:00 as the window (inferred).', "Ruger: no change during the night; Candy: the battery opened at 3.45 a. m.; the hour windows of the row are not in the reports", DOC, CONF, ['ru_night'], scenario=['NPS-H1', 'CWN', 'OR'], note="the window is the plan's inference; carried, none chosen")
    return r


def T3_024():
    r = R('T3-024', tags='HMDB-13997; HN-WALLS; HN-HUNDREDS; DMNA-60; HN-KING')
    r.reuse('hu430', 'hu530')
    r.cite_re('ru_occ', 1, r"but the breastworks on the left of swale, being the whole original position of the First and of part of the Third Brigade, were found to be occupied by the enemy in force", expect='R273')
    r.cite_re('g_4', 1, r"At 4 a\. m\. our artillery, which had been posted to attack the enemy in the intrenchments of Kane.s brigade and Williams. division, opened", expect='R307')
    r.cite_re('st_rest', 2, r"The whole command rested from about l.{0,2}p\. m\. till about daylight", expect='R482')
    s_w = r.look("the 6th Wisconsin starting a line on the evening of Jul 1 with about a dozen spades and shovels, and the 123rd New York works ten rods in front of a stone wall", r"(dozen|twelve)\s+(spades|shovels|picks)|(ten|10)\s+rods\s+in\s+front", files=[decomp_t3_lib.D.OR1, decomp_t3_lib.D.OR3, decomp_t3_lib.D.OR2],
                 read="read: hits are an intrenching-tool return of another corps (picks and shovels of a pioneer company) and an artillery position ten rods in front of a house on another field; neither concerns the 6th Wisconsin, a dozen tools or the 123rd New York")
    r.el('time', 'Jul 3 early morning NIGHT', "Ruger: at 4.30 on the morning of July 3 fire was opened on the position held by the enemy; Greene: at 4 a. m. our artillery opened on the enemy in the intrenchments; Steuart: rested till about daylight in the captured works", DOC, SUP, ['d_ru_occ', 'd_g_4', 'd_st_rest'])
    r.el('place', 'Culp’s Hill, lower works', "Greene: the intrenchments of Kane's brigade and Williams' division, held by the enemy", DOC, PART, ['d_g_4'], note="Culp's Hill is not named in the passage")
    r.el('unit', 'Confederate (Johnson’s div) and Union (XII Corps) lines', "Steuart (Johnson's division) in the captured works; Ruger and Greene (Twelfth Corps) on the line", DOC, SUP, ['d_ru_occ', 'd_st_rest', 'd_g_4'])
    r.el('action', 'Works state at dawn: the lower-hill log works, damaged and unevenly held, with Confederates inside part of them;', "Ruger: the breastworks on the left of the swale were occupied by the enemy in force; Steuart: the command rested in the captured works; the damage to them is the plan's inference", INF, PART, ['d_ru_occ', 'd_st_rest'], note="Confederates inside part of the works is stated; the damage state is an inference")
    r.el('action', 'Union shell fire is aimed at those works;', "Greene: at 4 a. m. our artillery opened on the enemy in the intrenchments of Kane's brigade and Williams' division; Hunt: at 4.30 a. m. the batteries opened into the wood", DOC, SUP, ['d_g_4', 'd_hu430'])
    r.el('action', 'upper hill (60th NY crest, 102nd and 149th in the saddle, 137th on the lower crest, 78th in reserve) remains Union.', "Greene's five regiments held the upper line (see row T3-004); the placing of each regiment (60th on the crest, 102nd and 149th in the saddle, 137th on the lower crest, 78th in reserve) is in no report read", DOC, PART, ['d_g_4'], note="the upper hill stayed Union is stated by Greene; the regimental dispositions are not")
    r.gap('action', 'Wadsworth’s I Corps line (begun evening of Jul 1, 6th Wisconsin first with about a dozen spades and shovels) and the 123rd NY works (about 10 rods in front of a stone wall) are the oldest works on the hill.', "Wadsworth's I Corps line was begun on the evening of Jul 1, the 6th Wisconsin first with about a dozen spades and shovels; the 123rd New York works about 10 rods in front of a stone wall; these are the oldest works on the hill", search=[s_w], tier=INF,
          note="no report read gives these details")
    r.gap('plan note', 'Damage state is inference; thickness, head-log sizes and tool lists: gap.', 'The damage state, the thickness, the head-log sizes and the tool lists of the works', search=[s_w], tier=INF, note="the plan's own gap statement; the damage state is an inference, the rest is not in the held reports")
    return r


def T3_025():
    r = R('T3-025', tags='HN-WEIKERT')
    r.ussc('c5', ['The Fifth Corps Hospital was in three divisions. The First Division was on Mr. Little\'s farm, north of the house, and south of White\'s Creek, and about 100 rods east of Third Corps. The Second Division was south of Mrs. Jesse Clapsaddle\'s house, across Lousy Run, about 100 rods south of White\'s Creek. The Third Division was about half a mile west of Two Taverns, on Jesse Werley\'s farm'], 24)
    s_m = r.look_lib("the Weikert hospital moving east toward the Baltimore Pike on Jul 3 with about 950 treated", r"Weikert.{0,300}(hospital|wounded|950)|950\s+(wounded|men|patients).{0,200}(Weikert|Fifth\s+Corps)", roots=('tmp/library/medical', 'tmp/library/town', 'tmp/library/or27', 'tmp/library/ws9'), read="no hit in the held library")
    s_l = r.look_lib("hospital sites lit by lanterns on the night of Jul 3", r"(lantern|lanterns).{0,200}(hospital|wounded|operating).{0,200}(night|July\s+3)", roots=('tmp/library/medical', 'tmp/library/town', 'tmp/library/ws9'),
                     read="read: hits are lanterns carried by relief parties or surgeons in other hospitals (a Sanitary Commission worker's account of Jul 4 and a surgeon's note on candles and lanterns in the wagon); none speaks of the hospital sites of the Weikert hospital belt on the night of Jul 2 to 3")
    r.gap('time', 'Jul 3 early NIGHT', 'Early on Jul 3', search=[s_m], tier=INF, note="the plan's own note: hour not given")
    r.gap('plan note', 'Hour not given.', 'The hour of the move of the hospital', search=[s_m], tier=INF, note="the plan's own statement that no hour is given")
    r.el('place', 'Weikert farm; hospital belt V Corps 2nd Div hospital; Spangler orchard', "The Fifth Corps Second Division hospital was south of Mrs. Jesse Clapsaddle's house, across Lousy Run (Sanitary Commission report); the Weikert farm and the Spangler orchard are in no held text for this hospital", DOC, PART, ['d_c5'], search=[s_m])
    r.el('unit', 'V Corps 2nd Div hospital;', 'The Fifth Corps hospital in three divisions; the Second Division south of Mrs. Clapsaddle\'s house', DOC, PART, ['d_c5'])
    r.gap('action', 'The Weikert hospital moves east toward the Baltimore Pike early Jul 3 (up to ~950 treated incl. some Confederates).', 'The Weikert hospital moves east toward the Baltimore Pike early on Jul 3, up to about 950 treated, including some Confederates', search=[s_m], tier=INF, note='the Sanitary Commission report gives the Fifth Corps hospital at 1,400 wounded including 75 Confederates; no 950 and no move')
    r.gap('action', 'Hospital sites remain lit by lanterns.', 'The hospital sites remain lit by lanterns', search=[s_l], tier=INF)
    return r


def T3_026():
    r = R('T3-026', tags='NPS-H1')
    r.cite_re('ge_7pm', 1, r"By a staff officer of Major-General Slocum, at 7 p\. m\. I received orders to move the division by the right flank, and follow the First Division, leaving one brigade to occupy the line of works", expect='R293')
    r.cite_re('ge_nospec', 1, r"When ordered thus to leave my intrenchments, I received no spe.{0,3}cific instructions as to the object of the move, the direction to be taken, or the point to be reache.{1,3}, beyond the order to move by the right flank and to follow the First Division", expect='R293')
    r.reuse('ge9')
    r.cite_re('ca_12', 1, r"Remained in position until about 1.{0,2}p\. m\. ; ordered up to the former position on the right of the F.{0,3}irst Corps, and for the purpose of sup.{0,3}porting the Third Brigade", expect='R294')
    r.cite_re('ca_345', 1, r"Remained in the latter position until 3\.45 a\. m\. \[July 3\], when the enemy were opened upon by a battery placed for the purpose of shelling them", expect='R294')
    r.el('time', 'Jul 3 overnight NIGHT', "Geary: at 7 p. m. of Jul 2 orders to move; at 9 p. m. Kane's brigade ordered back; Candy: remained in position until about 12 p. m. (midnight), then ordered up to the former position; in position until 3.45 a. m. of Jul 3", DOC, CONF, ['ge_7pm', 'd_ge9', 'ca_12', 'ca_345'], scenario=['NPS-H1', 'OR'],
         note="the move began at 19:00 on Jul 2 and the last brigade returned about midnight to 01:00 (the row's overnight of Jul 3 is the later part); the readings are carried, none chosen")
    r.el('place', 'Baltimore Pike to Culp’s Hill', "Geary: moved the First and Second Brigades to the right across Rock Creek to the turnpike, then back to the intrenchments", DOC, PART, ['ge_7pm', 'd_ge9'])
    r.el('unit', 'Geary’s division', "Geary's division of the Twelfth Corps: Kane's and Candy's brigades moved, Greene's brigade stayed in the intrenchments", DOC, SUP, ['ge_7pm'])
    r.el('action', 'Geary misreads orders,', "Geary: I received no specific instructions as to the object of the move, the direction to be taken, or the point to be reached", DOC, PART, ['ge_nospec'], note="Geary says he received no specific instructions; he does not say that he misread an order")
    r.el('action', 'marches down the Baltimore Pike, then returns to his works.', "Geary: moved to the turnpike across Rock Creek bridge; at 9 p. m. ordered Kane's brigade to return to its original position and Candy's to follow; Candy: ordered up to the former position at about midnight", DOC, SUP, ['ge_7pm', 'd_ge9', 'ca_12'], note="the hour of return differs by brigade")
    r.gap('plan note', 'Exact hour of return and the regiments in Kane’s, Candy’s, Greene’s brigades at 04:30: gap.', "The exact hour of return and the regiments of Kane's, Candy's and Greene's brigades at 04:30", tier=INF, note="the plan's own gap statement; the brigade hours are quoted in the time element; the regiments at 04:30 are not listed in a report read")
    return r


def T3_027():
    r = R('T3-027', tags='NPS-H1; NPS-ANGLE')
    r.reuse('hall', 'curt', 'tyl', 'hunt_d')
    r.el('time', 'Jul 3 before dawn NIGHT', 'Hall: during the night the line was strengthened as much as possible; Curtis: the rails were nearly covered with earth by daylight; Hunt: by daylight next morning the batteries were withdrawn and replaced by others from the artillery reserve', DOC, SUP, ['hall', 'curt', 'hunt_d'])
    r.el('place', 'Cemetery Ridge, Hancock’s II Corps front', "Hall (Third Brigade, Second Division, Second Corps) on the line of the Second Corps; Tyler: the infantry had constructed a slight breastwork along the entire crest of the hill", DOC, PART, ['hall', 'tyl'], note="the Angle is not named in the passages")
    r.el('unit', 'II Corps; Hunt with reserve batteries', 'Hall reports for a brigade of the Second Corps; Tyler: all the reserve batteries (twelve in number) were in position; Hunt: batteries replaced by others from the artillery reserve', DOC, SUP, ['hall', 'tyl', 'hunt_d'])
    r.el('action', 'II Corps strengthens the stone wall;', "Hall: the line was strengthened with rails, stones and earth thrown up with sticks and boards; Curtis: one spade, the rails nearly covered with earth by daylight", DOC, PART, ['hall', 'curt'], note="a stone wall is not named in these passages; rails, stones and earth are")
    r.el('action', 'Hunt brings up reserve batteries.', 'Hunt: by daylight next morning worn batteries were withdrawn, replaced by others from the artillery reserve; Tyler: the reserve batteries, twelve in number, were in position', DOC, SUP, ['hunt_d', 'tyl'])
    r.el('plan note', 'The Angle wall is a pre-existing farm wall (NPS- ANGLE), not a Union construction. Whatever II Corps added is undocumented: rail or earth reinforcement stays ‘unverified’ (gap).', "Hall: rails, stones and earth thrown up in the night; Curtis: one spade, the rails nearly covered with earth; that the Angle wall was a pre-existing farm wall is in no held report; whether this was at the Angle is not stated", DOC, CONF, ['hall', 'curt'], scenario=['PDF row note', 'OR Hall/Curtis'],
         note="the row's 'undocumented' is contradicted for the Hall sector by two reports; the Angle itself is not named; the rule against building animation on pre-existing features stays")
    return r


def T3_028():
    r = R('T3-028', tags='W-CH; HN-KING')
    r.cite_re('g_rot2', 1, r"The regiments in the intrenchments were relieved from thirty to ninety minutes by others .{1,4}ith fresh ammunition and clean arms", expect='R307')
    r.cite_re('ir_3am', 1, r"At 3 a\. m\. of Friday, July 3, we relieved the One hundred and forty-seventh New York Volunteers in the breastworks, and at 4 a\. m\. the enemy advanced with a yell", expect='R312')
    r.el('time', 'Jul 3 before dawn NIGHT', "Ireland: at 3 a. m. of Friday, July 3, we relieved the 147th New York in the breastworks, and at 4 a. m. the enemy advanced", DOC, SUP, ['ir_3am'])
    r.el('place', 'Culp’s Hill', "Ireland: in the breastworks (the line of the Third Brigade)", DOC, PART, ['ir_3am'], note="Culp's Hill is not named in the passage")
    r.el('unit', 'Greene’s brigade', "Greene: our own regiments engaged were the 60th, 78th, 102d, 137th and 149th New York; Ireland commands the 137th", DOC, SUP, ['g_rot2', 'ir_3am'])
    r.el('action', 'Greene sends some regiments to the rear before dawn to rest and reload.', "Greene: the regiments in the intrenchments were relieved every thirty to ninety minutes by others with fresh ammunition and clean arms; Ireland: at 3 a. m. the 137th relieved the 147th New York in the breastworks", DOC, SUP, ['g_rot2', 'ir_3am'], note="the relieved regiments are the 147th New York (First Corps) in this instance; the rotation in Greene's report is general")
    return r


ROWS = [T3_020, T3_021, T3_022, T3_023, T3_024, T3_025, T3_026, T3_027, T3_028]
