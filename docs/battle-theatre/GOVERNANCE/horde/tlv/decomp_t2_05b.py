"""T2 series, batch 5 part b (T2-147 to T2-160)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T2_147():
    r = R('T2-147', tags='AR')
    r.gap('time', 'Jul 2 ~16:30', 'Ward gives the order about 16:30', tier=INF, note="Ward's passage gives no hour")
    r.el('place', 'Devil’s Den', "Ward ordered those on the left not to fire at a longer distance than 200 yards (the left of his brigade)", DOC, PART, ['wa_200'], note="the passage does not name Devil's Den")
    r.el('unit', 'Ward’s brigade (Hobart Ward)', 'Ward reports for his brigade', DOC, SUP, ['wa_200'])
    r.el('action', 'Ward orders fire held until about 200 yards', 'Ward ordered those on the left not to fire at a longer distance than 200 yards', base=1)
    r.gap('action', '(the average engagement range at Gettysburg).', 'The average engagement range at Gettysburg was about 200 yards', tier=INF, note='a single secondary source')
    r.gap('plan note', 'American Rifleman; single source.', 'American Rifleman, a single secondary source, gives the average range', tier=INF, note='a magazine; not a held text')
    return r


def T2_150():
    r = R('T2-150', tags='NPS6; W-DEN; GD-SMITH')
    s_b = r.look("Benning's 2nd and 17th Georgia advancing down the Plum Run valley", r"benning.{0,600}(second|2d|2nd).{0,80}(seventeenth|17th)", read="2 hits, both read: a Georgia regiment's report of its place in Benning's brigade on Jul 1 to 2 (marching to the right, preparatory to the fight of Jul 2); the Confederate order of battle (Benning's brigade: 2d, 15th, 17th and 20th Georgia). Neither places the 2nd and 17th Georgia in the Plum Run valley or against Smith's guns")
    r.el('time', 'Jul 2 ~17:00', 'Egan: the regiment was moved across a wheatfield in front of Winslow\'s battery to a ravine (no hour in the passage)', DOC, PART, ['eg_rav'])
    r.el('place', 'Plum Run valley, Slaughter Pen', 'Egan: a ravine bounded on the left by high hills and on the right by a gentle ridge', base=1, support=PART, note="Plum Run and the Slaughter Pen are not named in the passage")
    r.gap('unit', 'Benning’s 2nd and 17th Georgia (Hood’s second line); Smith’s valley guns', "Benning's 2nd and 17th Georgia of Hood's second line; Smith's valley guns", search=[s_b], tier=INF)
    r.gap('action', 'Advance down Plum Run valley; Smith’s two guns fire canister;', "The Georgians advance down the Plum Run valley; Smith's two guns fire canister", search=[s_b], tier=INF)
    r.el('action', 'the 40th NY drives them back to Devil’s Den.', "Egan (40th New York): moved across a wheatfield in front of Winslow's battery to a ravine; the report has the 40th forced to withdraw after the 4th Maine, not driving the Georgians back", DOC, CONF, ['eg_rav'], scenario=[], note="the outcome of the row (the 40th drives them back) is overstated against the report")
    return r


def T2_152():
    r = R('T2-152', tags='NPS6; NPS8')
    r.el('time', 'Jul 2 ~16:30 to 17:30', 'Longstreet: Anderson severely wounded and obliged to leave the field; de Trobriand extended his right (no hours in these passages)', DOC, PART, ['lo_and', 'dt_17'])
    r.el('place', 'Hood’s left', "De Trobriand: moved the Seventeenth Maine across a wheatfield to fill a gap", base=2, support=PART, note="Hood's left is the plan's phrase")
    r.el('unit', 'G. T. Anderson’s brigade', "Longstreet: Brig. Gen. G. T. Anderson, of Hood's division, was severely wounded", base=1, support=PART)
    r.gap('action', 'Hits the gap by Trobriand’s brigade and is repulsed;', "Anderson's brigade hits the gap by de Trobriand's brigade and is repulsed", tier=INF, note='not stated in these passages')
    r.el('action', 'Anderson wounded.', 'G. T. Anderson was also severely wounded, and obliged to leave the field', base=1)
    return r


def T2_153():
    r = R('T2-153', tags='SS2; SS-HAZ; SS-HAZ2; NPS-HAZ')
    r.cite_re('wd_haz', 1, r"Hazlett.s battery ascended the ridge immediately in rear of this regiment \(the One hundred and fortieth New York Volunteers, Col\. P\. H\. O.Rorke commanding\), and went into battery on the summit", expect='R')
    s_d = r.look('the guns unable to depress; an epaulement; ammunition run up from the caissons', r"hazlett.{0,400}(depress|epaulement|caisson)|(depress).{0,200}(hazlett|round top)", read=None)
    r.el('time', 'Jul 2 ~17:00', 'Hunt: the artillery of the Fifth Corps arrived on the field between 4 and 5 p. m.', DOC, CONF, ['hu_haz'], scenario=['A', 'B'], note='opening about 17:00 (SS2) or about 17:45 (monument): two scenarios')
    r.el('place', 'Little Round Top crest', "Garrard (brigade report): Hazlett's battery ascended the ridge and went into battery on the summit", DOC, SUP, ['wd_haz'])
    r.el('unit', 'Hazlett’s Battery D, 5th US (six 10-pdr Parrotts; four guns per one source)', 'Hunt: Hazlett\'s (D, Fifth United States, six 10-pounders)', DOC, CONF, ['hu_haz'], scenario=[], note='six 10-pounders (Hunt) against four guns (one secondary source); Parrott is the plan\'s word')
    r.el('action', 'Marched about 16:30 to the rear of Barnes’s division, hauled up the slope (one gun driven to the summit, the rest effectively carried), opens fire about 17:45 per monument.', "Hunt: the Fifth Corps artillery arrived between 4 and 5 p. m.; the brigade report: the battery ascended the ridge in rear of the 140th New York and went into battery on the summit", DOC, PART, ['hu_haz', 'wd_haz'], note='the ascent is stated; how the guns were hauled and the opening at 17:45 are not')
    r.gap('action', 'The guns cannot depress to fire on close infantry.', 'The guns cannot depress to fire on close infantry', search=[s_d], tier=INF)
    r.gap('action', 'No ... prepared epaulement is documented.', 'No prepared epaulement is documented', search=[s_d], tier=INF, note="the plan's statement of absence; none in the held text either")
    r.gap('plan note', 'Opening time 17:00 (SS2) vs 17:45 (monument); gun count 4 vs 6. Ammunition run up from the caissons below.', 'Opening time 17:00 against 17:45; gun count 4 against 6; ammunition run up from the caissons below', search=[s_d], tier=INF, note='the opening times and the gun count are carried as scenarios in the elements above; the ammunition supply is in no held passage')
    return r


def T2_156():
    r = R('T2-156', tags='W-D2')
    r.el('time', 'Jul 2 ~17:00', 'Kershaw: about 4 o\'clock, when I received orders to advance, I moved at once', DOC, CONF, ['k_4'], scenario=['A', 'B'], note='about 17:00 or about 16:00: two scenarios')
    r.el('place', 'Rose farm, Wheatfield', "Kershaw's advance (the Rose farm and the Wheatfield are not named in the passage)", DOC, PART, ['k_4'])
    r.el('unit', 'Longstreet orders McLaws to send Kershaw, then Barksdale', "Kershaw: about 4 o'clock, when I received orders to advance, I moved at once; the sender and the order of the brigades (Kershaw, then Barksdale) are not in the passage", DOC, PART, ['k_4'])
    r.gap('action', 'Begins the en echelon attack.', 'The en echelon attack begins with Kershaw, then Barksdale', tier=INF, note='not stated in the passage read')
    r.gap('plan note', 'Step-off minutes for Kershaw, Barksdale and Wofford are gaps.', 'The step-off minutes of Kershaw, Barksdale and Wofford', tier=INF, note="the plan's own statement; Kershaw's about 4 o'clock is the only hour in the held passages")
    return r


def T2_157():
    r = R('T2-157', tags='GDKER; NPS9; ABT-WF2')
    r.el('time', 'Jul 2 ~17:00', 'McGilvery: at about 5 o\'clock a heavy column of rebel infantry made its appearance in a grain-field about 850 yards in front', base=2)
    r.el('place', 'Wheatfield Road, Rose farm', "McGilvery: a grain-field about 850 yards in front (the Wheatfield Road and the Rose farm are not named)", DOC, PART, ['mc_grain'])
    r.el('unit', 'Kershaw’s right and left wings; McGilvery’s guns', "Kershaw's line and the order given only to Colonel Aiken; McGilvery's guns", DOC, SUP, ['k_aik', 'mc_grain'])
    r.el('action', 'Left wing wheels toward the artillery; a mistaken order turns the 2nd SC toward the Wheatfield;', 'Kershaw: an order given only to Colonel Aiken was extended along the left of the line, and checked its advance', base=1, support=PART, note='the extension of an order along the left is stated; the wheel toward the artillery and the 2nd SC are not')
    r.gap('action', 'McGilvery’s guns hit the flank.', "McGilvery's guns hit Kershaw's flank", tier=INF, note='inference of the plan; McGilvery reports a column in a grain-field')
    return r


def T2_158():
    r = R('T2-158', tags='SS2D; SWB2; SWB3; W-CH')
    s_g = r.look("McIntosh dismounting at a stone wall; the 1st New Jersey using revolvers; Gregg withdrawing about 22:00", r"(first new jersey|1st new jersey).{0,400}(revolver|carbine.{0,50}ammunition)|(gregg).{0,400}(10 p\. ?m|22:00|ten o.clock).{0,200}(baltimore)", read=None)
    r.el('time', 'Jul 2 ~17:00 to 22:00', "Gregg: an increased force of dismounted skirmishers was placed to the right and left of the turnpike (no hour); Walker: the Fifth Regiment was deployed as skirmishers and advanced in the direction of the town (hour not quoted)", DOC, PART, ['gr_dis', 'wal_adv'])
    r.el('place', 'Brinkerhoff Ridge, Hanover Road, Low Dutch Road', 'Gregg: to the right and left of the turnpike', DOC, PART, ['gr_dis'], note="the turnpike is the Hanover pike; the ridge and the Low Dutch Road are not named")
    r.el('unit', 'D. M. Gregg’s division: 2nd Va (Stonewall Brigade, Walker)', "Walker (Stonewall Brigade): the Fifth Regiment, Lieutenant-Colonel Williams commanding, was deployed as skirmishers; the 2nd Virginia is the regiment of the plan", DOC, PART, ['wal_adv', 'gr_dis'], note="the 5th Virginia, not the 2nd, is the regiment in the quoted passage (the note of the record: OCR-uncertain)")
    r.el('action', 'drives back the 10th NY;', "The 10th NY was thrown forward by J. I. Gregg (row T2-117); the Virginians advanced as skirmishers toward the town", DOC, PART, ['wal_adv'], note='the driving back of the 10th NY is not stated in the passage')
    r.el('action', 'McIntosh dismounts and reaches a stone wall;', 'Gregg: an increased force of dismounted skirmishers was placed to the right and left of the turnpike', DOC, PART, ['gr_dis'], note="McIntosh's report is not in the index; the stone wall is not in the passage")
    r.gap('action', '1st NJ (two dismounted battalions) and 3rd PA north of the road 1st NJ runs low on carbine ammunition and uses revolvers; a final night attack; Gregg withdraws about 22:00 to the Baltimore Pike, 1 mile east of Rock Creek.', "The 1st NJ (two dismounted battalions) and 3rd PA north of the road; the 1st NJ runs low on carbine ammunition and uses revolvers; a final night attack; Gregg withdraws about 22:00 to the Baltimore Pike, 1 mile east of Rock Creek", search=[s_g], tier=INF)
    r.gap('plan note', 'The Stonewall Brigade site says the Union force was cavalry but does not name Gregg; Wikipedia names Gregg. 2nd Va identification via Stone Sentinels Gregg page and the Stonewall Brigade site. Only a handful of Union cavalry losses recorded for July 2.', 'The identification of the 2nd Virginia and of Gregg rests on a regimental site and Wikipedia; only a handful of Union cavalry losses are recorded for Jul 2', tier=INF, note='secondary sources; no held text')
    return r


def T2_160():
    r = R('T2-160', tags='W-D2')
    r.cite_re('bi_3mi', 1, r"with the assistance of the Third Maine, .{1,6} the Second Brigade, and the Third Michigan, .{1,6} the Third Brigade of this division, held the peach orchard until nearly dusk", expect='R133')
    r.el('time', 'Jul 2 ~17:00 to 17:30', 'Birney: the Third Michigan held the Peach Orchard until nearly dusk', DOC, PART, ['bi_3mi'], note="the fight's hours 17:00 to 17:30 are not in the passages")
    r.el('place', 'Peach Orchard', 'Pierce\'s colonel moved the regiment by the right flank to the left of the peach orchard (as skirmishers); Birney: the Third Michigan held the Peach Orchard until nearly dusk', DOC, SUP, ['pi_skm', 'bi_3mi'])
    r.el('unit', '3rd Michigan (Pierce) vs Kershaw’s brigade', 'The Third Michigan, from the Third Brigade of the division (Pierce\'s colonel); the opponent Kershaw is not named in the passages', DOC, PART, ['pi_skm', 'bi_3mi'])
    r.el('action', 'Fighting.', 'Birney: the Third Michigan, with the Third Maine, held the Peach Orchard until nearly dusk', DOC, PART, ['bi_3mi'])
    return r


ROWS = [T2_147, T2_150, T2_152, T2_153, T2_156, T2_157, T2_158, T2_160]
