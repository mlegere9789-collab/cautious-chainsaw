"""T2 series, batch 2 part b (T2-043 to T2-052)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_W = "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)"
NC_G = "the plan's note that no source tag was given"


def T2_043():
    r = R('T2-043')
    r.notclaimed('none (open gap)', NC_G)
    r.notclaimed('Source that would settle it: Hunt OR report; battery reports (Hazard, Osborn, Randolph).', "the plan's list of where to look; not a claim of this row")
    r.cite_re('han_amm', 1, r"During the night of the 2d, the batteries were supplied with ammunition as far as practicable.{0,200}though not to the full extent required", expect='R076')
    r.cite_re('gil_night', 1, r"On the evening of the 2d, I received orders to move to a field to the right and rear of the position I then occupied, which I did, and was kept busy the entire night sending out wagons and issuing to batteries", expect='R316')
    s_n = r.look('the overnight placement and resupply of the batteries on the night of Jul 2', r"(night of the 2d|during the night).{0,300}(ammunition|replenish|supplied|resupplied).{0,200}(batter)|(batter).{0,200}(night of the 2d|during the night).{0,200}(ammunition|replenish)",
                 read="3 hits, all read: a casualty list naming battery officers (Randolph's and others); Hancock p. 372 (cited here: the batteries supplied with ammunition during the night of the 2d, from the Reserve's train); a Confederate battery's report that it was withdrawn half a mile and replenished its chests during the night (not the Union line)")
    s_h = r.look('Hazard, Osborn and Randolph batteries overnight', r"(hazard|osborn|randolph).{0,300}(night|dark|midnight).{0,200}(position|ammunition|replenish)",
                 read="3 hits, all read: the casualty list naming Hazard's and Randolph's officers; an order that a height be held 'at all hazards'; Colonel Abbot's dispatch from the defenses of Washington about Hazard's battery 'to-night' (not Gettysburg). None places or resupplies Hazard's, Osborn's or Randolph's batteries on the night of Jul 2")
    r.el('time', 'Jul 2 night (until dawn) [NIGHT]', 'Hancock: during the night of the 2d the batteries were supplied with ammunition; Gillett: kept busy the entire night sending out wagons and issuing to batteries', DOC, PART, ['han_amm', 'gil_night'], note='the night is stated; until dawn is not')
    r.gap('place', 'Cemetery Ridge and Cemetery Hill', 'The batteries stand on Cemetery Ridge and Cemetery Hill overnight', tier=INF, search=[s_n])
    r.el('unit', 'Union artillery batteries and ammunition trains', "Hancock: the battery ammunition was supplied by the train of the Artillery Reserve; Gillett: the Reserve's ammunition train, moved to a field to the right and rear, issued to the batteries", DOC, SUP, ['han_amm', 'gil_night'])
    r.el('action', 'Overnight placement and resupply of Hunt’s batteries on the line: not found.', "The batteries were supplied with ammunition during the night of the 2d (Hancock) and the Reserve's train issued to batteries all night (Gillett); the placement of the batteries (Hazard, Osborn, Randolph) is in no held report", DOC, PART, ['han_amm', 'gil_night'], search=[s_h], note='the resupply is documented in part; the overnight placement stays the gap the plan names')
    return r


def T2_044():
    r = R('T2-044')
    r.notclaimed('none (open gap)', NC_G)
    r.notclaimed('Source that would settle it: Lee, Longstreet, Anderson and Rodes OR reports; Alexander and Johnston accounts.', "the plan's list of where to look; not a claim of this row")
    s_l = r.look("Lee's overnight reconnaissance and plan of Jul 2 night", r"(lee|commanding general).{0,300}(reconnoit|reconnaiss).{0,300}(night|dawn|daylight)",
                 read="1 hit, read: a signal-corps report of June (a reconnaissance at Ashby's Gap, the whereabouts of the enemy in the Shenandoah valley); unrelated to Lee's overnight reconnaissance or plan")
    s_a = r.look("Anderson's and Rodes's overnight positions on Jul 2", r"(anderson|rodes).{0,300}(night|until the morning).{0,200}(position|line|bivouac)",
                 read="7 hits, all read: a Confederate battery report (Anderson's division in the woods 400 yards in the rear); Ewell's June movements at Winchester; a brigade report placing Colonel O'Neal under its orders (Jul 1); the heading of Mahone's report; Lane's report of the Jul 1 night when 'the night attack was abandoned' (Rodes's front line on the road, the night of Jul 1 to 2); a brigade relieved by Anderson's division at 1 p. m. (Jul 3); a report of moving with Anderson's division across the mountain (Jul 4). None gives the overnight positions of Anderson or Rodes on Jul 2 to 3")
    r.gap('time', 'Jul 2 night [NIGHT]', "The night of Jul 2 to 3", tier=INF, search=[s_l])
    r.gap('place', 'Seminary Ridge and Warfield Ridge', 'The Confederate staffs and positions are on Seminary Ridge and Warfield Ridge', tier=INF, search=[s_a])
    r.gap('unit', 'Confederate corps staffs', 'The Confederate corps staffs', tier=INF, search=[s_l])
    r.gap('action', 'Lee’s overnight reconnaissance and the contents of his plan, Anderson’s and Rodes’s overnight positions: not found.', "Lee's overnight reconnaissance and plan; Anderson's and Rodes's overnight positions", tier=INF, search=[s_l, s_a], note="the plan's own statement; Anderson p. 613 ('until the morning of the 2d') is not unique in the text and does not state the night")
    return r


def T2_045():
    r = R('T2-045', tags='DMNA60; OR-WILLIAMS')
    s_h = r.look('hour-by-hour work and watch on Culp\'s Hill on the night of Jul 2', r"(culp|williams|wadsworth).{0,300}(during the night|all night).{0,200}(work|breastwork|intrench|watch)",
                 read="2 hits, both read: a battery placed on a knoll by order of Wadsworth (Jul 1); the pursuit to Falling Waters (Jul 4 to 5). Neither states night work or a watch on Culp's Hill on the night of Jul 2")
    r.el('time', 'Jul 2 night [NIGHT]', "Geary: breastworks immediately thrown up on taking position on Jul 2; McDougall: the front line about 40 paces in advance of the wall, 'immediately built breastworks'", INF, CONF, ['g_up', 'm_bw'], scenario=['A', 'B'], note='the works begin on the night of Jul 1-2 (DMNA, 60th NY) or on the morning of Jul 2 (the reports\' own order): two scenarios, none chosen')
    r.el('place', 'Culp’s Hill (I Corps works) and lower hill', "Geary's division took position and immediately threw up breastworks (Jul 2); McDougall's line was about 40 paces in advance of a stone wall", DOC, PART, ['g_up', 'm_bw'], note="Culp's Hill is not named in the two quoted passages")
    r.el('unit', 'Units on the hill (Wadsworth’s line, 7th Indiana, Williams’s division bivouac)', "Geary's and McDougall's reports (Williams's division); the 7th Indiana and Wadsworth are in the rows T2-001 and T2-002", DOC, PART, ['g_up', 'm_bw'])
    r.el('action', 'Work and watch on the hill during the night: Wadsworth’s division works continue;', 'Breastworks were immediately thrown up (Geary) and immediately built (McDougall); the work of Wadsworth\'s division at night is not stated', DOC, PART, ['g_up', 'm_bw'], search=[s_h])
    r.gap('action', 'Williams’s division bivouacs nearer the Baltimore Pike.', "Williams's division bivouacs nearer the Baltimore Pike", tier=INF, search=[s_h])
    r.gap('action', 'Hour-by-hour night work is not documented.', 'Hour-by-hour night work', tier=INF, search=[s_h], note="the plan's own statement")
    r.el('plan note', 'DMNA 60th NY says construction began the night of July 1-2 (conflict with 06:00 start in HMDB marker).', "Construction began on the night of Jul 1-2 (DMNA, 60th NY) or at 06:00 (a HMDB marker); the held reports give 'immediately' on taking position", INF, CONF, ['g_up', 'm_bw'], scenario=['A', 'B'])
    return r


def T2_046():
    r = R('T2-046', tags='STRAT; ENV-WX')
    N = 'inferred from the foggy dawn recorded by a secondary page and humid conditions; no direct nighttime observation (the plan\'s own statement)'
    r.el('time', 'Jul 2 night [NIGHT]', 'Before dawn on Jul 2', PROC, 'procedural', (), note=N)
    r.el('place', 'Fog-prone low ground (Plum Run, Rock Creek, Marsh Creek) (environment)', 'The low ground along Plum Run, Rock Creek and Marsh Creek', PROC, 'procedural', (), note=N)
    r.el('action', 'Ground fog and dew over low ground before dawn; very humid air.', 'Ground fog and dew over the low ground before dawn; very humid air', PROC, 'procedural', (), note=N)
    r.el('plan note', 'Inferred from the foggy dawn recorded by Strategypage and humid conditions; no direct nighttime observation.', 'The inference rests on a foggy dawn recorded by a secondary page; no direct observation of the night', PROC, 'procedural', (), note="the plan's own statement")
    return r


def T2_047():
    r = R('T2-047', tags='ASTRO; STRAT; TEACH; ENV-NIGHT')
    N = 'computed with the project ephemeris (tools/bt/ephemeris.py), not independently checked against a table'
    r.el('time', 'Jul 2 night [NIGHT]', 'The night of Jul 2', PROC, 'computed', (), note=N)
    r.el('place', 'All fields', 'All fields', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Moon', 'The moon', PROC, 'computed', (), note=N)
    r.el('action', 'Moon is up from about 19:53', 'The moon is up from about 19:53 local mean time (the moonrise time computed for Jul 1 in row T2-014)', PROC, 'computed', (), note=N + '; the row repeats the rise time of row T2-014')
    r.gap('action', 'but hidden by cloud (Nofi).', 'The moon is hidden by cloud', tier=INF, note='a secondary reading (Nofi); no held primary text')
    r.el('action', 'Computed altitude: 30 deg at 24:00 to 02:00, azimuth about 164 to 196;', 'Moon altitude and azimuth at 00:00 and 02:00 LMT on Jul 2: 29.96 deg / 163.8 and 30.31 deg / 195.9', PROC, 'computed', (), note=N)
    r.gap('action', 'light under cloud is a factor of 3-10 below clear-sky moonlight (inferred).', 'Light under cloud is a factor of 3 to 10 below clear-sky moonlight', tier=INF, note="the plan's own inference; no held measurement")
    r.el('plan note', 'Illumination 99% falling to 93% by dawn.', 'The ephemeris gives 98.0 percent at dawn of Jul 2; 93 percent is the value at dawn of Jul 3', INF, 'contradicted', (), note="the plan's 93 percent by dawn is not the dawn of Jul 2 in the project ephemeris")
    r.notclaimed('For the viewer the night is dimmed with an exposure lift; see B.10.', 'a rendering instruction of the plan, not a historical claim')
    return r


def T2_049():
    r = R('T2-049', tags='EPP')
    r.notclaimed('(single weak source)', NC_W)
    r.el('time', 'Jul 2 ~03:30 [NIGHT]', 'One regiment of Benning\'s brigade resumed the march at about 3 a. m. on Jul 2 (OCR reads ".3 a. m."); EPP: about 03:30', DOC, PART, ['sh_3am'], note='the digit is read from damaged OCR and the printed volume was not checked; 3 a. m. against 03:30')
    r.el('place', 'Marsh Creek', 'Hood\'s division was near Marsh Creek (Longstreet: within nearly the same distance of the town as McLaws at Marsh Creek)', DOC, PART, ['sh_3am'], note="the regiment's passage does not name the creek")
    r.el('unit', 'Hood’s division', "A regiment of Benning's brigade resumed the march; a regiment of one brigade is not the division", DOC, PART, ['sh_3am'])
    r.el('action', 'Resumes march.', 'The regiment resumed the march', base=1, support=PART)
    return r


def T2_050():
    r = R('T2-050', tags='13MA')
    s_r = r.look('Hancock riding the lines before dawn on Jul 2', r"hancock.{0,300}(rode|ride|riding).{0,100}(line|position).{0,200}(morning of the 2d|dawn|daylight)")
    s_m = r.look('the 13th Massachusetts and the II Corps taking position on Jul 2', r"(thirteenth massachusetts|13th massachusetts).{0,300}(second corps|2d corps)|(second corps).{0,300}(thirteenth massachusetts|13th massachusetts)")
    r.el('time', 'Jul 2 pre-dawn to dawn [NIGHT]', "Hancock: the Second Corps reached the field about 7 a. m. of the 2d; Webb: brigade put in position at 6.30 a. m.; EPP: about 06:00", DOC, CONF, ['h_7', 'w_630'], scenario=['A', 'B', 'C'], note="pre-dawn to dawn (the seed), about 06:00 (EPP) or 06:30-07:00 (OR27): three scenarios, none chosen")
    r.el('place', 'Cemetery Ridge', 'Webb: brigade put in position on Granite Ridge', DOC, PART, ['w_630'], note="the passage names 'Granite Ridge' as printed; Cemetery Ridge is the row's name")
    r.el('unit', 'Hancock; II Corps', 'Hancock reports the Second Corps; Webb reports his brigade of it', DOC, SUP, ['h_7', 'w_630'])
    r.gap('action', 'Hancock rides the lines;', 'Hancock rides the lines before dawn', search=[s_r], tier=INF)
    r.el('action', 'II Corps troops move into position', 'Hancock: the Second Corps on the field about 7 a. m. of the 2d; Webb: brigade put in position at 6.30 a. m. on the 2d', base=2, support=PART, note='the hour is in conflict with a pre-dawn move (see the time element)')
    r.gap('action', 'around the 13th Massachusetts.', 'The II Corps moves into position around the 13th Massachusetts', search=[s_m], tier=INF)
    r.el('plan note', 'II Corps arrival at the ridge conflicts: about 06:00 (EPP), 07:00 (OR 27/1 p.369 via Freeman), and 22:30 on July 1 (W-CEMR).', 'Hancock: about 7 a. m. of the 2d; Webb: 6.30 a. m.; Hancock: the Second Corps bivouacked for the night about 3 miles in rear of the town; the 22:30 value is contradicted', DOC, CONF, ['h_7', 'w_630'], scenario=['A', 'B', 'C'])
    return r


def T2_052():
    r = R('T2-052', tags='ASTRO; FREE')
    N = 'computed with the project ephemeris (tools/bt/ephemeris.py), not independently checked against a table'
    r.el('time', 'Jul 2 04:03 [DAWN]', 'Civil twilight begins 04:03 local mean time on Jul 2 1863', PROC, 'computed', (), note=N)
    r.el('place', 'All of the field', 'The whole field', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Sun', 'The sun', PROC, 'computed', (), note=N)
    r.el('action', 'Civil twilight begins.', 'Civil twilight begins at 04:03 (sun centre at -6 degrees)', PROC, 'computed', (), note=N)
    r.el('action', 'Sunrise about 04:35 LMT.', 'Sunrise about 04:35 local mean time', PROC, 'computed', (), note=N)
    r.gap('plan note', 'Freeman gives sunrise 04:32;', 'Freeman gives sunrise at 04:32', tier=INF, note='a secondary book; not held as text')
    r.gap('plan note', 'USNO value cited by Thayer 04:44 EST (about 04:29 local) but the note has an inconsistent arithmetic line.', 'A USNO value cited by Thayer is 04:44 EST (about 04:29 local); the plan\'s note has an inconsistent arithmetic line', tier=INF, note='a secondary citation of a table; the plan itself flags its note as inconsistent')
    return r


ROWS = [T2_043, T2_044, T2_045, T2_046, T2_047, T2_049, T2_050, T2_052]
