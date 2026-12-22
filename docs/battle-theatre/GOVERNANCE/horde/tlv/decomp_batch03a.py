"""Batch 3: the ten rows whose shard record holds ONLY verified sub-claims yet stay open (a partial verdict, a carried conflict or a listed unsupported item). Without a cut of the
printed row their parts read 'all verified' beside an open row; cut into the printed row's own parts, the part the sub-claims do not state is an explicit gap or conflict
(DEC-TLV-ELEMENTS). Chosen from the 23 such rows of timeline_elements.jsonl: the 3 `confirmed` and 7 `partially_supported` rows (the 13 `corrected` rows are listed in the README)."""
from decomp_lib import R

DOC, INF, X, SUP = 'documented', 'inferred', 'unsupported', 'supported'


def T1_025():
    """The row re-scoped by the earlier part of the lane (see DEC-TLV-T1025): cut into the printed row's own parts to show that its whole seed claim is covered."""
    r = R('T1-025', tags='W-GC; W-BG')
    r.el('time', 'Jun 28 early morning', "Meade's dispatch to Halleck is headed Frederick, Md., Jun 28, 1863, 7 a. m. (received 10 a. m.): the order placing him in command of the army is received and obeyed", base=1)
    r.el('place', 'Frederick, MD', "Meade's dispatch is headed Frederick, Md.", base=1)
    r.el('unit', 'Army of the Potomac', 'Meade relinquished command of the Fifth Corps to Maj. Gen. George Sykes and assumed command of the Army of the Potomac, relieving Maj. Gen. Joseph Hooker', base=3)
    r.el('action', 'Meade assumes command', 'Meade, who had that day assumed command of the army (Hancock); the order placing him in command is received and obeyed (Meade)', DOC, SUP, ['hancock_assumed', 'meade7f'])
    r.el('action', '(had led V Corps; Sykes takes V Corps)', 'Meade relinquished command of the Fifth Corps to Maj. Gen. George Sykes (Itinerary)', base=3)
    r.notclaimed('Hour not stated', "the plan's own statement that the hour is not stated; the record claims no start hour either")
    r.notclaimed("Official Records; Pfanz; Coddington Buford’s June 29 route and exact vedette and picket positions; Lt. Jones’ post and the site of his first shot; Calef’s hollow and shot count T1-067, T1-071, T1-214 Buford, Gamble and Calef reports (OR vol. 27 pt. 1); Michigan, Illinois and New York regimental histories; Pfanz Merritt’s, Kilpatrick’s and Custer’s whereabouts on July 1; where Buford’s brigades spent the night and how they were relieved T1-116, T1-217 Pleasonton, Kilpatrick, Custer, Merritt reports (OR vol. 27 pt. 1) Regiment-level movements of Davis’s brigade and the names of its regiments; Dawes’ and the 95th and 84th NY casualty counts",
                 "text of the neighbouring table of open gaps (what to acquire, the rows T1-067, T1-071, T1-214, T1-116 and T1-217 it names, where to look) that the PDF's text extraction ran into this row; it is not a statement about Meade's assumption of command")
    return r


def T1_172():
    r = R('T1-172', tags='OR-Coulter')
    r.el('time', 'Jul 1 ≈17:00', "The brigade retired through the town to the cemetery, where the division was reformed about 5 p. m. (Coulter)", base=2)
    r.el('place', 'Cemetery (Cemetery Hill)', "The brigade retired through the town to the cemetery, where the division was reformed", base=2)
    r.el('unit', 'Coulter takes the First Brigade', "Coulter's regiment was transferred to the First Brigade about 5 p. m. on Jul 1 and he was directed to assume command (Coulter); the command devolved successively on Leonard, Root and Coulter (Robinson); a second account has Colonel Prey (104th New York) take command by Robinson's order", DOC, 'conflict', ['c_trans', 'c_cmd', 'r_succ'], scenario=['A', 'B'], note='the record carries two scenarios (Coulter; Prey), none chosen')
    r.el('action', '(Paul disabled)', 'Paul fell severely wounded (Robinson)', DOC, SUP, ['r_paul'])
    r.el('action', 'Command change', 'The command of the First Brigade devolved successively on Colonels Leonard, Root and Coulter (Robinson)', DOC, SUP, ['r_succ'])
    return r


