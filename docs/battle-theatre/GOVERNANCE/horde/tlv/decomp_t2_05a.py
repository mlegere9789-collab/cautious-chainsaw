"""T2 series, batch 5 part a (T2-134 to T2-146)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'


def T2_134():
    r = R('T2-134', tags='W-LRT; NPS7')
    r.el('time', 'Jul 2 ~16:00 to 16:30', 'Barnes: General Warren came up and urged assistance at the round top; he immediately directed Colonel Vincent to proceed to that point with his brigade (no hour)', DOC, PART, ['ba_vin'])
    r.el('place', 'Behind the Union left', "Barnes: the brigade proceeded to the round top toward the left", DOC, PART, ['ba_vin'])
    r.el('unit', 'Sykes, Barnes, Vincent (3rd Brigade, 1st Division, V Corps)', 'Barnes (First Division) directed Colonel Vincent, commanding the Third Brigade; Sykes is named in the same report as yielding to Warren\'s request', DOC, SUP, ['ba_vin'])
    r.el('action', 'Sykes sends a messenger to Barnes; Vincent intercepts it and moves his brigade without Barnes’s permission.', 'Barnes: I immediately directed Colonel Vincent to proceed to that point with his brigade; the account of an interception is in no held report (Vincent left no Gettysburg report)', DOC, CONF, ['ba_vin'], scenario=['A', 'B'], note='two readings carried: Vincent moves on his own, or Barnes directs him; no default')
    return r


def T2_135():
    r = R('T2-135', tags='ASTRO')
    r.el('time', 'Jul 2 16:00', 'Sun altitude 37.867 degrees, azimuth 269.84 degrees at 16:00 local mean time on Jul 2', PROC, 'computed', (), note=EPH)
    r.el('place', 'Peach Orchard and Houck’s Ridge', 'The sun over the Peach Orchard and the ridge (a geometric value of the site)', PROC, 'computed', (), note='South Mountain is not modelled')
    r.el('unit', 'Sun', 'The sun', PROC, 'computed', (), note=EPH)
    r.el('plan note', 'Computed.', 'The values are computed', PROC, 'computed', (), note=EPH)
    r.el('action', 'Sun altitude 37.9 deg, azimuth 270 (due west): shining into Union faces.', 'Altitude 37.9 degrees and azimuth 270 degrees (due west) at 16:00; the light falls into the faces of troops looking west', PROC, 'computed', (), note=EPH)
    return r


def T2_136():
    r = R('T2-136', tags='CHAM')
    r.el('time', 'Jul 2 late afternoon', 'Somewhere near 4 p. m. a sharp cannonade, at some distance to our left and front, was the signal for a sudden and rapid movement of the whole division', base=1)
    r.el('place', 'Plum Run to the Granite Spur', 'We took a farm road crossing Plum Run in order to gain a rugged mountain spur called Granite Spur, or Little Round Top', base=3)
    r.el('unit', '20th Maine', 'Chamberlain reports for the 20th Maine', DOC, SUP, ['c_4pm'])
    r.el('action', 'Ordered to the left at the double-quick after a heavy cannonade begins about 16:00.', 'Colonel Vincent ordered the brigade to move to the left at the double-quick, after a sharp cannonade somewhere near 4 p. m.', DOC, SUP, ['c_4pm', 'c_dq'])
    r.el('plan note', 'Chamberlain gives no clock time.', 'Chamberlain: somewhere near 4 p. m. a sharp cannonade was the signal for the movement (an approximate clock time)', DOC, 'contradicted', ['c_4pm'], note="the report does give an approximate clock time, 'somewhere near 4 p. m.'")
    return r


def T2_137():
    r = R('T2-137', tags='SS2; NPS6; W-D2')
    r.el('time', 'Jul 2 ~16:00 to 16:30', "Lee: about 4 p. m. Longstreet's batteries opened, and soon afterward Hood's division, on the extreme right, moved to the attack", DOC, CONF, ['le_4pm'], scenario=['A', 'B'], note='about 16:00 or 16:30: two scenarios; the order itself is not timed in Lee\'s sentence')
    r.gap('place', 'Biesecker’s Woods', 'The order is given at Biesecker\'s Woods', tier=INF, note='the name is in no held text (row T2-123)')
    r.el('unit', 'Hood', "Hood's division on the extreme right moved to the attack (Lee)", DOC, SUP, ['le_4pm'])
    r.el('action', 'Orders the advance.', "Soon afterward Hood's division, on the extreme right, moved to the attack", base=1, support=PART, note='the order of Hood to advance is implied by the move, not stated')
    r.el('plan note', '16:30 (W-D2 second day, NPS6) vs 16:00 (SS2, Devil’s Den article). Inference: 16:00 may reflect artillery or a different clock (Union and Confederate clocks about 20 minutes apart).', 'About 4 p. m. is the time of the opening of the batteries (Lee); the plan infers that 16:00 may reflect artillery or a clock difference of about 20 minutes', DOC, CONF, ['le_4pm'], scenario=['A', 'B'], note="the clock difference is the plan's inference; no held text states it")
    return r


def T2_139():
    r = R('T2-139', tags='W-D2; SS2')
    s_l = r.look("the 44th and 48th Alabama toward Devil's Den, the five other regiments toward the Round Tops", r"(forty-fourth|44th) alabama.{0,400}(devil|round top)|(forty-eighth|48th) alabama.{0,400}(devil|round top|little round)", read=None)
    r.el('time', 'Jul 2 ~16:30', 'The hour of the move east', INF, X, (), note="the plan's value; the report gives the orders to Robertson without an hour in the passage")
    r.el('place', 'East from the Emmitsburg Road', "Robertson: keep my right well closed on General Law's left and let my left rest on the Emmitsburg pike", base=1)
    r.el('unit', 'Hood’s division', "Robertson's brigade of Hood's division, ordered to keep its right closed on Law's left", DOC, SUP, ['ro_left'])
    r.gap('action', 'Moves east off its intended axis.', "Hood's division moves east off its intended axis", search=[s_l], tier=INF, note='Wikipedia; the Official Records give the order to Robertson, not the shift')
    r.gap('action', 'Law’s 44th and 48th Alabama go toward Devil’s Den, the other five regiments toward the Round Tops (Wikipedia).', "Law's 44th and 48th Alabama go toward Devil's Den, the other five regiments toward the Round Tops", search=[s_l], tier=INF)
    r.el('plan note', 'Later sources have the 48th Alabama attacking Little Round Top (SS2) vs Devil’s Den (W-D2): conflict.', "The target of the 48th Alabama (Little Round Top or Devil's Den) is carried as a conflict; no held report resolves it", INF, CONF, ['ro_left'], scenario=[], note='two modern sources disagree; no scenario ids in the record')
    return r


def T2_142():
    r = R('T2-142', tags='W-LRT; PHIF; SS2; HN-LRT')
    r.cite_re('c_haz', 1, r"informing me that this was the extreme left of .{1,6} general line, and that a desperate attack was expected in order to turn that position, concluding by telling me I was to .hold that ground at all hazards", expect='R196')
    r.cite_re('ba_ros', 1, r"The brigade consisted of the Sixteenth Michigan, the Forty-fourth New York, the Eighty-third Pennsylvania, and the Twentieth Maine regiments", expect='R189')
    s_n = r.look("the 16th Michigan with 263 men and Vincent's order to the 20th Maine to hold the left at all costs", r"(sixteenth michigan).{0,200}(263)|(vincent).{0,400}(hold|keep).{0,100}(left).{0,100}(all hazards|every cost|at all costs|at any cost)", read=None)
    r.el('time', 'Jul 2 ~16:30', 'Chamberlain: Colonel Vincent ordered the brigade to move to the left at the double-quick (somewhere near 4 p. m.)', DOC, PART, ['c_dq'], note='the hour of taking position is not stated')
    r.el('place', 'South and west slope, Little Round Top', 'Chamberlain: the brigade took a farm road crossing Plum Run to gain a spur called Granite Spur, or Little Round Top (the slopes are not described)', DOC, PART, ['c_dq'])
    r.el('unit', 'Vincent’s brigade, west to east: 16th Michigan (263 men), 44th New York, 83rd Pennsylvania, 20th Maine (extreme left)', 'Barnes: the brigade consisted of the Sixteenth Michigan, the Forty-fourth New York, the Eighty-third Pennsylvania and the Twentieth Maine; the order west to east and 263 men are not stated', DOC, PART, ['ba_ros'], search=[s_n])
    r.gap('action', 'Takes position about 10 minutes (W-LRT) or 15 minutes (Phifer) before the Confederates arrive.', 'The brigade takes position about 10 or 15 minutes before the Confederates arrive', tier=INF, note='two modern values; no held text')
    r.el('action', 'Vincent orders the 20th Maine to hold the left at all costs.', "Chamberlain: Colonel Vincent indicated the ground my regiment was to occupy, informing me that this was the extreme left of our general line and that a desperate attack was expected, concluding by telling me I was to 'hold that ground at all hazards'", DOC, SUP, ['c_haz'], search=[s_n])
    r.el('plan note', '10 vs 15 minutes. Vincent’s men fight behind natural ledges and boulders; no works are credited to the brigade.', 'The brigade fights on a rocky spur (Barnes: an elevated and rocky hill); the minutes are carried as two secondary values', INF, CONF, ['c_dq'], scenario=[], note='10 or 15 minutes: two secondary values')
    return r


def T2_145():
    r = R('T2-145', tags='W-D2')
    r.el('time', 'Jul 2 ~16:30', 'Caldwell: between 4 and 6 o\'clock I received orders to report with my command to General Sykes (the OCR digits are 4 and 6)', DOC, CONF, ['ca_46'], scenario=['A', 'B'], note='about 16:00 (SS2) and about 18:00 both lie inside the printed range 4 to 6')
    r.el('place', 'Cemetery Hill / Cemetery Ridge', "Caldwell's division stood on the left of the Second Corps line (Hancock p. 369) and was ordered to report to Sykes", DOC, PART, ['ca_46'])
    r.el('unit', 'Hancock sends Caldwell’s division', 'Caldwell reports for his division of the Second Corps', DOC, SUP, ['ca_46'])
    r.el('action', 'Hancock, with Meade, sends Caldwell toward the left.', 'Caldwell: I received orders to report with my command to General Sykes', DOC, PART, ['ca_46'], note="the sender (Hancock with Meade) is not named in the quoted words")
    r.el('plan note', 'Sent about 16:00 (SS2); the OR-based row phrases it as earlier afternoon, about 18:00. Caldwell reaches the Wheatfield about 17:30-18:00.', 'Caldwell: between 4 and 6 o\'clock he received orders; Touhy (First Division): until about 4 p. m. in line, then ordered into the woods on the left', DOC, CONF, ['ca_46'], scenario=['A', 'B'], note="the arrival at the Wheatfield about 17:30 to 18:00 is not in the passage")
    return r


def T2_146():
    r = R('T2-146', tags='SS2; W-HUN; HAMP; CWN-STU; W-ECF')
    r.cite_re('ha_ch', 2, r"met the enemy between Hunterstown and Gettysburg\. After skirmishing a short time, he attempted a charge, which was met in front by the Cobb Legion, while I threw the Phillips Legion and the Second South Carolina as supporting forces on each flank of the enemy", expect='R567')
    r.cite_re('ha_del', 2, r"the Cobb Legion, which led in this gallant charge, suffered quite severely, Lieutenant-Colonel \[W\. G\.\] Delony and several other officers being wounded", expect='R567')
    s_c = r.look("Custer's charge with Co. A of the 6th Michigan, Norvell Churchill, Pennington's battery at Hunterstown", r"(churchill|norvell)|(pennington).{0,300}(hunterstown)|(custer).{0,300}(company a|co\. a).{0,200}(sixth michigan|6th michigan)",
                 read="13 hits, all read: Major J. M. Norvell, adjutant-general of a Second Corps division (Jul 2); index entries; Lieutenant Charles Norvell of Jenkins' cavalry wounded near Nineveh in June; a Norvell adjutant of a cavalry brigade in June; a captain Churchill in a Pittsburgh order of battle. None is Custer's charge with Company A of the 6th Michigan, his horse, or an orderly Churchill; none places Pennington's battery at Hunterstown")
    s_s = r.look("Smith's brigade as flank guard on Jul 2", r"(william|extra billy|general) smith.{0,300}(flank|guard).{0,200}(hunterstown|york)|smith.s brigade.{0,300}(hunterstown|flank guard)",
                 read="4 hits, all read: General Smith's staff at Carlisle (June); a messenger from General Smith on Jul 15 (the Department of the Susquehanna); a message from General Smith's son at Winchester (June); W. F. Smith's dispatch of Jul 5 on prisoners. None is Ewell detaching 'Extra Billy' Smith's brigade as flank guard on Jul 2")
    r.el('time', 'Jul 2 ~16:30', 'Kilpatrick: was attacked by Stuart, Hampton and Lee at sundown near Hunterstown', DOC, CONF, ['ki_sun'], scenario=['A', 'B'], note='about 16:30 (SS2) or sundown (about 19:30 local mean time): two scenarios')
    r.el('place', 'Northeast of town', 'Hampton: the brigade was stationed on July 2 at Hunterstown, 5 miles to the east of Gettysburg', base=2)
    r.el('unit', 'Hampton vs Custer, then Farnsworth (Hunterstown); Ewell detaches Brig. Gen. ‘Extra Billy’ Smith’s brigade as flank guard', "Hampton's brigade and Kilpatrick's division met at Hunterstown; Custer and Farnsworth are Kilpatrick's brigade commanders (the plan's names); Smith's brigade as flank guard is in no held passage", DOC, PART, ['ki_sun', 'ha_hun'], search=[s_s])
    r.el('action', 'Hunterstown fight begins.', 'Hampton: I moved back and met the enemy between Hunterstown and Gettysburg; after skirmishing a short time he attempted a charge', DOC, PART, ['ha_ch'], note='the hour of the start is not stated')
    r.gap('action', 'Farnsworth’s and Custer’s brigades meet Hampton’s rear guard; Custer charges with Co. A, 6th Michigan; his horse is shot and his orderly Norvell Churchill saves him;', "Farnsworth's and Custer's brigades meet Hampton's rear guard; Custer charges with Co. A, 6th Michigan; his horse is shot and his orderly Norvell Churchill saves him", search=[s_c], tier=INF, note="no held report names the company, the horse or Churchill")
    r.el('action', 'Cobb’s Legion meets the charge with Phillips Legion and the 2nd SC on the flanks; Lt. Col. Delony wounded;', "Hampton: the charge was met in front by the Cobb Legion, while I threw the Phillips Legion and the Second South Carolina as supporting forces on each flank; Lieutenant-Colonel Delony and several other officers wounded", DOC, SUP, ['ha_ch', 'ha_del'])
    r.gap('action', 'artillery duel until dark; Hampton withdraws toward Gettysburg.', 'An artillery duel lasts until dark and Hampton withdraws toward Gettysburg', tier=INF, note="Hampton: the enemy's sharpshooters and artillery opened heavily; the end of the duel at dark and the withdrawal toward Gettysburg are not in the passages read")
    r.el('plan note', 'Hunterstown is about 5 miles northeast of town. Time of the charge not found; 16:30 (SS2) to dusk. Hampton wounded at Hunterstown (Civil War News) vs only July 3 wounds (Hampton’s report): conflict. Pennington’s battery role not found.', 'Hampton: the brigade was stationed at Hunterstown, 5 miles to the east of Gettysburg; Hampton reports his own wounds of Jul 3 only; Pennington\'s battery is not named at Hunterstown in the passages read', DOC, CONF, ['ha_hun'], scenario=['A', 'B'], note="Hampton wounded at Hunterstown (a newspaper) against his own report: no held text of the Jul 2 wound")
    return r


ROWS = [T2_134, T2_135, T2_136, T2_137, T2_139, T2_142, T2_145, T2_146]
