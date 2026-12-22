"""Batch 1 (part c): rows T2-180 to T2-232 of horde/tlv/batch-01.jsonl cut into atomic elements (DEC-TLV-ELEMENTS)."""
from decomp_lib import R

DOC, INF, X, SUP = 'documented', 'inferred', 'unsupported', 'supported'


def T2_180():
    r = R('T2-180', tags='CWN-9MA; W-MCG')
    s1 = r.look("McGilvery's line 'varying from 6 to 23 guns' assembled from several commands", r"mcgilvery.{0,400}(twenty.three|23)( guns| pieces)|(twenty.three|23) guns.{0,300}mcgilvery")
    r.el('time', 'Jul 2 ~18:30', 'The line is formed about 18:30', INF, X, (), note='McGilvery prints no hour for the new line in the passage cited')
    r.el('place', 'Plum Run line', 'McGilvery ordered Bigelow to hold as long as possible to give time to form a new line of artillery', DOC, 'partial', ['mc_new'], note="the passage does not name the Plum Run line")
    r.el('unit', 'McGilvery’s line', 'McGilvery ordered Bigelow to hold as long as possible in order to give time to form a new line of artillery', base=1)
    r.gap('action', 'Assembled from various commands to plug the gap south of Cemetery Ridge,', 'The line is assembled from various commands to plug the gap south of Cemetery Ridge', search=[])
    r.gap('count', 'varying from 6 to 23 guns as batteries arrive and leave.', 'The line varies from 6 to 23 guns as batteries arrive and leave', note='a compilation from secondary pages; the OR27 gives per-battery counts only', search=[s1])
    return r


def T2_184():
    r = R('T2-184', tags='W-D2; NPS10; SS2')
    r.cite_re('gib_min', 1, r"The First Minnesota\.? Volunteers\.? Colonel Colvill commanding, by the direction of General Gibbon, were moved from their original position in the rear", expect='Harrow')
    s1 = r.look("the First Minnesota's loss of 215 of about 262", r"minnesota.{0,500}(215|262)|(215|262).{0,300}minnesota")
    r.el('time', 'Jul 2 ~18:30 to 19:00', 'The charge is between 18:30 and 19:00', INF, X, (), note='Hancock prints no hour in the passage cited; the plan itself notes that literature puts it about 19:00')
    r.gap('place', 'Cemetery Ridge swale', 'The place is the Cemetery Ridge swale', note="Hancock does not name the swale in the sentence cited")
    r.el('unit', '1st Minnesota (Colvill, Harrow’s brigade)', "Harrow (brigade report): the First Minnesota Volunteers, Colonel Colvill commanding, by the direction of General Gibbon, were moved from their original position in the rear", DOC, SUP, ['gib_min'])
    r.el('action', 'Charges Wilcox’s brigade on Hancock’s order;', 'The First Minnesota charged the rebel regiment in handsome style, capturing its colors (Hancock)', DOC, 'partial', ['ha_min'], note="'on Hancock's order' and Wilcox's brigade are not stated in this sentence")
    r.gap('count', '215 of about 262 lost.', 'The regiment lost 215 of about 262', search=[s1])
    r.gap('plan note', 'Time 18:30-19:00; literature elsewhere puts it about 19:00.', 'The charge is at 18:30-19:00; the literature puts it about 19:00', note="the plan's own statement of its window")
    return r


def T2_187():
    r = R('T2-187', tags='W-D2')
    s1 = r.look("about 30 Union guns in the Peach Orchard area at 17:00-18:00", r"(thirty|30) (guns|pieces).{0,300}(peach orchard)|peach orchard.{0,300}(thirty|30) (guns|pieces)")
    r.el('time', 'Jul 2 ~18:30', 'The guns hold the area about 18:30', INF, X, (), note='no held report prints an hour for the line')
    r.gap('place', 'Peach Orchard to Cemetery Ridge', 'The line runs from the Peach Orchard to Cemetery Ridge')
    r.gap('unit', 'Union batteries (McGilvery, Hart, Phillips, Bigelow) and Alexander’s batteries', "Union batteries (McGilvery, Hart, Phillips, Bigelow) and Alexander's batteries", note="the batteries are named separately in the OR27 reports; no passage groups them in one line")
    r.gap('count', 'About 30 Union guns', 'About 30 Union guns', note='a W-D2 compilation; the OR27 gives per-battery counts only', search=[s1])
    r.gap('action', 'hold the Peach Orchard area around 17:00-18:00.', 'The guns hold the Peach Orchard area around 17:00-18:00', search=[s1])
    return r


