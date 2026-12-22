"""Batch 1 (part b): rows T2-138 to T2-166 of horde/tlv/batch-01.jsonl cut into atomic elements (DEC-TLV-ELEMENTS)."""
from decomp_lib import R

DOC, INF, X, SUP = 'documented', 'inferred', 'unsupported', 'supported'


def T2_138():
    r = R('T2-138', tags='ABT-DL')
    s = r.look("the skirmish of the 2nd US Sharpshooters at the Slyder farm", r"slyder")
    s2 = r.look("the Sharpshooters' skirmish slowing Law and their withdrawal toward the Round Tops", r"sharpshooters.{0,300}(round top|law)",
                read="6 hits, read: the 12th New Jersey and 14th Connecticut at the Bliss barn (Jul 2-3, Hays's front); a regiment under a sharp fire from the enemy's sharpshooters (Jul 3); Ewell/Early on sharpshooters at Ashby's Gap; Harney, 14th North Carolina; and Robertson (OR27-2): the enemy's sharpshooters 'from behind the numerous rocks, fences, and houses in the field' as the brigade approached the base of the mountain, 'General Law moved...' - Union sharpshooters fired on Robertson's brigade near Law's line; no hit names the 2nd US Sharpshooters, the Slyder farm, a slowing of Law, or a withdrawal east")
    r.el('time', 'Jul 2 ~16:30', 'The skirmish is about 16:30', INF, X, (), note='no held report prints an hour for the sharpshooters at this place')
    r.gap('place', 'Slyder farm, Slyder’s Lane', "The skirmish is at the Slyder farm, Slyder's Lane", search=[s])
    r.el('unit', '2nd US Sharpshooters (III Corps)', 'Stoughton: on the morning of July 2 he was placed in line on the extreme left of the Third Corps', base=1)
    r.gap('action', 'Skirmish slows Law’s advance;', "The skirmish slows Law's advance", search=[s2])
    r.gap('action', 'the sharpshooters withdraw east toward the Round Tops and draw Law’s men.', "The sharpshooters withdraw east toward the Round Tops and draw Law's men", search=[s2])
    return r


def T2_140():
    r = R('T2-140', tags='W-D2; W-DEN; SS2; NPSHB9')
    r.cite_re('crest', 2, r"lieutenant-colonel .{1,8}, with the first texas regiment.{0,12}pressed forward to the crest of .{1,6} hill and dri.{1,6}en the enemy from his .{1,3}attery", expect='Robertson')
    s1 = r.look("a fight 'for over an hour' at Devil's Den / Houck's Ridge", r"(devil.s den|houck).{0,300}(hour|hours)")
    s2 = r.look("the stone fence on Houck's Ridge (pre-existing) and Ward's brigade not building works", r"stone (fence|wall).{0,200}(houck|ward.s brigade|devil)|(houck|ward.s brigade|devil.s den).{0,200}stone (fence|wall)")
    r.el('time', 'Jul 2 ~16:30', 'The heavy fighting begins about 16:30', INF, X, (), note='Ward p.493 and Robertson give no hour at this place in the passages cited')
    r.gap('place', 'Devil’s Den, Houck’s Ridge', "The place is Devil's Den, Houck's Ridge", note="the OR27 passages name a hill and a battery, not Houck's Ridge or Devil's Den", search=[s1])
    r.el('unit', 'Robertson’s 1st Texas and 3rd Arkansas', "Lieutenant-Colonel Work with the First Texas pressed forward to the crest of the hill and drove the enemy from his battery (Robertson)", DOC, SUP, ['crest'], note='names the 1st Texas; the 3rd Arkansas is not in this passage')
    r.el('unit', 'vs Ward’s brigade (Birney’s division); Smith’s 4th NY Battery (six pieces)', "Ward: to those on the left, not to fire at a longer distance than 200 yards; the enemy had approached to within 200 yards (Ward's brigade); Smith's battery lost three 10-pounder Parrott guns", DOC, SUP, ['wa_200', 'sm_lost'], note="'six pieces' is not in either passage")
    r.gap('count', '(six pieces)', "Smith's 4th New York Battery had six pieces", search=[])
    r.gap('action', 'Heavy fighting for over an hour;', 'Heavy fighting for over an hour', search=[s1])
    r.el('action', '1st Texas takes the crest and three guns.', "The First Texas pressed forward to the crest and drove the enemy from his battery; Smith's battery lost three guns", DOC, 'partial', ['crest', 'sm_lost'], note="the two passages are about the same fight but no passage says that the 1st Texas took the three guns")
    r.gap('plan note', 'Ward’s brigade lacked time or inclination to build works;', "Ward's brigade lacked time or inclination to build works", search=[s2])
    r.gap('plan note', 'the stone fence on Houck’s Ridge is pre- existing.', "The stone fence on Houck's Ridge is pre-existing", search=[s2])
    return r