def _hunt(rid, time_span, place_span, tags):
    r = R(rid, tags=tags)
    r.el('time', time_span, 'At 4.30 a.m. the batteries (Muhlenberg\'s and Kinzie\'s) opened', DOC, 'conflict', ['hunt_430'], scenario=['C-028'], note='conflict C-028 (irreducible; first fire 03:30 to 04:30, all batteries open 05:30; the plan\'s default 05:30 is pending the owner) is carried on this row; the record has no scenarios S1-S3 yet')
    r.el('place', place_span, 'The batteries fired into the wood at 600 to 800 yards (Hunt)', DOC, 'partial', ['hunt_430'], note="the wood and the distance are stated; 'XII Corps front' is the row's")
    r.el('unit', 'Muhlenberg’s and Kinzie’s batteries', "Muhlenberg's and Kinzie's batteries opened", DOC, SUP, ['hunt_430'])
    r.el('action', 'Open fire on the wood for about 15 minutes.', 'The batteries fired without intermission for fifteen minutes into the wood at 600 to 800 yards', DOC, SUP, ['hunt_430'])
    return r


def T2_247():
    r = _hunt('T2-247', 'Jul 3 ~04:30 [DAWN]', 'XII Corps front, woods at 600-800 yards', 'HUNT')
    r.notclaimed('Boundary row; continues in B.2.3.', "a pointer of the plan to the next table; not a claim of this row")
    return r


def T3_036():
    return _hunt('T3-036', 'Jul 3 04:30 TWILIGHT', 'XII Corps front, woods at 600-800 yd', 'HUNT')


def T1_027():
    r = R('T1-027', tags='CAV-Farns; CAV-Mich')
    r.el('time', 'Jun 28', 'Special Orders No. 98, Cavalry Corps, Frederick, Jun 28', base=1)
    r.el('place', 'Union cavalry headquarters', 'Special Orders No. 98, Cavalry Corps, Frederick', base=1)
    r.el('unit', 'Pleasonton; Farnsworth; Custer', 'Brig. Gen. E. J. Farnsworth is assigned to the Third Division; the Second Brigade is under command of Brigadier-General Custer', DOC, 'partial', ['so_farns', 'so_custer'], note="Pleasonton is not named in the quoted words")
    r.el('action', 'Farnsworth given 1st Bde, 3rd Div (Kilpatrick);', "The Itinerary of Jun 28: Stahel's division assigned as the Third Division under Kilpatrick, Farnsworth commanding the First and Custer the Second Brigade", base=3)
    r.el('action', 'Custer receives the ... Michigan Brigade', 'The Second Brigade is composed of the First, Fifth, Sixth and Seventh Michigan Regiments, under command of Brigadier-General Custer (the same order, dated Jun 28)', base=2)
    r.el('plan note', 'Custer date Jun 28 (one Michigan site) vs Jun 29 (other sources)', 'Custer assumed command: the order is dated Jun 28; other sources give Jun 29', DOC, 'conflict', ['so_custer'], note='the OR27 gives only the order date; no non-lead source for Jun 29 was found or tested')
    return r


