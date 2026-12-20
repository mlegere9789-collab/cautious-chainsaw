"""T3 series, second lane, table 09d (T3-199 to T3-204, 207, 209): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED
from decomp_t3_09a import imb, DOC, INF, X, SUP, PART, CONF, PROC
from decomp_t3_09b import itin


def lee(r, key, rx):
    return r.cite_re(key, 2, rx, expect='R426')


def T3_199():
    r = R('T3-199', tags='W-RET')
    r.cite_re('m12', 1, r"it is my intention to attack them to-morrow, unless something intervenes to prevent it", expect='R006')
    r.cite_re('m13', 1, r"upon calling my corps commanders together and submitting the question to them, five .{1,4} of six were unqualifiedly opposed to it", expect='R006')
    r.cite_re('hall', 1, r"Call no council of war\. It is proverbial that councils of war never fight", expect='R006')
    r.cite_re('cam', 3, r"believing that the decision of General Meade.s council of war on \S+ night, not to attack the rebels, would allow them to escape")
    s_w = r.look('only Wadsworth and Howard favouring an attack at the council (2 of 7)', r"(wadsworth|howard).{0,300}(favou?r|in favou?r|advocated).{0,200}(attack|advance)|(council|corps commanders).{0,300}(wadsworth).{0,200}(howard)", read="read the 4 hits: reports of Jul 1 to 3 that mention Wadsworth's division and an attack on the right (not the council of Jul 12 or 13); none lists the corps commanders for and against an attack")
    r.el('time', 'Jul 12', "Meade's dispatch of Jul 12, 4.30 p. m., says he will attack to-morrow; the dispatch of Jul 13, 5 p. m., says that on calling his corps commanders together five out of six were unqualifiedly opposed; Simon Cameron's dispatch of Jul 14 speaks of 'the decision of General Meade's council of war on Saturday night, not to attack the rebels' (Jul 11, 1863 was a Saturday and Jul 12 a Sunday)", DOC, CONF, ['d_m12', 'd_m13', 'd_cam'], scenario=['A', 'B', 'C'], note="the council is dated Jul 13 by Meade's dispatch (called to hear the corps commanders before the attack of that day), 'the night of Jul 12' by the row and 'Saturday night' (Jul 11) by Cameron; no default chosen; the Cameron value is not in the record's scenario list")
    r.el('place', 'Union HQ', "Meade's headquarters of the Army of the Potomac (the dispatches are headed so)", DOC, SUP, ['d_m12', 'd_m13'])
    r.el('unit', 'Meade', 'Meade: the dispatches of Jul 12 and Jul 13 to Halleck', DOC, SUP, ['d_m12', 'd_m13'])
    r.el('action', 'Telegraphs Halleck he will | attack next day;', 'Meade, July 12, 4.30 p. m.: it is my intention to attack them to-morrow, unless something intervenes to prevent it', DOC, SUP, ['d_m12'])
    r.el('action', 'night council: only Wadsworth | and Howard favor | attacking (2 of 7).', "Meade, Jul 13: five out of six corps commanders were unqualifiedly opposed; Halleck, Jul 13, 9.30 p. m.: call no council of war; no report read names Wadsworth and Howard as the two who favoured an attack, or the number seven", DOC, CONF, ['d_m13', 'd_hall'], scenario=['B', 'C'], search=[s_w], note="Meade counts six corps commanders, the row seven participants; the names are in no held primary text")
    return r


def T3_200():
    r = R('T3-200', tags='W-RET')
    r.cite_re('m13', 1, r"I shall continue these reconnaissances with the expectation of finding some weak point, upon which, if I succeed, I shall hazard an attack", expect='R006')
    r.cite_re('m14', 1, r"On advancing my army this morning, with a view of ascertaining the exact position of the enemy and attacking him if the result of the examination should justify me, I found, on reaching his lines, that they were evacuated", expect='R006')
    r.cite_re('how13', 3, r"General Kilpatrick is conducting a reconnaissance in force\. My opinion is that their left, resting on Zeller.s Hill, may .{1,3} turned")
    r.cite_re('hum11', 3, r"General Sykes is going to make a strong reconnaissance toward Funkstown\. A\. A\. Humphreys, Major.{1,3}General, and Chief of Staff")
    s_h = r.look("Humphreys' scouting of the enemy position on Jul 13", r"humphreys.{0,300}(reconnoit|scout|examin|reconnaissance).{0,200}(enemy|position|works)", read="read the 7 hits: dispatches addressed to or signed by Humphreys as chief of staff (Jul 9 scout report from the Fifth Corps; Jul 11 Sykes's strong reconnaissance toward Funkstown; Jul 12 a reconnaissance near Hagerstown; Jul 13 Howard: Kilpatrick is conducting a reconnaissance in force; Jul 14 Humphreys asks how far Kilpatrick's cavalry have advanced); none says Humphreys scouted in person")
    r.el('time', 'Jul 13', "Meade, Jul 13, 5 p. m.: examinations of the enemy's position were being made and he would continue these reconnaissances; Jul 14, 11 a. m.: advancing the army that morning he found the lines evacuated", DOC, SUP, ['d_m13', 'd_m14'])
    r.el('place', 'Union HQ', "Headquarters of the Army of the Potomac", DOC, SUP, ['d_m13', 'd_m14'])
    r.el('unit', 'Meade, Humphreys', "Meade: the dispatches of Jul 13 and 14; Humphreys, chief of staff, signs the orders (Jul 11: General Sykes is going to make a strong reconnaissance toward Funkstown); Howard reports to him on Jul 13", DOC, SUP, ['d_m13', 'd_hum11', 'd_how13'], search=[s_h], note='Humphreys is named as the staff officer who transmits the orders and receives the reports, not as a scout in person')
    r.el('action', 'Scout and order a | reconnaissance in force for | Jul 14.', "Howard, Jul 13, 6.35 p. m.: General Kilpatrick is conducting a reconnaissance in force; Meade, Jul 13: reconnaissances to find some weak point; Jul 14: on advancing the army to ascertain the position of the enemy and attack if justified, he found the lines evacuated", DOC, CONF, ['d_how13', 'd_m13', 'd_m14'], note="a reconnaissance in force was being conducted on Jul 13 (Howard); the row has it ordered for Jul 14, when Meade advanced the army; two values, no default chosen")
    return r


def T3_201():
    r = R('T3-201', tags='')
    lee(r, 'part', r"the pontoon bridge left at Falling Waters had been partially destroyed by the enemy")
    lee(r, 'good', r"a good bridge was completed at Falling Waters, new boats having .{0,12} constructed and some of the old recovered")
    r.cite_re('fr', 3, r"Pontoon at Falling Waters I destroyed on the 4th instant", expect='D')
    r.cite_re('boats', 2, r"I shall not need the pontoon train now, as the boats used at Falling Waters have been brought away, excepting the new ones constructed by us, which were too heavy and too large for transportation")
    imb(r, 'bharman', ['Harman took charge that day, and by tearing down warehouses on the canal got joists to build boats with, and in twenty-four hours had enough of them ready to float down to Falling Waters and construct a bridge'], 428)
    imb(r, 'bcorley', ['calling in Colonel James L. Corley, his chief quartermaster, told him to put Major John A. Harman in'], 428)
    r.cite_re('corley', 2, r"Colonel Corley, chief quartermaster Army of Northern Virginia, who had charge of the arrangements")
    s_e = r.look('reports of the Confederate builders of the bridge, of Heth or of Hill on the replacement of the pontoon bridge at Falling Waters', r"(engineer|pontoon).{0,300}(falling waters).{0,300}(replace|new|rebuil|construct)", read="read the 2 hits: Lee's report (partially destroyed; new boats constructed) and Lee's letter of Jul 16 (the new boats constructed by us were too heavy and too large to bring away); no report of a builder of the bridge, of Heth or of Hill is among them")
    r.el('time', 'Jul 13 (weather and | pontoon bridge)', 'Lee: by the 13th a good bridge was completed at Falling Waters; the weather: a severe rain storm on the night of Jul 13 (Lee, T3-202)', DOC, SUP, ['d_good'])
    r.el('place', 'Falling Waters', 'Lee: the pontoon bridge at Falling Waters', DOC, SUP, ['d_part', 'd_good'])
    r.el('unit', 'Confederate engineers', "Lee names no builders of the bridge; Colonel Corley, chief quartermaster, had charge of the arrangements of the crossing (a Confederate division report); Imboden (memoir): Major John A. Harman was put in charge of the boats and the bridge", DOC, PART, ['d_corley', 'd_part'], search=[s_e], note="the names of the builders of the bridge are not in the reports read; Corley (quartermaster) and Harman (memoir) are named for the work")
    r.el('action', 'The pontoon bridge | destroyed Jul 4 must have | been replaced or | substituted before the Jul | 13 crossing: not in the notes.', "French, Jul 6: pontoon at Falling Waters destroyed on the 4th; Lee: it had been partially destroyed by the enemy and a good bridge was completed by the 13th, new boats having been constructed and some of the old recovered; Imboden (memoir): joists from the warehouses of the canal, boats ready in twenty-four hours, floated to Falling Waters", DOC, CONF, ['d_fr', 'd_part', 'd_good', 'd_boats'], note="Lee, Jul 16: the new boats constructed by us were too heavy to bring away; destroyed (French) against partially destroyed (Lee); the replacement by new boats and some old ones is stated by Lee; the memoir adds who and how")
    r.el('plan note', 'open gap | Source: Lee’s report, engineer reports, Heth. | (none: gap)', "The plan marks the row an open gap: the replacement of the bridge is answered by Lee's report; reports of the builders of the bridge are not held", DOC, PART, ['d_good'], search=[s_e], note='the replacement is documented by Lee; the builders and the dates of the work are not')
    return r


def T3_202():
    r = R('T3-202', tags='W-RET; W-WMP; STATECOLLEGE; MOONBLINK')
    lee(r, 'orders', r"Orders were accordingly given to cross the Potomac that night, Ewell.s corps by the ford at Williamsport, and those of Lou.{0,6}street and Hill on the bridge")
    lee(r, 'rain', r"The movement was mu\S{1,4} retarded by a severe rain storm and the darkness of the night")
    lee(r, 'ford13', r"By the 13th, the river at Williamsport, though still dee.{1,3}, was fordable")
    r.cite_re('guild', 2, r"The head of our column commenced its passage at dark on the .{1,6} instant, and, in the afternoon of the 14th, the rear guard reached the south bank", expect='R427')
    s_15 = r.look_lib('the Potomac above 15 ft and fording impossible until about Jul 12', r"(15|fifteen)\s+feet.{0,200}(Potomac|river|ford)|(Potomac|river).{0,200}(15|fifteen)\s+feet", read='read the 4 hits (T3-182): a man falling fifteen feet into a river (Oates), and a landslide that raised the bed of the La Plata River twelve or fifteen feet (a newspaper of Sep 1863); neither is the Potomac of Jul 1863')
    s_m = r.look_lib('the moon on the nights of Jul 13 and 14, 1863 (new moon Jul 15)', r"new\s+moon.{0,200}(July\s+1[3-6]|1863)|(July\s+1[3-6]).{0,200}moon", read="read the 1 hit: a Massachusetts roster entry (a man named Mooney, July 16, 1865); no held text gives the moon of Jul 13 or 14, 1863")
    r.el('time', 'Jul 13 after dark NIGHT', 'Lee: orders were given to cross that night; Guild: the head of the column commenced its passage at dark on the 13th (the figure is damaged in the scan)', DOC, SUP, ['d_orders', 'd_guild'])
    r.el('place', 'Falling Waters (pontoon) | and Williamsport (ford)', 'Lee: Ewell by the ford at Williamsport, Longstreet and Hill on the bridge (Falling Waters)', DOC, SUP, ['d_orders'])
    r.el('unit', 'Longstreet and Hill; Ewell', 'Lee: Ewell by the ford at Williamsport; Longstreet and Hill on the bridge', DOC, SUP, ['d_orders'])
    r.el('action', 'Lee orders the crossing: | Longstreet and Hill at the | pontoon bridge, Ewell at | the ford.', 'Lee: orders were accordingly given to cross the Potomac that night, Ewell by the ford at Williamsport, Longstreet and Hill on the bridge', DOC, SUP, ['d_orders'])
    r.el('action', 'Potomac above | 15 ft; fording was | impossible until about Jul | 12.', "Lee: by the 13th the river at Williamsport, though still deep, was fordable; the stage of 15 ft is in no held text; the day Jul 12 is not stated", DOC, CONF, ['d_ford13'], search=[s_15], note='fordable by the 13th (Lee) against impossible until about Jul 12 (row): close, and the 15 ft gauge is not found')
    r.el('action', 'New Moon Jul 15, so | the nights of Jul 13-14 are | near-dark (moonrise/set | not computed).', "The new moon of Jul 15, 1863 is the plan's own date from Moonblink (not held); the project's sun and moon tables end on Jul 6, so the moonrise and set of Jul 13 and 14 are not computed", PROC, 'computed', (), search=[s_m], note='plausible-procedural: the plan itself says rise and set were not computed; the table of the project ends Jul 6')
    r.el('plan note', 'Moon on Jul 13-14 is | inferred from the | documented new moon | (Moonblink);', "The plan: the moon of Jul 13 and 14 is inferred from the documented new moon of Moonblink", INF, PART, [], search=[s_m], note='Moonblink is not held; the inference is the plan\'s')
    r.el('plan note', 'Williamsport/Falling | Waters weather on Jul 13: | gap.', "The plan: the weather at Williamsport and Falling Waters on Jul 13 is a gap; Lee: the movement was much retarded by a severe rain storm and the darkness of the night", DOC, PART, ['d_rain'], note="Lee's report fills the weather in part (a severe rain storm of the night); no temperature, wind or hour")
    return r


def T3_203():
    r = R('T3-203', tags='W-RET; ABT-FW; CARTER')
    lee(r, 'dayl', r"it was daylight before their troops began to cross\. Heth.s division was halted about a mile and a half from the bridge, to protect the pas.{0,4}sage of the column")
    lee(r, 'cav', r"A small.{0,3} number in.{0,3} advance of the main body was mistaken for our own cavah.y retiring, no notice having been given of the with.{0,3}drawal of the latter")
    lee(r, 'ew8', r"Ewell.s corps, having the advantage of a turnpike road, marched with less difficulty, and crossed the river by 8 o.clock the following morning")
    r.cite_re('guild', 2, r"The head of our column commenced its passage at dark on the .{1,6} instant", expect='R427')
    r.cite_re('arch', 2, r"general Archer was made pris\S{1,3}ner")
    s_b = r.look('rear-guard men of Heth cooking breakfast near the bridge, and the places of the brigades of Pettigrew and Archer', r"(breakfast|cooking).{0,300}(heth|pettigrew|archer|falling waters)|(heth|pettigrew|archer).{0,300}(breakfast|cooking)", read="read the 1 hit: a Pennsylvania militia report on the lack of transport for cooking utensils (Jun 1863); none says men of Heth's rear guard were cooking breakfast on Jul 14")
    s_a = r.look('Archer\'s or Pettigrew\'s brigade at the bridge on the morning of Jul 14', r"(pettigrew|archer).{0,300}(bridge|falling waters).{0,200}(morning|daylight)", read=None)
    r.el('time', 'Jul 14 00:00-07:00 NIGHT', "Lee: it was daylight before the troops of Longstreet and Hill began to cross; Ewell crossed by 8 o'clock the following morning; Guild: the head of the column commenced its passage at dark on the 13th", DOC, CONF, ['d_dayl', 'd_ew8', 'd_guild'], scenario=['A', 'B', 'C'], note="crossing in darkness from 00:00 to 07:00 (row) against 'daylight before their troops began to cross' (Lee) and the head of the column at dark of the 13th (Guild); no default chosen")
    r.el('place', 'Falling Waters pontoon | bridge', 'Lee: the bridge at Falling Waters; Heth\'s division halted about a mile and a half from the bridge', DOC, SUP, ['d_dayl'])
    r.el('unit', 'Heth’s division as rear | guard; Pettigrew’s ... brigade; Archer’s', "Lee: Heth's division was halted about a mile and a half from the bridge to protect the passage of the column and met the enemy's cavalry about 11 a. m.; Pettigrew was mortally wounded in the encounter; Lee's letter of Jul 1863: General Archer was made prisoner at Gettysburg; no passage read places Archer's brigade at the bridge", DOC, PART, ['d_dayl', 'd_cav', 'd_arch'], search=[s_a], note="the brigade under another commander is not named in the passages read")
    r.el('action', 'Crossing in darkness; the rear guard camps near the ... bridge with no screening ... cavalry, men cooking | breakfast.', "Lee: Heth's division halted a mile and a half from the bridge; the cavalry had withdrawn without notice, so that a small number of the enemy's cavalry was mistaken for our own and entered the lines; the cooking of breakfast is in no report read", DOC, PART, ['d_dayl', 'd_cav'], search=[s_b], note="the withdrawal of the cavalry without notice is stated by Lee; 'camps' and 'breakfast' are not")
    r.el('plan note', 'Hours of crossing: gap.', "The plan states the hours of crossing are a gap; Lee: Ewell across by 8 a. m. of the 14th, Longstreet and Hill in daylight, the passage completed by 1 p. m.; Guild: the head of the column at dark of the 13th", DOC, PART, ['d_ew8', 'd_dayl', 'd_guild'], note='the hours are carried as ranges of the reports; the plan marks the gap')
    return r


def T3_204():
    r = R('T3-204', tags='W-RET')
    r.cite_re('dan', 1, r"At 4 a\. m\. discovered that the enemy had evacuated", expect='R019')
    r.cite_re('buf', 1, r"July 14, at 7 a\. m\., the division was ordered to advance, and at 7\.30 o.clock it was discovered that the enemy had evacuated during the night", expect='R337')
    r.cite_re('m14', 1, r"I found, on reaching his lines, that they were evacuated\. I immediately put my army in pursuit, the cavalry in advance", expect='R006')
    r.cite_re('h14', 1, r"Your in.{0,3}structions as to further movements, in case the enemy are entirely across the river, are desired", expect='R006')
    s_p = r.look('Meade ordering a general pursuit at 08:30 on Jul 14', r"(8\.30|8:30|half.past eight).{0,200}(pursuit|pursue|march)|(pursuit|general advance).{0,200}(8\.30|8:30)", read="read the 14 hits: marches of regiments at 8.30 and dispatches of other days (Jun 14, Jul 5, Jul 7); none is an order of Meade for a general pursuit at 8.30 on Jul 14")
    r.el('time', 'Jul 14 07:00 (planned)', "Daniels (signal officer): at 4 a. m. it was discovered that the enemy had evacuated; Buford: July 14 at 7 a. m. ordered to advance and at 7.30 discovered the evacuation; Meade: dispatch of 11 a. m.", DOC, CONF, ['d_dan', 'd_buf', 'd_m14'], scenario=['A', 'B', 'C', 'D'], note="the hour of the discovery is 3 a. m. (Kilpatrick, in the record), 4 a. m. (Daniels), 7.30 (Buford); about 07:00 is the row's value; no default chosen")
    r.el('place', 'Confederate works', "Buford: the enemy had evacuated during the night; Meade: on reaching his lines he found that they were evacuated", DOC, SUP, ['d_buf', 'd_m14'])
    r.el('unit', 'Union skirmishers', 'Buford: the few remaining scouts of the division ran into the rear guard; the division ordered to advance at 7 a. m.', DOC, PART, ['d_buf'], note='skirmishers are not named at the discovery in the passage read')
    r.el('action', 'Find the works empty;', "Buford: at 7.30 o'clock it was discovered that the enemy had evacuated during the night; Meade: on reaching his lines he found that they were evacuated", DOC, SUP, ['d_buf', 'd_m14'])
    r.el('action', 'Meade orders general | pursuit at 08:30.', "Meade, 11 a. m.: he immediately put his army in pursuit, the cavalry in advance; no hour of the order is given in the passages read", DOC, PART, ['d_m14'], search=[s_p], note='08:30 is not stated')
    return r


def T3_207():
    r = R('T3-207', tags='ABT-FW')
    lee(r, 'one', r"the passage of the river was completed by 1 p\. m\.")
    r.cite_re('guild', 2, r"in the afternoon of the 14th, the rear guard reached the south bank", expect='R427')
    r.el('time', 'Jul 14 ~noon', "Lee: the passage of the river was completed by 1 p. m.; Guild: in the afternoon of the 14th the rear guard reached the south bank", DOC, CONF, ['d_one', 'd_guild'], scenario=['A', 'B', 'C'], note="about noon (row) against 1 p. m. (Lee) and the afternoon (Guild); no default chosen")
    r.el('place', 'Potomac', 'Lee: the Potomac at Falling Waters', DOC, SUP, ['d_one'])
    r.el('unit', 'Lee’s last troops | Heth’s last troops across;', "Lee: General Heth began to withdraw when the bridge was clear and the passage of the river was completed by 1 p. m.", DOC, SUP, ['d_one'])
    r.el('action', 'the Army of Northern | Virginia is in Virginia.', "Lee: the army proceeded to the vicinity of Bunker Hill and Darkesville after the passage was completed", DOC, SUP, ['d_one'])
    return r


def T3_209():
    r = R('T3-209', tags='W-WMP; W-GREGG')
    r.cite_re('g16', 1, r"During the whole afternoon and until some time after dark the fight was maintained")
    r.cite_re('g2', 1, r"the Second Brigade not having arrived")
    r.cite_re('p16', 1, r"he waited until the 16th, when the enemy attacked him in force")
    r.cite_re('lee16', 2, r"advanced toward Martinsburg on July \S{1,3} They were attacked by General Fitz\. Lee, with his own and Cham.{0,3}bliss. brigades, and driven back with loss", expect='R426')
    r.el('time', 'Jul 16', "Gregg: on the 16th the Second Brigade not having arrived, the fight in the afternoon; Pleasonton: he waited until the 16th, when the enemy attacked him in force", DOC, SUP, ['d_g2', 'd_p16'])
    r.el('place', 'Shepherdstown', "Gregg: the fight on the 16th; Pleasonton: the enemy attacked him in force on the 16th at Shepherdstown", DOC, SUP, ['d_g16', 'd_p16'])
    r.el('unit', 'Fitz Lee and Chambliss vs | D. Gregg', "Lee: the enemy's cavalry that crossed at Harper's Ferry and advanced toward Martinsburg on July 16 was attacked by General Fitz Lee with his own and Chambliss' brigades and driven back; Gregg's report is of the fight of the 16th", DOC, PART, ['d_lee16', 'd_g2'], note="Lee does not name Shepherdstown or Gregg and Gregg and Pleasonton do not name Fitz Lee or Chambliss: that they are one action rests on the date and the arms")
    r.el('action', 'Fighting until nightfall.', "Gregg: during the whole afternoon and until some time after dark the fight was maintained; Pleasonton: a spirited contest until some time after dark", DOC, SUP, ['d_g16', 'd_p16'])
    return r


ROWS = [T3_199, T3_200, T3_201, T3_202, T3_203, T3_204, T3_207, T3_209]
