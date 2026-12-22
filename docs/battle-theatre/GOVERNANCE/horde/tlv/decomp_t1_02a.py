"""T1 series, batch 2 part a: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_NEXTDAY = "the heading line of the next day's weather table, which the extraction ran into this row; it is the claim of the next day's own row, not of this row"
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_ACTOR = "the plan's label of the actor of a weather row (the weather of the area), not a claim"


def T1_039():
    r = R('T1-039', tags='NPS-CWS')
    s_c = look(r, "that the Pipe Creek orders had not reached Reynolds or Howard", r"circular.{0,250}(not|never) (been )?(receiv|reach)|(not|never).{0,60}(receiv|reach).{0,120}circular")
    r.el('time', 'Jun 29-30 NIGHT', 'The I Corps was on Marsh Creek on the night of Jun 29-30 (seed); the heights north of Emmitsburg on the night of Jun 29 and Marsh Creek on Jun 30 (the corps report)', DOC, CONF, ['dbl29', 'dbl30'], scenario=['A', 'B'])
    r.el('place', 'Marsh Creek, just north of the Maryland line', base=2)
    r.el('place', '(Moritz’s Tavern vicinity ≈6 mi south of town)', base=3, note='Reynolds\' headquarters at Moritz Tavern; the distance of six miles is not in the passages')
    r.el('unit', 'I Corps (Reynolds)', base=3)
    r.el('action', 'Bivouacked along Marsh Creek;', base=4)
    r.gap('action', 'Pipe Creek orders had not reached Reynolds or Howard', 'The Pipe Creek orders had not reached Reynolds or Howard', search=[s_c], note='the circular of Jul 1 is headed Taneytown; no held report of Reynolds or Howard says it had not arrived')
    r.el('plan note', 'Exact night unclear (“June 29-30”);', 'The I Corps bivouac: the night of Jun 29 on the heights north of Emmitsburg, Jun 30 at Marsh Creek', DOC, CONF, ['dbl29', 'dbl30'], scenario=['A', 'B'])
    r.el('plan note', 'Moritz’s Tavern is the Jul 1 04:00 location in row below;', "Reynolds' headquarters on Jun 30 were at Moritz Tavern; two divisions behind Marsh Run", DOC, SUP, ['reynolds_hq', 'reynolds_moritz'])
    r.el('plan note', 'the identification of the two places as the same camp is inferred', 'The bivouac on Marsh Creek and Moritz Tavern are the same camp', INF, SUP, ['reynolds_moritz', 'howard_marsh'], note='an inference of the plan: the headquarters at the tavern and the corps along the creek')
    return r


def T1_040():
    r = R('T1-040', tags='PSL')
    s_p = look(r, "pickets of the night of Jun 29", r"picket.{0,120}(night of (the )?29th|june 29)")
    r.el('time', 'Jun 29 NIGHT', "On the evening of Jun 29 Fremantle and Longstreet talked at length at Longstreet's headquarters at Chambersburg", DOC, SUP, ['frem_chamb29', 'frem_eve'])
    r.el('place', 'Army-wide', base=4)
    r.el('unit', 'Both armies', 'The Union columns of Jun 29 (Itinerary) and the Confederates at Chambersburg and Cashtown', DOC, SUP, ['it29a', 'it29b', 'it29c', 'it29d', 'frem_chamb29'])
    r.el('event', 'Camp life, fires, pickets, civilians:', 'Camp-fires of an advance party of Hill\'s corps seen on the eastern slope of the mountain (Jun 28); the Rebel encampments above Cashtown enlarged (Jun 29); the fires of the camps from the steeple at Chambersburg; Meade\'s headquarters at Middleburg; the First Corps through Emmitsburg with beating drums; Buford\'s camp near Fairfield', DOC, PART,
          ['jac_fires', 'jac_enlarged', 'hoke_fires', 'meade_mid', 'pa_first', 'meade_buford'], search=[s_p], note='fires and a few camps are stated; pickets, sounds and the civilians\' contact with the troops are not (the plan\'s own note)')
    r.el('event', 'not documented in notes', 'Camp life, pickets and civilians of the night of Jun 29 are not documented in the notes', DOC, PART, ['hoke_fires', 'jac_fires'], note='found in part: fires; pickets, lights, sounds and the civilians are not stated', search=[s_p])
    r.notclaimed('Soldier diaries and regimental histories in the primary-source library', NC_SRC)
    r.notclaimed('Tuesday June 30 (armies make contact). Weather: dry, warm; 68/79/71 F.', NC_NEXTDAY)
    return r


def T1_041():
    r = R('T1-041', tags='ENV-Strategy')
    s_d = look(r, "dust on the marching columns of Jun 30", r"dust.{0,100}(30th|june 30)|(30th|june 30).{0,100}dust")
    s_t = look(r, "temperatures of Jun 30", r"thermometer|fahrenheit|meteorolog")
    r.el('time', 'Jun 30 all day', 'June 30 at Emmitsburg: weather rainy; the 26th Pennsylvania without tents for two days after Jun 28, lying in the rain', DOC, PART, ['bown30', 'penny_rain'])
    r.el('place', 'Region', 'Emmitsburg (61st Ohio) and the 26th Pennsylvania', DOC, PART, ['bown30', 'penny_rain'], note='regional statements; none for Gettysburg')
    r.notclaimed('Environment', NC_ACTOR)
    r.el('event', 'Dry; warm;', 'The day was dry and warm', DOC, CONF, ['bown30', 'penny_rain'], scenario=['A', 'B'], note='the 61st Ohio records weather rainy at Emmitsburg on Jun 30')
    r.el('count', '68 F at 07:00, 79 F at 14:00, 71 F at 21:00;', 'The temperature was 68 F at 07:00, 79 F at 14:00 and 71 F at 21:00', PP, PROC, (), search=[s_t], note='values of the weather model; no held text gives a reading for Jun 30')
    r.gap('event', 'dust under road columns inferred', 'The road columns raised dust on Jun 30', search=[s_d], note="no held text states dust on Jun 30; the 61st Ohio and the 26th Pennsylvania speak of rain")
    r.gap('plan note', 'Temperatures documented', 'The temperatures are documented by readings', search=[s_t], note='the readings the plan attributes to Jacobs are in no held text')
    return r


def T1_042():
    r = R('T1-042', tags='W-Litt')
    recut(r, 'T1-042', 'candy_skirm', ['this brigade was ordered to take a position in the woods on the right of the', '(Littlestown), in the direction of Hanover, and on the right'], 'candy')
    s_c = look(r, "the Confederate side of the Littlestown skirmish as a detachment of Stuart's cavalry", r"littlestown.{0,200}(stuart|confederate|rebel)")
    r.el('time', 'Jun 30 before dawn or morning', 'The skirmish was half an hour before the division reached Littlestown (it encamped near the town at noon); Candy\'s brigade ordered to the woods at Littlestown', DOC, CONF, ['geary_skirm', 'geary_noon', 'candy'], scenario=['A', 'B'], note='about 11:30 a. m. (Geary) against before dawn or in the morning (the plan)')
    r.el('place', 'Littlestown', base=2)
    r.el('unit', 'Candy’s brigade (XII Corps, 2nd Div)', 'Candy\'s brigade was ordered to the woods on the right of the town (Littlestown) toward Hanover', DOC, SUP, ['candy'])
    r.el('unit', 'vs Stuart’s detachment', 'The Confederate side was a detachment of Stuart\'s cavalry', DOC, PART, ['geary_skirm', 'geary_retired'], search=[s_c], note='Geary: a skirmish with the cavalry of the rebels, who retired toward Hanover; no report names the detachment as Stuart\'s')
    r.el('action', 'Skirmish;', base=2)
    r.el('action', 'Union skirmishers drive the Confederates off', base=3)
    r.el('plan note', 'Time vague', 'The time of the skirmish: a half hour before noon (Geary), not before dawn', DOC, CONF, ['geary_skirm', 'geary_noon'], scenario=['A', 'B'])
    return r


def T1_043():
    r = R('T1-043', tags='DW; OR-Heth; HNN')
    s_fl = look(r, "a first-light departure of Pettigrew's brigade", r"pettigrew.{0,300}(daylight|first light|early (in the )?morning)")
    s_st = look(r, "the strength of Pettigrew's brigade about 1,800", r"pettigrew.{0,200}(1,8\d\d|1800)")
    s_wd = look(r, "Pettigrew ordered to withdraw if resisted", r"pettigrew.{0,300}(withdraw|avoid|not.{0,30}(engage|bring on))")
    r.el('time', 'Jun 30 first light', 'On the morning of Jun 30 Heth ordered Pettigrew to go to Gettysburg (Heth); about half past nine in the morning the detachment left Cashtown (Hoke 1887)', DOC, CONF, ['heth_or', 'hoke_pettig'], scenario=['H1', 'H2'], search=[s_fl])
    r.el('place', 'Cashtown to Gettysburg, Chambersburg Pike (≈8 mi)', 'Cashtown to Gettysburg, eight miles (Heth 1877: eight miles from Cashtown)', DOC, SUP, ['heth77', 'heth_or'])
    r.el('unit', 'Pettigrew’s brigade', 'Heth ordered Pettigrew to take his brigade to Gettysburg', DOC, SUP, ['heth_or'])
    r.gap('count', '(≈1,800)', "Pettigrew's brigade numbered about 1,800", search=[s_st])
    r.el('unit', 'with empty wagons', 'The Confederates brought 15 wagons to rob the town (Jacobs)', DOC, SUP, ['jac_wagons'])
    r.el('action', 'Leaves Cashtown on a shoe/supply raid,', "Heth ordered Pettigrew to search the town for army supplies, especially shoes (Heth); a supply of shoes at Gettysburg (Heth 1877)", DOC, SUP, ['heth_or', 'heth77'])
    r.gap('action', 'ordered to withdraw if resisted', 'Pettigrew was ordered to withdraw if resisted', search=[s_wd], note='Heth: Pettigrew found a large force of cavalry supported by infantry and did not deem it advisable to enter (see the next row)')
    r.el('plan note', 'Heth’s OR says he ordered the march Jun 30 with return the same day; no time.', 'Heth ordered Pettigrew on the morning of Jun 30 to go to Gettysburg and return the same day (Heth, report; SHSP)', DOC, SUP, ['heth_or', 'heth_shsp'])
    r.el('plan note', 'The Heth shoe story first appears in 1877 (treat as late tradition)', "The report of Sept 13, 1863 itself speaks of searching the town for army supplies, shoes in particular, so the story is not first told in 1877", DOC, 'contradicted', ['heth_or', 'heth_shsp'], note='base record: the shoes are in the report of Sept 13, 1863')
    return r


def T1_044():
    r = R('T1-044', tags='CAV-Hanover; W-GC')
    s_v = look(r, "the 18th Pennsylvania's rear guard meeting Confederate vedettes before 10:00", r"vedettes?.{0,160}(hanover|18th)")
    r.el('time', 'Jun 30 morning (before 10:00)', 'The column reached Hanover about 9 a. m. (Philadelphia Press special), about 10 a. m. (Stuart) or about noon (Richmond, Hammond)', DOC, CONF, ['press_9', 'stuart10', 'rich_noon', 'ham_noon'], scenario=['A', 'B', 'C'])
    r.el('place', 'Hanover and Gitt’s Mill, PA', 'Hanover: the rear guard was attacked in Hanover and driven in', DOC, PART, ['kil_rear', 'stuart10'], note="Hanover is named in the reports; Gitt's Mill is not in the passages cited")
    r.el('unit', 'Kilpatrick’s division (18th PA rear guard)', 'Kilpatrick: his rear guard was attacked in Hanover; the 18th Pennsylvania in the rear (Richmond)', DOC, SUP, ['kil_rear', 'rich_18'])
    r.el('unit', 'vs Stuart’s vedettes', "The enemy was Stuart with three brigades (Kilpatrick); Stuart found a large column of cavalry passing through Hanover", DOC, PART, ['kil_stuart', 'stuart10'], search=[s_v], note="vedettes are not named in the reports")
    r.el('action', '18th PA rear guard hits Confederate vedettes;', 'The 18th Pennsylvania rear guard hit Confederate vedettes before 10:00 and opened the fight', DOC, CONF, ['stuart10', 'rich_noon', 'ham_rear'], scenario=['A', 'B', 'C'], search=[s_v])
    r.el('action', 'Hanover fight opens', 'The fight at Hanover began as Stuart\'s column met Kilpatrick\'s (about 9, 10 or 12 o\'clock by the accounts)', DOC, CONF, ['press_9', 'stuart10', 'rich_noon', 'whig_9'], scenario=['A', 'B', 'C'])
    r.el('plan note', 'Attribution of attackers uncertain (W-Litt, W-GC)', 'Kilpatrick: his rear guard was attacked and driven in; the enemy was Stuart with three brigades; Stuart: Chambliss\' brigade at the head', DOC, CONF, ['kil_rear', 'kil_stuart', 'stuart_chambliss'], scenario=['A', 'B', 'C'])
    return r


def T1_045():
    r = R('T1-045', tags='DW; CAV-HN; W-FD; W- McP; W-Buford')
    s_v = look(r, "vedettes placed west and north of Gettysburg by Buford on Jun 30", r"vedettes?.{0,200}(west|north).{0,100}gettysburg")
    s_s = look(r, "the strength of Buford's division 2,748 or 2,900 or 3,200", r"buford.{0,300}(2,748|2,900|3,200|2748)|(2,748|3,200).{0,300}buford")
    s_n = look(r, "Cutler's loss 454 of 1,007", r"cutler.{0,300}(454|1,007)|(454).{0,200}1,007")
    r.el('time', 'Jun 30 ≈11:00 (mid- morning)', 'Buford entered Gettysburg at 11 a. m. (Buford); 11.30 a. m. (Jacobs); about 10.30 (county history, 1886); the afternoon (Hoke)', DOC, CONF, ['bu_11', 'jac_1130', 'hist_1030', 'hoke_buford'], scenario=['A', 'B', 'E', 'F'])
    r.el('place', 'Gettysburg streets', "Buford entered Gettysburg and found the town in a state of excitement; the enemy had approached to within half a mile; the cavalry passed through Washington Street to the Chambersburg pike (Jacobs)", DOC, SUP, ['bu_11', 'bu_half', 'jac_1130'])
    r.el('unit', 'Buford’s 1st Cavalry Division (Gamble’s and Devin’s brigades;', "Buford's division; Devin's brigade marched by Emmitsburg to Gettysburg on the 30th (Devin; Itinerary)", DOC, PART, ['bu_11', 'dev_scouts', 'it_buford'], note="Gamble's brigade is not named in the passages cited")
    r.gap('count', '≈2,748 / ≈2,900 / ≈3,200)', 'The division numbered about 2,748, 2,900, 3,000 or 3,200', search=[s_s], note="the Abstract of the returns for Jun 30 gives the Cavalry Corps; none of the four division figures is stated in the held reports")
    r.el('action', 'Rides into town;', base=1)
    r.el('action', 'learns Confederates approach from the west on the Chambersburg Pike;', 'The enemy had approached within half a mile of the town (Buford); he pushed them back toward Cashtown', DOC, SUP, ['bu_half', 'bu_parties'])
    r.el('action', 'sends scouts out;', base=3)
    r.gap('action', 'places vedettes west and north', 'Buford placed vedettes west and north of the town', search=[s_v], note='Buford says parties were sent to Mummasburg, Hunterstown and toward Cashtown; vedettes are not named')
    r.el('plan note', 'Arrival: mid-morning (DW) vs ≈11 a.m. (CAV-HN).', 'Arrival about 11 a. m. (Buford)', DOC, CONF, ['bu_11', 'jac_1130', 'hist_1030'], scenario=['A', 'B', 'E'])
    r.el('plan note', 'Strength: 2,748 (W-FD), ≈2,900 (DW), ≈3,200 (W- McP), “about 3,000” (CAV- ABT)', 'The Abstract of the returns of Jun 30 gives the Cavalry Corps; civilians estimated 6,000 (Jacobs, Pierce)', DOC, CONF, ['abs_cav', 'jac_1130', 'pierce_6000'], scenario=['C', 'D'], search=[s_s])
    r.gap('plan note', 'Cutler’s loss 454 of 1,007 (NPS-CWS) vs about 45% (W-FD); 147th NY lost 207 of 380', "Cutler's brigade lost 454 of 1,007; the 147th New York lost 207 of 380", search=[s_n], note="a note of the plan on the casualties of Jul 1, not a claim of Jun 30; no held report in this row's record gives these figures")
    return r


def T1_046():
    r = R('T1-046', tags='CAV-Hanover')
    s_f = look(r, "Forney farm at Hanover", r"forney")
    r.el('time', 'Jun 30 before noon', 'The fight began about 9, 10 or 12 o\'clock; Kilpatrick: a fight of about two hours; the New York Times special: the fight was over in the forenoon', DOC, CONF, ['press_9', 'stuart10', 'rich_noon', 'kil_two', 'tim_fore'], scenario=['A', 'B', 'C', 'D', 'E'])
    r.gap('place', 'Hanover, Forney farm', 'The fight was at the Forney farm', search=[s_f], note='the reports name Hanover and its streets')
    r.el('place', 'Hanover,', 'The fight was at Hanover', DOC, SUP, ['kil_two', 'stuart10'])
    r.el('unit', '18th PA, Farnsworth’s brigade, 6th Michigan (Custer’s combat debut) vs Stuart’s column', 'The 6th Michigan met the enemy\'s skirmishers and drove them to their guns; Farnsworth\'s brigade, the 18th Pennsylvania and Stuart\'s column in the same fight', DOC, PART, ['cust6a', 'cust6', 'kil_two'], note="the 'combat debut' of Custer is not stated in the passages")
    r.el('action', 'Forney farm fight ends just before noon', 'A fight of about two hours, in which the whole command was engaged at different times (Kilpatrick); the battle raged furiously all day (McIrvin); the fight over in the forenoon (Times)', DOC, CONF, ['kil_two', 'whig_35', 'tim_fore'], scenario=['A', 'B', 'D', 'E'])
    return r


ROWS = [T1_039, T1_040, T1_041, T1_042, T1_043, T1_044, T1_045, T1_046]
