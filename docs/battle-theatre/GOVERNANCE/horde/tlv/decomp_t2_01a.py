"""T2 series, batch 1 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS). Spans are copied from the printed row; each element is read against the held text."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict'


def T2_001():
    r = R('T2-001', tags='SS1')
    r.cite_re('buf_ch', 1, r"went to Cemetery Hill for observation.{1,6}While there.{1,6}General Hancock arrived, and in a few moments he made superb disposition", expect='Buford')
    s_ev = r.look("Hancock telling Doubleday to send every man", r"hancock.{0,250}every (man|available man)|every (man|available man).{0,250}hancock",
                  read="no hit in the held text")
    s_16 = r.look("O. Smith's brigade strength 1,600 or sixteen hundred", r"(1,?600|sixteen hundred).{0,200}(smith|steinwehr|brigade)|(smith|steinwehr).{0,200}(1,?600|sixteen hundred)",
                  read="4 hits, all read: Hooker, 6 Jun: Jones's cavalry brigade numbering 1,600; Kilpatrick and Custer: 1,600 prisoners taken on Jul 4 to 5; the Quartermaster-General, 6 Jul: sixteen hundred horses. None concerns O. Smith's brigade")
    r.el('time', 'Jul 1 ~16:00', 'Hancock arrived about 15:00 (his report), at 4 p. m. (Howard), or about 16:25 (his dispatch: an hour since); the held reports differ', DOC, CONF, ['h_3pm', 'how_4pm', 'h_hour'], scenario=['S1', 'S2', 'S3', 'S4'], note='four selectable arrival values are carried; no default (delegated decision C-039 bounds the window 15:00-16:00 and keeps S3)')
    r.el('place', 'Cemetery Hill', 'Buford went to Cemetery Hill for observation; while he was there General Hancock arrived and in a few moments made superb disposition', DOC, SUP, ['buf_ch'])
    r.el('unit', 'Hancock (II Corps commander, no troops of his own)', "Meade's order directs Hancock to turn over the command of the Second Corps to General Gibbon and proceed to the front", base=1)
    r.el('unit', 'Doubleday (I Corps)', 'Doubleday reports that Hancock directed him to send a force to support a battery on a lower range of hills about 100 yards east; he sent the remainder of Wadsworth\'s division', base=6)
    r.el('unit', 'O. Smith’s brigade (XI Corps,', 'Orland Smith formed his brigade in mass in rear of Cemetery Hill and advanced through the cemetery to the front of the hill', base=7)
    r.gap('count', 'about 1,600 fresh)', 'O. Smith\'s brigade numbered about 1,600 fresh men', note='Smith reports the brigade arrived with full ranks, no figure; the 1,600 is the Stone Sentinels page the plan cites (a secondary page, not a source)', search=[s_16])
    r.el('action', 'Hancock takes command of the field under Meade’s written orders,', "Meade's order of 1.10 p. m. directs Hancock to assume command of the corps there assembled; Hancock: at 3 p. m. I arrived at Gettysburg and assumed the command", DOC, SUP, ['but_order', 'h_3pm'], note='the hour is carried in the time element')
    r.el('action', 'directs I Corps to hold Culp’s Hill', "Hancock placed Wadsworth's division and a battery on the eminence just across the turnpike (Hancock); Hancock directed Doubleday to support a battery on the hills 100 yards east (Doubleday); Hunt (1887) names Culp's Hill", DOC, PART,
         ['h_wads', 'd_hanc', 'bl_hanc2', 'bl_hanc3'], note="the two reports of 1863 do not name Culp's Hill; the name rests on one memoir written in 1887 (a single witness, not documented)")
    r.gap('action', 'and tells Doubleday to send every man.', 'Hancock tells Doubleday to send every man', note='Doubleday reports that Hancock directed him to send a force to the hills east; no text has the words "every man"', search=[s_ev])
    r.el('plan note', 'Overlaps B.2.1. Hancock arrival values 15:00 / before 16:00 / 16:00 / 16:30 are carried in B.2.5.', 'Hancock arrival: 3 p. m. (his report), 4 p. m. (Howard), an hour before the 5.25 dispatch (his dispatch)', DOC, CONF, ['h_3pm', 'how_4pm', 'h_hour'], scenario=['S1', 'S2', 'S3', 'S4'])
    return r


def T2_002():
    r = R('T2-002', tags='SS1')
    r.el('time', 'Jul 1 ~16:00', 'On the afternoon of July 1 Grover joined the brigade at Gettysburg', DOC, PART, ['g_join'], note='the report says the afternoon of Jul 1; no hour')
    r.el('place', 'Culp’s Hill, I Corps right', 'By command of General Wadsworth the regiment took up a position on the hill east of Gettysburg, then the extreme right of the line; Hunt (1887) leads the regiment to Culp\'s Hill', DOC, PART, ['g_pos', 'bl_hanc1'], note="the report of 1863 says the hill east of Gettysburg and does not name Culp's Hill; the name is Hunt's of 1887 (a single memoir)")
    r.el('unit', '7th Indiana (Col. Grover,', 'Grover reports for his regiment, the 7th Indiana, and joined the brigade at Gettysburg', base=1)
    r.el('count', '400+ men;', 'The regiment numbered 400 and more men (seed) against nearly five hundred (Hunt, 1887)', INF, CONF, ['bl_7th'], scenario=['S1', 'S2'], note='no figure in Grover\'s report; the only held figure is a memoir of 1887 (one witness): two values carried, none chosen')
    r.el('action', 'had left its guard post at Emmitsburg)', 'The regiment had been previously detached at Emmitsburg by order of General Reynolds', base=1)
    r.el('action', 'Joins the I Corps right flank on Culp’s Hill.', 'The regiment took up a position on the hill east of Gettysburg, the extreme right of the line, and began a temporary breastwork at once', base=2, support=PART, note="the report says the hill east of Gettysburg, not Culp's Hill by name")
    return r


def T2_003():
    r = R('T2-003', tags='HN-SPG; TRE')
    s_o = r.look('the Spangler farm hospital in OR27', r"spangler", read="13 hits, all read: George Spangler's farm 6 miles from Emmitsburg and from Gettysburg as the bivouac of the 151st Pennsylvania before its march on the morning of Jul 1 (a different place); Lieutenant J. W. Spangler, a cavalry quartermaster; a signal-station message of Jul 2 from Round Top reporting wagons moving on the Chambersburg pike 'at Spangler's' (an observation of the enemy's train, no hospital); Spangler's Mills in West Virginia; index entries. None states the Eleventh Corps hospital, a take-over hour, a first wounded or a night of operations")
    r.gap('time', 'Jul 1 mid-afternoon onward (operating through the night)', 'The hospital begins mid-afternoon on Jul 1 and operates through the night', note='no held text gives the hour of the take-over or that operations continued through the night; the Sanitary Commission report prints no date for the count', search=[s_o])
    r.el('place', 'Spangler farm (XI Corps hospital)', 'The Eleventh Corps hospital occupied the house and farm of Geo. Spangler (Sanitary Commission report of 1863); its tablet stands on the Hospital Road 700 feet east of the house', DOC, SUP, ['ussc_spang', 'nps_tab'])
    r.el('unit', 'XI Corps medical staff;', 'The divisions of the Eleventh Corps hospital were consolidated under Dr. Armstrong', base=2)
    r.gap('unit', 'Spangler family (confined to an upstairs room)', 'The Spangler family was confined to an upstairs room', search=[s_o], note='no held text of 1863 or 1864 speaks to it')
    r.gap('action', 'Staff took the farm mid-afternoon July 1;', 'The staff took the farm in mid-afternoon on July 1', search=[s_o])
    r.gap('action', 'first wounded by about 16:00.', 'The first wounded had arrived by about 16:00', search=[s_o])
    r.gap('action', 'Operating continues through the night in and below the barn.', 'Operating continues through the night in and below the barn', search=[s_o], note='the farm complex served as the Eleventh Corps field hospital (NPS 2018), no hour or place within it')
    r.el('plan note', 'Counts at Spangler conflict: about 1,900 / about 2,000 / about 1,500 / 1,000 at one point.', 'The Sanitary Commission table gives the Eleventh Corps hospital 1,800 Union and 100 Confederate wounded, 1,900 in all, "approximative only"; 2,000, 1,500 and 1,000 are in no held text', INF, CONF, ['ussc_table', 'ussc_approx'], scenario=['S1', 'S2', 'S3', 'S4', 'S5'], note='five values carried (delegated decision C-038: range 1,000-2,000, no headline number)')
    return r


def T2_004():
    r = R('T2-004', tags='SS1; WHN-HAN')
    r.cite('h_56', 1, ["Between 5 and 6 o'clock, my dispositions having been completed, Major-General Slocum arrived on the field", 'I transferred the command to him'], 'OR27-1-R076', 'Maj. Gen. Winfield S. Hancock', '368-369')
    s_b = r.look("Beale's reading of 'an hour since' as a misprint", r"misprint|a hour since", read="no hit in the held text")
    r.el('time', 'Jul 1 ~17:25', 'The dispatch is headed 5.25 (p. m. bracketed in the print): "When I arrived here an hour since"', base=1)
    r.el('place', 'Cemetery Hill to Meade at Taneytown', 'Hancock writes from the field at Gettysburg to General Meade, who is still at Taneytown, 13 miles distant', DOC, SUP, ['d_head', 'h_dark'])
    r.el('unit', 'Hancock', 'The dispatch is Hancock\'s: "I will communicate in a few moments with General Slocum, and transfer the command to him"', base=2)
    r.el('action', 'Dispatch to Meade that the army can fight here.', '"I think we can retire; if not, we can fight here, as the ground appears not unfavorable with good troops"', base=1)
    r.el('plan note', 'Dispatch text says he arrived an hour earlier; one reader treats that as a misprint.', 'The dispatch says "an hour since"; a reader (Beale) treats it as a misprint', DOC, PART, ['d_head'], note='the dispatch text is held; the reader\'s view is in no held text', search=[s_b])
    r.el('plan note', 'Order of the 17:25 dispatch and the about 18:00 departure is a minor conflict.', "Slocum arrived between 5 and 6 o'clock and Hancock transferred the command; about dark he started for headquarters (13 miles) and reported in person to Meade; the about 18:00 departure of the seed is not in the report", DOC, CONF, ['h_56', 'h_dark'], scenario=['T2-007/A', 'T2-007/B'], note='the departure scenarios (about 18:00; about dark) are carried on row T2-007')
    return r


def T2_005():
    r = R('T2-005', tags='SS1; WHN-HAN')
    s_t = r.look('Hancock telling Slocum that Meade ordered him to take command', r"hancock.{0,200}slocum.{0,200}(ordered him|assume command|take command)|slocum.{0,200}hancock.{0,200}(ordered|assume command)", read="2 hits, both Howard's dispatches of Jul 1: (1) General Hancock arrived at 4 p. m. and communicated his instructions, Slocum is near but will not come up to assume command; (2) General Hancock's order, in writing, to assume command reached Howard at 7, Slocum being present, and Howard turned over the command to him. Neither has Hancock tell Slocum that Meade ordered him to take command; Hancock's own report and dispatch say he will transfer the command to Slocum")
    r.el('time', 'Jul 1 ~17:30', 'Geary: advanced about 3 p. m. (page image 2 p. m.), and by 5 p. m. his line was on the extreme left; Hancock: Slocum arrived between 5 and 6 o\'clock', DOC, CONF, ['g_3pm', 'g_5pm', 'h_56', 'how_7'], scenario=['S1', 'S2'], note='Slocum takes over between 17:00 and 18:00 (Hancock) or about 19:00 (Howard, Meade): carried as selectable values')
    r.el('place', 'South of town / Baltimore Pike', "Williams' division was directed toward the Hanover road and took a position near the pike; Geary took a position on the extreme left", base=3, support=PART)
    r.el('unit', 'XII Corps (Slocum);', 'Slocum arrived on the field (Hancock: between 5 and 6 o\'clock; Howard: about 7 p. m.), with the divisions of Geary and Williams', DOC, PART, ['h_56', 'how_7'], note='the passages name Slocum\'s arrival; they do not state the corps\' approach as one event')
    r.el('unit', 'Geary’s division;', 'Geary advanced rapidly on the road to the town and took his line on the extreme left', base=1)
    r.el('unit', 'Williams’s division', "Williams' division was directed toward the Hanover road", base=3)
    r.el('action', 'Corps approaches.', 'Geary advanced on the road to the town; Williams moved up the pike', base=1)
    r.el('action', 'Geary takes position along Cemetery Ridge;', "Hancock ordered Geary's division to the high ground to the right of and near Round Top Mountain; Geary's line was on the extreme left", DOC, SUP, ['h_geary', 'g_5pm'], note="'along Cemetery Ridge' is the printed row's phrase; the reports say the left, near Round Top")
    r.el('action', 'Williams, hearing the army fell back, withdraws to the Baltimore Pike for the night.', "Williams' division, about to assault, was ordered to withdraw as our forces had retired behind the town", base=3, support=PART, note="'hearing the army fell back' is Williams's report in substance; 'the Baltimore Pike for the night' is not worded so")
    r.gap('action', 'Hancock tells Slocum that Meade ordered him to take command.', 'Hancock tells Slocum that Meade ordered him to take command', search=[s_t], note="not in Hancock's report or dispatch; the dispatch says he will transfer the command to Slocum")
    r.el('plan note', 'Slocum takes over about 18:00 (WHN-HAN) vs approach at 17:30 (SS1).', 'Hancock: between 5 and 6 o\'clock Slocum arrived and he transferred the command; Howard and Meade: about 7 p. m. Slocum and Sickles arrived at the cemetery', DOC, CONF, ['h_56', 'how_7', 'mea_7'], scenario=['S1', 'S2'])
    r.el('plan note', 'Geary location conflicts with row at Jul 2 ~05:00 (EPP puts Geary on Little Round Top).', "Geary: at 5 a. m. on the 2d, relieved by the Third Corps, the division was placed on the right of the center of the main line, east of the turnpike (the passage does not name Culp's Hill)", base=6)
    return r


def T2_006():
    r = R('T2-006', tags='FREE')
    s_f = r.look("Longstreet's march orders on Jul 1 after talking with Lee (OR27 p.733 as cited by Freeman)", r"longstreet.{0,250}(march orders|orders to (move|march)|ordered .{0,40}march)", read="no hit stating a march order issued by Longstreet on Jul 1 about 17:30: Longstreet's own report gives the arrival of McLaws at Marsh Creek a little after dark; the hits are orders to other generals or other days")
    r.gap('time', 'Jul 1 ~17:30', 'Longstreet issues the march orders about 17:30 on Jul 1', search=[s_f])
    r.el('place', 'Longstreet’s camps west of Gettysburg', "McLaws' division reached Marsh Creek, 4 miles from Gettysburg, a little after dark", DOC, PART, ['l_marsh'], note="Marsh Creek is the place of the division, not the camps of Longstreet's headquarters")
    r.el('unit', 'Longstreet', 'Longstreet reports his own arrival times only (McLaws at Marsh Creek, Hood near the same distance about midnight)', base=2)
    r.gap('action', 'Issues march orders after talking with Lee (OR 27/2 p.733 as cited by Freeman).', 'Longstreet issues march orders after talking with Lee', search=[s_f], note='the page the plan cites is not an order of Longstreet on this evening; no passage found')
    return r


def T2_007():
    r = R('T2-007', tags='W-D1; SS1')
    s_p = r.look("Hancock's purpose in going to Meade: that the battle should be fought at Gettysburg", r"hancock.{0,300}(fought|fight).{0,100}gettysburg|gettysburg.{0,150}(fought|fight).{0,150}hancock",
                 read="1 hit, read: Hancock's report, in the text already cited, leaves Meade 'the responsibility whether the battle should be fought at Gettysburg or at a place first selected by him'; it is Hancock's report to Meade that the field could be held, not a statement that he left in order to say the battle should be fought there")
    r.el('time', 'Jul 1 ~18:00', 'Hancock: between 5 and 6 o\'clock Slocum arrived and Hancock transferred the command; about dark he started for headquarters', DOC, CONF, ['h_slocum', 'h_dark'], scenario=['A', 'B'], note='about 18:00 (the plan) or about dark, after 19:00 (the report, sunset 19:32 LMT): carried as scenarios')
    r.el('place', 'Cemetery Hill', 'Slocum arrived on the field and Hancock transferred the command to him', DOC, PART, ['h_slocum'], note="Hancock's report places the transfer 'on the field' only")
    r.el('unit', 'Hancock', 'Hancock transferred the command to Slocum and started for the headquarters of the army', base=1)
    r.el('action', 'Leaves to report to Meade', 'About dark Hancock started for the headquarters of the army, still at Taneytown, and reported in person', base=2)
    r.gap('action', 'that the battle should be fought at Gettysburg.', 'Hancock goes to report that the battle should be fought at Gettysburg', search=[s_p], note="his own report leaves the choice to Meade; the purpose in the seed's words is not stated")
    r.el('plan note', 'Minor ordering conflict with the 17:25 dispatch.', "The dispatch is headed 5.25 and says he will transfer the command to Slocum in a few moments; the report puts Slocum's arrival between 5 and 6 o'clock", DOC, SUP, ['h_slocum'], note='the ordering is not contradictory in the held text; the row keeps the plan note')
    return r


ROWS = [T2_001, T2_002, T2_003, T2_004, T2_005, T2_006, T2_007]
