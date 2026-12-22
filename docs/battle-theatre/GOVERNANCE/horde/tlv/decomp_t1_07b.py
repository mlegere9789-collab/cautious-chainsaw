"""T1 series, batch 7 part b: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_LABEL = "the plan's label of the place or actor of an environment row, not a claim"


def comp(r, facet, span, claim, cites, note=None):
    """a computed (sun, moon, twilight) value: plausible-procedural, marked as computed"""
    return r.el(facet, span, claim, PP, 'computed', cites, note=note)


def T1_213():
    r = R('T1-213', tags='HOSP-Surg')
    s_d = look(r, "the dead of Jul 1 left where they fell on the night of Jul 1", r"(dead).{0,100}(left where they fell|unburied).{0,100}(night|first day)")
    r.el('time', 'Jul 1 NIGHT', 'Some Confederate troops remained behind the lines to bury their dead on the first-day (NPS)', DOC, PART, ['nps_bury'], note='burial on the first day is stated for some Confederates; the night is not described')
    r.el('place', 'McPherson Ridge, Herbst Woods, railroad cut, Oak Ridge', 'The dead of the first day', DOC, PART, ['nps_bury'], note='the places are not named in the passage')
    r.el('unit', 'Dead of both armies', 'Burials on the battlefield were shallow and often poorly marked; Confederate dead', DOC, PART, ['nps_shallow', 'nps_headboard'])
    r.el('action', 'Dead of the day left where they fell, with no burial documented for this night;', 'The dead of Jul 1 were left where they fell, unburied, on the night of Jul 1', INF, X, (), search=[s_d], note='some Confederates buried their dead on the first day (NPS)')
    r.el('action', 'field dead later in shallow graves beside where they fell or trenches with headboards', base=2)
    r.el('plan note', 'General practice documented (NPS hospital essay) but not for the night of Jul 1', base=2)
    return r


def T1_214():
    r = R('T1-214', tags='ENV-Night')
    s_f = look(r, "campfires and cooking on the night of Jul 1", r"(campfires?|camp-fires?|fires).{0,100}(night of the 1st|night of july 1)")
    s_l = look(r, "hospital lanterns on the night of Jul 1", r"(lanterns?).{0,100}(hospital|surgeons?).{0,100}(night)")
    s_b = look(r, "burning buildings on the night of Jul 1", r"(burning|fire).{0,80}(buildings?|houses?).{0,100}(night of the 1st|july 1)")
    r.el('time', 'Jul 1 NIGHT', 'Wednesday night and Thursday morning were devoted by both armies mostly to making preparations for the next day (Jacobs); the division remained quietly (Rodes); the troops slept on their arms (Johnson; Geary)', DOC, SUP, ['jac_prep', 'rod_quiet', 'j_arms', 'g_arms'])
    r.el('place', 'Whole field', base=3)
    r.el('unit', 'Soldiers of both armies', base=1)
    r.gap('event', 'Campfires, cooking, pickets, sitting around fires,', 'Campfires, cooking and soldiers sitting around fires on the night of Jul 1', search=[s_f], note="Johnson: pickets were thrown well to the front and the troops slept on their arms (pickets stated)")
    r.el('event', 'civilians in cellars:', 'The inmates of many houses hid themselves in their cellars (residents\' accounts)', DOC, SUP, ['sou_cellar'])
    r.el('event', 'not documented for the night of Jul 1;', 'The night of Jul 1 is not documented for these items', DOC, PART, ['rod_quiet', 'j_arms', 'g_arms', 'sou_cellar'], note='only sleeping on arms, quiet lines, pickets and cellars are stated')
    r.gap('plan note', 'the notes give only design hypotheses (rear camps with fires, none on contact lines; hospital lanterns; burning buildings)', 'Rear camps with fires and none on contact lines; hospital lanterns; burning buildings', search=[s_f, s_l, s_b], note='design hypotheses of the plan; no held text states them')
    r.notclaimed('Source to acquire: soldier diaries/letters and OR reports; Pfanz and Busey and Martin', NC_SRC)
    return r


def T1_215():
    r = R('T1-215', tags='ENV-Night')
    r.el('time', 'Jul 1 NIGHT', 'The night of Jul 1', PP, PROC, (), note='a procedural fallback; asserts no fact of time')
    r.el('place', 'Rear bivouacs of both armies (never the skirmish contact lines)', 'Rear bivouacs of both armies', PP, PROC, ())
    r.el('unit', 'Units out of contact, unnamed', 'Units out of contact, unnamed', PP, PROC, ())
    r.el('event', 'Fallback behaviour only: seeded, reproducible camp life (cooking and warming fires, men sitting, sleeping, cleaning arms, picket reliefs); shown on screen with a plausible- procedural marker', 'Seeded camp life of unnamed units, marked plausible-procedural; Johnson\'s division threw pickets forward and slept on its arms; Geary\'s command rested on their arms', PP, PROC, (), note='the behaviour is a design fallback; the reports state only sleeping on arms and pickets')
    r.el('plan note', 'Basis is the design hypothesis in the environment notes, not a historical claim about any named unit;', 'The basis is a design hypothesis, not a historical claim about a named unit', PP, PROC, ())
    r.el('plan note', 'replace row by row as diaries are read', 'The rows are to be replaced as diaries are read', PP, PROC, (), note="a statement of the plan's own procedure")
    return r


def T1_216():
    r = R('T1-216', tags='CAV-Stuart-W; CAV- Stuart-OR')
    r.el('time', 'Jul 1 NIGHT', 'The Union militia in Carlisle were that night shelled by Stuart\'s cavalry (about 9 p. m.); during the night he received a dispatch from General Lee', DOC, SUP, ['sm_night', 'sm_9pm', 'st_disp'])
    r.el('place', 'Carlisle, PA', 'Stuart arrived before Carlisle, by way of Dillsburg, in the afternoon of Jul 1', DOC, SUP, ['st_aft'])
    r.el('unit', 'Stuart', base=1, note=None)
    r.el('action', 'Carlisle is shelled and the barracks burned (evening);', base=2)
    r.el('action', 'Stuart learns that night that the army is at Gettysburg', base=3)
    return r


def T1_217():
    r = R('T1-217', tags='CAV-Gaps')
    r.el('time', 'Jul 1 NIGHT', "Buford went to Cemetery Hill after placing his command on the extreme left; Devin: the brigade was ordered to the extreme left, where it bivouacked for the night", DOC, SUP, ['bu_night', 'dev_night'])
    r.el('place', 'Buford’s brigades', "The extreme left", DOC, SUP, ['bu_night', 'dev_night'])
    r.el('unit', 'Gamble’s and Devin’s brigades', base=2, note=None)
    r.el('event', 'Where the division spends the night and when it is relieved: not found', "The division was on the extreme left for the night (Buford; Devin); on Jul 2 it held a position on the left until relieved by the Third Corps (Pleasonton)", DOC, PART, ['bu_night', 'dev_night', 'pl_west'], note="the hour of the relief and Gamble's own bivouac are not stated", search=[look(r, "the hour of the relief of Buford's division on Jul 2", r"(buford|gamble).{0,300}(relieved).{0,100}(a\. ?m|o.?clock)")])
    r.el('plan note', '(relieved Jul 2 per Buford;', base=3, note=None)
    r.el('plan note', 'moves to Taneytown or Emmitsburg or Westminster, sources differ)', "The destination after the relief: Taneytown (Devin), Emmitsburg (Merritt's brigade on the 2d), Westminster (Buford, Jul 3)", DOC, CONF, ['dev_tan', 'mer_emm', 'bu_jul3', 'pl_west'], scenario=['S1', 'S2', 'S3'])
    r.notclaimed('Source: Buford OR (ironbrigader excerpt), Gamble OR', NC_SRC)
    return r


def T1_218():
    r = R('T1-218', tags='ABT-Civ')
    r.el('time', 'Jul 1 NIGHT', 'At the close of the fight Ewell\'s corps occupied the town; the part of Rodes\' division which lay down before the Jacobs dwelling for the night', DOC, SUP, ['jac_occ', 'jac_rodes'])
    r.el('place', 'Gettysburg town', "Rodes' line stood along one of the principal streets of the town and the road to Fairfield", DOC, SUP, ['rod_line'])
    r.el('unit', 'Civilians', base=3)
    r.el('action', 'Confederates control the town;', base=1)
    r.el('action', 'civilians shelter in cellars;', base=3)
    r.el('action', 'houses searched (late afternoon accounts)', 'Some who left their houses found, on returning, that they had been pillaged by the rebels', DOC, PART, ['jac_pill'], note="'houses searched in the late afternoon' is the plan's reading of the accounts")
    r.el('plan note', 'Night life not documented', 'The residents\' accounts: the inmates of many houses hid themselves in their cellars; the night life is not described', DOC, SUP, ['sou_cellar', 'jac_rodes'])
    return r


def T1_219():
    r = R('T1-219', tags='ENV-Strategy; ENV-Fog')
    s_t = look(r, "temperatures of the night of Jul 1", r"thermometer|fahrenheit|meteorolog")
    s_f = look(r, "fog or dew on the night itself in the low ground", r"(fog|mist|dew).{0,100}(night of the 1st|night of july 1)")
    r.notclaimed('Environment', NC_LABEL)
    r.el('time', 'Jul 1-2 NIGHT', "The night was so very dark that it was nearly 4 a. m. before (Burling, near Emmitsburg); Geary (night of Jul 2-3): in the dark night", DOC, CONF, ['burl_emm', 'burl_dark', 'ev_moon'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'Whole field', 'Near Emmitsburg (Burling); within 2 miles of Gettysburg (McAllister)', DOC, PART, ['burl_emm', 'mca_fog'], note='regional statements')
    r.el('event', 'Overcast;', "The full moon, veiled by thin clouds, shone down that night (Everett); a newspaper narrative: marching in the clear light of the full moon; Burling: the night was so very dark", DOC, CONF, ['ev_moon', 'burl_dark', 'moon_news'], scenario=['S1', 'S2', 'S3'], note='the page of the newspaper narrative is not held as text in this checkout')
    r.el('count', '74 F at 21:00;', "The thermometer read 74 at 9 p. m. (Jacobs' record, second-hand)", INF, X, (), search=[s_t])
    r.gap('event', 'fog and dew in low ground inferred;', 'Fog and dew in the low ground on the night itself', search=[s_f], note='the morning of Jul 2 dawned with considerable fog near Gettysburg (McAllister); not the night')
    r.el('event', 'moon mostly hidden (darkest of the three nights)', 'The moon was mostly hidden and this was the darkest of the three nights', INF, CONF, ['burl_dark', 'ev_moon', 'moon_mid'], scenario=['S1', 'S2', 'S3'])
    r.el('plan note', 'Cloud statement documented (Strategypage);', 'The cloud statement: thin clouds (Everett); very dark (Burling)', DOC, CONF, ['ev_moon', 'burl_dark'], scenario=['S1', 'S2', 'S3'])
    r.el('plan note', 'dew and fog inferred', 'Dew and fog in the low ground are inferred', INF, X, (), search=[s_f])
    return r


def T1_220():
    r = R('T1-220', tags='ENV-Astro')
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 2 00:00 (24:00)', 'Moon at 00:00 LMT on Jul 2', ['moon0', 'repo_moon0'])
    comp(r, 'event', 'Moon altitude 30 deg, azimuth 164 (S);', 'Moon altitude 29.96 degrees, azimuth 163.84 degrees at 00:00 LMT', ['moon0', 'repo_moon0'])
    comp(r, 'event', 'illumination falls from 99 to 93 percent over the night', 'Illuminated fraction 99.0 percent at moonrise 19:53, 98.56 at 00:00, 97.95 at 04:35 (the series falls to about 98, not 93)', ['ill_series'], note='the series computed by the project gives 99.0 to 97.95 percent; the plan says 93')
    comp(r, 'plan note', 'Computed', 'The values are computed by two methods', ['moon0', 'repo_moon0'])
    return r


def T1_221():
    r = R('T1-221', tags='SS; W-FD')
    r.el('time', 'Jul 2 after midnight', 'Meade broke up his headquarters at Taneytown at 10 p. m. on the 1st and arrived at the cemetery about 1 a. m.; Hunt: about 2 a. m.; about 3 a. m. Meade met Howard at the cemetery gate', DOC, CONF, ['mea_1am', 'hunt_2am', 'how_3am'], scenario=['S1', 'S2'])
    r.el('place', 'Evergreen Cemetery, Cemetery Hill', 'Meade met Howard at the cemetery gate and rode over the position', DOC, SUP, ['how_3am'])
    r.el('unit', 'Meade', base=1, note=None)
    r.el('action', 'Arrives;', base=1, note=None)
    r.el('action', 'agrees the ground is good', 'Meade proceeded to inspect the position so soon as it was light; he met Howard at the gate and rode with him over the position', DOC, PART, ['mea_light', 'how_3am', 'how_late'], note="'agrees the ground is good' is the plan's summary")
    r.el('plan note', '“After midnight” (W-FD)', base=1, note=None)
    return r


def T1_222():
    r = R('T1-222', tags='SS')
    r.el('time', 'Jul 2 ≈02:00', "Humphreys' division bivouacked at 1 a. m. on July 2 about 1 mile from Gettysburg; 02:00 (the plan); midnight (T2-040)", DOC, CONF, ['hum_1am'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'Cemetery Ridge', 'The division bivouacked about 1 mile from Gettysburg and was massed in the vicinity of its bivouac at an early hour', DOC, PART, ['hum_1am', 'hum_morn'], note='Cemetery Ridge is not named in the passages')
    r.el('unit', 'Humphreys’ division, III Corps', base=1, note=None)
    r.el('action', 'Arrives about 02:00 after a backtrack from Black Horse Tavern', 'Following a guide\'s instruction the division moved toward the Black Horse Tavern and retraced its steps, bivouacking at 1 a. m. on July 2', DOC, CONF, ['hum_bht', 'hum_1am'], scenario=['S1', 'S2', 'S3'], note='1 a. m. (Humphreys), against about 02:00 (the plan)')
    r.el('plan note', 'Engine default (C-005 style default; the midnight value in T2-040 is the non- default alternative).', 'An engine default and a non-default alternative', PP, PROC, (), note="a design statement of the plan's default; the source values (1 a. m.; midnight) are carried as scenarios")
    return r


def T1_223():
    r = R('T1-223', tags='ENV-Astro')
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 2 02:00', 'Moon at 02:00 LMT on Jul 2', ['moon2'])
    comp(r, 'event', 'Moon altitude 30 deg, azimuth 196 (SSW)', 'Moon altitude 30.30 degrees, azimuth 195.94 degrees at 02:00 LMT', ['moon2'])
    comp(r, 'plan note', 'Computed', 'The values are computed', ['moon2'])
    return r


def T1_224():
    r = R('T1-224', tags='ENV-Astro')
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 2 02:34-04:03', 'Astronomical twilight begins 02:33:44 LMT and civil twilight 04:02:41 LMT', ['dawn_a', 'dawn_c'])
    comp(r, 'event', 'Astronomical twilight begins 02:34,', 'Astronomical twilight begins 02:33:44 LMT', ['dawn_a'])
    comp(r, 'event', 'nautical 03:21,', 'Nautical twilight begins 03:21:29 LMT', ['dawn_n'])
    comp(r, 'event', 'civil 04:03;', 'Civil twilight begins 04:02:41 LMT', ['dawn_c'])
    comp(r, 'event', 'moon altitude 19 deg, azimuth 224 at 04:00', 'Moon altitude 19.35 degrees, azimuth 224.07 degrees at 04:00 LMT', ['moon4'])
    comp(r, 'plan note', 'Computed', 'The values are computed', ['dawn_a', 'moon4'])
    return r


def T1_225():
    r = R('T1-225', tags='ENV-Strategy')
    s_t = look(r, "74 F at 07:00 on Jul 2", r"thermometer|fahrenheit|meteorolog")
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 2 04:35', 'Sunrise on Jul 2 at 04:35:17 LMT', ['sunrise'])
    comp(r, 'event', 'Sunrise Jul 2;', 'Sunrise on Jul 2 at 04:35:17 LMT', ['sunrise'])
    r.el('event', 'foggy, humid dawn (Strategypage);', 'The morning dawned with considerable fog (McAllister, 11th New Jersey); the morning was thick and sultry, the sky overcast with low vapory clouds (Haskell); pleasant and calm, the sun shining mildly (Jacobs 1864)', DOC, CONF, ['mca_fog', 'has_sultry', 'has_mist', 'jac_morn'], scenario=['S1', 'S2', 'S3'])
    r.el('count', '74 F at 07:00.', "74 at 7 a. m. on Jul 2 (Jacobs 1885, second-hand)", INF, X, (), search=[s_t], note="the readings are not in a held text")
    r.notclaimed('B.2.2 continues from here', "the plan's cross-reference to the next section; not a claim of this row")
    r.el('plan note', 'Fog documented in one secondary summary only', 'Fog at dawn on Jul 2: McAllister (a regimental narrative) and Haskell (mist)', DOC, PART, ['mca_fog', 'has_mist'], note='two held accounts name fog or mist; the plan says one secondary summary')
    return r


ROWS = [T1_213, T1_214, T1_215, T1_216, T1_217, T1_218, T1_219, T1_220, T1_221, T1_222, T1_223, T1_224, T1_225]