def T2_141():
    r = R('T2-141', tags='W-D2; PHIF; NPS6; ABT- DL')
    s1 = r.look("Hood wounded about 16:50 / 20 minutes into the advance", r"hood.{0,300}(wounded|wound).{0,200}(minutes|4\.?50|five o.clock)")
    s2 = r.look("Law next in command not told until late (Hood wounded)", r"(law).{0,200}(assume|took command|succeeded).{0,100}hood|hood.{0,200}(wounded|disabled).{0,200}law.{0,100}(command|informed|notified)")
    r.el('time', 'Jul 2 ~16:30', 'Hood is wounded about 16:30-16:50', INF, X, (), note='Longstreet prints no hour; the plan takes about 16:50 from Phifer, a secondary source', search=[s1])
    r.gap('place', 'Hood’s front, Slyder’s Lane', "Hood's front, Slyder's Lane", note="Longstreet does not name the place")
    r.el('unit', 'Hood Wounded', 'General Hood is the officer wounded (Longstreet)', DOC, SUP, ['lo_hood'])
    r.el('action', 'shortly after the advance begins', 'General Hood received a severe wound soon after getting under fire, and was obliged to leave the field', DOC, SUP, ['lo_hood'])
    r.gap('action', '(Phifer: about 20 minutes in, about 16:50).', 'Hood is wounded about 20 minutes into the advance, about 16:50 (Phifer)', note="Phifer is a secondary reading", search=[s1])
    r.gap('action', 'Law, next in command, is not told until late.', 'Law, next in command, is not told until late', search=[s2])
    return r


def T2_143():
    r = R('T2-143', tags='W-D2; NPS7; SS2')
    r.cite_re('ellis', 1, r"The One hundred and Twenty-fourth New York lost its colonel and major \(both shot through the head\)\. Col\. A\. Van Home Ellis was one of those dashing and chivalrous spirits that we frequently read of, but seldom encounter in real life\. He fell while gallantly leading his men in a charge", expect='Ward')
    r.cite_re('crom', 1, r"in this he was ably seconded by Lieutenant-Colonel Cummins and Major Cromwell, the major falling within a few seconds of the colonel, and the lieutenant-colonel being severely wounded", expect='Ward')
    r.cite_re('ellis_b', 1, r"Colonels Ellis and Wheeler.{1,8}fell.{1,8}dead.{1,8}with their crowns to the foe.{1,8}at the head of their regiments", expect='Bimey')
    s = r.look('the low stone fence of the field of the 124th New York counterattack', r"(124th|one hundred and twenty.fourth).{0,400}(fence|wall)",
               read="1 hit, read: a report of the 4th Maine (Jul 2, about 7.30 a.m.): the regiment took position behind a stone wall with the 20th Indiana on its right and the 124th New York on its left; it speaks of a wall at the 124th's place in the morning, not of a low stone fence bounding the field of a counterattack from above Devil's Den")
    r.el('time', 'Jul 2 ~16:30 to 17:00', 'The counterattack is between 16:30 and 17:00', INF, X, (), note='neither passage prints an hour')
    r.gap('place', 'Houck’s Ridge', "The place is Houck's Ridge", note="Ward and Birney do not name the ridge in these passages")
    r.el('unit', '124th New York (Ellis, Cromwell)', "The 124th New York (Colonel A. Van Horne Ellis, Major Cromwell) of Ward's brigade", DOC, SUP, ['wa_124', 'ellis', 'crom'])
    r.el('action', 'Counterattacks', 'Colonel Ellis fell while gallantly leading his men in a charge (the 124th New York)', DOC, SUP, ['ellis'])
    r.gap('action', 'from above Devil’s Den across a field bounded by a low stone fence;', "The counterattack comes from above Devil's Den across a field bounded by a low stone fence", search=[s])
    r.el('action', 'both leaders killed.', 'The 124th New York lost its colonel (Ellis) and its major (Cromwell), both shot through the head, the major falling within a few seconds of the colonel (Ward); Colonels Ellis and Wheeler fell dead at the head of their regiments (Birney)', DOC, SUP, ['ellis', 'crom', 'ellis_b'])
    return r