def T2_190():
    r = R('T2-190', tags='NPS10')
    s1 = r.look("Union troops, some led by Meade, driving Wright back at sunset", r"wright.{0,300}(drove|driven|repuls|retire).{0,200}(meade|sunset)|meade.{0,300}wright.{0,200}(drove|driven|repuls|retire)")
    r.el('time', 'Jul 2 ~19:00', 'The repulse is about 19:00, at sunset', INF, X, (), note='no held report prints the hour')
    r.gap('place', 'Cemetery Ridge', 'The place is Cemetery Ridge')
    r.gap('unit', 'Union I and II Corps troops (some led by Meade)', 'Union I and II Corps troops, some led by Meade', search=[s1])
    r.gap('action', 'At sunset drive Wright back.', 'At sunset the Union troops drive Wright back', note="Lee's report has Wright gaining the crest and being compelled to retire; no Union report was found that says who drove him", search=[s1])
    return r


def T2_193():
    r = R('T2-193', tags='EPP; W-D2; SS2; W-LRT')
    r.cite_re('mccand', 1, r"under the immediate direction of Colonel McCandless, dashed across the wheat-field and into the upper end of the woods", expect='Crawford')
    r.cite_re('woff', 2, r"Wofford's brigade, of McLaws' division, was driven back at the same time", expect='Longstreet')
    r.el('time', 'Jul 2 ~19:00 to 19:30', 'The counterattack is between 19:00 and 19:30', INF, X, (), note="no held report prints the hour; the plan's own note gives two literature windows (19:00-19:30 and about 19:30)")
    r.gap('place', 'Plum Run', 'The place is Plum Run')
    r.el('unit', 'Crawford’s Pennsylvania Reserves (McCandless)', "Crawford: the line, under the immediate direction of Colonel McCandless, dashed across the wheat-field and into the upper end of the woods", DOC, SUP, ['mccand'])
    r.gap('unit', 'with Nevin’s VI Corps brigade', "Nevin's VI Corps brigade is with the Reserves", note="the passage found names Bartlett's division of the Sixth Corps, not Nevin")
    r.el('action', 'Counterattack;', 'Crawford: the line under Colonel McCandless dashed across the wheat-field and into the upper end of the woods; the enemy\'s skirmishers were driven back', DOC, SUP, ['mccand'])
    r.el('action', 'Wofford pushed back to Stony Hill;', "Longstreet: Wofford's brigade, of McLaws' division, was driven back at the same time", DOC, 'partial', ['woff'], note="'to Stony Hill' is not stated; the same-time reference is to the fight on Longstreet's left")
    r.el('action', 'Crawford pulls back to the east edge of the Wheatfield.', 'Crawford describes a descent across low marshy ground to a wheat-field lying between two thick belts of woods', DOC, 'partial', ['cr_wheat'], note="the passage describes the ground of the descent; the pull-back to the east edge is not in it")
    r.gap('plan note', '19:00-19:30 (Wikipedia, EPP) vs about 19:30 (Wikipedia second day listing). McCandless’s counterattack toward the Wheatfield also described at dusk (W-LRT).', 'The window is 19:00-19:30 (Wikipedia, EPP) or about 19:30 (Wikipedia second day listing); the counterattack is also described at dusk (W-LRT)', note="leads, not sources: the plan's own conflicting windows")
    return r


