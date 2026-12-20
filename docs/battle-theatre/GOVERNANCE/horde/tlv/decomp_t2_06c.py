"""T2 series, batch 6 part c (T2-200 to T2-209)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'


def T2_200():
    r = R('T2-200', tags='W-ECF; W-STU; OOB-C; W-3DCAV')
    r.cite_re('ob_fer', 2, r"Jenkins. brigade\. Brig\. Gen\. A\. G\. Jenkins\. Col\.. M\. J\. Ferguson", expect='')
    s_g = r.look("Fitz Lee, Chambliss and Hampton arriving behind Seminary Ridge on the evening of Jul 2; Stuart's gear", r"(fitz.? lee|chambliss|hampton).{0,300}(arrived|reached|came up).{0,200}(evening|night|2d|july 2)|(red.lined|yellow sash|plumed hat)", read="3 hits, all read, all in Stuart's report: the orders to Hampton and Robertson to move to the front and Fitz Lee's brigade under Colonel Munford (the June fight at Brandy Station); the march of Jun 29 to 30 toward Hanover with W. H. F. Lee's brigade in advance; the passage of Jul 1 to 2 (the army was at Gettysburg; he ordered Hampton to move 10 miles that night on the road to Gettysburg, gave orders to the other brigades with a view to reaching Gettysburg early the next day, and started himself that night; his advance reached Gettysburg Jul 2, just in time to thwart a move of the enemy's cavalry upon our rear by way of Hunterstown). No hit places the brigades behind Seminary Ridge on the evening of Jul 2; no text gives Stuart's gear")
    r.el('time', 'Jul 2 evening', 'Stuart: my advance reached Gettysburg July 2, just in time to thwart a move of the enemy\'s cavalry upon our rear by way of Hunterstown', base=2, support=PART, note='the evening is not stated')
    r.gap('place', 'Behind Seminary Ridge', 'The brigades arrive behind Seminary Ridge', search=[s_g], tier=INF, note='Stuart names Gettysburg only')
    r.el('unit', 'Stuart’s brigades (Fitz Lee, Chambliss; Hampton after Hunterstown; Jenkins)', "The order of battle lists Jenkins' brigade (Brig. Gen. A. G. Jenkins; Col. M. J. Ferguson); Stuart reports the advance; the arrivals of Fitz Lee, Chambliss and Hampton on Jul 2 are not in the passages", DOC, PART, ['ob_fer', 's_jul2'], search=[s_g])
    r.el('action', 'Brigades arrive that evening after Stuart reaches Lee;', "Stuart's advance reached Gettysburg Jul 2; Lee: General Stuart arrived with the cavalry", DOC, PART, ['s_jul2'], search=[s_g], note="the brigades' evening arrival is not stated")
    r.el('action', 'Jenkins is wounded July 2 and Col. Milton Ferguson commands his brigade on July 3.', "Stuart: Jenkins was wounded the day previous, before reporting to me; the order of battle lists Col. M. J. Ferguson with Jenkins' brigade", DOC, PART, ['s_jenk', 'ob_fer'], note="'the day previous' is stated in a report of Jul 3 context; the Jul 3 command of Ferguson is the order of battle's listing")
    r.gap('plan note', 'Where and when Jenkins was wounded: gap. Stuart’s arrival time conflict in B.2.5. Stuart’s gear: red-lined gray cape, yellow sash, plumed hat, red flower.', 'Where and when Jenkins was wounded; the time of Stuart\'s arrival; Stuart\'s gear: red-lined gray cape, yellow sash, plumed hat, red flower', search=[s_g], tier=INF, note="the plan's own statement of the gaps; the arrival-time conflict is carried in row T2-095")
    return r


def T2_201():
    r = R('T2-201', tags='ASTRO')
    r.el('time', 'Jul 2 19:32 [DUSK]', 'Sunset 19:32 local mean time on Jul 2 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'All of the field', 'The whole field', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Sun', 'The sun', PROC, 'computed', (), note=EPH)
    r.el('action', 'Sunset.', 'Sunset at 19:32 local mean time (the sun centre at -0.833 degrees)', PROC, 'computed', (), note=EPH)
    r.el('plan note', 'Computed.', 'The value is computed', PROC, 'computed', (), note=EPH)
    return r


def T2_203():
    r = R('T2-203', tags='ENV-NIGHT')
    s_f = r.look("flashes, shell bursts and fuse trails as the light of the evening attacks", r"(muzzle )?flashes?.{0,100}(gun|musket|shell|battery)|fuse.{0,60}(trail|burn)",
                 read="1 hit, read: a Confederate report from the Culp's Hill woods that the darkness was so great that they fired at the flashes of the enemy's guns, taking 12 prisoners (the evening of Jul 2); it supports flashes as the only light in the woods, not shell bursts or fuse trails or their colour")
    N = "a procedural reconstruction (the plan's own statement: inferred; no night-light accounts were found)"
    r.el('time', 'Jul 2 19:30 to 22:30 [DUSK]', 'The evening of Jul 2 from 19:30 to 22:30', PROC, 'procedural', (), note=N)
    r.el('place', 'Culp’s Hill, East Cemetery Hill', "Culp's Hill and East Cemetery Hill", PROC, 'procedural', (), note=N)
    r.el('unit', 'Both sides', 'Both sides', PROC, 'procedural', (), note=N)
    r.el('action', 'Muzzle flashes, shell bursts and fuse trails are the main light sources during the evening attacks (orange, short).', 'Muzzle flashes, shell bursts and fuse trails are the main light sources during the evening attacks (orange, short)', PROC, 'procedural', (), search=[s_f], note=N + '; one report names the flashes of guns as the only light in the woods')
    r.gap('plan note', 'Inferred; no night-light accounts were found.', 'Night-light accounts of the evening attacks', tier=INF, note="the plan's own statement")
    return r


def T2_204():
    r = R('T2-204', tags='NPS11; W-CH; HMDB13997')
    r.cite_re('gr_ire', 1, r"occupied by Colonel Ireland .{1,6}ith the .{2,5} hundred and thirty.{0,3}seventh Regiment New York Volunteers", expect='R307')
    r.el('time', 'Jul 2 ~20:00 to 22:00 [DUSK]', "Greene: attacked on the whole of our front a few minutes before 7 p. m.; the reinforcements and the Seventy-first Pennsylvania arrived later (no hours in these passages)", DOC, PART, ['gr_reinf', 'ha_71'])
    r.el('place', 'Culp’s Hill, Greene’s right', "Greene: the 137th was moved into the position occupied by Kane's brigade on my right", DOC, PART, ['gr_ire'])
    r.el('unit', '137th NY (Ireland);', "Greene: the intrenchments occupied by Colonel Ireland with the 137th Regiment New York Volunteers", DOC, SUP, ['gr_ire'])
    r.el('unit', 'three Wadsworth regiments;', "Greene: the reinforcements included the 147th New York from the First Corps; the other regiments of Wadsworth's division are not named in the passages", DOC, PART, ['gr_reinf'])
    r.el('unit', 'four XI Corps regiments (about 750 together);', "Greene: the Eighty-second Illinois, Forty-fifth New York and Sixty-first Ohio; Schurz: two regiments (the 157th New York and the Sixty-first Ohio) were guided by a First Corps staff officer", DOC, CONF, ['gr_reinf', 'sc_157'], scenario=['A', 'B'], note="three or four Eleventh Corps regiments are carried as two scenarios; about 750 together is in no held text")
    r.el('unit', '71st PA (II Corps)', 'Hancock: the Seventy-first Pennsylvania, Col. R. Penn Smith, and the One hundred and sixth Pennsylvania were directed to Greene\'s point (the 106th reported to Howard)', base=2)
    r.gap('action', 'The 137th NY refuses its line into the traverse and loses nearly a third;', 'The 137th NY refuses its line into the traverse and loses nearly a third', tier=INF, note="Greene: the 137th was moved into Kane's position (the refusing and the loss are not in the passage read)")
    r.el('action', 'reinforcements arrive.', 'Greene: the reinforcements included the 147th New York, the 82nd Illinois, the 45th New York and the 61st Ohio; Hancock: the 71st Pennsylvania was directed there', DOC, SUP, ['gr_reinf', 'ha_71'])
    r.el('plan note', 'Which Wadsworth regiments: not named in the notes.', 'Greene names the 147th New York of the First Corps; the others are not named in the passages', DOC, PART, ['gr_reinf'])
    return r


def T2_205():
    r = R('T2-205', tags='NPS11; W-CH; SS2; HN-KH')
    r.cite_re('ew_jones', 2, r"was wounded soon after the attack began, and .{2,5} brigade, which was on the right with .{3,14} \(Louisiana\) brigade \(under Colonel Williams\), was forced back")
    r.el('time', 'Jul 2 ~20:00 to 22:00 [DUSK]', 'Geary: the brigade sustained an incessant attack of two and a half hours', DOC, CONF, ['ge_25'], scenario=['A', 'B'], note='about two and a half hours (Geary) or about four hours (a modern page): two scenarios; 20:00 to 22:00 is the NPS and HistoryNet reading')
    r.el('place', 'Culp’s Hill', "Greene's brigade on the crest of the steep and rocky hill (Geary's division report)", DOC, PART, ['ge_25'])
    r.el('unit', 'Jones’s brigade vs 60th NY; Nicholls’s brigade vs 78th and 102nd NY', "Ewell: Jones's brigade, on the right with Nicholls' (Louisiana) brigade (under Colonel Williams), was forced back; the New York regiments are not in the passage", DOC, PART, ['ew_jones'])
    r.el('action', 'Jones attacks the steepest slope and is repulsed (Jones wounded).', 'Ewell: Brig. Gen. J. M. Jones was wounded soon after the attack began and his brigade, on the right with Nicholls\' brigade, was forced back', DOC, SUP, ['ew_jones'], note='the steepest slope is the plan\'s phrase')
    r.el('action', 'Nicholls fights about 4 hours with few Union losses; Greene holds.', 'Geary: the brigade sustained an incessant attack of two and a half hours; the few Union losses are in no held figure', DOC, CONF, ['ge_25'], scenario=['A', 'B'], note='about four hours (the plan) against two and a half hours (Geary)')
    r.el('plan note', 'Fighting ~20:00-22:00 (NPS/HistoryNet say ended about 22:00) to ‘about 4 hours’ (W-CH).', 'Geary: two and a half hours of incessant attack; the end of the fighting at 22:00 is a modern reading', DOC, CONF, ['ge_25'], scenario=['A', 'B'])
    return r


def T2_206():
    r = R('T2-206', tags='SS2')
    r.el('time', 'Jul 2 ~20:00 [DUSK]', 'The dispatch is headed Headquarters Army of the Potomac, July 2, 1863, 8 p. m. (received July 3, 5.15 p. m.)', base=1)
    r.el('place', 'Halleck', 'The dispatch is addressed to Maj. Gen. H. W. Halleck, General-in-Chief', base=1)
    r.el('unit', 'Meade', 'The dispatch is from Headquarters Army of the Potomac (Meade)', base=1)
    r.el('action', 'Telegram: the enemy has been repulsed at all points.', 'The enemy attacked me about 4 p. m. this day, and, after one of the severest contests of the war, was repulsed at all points', base=2)
    return r


def T2_208():
    r = R('T2-208', tags='ASTRO')
    r.el('time', 'Jul 2 20:04 [DUSK]', 'Civil twilight ends 20:04 local mean time on Jul 2 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'All of the field', 'The whole field', PROC, 'computed', (), note='a geometric value of the site')
    r.el('unit', 'Sun', 'The sun', PROC, 'computed', (), note=EPH)
    r.el('action', 'End of civil twilight. Astronomical twilight ends 21:33.', 'Civil twilight ends at 20:04 (sun centre at -6 degrees); astronomical twilight ends at 21:33 (-18 degrees)', PROC, 'computed', (), note=EPH)
    r.el('plan note', 'Computed.', 'The values are computed', PROC, 'computed', (), note=EPH)
    return r


def T2_209():
    r = R('T2-209', tags='SS2D; HN-CAV')
    r.notclaimed('Source that would settle it: Kilpatrick, Custer, Farnsworth and Pleasonton OR reports; Michigan Brigade histories.', "the plan's list of where to look; not a claim of this row")
    s_k = r.look("Kilpatrick's night position after Hunterstown, Farnsworth's move toward Gettysburg; the Beitler farm orders of Jul 3", r"kilpatrick.{0,400}(bivouac|encamp|camp|night).{0,200}(heidlersburg|hunterstown|two taverns|big round|round top)|(beitler)")
    r.el('time', 'Jul 2 night [NIGHT]', 'Kilpatrick: was attacked by Stuart, Hampton and Lee at sundown near Hunterstown', DOC, PART, ['ki_sun'], note='the night position afterward is not stated')
    r.el('place', 'Kilpatrick’s and Custer’s night position; Pleasonton', "Kilpatrick's division near Hunterstown at sundown; the night position is not in the held reports", DOC, PART, ['ki_sun'], search=[s_k])
    r.el('unit', 'Kilpatrick’s 3rd Division', 'Kilpatrick reports for the Third Cavalry Division', base=1, support=SUP)
    r.el('action', 'Night position of Kilpatrick’s division after Hunterstown, and when Farnsworth’s brigade moves toward Gettysburg: not found.', "Kilpatrick: attacked at sundown near Hunterstown; no held report gives the night position or Farnsworth's move toward Gettysburg", DOC, PART, ['ki_sun'], search=[s_k])
    r.gap('action', 'On July 3 about 08:00 Kilpatrick is ordered at the Beitler farm to move toward Big Round Top and Custer is redirected to Gregg.', 'On Jul 3 about 08:00 Kilpatrick is ordered at the Beitler farm to move toward Big Round Top and Custer is redirected to Gregg', search=[s_k], tier=INF, note="the redirection of Custer to Gregg is in Gregg's report (p. 956, not re-read here); the Beitler farm is not named in the held text")
    return r


ROWS = [T2_200, T2_201, T2_203, T2_204, T2_205, T2_206, T2_208, T2_209]