def T1_204():
    r = R('T1-204', tags='HOSP-Letterman')
    r.el('time', 'Jul 1-2 (time n/s)', 'On Jul 1 the trains were not permitted to go farther and on the 2d were ordered farther to the rear', DOC, SUP, ['let_trains', 'let_25'])
    r.gap('place', 'Union rear areas (Taneytown Rd / Baltimore Pike corridor)', 'The rear areas are the Taneytown Road / Baltimore Pike corridor', note="Letterman names Westminster, nearly 25 miles from the battlefield")
    r.el('unit', 'Union medical trains; each corps’s six ambulances and four wagons (cavalry four ambulances)', 'Before the army left, six ambulances and four wagons were left from each corps and four ambulances from the Cavalry Corps to convey the wounded to the railroad depot', base=5)
    r.el('action', 'Supply trains are sent about 25 mi to the rear on Jul 1-2', 'On Jul 1 the trains were not permitted to go farther and on the 2d were ordered farther to the rear, near Westminster, nearly 25 miles from the battlefield', base=2)
    r.el('action', '(Hooker cut medical transport in June to about two wagons per brigade);', 'On Jun 19 Hooker cut the department\'s transportation to an average of two wagons in a brigade, against Letterman\'s opinion', base=1, tier=DOC, support='conflict', note="Letterman p.195 also prints three wagons to a brigade of 1,500 men: two figures in one passage, not carried as a scenario by the record")
    r.el('action', 'medicine wagons come with the ambulances, tents and equipment do not reach the field until Jul 5;', 'The wagons used for medicines moved with the ambulances in most corps; the tents and other appliances were not available until July 5', base=4)
    r.el('action', 'each corps leaves six ambulances and four wagons for the rail run', 'Six ambulances and four wagons were left from each corps to convey the wounded to the railroad depot', base=5)
    r.gap('plan note', 'Per-regiment ambulance numbers unsettled between sources', 'Per-regiment ambulance numbers are unsettled between sources', note="the plan's own flag; no per-regiment figure was found and no differing source compared (the seed-note test of the rule)")
    return r


def T2_037():
    r = R('T2-037', tags='EPP; FREE')
    r.el('time', 'Jul 2 ~00:00 [NIGHT]', "McLaws' division reached Marsh Creek a little after dark (Longstreet); Kershaw went into camp at 12 p. m. (Kershaw)", DOC, 'conflict', ['l_marsh', 'k_camp'], scenario=['A', 'B'], note='about 20:00-21:00 against about 00:00: carried as scenarios')
    r.el('place', 'Marsh Creek, about 4 miles west of town', "McLaws' division reached Marsh Creek, 4 miles from Gettysburg", base=1)
    r.el('unit', 'McLaws’s division', "McLaws' division reached Marsh Creek", base=1)
    r.el('action', 'Halts for the night.', "McLaws' division reached Marsh Creek, 4 miles from Gettysburg, a little after dark; Kershaw went into camp at 12 p. m.", DOC, SUP, ['l_marsh', 'k_camp'])
    r.el('plan note', 'Conflict with Kershaw row: ‘within about 2 miles of Gettysburg’ (OR 27/2 p.366 via Freeman) vs Marsh Creek about 4 miles (EPP).', "Kershaw: marched to a point on the Gettysburg road some 2 miles from the place; Longstreet: Marsh Creek, 4 miles from Gettysburg", DOC, 'conflict', ['k_camp', 'l_marsh'], scenario=['A', 'B'])
    r.el('plan note', 'Animate as a strung-out column, Kershaw’s head forward (inference).', 'The division is a strung-out column with Kershaw\'s head forward', 'plausible-procedural', 'procedural', [], note="an inference of the plan for the animation, marked as such")
    return r


def T2_108():
    r = R('T2-108', tags='HESS; SS2')
    r.el('time', 'Jul 2 ~14:00', 'Meade: at 3 p. m. the Sixth Corps arrived, after a march of 33 miles; Wright: arrived about 4 p. m.', DOC, 'conflict', ['m_3pm', 'w_4pm'], scenario=['A', 'B', 'C', 'D'], note="the OR27 prints 3 p.m. and about 4 p.m.; the plan's 14:00 (head) and 17:00 (SS2) are the other scenarios")
    r.gap('place', 'Army headquarters', "The place is Army headquarters", note="Meade's passage does not name a place")
    r.el('unit', 'Meade', 'Meade, commanding the army', DOC, SUP, ['m_3pm'])
    r.el('action', 'Records initial arrival of VI Corps', 'Meade: at 3 p. m. the Sixth Corps arrived, after a march of 33 miles', DOC, 'partial', ['m_3pm'], note="'initial arrival' (head of the column) is not stated: the report says the corps arrived at 3 p.m.")
    r.gap('action', 'and orders V Corps to the left.', 'Meade orders the V Corps to the left')
    r.gap('plan note', 'SS2 puts VI Corps at Rock Creek about 17:00.', 'SS2 (a lead) puts the VI Corps at Rock Creek about 17:00')
    r.notclaimed('Head vs main body not stated.', "the plan's own note")
    r.notclaimed('Default in B.2.5: head about 14:00, main body about 17:00.', "the plan's recommended default, logged as pending the owner: not a claim")
    return r


