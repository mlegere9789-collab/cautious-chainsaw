"""T3 series, second lane, batch 5 part c (T3-119 to T3-125): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '122t': "5 hits in 4 files, all read: a return of the Department of West Virginia (OR vol. 29, a column total 6,555), an index entry of a medical history, a Confederate state history ($1,476,555) and index pages; none is a total of the charge or a count of 4,019 wounded or 3,750 captured",
    '123k': "2 hits, both read: Lee's report, the sentence listing Kemper among the wounded and the sentence that Pickett's three brigade commanders were Armistead and Garnett killed and Kemper dangerously wounded; neither says he was captured or rescued",
    '123p': "3 hits in 3 files, all read: a Southern Historical Society Papers article (vol. 5) and two Richmond newspapers of July 1863 repeat that Trimble lost a leg (the newspapers on a wounded officer's word); none gives Pettigrew's wound or his death on Jul 17",
    '125b': "2 hits in 2 files, both read: a regimental history of the 24th Michigan (a diary entry of Jul 5 on the field: trees cut and fences splintered with grape on Pickett's charge) and the Annals of the War (a panel of fence used to carry a wounded colonel, of Jul 1); neither describes breach points",
}
FOX = 'tmp/library/ws9/prior/FOX-1889__reglossescivilwar00foxwrich_djvu.txt'
FOXW = 'W. F. Fox, Regimental Losses in the American Civil War, 1861-1865 (Albany 1889)'
SEC = 'Tier 4 / secondary: compilation of 1889'


def T3_119():
    r = R('T3-119', tags='W-FF; W-GC; RCAV')
    r.cite_re('jo_ctr', 2, r"arriving at Cashtown July 3\. Near this point, an order from General Lee required a force of cavalr.{1,2} to be sent at once to the vicinity .{1,8}airfield", expect='R580')
    r.cite_re('jo_2m', 2, r"About 2 miles from Fairfield, we encountered the .{3,20} regular cavalry, en route to capture our cavalry division tra", expect='R580')
    r.cite_re('jo_lane', 2, r"we met in a lane, both sides of which were of post and rail fences, too strong to be broken without the ax", expect='R580')
    r.cite_re('jo_7', 2, r"I at once ordered the Seventh Regiment, which was in front, to charge", expect='R580')
    r.cite_re('jo_6', 2, r"The Sixth Virginia Cavalry \(Maj\. C\. E\. Flournoy commanding\) was next ordered to charge, and did its work nobly", expect='R580')
    r.cite_re('jo_184', 2, r"completely routing one of the best United States regiments, just flushed with victory\. The fruits were many killed and wounded.{1,8}among the latter, Major Starr, command.{0,4}ing.{1,8}and 184 prisoners taken", expect='R580')
    r.cite_re('me_st', 1, r"Major Starr, of the Sixth U\. S\. Cavalry, was detached with his regiment toward Fairfield or Miller.{0,2}stown; engaged a superior force of the enemy, not without success\. His regiment lost heavily in officers and men", expect='R340')
    r.cite_re('no_3d', 1, r"on the 3d instant the Sixth U\. S\. Cavalry was ordered to proceed in the direction of Fairfield, Pa\., for the purpose of intercepting a train of wagons of the enemy, supposed to be in that vicinity\. On the arrival of the regiment at Millerstown, the first squadron, commanded by Captain Cram, was sent in the direction of Fairfield", expect='R343')
    r.cite_re('no_loss', 1, r"Lieutenant Balder killed; Lieutenants Paulding, Wood, Chaffee, and Bould, and Drs\. Forwood and Notson missing, and supposed to be in the hands of the enemy; also 290 enlisted men and 292 horses killed, wounded, and missing", expect='R343')
    r.cite_re('fl_6', 2, r"where we met the Sixth U\. S\. Regular Cavalry, strongly posted with long-range guns behind post and rail fences and in an apple orchard", expect='R581')
    r.cite_re('fl_loss', 2, r"In this fight, I lost 3 men killed and 17 wounded, 1 officer killed and 2 wounded, and 5 missing", expect='R581')
    r.cite_re('ma_1am', 2, r"Left camp with the brigade at 1 a\. ?m\. ?,? crossing the mountain range, reaching Cashtown\. .{0,3}ested a little while; then moved on our right flank toward Millerstown, or Fairfield\. Encountered the enem.{1,4}who were in pursuit of some wagons", expect='R582')
    r.cite_re('ma_220', 2, r"capturing from 75 to 100, the whole number taken being about 220", expect='R582')
    r.cite_re('ma_loss', 2, r"Total loss at Fairfield fight.{1,3} officers and enlisted men.{1,6}killed, 8.{1,3} wounded.{1,3}21.{1,3} missing, 1", expect='R582')
    r.cite_re('lo_res', 2, r"On the 3d instant, reached Fairfield, and, during the engagement at that point, was held in reserve", expect='R583')
    s_h = r.look_lib("the 6th US Cavalry of about 400 or 500 mounted and its loss of 242 (6 killed, 28 wounded, 208 missing) at Fairfield", r"(Fairfield).{0,500}(208|242)\s+(missing|men|officers)|(six|6)\s+killed.{0,40}(28|twenty-eight)\s+wounded.{0,40}208", read=RD.get('119h'))
    s_j = r.look_lib("Chew's battery and about 1,050 men of the Laurel Brigade at Fairfield, the 12th Virginia at a Potomac ford and the 35th Virginia Battalion with Early", r"(Fairfield).{0,500}(Chew|1,050)|(12th|Twelfth)\s+Virginia.{0,200}(ford).{0,200}(Potomac)|(35th|Thirty-fifth)\s+Virginia\s+Battalion.{0,200}Early", read=RD.get('119j'))
    r.el('time', 'Jul 3 ~16:15 (during assault, hour not given)', "Marshall (7th Virginia): left camp with the brigade at 1 a. m. on Jul 3, reached Cashtown, then moved toward Millerstown or Fairfield and encountered the enemy in pursuit of wagons; Jones: arriving at Cashtown on July 3 an order from Lee sent him to Fairfield; Nolan: on the 3d the 6th U. S. was ordered toward Fairfield; none gives an hour of the fight", DOC, PART, ['ma_1am', 'jo_ctr', 'no_3d'], note="the plan's own words: hour not given; none of the three regiments' reports states one")
    r.el('place', 'Fairfield, 6 mi west', "Jones: about 2 miles from Fairfield, in a lane with post and rail fences on both sides; Flournoy: at Fairfield, behind post and rail fences and in an apple orchard; Nolan: the regiment arrived at Millerstown and was repulsed from Millerstown; Marshall: toward Millerstown or Fairfield", DOC, PART, ['jo_2m', 'jo_lane', 'fl_6', 'no_3d', 'ma_1am'], note="the reports name Fairfield and Millerstown; the distance of 6 miles from Gettysburg is not in them")
    r.el('unit', '6th US Cav (Maj. Starr, ~400 or ~500 mounted);', "Nolan (6th U. S.): the regiment ordered toward Fairfield, the commanding officer wounded and in the hands of the enemy, Lieutenant Balder killed, 290 enlisted men and 292 horses killed, wounded and missing; Jones: Major Starr commanding among the wounded; Merritt: Major Starr detached with his regiment; no report read gives 400 or 500 mounted", DOC, PART, ['no_3d', 'no_loss', 'jo_184', 'me_st'], search=[s_h])
    r.el('unit', 'Jones’s Laurel Brigade (6th, 7th, 11th Va Cav, Chew’s battery, ~1,050)', "Jones: the Seventh Virginia was ordered to charge and the Sixth Virginia (Major Flournoy) was next ordered to charge; Marshall (7th) and Flournoy (6th) report the fight; the 11th Virginia report on p. 764: reached Fairfield and during the engagement was held in reserve; Chew's battery and the strength of about 1,050 are not in these passages", DOC, PART, ['jo_7', 'jo_6', 'lo_res'], search=[s_j])
    r.el('action', '6th US defeated, dismounted in three detachments.', "Jones: the Sixth Virginia was completely routing one of the best United States regiments; Flournoy: the Yankees were soon broken and put to flight; Nolan: the regiment was repulsed from Millerstown and the first squadron under Captain Cram was cut off, Cram captured; Merritt: it engaged a superior force not without success and lost heavily; the three detachments are in none", DOC, PART, ['jo_184', 'fl_6', 'no_3d', 'me_st'])
    r.el('action', 'Union loss 242 (6 killed, 28 wounded, 208 missing); Confederate 34 (8/21/5).', "Union: Nolan, 290 enlisted men and 292 horses killed, wounded and missing, with Lieutenant Balder killed and six officers missing; Jones, 184 prisoners taken; Marshall, the whole number taken about 220; the row has 242 (208 missing). Confederate: Marshall (7th Virginia), 8 killed, 21 wounded, 1 missing; Flournoy (6th Virginia), 3 men and 1 officer killed, 17 men and 2 officers wounded, 5 missing; the row has 34 (8, 21, 5)", DOC, CONF, ['no_loss', 'jo_184', 'ma_220', 'ma_loss', 'fl_loss'], scenario=['A', 'B'], search=[s_h], note="the reports carry values the record's two scenarios do not hold (Nolan's 290 enlisted men, Marshall's 220); the row's Confederate 34 combines the 7th Virginia's 8 killed and 21 wounded with five missing of the 6th; none chosen")
    r.el('plan note', '6th US strength: ~400 (W- FF) vs ~500 mounted (Regular Cavalry blog);', "The strength of the 6th US: about 400 against about 500 mounted; no report read gives either", DOC, X, (), search=[s_h], note="both values are of secondary pages; carried as the plan's two values, none chosen")
    r.el('plan note', '12th Va guarded a Potomac ford; 35th Va Bn detached with Early.', "Jones: the Twelfth Virginia Cavalry having been sent to picket toward Harper's Ferry was left on that duty (a Potomac ford is not named); the 35th Virginia Battalion detached with Early is not read", DOC, PART, ['jo_ctr'], search=[s_j], note="Jones's sentence on the 12th Virginia is in the passage before the one cited; its quotation was not cut")
    r.el('plan note', 'Hour not found; Wikipedia says it occurred during the assault.', "The hour is not found in the reports (Jones, Marshall, Flournoy, Nolan, Merritt); that the fight occurred during the assault on the Union center is the plan's statement of a lead", DOC, PART, ['ma_1am', 'no_3d'], note="the reports place the fight on Jul 3 without an hour")
    return r


def T3_120():
    r = R('T3-120', tags='HN; W-CAVD3')
    r.cite_re('pr_loss', 1, r"Our loss on this occasion was 12 killed, 20 wounded \(2 of whom have since died\), and 35 missing", expect='R365')
    r.cite_re('ri_loss', 1, r"The brigade lost in this action.{1,3} Commissioned officers, 3 killed, 4 wounded, and 2 missing; enlisted men, 17 killed, 26 wounded, and 55 missing", expect='R362')
    r.cite_re('cp_loss', 1, r"The casualties of the regiment were 5 killed and 4 wounded", expect='R367')
    r.cite_re('da_loss', 1, r"Casualties, 1 killed, 5 wounded, 16 missing; total, 22", expect='R364')
    r.cite_file('fox_vt', FOX, ['Farnsworth was killed, and the regiment lost 13 killed, 25 wounded, and 27 missing'], 'FOX-1889', FOXW, '146', 'the page number "146" printed in the running text after the passage', evidence_class=SEC)
    s_w = r.look_lib("the First West Virginia's loss of 21 killed, 34 wounded and 43 captured (98) at Gettysburg", r"(First|1st)\s+West\s+Virginia.{0,300}(21|twenty-one)\s+killed.{0,100}(34|thirty-four)\s+wounded|98\s+(casualties|men).{0,100}(First|1st)\s+West\s+Virginia", read=RD.get('120w'))
    s_m = r.look_lib("the Medal of Honor of Wells of the First Vermont and the strength of Farnsworth's brigade (about 1,900)", r"Wells.{0,200}Medal\s+of\s+Honor|Medal\s+of\s+Honor.{0,200}Wells|Farnsworth.{0,200}(1,9\d\d|nineteen\s+hundred)", read=RD.get('120m'))
    r.el('time', 'Jul 3 afternoon (totals)', "The reports give the charge at 3 p. m. (Capehart), 5 p. m. (Preston, Darlington) and 5.30 p. m. (Kilpatrick) (carried in row T3-109)", DOC, PART, ['pr_loss'], note="afternoon is within every value of row T3-109")
    r.el('place', 'South Cavalry Field', "The ground of the charge is described in the reports of Kilpatrick, Preston and Capehart (row T3-109); the name South Cavalry Field is not in them", DOC, PART, ['cp_loss'])
    r.el('unit', 'Farnsworth’s brigade (~1,900)', "Richmond: the brigade of First West Virginia, First Vermont, Eighteenth Pennsylvania, Fifth New York and Battery E, Fourth U. S.; Kilpatrick gives the division at 3,500; the brigade strength of about 1,900 is in no report read", DOC, PART, ['ri_loss'], search=[s_m])
    r.el('action', '1st W.Va: 21 killed, 34 wounded, 43 captured (98 casualties on ~400);', "Capehart: the casualties of the regiment were 5 killed and 4 wounded; the row's 21, 34 and 43 are in no report read", DOC, CONF, ['cp_loss'], scenario=['A', 'B'], search=[s_w], note="the regimental report (5 and 4) against the row's secondary figures (98)")
    r.el('action', '1st Vt: 13 killed, 25 wounded, 27 missing (65);', "Preston: our loss on this occasion was 12 killed, 20 wounded (2 of whom have since died) and 35 missing; Fox (1889): the regiment lost 13 killed, 25 wounded and 27 missing", DOC, CONF, ['pr_loss', 'd_fox_vt'], scenario=['A', 'B'], note="the row's 13, 25 and 27 are Fox's figures (a compilation); Preston's report has 12, 20 and 35 (67)")
    r.el('action', '18th PA and 5th NY: 20 combined.', "Darlington: the Eighteenth Pennsylvania's casualties were 1 killed, 5 wounded, 16 missing, total 22; the Fifth New York's loss is not read", DOC, CONF, ['da_loss'], scenario=['A', 'B'], note="22 for the 18th Pennsylvania alone, against the row's 20 combined")
    r.el('action', 'Wells later receives the Medal of Honor.', "Wells of the First Vermont later receives the Medal of Honor", DOC, X, (), search=[s_m], note="awards are outside the reports of 1863; the editor's notes of vol. 27 add medals of other soldiers only")
    r.el('plan note', '1st W.Va casualty count 98 consistent with 21+34+43.', "The arithmetic: 21 + 34 + 43 = 98", PROC, 'computed', (), note="the sum is correct; the figures themselves are in no report read")
    return r


def T3_121():
    r = R('T3-121', tags='NPS-H5; W-PC; ABT-G')
    r.cite_re('le_rl', 2, r"The troops were rallied and reformed, but the enemy did not pursue", expect='R426')
    r.cite_file('bl_lee', 'tmp/library/ws9/prior/BL-3__battlesleadersof03cent_djvu.txt', ['General Lee came up as our troops were falling back and encouraged them as well as he could', 'It was all my fault ; get together, and let us do the best we can toward saving that which is left us'], 'BL-3', "James Longstreet, Lee's Right Wing at Gettysburg, in Battles and Leaders of the Civil War, vol. 3 (New York 1888)", '347', 'the page numbers printed in the text: the passage follows the number 347 and precedes 348', author='Longstreet', evidence_class=MEM)
    r.cite_file('hb9_lee', 'tmp/library/web/nps/NPS-HB9-1954/NPS-HB9-1954.txt', ['Lee, who had watched anxiously from Spangler', 'now rode out to meet his men', 'he said to General Wilcox who had brought off his command after heavy losses'], 'NPS-HB9-1954', 'F. Tilberg, Gettysburg National Military Park, National Park Service Historical Handbook No. 9 (Washington 1954)', '30', 'the number 30 printed in the text after the passage and before the marker of the next page', evidence_class='Tier 4 / secondary: modern handbook')
    r.cite_file('fr_pk', 'tmp/library/conflicts/C-005/freeman-relee-v3_djvu.txt', ['A little way off Lee saw Pickett', 'General Lee, I have no division now, Armistead is down, Garnett is down, and Kemper is mortally wounded', 'this has been my fight and upon my shoulders rests the blame'], 'FREEMAN-LEE-V3', 'D. S. Freeman, R. E. Lee: A Biography, vol. 3 (New York, Scribner, copyright 1935)', '128', 'the page numbers printed in the text: the passage follows the number 128 and precedes 129', author='Freeman', evidence_class='Tier 4 / secondary: modern biography')
    s_r = r.look("Lee's words to Wilcox and Pickett on Jul 3 in the reports of vol. 27", r"(Lee|General\s+Lee).{0,300}(my\s+(own\s+)?fault|no\s+division|rode\s+out\s+to\s+meet)", read=RD.get('121r'))
    r.el('time', 'Jul 3 after the assault', "Lee: the troops were rallied and reformed, but the enemy did not pursue (after the assault; no hour)", DOC, PART, ['le_rl'])
    r.el('place', 'Seminary Ridge', "NPS handbook: Lee watched from Spangler's Woods and rode out to meet his men; Lee's report does not name the place", DOC, PART, ['d_hb9_lee'], note="a modern handbook; Seminary Ridge is not named in the held texts of the rally")
    r.el('unit', 'Lee, Wilcox, Pickett', "Longstreet (1887), Freeman (1935) and the NPS handbook (1954) name Lee, Wilcox and Pickett in the meetings", INF, PART, ['d_bl_lee', 'd_hb9_lee', 'd_fr_pk'], note="memoir and later books; the reports of vol. 27 do not give the meetings")
    r.el('action', 'Lee watches from Spangler’s Woods and rides out to meet his men;', "NPS handbook (1954): Lee, who had watched anxiously from Spangler's Woods, now rode out to meet his men; Longstreet (1887): General Lee came up as our troops were falling back and encouraged them", INF, PART, ['d_hb9_lee', 'd_bl_lee'], search=[s_r], note="a memoir of 1887 (one witness) and a handbook of 1954; no report of 1863 gives it")
    r.el('action', 'tells Wilcox the failure is his own fault;', "NPS handbook: All this has been my fault, he said to General Wilcox; Longstreet: It was all my fault; get together and let us do the best we can", INF, PART, ['d_hb9_lee', 'd_bl_lee'], search=[s_r], note="the words differ between the two texts and neither names the same hearer; Wilcox's own report is silent")
    r.el('action', 'Pickett: ‘I have no division’.', "Freeman (1935): Pickett to Lee, I have no division now, Armistead is down, Garnett is down, and Kemper is mortally wounded; Lee: this has been my fight and upon my shoulders rests the blame", INF, PART, ['d_fr_pk'], search=[s_r], note="a modern biography; Freeman cites other accounts for it")
    r.el('plan note', 'Lee-Pickett meeting disputed.', "The meeting of Lee and Pickett is told by Freeman; the plan says it is disputed; no report of vol. 27 gives it", INF, PART, ['d_fr_pk'], search=[s_r])
    return r


def T3_122():
    r = R('T3-122', tags='W-PC; ABT-PC')
    r.cite_re('rt_pk', 2, r"total Pickett.s division 232 1.{1,2}157 1,499 2,888", expect='R42')
    r.cite_re('ls_pk', 2, r"total 224 1,140 1,499 2,863", expect='R430')
    r.cite_re('wi_204', 2, r"The ca.{0,2}sualties of the brigade on this day amounted to 204 killed, wounded, and missing", expect='R537')
    r.cite_re('la_455', 2, r"The brigade went into action .{0,40}and lost, as shown by the list forwarded a few days since, 455 killed, wounded, and missing", expect='R545')
    s_p = r.look("Pettigrew's loss of about 2,700 (470 killed, 1,893 wounded, 337 captured) and Trimble's two brigades with 885, in the Confederate returns and reports", r"(Pettigrew|Heth).{0,300}(2,7\d\d|1,893)|(Trimble|Lane|Scales).{0,300}\b885\b", read=RD.get('122p'))
    s_t = r.look_lib("the total of the charge of 6,555 (at least 1,123 killed, 4,019 wounded, 3,750 captured) and the Union loss of about 1,500", r"6,555|4,019\s+wounded|3,750\s+(captured|prisoners)", read=RD.get('122t'))
    s_f = r.look("Pickett's field officers lost (26 of 40 or 15) and 11 of 15 regimental commanders (6 killed, 5 wounded)", r"(26|twenty-six)\s+of\s+(his\s+)?(40|forty)\s+field|(11|eleven)\s+of\s+(the\s+)?(15|fifteen)\s+(regimental|colonels)", read=RD.get('122f'))
    r.el('time', 'Jul 3 (totals)', "The totals are of the day of the charge (Jul 3) in the returns of the First Corps", DOC, PART, ['ls_pk'])
    r.cite_re('le_lc', 2, r"main attack being directed against the enemy.s left center", expect='R426')
    r.cite_re('lee_col', 2, r"ordered forward the column of attack, consisting of Pickett.s and Heth.s divisions, in two lines, Pickett on the right", expect='R426')
    r.el('place', 'The charge', "Lee: the main attack being directed against the enemy's left center", DOC, SUP, ['le_lc'])
    r.el('unit', 'Confederate', "Lee: the column of attack consisting of Pickett's and Heth's divisions in two lines, Pickett on the right", DOC, SUP, ['lee_col'])
    r.el('action', 'Pickett 2,655 (498 killed, 643 wounded, 833 wounded and captured, 681 captured);', "Longstreet's addenda: Pickett's three brigades 224 killed, 1,140 wounded, 1,499 missing, total 2,863; the Return of Casualties: Pickett's division 232, 1,157, 1,499, total 2,888; the row's 2,655 and its parts are in neither", DOC, CONF, ['ls_pk', 'rt_pk'], scenario=['A', 'B', 'C'], search=[s_t], note="the OCR of the tables keeps the figures but loses the column heads; the sums of the three brigades (941 + 1,191 + 731) agree with 2,863")
    r.el('action', 'Pettigrew about 2,700 (470 killed, 1,893 wounded, 337 captured);', "Pettigrew's loss of about 2,700", DOC, X, (), search=[s_p], note="the table rows of Heth's division are not legible in the held OCR; the figure is not read")
    r.el('action', 'Trimble’s two brigades 885; Wilcox ~200; Lang ~400;', "Wilcox: the casualties of the brigade on this day amounted to 204 killed, wounded and missing; Lang: the brigade lost 455 killed, wounded and missing; Trimble's two brigades are not read", DOC, PART, ['wi_204', 'la_455'], search=[s_p], note="Lang's 455 against the row's about 400")
    r.gap('action', 'total 6,555 (>=1,123 killed, 4,019 wounded, 3,750 captured per Union sources); Union about 1,500.', 'Total 6,555 (at least 1,123 killed, 4,019 wounded, 3,750 captured, per Union sources); Union about 1,500', search=[s_t], tier=INF, note="the total and the Union figure are not in the reports read")
    r.el('plan note', 'Sums conflict: 2,655+2,700+885 = 6,240 (ABT breakdown); with Wilcox and Lang 6,840; neither is 6,555.', "The arithmetic of the row: 2,655 + 2,700 + 885 = 6,240; with 200 and 400 it is 6,840; neither is 6,555", PROC, 'computed', (), note="the sums are correct; they show the row's figures do not agree among themselves; carried as the three values of the record, none chosen")
    r.gap('plan note', 'Pickett’s field officers: 26 of 40 or 15 (conflict); 11 of 15 regimental commanders casualties (6 killed, 5 wounded).', "Pickett's field officers: 26 of 40 or 15; 11 of 15 regimental commanders were casualties (6 killed, 5 wounded)", search=[s_f], tier=INF)
    return r


def T3_123():
    r = R('T3-123', tags='W-PC; W-PET')
    r.cite_re('lee_298', 2, r"General Barksdale is killed\. Generals Garnett and Armistead are missing, and it is feared that the former is killed and the latter wounded and a prisoner\. Generals Pender and Trimble are wounded in the leg\. General Hood in the arm, and General Heth slightly in the head\. General Kemper, it is feared, is mortally wounded", expect='R426')
    r.cite_re('lee_310', 2, r"Brigadier-Generals Barksdale and \[R\. B\.\] Garnett were killed", expect='R426')
    r.cite_re('lo_gar', 2, r"Brig\. Gen\. R\. B\. Garnett was killed while gallantly leading his brigade in the assault upon the enemy.s position", expect='R430')
    r.cite_re('lee_311', 2, r"Brigadier-Generals Kemper, Armistead, Scales, G\. T\. Anderson, Hampton, J\. .{1,5} Jones, and Jenkins were also wounded\. Brigadier-General Archer was taken prisoner\. General Pettigrew, though wounded at Gettysburg, continued in command until he w.{1,3}as mortally wounded, near Falling Waters", expect='R426')
    r.cite_re('lee_321', 2, r"Major-General Trimble and Brigadier-General Pettigrew were also wounded, the former severely", expect='R426')
    s_k = r.look("Kemper wounded, captured and rescued", r"Kemper.{0,300}(captured|rescued|taken\s+prisoner)|(captured|rescued).{0,200}Kemper", read=RD.get('123k'))
    s_p = r.look_lib("Pettigrew wounded in the hand or the arm on Jul 3 and dying on Jul 17 of an abdominal wound from Falling Waters, and Trimble losing a leg", r"Pettigrew.{0,400}(right\s+hand|hand).{0,300}(Falling\s+Waters|July\s+17)|Trimble.{0,200}(lost|amputat).{0,60}leg", read=RD.get('123p'))
    r.el('time', 'Jul 3 (commanders)', "Lee: the wounds of the generals of the assault are reported of the day of the assault; Pettigrew died after Falling Waters", DOC, PART, ['lee_321'])
    r.cite_re('le_lc', 2, r"main attack being directed against the enemy.s left center", expect='R426')
    r.el('place', 'The charge', "Lee: the main attack being directed against the enemy's left center", DOC, SUP, ['le_lc'])
    r.el('unit', 'Garnett, Kemper, Trimble, Pettigrew', "Lee names Garnett, Kemper, Trimble and Pettigrew among the generals killed or wounded", DOC, SUP, ['lee_298', 'lee_321'])
    r.el('action', 'Garnett killed;', "Lee (report): Brigadier-Generals Barksdale and Garnett were killed; Longstreet: Brig. Gen. R. B. Garnett was killed while gallantly leading his brigade in the assault; Lee's dispatch of Jul 4: missing, and it is feared that he is killed", DOC, SUP, ['lee_310', 'lo_gar', 'lee_298'])
    r.el('action', 'Kemper wounded, captured and rescued;', "Lee (dispatch of Jul 4): General Kemper, it is feared, is mortally wounded; Lee (report): General Kemper dangerously wounded; that he was captured and rescued is in no report read", DOC, PART, ['lee_298', 'lee_311'], search=[s_k])
    r.el('action', 'Trimble loses a leg;', "Lee (dispatch of Jul 4): Generals Pender and Trimble are wounded in the leg; Lee (report): Major-General Trimble severely wounded; that he loses the leg is not in these passages", DOC, PART, ['lee_298', 'lee_321'], search=[s_p], note="the reports say wounded in the leg, not that the leg was lost")
    r.el('action', 'Pettigrew wounded in the hand (arm in another account), dies Jul 17 of an abdominal wound from Falling Waters.', "Lee: General Pettigrew, though wounded at Gettysburg, continued in command until he was mortally wounded near Falling Waters; the place of the first wound (hand or arm), the date Jul 17 and the abdominal wound are not in the report", DOC, PART, ['lee_311', 'lee_321'], search=[s_p], note="the hand and the arm are carried as two readings of the plan, none chosen")
    r.el('plan note', 'Pettigrew wound location: arm vs right hand (W- PET).', "Pettigrew's wound: the arm against the right hand; no report read gives the place", DOC, CONF, ['lee_321'], scenario=['row', 'W-PET'], search=[s_p])
    return r


def T3_124():
    r = R('T3-124', tags='13NY')
    r.cite_re('wh_4', 1, r"at about 4 p\. m\. I received an order from you to go to assist the Second Corps, upon which a very heavy attack was being made\. I immediately reported to General Hancock, who showed me my position", expect='R266')
    r.cite_re('wh_enf', 1, r"upon coming into battery, I found the enemy not more than 400 yards off, marching in heavy column by a flank to attack Pettit.s battery, which was on my right and somewhat in advance of me\. This gave me a fine opportunity to enfilade their column with canister, which threw them into great disorder, and brought them to a halt three times", expect='R266')
    r.cite_re('wh_850', 1, r"Eight hundred and fifty rounds of ammunition were expended", expect='R266')
    r.cite_re('wh_200', 1, r"at about 5\.30 p\. m\. my ammunition became exhausted \(as I had lost 200 rounds in the caissons that broke down\), and you sent another battery to relieve me", expect='R266')
    r.cite_re('wh_ax', 1, r"a shot struck the axle of one of my pieces and broke it, dismounting the piece", expect='R266')
    r.cite_re('wh_loss', 1, r"My loss consisted of 4 men severely wounded, 6 slightly wounded, and 3 missing.{1,4} 13 horses killed", expect='R266')
    r.reuse('hu_repl')
    r.cite_re('hu_fill', 1, r"as soon as the affair was over their places were filled with fresh ones", expect='R028')
    r.el('time', 'Jul 3 afternoon', "Wheeler: at about 4 p. m. I received an order to go to assist the Second Corps, upon which a very heavy attack was being made", DOC, SUP, ['wh_4'])
    r.el('place', 'Cemetery Ridge, field behind', "Wheeler: reported to General Hancock, who showed me my position; the enemy not more than 400 yards off marching in heavy column by a flank to attack Pettit's battery on my right and somewhat in advance; Cemetery Ridge is not named", DOC, PART, ['wh_4', 'wh_enf'])
    r.el('unit', 'II Corps, Wheeler’s 13th NY', "Wheeler: First Lieutenant, commanding the Thirteenth New York battery, sent to assist the Second Corps (his report is addressed to the chief of artillery of the Eleventh Corps)", DOC, SUP, ['wh_4'])
    r.el('action', 'Union reinforcement and counterbattery cleanup;', "Wheeler's battery came to the Second Corps as reinforcement; Hunt: as soon as the affair was over the places of the withdrawn batteries were filled with fresh ones; counterbattery cleanup is in neither", DOC, PART, ['wh_4', 'hu_fill'])
    r.el('action', 'Wheeler’s battery (850 rounds expended over the battle,', "Wheeler: Eight hundred and fifty rounds of ammunition were expended", DOC, SUP, ['wh_850'])
    r.el('action', '200 lost with a broken caisson)', "Wheeler: on Jul 2 at about 5.30 p. m. his ammunition became exhausted as he had lost 200 rounds in the caissons that broke down (plural); on Jul 1 a shot broke the axle of one of his pieces; the lost rounds are of Jul 2, not of Jul 3", DOC, PART, ['wh_200', 'wh_ax'], note="the report says caissons (plural) that broke down; the row says a broken caisson")
    r.el('action', 'enfilades the attack from about 16:00.', "Wheeler: at about 4 p. m. he received the order to go to the Second Corps; coming into battery he found the enemy marching by a flank 400 yards off, enfiladed the column with canister and brought it to a halt three times; the hour of the firing is not stated", DOC, PART, ['wh_4', 'wh_enf'], note="the 16:00 is the hour of the order, not of the fire")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_125():
    r = R('T3-125', tags='ABT-FENCE; SAVAS; NPS- H5')
    r.cite_re('hall_20', 1, r"Twenty battle-flags were captured in a space of 100 yards square", expect='R109')
    r.cite_re('w2_42', 1, r"General Armistead was left, mortally wounded, within my lines, and 42 of the enemy who crossed the fence lay dead", expect='R104')
    r.cite_re('hall_f', 1, r"the crowd.{1,6}for such had become that part of the enemy.s column that had passed the fence.{1,6}threw down their arms and were taken prisoners of war, while the remainder broke and fled in great disorder", expect='R109')
    s_b = r.look_lib("fences splintered and breached by fire and by troops, rails scattered, on the field after the charge, and the breach points", r"(fence|rails?).{0,200}(splinter|torn\s+down|thrown\s+down|scattered|breached).{0,300}(charge|Pickett|Emmitsburg)", read=RD.get('125b'))
    r.gap('time', 'Jul 3 ~16:30 (post-charge state)', 'Jul 3 about 16:30, the state after the charge', search=[s_b], tier=INF, note="an animation state of the plan; no report gives an hour for it")
    r.el('place', 'Emmitsburg Rd and fields', "Hall: the enemy's column that had passed the fence was taken and the remainder broke and fled; the fence and the fields between the ridges; the Emmitsburg road is named in Webb's report of the line crossing it", DOC, PART, ['hall_f'])
    r.gap('action', 'Fences splintered and breached by fire and by troops; rails scattered;', 'Fences splintered and breached by fire and by troops; rails scattered', search=[s_b], tier=INF, note="the reports name the fence the enemy crossed; none describes it splintered or breached")
    r.el('action', 'dead and wounded lie in the fields;', "Webb: General Armistead was left mortally wounded within my lines and 42 of the enemy who crossed the fence lay dead; Hall: the enemy's column that had passed the fence threw down its arms and was taken", DOC, PART, ['w2_42', 'hall_f'], note="the dead and prisoners at the fence are stated; the wounded in the fields are not counted")
    r.el('action', 'about 20 flags at the Union line.', "Hall: Twenty battle-flags were captured in a space of 100 yards square", DOC, SUP, ['hall_20'])
    r.gap('plan note', 'Breach points not documented. Inference from ABT-FENCE and SAVAS.', 'Breach points are not documented; the state is an inference from two modern authors', search=[s_b], tier=INF, note="the plan's own statement")
    r.notclaimed('-', "the plan's empty unit cell")
    return r


ROWS = [T3_119, T3_120, T3_121, T3_122, T3_123, T3_124, T3_125]
