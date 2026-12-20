"""T3 series, second lane, table 09c (T3-191 to T3-197): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED
from decomp_t3_09a import imb, DOC, INF, X, SUP, PART, CONF, PROC
from decomp_t3_09b import itin


def T3_191():
    r = R('T3-191', tags='W-RET; W-BOON')
    r.cite_re('buf8', 1, r"July 8, the enemy attacked at 6 a\. m\., and the fighting lasted until about 5 p\. m\. He was driven back about 4 miles", expect='R337')
    r.cite_re('dev2', 1, r"about 2 p\. m\., the enemy being re-enforced, a determined and vigorous attack was made on my position")
    r.cite_re('devdark', 1, r"closing up in support until ordered at dark to retire")
    r.cite_re('stu8', 2, r"an animated fight ensued, principally on foot, the ground being entirely too soft from recent rains to operate successfully with cavalry", expect='R565')
    r.cite_re('stu5', 2, r"the other brigades \(Fitz\. Lee.s, Hampton.s, now commanded by Baker, and W\. H\. F\. Lee.s, commanded by Chambliss\)", expect='R565')
    r.cite_re('stuj', 2, r"the advance under General Jones encountering the enemy on the Boonsborough road, at Beaver Creek Bridge", expect='R565')
    r.cite_re('stuk', 2, r"Jenkins. brigade, under Ferguson, moved up on the Williamsport road", expect='R565')
    r.cite_re('sturet', 2, r"I was informed that the enemy was heavily re.{0,3}enforced, and that our ammunition, by this protracted engagement, was nearly exhausted", expect='R565')
    r.cite_re('stufunk', 2, r"The command moved leisurely to the vicinity of Funkstown, and bivouacked for the night", expect='R565')
    r.cite_re('ham', 1, r"By sundown the enemy was in full retreat, and I was ordered to return to the camp I had left in the morning", expect='R363')
    r.cite_re('how5', 1, r"at 1 p\. m\. an order was received to march at once to Boonsborough gap\. The third division had executed the march at 5 p\. m\., when General Buford, who was engaging the enemy, sent me word that he was hard pressed")
    itin(r, 'it8', r"Schurz.s \(Third\) division being advanced to Boonsborough")
    s_c = r.look('about 100 casualties of the fight of Boonsborough on Jul 8', r"boonsborough.{0,400}(loss|casualt|killed).{0,100}(100|hundred)|(loss|casualt).{0,200}(100|hundred).{0,200}boonsborough", read="read the 1 hit: Hammond (5th New York Cavalry): the loss of '5 officers and about 100 enlisted men wounded and missing' is for the fight at Hagerstown of Jul 6; for Boonsborough of Jul 8 he reports no loss in men; no report read gives about 100 casualties of the fight of Jul 8")
    r.el('time', 'Jul 8', 'Buford: on July 8 the enemy attacked at 6 a. m.; Stuart: on the 8th the cavalry was thrown forward toward Boonsborough; Devin: the next morning, July 8, the enemy advanced in force', DOC, SUP, ['d_buf8', 'd_stu8'])
    r.el('place', 'Boonsboro', 'Stuart: an animated fight from Beaver Creek Bridge to the verge of Boonsborough; Buford: the enemy driven back about 4 miles', DOC, SUP, ['d_stu8', 'd_buf8'])
    r.el('unit', 'Stuart (five brigades) vs | Kilpatrick and Buford', "Stuart names Jones's brigade, Fitz. Lee's, Hampton's (Baker), W. H. F. Lee's (Chambliss) and Jenkins's (Ferguson): five; Buford's division and Kilpatrick's engaged", DOC, SUP, ['d_stuj', 'd_stu5', 'd_stuk', 'd_buf8'])
    r.el('action', 'Dismounted fighting by | 11:00', "Stuart: the fight was principally on foot; Buford: the enemy attacked at 6 a. m. and the fighting lasted until about 5 p. m.; Devin: his brigade was dismounted after about 2 p. m.; no report read gives 11:00", DOC, CONF, ['d_stu8', 'd_buf8', 'd_dev2', 'd_ham'], scenario=['A', 'B', 'C'], note='the hours of the fight differ in the Union reports (6 a. m. to about 5 p. m.; about 2 p. m. to dark; Hammond: by sundown the enemy was in full retreat); no default chosen')
    r.el('action', '(mud makes | mounted action nearly | impossible);', 'Stuart: the ground being entirely too soft from recent rains to operate successfully with cavalry', DOC, SUP, ['d_stu8'])
    r.el('action', 'Union infantry | arrive about 19:00;', "Howard: an order at 1 p. m. to march to Boonsborough gap; the Third Division (Schurz) had made the march at 5 p. m. when Buford, hard pressed, asked for infantry, and it was sent forward through Boonsborough; the Itinerary: Schurz's division advanced to Boonsborough on Jul 8", DOC, CONF, ['d_how5', 'd_it8'], scenario=['A', 'B', 'C'], note="about 17:00 in Howard's report against about 19:00 in the row; no default chosen; the value is not in the record's scenario list")
    r.el('action', 'Stuart withdraws to Funkstown | about 19:00 (~100 | casualties).', "Stuart: informed that the enemy was heavily re-enforced and his ammunition nearly exhausted, he began to retire toward Funkstown and the command bivouacked in the vicinity of Funkstown; no hour is given; no figure of casualties for the day is in the passages read", DOC, PART, ['d_sturet', 'd_stufunk'], search=[s_c], note='hour and the figure of 100 are not in the reports read')
    return r


def T3_192():
    r = R('T3-192', tags='W-RET; NPS-ESSAY; W-CL')
    r.cite_re('hum', 1, r"Brigadier-General Humphreys having accepted the position of chief of staff to the major-general commanding the army")
    r.cite_re('chron', 1, r"Maj\. Gen\. Andrew A\. Humphreys, U\. S\. Army, announced as Chief of Staff, Army of the Potomac")
    r.cite_re('amb', 1, r"six ambulances and four wagons were ordered to be left from each corps, to convey the wounded from their hospitals to the railroad depot", expect='R016')
    r.cite_re('rail', 1, r"I was informed by General Ingalls that the railroad to Gettysburg would be in.{0,3}operation on the \S+, and upon this based my action", expect='R016')
    r.cite_re('janes9', 3, r"I have sent away from this place 3,500 slightly wounded\. The railroad authorities say that 4,000 have gone from Littlestown and Westminster\. The number of wounded here probably exceeded 20,000")
    r.cite_re('janes14', 3, r"Have selected a fine site for the camp\. Am anxiously awaiting the tents")
    s_2k = r.look('about 2,000 wounded waiting at the railroad tracks at Gettysburg on Jul 8', r"(2,000|two thousand).{0,200}(wounded).{0,300}(track|depot|railroad)|(wounded).{0,300}(track|depot).{0,200}(2,000|two thousand)", read="read the 1 hit: Haupt on the capacity of the road: cars carrying from 2,000 to 4,000 wounded a day; it is not a count of wounded waiting at the tracks on Jul 8")
    r.el('time', 'Jul 8', "The chronology of the Official Records: July 8, 1863, Major General Humphreys announced as Chief of Staff, Army of the Potomac; Carr: at 4 a. m. on July 9 the division passed to him, General Humphreys having accepted the position of chief of staff", DOC, SUP, ['d_chron', 'd_hum'])
    r.el('place', 'Army of the Potomac; | Gettysburg rail depot', 'The army; Letterman: the wounded were to be conveyed from the corps hospitals to the railroad depot at Gettysburg', DOC, SUP, ['d_chron', 'd_amb'])
    r.el('unit', 'Humphreys (replaces | Butterfield); wounded', 'The chronology: Humphreys announced as Chief of Staff; Butterfield signs as chief of staff to Jul 4 (Butterfield is not named as replaced by any passage read)', DOC, PART, ['d_chron'], note="'replaces Butterfield' is implied by the office, not stated in the passage read")
    r.el('action', 'About 2,000 wounded wait at | the rail tracks;', "Janes on Jul 9: 3,500 slightly wounded sent away from Gettysburg, 4,000 more from Littlestown and Westminster, more than 20,000 wounded there; Letterman: the railroad to Gettysburg was not in good running order for some time after the 6th; no passage read gives 2,000 waiting at the tracks", DOC, PART, ['d_janes9', 'd_rail'], search=[s_2k], note='the figure of 2,000 at the tracks is not stated')
    r.el('action', 'Camp Letterman is built after Jul | 8.', "Janes on Jul 9: he would begin the permanent hospital soon if he could get the tents; on Jul 14: he had selected a fine site for the camp and was awaiting the tents", DOC, SUP, ['d_janes9', 'd_janes14'], note='the camp was not yet built on Jul 14 by this report')
    return r


def T3_193():
    r = R('T3-193', tags='W-RET')
    itin(r, 'it9', r"the Second Corps from Frederick to Roh.{0,4}rersville; the Third Corps from near Frederick to Fox.s Gap")
    itin(r, 'it9b', r"the Fifth Corps from Middletown, via Fox.s Gap, to near Boonsborough ; the Sixth Corps from Middletown to Boonsborough")
    s_5 = r.look('a line of five miles of the army on Jul 9 from Rohrersville to Boonsborough', r"(five|5)\s+miles.{0,200}(line|front).{0,200}(rohrersville|boonsborough)|(rohrersville|boonsborough).{0,300}(five|5)\s+miles.{0,60}(line|front)", read="read the 1 hit: a regiment marching about 5 miles on Jul 10 and forming line of battle near Boonsborough; not a line of five miles")
    r.el('time', 'Jul 9', 'The Itinerary: on July 9 headquarters moved from Middletown to Turner\'s Gap; the corps marched', DOC, SUP, ['d_it9'])
    r.el('place', 'Rohrersville to Boonsboro', 'The Itinerary: the Second Corps from Frederick to Rohrersville; the Third to Fox\'s Gap; the Fifth near Boonsborough; the Sixth to Boonsborough', DOC, SUP, ['d_it9', 'd_it9b'])
    r.el('unit', 'Most of the Army of the | Potomac', 'The Itinerary: the Second, Third, Fifth, Sixth and Twelfth Corps and the Artillery Reserve moved on Jul 9; the First and Eleventh Corps reached Turner\'s Gap on Jul 8 and Beaver Creek on Jul 10', DOC, SUP, ['d_it9', 'd_it9b'])
    r.el('action', 'Five-mile line.', "The Itinerary names the places (Rohrersville, Fox's Gap, Boonsborough); no length of a line is stated", DOC, PART, ['d_it9'], search=[s_5], note="the distance Rohrersville to Boonsborough is not given in a report read; 'five miles' is not stated")
    return r


def T3_194():
    r = R('T3-194', tags='LETT')
    r.cite_re('l47', 1, r"Late in the night of July 9, 47 reported", expect='R016')
    r.cite_re('l50', 1, r"While at the latter place, I asked the Surgeon-General to have 50 medical officers ready to meet me at such a point as I should thereafter indicate", expect='R016')
    r.cite_re('l7', 1, r"On July 7, I desired them to be sent to Frederick", expect='R016')
    r.el('time', 'Jul 9 night NIGHT', 'Letterman: late in the night of July 9, 47 reported', DOC, SUP, ['d_l47'])
    r.el('place', 'Gettysburg', "Letterman: on July 7 he desired the 50 medical officers to be sent to Frederick; the passage does not say where the 47 reported (the Itinerary has headquarters at Turner's Gap on Jul 9)", DOC, CONF, ['d_l7', 'd_l47'], note='the row places the event at Gettysburg; Letterman names Frederick as the point he asked for; no passage says they reported at Gettysburg')
    r.el('unit', 'Letterman; 47 additional | medical officers', 'Letterman: 47 medical officers reported', DOC, SUP, ['d_l47'])
    r.el('action', 'Letterman requests 50 | more medical officers; 47 | report on the night of Jul | 9.', 'Letterman: he asked the Surgeon-General at Gettysburg to have 50 medical officers ready, desired them sent to Frederick on July 7, and late in the night of July 9, 47 reported', DOC, SUP, ['d_l50', 'd_l7', 'd_l47'])
    return r


def T3_195():
    r = R('T3-195', tags='W-RET; W-GC')
    r.cite_re('buf10', 1, r"July 10, attacked the enemy at 8 a\. m\. and drove him through Funkstown to his intrench.{0,4}ments beyond Antietam", expect='R337')
    r.cite_re('buf3', 1, r"At 3 p\. m\. I could no longer reply with carbines, for want of cartridges, and consequently ordered the division to fall back", expect='R337')
    r.cite_re('dev10', 1, r"Early the next morning, July 10, the brigade movea forward on the left of the division, and soon became engaged")
    r.cite_re('dev2', 1, r"remained in position, holding the approaches across the two bridges on the left until about 2 p\. m\., when, the Sixth Corps having arrived, the brigade was ordered to retire behind Beaver Creek")
    r.cite_re('sed11', 1, r"on July 11, the enemy was posted near Funkstown.{0,200}Vermont brigade \(Grant.s, of the second division\) were deployed as skirmishers", expect='R223')
    r.cite_re('bat10', 1, r"July 10\. . started about 5 a\. m\. in advance of the Vermont brigade, supporting the cavalry and horse artillery of General Buford")
    r.cite_re('kil', 1, r"We lost in this affair: Officers, 1 killed and 9 wounded; enlisted men, 5 killed, 15 wounded, and 21 missing", expect='R359')
    s_5 = r.look('nearly 500 Union casualties at Funkstown on Jul 10', r"funkstown.{0,300}(four|five)\s+hundred|(four|five)\s+hundred.{0,200}funkstown|funkstown.{0,200}(4[0-9]{2}|500)\s+(killed|wounded|casualties|men)", read="no hit in the held library")
    r.el('time', 'Jul 10 ~08:00', 'Buford: July 10, attacked the enemy at 8 a. m. and drove him through Funkstown; Devin: early the next morning, July 10, his brigade moved forward and soon became engaged', DOC, SUP, ['d_buf10', 'd_dev10'])
    r.el('place', 'Funkstown', "Buford: drove the enemy through Funkstown to his intrenchments beyond the Antietam; Devin: the approaches across the two bridges on the left of Funkstown", DOC, SUP, ['d_buf10', 'd_dev2'])
    r.el('unit', 'Devin (attacks about | 08:00),', "Devin: his brigade moved forward on the morning of July 10 and soon became engaged; Buford: his division attacked at 8 a. m.", DOC, PART, ['d_dev10', 'd_buf10'], note='no report read gives an hour for the start of Devin\'s brigade; 8 a. m. is Buford\'s hour for the division')
    r.el('unit', 'Grant (arrives mid- | afternoon),', "Devin: about 2 p. m. the Sixth Corps having arrived, his brigade was ordered to retire; Buford: at 3 p. m. a brigade of the Sixth Corps began to advance; a Sixth Corps battery: Jul 10 supporting the Vermont brigade; Sedgwick has the Vermont brigade (Grant's) deployed as skirmishers on July 11 and repulsing three attacks in the afternoon", DOC, CONF, ['d_dev2', 'd_buf3', 'd_bat10', 'd_sed11'], scenario=['A', 'B', 'C'], note='the Sixth Corps arrived about 14:00 (Devin), after 15:00 (Buford) and Sedgwick dates the Vermont brigade at Funkstown on Jul 11; the arrival of Grant is not stated at an hour; no default chosen')
    r.el('unit', 'Buford | (withdraws early evening)', "Buford: at 3 p. m. he could no longer reply with carbines for want of cartridges and ordered the division to fall back; Devin: retire about 2 p. m.", DOC, CONF, ['d_buf3', 'd_dev2'], scenario=['A', 'B', 'C'], note='about 15:00 (Buford) and about 14:00 (Devin) against early evening in the row')
    r.el('action', 'Nearly 500 casualties.', "Kilpatrick's division lost 1 officer killed and 9 wounded, 5 enlisted men killed, 15 wounded and 21 missing in the affair at Funkstown (51); no passage read gives a total of nearly 500", DOC, PART, ['d_kil'], search=[s_5], note="Kilpatrick dates his Funkstown affair 'the morning of July 9'; the total of 500 is not found")
    return r


def T3_196():
    r = R('T3-196', tags='W-GNC; CWMED-CL; W- | STATION')
    r.cite_re('prov', 1, r"when this army left the vicinity of Gettysburg, a considerable number of dead remained \S+, and the provost.marshal.general contracted with a Mr\. \[Samuel\] Herbst, of Gettysburg, to bury them", expect='R006')
    r.cite_re('haupt', 3, r"We are about straight again at Gettysbiirg\. I have put the road in charge of our own men")
    r.cite_re('rail', 1, r"I was informed by General Ingalls that the railroad to Gettysburg would be in.{0,3}operation on the \S+, and upon this based my action", expect='R016')
    r.cite_re('janes9', 3, r"I shall be able to begin the perma.{0,4}nent hospital soon, if I can get the hospital tents")
    r.cite_re('janes14', 3, r"Have selected a fine site for the camp\. Am anxiously awaiting the tents")
    r.cite_file('dun', 'tmp/library/conflicts/C-044/duncan_cu31924030749588_djvu.txt', ['It was opened on July 22nd and not closed until November 20, 1863'], 'DUNCAN-1914', 'Louis C. Duncan, The Medical Department of the United States Army in the Civil War (1914), on Camp Letterman', 'p. 23', 'the running head "GREATEST BATTLE—GETTYSBURG. 23" after the passage; the page was not read on the page image', evidence_class='Tier 4 / secondary: history of 1914 by an Army medical officer')
    s_l = r.look_lib('the last Confederate dead buried on Jul 10; Camp Letterman construction Jul 10 to 22; a passage dating rail traffic to 1865', r"(last|remaining).{0,100}(Confederate|rebel).{0,100}(buried|burial).{0,200}(July\s+10|10th)|Camp\s+Letterman.{0,300}(July\s+10|10th)|Gettysburg.{0,100}(station|depot|railroad).{0,200}1865", read="no hit in the held library")
    r.el('time', 'Jul 10', 'Janes of Jul 9 and Jul 14: the permanent hospital still to begin; Haupt of Jul 9: the road at Gettysburg in order; no passage read dates a burial detail or the building of the camp to Jul 10', DOC, PART, ['d_janes9', 'd_haupt', 'd_janes14'], search=[s_l])
    r.el('place', 'Gettysburg', 'Meade, Haupt and Janes: Gettysburg', DOC, SUP, ['d_prov', 'd_haupt'])
    r.el('unit', 'Burial details; Camp | Letterman builders; | railroad', "Meade: the provost-marshal-general contracted with Mr. Samuel Herbst of Gettysburg to bury the dead who remained; Haupt: the railroad at Gettysburg in the charge of his own men with 150 track men; Janes: the camp not yet begun on Jul 9 and 14", DOC, PART, ['d_prov', 'd_haupt', 'd_janes14'])
    r.el('action', 'The last Confederate dead are | buried;', "Meade: a considerable number of dead remained unburied when the army left and the provost-marshal-general contracted with Mr. Herbst to bury them; Meade gives no date for the last", DOC, PART, ['d_prov'], search=[s_l], note='no date; the last burial is not stated')
    r.el('action', 'Camp Letterman | construction begins;', "Janes of Jul 14, 6 p. m.: he had selected a fine site for the camp and was anxiously awaiting the tents; Duncan (1914): the hospital was opened on July 22nd", INF, CONF, ['d_janes14', 'd_dun'], note="the building had not begun by Jul 14 in Janes's own dispatch; the row has Jul 10; one more value than the record's scenarios hold")
    r.el('action', 'rail traffic resumes (one passage says 1865: | inconsistent).', "Letterman: Ingalls said the railroad to Gettysburg would be in operation on the 6th, but it was not in good running order for some time after that date; Haupt of Jul 9: we are about straight again at Gettysburg", DOC, PART, ['d_rail', 'd_haupt'], search=[s_l], note="no passage read dates the resumption to Jul 10; no passage read says 1865")
    r.el('plan note', 'Letterman construction Jul | 10-22 (CWMED-CL).', "The plan: construction Jul 10 to 22; Duncan: the hospital was opened on July 22nd; Janes on Jul 14 was still awaiting the tents", INF, CONF, ['d_dun', 'd_janes14'], note="the museum page the plan names (CWMED-CL) is not held; Duncan's July 22 is the opening, not the construction")
    return r


def T3_197():
    r = R('T3-197', tags='W-RET')
    r.cite_re('lee', 2, r"the army then took a position previously selected, covering t.{1,3} Potomac from Williams\S+ to Falling Waters", expect='R426')
    r.cite_re('mea12', 1, r"their position runs along the high ground from Downs\S+ to near Hagerstown\. This position they are intrenching", expect='R006')
    s_6 = r.look('a Confederate line of six miles at Hagerstown on Jul 11', r"(six|6)[- ]mile.{0,100}(line|front)|(line|front).{0,100}(six|6)\s+miles", read="read the 18 hits: marches of 6 miles of Union regiments and the line of a regiment 'after marching 6 miles'; none is a Confederate line of six miles at Hagerstown")
    r.el('time', 'Jul 11', "Meade of Jul 12, 4.30 p. m.: the enemy abandoned Funkstown and Hagerstown and was strongly posted and intrenching; Lee: the army took a position previously selected, the date of the scan reads 'r.^th' (damaged)", DOC, PART, ['d_mea12', 'd_lee'], note='the date of Lee\'s passage is damaged in the scan; Meade\'s dispatch is of Jul 12')
    r.el('place', 'Hagerstown', 'Meade: the enemy position from Downsville to near Hagerstown; Lee: covering the Potomac from Williamsport to Falling Waters', DOC, SUP, ['d_mea12', 'd_lee'])
    r.el('unit', 'Lee’s army', "Lee: the army took a position covering the Potomac", DOC, SUP, ['d_lee'])
    r.el('action', 'Six-mile line.', "Lee: a position covering the Potomac from Williamsport to Falling Waters; Meade: the line from Downsville to near Hagerstown; no length is given by either", DOC, PART, ['d_lee', 'd_mea12'], search=[s_6], note="'six miles' is not stated; the places are")
    return r


ROWS = [T3_191, T3_192, T3_193, T3_194, T3_195, T3_196, T3_197]
