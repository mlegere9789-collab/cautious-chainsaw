"""T2 series, batch 4 part c (T2-120 to T2-132)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T2_120():
    r = R('T2-120', tags='PHIF; HESS')
    r.el('time', 'Jul 2 ~15:00', 'Meade: the enemy opened on Sickles with several batteries in his front and on his flank (no hour in the passage)', DOC, PART, ['m_open'])
    r.el('place', 'Peach Orchard', "Meade: on Sickles's front and flank (the Peach Orchard is not named in the passage)", DOC, PART, ['m_open'])
    r.el('unit', 'Union artillery; Confederate batteries', "Meade: the enemy opened on Sickles with several batteries", DOC, PART, ['m_open'])
    r.gap('action', 'Union artillery opens on Longstreet’s arriving divisions;', "Union artillery opens on Longstreet's arriving divisions about 15:00", tier=INF, note="Clark's fire on the passing column is about 14:00 (row T2-107)")
    r.el('action', 'Confederate batteries open on Sickles’s line as Meade talks with him.', 'The enemy opened on Sickles with several batteries in his front and on his flank (Meade)', base=1)
    return r


def T2_122():
    r = R('T2-122', tags='ENV-WX; ENV-SMOKE')
    N = "a procedural reconstruction (the plan's own statement: inferred from the sourced wind direction; the wind rests on secondary summaries of Jacobs)"
    r.el('time', 'Jul 2 afternoon', 'The afternoon of Jul 2', PROC, 'procedural', (), note=N)
    r.el('place', 'Whole field', 'The whole field', PROC, 'procedural', (), note=N)
    r.el('unit', 'Smoke and dust', 'Smoke and dust', PROC, 'procedural', (), note=N)
    r.el('action', 'Light south to south-southwest breeze drives smoke toward north-northeast; columns on dry roads raise dust; smoke pools in low ground.', 'A light south to south-southwest breeze drives smoke toward north-northeast; columns on dry roads raise dust; smoke pools in low ground', PROC, 'procedural', (), note=N)
    r.el('action', 'Visibility inside batteries tens of metres.', 'Visibility inside the batteries is tens of metres', PROC, 'procedural', (), note=N)
    r.gap('plan note', 'Smoke drift is inferred from the sourced wind direction; sector-by-sector smoke accounts were not found.', 'Sector-by-sector smoke accounts', tier=INF, note="the plan's own statement that none was found")
    return r


def T2_124():
    r = R('T2-124', tags='SS-WENTZ; ALEXR')
    r.el('time', 'Jul 2 afternoon', 'Taylor: about 4 p. m. he was ordered into position within 500 yards of the enemy\'s batteries', base=1)
    r.gap('place', 'Wentz farm, Wheatfield Road', 'The position is at the Wentz farm on the Wheatfield Road', tier=INF, note='the farm is not named in the passage; SS-WENTZ is a lead')
    r.el('unit', 'Taylor’s Virginia battery', 'Taylor reports for his battery', DOC, SUP, ['ta_500'])
    r.gap('action', 'Positioned north of the house; the house is ‘relatively unscathed’.', 'The battery is positioned north of the house and the house is relatively unscathed', tier=INF, note='not in the passage; the lead is not a text held')
    r.el('plan note', 'Hour not stated; Taylor is one of Huger’s batteries opening about 16:00.', "Taylor: about 4 p. m. I was ordered into position within 500 yards of the enemy's batteries; I opened upon the batteries with my four Napoleons, firing canister and spherical case", DOC, PART, ['ta_500', 'ta_nap'], note='the hour of 4 p. m. is stated; Huger is not named in the quoted words')
    return r


def T2_126():
    r = R('T2-126', tags='SS2')
    r.cite_re('sy_ord', 1, r"I was at once ordered to throw my whole corps to that point and hold it at all hazards", expect='R187')
    r.cite_re('wd_w', 1, r"the leading regiment, under the direction of General Warren, chief engineer Army of the Potomac, was led to the left, up on what is known as Round Top ridge", expect='R')
    r.el('time', 'Jul 2 ~16:00', "Sykes: at 3 p. m. General Meade sent for me; the enemy formed, opened the battle, and I was at once ordered to throw my whole corps to that point", DOC, PART, ['sy_3', 'sy_ord'], note='3 p. m. for the summons; about 16:00 for the order is not stated')
    r.el('place', 'Army headquarters', 'General Meade sent for me, and while myself and other corps commanders were conversing with him', base=1, support=SUP)
    r.el('unit', 'Warren; Sykes; Meade', 'Sykes with General Meade and other corps commanders; General Warren of the staff of General Meade (Barnes); General Warren, chief engineer, directing a regiment (Weed)', DOC, SUP, ['sy_3', 'ba_war', 'wd_w'])
    r.el('action', 'Meade orders Sykes forward (before 16:00)', 'Sykes: at 3 p. m. Meade sent for me; the enemy opened the battle; I was at once ordered to throw my whole corps to that point and hold it at all hazards', DOC, SUP, ['sy_3', 'sy_ord'], note='the order is stated; whether it was before 16:00 is the same 3 p. m. summons')
    r.el('action', 'and sends Warren to Little Round Top.', 'Barnes: General Warren, of the staff of General Meade, came up, riding rapidly from the left, and pointing out the round top urged the importance of assistance; Weed: the leading regiment, under the direction of General Warren, was led up on what is known as Round Top ridge', DOC, PART, ['ba_war', 'wd_w'], note="Warren's presence and direction are documented; that Meade sent him there is not")
    return r


def T2_127():
    r = R('T2-127', tags='SS2')
    r.cite_re('sy_ord', 1, r"I was at once ordered to throw my whole corps to that point and hold it at all hazards", expect='R187')
    r.cite_re('wd_w', 1, r"the leading regiment, under the direction of General Warren, chief engineer Army of the Potomac, was led to the left, up on what is known as Round Top ridge", expect='R')
    s_g = r.look('Longstreet having 36 guns open, Hood and McLaws deployed', r"(36|thirty-six) (guns|pieces)",
                 read="2 hits, both read: a regiment's list of captured arms ('36 guns' meaning small arms among horses, saddles and sabers); a dispatch of Ewell's, Longstreet's and Hill's strengths in pieces in June. Neither gives 36 guns opening on Jul 2 afternoon")
    r.el('time', 'Jul 2 ~16:00', "Lee: about 4 p. m. Longstreet's batteries opened and soon afterward Hood's division, on the extreme right, moved to the attack", base=1)
    r.el('place', 'Seminary Ridge', "Lee: Longstreet's batteries opened; Hood's division on the extreme right (Seminary Ridge is not named in the passage)", DOC, PART, ['le_4pm'])
    r.el('unit', 'Hood, McLaws deployed; 36 guns open', "Hood's division on the extreme right moved to the attack (Lee); McLaws is not in the passage", DOC, PART, ['le_4pm'])
    r.gap('action', 'Hood and McLaws are deployed and 36 guns open;', 'Hood and McLaws are deployed and 36 guns open (the count of guns)', search=[s_g], tier=INF, note="Lee: Longstreet's batteries opened; the count of 36 is in no held text")
    r.el('action', 'Meade orders Sykes forward and sends Warren to Little Round Top.', 'Sykes: I was at once ordered to throw my whole corps to that point and hold it at all hazards; Weed: the regiment was led up on Round Top ridge under the direction of General Warren', DOC, PART, ['sy_ord', 'wd_w'], note="the order to Sykes is stated; Meade's sending of Warren is not")
    return r


def T2_128():
    r = R('T2-128', tags='SS2; PADRE')
    s_h = r.look("Hood asking three or four times to turn Round Top, and Longstreet refusing", r"hood.{0,400}(suggest|propos|request|urge|desir).{0,300}(turn|flank|right|round top|enemy.s left)",
                 read="2 hits, both read: a battery report that Anderson's brigade of Hood's division charged it (Jul 2, Devil's Den); the testimony at the Winchester inquiry (Milroy's colonel and the flags). Neither is a request of Hood to turn Round Top")
    r.gap('time', 'Jul 2 ~16:00', 'The protest is at about 16:00', search=[s_h], tier=INF)
    r.gap('place', 'Hood: protest', "Hood's protest on the Confederate right", search=[s_h], tier=INF)
    r.gap('unit', 'Hood; Longstreet', 'Hood and Longstreet', search=[s_h], tier=INF)
    r.gap('action', 'Hood asks three or four times to turn Round Top; Longstreet refuses.', 'Hood asks three or four times to turn Round Top; Longstreet refuses', search=[s_h], tier=INF, note='a memoir not held as text; the verbatim re-check is pending')
    r.gap('plan note', 'Three appeals (SS2) vs a fourth appeal (Padre Steve).', 'Three appeals against a fourth appeal', tier=INF, note='two modern pages; no held text')
    return r


def T2_129():
    r = R('T2-129', tags='SS2; NPS11; W-D2; ECW-BENNER; W-ECH')
    r.cite_re('lat_held', 2, r"Major Latimer held his ground till several of his pieces had been silenced .{1,4} the loss of the gunners")
    r.cite_re('lat_four', 2, r"most of the guns were then withdrawn, leaving four guns on the hill to repel any advance of the enemy.s infantry.{0,300}of which wound he has since died")
    s_b = r.look("Benner's Hill in the Official Records", r"benner", read=None)
    r.el('time', 'Jul 2 ~16:00', "Ewell: about 5 p. m., when General Longstreet's guns opened, General Johnson commenced a heavy cannonade from Andrews' battalion; Johnson's own 4 p. m. is not re-found", DOC, CONF, ['ew_5'], scenario=['A', 'B'], note='about 16:00 or about 17:00: two scenarios')
    r.el('place', 'Benner’s Hill', "Latimer held his ground on a hill until several pieces were silenced; the name Benner's Hill is not in the passages", DOC, PART, ['lat_held'], search=[s_b])
    r.el('unit', 'Latimer’s artillery battalion (14 guns per SS2; four batteries per NPS; about 20 guns in five batteries per ECW)', 'This battalion of artillery was under the immediate command of Maj. J. W. Latimer (Andrews); the gun count is in no held text', DOC, CONF, ['an_lat'], scenario=[], note='14 guns, four batteries and about 20 guns in five batteries are three secondary values; no scenario ids are carried by the record')
    r.el('action', 'Opens a counterbattery duel with Cemetery Hill / Culp’s Hill batteries (37 Union guns).', "Ewell: General Johnson commenced a heavy cannonade from Andrews' battalion; Latimer held his ground until several of his pieces were silenced for loss of gunners", DOC, PART, ['ew_5', 'lat_held'], note="'37 Union guns' is in no held text")
    r.el('action', 'Latimer mortally wounded (dies Aug. 1 of gangrene).', 'Latimer was severely wounded in the arm, of which wound he has since died', DOC, PART, ['lat_four'], note='the wound and the death are stated; Aug. 1 and gangrene are not')
    r.el('action', 'Withdrawn after about two hours (SS2) or silenced soon (NPS); by dusk only four guns remain when Johnson’s infantry passes.', 'Most of the guns were withdrawn, leaving four guns on the hill to repel any advance of the enemy\'s infantry; Latimer again opened with the four guns to cover the advance of our infantry', DOC, PART, ['lat_four', 'lat_held'], note='four guns left is stated; about two hours and dusk are not')
    r.gap('action', 'Union lunettes on East Cemetery Hill protect the guns.', 'Union lunettes on East Cemetery Hill protect the Union guns', tier=INF, note="'lunettes' is in no held text of Cemetery Hill (row T2-084)")
    r.el('plan note', 'Gun counts and duration conflict.', 'The gun count (14, four batteries, about 20) and the duration (about two hours or silenced soon) differ among the secondary sources; Latimer held until several pieces were silenced', DOC, CONF, ['lat_held', 'lat_four'], scenario=['A', 'B'])
    return r


def T2_132():
    r = R('T2-132', tags='W-15NY')
    r.cite_re('ha_ord', 1, r"I was ordered by Major McGilvery to go to the front with him, to take a position in the line of battle", expect='R321')
    r.cite_re('ha_loss', 1, r"killing 3 of my men and wounding 5, also killing 13 horses", expect='R321')
    r.cite_re('ha_canis', 1, r"I then changed to canister, repulsing the attack made on my battery.{0,200}advanced on me a second time, and were repulsed", expect='R321')
    s_k = r.look('Lieutenant Knox pulling a gun off by hand', r"knox.{0,300}(gun|piece).{0,100}(hand|rope|drag|saved|brought)", read=None)
    r.el('time', 'Jul 2 ~16:00', 'Hart: on the 2d I was ordered by Major McGilvery to go to the front (no hour in the passage)', DOC, PART, ['ha_ord'], note='16:00, 16:30 and 17:30 are not in Hart\'s report')
    r.el('place', 'Peach Orchard, Wheatfield Road facing south', 'Hart: General Hunt ordered me to take a position on the left of the peach orchard', DOC, PART, ['ha_pos'], note='the Wheatfield Road and the facing are not in the passage')
    r.el('unit', 'Hart’s 15th NY Battery', 'Hart reports for the Fifteenth Independent New York Light Battery', DOC, SUP, ['ha_ord'])
    r.el('action', 'Ordered forward at 16:00; Hunt places it in the Peach Orchard on the Wheatfield Road facing south about 16:30.', 'Hart: ordered by Major McGilvery to the front; General Hunt ordered me to take a position on the left of the peach orchard', DOC, PART, ['ha_ord', 'ha_pos'], note='the hours are not stated')
    r.el('action', 'Fires canister and repels two charges about 17:30;', 'Hart: I then changed to canister, repulsing the attack made on my battery; they reformed and advanced on me a second time, and were repulsed', DOC, PART, ['ha_canis'], note='canister and two repulses are stated; the hour 17:30 is not')
    r.gap('action', 'fights over two hours;', 'The battery fights over two hours', tier=INF, note='Hart gives no duration')
    r.el('action', '16 of 70 men hit; 25 horses; enough horses for three guns;', 'Hart: killing 3 of my men and wounding 5, also killing 13 horses', DOC, CONF, ['ha_loss'], scenario=['A', 'B'], note='the seed has 16 of 70 men and 25 horses; Hart reports 3 killed, 5 wounded and 13 horses killed: two scenarios')
    r.el('action', 'Lt. Knox pulls a gun off by hand.', "Hart mentions the brave and gallant conduct of Lieutenant Knox of his battery; the passage does not say he pulled a gun off by hand", DOC, PART, ['ha_ord'], search=[s_k], note='the mention of Knox is in the report; the act is in no held text')
    return r


ROWS = [T2_120, T2_122, T2_124, T2_126, T2_127, T2_128, T2_129, T2_132]