def T2_194():
    r = R('T2-194', tags='W-D2; ROSEB')
    r.el('time', 'Jul 2 ~19:00 to 19:30', 'Wofford advances between 19:00 and 19:30', INF, X, (), note='no held report prints the hour')
    r.gap('place', 'Wheatfield Road', 'The place is the Wheatfield Road')
    r.el('unit', 'Wofford; Anderson, Semmes, Kershaw', 'Kershaw: along the wall the division was formed, Semmes in reserve, Barksdale on his left, supported by Wofford in reserve', base=1, tier=DOC, support='partial', note="names Kershaw, Semmes, Wofford; Anderson is not in the passage")
    r.gap('action', 'Wofford advances; the others push east into the Valley of Death.', 'Wofford advances; Anderson, Semmes and Kershaw push east into the Valley of Death')
    return r


def T2_202():
    r = R('T2-202', tags='HN-KH; W-CH; ABT-CH; CWN-CHR; NPS11')
    s1 = r.look("Steuart's brigade pushing up the swale against the 149th and 137th New York after dark", r"steuart.{0,500}(149th|one hundred and forty-ninth|137th|one hundred and thirty-seventh)|(137th|one hundred and thirty-seventh).{0,400}steuart")
    s2 = r.look("a mistaken volley by the 1st North Carolina hitting the 1st Maryland Battalion", r"(first north carolina|1st north carolina).{0,400}(first maryland|1st maryland)|(first maryland|1st maryland).{0,400}(mistake|own men|friends)",
                read="4 hits, read: a Confederate order of battle (Hampton's cavalry, 1st North Carolina Cavalry); a casualty return heading; Steuart's report on Winchester in June (colors taken by the 1st and 3rd North Carolina and 10th Virginia, one given to a lieutenant of the 1st Maryland Battalion); and Steuart's list of regimental commanders (cited): none states a mistaken volley by the 1st North Carolina on the 1st Maryland Battalion")
    s3 = r.look("the 14th Brooklyn drives them back; the 6th Wisconsin runs into their fire", r"(fourteenth brooklyn|14th brooklyn|fourteenth regiment new york state militia).{0,300}(culp|steuart|works)|(sixth wisconsin).{0,300}(fire|culp|works)",
                read="1 hit, read: the 6th Wisconsin marching through the streets of Gettysburg on Jul 1, returning the enemy's fire: not Culp's Hill; no hit for the 14th Brooklyn at the works")
    r.el('time', 'Jul 2 ~19:45 to 22:30 [DUSK]', 'The action runs from about 19:45 to 22:30', INF, X, (), note='no held report prints these hours')
    r.gap('place', 'Culp’s Hill, lower swale', "Culp's Hill, lower swale", note="Greene and Johnson name intrenchments and a line of breastworks, not the lower swale")
    r.el('unit', 'Steuart’s brigade', "Johnson: Steuart's brigade, on the left, carried a line of breastworks", base=2)
    r.cite_re('steu_regs', 2, r"Colonel Warren, Tenth Virginia; Lieutenant-Colonel Walton, Twenty-third Virginia; Major Wood, Thirty-seventh Virginia; Lieutenant-Colonel Brown, First North Carolina; Major Parsley, Third North Carolina, and .{1,3}Lieutenant-Colonel Herbert, First Maryland Battalion Infantry", expect='Steuart')
    r.el('unit', '(1st Maryland Bn, 1st and 3rd NC, 10th, 23rd and 37th Va)', "Steuart's brigade: the commanding officers of the regiments were Colonel Warren, 10th Virginia; Lieutenant-Colonel Walton, 23rd Virginia; Major Wood, 37th Virginia; Lieutenant-Colonel Brown, 1st North Carolina; Major Parsley, 3rd North Carolina; Lieutenant-Colonel Herbert, 1st Maryland Battalion", DOC, SUP, ['steu_regs'])
    r.el('action', 'After dark pushes up the swale against the 149th and 137th NY.', "Johnson: Steuart's brigade carried a line of breastworks", DOC, 'partial', ['jo_steu'], note="the 149th and 137th New York, the swale and 'after dark' are not in this sentence", search=[s1])
    r.el('action', 'The 23rd and 10th Virginia take the empty lower-hill works on the 137th’s right and outflank the 137th NY (Ireland);', "Greene: the intrenchments of Kane's brigade and Williams' division were left unoccupied", DOC, 'partial', ['gr_unocc'], note="states that works were left unoccupied; the 23rd and 10th Virginia, the 137th's right and Ireland are not in this sentence", search=[s1])
    r.gap('action', 'the 6th Wisconsin runs into their fire; the 14th Brooklyn drives them back.', 'The 6th Wisconsin runs into their fire; the 14th Brooklyn drives them back', search=[s3])
    r.gap('action', 'In the night a mistaken volley by the 1st NC hits the 1st Maryland Bn.', 'In the night a mistaken volley by the 1st North Carolina hits the 1st Maryland Battalion', search=[s2])
    r.gap('plan note', 'Confederate occupation of the lower works lasts several hours; upper Culp’s Hill stays in Union hands.', "Confederate occupation of the lower works lasts several hours; upper Culp's Hill stays in Union hands")
    r.notclaimed('Show the works as abandoned and intact at 18:30, entered by Steuart after dark;', "a display instruction of the plan (the works' state at 18:30 is the claim of the T2 works rows)")
    r.gap('plan note', 'the surviving profile today is not the 1863 profile.', 'The surviving profile today is not the 1863 profile', note='a statement about the modern works; no held 1863 text speaks to it')
    return r


