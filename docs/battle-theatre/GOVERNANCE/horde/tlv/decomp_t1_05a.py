"""T1 series, batch 5 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_TABLE = "a table of the plan (conflicts, gaps and sources to acquire) which the page extraction ran into this row; its entries are claims of other rows and of the conflict register, not of this row"
NC_DUP = "the printed row repeats a fragment of itself (a duplicate of the extraction); the claim is carried by the full copy"


def T1_134():
    r = R('T1-134', tags='W-FD; OR-Hill; NPS-Sem')
    s_f = look(r, "Heth and Rodes attacking the whole First Corps front", r"\b(heth|pettigrew|archer|davis)\b.{0,200}(whole|entire).{0,40}front")
    r.el('time', 'Jul 1 ≈14:30', 'About 2.30 Ewell\'s right wing appeared and Pender was ordered forward (Hill); the brigade in line until 2 p. m. when orders to advance came (Jones); until nearly 4 o\'clock the position was held (Rowley)', DOC, CONF, ['hill_pender', 'j2', 'row4'], scenario=['A', 'B', 'C'])
    r.el('place', 'Herr Ridge to McPherson Ridge', "Pettigrew's brigade broke through the enemy's first, second and third lines", DOC, PART, ['h_three'], note='the ridges are not named in the passage')
    r.el('unit', 'Pettigrew; Brockenbrough', base=2)
    r.el('action', 'Heth’s fresh brigades go in again;', base=1)
    r.el('action', 'Heth and Rodes attack the whole I Corps front', 'Heth\'s division attacked (Heth) and Rodes\' division attacked on the right of the First Corps (T1-126)', DOC, PART, ['h_100', 'row_gen'], search=[s_f], note="the whole front by both divisions is the plan's description; Rowley: a general advance of the enemy about 4")
    r.el('plan note', 'Hill OR 14:30; NPS-Sem 14:30', base=4)
    return r


def T1_135():
    r = R('T1-135', tags='HOSP-17936')
    borrow(r, 'T1-104', 'x3_usscfc')
    s_w = look(r, "A. J. Ward as the corps hospital officer of the First Corps", r"\bward\b.{0,100}(hospital officer|in charge of the hospital|hospital)")
    s_s = look(r, "the chief medical officers staying when the Confederates took the hospitals", r"(surgeons?|medical officers?).{0,200}(remained|stayed|voluntarily).{0,200}(confederates|rebels|enemy)")
    r.gap('time', 'Jul 1 afternoon (time n/s)', 'The hospitals were taken by the Confederates on the afternoon of Jul 1', search=[s_s], note='the hospitals were in the churches and public buildings of the town on Jul 1 (Sanitary Commission); the hour of capture is not stated')
    r.el('place', 'Seminary, Pennsylvania College, courthouse, churches', 'The First Corps hospital in the town occupied several churches and the Court-House; the Schmucker farm buildings near the Seminary sheltered wounded; the Seminary main building a hospital (NPS)', DOC, PART, ['x3_usscfc', 'nps_sch', 'nps_sem'], note='the college building as a First Corps division hospital is not in the passages')
    r.el('unit', 'I Corps medical staff', base=1)
    r.el('unit', 'I Corps division hospitals in the Seminary (Schmucker Hall), Pennsylvania College, the courthouse and churches;', 'The First Corps Hospital was divided; a portion was in the town in the churches and the Court-House', DOC, PART, ['x3_usscfc', 'nps_sem'], note="the division hospitals by name and 'Schmucker Hall' are not in the passages")
    r.cite_re('hb_stay', 1, r"[Ss]urgeons? [Hh]eard and \[?Thomas H\.?\]? Bache refused to leave our wounded, and remained with them as prisoners at Gettysburg")
    r.el('action', 'chief medical officers stay when the Confederates take them', 'Surgeons Heard and Bache refused to leave our wounded and remained with them as prisoners at Gettysburg', DOC, SUP, ['hb_stay'], search=[s_s])
    r.el('plan note', 'Medical director J.T. Heard;', base=1)
    r.gap('plan note', 'corps hospital officer A.J. Ward', 'A. J. Ward was the corps hospital officer', search=[s_w])
    return r


def T1_136():
    r = R('T1-136', tags='EARTH-Sem; W-FD')
    s_g = look(r, "the number of Wainwright's guns (17, 20 or 22)", r"wainwright.{0,300}(seventeen|twenty|twenty-two|17|20|22) guns|(seventeen|twenty-two|22) guns.{0,200}wainwright")
    s_l = look(r, "a barricade of about 600 yards", r"(600|six hundred) yards.{0,100}(barricade|breastwork|rails)|(barricade|breastwork).{0,100}(600|six hundred) yards")
    r.el('time', 'Jul 1 afternoon (before ≈16:00)', 'The line fell back occupying the intrenchments in front of the seminary (Doubleday); Rowley: the First Brigade fell back to a cover of rails', DOC, PART, ['d_prec', 'row_cover'], note='the hour before 16:00 is not stated')
    r.el('place', 'Seminary Ridge, in front of Schmucker Hall', 'Intrenchments in front of the seminary (Doubleday)', DOC, SUP, ['d_prec', 'd_intr'])
    r.el('unit', 'I Corps remnants;', base=2)
    r.el('unit', 'Wainwright’s guns (four batteries,', 'Wainwright: twelve guns concentrated hardly 5 yards apart (Cooper, Stevens, Wilber\'s section)', DOC, PART, ['w12', 'w_stew', 'w_wall'], search=[s_g], note="twelve guns are stated (Cooper, Stewart, Wilber's section); four batteries are not counted")
    r.el('count', '20-22 guns; 17 guns per W-FD)', 'Wainwright: twelve guns concentrated; 17, 20 and 22 are the plan\'s counts', DOC, CONF, ['w12', 'w_stew'], scenario=['A', 'B', 'C'], search=[s_g])
    r.el('action', 'Rail barricade from dismantled fences', base=4)
    r.el('action', 'curving through the small wood, and hasty breastworks', 'Colonel Robinson found a slight breastwork of loose rails thrown together; slight intrenchments by Robinson\'s division', DOC, SUP, ['wwr', 'd_intr'])
    r.gap('count', '(about 600 yd) are built', 'The barricade was about 600 yards long', search=[s_l], note="Dr. Schmucker counted 3,108 rails lost (NPS); no length")
    r.el('plan note', 'Gun count: 17 (W-FD) / 20 (Wikipedia, HistoryNet text) / 22 (HistoryNet, Dorsey Pender)', 'Wainwright: twelve guns concentrated hardly 5 yards apart', DOC, CONF, ['w12'], scenario=['A', 'B', 'C'])
    nc_tail(r, 'XII Corps works', NC_TABLE)
    return r


def T1_137():
    r = R('T1-137', tags='BFR-Fence; EARTH-Sem')
    s_p = look(r, "fences along the Chambersburg pike called post-and-rail", r"post.?and.?rail")
    r.el('time', 'Jul 1 afternoon', base=1, note=None)
    r.el('place', 'Seminary Ridge', 'A cover of rails hastily thrown up near the seminary (Rowley)', DOC, SUP, ['row_cover'])
    r.el('unit', 'I Corps remnants', base=2, note=None)
    r.el('action', 'Fence rails stripped from the fields for the barricade', 'A cover of rails hastily thrown up; a slight breastwork of loose rails thrown together; Dr. Schmucker counted 3,108 rails lost from his farm, most probably going to build the barricade', DOC, SUP, ['row_cover', 'wwr', 'nps_rails'])
    r.el('action', '(fence-damage event keyed to the barricade schedule)', 'The enemy reached a rail fence 33 paces in front of the regiment (Dwight); the skirmishers fired from behind a paling fence (Wainwright)', DOC, PART, ['dw33', 'paling'], note="the 'fence-damage event' is the plan's schedule item")
    r.el('plan note', 'Fences along the Chambersburg Pike are documented as post-and- rail', 'Fences along the pike as post-and-rail on Jul 1', DOC, PART, ['dw33', 'paling'], search=[s_p], note='rail and paling fences are named; post-and-rail is the NPS wording of the study')
    return r


def T1_139():
    r = R('T1-139', tags='HOSP-Weikert; BFR-Pierce')
    r.el('time', 'Jul 1 afternoon', 'About one o\'clock they started on foot', DOC, SUP, ['tp_1'])
    r.el('place', 'Weikert farm / Taneytown Rd', 'At Weikert\'s she carried water from the spring to the moving column', DOC, SUP, ['tp_water'])
    r.el('unit', 'Tillie Pierce (civilian, 15)', 'Tillie Pierce; her age is not in the passages', DOC, PART, ['tp_wk'], search=[look(r, "Tillie Pierce's age of 15", r"(tillie|matilda).{0,100}(fifteen|15 years)")], note='her age is stated by the plan only')
    r.el('action', 'Leaves home for the Weikert farm;', base=1)
    r.el('action', 'carries water to marching columns until the Weikert spring runs dry (Jul 1)', base=3)
    r.el('plan note', 'Time not stated;', 'About one o\'clock they started on foot (Pierce)', DOC, CONF, ['tp_1'], scenario=['A'], note="a time is stated by her (about one o'clock); the plan says none")
    r.el('plan note', 'she returns Jul 7', base=5)
    return r


def T1_140():
    r = R('T1-140', tags='HOSP-Spangler')
    s_u = look(r, "the Spangler family confined to an upstairs room", r"spangler.{0,200}(upstairs|room|confined|family)")
    r.gap('time', 'Jul 1 mid-afternoon', 'The staff took the farm in mid-afternoon on Jul 1', search=[s_u], note='the farm served as the Eleventh Corps field hospital (NPS); no hour of the taking')
    r.el('place', 'Spangler farm (Baltimore Pike side, east of Cemetery Hill)', 'The tablet of the Eleventh Corps hospital is on Hospital Road 700 feet east of the George Spangler farm house', INF, SUP, ['nps_tab', 'nps_fh'])
    r.el('unit', 'XI Corps medical staff', 'Dr. D. G. Brinton was in charge of the 2nd Division, 11th Corps Union hospital at the Spangler farm; the Eleventh Corps hospital located there', INF, SUP, ['nps_brin', 'nps_arm'])
    r.gap('action', 'Take the farm; family confined to an upstairs room; first wounded by about 16:00', 'The staff took the farm, the family was confined to an upstairs room, and the first wounded had arrived by about 16:00', search=[s_u])
    r.el('plan note', 'Spangler counts range 1,500 / about 1,900 / about 2,000', 'Counts of wounded: 1,500, about 1,900, about 2,000 (the plan); 1,000 and 1,800 in the delegated decisions', INF, CONF, ['nps_fh'], scenario=['A', 'B', 'C', 'D', 'E'])
    nc_tail(r, 'Pettigrew’s June 30 report', NC_TABLE)
    return r


def T1_141():
    r = R('T1-141', tags='W-FD')
    r.el('time', 'Jul 1 ≈15:00', 'Baxter was engaged over two hours and relieved by the First Brigade; the line held about 3 p. m. (Coulter)', DOC, PART, ['b_rel', 'c3'], note='about 3 p. m. by Coulter; the hour of the relief is not stated')
    r.el('place', 'Oak Ridge', "Paul's brigade went to Baxter's assistance", DOC, SUP, ['d_paul'])
    r.el('action', 'Baxter withdraws;', 'Baxter was engaged over two hours and was relieved by the First Brigade of the Second Division', DOC, PART, ['b_rel'], note="'withdraws' is the plan's word; the report says relieved")
    r.el('action', 'Paul’s brigade replaces him', base=2)
    r.el('action', 'Paul wounded (blinded)', base=3)
    return r


def T1_142():
    r = R('T1-142', tags='W-FD; OR-Ramseur; OR- ONeal')
    s_r = look(r, "Ramseur's attack at about 15:00", r"ramseur.{0,250}(3|three) ?(p\. ?m|o.?clock)")
    r.el('time', 'Jul 1 ≈15:00', "Lambeth (14th North Carolina): about 2 p. m. the command moved to the front; Grimes: about 4", DOC, CONF, ['lam2', 'grim4'], scenario=['A', 'B'], search=[s_r])
    r.el('place', 'Oak Ridge / Mummasburg Rd and pike', 'Daniel engaged the enemy posted along a railroad cut and in the woods behind it', DOC, PART, ['dan_cut'], note='the Mummasburg road is not in the passage')
    r.el('unit', 'Daniel’s brigade; Ramseur’s brigade', base=3)
    r.el('action', 'Daniel attacks along the pike and into the railroad cut;', 'Rodes: Daniel made a desperate, gallant and entirely successful charge across the railroad', DOC, SUP, ['r_dan', 'dan_cut'])
    r.el('action', 'Ramseur attacks last', 'Ramseur\'s brigade, kept in reserve to support Iverson and O\'Neal, was ordered forward', DOC, SUP, ['r_ram', 'r_res'])
    r.el('action', '(reaches the field a few minutes after O’Neal falls back)', base=4)
    return r


def T1_143():
    r = R('T1-143', tags='Beale; CWM; WHN- Hancock; CWN')
    r.el('time', 'Jul 1 ≈15:00', 'Hancock arrived at 3 p. m. (Hancock); about an hour before the 5.25 dispatch (Hancock); at 4 p. m. (Howard); about 4.30 (Howard)', DOC, CONF, ['h3', 'h525', 'how4', 'how430'], scenario=['A', 'B', 'C', 'D', 'E'])
    r.el('place', 'Gettysburg', 'Hancock arrived at Gettysburg (his report); Cemetery Hill (Buford, Howard)', DOC, SUP, ['h3', 'buf_h'])
    r.el('unit', 'Hancock', base=1, note=None)
    r.el('action', 'Arrives per his own report', base=1)
    r.el('plan note', 'HANCOCK ARRIVAL: ≈15:00 (his report via Beale) / “before 16:00” (CWM) / ≈16:00 (SS; WHN) / ≈16:30 (CWN).', 'Hancock: 3 p. m.; Howard: 4 p. m.; Howard narrative: 4.30 p. m.; Meade: about the time of the withdrawal', DOC, CONF, ['h3', 'how4', 'how430', 'meade_wd'], scenario=['A', 'B', 'C', 'D', 'E'])
    r.el('plan note', 'Dispatch to Meade 17:25 says “an hour since” (Beale treats it as a misprint)', base=2)
    r.el('plan note', 'Clock offset of about 20 min between Union and Confederate sources may explain part of this spread (inferred; no source states the reconciliation).', 'A clock offset of about 20 minutes explains part of the spread', INF, X, (), note='no source states it (the plan\'s own note)')
    return r


def T1_144():
    r = R('T1-144', tags='OR-Gordon; OR-Doles')
    r.el('time', 'Jul 1 ≈15:00', 'About 3 p. m. Gordon was ordered to move forward (Gordon); a little after 2 o\'clock (Hays)', DOC, CONF, ['g3', 'h2'], scenario=['A', 'B'])
    r.el('place', 'Barlow’s Knoll', base=6)
    r.el('unit', 'Gordon’s brigade (about 1,200 after one regiment detached)', 'Gordon formed his brigade on the right of the division, with the 26th Georgia detached', DOC, PART, ['g_form'], note='about 1,200 is not stated in the passage')
    r.el('action', 'Ordered to advance in support of Rodes’ left', base=2)
    r.el('plan note', 'Doles’ own timing is ≈15:30', 'The enemy\'s cavalry picket appeared in force on Doles\' front (3.30); the brigade formed at 1 p. m.', DOC, PART, ['h2'], note="Doles' own report is carried in T1-149")
    return r


def T1_145():
    r = R('T1-145', tags='W-FD; CWN; OR-Gordon')
    recut(r, 'T1-145', 'e_short', ['After a short but hot contest. Gordon succeeded in routing the force opposed to him, consisting of a diviision of the Eleventh Corps,', 'by Brigadier-General Barlow, of the Federal army, and drove it back with great slaughter'], 'es')
    r.el('time', 'Jul 1 ≈15:00-16:00', 'About 3 o\'clock the enemy appeared in front with heavy masses of infantry (Schurz); after a short but hot contest Gordon routed the force (Early)', DOC, PART, ['s_three', 'es'], note='the hours are Schurz\'s and Gordon\'s ("about 3"); no end hour')
    r.el('place', 'Barlow’s Knoll', "Barlow, occupying the knoll, placed Battery G, 4th U. S. Artillery (New York at Gettysburg)", DOC, SUP, ['ny_half', 's_barlow'])
    r.el('unit', 'Barlow’s division (von Gilsa: 54th NY, 68th NY, 153rd PA; Ames);', base=6)
    r.el('unit', 'Early’s division (Gordon, Hays, Avery); Early’s artillery under Lt. Col. Hilary Jones', 'Early\'s division: Gordon, Jones\' battalion of artillery', DOC, SUP, ['e_art', 'e_gord', 'j12'])
    r.el('action', 'Jones opens; Gordon attacks; the knoll falls;', 'Jones\' artillery opened on the enemy\'s infantry and artillery; Gordon was ordered forward; after a short but hot contest Gordon routed a division of the Eleventh Corps under Barlow', DOC, SUP, ['e_art', 'es', 'j12'])
    r.el('action', 'Barlow shot and captured; Ames retreats', "Schurz: the Second Brigade fell back; Barlow", DOC, PART, ['s_fell', 's_barlow'], note="Barlow's wound and capture are in the later rows; the passages cited here speak of the brigade falling back")
    r.el('plan note', 'Fight ≈20 min (CWN) vs less than an hour (W-FD)', 'The fight lasted about 20 minutes (Civil War News) or less than an hour (Wikipedia)', DOC, X, (), note="no held report gives the duration; 'a short but hot contest' (Early)", search=[look(r, "the duration of the fight at Barlow's Knoll", r"(gordon|barlow).{0,250}(twenty minutes|half an hour|20 minutes)")])
    return r


def T1_146():
    r = R('T1-146', tags='CWN')
    recut(r, 'T1-146', 'f_brady', ['The remainder of the regiment (six companies), under', 'Colonel Fowler, advanced with the other regiments of the brigade to the left and front of the town'], 'fb')
    s_h = look(r, "the hour of Fowler's death and of Wilkeson's death", r"(fowler|wilkeson).{0,200}(time|hour|o.?clock)")
    r.el('time', 'Jul 1 ≈15:00-16:00', 'Wilkeson\'s battery came up about 11 a. m.; Fowler was killed when the regiment advanced and deployed', DOC, PART, ['w_11', 'fb'], search=[s_h], note='no hour of death')
    r.el('place', 'Barlow’s Knoll', "Wilkeson's battery posted by Barlow close to the enemy; the regiment advanced to the left and front of the town", DOC, PART, ['w_hunt', 'fb'], note='the knoll as a name is not in these passages')
    r.el('unit', 'Col. Douglas Fowler (killed);', 'Lieut. Colonel Douglas Fowler, 17th Connecticut, killed (casualty return; Brady)', DOC, CONF, ['f_ret', 'fb'], scenario=['A'], note='the rank: Lieut. Colonel (the seed says Col.)')
    r.el('unit', 'Lt. Col. Baynard Wilkeson (hit, later dies)', "Wilkeson, a young officer only nineteen years old, was fatally wounded; died that night in the Almshouse (New York at Gettysburg); Lieutenant Wilkeson of the battery (Bancroft)", DOC, CONF, ['w_alms', 'w_ban'], scenario=['A'], note="a lieutenant of Battery G, 4th U. S. Artillery, not a Lt. Col.")
    r.el('action', 'Counterattack failures on the knoll', 'The six companies of the regiment advanced and deployed; Fowler was killed', DOC, PART, ['fb', 'f_adv'], note='a counterattack failure is the plan\'s description')
    r.el('plan note', 'Exact times not given', 'The hour of Fowler\'s death and of Wilkeson\'s death are not given', DOC, SUP, ['w_alms', 'fb'], search=[s_h])
    for sp in ('Jul 1 ≈15:00-16:00', 'Barlow’s Knoll', 'Col. Douglas Fowler', 'Counterattack failures on', 'documented', 'Exact times not given', 'CWN'):
        r.notclaimed(sp, NC_DUP)
    return r


def T1_147():
    r = R('T1-147', tags='W-FD; SS')
    borrow(r, 'T1-134', 'h_three')
    r.el('time', 'Jul 1 ≈15:00-15:30', 'Collapse of the lines about 15:00-15:30 (SS); afternoon (Wikipedia)', DOC, PART, ['mor_wd'], note='no hour in the passages cited')
    r.el('place', 'Seminary Ridge', 'Morrow was wounded just before reaching the barricade west of the seminary building', DOC, SUP, ['mor_wd'])
    r.el('unit', 'Biddle’s brigade (151st PA: 337 of 467 lost);', 'The 151st Pennsylvania went into the fight with 21 officers and 446 men (McFarland); the revised return of the First Corps', DOC, CONF, ['mcf_roll', 'rev_151'], scenario=['A', 'B'])
    r.el('unit', 'Meredith’s Iron Brigade (24th MI: 399 of 496 lost; Col. Morrow captured) vs Pettigrew', "The 24th Michigan's strength on Jul 1 was 496; Morrow was wounded and left the field", DOC, CONF, ['mor_str', 'mor_loss', 'mor_cap', 'rev_24mi'], scenario=['A', 'B'])
    r.el('action', 'Pettigrew’s assault on the McPherson Ridge line', 'Pettigrew\'s brigade broke through the enemy\'s lines (Heth)', DOC, SUP, ['h_three'])
    r.el('plan note', 'SS puts collapse 15:00- 15:30; W-FD says “afternoon”', 'The hour of the collapse of Biddle\'s and the Iron Brigade lines', DOC, X, (), note='no held report gives the hour')
    return r


def T1_148():
    r = R('T1-148', tags='W-FD; SS; W-RRcut')
    recut(r, 'T1-148', 'd_down', ['Stone himself was shot down, battling to the last. The gallant Colonel Wister,', 'succeeded', 'in command, was also wounded, and the command devolved upon Colonel Dana, of the One hundred and forty-third Pennsylvania Volunteers'], 'dd')
    s_c = look(r, "Colonel Stone captured", r"(roy stone|colonel stone).{0,200}(captured|prisoner)")
    r.el('time', 'Jul 1 ≈15:00-16:00', 'In the fight at the railroad cut Colonel Stone was severely wounded and Colonel Wister', DOC, PART, ['d_aff'], note='no hour')
    r.el('place', 'Pike and railroad cut', 'The fight at the railroad cut', DOC, SUP, ['d_aff'])
    r.el('unit', 'Stone’s “Bucktail” brigade vs Daniel', "Stone's brigade; the fight at the railroad cut; Rodes: Daniel's brigade", DOC, PART, ['d_aff', 'dd'], note="Daniel's brigade as the opponent is in the Confederate reports (T1-142)")
    r.el('action', 'Stone wounded', 'Stone himself was shot down, battling to the last; in the fight at the railroad cut Colonel Stone was severely wounded (Doubleday); Stone: being wounded he was carried from the field', DOC, SUP, ['dd', 'd_aff', 's_own'])
    r.el('action', '(SS says captured)', 'Stone was captured', DOC, X, (), search=[s_c], note='a casualty statement lists him among the wounded; the NPS: carried into the McPherson barn for first aid')
    r.el('plan note', 'Wounded vs captured', 'Colonel Roy Stone among the wounded (casualty statement); carried into the stable of the McPherson barn (NPS)', DOC, CONF, ['pa_stone', 'nps_stone'], scenario=['A', 'B'])
    return r


def T1_149():
    r = R('T1-149', tags='OR-Doles')
    r.el('time', 'Jul 1 ≈15:30', "The enemy's cavalry picket appeared in force on Doles' front; skirmishers (3.30)", DOC, SUP, ['d_330'])
    r.el('place', 'Hill east of Rock Creek', 'The brigade attacked the enemy on the hill with Gordon on its left and drove him from behind (Doles); Rock Creek', DOC, PART, ['d_rock', 'd_gordon'], search=[look(r, "a hill east of Rock Creek in Doles' report", r"doles.{0,250}(east of rock creek|beyond rock creek)")], note='east of Rock Creek is not stated in the passage')
    r.el('unit', 'Doles’ brigade', base=1, note=None)
    r.el('action', 'Seizes a hill against cavalry,', base=1, note=None)
    r.el('action', 'later attacks a stone barrier', "The brigade later attacked the enemy on the hill and drove him from behind", DOC, PART, ['d_rock'], note='a stone barrier is not named in the passage')
    return r


ROWS = [T1_134, T1_135, T1_136, T1_137, T1_139, T1_140, T1_141, T1_142, T1_143, T1_144, T1_145, T1_146, T1_147, T1_148, T1_149]