def T2_144():
    r = R('T2-144', tags='W-LRT; SS2')
    r.cite_re('bane', 2, r"Being joined by the Fifth Texas on my right\. I again attempted to ; drive the enemy from the heights by assaidts\. but with like results", expect='Bane')
    s1 = r.look("Law's five regiments' first attacks 'thrown back by the first volley'", r"(forty-seventh|fifteenth|fourth) alabama.{0,400}(volley|repulsed|thrown back)",
                read="1 hit, read: Bane (4th Texas, OR27-2 p.411): joined by the 5th Texas on his right he again tried to drive the enemy from the heights 'with like results'; re-enforced by the 48th and 44th Alabama 'we again charged their works, but were repulsed' and fell back under Law's order; no first volley, no 47th or 15th Alabama")
    s2 = r.look("Law's men exhausted, out of water, after more than 20 miles", r"(exhaust|fatigu|water).{0,200}(law|alabama|texas)|(law|alabama).{0,300}(without water|canteens|exhausted)",
                read="3 hits, read: Hillyer (OR27-2 p.400): 'in our wornout condition, we could not advance' and 'worn out with fatigue'; Hall (5th Alabama of Rodes's division, p.596, Jul 1) on a rapid march; an order about water on the march (part 3): none says Law's brigade was out of water")
    r.el('time', 'Jul 2 ~16:30 to 17:00', 'The first attacks are between 16:30 and 17:00', INF, X, (), note='Scruggs gives 3.30 p.m. as the hour of arrival; no report gives the hour of the first attack')
    r.gap('place', 'South-west slope, Little Round Top', 'The place is the south-west slope of Little Round Top', note="no OR27 report found names it for this brigade (Law's own report is not held)")
    r.gap('unit', 'Law’s brigade: 4th, 15th, 47th Alabama and 4th, 5th Texas', "Law's brigade: 4th, 15th and 47th Alabama and 4th and 5th Texas", note="Law's own report is not held; the five regiments are not listed in one OR27 passage")
    r.el('action', 'First attacks; independent assaults; the first volley throws them back.', 'Bane (4th Texas): joined by the 5th Texas he again attempted to drive the enemy from the heights by assaults, with like results; re-enforced, charged again and was repulsed', DOC, 'partial', ['bane'], note='states repeated assaults repulsed for the 4th and 5th Texas; the first volley and the Alabama regiments of the row are not stated', search=[s1])
    r.el('action', 'Men exhausted,', 'Scruggs: after a rapid and fatiguing march of about 24 miles, arrived at the scene of action at 3.30 p. m.', base=1, tier=DOC, support='partial', note="supports fatigue after a march of about 24 miles and an arrival hour, not that the men were out of water")
    r.gap('action', 'out of water, after 20+ miles of marching.', 'The men were out of water, after more than 20 miles of marching', search=[s2])
    return r


