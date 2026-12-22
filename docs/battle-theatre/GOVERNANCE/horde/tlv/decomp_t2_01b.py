"""T2 series, batch 1 part b (T2-009 to T2-021)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T2_009():
    r = R('T2-009', tags='HN-HRL')
    s_r = r.look('10 rods or 165 feet in front of the wall in the 123rd NY and Ruger reports', r"(10|ten) rods|165 feet", read="no hit in the held text")
    r.el('time', 'Jul 1 evening', 'The 123rd NY lay on its arms the night of Jul 1; McDougall: the front line, about 40 paces in advance of the stone wall, "immediately built breastworks"', INF, CONF, ['r_arms', 'm_40'], scenario=['A', 'B'], note='the reports do not date the breastwork: the evening of Jul 1 (seed) or Jul 2 (the passage order) is carried as two scenarios')
    r.el('place', 'Lower Culp’s Hill, about 10 rods in front of a heavy stone wall', 'McDougall: the front line was about 40 paces in advance of the stone wall; the soldier\'s letter\'s about 10 rods (165 ft) is in no held text', INF, CONF, ['m_40'], scenario=['A', 'B'], search=[s_r])
    r.el('unit', '123rd NY (1st Brigade, 1st Division, XII Corps)', 'The 123rd New York reports that it lay on its arms that night', DOC, PART, ['r_arms'], note='the passage states the regiment\'s night, not its brigade and division')
    r.el('action', 'Begins its breastworks on the lower summit.', 'McDougall (brigade report): "when we immediately built breastworks"', DOC, PART, ['m_40'], note='the date and the lower summit are not in the passage')
    r.gap('plan note', 'Distance from a soldier’s letter (about 165 ft).', 'The distance of about 165 ft is from a soldier\'s letter', note='the letter is the HistoryNet page\'s (secondary); not held', search=[s_r])
    r.gap('plan note', 'The 123rd NY is also placed at Two Taverns on June 30 (see B.2.1).', 'The 123rd NY is placed at Two Taverns on Jun 30', note='the plan\'s cross-reference to the row of Jun 30; not part of this row\'s claim', tier=INF)
    return r


def T2_010():
    r = R('T2-010', tags='EPP; SS1')
    r.cite_re('e_det', 2, r"take possession of a wooded hill to my left, on a ?line with and commanding Cemetery Hill", expect='R467')
    s_s = r.look("Ewell ordering Johnson to extend the left and take Culp's Hill if unoccupied at dusk", r"johnson.{0,300}(culp|hill).{0,200}(unoccupied|take possession)|(take possession|unoccupied).{0,300}johnson", read="3 hits, all read, all in Ewell's report (pp. 445-446): (1) he determined, with Johnson's division, to take possession of a wooded hill to his left on a line with and commanding Cemetery Hill (no hour); (2) he represented to the commanding general that the hill was unoccupied, as reported by Lieutenants Turner and Early who had gone upon it; (3) on returning to his headquarters after 12 o'clock at night he sent orders to Johnson to take possession of this hill if he had not already done so. No order at dusk")
    r.el('time', 'Jul 1 ~19:00', "Johnson: late on the night of Jul 1 he moved along the Gettysburg railroad; Ewell: after 12 o'clock at night he sent Johnson the order", DOC, CONF, ['j_late', 'e_orders'], scenario=['A', 'B'], note='about 19:00-19:32 (the plan: EPP, SS1) against late at night (the reports): two scenarios, no default')
    r.el('place', 'East of town', 'Johnson moved along the Gettysburg railroad', DOC, PART, ['j_late'], note="the passage gives the direction of travel, not 'east of town'")
    r.el('unit', 'Johnson’s division (Ewell’s II Corps)', 'Johnson reports for his division; Ewell sent Johnson the order', DOC, SUP, ['j_late', 'e_orders'])
    r.el('action', 'Arrives at Gettysburg;', 'Johnson wrote that late on the night of Jul 1 he moved along the Gettysburg railroad', base=1, support=PART, note='the hour of arrival is the time element')
    r.el('action', 'Ewell orders it to extend the left and take Culp’s Hill if unoccupied.', 'Ewell determined, with Johnson\'s division, to take possession of a wooded hill to his left commanding Cemetery Hill; on returning to his headquarters after 12 o\'clock at night he sent orders to Johnson to take possession of it', DOC, CONF, ['e_det', 'e_orders'], scenario=['A', 'B'], search=[s_s], note='Ewell determined, with Johnson\'s division, to take the hill (no hour) and sent the order after 12 o\'clock at night; an order at dusk is in no held text')
    r.el('plan note', 'Arrival ‘about 19:00’ (EPP) vs ‘after sunset’ (SS1, about 19:32).', 'Two values of the arrival are carried; the reports give late on the night of Jul 1', DOC, CONF, ['j_late'], scenario=['A', 'B'])
    return r


def T2_011():
    r = R('T2-011', tags='OR-COULTER')
    r.cite_re('bax', 1, r"about 5 o'clock the brigade moved, with the division, from Cemetery Hill to the left and forward, near and parallel with the Emmitsburg road, where we formed in line of battle and made temporary breastworks", expect='Baxter')
    r.el('time', 'Jul 1 evening', 'Coulter: later in the evening the brigade moved toward the left; relieved about noon next day; about 7 o\'clock in the evening it moved to support the Third Corps (printed after the noon sentence)', DOC, CONF, ['c_eve', 'c_noon', 'c_7'], scenario=['A', 'B'], note='the 19:00 and 22:00 moves fall on Jul 1 (seed) or Jul 2 (passage order): two scenarios')
    r.el('place', 'Behind Cemetery Hill', 'The brigade moved toward the left and took position on the left of the Eleventh Corps', base=1, support=PART, note="'behind Cemetery Hill' is not worded in the passage")
    r.el('unit', 'Coulter’s 1st Brigade, Robinson’s division, I Corps', 'Coulter reports for the brigade (the report of Colonel Coulter, First Brigade, Robinson\'s division)', DOC, SUP, ['c_eve'])
    r.el('action', 'Builds breastworks,', 'The brigade remained there, having built breastworks, until relieved about noon next day', base=2)
    r.el('action', 'then moves left to support III Corps about 19:00', 'About 7 o\'clock in the evening the brigade moved to support the Third Corps', DOC, CONF, ['c_7'], scenario=['A', 'B'], note='the date (Jul 1 or Jul 2) is the conflict; the hour is in the passage')
    r.el('action', 'and reaches the Emmitsburg Road about 22:00.', "Baxter (a brigade of the same division): about 5 o'clock the brigade moved with the division from Cemetery Hill to the left and forward, near and parallel with the Emmitsburg road, formed line of battle and made temporary breastworks", DOC, PART, ['bax'], note="Baxter's brigade, not Coulter's: it gives 5 o'clock, not 22:00; no report of Coulter's brigade gives 22:00 or the road", search=[r.look('Coulter and the Emmitsburg road at 10 p. m.', r"coulter.{0,400}(emmitsburg road).{0,200}(10|ten) o.?clock|(10|ten) o.?clock.{0,300}coulter", read="1 hit, read: Baxter's report (p. 308): Colonel Coulter was assigned to the command of the First Brigade; about 5 o'clock Baxter's brigade moved with the division from Cemetery Hill to the left and forward, near and parallel with the Emmitsburg road, formed line of battle, made temporary breastworks and stayed until about 10 o'clock on the morning of the 2d. It is Baxter's brigade, not Coulter's, and gives 5 o'clock, not 22:00")])
    r.gap('plan note', 'Breastworks are a hasty work; dimensions are a gap.', 'The breastwork dimensions', note="the passage says only that breastworks were built; no dimension is in a held text (the plan's own statement of the gap)")
    return r


def T2_012():
    r = R('T2-012', tags='EPP; W-CH; W-D1')
    s_i = r.look('the 7th Indiana picket and an officer and a man captured at Culp\'s Hill', r"(seventh indiana|7th indiana).{0,300}(picket|captured)|(officer and a man|an officer and one man)", read="1 hit, read: a report on Keyes's operations (an experienced officer and a man of cool judgment, Colonel West): unrelated to Culp's Hill. No hit names the 7th Indiana as the picket or an officer and one man captured")
    r.el('time', 'Jul 1 after sunset', 'Johnson: after forming his line he sent a reconnoitering party; he moved late on the night of Jul 1', DOC, CONF, ['e_recon', 'j_late'], scenario=['A', 'B'], note="'after sunset' (about 19:00-19:32) against 'late at night': two scenarios")
    r.el('place', 'Base of Culp’s Hill', 'The party, on nearing the summit, was met by a superior force of the enemy', base=1, support=PART, note="the passage says 'nearing the summit'; the hill's name is in the row's own wording")
    r.el('unit', 'Johnson’s division reconnaissance party;', 'Johnson sent a reconnoitering party to the hill', base=1)
    r.gap('unit', '7th Indiana picket', 'The Union force was a 7th Indiana picket', search=[s_i], note='the reports do not name the unit')
    r.el('action', 'Recon finds Culp’s Hill held (I Corps / 7th Indiana picket);', 'The party was met by a superior force of the enemy near the summit', DOC, PART, ['e_recon'], note="'I Corps / 7th Indiana picket' is the row's wording, not the report's")
    r.el('action', 'an officer and a man are captured, the rest flee.', 'The superior force succeeded in capturing a portion of the party, the rest escaping', DOC, PART, ['e_recon'], note="'an officer and a man' is not in the passage; a portion is captured")
    r.el('plan note', 'Time ‘after sunset’ (SS1) vs ‘about 19:00’ (EPP).', 'Two clock values of the reconnaissance: after sunset (about 19:32) and about 19:00', INF, CONF, ['e_recon'], scenario=['A', 'B'])
    return r


def T2_013():
    r = R('T2-013', tags='ASTRO')
    N = 'computed with the project ephemeris (tools/bt/ephemeris.py, two methods); the plan says it is not independently checked against a USNO table'
    r.el('time', 'Jul 1 19:32 [DUSK]', 'Sunset 19:32 local mean time on Jul 1 1863', PROC, 'computed', (), note=N)
    r.el('place', 'All of the field', 'The sun sets for the whole field', PROC, 'computed', (), note='a geometric value of the site (39.83 N, 77.23 W)')
    r.el('unit', 'Sun', 'The sun', PROC, 'computed', (), note=N)
    r.el('action', 'Sunset (local mean time).', 'Sunset at 19:32 local mean time (the sun centre at -0.833 degrees)', PROC, 'computed', (), note=N)
    r.el('action', 'Civil twilight ends about 20:04; astronomical twilight ends about 21:33.', 'Civil twilight ends about 20:04 and astronomical twilight about 21:33 (the sun centre at -6 and -18 degrees)', PROC, 'computed', (), note=N)
    r.el('plan note', 'Computed by the environment note with astropy; not independently checked against a USNO table.', 'The values are computed with an ephemeris and not checked against a USNO table', PROC, 'computed', (), note="the plan's own statement")
    r.gap('plan note', 'Hills to the west make local sunset earlier by an estimated 10-20 minutes.', 'The hills to the west make the local sunset earlier by an estimated 10 to 20 minutes', tier=INF, note='an estimate; no held text and no terrain computation behind it')
    return r


def T2_014():
    r = R('T2-014', tags='ASTRO; STRAT; TEACH')
    N = 'computed with the project ephemeris (tools/bt/ephemeris.py), not independently checked against a table'
    r.el('time', 'Jul 1 ~19:53 [DUSK]', 'Moonrise about 19:53 local mean time on Jul 1 1863 (upper limb with refraction)', PROC, 'computed', (), note=N)
    r.el('place', 'All of the field', 'The moon rises over the whole field', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Moon (99% lit, one day past full)', 'The moon is 99.0 percent lit, one day past full', PROC, 'computed', (), note=N)
    r.el('action', 'Moonrise.', 'Moonrise about 19:53 local mean time', PROC, 'computed', (), note=N)
    r.gap('action', 'Cloud largely hid the moon this night.', 'Cloud largely hid the moon this night', tier=INF, note="rests on a 21:00 sky reading ('overcast') attributed to Jacobs through Nofi and a teaching page; the original sheets were not found (a failed lookup recorded 2026-11-04)")
    r.el('plan note', 'Rise time is computed; cloud statement is from Nofi/Jacobs’ 21:00 sky reading (overcast).', 'The rise time is computed; the cloud statement is a secondary reading of a 21:00 overcast sky', INF, 'unsupported', (), note='no held primary text gives the sky')
    r.gap('plan note', 'Darkest of the three nights.', 'This is the darkest of the three nights', tier=INF, note='a comparison of the cloud statement with the two later nights; the record holds no sky reading for them either')
    return r


def T2_015():
    r = R('T2-015', tags='EPP')
    r.notclaimed('(single weak source)', "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)")
    s_d = r.look("Johnson deciding at about 20:00 to attack in the morning", r"johnson.{0,300}(attack|assault).{0,100}(morning|daylight)|(attack|assault).{0,100}(morning|daylight).{0,300}johnson", read="5 hits, all read: Ewell directing Johnson to the Martinsburg road at Winchester (June); Lee's report that on Jul 3 Ewell was directed to assail the enemy's right at the same time as Longstreet; Andrews's battalion coming up with Johnson's division on the Cashtown road; Ewell: ordered to renew the attack at daylight Friday, Johnson reinforced; Rodes: all made ready to attack at daylight, then troops sent to Johnson. None records a decision of Johnson on the evening of Jul 1 to attack in the morning")
    r.el('time', 'Jul 1 ~20:00 [DUSK]', 'Johnson reported the reconnoitering party met a superior force; the hour of his decision is in no report', INF, X, (), search=[s_d], note="EPP's value; the Official Records give no hour for the decision")
    r.el('place', 'Culp’s Hill', 'The party, on nearing the summit, was met by a superior force', DOC, PART, ['e_recon'])
    r.el('unit', 'Johnson', 'Johnson reports for his division', DOC, SUP, ['e_recon'], note='the report is Johnson\'s own account of the party')
    r.el('action', 'Recon reports a superior Union force;', 'Johnson reported that his reconnoitering party met a superior force', base=1)
    r.gap('action', 'Johnson decides to attack in the morning.', 'Johnson decides to attack in the morning', search=[s_d], tier=INF, note='the Official Records do not record a decision at that hour; two scenarios (A about 20:00; B Ewell and Lee in the small hours) are carried', )
    return r


def T2_017():
    r = R('T2-017', tags='SS1; W-CEMR')
    s_w = r.look("Birney's division arriving about 20:00 or at dusk on Jul 1", r"birney.{0,300}(20:00|8 p\. ?m|dusk)|(8 p\. ?m|dusk).{0,200}birney", read="no hit stating that Birney arrived at 8 p. m. or dusk on Jul 1; his own report gives 5.30 p. m.")
    r.el('time', 'Jul 1 dusk (about 20:00) [DUSK]', 'Birney: "My command reached Gettysburg at 5.30 p. m."', DOC, 'contradicted', ['b_530'], scenario=['A', 'B'], search=[s_w], note='about 20:00 (the plan, W-CEMR) is contradicted by the division commander\'s own 5.30 p. m.')
    r.el('place', 'Cemetery Ridge via the Emmitsburg Road', 'Birney: my command reached Gettysburg', DOC, PART, ['b_530'], note='the place of arrival in the passage is Gettysburg; the road and the ridge are not named')
    r.el('unit', 'Birney’s division, III Corps', 'Birney reports for his division of the Third Corps', DOC, SUP, ['b_530'])
    r.el('action', 'Arrives.', 'The command reached Gettysburg at 5.30 p. m.', base=1)
    r.el('plan note', 'Wikipedia’s Cemetery Ridge page gives III Corps about 20:00 and II Corps about 22:30 on July 1; this contradicts the II Corps July 2 morning arrival in the OR-based rows and is carried in B.2.5.', 'Hancock: the Second Corps bivouacked for the night of Jul 1 about 3 miles in rear of the town', DOC, 'contradicted', ['h_bivouac'], note="the 22:30 arrival of the II Corps on Jul 1 (a Wikipedia page, not a source) is contradicted by Hancock's report that it bivouacked three miles in rear")
    return r


def T2_019():
    r = R('T2-019', tags='EPP')
    r.notclaimed('(single weak source)', "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)")
    s_l = r.look("Lee ordering Ewell to disengage from the town and shift to the right at about 20:30", r"lee.{0,300}ewell.{0,300}(draw|shift|move).{0,100}right|ewell.{0,200}orders.{0,100}soon after dark", read="1 hit, read: Ewell's own report, already cited: he received orders soon after dark to draw his corps to the right; the passage names no hour and does not say the order came from Lee at 20:30")
    r.gap('time', 'Jul 1 ~20:30 [NIGHT]', 'The order comes about 20:30', search=[s_l], tier=INF, note='the report says soon after dark; 20:30 is an interpolation (sunset 19:32 LMT, civil dusk 20:04)')
    r.el('place', 'Confederate headquarters', 'Ewell received the orders (on his own front)', DOC, PART, ['e_dark'], note="the report does not name the headquarters' place")
    r.el('unit', 'Lee to Ewell', 'Ewell received orders (the sender is not named in the passage)', DOC, PART, ['e_dark'], note='Lee is not named as the sender in the quoted words')
    r.el('action', 'Orders Ewell to disengage from the town and shift to the Confederate right.', 'I received orders soon after dark to draw my corps to the right, in case it could not be used to advantage where it was', base=1)
    return r


def T2_020():
    r = R('T2-020', tags='EPP')
    r.notclaimed('(single weak source)', "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)")
    r.gap('time', 'Jul 1 ~21:00 [NIGHT]', 'The encounter occurred about 21:00', tier=INF, note="an interpolation of the plan between the 15:00 departure and the bivouac at 1 a. m. of Jul 2 (Humphreys' own times)")
    r.el('place', 'Black Horse Tavern road', 'Upon approaching the Black Horse Tavern Humphreys found himself in the immediate vicinity of the enemy, who occupied the road in strong force', base=1)
    r.el('unit', 'Humphreys’s division (III Corps)', 'Humphreys reports for his division', DOC, SUP, ['h_bht'])
    r.el('action', 'Runs into Confederate troops,', 'Humphreys found himself in the immediate vicinity of the enemy, who occupied the road in force', base=1)
    r.el('action', 'counter-marches and takes another route.', "The division was bivouacking at 1 a. m. on Jul 2 (the report's own words for the end of the night march)", DOC, PART, ['h_biv'], note="the reversal and the other route are in the report's text but not in the two quoted passages; not re-quoted here")
    return r


def T2_021():
    r = R('T2-021', tags='OR-ONEAL; OR-RODES; OR-RAMSEUR; OR-DOLES')
    r.el('time', 'Jul 1 night [NIGHT]', 'Here I rested that night (O\'Neal)', DOC, SUP, ['o_rest'])
    r.el('place', 'Oak Ridge approaches and town streets', 'Doles and Ramseur: form line of battle in a street in Gettysburg running east and west; Rodes: along one of the principal streets', DOC, SUP, ['d_street', 'r_street', 'ro_street'])
    r.el('unit', 'O’Neal’s brigade; Rodes, Ramseur, Doles', 'The reports are those of O\'Neal, Rodes, Ramseur and Doles', DOC, SUP, ['o_rest', 'ro_street', 'r_street', 'd_street'])
    r.el('action', 'O’Neal is recalled and rests beyond the railroad.', 'O\'Neal was recalled, ordered to form his brigade beyond the railroad, and rested there that night', base=1)
    r.el('action', 'Rodes’s other brigades halt on an east-west street in town and set up a line.', "Ramseur and Doles halted and formed line in a street running east and west; Rodes gives no direction of the street and the report puts Iverson and Daniel elsewhere", DOC, PART, ['r_street', 'd_street', 'ro_street'], note='east-west is stated for Doles and Ramseur only; Iverson and Daniel are not covered')
    return r


ROWS = [T2_009, T2_010, T2_011, T2_012, T2_013, T2_014, T2_015, T2_017, T2_019, T2_020, T2_021]
