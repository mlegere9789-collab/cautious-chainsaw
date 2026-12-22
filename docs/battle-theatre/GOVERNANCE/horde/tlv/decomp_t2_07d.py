"""T2 series, batch 7 part d (T2-238 to T2-248): includes the repair of the old locator-only citations of T2-241 to T2-244 (re-cut at raw offsets)."""
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'
NC_G = "the plan's note that no source tag was given"


def T2_238():
    r = R('T2-238', tags='SWB3')
    r.cite_re('jo_sw', 2, r"Early next morning, the Stonewall Brigade was ordered to the support of the others, and the assault was renewed with great determ.{1,4}ation", expect='R481')
    s_e = r.look("Lieutenant Edgar with 75 men of the Stonewall Brigade as pickets on the night of Jul 3", r"(stonewall brigade).{0,300}(picket|75 men)|edgar.{0,200}(stonewall|picket|virginia)",
                 read="3 hits, all read: a Confederate cavalry report of a skirmish with Colonel Edgar M. Cullen's command (June); the order of battle of June listing Edgar's battalion in western Virginia; the index entry for Edgar's infantry (24th Virginia Battalion). None is a Lieutenant Edgar of the Stonewall Brigade or a detail of 75 men")
    r.el('time', 'Jul 3 night (a few hours after midnight) [NIGHT]', 'Johnson: early next morning the Stonewall Brigade was ordered to the support of the others and the assault was renewed (Jul 3)', DOC, PART, ['jo_sw'], note='the hours after midnight of the night of Jul 3 are not in the passage; Johnson\'s early morning is Jul 3')
    r.el('place', 'Culp’s Hill front', "Johnson: the Stonewall Brigade was ordered to the support of the others on the Culp's Hill front", DOC, PART, ['jo_sw'])
    r.gap('unit', 'Lt. Edgar with 75 men of the Stonewall Brigade', 'Lieutenant Edgar with 75 men of the Stonewall Brigade', search=[s_e], tier=INF, note='no Lieutenant Edgar and no 75-man detail in the Official Records read')
    r.gap('action', 'Go forward as pickets. The brigade rejoined after dark.', 'They go forward as pickets; the brigade rejoined after dark', search=[s_e], tier=INF, note="the Official Records show the brigade sent to Johnson's support early on Jul 3 (a different event from the row's)")
    return r


def T2_239():
    r = R('T2-239', tags='')
    r.notclaimed('none (open gap)', NC_G)
    r.notclaimed('Source that would settle it: Pickett, Kemper, Garnett and Armistead OR reports; Walter Harrison and John Dooley accounts.', "the plan's list of where to look; not a claim of this row")
    s_c = r.look("Confederate camp life, fires and burying parties on the night of Jul 3", r"(camp.?fires?|burying part|burial part).{0,200}(night of the 3d|night of july 3)|(night of the 3d).{0,200}(camp.?fires?|burying|burial)",
                 read="1 hit, read: a Union regiment's report that it remained in line in its breastworks during the night of the 3d and all day and night of the 4th, and on the 4th furnished a burial party; not the Confederate camps behind Seminary Ridge")
    r.gap('time', 'Jul 3 night [NIGHT]', 'The night of Jul 3', search=[s_c], tier=INF)
    r.gap('place', 'Confederate camps behind Seminary Ridge', 'The Confederate camps behind Seminary Ridge', search=[s_c], tier=INF)
    r.gap('unit', 'Longstreet’s divisions, Pickett (if present), Hill’s corps', "Longstreet's divisions, Pickett (if present) and Hill's corps", search=[s_c], tier=INF, note="Pickett's presence is a conflict carried in rows T2-062 and T2-211")
    r.gap('action', 'Camp life, fires and burying parties: not found. Pickett’s presence is disputed (see Jul 2 06:00 and B.2.4).', 'Camp life, fires and burying parties on the night of Jul 3', search=[s_c], tier=INF, note="the plan's own statement: not found")
    return r


