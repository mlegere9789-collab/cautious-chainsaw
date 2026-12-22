"""T3 series, batch 1 part a (T3-001 to T3-005): atomic elements of the printed rows (DEC-TLV-ELEMENTS). Spans are copied from the printed row; each element is read against the held text."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'


def T3_001():
    r = R('T3-001', tags='W-ECF; W-STU; ABT-MCAV; STU-RPT')
    r.cite_re('le322', 2, r"He arrived in the afternoon of the following day, and took position on General Ewell.s left\. His leading brigade, under General Hampton, encountered and repulsed a body of the enemy.s cavalry at Hunterstown", expect='R426')
    r.cite_re('st697', 2, r"My advance reached Gettysburg July 2, just in time to thwart a move of the enemy.s cavalry upon our rear by way of Hunter.{1,260}I took my position that day on the York and Heidlersburg roads, on the left wing of the Army of Northern Virginia", expect='R565')
    r.cite_re('st_jk', 2, r"My command was increased by the addition of Jenkins. brigade, who here in the presence of the enemy allowed themselves to be supplied with but 10 rounds of ammunition", expect='R565')
    r.cite_re('st_fl', 2, r"W\. H\. F\. Lee.s secretly through the woods to a position.{1,260}Hampton.s and Fitz\. Lee.s brigades, which had been ordered to follow me", expect='R565')
    r.cite_re('ha_cl', 2, r"I took position on the left of Colonel Chambliss, and threw out sharpshooters", expect='R567')
    r.cite_re('ob_jk', 2, r"Jenkins. Brigade\. Brig\. Gen\. A\. G\. JENKINS\. Col\..{1,4} M\. J\. Ferguson", expect='R424')
    s_rep = r.look("Lee's greeting to Stuart on Jul 2 as a reproach for his lateness", r"reproach|lateness|where have you been",
                   read="3 hits, all read: the lateness of the hour at which an advance was made (Hays, Winchester, 14 Jun); the lateness of the hour at which a night attack was made (Louisiana brigade report); a reproach and mortification over the reputation of a corps (Chancellorsville). None concerns Lee and Stuart")
    s_lee = r.look("Stuart's meeting with Lee on Jul 2 at Lee's headquarters", r"(stuart|cavalry).{0,200}(reported|report).{0,40}(general lee|commanding general).{0,100}(july 2|2d)",
                   read="no hit in the held text; Stuart's own report says only that he took his position on the York and Heidlersburg roads, on the left wing")
    r.el('time', 'Jul 2 ~12:00-15:00 (carry-over)', 'Lee: Stuart arrived in the afternoon of the day after the first; Stuart: my advance reached Gettysburg July 2 (no hour); the secondary hours differ (shortly after noon, noon to 1 p.m., mid-afternoon)', DOC, CONF, ['le322', 'st697'],
         scenario=['W-ECF', 'W-STU', 'ABT-MCAV', 'OR'], note="the reports give the afternoon and no hour; the clock hours of the row's scenarios rest on secondary pages; no default is chosen")
    r.el('place', 'Lee HQ, Seminary Ridge', 'Stuart took his position that day on the York and Heidlersburg roads, on the left wing of the army; the meeting with Lee at his headquarters on Seminary Ridge is not stated', DOC, PART, ['st697'], search=[s_lee],
         note="Stuart places himself on the left wing, not at Lee's headquarters")
    r.el('unit', 'Stuart (Hampton, F. Lee, Chambliss;', "Lee: Hampton's leading brigade at Hunterstown; Stuart: Hampton's and Fitz Lee's brigades were ordered to follow him on Jul 3; Hampton: I took position on the left of Colonel Chambliss on Jul 3", DOC, PART, ['le322', 'st_fl', 'ha_cl'],
         note="Hampton's brigade is placed on Jul 2; Fitz Lee's and Chambliss' brigades are placed by the reports on Jul 3; the day of their arrival is not in these passages")
    r.el('unit', 'Jenkins’s brigade under Col. Ferguson)', "The order of battle lists Jenkins' brigade under Col. M. J. Ferguson in Stuart's division; Stuart says his command was increased by the addition of Jenkins' brigade on the morning of July 3", DOC, SUP, ['ob_jk', 'st_jk'],
         note="Jenkins' brigade joined on Jul 3 (a conflict with the Jul 2 date of the row's own heading is carried in the decision record of conflict C-023)")
    r.el('action', 'Stuart reaches Lee;', 'Stuart: I started myself that night and my advance reached Gettysburg July 2; Lee: Stuart arrived in the afternoon and took position on Ewell\'s left', DOC, PART, ['le322', 'st697'], note='the reports have Stuart arrive and take position; neither has him report to Lee in person at an hour')
    r.el('action', 'his brigades arrive that evening.', "Lee and Stuart: arrival on the afternoon of Jul 2; Hampton's brigade was engaged at Hunterstown on Jul 2 (the hour is carried in rows T3-002); Robertson's and Jones' brigades arrived on July 3 (Lee)", DOC, CONF, ['le322', 'st697'],
         scenario=['W-ECF', 'W-STU', 'ABT-MCAV', 'OR'], note="the 'evening' of the row is in no held report; the brigades did not all arrive on Jul 2")
    r.gap('action', 'Lee’s greeting is recorded as a reproach for his lateness.', "Lee's greeting is recorded as a reproach for Stuart's lateness", search=[s_rep], tier=INF, note='no held report records a greeting; the words come from memoir material')
    r.el('plan note', 'Arrival hour conflicts: shortly after noon (W-ECF); noon-1 pm with Hampton an hour later (one W-STU fetch); mid-afternoon (ABT-MCAV); afternoon (Stuart’s report). The brief says evening.', "The hours differ: shortly after noon, noon to 1 p.m. with Hampton an hour later, mid-afternoon (secondary pages), afternoon (Lee; Stuart gives the day only); the plan's brief says evening, which no held report states", DOC, CONF, ['le322', 'st697'],
         scenario=['W-ECF', 'W-STU', 'ABT-MCAV', 'OR'], note='carried as selectable scenarios, none preferred; the brief\'s evening is a further value with no held passage')
    r.gap('plan note', 'Preferred: early- to-mid afternoon; brigades into position by evening (inferred).', 'Preferred reading: early to mid afternoon, the brigades into position by evening', note="a preference between the scenarios: the owner decides the default; the delegated resolution of conflict C-023 reads 'afternoon of July 2, no hour recorded'", tier=INF)
    return r


def T3_002():
    r = R('T3-002', tags='W-HTN; HAMP-RPT; CWN-STU; W-ECF')
    r.cite_re('ha_ch', 2, r"met the enemy between Hunterstown and Gettysburg\. After skirmishing a short time, he attempted a charge, which was met in front by the Cobb Legion, while I threw the Phillips Legion and the Second South Carolina as supporting forces on each flank of the enemy", expect='R567')
    r.cite_re('ha_hun', 2, r"The brigade was stationed on July 2, at Hunterstown, 5 miles to the east of Gettysburg", expect='R567')
    r.cite_re('ha_night', 2, r"Night coming on, I held the ground until morning, when I found that the enemy had retreated from Hunterstown", expect='R567')
    r.cite_re('ha_w3', 2, r"In the hand-to-hand fight which ensued, as I was endeavoring to extricate the First North Carolina and the Jeff\. Davis Legion, I was wounded, and had to leave the field", expect='R567')
    r.cite_re('gr_dusk', 2, r"just before sunset, I was ordered to report.{1,12}my section of Parrott guns to General Hampton, at Hunters.{1,14}3 miles distant\. Arrived at dusk, and immediately engaged a battery attached to the enemy.s cavalry.{1,100}The engagement lasted until dark, when we were ordered to retire\. Fell back a mile, and took up another position", expect='R479')
    r.cite_re('gr_w3', 2, r"General Hampton was severely wounded by saber cuts in the head", expect='R479')
    r.cite_re('pl_late', 1, r"late in the afternoon, this division met the rebel cavalry near Hunterstown, and, after a spirited affair for two hours, the enemy was driven from his position", expect='R336')
    r.cite_re('ki_sun', 1, r"was attacked by Stuart, Hampton, and Lee at sundown near Hunterstown\. After a spirited affair of two hours, the enemy was driven from this point with great loss, and we encamped for the night\. The second brigade \(General Custer\) fought most handsomely", expect='R359')
    r.cite_re('le298', 2, r"General Wade Hampton was severely wounded in a different action in which the cavalry was engaged yesterday", expect='R426')
    r.cite_re('le322', 2, r"the day after its arrival at Gettysburg it engaged the enemy.s cavalry with unabated spirit, and effectually protected our left\. In.{0,3}this action, Brigadier-General Hampton was seriously wounded", expect='R426')
    s_c = r.look("Custer's charge with Co. A of the 6th Michigan, Norvell Churchill, his horse shot", r"(churchill|norvell)|(custer).{0,300}(company a|co\. a).{0,200}(sixth michigan|6th michigan)",
                 read="12 hits, all read: Major J. M. Norvell, adjutant-general of a Second Corps division (Jul 2); index entries; Lieutenant Charles Norvell of Jenkins' cavalry wounded near Nineveh in June; a Norvell adjutant of a cavalry brigade in June; a captain Churchill in a Pittsburgh order of battle. None is Custer's charge with Company A of the 6th Michigan, his horse, or an orderly Churchill")
    s_f = r.look("Farnsworth's brigade at Hunterstown on Jul 2", r"Farnsworth.{0,200}Hunterstown|Hunterstown.{0,200}Farnsworth",
                 read="no hit in the held text")
    r.el('time', 'Jul 2 afternoon to dark (carry-over)', 'Pleasonton: late in the afternoon, a spirited affair for two hours; Kilpatrick: attacked at sundown, an affair of two hours; Green: arrived at dusk and engaged a battery until dark; Hampton: night coming on', DOC, CONF, ['pl_late', 'ki_sun', 'gr_dusk', 'ha_night'],
         scenario=['Pleasonton', 'Kilpatrick', 'Green'], note="the reports differ on the hour of the fight (late afternoon, sundown, dusk); the row's scenario list holds only the wound date, so the hour readings are named here; none is chosen")
    r.el('place', 'Hunterstown, ~5 mi NE of town', "Hampton: the brigade was stationed on Jul 2 at Hunterstown, 5 miles to the east of Gettysburg; Green: Hunterstown, 3 miles distant", DOC, PART, ['ha_hun', 'gr_dusk'], note="'east' (Hampton) against the row's northeast; the two reports give different distances (5 and 3 miles)")
    r.el('unit', 'Custer’s Michigan Brigade', "Kilpatrick: the second brigade (General Custer) fought most handsomely", DOC, PART, ['ki_sun'], note="the report names Custer's brigade as the second; the name 'Michigan Brigade' is not in the passage")
    r.gap('unit', '(6th Mich Co. A charge);', 'The 6th Michigan, Company A, charged', search=[s_c], tier=INF, note="no held report names the company; Custer's report gives a summary by regiment")
    r.el('unit', 'Farnsworth’s brigade;', "Farnsworth's brigade at Hunterstown on Jul 2", DOC, PART, ['ki_sun'], search=[s_f], note="Kilpatrick's report speaks of his division and of Custer's second brigade; Farnsworth is not named at Hunterstown")
    r.el('unit', 'Hampton’s brigade (Cobb, Phillips, 2nd SC)', 'Hampton: the charge was met by the Cobb Legion, the Phillips Legion and the Second South Carolina on the flanks', DOC, SUP, ['ha_ch'])
    r.el('action', 'Hampton holds the Hunterstown Road;', 'Hampton: night coming on, I held the ground until morning, when I found that the enemy had retreated from Hunterstown', DOC, PART, ['ha_night', 'ha_ch'], note="'the Hunterstown Road' is not named; the ground between Hunterstown and Gettysburg is")
    r.gap('action', 'Custer charges with Co. A, 6th Mich, loses his horse (orderly Churchill saves him);', 'Custer charges with Co. A, 6th Michigan, loses his horse, and his orderly Churchill saves him', search=[s_c], tier=INF, note='no held report has the company, the horse or Churchill')
    r.el('action', 'artillery duel until dark;', 'Green: arrived at dusk and engaged a battery attached to the enemy\'s cavalry; the engagement lasted until dark', DOC, SUP, ['gr_dusk'])
    r.el('action', 'Hampton withdraws toward Gettysburg and camps north of town.', "Hampton: I held the ground until morning; Green: fell back a mile and took up another position, where we remained until morning; neither says toward Gettysburg or north of town", DOC, CONF, ['ha_night', 'gr_dusk'],
         scenario=['Hampton', 'Green'], note='held the ground (Hampton) against fell back a mile (Green); the camp north of town is in no held passage; no default')
    r.el('plan note', 'Hampton wounded at Hunterstown (CWN-STU) vs not mentioned by W-HTN; Hampton’s own report mentions only Jul 3 wounds: conflict.', "Hampton's report has him wounded in the hand-to-hand fight of Jul 3; Lee (4 Jul): in a different action in which the cavalry was engaged yesterday; Lee (Jan 1864): the day after its arrival; Green: saber cuts in the Jul 3 fight; a secondary page puts the wound at Hunterstown on Jul 2", DOC, CONF,
         ['ha_w3', 'le298', 'le322', 'gr_w3'], scenario=['wound at Hunterstown Jul 2', 'wound Jul 3'], note='the held reports of 1863 put the wound on Jul 3; the Jul 2 reading rests on a secondary page; both carried, none chosen')
    r.gap('plan note', 'Hour of the charge not found.', 'The hour of the charge', note="the plan's own statement that the hour was not found; the reports give the afternoon, sundown or dusk for the fight and no hour for a charge", tier=INF)
    return r


def T3_003():
    r = R('T3-003', tags='ST-GREGG; STONEWALL-BDE')
    r.cite_re('gr_noon', 1, r"The First and Third Brigades, of the Second Division, Cavalry Corps, arrived on the battle-field at Gettysburg, July 2, about noon, the Second Brigade having been sent to Westminster\. In compliance with orders from Major-General Pleasonton, commanding the corps, I placed these brigades on the extreme right of our line of battle, and at the point of intersection of the Gettysburg and Hanover turnpike", expect='R344')
    r.cite_re('gr_fence', 1, r"caused the enemy to throw out two regiments deployed\. This force advanced against my line, but was soon compelled to withdraw under the admonition of a half dozen well-directed shells and a telling carbine fire from behind a line of stone fence", expect='R344')
    r.cite_re('jig_a', 1, r"My command arrived and took up position on the pike leading from Gettysburg to Hanover, about 2 miles distant from Gettysburg and in close proximity to General Ewell.s corps, about 11 a\. m\. on", expect='R355')
    r.cite_re('jig_3', 1, r"These regiments were withdrawn about 3 p\. m\., and, by order of General Gregg, I threw forward the Tenth New York Cavalry, under command of Major Avery, and deployed skirmishers to occupy the ground vacated", expect='R355')
    r.cite_re('jig_6', 1, r"at 6 o.clock I ordered 50 dismounted men to clear the hill and find out what was beyond, but they were driven back by a much superior force, and followed until the enemy were checked and driven back by Col\. J\. B\. M.{0,3}intosh.s command", expect='R355')
    r.cite_re('na_6', 2, r"About 6 p\. m\. our line was advanced in a northerly direction, and took position immediately on the north side of the Hanover road\. Our skirmishers being much harassed and forced back by the enemy on our left, I was ordered by Brigadier-General Walker to take my regiment and clear the front, which I at once did, having a sharp skirmish with the enemy", expect='R489')
    r.cite_re('gr_j3', 1, r"The First New Jersey Cavalry was posted as mounted skirmishers to the right and front .{1,6} a wood, the Third Pennsylvania Cavalry deployed as dismounted skirmishers to the left and front in open fields", expect='R344')
    r.cite_re('ob_rank', 1, r"3d Pennsylvania Heavy Artillery, Section Battery H,.{1,4} Capt\. W\. D\. Rank", expect='R009')
    s_b = r.look("Brinkerhoff Ridge and Low Dutch Road as place names in the reports", r"brinkerhoff|low dutch", read="no hit in the held text")
    s_r = r.look("the 1st New Jersey short of carbine ammunition fighting with revolvers on Jul 2", r"(first|1st) new jersey.{0,300}(revolver|carbine|ammunition)",
                 read="2 hits, both read: an artillery casualty return (Battery A, 1st New Jersey Artillery: shrapnel and shell expended) and the Jul 3 charge in column of battalions led by the 1st New Jersey Cavalry (Lieut. Col. Broderick) at Westminster or Hanover; neither is a Jul 2 ammunition shortage or a fight with revolvers on the Hanover road")
    r.el('time', 'Jul 2 ~15:00-17:00 (carry-over)', 'J. I. Gregg: arrived about 11 a. m., two regiments of infantry in front withdrawn about 3 p. m., the 10th New York then deployed as skirmishers; at 6 o\'clock 50 dismounted men sent to clear the hill were driven back; Nadenbousch: about 6 p. m. the line advanced and his regiment cleared the front; D. Gregg: arrived about noon', DOC, CONF,
         ['jig_a', 'jig_3', 'jig_6', 'na_6', 'gr_noon'], scenario=['ST-GREGG', 'STONEWALL-BDE', 'OR'], note='both reports place the drive-back at about 6 p. m., the row prints about 17:00 on two secondary pages; the 15:00 of the row is the withdrawal of the infantry (J. I. Gregg); the values are carried, none is chosen')
    r.el('place', 'Brinkerhoff Ridge, Hanover Rd / Low Dutch Rd', 'D. Gregg: the brigades were placed at the intersection of the Gettysburg and Hanover turnpike with the road in rear of the right of our line; J. I. Gregg: on the pike leading from Gettysburg to Hanover about 2 miles from Gettysburg; Nadenbousch: north side of the Hanover road', DOC, PART,
         ['gr_noon', 'jig_a', 'na_6'], search=[s_b], note="the names Brinkerhoff Ridge and Low Dutch Road are in no held report")
    r.el('unit', 'D. Gregg’s 2nd Cav Div:', 'D. Gregg: the First and Third Brigades of the Second Division, Cavalry Corps, arrived at Gettysburg on Jul 2 about noon', DOC, SUP, ['gr_noon'])
    r.el('unit', '10th NY skirmishers,', 'J. I. Gregg: I threw forward the Tenth New York Cavalry, under command of Major Avery, and deployed skirmishers', DOC, SUP, ['jig_3'])
    r.el('unit', 'Rank’s guns (Btry H, 3rd PA Heavy);', "The order of battle lists Section Battery H, 3d Pennsylvania Heavy Artillery, Capt. W. D. Rank, in the Second Division; the passages of Jul 2 do not name it", DOC, PART, ['ob_rank'], note='its place on Jul 2 is not stated')
    r.el('unit', 'McIntosh (right), I. Gregg (left);', "J. I. Gregg: the enemy were driven back by Col. J. B. McIntosh's command; the right and left of the two commanders are not stated", DOC, PART, ['jig_6'])
    r.el('unit', '2nd Va (Stonewall Bde)', 'Nadenbousch: the Second Virginia Infantry of the Stonewall Brigade cleared the front', DOC, SUP, ['na_6'])
    r.el('action', '10th NY skirmishers on Brinkerhoff Ridge; about 17:00 the 2nd Va drives them back;', 'J. I. Gregg: the Tenth New York deployed as skirmishers; at 6 o\'clock 50 dismounted men were driven back by a much superior force; Nadenbousch: about 6 p. m. my regiment cleared the front, a sharp skirmish', DOC, CONF, ['jig_3', 'jig_6', 'na_6'],
         scenario=['ST-GREGG', 'STONEWALL-BDE', 'OR'], note="the reports say about 6 p. m., the row's 17:00 rests on secondary pages; 'Brinkerhoff Ridge' is not named")
    r.el('action', 'McIntosh dismounts at a stone wall;', "D. Gregg: a telling carbine fire from behind a line of stone fence compelled two enemy regiments to withdraw; McIntosh is not named in this passage and does not dismount in it", DOC, PART, ['gr_fence'])
    r.el('action', '1st NJ (two dismounted battalions) and 3rd PA north of the road;', "D. Gregg: on Jul 3 the First New Jersey was posted as mounted skirmishers and the Third Pennsylvania deployed as dismounted skirmishers in the fields to the left and front", DOC, CONF, ['gr_j3'], scenario=['ST-GREGG', 'OR'],
         note="the report puts this arrangement on the morning of Jul 3, not on Jul 2; 'two dismounted battalions' and 'north of the road' are not in it")
    r.gap('action', '1st NJ short of carbine ammunition fights with revolvers.', 'The 1st New Jersey, short of carbine ammunition, fights with revolvers', search=[s_r], tier=INF, note='no held report states it')
    r.el('plan note', 'Times from ST-GREGG and the Stonewall Brigade site; both secondary.', 'The hours of the row rest on two secondary pages; the reports of J. I. Gregg and Nadenbousch give 3 p. m. and 6 o\'clock', DOC, CONF, ['jig_3', 'jig_6', 'na_6'], scenario=['ST-GREGG', 'STONEWALL-BDE', 'OR'], note="the plan's own admission; two reports of 1863 give hours")
    return r


def T3_004():
    r = R('T3-004', tags='HMDB-13997; HN-KING; GD-CULP; W-CH; CWN-CULP')
    r.cite_re('g_630', 1, r"We remained in this position, with occasional firing of the picket.{1,3} until 6\.30 p\. m\., when the First \(Williams.\) Division and the First and Second Brigades of the Second Division were ordered from my right, leaving the intrenchments of Kane.s brigade and Williams.{1,4}ivision unoccupied on the withdrawal of the troops\. I received orders to occupy the whole of the intrenchments pre.{0,3}viously occupied by the Twelfth Army Corps with my brigade", expect='R307')
    r.cite_re('g_works', 1, r"As soon as we were in position, we began to intrench ourselves and throw up breastworks of the covering height, of logs, cord-wood, stones, and earth\. The same was done by the troops on my right", expect='R307')
    r.cite_re('ge_137', 1, r"General Greene had commenced to extend his brigade, as ordered, along the line of intrenchments, and had barely occupied General Kane.s original position when a vigorous attack was made upon his front and right by the enemy, who quickly occupied the intrenchments left by the First Division\. To meet this attack on his.{1,3}flank, the One hundred and thirty-seventh New York Volunteers, which held the right of Greene.s brigade, changed front, f.{0,3}rm.{1,4}g at a right angle to the rifle-pits", expect='R293')
    r.cite_re('ge_tab', 1, r"The following is a statement of the number of officers and men taken into the engagement:.{1,120}Third Brigade 1,424", expect='R293')
    r.cite_re('ob_gr', 1, r"Third Brigade\. Brig\. Gen\. George S\. Greene\. 60th New York, Col\. Abel Godard\. 78th New York, Lieut\. Col\. Herbert von Hammerste.{1,3}n\. 102d New York.{1,80}137th.{1,6}New York, Col\. David Ireland\. 149th New York", expect='R009')
    s_l = r.look("800 yards of line held by Greene's brigade, 300 yards in the morning", r"(whole|entire|all) (of )?the (intrenchments|line).{0,200}(yards)|(intrenchments|line).{0,100}(800|eight hundred) yards",
                 read="3 hits, all read: Whittier's battery enfilading an advancing line at a distance of 800 yards (Jul 1); a Confederate line of battle 600 to 800 yards behind skirmishers on the Jul 3 front; a Union line 700 or 800 yards from an enemy on an open field (Jul 2, Fifth Corps ground). None gives the length of the line held by Greene's brigade")
    s_h = r.look("head logs on the works of the Twelfth Corps", r"head.?log", read="no hit in the held text")
    s_5 = r.look_lib("works five feet high on Culp's Hill", r"(five|5)\s+(feet|ft)\s+(high|tall).{0,100}(works|breastwork)|(works|breastwork)\w*.{0,60}(five|5)\s+(feet|ft)",
                     read="3 hits in 3 files, all read: a Vicksburg diary of earthworks (parapets 25 feet wide); Hinman's sketches describing a line of breastwork five feet (the Angle, Jul 3); a letter of a Union soldier on an enemy breastwork five feet high. None speaks of the Twelfth Corps works on Culp's Hill")
    r.el('time', 'Jul 2 ~18:30 (carry-over)', "Greene: we remained in this position until 6.30 p. m., when the First (Williams') Division and the First and Second Brigades of the Second Division were ordered from my right", DOC, SUP, ['g_630'])
    r.el('place', 'Culp’s Hill, Union line', "Greene: the crest of the steep and rocky hill on the right of the First Corps; the intrenchments of the Twelfth Army Corps", DOC, PART, ['g_630', 'g_works'], note="Culp's Hill is not named in these passages; the reports name the hill on the right of the First Corps")
    r.el('unit', 'Greene’s 3rd Bde (60th, 78th, 102nd, 137th, 149th NY)', 'The order of battle: Third Brigade, Brig. Gen. George S. Greene: 60th, 78th, 102d, 137th and 149th New York', DOC, SUP, ['ob_gr'])
    r.el('unit', 'alone after Geary’s 1st and Kane’s 2nd Bdes ordered to the Union left', "Greene: the First (Williams') Division and the First and Second Brigades of the Second Division were ordered from my right and I was to occupy the whole of the intrenchments of the Twelfth Corps with my brigade", DOC, SUP, ['g_630'], note="'to the Union left' is not in the passage")
    r.el('count', 'Greene’s single thin brigade (about 1,400 men)', 'Geary: the Third Brigade took 1,424 officers and men into the engagement (the whole engagement, Jul 2 and 3)', DOC, PART, ['ge_tab'], note='a number for the whole engagement, not for 18:30 on Jul 2')
    r.gap('count', 'holds the whole corps line, about 800 yd (was about 300 yd in the morning);', "The brigade holds the whole corps line, about 800 yards (about 300 yards in the morning)", search=[s_l], tier=INF,
          note="Greene says he was to occupy the whole of the intrenchments of the Twelfth Corps; no held report gives the lengths 800 and 300 yards")
    r.el('action', '137th NY changes front into the traverse;', "Geary: the 137th New York, on the right of Greene's brigade, changed front, forming at a right angle to the rifle-pits", DOC, PART, ['ge_137'], note="'the traverse' is the plan's word; the report says a right angle to the rifle-pits")
    r.el('action', 'lower-hill log works left intact but empty.', "Greene: the withdrawal of the troops left the intrenchments of Kane's brigade and Williams' division unoccupied", DOC, PART, ['g_630'], note="'left intact' and 'log works' of the lower hill are not stated; the works of Greene's own line were of logs, cord-wood, stones and earth")
    r.el('action', 'Works about 5 ft high, log, stone and earth with head logs.', "Greene: breastworks of the covering height, of logs, cord-wood, stones, and earth, thrown up as soon as we were in position", DOC, PART, ['g_works'], search=[s_h, s_5], note="log, stone and earth are stated; 'about 5 ft' and 'head logs' are not")
    r.gap('plan note', 'Height (about 5 ft) is the only figure found (HN-KING).', 'About 5 ft is the only height figure found', search=[s_5], tier=INF, note="the plan's statement; the figure rests on a web page that is a lead")
    r.gap('plan note', 'Present-day Culp’s Hill earthwork profile must not be used: veterans rebuilt works late 19th c., CCC rebuilt Iron Brigade works in 1930s.', 'Veterans rebuilt works in the late 19th century and the Civilian Conservation Corps rebuilt the Iron Brigade works in the 1930s', tier=INF,
          note="a rule of the plan against deriving 1863 profiles from the present works; the rebuilding dates are in no held text read for this row")
    return r


def T3_005():
    r = R('T3-005', tags='W-CH; ENV-ASTRO')
    r.notclaimed('(carry-over)', "the plan's label that the event of the row began on the day before the section's day")
    r.cite_re('g_7', 1, r"Before any further movements could be made, we were attacked on the whole of our front by a large force a few minutes before 7 p\. m\. The enemy made four distinct charges between 7 and 9\.30 p\. m\.", expect='R307')
    r.cite_re('wi_7', 2, r"the brigade I.{0,3}mained until 7 p\. m\. of July 2, when, after changing position to the left of Jones. brigade, it .{1,4} ordered forward in line of battle toward the heights in front, about three-quarters of a mile", expect='R483')
    r.cite_re('jo_adv', 2, r"I then advanced my infantry to the assault of the enemy.s strong position.{1,260}Jones. brigade in advance, followed by Nicholls. and Steuart.s", expect='R481')
    r.cite_re('jo_dark', 2, r"By the time my other brigades had crossed Rock Creek and reached the base of the mountain, it was dar.{1,3}\.", expect='R481')
    r.cite_re('ew_wi', 2, r"F\. T\. Nicholls \(Louisiana\), temporarily command.{1,8}Col\. J\. M\. Williams, of the Second Louisiana Regiment, in the ab.{0,3}sence of General Nicholls", expect='R467')
    s_j = r.look("Colonel Williams of Nicholls' brigade named Jesse", r"jesse m\. williams|williams.{0,60}jesse", read="no hit in the held text")
    r.el('time', 'Jul 2 ~19:00,', "Greene: attacked a few minutes before 7 p. m.; Williams (Nicholls' brigade): ordered forward at 7 p. m.; Johnson: by the time the brigades had crossed Rock Creek and reached the base of the mountain it was dark", DOC, CONF, ['g_7', 'wi_7', 'jo_dark'], scenario=['Greene/Williams', 'Johnson'],
         note="7 p. m. (Greene, Williams) against dark at the base of the hill (Johnson): the record carries the two readings, none chosen")
    r.el('time', 'sun ~4.5 deg up az 296', 'The sun altitude about 4.5 degrees and azimuth 296 at 19:00 on Jul 2 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'Culp’s Hill, east slope, Rock Creek crossing', "Johnson: the brigades crossed Rock Creek and reached the base of the mountain; the enemy's position was a rugged and rocky mountain", DOC, PART, ['jo_adv', 'jo_dark'], note="'east slope' and 'Culp's Hill' are not named in the passage")
    r.el('unit', 'Johnson’s div:', "Johnson: I then advanced my infantry to the assault: Jones' brigade in advance, followed by Nicholls' and Steuart's", DOC, SUP, ['jo_adv'])
    r.el('unit', 'Steuart,', "Johnson: Jones' brigade in advance, followed by Nicholls' and Steuart's", DOC, SUP, ['jo_adv'])
    r.el('unit', 'Nicholls (Col. Jesse M. Williams),', "Ewell: Nicholls' brigade temporarily commanded by Col. J. M. Williams; Williams reports for the brigade", DOC, PART, ['ew_wi', 'wi_7'], search=[s_j], note="the first name Jesse is in no held report; the initials J. M. are")
    r.el('unit', 'J. M. Jones', "Johnson: Jones' brigade in advance", DOC, SUP, ['jo_adv'])
    r.el('action', 'Ewell’s main assault: the three brigades cross Rock Creek and climb the eastern slope.', "Johnson: in obedience to an order from the lieutenant-general commanding I advanced my infantry to the assault; the brigades crossed Rock Creek and reached the base of the mountain", DOC, PART, ['jo_adv', 'jo_dark', 'wi_7'], note="'eastern slope' and 'main assault' are the plan's words; Walker's brigade did not take part that night (Johnson)")
    r.el('plan note', 'Sunset 19:32 LMT, civil twilight ends 20:04 (computed, ENV-ASTRO).', 'Sunset 19:32 local mean time and the end of civil twilight at 20:04 on Jul 2 1863', PROC, 'computed', (), note=EPH)
    return r


ROWS = [T3_001, T3_002, T3_003, T3_004, T3_005]
