"""T3 series, batch 2 part c (T3-048 to T3-060): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'
SLW = "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3"


def T3_048():
    r = R('T3-048', tags='STRAT-MET; TF-WX')
    r.cite_file('jac3', SL, ['Thermometer readings: 7:00 a.m. 2:00 p.m. 9:00 p.m. 73 87 76'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.cite_file('jac3c', SL, ['At 8:00 a.m., sky again completely covered with cumulostratus clouds'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.el('time', 'Jul 3 07:00', "The guide quoting Jacobs: thermometer readings at 7:00 a. m., 2:00 p. m. and 9:00 p. m. were 73, 87 and 76", INF, SUP, ['jac3'], note="the original table of Jacobs is not held; a secondary page quotes it")
    r.el('place', 'Jacobs’ thermometer, Pennsylvania College', "Jacobs's record is the record of the Pennsylvania College at Gettysburg (the guide's extract)", INF, PART, ['jac3'], note="the place of the thermometer is not stated in the extract")
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', '73 F at 07:00; overcast at 08:00.', "The guide quoting Jacobs: at 8:00 a. m. the sky again completely covered with cumulostratus clouds; 73 at 7:00 a. m.", INF, SUP, ['jac3', 'jac3c'], note="a secondary page quoting Jacobs; the original is not held")
    r.el('plan note', 'Jacobs’ original table not read; values via secondary summaries.', "The values of Jacobs come from a guide that quotes his record; the original table is not read", INF, SUP, ['jac3'], note="the plan's own admission, confirmed")
    return r


def T3_049():
    r = R('T3-049', tags='W-WADE; W-BG')
    r.cite_file('hb9', 'tmp/library/web/nps/NPS-HB9-1954/NPS-HB9-1954.txt', ['Jennie Wade, the only civilian killed during the battle, was accidentally struck by a bullet which passed through a door of the house'], 'NPS-HB9-1954', 'NPS Historical Handbook No. 9, Gettysburg Battlefield (1954)', '19', 'the page marker "=== PAGE 19 ===" precedes the passage', evidence_class='Tier 4 / secondary: later handbook')
    s_w = r.look_lib("Jennie Wade killed by a ball through the kitchen and parlor doors at 548 Baltimore Street", r"Wade.{0,200}(killed|shot|bullet|ball).{0,200}(kitchen|door|parlor)|(kitchen|parlor).{0,200}Wade",
                     read="1 hit, read: a newspaper of Jun 29 1863 with the word 'wade' in an advertisement ('the greatest discovery ever wade'); not Jennie Wade")
    s_b = r.look_lib("the Wade house taking 150 bullet strikes and Wade as the only civilian killed", r"(Wade).{0,300}(only\s+civilian|150\s+(bullet|shot))|only\s+civilian.{0,200}(killed|battle)", read="2 hits in 2 files (and their text copies), all read: the National Park Service handbook No. 9 of 1954 and of 1962: 'Jennie Wade, the only civilian killed during the battle, was accidentally struck by a bullet which passed through a door of the house'; a tourist guide naming John Burns as the only civilian at Gettysburg (not killed). None gives 150 bullet strikes")
    s_c = r.look("civilian casualties in the Official Records of the battle", r"(civilian|citizen).{0,100}(killed|wounded).{0,100}(Gettysburg|town)", read="no hit in the Official Records")
    r.gap('time', 'Jul 3 ~08:00', 'About 08:00 on Jul 3', search=[s_w], tier=INF, note="no held text gives an hour for her death")
    r.gap('place', '548 Baltimore St, Gettysburg (home of Georgia McClellan)', 'The house at 548 Baltimore Street, the home of Georgia McClellan', search=[s_w], tier=INF)
    r.el('unit', 'Jennie (Ginnie) Wade, civilian', 'The National Park Service handbook of 1954: Jennie Wade, the only civilian killed during the battle', INF, SUP, ['d_hb9'], note='a modern handbook; one secondary source')
    r.el('action', 'Wade is killed by a ball through the kitchen and parlor doors;', 'The handbook of 1954: Jennie Wade was accidentally struck by a bullet which passed through a door of the house (one door; kitchen and parlor are not named)', INF, PART, ['d_hb9'], note='a modern handbook; one door is stated, not two')
    r.gap('action', 'the house takes 150+ bullet strikes.', 'The house takes more than 150 bullet strikes', search=[s_b], tier=INF)
    r.el('action', 'She is the only documented civilian killed in the battle (as traditionally told).', 'The handbook of 1954: Jennie Wade, the only civilian killed during the battle', INF, SUP, ['d_hb9'], search=[s_c, s_b], note="the Official Records have no civilian casualty list; the claim rests on a modern handbook, 'as traditionally told'")
    r.gap('plan note', '‘Only civilian killed’ repeated by W-BG; the Wade article excerpt does not say ‘only’. Town is under Confederate control; Union sharpshooters and Confederate snipers exchange fire.', "The town is under Confederate control and Union sharpshooters and Confederate snipers exchange fire", search=[s_c], tier=INF, note="the plan's own note on the wording of its web sources")
    return r


def T3_050():
    r = R('T3-050', tags='HN; GD-FARN')
    r.cite_re('ki_8', 1, r"At 8 a\. m\. , received orders from headquarters Cavalry Corps to move to the left of our line and attack the enemy.s right and rear with my whole command and the Regular Brigade\. By some mistake, General Custer.s brigade was ordered to report to General Gregg, and he did not join me during the day", expect='R359')
    s_b = r.look("the Beitler farm, Low Dutch Road and Pleasonton by name in Kilpatrick's orders", r"Beitler|Low\s+Dutch", read="no hit in the held text")
    r.el('time', 'Jul 3 ~08:00', 'Kilpatrick: at 8 a. m. I received orders from headquarters Cavalry Corps', DOC, SUP, ['ki_8'])
    r.el('place', 'Beitler farm (Baltimore Pike and Low Dutch Rd)', "Kilpatrick: at 8 a. m. I received orders to move to the left of our line; the Beitler farm and the Low Dutch Road are in no report", DOC, PART, ['ki_8'], search=[s_b], note='the orders concern a move to the left of the line')
    r.el('unit', 'Pleasonton; Kilpatrick’s two brigades; Gregg; Custer', "Kilpatrick: headquarters Cavalry Corps; my whole command and the Regular Brigade; General Custer's brigade was ordered to report to General Gregg", DOC, PART, ['ki_8'], note="Pleasonton is not named in the passage; Kilpatrick's 'two brigades' are his whole command")
    r.el('action', 'Orders: Kilpatrick moves north toward Big Round Top;', "Kilpatrick: orders to move to the left of our line and attack the enemy's right and rear", DOC, PART, ['ki_8'], note="the direction north toward Big Round Top is not in the passage: the order says the left of our line")
    r.el('action', 'Custer is redirected to Gregg.', "Kilpatrick: by some mistake General Custer's brigade was ordered to report to General Gregg, and he did not join me during the day", DOC, SUP, ['ki_8'])
    return r


def T3_051():
    r = R('T3-051', tags='GD-FARN')
    s_g = r.look("the 18th Pennsylvania Cavalry (Lieutenant Grier) on the White Church Road resting and feeding horses on the morning of Jul 3", r"(18th|Eighteenth)\s+Pennsylvania\s+Cavalry.{0,300}(White\s+Church|rest|feed|water)|Grier", read="7 hits, all read: Major Darlington's report as commander of the 18th Pennsylvania Cavalry (contents and signature); Captain Snyder of the 18th Pennsylvania Cavalry mortally wounded at Hagerstown on Jul 6; the 18th in the rear of a column at Hanover on Jun 30; a Sergeant Grier of a North Carolina regiment (two reports) and an index entry for Grier. None places the regiment, or a Lieutenant Grier, on the White Church Road on Jul 3")
    r.gap('time', 'Jul 3 morning', 'The morning of Jul 3', search=[s_g], tier=INF)
    r.gap('place', 'White Church Rd', 'The White Church Road', search=[s_g], tier=INF)
    r.gap('unit', '18th PA Cav (Lt. Grier), Farnsworth’s brigade', "The 18th Pennsylvania Cavalry (Lieutenant Grier) of Farnsworth's brigade", search=[s_g], tier=INF)
    r.gap('action', 'Rest, feed and water horses.', 'The regiment rests, feeds and waters horses', search=[s_g], tier=INF)
    return r


def T3_052():
    r = R('T3-052', tags='IB-HAZARD')
    r.cite_re('hz_8', 1, r"The morning of July 3 was quiet until about 8 o.clock, when the enemy suddenly opened fire upon our position, exploding three limbers of Battery A, Fourth U\. S\. Artillery", expect='R132')
    r.cite_re('hz_8e', 1, r"during the forenoon had eight separate engagements", expect='R132')
    r.cite_re('hz_ca', 1, r"First Lieut\. Samuel Canby, Battery A, Fourth U\. S\. Artillery, was severely wounded in the hand\. The morning of July 3 was quiet", expect='R132')
    r.el('time', 'Jul 3 morning', "Hazard: the morning of July 3 was quiet until about 8 o'clock, when the enemy suddenly opened fire upon our position", DOC, SUP, ['hz_8'])
    r.el('place', 'Cemetery Ridge, II Corps artillery', "Hazard commands the Artillery Brigade of the Second Army Corps; the ridge is not named in the passage", DOC, PART, ['hz_8'], note='Cemetery Ridge is not named in the passage')
    r.el('unit', 'Cushing’s Btry A 4th US; Hazard’s II Corps batteries (Woodruff, Arnold, T. F. Brown, Rorty)', "Hazard: Battery A, Fourth U. S. Artillery; the names of the other batteries are in other passages of the report", DOC, PART, ['hz_8'])
    r.el('action', 'Enemy fire explodes three of Cushing’s limbers;', 'Hazard: the enemy suddenly opened fire, exploding three limbers of Battery A, Fourth U. S. Artillery', DOC, SUP, ['hz_8'])
    r.el('action', 'Canby wounded;', "Hazard: First Lieut. Samuel Canby, Battery A, Fourth U. S. Artillery, was severely wounded in the hand (in the narration just before the paragraph on the morning of July 3)", DOC, CONF, ['hz_ca'], scenario=['A', 'B'], note="Hazard places the wound before his paragraph on the morning of Jul 3, so on the day before; the row has it on the Jul 3 morning; two readings carried")
    r.el('action', 'Woodruff fires in eight separate morning engagements.', "Hazard: during the forenoon the battery had eight separate engagements", DOC, PART, ['hz_8e'], note="the battery is named in the sentence before the quoted words")
    r.el('plan note', 'Source is a Hazard report summary on a secondary site.', "Hazard's own report is held in the Official Records and is quoted", DOC, SUP, ['hz_8', 'hz_8e'], note="the plan's note that the source is a summary on a secondary site is out of date: the report is read")
    return r


def T3_053():
    r = R('T3-053', tags='W-1MASS-SS; BLACKFORD; CWN-SMOOTH; GD-CIVIL')
    r.cite_re('bl_1', 2, r"At daybreak on the 3d, we opened fire upon the enemy.s artillery and skirmishers", expect='R527')
    r.cite_re('bl_2', 2, r"the average number of rounds fired was not less than 200, at ranges varying from 300 to 500 yards", expect='R527')
    r.cite_re('bl_3', 2, r"Our loss was not more than 20", expect='R527')
    r.cite_file('to_bb', 'tmp/library/ws9/NJ-TOOMBS-1888__newjerseytroopsi00toom_djvu.txt', ['The regiment was armed with the smooth bore musket, and they used the buck and ball cartridge, calibre sixty-nine, enabling them to give a deadlv fire at short range'], 'NJ-TOOMBS-1888', 'Toombs, New Jersey Troops in the Gettysburg Campaign (1888)', None, 'the printed page of this scan was not found; the passage is in the chapter on Jul 3', evidence_class='Tier 3: account written years later (one witness, carried at inferred)')
    s_m = r.look("the 1st Company Massachusetts Sharpshooters dueling Confederate snipers in the town on Jul 3, John Rupp alone in his house", r"Andrew\s+Sharpshooters|(1st|First)\s+Company\s+Massachusetts\s+Sharpshooters.{0,300}(town|Gettysburg)|John\s+Rupp", read="2 hits, read: a dispatch of June ordering the Andrew Sharpshooters to report, and the index entry 'Andrew sharpshooters, see Massachusetts troops, 1st company'; neither describes the company in the town on Jul 3 or John Rupp")
    r.el('time', 'Jul 3 all day (hour not given)', "Blackford: at daybreak on the 3d we opened fire upon the enemy's artillery and skirmishers", DOC, PART, ['bl_1'], note="the report says daybreak; the row says all day")
    r.el('place', 'Town of Gettysburg, edge-of-town houses (Sweney, Rupp, McCreary)', "Blackford's battalion fired from the town upon the enemy's artillery and skirmishers; the houses of Sweney, Rupp and McCreary are named in no report", DOC, PART, ['bl_1'], note="the report does not name the houses")
    r.el('unit', '1st Co. Massachusetts Sharpshooters (Andrew Sharpshooters, with II Corps);', "The 1st Company Massachusetts Sharpshooters with the Second Corps", DOC, PART, ['bl_1'], search=[s_m], note="no held report read for this row describes the company in the town")
    r.el('unit', 'Blackford’s 5th Ala. Sharpshooter Bn (Rodes’s div);', "Blackford reports for the sharpshooter battalion of Rodes' division", DOC, SUP, ['bl_1'])
    r.el('unit', '12th NJ;', "Toombs: the Twelfth New Jersey was armed with the smooth bore musket and used the buck and ball cartridge", INF, SUP, ['d_to_bb'], note="a work of 1888, one witness; the place of the regiment's action on Jul 3 is not given in the row")
    r.gap('unit', 'civilians (John Rupp alone in his house)', 'John Rupp alone in his house', search=[s_m], tier=INF)
    r.el('action', 'Snipers duel in the town; the Mass. sharpshooters duel Confederate snipers;', "Blackford: we opened fire upon the enemy's artillery and skirmishers at daybreak; the duel of the Massachusetts sharpshooters with Confederate snipers is in no report read", DOC, PART, ['bl_1'], search=[s_m])
    r.el('action', 'Blackford’s battalion fires at 300-500 yd at artillery, skirmishers and infantry, averaging 200+ rounds per man, losses ‘not more than 20’.', "Blackford: the average number of rounds fired was not less than 200, at ranges varying from 300 to 500 yards; our loss was not more than 20", DOC, SUP, ['bl_1', 'bl_2', 'bl_3'], note='the digits are an OCR reading of one scan')
    r.el('action', 'The 12th NJ fires buck and ball (15+ buckshot loads) on Jul 3.', "Toombs: the regiment used the buck and ball cartridge, calibre sixty-nine; the count of buckshot per load is not in the passage", INF, PART, ['d_to_bb'], note="a work of 1888; 15 buckshot loads are not stated")
    r.gap('plan note', 'Place of the 12th NJ’s action and hours not in the notes. Blackford’s arms not named in his report. Bullet pocks on the Sweney south wall are a dressing detail.', "The place and hours of the 12th New Jersey's action, Blackford's arms, and bullet pocks on the south wall of the Sweney house", tier=INF, note="the plan's own notes; Blackford's report names no arms; the pocks are a dressing detail of the plan")
    return r


def T3_054():
    r = R('T3-054', tags='SS-BRIAN')
    r.cite_file('bri', 'tmp/library/web/nps/NPS-BRIEN-FARM/NPS-BRIEN-FARM.txt', ['He appears to have received only $15'], 'NPS-BRIEN-FARM', 'NPS historic structure study of the Brien (Bryan) farm', 'p. 7', 'the page marker "=== PAGE 8 ===" follows the passage', evidence_class='Tier 4 / secondary: later study, quoting claims of the 1870s')
    r.el('time', 'Jul 3 morning (hour not given)', 'The date within Jul 2-3 is not stated', INF, X, (), note="the plan's own note")
    r.el('place', 'Brian (Bryan) farm, Cemetery Ridge', 'The Brien (Bryan) farm on Cemetery Ridge', INF, PART, ['d_bri'], note="the study places the farm; the page is secondary")
    r.el('unit', 'Abraham Brian (free Black farmer); Hays’s HQ', "Abraham Brien, owner of the farm; General Hays' division was in front of it", INF, PART, ['d_bri'])
    r.gap('action', 'Fences nearly destroyed, house ransacked;', 'The fences nearly destroyed and the house ransacked', tier=INF, note="the study says the claim itemized stones, panels of fence and hay and crop damage; it does not say nearly destroyed or ransacked")
    r.el('action', 'claim $1,028, paid $15.', "The study: he appears to have received only $15 out of $1,028 requested; the plan's other page has a claim of $575", INF, CONF, ['d_bri'], scenario=['A', 'B'], note="$1,028 (the study and the row) against $575 (the page of the Park); $15 agrees; none chosen")
    r.el('plan note', 'Date within Jul 2-3 not stated.', 'The date within Jul 2 to 3 is not stated', INF, X, (), note="the plan's own note")
    return r


def T3_055():
    r = R('T3-055', tags='ECW-BLISS; HMDB-BLISS; SS-BLISS; CWT-QUERY')
    r.cite_re('sm_b', 1, r"Soon after, an order came from General Hays to burn the house and barn, and they were accordingly fired\. At 2 p\. m\. a most terrific cannonading was opened upon our front", expect='R123')
    r.cite_re('sm_14', 1, r"an order was received from General Hays, commanding the division, to take the house and barn at all hazards and hold it\. The Fourteenth Connecticut Volunteers was detailed on this service", expect='R123')
    r.cite_re('hy_11', 1, r"About 11 a\. m\. an entire lull occurred, which was continued until nearly 2 p\. m\. Anticipating the movement of the enemy, I caused the house and barn in our front, which interrupted the fire of our artillery, to be burned", expect='R115')
    s_c = r.look_lib("the Bliss claim of $3,256.05 and the sale to Codori in 1865", r"Bliss.{0,300}(3,?256|Codori.{0,100}(1865|bought|purchas))|(3,?256\.05)", read="no hit in the held library")
    s_d = r.look_lib("the Bliss barn about 75 x 33 ft and the double log and frame house", r"Bliss.{0,300}(75\s*(x|by)\s*33|bank\s+barn|double\s+log)", read="no hit in the held library")
    s_h = r.look_lib("Sergeant Hitchcock of the 111th New York at the Bliss farm", r"Hitchcock.{0,200}(111th|Bliss)|Bliss.{0,300}Hitchcock", read="3 hits in 3 files, all read: a Surgeon Bliss and an examiner H. O. Hitchcock in the Medical and Surgical History and a Wisconsin roster entry 'Hitchcock, Bliss D'; none is a Sergeant Hitchcock of the 111th New York at the Bliss farm")
    r.el('time', 'Jul 3 morning (hour not given; forum says late morning)', "Hays: about 11 a. m. an entire lull occurred, which continued until nearly 2 p. m.; I caused the house and barn in our front to be burned; Smyth: soon after, an order came to burn the house and barn; at 2 p. m. the cannonade opened", DOC, CONF, ['hy_11', 'sm_b'], scenario=['forenoon', 'lull'],
         note="the reports place the burning in the lull of about 11 a. m. to nearly 2 p. m. (before the cannonade), later than the row's morning; the forum's late morning is not a source; carried")
    r.el('place', 'Bliss farm (between the lines, Emmitsburg Rd)', "Hays: the house and barn in our front, which interrupted the fire of our artillery", DOC, PART, ['hy_11'], note="the name Bliss and the Emmitsburg road are not in the passage")
    r.el('unit', 'Hays’s division (Smyth’s brigade); 14th Connecticut;', "Smyth: an order from General Hays to take the house and barn; the Fourteenth Connecticut was detailed on this service", DOC, SUP, ['sm_14'])
    r.gap('unit', 'Sgt. Hitchcock, 111th NY; 1st Co. Mass. Sharpshooters cleared snipers', 'Sgt. Hitchcock of the 111th New York and the 1st Company Massachusetts Sharpshooters cleared snipers', search=[s_h], tier=INF)
    r.el('action', 'Bliss house and barn are burned deliberately by order, with hay, straw and cartridge paper.', "Hays: I caused the house and barn in our front to be burned; Smyth: an order came from General Hays to burn the house and barn, and they were accordingly fired", DOC, PART, ['hy_11', 'sm_b'], note="the order is stated; the hay, straw and cartridge paper are not")
    r.el('action', 'Both are ruined before the cannonade (Pennsylvania bank barn about 75 x 33 ft; double log and frame house).', "Smyth: the house and barn were fired; at 2 p. m. the cannonade opened; the dimensions and the construction are in no report", DOC, PART, ['sm_b'], search=[s_d], note="ruined before the cannonade follows from the order of events in Smyth; the sizes are not")
    r.el('plan note', 'Hour: ‘morning’ (marker) vs ‘late morning’ (forum, unreliable). Bliss structures must be burned/ruined before Pickett’s Charge.', "Hays: the burning was within the lull from 11 a. m. to nearly 2 p. m., before the cannonade", DOC, CONF, ['hy_11', 'sm_b'], scenario=['forenoon', 'lull'], note="the hour is carried; before the cannonade is stated")
    r.gap('plan note', 'Claim $3,256.05 unpaid; sold to Codori 1865.', 'The claim of $3,256.05 unpaid and the sale to Codori in 1865', search=[s_c], tier=INF)
    return r


def T3_056():
    r = R('T3-056', tags='HUNT; CWT-HUNT')
    r.el('time', 'Jul 3 10:00', 'Hunt: at 10 a. m. I made an inspection of the whole line', base=1)
    r.el('place', 'Entire Union line', 'Hunt inspects the whole line', base=1)
    r.el('unit', 'Hunt', 'Hunt', base=1)
    r.el('action', 'Inspects the line, finds batteries in good order,', 'Hunt: I made an inspection of the whole line, ascertaining that all the batteries were in good condition and well supplied', base=1)
    r.el('action', 'orders ammunition conserved and no firing at small bodies; if Confederates open, concentrate on one enemy ... battery.', 'Hunt: I gave instructions to the batteries and to the chiefs of artillery not to fire at small bodies, nor to allow their fire to be drawn without promise of adequate results; to concentrate on one battery of the enemy when they opened, and to husband ammunition', base=2)
    return r


def T3_057():
    r = R('T3-057', tags='W-CH')
    r.reuse('g_rot2')
    r.cite_re('gr_1030', 1, r"continued until 10\.30 a\. m\., when the enemy retired", expect='R307')
    r.cite_re('ka_1030', 1, r"kept up a fire of unintermitting strength for seven hours, until about 10\.30 o.clock, when the enemy made their last determined effort by charging in column of regiments", expect='R302')
    r.cite_re('ru_10', 1, r"This state of things continued until about 10 a\. m\.", expect='R273')
    s_w = r.look("the separate timing of Walker's Stonewall Brigade and Daniel against Greene from the east, and Steuart against Candy and Kane", r"(Walker|Stonewall\s+Brigade).{0,300}(Daniel).{0,300}(Greene)|(Steuart).{0,200}(Candy|Kane).{0,200}(advance|attack)", read="no hit in the held text")
    r.el('time', 'Jul 3 ~10:00', "Kane: a fire of unintermitting strength for seven hours until about 10.30 o'clock when the enemy made their last determined effort; Greene: until 10.30 a. m., when the enemy retired; Ruger: this state of things continued until about 10 a. m.", DOC, CONF, ['ka_1030', 'gr_1030', 'ru_10'], scenario=['10:00', '10:30'],
         note="about 10:00 (Ruger) and about 10:30 (Kane, Greene); the decision record of conflict C-031 puts the last charge at about 10:25 to 10:30")
    r.el('place', 'Spangler’s meadow', "Kane and Greene: the line of the Twelfth Corps on the east side of the hill; the meadow is not named", DOC, PART, ['ka_1030', 'gr_1030'])
    r.el('unit', 'Walker’s Stonewall Brigade and Daniel attack Greene from the east; Steuart advances against Candy and Kane', "Greene and Kane: the enemy attacked the line until 10.30; the units of the final attacks are not named in these passages", DOC, PART, ['ka_1030', 'gr_1030'], search=[s_w], note="the Walker/Daniel part is not separately timed in the reports found")
    r.el('action', 'Final Confederate attacks, beaten back.', "Kane: the enemy made their last determined effort by charging in column of regiments; Greene: until 10.30 a. m., when the enemy retired", DOC, SUP, ['ka_1030', 'gr_1030'])
    return r


def T3_058():
    r = R('T3-058', tags='W-CH; HN-WALLS')
    r.cite_re('ge_5', 1, r"At 5 a\. m\. the One hundred and forty-seventh Pennsylvania Volunteers, of Candy.s brigade, was ordered to charge and carry the stone wall occupied by the enemy\. This they did in handsome style", expect='R293')
    r.cite_re('ma_4', 1, r"about 4 a\. m\. the 3d instant this regiment was ordered to attack a position of the enemy on the right, behind a stone wall, running through and covered by a dense woods\. The attack was made with energy under a severe musketry fire", expect='R283')
    s_p = r.look("Pardee Field as a name in the reports", r"Pardee", read="10 hits, all read: Lieutenant-Colonel Ario Pardee, jr., of the 147th Pennsylvania (the contents, the order of battle, Candy's list of regiments, his own report of Jul 4 and index entries); none is a place called Pardee Field")
    r.el('time', 'Jul 3 ~10:00', "Maulsby (1st Maryland Potomac Home Brigade): about 4 a. m. the 3d instant the regiment was ordered to attack; Geary: at 5 a. m. the 147th Pennsylvania of Candy's brigade was ordered to charge and carry the stone wall", DOC, CONF, ['ma_4', 'ge_5'], scenario=['A', 'B'], note='04:00 and 05:00 (the reports) against about 10:00 (a secondary source): carried as two scenarios, none chosen')
    r.el('place', 'Pardee Field', "Maulsby: a position of the enemy on the right, behind a stone wall, running through and covered by a dense woods; Geary: the stone wall occupied by the enemy", DOC, PART, ['ma_4', 'ge_5'], search=[s_p], note="'Pardee Field' is not a name in the reports")
    r.el('unit', '1st Md Potomac Home Brigade (Union); 147th PA (Candy)', "Maulsby commands the First Maryland Potomac Home Brigade regiment; Geary: the 147th Pennsylvania of Candy's brigade", DOC, SUP, ['ma_4', 'ge_5'])
    r.el('action', 'The 1st Md PHB is shot up crossing the open field; the 147th PA replaces it and charges successfully.', "Maulsby: the attack was made with energy under a severe musketry fire, the wall nearly reached, when a brigade of National troops was perceived approaching for the purpose of flanking; Geary: the 147th Pennsylvania was ordered to charge and carry the wall and did so", DOC, PART, ['ma_4', 'ge_5'], note="'shot up crossing the open field' and the replacement of one by the other are not stated")
    r.el('action', 'A stone wall in Pardee Field is attacked.', "Geary: the 147th Pennsylvania charged and carried the stone wall occupied by the enemy", DOC, SUP, ['ge_5'])
    r.gap('plan note', '20th Connecticut, 2nd Md and 1st Md Eastern Shore actions on Jul 3: gap.', "The actions of the 20th Connecticut, the 2nd Maryland and the 1st Maryland Eastern Shore on Jul 3", tier=INF, note="the plan's own gap statement; not searched for in this row")
    return r


def T3_059():
    r = R('T3-059', tags='NPS-H1; W-CH')
    r.cite_re('co_mu', 1, r"In the charge, the Second Massachusetts lost about 130 killed and wounded\. Among the killed was its commander, Lieutenant-Colonel Mudge, who fell while gallantly leading his men in the charge", expect='R286')
    r.cite_re('co_27', 1, r"The Twenty-seventh lost 112 in killed and wounded", expect='R286')
    r.cite_re('ru_dis', 1, r"I sent orders by a staff officer to Colonel Colgrove, commanding third brigade, to advance skirmishers against the enemy at that point, and, if not found in too great force, to advance two regiments, and dislodge him from the br", expect='R273')
    r.cite_re('ru_10', 1, r"This state of things continued until about 10 a\. m\.", expect='R273')
    s_f = r.look("strengths of about 650 and about 1,000 and 100 yards across, losses of 43 and 32 percent", r"(650|six hundred and fifty).{0,200}(Second\s+Massachusetts|Twenty-seventh)|(Second\s+Massachusetts).{0,200}(43|forty-three)", read="no hit in the held text")
    r.el('time', 'Jul 3 ~10:00 (NPS) or near noon (Wikipedia)', "Ruger: this state of things continued until about 10 a. m. (and the attack followed); Colgrove: the charge; the near noon of the secondary page is in no report", DOC, CONF, ['ru_10', 'co_mu'], scenario=['NPS-H1', 'W-CH'], note="about 10 a. m. is compatible with the reports; near noon has no report behind it; carried as the row prints it")
    r.el('place', 'Spangler’s meadow', "Colgrove: the open ground to the left of the breastworks; the meadow is not named", DOC, PART, ['co_mu'])
    r.el('unit', 'Colgrove’s 2nd Mass. and 27th Ind.', "Colgrove: the Second Massachusetts and the Twenty-seventh Indiana charged; the strengths and the 100 yards are in no report read", DOC, PART, ['co_mu', 'co_27'])
    r.gap('count', '(about 650 vs about 1,000 behind works across ~100 yd);', 'About 650 men against about 1,000 behind works, across about 100 yards', search=[s_f], tier=INF, note="no report read gives these strengths or the distance")
    r.el('unit', 'Lt. Col. Mudge', "Colgrove: among the killed was its commander, Lieutenant-Colonel Mudge, who fell while gallantly leading his men in the charge", DOC, SUP, ['co_mu'])
    r.el('action', 'Ruger orders Colgrove to strike the Confederate left flank near the Spring.', "Ruger: I sent orders by a staff officer to Colonel Colgrove to advance skirmishers against the enemy at that point and, if not found in too great force, to advance two regiments and dislodge him", DOC, PART, ['ru_dis'], note="the left flank and the Spring are not in the passage")
    r.el('action', 'The regiments cross the swale and charge, are hit from behind a stone wall;', "Colgrove: the Second Massachusetts and the Twenty-seventh Indiana charged and the charge failed with heavy loss; the stone wall is in other passages of the reports", DOC, PART, ['co_mu', 'co_27'])
    r.el('action', 'Mudge is mortally wounded; they fall back.', "Colgrove: Lieutenant-Colonel Mudge fell while leading his men in the charge", DOC, PART, ['co_mu'], note="'mortally wounded' and 'fall back' are in other passages of the report")
    r.el('count', 'Losses: 2nd Mass. 43%, 27th Ind. 32%.', "Colgrove: the Second Massachusetts lost about 130 killed and wounded; the Twenty-seventh lost 112 in killed and wounded; the percentages are not in the report", DOC, PART, ['co_mu', 'co_27'], note="the percentages follow from the strengths, which are in no report read")
    r.el('plan note', 'Time conflict: about 10:00 (NPS-H1) vs near noon (W- CH). Both agree fighting ended about 11:00; use 10:00-11:00.', "Ruger: about 10 a. m.; Kane and Greene: until about 10.30; fighting ended about 10:30 to 11:00 in the reports of the corps", DOC, CONF, ['ru_10'], scenario=['NPS-H1', 'W-CH'], note="the plan's choice of 10:00 to 11:00 is a window: carried, none chosen")
    return r


def T3_060():
    r = R('T3-060', tags='W-CH')
    r.cite_re('ru_dis', 1, r"I sent orders by a staff officer to Colonel Colgrove, commanding third brigade, to advance skirmishers against the enemy at that point, and, if not found in too great force, to advance two regiments, and dislodge him from the br", expect='R273')
    r.cite_re('ru_mis', 1, r"mistake of the staff officer, or misunderstanding on the part of Colonel Colgrove", expect='R273')
    s_p = r.look("Slocum watching from Powers Hill and ordering Ruger to retake the works", r"powers.? hill", read="no hit in the held text")
    r.el('time', 'Jul 3 10:00-12:00', "Ruger: this state of things continued until about 10 a. m.; the orders to Colgrove followed", DOC, PART, ['ru_dis'], note='no hour in the passage')
    r.el('place', 'Powers Hill', "Powers Hill is in no held report", DOC, PART, ['ru_dis'], search=[s_p], note="the plan's place of Slocum")
    r.el('unit', 'Slocum, Ruger, Colgrove', "Ruger sent orders by a staff officer to Colonel Colgrove, commanding the Third Brigade", DOC, PART, ['ru_dis'], note='Slocum personally is not named in the passage')
    r.gap('action', 'Slocum, watching from Powers Hill, orders Ruger to retake the works;', 'Slocum, watching from Powers Hill, orders Ruger to retake the works', search=[s_p], tier=INF, note="the attribution rests on one web page and the row itself says the attribution is contested")
    r.el('action', 'Colgrove misreads it as a frontal assault.', "Ruger: whether it was a mistake of the staff officer, or a misunderstanding on the part of Colonel Colgrove, two regiments were advanced", DOC, PART, ['ru_mis'], note="Ruger attributes the misunderstanding to the staff officer or to Colgrove; not to a frontal assault read as a skirmish order alone")
    r.gap('plan note', 'Wikipedia only; attribution of the misread order is contested in the literature (not in notes).', 'The attribution of the misread order is contested in the literature', tier=INF, note="the plan's own note; the contest is not in the held reports")
    return r


ROWS = [T3_048, T3_049, T3_050, T3_051, T3_052, T3_053, T3_054, T3_055, T3_056, T3_057, T3_058, T3_059, T3_060]