def T2_240():
    r = R('T2-240', tags='ENV-NIGHT')
    N = "the plan's own statement: an environment design hypothesis, unsourced (camp fires and sentry posts of the Union line are not found)"
    r.el('time', 'Jul 3 night [NIGHT]', 'The night of Jul 3', PROC, 'procedural', (), note=N)
    r.el('place', 'Union lines', 'The Union lines', PROC, 'procedural', (), note=N)
    r.el('unit', 'Camps and picket posts of II, I, XI, XII Corps', 'The camps and picket posts of the II, I, XI and XII Corps', PROC, 'procedural', (), note=N)
    r.el('action', 'Camp fires and sentry posts of the Union line: not found; the design hypothesis is rear fires and no fires on contact lines.', 'Camp fires and sentry posts of the Union line are not found; rear fires and no fires on contact lines are the design hypothesis', PROC, 'procedural', (), note=N)
    r.el('plan note', 'Environment note design hypothesis, unsourced.', 'The environment note design hypothesis, unsourced', PROC, 'procedural', (), note=N)
    return r


def T2_241():
    r = R('T2-241', tags='NPS-H1; NPS-ANGLE')
    r.cite_re('hall', 1, r"During the night the line was strengthened as much as possible with rails, stones, and earth thrown up with sticks and boards, no tools being obtainable", expect='R109')
    r.cite_re('curt', 1, r"Though but one spade could be obtained, the rails were nearly covered with earth by daylight", expect='R112')
    r.cite_re('tyl', 1, r"all the reserve batteries \(twelve in number\), which had been ordered to the different corps on the day previous, in position.{1,4}The infantry had constructed a slight breastwork of such materials", expect='R315')
    r.cite_re('hunt_d', 1, r"by daylight next morning this duty had been performed so far as possible, and, when it was found impossible to reorganize in time, the batteries were withdrawn, replaced by others from the artillery reserve", expect='R028')
    r.el('time', 'Jul 3 before dawn [NIGHT]', 'Hall: during the night the line was strengthened as much as possible; Curtis: the rails were nearly covered with earth by daylight; Hunt: by daylight next morning the batteries were withdrawn and replaced by others from the artillery reserve', DOC, SUP, ['hall', 'curt', 'hunt_d'])
    r.el('place', 'Cemetery Ridge, Hancock’s II Corps front', "Hall (Third Brigade, Second Division, Second Corps) on the line of the Second Corps; Tyler: the infantry had constructed a slight breastwork along the entire crest of the hill", DOC, PART, ['hall', 'tyl'], note="the Angle is not named in the passages")
    r.el('unit', 'II Corps; Hunt with reserve batteries', 'Hall reports for a brigade of the Second Corps; Tyler: all the reserve batteries (twelve in number) ordered to the different corps on the day previous were in position; Hunt: batteries replaced by others from the artillery reserve', DOC, SUP, ['hall', 'tyl', 'hunt_d'])
    r.el('action', 'II Corps strengthens the stone wall; Hunt brings up reserve batteries.', "Hall: the line was strengthened with rails, stones and earth thrown up with sticks and boards; Hunt: worn batteries were replaced from the artillery reserve by daylight", DOC, PART, ['hall', 'hunt_d'], note="a stone wall is not named in these passages")
    r.el('plan note', 'The stone wall at the Angle was a pre-existing farm wall, 2-3 ft high, not a Union construction. Any added rail or earth reinforcement is unverified; do not animate rail piles as documented.', 'Hall: the line was strengthened with rails, stones and earth; Curtis: one spade, the rails nearly covered with earth by daylight (the Hall sector); that the Angle wall was a pre-existing farm wall 2 to 3 ft high is in no held report; whether this was at the Angle is not stated', DOC, CONF, ['hall', 'curt'], scenario=['PDF row note', 'OR Hall/Curtis'], note="the row's 'unverified' is contradicted by two reports for the Hall sector (rails, stones and earth); the Angle itself is not named: the rule against building animation on pre-existing features is not overturned")
    return r