def T2_207():
    r = R('T2-207', tags='W-ECH; EPP; SS2')
    r.cite_re('coons', 1, r"About dark, under orders from Colonel Carroll, I moved to the right with the brigade, to support the batteries on the right of the cemetery", expect='Coons')
    r.cite_re('avery_e', 2, r"In this attack. Colonel Avery, of the Sixth North Carolina Regiment, commanding Hoke's brigade, was mortally wounded", expect='Early')
    s1 = r.look("Carroll's brigade retaking Ricketts's position on East Cemetery Hill", r"carroll.{0,400}(ricketts|east cemetery|retak|recaptur)",
                read="1 hit, read: Coons (OR27-1 p.459), the passage cited: 'about dark, under orders from Colonel Carroll, I moved to the right with the brigade, to support the batteries on the right of the cemetery. Arrived at Ricketts' battery'; it does not say the position was lost or retaken")
    s2 = r.look("Gordon never advances", r"gordon.{0,300}(did not advance|never advanc|not advance|halted)",
                read="7 hits, read: Gordon's brigade at Winchester and Kernstown in June, at York, and on Jul 1 breaking Barlow's division, and Early's sentence that Gordon's brigade 'did advance ... but was halted' in an action with Hays's brigade's captured colors (the Winchester fight): none says Gordon did not advance on the evening of Jul 2")
    r.el('time', 'Jul 2 evening [DUSK]', 'The action is about dark on Jul 2', INF, SUP, ['coons'], note="Coons prints 'about dark'; the row's 'evening [DUSK]' is the plan's window")
    r.gap('place', 'East Cemetery Hill', 'The place is East Cemetery Hill', note="Coons names 'the batteries on the right of the cemetery' and Ricketts' battery")
    r.el('unit', 'Carroll’s brigade (II Corps);', "Colonel Coons moved with his regiment under orders from Colonel Carroll (Carroll's brigade)", DOC, SUP, ['coons'])
    r.gap('unit', 'Krzyzanowski’s 58th and 119th NY', "Krzyzanowski's 58th and 119th New York", search=[s1])
    r.el('action', 'Carroll arrives and retakes Ricketts’s position;', "About dark, under orders from Colonel Carroll, the regiment moved to the right with the brigade to support the batteries on the right of the cemetery (Coons)", DOC, 'partial', ['coons'], note="states the move to support the batteries; 'retakes' and the loss of Ricketts's position are not in the sentence", search=[s1])
    r.gap('action', 'Krzyzanowski’s regiments help.', "Krzyzanowski's regiments help", search=[s1])
    r.el('action', 'Avery mortally wounded;', "Early: Colonel Avery, of the Sixth North Carolina Regiment, commanding Hoke's brigade, was mortally wounded", DOC, SUP, ['avery_e'])
    r.gap('action', 'Gordon never advances.', 'Gordon never advances', search=[s2])
    r.gap('plan note', 'Rodes not ready; Ramseur halts at 21:00 (next row).', 'Rodes is not ready; Ramseur halts at 21:00', note='the next row (T2-214) checks the halt')
    return r