def T2_159():
    r = R('T2-159', tags='SS2')
    r.el('time', 'Jul 2 ~17:00', 'Meade: at 3 p. m. the Sixth Corps arrived; Wright: arrived about 4 p. m.', DOC, 'conflict', ['m_3pm', 'w_4pm'], scenario=['A', 'B', 'C', 'D'], note="the OR27 prints 3 p.m. and about 4 p.m.; about 17:00 at Rock Creek is the Stone Sentinels' (a lead)")
    r.gap('place', 'Rock Creek', 'The corps is at Rock Creek')
    r.el('unit', 'VI Corps', 'The Sixth Corps arrived', DOC, SUP, ['m_3pm'])
    r.gap('action', 'Stone Sentinels puts the corps at Rock Creek about 17:00.', 'The Stone Sentinels (a lead) put the corps at Rock Creek about 17:00')
    r.notclaimed('Conflict with the 14:00 head-of-column row; B.2.4 carries both.', "the plan's own note")
    return r


def T3_175():
    r = R('T3-175', tags='W-RET')
    r.el('time', 'Jul 5 ~14:00', "Kilpatrick: enemy columns seen debouching at 5 p.m., Fuller's battery opened 5.30 p.m., back at Boonsborough 10 p.m.; Richmond: 'afternoon'", DOC, 'conflict', ['c1', 'c2', 'c3'], scenario=['A', 'B', 'C'], note="three readings carried: about 14:00 (the row), 17:00-22:00 (Kilpatrick), 'afternoon' (Richmond)")
    r.el('place', 'Smithsburg', 'Kilpatrick reports the enemy columns debouching', DOC, 'partial', ['c1'], note="the place name is not in the quoted words")
    r.el('unit', 'Kilpatrick, Stuart', "Kilpatrick's report", DOC, 'partial', ['c1'], note="Stuart is not named in the quoted words")
    r.el('action', 'Horse artillery duel;', "Fuller's battery opened at 5.30 p.m.", DOC, 'partial', ['c2'], note="the duel is not stated in so many words")
    r.el('action', 'Kilpatrick withdraws at dark and reaches Boonsboro before midnight.', 'Back at Boonsborough 10 p.m. (Kilpatrick p.995)', DOC, 'partial', ['c2'], note="'at dark' is not stated")
    return r


def T3_198():
    r = R('T3-198', tags='W-RET')
    r.el('time', 'Jul 12 morning', "Meade, Jul 12 4.30 p.m.: 'this position they are intrenching'; Jul 13 5 p.m.: 'strongly intrenched'", DOC, 'conflict', ['c1', 'c2'], scenario=['A', 'B', 'C'], note="three readings carried: still intrenching on Jul 12 4.30 p.m., strongly intrenched on Jul 13, and finished the morning of Jul 12 (the row)")
    r.el('place', 'Lee’s line near Hagerstown / Williamsport', 'Meade reports the enemy position near Williamsport being intrenched', DOC, 'partial', ['c1'], note="the place is Meade's description of the enemy's position")
    r.el('unit', 'Lee’s army', "Meade reports the enemy's works", DOC, 'partial', ['c1'])
    r.el('action', 'Lee’s works are finished the morning of Jul 12.', "Jul 12 4.30 p.m.: 'This position they are intrenching'; batteries established", DOC, 'conflict', ['c1', 'c2'], scenario=['A', 'B', 'C'])
    r.gap('plan note', 'Construction details of the Williamsport line: not in the notes (gap).', 'Construction details of the Williamsport line', note="the plan's own admission of a gap")
    return r


ROWS = [T1_025, T1_172, T2_247, T3_036, T1_027, T1_204, T2_037, T2_108, T2_159, T3_175, T3_198]