def T2_242():
    r = R('T2-242', tags='SWB3; W-CH; HUNT; HN-HRL')
    r.cite_re('ge330', 1, r"at 3\.30 a\. m\. \(early dawn\) a simultaneous attack was made by artillery and the infantry of the Second .{1,6} Third Brigades", expect='R293')
    r.cite_re('ka330', 1, r"The attack in force upon us commenced at 3\.30 a\. m\., July 3\. The Confederate Major-General Johnson.s division led, followed by Rodes", expect='R302')
    r.cite_re('ca345', 1, r"Remained in the latter position until 3\.45 a\. m\. \[July 3\], when the enemy were opened upon by a battery placed for the purpose of shelling them", expect='R294')
    r.cite_re('gr4', 1, r"At 4 a\. m\. our artillery, which had been posted to attack the enemy in the intrenchments of Kane.s brigade and Williams. division, opened", expect='R307')
    r.cite_re('hu430', 1, r"At 4\.30 a\. m\. these batteries opened, and fired without intermission for fifteen minutes into the wood, at a range of from 600 to 800 yards", expect='R028')
    r.cite_re('hu530', 1, r"Soon after daylight, Rigby.s battery \(A, Maryland, six 3-inch\) was also .{1,3}laced on the hill, and at 5\.30 a\. m\. all the", expect='R028')
    r.cite_re('ew_late', 2, r"when too late to recall him, I received notice", expect='R467')
    r.el('time', 'Jul 3 ~03:30 to 04:30 [NIGHT]', 'Geary: at 3.30 a. m. a simultaneous attack by artillery and infantry; Kane: the attack in force commenced at 3.30 a. m.; Candy: until 3.45 a. m. when the enemy were opened upon by a battery; Greene: at 4 a. m. our artillery opened; Hunt: at 4.30 a. m. the batteries opened, and at 5.30 all the batteries', DOC, CONF, ['ge330', 'ka330', 'ca345', 'gr4', 'hu430', 'hu530'], scenario=['A', 'B', 'C', 'D', 'E'], note='03:30, 03:45, 04:00, 04:30 and 05:30 are all in the Official Records: carried as scenarios, no default (the plan\'s default 05:30 is pending the owner)')
    r.el('place', 'Culp’s Hill', "Hunt: the batteries posted opposite the center of the line of the Twelfth Corps to command the ravine; Geary, Kane, Candy and Greene report for the Culp's Hill front", DOC, SUP, ['hu430', 'ge330'])
    r.el('unit', 'Union artillery (five batteries, 24 guns per a soldier’s letter)', "Hunt: Muhlenberg's (F, Fourth United States, six 12-pounders) and Kinzie's (K, Fifth United States, four 12-pounders) batteries at 4.30; Rigby's (A, Maryland, six 3-inch) added after daylight; the 24 guns and five batteries of a soldier's letter are secondary", DOC, CONF, ['hu430', 'hu530'], scenario=[], note="ten guns at 4.30 and sixteen with Rigby (Hunt) against 24 guns in five batteries (a letter)")
    r.el('action', 'Opens on Steuart’s brigade in the works for 30 minutes to several hours (accounts differ);', "Geary: the artillery fire continued for ten minutes; Hunt: fifteen minutes without intermission, then at 5.30 all the batteries, firing until 10; Greene: the attack was general and continued until 10.30 a. m.", DOC, CONF, ['ge330', 'hu430', 'hu530', 'gr4'], scenario=['A', 'B', 'C', 'D', 'E'], note='ten minutes, fifteen minutes and hours are all in the reports; Steuart is not named in these passages')
    r.el('action', 'Johnson’s attack follows (Ewell: too late to recall).', "Ewell: when too late to recall him, I received notice (that Longstreet would not attack until 10 o'clock)", DOC, PART, ['ew_late'], note="Ewell's sentence says the notice concerned Longstreet's 10 o'clock attack, not an order from Lee")
    r.el('plan note', 'Hunt’s report: 04:30 for Muhlenberg and Kinzie for about 15 minutes, all batteries 05:30. Belongs to B.2.3.', 'Hunt: at 4.30 a. m. these batteries opened and fired without intermission for fifteen minutes; at 5.30 a. m. all the batteries opened', DOC, SUP, ['hu430', 'hu530'])
    return r