def T2_149():
    r = R('T2-149', tags='W-DEN')
    r.cite_re('weed', 1, r"a few moments after general weed, the brigade commander, had placed his command in position on this ridge, he was mortally wounded on the summit, near the battery\. lieutenant hazlett, commanding the battery, while offering his assistance to general weed, fell, mortally wounded", expect='Garrard')
    s1 = r.look("Confederate sharpshooters near Devil's Den firing on Little Round Top, and Weed and Hazlett shot by them", r"sharpshooter.{0,300}(weed|hazlett|round top)|(weed|hazlett).{0,300}sharpshooter",
                read="2 hits, read: a casualty list heading 'United States Sharpshooters'; Garrard (146th NY, p.651): on the next day the brigade, 'under the shells of the enemy and exposed to their sharpshooters, it was not engaged to any extent': no hit says Weed or Hazlett was shot by a sharpshooter or places sharpshooters near Devil's Den")
    r.el('time', 'Jul 2 afternoon', 'Weed and Hazlett fall on Jul 2', INF, SUP, ['weed'], note='Garrard prints no hour in the passage; the plan itself says "hour not stated"')
    r.gap('place', 'Rocks near Devil’s Den', "The fire comes from the rocks near Devil's Den", search=[s1])
    r.gap('unit', 'Confederate sharpshooters', 'Confederate sharpshooters did the firing', search=[s1])
    r.gap('action', 'Fire on Little Round Top;', 'Confederate sharpshooters fire on Little Round Top on Jul 2', note="Garrard's 'exposed to their sharpshooters' is for the next day (Jul 3)", search=[s1])
    r.el('action', 'Weed and Hazlett are among the victims.', 'General Weed was mortally wounded on the summit near the battery; Lieutenant Hazlett, commanding the battery, fell mortally wounded', DOC, SUP, ['weed'], note='the passage names no sharpshooter as the cause')
    r.gap('plan note', 'Hour not stated; fire continues into the early evening (Ayres’s division at about 19:00).', "The fire continues into the early evening (Ayres's division at about 19:00)", note="the plan's own admission 'hour not stated'")
    return r


def T2_151():
    r = R('T2-151', tags='NPS6; W-D2')
    r.cite_re('wheel', 1, r"The Twentieth Indiana lost its colonel \(shot through the head\)", expect='Ward')
    s1 = r.look("the 20th Indiana's loss of 'over half' in 30 minutes", r"(twentieth indiana|20th indiana).{0,500}(half|thirty minutes|per cent|percent)")
    s2 = r.look("the 99th Pennsylvania reinforcing the 20th Indiana; the 40th NY and 6th NJ into the Plum Run valley", r"(fortieth new york|sixth new jersey).{0,300}(plum run|valley|ravine)")
    r.el('time', 'Jul 2 ~16:30 to 17:30', 'The fight is between 16:30 and 17:30', DOC, SUP, ['ta_4pm'], note='Taylor gives about 4 p.m. for the attack on the 20th Indiana; the window end is not stated')
    r.gap('place', 'Houck’s Ridge', "The place is Houck's Ridge", note="Taylor and Ward do not name the ridge in these passages")
    r.el('unit', '20th Indiana; 99th Pennsylvania; 4th Maine; 40th NY; 6th NJ', "Taylor: about 4 p. m. the line of the 20th Indiana was attacked by the enemy; Taylor's own regiment (4th Maine) was moved to the extreme left to support the Ninety-ninth Pennsylvania", base=1)
    r.el('action', '20th Indiana suffers heavy losses (over half in 30 minutes, colonel killed);', 'The Twentieth Indiana lost its colonel (shot through the head) (Ward)', DOC, 'partial', ['wheel', 'ta_4pm'], note='colonel killed is stated; over half in 30 minutes is not', search=[s1])
    r.gap('action', '99th PA reinforces; 40th NY and 6th NJ go into the Plum Run valley.', 'The 99th Pennsylvania reinforces; the 40th New York and 6th New Jersey go into the Plum Run valley', search=[s2])
    r.gap('plan note', '4th Maine specifics are a gap.', 'The 4th Maine specifics are unknown', note="the plan's own admission; carried as a gap")
    return r


