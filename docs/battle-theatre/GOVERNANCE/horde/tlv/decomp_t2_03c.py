"""T2 series, batch 3 part c (T2-088 to T2-098)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_G = "the plan's note that no source tag was given"


def T2_088():
    r = R('T2-088', tags='SS-TROSTLE')
    s_t = r.look('the Trostle farm in the Official Records', r"trostle")
    s_w = r.look('Sickles wounded west of the barn about 18:00', r"sickles.{0,200}(wounded|struck|shot).{0,200}(barn|house|west|6 p|evening)")
    r.gap('time', 'Jul 2 ~11:00 to 14:00', 'Sickles has his headquarters at the farm from about 11:00 to 14:00', tier=INF, note="the plan itself says hours not stated; Madill's passage gives the headquarters without an hour")
    r.gap('place', 'Trostle farm', 'The place is the Trostle farm', search=[s_t], tier=INF, note="Madill: a wooden house on a road near which Sickles established headquarters; the name Trostle is in no held text")
    r.el('unit', 'Sickles and III Corps staff', "Madill reports that General Sickles established headquarters near a wooden house on a road", base=1, support=PART)
    r.el('action', 'Trostle farm is Sickles’ headquarters on July 2', "Sickles established headquarters near a wooden house on a road (Madill)", base=1, support=PART, note="the farm's name is the plan's identification")
    r.gap('action', '(frame house, brick barn, corn crib, wagon shed, springhouse, brick smokehouse).', 'The farm has a frame house, brick barn, corn crib, wagon shed, springhouse and brick smokehouse', search=[s_t], tier=INF, note='a description of the farm from a modern source; one wooden house is in Madill')
    r.gap('plan note', 'Hours not stated; Sickles is wounded west of the barn about 18:00.', 'Sickles is wounded west of the barn about 18:00', search=[s_w], tier=INF, note="the plan says hours not stated; the wound's place and hour are in no held passage read")
    return r


def T2_091():
    r = R('T2-091', tags='ECW3ME; HESS; AR')
    r.cite_re('bd_det', 1, r"About 7\.30 a\. m\. I received orders to send forward a detachment of 100 sharpshooters to discover, if possible, what the enemy was doing", expect='R149')
    r.cite_re('bd_2', 1, r"I withdrew under cover of the woods, bringing off most of our wounded, and reported about 2 o.clock to Major-General .{1,8}ey the result of our operations and discoveries", expect='R149')
    r.cite_re('be_11', 1, r"about 11 a\. m\. I received an order from him to send out another detachment of 100 sharpshooters farther to the left of our lines, and to take the Third Maine Volunteers as support", expect='R149')
    r.cite_re('al_10', 2, r"in taking the new position, the Tenth Alabama regiment, Wilcox.s brigade, had a sharp skirmish with a body of the enemy who had occupied a wooded hill on the extreme right")
    s_r = r.look("Berdan's ammunition and rounds in the fight at Pitzer's Woods", r"berdan.{0,500}(rounds of|95 rounds|ninety-five)|(95|ninety-five) rounds", read=None)
    s_a = r.look('10th and 11th Alabama against the sharpshooters on Jul 2 morning', r"(tenth|10th|eleventh|11th) alabama.{0,300}(sharpshooter|skirmish|berdan|maine)",
                 read="3 hits, all read, in the report of Anderson's division: the Tenth Alabama (Wilcox's brigade) had a sharp skirmish with a body of the enemy who had occupied a wooded hill on the extreme right (cited here); the Tenth Alabama ordered to occupy the woods and the Eleventh Alabama formed; the brigade at 9 a. m. in line on the extreme right of the army with the Tenth Alabama in the woods at right angles. They place the two regiments in the woods on the right and a skirmish in the morning; they do not name Berdan, the Third Maine or Pitzer's Woods")
    r.el('time', 'Jul 2 ~12:00 and after', "Berdan: about 11 a. m. an order to send another detachment of 100 sharpshooters with the Third Maine; he withdrew and reported about 2 o'clock to Birney", DOC, PART, ['be_11', 'bd_2'], note='the clock of the start is the conflict carried in row T2-087; the report to Birney about 2 o\'clock is documented')
    r.el('place', 'Pitzer’s Woods', "Berdan: moved down the Emmitsburg road beyond our extreme left and deployed in a line east and west, moved forward parallel with the road; Pitzer's Woods is not named", DOC, PART, ['bd_2'])
    r.el('unit', '10th and 11th Alabama (Wilcox; 8th Alabama also named by Hessler); 1st USSS; 3rd Maine', "Berdan commanding the sharpshooters with the Third Maine as support; Lakeman for the Third Maine; the Tenth Alabama (Wilcox's brigade) had a sharp skirmish with a body of the enemy on a wooded hill on the extreme right (the division report)", DOC, PART, ['bd_2', 'la_48', 'al_10'], search=[s_a], note='the Tenth Alabama skirmish is stated without naming the opponent; the 11th and 8th Alabama in this fight are not')
    r.gap('action', 'Firefight of 20-25 minutes.', 'The firefight lasted 20 to 25 minutes', tier=INF, note='Berdan gives no duration; the plan has it from modern histories')
    r.el('action', 'Berdan’s men fall back into the 3rd Maine and Berdan withdraws, citing ammunition (about 95 rounds a man in about 15 minutes) and mission complete.', "Berdan: having accomplished the object of the reconnaissance, I withdrew under cover of the woods, bringing off most of our wounded", DOC, PART, ['bd_2'], search=[s_r], note="the withdrawal with the mission accomplished is stated; the ammunition and the 95 rounds are not")
    r.el('action', 'Casualties: about 20 sharpshooters and 48 Maine men (30+ captured).', 'Lakeman: I sustained a loss of 48 in killed, wounded, and missing (Third Maine); Birney gives about 60 combined', DOC, CONF, ['la_48'], scenario=[], note="48 for the Third Maine is documented; about 20 sharpshooters and 30+ captured are not; Birney's combined figure is lower than 48 plus 20")
    r.gap('plan note', 'The 95-round figure is attributed to the Berdan companies and 3rd Maine together. Confederates credit numbers. Clock: see the 11:00 start row.', 'The 95-round figure is attributed to the Berdan companies and the 3rd Maine together; the Confederates credit numbers', search=[s_r], tier=INF, note='Berdan reports 14,400 rounds in three days for about 450 rifles; no held text gives 95 rounds a man')
    return r


def T2_092():
    r = R('T2-092', tags='EPP; SS2; HESS; BUF; HN-CAV; W-BUF')
    r.cite_re('buf_rel', 1, r"became engaged with the enemy.s sharpshoot.{0,30}ers on our left, and held its own until relieved by General Sickles. corps.{0,20}it moved to Taneytown, and bivouacked for the ni.{1,3}t", expect='R337')
    r.cite_re('it_j2', 1, r"July 2\.. The Second, Fifth, and Sixth Corps.{0,500}Gamble.s and Devin.s brigades, of Buford.s cavalry division, marched from Gettysburg to Taneytown, and Merritt.s reserve brigade from Mechanicstown to Emmitsburg", expect='R007')
    r.cite('bu_1250', 3, ["has not authorized the entire withdrawal of Buford's force", 'gave the permission to Buf ord to go to Westminster', 'must be kept on as long as our troops are in position'], 'OR27-3-D1020', 'Headquarters Army of the Potomac (Butterfield) to the commanding officer Cavalry Corps, July 2, 1863, 12.50 p. m.', '490')
    r.cite('bu_1255', 3, ["The general expected, when Buford's force was sent to Westminster, that a force should be sent to replace it, picketing and patrolling the Emmitsburg road"], 'OR27-3-D1021', 'Headquarters Army of the Potomac (Butterfield) to the commanding officer Cavalry Corps, July 2, 1863, 12.55 p. m.', '490')
    r.cite('pl_145', 3, ['detail a regiment from your command to picket on the left of our line, lately occupied by General Buford, who has been withdrawn'], 'OR27-3-D1021', 'Headquarters Cavalry Corps (Pleasonton) to Brig. Gen. Gregg, July 2, 1863, 1.45 (printed after the note of 12.55 p. m.)', '490')
    r.cite_re('mea_wm', 1, r"division of cavalry, after its arduous service at Gettysburg on the 1st, was on the 2d sent to Westminster to refit and guard our trains", expect='R006')
    r.cite_re('buf_3', 1, r"The next day, July 3, it moved to Westminster, to guard the trains of the army at that point", expect='R337')
    s_p = r.look("Buford withdrawn on Pleasonton's order, leaving the left unscreened", r"pleasonton.{0,300}buford.{0,300}(withdraw|relieve|move|march)|buford.{0,300}(withdr|relieved).{0,300}pleasonton",
                 read="4 hits, all read: the Itinerary of Jun 8 (the Cavalry Corps and its divisions); the heading of Buford's reports; Pleasonton to Gregg, Jul 2, 1.45: detail a regiment to picket on the left of our line, lately occupied by General Buford, who has been withdrawn (cited here); Kilpatrick, Jul 8: Buford about to withdraw to the mountain (another day). The Westminster dispatches of Jul 2 (Butterfield, 12.50 and 12.55 p. m.) are cited here; none of the hits is an order of Pleasonton withdrawing Buford")
    r.el('time', 'Jul 2 ~noon', "Army headquarters, Jul 2, 12.50 p. m.: the major-general commanding did not authorize the entire withdrawal of Buford's force from the direction of Emmitsburg, and did not so understand when he gave the permission to Buford to go to Westminster; Buford: held its own until relieved by Sickles' corps (no hour)", DOC, PART, ['bu_1250', 'buf_rel'], note='the permission had been given before 12.50 p. m.; the hour of the withdrawal itself is not stated')
    r.el('place', 'Union left', "Buford: the division held its own on our left until relieved by Sickles' corps", DOC, SUP, ['buf_rel'])
    r.el('unit', 'Buford’s cavalry', "Buford reports the First Cavalry Division; Gamble's and Devin's brigades marched from Gettysburg to Taneytown (Itinerary)", DOC, SUP, ['buf_rel', 'it_j2'])
    r.el('action', 'Withdrawn on Pleasonton’s order, leaving the left unscreened.', "Army headquarters (12.50 and 12.55 p. m.): Buford was given permission to go to Westminster, the patrols and pickets on the Emmitsburg road must be kept on, and a force should be sent to replace Buford's; Pleasonton (1.45 p. m.): the left of our line lately occupied by General Buford, who has been withdrawn", DOC, PART, ['bu_1250', 'bu_1255', 'pl_145'], search=[s_p], note="the permission is the commanding general's, relayed by Butterfield, not an order of Pleasonton; the left was to be replaced, which Pleasonton's 1.45 note passes to Gregg")
    r.el('action', 'Buford was relieved by Sickles’ corps after a sharpshooter fight.', "Buford: engaged with the enemy's sharpshooters on our left and held its own until relieved by General Sickles' corps", base=1)
    r.el('plan note', 'Hessler says Buford had gone by 12:50 when Meade told Pleasonton to keep patrols out.', "Butterfield, Jul 2, 12.50 p. m., to the commanding officer of the Cavalry Corps: the patrols and pickets upon the Emmitsburg road must be kept on as long as our troops are in position; at 12.55: the general expected a force to be sent to replace Buford's", DOC, SUP, ['bu_1250', 'bu_1255'], note="the dispatch behind Hessler's statement is in the Official Records; the words 'had gone by 12:50' are Hessler's inference from it")
    r.el('plan note', 'Destination conflicts: Taneytown (Buford report), Westminster July 2 (HistoryNet), Emmitsburg (Wikipedia Buford); July 3 Westminster to guard trains.', "Buford: moved to Taneytown and bivouacked for the night, to Westminster on Jul 3; Itinerary: Gamble's and Devin's brigades to Taneytown on Jul 2, Merritt's to Emmitsburg; Meade's report and Butterfield (12.50, 12.55 p. m.): Buford's division was sent to Westminster on the 2d", DOC, CONF, ['buf_rel', 'buf_3', 'it_j2', 'mea_wm', 'bu_1255'], scenario=['A', 'B', 'C'], note="Taneytown on Jul 2 (Buford, Itinerary) against Westminster on Jul 2 (Meade, Butterfield); Emmitsburg is Merritt's brigade, not Buford's: three values carried, none chosen")
    return r


def T2_093():
    r = R('T2-093', tags='HESS')
    r.el('time', 'Jul 2 ~noon', "Humphreys: shortly after midday I was ordered to form my division in line of battle; about 4 p. m. I moved my division forward", DOC, CONF, ['hu_mid', 'hu_4pm'], scenario=['A', 'B'], note='noon is the formation of the line; the advance is about 4 p. m.: the plan\'s moves forward about noon is carried as scenario A')
    r.el('place', 'Emmitsburg Road', 'Humphreys: at an early hour of the morning the division was massed facing the Emmitsburg road near the crest of the ridge; about 4 p. m. he moved forward', DOC, PART, ['hu_mid', 'hu_4pm'], note="the road is not named in the two quoted sentences")
    r.el('unit', 'Humphreys’s division (Carr’s and Brewster’s brigades)', 'Humphreys reports for his division; Carr and Brewster are not in the quoted sentences', DOC, PART, ['hu_mid'])
    r.el('action', 'Moves forward about noon ‘by direction of Sickles’,', 'Humphreys: about 4 p. m. I moved my division forward (the move is by the corps commander\'s orders in the report); about noon he was ordered to form in line of battle', DOC, CONF, ['hu_mid', 'hu_4pm'], scenario=['A', 'B'])
    r.gap('action', '400-500 yards in front of its night position', 'The division moves 400 to 500 yards in front of its night position', tier=INF, note='no held text gives the distance; the night position was about 1 mile from Gettysburg east of the Emmitsburg road (Humphreys)')
    r.el('plan note', '(Humphreys’s own later 16:00 estimate is judged too late).', "Humphreys: about 4 p. m. I moved my division forward", DOC, CONF, ['hu_4pm'], scenario=['A', 'B'], note="the report's own hour is 4 p. m.; the plan's judgement that it is too late is a reading, not a source")
    return r


def T2_094():
    r = R('T2-094', tags='SS2; PHIF; W-D2; HESS')
    r.cite_re('mea_mis', 1, r"although he had committed an error of judgment, it was done through a misapprehension of orders, and not from any intention to act contrary to my wishes", expect='R')
    r.cite_re('bd_2', 1, r"I withdrew under cover of the woods, bringing off most of our wounded, and reported about 2 o.clock to Major-General .{1,8}ey the result of our operations and discoveries", expect='R149')
    r.el('time', 'Jul 2 ~noon or 14:00', 'Hunt: about 2 p. m. General Sickles formed his corps in line; Humphreys: about 4 p. m. he moved forward', DOC, CONF, ['hu_2pm'], scenario=['A', 'B', 'C', 'D'], note='noon, about 14:00, about 15:00 and about 16:00 are carried; noon has no Official Records counterpart')
    r.el('place', 'Emmitsburg Road line, Peach Orchard', 'Sickles formed his corps in line (Hunt); the line on the Emmitsburg road and the Peach Orchard are in the other rows', DOC, PART, ['hu_2pm'])
    r.el('unit', 'Sickles’ III Corps (Birney, Humphreys)', 'Hunt: General Sickles formed his corps in line', DOC, SUP, ['hu_2pm'])
    r.el('action', 'Advance to the Emmitsburg Road line, about 1,500 yards', 'Hunt: about 2 p. m. General Sickles formed his corps in line; the distance of 1,500 yards is in no held text', DOC, PART, ['hu_2pm'], note='the advance is documented; the distance is the plan\'s')
    r.el('action', 'and without informing Meade.', 'Meade: Sickles committed an error of judgment through a misapprehension of orders, not from any intention to act contrary to his wishes', DOC, PART, ['mea_mis'], note="Meade's later letter says misapprehension of orders; 'without informing Meade' is not worded in it")
    r.el('plan note', 'Noon (SS2, Humphreys) vs 14:00 (Phifer) vs ‘after noon’ (W-D2). Inferred animation order: Humphreys first, Birney’s right after Berdan’s report about 14:00.', "Berdan reported about 2 o'clock to Birney the result of the reconnaissance; Hunt: about 2 p. m. Sickles formed his corps in line; Humphreys: about 4 p. m.", DOC, CONF, ['bd_2', 'hu_2pm'], scenario=['A', 'B', 'C', 'D'])
    return r


def T2_095():
    r = R('T2-095', tags='SS2; W-STU; ABT-CAV; STUART; W-ECF; W-D2')
    r.cite_re('st_jit', 2, r"My advance reached Gettysburg July 2, just in time to thwart a move of the enemy.s cavalry upon our rear by way of Hunt", expect='R565')
    s_h = r.look("Hampton's arrival at Gettysburg on Jul 2 and Anderson's division on Seminary Ridge", r"hampton.{0,300}(arrived|reached|came up).{0,200}(2d|july 2|evening|night)|anderson.{0,300}(seminary|pitzer).{0,200}(arrived|took position|formed)",
                 read="2 hits, both read, in Stuart's report: orders to Hampton and Robertson to move their brigades to the front (the June fight at Brandy Station); on learning that the army was at Gettysburg (Jul 1) he dispatched to Hampton to move 10 miles that night on the road to Gettysburg. Neither gives an hour of arrival on Jul 2 or places Anderson's division on Seminary Ridge")
    r.el('time', 'Jul 2 ~noon', "Stuart: my advance reached Gettysburg July 2; Lee: General Stuart arrived with the cavalry", DOC, PART, ['s_jul2', 'l_stuart'], note="the day is stated; the clock is not: noon-1 p. m., mid-afternoon, afternoon ('just in time') are secondary values, carried in B.2.5")
    r.el('place', 'Seminary Ridge and Hunterstown Road', "Stuart's advance reached Gettysburg; the Hunterstown road and Seminary Ridge are not named in the quoted passages", DOC, PART, ['s_jul2'])
    r.el('unit', 'Stuart’s cavalry; Hampton; Anderson’s division', "Stuart's advance and General Stuart with the cavalry arrived; Hampton and Anderson's division are not in the quoted passages", DOC, PART, ['s_jul2', 'l_stuart'], search=[s_h])
    r.el('action', 'Stuart reaches Lee', 'Lee: General Stuart arrived with the cavalry', base=2)
    r.el('action', '(Wikipedia Stuart: noon-1 p.m., Hampton about an hour later; ABT: mid-afternoon; Stuart’s report: afternoon, ‘just in time’).', "Stuart: my advance reached Gettysburg July 2, just in time to thwart a move of the enemy's cavalry upon our rear by way of Hunterstown, after a fierce engagement in which Hampton's brigade took part; the hours of the secondary sources (noon to 1 p. m., about an hour later for Hampton, mid-afternoon) are in no held text", DOC, PART, ['st_jit'], note="'just in time' is in Stuart's report; no hour of the day is")
    r.gap('action', 'Anderson’s division reaches Seminary Ridge north of Pitzer’s Woods.', "Anderson's division reaches Seminary Ridge north of Pitzer's Woods", search=[s_h], tier=INF)
    r.gap('plan note', 'Stuart’s brigades arrive that evening (Wikipedia East Cavalry Field). Time conflict carried in B.2.5; selectable default is early afternoon arrival of Stuart himself, brigades into evening.', "Stuart's brigades arrive that evening", tier=INF, note='a modern page; the conflict is carried in the plan, not as scenarios in the record')
    return r


def T2_096():
    r = R('T2-096', tags='SS2D')
    r.el('time', 'Jul 2 noon', 'Gregg: the First and Third Brigades arrived on the battle-field at Gettysburg, July 2, about noon', base=1)
    r.el('place', 'Hanover / Low Dutch Road junction', "Gregg's division was on the battle-field at Gettysburg; the junction of the Hanover and Low Dutch roads is not named", DOC, PART, ['g_noon'])
    r.el('unit', 'D. M. Gregg’s 2nd Cavalry Division (McIntosh on the right, J. I. Gregg on the left)', 'Gregg reports the division (First and Third Brigades); McIntosh and J. I. Gregg are the brigade commanders of the plan', DOC, PART, ['g_noon'])
    r.el('action', 'In position.', 'The First and Third Brigades arrived on the battle-field about noon (J. I. Gregg\'s brigade took position on the Hanover pike about 11 a. m. in a separate report)', DOC, CONF, ['g_noon'], note='about noon (the division) against about 11 a. m. (the brigade): an hour apart; McIntosh on the right and J. I. Gregg on the left are not worded so')
    r.el('action', 'Col. Huey’s 2nd Brigade is at Westminster, not engaged.', 'The Second Brigade having been sent to Westminster', base=1)
    r.el('plan note', 'Rendering rule: Huey’s brigade stays off the field.', "The Second Brigade was sent to Westminster (Gregg)", DOC, PART, ['g_noon'], note="a rendering instruction of the plan resting on the report's statement")
    return r


def T2_098():
    r = R('T2-098')
    r.notclaimed('none (open gap)', NC_G)
    r.notclaimed('Source that would settle it: Berdan, Ward and Birney OR reports; 4th Maine regimental history.', "the plan's list of where to look; not a claim of this row")
    r.cite_re('bd_fl', 1, r"I posted the Second Regiment, Major Stoughton commanding, on our left, to act as flankers, and the First Regiment on our front", expect='R149')
    r.cite_re('bd_2r', 1, r"The Second Regiment was deployed .{1,6} front of the Second Brigade by order of General Ward", expect='R149')
    s_m = r.look("the 4th Maine at Pitzer's Woods on Jul 2 morning", r"(fourth|4th) maine.{0,300}(pitzer|skirmish|reconnaiss|woods)",
                 read="3 hits, all read: a regiment relieving the skirmish line on Jul 4 with its right connecting with the Fourth Maine; a brigade advancing with the Fourth Maine on Jul 4; a battery officer asking the commander of the Fourth Maine to place his regiment in the woods on his left (the afternoon fight). None places the 4th Maine in Pitzer's Woods on the morning of Jul 2")
    r.el('time', 'Jul 2 ~11:00 to 12:30', "Berdan: on the morning of Jul 2 he posted the Second Regiment on our left to act as flankers; about 11 a. m. a detachment of the First with the Third Maine went out", DOC, PART, ['bd_fl'], note='the 11:00 to 12:30 window is the plan\'s for the reconnaissance')
    r.el('place', 'Pitzer’s Woods', "The Second Regiment was posted on our left as flankers and later deployed in front of the Second Brigade by order of General Ward", DOC, PART, ['bd_fl', 'bd_2r'])
    r.el('unit', '2nd US Sharpshooters and 4th Maine (Ward’s brigade)', "Berdan: the Second Regiment, Major Stoughton commanding, posted on our left; the Second Regiment was deployed in front of the Second Brigade by order of General Ward", DOC, PART, ['bd_fl', 'bd_2r'], search=[s_m], note='the 4th Maine is not covered')
    r.el('action', 'Role at Pitzer’s Woods: not covered in the Berdan sources found.', "Berdan: the Second Regiment acted as flankers on the left; later deployed in front of the Second Brigade, held the enemy's skirmishers in check and fell back as the enemy advanced in heavy force", DOC, PART, ['bd_fl', 'bd_2r'], search=[s_m], note="the role of the 2nd USSS is in Berdan's report; the part of the 4th Maine is not")
    r.gap('plan note', 'The 2nd USSS is later at the Slyder farm (16:30).', 'The 2nd USSS is later at the Slyder farm at 16:30', tier=INF, note='the farm and the hour are the plan\'s; the Slyder guide is an NPS lead')
    return r


ROWS = [T2_088, T2_091, T2_092, T2_093, T2_094, T2_095, T2_096, T2_098]
