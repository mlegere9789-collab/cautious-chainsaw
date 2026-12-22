"""T2 series, batch 2 part a (T2-032 to T2-042)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T2_032():
    r = R('T2-032')
    r.notclaimed('none (open gap)', "the plan's note that no source tag was given")
    r.notclaimed('Source that would settle it: Compiler, diaries (Jacobs, Pierce, Wade), regimental histories.', "the plan's list of where to look; not a claim of this row")
    s_b = r.look('burials or civilian activity on the night of Jul 1 in the Official Records', r"(burial|burying|buried).{0,150}(night of the 1st|night of july 1|that night)|civilians?.{0,150}(night of the 1st|night of july 1)",
                 read="1 hit, read: a report of the 1st Texas (Work's) that its dead on that part of the field were buried the next day and that about 2 o'clock that night two regiments moved by the right (the night of Jul 2 to 3); no burials, campfires or civilians on the night of Jul 1")
    r.gap('time', 'Jul 1 night [NIGHT]', 'The night of Jul 1 to 2', tier=INF, note='the row is itself an open gap of the plan', search=[s_b])
    r.gap('place', 'Whole battlefield', 'The whole battlefield', tier=INF, search=[s_b])
    r.gap('unit', 'Burials, civilians, camp life', 'Burials, civilians and camp life', tier=INF, search=[s_b])
    r.gap('action', 'Detail of burials, campfires and civilian activity on the night of July 1-2: not found.', 'Burials, campfires and civilian activity on the night of Jul 1-2', tier=INF, search=[s_b], note="the plan's own statement 'not found'; the Compiler, the Jacobs, Pierce and Wade accounts are not held as text")
    return r


def T2_034():
    r = R('T2-034')
    r.notclaimed('none (open gap)', "the plan's note that no source tag was given")
    r.notclaimed('Source that would settle it: Buford and Gamble OR reports; Pleasonton report.', "the plan's list of where to look; not a claim of this row")
    r.cite_re('buf_night', 1, r"My division bivouacked that night on the left of our position, with pickets extending almost to Fairfield", expect='Buford')
    r.cite_re('buf_rel', 1, r"became engaged with the enemy.s sharpshoot.{0,30}ers on our left, and held its own until relieved by General Sickles. corps.{0,20}it moved to Taneytown, and bivouacked for the ni.{1,3}t", expect='Buford')
    r.cite_re('it_j2', 1, r"July 2\.. The Second, Fifth, and Sixth Corps.{0,500}Gamble.s and Devin.s brigades, of Buford.s cavalry division, marched from Gettysburg to Taneytown, and Merritt.s reserve brigade from Mechanicstown to Emmitsburg", expect='R007')
    r.cite_re('it_j3', 1, r"July 3\.. Gamble.s and Devin.s brigades, of Buford.s cavalry division, moved from Taneytown to Westminster; .{0,6}Merritt.s reserve brigade from Emmitsburg to the field of Gettysburg", expect='R007')
    r.cite_re('mer_d', 1, r"At this point the brigade was engaged for two days. picketing, scouting, and patrolling the roads through the mountains", expect='Merritt')
    r.cite_re('mer_3', 1, r"on the 3d instant, in compliance with orders received from corps headquarters, I marched with the brigade about 12 m. to attack the enemy.s right and rear", expect='Merritt')
    s_g = r.look("the night positions of Gamble's and Devin's brigades on Jul 1-2", r"(gamble|devin).{0,300}(bivouac|camp|encamp).{0,200}(night|1st)|(night|1st).{0,100}(bivouac|encamp).{0,200}(gamble|devin)",
                 read="5 hits, all read: Buford's report of the action at Upperville in June ('toward night I came back, and encamped', Gamble's command buried 18 of the enemy); the heading of Devin's report; Calef's report of Jul 1 (8 a. m., Gamble asks him to select his position); a dispatch of Jun 20 (Hampton's brigade camped at Salem); a dispatch of July 1863 from Manassas Gap (Gamble with his brigade at Chester Gap). None states the night position of Gamble's or Devin's brigade on Jul 1 to 2")
    r.el('time', 'Jul 1 night to Jul 2 [NIGHT]', 'Buford: the division bivouacked that night on the left of our position; on Jul 2 it held its own until relieved by Sickles\' corps and then moved to Taneytown and bivouacked for the night', DOC, SUP, ['buf_night', 'buf_rel'])
    r.el('place', 'Buford’s division (Gamble, Devin) and Merritt’s Reserve Brigade', "Gamble's and Devin's brigades of Buford's division marched from Gettysburg to Taneytown on Jul 2; Merritt's reserve brigade from Mechanicstown to Emmitsburg", DOC, SUP, ['it_j2'])
    r.el('unit', 'Union Cavalry Corps', "The reports are of the First Cavalry Division (Buford) and the Reserve Brigade (Merritt) of the Cavalry Corps", DOC, SUP, ['buf_night', 'mer_d'])
    r.el('action', 'Position of Buford’s brigades on the night of July 1-2: not found.', "Buford: the division bivouacked that night on the left of our position, pickets almost to Fairfield; the position of Gamble's and Devin's brigades each is not in a held report", DOC, PART, ['buf_night'], search=[s_g], note="the division's night is documented; the brigades' own positions are the part still open")
    r.el('action', 'Buford is later relieved on the left by Sickles’ corps;', "Buford: the division held its own on the left until relieved by General Sickles' corps, after which it moved to Taneytown", DOC, SUP, ['buf_rel'])
    r.el('action', 'Merritt’s whereabouts July 1-2 are a gap', "Merritt: two days of picketing, scouting and patrolling at Mechanicstown; on the 2d the brigade marched to Emmitsburg", DOC, PART, ['mer_d', 'it_j2'], note="the night of Jul 1 to 2 itself is not stated; Mechanicstown on Jun 29 to Jul 1 and Emmitsburg on the 2d are")
    r.el('action', '(Merritt leaves Emmitsburg noon July 3).', "Merritt: on the 3d, about 12 m., he marched with the brigade on the Gettysburg road (Itinerary: from Emmitsburg to the field of Gettysburg)", DOC, SUP, ['mer_3', 'it_j3'])
    return r


def T2_036():
    r = R('T2-036')
    r.notclaimed('none (open gap)', "the plan's note that no source tag was given")
    r.notclaimed('Source that would settle it: Hunt and Tyler OR reports.', "the plan's list of where to look; not a claim of this row")
    r.cite_re('it_res1', 1, r"Artillery .eserve \(Ransom.s and Fitzhugh.s brigades\) from Taneytown to near Gettysburg", expect='R007')
    r.cite_re('it_res2', 1, r"July 2\.. The Second, Fifth, and Sixth Corps.{0,200}and the Artillery Reserve, reached the field of Gettysburg", expect='R007')
    s_6 = r.look("106 guns of the Artillery Reserve", r"106 (guns|pieces)|one hundred and six (guns|pieces)")
    s_s = r.look('the Reserve camping on the Spangler farm on Jul 2', r"spangler", read="13 hits, read in the row T2-003: none states the Artillery Reserve's camp at the Spangler farm (the hits are the Emmitsburg farm bivouac of the 151st Pennsylvania, two lieutenants and a captain of the name, a signal message about wagons on the Chambersburg pike, Spangler's Mills in West Virginia and index entries)")
    s_n = r.look('the overnight batteries placed by Hunt on Jul 1 night', r"hunt.{0,300}(night of the 1st|that night|during the night).{0,200}(batter|artillery)|(night of the 1st|that night).{0,300}hunt.{0,200}(batter|guns)",
                 read="1 hit, read: a battery officer's report that Major McGilvery, of General Hunt's staff, ordered him to a position in an open field 1,200 yards to the rear and left (Jul 2); not the night of Jul 1")
    r.el('time', 'Jul 1 night [NIGHT]', 'Itinerary: on Jul 1 the Artillery Reserve (Ransom\'s and Fitzhugh\'s brigades) marched from Taneytown to near Gettysburg; on Jul 2 it reached the field', DOC, PART, ['it_res1', 'it_res2'], note='the Itinerary gives the day, not an hour')
    r.el('place', 'Union Artillery Reserve (position unknown)', 'The Artillery Reserve was near Gettysburg on Jul 1 and reached the field on Jul 2; its night position is not stated', DOC, PART, ['it_res1', 'it_res2'], note='the plan itself calls the position unknown')
    r.el('unit', 'Artillery Reserve (Tyler/Hunt);', 'The Artillery Reserve (Ransom\'s and Fitzhugh\'s brigades) marched from Taneytown to near Gettysburg', DOC, PART, ['it_res1'], note='the passage names the two brigades; Tyler and Hunt are the plan\'s names for the commanders')
    r.gap('count', '106 guns', 'The Artillery Reserve had 106 guns', search=[s_6], note='no held text gives 106')
    r.el('action', 'Arrival times and overnight batteries placed by Hunt: not found.', 'Hunt: Meade reached Gettysburg about 2 a. m. of the 2d; no report gives the arrival times of the Reserve or the batteries Hunt placed overnight', base=1, support=PART, search=[s_n])
    r.gap('plan note', 'Reserve is known to camp on the Spangler farm on July 2 (see below).', 'The Reserve camps on the Spangler farm on Jul 2', search=[s_s], note='rests on an NPS lead; no held text names the farm for the Reserve')
    return r


def T2_038():
    r = R('T2-038', tags='FREE')
    r.cite_re('l_marsh', 2, r"McLaws. division, however, reached Marsh Creek, 4 miles from Gettysburg, a little after dark", expect='R430')
    r.el('time', 'Jul 2 ~00:00 [NIGHT]', "Kershaw: going into camp at 12 p. m.; Longstreet: McLaws' division reached Marsh Creek a little after dark", DOC, CONF, ['k_camp', 'l_marsh'], scenario=['K', 'L'], note="two readings carried: about midnight (Kershaw's report) and a little after dark (Longstreet's report for the division); no default; see row T2-037")
    r.el('place', 'Within about 2 miles of Gettysburg', 'Kershaw: we marched to a point on the Gettysburg road, some 2 miles from that place; Longstreet: McLaws\' division reached Marsh Creek, 4 miles from Gettysburg', DOC, CONF, ['k_2mi', 'l_marsh'], scenario=['K', 'L'])
    r.el('unit', 'Kershaw’s brigade (McLaws)', 'Kershaw reports for his brigade, of McLaws\' division', DOC, SUP, ['k_2mi'])
    r.el('action', 'Halts near midnight.', 'Kershaw: going into camp at 12 p. m.', base=2)
    r.el('plan note', 'See previous row.', 'The conflict of the previous row (T2-037): about 2 miles and about midnight (Kershaw) against Marsh Creek, 4 miles, a little after dark (Longstreet)', DOC, CONF, ['k_2mi', 'k_camp', 'l_marsh'], scenario=['K', 'L'])
    return r


def T2_039():
    r = R('T2-039', tags='SS1; W-D1; OLLI; EPP')
    r.cite_re('how_gate', 1, r"On the morning of July 2, about 3 a. m., the commanding general, who had previously arrived, met me at the cemetery gate, questioned me about the preceding day, and rode with me over the position then held by our troops. I expressed my opinion strongly in favor of the position. The general replied that he was glad to hear me speak thus, for it was too late to leave it", expect='Howard')
    r.el('time', 'Jul 2 ~00:00-01:00 [NIGHT]', 'Meade: arriving there at 1 a. m. of the 2d; Hunt: Meade reached Gettysburg about 2 a. m.; Howard: about 3 a. m. the commanding general met me at the cemetery gate', DOC, CONF, ['m_1am', 'hu_2am', 'how_gate'], scenario=['A', 'B', 'C'],
         note="four values in the held reports and the plan (01:00, about 02:00, about 03:00 Howard, 04:00 EPP): the record's scenarios carry 01:00, 02:00 and 04:00; the 03:00 of Howard's report is not yet in its scenario list")
    r.el('place', 'Evergreen Cemetery gatehouse, Cemetery Hill', 'Howard: the commanding general met me at the cemetery gate', DOC, PART, ['how_gate'], note="the report says the cemetery gate; the word 'gatehouse' is not in the passage")
    r.el('unit', 'Meade and corps commanders', 'Meade met Howard (the Eleventh Corps) at the cemetery gate and rode over the position with him', DOC, PART, ['how_gate'], note='one corps commander is named in the passage; the others are not')
    r.el('action', 'Meade arrives after midnight,', 'Meade: at 10 p. m. of the 1st I broke up my headquarters and proceeded to the field, arriving there at 1 a. m. of the 2d', base=1)
    r.el('action', 'confers with commanders; they agree the ground is good for defense', "Howard: I expressed my opinion strongly in favor of the position; the general replied that he was glad to hear me speak thus", DOC, PART, ['how_gate'], note="Howard speaks for himself; an agreement of several commanders is not stated")
    r.el('action', 'and Meade says it is too late to leave it.', "Howard: the general replied that it was too late to leave it", DOC, SUP, ['how_gate'])
    r.el('plan note', 'EPP puts Meade at Cemetery Hill at 04:00.', 'EPP values the arrival at 04:00; the held reports give 1 a. m., about 2 a. m. and about 3 a. m.', DOC, CONF, ['m_1am', 'hu_2am', 'how_gate'], scenario=['C'])
    r.el('plan note', 'Animation rule (inferred, no source): arrival about 01:00 plus a separate pre-dawn inspection of the lines.', 'Meade: so soon as it was light, I proceeded to inspect the position', DOC, PART, ['m_light'], note="the inspection 'as soon as it was light' is stated; the animation rule's separate pre-dawn inspection is the plan's inference")
    return r


def T2_040():
    r = R('T2-040', tags='EPP')
    r.notclaimed('(single weak source)', "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)")
    r.cite_re('h_east', 1, r"bivouacking at 1 a. m. on July 2 about 1 mile from Gettysburg and eastward of the .{0,14}road", expect='R158')
    r.el('time', 'Jul 2 ~00:00 (night) [NIGHT]', 'Humphreys: bivouacking at 1 a. m. on July 2; EPP: about midnight', DOC, CONF, ['h_east'], scenario=['A', 'B', 'C'], note='about 00:00 (EPP), 01:00 (Humphreys) or about 02:00 (the other row): carried as scenarios')
    r.el('place', 'Cemetery Ridge', 'Humphreys: bivouacking about 1 mile from Gettysburg and eastward of the Emmitsburg road; at an early hour of the morning the division was massed facing the Emmitsburg road near the crest of the ridge running from the cemetery', DOC, PART, ['h_east'], note="the bivouac is east of the Emmitsburg road, the ridge crest follows in the morning")
    r.el('unit', 'Humphreys’s division (III Corps)', 'Humphreys reports for his division', DOC, SUP, ['h_east'])
    r.el('action', 'EPP says it arrives about midnight.', "Humphreys: the division reached its bivouac at 1 a. m. on July 2 (EPP's about midnight is not in his report)", DOC, CONF, ['h_east'], scenario=['A', 'B', 'C'])
    r.el('plan note', 'NON-DEFAULT value. Conflict with the 02:00 row (T1-222, SS1). Both stated; B.2.5 default is 02:00.', 'Two values are stated, about 00:00 and 02:00; the plan records a default of 02:00 in B.2.5 (not a decision of the owner)', DOC, CONF, ['h_east'], scenario=['A', 'B', 'C'], note='no default is adopted here')
    return r


def T2_041():
    r = R('T2-041', tags='EPP')
    r.notclaimed('(single weak source)', "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)")
    r.el('time', 'Jul 2 ~01:00 [NIGHT]', 'Longstreet: Hood\'s division got within nearly the same distance of the town about 12 o\'clock at night', DOC, CONF, ['l_hood'], scenario=['A', 'B'], note='about 01:00 (EPP) or about midnight (Longstreet): two scenarios')
    r.el('place', 'Marsh Creek', "Longstreet: McLaws' division reached Marsh Creek, 4 miles from Gettysburg; Hood's division got within nearly the same distance of the town", DOC, PART, ['l_hood'], note="Hood's division is placed by the distance, not by the creek's name")
    r.el('unit', 'Hood’s division', 'Longstreet reports for Hood\'s division', DOC, SUP, ['l_hood'])
    r.el('action', 'Halts.', 'Hood\'s division got within nearly the same distance of the town about 12 o\'clock at night', base=1, support=PART, note='the passage says it got within that distance; a halt is implied')
    return r


def T2_042():
    r = R('T2-042', tags='SS1')
    r.cite_re('h_east', 1, r"bivouacking at 1 a. m. on July 2 about 1 mile from Gettysburg and eastward of the .{0,14}road", expect='R158')
    r.cite_re('h_back', 1, r"I accordingly retraced my steps, and marched by the route I have heretofore indicated", expect='R158')
    r.el('time', 'Jul 2 ~02:00 [NIGHT]', 'Humphreys: bivouacking at 1 a. m. on July 2 (the seed gives about 02:00)', DOC, CONF, ['h_east'], scenario=['A', 'B'], note="the seed's about 02:00 differs from the division commander's own 1 a. m.")
    r.el('place', 'Cemetery Ridge, Union left', 'Humphreys: bivouacking about 1 mile from Gettysburg and eastward of the Emmitsburg road', DOC, PART, ['h_east'])
    r.el('unit', 'Humphreys’s division joins Sickles', 'Humphreys reports for his division of the Third Corps (Sickles)', DOC, PART, ['h_east'], note="the passage places the division at its bivouac; the joining of Sickles is not stated in it")
    r.el('action', 'Reaches Sickles after backtracking from the Black Horse Tavern road.', 'Humphreys: upon approaching the Black Horse Tavern I found myself in the immediate vicinity of the enemy; I accordingly retraced my steps and marched by the route heretofore indicated', DOC, PART, ['h_back', 'h_east'], note="the retracing and the bivouac are stated; 'reaches Sickles' is not")
    r.el('plan note', 'See 00:00 row.', 'The conflict of the 00:00 row (T2-040): about midnight, about 01:00 and about 02:00', DOC, CONF, ['h_east'], scenario=['A', 'B'])
    return r


ROWS = [T2_032, T2_034, T2_036, T2_038, T2_039, T2_040, T2_041, T2_042]