def T2_154():
    r = R('T2-154', tags='SS2; W-140NY; W-146NY')
    r.cite_re('warren', 1, r"the leading regiment, under the direction of General Warren, chief engineer army of the Potomac, was led to the left, up on what is known as Round Top ridge", expect='Garrard')
    s1 = r.look('Warren bringing Weed\'s brigade, the 140th New York first', r"(warren|weed).{0,300}(one hundred and fortieth|140th)|(one hundred and fortieth|140th).{0,300}(warren|weed)",
                read="4 hits, read: the order-of-battle table and the casualty table (Weed's brigade: 140th New York, O'Rorke; 146th New York, Garrard); Ayres' report on the death of Weed and O'Rorke; and Garrard (146th NY, p.651): 'the leading regiment, under the direction of General Warren, chief engineer, was led to the left, up on what is known as Round Top ridge' - no hit says the 140th went first or that Warren was nicked")
    s2 = r.look("uniform of the 140th and 146th New York", r"zouave|regulation blue|uniform.{0,100}(one hundred and (fortieth|forty-sixth))",
                read="6 hits, read: Collis' Zouaves (114th Pennsylvania) in a report and an index entry; the Lansing Zouaves and the Duryea Zouaves of New York in other contexts: none concerns the uniform of the 140th or 146th New York")
    r.el('time', 'Jul 2 ~17:00', 'The brigade arrives about 17:00', INF, X, (), note='no held report prints the hour')
    r.el('place', 'Little Round Top', 'The leading regiment was led to the left, up on what is known as Round Top ridge (Garrard)', INF, SUP, ['warren'], note="'Round Top ridge' is the report's name for the place")
    r.el('unit', 'Weed’s brigade (V Corps): 140th NY (O’Rorke) first', "Weed's brigade (V Corps): 140th New York (Col. P. H. O'Rorke), 146th New York (Col. Garrard)", DOC, 'partial', ['warren'], note="the order-of-battle tables name the brigade and its regiments; 'the 140th first' is not stated", search=[s1])
    r.el('action', 'Warren brings Weed’s brigade, sending the 140th NY first; Warren is nicked by a sharpshooter’s bullet.', "The leading regiment of Weed's brigade, under the direction of General Warren, was led to the left, up on Round Top ridge (Garrard)", DOC, 'partial', ['warren'], note="the leading regiment is not named as the 140th; no report says Warren was nicked", search=[s1])
    r.gap('action', 'The 140th NY wears regulation blue at Gettysburg (Zouave dress issued January 1864); the 146th NY (also Weed’s brigade) wore Zouave style from June 3, 1863.', 'The 140th NY wears regulation blue at Gettysburg (Zouave dress issued January 1864); the 146th NY wore Zouave style from June 3, 1863', note='the plan rests on Wikipedia, a lead; no OR statement exists', search=[s2])
    return r


