"""T2 series, batch 6 part b (T2-188 to T2-199)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'


def T2_188():
    r = R('T2-188', tags='ASTRO')
    r.el('time', 'Jul 2 sunset glare', 'The sun is low in the west-northwest about 18:30 local mean time on Jul 2 (sunset is later)', PROC, 'computed', (), note=EPH)
    r.el('place', 'Wheatfield and Cemetery Ridge', 'The sun over the Wheatfield and Cemetery Ridge (a geometric value of the site)', PROC, 'computed', (), note=EPH)
    r.el('unit', '(environment)', 'The sun (environment)', PROC, 'computed', (), note="the plan's category label")
    r.el('action', 'Sun altitude 9.8 degrees at 18:30, azimuth 292 (WNW):', 'Sun altitude 9.8 degrees, azimuth 292 degrees (west-northwest) at 18:30 local mean time on Jul 2', PROC, 'computed', (), note=EPH)
    r.el('action', 'low sun in Union faces, long shadows pointing east-northeast.', 'The low sun is in the faces of the Union troops looking west; the shadows point opposite the sun: 292 minus 180 is 112 degrees, east-southeast, not east-northeast', INF, 'contradicted', (), note="the computation contradicts the row's east-northeast")
    r.el('plan note', 'Computed.', 'The values are computed', PROC, 'computed', (), note=EPH)
    return r


def T2_189():
    r = R('T2-189', tags='NPS10; NPS-ANGLE; SS-COPSE')
    s_c = r.look('the Copse under ten feet high; a stone wall marking the Angle in 1863', r"copse|(angle).{0,100}(stone wall)|(stone wall).{0,100}(angle)",
                 read="8 hits, all read: a brigade forming in a copse of woods behind the Irish brigade (Jul 2, Wheatfield); a division bivouac at a copse near Jones' Cross-Roads (Jul 12); the stone walls beside the Ashby Gap road (June); Lieutenant Milton's report of a position near which two stone walls met at an obtuse angle, held at all hazards (the 9th Massachusetts section on the Trostle ground, Jul 2); Avery's change of front behind a stone wall (Jul 2, East Cemetery Hill); Early's brigade at a stone wall (Jul 2); a regiment's route through a copse of undergrowth (Jul 14); a cavalry action at a pine copse (June). None is the Copse or the Angle of Cemetery Ridge")
    r.el('time', 'Jul 2 ~18:45', 'Wright: his brigade advanced across a plain swept by artillery posted along the Emmitsburg road and on the crest of the heights on McPherson\'s farm (no hour)', DOC, PART, ['wr_crest'])
    r.el('place', 'Cemetery Ridge south of the Copse', "Wright: the crest of the heights on McPherson's farm, a little south of Cemetery Hill", DOC, PART, ['wr_crest'], note='the Copse is not named in the passage')
    r.el('unit', 'Union line', "The Union line on the crest of Cemetery Ridge (Wright's passage names the enemy's artillery on the crest)", DOC, PART, ['wr_crest'])
    r.el('action', 'A broad gap exists in the Union line south of the Copse and Wright’s brigade reaches the crest (NPS), implying no continuous works there.', "Wright reports his brigade at the crest of the heights on McPherson's farm; a broad gap in the Union line is in no held report", DOC, CONF, ['wr_crest'], scenario=['A', 'B'], note='whether Wright reached the crest is the conflict of row T2-185')
    r.gap('action', 'A stone wall (pre-existing) marks the Angle; the Copse is under ten feet high in 1863.', 'A pre-existing stone wall marks the Angle; the Copse is under ten feet high in 1863', search=[s_c], tier=INF)
    r.el('plan note', 'Whether Wright reached the crest is disputed (see Wright row).', "Wright: his brigade reached the crest of the heights; Union reports differ (row T2-185)", DOC, CONF, ['wr_crest'], scenario=['A', 'B'])
    return r


def T2_191():
    r = R('T2-191', tags='13MA')
    r.el('time', 'Jul 2 ~19:00', 'Coulter: about 10 p. m. the brigade was placed in position on the Emmitsburg and Gettysburg road in front of the cemetery', DOC, CONF, ['co_10'], scenario=['A', 'B'], note='new line about 20:00 to 21:00 (the plan) or about 22:00 (Coulter): two scenarios')
    r.el('place', 'Cemetery Ridge, Union left', 'Coulter: the Emmitsburg and Gettysburg road in front of the cemetery', DOC, PART, ['co_10'])
    r.el('unit', 'Robinson’s division (I Corps), including the 13th Massachusetts', "Coulter reports for his brigade of Robinson's division; the 13th Massachusetts is not in the passage", DOC, PART, ['co_10'])
    r.gap('action', 'Hurried left;', "The division is hurried to the left about 19:00", tier=INF, note="Coulter's report: about 7 o'clock the brigade moved to support the Third Corps (row T2-011); Baxter's report is quoted in row T2-011")
    r.el('action', 'Coulter’s and Baxter’s brigades hold a new line by about 20:00-21:00.', 'Coulter: about 10 p. m. the brigade was placed in position on the Emmitsburg and Gettysburg road in front of the cemetery; Baxter is not in the passage', DOC, CONF, ['co_10'], scenario=['A', 'B'])
    return r


def T2_192():
    r = R('T2-192', tags='W-CH; NPS11; EPP; SWB3')
    s_n = r.look("Johnson's brigades crossing Rock Creek and climbing the east slope; strengths about 4,700 and 1,400", r"(steuart|williams|jones).{0,300}(rock creek).{0,200}(cross|ford|wad)|(4,?700|1,?400).{0,200}(johnson|greene)", read=None)
    r.el('time', 'Jul 2 ~19:00 to 19:30', 'Greene: attacked on the whole of our front a few minutes before 7 p. m.', DOC, CONF, ['gr_att', 'gr_7'], scenario=['A', 'B', 'C'], note='about 19:00, 19:30 and 20:00 are carried; Greene says a few minutes before 7 p. m.')
    r.el('place', 'Culp’s Hill, Rock Creek', "Greene: Rock Creek running past our front at 200 to 400 yards; the crest of the steep and rocky hill", DOC, PART, ['gr_att'])
    r.el('unit', 'Johnson’s division: Steuart, J. M. Williams (Nicholls’s Louisiana), J. M. Jones (about 4,700 men) vs Greene (about 1,400)', 'Greene reports for his brigade; the Johnson brigades and the two strengths are not in the passages read', DOC, PART, ['gr_att'], search=[s_n])
    r.el('action', 'Attack begins: about 19:00 (Wikipedia/NPS), 19:30 (EPP), dusk; NPS section 11 also gives 20:00.', 'Greene: attacked on the whole of our front a few minutes before 7 p. m.', DOC, CONF, ['gr_att', 'gr_7'], scenario=['A', 'B', 'C'])
    r.gap('action', 'Johnson’s brigades cross Rock Creek and climb the east slope.', "Johnson's brigades cross Rock Creek and climb the east slope", search=[s_n], tier=INF)
    r.el('plan note', 'Order and timing in B.2.5. The Stonewall Brigade (Walker) is held on Brinkerhoff’s / Hanover Road facing Union cavalry and rejoins after dark (Gregg not named by the Stonewall site; Wikipedia says Gregg’s cavalry).', 'Walker: after nightfall he took position on the southeast side of the town near the Hanover road, on the extreme left of the line', DOC, PART, ['wa_han'], note='the position after nightfall is stated; facing Union cavalry and rejoining after dark are not in the passage')
    return r


def T2_195():
    r = R('T2-195', tags='W-D2; W-LRT; HN-WEI; CWE-HAZ')
    r.el('time', 'Jul 2 ~19:00', 'Garrard: a few moments after General Weed had placed his command in position on this ridge, he was mortally wounded (no hour)', DOC, PART, ['ga_weed'])
    r.el('place', 'Devil’s Den to Little Round Top', 'Garrard: placed his command in position on this ridge (Little Round Top)', base=1, support=PART, note="Devil's Den is not in the passage")
    r.el('unit', 'Ayres’s division', "Garrard reports for Weed's brigade (the Third Brigade of Ayres's division); Ayres is not in the passage", DOC, PART, ['ga_weed'])
    r.gap('action', 'Confederate sharpshooters at Devil’s Den fire on Ayres’s division at about 19:00 and kill Hazlett (Hazlett killed leaning over Weed).', "Confederate sharpshooters at Devil's Den fire on Ayres's division at about 19:00 and kill Hazlett, who is leaning over Weed", tier=INF, note="Hunt calls the battery 'Rittenhouse's (late Hazlett's)'; the act is in no held report")
    r.el('plan note', 'Weed mortally wounded; Hazlett killed; Weed carried to the Weikert basement and dies before dawn. Rittenhouse takes command of the battery.', "Garrard: General Weed was mortally wounded; Hunt: Rittenhouse's (late Hazlett's, D, Fifth United States) battery", DOC, PART, ['ga_weed', 'hu_rit'], note="Weed's wound and Rittenhouse in command of the battery are documented; the Weikert basement and the death before dawn are not")
    return r


def T2_196():
    r = R('T2-196', tags='NPS-LRT; W-LRT; AH-LRT')
    r.cite_re('ob_weed', 1, r"Third Brigade\. Brig\. Gen\. Stephen H\. Weed\..{0,60}140th New York", expect='')
    r.cite_re('ob_fish', 1, r"Third Brigade\. Col\. Joseph W\. Fisher\. 5th Pennsylvania Reserves", expect='')
    r.el('time', 'Jul 2 evening', "Fisher: the brigade at once threw up a stone wall across the entire ravine and up the hill (after 22:00 on Jul 2 in the record's reading)", DOC, CONF, ['fi_wall'], scenario=['A', 'B'], note='about 20:00 (the plan) or after 22:00 (Fisher): two scenarios')
    r.el('place', 'Little Round Top south slope', 'Fisher: a stone wall across the entire ravine and up the hill', base=1, support=PART, note='the ravine between the Round Tops; the south slope is the plan\'s phrase')
    r.el('unit', 'Weed’s brigade, five Pennsylvania Reserves regiments, an Ohio battery', "The order of battle: Weed's brigade is the 140th New York, 146th New York, 91st and 155th Pennsylvania; the five Pennsylvania Reserves regiments are Fisher's Third Brigade of the Third Division", DOC, 'contradicted', ['ob_weed', 'ob_fish'], note="the row joins Weed's brigade with the Pennsylvania Reserves of Fisher's brigade; no Ohio battery is in either order of battle entry")
    r.el('action', 'Hold the hill and fortify it with stone breastworks using abundant nearby rocks; most surviving stone breastworks come from them.', 'Fisher: the brigade at once threw up a stone wall across the entire ravine and up the hill; Chamberlain: rude shelters were thrown up of the loose rocks', DOC, PART, ['fi_wall'], note="a stone wall by Fisher's brigade is stated; the origin of the surviving walls is not")
    r.gap('plan note', 'NPS: built on July 2; Wikipedia: evening of July 2 or after. Show construction from about 20:00 on July 2 into July 3; O’Sullivan photographed the wall within days. Wall rebuilt in places by NPS with original stones.', 'Built on Jul 2 (NPS) or the evening of Jul 2 or after (Wikipedia); construction from about 20:00 on Jul 2 into Jul 3; the wall photographed within days by O\'Sullivan; rebuilt in places by the NPS with original stones', tier=INF, note='modern sources and a photograph; no held text')
    return r


def T2_198():
    r = R('T2-198', tags='W-ECH; SS2; EPP; NPS12; W-EVER; NPS-BLD; GD-HOUSCH')
    r.cite_re('hu_wie', 1, r"pushed completely through Wiedrich.s battery .{1,60} into Ricketts.{0,4} .{1,60}\. The cannoneers of both batteries stood well to their .{2,6}, and when no longer able to hold them, fought with handspikes, rammers, and even stones", expect='R028')
    r.cite_re('br_17', 1, r"in moving the Seventeenth Connecticut Volunteers to the extreme right and front of my line, their place at the wall was left vacant", expect='')
    s_n = r.look('Hays about 1,200 and Avery about 900; Brickyard Lane; Harris holding a low stone wall', r"hays.{0,300}(1,?200|twelve hundred)|avery.{0,300}(900|nine hundred)|brickyard", read="1 hit, read: Geary's report that over 900 of the enemy's dead were buried (Culp's Hill); no hit gives Hays at about 1,200, Avery at about 900, or Brickyard Lane")
    r.el('time', 'Jul 2 ~19:30', 'Early: as soon as Johnson became warmly engaged, which was a little before dusk, he ordered Hays and Avery to advance and carry the works on the heights', DOC, CONF, ['ea_dusk'], scenario=['A', 'B', 'C', 'D'], note='about 19:30, about 20:00, 20:00 to 21:00 or a little before dusk: four scenarios')
    r.el('place', 'East Cemetery Hill', 'Early: the works on the heights (East Cemetery Hill is not named in the quoted words)', DOC, PART, ['ea_dusk'])
    r.el('unit', 'Hays (Louisiana, about 1,200) and Avery (Hoke’s NC brigade, about 900) vs von Gilsa and Harris (Ames’s division, XI Corps)', "Early ordered Hays and Avery to advance; von Gilsa, Harris and Ames are named by the plan; the strengths are in no held text", DOC, PART, ['ea_dusk'], search=[s_n])
    r.el('action', 'Attack from the ravine in dusk.', 'Early: a little before dusk, ordered Hays and Avery to advance and carry the works on the heights', base=1)
    r.el('action', 'The 17th Connecticut, moved earlier by Ames, leaves a gap at the wall.', "A report: in moving the Seventeenth Connecticut Volunteers to the extreme right and front of my line, their place at the wall was left vacant", DOC, SUP, ['br_17'], note="the move by Ames is the brigade commander's own order, not named in the quoted words")
    r.el('action', 'Hays enters the batteries of Wiedrich (NY) and Ricketts (PA). Union crews fight hand to hand;', "Hunt: their right pushed completely through Wiedrich's battery into Ricketts'; the cannoneers of both batteries fought with handspikes, rammers and even stones", DOC, SUP, ['hu_wie'], note='Hays is the plan\'s name for the attackers; Hunt says the enemy\'s right')
    r.gap('action', 'the slope limits gun depression, so the guns fire canister.', 'The slope limits gun depression, so the guns fire canister', tier=INF, note='Hunt: canister at close range is in the same report (the depression limit is not stated)')
    r.gap('action', 'Harris’s brigade holds a low pre-existing stone wall at the north end and Brickyard Lane.', "Harris's brigade holds a low pre-existing stone wall at the north end and Brickyard Lane", search=[s_n], tier=INF)
    r.gap('plan note', 'Start: 19:30 (SS2, W-ECH), about 20:00 (EPP, W-D2), 20:00-21:00 (NPS section 12). Evergreen Cemetery gatehouse suffers moderate damage this evening; cemetery fences are knocked down, tombstones laid flat, iron fences and obelisks toppled.', 'The Evergreen Cemetery gatehouse suffers moderate damage; cemetery fences are knocked down, tombstones laid flat, iron fences and obelisks toppled', tier=INF, note='modern sources; the starting hours are carried in the time element')
    return r


def T2_199():
    r = R('T2-199', tags='W-HUN; HAMP; W-ECF')
    r.el('time', 'Jul 2 dusk', 'Hampton: night coming on, I held the ground until morning', base=1)
    r.el('place', 'Hunterstown', 'Hampton: the ground near Hunterstown, which the enemy had retreated from by the morning', DOC, PART, ['ha_held'])
    r.el('unit', 'Hampton; Custer’s and Farnsworth’s brigades', "Hampton reports for his brigade; Custer and Farnsworth are Kilpatrick's brigade commanders (the plan's names)", DOC, PART, ['ha_held'])
    r.el('action', 'Artillery duel until dark; Hampton withdraws ... toward Gettysburg and camps north of town; Union cavalry stays at Hunterstown.', 'Hampton: night coming on, I held the ground until morning, when I found that the enemy had retreated from Hunterstown', DOC, CONF, ['ha_held'], scenario=['A', 'B'], note="Hampton holds the ground through the night and the Union cavalry retreated (his report) against Hampton withdrawing toward Gettysburg and the Union cavalry staying at Hunterstown (two modern pages)")
    r.el('plan note', 'End of the artillery duel is ‘dark’ per Hampton and', "Hampton: night coming on (the artillery fire's end at dark is his phrase)", DOC, PART, ['ha_held'])
    r.gap('plan note', 'Wikipedia Hunterstown. Hampton’s brigade camped north of Gettysburg early July 3.', "Hampton's brigade camped north of Gettysburg early Jul 3", tier=INF, note='a modern page; Hampton\'s own report has him at Hunterstown until the morning of Jul 3')
    return r


ROWS = [T2_188, T2_189, T2_191, T2_192, T2_195, T2_196, T2_198, T2_199]