def T2_243():
    r = R('T2-243', tags='SWB3; NPS12')
    r.cite_re('ro_dan', 2, r"as the re.?enforce.{0,6}ments had to be in position before daylight, I was compelled to.{1,4} send to General Johnson the troops of my second line, i\. e\., the brigades of Daniel and O.Neal \(excepting the Fifth Alabama\)", expect='R506')
    r.cite_re('jo_rep', 2, r"having reported to me, two other assaults were made ; both failed", expect='R481')
    r.cite_re('le_two', 2, r"Johnson with two brigades from Rodes. and one from Early.s division\. General Longstreet.s dispositions were not completed as early as was ex.{1,4}ected, but before notice could be sent to General Ewell.{1,6}General Johnson had already become engaged, and it was too late to re.{0,3}call him", expect='R426')
    r.el('time', 'Jul 3 ~04:00 [NIGHT]', 'Rodes: the reinforcements had to be in position before daylight; Lee: Ewell, during the night, reinforced Johnson', DOC, PART, ['ro_dan', 'le_two'], note="'before daylight' is stated; the hour 04:00 is not")
    r.el('place', 'Behind Johnson’s line', 'Rodes: the brigades of Daniel and O\'Neal were sent to Johnson and remained under his orders; Johnson: they reported to me', DOC, PART, ['ro_dan', 'jo_rep'])
    r.el('unit', 'Daniel’s and O’Neal’s brigades', "Rodes: the brigades of Daniel and O'Neal (excepting the Fifth Alabama) were sent to Johnson; Johnson: Daniel's and Rodes' brigades (Colonel O'Neal commanding) reported to me", DOC, SUP, ['ro_dan', 'jo_rep'])
    r.el('action', 'Arrive and form behind Nicholls and Jones.', 'Johnson: Daniel\'s and O\'Neal\'s brigades having reported to me, two other assaults were made; both failed (the position behind Nicholls and Jones is not in the passage)', DOC, PART, ['jo_rep'])
    r.el('action', 'Four Confederate brigades that did not fight July 2 reinforce Johnson (NPS).', "Lee: Ewell, during the night, reinforced Johnson with two brigades from Rodes' and one from Early's division (three); Rodes names two (Daniel and O'Neal)", DOC, CONF, ['le_two', 'ro_dan'], scenario=['NPS', 'OR'], note='four (NPS) against three (Lee: two from Rodes, one from Early); no default')
    return r


def T2_244():
    r = R('T2-244', tags='CWN-SPG')
    r.cite_re('ge9', 1, r"at 9 p\. m\. I ordered Kane.s brigade to return to its original position and Candy.s to follow it", expect='R293')
    r.cite_re('rug', 1, r"the breastworks on the left of swale, being the whole original position of the First and of part of the Third Brigade, were found to be occupied by the enemy in force", expect='R273')
    r.cite_re('colg', 1, r"They shortly returned with 23 prisoners, and reported that the enemy held our works on the left in large force\. It was also ascertained from the pris.{0,3}oners that .{1,4}John M\..{1,3} Jones. and .{1,4}George H\..{1,3} Steuart.s brigades occu.{0,3}pied our works", expect='R286')
    r.el('time', 'Jul 3 ~04:00 [NIGHT]', "Geary: at 9 p. m. (Jul 2) I ordered Kane's brigade to return and Candy's to follow; Ruger and Colgrove found the works occupied by the enemy in the dark of the night of Jul 2", DOC, CONF, ['ge9', 'rug', 'colg'], scenario=['CWN', 'OR'], note='about 04:00 on Jul 3 (a secondary page) against about 21:00 to 22:00 on Jul 2 (the reports): two scenarios, no default')
    r.el('place', 'Spangler’s Spring', "The breastworks of the First Division on the left of the swale (Ruger); the spring is not named in the passages", DOC, PART, ['rug'])
    r.el('unit', 'XII Corps elements', "Ruger's First Division, Colgrove's brigade, Kane's and Candy's brigades of the Second Division", DOC, SUP, ['rug', 'colg', 'ge9'])
    r.el('action', 'Return and find the Confederates holding their works.', "Ruger: the breastworks on the left of the swale were found occupied by the enemy in force; Colgrove: the prisoners said Jones's and Steuart's brigades occupied our works; Geary: Kane's brigade ordered back at 9 p. m.", DOC, SUP, ['rug', 'colg', 'ge9'])
    r.el('plan note', 'See 23:00 row.', 'The return is carried in row T2-230: about 21:00 (Geary), about 22:00 (Ruger, Colgrove), about 23:00, to about 01:00 and about 04:00 (secondary)', DOC, CONF, ['ge9', 'rug'], scenario=['CWN', 'OR'])
    return r


