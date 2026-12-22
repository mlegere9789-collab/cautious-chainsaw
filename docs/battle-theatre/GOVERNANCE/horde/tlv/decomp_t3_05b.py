"""T3 series, second lane, batch 5 part b (T3-112 to T3-117): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '112s': "19 hits in 17 files, all read: the 88th Pennsylvania (28 officers and 268 men for duty on Jun 30), the 86th New York of Ward's brigade (268 men on Jul 2), the New Jersey roster and a table total; none is the 69th Pennsylvania, Webb's brigade or the 59th New York bolting",
    '112o': "no hit in the held library",
    '112p': "no hit in the held text",
    '113c': "no hit in the held text of vol. 27: the reports never name the Codori farm",
    '113l': "1 hit, read: a wetland sentence of the National Park Service environmental assessment ('smaller Freshwater' beside the Codori-Trostle Thicket), no statement about the buildings or burials",
    '113o': "10 distinct hits, all read, all in the National Park Service report on the Rose and Codori landscapes: captions and notes on the replanting of the Codori orchards in 2006 and 2007 and a detail of the Bachelder map; none says that the orchard position of 1863 is uncertain or describes the houses of 1863",
    '114t': "no hit in the held text",
    '114u': "1 hit, read: a dispatch about siege guns in a fort (no ammunition for the rifled siege guns), unrelated to the battery",
    '114f': "1 hit in 2 copies of one file, read: the National Park Service history Common Pride ('While Cushing had perhaps two guns able to join in the ...'), a modern secondary account; no four of six",
    '115a': "2 hits in 2 files, read: a Park Service tour listing (Armistead's brigade at Spangler Wood on Confederate Avenue) and a monuments inventory; neither says he was brought to the Spangler farm or died on Jul 5",
    '115h': "119 hits in 52 files, none in the held volumes of the Official Records: regimental and state histories, Battles and Leaders, Lossing, Miller's Historic Views, Park Service handbooks and guides use the phrase; none is a report of 1863",
    '116p': "no hit in the held text",
    '116l': "no hit in the held library",
    '117m': "2 hits, read: order-of-battle rows of the First Corps (Colonel Langhorne Wister), unrelated",
}
TAIL = "the plan's table of source conflicts of other rows, printed after this row; each entry names the rows it belongs to at its end and is cut in those rows"


def webb(r):
    r.reuse('we_3', 'we_arm')
    r.cite_re('w2_71', 1, r"The enemy advanced steadily to the fence, driving out a portion of the Seventy-first Pennsylvania Volunteers\. General Armistead passed over the fence with probably over 100 of his command and with several battle-flags", expect='R104')
    r.cite_re('w2_72', 1, r"The Seventy-second Pennsylvania Volunteers were ordered up to hold the crest, and advanced to within 40 paces of the enemy.s line", expect='R104')
    r.cite_re('w2_hall', 1, r"the enemy would probably have succeeded in piercing our lines had not Col.{1,6} Hall advanced with several of his regiments to my support", expect='R104')
    r.cite_re('w2_69', 1, r"The Sixty-?ninth Pennsylvania Vol.{1,4}nteers lost all its field officers, but held its ground", expect='R104')
    r.cite_re('w2_loss', 1, r"The loss of the brigade on the 2d and 3d was 43 commissioned officers and 482 enlisted men", expect='R104')
    r.cite_re('w2_cu', 1, r"By 2\.45 o.clock had silenced the Rhode Island battery and all the guns but one of Cushing.s battery", expect='R104')
    r.cite_re('w2_g3', 1, r"Three of Cushing.s guns were ru.{1,6}own to the fence, carrying with them thei.{1,3} canister", expect='R104')
    r.cite_re('w2_cd', 1, r"Lieut\. A\. H\. [CG]ushing, Fourth U\. S\. Artillery, fell, mortally wounded, at the fence by the side of his guns\. Cool, brave, competent, he fought for an hour and a half after he had reported to me that he was wounded in both thighs", expect='R104')


def T3_112():
    r = R('T3-112', tags='W-PC; NPS-H5; ABT-PC')
    webb(r)
    r.cite_re('le_pk', 2, r"Of Pickett.s three brigade commanders.{1,6}Generals Armistead and \[?R\. B\.\]? ?Gar.{1,3}ett were killed, and General Kemper dangerously wounded", expect='R426')
    r.cite_re('la_4', 2, r"till nearly 4 p\. m\., when Pickett.s division, of Longstree.{1,4} corps, charged the enemy.s position, but were soon after driven back in confusion", expect='R545')
    s_s = r.look_lib("Webb's brigade of 940 men, the 69th Pennsylvania of 268 men, Hall's 59th New York bolting", r"(940|nine\s+hundred\s+and\s+forty)\s+(men|officers)|268\s+(men|officers)|(Fifty-ninth|59th)\s+New\s+York.{0,200}(bolt|broke|fled|gave\s+way)", read=RD.get('112s'))
    s_o = r.look_lib("2,500 to 3,000 men crossing the wall with Garnett and Armistead, and about 150 or 250 with Armistead", r"(2,500|3,000|two\s+thousand\s+five\s+hundred).{0,200}(over|cross).{0,60}(wall|fence)|Armistead.{0,200}(150|250|one\s+hundred\s+and\s+fifty|two\s+hundred\s+and\s+fifty)\s+(men|of\s+his)", read=RD.get('112o'))
    s_p = r.look("the phase times of the charge (contact at the road, canister range, the Angle, the break) in the Union reports", r"(canister|case).{0,100}(at|within)\s+(a\s+distance\s+of\s+)?(\d+|one\s+hundred|two\s+hundred)\s+(yards|paces).{0,300}(\d(\.\d\d)?\s*(o.clock|p\. ?m\.))", read=RD.get('112p'))
    r.el('time', 'Jul 3 ~15:45-16:15 peak', "Webb: at 3 o'clock the enemy's line left the woods; Lang: Pickett's division charged at nearly 4 p. m. and was soon driven back; neither gives the hour of the fight at the wall", DOC, PART, ['we_3', 'la_4'], note="no report read gives 15:45 to 16:15")
    r.el('place', 'The Angle and the Copse', "Webb: the fence and the stone wall on the right of the 69th and the position of Cushing's battery; the Angle and the Copse are not named", DOC, PART, ['w2_71', 'w2_g3'])
    r.el('unit', 'Garnett (mortally wounded), Kemper (wounded), Armistead;', "Lee: of Pickett's three brigade commanders Generals Armistead and Garnett were killed and General Kemper dangerously wounded; Webb: Armistead was left mortally wounded within my lines", DOC, CONF, ['le_pk', 'we_arm'], scenario=['row', 'OR'], note="the row has Garnett mortally wounded; Lee has him killed")
    r.el('unit', 'Webb’s brigade (940 men; 69th PA 268 men;', "Webb: the loss of the brigade on the 2d and 3d was 43 commissioned officers and 482 enlisted men; the 69th Pennsylvania lost all its field officers but held its ground; no report read gives 940 men or 268", DOC, PART, ['w2_loss', 'w2_69'], search=[s_s])
    r.el('unit', '71st PA falls back; 72nd PA Zouaves brought up;', "Webb: the enemy drove out a portion of the 71st Pennsylvania; the 72nd Pennsylvania was ordered up to hold the crest and advanced to within 40 paces of the enemy's line; the word Zouaves is not in the passage", DOC, SUP, ['w2_71', 'w2_72'], note="the plan's 'Zouaves' is not in Webb's text")
    r.gap('unit', 'Hall’s 59th NY bolts)', "Hall's 59th New York bolts", search=[s_s], tier=INF, note="Webb has Hall advance with several regiments to his support; no report read has the 59th New York bolting")
    r.el('action', 'The fight at the wall.', "Webb: the enemy advanced steadily to the fence; the 72nd was ordered up; the enemy would probably have succeeded in piercing our lines had not Colonel Hall advanced with several of his regiments", DOC, SUP, ['w2_71', 'w2_72', 'w2_hall'])
    r.el('action', 'Armistead crosses with about 150 (NPS-H5) to about 250 (ABT-PC);', "Webb: General Armistead passed over the fence with probably over 100 of his command and with several battle-flags", DOC, CONF, ['w2_71'], scenario=['A', 'B', 'C'], search=[s_o], note="Webb's 'probably over 100' is the report's figure; 150 and 250 are the plan's secondary readings")
    r.el('action', 'one estimate has 2,500-3,000 crossing (Garnett and Armistead).', "One estimate has 2,500 to 3,000 crossing the wall (Garnett and Armistead)", DOC, CONF, [], scenario=['D'], search=[s_o], note="no report read gives it; carried as the record's fourth value")
    r.el('plan note', 'CONFLICT: men over the wall 150 / 250 / 2,500-3,000.', "Men over the wall: Webb has probably over 100 (a report of 1863); the plan's 150, 250 and 2,500 to 3,000 are secondary or unsourced; no default", DOC, CONF, ['w2_71'], scenario=['A', 'B', 'C', 'D'])
    r.gap('plan note', 'Phase times (road, canister range, Angle, break): not found (gap).', 'The phase times of the charge (the road, the canister range, the Angle, the break)', search=[s_p], tier=INF, note="the plan's own statement that they were not found; Webb gives only 3 o'clock for the line leaving the woods")
    r.gap('plan note', 'Contact at the road within ~10-15 min of step-off and collapse by ~16:00 are interpolations (inferred).', 'Contact at the road within about 10 to 15 minutes of the step-off and the collapse by about 16:00 (interpolations)', search=[s_p], tier=INF, note="an interpolation of the plan, carried as inferred")
    r.nc_from('Charge casualties', TAIL)
    return r


def T3_113():
    r = R('T3-113', tags='SS-CODORI; SAVAS')
    r.reuse('we_3')
    r.cite_re('we_rd2', 1, r"moved in perfect order across the Emmitsburg road; formed in the hollow in our immediate front several lines of battle", expect='R104')
    s_c = r.look("the Codori farm, house and barn by name in the reports", r"Codori", read=RD.get('113c'))
    s_l = r.look_lib("the Codori house and barn surviving, over 500 Confederates buried on the farm, the barn smaller and white and torn down in 1882, the orchard", r"Codori.{0,300}(buried|1882|smaller|torn|white)|(buried|1882|torn\s+down|white).{0,300}Codori", read=RD.get('113l'))
    s_o = r.look_lib("the Codori orchard of 1863 and its position", r"Codori.{0,60}orchard|orchard.{0,60}Codori", read=RD.get('113o'))
    r.el('time', 'Jul 3 ~15:45', "Webb: at 3 o'clock the enemy's line left the woods and moved across the Emmitsburg road; no report gives 15:45 for the passing of the farm", DOC, PART, ['we_3'], search=[s_c])
    r.el('place', 'Codori farm, Emmitsburg Rd', "Webb: the line moved across the Emmitsburg road; the Codori farm is not named in any report of vol. 27", DOC, PART, ['we_rd2'], search=[s_c])
    r.el('unit', 'Pickett’s men pass on both sides; Codori house and barn', "Webb: the enemy crossed the Emmitsburg road and formed in the hollow in our immediate front; that Pickett's men passed on both sides of the house and barn is not in the passage", DOC, PART, ['we_rd2'], search=[s_c, s_l])
    r.gap('action', 'Houses survive; 500+ Confederates later buried on the farm; barn was smaller and white (torn down 1882); orchard position uncertain.', 'The houses survive; more than 500 Confederates were later buried on the farm; the barn was smaller and white and was torn down in 1882; the orchard position is uncertain', search=[s_c, s_l, s_o], tier=INF, note="the plan rests these on a Stone Sentinels page and a secondary book, neither held as text")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_114():
    r = R('T3-114', tags='W-PC; WHN-CUSHING; SS-CUSHING')
    webb(r)
    r.cite_re('hl_cu', 1, r"Lieutenant [CG]ushing, of Battery A, Fourth U\. S\.{1,2} Artillery, chal.{1,8}lenged the admiration of all who saw him\. Three of his limbers were blown up and changed with the caisson limbers under fire", expect='R109')
    r.cite_re('hz_cu', 1, r"First Lieut\. A\. H\. Cushing, commanding Battery A, Fourth U\. S\. Artillery, fell on July 3, mortally wounded by a musket-shot", expect='R132')
    s_t = r.look("the battery's casualties of 38 (1 officer and 5 men killed, 1 officer and 31 wounded), all but three horses disabled, all but one gun disabled, double canister at 100 yards, in the reports", r"Cushing.{0,400}(double\s+canister|thirty-eight|\b38\b)|(double\s+canister).{0,200}(100|one\s+hundred)\s+(yards|paces)", read=RD.get('114t'))
    s_u = r.look("the Confederates taking Cushing's guns but having no ammunition, and the Union counterattack closing the breach", r"(guns?|battery).{0,200}(taken|captured|seized).{0,200}(no\s+ammunition|without\s+ammunition)|(no\s+ammunition).{0,200}(Cushing|guns)", read=RD.get('114u'))
    s_f = r.look_lib("four of six guns of Cushing's battery knocked out before the assault, two guns run to the wall at Webb's consent, the Cushing marker", r"Cushing.{0,300}(four\s+of\s+(his\s+)?six|two\s+guns).{0,200}|Webb.{0,100}consent.{0,200}Cushing", read=RD.get('114f'))
    r.el('time', 'Jul 3 ~15:50', "Webb: by 2.45 the enemy had silenced all the guns but one of Cushing's battery; at 3 o'clock the line left the woods; the hour 15:50 is not in the report", DOC, PART, ['w2_cu', 'we_3'])
    r.el('place', 'Angle, 100 yd in front of the crest', "Webb: three of Cushing's guns were run down to the fence and Cushing fell at the fence by the side of his guns; the Angle and the 100 yards are not in the report", DOC, PART, ['w2_g3', 'w2_cd'])
    r.el('unit', 'Cushing’s Btry A 4th US (two guns run to the wall at Webb’s consent)', "Webb: three of Cushing's guns were run down to the fence carrying with them their canister; the row has two guns and Webb's consent; Webb has three", DOC, CONF, ['w2_g3'], scenario=['A', 'B'], search=[s_f], note="three guns (Webb) against two (the row's secondary sources); the consent is not in the report")
    r.gap('action', 'Double canister at ~100 yd;', 'Double canister at about 100 yards', search=[s_t], tier=INF, note="Webb says the guns carried their canister down to the fence; the charge and the range are not given")
    r.el('action', 'Cushing killed at the last shot.', "Webb: Cushing fell mortally wounded at the fence by the side of his guns; he fought for an hour and a half after he had reported that he was wounded in both thighs; Hazard: fell on July 3 mortally wounded by a musket-shot; the last shot is not in the reports", DOC, PART, ['w2_cd', 'hz_cu'], note="the reports say mortally wounded, not killed at the last shot")
    r.el('action', 'All but one gun disabled, all but three horses disabled; 38 casualties (1 officer and 5 men killed; 1 officer and 31 wounded).', "Webb: by 2.45 the enemy had silenced all the guns but one of Cushing's battery; Hall: three of his limbers were blown up, wheels shot off; the horses and the 38 casualties are in no passage read", DOC, PART, ['w2_cu', 'hl_cu'], search=[s_t], note="the casualty list of the battery was not found in the reports read")
    r.gap('action', 'Confederates take the guns but have no ammunition; Union counterattack closes the breach.', 'The Confederates take the guns but have no ammunition; a Union counterattack closes the breach', search=[s_u], tier=INF, note="Webb has Hall advance with several regiments and the enemy fled; the capture of the guns is in no report read")
    r.gap('plan note', 'Four of six guns knocked out before the assault (WHN-CUSHING).', 'Four of the six guns were knocked out before the assault', search=[s_f], tier=INF, note="Webb: all the guns but one silenced by 2.45; the plan's four of six rests on a web page")
    return r


def T3_115():
    r = R('T3-115', tags='W-PC; HN-SPANG')
    r.reuse('we_3', 'we_arm')
    r.cite_re('w2_a100', 1, r"General Armistead passed over the fence with probably over 100 of his command and with several battle-flags", expect='R104')
    r.cite_re('le_315', 2, r"Brigadier-Generals Kemper, Armistead, Scales, G\. T\. Anderson, Hampton, J\. .{1,5} Jones, and Jenkins were also wounded", expect='R426')
    r.cite_re('le_d', 2, r"Brigadier-Generals Armistead, Barksdale, Garnett.{1,4} and Semmes died as they had lived", expect='R426')
    s_a = r.look_lib("Armistead brought to the Spangler farm at about 8 p. m. on Jul 3 and dying on the morning of Jul 5 in the summer kitchen", r"Armistead.{0,500}(Spangler|summer\s+kitchen)|(Spangler|summer\s+kitchen).{0,500}Armistead|Armistead.{0,300}died.{0,100}(July\s+5|5th|fifth)", read=RD.get('115a'))
    s_h = r.look_lib("the words 'high-water mark' for the farthest advance of Armistead", r"high.water\s+mark", read=RD.get('115h'))
    r.el('time', 'Jul 3 ~16:00', "Webb: the enemy's line left the woods at 3 o'clock and General Armistead passed over the fence; no hour of the wound is stated", DOC, PART, ['we_3', 'w2_a100'])
    r.el('place', 'The Angle', "Webb: Armistead passed over the fence at the position of the 69th and 71st Pennsylvania and Cushing's guns; the Angle is not named", DOC, PART, ['w2_a100'])
    r.el('unit', 'Armistead', "Webb: General Armistead passed over the fence with probably over 100 of his command", DOC, SUP, ['w2_a100'])
    r.el('action', 'Mortally wounded at the farthest advance (the ‘high-water mark’);', "Webb: General Armistead was left, mortally wounded, within my lines, and 42 of the enemy who crossed the fence lay dead; the words high-water mark are in no report of vol. 27", DOC, PART, ['we_arm'], search=[s_h], note="the phrase is a name given later")
    r.el('action', 'Wikipedia: died two days later.', "Lee lists Armistead among the generals wounded (p. 311) and among those who died as they had lived (p. 325); the date of the death (two days later) is not given", DOC, PART, ['le_315', 'le_d'], search=[s_a], note="Wikipedia is a lead, not a source; the date of death is not in the reports")
    r.gap('plan note', 'Brought to Spangler farm ~20:00 Jul 3; dies morning Jul 5 in the summer kitchen.', 'Brought to the Spangler farm at about 20:00 on Jul 3; he dies on the morning of Jul 5 in the summer kitchen', search=[s_a], tier=INF, note="the plan rests it on a Historical Marker Database page; not held as text")
    return r


def T3_116():
    r = R('T3-116', tags='ECW-HUNT')
    r.cite_re('hu_239', 1, r"Toward the close of this struggle, Rorty.s \(B, First New York, four 10-pounders\), Arnold.s \(A, First Rhode Island, six 3-inch\), and Cushing.s \(A, Fourth United States, six 3-inch\) batteries, which had lost heavily in men and horses, were withdrawn", expect='R028')
    s_p = r.look("a pistol fired by Hunt at the advancing Confederates and his horse shot and pinning him, in the reports of vol. 27", r"(Hunt.{0,300}(pistol|revolver)|(my|his)\s+horse.{0,100}(shot|killed).{0,100}(Hunt|pinned))", read=RD.get('116p'))
    s_l = r.look_lib("Hunt firing a pistol at the Confederates at the Angle, his horse shot and falling on him", r"Hunt.{0,400}(pistol|revolver).{0,400}(horse)|Hunt.{0,300}horse.{0,200}(shot|killed).{0,200}(pinn|fell\s+upon|crush)", read=RD.get('116l'))
    r.el('time', 'Jul 3 ~16:00', "Hunt: toward the close of the struggle the batteries of Rorty, Arnold and Cushing, which had lost heavily in men and horses, were withdrawn; no hour of an incident of his own", DOC, PART, ['hu_239'], search=[s_p])
    r.gap('place', 'The Angle area', "The Angle area", search=[s_p], tier=INF, note="Hunt's report names the batteries of the Second Corps on the crest, not his own position")
    r.gap('unit', 'Hunt', 'Hunt', search=[s_p], tier=INF, note="Hunt is the author of the report held, whose account of Jul 3 contains no such incident")
    r.gap('action', 'Fires a pistol at the advancing Confederates; his horse is shot and pins him.', 'Hunt fires a pistol at the advancing Confederates; his horse is shot and pins him', search=[s_p, s_l], tier=INF, note="rests on a web article only (a lead); Hunt's own report is silent; it stays a marked anecdote")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_117():
    r = R('T3-117', tags='W-PC; W-MCG')
    r.cite_re('la_ret', 2, r"Soon after General Pickett.s troops retired behind our position.{1,2} General Wilcox began to advance, and, in accordance with previous orders to conform to his movements, I moved forward also, under a heavy fire from artillery", expect='R545')
    r.cite_re('wi_1200', 2, r"gave me orders to advance to the su.{1,3}port of Pickett.s division\. My brigade, about 1,200 in number, then moved forward", expect='R537')
    r.cite_re('wi_204', 2, r"The ca.{0,2}sualties of the brigade on this day amounted to 204 killed, wounded, and missing", expect='R537')
    r.cite_re('la_455', 2, r"The brigade went into action .{0,40}and lost, as shown by the list forwarded a few days since, 455 killed, wounded, and missing", expect='R545')
    s_m = r.look("McGilvery's guns and the Vermonters breaking Wilcox's and Lang's advance", r"(Wilcox|Lang|Perry).{0,400}(McGilvery|Vermont)|(McGilvery|Vermont).{0,400}(Wilcox|Lang|Perry)", read=RD.get('117m'))
    r.el('time', 'Jul 3 ~16:05', "Lang: Pickett's division charged at nearly 4 p. m.; soon after his troops retired Wilcox began to advance; Wilcox: the advance of Pickett had not been made more than twenty or thirty minutes before the orders to advance to his support", DOC, PART, ['la_ret', 'wi_1200'], note="no report gives 16:05")
    r.el('place', 'Pickett’s right, Union left', "Wilcox: the brigade moved forward, changing direction slightly to the left, down the slope to near the hill on which the enemy's batteries and intrenchments were; Lang: forward from the line behind the open field to the skirt of woods at the foot of the heights", DOC, PART, ['wi_1200', 'la_ret'])
    r.el('unit', 'Wilcox (Ala.), Lang (Fla.); McGilvery; Vermonters', "Wilcox (about 1,200 in number) and Lang with the Florida brigade advanced; McGilvery and the Vermonters are not named in their reports", DOC, PART, ['wi_1200', 'la_ret'], search=[s_m])
    r.el('action', 'Reach the line only after Pickett’s defeat;', "Lang: soon after General Pickett's troops retired behind our position, General Wilcox began to advance and I moved forward also; Wilcox's advance was ordered after Pickett's had begun", DOC, SUP, ['la_ret', 'wi_1200'])
    r.el('action', 'broken by McGilvery and the ... Vermonters.', "Wilcox: not a man of the division he was ordered to support could he see; two lines of infantry moved by the flank toward the rear of his left and he ordered his men back; Lang: ordered a retreat; McGilvery and the Vermonters are not named", DOC, PART, ['wi_1200', 'la_ret'], search=[s_m])
    r.el('action', 'Wilcox loses about 200, Lang about 400.', "Wilcox: the casualties of the brigade on this day amounted to 204 killed, wounded and missing; Lang: the brigade lost 455 killed, wounded and missing (the figure for the engagements of the report, not Jul 3 alone)", DOC, CONF, ['wi_204', 'la_455'], scenario=['row', 'OR'], note="Lang's 455 is against the row's about 400; whether it covers Jul 2 as well is not stated in the sentence")
    r.notclaimed('-', "the plan's empty note cell")
    return r


ROWS = [T3_112, T3_113, T3_114, T3_115, T3_116, T3_117]
