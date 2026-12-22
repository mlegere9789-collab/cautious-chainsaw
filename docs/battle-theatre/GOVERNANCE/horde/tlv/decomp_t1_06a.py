"""T1 series, batch 6 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_TABLE = "a table of the plan (conflicts, gaps and sources to acquire) which the page extraction ran into this row; its entries are claims of other rows and of the conflict register, not of this row"
NC_NEXT = "the heading of the next period of the plan, which the extraction ran into this row; it is the claim of that period's own rows, not of this row"
SC = ['A', 'B', 'C', 'D', 'E']


def T1_166():
    r = R('T1-166', tags='W-FD')
    s_c = look(r, "313 men of Coster's brigade captured and two of four guns lost", r"(coster|kuhn).{0,300}(313|314).{0,40}(captured|prisoners|missing)")
    r.el('time', 'Jul 1 afternoon (time n/s)', 'After 3.20 Steinwehr was permitted to push out Coster\'s brigade beyond the town (Howard); Steinwehr arrived about 2 o\'clock', DOC, PART, ['h_coster', 'h_320', 'st2'], note='the afternoon of Jul 1 after 3.20 p. m.; no hour of the overwhelming')
    r.el('place', 'Kuhn’s brickyard', 'Schurz ordered Coster to a position north and east of Gettysburg; Hoke\'s brigade was met near the brickyard (Bachelder)', DOC, SUP, ['st_brick', 'bach_brick'])
    r.el('unit', 'Col. Coster’s brigade (sent from Steinwehr’s reserve)', base=1)
    r.el('action', 'Overwhelmed by Hays and Avery;', 'Hoke\'s brigade moved up Stevens\' Run and was met near the brickyard (Bachelder); Hunt: Heckman\'s battery held its ground until the enemy', DOC, PART, ['bach_brick', 'hunt_heck'], note='the overwhelming by Hays and Avery is carried by the Confederate reports of T1-162')
    r.el('count', '313 captured;', "Coster's brigade lost 55 killed, 228 wounded and 314 missing (597) in the battle (Battles and Leaders)", INF, CONF, ['bl_597'], scenario=['A'], search=[s_c], note='314 missing for the three days (a later account); the seed counts 313 captured on Jul 1')
    r.el('count', '2 of 4 guns lost', "Heckman's battery (K, 1st Ohio, four 12-pounders) held its ground until the enemy was upon it; two guns (Hunt)", DOC, SUP, ['hunt_heck', 'hunt_two'])
    return r


def T1_167():
    r = R('T1-167', tags='W-FD')
    r.el('time', 'Jul 1 afternoon (time n/s)', "Hays: Gordon's brigade was ordered to advance a little after 2 o'clock; the 45th New York: about 4 p. m. the regiment was withdrawn", DOC, CONF, ['hays_gordon', 'ny45_4'], scenario=['A', 'B'])
    r.el('place', 'Oak Ridge / town', 'The monument stands 300 yards in advance; New York at Gettysburg: the regiment met severe fire', DOC, PART, ['m_front', 'ny_brown'], note='Oak Ridge is not named in the passages')
    r.el('unit', '157th NY', base=2)
    r.el('action', 'Counterattack surrounded;', 'The regiment under Col. Brown met severe fire of infantry; 200 of its men', DOC, PART, ['ny_brown', 'ny_200', 'ny_far'], note='surrounded is the plan\'s word')
    r.el('count', '307 lost (75%)', base=1)
    return r


def T1_168():
    r = R('T1-168', tags='ABT-Civ; BFR-Sem; BFR-PennHall')
    s_a = look(r, "the Seminary taken by late afternoon and held through the battle", r"seminary.{0,200}(taken|seized|occupied).{0,100}(late afternoon|evening|5 p\. ?m)")
    r.el('time', 'Jul 1 late afternoon', 'At the close of the fight Ewell\'s corps occupied the town (Jacobs); Perrin: the charge reached within 200 yards of the enemy\'s last position about the third hour', DOC, PART, ['j_town', 'p_coll'], note='no hour')
    r.el('place', 'Town, Seminary, Pennsylvania Hall', 'The town; the seminary building stood in the Confederate line after the first day (Bachelder); Pennsylvania College used as a Confederate hospital', DOC, SUP, ['j_town', 'b73_sem', 'b89_col'])
    r.el('unit', 'Confederates', 'Early entering by the York railroad and Rodes by the Cashtown road together captured the town (Ewell)', DOC, SUP, ['e_york', 'e_cash'])
    r.el('action', 'Occupy the town;', base=1)
    r.el('action', 'enter houses seeking Union soldiers, food and sharpshooter positions;', 'Confederate sharpshooters on the house tops and in a house garret; at night they entered houses (Hospital Scenes; Pierce)', DOC, PART, ['hs_roofs', 'tp_cellar', 'tp_garret'], note='the seeking of food and of Union soldiers is not itemised in the passages; the NPS page on the civilians is not held as text in this checkout')
    r.el('action', 'take the Seminary and Pennsylvania College;', 'The seminary building stood in the Confederate line after the first day; Pennsylvania College was used as a Confederate hospital; General Lee reconnoitred from the cupola', DOC, SUP, ['b73_sem', 'b89_col', 'j_cupola'])
    r.gap('action', 'Seminary taken by late afternoon, held through the battle', 'The Seminary was taken by late afternoon of Jul 1 and held through the battle', search=[s_a], note="Doubleday remained at the seminary until hostile bayonets appeared around it (about 16:00-16:20, T1-160); the building stood in the Confederate line after the first day (Bachelder)")
    return r


def T1_169():
    r = R('T1-169', tags='HOSP-17939')
    r.el('time', 'Jul 1 evening', 'Hard: it was not until after noon that the wounded were removed to the church; the church in the town in the afternoon', DOC, PART, ['hard_noon', 'hard_church'], note='the evening of Jul 1 is the plan\'s; no hour')
    r.el('place', 'Cavalry hospital, Presbyterian Church', base=4)
    r.el('unit', 'Cavalry Corps medical staff', base=5, note='Surgeons Beck, Rulison and Vosburg were left to attend the wounded')
    r.el('action', 'Church hospital falls to the Confederates;', 'The church fell to the Confederates', DOC, X, (), search=[look(r, "the Presbyterian church hospital falling to the Confederates", r"presbyterian church.{0,300}(confederate|rebel|captured|prisoners)")], note='Hard: the wounded were in the church and surgeons were left; the capture of the church as such is not stated')
    r.el('action', 'surgeons stay with the wounded', base=5)
    return r


def T1_170():
    r = R('T1-170', tags='BFR-Sem; HOSP-Sem')
    s_p = look(r, "a Seminary hospital of 600 to 700 wounded, over 400 Confederate wounded, the Old Dorm last patient Sep 16", r"seminary.{0,200}(600|700|four hundred).{0,100}wounded")
    r.el('time', 'Jul 1 evening', 'The seminary building lay directly in the Confederate line after the first day (Bachelder)', DOC, CONF, ['b73', 'b89'], scenario=['A', 'B'], note='the peak figures are later than Jul 1')
    r.el('place', 'Seminary Ridge', base=1, note=None)
    r.el('unit', 'Wounded of both armies', 'Hospital Scenes (1864): the Seminary hospital had white tents under the trees', DOC, PART, ['hs_tents'])
    r.gap('action', 'Seminary hospital becomes the second- largest (peak 600-700 ... wounded); over 400 Confederate wounded later recovered there;', 'The Seminary hospital became the second-largest, peaking at 600-700 wounded, with over 400 Confederate wounded recovered', search=[s_p])
    r.el('action', 'Old Dorm last patient left Sep ... 16', 'The military relinquished use of the main building as a hospital (NPS)', INF, PART, ['nps_relinq'], note='the date Sep 16 is not in the passage; the NPS says late summer or fall')
    r.el('plan note', 'Peak figures are later than Jul 1', base=1, note=None)
    return r


def T1_171():
    r = R('T1-171', tags='HOSP-ECW; BFR-McPh')
    s_l = look(r, "Maj. Lauson of the 55th Virginia at the McPherson farm", r"(lauson).{0,100}(55th|virginia)|(55th virginia).{0,100}(medical|surgeon|hospital)")
    r.el('time', 'Jul 1 evening', "Wounded of both armies lay in McPherson's barn from Jul 1 (Lieutenant Beath, 88th Pennsylvania)", INF, PART, ['nps_beath', 'nps_barn'], note='the evening is not stated')
    r.el('place', 'McPherson farm', base=1, note=None)
    r.gap('unit', 'Medical staff; 55th Virginia (Maj. Lauson)', 'The medical staff at the farm and Maj. Lauson of the 55th Virginia', search=[s_l], note='the men of the 55th Virginia fired on the Union colour guard at the barnyard lane (NPS); no Major Lauson')
    r.el('action', 'Farmhouse acts as an aid station;', base=5)
    r.el('action', 'barn captured and used as a field hospital', base=2)
    r.el('plan note', 'Barn did NOT burn on Jul 1 (it survives);', base=1)
    r.el('plan note', 'capture date inferred as Jul 1;', 'The barn was captured on Jul 1 (inferred)', INF, SUP, ['nps_further', 'nps_overlook'], note='inferred by the NPS study')
    r.el('plan note', 'the house burned in 1895', base=1, note=None)
    nc_tail(r, 'July 1, EVENING', NC_NEXT)
    return r


def T1_173():
    r = R('T1-173', tags='W-RRcut')
    s_t = look(r, "Wiedrich's battery firing on the Confederates at the railroad cut", r"wiedrich.{0,300}(railroad cut|the cut)")
    r.el('time', 'Jul 1 ≈17:00', "About 5 p.m., when the Union infantry that had advanced through the town was repulsed (Wiedrich); about 4.30 the enemy's single attempt to turn the right", DOC, SUP, ['w_5pm', 'how_430'])
    r.el('place', 'Cemetery Hill', base=1, note=None)
    r.el('unit', 'Wiedrich’s battery (1st NY I)', base=1, note=None)
    r.el('action', 'Fires on Confederates at the railroad cut', 'In the afternoon the battery skirmished with a rebel battery near the road; about 5 p. m. fire on the enemy', DOC, PART, ['w_york', 'w_5pm'], search=[s_t], note="the railroad cut as the target is not stated; Wiedrich: a rebel battery near the road (York road)")
    return r


def T1_175():
    r = R('T1-175', tags='SS; WHN-Hancock; Beale')
    r.el('time', 'Jul 1 17:25', base=1, note=None)
    r.el('place', 'Cemetery Hill', base=2)
    r.el('unit', 'Hancock', base=1, note=None)
    r.el('action', 'Dispatch to Meade: “we can fight here”', base=3)
    r.el('plan note', 'The dispatch says he arrived “an hour since”;', base=4)
    r.el('plan note', 'Beale treats it as a misprint', 'Beale (1897) treats "an hour since" as a misprint', DOC, X, (), search=[look(r, "Beale treating an hour since as a misprint", r"misprint|a hour since")], note="Beale's book is not held")
    return r


def T1_176():
    r = R('T1-176', tags='SS; WHN-Hancock')
    recut(r, 'T1-176', 's_pos', ['The Second Division was moved forward', 'rapidly as possible, and placed, pursuant to orders from General Hancock, on the extreme left of the line'], 'sp')
    r.el('time', 'Jul 1 ≈17:30', "By 5 p. m. Geary's line was on the extreme left (Geary); Ruger: about sunset the division took up a position", DOC, PART, ['g_5pm', 'r_sunset'], note='the hour of 17:30 for the approach is the plan\'s')
    r.el('place', 'Southern battlefield', 'The high ground to the right of and near Round Top Mountain (Hancock)', DOC, SUP, ['h_geary'])
    r.el('unit', 'Slocum’s XII Corps', 'Slocum moved the corps to Two Taverns on the morning of Jul 1 and resumed the march', DOC, SUP, ['s_tt', 'sp'])
    r.el('action', 'Begins approaching;', base=2)
    r.el('action', 'Geary takes position on Cemetery Ridge;', base=7, note=None)
    r.el('action', 'Williams pulls back after news of the retreat', base=5)
    r.el('plan note', 'Slocum arrives ≈18:00 and takes command from Hancock (WHN)', "Hancock: Slocum arrived between 5 and 6 o'clock and he turned over the command (T1-177)", DOC, CONF, ['h_geary', 'g_5pm'], scenario=['S1', 'S2'], note='the hours are carried in T1-177')
    return r


def T1_177():
    r = R('T1-177', tags='WHN-Hancock; SS')
    recut(r, 'T1-177', 'h_56', ['Between 5 and 6 o\'clock, my dispositions having been completed, Major-General Slocum arrived on the field', 'I transferred the command to him'], 'h56')
    r.el('time', 'Jul 1 ≈18:00', "Slocum arrived between 5 and 6 o'clock (Hancock); Hancock's written order reached Howard at 7, Slocum being present; about 7 p. m. Slocum and Sickles arrived (Howard; Meade)", DOC, CONF, ['h56', 'how_7', 'how_rep7', 'mea_7'], scenario=['S1', 'S2'])
    r.el('place', 'Cemetery Hill', 'Cemetery Hill: the north front under Wainwright', DOC, SUP, ['hunt_north'])
    r.el('unit', 'Slocum; Hancock', 'Slocum arrived on the field and Hancock, considering that his functions had ceased, transferred the command to him (Hancock)', DOC, SUP, ['h56'])
    r.el('action', 'Slocum takes over command of the field', base=2)
    r.el('plan note', '≈18:00 (WHN) vs 17:30 approach (SS)', 'Slocum arrived between 5 and 6 o\'clock and Hancock transferred the command (Hancock)', DOC, CONF, ['h56', 'how_7'], scenario=['S1', 'S2'])
    nc_tail(r, 'II Corps arrival at night', NC_TABLE)
    return r


def T1_178():
    r = R('T1-178', tags='OR-Williams')
    recut(r, 'T1-178', 'r_cmd', ['At daylight of July 2, shots were exchanged between our pickets and those of the enemy, with some slight loss on our side', 'Brig. Gen. A. S. Williams. I now received orders from General Williams to take command of the division, General Williams having been placed in command of the corps'], 'rc')
    r.el('time', 'Jul 1 evening', 'About sunset the division took up a position (Ruger)', DOC, SUP, ['r_sunset'])
    r.el('place', 'Two Taverns to the Baltimore Pike', 'At Two Taverns the division received information; it moved up the pike and near Rock Creek was directed by a cross-road toward a hill; a position nearer the Baltimore pike', DOC, SUP, ['w_tt', 'w_hill', 'w2_biv'])
    r.el('unit', 'Williams’ 1st Division (Ruger takes over; Williams commands the corps)', 'Slocum turned the temporary command of the corps to Williams; Ruger took the division on orders from Williams (Ruger: at daylight of July 2 he received the orders)', DOC, SUP, ['w_cmd', 'rc'])
    r.el('action', 'Marches to Two Taverns, is told of the retreat,', base=1)
    r.el('action', 'heads for a commanding hill east of town,', base=2)
    r.el('action', 'finds it held,', 'When about to assault the position the division was ordered to withdraw, as the Union troops had retired (Williams)', DOC, PART, ['w_back'], note="'finds it held' is the plan's reading of the withdrawal")
    r.el('action', 'bivouacs nearer the Baltimore Pike', base=4)
    r.el('plan note', 'OR-Williams does not name Culp’s Hill', base=6, note="Williams names an eminence east of the town and does not name Culp's Hill")
    return r


def T1_179():
    r = R('T1-179', tags='W-FD')
    r.el('time', 'Jul 1 evening', 'On the night of the 1st Sergeant Hussey captured a lieutenant of the 25th Virginia and a man', DOC, SUP, ['g_huss'])
    r.el('place', 'Culp’s Hill', 'The 7th Indiana, by Wadsworth\'s command, took a position on the hill east of Gettysburg', DOC, PART, ['g_pos'], note="the hill east of Gettysburg; Culp's Hill by name is not in Grover's report")
    r.el('unit', '7th Indiana picket', base=1)
    r.el('action', 'Captures a Confederate officer and man from a reconnaissance party;', 'Sergeant Hussey, Company B, unassisted, captured a lieutenant of the 25th Virginia Regiment and a man; Johnson sent a reconnoitering party', DOC, SUP, ['g_huss', 'e_party'], note='a lieutenant and a man (the seed: an officer and man)')
    r.el('action', 'ends the Culp’s Hill attempt', 'Johnson would refrain from attacking the hill until Ewell had notice that the enemy had it in force', DOC, PART, ['e_refrain', 'e_late'], note="'ends the attempt' is the plan's reading")
    return r


def T1_180():
    r = R('T1-180', tags='SS; CWM; EARTH-CH')
    r.el('time', 'Jul 1 evening', 'On the evening of the 1st Wadsworth\'s division was ordered to occupy a hill on the right (Wadsworth)', DOC, SUP, ['wad_hill'])
    r.el('place', 'Cemetery Hill', base=7, note=None)
    r.el('unit', 'Hancock', base=1, note=None)
    r.el('action', 'Orders men toward Culp’s Hill and Little Round Top;', 'Hancock placed Wadsworth\'s division and a battery on the eminence just across the turnpike; sent Geary\'s division to the high ground near Round Top (Hancock)', DOC, PART, ['h_wads', 'h_geary', 'wad_hill'], note="Culp's Hill by name is Hunt's (1887); Round Top Mountain is named by Hancock")
    r.el('action', 'Howard leaves infantry and artillery on Cemetery Hill for the night', base=7)
    r.gap('plan note', 'Hancock’s exact orders to Wadsworth not found', "Hancock's exact orders to Wadsworth", search=[look(r, "Hancock's orders to Wadsworth for Culp's Hill", r"hancock.{0,250}(order|direct).{0,150}wadsworth.{0,200}(culp|hill)")], note="Hancock's report and Doubleday give what he did, not his orders word for word")
    return r


def T1_181():
    r = R('T1-181', tags='EARTH-WoF')
    s_s = look(r, "a dozen spades and shovels from the 6th Wisconsin's regimental wagon", r"(spades|shovels).{0,100}(6th wisconsin|sixth wisconsin)|(6th wisconsin|sixth wisconsin).{0,200}(spades|shovels|intrench)")
    r.el('time', 'Jul 1 evening', "Wadsworth's division was ordered on the evening of Jul 1 to occupy a hill on the right", DOC, SUP, ['wad_hill'])
    r.el('place', 'Cemetery Hill and Culp’s Hill', base=2, note=None)
    r.el('unit', 'Wadsworth’s 1st Division, I Corps (6th Wisconsin first)', base=5, note=None)
    r.el('action', 'First works on the northern slope of Culp’s Hill (Stevens’ Knoll to the summit):', "Hunt (Battles and Leaders, 1888): Wadsworth led the 7th Indiana to Culp's Hill, where under Captain ... works were begun", DOC, PART, ['bl_c', 'bl_d'], note='Hunt of 1888 is a single later account; Stevens\' Knoll and the northern slope are not in the passage')
    r.el('action', 'the 6th WI starts on its own initiative with about a dozen spades and shovels from its regimental wagon;', 'The 6th Wisconsin moved to Cemetery Hill and by Wadsworth\'s direction reported in; the 6th Wisconsin began the works on its own initiative with about a dozen spades and shovels', DOC, PART, ['d_6wi'], search=[s_s], note="the 6th Wisconsin moved by Wadsworth's direction (Dawes); the spades and the initiative are not in the passage")
    r.el('action', 'the rest of the division follows by nightfall', 'The rest of the division followed by nightfall', INF, X, (), note='no held passage; the 95th New York occupied the intrenchments on Jul 2 (Pierce)', search=[s_s])
    r.el('plan note', 'Dimensions: none found', 'No dimensions of the works are stated', DOC, SUP, ['bl_c', 'wad_hill'])
    return r


def T1_182():
    r = R('T1-182', tags='EARTH-Hundreds')
    s_r = look(r, "a breastwork about 10 rods in front of a heavy stone wall", r"(10 rods|ten rods)")
    r.el('time', 'Jul 1 evening', "On Jul 1 the brigade formed a line near Rock Creek toward evening and about dusk was ordered (McDougall)", DOC, SUP, ['m_jul1'])
    r.el('place', 'Lower Culp’s Hill', 'On Jul 2 the brigade formed in the woods about half a mile; the regiment in the front line built a strong breastwork along its front', DOC, PART, ['m_jul2', 'r_jul2'], note="Culp's Hill is not named in the passages")
    r.el('unit', '123rd NY (XII Corps, 1st Division)', base=3, note=None)
    r.el('action', 'Begins breastworks on the lower summit,', 'The regiment, in the front line of the brigade, built a strong breastwork along its front on Jul 2', DOC, CONF, ['r_jul2', 'm_jul2'], scenario=['S1', 'S2'], note="the breastwork is dated Jul 2 in the passages; the letter of the plan dates it Jul 1")
    r.gap('action', 'about 10 rods (about 165 ft) in front of a heavy stone wall (soldier’s letter)', 'The breastworks were about 10 rods in front of a heavy stone wall', search=[s_r], note="the stone wall was there when the breastworks were built (McDougall)")
    r.el('plan note', 'Date Jul 1 per the letter;', 'The works were begun on the evening of Jul 1', DOC, CONF, ['m_jul1', 'm_jul2'], scenario=['S1', 'S2'])
    r.el('plan note', 'the stone wall is presumed pre-existing (inferred)', 'The stone wall was there when the breastworks were built: the rear line lay behind a wall', DOC, SUP, ['m_jul2'])
    return r


ROWS = [T1_166, T1_167, T1_168, T1_169, T1_170, T1_171, T1_173, T1_175, T1_176, T1_177, T1_178, T1_179, T1_180, T1_181, T1_182]