def T2_155():
    r = R('T2-155', tags='ABT-WF2; NPS8')
    r.cite_re('wall17', 1, r"The Seventeenth Maine took a strong position behind a stone wall", expect='Trobriand')
    r.cite_re('winslow', 1, r"on his right Winslow's \(D, First New York, six 13-pounders\), in a wheat-field, separated from Smith by a belt of woods", expect='Hunt')
    s1 = r.look("two regiments of Burling's brigade at the Wheatfield", r"burling.{0,300}(two regiments|wheat)")
    s2 = r.look("a stone wall of the 17th Maine existing before the battle", r"(wall|fence).{0,100}(already (there|built)|had been built|before the battle|erected by)",
                read="1 hit, read: Hall (p.439): troops 'crowded to the slight cover of the rail fence, mixing with the troops already there' (Jul 1, another place); none says the 17th Maine's stone wall existed before the battle")
    r.el('time', 'Jul 2 ~17:00', 'The defence begins about 17:00', INF, SUP, ['ti_430'], note="Tilton: at 4.30 p.m. the brigade advanced and was placed by order of General Barnes; the plan's 17:00 is half an hour later")
    r.gap('place', 'Wheatfield, Stony Hill', 'The place is the Wheatfield and Stony Hill', note="de Trobriand names 'a wheatfield' and a stone wall; Stony Hill is not named in the passages cited")
    r.el('unit', 'Trobriand’s brigade (17th Maine behind a stone wall),', 'De Trobriand moved the Seventeenth Maine across a wheatfield to fill a gap on his right; it took a strong position behind a stone wall', DOC, SUP, ['dt_17', 'wall17'])
    r.el('unit', 'Winslow’s NY battery,', "Winslow's battery (D, First New York, six 13-pounders) in a wheat-field, separated from Smith by a belt of woods (Hunt)", DOC, SUP, ['winslow'], note="Hunt's passage is about the battery's position in the Third Corps line; no hour")
    r.gap('unit', 'two regiments of Burling’s brigade;', "Two regiments of Burling's brigade", search=[s1])
    r.el('unit', 'Tilton’s and Sweitzer’s brigades (Barnes, V Corps) reinforce', "Tilton: at 4.30 p. m. on July 2 the brigade advanced to the front and was placed by order of General Barnes", base=2, note="Sweitzer's brigade is not in this passage")
    r.gap('action', 'Defence of Stony Hill and the Wheatfield.', 'Defence of Stony Hill and the Wheatfield', note='as printed; the reports name the wheatfield and the stone wall, not Stony Hill')
    r.gap('plan note', 'The 17th Maine stone wall is pre- existing.', 'The 17th Maine stone wall is pre-existing', search=[s2])
    return r


def T2_162():
    r = R('T2-162', tags='W-D2')
    r.cite_re('bir300', 1, r"A portion of his command, under General Barnes, had been placed in rear of the right of De Trobriand's brigade, but during the fight he withdrew his force, and formed some 300 yards farther in the rear", expect='Bimey')
    r.cite_re('fall', 1, r"Colonel Sweitzer, commanding the Second Brigade, on the left of the First, was immediately notified of this change upon his right, and directed to fall back in good order, and to take up a new position a short distance in his rear", expect='Barnes')
    s1 = r.look("Barnes withdrawing without consulting Birney", r"barnes.{0,300}(without|consult|inform).{0,100}birney|birney.{0,300}(without|not consulted).{0,100}barnes")
    s2 = r.look("de Trobriand and the 17th Maine obliged to follow Barnes's withdrawal", r"(trobriand|seventeenth maine).{0,300}(barnes).{0,200}(withdr|fell back|retire)")
    r.el('time', 'Jul 2 ~17:30', 'The withdrawal is about 17:30', INF, X, (), note='Birney: during the fight; Barnes prints no hour in the passage found')
    r.el('place', 'Stony Hill', 'The place is in rear of the right of De Trobriand\'s brigade (Birney)', INF, SUP, ['bir300'], note="Stony Hill is the plan's name for the place; the report says the right of De Trobriand's brigade")
    r.el('unit', 'Barnes (V Corps)', 'A portion of Barnes\' command had been placed in rear of the right of De Trobriand\'s brigade; Barnes\'s division: Colonels Tilton, Sweitzer and Vincent', DOC, SUP, ['bir300', 'ba_div'])
    r.el('action', 'Withdraws Tilton and Sweitzer about 300 yards', "During the fight Barnes withdrew his force and formed some 300 yards farther in the rear (Birney); Sweitzer was directed to fall back and take up a new position a short distance in his rear (Barnes)", DOC, SUP, ['bir300', 'fall'], note='Tilton is not named in the withdrawal passages')
    r.gap('action', 'without consulting Birney;', 'Barnes withdraws without consulting Birney', search=[s1])
    r.gap('action', 'Trobriand and the 17th Maine must follow.', 'Trobriand and the 17th Maine must follow', search=[s2])
    return r


