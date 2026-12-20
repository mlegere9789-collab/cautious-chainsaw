"""T1 series, batch 1 part e: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
HELD = ['jacobs', 'compiler', 'pierce']
NC_ACTOR = "the plan's label of the actor of a weather row (the weather of the area), not a claim"
NC_NEXTDAY = "the heading line of the next day's weather table, which the extraction ran into this row; it is the claim of the next day's own row, not of this row"
NC_SRC = "the plan's list of where to look; not a claim of this row"


def T1_019():
    r = R('T1-019', tags='ENV-Strategy')
    s_e = look(r, "the end of the rain on Jun 27 and the ground drying", r"rain.{0,30}ceased|ceased raining|stopped raining|rain stopped|rain (was )?over|cleared (up|off)|ground.{0,30}dry")
    s_t = look(r, "the temperatures of Jun 27", r"thermometer|fahrenheit|meteorolog")
    s_t2 = look(r, "the temperatures of Jun 27 in the diary of Jun 27", r"thermometer|fahrenheit|degrees", names=['jacobs', 'fremantle'])
    r.el('time', 'Jun 27 07:00', 'The camp ground at Harrisburg on Saturday morning (Jun 27) was very muddy owing to the late heavy rains (Forbes)', DOC, PART, ['forbes'], search=[s_e], note='a morning of Jun 27; no hour for the end of the rain')
    r.el('place', 'Gettysburg area', 'The ground was wet at Harrisburg (Camp Curtin) and at Chambersburg on Jun 27', DOC, PART, ['forbes', 'frem_mud'], note='both places are regional; no held text gives the ground at Gettysburg on Jun 27')
    r.notclaimed('Environment', NC_ACTOR)
    r.gap('event', 'Rain ends;', 'The rain ended at 07:00 on Jun 27 at Gettysburg', search=[s_e], note='a regiment report of a march by the pike to Greenwood and Fayetteville (the rain had ceased before Greenwood) is not dated to Jun 27 and is not Gettysburg')
    r.el('event', 'wet ground', 'The ground was wet: Camp Curtin very muddy (Jun 27); many of Hood\'s men at Chambersburg had discarded their shoes in the mud (Jun 27)', DOC, PART, ['forbes', 'frem_mud'], note='regional')
    r.gap('event', 'begins to dry;', 'The ground began to dry on Jun 27', search=[s_e])
    r.el('count', '61 F at 07:00, 63 F at 14:00, 67 F at 21:00', 'The temperature was 61 F at 07:00, 63 F at 14:00 and 67 F at 21:00', PP, PROC, (), search=[s_t, s_t2], note='values of the weather model; no held text gives a reading for Jun 27')
    return r


def T1_020():
    r = R('T1-020', tags='ABT-Early; W-GC')
    s_f = look(r, "Gordon's men chopping down a flagpole at Gettysburg", r"flag.?(pole|staff)|liberty.?pole")
    s_f2 = look(r, "Gordon's men chopping down a flagpole at Gettysburg", r"flag.?(pole|staff)|liberty.?pole", names=HELD + ['hoke'])
    r.el('time', 'Jun 27 daybreak', 'Gordon was directed to move on the turnpike toward York at light next morning (Jun 27)', DOC, SUP, ['early_light'])
    r.el('place', 'York Pike east from Gettysburg', 'Gordon, with Tanner\'s battery and a company of French\'s cavalry, moved on the turnpike toward York', DOC, SUP, ['early_light', 'early_tanner'])
    r.el('unit', 'Early’s division', "Gordon's brigade with Tanner's battery and a company of cavalry took the York turnpike; the rest of the division went by Hunterstown, New Chester, Hampton and East Berlin toward Dover", DOC, PART, ['early_light', 'early_dover'], note='the division divided; only Gordon\'s brigade took the York pike')
    r.el('action', 'Leaves Gettysburg east on the York Pike toward York;', base=4)
    r.gap('action', 'Gordon’s men chop down the flagpole', "Gordon's men chopped down the flagpole at Gettysburg", search=[s_f, s_f2], note="Gordon: a provost guard sent ahead to take down the Federal flag over the principal street (at York)")
    r.el('plan note', 'Wikipedia: “morning of June 27”;', 'The march began at light on the morning of Jun 27 (Early)', DOC, SUP, ['early_light'])
    r.el('plan note', 'ABT does not date it explicitly', "Early's report dates the movement 'at light next morning' (Jun 27); the Compiler: by 8 o'clock not a rebel in the town", DOC, SUP, ['early_light', 'cmp_york'])
    return r


def T1_021():
    r = R('T1-021', tags='W-GC')
    s_h = look(r, "the hour of issue of the order relieving Hooker", r"relieved.{0,200}hooker.{0,200}(o.?clock|a\. ?m\.|p\. ?m\.)|hooker.{0,200}relieved.{0,200}(o.?clock|a\. ?m\.|p\. ?m\.)")
    r.el('time', 'Jun 27', 'General Orders No. 194, War Department, Washington, June 27, 1863: Hooker relieved from command and Meade appointed; Halleck\'s letter of Jun 27 sends the order', DOC, SUP, ['go194', 'halleck'])
    r.cite_re('h8pm', 1, r"June 27, 1863.{1,3}8 p\. m\. Major-General Hooker, Army of the Potomac : Your application to be relieved from your present command is received.{0,200}Executive action")
    r.cites['d_h8pm']['author'] = 'Maj. Gen. H. W. Halleck to Maj. Gen. Hooker (dispatch of June 27, 1863, 8 p. m., printed with the correspondence of Hooker)'
    r.el('time', 'evening', 'The order of the President relieving Hooker was issued after 8 p. m. on Jun 27: at 8 p. m. Halleck telegraphed Hooker that his application was received and referred for Executive action', INF, PART, ['go194', 'h8pm'], search=[s_h],
         note='the order is dated Jun 27 and carries no hour; Halleck at 8 p. m. still refers the application, so the order followed it (an inference, not a stated hour)')
    r.el('place', 'Washington', 'The order is dated Washington, June 27, 1863', DOC, SUP, ['go194'])
    r.el('unit', 'Lincoln', 'By direction of the President', DOC, SUP, ['go194'])
    r.el('action', 'Relieves Hooker of command', base=1)
    r.el('plan note', '(context for Meade)', "Halleck's letter of Jun 27 tells Meade he will receive with it the order of the President placing him in command", DOC, SUP, ['halleck'])
    return r


def T1_022():
    r = R('T1-022', tags='A-Gaps')
    s_b = look(r, "the exact bivouac sites of McLaws' and Pickett's divisions on the night of Jun 27", r"(mclaws|pickett).{0,200}(27th|june 27)|(27th|june 27).{0,200}(mclaws|pickett)")
    r.el('time', 'Jun 27 NIGHT', 'The day\'s march of Jun 27 ended at the places given by the Itinerary (the exact night hour is not stated)', DOC, PART, ['it27a', 'it27b'])
    r.el('place', 'Army-wide', base=1)
    r.el('unit', 'Both armies', 'The Union corps (Itinerary) and the Confederate corps near Chambersburg, at Carlisle and at Berlin', DOC, SUP, ['it27a', 'lee316', 'rodes27', 'early_berlin'])
    r.cite_re('l358', 2, r"The command reached Chambersburg.{1,14}on the 27th, and a halt of two days was made for rest", expect='R430')
    r.el('event', 'Nightly positions of III, V, VI, II Corps and Longstreet’s corps, Jun 27:', 'The Itinerary: First and Third Corps to Middletown, Second to Barnesville, Fifth to Ballinger\'s Creek near Frederick, Sixth near Poolesville; Longstreet: the command reached Chambersburg on the 27th and halted two days; Lee: Longstreet and Hill encamped near Chambersburg', DOC, PART,
          ['it27a', 'it27b', 'lee316', 'l358', 'frem_chamb'], note='the places of the day\'s march are given; the exact bivouac sites of the night are not', search=[s_b])
    r.el('event', 'not found', 'The nightly positions of Jun 27 were not found in the sources the plan searched', DOC, PART, ['it27a', 'lee316'], note='found in part: the destinations of the day\'s march (OR27 Itinerary p. 143) and, for Longstreet\'s command as a whole, Chambersburg (Longstreet p. 358); the sites of the bivouacs are not stated', search=[s_b])
    r.notclaimed('Source to acquire: OR vol. 27 pt. 1 and 2, Coddington', NC_SRC)
    r.notclaimed('Sunday June 28. Weather: dry; 63/67/68 F.', NC_NEXTDAY)
    return r


def T1_023():
    r = R('T1-023', tags='ENV-Strategy')
    s_t = look(r, "the temperatures of Jun 28", r"thermometer|fahrenheit|meteorolog")
    s_t2 = look(r, "the temperatures of Jun 28 in the diary of Jun 28", r"thermometer|fahrenheit|degrees", names=['jacobs', 'compiler'])
    r.el('time', 'Jun 28 all day', 'A very warm day (Jun 28, Gordon marched a little over 20 miles to Wrightsville); rain during the night at Frederick', DOC, PART, ['early_warm', 'bown28'])
    r.el('place', 'Region', 'York County (Early) and Frederick (61st Ohio)', DOC, PART, ['early_warm', 'bown28'], note='regional statements; none for Gettysburg')
    r.notclaimed('Environment', NC_ACTOR)
    r.el('event', 'No rain listed;', 'No rain on Jun 28: Early records a very warm day in York County; the 61st Ohio records weather rainy during the night at Frederick', DOC, CONF, ['early_warm', 'bown28'], scenario=['A', 'B'])
    r.el('count', '63 F at 07:00, 67 F at 14:00, 68 F at 21:00', 'The temperature was 63 F at 07:00, 67 F at 14:00 and 68 F at 21:00', PP, PROC, (), search=[s_t, s_t2], note='values of the weather model; no held text gives a reading for Jun 28')
    return r


ROWS = [T1_019, T1_020, T1_021, T1_022, T1_023]
