"""T2 series, batch 2 part c (T2-054 to T2-063)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_W = "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)"
EPH = 'computed with the project ephemeris (tools/bt/ephemeris.py), not independently checked against a table'


def T2_054():
    r = R('T2-054', tags='ASTRO; STRAT')
    s_w = r.look('overcast, drizzle or clearing on the morning and afternoon of Jul 2 in the Official Records', r"(overcast|drizzl|clearing|cleared off|clouds?).{0,200}(morning of the 2d|forenoon of the 2d|july 2)|(morning of the 2d|july 2).{0,200}(overcast|drizzl|clearing|cleared off)")
    r.el('time', 'Jul 2 04:35 [DAWN]', 'Sunrise 04:35 local mean time on Jul 2 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'All of the field', 'The whole field', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Sun (altitude 0)', 'The sun at altitude 0 (upper limb on the horizon, with refraction)', PROC, 'computed', (), note=EPH)
    r.el('action', 'Sunrise (LMT).', 'Sunrise at 04:35 local mean time', PROC, 'computed', (), note=EPH)
    r.el('action', 'Day is overcast, so no direct sun until the clearing in the afternoon.', 'The day is overcast; the sun is not seen until the clearing in the afternoon (Jacobs 08:00 overcast; Boston Globe; drizzle in Strategypage)', INF, CONF, (), scenario=[], search=[s_w], note='secondary readings that differ (overcast until clearing against drizzle); no held 1863 text states the sky of the morning')
    r.gap('plan note', 'Cloud cover per Jacobs 08:00 overcast; clearing is reported by Boston Globe/Emerging CW, drizzle by Strategypage (conflict).', 'Cloud cover per Jacobs at 08:00 (overcast); clearing reported by the Boston Globe and a modern blog; drizzle by a secondary page', tier=INF, search=[s_w], note="the plan's own flag of a conflict among secondary readings; no scenario ids are carried by the record")
    return r


def T2_055():
    r = R('T2-055', tags='EPP; SS1')
    r.el('time', 'Jul 2 ~05:00', 'Geary: at 5 a. m. on the 2d, having been relieved by the Third Army Corps, the division was moved; Birney: at 7 a. m., under orders from Sickles, he relieved Geary\'s division', DOC, CONF, ['g_5am', 'b_7am'], scenario=['A', 'B'], note='about 05:00 (Geary) and 07:00 (Birney) are carried as two scenarios')
    r.el('place', 'Culp’s Hill', "Geary: relieved by the Third Corps at 5 a. m.; the division was placed on the right of the center of the main line, east of the turnpike (the passage does not name Culp's Hill)", DOC, PART, ['g_5am'])
    r.el('unit', 'Geary’s division (XII ... Corps)', "Geary reports for his division of the Twelfth Corps", DOC, SUP, ['g_5am'])
    r.el('action', 'EPP says Geary leaves ... Little Round Top and moves to reinforce Culp’s Hill.', "Geary: at 5 a. m. the division, relieved by the Third Corps, was moved (the reports place Geary near Sugar Loaf Mountain, not on Little Round Top)", DOC, CONF, ['g_5am', 'b_7am'], scenario=['A', 'B'], note="Little Round Top is named by EPP only; the reports have the division relieved by the Third Corps at 5 or 7 o'clock")
    r.el('plan note', 'Conflict: SS1 puts Geary ... on Cemetery Ridge at 17:30 July 1; another source has Geary on Culp’s Hill at dawn. Only EPP says Geary was on Little Round Top.', "Geary advanced by 5 p. m. of Jul 1 to the extreme left of the line, near Round Top; at 5 a. m. on Jul 2 he was relieved by the Third Corps (the passages name no Little Round Top)", DOC, CONF, ['g_5am'], note='the Little Round Top location is not in a held report; the plan carries the conflict of the sources')
    return r


def T2_056():
    r = R('T2-056', tags='EPP; FREE')
    r.cite_re('syk_8', 1, r"reaching the field of Gettysburg, via Liberty, Union Mills.{0,30}Hanover.{0,20}about 8 a\. m\. on the latter date", expect='R187')
    r.cite_re('sl_8am', 1, r"The Fifth Corps arrived at 5 a\. m\. on July 2, and, by direction of the commanding general, .{0,6}was placed in line on the right of the .{0,3}elfth Corps\. At about 8 a\. m\. this corps \(the Fifth\) and the first division of the Twelfth Corps were moved to the left", expect='R271')
    r.el('time', 'Jul 2 ~05:00', 'Slocum: the Fifth Corps arrived at 5 a. m. on July 2 and at about 8 a. m. was moved to the left; Sykes: reaching the field of Gettysburg about 8 a. m. on the latter date', DOC, CONF, ['sl_8am', 'syk_8'], scenario=['A', 'B'], note="two reports differ on the arrival: 5 a. m. (Slocum) and about 8 a. m. (Sykes, p. 592, the page Freeman cites); Slocum's own 8 a. m. is a move to the left; both scenarios are kept, no default")
    r.el('place', 'Field', 'The Fifth Corps was placed in line on the right of the Twelfth Corps', DOC, SUP, ['sl_8am'])
    r.el('unit', 'V Corps (Sykes)', 'Slocum reports the Fifth Corps (Sykes is the plan\'s name for its commander)', DOC, PART, ['sl_8am'], note='the passage names the corps, not Sykes')
    r.el('action', 'EPP says it arrives about 05:00.', 'The Fifth Corps arrived at 5 a. m. on July 2', base=1)
    r.el('plan note', 'Freeman cites OR 27/1 p.592 for about 08:00. Default in B.2.5 is 08:00 for the head of column near Power’s Hill; 05:00 alternative selectable.', 'Sykes (p. 592): about 8 a. m. on the 2d; Slocum: at about 8 a. m. the Fifth Corps and the first division of the Twelfth Corps were moved to the left; Power\'s Hill is named in neither passage', DOC, CONF, ['syk_8', 'sl_8am'], scenario=['A', 'B'], note='no default is adopted here; the plan\'s B.2.5 default is not an owner decision')
    return r


def T2_057():
    r = R('T2-057', tags='EPP')
    r.notclaimed('(single weak source)', NC_W)
    r.el('time', 'Jul 2 ~05:00', "Kershaw: the command did not leave camp until about sunrise", DOC, PART, ['k_sun'], note='about sunrise (04:35 local mean time on Jul 2, computed) against about 05:00 (EPP)')
    r.el('place', 'Field', "Kershaw's command was in its camp, 2 miles from Gettysburg", DOC, PART, ['k_sun'])
    r.el('unit', 'McLaws’s division', "Kershaw reports for his brigade, of McLaws's division", DOC, PART, ['k_sun'])
    r.gap('action', 'Follows Hood.', 'McLaws follows Hood', tier=INF, note="not stated in Kershaw's passage; the order of march of the two divisions is not worded so")
    return r


def T2_059():
    r = R('T2-059', tags='W-CH; HMDB13997; HN-KH')
    r.cite_re('gr_cover', 1, r"As soon as we were in position, we began to intrench ourselves and throw up breastworks of the covering height, of logs, cord-wood, stones, and earth", expect='R307')
    s_c = r.look('Greene as a former civil engineer directing the felling of trees', r"greene.{0,300}civil engineer|civil engineer.{0,300}greene", read="no hit: two hits for 'civil engineer' in the whole held text elsewhere (a captain of the Eighteenth Corps, a list of civilians), none Greene")
    r.el('time', 'Jul 2 dawn', 'Greene: on the 2d we took position at about 6 a. m. (the OCR reads "g a. m.")', DOC, CONF, ['gr_6am'], scenario=['A', 'B'], note="about 06:00 (HMDB marker, HistoryNet and the brigade report) or the night of Jul 1-2 (DMNA): two scenarios; sunrise was 04:35")
    r.el('place', 'Culp’s Hill', "Greene: on the crest of a steep and rocky hill, on the right of the First Corps, Rock Creek 200 to 400 yards in front", DOC, PART, ['gr_6am', 'gr_cover'], note="the report does not name Culp's Hill in the passages read")
    r.el('unit', 'Greene’s brigade (Geary’s division); XII Corps', "Greene reports the Third Brigade, Second Division, Twelfth Corps", DOC, SUP, ['gr_6am'])
    r.gap('action', 'Greene, a former civil engineer,', 'Greene was a former civil engineer', search=[s_c], tier=INF, note="not stated in his report; a biographical fact of a secondary source")
    r.el('action', 'directs felling trees and building breastworks;', "Greene: as soon as we were in position, we began to intrench ourselves and throw up breastworks of logs, cord-wood, stones and earth", DOC, PART, ['gr_intr', 'gr_cover'], note="the building of breastworks is stated; the direction by Greene himself and the felling of trees are not worded so")
    r.el('action', 'the corps fortifies by mid-morning.', "Geary: breastworks were immediately thrown up along the entire line; Greene: by (OCR '13') o'clock we had a good cover for the men", DOC, PART, ['g_up', 'gr_cover'], note="the OCR prints '13 o'clock' for Greene's hour, which cannot be read as printed; the hour is not used here")
    r.el('plan note', 'Start time: HMDB marker and HistoryNet say about 06:00; DMNA says the night of July 1-2.', 'Greene took position at about 6 a. m. (OCR g); DMNA: the night of Jul 1-2 (not held)', DOC, CONF, ['gr_6am'], scenario=['A', 'B'])
    return r


def T2_061():
    r = R('T2-061', tags='HMDB13997; HN-KH; HN-WF; GD219; DMNA60')
    r.cite_re('gr_cover', 1, r"As soon as we were in position, we began to intrench ourselves and throw up breastworks of the covering height, of logs, cord-wood, stones, and earth", expect='R307')
    r.cite_re('gr_6am', 1, r"on the 2d, we took position at about . a\. m\. on the right of the First Corps, on the crest of the steep and rocky hill", expect='R307')
    r.cite_re('gr_right', 1, r"the second brigade was on our right, thrown forward at a right angle to conform to the crest of the hill", expect='R307')
    r.cite_re('gr_137', 1, r"the one hundred and thirtyseventh regiment, on my right, was moved into the position occupied by Kane.s \(second\) brigade", expect='R307')
    r.cite_re('gr_perp', 1, r"which were thrown back perpendicularly to Kane.s li.{1,3}e, occupied by Colonel Ireland", expect='R307')
    s_t = r.look('a traverse protecting the right of the brigade, head logs, brush or boughs', r"(head.?logs?|boughs|traverse).{0,300}(greene|kane|culp|twelfth corps)|(greene|kane|culp|twelfth corps).{0,300}(head.?logs?|boughs|traverse)")
    s_h = r.look('the height of the works about 5 feet and the works hard to distinguish at 50 yards', r"(breastwork|intrenchment|works?).{0,200}(5|five) feet|(5|five) feet.{0,200}(breastwork|intrenchment|works?)", read="7 hits for '5 feet' in the whole held text, all read: a ditch 5 feet wide, a stone wall, a river rising, the length of a bridge and similar; none is the height of the works of Greene's brigade")
    s_s = r.look("Slocum and Geary thinking the hill strong enough without works", r"(strong enough|sufficiently strong).{0,200}(without|works|intrench)", read=None)
    r.el('time', 'Jul 2 ~06:00', 'Greene: on the 2d we took position at about 6 a. m. (OCR "g a. m."); Kane: I assumed command at 6 a. m.', DOC, SUP, ['gr_6am', 'k_6am'], note="the OCR letter g is read as 6, as in the record of row T2-059; the printed volume was not checked")
    r.el('place', 'Culp’s Hill', "Greene: the crest of the steep and rocky hill, thrown back nearly at right angles with the line of the First Corps, Rock Creek 200 to 400 yards in front", DOC, PART, ['gr_6am'], note="'Culp's Hill' is the row's name")
    r.el('unit', 'Greene’s 3rd Brigade (60th, 78th, 102nd, 137th, 149th NY);', "Greene reports the Third Brigade, Second Division, Twelfth Corps; the One hundred and thirty-seventh is named in his report (moved into Kane's position)", DOC, PART, ['gr_137'], note='the other four regiments are not named in the passages read')
    r.el('unit', 'Kane’s 2nd Brigade on Greene’s right;', "Greene: the second brigade was on our right, thrown forward at a right angle to conform to the crest of the hill", DOC, SUP, ['gr_right'])
    r.el('unit', 'Wadsworth’s I Corps men on his left', "Greene: we took position on the right of the First Corps, thrown back nearly at right angles with the line of the First Corps", DOC, PART, ['gr_6am'], note="Wadsworth is not named in the passage; the First Corps is")
    r.el('action', 'XII Corps takes position about 06:00.', 'Greene: on the 2d we took position at about 6 a. m. on the right of the First Corps', base=1, support=PART, note="the passage is the brigade's, not the corps'")
    r.el('action', 'Method: felled trees cut to blocks and stacked as a close log fence, stones and boulders,', 'Greene: breastworks of the covering height, of logs, cord-wood, stones and earth', DOC, PART, ['gr_cover'], note="logs, cord-wood, stones and earth are stated; felled trees cut to blocks and stacked as a close log fence are not")
    r.gap('action', 'head logs, cordwood, brush and boughs placed in front for concealment, rifle pits;', 'Head logs, cord-wood, brush and boughs in front for concealment; rifle pits', search=[s_t], tier=INF, note="cord-wood is stated by Greene (the row above); head logs, brush, boughs and rifle pits are in no held report")
    r.el('action', 'a traverse at right angles protects the brigade’s right where the line drops into the swale.', "Greene: the intrenchments were thrown back perpendicularly to Kane's line (about 8 p. m., on the right flank)", DOC, PART, ['gr_perp'], search=[s_t], note="a return of the works at right angles to Kane's line is stated; the word traverse and the swale are not")
    r.gap('action', 'Works hard to distinguish at 50 yards. Height about 5 ft.', 'The works are hard to distinguish at 50 yards; the height is about 5 ft', search=[s_h], tier=INF)
    r.gap('action', 'Slocum and Geary thought the hill strong enough without works; Greene ordered the work anyway.', 'Slocum and Geary thought the hill strong enough without works; Greene ordered the work anyway', search=[s_s], tier=INF)
    r.el('plan note', 'Duration: 3 hours to noon (Gettysburg Daily), about 4 hours (HistoryNet), ‘three or four hours’ (Capt. Collins, 149th NY), largely complete about 10:00 (DMNA).', "Greene: by (OCR '13') o'clock we had a good cover for the men; the reports give no number of hours", DOC, PART, ['gr_cover'], note="the OCR hour cannot be read as printed ('13 o'clock'); 3 to 4 hours and about 10:00 are secondary values")
    r.gap('plan note', 'Only height figure is 5 ft; thickness, head-log size and tool lists are gaps.', 'Thickness, head-log size and tool lists of the works', tier=INF, search=[s_h], note="the plan's own statement of the gaps")
    r.gap('plan note', 'Layout: 60th NY upper crest, 102nd and 149th the saddle, 137th the lower crest, 78th reserve.', '60th NY upper crest, 102nd and 149th the saddle, 137th the lower crest, 78th reserve', tier=INF, note="Greene names the 137th as moved into Kane's position on his right; no held report gives the rest of the layout")
    return r


def T2_062():
    r = R('T2-062', tags='EPP; W-D2; PHIF; SS1')
    s_p = r.look("Pickett's division beginning its march at 06:00 on Jul 2", r"pickett.{0,300}(marched|moved|started|set out).{0,200}(sunrise|daylight|early|morning of the 2d)|(sunrise|daylight|2 a\. m|3 a\. m|6 a\. m).{0,200}pickett.{0,100}(march|move)",
                 read="1 hit, read: Lee's report of Jul 3 (Longstreet ordered forward the column of attack of Pickett's and Heth's divisions, Pickett on the right); no march of Pickett's division begun at 06:00 on Jul 2")
    r.gap('time', 'Jul 2 ~06:00', 'Pickett begins marching to Gettysburg at 06:00 on Jul 2', tier=INF, search=[s_p], note='EPP; the held reports give the junction with Longstreet on the morning of Jul 3 and about 9 a. m.')
    r.el('place', 'Field', "Peyton: the brigade reached the field about 9 a. m.", DOC, PART, ['p_9am'])
    r.el('unit', 'Pickett’s division', "Lee: Pickett's division joined Longstreet the following morning; Peyton reports for Garnett's brigade of it", DOC, SUP, ['l_pick', 'p_9am'])
    r.el('action', 'EPP says it begins marching to Gettysburg at 06:00.', 'Lee: Pickett\'s division joined Longstreet the following morning; Peyton: the brigade reached the field about 9 a. m.', DOC, CONF, ['l_pick', 'p_9am'], scenario=['A', 'B', 'C'], search=[s_p], note='the day of arrival is the conflict (night of Jul 2, or the morning of Jul 3, or about 9 a. m.); a march begun at 06:00 on Jul 2 is in no held report')
    r.el('plan note', 'Conflict: SS1 says Pickett arrives July 3; W-D2 says on the field the night of July 2; Phifer also says night of July 2. See B.2.4 ledger.', 'Lee: joined Longstreet the following morning; Peyton: reached the field about 9 a. m.', DOC, CONF, ['l_pick', 'p_9am'], scenario=['A', 'B', 'C'], note='the owner decides the default (B.2.4 ledger); none is chosen here')
    return r


def T2_063():
    r = R('T2-063', tags='EPP; FREE')
    r.cite_re('han_div', 1, r"The Third Division, Brigadier-General Hays commanding, was placed on the right; the Second Division, Brigadier-General Gibbon commanding, was placed in the center, and the First Division, Brigadier-General Caldwell commanding, was on the left", expect='R076')
    r.cite_re('tou_4', 1, r"were then ordered to advance with the brigade into the woods on the left", expect='R084')
    r.el('time', 'Jul 2 ~06:00-07:00', 'Hancock: the Second Corps arrived about 7 a. m. of the 2d; Webb: brigade put in position at 6.30 a. m.', DOC, CONF, ['h_7', 'w_630'], scenario=['A', 'B'], note='about 06:00 (EPP) or 06:30-07:00 (the reports)')
    r.el('place', 'Cemetery Ridge, left', 'Hancock: the First Division (Caldwell) was on the left of the corps line, the Second (Gibbon) in the center, the Third (Hays) on the right; Webb: Granite Ridge', DOC, PART, ['han_div', 'w_630'], note="the row says the corps arrives on the left; Hancock's report puts Caldwell, not Gibbon, on the left")
    r.el('unit', 'II Corps (Gibbon’s division per EPP)', "Hancock reports the Second Corps; Webb reports a brigade of Gibbon's division", DOC, PART, ['h_7', 'w_630'], note="Gibbon's division is EPP's reading; Hancock puts Gibbon in the center")
    r.el('action', 'Arrives.', 'The Second Corps arrived on the field about 7 a. m. of the 2d (Hancock); the brigade was put in position at 6.30 a. m. (Webb)', base=1)
    r.el('plan note', '06:00 (EPP) vs 07:00 (OR 27/1 p.369 via Freeman).', 'Hancock: about 7 a. m. of the 2d; Webb: 6.30 a. m.', DOC, CONF, ['h_7', 'w_630'], scenario=['A', 'B'])
    r.el('plan note', 'Caldwell’s division is later sent to the left (about 17:30-18:00);', 'Touhy (First Division): lay in line of battle until about 4 p. m., then ordered to advance with the brigade into the woods on the left', DOC, CONF, ['tou_4'], note="about 4 p. m. in a regimental report against about 17:30-18:00 (the seed); the plan's hour is not in a held report")
    r.el('plan note', 'Hays on the right.', 'Hancock: the Third Division, General Hays commanding, was placed on the right', DOC, SUP, ['han_div'])
    return r


ROWS = [T2_054, T2_055, T2_056, T2_057, T2_059, T2_061, T2_062, T2_063]