def T2_210():
    r = R('T2-210', tags='SS2; W-D2; NPS-H2')
    s1 = r.look("a Confederate council of war on the night of Jul 2 (or the statement that there was none)", r"(general lee|lee|confederate|rebel).{0,150}council of war|council of war.{0,150}(general lee|lee|confederate)",
                read="1 hit, read: a War Department letter of July 1863 asking which corps commander was for fighting 'in the council' (the Union council): not a Confederate council; no hit states that Lee held none")
    s2 = r.look("Ewell ordered to attack the Union right at daylight; Stuart to take position on the left", r"(ewell|johnson).{0,300}(daylight|day.break).{0,300}(attack|renew)|stuart.{0,200}(left|ewell).{0,200}position",
                read="5 hits, read: a Union regiment's report (Stuart's cavalry on the rear), Early (Smith's brigade left under Stuart on the York road), two Rodes-division reports (about 2 a.m. on Jul 3 ordered to the left to re-enforce General Edward Johnson, arrived at daylight) and Lee's letter of Jul 12 to Stuart: none gives an order to Ewell to attack the Union right at daylight or Stuart's assignment")
    r.el('time', 'Jul 2 evening [NIGHT]', 'The decision is taken on the night of Jul 2', INF, X, (), note='the reports do not print an hour for the decision')
    r.gap('place', 'Lee’s headquarters', "The place is Lee's headquarters", note="Lee's report does not name a headquarters for the decision")
    r.gap('unit', 'Lee No', 'Lee alone decides')
    r.gap('action', 'council of war.', 'There was no council of war', note='a negative statement: no report states it', search=[s1])
    r.gap('action', 'Lee resolves to continue; Ewell is ordered to attack the Union right at daylight; Stuart to operate on Ewell’s left.', "Lee resolves to continue; Ewell is ordered to attack the Union right at daylight; Stuart is to operate on Ewell's left", search=[s2])
    r.gap('plan note', 'Lee’s own reconnaissance and plan content: gap.', "Lee's own reconnaissance and the content of his plan", note="the plan's own admission of a gap")
    r.gap('plan note', 'Early July 3 note: Stuart ordered to take position on the Confederate left.', 'On the early morning of Jul 3 Stuart is ordered to take position on the Confederate left', search=[s2])
    return r


def T2_214():
    r = R('T2-214', tags='EPP; W-ECH; W-CEMH')
    s1 = r.look("Ramseur pushes back skirmishers and halts, judging a night attack futile against two lines behind stone walls and artillery", r"ramseur.{0,500}(halt|hold|forbear).{0,300}(stone wall|artillery|two lines)|(two lines).{0,200}(stone wall).{0,200}ramseur")
    s2 = r.look("Rodes deploys late", r"rodes.{0,300}(late|delay|dark).{0,200}(line|deploy)",
                read="1 hit, read: a report of Jul 1: 'about this time Generals Ewell and Rodes appeared upon the field, stating that re-enforcements were coming up': not Jul 2, not a late deployment")
    r.el('time', 'Jul 2 ~21:00 [NIGHT]', 'The halt is about 21:00', INF, X, (), note='no held report prints the hour')
    r.gap('place', 'East Cemetery Hill front', 'The place is the East Cemetery Hill front')
    r.gap('unit', 'Rodes’s division; Ramseur’s brigade', "Rodes's division; Ramseur's brigade")
    r.gap('action', 'Rodes deploys late;', 'Rodes deploys late', search=[s2])
    r.gap('action', 'Ramseur pushes back Union skirmishers and then halts, judging a night attack futile against two lines behind stone walls and artillery.', 'Ramseur pushes back Union skirmishers and then halts, judging a night attack futile against two lines behind stone walls and artillery', note="the earlier reading found an order to halt and form line and a later 'halt and confer'; the judgement and the 'two lines behind stone walls and artillery' are not in it", search=[s1])
    return r