def T2_166():
    r = R('T2-166', tags='SS2; W-LRT')
    r.cite_re('vmw', 1, r"Colonel Vincent, commanding the brigade, while rallying this part of his command, fell, mortally wounded", expect='Barnes')
    r.cite_re('rice', 1, r"Colonel Vincent, commanding brigade, was wounded, and the command fell upon Col\. J\. C\. Rice", expect='Cormer')
    r.cite_re('d7', 1, r"The colonel commanding hereby announces to the brigade the death of Brig\. Gen\. Strong Vincent\. He died near Gettysburg, Pa\., July 7, 1863, from the effects of a wound received on the 2d instant", expect='Rice')
    r.cite_re('m16', 1, r"he made a desperate attack upon the extreme right of the brigade, forcing back a\. part of the Sixteenth Michigan\. This regiment was broken, and, through some misunderstanding of orders, explained in the official report of the commanding officer, it was thrown into confusion; but being immediately supported by the One hundred and fortieth New York Volunteers, the line became again firm", expect='Rice')
    s2 = r.look("O'Rorke killed", r"(rorke).{0,300}(killed|fell|shot)", read="3 hits, read: Rice p.617 (cited), the 16th Michigan's report heading, and Ayres p.635 naming Col. P. H. O'Rorke 'a brave and valuable officer' after the death of Weed: none states in so many words that O'Rorke was killed")
    r.el('time', 'Jul 2 ~17:30', 'The fight is about 17:30', INF, X, (), note='no held report prints the hour')
    r.gap('place', 'West slope, Little Round Top', 'The place is the west slope of Little Round Top', note="Sykes says 'the rocky height'; Barnes does not give a slope")
    r.el('unit', '16th Michigan; 48th Alabama and 4th Texas; 140th NY (O’Rorke)', "Sykes: Vincent's brigade of the division had seized the rocky height, closely followed by Weed's brigade; Rice: the 16th Michigan and the 140th New York named", DOC, 'partial', ['sy_vin', 'm16'], note='the 48th Alabama and 4th Texas are not named in these passages')
    r.el('action', '16th Michigan’s flank collapses;', "Rice: the enemy forced back a part of the 16th Michigan; the regiment was broken and thrown into confusion; supported by the 140th New York the line became firm again", DOC, SUP, ['m16'])
    r.el('action', 'Vincent mortally wounded', 'Colonel Vincent, commanding the brigade, while rallying this part of his command, fell, mortally wounded (Barnes)', DOC, SUP, ['vmw'])
    r.el('action', '(dies July 7),', 'Vincent died near Gettysburg July 7, 1863, from the effects of a wound received on the 2d (General Orders No. 5 of the brigade, Jul 12, in Rice\'s report)', DOC, SUP, ['d7'])
    r.el('action', 'Rice takes command;', 'Colonel Vincent, commanding brigade, was wounded, and the command fell upon Col. J. C. Rice (44th New York report)', DOC, SUP, ['rice'])
    r.el('action', '140th NY counterattacks, O’Rorke killed.', "The 140th New York immediately supported the broken 16th Michigan (Rice); O'Rorke is named in Ayres's report after Weed's death", DOC, 'partial', ['m16'], note="'counterattacks' and 'O'Rorke killed' are not stated in these words", search=[s2])
    return r


ROWS = [T2_138, T2_140, T2_141, T2_143, T2_144, T2_149, T2_151, T2_154, T2_155, T2_162, T2_166]
