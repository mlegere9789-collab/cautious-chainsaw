"""T1 series, batch 2 part b: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut, nc_tail, NC_TAIL

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
USSC_BASIS = 'running heads of the text: "24" before the passage and "25" after it (consecutive pages 24 and 25); the page was not read on the page image'
IT30 = r"June 30\.\s*.{1,6}\s*Headquarters Army of the Potomac moved from Mid.?dleburg to Taneytown.{0,500}?"


def T1_047():
    r = R('T1-047', tags='OR-Heth; HNN; W-GC')
    s_m = look(r, "that Pettigrew took the force for militia", r"\b(pettigrew|heth)\b.{0,300}militia")
    r.el('time', 'Jun 30 late morning- midday', 'A part of Hill\'s corps advanced at 9.30 a. m. (Jacobs); the head of Buford\'s column entered at 11 a. m.; about half past nine the detachment left Cashtown (Hoke 1887)', DOC, CONF, ['jac_930', 'bu_11', 'hoke_pettig'], scenario=['A', 'B', 'C'])
    r.el('place', 'Near Gettysburg western approach', 'Pettigrew found a large force of cavalry near the town; the enemy\'s vedettes about 3 miles west of the town (Hill, Jul 1)', DOC, SUP, ['heth_cav'])
    r.el('unit', 'Pettigrew’s brigade', "Pettigrew's brigade on picket on the turnpike half way between Cashtown and Gettysburg on the night of Jun 30", DOC, SUP, ['jones_picket'])
    r.el('action', 'Sees Buford’s cavalry (with supporting infantry per Heth),', 'Pettigrew found a large force of cavalry near the town, supported by an infantry force (Heth)', DOC, SUP, ['heth_cav'])
    r.el('action', 'judges entry unwise,', 'He did not deem it advisable to enter the town', DOC, SUP, ['heth_cav'])
    r.el('action', 'returns to Cashtown without fighting;', 'He returned, as directed, to Cashtown (Heth); the brigade was on picket on the turnpike half way between Cashtown and Gettysburg that night (Jones); the detachment withdrew and encamped at Marsh Creek (Hoke 1887)', DOC, CONF, ['heth_cav', 'jones_picket', 'hoke_pettig2'], scenario=['A', 'B', 'C'])
    r.gap('action', 'takes the force for militia', 'Pettigrew took the force for militia', search=[s_m], note="Heth: a large force of cavalry supported by infantry; Heth 1877: the only force at Gettysburg is cavalry, probably a detachment of observation; no passage says militia")
    r.el('plan note', 'Heth OR: “cavalry force supported by infantry”;', base=1)
    r.el('plan note', 'Hill later: “probably a detachment of observation”', 'Heth, 1877: the only force at Gettysburg is cavalry, probably a detachment of observation (not Hill); Hill: Pettigrew had encountered the enemy at Gettysburg (principally cavalry)', DOC, PART, ['heth77_obs', 'hill_cav'], note="the words 'probably a detachment of observation' are in Heth's letter of 1877, not in Hill's report")
    nc_tail(r, 'Corrections carried from the research that this period depends on', NC_TAIL)
    return r


def T1_048():
    r = R('T1-048', tags='HOSP-17939')
    cite_file(r, 'ussc_cav', 'ussc', ['The Cavalry Corps Hospital was in town, and occupied the Presbyterian Church on Baltimore street, and the two school-houses in the immediate vicinity', 'It was under the charge of Dr. Rulison'], '24', USSC_BASIS)
    s_t = look(r, "the hour of the setting up of the First Division hospitals on Jun 30", r"(hospital|surgeon|ambulance).{0,200}(30th|june 30).{0,100}gettysburg|gettysburg.{0,100}(30th|june 30).{0,200}(hospital|surgeon)")
    r.gap('time', 'Jun 30 midday', 'The hospitals were set up at midday on Jun 30', search=[s_t], note='the Sanitary Commission report gives the hospital as in the town on the first day, with no hour')
    r.el('place', 'Gettysburg, Presbyterian Church (208 Baltimore St.) and nearby', 'The Cavalry Corps Hospital was in town and occupied the Presbyterian Church on Baltimore street and the two school-houses in the immediate vicinity', DOC, SUP, ['ussc_cav'], note='the street number 208 is not in the passage; the tablet stands in front of the church (NPS list)')
    r.el('unit', 'Cavalry Corps medical staff (1st Division);', 'The Cavalry Corps Hospital was under the charge of Dr. Rulison', DOC, PART, ['ussc_cav'], note='the First Division is not named in the passage')
    r.el('unit', 'medical director George Pancoast', base=1)
    r.el('action', 'First Division hospitals set up', 'The First Division hospitals were set up', DOC, PART, ['ussc_cav'], search=[s_t], note='a hospital of the Cavalry Corps in the church and two school-houses; not the First Division by name, and not the day')
    r.el('action', '(becomes the first-day cavalry hospital)', 'The Cavalry Corps Hospital was in town, in the Presbyterian Church (Sanitary Commission, of the wounded of the first day); its tablet stands in front of the church', DOC, PART, ['ussc_cav', 'nps_tablet'], note='the report speaks of the hospitals after the battle; the first day is not separated')
    return r


def T1_049():
    r = R('T1-049', tags='BFR-PennHall')
    r.el('time', 'Jun 30', 'The signal officer with Buford, who occupied the town, took position in the steeple of the college (Norton); Jacobs: on Jul 1 at 8.30 a. m. a signal officer was on the College cupola', DOC, PART, ['norton_steeple', 'jac_cupola'], note='Norton: the day of Buford\'s occupation of the town; the Jun 30 station is not separately dated in the passages')
    r.el('place', 'Pennsylvania College', 'The steeple of the college (Norton, Jun 30); the College cupola (Jacobs, Jul 1); a station on the college and then the court-house (Norton, Jul 1)', DOC, SUP, ['norton_steeple', 'jac_cupola', 'norton_jul1'])
    r.el('unit', 'Union signal officers', base=1)
    r.el('action', 'Cupola used as ... observation post', 'The steeple of the college (Norton) and the College cupola (Jacobs) are the cupola of Pennsylvania Hall; the NPS gives the Seminary cupola for Buford on Jun 30; a survey record gives a third reading', DOC, CONF, ['norton_steeple', 'jac_cupola', 'nps_clr_sem', 'habs_cupola'], scenario=['A', 'B'])
    r.el('plan note', '(Pennsylvania Hall cupola)', base=4)
    return r


def T1_050():
    r = R('T1-050', tags='BFR-Fence')
    s_w = look(r, "a wartime account of fences along the railroad grade pulled down on Jun 30 or Jul 1", r"fence.{0,100}(railroad cut|railroad grade|unfinished railroad)|(railroad cut|unfinished railroad).{0,100}fence")
    r.el('time', 'Jun 30 (time n/s)', "Slentz's petition of 1868: the farm was occupied by Buford's cavalry, who encamped on it", INF, SUP, ['slentz_pet'])
    r.el('place', 'McPherson Ridge,', "The farm of the tenant John T. Slentz: Buford's troopers cut down a quarter mile of fence and trampled the crops", INF, SUP, ['nps_fence', 'slentz_aff'])
    r.gap('place', 'fences along the railroad grade', 'The fences were along the railroad grade', search=[s_w], note='the NPS study (from the affidavit) speaks of post-and-rail fence taken down to make way for the battle; the grade is not named')
    r.el('unit', 'Buford’s cavalry (alleged)', base=1)
    r.el('action', 'Alleged dismantling of some fencing for firewood/breastworks,', base=2)
    r.gap('action', 'restored by the farmer', 'The fences were restored by the farmer', search=[s_w])
    r.gap('plan note', 'Contested: Harrison argues for it; a critic says no wartime account describes fences along the cut (the hypothesis is documented only as an argument)', 'A wartime account of the dismantling (a report or letter of Jun 30 to Jul 1)', search=[s_w], note="the held texts give the affidavit of 1868 and the NPS study; no wartime account; the plan's statement that the hypothesis is documented only as an argument stands")
    return r


def T1_051():
    r = R('T1-051', tags='CAV-Hanover; CAV-ABT')
    s_d = look(r, "Stuart escaping by jumping a ditch at Hanover", r"stuart.{0,200}(jump|ditch|leap)|(jump|ditch|leap).{0,200}stuart")
    r.gap('time', 'Jun 30 ≈14:00', 'The fight at Hanover was at about 14:00', search=[s_d], note="no report gives 14:00; the fight began about 9, 10 or 12 o'clock and lasted about two hours (Kilpatrick)")
    r.el('place', 'Hanover', base=2, note=None)
    r.el('unit', 'Hampton’s brigade;', base=1)
    r.el('unit', 'Union horse artillery', "The 1st Michigan was ordered to support Battery M, Second U. S. Artillery, at Hanover (Custer)", DOC, SUP, ['cus_1mich'])
    r.el('action', 'Hampton in place;', base=1)
    r.el('action', 'about a 2-hour artillery duel;', 'A fight of about two hours (Kilpatrick); Stuart cut the enemy\'s column in twain', DOC, PART, ['kil_two', 'stuart_twain'], note='a fight of two hours is stated; an artillery duel as such is not')
    r.gap('action', 'Stuart escapes by jumping a ditch;', 'Stuart escaped by jumping a ditch', search=[s_d])
    r.el('count', 'Union 215 casualties', base=3)
    r.el('count', '(18th PA lost 57 missing),', 'The 18th Pennsylvania had 57 missing (the brigade table: 52)', DOC, CONF, ['tab_brigade'], scenario=['C', 'D'])
    r.el('count', 'Confederate 117', 'The 117 casualties are the Confederate losses at Hanover', DOC, CONF, ['stuart_incl2', 'ei_400'], scenario=['E', 'F', 'G'])
    r.notclaimed('Wikipedia and CAV-ABT agree on outline;', "the plan's statement about its leads, not a claim of this row")
    r.gap('plan note', 'times approximate', 'The times of the fight are approximate', search=[s_d], note="reports give the beginning about 9, 10 or 12 o'clock; see the time element")
    return r


def T1_052():
    r = R('T1-052', tags='PC-buff; SS')
    r.cite_re('it30', 1, IT30 + r"the Sixth Corps from New Windsor to Manchester", expect='R007')
    r.el('time', 'Jun 30', 'June 30: the Sixth Corps from New Windsor to Manchester (Itinerary); Wright marched at 4 a. m. through Westminster, 23 miles', DOC, SUP, ['it30', 'wright_man'])
    r.el('place', 'Manchester, MD', base=2)
    r.el('unit', 'VI Corps (Sedgwick)', 'The Sixth Corps; Sedgwick at Manchester', DOC, SUP, ['it30', 'circ'])
    r.el('action', 'At Manchester, assigned to the right flank in the circular', base=3)
    r.el('plan note', '(≈35 mi from Gettysburg)', base=4)
    return r


def T1_054():
    r = R('T1-054', tags='OR-Williams; W-Litt')
    recut(r, 'T1-038', 'williams', ['Reports of Brig. Gen. Alpheus S. Williams', 'commanding First. Division of, and Twelfth Army Corps'], 'w_unit', page='770')
    r.cite_re('it30', 1, IT30 + r"the Twelfth Corps from Taneytown and Bruceville to Littlestown", expect='R007')
    r.el('time', 'Jun 30', 'On the 30th the division marched from Taneytown to Littlestown (Williams); Itinerary, Jun 30: the Twelfth Corps from Taneytown and Bruceville to Littlestown', DOC, SUP, ['williams_30', 'it30'])
    r.el('place', 'Taneytown to Littlestown', base=1)
    r.el('place', '/ Two Taverns', 'The 123rd New York was at Two Taverns on Jun 30', DOC, 'contradicted', ['rogers_halt', 'williams_30'], note="the 123rd halted for the night a mile outside Littlestown on the Hanover road; Geary reached Two Taverns on Jul 1")
    r.el('unit', 'XII Corps, 1st Div (Williams);', 'Reports of Brig. Gen. Alpheus S. Williams, commanding First Division of the Twelfth Army Corps', DOC, SUP, ['w_unit', 'it30'])
    r.el('unit', '123rd NY at Two Taverns', 'The 123rd New York halted for the night a mile outside Littlestown on the Hanover road', DOC, 'contradicted', ['rogers_halt'], note='Two Taverns is the place of Jul 1')
    r.el('action', 'Marches to Littlestown,', base=1)
    r.el('action', 'hurried through town on a cavalry/artillery report,', 'On approaching Littlestown a report that the enemy\'s cavalry with artillery were approaching; the division was hastened through (Williams); the 123rd hurried forward at the double-quick (Rogers)', DOC, SUP, ['williams_30', 'rogers_double'])
    r.el('action', 'takes position north of it and camps', 'The division took post to the north of Littlestown', DOC, SUP, ['williams_post'])
    return r


def T1_055():
    r = R('T1-055', tags='W-GC; PC-buff')
    r.cite_re('it30h', 1, IT30 + r"the Twelfth Corps", expect='R007')
    r.el('time', 'Jun 30', 'Dispatch headed Headquarters Army of the Potomac, Taneytown, June 30, 1863, 11.30 a. m.; Itinerary, Jun 30: Headquarters moved from Middleburg to Taneytown', DOC, SUP, ['hq_30', 'it30h'])
    r.el('place', 'Taneytown, MD', 'Headquarters of the Army of the Potomac at Taneytown', DOC, SUP, ['hq_30', 'it_hq'])
    r.el('unit', 'Meade HQ;', 'Headquarters of the Army of the Potomac (Meade)', DOC, SUP, ['hq_30'])
    r.el('unit', 'II Corps (Hancock)', 'The Second Corps (Hancock\'s report)', DOC, SUP, ['hancock_night', 'hancock_30'])
    r.el('action', 'HQ moves to Taneytown;', 'Headquarters moved from Middleburg to Taneytown', DOC, SUP, ['it30h'])
    r.el('action', 'II Corps at Taneytown per circular layout', 'The II Corps halted for the night of Jun 29 a mile beyond Uniontown, remained in camp at Uniontown on the 30th and marched to Taneytown on Jul 1; the circular (headed Jul 1) puts the Second Corps at Taneytown', DOC, CONF, ['hancock_night', 'hancock_30', 'hancock_jul1', 'circ_ii'], scenario=['A', 'B'])
    return r


ROWS = [T1_047, T1_048, T1_049, T1_050, T1_051, T1_052, T1_054, T1_055]