def T2_231():
    r = R('T2-231', tags='NPS-H1')
    s1 = r.look("Geary misreading orders and marching down the Baltimore Pike, then returning to his works", r"geary.{0,400}(baltimore pike|misunderst|mistak).{0,300}(return|back)")
    s2 = r.look("scouts reporting Confederates in the works at Spangler's Spring and a daybreak attack planned", r"spangler.{0,300}(scout|confederate|rebel)|scout.{0,300}(works|breastwork).{0,300}(daybreak|daylight)",
                read="1 hit, read: a report from West Virginia (Spangler's Mills near Raleigh, a company fired into by rebels): a different place; no hit for scouts at Spangler's Spring")
    r.el('time', 'Jul 2 night [NIGHT]', 'The events are in the night of Jul 2', INF, X, (), note='no hour in the reports found')
    r.gap('place', 'Culp’s Hill south slope to the works', "Culp's Hill south slope to the works")
    r.gap('unit', 'Ruger’s division; Lockwood’s brigade; Geary’s division', "Ruger's division; Lockwood's brigade; Geary's division")
    r.gap('action', 'Withdraw in the dark and return;', 'Ruger, Lockwood and Geary withdraw in the dark and return')
    r.gap('action', 'scouts report Confederates in the works at Spangler’s Spring and a daybreak attack is planned.', "Scouts report Confederates in the works at Spangler's Spring and a daybreak attack is planned", search=[s2])
    r.gap('action', 'Geary misread orders, marched down the Baltimore Pike, then returned to his works.', 'Geary misread orders, marched down the Baltimore Pike, then returned to his works', note="Slocum p.764 and Williams p.774 describe the wrong-road march in outline (Two Taverns against Littlestown) per the earlier reading; the sentences are not isolated", search=[s1])
    return r


def T2_232():
    r = R('T2-232', tags='W-CH; W-D2')
    s1 = r.look("Johnson pulling back two brigades and leaving Steuart on the lower heights", r"steuart.{0,400}(lower|remain|alone).{0,300}(johnson|brigades)|johnson.{0,300}(withdr|pull|draw).{0,100}(two|brigades)")
    r.el('time', 'Jul 2 night [NIGHT]', 'The events are in the night of Jul 2', INF, X, (), note='no hour in the report cited')
    r.el('place', 'Culp’s Hill', "Ruger deemed it unwise to attack the enemy, owing to the darkness (on the Culp's Hill front)", INF, SUP, ['ru_dark'], note="the passage does not name the hill")
    r.el('unit', 'A. S. Williams; Johnson’s other two brigades', "Ruger (commanding Williams's division on the day) deemed it unwise to attack the enemy, owing to the darkness", DOC, 'partial', ['ru_dark'], note="Williams himself is not the writer; Johnson's other two brigades are not named")
    r.el('action', 'Williams chooses not to fight in the dark and waits in the open for daylight.', 'Ruger deemed it unwise to attack the enemy, owing to the darkness', DOC, 'partial', ['ru_dark'], note="supports not attacking owing to the darkness; 'waits in the open for daylight' is not in the sentence")
    r.gap('action', 'Johnson pulls back two brigades, leaving Steuart on the lower heights.', 'Johnson pulls back two brigades, leaving Steuart on the lower heights', note="Johnson p.504 has Steuart carrying a line of breastworks and a heavy fire until late in the night; no passage has two brigades pulled back", search=[s1])
    return r


ROWS = [T2_180, T2_184, T2_187, T2_190, T2_193, T2_194, T2_202, T2_207, T2_210, T2_214, T2_231, T2_232]
