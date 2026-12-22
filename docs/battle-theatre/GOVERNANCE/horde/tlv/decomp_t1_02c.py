"""T1 series, batch 2 part c: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_NEXTDAY = "the heading line of the next day's table, which the extraction ran into this row; it is the claim of the next day's own row, not of this row"
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_LABEL = "the plan's label of the place or actor of an environment row, not a claim"


def T1_056():
    r = R('T1-056', tags='OR-Rodes; OR-Ramseur')
    r.el('time', 'Jun 30', base=1, note=None)
    r.el('place', 'Carlisle to Heidlersburg via Petersburg', base=1, note=None)
    r.el('unit', 'Rodes’ division', base=2)
    r.el('unit', '(Ramseur marching in rear of the train)', "Ramseur's brigade acted as guard in rear of the division train on the march from Heidlersburg (Rodes; on Jul 1)", DOC, PART, ['ramseur_rear'], note='the held passage puts the rear guard on the march of Jul 1; none for Jun 30')
    r.el('action', 'Marches at least 22 mi', base=1, note=None)
    borrow(r, 'T1-033', 'rodes30')
    r.el('action', 'toward Cashtown/main army;', 'On the 30th, having received orders to move toward the balance of the army, then supposed to be at or near Cashtown, the division set out (Rodes)', DOC, SUP, ['rodes30'])
    r.el('action', 'bivouacs at Heidlersburg', base=2)
    return r


def T1_057():
    r = R('T1-057', tags='A-Gaps')
    recut(r, 'T1-057', 'early_dl', ['at daylight on the morning of the 30th, I put my whole command in motion', 'the direction of Heidlersburg'], 'dl')
    r.el('time', 'Jun 30', 'At daylight on the morning of the 30th Early put his whole command in motion', DOC, SUP, ['dl'])
    r.el('place', 'York to Heidlersburg area', 'Early marched from York, in the direction of Heidlersburg, and encamped about 3 miles from Heidlersburg', DOC, SUP, ['dl', 'early_camp'])
    r.el('unit', 'Early’s division', "Early's whole command", DOC, SUP, ['dl'])
    r.el('action', 'Moves toward Gettysburg', 'Early moved in the direction of Heidlersburg; the general orders of Lee were to concentrate at or near Cashtown', DOC, PART, ['dl', 'early_camp'], note="the report gives the direction of Heidlersburg; Gettysburg is the destination of the next day's march")
    r.el('plan note', 'Early’s own OR not read;', "Early's own report (OR27-2) is read: his column in motion at daylight, camp about 3 miles from Heidlersburg", DOC, SUP, ['dl', 'early_camp'])
    r.el('plan note', 'Heidlersburg for Early not confirmed in extracts', "Early's camp: about 3 miles from Heidlersburg (Early); Ewell: on the night of Jun 30 Early was 3 miles off on the road to Berlin", DOC, SUP, ['early_camp', 'ewell_night'])
    return r


def T1_058():
    r = R('T1-058', tags='OR-Heth; OR-Hill; W-GC')
    r.el('time', 'Jun 30 evening', base=1, note=None)
    r.el('place', 'Cashtown', base=1, note=None)
    r.el('unit', 'A.P. Hill; Heth; Pettigrew', "Hill's corps; Heth's division; Pettigrew's brigade", DOC, SUP, ['heth_eve', 'heth_pett', 'hill_pc'])
    r.el('action', 'Hill arrives,', base=1, note=None)
    r.el('action', 'receives Pettigrew’s report;', "Hill's report: Heth reported that Pettigrew had encountered the enemy at Gettysburg (principally cavalry), force not determined", DOC, SUP, ['hill_pc'])
    r.el('action', 'Hill and Heth doubt a serious Union force;', "Heth 1877: Hill on the evening of Jun 30 judged that the only force at Gettysburg was cavalry, probably a detachment of observation", INF, SUP, ['heth77_hill'], note='one witness of 1877 (a later account)')
    r.el('action', 'plan reconnaissance for next morning', 'Hill intended to advance the next morning and discover what was in his front', DOC, SUP, ['hill_int'])
    r.el('plan note', 'Hill’s OR: Pettigrew reported “mostly cavalry”', base=3, note="Hill's report says 'principally cavalry', not 'mostly'")
    return r


def T1_059():
    r = R('T1-059', tags='OR-Hill')
    r.el('time', 'Jun 30', 'Pender\'s division followed on the morning of the 30th (Hill)', DOC, SUP, ['hill_30'])
    r.el('place', 'Cashtown', 'On the 29th Hill moved Heth\'s division to Cashtown, following on the morning of the 30th with the division of Pender', DOC, SUP, ['hill_29', 'hill_30'])
    r.el('unit', 'Pender’s division', base=2)
    r.el('action', 'Follows Heth to Cashtown;', 'Heth moved to Cashtown on the 29th; Pender followed on the morning of the 30th', DOC, SUP, ['hill_29', 'hill_30'])
    r.el('action', 'Anderson ordered to march the same way the morning of Jul 1', base=3)
    return r


def T1_060():
    r = R('T1-060', tags='W-GC')
    s_h = look(r, "the hour and text of Lee's order of Jun 30", r"(lee|commanding general).{0,200}(30th|june 30).{0,200}(o.?clock|a\. ?m\.|p\. ?m\.)", read=None)
    r.el('time', 'Jun 30 evening', 'Ewell received the commanding general\'s orders to proceed to Cashtown or Gettysburg on the night of Jun 30 at Heidlersburg', DOC, PART, ['ewell_rec'], search=[s_h], note='the hour at which Lee issued the order and its text are not stated')
    r.el('place', 'Cashtown', 'Hill\'s corps was ordered toward Cashtown; Ewell was directed to join the army at Cashtown or Gettysburg', DOC, SUP, ['lee_ord', 'lee_ewell'])
    r.el('unit', 'Lee', 'Lee decided to concentrate the army east of the mountains', DOC, SUP, ['lee_conc'])
    r.el('action', 'Orders concentration around Cashtown', "The object, as told to Early, was to concentrate the corps at or near Cashtown; Ewell received the commanding general's orders", DOC, SUP, ['early_obj', 'ewell_rec', 'lee_ord'])
    return r


def T1_061():
    r = R('T1-061', tags='PC-ECW; PC-buff; W-GC')
    r.el('time', 'Jun 30 NIGHT', 'The circular was written late on the night of Jun 30 and was to reach corps commanders early on Jul 1 (Meade); it is headed Taneytown, July 1, 1863 and Meade\'s report dates the plan Wednesday, July 1', DOC, CONF, ['meade13', 'circ_head', 'meade_rep'], scenario=['S1', 'S2'])
    r.el('place', 'Taneytown', 'The document is headed Taneytown, July 1, 1863', DOC, SUP, ['circ_head'])
    r.el('unit', 'Meade', "Meade's circular; Meade's report", DOC, SUP, ['circ_head', 'meade_rep'])
    r.el('action', 'Issues the Pipe Creek Circular', 'Meade issued the circular: written late on the night of Jun 30 for the corps commanders (Meade); a memorandum of Jul 1 speaks of the circular of this date just sent', DOC, SUP, ['meade13', 'wms_a'])
    r.el('action', '(defensive line from Middleburg to Manchester MD,', base=1)
    r.el('action', '≈20 mi;', 'The line was about 20 miles long', INF, X, (), note='the line from Middleburg to Manchester: no held text gives its length')
    r.el('action', 'HQ at Frizellburg;', base=4)
    r.el('action', 'train behind Westminster;', base=3)
    r.el('action', 'II Corps in reserve)', base=2)
    r.el('plan note', 'Text says written late Jun 30;', base=6)
    r.el('plan note', 'document headed Taneytown, Jul 1;', base=5)
    r.el('plan note', 'Williams correction memo dated Jul 1', base=7)
    return r


def T1_062():
    r = R('T1-062', tags='ART-Calef')
    recut(r, 'T1-062', 'cal_600', ['about 600 yards', 'front of the one held during the night'], 'c600')
    r.cite_re('cal_six', 1, r"Calef's horse battery \(A, Second United States, six 3-inch\)")
    s_h = look(r, "a hollow as the night site of Calef's battery", r"calef.{0,300}hollow|hollow.{0,200}calef")
    r.el('time', 'Jun 30 NIGHT (≈20:00-22:00)', "Calef marched through Emmitsburg to Gettysburg on Jun 30 and went into position; the position of Jul 1 was about 600 yards in front of the one held during the night", DOC, PART, ['cal_pos', 'c600'], note='the night of Jun 30 is stated; the hours 20:00-22:00 are not')
    r.el('place', 'West of Gettysburg, in a hollow', 'Position just outside of town on the Carlisle road; cavalry pickets about a mile and a half out; Hill\'s corps reported about 3 miles from town', DOC, PART, ['cal_pos', 'cal_carlisle', 'cal_pick', 'cal_hill3'], search=[s_h], note="the report says the Carlisle road just outside the town; 'west' and 'in a hollow' are not stated")
    r.el('unit', 'Calef’s Battery A, 2nd US', 'Battery attached to Gamble\'s brigade of Buford\'s division; Tidball\'s battery listed with Gamble\'s command', DOC, SUP, ['gam_batt', 'cal_pos'])
    r.el('unit', '(six 3-inch rifles;', "Calef's horse battery (A, Second United States, six 3-inch)", DOC, SUP, ['cal_six'])
    r.el('unit', 'horse artillery, Tidball’s brigade)', "Calef's horse battery; Tidball's battery, Second U. S. Artillery, with Gamble's command", DOC, SUP, ['cal_six', 'gam_batt'])
    r.el('action', 'Spends the night in a hollow before the Jul 1 deployment', 'The battery held a position during the night of Jun 30, and the Jul 1 position was about 600 yards in front of it', DOC, PART, ['cal_pos', 'c600'], search=[s_h], note="a hollow is not stated")
    r.gap('plan note', 'Source is a forum thread summarizing the battery history; “hollow” site not identified', 'The site of the hollow of the night position', search=[s_h], note="the report of the battery gives the Carlisle road just outside the town; no held text names a hollow")
    return r


def T1_063():
    r = R('T1-063', tags='W-McP')
    recut(r, 'T1-063', 'jac_buf63', ['6,000 Federal cavalry, under General Buford, arrived, passing through Washington street to', "pherson's farm, where they encamped"], 'jbuf')
    r.el('time', 'Jun 30 NIGHT', "Devin's brigade marched from Emmitsburg to Gettysburg on Jun 30 and encamped (Devin); Gamble's brigade was in camp at the seminary building on the morning of Jul 1", DOC, SUP, ['dev_camp', 'gam_camp'])
    r.el('place', 'About 400 yd east of McPherson Ridge', "Doubleday: the ridge to which Wadsworth's division moved lay about 400 yards west of the seminary; Gamble's brigade camped in the valley between McPherson Ridge and Seminary Ridge", INF, SUP, ['dbl_400', 'gam_camp', 'bev_camp63'], note='the 400 yards is derived from two statements')
    r.el('unit', 'Buford’s cavalry', "Gamble's brigade south of the railroad and Devin's brigade to the north, posting videttes", DOC, SUP, ['me_gam63', 'me_dev63', 'bates_dep63'])
    r.el('action', 'Camp described as about 400 yd east of the ridge', base=5)
    r.el('plan note', 'Single source', "Two statements (Gamble: camp at the seminary; Doubleday: the ridge 400 yards west of the seminary) and Jacobs, who puts Buford's cavalry as far out as McPherson's farm", INF, CONF, ['gam_camp', 'dbl_400', 'jbuf'], scenario=['S1', 'S2'])
    return r


def T1_064():
    r = R('T1-064', tags='OR-Heth')
    borrow(r, 'T1-047', 'jones_picket')
    r.el('time', 'Jun 30 NIGHT', "Hill reached Cashtown on the evening of the 30th (Heth); on the night of Jun 30 Pettigrew's brigade was on picket on the turnpike half way between Cashtown and Gettysburg (Jones)", DOC, PART, ['heth_eve', 'jones_picket'], note="the night of Jun 30: the brigade of Pettigrew was out on the pike, not at Cashtown")
    r.el('place', 'Cashtown', base=1, note=None)
    r.el('unit', 'Heth’s division', base=1, note=None)
    r.el('action', 'Camped at Cashtown', "The division reached Cashtown on Jun 29 (Heth; Hill); Pettigrew returned to Cashtown on Jun 30; Pettigrew's brigade was on picket half way between Cashtown and Gettysburg that night (Jones)", DOC, PART, ['heth_arr', 'hill_29c', 'heth_ret', 'jones_picket'],
         note="the division is at Cashtown by the reports; the brigade of Pettigrew spent the night on picket on the pike (Maj. J. Jones, commanding the brigade)")
    r.el('action', '(Pettigrew back,', base=2)
    r.el('action', 'Hill arrives in the evening)', base=3)
    return r


def T1_065():
    r = R('T1-065', tags='CAV-Stuart-W; CAV-ABT')
    s_t = look(r, "an arrival at Dover at 02:00", r"dover.{0,200}(2 a\. ?m|two o.?clock)|(2 a\. ?m|two o.?clock).{0,200}dover")
    s_m = look(r, "a march of 20 miles to Dover", r"(20|twenty) miles.{0,100}dover|dover.{0,100}(20|twenty) miles")
    r.el('time', 'Jun 30 NIGHT', 'The march was continued during the night of Jun 30 (Stuart)', DOC, SUP, ['stu_night'])
    r.el('place', 'Dover, PA', base=2)
    r.el('unit', 'Stuart’s brigades', base=1)
    r.gap('count', '20-mile', 'The night march was about 20 miles', search=[s_m], note="Stuart's report gives the detour by Jefferson and the night march; no distance")
    r.el('action', 'night march to Dover', base=1)
    r.gap('time', '(arrives 02:00', 'Stuart arrived at Dover at about 02:00', search=[s_t], note='the reports say the morning of Jul 1')
    r.el('time', 'or morning of Jul 1)', 'Stuart reached Dover on the morning of Jul 1', DOC, SUP, ['stu_dover', 'alex_dover', 'meade_dover'])
    return r


def T1_066():
    r = R('T1-066', tags='A-Gaps')
    r.el('time', 'Jun 30 NIGHT', 'On Jun 30 the Third Corps reached Bridgeport (Carr\'s brigade bivouacked at 6.30 p. m.), the Fifth Corps Union Mills (headquarters there at 6.30 p. m.), the 3rd Division of the II Corps changed camp to the north side of Uniontown', DOC, SUP, ['carr_br', 'v_hq', 'hays_un'])
    r.el('place', 'III Corps (Bridgeport/Emmitsburg area),', base=1)
    r.el('place', 'V Corps (Union Mills),', base=3)
    r.el('place', 'II Corps (Uniontown arrival)', base=4, note="the II Corps halted for the night of Jun 29 a mile beyond Uniontown (Hancock) and changed camp on Jun 30; 'arrival' is not the day of Jun 30")
    r.el('unit', 'III, V, II Corps', 'The Third, Fifth and Second Corps', DOC, SUP, ['it_iii', 'it_v', 'hays_un'])
    r.el('event', 'Positions not confirmed in sources read', 'The corps positions of Jun 30: III at Bridgeport (Itinerary; Carr), V at Union Mills (Itinerary; Sykes), II at Uniontown (Hays); brigade and regiment positions inside the camps are not stated', DOC, PART, ['it_iii', 'carr_br', 'it_v', 'syk_um', 'hays_un'])
    r.notclaimed('OR vol. 27 pt. 1; Coddington', NC_SRC)
    return r


def T1_067():
    r = R('T1-067', tags='PSL; ENV-Gaps')
    s_c = look(r, "campfires, cooking and civilians in the camps of the night of Jun 30", r"(camp.?fires?|cooking).{0,120}(night of (the )?30th|june 30)|(night of (the )?30th).{0,120}(camp.?fires?|cooking)")
    r.el('time', 'Jun 30 NIGHT', 'The night of Jun 30: the First Corps near Marsh Run (Howard), Gamble\'s brigade in camp, Rodes with Ewell at Heidlersburg (Ewell)', DOC, SUP, ['how_jun30', 'bev_camp', 'ewl_a'])
    r.el('place', 'Buford’s camp,', base=1)
    borrow(r, 'T1-062', 'cal_pos')
    r.el('place', 'Calef’s hollow,', 'The position of Calef\'s battery: marched through Emmitsburg to Gettysburg and went into position just outside of town', DOC, PART, ['cal_pos'], note="a hollow is in no held text (see T1-062)")
    r.el('place', 'Cashtown,', "Heth's division reached Cashtown; Hill reached Cashtown on the evening of the 30th", DOC, SUP, ['heth_cash67'])
    r.el('place', 'Heidlersburg,', base=8)
    r.el('place', 'Emmitsburg,', base=4)
    r.el('place', 'Marsh Creek bivouacs', base=4)
    r.el('unit', 'All units listed above', 'The units listed: Gamble\'s and Devin\'s brigades, the First Corps, Rodes\' division and Early, Heth\'s division', DOC, PART, ['bev_camp', 'how_jun30', 'ewl_a', 'heth_cash67'], note='Calef\'s battery and the units of the Eleventh Corps are in the conflict of the next element')
    r.gap('event', 'Campfires, cooking,', 'Campfires and cooking in the camps of the night of Jun 30', search=[s_c])
    r.el('event', 'picket posts,', base=2)
    r.gap('event', 'civilians: not documented in notes;', 'The civilians in or near the camps on the night of Jun 30', search=[s_c])
    r.el('event', 'Jacobs’ sky/moon visibility for the night of Jun 30 not found', 'The stars came out and the moon shed her soft radiance (Illinois monument volume, 1892)', INF, PART, ['bev_moon'], note='one recollection of 1891 (one witness); Jacobs\' own sky and moon readings are not found')
    r.notclaimed('Soldier diaries in the primary-source library; Jacobs’ original table (National Archives / NOAA)', NC_SRC)
    nc_tail(r, 'Wednesday July 1,', NC_NEXTDAY)
    return r


def T1_068():
    r = R('T1-068', tags='ENV-Astro; ENV-Strategy')
    s_c = look(r, "cloud over the moon of the night of Jun 30 to Jul 1", r"(cloud|clouded|overcast).{0,120}(moon)|(moon).{0,120}(cloud|clouded|overcast)")
    s_j = look(r, "Jacobs on the cloud of Jul 1", r"cloud|overcast", names=['jacobs'])
    r.el('time', 'Jul 1 01:37', 'Full moon 1863-07-01 06:46:04 UT = 01:37:09 LMT', PP, 'computed', ['ph_full'])
    r.notclaimed('Sky', NC_LABEL)
    r.notclaimed('Environment', NC_LABEL)
    r.el('event', 'Full moon (06:46 UT);', "The American Ephemeris for 1863 (Phases of the Moon, Greenwich mean time): Full Moon at 18h 46m of the 30th of June (astronomical reckoning from noon = Jul 1, 06:46)", DOC, SUP, ['eph_head', 'eph_full'])
    r.el('event', 'moon about 99-100% lit,', 'Illuminated fraction 99.89 to 99.94 percent between 21:00 LMT Jun 30 and 04:00 LMT Jul 1', PP, 'computed', ['ph_lit'])
    r.el('event', 'moonrise about 19:10 Jun 30 (not computed; approximate),', 'Moonrise on Jun 30 at 19:01:18 LMT (not 19:10)', PP, 'computed', ['ph_rise', 'repo_ph'], note='the plan\'s 19:10 is an approximation; the computed value is 19:01')
    r.el('event', 'moonset 04:59', 'Moonset on Jul 1 at 04:59:05 LMT', PP, 'computed', ['ph_set', 'repo_ph'])
    r.el('plan note', 'Full-moon time documented (Moonblink;', 'The full moon of Jun 30 1863, 18h 46m: American Ephemeris for 1863', DOC, SUP, ['eph_head', 'eph_full'])
    r.el('plan note', 'computed value matches within 1 min);', 'The computed full moon matches the ephemeris within 1 minute', PP, 'computed', ['ph_full', 'eph_full'])
    r.el('plan note', 'rise/set computed in notes, not independently checked;', 'Moonrise 19:01:18 and moonset 04:59:05 LMT computed; the project ephemeris gives 19:01.30 and 04:59.09', PP, 'computed', ['ph_rise', 'ph_set', 'repo_ph'])
    r.gap('plan note', 'whether clouds hid the moon Jun 30-Jul 1 is not documented (Jacobs: Jul 1 “very cloudy” all day)', 'Whether clouds hid the moon on Jun 30 to Jul 1; Jacobs: Jul 1 very cloudy all day', search=[s_c, s_j])
    return r


def T1_069():
    r = R('T1-069', tags='CAV-Stuart-W; CAV-')
    s_h = look(r, "the taking of 1,000 or more horses at Dover", r"(1,000|thousand).{0,80}horses.{0,100}dover|dover.{0,200}(1,000|thousand) horses")
    s_p = look(r, "prisoners paroled at Dover", r"(prisoners|paroled).{0,120}dover|dover.{0,120}(prisoners|paroled)")
    r.el('time', 'Jul 1 ≈02:00 or morning', 'Stuart arrived at Dover on the morning of Jul 1; no hour of 02:00 is given', DOC, PART, ['stu_dover', 'alex_dover'])
    r.el('place', 'Dover, PA', base=1, note=None)
    r.el('unit', 'Stuart’s cavalry', base=1, note=None)
    r.el('action', 'Arrives after the night march;', base=1, note=None)
    r.el('action', 'paroles 200+', 'Stuart paroled nearly all of his prisoners at Brookeville that night; he carried about 400 prisoners accumulated since Cooksville into the night march', DOC, PART, ['stu_parole', 'stu_400'], search=[s_p], note='the paroling is stated at Brookeville, not Dover; the counts differ from 200')
    r.gap('action', 'Hanover prisoners and takes 1,000+ horses', 'Hanover prisoners were paroled and Stuart took 1,000 or more horses at Dover', search=[s_h, s_p], note="Stuart's report gives prisoners carried and paroled at Brookeville; the Tribune despatch of Columbia gives the condition of the horses at Dover")
    r.el('plan note', '02:00 vs “morning”', 'Stuart reached Dover on the morning of Jul 1 (no source gives 02:00)', DOC, PART, ['stu_dover', 'alex_dover'])
    return r


ROWS = [T1_056, T1_057, T1_058, T1_059, T1_060, T1_061, T1_062, T1_063, T1_064, T1_065, T1_066, T1_067, T1_068, T1_069]
