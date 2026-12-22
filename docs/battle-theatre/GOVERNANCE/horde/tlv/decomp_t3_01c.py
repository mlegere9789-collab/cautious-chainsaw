"""T3 series, batch 1 part c (T3-013 to T3-019): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'
CO = "the plan's label that the event began earlier"


def T3_013():
    r = R('T3-013', tags='HN-SPANG; REC-ERA; GBX-SPANG')
    r.notclaimed('(carry- over)', CO)
    r.ussc('sp', ['The Eleventh Corps Hospital occupied the house and farm of Geo. Spangler. The divisions were consolidated under the charge of Dr. Armstrong. It contained 1,900 wounded, of whom 100 were said to be confederates'], 24)
    r.ussc('tab', ['These figures are approximative only, as that was all we sought for at the time'], 24)
    s_o = r.look("the Spangler farm hospital in the Official Records", r"spangler", read="13 hits, all read: a Spangler farm 6 miles from Emmitsburg and Gettysburg as the bivouac of the 151st Pennsylvania before its march on Jul 1; a cavalry quartermaster Lieutenant J. W. Spangler; a signal message of Jul 2 about wagons on the Chambersburg pike at Spangler's; Spangler's Mills in West Virginia; index entries. None states the Eleventh Corps hospital, an operating table, a lantern or a nurse")
    s_n = r.look_lib("the nurses Marilla Hovey and Rebecca Price", r"Marilla\s+(Hovey|Hovy)|Rebecca\s+Price", read="no hit in the held library")
    s_b = r.look_lib("surgeons Brinton and Potter at the Eleventh Corps hospital", r"Brinton.{0,200}(Eleventh|Spangler)|Spangler.{0,200}Brinton|Potter.{0,100}(Eleventh|Spangler)", read="no hit in the held library")
    s_t = r.look_lib("operating tables under the barn forebay and lanterns for chloroform at Spangler's", r"(four|4)\s+(operating\s+)?tables.{0,200}barn|barn.{0,300}(four|4)\s+(operating\s+)?tables|chloroform.{0,200}(lantern|candle)|(lantern|candle).{0,200}chloroform",
                     read="2 hits in one file, both read: a Medical and Surgical History passage on the contents of a transport wagon (stretchers, instruments, chloroform, bandages, candles and lanterns) and a list of supplies (chloroform among them); neither speaks of the Spangler barn, four tables or a choice of lantern over candle")
    r.gap('time', 'Jul 2 night NIGHT', 'The hospital operates night and day on the night of Jul 2', search=[s_o, s_t], tier=INF, note="the Sanitary Commission report gives the hospital and its count, no hour or night's work")
    r.el('place', 'Spangler farm (XI Corps hospital)', 'The Eleventh Corps Hospital occupied the house and farm of Geo. Spangler (Sanitary Commission report of 1863)', DOC, SUP, ['d_sp'])
    r.el('unit', 'Brinton, Potter, XI Corps staff;', 'The divisions of the Eleventh Corps hospital were consolidated under the charge of Dr. Armstrong; Brinton and Potter are named in no held text', DOC, PART, ['d_sp'], search=[s_b], note='the staff in charge is Dr. Armstrong (a different name)')
    r.gap('unit', 'volunteer nurses Marilla Hovey and Rebecca Price', 'The volunteer nurses Marilla Hovey and Rebecca Price', search=[s_n], tier=INF)
    r.gap('action', 'Four operating tables run night and day under the barn forebay;', 'Four operating tables run night and day under the barn forebay', search=[s_o, s_t], tier=INF)
    r.gap('action', 'lanterns burn (safer for chloroform than candles).', 'Lanterns burn, safer for chloroform than candles', search=[s_t], tier=INF)
    r.el('plan note', 'Chloroform and lantern detail from HN-SPANG and Gettysburg Experience; patient count conflicts (about 1,500-2,000).', "The Sanitary Commission table gives the Eleventh Corps hospital 1,800 Union and 100 Confederate wounded, 1,900 in all, 'approximative only'; 1,500 and 2,000 are in no held text; the chloroform and lantern detail rests on web pages", INF, CONF, ['d_sp', 'd_tab'], scenario=['C-038'],
         note="the counts of this hospital are carried as selectable values in the decision record of conflict C-038 (range 1,000 to 2,000, no headline number)")
    return r


def T3_014():
    r = R('T3-014', tags='HMDB-17931; HMDB-17934')
    r.notclaimed('(carry- over)', CO)
    r.ussc('c3', ['The Third Corps Hospital was on high ground south of Schwartz\'s house, about 100 rods above the junction of White\'s Creek with Rock Creek, on Schwietzel\'s farm'], 23)
    r.ussc('c5', ['The Fifth Corps Hospital was in three divisions. The First Division was on Mr. Little\'s farm, north of the house, and south of White\'s Creek, and about 100 rods east of Third Corps. The Second Division was south of Mrs. Jesse Clapsaddle\'s house, across Lousy Run, about 100 rods south of White\'s Creek. The Third Division was about half a mile west of Two Taverns, on Jesse Werley\'s farm'], 24)
    s_m = r.look("the hospitals of the Third and Fifth Corps moving on the night of Jul 2", r"hospital.{0,200}(removed|moved|transferred).{0,200}(night|White\s+Run|Rock\s+Creek)", files=[decomp_t3_lib.D.OR1, decomp_t3_lib.D.OR3, decomp_t3_lib.D.OR2],
                 read="read: hits are hospital moves of the First Corps in June and the removal of wounded on Jul 4 to 6; none says the Third or Fifth Corps hospitals moved on the night of Jul 2")
    s_f = r.look_lib("the Fiscel farm as the site of the Fifth Corps First Division hospital", r"Fiscel|Fiscal\s+farm|Fiscel\s+farm", read="no hit in the held library")
    r.el('time', 'Jul 2 night NIGHT', 'The hospitals shift overnight; the hour of the moves is not stated in any held text', DOC, PART, ['d_c3', 'd_c5'], search=[s_m], note="the Sanitary Commission report gives where the hospitals stood after the battle; it says nothing of a move on the night of Jul 2")
    r.el('place', 'White Run south bank, Rock Creek angle; Fiscel, Clapsaddle farms; west of Two Taverns', "The Third Corps hospital was south of Schwartz's house about 100 rods above the junction of White's Creek with Rock Creek, on Schwietzel's farm; the Fifth Corps Second Division south of Mrs. Jesse Clapsaddle's house; the Third Division half a mile west of Two Taverns on Jesse Werley's farm", DOC, PART,
         ['d_c3', 'd_c5'], search=[s_f], note="'White Run' is the White's Creek of the report; the Fiscel farm is in no held text (the report puts the First Division on Mr. Little's farm)")
    r.el('unit', 'III Corps and V Corps division hospitals', 'The Third Corps hospital (two divisions) and the Fifth Corps hospital in three divisions', DOC, SUP, ['d_c3', 'd_c5'])
    r.el('action', 'Hospitals shift overnight: III Corps from Taneytown Road to the south side of White Run (~300 yd from Rock Creek);', "The Third Corps hospital stood on high ground south of Schwartz's house; the move from the Taneytown road and the distance of 300 yards are in no held text", DOC, PART, ['d_c3'], search=[s_m], note="the report gives the final site (about 100 rods above the junction of White's Creek and Rock Creek), not the move")
    r.el('action', 'V Corps across Rock Creek (1st Div Fiscel farm, 2nd Div near Clapsaddle house, 3rd Div west of Two Taverns).', "Fifth Corps: First Division on Mr. Little's farm, Second Division south of Mrs. Jesse Clapsaddle's house, Third Division half a mile west of Two Taverns", DOC, CONF, ['d_c5'], scenario=['HMDB-17931', 'USSC'],
         note="Clapsaddle and Two Taverns agree with the Sanitary Commission report; for the First Division the report says Mr. Little's farm where the tablet says Fiscel: carried as two values, none chosen")
    r.el('plan note', 'Hour of moves not stated; V Corps 3rd Div ‘near Two Taverns’ on Jul 3 per tablet.', "The Fifth Corps Third Division was about half a mile west of Two Taverns (Sanitary Commission report); the hour of the moves is not stated", DOC, PART, ['d_c5'], note="the date of the position is not given in the report")
    return r


def T3_015():
    r = R('T3-015', tags='HN-WEIKERT')
    r.cite_re('ga_652', 1, r"A few moments after General Weed, the brigade commander, had placed his command in position on this ridge, he was mortally wounded on the summit, near the battery", expect='R217')
    s_w = r.look_lib("Weikert farm as the Fifth Corps Second Division hospital and the death of General Weed there", r"Weikert.{0,300}(hospital|Weed|wounded)|(Weed).{0,300}Weikert", roots=('tmp/library/medical', 'tmp/library/town', 'tmp/library/or27', 'tmp/library/ws9'), read="no hit in the held library")
    s_d = r.look("the hour of General Weed's death", r"Weed.{0,200}(died|death|expired).{0,120}(hour|o.clock|a\.\s*m\.|p\.\s*m\.|night|morning)", read="no hit in the held text")
    r.notclaimed('(carry-over)', CO)
    r.gap('time', 'Jul 2 night, before dawn Jul 3 NIGHT', 'Weed dies on the night of Jul 2, before dawn on Jul 3', search=[s_d], tier=INF, note="the plan's own note: the date was taken from the wording of a tablet and is to be verified; no held text dates his death")
    r.gap('place', 'Weikert farm (V Corps 2nd Div hospital)', 'The Weikert farm, the Fifth Corps Second Division hospital', search=[s_w], tier=INF, note="the Sanitary Commission report puts the Second Division south of Mrs. Clapsaddle's house, not at Weikert's")
    r.el('unit', 'Surgeons; Brig. Gen. Stephen Weed', "Garrard: a few moments after General Weed had placed his command in position on this ridge, he was mortally wounded on the summit, near the battery", DOC, PART, ['ga_652'], note="the mortal wound is stated; the surgeons are not named")
    r.gap('action', 'Weed is carried to the basement and dies before dawn;', 'Weed is carried to the basement and dies before dawn', search=[s_w, s_d], tier=INF, note="Garrard reports the mortal wound on the summit; no held text says where he was carried or when he died")
    r.gap('action', 'amputated limbs are piled outside a window.', 'Amputated limbs are piled outside a window', search=[s_w], tier=INF)
    r.gap('plan note', 'Date of death taken as night of Jul 2-3 from the note’s wording; verify date.', 'The date of death is the night of Jul 2-3', search=[s_d], tier=INF, note="the plan's own request to verify the date; not verified here")
    return r


def T3_016():
    r = R('T3-016', tags='NPS-H1; W-PC')
    r.cite_re('gi_12', 1, r"during a portion of the sitting of the council, which continued up to nearly 12 o.clock, fighting was going on on the right of our line", expect='R')
    r.cite_re('gi_room', 1, r"the council meeting in a room not to exceed 10 feet square", expect='R')
    r.cite_re('mn_rep', 1, r"REPLIES\. Gibbon : 1\. Correct position of the army, but would not retreat\. 2\. In no condition to attack, in his opinion\. 3\. Until he moves", expect='R')
    r.cite_re('mn_bi', 1, r"BiRNEY : Don.t know ; Third Corps used up, and not in good condition to fight", expect='R')
    r.cite_re('mn_th', 1, r"Minutes of council, held Thursday p\. m\., July 2", expect='R')
    s_l = r.look("the Leister house east room as the place of the council", r"Leister", read="1 hit, read: a corps encamped near Leister's Mill on the Conococheague, 1 mile from Williamsport (Jul 14); not Meade's headquarters")
    s_g = r.look("Meade telling Gibbon that the attack will come on his front", r"Meade.{0,200}Gibbon.{0,200}(attack|front|center).{0,100}(your|his)\s+(front|center)|(your|his)\s+front.{0,100}(attack|Lee)", read="no hit in the held text")
    r.el('time', 'Jul 3 ~00:00 NIGHT', "Gibbon (letter of Mar 1864 printed in Meade's report): the council continued up to nearly 12 o'clock; the minutes are headed Thursday p. m., July 2; no start hour is stated", DOC, CONF, ['gi_12', 'mn_th'], scenario=['Row/NPS-H1', 'OR'],
         note="'nearly 12 o'clock' is an end hour recalled in 1864; the page that puts the council at midnight (NPS) is a secondary page; the conflict C-024 states that no source gives the start hour; none chosen")
    r.el('place', 'Leister house (Meade HQ), east room', "Gibbon: the council meeting in a room not to exceed 10 feet square; the Leister house and its east room are named in no report", DOC, PART, ['gi_room'], search=[s_l], note='the size of the room is stated; the house is not')
    r.el('unit', 'Corps commanders Gibbon, A. Williams, Sykes, Newton, Howard, Hancock, Sedgwick, Slocum; Meade', "The minutes carry the replies of Gibbon, Williams, Birney, Sykes, Newton, Howard, Hancock, Sedgwick and Slocum", DOC, PART, ['mn_rep', 'mn_bi'], note="Birney (Third Corps) also replied and is not in the row's list")
    r.el('action', 'Council of war: they advise holding position.', "Replies: Gibbon would not retreat; Williams: stay; Howard: remain; Sedgwick: remain; Slocum: stay and fight it out; Hancock: rectify the position without moving so as to give up the field; Birney: don't know, the Third Corps used up", DOC, PART, ['mn_rep', 'mn_bi'], note="most replies are for remaining; the replies of Birney and Sedgwick ('doubtful') are not unanimous")
    r.gap('action', 'Meade tells Gibbon the attack will come on his front (Jul 2 night prediction of an attack on Gibbon’s sector).', "Meade tells Gibbon the attack will come on his front", search=[s_g], tier=INF, note="not in Gibbon's letter of 1864 as printed in the report")
    r.el('plan note', 'NPS-H1 says midnight. The other fetched pages give no hour; popular accounts that put it earlier were not sourced.', "Gibbon: the council continued up to nearly 12 o'clock (an end hour); the page that says midnight is secondary", DOC, CONF, ['gi_12'], scenario=['Row/NPS-H1', 'OR'], note='carried as two readings')
    return r


def T3_017():
    r = R('T3-017', tags='ENV-ASTRO; STRAT-MET')
    s_d = r.look_lib("a night diary of moonlight at Culp's Hill or at Gettysburg on the night of Jul 2 to 3", r"(moonlight|the\s+moon).{0,120}(Culp|Gettysburg|battle.?field|night\s+of\s+the\s+(2d|3d)|July\s+(2|3))",
                     read="2 hits, both read: a Medical Department history of the Civil War on the long moonlight night of Jul 1 to 2 (the marches to Gettysburg) and a battery history in which the moon rose over the battlefield after the fight of the arrival evening (Jul 1 or 2, no Culp's Hill); neither is the night of Jul 2 to 3 on Culp's Hill")
    r.el('time', 'Jul 3 00:00-04:00 NIGHT', 'The moon positions between 00:00 and 04:00 on Jul 3 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'Whole field (moon SE to S: alt 29 deg az 147 at 24:00; 36 deg az 180 at 02:00; 30 deg az 213 at 04:00)', 'Moon altitude 29.2 degrees and azimuth 147.3 at 24:00, 35.9 and 180.1 at 02:00, 29.8 and 213.3 at 04:00', PROC, 'computed', (), note=EPH)
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Moon 95%-86% lit,', 'Illumination of the moon: 95 to 86 percent (printed) against 94.99 percent at moonrise, 93.2 at 04:00 and 92.3 at moonset (computed)', PROC, CONF, (), scenario=['PDF printed', 'computed'], note="the printed end value is about 6 points under the computed one; both carried, no default; neither is a held source")
    r.el('action', 'sets 07:29 LMT;', 'Moonset at 07:29 local mean time', PROC, 'computed', (), note=EPH)
    r.gap('action', 'Strategypage: moon fairly bright.', 'Strategypage: the moon was fairly bright', search=[s_d], tier=INF, note='a web page that is a lead; no held text of 1863 describes the moonlight of this night')
    r.el('action', 'Fog or dew plausible in Plum Run, Rock Creek and Marsh Creek low ground.', 'Fog or dew in the low ground of Plum Run, Rock Creek and Marsh Creek', PROC, 'procedural', (), note="the plan's inference from the foggy dawn of Jul 2; a reconstruction, no night record")
    r.el('action', 'Animation rule: everything visible but dimmer; moon boost per B.10.', 'Animation rule: everything visible but dimmer, with the moon boost of the plan', PROC, 'procedural', (), note='a design rule of the plan')
    r.el('plan note', 'Moon positions computed; fog/dew is inference from the foggy Jul 2 dawn; no night diary on moonlight at Culp’s Hill found (gap).', 'No diary of the moonlight at Culp\'s Hill on this night was found', INF, X, (), search=[s_d], note="the plan's own gap statement; searched again in the held library with no diary of the night found")
    return r


def T3_018():
    r = R('T3-018', tags='')
    r.notclaimed('(none: gap)', "the plan's note that no source tag was given")
    r.notclaimed('Source to acquire: Longstreet, Alexander, Hill and Ewell reports, Lee report (OR vol. 27), Alexander memoir.', "the plan's list of where to look; not a claim of this row")
    r.notclaimed('open gap', "the plan's own tier mark for the row")
    s_c = r.look("a council of war held by Lee on the night of Jul 3 and the hour of the Lee-Longstreet conversation", r"(council|conference|interview).{0,200}(General\s+Lee|Lee).{0,200}(night|evening).{0,60}(3d|July\s+3)|(night|evening)\s+of\s+the\s+3d.{0,200}(council|conference).{0,100}Lee",
                 read="no hit in the held text")
    s_l = r.look_lib("a council of Lee with Longstreet, Hill and Ewell on the night of Jul 3", r"(Lee|General\s+Lee).{0,200}(Longstreet|Hill|Ewell).{0,200}(council|conference|consulted).{0,200}(night|evening).{0,60}(3d|July\s+3)",
                     read="no hit in the held library")
    r.gap('time', 'Jul 3 night (hour not given) NIGHT', 'The night of Jul 3, hour not given', search=[s_c, s_l], tier=INF)
    r.gap('place', 'Confederate camps and lines', 'The Confederate camps and lines', search=[s_c, s_l], tier=INF)
    r.gap('unit', 'Lee, Longstreet, Hill, Ewell', 'Lee, Longstreet, Hill and Ewell', search=[s_c, s_l], tier=INF)
    r.gap('action', 'Lee’s own council of war and the hour of the Lee- Longstreet conversation: not found in any fetched source.', "Lee's own council of war and the hour of the Lee-Longstreet conversation", search=[s_c, s_l], tier=INF, note="the plan's own statement: not found; searched again in the held reports and library with no hit")
    return r


def T3_019():
    r = R('T3-019', tags='')
    r.notclaimed('open gap', "the plan's own tier mark for the row")
    r.notclaimed('(none: gap)', "the plan's note that no source tag was given")
    r.notclaimed('Source: Johnson, Ewell, Walker, Steuart reports (OR vol. 27); Pfanz, Culp’s Hill and Cemetery Hill.', "the plan's list of where to look; not a claim of this row")
    r.reuse('st_rest', 'wi_4h', 'jo_adv')
    r.cite_re('wa_519', 2, r"After dark, I .{1,3}withdre.{1,3}w, and leaving a picket on the Hanover road, joined the rest of the division in rear of the enemy.s breastworks, which they had driven them from the evening before", expect='R488')
    r.cite_re('ro_dan', 2, r"as the re.?enforce.{0,6}ments had to be in position before daylight, I was compelled to.{1,4} send to General Johnson the troops of my second line, i\. e\., the brigades of Daniel and O.Neal \(excepting the Fifth Alabama\)", expect='R506')
    s_f = r.look("a campfire policy, a brigade-by-brigade map of the overnight positions and the orders for the dawn attack of Johnson's division", r"(camp.?fires?|fires\s+were\s+(not|forbidden)).{0,200}(Johnson|Steuart|Walker|Nicholls|Jones|Culp)|orders?.{0,100}(attack|assault).{0,100}(at\s+daylight|at\s+dawn|next\s+morning).{0,100}(Johnson|Ewell)",
                 read="read: hits are an order of Jun 14 on the Winchester road and a Jul 3 order from Lee's headquarters to Ewell recorded in Ewell's report (the assault to be renewed in the morning); no campfire policy, no brigade-by-brigade overnight map and no order for the dawn attack of Johnson's division are in a report")
    r.el('time', 'Jul 3 night NIGHT', "Steuart: the whole command rested from about 11 p. m. till about daylight; Williams: the brigade remained in position during the night and at early light opened again", DOC, PART, ['d_st_rest', 'd_wi_4h'], note="the night of Jul 2 to 3 (the reports); the plan's heading reads the night of Jul 3")
    r.el('place', 'Culp’s Hill, Confederate side', "Steuart: in the captured works; Williams: about 100 yards from the enemy's works; Walker: in rear of the breastworks taken the evening before", DOC, PART, ['d_st_rest', 'd_wi_4h', 'wa_519'], note="Culp's Hill is not named in the passages")
    r.el('unit', 'Johnson’s division (Walker, Daniel, Smith, O’Neal, Steuart)', "Steuart, Williams (Nicholls' brigade) and Walker report; Rodes sent the brigades of Daniel and O'Neal to Johnson before daylight; Smith's brigade (Early's division) is named in Johnson's report", DOC, PART, ['d_st_rest', 'd_wi_4h', 'wa_519', 'ro_dan'], note="Smith's brigade is in another report of the same series")
    r.el('action', 'Brigade-by-brigade overnight positions, campfire policy and orders for the dawn attack: only the broad outline is known.', "Steuart rested in the captured works; Nicholls' brigade held a line about 100 yards from the Union works; Walker joined the division in rear of the breastworks; Daniel and O'Neal were sent before daylight; no campfire policy or order for the dawn attack is in the reports", DOC, PART,
         ['d_st_rest', 'd_wi_4h', 'wa_519', 'ro_dan'], search=[s_f], note="the plan's own statement that only the outline is known; the outline is quoted here")
    return r


ROWS = [T3_013, T3_014, T3_015, T3_016, T3_017, T3_018, T3_019]
