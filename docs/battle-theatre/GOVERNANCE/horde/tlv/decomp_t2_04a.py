"""T2 series, batch 4 part a (T2-099 to T2-107)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_G = "the plan's note that no source tag was given"


def T2_099():
    r = R('T2-099', tags='ECW-BLISS; SS-BLISS; HMDB16570')
    r.cite_re('el_fore', 1, r"in the forenoon the regiment was ordered to take and hold two buildings, a large barn and house, outside of our lines of skirmishers, a little to the right of our position", expect='R124')
    r.cite_re('ha_ant', 1, r"anticipating the movement of the enemy, I caused the house and barn in our front, which interrupted the fire of our artillery, to be burned", expect='R115')
    s_b = r.look('the Bliss farm by name in the Official Records', r"bliss.{0,15}(farm|house|barn)|(farm|house|barn).{0,15}bliss", read=None)
    r.notclaimed('Forum ‘late morning’ is unreliable.', "the plan's judgement of a forum source (a forum is not a source); not a claim of this row")
    r.gap('time', 'Jul 2 midday to afternoon', 'The farm is held alternately by both sides at midday and in the afternoon of Jul 2', search=[s_b], tier=INF, note='the held reports describe the buildings on the forenoon of Jul 3; the Jul 2 holding is in no held report')
    r.el('place', 'Bliss farm (between the lines on the Emmitsburg Road)', "Ellis: two buildings, a large barn and house, outside of our lines of skirmishers, a little to the right of our position; Hays: the house and barn in our front", DOC, PART, ['el_fore', 'ha_ant'], search=[s_b], note="the name Bliss and the Emmitsburg Road are not in the passages")
    r.el('unit', 'Union and Confederate skirmishers', "Ellis: the enemy's sharpshooters commanded the ground to the buildings; our skirmishers held the line outside which the buildings stood", DOC, PART, ['el_fore'])
    r.gap('action', 'Farm held alternately by both sides;', 'The farm is held alternately by both sides', search=[s_b], tier=INF)
    r.gap('action', 'the house and bank barn (about 75 x 33 ft)', 'The house and bank barn, the barn about 75 by 33 ft', tier=INF, note="Ellis calls it a large barn; the dimensions are a modern page's")
    r.el('action', 'still stand until the morning of July 3, when the 14th Connecticut burns them under division orders.', "Ellis: in the forenoon the regiment took and held a large barn and house; having received orders to destroy these buildings, they were fired in several places; Hays: I caused the house and barn in our front to be burned", DOC, PART, ['el_fore', 'el_fire', 'ha_ant', 'ha_burn'], note="the burning on the forenoon of Jul 3 is stated; Hays places it between about 11 a. m. and 2 p. m.; 'under division orders' is not worded so")
    r.el('plan note', 'CORRECTION carried: Bliss buildings burned deliberately on the morning of July 3 (the 14th Connecticut), not on July 2.', "Ellis (forenoon, before the afternoon cannonade); Hays: after the lull from about 11 a. m. and before the cannonade at 2 p. m.", DOC, SUP, ['el_fore', 'el_fire', 'ha_ant'], note='both reports place the burning on Jul 3')
    return r


def T2_100():
    r = R('T2-100', tags='OOB-C')
    r.notclaimed('Source that would settle it: Imboden’s Battles and Leaders narrative; Tidball and Robertson reports.', "the plan's list of where to look; not a claim of this row")
    s_i = r.look("Imboden's whereabouts on Jul 2 in the Official Records", r"imboden.{0,300}(2d|july 2)|(2d|july 2).{0,200}imboden",
                 read="9 hits, all read: index entries; the order of battle (Imboden's command); a dispatch of Jul 20 and letters of Jul 26 and 30 about Imboden in the valley; none states where Imboden was on Jul 2")
    r.el('time', 'Jul 2 midday', "Robertson: arrived near the battle-ground of Gettysburg at 6.30 a. m. on the 2d; held his batteries in reserve until nearly dark", DOC, PART, ['ro_630', 'ro_dark'])
    r.el('place', 'Imboden’s command; Union horse artillery', "Robertson's batteries were held in reserve near the battle-ground", DOC, PART, ['ro_dark'])
    r.gap('unit', 'Imboden’s brigade (18th Va Cav, 62nd Va, McNeill’s Rangers, Staunton Battery);', "Imboden's brigade of the 18th Virginia Cavalry, 62nd Virginia, McNeill's Rangers and the Staunton Battery", search=[s_i], tier=INF, note="the order of battle lists the command; the presence of the whole brigade on Jul 2 is not stated")
    r.el('unit', 'horse artillery batteries of Robertson and Tidball', "Robertson's first brigade and Tidball's second brigade of horse artillery are in the order of battle; Robertson reports for his batteries", DOC, PART, ['ro_630'])
    r.el('action', 'Imboden’s whereabouts on July 2 and the July 2 positions of most Union horse artillery batteries: not found.', "Robertson's batteries arrived at 6.30 a. m. and were held in reserve near the battle-ground until nearly dark; no held report gives Imboden on Jul 2 or the other horse batteries' positions", DOC, PART, ['ro_630', 'ro_dark'], search=[s_i])
    r.gap('plan note', 'Imboden is not engaged in the main battle.', 'Imboden is not engaged in the main battle', search=[s_i], tier=INF, note='Lee names Imboden for the Jul 4 trains only')
    return r


def T2_102():
    r = R('T2-102', tags='HESS')
    r.el('time', 'Jul 2 after 13:00', 'Humphreys: shortly after midday, ordered to form in line; about 4 p. m. he moved forward; the log house east of the road is described with the 73rd New York in the same passage', DOC, CONF, ['hu_log'], scenario=['A', 'B'], note='after 13:00 (HESS) or after the about-16:00 advance (passage order): two scenarios')
    r.el('place', 'Klingle farm', "Humphreys: on the east side of the Emmitsburg road, opposite the middle of my line, a log house surrounded by an orchard", DOC, PART, ['hu_log'], note='the name Klingle is not in the passage')
    r.el('unit', '73rd New York (Excelsior Brigade, Brewster); Carr’s brigade', "The Seventy-third New York (Fourth Excelsior) occupied the log house (Humphreys); Carr's brigade is not in the passage", DOC, PART, ['hu_log'])
    r.el('action', 'Advance toward Klingle’s.', 'The log house was occupied with the Seventy-third New York (Fourth Excelsior)', base=1, support=PART)
    return r


def T2_103():
    r = R('T2-103', tags='SS-SHERFY; SS-KLINGLE; SS-ROGERS')
    s_f = r.look('the Sherfy, Klingle and Rogers families on Jul 2', r"(sherfy|klingle|rogers).{0,200}(family|wife|cellar|left|fled)", read=None)
    r.el('time', 'Jul 2 midday', 'The hour of the families\' leaving and of the fences and orchard', INF, X, (), search=[s_f], note='no held 1863 text; Stone Sentinels pages only')
    r.gap('place', 'Peach Orchard and farms along the Emmitsburg Road', 'The Peach Orchard and farms along the Emmitsburg Road', search=[s_f], tier=INF)
    r.gap('unit', 'Sherfy, Klingle, Rogers families', 'The Sherfy, Klingle and Rogers families', search=[s_f], tier=INF)
    r.gap('action', 'Sherfy family leaves morning or midday July 2 (returns July 6); Klingle ... family leaves July 2; Peter Rogers stays and shelters wounded in his cellar.', 'The Sherfy family leaves morning or midday Jul 2 and returns Jul 6; the Klingle family leaves Jul 2; Peter Rogers stays and shelters wounded in his cellar', search=[s_f], tier=INF, note='a failed lookup for a non-lead source is recorded; the Stone Sentinels pages are leads')
    r.gap('plan note', 'Peach Orchard fences and orchard are intact at this hour (no source says ... otherwise); damage schedule in B.8.', 'The Peach Orchard fences and orchard are intact at this hour', tier=INF, note="the plan says no source says otherwise; the damage schedule is in the plan's B.8")
    return r


def T2_104():
    r = R('T2-104', tags='HN-SPG')
    s_s = r.look("the Artillery Reserve camp on the Spangler farm with the wheat crushed", r"spangler", read="13 hits, read in row T2-003: none concerns the Artillery Reserve's camp or a crushed wheat crop")
    r.gap('time', 'Jul 2 ~13:00 onward', 'The Reserve camps on the farm from about 13:00', search=[s_s], tier=INF, note="hour not stated (the plan); Tyler's passage puts the remaining reserve batteries with the ammunition train at about 10.30 a. m. (row T2-083)")
    r.gap('place', 'Spangler farm', 'The Spangler farm', search=[s_s], tier=INF, note='the farm is not named in the Official Records for the Reserve')
    r.el('unit', 'Artillery Reserve (106 guns, about 2,300 men)', 'The return of the Artillery Reserve gives only 110 guns (abstract footnote)', DOC, CONF, ['ab_110'], scenario=['A', 'B', 'C'], note='106, 110 and 150 guns are carried as scenarios; about 2,300 men is in no held text')
    r.gap('action', 'Camps on the farm; the wheat crop is crushed.', 'The Reserve camps on the farm and crushes the wheat crop', search=[s_s], tier=INF)
    r.gap('plan note', 'Hour not stated.', 'The hour is not stated', tier=INF, note="the plan's own statement")
    return r


def T2_105():
    r = R('T2-105', tags='HESS')
    r.cite('hall_st', 3, ['Round Top Mountain signal station, July 2, 1863', "heavy column of enemy's infantry, about 10,000 strong, is moving from opposite our extreme left toward our right"], 'OR27-3-D1013', 'Captain Hall, signal officer, Round Top Mountain signal station, to General Butterfield', '488')
    r.el('time', 'Jul 2 ~13:30', 'Round Top Mountain signal station, July 2, 1863, 1.30 p. m. (the heading of the message)', DOC, SUP, ['hall_st'])
    r.el('place', 'Little Round Top signal station', 'Round Top Mountain signal station (Captain Hall, signal officer)', DOC, SUP, ['hall_st'], note='the heading says Round Top Mountain; Little Round Top is the plan\'s identification')
    r.el('unit', 'Signal station', 'The signal officer at the Round Top Mountain station reports to General Butterfield', DOC, SUP, ['hall_st'])
    r.el('action', 'Reports a heavy column (about 10,000) moving toward the Union right;', 'A heavy column of enemy\'s infantry, about 10,000 strong, is moving from opposite our extreme left toward our right', DOC, SUP, ['hall_st', 'j_1330'])
    r.gap('action', 'in fact the Confederate countermarch.', 'The column is in fact the Confederate countermarch', tier=INF, note="the plan's interpretation (the seed's own marker); no held report states it")
    return r


def T2_106():
    r = R('T2-106', tags='PADRE; SS2; CWT')
    s_a = r.look("Alexander saying nearly three hours were lost", r"(alexander).{0,300}(three hours|nearly three)|(three|3) hours.{0,200}(counter.?march|lost)",
                 read="2 hits, both read: two Eleventh Corps reports of fire 'for three hours' on Jul 1 (a division's and a regiment's); neither is Alexander's or the countermarch")
    s_c = r.look('McLaws insisting on keeping his place; the two divisions snarling', r"mclaws.{0,300}(insist|keep.{0,10}place|snarl|confus)|(hood).{0,200}(mclaws).{0,200}(confus|delay|halt)",
                 read="2 hits, both read: Lee's report of the order of crossing the Potomac in July (Pickett, the reserve artillery, Hood, McLaws); a brigade report that McLaws' division came up on its left on the afternoon of Jul 2. Neither says McLaws insisted on his place or that the divisions snarled")
    r.el('time', 'Jul 2 ~13:30-15:00', 'Kershaw: about 3 p. m. the head of my column came into the open field', base=1, support=PART, note='the passage gives the end of the march; the start at 13:30 is not stated')
    r.gap('place', 'Near Black Horse Tavern, Fairfield Road, Willoughby Run', 'The column is near the Black Horse Tavern, on the Fairfield Road and Willoughby Run', tier=INF, note='Kershaw names the open field where the head of the column came; the names are the plan\'s')
    r.gap('unit', 'McLaws (Kershaw leading), Hood, Johnson (Lee’s engineer guide)', 'McLaws with Kershaw leading, Hood, and Johnston as Lee\'s engineer guide', search=[s_c], tier=INF)
    r.gap('action', 'Column halts on high ground visible to the signal station and doubles back; McLaws insists on keeping his place so the two divisions snarl;', 'The column halts on high ground visible to the signal station and doubles back; McLaws insists on keeping his place so the two divisions snarl', search=[s_c], tier=INF, note='PADRE and CWT are secondary; the signal station at Round Top reports a column (row T2-105)')
    r.gap('action', 'route then goes by a farm lane, the Fairfield Road, behind Seminary Ridge to Pitzer’s schoolhouse and the Millerstown Road.', 'The route goes by a farm lane, the Fairfield Road, behind Seminary Ridge to Pitzer\'s schoolhouse and the Millerstown Road', tier=INF)
    r.gap('action', 'E. P. Alexander says nearly three hours were lost.', 'Alexander says nearly three hours were lost', search=[s_a], tier=INF)
    return r


def T2_107():
    r = R('T2-107', tags='HESS')
    r.el('time', 'Jul 2 ~14:00', "Clark: at this time the enemy's infantry was discovered passing, at about 2 p. m.", base=1)
    r.el('place', 'Emmitsburg Road', "Clark's battery: the enemy's infantry passing (the road is not named in the quoted words)", DOC, PART, ['cl_2pm'])
    r.el('unit', 'Clark’s Battery B, 1st New Jersey Light Artillery', 'Clark reports for his battery', DOC, SUP, ['cl_2pm'])
    r.el('action', 'Fires on Hood’s column crossing;', "Clark: the enemy's infantry was discovered passing (the column is not named Hood's)", DOC, PART, ['cl_2pm'], note='the passage says enemy infantry; Hood is the plan\'s identification')
    r.el('plan note', 'Clark’s time may be off by an hour.', "Clark's hour is about 2 p. m.; whether it is an hour early or late is not stated in the report", INF, X, (), note="the plan's own caution")
    return r


ROWS = [T2_099, T2_100, T2_102, T2_103, T2_104, T2_105, T2_106, T2_107]
