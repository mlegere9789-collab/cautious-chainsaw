"""T2 series, batch 4 part b (T2-110 to T2-119)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T2_110():
    r = R('T2-110', tags='NPS9')
    r.el('time', 'Jul 2 ~14:00', 'Kershaw: about 4 o\'clock he received orders to advance and moved at once; Aiken (an essay quoting a recollection): a forward order by about 14:00', DOC, CONF, ['k_4'], scenario=['A', 'B'], note='about 14:00 (Aiken) or about 16:00 (Kershaw): two scenarios, none chosen')
    r.el('place', 'Seminary Ridge', "Kershaw's brigade stood in the open field behind the road wall (Kershaw); Seminary Ridge is not named in the passage", DOC, PART, ['k_4'])
    r.el('unit', '7th South Carolina (Aiken, Kershaw’s brigade)', "Kershaw reports for his brigade; the 7th South Carolina is a regiment of it", DOC, PART, ['k_4'], note='Aiken is named by the essay, not in the passage')
    r.gap('action', 'Aiken recalls cannonading from about noon and a forward order by about 14:00.', 'Aiken recalls cannonading from about noon and a forward order by about 14:00', tier=INF, note='a recollection quoted in an NPS essay; not a held text')
    r.el('plan note', 'Conflicts with the 15:00-16:00 attack timeline.', 'Kershaw: about 4 o\'clock I received orders to advance', DOC, CONF, ['k_4'], scenario=['A', 'B'])
    return r


def T2_111():
    r = R('T2-111', tags='SS-NY; GD-SMITH')
    r.el('time', 'Jul 2 14:00', "Smith: I placed two sections of my battery on a hill (near the Devil's Cave) (no hour in the passage)", DOC, PART, ['s_cave'], note='the hour of 14:00 is not in the passages read')
    r.el('place', 'Devil’s Den, Houck’s Ridge', "Smith: a hill near the Devil's Cave (as printed); one section 150 yards in the rear", base=2, support=PART, note="Houck's Ridge is not named in the passage")
    r.el('unit', 'Smith’s 4th NY Battery', 'Smith reports for his battery', DOC, SUP, ['s_cave'])
    r.el('action', 'Four guns are in position above Devil’s Den;', "Smith: two sections of his battery on a hill near the Devil's Cave", DOC, PART, ['s_cave'], note='two sections are four guns of six if the battery had three sections of two; the passage says two sections')
    r.gap('action', 'two guns later detached into the Plum Run valley.', 'Two guns are later detached into the Plum Run valley', tier=INF, note='not in the passages read')
    r.el('plan note', 'Smith expended 240 rounds (marker).', 'Smith: total amount of ammunition expended, 240 rounds', base=1)
    r.gap('plan note', 'One section shifts right near Winslow about 18:00.', 'One section shifts right near Winslow about 18:00', tier=INF, note='not in the passages read')
    return r


def T2_112():
    r = R('T2-112', tags='13NY')
    r.el('time', 'Jul 2 14:00', 'At about 2 p. m. the rebel batteries opened along our front and on our right flank, and the battery replied', base=2)
    r.el('place', 'Cemetery Hill', 'Wheeler was assigned by you a position on Cemetery Hill, being on the left wing of the batteries of the corps', base=1)
    r.el('unit', 'Wheeler’s 13th New York Battery (3-inch guns)', 'Wheeler reports for his battery; the only 3-inch ammunition on hand was percussion and canister', base=4)
    r.el('action', 'Fires from Cemetery Hill from about 14:00 until relieved about 17:30 for ammunition.', 'At about 2 p. m. the batteries opened and the battery replied; at about 5.30 p. m. the ammunition became exhausted and another battery was sent to relieve him', DOC, SUP, ['w_2pm', 'w_530'])
    r.el('action', 'Only percussion and canister on hand.', 'He filled up with percussion and canister, which was the only 3-inch ammunition on hand', base=4)
    r.el('plan note', 'Gun number not stated. Total 850 rounds over the battle.', 'Eight hundred and fifty rounds of ammunition were expended; the number of guns is not stated in the passage', base=5)
    return r


def T2_115():
    r = R('T2-115', tags='SB-PICK; SS-KLINGLE; SS-SHERFY; ABT-PC')
    r.cite_re('wr_fence', 2, r"intersected by numer.{0,4}us post and rail fences, and swept by the enemy.s artillery, which was posted along the Emmitsburg road")
    s_p = r.look('a 16-ft rail with 836 holes, and the fences of the Klingle and Sherfy farms', r"(rail|fence)s?.{0,100}(holes|perforated)|(klingle|sherfy).{0,100}fences?|836 (holes|bullet)", read=None)
    r.el('time', 'Jul 2 afternoon through Jul 3', 'Kershaw: the numerous fences in the way (Jul 2); Humphreys: communication across his front was made easy by removing such of the fences as were in the way', DOC, PART, ['k_fence', 'hu_fence'], note='Jul 2 is stated; Jul 3 is not in these passages')
    r.el('place', 'Emmitsburg Road and Peach Orchard fences', "A brigade advancing across an open plain intersected by numerous post and rail fences, swept by artillery posted along the Emmitsburg road (Jul 2)", DOC, PART, ['wr_fence'], note='the Peach Orchard fences are not in the passage')
    r.el('unit', 'Post-and-rail and worm fences on both sides of the road', 'Post and rail fences (Wright); numerous fences in the way (Kershaw); worm fences are in no held passage', DOC, PART, ['wr_fence', 'k_fence'])
    r.gap('action', 'Fences perforated by bullets and shell (one 16-ft rail with 836 holes, per a Confederate witness); Klingle’s fences are all missing by July 4; Sherfy’s fences destroyed.', 'Fences perforated by bullets and shell (one 16-ft rail with 836 holes); Klingle\'s fences all missing by Jul 4; Sherfy\'s fences destroyed', search=[s_p], tier=INF, note='modern pages and a witness; no held text')
    r.el('plan note', 'The exact breach points and times are not documented. Post-and-rail fences on both sides of the road are intact at the start of the July 2 attack and still slow Pickett’s Charge on July 3. Peach Orchard fence layout is a gap.', "Humphreys removed some fences on his front; Kershaw found the fences a hindrance; Wright describes post and rail fences across the plain of the Jul 2 advance; the Jul 3 charge and the Peach Orchard layout are not in these passages", DOC, CONF, ['hu_fence', 'k_fence', 'wr_fence'], scenario=['A', 'B'], note="fences intact against some fences removed on Humphreys's front: two scenarios; the plan itself says the breach points are a gap")
    return r


def T2_116():
    r = R('T2-116', tags='LET; W-AMB')
    s_d = r.look('four-wheel spring ambulances with a driver and two stretcher-bearers', r"(driver).{0,100}(stretcher)|two stretcher", read=None)
    r.el('time', 'Jul 2 afternoon', "Letterman: before the army left Gettysburg six ambulances and four wagons were ordered to be left from each corps", DOC, CONF, ['le_amb'], scenario=[], note="Letterman places the allotment at the leaving of Gettysburg (Jul 4 to 5), not on Jul 2 afternoon")
    r.el('place', 'Union lines', "Letterman: at Gettysburg (the allotment left from each corps)", DOC, PART, ['le_amb'])
    r.el('unit', 'Ambulance Corps (each corps leaves 6 ambulances and 4 wagons at Gettysburg; Cavalry Corps 4 ambulances)', 'Six ambulances and four wagons were ordered to be left from each corps; from the Cavalry Corps four ambulances', base=1)
    r.gap('action', 'Four-wheel spring ambulances with a driver and two stretcher-bearers carry wounded from the line to division sites on the Taneytown Road and Baltimore Pike corridor.', 'Four-wheel spring ambulances with a driver and two stretcher-bearers carry wounded from the line to division sites on the Taneytown Road and Baltimore Pike corridor', search=[s_d], tier=INF, note='routes inferred; not in the passage')
    r.gap('plan note', 'Per-regiment ambulance allotments differ across sources (inferred routes).', 'Per-regiment ambulance allotments differ across sources', tier=INF, note="the plan's own flag; no per-regiment figure compared")
    return r


def T2_117():
    r = R('T2-117', tags='SS2D; SWB2')
    r.el('time', 'Jul 2 ~15:00', 'J. I. Gregg: these regiments were withdrawn about 3 p. m., and by order of General Gregg he threw forward the Tenth New York Cavalry under Major Avery', base=1)
    r.el('place', 'Brinkerhoff Ridge (Hanover Road)', "J. I. Gregg's brigade on the Hanover pike; the ridge's name is not in the passage", DOC, PART, ['gr_10ny'])
    r.el('unit', '10th New York skirmishers; Rank’s section of Battery H, 3rd PA Heavy Artillery', "The Tenth New York Cavalry (Major Avery) was thrown forward; Rank's section (two 3-inch guns) is in the lists of the Artillery Reserve (Jul 2 positions)", DOC, PART, ['gr_10ny'], note="Rank's section is named in Hunt and Tyler (the reserve batteries on the left centre); its place on Jul 2 at this ridge is not stated")
    r.el('action', '10th NY skirmishers on the ridge,', 'He threw forward the Tenth New York Cavalry, under Major Avery', base=1)
    r.gap('action', 'Rank’s guns firing.', "Rank's guns fire from this ridge", tier=INF, note="the section is in the reserve lists; no held report places it here or has it firing at 15:00")
    return r


def T2_118():
    r = R('T2-118', tags='HESS; PADRE')
    r.el('time', 'Jul 2 ~15:00', "Kershaw: about 3 p. m. the head of my column came into the open field", DOC, PART, ['k_res'], note='the hour is in the same report (row T2-106)')
    r.gap('place', 'Millerstown Road, Warfield Ridge', 'The line stands on the Millerstown Road and Warfield Ridge', tier=INF, note='not named in the passage')
    r.el('unit', 'McLaws’s division (Kershaw’s, Barksdale’s brigades)', "Kershaw: Semmes in reserve to Kershaw and Barksdale on his left, supported by Wofford in reserve", DOC, SUP, ['k_res'])
    r.gap('action', 'Deploys parallel to the Emmitsburg Road;', 'The line deploys parallel to the Emmitsburg Road', tier=INF, note='implied, not stated')
    r.el('action', 'two brigades front, two in reserve.', 'Kershaw and Barksdale in front; Semmes in reserve to Kershaw and Wofford in reserve', base=1)
    return r


def T2_119():
    r = R('T2-119', tags='SS2; HESS')
    r.cite_re('mea_3pm', 1, r"near Gettysburg, Pa\., July 2, 1863.{1,3}3 p\. m\. \(received July 3, 10\.20 a\. m\.\)", expect='R006')
    s_w = r.look("Sickles asking to be excused from Meade's meeting; Warren reporting the III Corps not where expected", r"sickles.{0,300}(excuse|meeting|council|conference)|warren.{0,300}(third corps).{0,200}(not|position)",
                 read="8 hits, all read: July dispatches about the Third Corps in Virginia (Warrenton, Manassas Gap, Jul 24 and 25); a printed communication on Sickles (annexed to Meade's correspondence, written after the battle) saying that Sickles was summoned twice to report in person to Meade's headquarters, rode to the rear, and the battle began before he reached there, and recording a talk about reinforcement from the Fifth Corps and the Artillery Reserve; a battery report of orders to report to Sickles about 6 p. m. None says Sickles asked to be excused from a meeting or that Warren reported the Third Corps out of place")
    r.el('time', 'Jul 2 ~15:00', "Meade's dispatch to Halleck, Headquarters near Gettysburg, July 2, 1863, 3 p. m. (received July 3, 10.20 a. m.)", DOC, SUP, ['mea_3pm'])
    r.el('place', 'Union headquarters', 'Headquarters near Gettysburg, Pa.', DOC, SUP, ['mea_3pm'])
    r.el('unit', 'Meade, Sickles, Warren', 'Meade writes to Halleck; Sickles and Warren are not in the passage', DOC, PART, ['mea_3pm'])
    r.el('action', 'Meade telegram to Halleck (waiting for Lee to attack);', 'I have to-day, up to this hour, awaited the attack of the enemy', base=1)
    r.gap('action', 'Sickles asks to be excused from Meade’s meeting; Warren reports III Corps is not where expected.', "Sickles asks to be excused from Meade's meeting; Warren reports that the III Corps is not where expected", search=[s_w], tier=INF)
    r.gap('plan note', 'Time of Meade’s rebuke of Sickles (‘after about 15:00’) is a gap.', "The time of Meade's rebuke of Sickles", tier=INF, note="the plan's own statement of the gap")
    return r


ROWS = [T2_110, T2_111, T2_112, T2_115, T2_116, T2_117, T2_118, T2_119]
