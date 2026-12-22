"""T1 series, batch 6 part b: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_TABLE = "a table of the plan (conflicts, gaps and sources to acquire) which the page extraction ran into this row; its entries are claims of other rows and of the conflict register, not of this row"
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_LABEL = "the plan's label of the place or actor of an environment row, not a claim"
NC_DUP = "the printed row repeats a fragment of itself (a duplicate of the extraction); the claim is carried by the full copy"


def comp(r, facet, span, claim, cites, note=None):
    """a computed (sun, moon, twilight) value: plausible-procedural, marked as computed"""
    return r.el(facet, span, claim, PP, 'computed', cites, note=note)


def T1_183():
    r = R('T1-183', tags='EARTH-CH')
    s_l = look(r, "lunettes near the gatehouse built on the evening of Jul 1", r"lunette.{0,150}(cemetery hill|gate)")
    r.el('time', 'Jul 1 evening', 'At dusk, no attack having been made, the batteries on the hill outside the cemetery gate were posted (Wainwright); a small earthwork thrown up in front of each gun', DOC, SUP, ['wain_dusk', 'hunt_small'])
    r.el('place', 'Cemetery Hill', base=1, note=None)
    r.el('unit', 'Steinwehr’s division (batteries)', base=5)
    r.el('action', 'Fortification continues (undetailed);', base=2)
    r.el('action', 'East Cemetery Hill lunettes near the gatehouse exist by ≈16:00 Jul 2,', 'Troops constructed lunette-shaped earthworks at artillery positions in the fields across (NPS)', INF, PART, ['nps_lun1', 'nps_lun2', 'nps_lun3'], search=[s_l], note='the NPS study names lunette-shaped earthworks; the date and the gatehouse are not in the passages')
    r.el('action', 'so their construction window opens this evening', 'The construction window of the lunettes opens on the evening of Jul 1', INF, X, (), note='an inference of the plan (Wiedrich\'s battery had intrenchments by about 8 p. m. on Jul 2)', search=[s_l])
    r.el('plan note', 'Lunette builders and times unknown; “soft” inference', 'The lunette builders and times are unknown', INF, SUP, ['wied_intr', 'nps_lun1'], note="the passages give the batteries' works; the builders of the lunettes are not named")
    return r


def T1_184():
    r = R('T1-184', tags='OR-Coulter')
    r.el('time', 'Jul 1 ≈19:00', 'About 7 p. m. the brigade moved farther to the left to support the operations of the Third Corps (Coulter); re-formed about 5 p. m.', DOC, SUP, ['c_7pm', 'c_5pm'])
    r.el('place', 'Behind Cemetery Hill', 'In the cemetery; later toward the left on the left of the Eleventh Corps; about 10 p. m. on the Emmitsburg and Gettysburg road in front of the cemetery', DOC, SUP, ['c_5pm', 'c_works', 'c_10pm'])
    r.el('unit', 'Coulter’s First Brigade', base=1, note=None)
    r.el('action', 'Builds breastworks,', base=2)
    r.el('action', 'moves left to support III Corps about 19:00', base=3)
    return r


def T1_185():
    r = R('T1-185', tags='SS; W-FD')
    r.el('time', 'Jul 1 dusk to after sunset', 'About 7 o\'clock while marching toward Gettysburg (Nicholls); late afternoon (Jones); at sunset (the 42nd Virginia); after nightfall (the Stonewall Brigade); late at night (Johnson)', DOC, CONF, ['n_7pm', 'jm_dark', 'rich_sunset', 'w_night', 'j_form'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('place', 'Town, north and east', 'Jones\'s brigade passed the railroad depot; Johnson moved along the Gettysburg and York Railroad; the brigades took position', DOC, PART, ['jm_dark', 'j_form'])
    r.el('unit', 'Johnson’s division (Ewell’s corps)', base=1)
    r.el('action', 'Arrives after sunset', 'Johnson did not reach Gettysburg until a late hour (Lee); Steuart\'s brigade toward evening; the Stonewall Brigade in the evening and after nightfall', DOC, CONF, ['lee_late', 'st_even', 'w_stone', 'w_night'], scenario=['S1', 'S2', 'S3', 'S4'])
    return r


def T1_186():
    r = R('T1-186', tags='SS; W-FD')
    s_n = look(r, "Ewell's reason 'narrow streets'", r"(narrow streets|narrow street)")
    r.el('time', 'Jul 1 evening', 'Johnson\'s division did not reach Gettysburg until a late hour (Lee); Ewell on entering the town received the message from the commanding general', DOC, PART, ['lee_await', 'ew_msg'], note='no hour')
    r.el('place', 'Town', 'Ewell on entering the town (Ewell)', DOC, SUP, ['ew_msg'])
    r.el('unit', 'Lee; Ewell', base=1, note=None)
    r.el('action', 'Lee’s “if practicable” order to carry the hill;', base=1)
    r.el('action', 'Ewell postpones, citing fatigue,', 'Ewell decided to await Johnson\'s division (Lee); all the troops with him were jaded by twelve hours\' marching and fighting (Ewell)', DOC, SUP, ['lee_await', 'ew_jaded'])
    r.gap('action', 'narrow streets', 'Ewell cited the narrow streets', search=[s_n], note="Ewell: Cemetery Hill was not assailable from the town; the troops were jaded; no 'narrow streets' in the held reports")
    r.el('action', 'and lack of support from Hill', 'Early (1877): none of Hill\'s troops had advanced beyond Seminary Ridge; Ewell was not supported by Hill', INF, SUP, ['ea77_hill', 'ea77_reasons'], note='one witness of 1877')
    r.el('plan note', 'Early opposes the Culp’s Hill attempt after Union troops are reported on the York Pike; sends Gordon and Brig. Gen. Smith', "Early rode to find Ewell, Rodes or Hill to urge an immediate advance (Early); Smith's aide reported a large enemy force on the York road (T1-187)", DOC, CONF, ['ea_urge', 'ea_hill'], scenario=['A'], note="Early's reports have him urging an advance; the plan says he opposed the attempt")
    return r


def T1_187():
    r = R('T1-187', tags='W-FD')
    recut(r, 'T1-187', 'ea77_urged', ["I pointed out to him Culp's Hill as the proper position for Johnson, and I urged the propriety of pushing on and captur"], 'ea77u')
    r.el('time', 'Jul 1 evening', 'The evening: Early rode into the town to urge an advance; it was determined with Johnson\'s division to occupy the wooded hill (Early)', DOC, SUP, ['ea_urge', 'ea_late'])
    r.el('place', 'Culp’s Hill debate / York Pike', 'Smith\'s aide reported a large enemy force advancing on the York road (Early); Early (1877) designated Culp\'s Hill', DOC, SUP, ['ea_smith', 'ea77_culp'])
    r.el('unit', 'Early; Gordon; Brig. Gen. Smith', base=2)
    r.el('action', 'Early argues against taking Culp’s Hill;', "Early (1877): he designated Culp's Hill and urged the propriety of pushing on and capturing it (not arguing against)", DOC, CONF, ['ea77_culp', 'ea77u', 'ea_urge'], scenario=['A'], note="Early's accounts have him urging the taking of the hill; the plan says he argued against it")
    r.el('action', 'Gordon and Smith sent toward the York Pike', base=2)
    return r


def T1_188():
    r = R('T1-188', tags='W-Sem; BFR-Thompson')
    s_f = look(r, "Mary Thompson's fences burned for firewood", r"(fence|fences).{0,100}(thompson|mary thompson).{0,100}(burn|fire|fuel)")
    s_b = look(r, "the Thompson house built in 1833", r"(thompson).{0,100}(house).{0,100}(1833|built)")
    r.el('time', 'Jul 1 evening', "Early (1877): in the evening he found General Lee with Ewell and Rodes on the back porch; NPS: the Mary Thompson House served as Lee's headquarters", INF, CONF, ['ea77_porch', 'nps_hq2', 'nps_clr_after'], scenario=['S1', 'S2', 'S3'])
    r.el('place', 'Seminary Ridge, north of Chambersburg Pike', 'Hoke (1887): on the Chambersburg pike, a short distance out, stands a stone house in which Lee had his headquarters', INF, SUP, ['hoke_hq'])
    r.el('unit', 'Lee’s headquarters (the Thompson house, stone, built 1833)', 'The Mary Thompson House served as Lee\'s headquarters; the house was built in the 1840s (NPS article)', DOC, CONF, ['nps_hq1'], scenario=['S1', 'S2', 'S3'], search=[s_b], note='the 1840s (National Park Service) against 1833 (the Stone Sentinels page named in the seed); the NPS text is not held as a file in this checkout, so the quotation cannot be re-read here')
    r.el('action', 'Lee’s HQ established near the building on Seminary Ridge;', base=6)
    r.gap('action', 'Mary Thompson’s fences burned for firewood (date n/s)', "Mary Thompson's fences were burned for firewood", search=[s_f])
    r.notclaimed('Wikipedia (Seminary Ridge) calls it the “Thaddeus Stevens building” area;', "the plan's statement of what a lead says; not a claim of this row")
    r.notclaimed('Stone Sentinels names the Thompson house;', "the plan's statement of what a lead says; not a claim of this row")
    r.el('plan note', 'date of establishment not stated;', "Early (1877): in the evening he found General Lee with Ewell and Rodes on the back porch; the NPS landscape report: soon after the battle the modest house became famous", INF, PART, ['ea77_porch', 'nps_clr_after'], note='an evening of Jul 1 by Early (1877, one witness); no date in the NPS passage')
    r.el('plan note', 'Lee-in-cupola is rumor', "Jacobs (1864): the cupola of the college; the College Book (1882): General Lee used the cupola on Jul 3 (see T1-111)", INF, PART, ['jac_cupola'], note='the plan calls the report a rumor; the college history of 1882 dates his ascent to Jul 3')
    return r


def T1_189():
    r = R('T1-189', tags='ENV-Astro; ENV-Strategy')
    s_c = look(r, "an overcast sky at sunset on Jul 1", r"(overcast|clouded|cloudy|clouds).{0,120}(sunset|evening of the 1st|night of the 1st)")
    s_t = look(r, "the temperature at 21:00 on Jul 1", r"thermometer|fahrenheit|meteorolog")
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 1 19:32', 'Sunset 19:31:57 LMT (project ephemeris 19:31.97)', ['sun_set', 'repo_sun'])
    comp(r, 'event', 'Sunset (LMT);', 'Sunset 19:31:57 LMT', ['sun_set', 'repo_sun'])
    r.gap('event', 'overcast;', 'The sky was overcast at sunset', search=[s_c], note="Everett (1863): the full moon, veiled by thin clouds, shone down that night; the plan's cloud statements are from a source the project holds second-hand")
    r.el('count', '74 F at 21:00 (Jacobs)', 'The thermometer read 74 at 9 p. m.', INF, X, (), search=[s_t], note="Jacobs' readings are not in any held text")
    return r


def T1_190():
    r = R('T1-190', tags='ENV-Astro; ENV-Strategy; ENV-Teachers')
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 1 19:53', 'Moonrise Jul 1 at 19:53:11 LMT (project ephemeris 19:53.2)', ['mr', 'repo_mr'])
    comp(r, 'event', 'Moonrise (waning gibbous,', 'Moonrise at 19:53:11 LMT', ['mr', 'repo_mr'])
    comp(r, 'event', '99 percent lit,', 'Illuminated fraction 99.0 percent at moonrise', ['ill'])
    comp(r, 'event', 'full at 01:37 LMT that morning).', 'Full moon 1863-07-01 06:46 UT = 01:37 LMT', ['full'])
    r.el('plan note', 'Rise computed; the cloud statement is documented', "Everett (1863): the full moon, veiled by thin clouds, shone down that night; a narrative printed in July 1863: marching in the clear light of the full moon", DOC, CONF, ['ev_moon', 'moon_news'], scenario=['S1', 'S2', 'S3'], note='the cloud hid the moon (the plan) against thin clouds (Everett) and the clear light of the full moon (a newspaper narrative, whose page is not held as text in this checkout)')
    r.el('plan note', 'Strategypage: the cloud largely hid the moon on Jul 1-2;', 'The cloud largely hid the moon on Jul 1-2', INF, CONF, ['ev_moon', 'proj_sky'], scenario=['S1', 'S2', 'S3'])
    r.el('plan note', 'Jacobs at 21:00: overcast', "Jacobs's record (second-hand): cirro-stratus covering the entire sky at 9 p.m.", INF, X, (), note="Jacobs' record is not in a held text")
    for sp in ('Jul 1 19:53', 'Moonrise (waning gibbous,', 'inferred', 'Rise computed; the cloud', 'ENV-Astro; ENV-Strategy;'):
        r.notclaimed(sp, NC_DUP)
    return r


def T1_191():
    r = R('T1-191', tags='SS')
    r.el('time', 'Jul 1 20:00', 'Just before dark on the evening of July 1 the corps, in camp near Manchester, received orders (Wright); the march resumed at about 9 p. m. (Wright, second report)', DOC, CONF, ['w_dark', 'w_9pm', 'mea_since9'], scenario=['S1', 'S2'])
    r.el('place', 'Manchester, MD', base=1, note=None)
    r.el('unit', 'VI Corps (Sedgwick)', base=5, note=None)
    r.el('action', 'Receives orders;', base=1, note=None)
    r.el('action', 'marches through the night (35 mi)', 'During the night, after crossing the Baltimore and Gettysburg pike, other orders; the corps arrived at Gettysburg about 4 p. m. after a march variously estimated at from 33 to 35 miles', DOC, SUP, ['w_change', 'w_arr'])
    return r


def T1_192():
    r = R('T1-192', tags='SS; EARTH-CR')
    recut(r, 'T1-192', 'h_head', ["Major-General Slocum arrived on the field", "functions had ceased, I transferred the command to him. The head of the Third Corps appeared in sight shortly afterward, on the"], 'hh')
    r.el('time', 'Jul 1 ≈20:00', 'Birney reached Gettysburg at 5.30 p. m.; Hancock: the head of the Third Corps appeared in sight shortly after Slocum took command; about 7 p. m. Slocum and Sickles arrived at the cemetery; Ward: about dark; Moore: a short time before sunset', DOC, CONF, ['b_530', 'hh', 'how_7', 'w_dark', 'm_sunset'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('place', 'Cemetery Ridge', 'The Third Corps by the Emmitsburg road toward Gettysburg (Moore); the Third Corps head (Hancock)', DOC, PART, ['m_sunset', 'hh'], note='Cemetery Ridge is not named in the passages')
    r.el('unit', 'III Corps (Birney’s division)', base=1)
    r.el('action', 'Arrives at dusk (III Corps ≈20:00)', 'Ward: the brigade arrived at Gettysburg about dark; Moore: a short time before sunset; Birney: 5.30 p. m.', DOC, CONF, ['w_dark', 'm_sunset', 'b_530'], scenario=['S1', 'S2', 'S3', 'S4'])
    r.el('plan note', 'SS “dusk”; Wikipedia Cemetery Ridge ≈20:00', base=7)
    return r


def T1_193():
    r = R('T1-193', tags='ENV-Astro')
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 1 20:05-21:33', 'Civil twilight ends 20:04:32 LMT and astronomical twilight 21:33:29 LMT', ['civil', 'astro'])
    comp(r, 'event', 'Civil twilight ends 20:05,', 'Civil twilight ends 20:04:32 LMT (project ephemeris)', ['civil', 'repo_tw'])
    comp(r, 'event', 'nautical 20:46,', 'Nautical twilight ends 20:45:44 LMT', ['naut', 'repo_tw'])
    comp(r, 'event', 'astronomical 21:33', 'Astronomical twilight ends 21:33:29 LMT', ['astro', 'repo_tw'])
    comp(r, 'plan note', 'Computed', 'The twilight times are computed by two methods', ['civil', 'repo_tw'])
    return r


def T1_194():
    r = R('T1-194', tags='A-Gaps')
    s_o = look(r, "the unit-by-unit occupation of Cemetery Ridge between 17:30 and 22:30", r"(cemetery ridge).{0,200}(occupied|took position|formed).{0,200}(night of the 1st|evening of the 1st|during the night)")
    r.el('time', 'Jul 1 17:30-22:30', 'By 5 p. m. Geary\'s line was on the extreme left; Ward about dark; Humphreys bivouacked at 1 a. m. on Jul 2; the II Corps bivouacked 3 miles in rear and arrived on the field on the morning of the 2d', DOC, SUP, ['g_5pm', 'w_dark', 'hum_1am', 'h_rear'])
    r.el('place', 'Cemetery Ridge', "Geary's line on the extreme left, two regiments on the hills south and east", DOC, PART, ['g_5pm', 'g_night'], note='Cemetery Ridge is not named in the passage')
    r.el('unit', 'Geary (XII Corps, ≈17:30), III Corps (≈20:00 or dusk), II Corps (≈22:30)', 'Geary by 5 p. m.; the III Corps (Ward) about dark; the II Corps on the field on the morning of the 2d (Gibbon) or bivouacked 3 miles in rear', DOC, CONF, ['g_5pm', 'w_dark', 'gib_morn', 'h_rear', 'h_7am'], scenario=['S1', 'S2'])
    r.el('event', 'Unit-by-unit occupation of Cemetery Ridge between these arrivals: not found', 'The unit-by-unit occupation of Cemetery Ridge between 17:30 and 22:30', DOC, PART, ['g_5pm', 'bax_works', 'w_dark', 'hum_1am', 'h_rear'], search=[s_o], note='arrivals of single units are stated (Geary, Baxter, Ward, Humphreys, the II Corps); the occupation unit by unit with minutes is not')
    r.notclaimed('Source: Hancock, Gibbon, Hays, Geary OR reports; Bachelder', NC_SRC)
    nc_tail(r, 'Hancock, Gibbon, Hays, Geary reports', NC_TABLE)
    return r


def T1_195():
    r = R('T1-195', tags='ENV-Astro')
    s_f = look(r, "fog or dew in the low ground along Plum Run, Rock Creek and Marsh Creek on the evening of Jul 1", r"(fog|mist).{0,100}(plum run|rock creek|marsh creek)")
    s_t = look(r, "the temperature at 21:00 on Jul 1", r"thermometer|fahrenheit|meteorolog")
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 1 21:00', 'Moon at 21:00 LMT on Jul 1: altitude 9.96 degrees, azimuth 125.11 degrees', ['moon21', 'repo_moon21'])
    comp(r, 'event', 'Moon altitude 10 deg, azimuth 125 (SE),', 'Moon altitude 9.96 degrees, azimuth 125.11 degrees at 21:00 LMT', ['moon21', 'repo_moon21'])
    r.el('event', 'mostly behind cloud;', 'The full moon was veiled by thin clouds that night (Everett); cirro-stratus over the entire sky at 9 p. m. (Jacobs\' record, second-hand)', DOC, CONF, ['ev_moon', 'proj_sky', 'moon_news'], scenario=['S1', 'S2', 'S3'], note='a newspaper narrative (the clear light of the full moon): its page is not held as text in this checkout')
    r.el('count', 'air 74 F;', 'The thermometer read 74 at 9 p. m.', INF, X, (), search=[s_t], note="Jacobs' record is not in a held text")
    r.el('event', 'ground fog or dew in low ground (Plum Run, Rock Creek, Marsh Creek)', 'Fog or dew in the low ground at 21:00 along Plum Run, Rock Creek and Marsh Creek; the morning of Jul 2 dawned with considerable fog near Gettysburg (McAllister)', DOC, PART, ['mca_fog'], search=[s_f], note='fog is stated for the morning of Jul 2, not for 21:00 of Jul 1')
    r.notclaimed('inferred', "the plan's tier mark of the row, printed a second time (a duplicate of the extraction); the tier rule is not changed by this record")
    r.el('plan note', 'Alt/az computed; fog inferred', 'The altitude and azimuth of the moon are computed; the fog is inferred', PP, 'computed', ['moon21', 'repo_moon21'])
    return r


def T1_196():
    r = R('T1-196', tags='ENV-Astro')
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    comp(r, 'time', 'Jul 1 22:00', 'Moon at 22:00 LMT on Jul 1', ['moon22', 'repo_moon22'])
    comp(r, 'event', 'Moon altitude 18.5 deg, azimuth 136 (SE)', 'Moon altitude 18.49 degrees, azimuth 136.23 degrees at 22:00 LMT', ['moon22', 'repo_moon22'])
    comp(r, 'plan note', 'Computed', 'The values are computed by two methods', ['moon22', 'repo_moon22'])
    return r


ROWS = [T1_183, T1_184, T1_185, T1_186, T1_187, T1_188, T1_189, T1_190, T1_191, T1_192, T1_193, T1_194, T1_195, T1_196]