def T2_245():
    r = R('T2-245', tags='ESHR')
    r.el('time', 'Jul 3 early morning [NIGHT]', 'About midnight I received orders from Colonel Alexander to take position on the field before daylight', base=1)
    r.el('place', 'Peach Orchard area', 'Miller about 100 yards to the left of the peach orchard', base=2)
    r.el('unit', 'Eshleman’s Washington Artillery (Miller, Norcom, Richardson); Dearing’s battalion; 5 guns of Cabell’s', "Eshleman's battalion (Miller; Norcom with Battles; Richardson); Major Dearing with his battalion on my left; five guns of Colonel Cabell's battalion between Norcom and Richardson", DOC, SUP, ['e_batt', 'e_other', 'e_dearing'])
    r.el('action', 'Batteries placed before daylight.', "Eshleman's battalion was placed before daylight; Dearing afterward took position on my left and five guns of Cabell's were placed between Norcom and Richardson", DOC, PART, ['e_order', 'e_batt', 'e_dearing'], note="the hour of Dearing's battalion and Cabell's five guns is 'afterward': not stated as before daylight")
    r.el('plan note', 'Belongs to B.2.3; boundary row.', "The row belongs to the plan's section B.2.3; the report gives the placement before daylight", DOC, SUP, ['e_order'])
    return r


def T2_246():
    r = R('T2-246', tags='ASTRO')
    r.el('time', 'Jul 3 04:03 [DAWN]', 'Civil dawn 04:03 local mean time on Jul 3 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'All of the field', 'The whole field', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Sun', 'The sun', PROC, 'computed', (), note=EPH)
    r.el('action', 'Civil twilight begins; sunrise 04:36. Jul 3 5 a.m. sun altitude 3.2 deg, azimuth 62.', 'Civil twilight begins at 04:03; sunrise at 04:36; at 05:00 the sun altitude is 3.2 degrees and the azimuth 62 degrees', PROC, 'computed', (), note=EPH + '; a recomputation is not a non-lead source')
    r.el('plan note', 'Computed.', 'The values are computed', PROC, 'computed', (), note=EPH)
    return r


def T2_248():
    r = R('T2-248', tags='AR')
    s = SEED['T2-248']['text_raw']
    i = s.index('Open-gap index for this section')
    r.notclaimed(s[i:], "text of the neighbouring sections (the open-gap index, the night-activity summary, the list of leads and the list of source keys) that the PDF's text extraction ran into this row; it is not a statement about the South Carolina sharpshooters")
    r.cite_re('ma_a', 2, r"Richardson.s company \(A\) was thrown out early in the day as sharpshooters, and were not .{1,4} the .{1,5} engagement, but did good service as sharpshooters", expect='R433')
    s_r = r.look("a South Carolina sharpshooter battalion firing over 200 rounds a man by the morning of Jul 3; Berdan's men 95 rounds in 15 minutes", r"(200|two hundred) rounds.{0,100}(each|per man|a man)|(95|ninety-five) rounds",
                 read="1 hit, read: testimony at the Winchester inquiry (June) that the garrison was ordered to keep two hundred rounds per gun for artillery and 140 rounds per man of small-arms ammunition; not a South Carolina sharpshooter battalion and not Berdan's men")
    r.gap('time', 'Jul 3 by morning', 'Over 200 rounds each by the morning of Jul 3', search=[s_r], tier=INF)
    r.gap('place', 'Culp’s Hill / Seminary Ridge', "Culp's Hill and Seminary Ridge", search=[s_r], tier=INF, note="which South Carolina battalion and where: not specified in the plan's notes")
    r.el('unit', 'South Carolina sharpshooter battalion', "Maffett (3rd South Carolina Battalion): Captain Richardson's company (A) was thrown out early in the day as sharpshooters, and did good service as sharpshooters; other companies were afterward sent as sharpshooters", DOC, PART, ['ma_a'], search=[s_r], note='the use of companies as sharpshooters is stated for Jul 2; the rounds per man and the battalion as the one of the row are not')
    r.gap('action', 'Fired over 200 rounds each by morning of July 3 (American Rifleman); Berdan’s men fired about 95 each in about 15 minutes at Pitzer’s Woods on July 2.', "A South Carolina sharpshooter battalion fired over 200 rounds each by the morning of Jul 3 (American Rifleman); Berdan's men fired about 95 each in about 15 minutes at Pitzer's Woods on Jul 2", search=[s_r], tier=INF, note="American Rifleman is the only source for the rounds; the Official Records give no such figure and do not identify the battalion")
    r.gap('plan note', 'Which SC battalion and where: not specified in the notes.', 'Which South Carolina battalion and where', tier=INF, note="the plan's own statement")
    return r


ROWS = [T2_238, T2_239, T2_240, T2_241, T2_242, T2_243, T2_244, T2_245, T2_246, T2_248]
