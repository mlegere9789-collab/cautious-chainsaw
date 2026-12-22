"""T3 series, batch 1 part b (T3-006 to T3-012): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'


def greene_cites(r):
    r.cite_re('g_7', 1, r"Before any further movements could be made, we were attacked on the whole of our front by a large force a few minutes before 7 p\. m\. The enemy made four distinct charges between 7 and 9\.30 p\. m\.", expect='R307')
    r.cite_re('g_help', 1, r"As soon as the attack commenced, i sent to General Wadsworth.{1,600}in all about 400 men\)", expect='R307')
    r.cite_re('g_rot', 1, r"These.{1,40}regiments rendered good service, .{0,4}eing sent into the trenches to re.{0,3}lieve our regiments as their ammunition was exhausted and their muskets required cleaning", expect='R307')
    r.cite_re('g_rot2', 1, r"The regiments in the intrenchments were relieved from thirty to ninety minutes by others .{1,4}ith fresh ammunition and clean arms", expect='R307')


def T3_006():
    r = R('T3-006', tags='W-CH; HN-KING')
    r.notclaimed('(carry-over)', "the plan's label that the event began earlier")
    greene_cites(r)
    r.cite_re('ge_help', 1, r"As soon as the attack commenced.{1,12}Generals Wadsworth and Howard were petitioned by General Greene for support, to which they promptly responded.{1,6}the Sixth Wisconsin, Colonel Dawes, Fourteenth Brook.{0,3}lyn, Colonel Fowler, and One hundred and forty-seventh New York Volunteers, Major Banta.{1,4}\(in all, 355 men\)", expect='R293')
    r.cite_re('sc_4', 1, r"The remaining four were directed toward a strip of woods on the right of the First Division.{1,260}Two regiments \(the One hundred and fifty-seventh New York and the Sixty-first Ohio\) were guided by one of these officers, while two others \(the Eighty-second Illinois and Forty-fifth New York\)", expect='R253')
    r.cite_re('ge_10', 1, r"The enemy, meeting with so determined a resistance, discontinued their attack at about .{1,3}p\. m\.", expect='R293')
    r.el('time', 'Jul 2 ~19:45 NIGHT/DUSK', "Greene: as soon as the attack commenced (a few minutes before 7 p. m.) I sent to General Wadsworth and General Howard for assistance; the hour of the arrival of the regiments is not stated", DOC, PART, ['g_7', 'g_help'], note="the request goes out about 19:00; the reports give no hour for the arrival, so 19:45 is neither confirmed nor contradicted")
    r.el('place', 'Culp’s Hill', 'Greene: the troops were sent into the trenches to relieve our regiments; the hill on the right of the First Corps', DOC, PART, ['g_rot'], note="Culp's Hill is not named in the passage")
    r.el('unit', 'Greene’s brigade;', "Greene: our own regiments engaged were the 60th, 78th, 102d, 137th and 149th New York", DOC, SUP, ['g_rot2'], note="the unit list of the brigade is in row T3-004")
    r.el('unit', 'Wadsworth’s 3 regiments', "Greene: from the First Corps the Sixth Wisconsin, the Fourteenth Brooklyn and the 147th New York (in all about 356 men); Geary: the same three, in all 355 men, from Wadsworth's division", DOC, CONF, ['g_help', 'ge_help'], scenario=['Greene/Geary'], note="356 men (Greene) against 355 men (Geary): a difference of one man, both carried")
    r.el('unit', 'and Howard’s 4 regiments', "Greene and Geary: three Eleventh Corps regiments (82nd Illinois, 45th New York, 61st Ohio, about 400 men); Schurz: four regiments were sent into the woods on the right of the First Division (157th New York, 61st Ohio, 82nd Illinois, 45th New York)", DOC, CONF, ['g_help', 'sc_4'], scenario=['Greene/Geary', 'Schurz'],
         note='three regiments (Greene, Geary) against four (Schurz, who adds the 157th New York); the record carries both counts, none chosen')
    r.el('count', '(about 750 total)', "Greene: about 356 men from the First Corps and about 400 from the Eleventh Corps (in all about 756 by addition; Geary 355 and about 400)", DOC, PART, ['g_help', 'ge_help'], note="the total is the sum of the two figures; with a fourth Eleventh Corps regiment (Schurz) it would be higher")
    r.el('unit', 'as reserve', "Greene: the regiments were sent into the trenches to relieve our regiments as their ammunition was exhausted and their muskets required cleaning", DOC, PART, ['g_rot'], note="the reports have them relieve regiments in the line, not stand in reserve")
    r.el('action', 'Greene asks for help;', 'Greene: as soon as the attack commenced I sent to General Wadsworth and to General Howard for assistance', DOC, SUP, ['g_help'])
    r.el('action', 'I Corps and XI Corps regiments reinforce him.', 'Greene: they promptly responded, by sending to my support regiments from the First Corps and from the Eleventh Corps', DOC, SUP, ['g_help'])
    r.el('action', 'Greene rotates regiments out to reload and rest.', 'Greene: the regiments in the intrenchments were relieved from thirty to ninety minutes by others with fresh ammunition and clean arms', DOC, SUP, ['g_rot2'])
    return r


def T3_007():
    r = R('T3-007', tags='W-CH')
    r.notclaimed('(carry-over)', "the plan's label that the event began earlier")
    r.cite_re('wi_7', 2, r"the brigade I.{0,3}mained until 7 p\. m\. of July 2, when, after changing position to the left of Jones. brigade, it .{1,4} ordered forward in line of battle toward the heights in front, about three-quarters of a mile", expect='R483')
    r.cite_re('wi_4h', 2, r"continued forward until it reached a line about 100 yards from the enemy.s works, when it again engaged him with an almost incessant fire for four hours", expect='R483')
    r.cite_re('go_2h', 1, r"quiet until about 7 p\. m\..{1,6}when the enemy.s infantry advanced in force.{1,260}terrible effect for about two hours", expect='R308')
    r.cite_re('ge_25', 1, r"Greene.s brigade now behaved with the most unflinching gallantry, sustaining their desperate position during an incessant attack of.{1,6}two and a half hours from vastly superior numbers", expect='R293')
    r.cite_re('ge_10', 1, r"The enemy, meeting with so determined a resistance, discontinued their attack at about .{1,3}p\. m\.", expect='R293')
    r.cite_re('g_7', 1, r"Before any further movements could be made, we were attacked on the whole of our front by a large force a few minutes before 7 p\. m\. The enemy made four distinct charges between 7 and 9\.30 p\. m\.", expect='R307')
    r.cite_re('jo_jw', 2, r"the whole line advanced to wa?thin short range, and kept up a heavy fire until late in the night\. Brigadier-General Jones and Colonel Higginbotham, Twenty-fifth Virginia, were wounded in this assault", expect='R481')
    r.cite_re('jo_adv', 2, r"I then advanced my infantry to the assault of the enemy.s strong position.{1,260}Jones. brigade in advance, followed by Nicholls. and Steuart.s", expect='R481')
    r.cite_re('re_fl', 1, r"The darkness was so great in this part of the woods that we could not see the enemy, and we fired at the flashes of their guns", expect='R309')
    s_u = r.look("which Confederate brigade met which New York regiment on Culp's Hill (Jones against the 60th, Nicholls against the 78th and 102nd)", r"(sixtieth|60th|seventy-eighth|78th|one hundred and second|102d|102nd|one hundred and forty-ninth|149th)\s+new\s+york",
                 files=[decomp_t3_lib.D.OR3], read="no hit in part 2 of the Official Records (the Confederate reports)")
    s_m = r.look("moonlight or moon haze in the reports of Jul 2", r"(moonlight|moon\s+(was|rose|shone|set|rising))", read="no hit in the held text")
    s_n = r.look_lib("the 78th and 102nd New York against Nicholls' brigade", r"(seventy-eighth|78th)\s+new\s+york.{0,300}(nicholls|louisiana)|(nicholls|louisiana).{0,300}(seventy-eighth|78th)\s+new\s+york",
                     read="no hit in the held library")
    r.el('time', 'Jul 2 ~20:30 NIGHT', "Williams (Nicholls' brigade): forward at 7 p. m., almost incessant fire for four hours; Greene: four charges between 7 and 9.30 p. m.; Geary: an attack of two and a half hours, discontinued at about 10 p. m.; Godard: from about 7 p. m., close fire for about two hours", DOC, CONF,
         ['wi_7', 'wi_4h', 'g_7', 'ge_25', 'ge_10', 'go_2h'], scenario=['Nicholls/Williams', 'Greene', 'Geary', 'Godard'], note="the reports give start and duration differently (four hours, two and a half hours, 7 to 9.30, about two hours); 20:30 is the plan's start of night fighting; none chosen")
    r.el('place', 'Culp’s Hill', "Johnson: the enemy's strong position, a rugged and rocky mountain, heavily timbered and difficult of ascent", DOC, PART, ['jo_adv'], note="Culp's Hill is not named in the passage")
    r.el('unit', 'Jones’s brigade vs 60th ... NY; Nicholls vs 78th and 102nd NY', "Johnson: Jones' brigade in advance, followed by Nicholls' and Steuart's; which New York regiment each met is in no report of the Confederate side", DOC, PART, ['jo_adv'], search=[s_u, s_n],
         note="the pairing of Jones with the 60th and Nicholls with the 78th and 102nd is not in any held report; the New York regiments held the line (Greene's brigade)")
    r.el('action', 'About 4 hours of night ... fighting.', "Williams: engaged with an almost incessant fire for four hours (from 7 p. m.); Geary: two and a half hours; Godard: about two hours of close fire", DOC, CONF, ['wi_4h', 'ge_25', 'go_2h'], scenario=['Nicholls/Williams', 'Greene', 'Geary', 'Godard'],
         note="four hours is Williams's; the other reports give shorter spans")
    r.el('action', 'Jones attacks the steepest slope, is repulsed and wounded;', "Johnson: Jones' brigade in advance; Brigadier-General Jones and Colonel Higginbotham were wounded in this assault", DOC, PART, ['jo_adv', 'jo_jw'], note="the steepest slope and the repulse are not stated; the wound of Jones is")
    r.gap('action', 'Nicholls fights with few Union losses.', 'Nicholls fights with few Union losses', search=[s_n], tier=INF, note="Williams reports attempts to carry the works that were attended with more loss than success; no Union loss figure of the engagement with Nicholls is given")
    r.el('plan note', 'Night fighting by muzzle ... flash and moon haze; moonrise 20:38 (below).', "Redin: the darkness was so great that we fired at the flashes of their guns; moon haze is in no report", DOC, PART, ['re_fl'], search=[s_m], note='the muzzle flashes are in a Union regimental report; moon haze is not; the moonrise is a computed value (row T3-008)')
    return r


def T3_008():
    r = R('T3-008', tags='ENV-ASTRO; MOONBLINK; STRAT-MET; TF-WX')
    r.notclaimed('NIGHT (carry-over)', "the plan's night marker and carry-over label")
    r.notclaimed('Computed by the research | session (astropy builtin ephemeris, LMT), full-moon time cross-checked | to Moonblink; rise/set not independently checked.', "the plan's statement of how its own values were computed; it makes no claim about 1863")
    r.cite_file('jac', 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt', ['At 9:00 p.m. there were cirrus clouds'], 'NPS-SLYDER-GUIDE', 'NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs\'s weather record, July 2', 'Slyder guide p. 25 (page marker "=== PAGE 25 ===")', 'the page marker of the text', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.el('time', 'Jul 2 20:38 moonrise', 'Moonrise at 20:37:34 local mean time on Jul 2 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'Whole field (moon ESE, az ~112 at 21:00, alt 3 deg)', 'At 21:00 the moon altitude is 3.07 degrees and the azimuth 112.5 degrees', PROC, 'computed', (), note=EPH)
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Moon rises 95% lit; alt 13 deg at 22:00, 29 deg at 24:00.', 'Illumination 94.99 percent at 20:38; altitude 13.05 degrees at 22:00 and 29.2 degrees at 24:00', PROC, 'computed', (), note=EPH)
    r.el('action', 'Jacobs saw cirrus at 21:00.', "A modern teaching guide quoting Jacobs's weather record: at 9:00 p. m. there were cirrus clouds", INF, SUP, ['d_jac'], note="the original record of Jacobs is not held; the guide quotes it; a secondary page")
    r.gap('action', 'Strategypage: night of Jul 2-3 moon fairly bright.', 'Strategypage says the moon of the night of Jul 2-3 was fairly bright', note='a web page that is a lead, not a source; no held text of 1863 describes the moonlight', tier=INF)
    r.el('plan note', 'Moonlight is about 0.1-0.2 lux inferred.', 'Moonlight of about 0.1 to 0.2 lux', PROC, 'procedural', (), note="the plan's inferred design value")
    return r


def T3_009():
    r = R('T3-009', tags='W-CH; HN-KING; DMNA-60; ABT-CULP')
    greene_cites(r)
    r.notclaimed('(carry-over)', "the plan's label that the event began earlier")
    r.cite_re('st_23', 2, r"The Twenty-third Virginia ac.{0,3}cordingly, under Lieutenant-Colonel \[S\. T\.\] Walton, imme.{0,3}diately charged the work, and scattered the enemy which was behind it", expect='R482')
    r.cite_re('st_occ', 2, r"The Thirty-seventh and Tenth Virginia and First Maryland Battalion then came to the assistance of the Twenty-third Virginia, and fully occupied the works", expect='R482')
    r.cite_re('st_rest', 2, r"The whole command rested from about l.{0,2}p\. m\. till about daylight", expect='R482')
    r.cite_re('st_nc', 2, r"The Third North Carolina still maintained its former exposed position.{1,200}The First North Carolina, which had been kept in reserve, was at this crisis led by Lieutenant McKim to its support", expect='R482')
    r.cite_re('co_23', 1, r"They shortly returned with 23 prisoners, and reported that the enemy held our works on the left in large force\. It was also ascertained from the pris.{0,3}oners that .{1,4}John M\..{1,3} Jones. and .{1,4}George H\..{1,3} Steuart.s brigades occu.{0,3}pied our works", expect='R286')
    r.cite_re('mo_23', 1, r"A company \(F\) of skirmishers was sent out, and they took 23 prisoners, one of them a ca.{0,3}ptain", expect='R288')
    r.cite_re('ir_137', 1, r"We remained in this position fighting the enemy until about 7\.30 o.clock, when the enemy advanced on our right flank\..{1,500}They fell back to the line of works constructed by the Third Brigade", expect='R312')
    r.cite_re('ir_back', 1, r"I ordered the regiment back to the line of works of th.{1,4} Third Brigade, and formed line on the prolongation of the works", expect='R312')
    r.cite_re('ha_71', 1, r"The Seventy-first Pennsylvania, Col\. R\. Penn Smith, and the One hundred and sixth Pennsylvania, Lieut\. Col\. W\. L\. Curry, were dispatched, but they also reported to Major-General Howard", expect='R076')
    r.cite_re('we_71', 1, r"The Seventy-first Pennsylvania Volunteers was detached to report at the same place a little after dark\. It returned at about 1.{0,2} o.clock without orders", expect='R104')
    r.cite_re('fo_6w', 1, r"At this time the Sixth Wisconsin Eegiment gallantly advanced to our assistance", expect='R040')
    s_h = r.look("the 14th Brooklyn driving the Virginians back from the works at Culp's Hill", r"(fourteenth|14th)\s+(brooklyn|new york state militia|new york militia).{0,300}(culp|greene|intrenchments|breastworks)", read="no hit in the held text apart from Fowler's own report, which is the Jul 1 report of the regiment's whole service and does not describe a night counter-attack on Culp's Hill")
    r.el('time', 'Jul 2 ~21:00 NIGHT', "Steuart: the whole command rested from about 11 p. m. (the OCR reads l.. p. m.) till about daylight in the captured works; Colgrove: it was quite dark when the skirmishers found the works on the right unoccupied; the hour 21:00 is stated in no report", DOC, PART, ['st_rest', 'co_23'], note="Steuart's rest from about 23:00 is the only hour; the capture is not timed in the reports read")
    r.el('place', 'Lower Culp’s Hill, empty Union breastworks', "Steuart: the Twenty-third Virginia charged the work and scattered the enemy behind it; the works left by the First Division; Colgrove: our works", DOC, PART, ['st_23', 'co_23'], note="'Culp's Hill' is not named; the works were those left unoccupied by Williams' division and Kane's brigade (Greene)")
    r.el('unit', 'Steuart’s brigade (1st Md Bn, 1st and 3rd NC, 10th, 23rd, 37th Va;', "Steuart: the Twenty-third, Thirty-seventh and Tenth Virginia, the First Maryland Battalion, the Third North Carolina and the First North Carolina (led by Lieutenant McKim)", DOC, SUP, ['st_23', 'st_occ', 'st_nc'])
    r.el('unit', '23rd and 10th Va outflank 137th NY);', "Steuart: the Twenty-third Virginia filed to the right and opened fire on the enemy in flank and almost in rear; Ireland: the enemy advanced on our right flank at about 7.30", DOC, PART, ['st_23', 'ir_137'], note="the Tenth Virginia's part in the flank attack on the 137th is not stated by Steuart or Ireland")
    r.el('unit', '71st PA (sent by Hancock);', "Hancock: the 71st Pennsylvania and the 106th Pennsylvania were dispatched (to Slocum's front) but reported to Major-General Howard; Webb: the 71st was detached to report near the cemetery a little after dark and returned about 12 o'clock without orders", DOC, CONF, ['ha_71', 'we_71'], scenario=['Hancock', 'Webb'],
         note="sent by Hancock is stated; no report puts the 71st Pennsylvania on Culp's Hill in the night attack: it went to General Howard near the cemetery")
    r.el('unit', '137th NY;', "Ireland: the 137th New York fell back to the line of the Third Brigade works", DOC, SUP, ['ir_back'])
    r.el('unit', '14th Brooklyn; 6th Wisconsin', "Fowler (14th Brooklyn): the Sixth Wisconsin gallantly advanced to our assistance; Greene: the 14th Brooklyn and the 6th Wisconsin were sent to his support", DOC, PART, ['fo_6w', 'g_help'], note="Fowler's report is of the fighting on the first day; the passage shows the Sixth Wisconsin there on Jul 1")
    r.el('action', 'Steuart occupies the abandoned works;', "Steuart: the Thirty-seventh and Tenth Virginia and First Maryland Battalion fully occupied the works; Colgrove: Jones' and Steuart's brigades occupied our works", DOC, SUP, ['st_occ', 'co_23'])
    r.el('action', '137th NY falls back to the traverse and loses almost one third;', "Ireland: the regiment fell back to the line of works of the Third Brigade and was fired on from three sides, where we lost severely; the figures of loss (killed 38, wounded 86) are in his report, no strength figure is given", DOC, PART, ['ir_137', 'ir_back'], note="'almost one third' is not computed in the report")
    r.el('action', 'the Virginians take the works on the 137th’s right and the 6th Wisconsin runs into their fire;', "Ireland: the enemy advanced on our right flank at about 7.30; Steuart: the Twenty-third Virginia charged the work and the other regiments fully occupied the works", DOC, PART, ['ir_137', 'st_23', 'st_occ'], note="the 6th Wisconsin running into their fire is in no report read for this row")
    r.gap('action', 'the 14th Brooklyn drives them back;', 'The 14th Brooklyn drives them back', search=[s_h], tier=INF, note="Ireland says the 14th New York (Colonel Fowler) relieved his line; no report has the 14th Brooklyn drive the Virginians back")
    r.el('action', 'a 2nd Mass company takes 23 prisoners in unoccupied works south of the swale.', "Morse: a company (F) of skirmishers took 23 prisoners, one of them a captain; Colgrove: the skirmishers returned with 23 prisoners", DOC, PART, ['mo_23', 'co_23'], note="'south of the swale' is not in the passages")
    r.el('plan note', 'Occupation lasts until Union advance on the morning of Jul 3; upper Culp’s Hill stays Union.', "Steuart: the whole command rested from about 11 p. m. till about daylight in the captured works; the enemy then opened a terrific fire", DOC, PART, ['st_rest'], note="the occupation to the morning is stated by Steuart; the Union advance of Jul 3 and that upper Culp's Hill stays Union are in other rows")
    return r


def T3_010():
    r = R('T3-010', tags='W-CH')
    r.notclaimed('(carry- over)', "the plan's label that the event began earlier")
    r.cite_re('st_fr', 2, r"More, however, might have been done had not the impression at this time prevail.{1,4}that we were firing upon our friends, and the fire been discontinued at intervals", expect='R482')
    r.cite_re('st_nc', 2, r"The Third North Carolina still maintained its former exposed position.{1,200}The First North Carolina, which had been kept in reserve, was at this crisis led by Lieutenant McKim to its support", expect='R482')
    s_f = r.look_lib("the 1st North Carolina firing on the 1st Maryland Battalion", r"(first|1st)\s+north\s+carolina.{0,300}(first|1st)\s+maryland|(first|1st)\s+maryland.{0,300}(fired\s+(up)?on|firing\s+(up)?on).{0,100}(first|1st)\s+north",
                     read="no hit in the held library")
    r.el('time', 'Jul 2 night NIGHT', "Steuart: after the capture of the works, the impression prevailed that we were firing upon our friends (the night of Jul 2)", DOC, PART, ['st_fr'], note='no hour; the night of Jul 2 follows from the context of the report')
    r.el('place', 'Culp’s Hill', "Steuart's line at the captured breastwork and a stone wall on its left", DOC, PART, ['st_fr'], note="Culp's Hill is not named in the passage")
    r.el('unit', '1st NC and 1st Md ... Battalion (CS)', "Steuart: the First North Carolina, kept in reserve, was led by Lieutenant McKim to the support of the Third North Carolina; the First Maryland Battalion was in the captured works", DOC, PART, ['st_nc'], note='both units are named in the report; not as the firing and the fired-upon party')
    r.el('action', 'Friendly fire in the ... confusion: the 1st NC fires on the 1st Md ... Battalion.', "Steuart: the impression prevailed that we were firing upon our friends and the fire was discontinued at intervals; no unit is named as having fired on another", DOC, PART, ['st_fr'], search=[s_f],
         note="the episode of mistaken-identity fire is documented without units; the pairing of the First North Carolina and the First Maryland Battalion is not")
    return r


def T3_011():
    r = R('T3-011', tags='HN-KING; W-D2')
    r.notclaimed('(carry-over)', "the plan's label that the event began earlier")
    r.cite_re('g_7', 1, r"Before any further movements could be made, we were attacked on the whole of our front by a large force a few minutes before 7 p\. m\. The enemy made four distinct charges between 7 and 9\.30 p\. m\.", expect='R307')
    r.cite_re('ge_10', 1, r"The enemy, meeting with so determined a resistance, discontinued their attack at about .{1,3}p\. m\.", expect='R293')
    r.cite_re('st_rest', 2, r"The whole command rested from about l.{0,2}p\. m\. till about daylight", expect='R482')
    r.cite_re('jo_late', 2, r"the whole line advanced to wa?thin short range, and kept up a heavy fire until late in the night", expect='R481')
    s_w = r.look_lib("an hour at which the fighting of Jul 2 ended over the whole field", r"(firing|fighting|musketry).{0,80}(ceased|ended|died away).{0,80}(10|10\.30|ten)\s*(o.clock|p\.\s*m\.)",
                     read="read: hits in the held library are regimental accounts of single regiments or of other days (a Third Corps account of the Peach Orchard; a Fifth Corps account ending at dark); none states an end hour for the whole field on Jul 2")
    r.el('time', 'Jul 2 ~22:00-22:30 NIGHT', "Greene: four charges between 7 and 9.30 p. m.; Geary: the enemy discontinued their attack at about 10 p. m.; Steuart: the whole command rested from about 11 p. m.; Johnson: a heavy fire kept up until late in the night", DOC, CONF, ['g_7', 'ge_10', 'st_rest', 'jo_late'], scenario=['Greene', 'Geary', 'Steuart'],
         note='21:30, about 22:00 and about 23:00 are all in reports of 1863; the row prints 22:00 to 22:30; carried, none chosen')
    r.el('place', 'Culp’s Hill', "Greene and Geary: the intrenchments of the Twelfth Corps; Steuart: the captured works", DOC, PART, ['ge_10', 'st_rest'], note="Culp's Hill is not named in these passages")
    r.el('unit', 'Johnson’s division', "Johnson: my other brigades crossed Rock Creek and attacked; a heavy fire was kept up until late in the night", DOC, SUP, ['jo_late'])
    r.el('action', 'Johnson’s attacks end by about 22:00;', "Geary: the enemy discontinued their attack at about 10 p. m.; Greene: the last of four charges before 9.30 p. m.; Steuart: rest from about 11 p. m.", DOC, CONF, ['ge_10', 'g_7', 'st_rest'], scenario=['Greene', 'Geary', 'Steuart'], note='about 22:00 is Geary\'s hour; the other two reports differ')
    r.gap('action', 'Jul 2 fighting overall continues to about 22:30.', 'The fighting of Jul 2 overall continues to about 22:30', search=[s_w], tier=INF, note="the whole-field hour rests on a secondary page (W-D2); the reports read give no end hour for the whole field")
    r.el('plan note', '22:00 (HN-KING) vs 22:30 (W-D2 for the whole field).', 'The end of the fighting of Jul 2: 22:00 for the Culp\'s Hill attacks (a web page), 22:30 for the whole field (a secondary page); the reports give about 21:30, about 22:00 and about 23:00 for the Culp\'s Hill front', DOC, CONF, ['g_7', 'ge_10', 'st_rest'], scenario=['Greene', 'Geary', 'Steuart'],
         note='carried as selectable values')
    return r


def T3_012():
    r = R('T3-012', tags='ST-GREGG')
    r.notclaimed('(carry-over)', "the plan's label that the event began earlier")
    r.cite_re('jig_6', 1, r"at 6 o.clock I ordered 50 dismounted men to clear the hill and find out what was beyond, but they were driven back by a much superior force, and followed until the enemy were checked and driven back by Col\. J\. B\. M.{0,3}intosh.s command", expect='R355')
    r.cite_re('gr_j3', 1, r"On the morning of July 3, I was again ordered to take a position on the right of our line, and make a demonstration against the enemy", expect='R344')
    s_n = r.look("a night attack on Gregg's position and a withdrawal to the Baltimore Pike on Jul 2", r"Gregg.{0,300}(withdr(ew|aw)|fell back).{0,100}Baltimore\s+(pike|turnpike)", read="no hit in the held text")
    s_w = r.look_lib("Gregg's cavalry withdrawing to the Baltimore Pike at night on Jul 2", r"Gregg.{0,200}night.{0,200}Baltimore\s+(pike|turnpike)", read="read: hits in the held library are other days or other commands (a Twelfth Corps passage about its own supply road; Wade Hampton's cavalry in the retreat); none says Gregg's division withdrew to the Baltimore Pike after a night attack on Jul 2")
    r.gap('time', 'Jul 2 ~22:00 NIGHT', 'About 22:00 on Jul 2', search=[s_n], tier=INF, note="J. I. Gregg: at 6 o'clock a detachment was driven back and the enemy then checked by McIntosh; no hour near 22:00")
    r.el('place', 'Baltimore Pike, 1 mi east of Rock Creek', "D. Gregg: on the morning of Jul 3 the brigades were again posted on the right of the line, nearer the Baltimore and Gettysburg turnpike", DOC, PART, ['gr_j3'], search=[s_w], note="the place of the night of Jul 2 is not stated; the report speaks of the next morning")
    r.el('unit', 'D. Gregg’s 2nd Cav Div', "D. Gregg: the First and Third Brigades of the Second Division", DOC, PART, ['jig_6'], note='the division is named in the report; its presence on the Baltimore Pike that night is not stated')
    r.gap('action', 'Gregg’s troopers withdraw to the Baltimore Pike after a final night attack on their position.', "Gregg's troopers withdraw to the Baltimore Pike after a final night attack on their position", search=[s_n, s_w], tier=INF, note="Gregg's report describes the skirmish of Jul 2 and no night attack or withdrawal")
    return r


ROWS = [T3_006, T3_007, T3_008, T3_009, T3_010, T3_011, T3_012]
