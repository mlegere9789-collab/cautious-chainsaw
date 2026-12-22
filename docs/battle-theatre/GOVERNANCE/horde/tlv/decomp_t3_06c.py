"""T3 series, second lane, batch 6 part c (T3-149 to T3-156): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib, decomp_t3b_lib
from decomp_t3b_lib import *
from decomp_lib import R, SEED

RD = {
    '149h': "3 hits in 3 files, all read: testimony before the Joint Committee on the Conduct of the War (two copies; the morning of the 4th of July a very heavy rain came up; cut as a citation below) and the Medical and Surgical History (a night of the 4th with a very heavy rain, of the Chancellorsville retreat in May, not Jul 4); none gives the hours of either weather page or 1.39 inches",
    '150d': "no hit in the held library",
    '150h': "no hit in the held library",
    '152t': "no hit in the held text",
    '152c': "1 hit, read: Stuart's report of the order of the commanding general to advance (the Confederate cavalry's advance of June), not Meade's cavalry orders",
    '153k': "1 hit, read: the National Park Service environmental assessment of the Klingel property (two fences replaced), a modern text with no return of the family on Jul 4",
    '153o': "no hit in the held text of vol. 27",
    '154f': "8 hits, all read: the Itinerary (Buford's brigades to near Fairfield and the Sixth Corps to Fairfield on Jul 5, McIntosh's brigade at Fairfield), Buford's dispatch of an earlier day (Millersburg or Fairfield), and a Confederate report that Kilpatrick's force had gone toward Boonsborough; none has Kilpatrick's division reaching Fairfield on Jul 4",
    '155d': "no hit in the held text",
    '155r': "2 hits, both read: Lee's report (the wounded and prisoners compelled to await at Williamsport the construction of boats, the pontoon bridge left at Falling Waters partially destroyed; the army covering the Potomac from Williamsport to Falling Waters); neither dates the destruction or the rebuilding",
    '156c': "no hit in the held text",
    '156w': "1 hit, read: the order of Jul 4 to the Sixth Corps to be ready at 4.30 a. m. to-morrow to cover Warren's reconnaissance (cited above); no passage has the reconnaissance carried out on Jul 4",
}
BL3 = 'tmp/library/misc/battlesleadersof03cent_djvu.txt'
BL3W = 'Battles and Leaders of the Civil War, vol. 3 (New York 1888): J. D. Imboden, The Confederate Retreat from Gettysburg'
BL3B = 'running heads of the scan ("THE CONFEDERATE RETREAT FROM GETTYSBURG" with the page number); the page was not read on the page image'


def imb(r, key, pieces, page):
    return r.cite_file(key, BL3, pieces, 'BL3-IMBODEN-1888', BL3W, str(page), BL3B, author='J. D. Imboden', evidence_class=MEM)


def T3_149():
    r = R('T3-149', tags='STRAT-MET; TF-WX; AMS; W-RET; BOSTON-GLOBE')
    r.cite_re('ba_rain', 1, r"July 4\. .{1,3} Picket skirmishing was kept up all day, with very few casualties\. Rain fell nearly all day", expect='R046')
    r.cite_re('me_rain', 1, r"The enemy retired, under cover of the night and heavy rain, in the direction of Fairfield and Cashtown", expect='R006')
    r.cite_re('le_rain', 2, r"A heavy rain continued throughout the night, and so much impeded its progress", expect='R426')
    imb(r, 'i_noon', ['Shortly after noon of the 4th the very windows of heaven seemed to have opened. The rain fell in blinding sheets'], 423)
    r.cite_file('bf_rain', 'tmp/library/conflicts/C-012/jccw-1865_djvu.txt', ['On the morning of the 4th of July a very heavy rain came up. We were almost drowned out at headquarters'], 'JCCW-1865', "Report of the Joint Committee on the Conduct of the War, 38th Congress, 2d session (Washington 1865), testimony of Major General Daniel Butterfield, Washington, March 25, 1864", '(page not determined)', 'the printed page was not determined in the held text', author='Butterfield', evidence_class='Tier 3: sworn testimony of 1864 (one witness, carried at inferred)')
    s_h = r.look_lib("the hours of the rain of Jul 4 (showers from 06:00 to noon, heavier 13:00 to 14:00, very heavy from 21:00, or showers at 06:00, 14:15 to 16:00 and 04:00 of Jul 5) and the total of 1.39 inches", r"(July\s+4|4th).{0,300}(06:00|6:00\s+a\.m\.|14:15|2:15\s+p\.m\.|very\s+heavy).{0,200}rain|1\.39\s+inch(es)?", read=RD.get('149h'))
    s_p = r.look_lib("Plum Run overrunning its banks with wounded in low ground reported drowned, and the powder misfiring and the mud immobilizing the artillery (Boston Globe)", r"Plum\s+Run.{0,300}(overran|overflow|flood|drown).{0,200}|(drown).{0,200}Plum\s+Run|powder.{0,100}(misfire|damp).{0,200}(mud|rain).{0,200}(artillery)", read=RD.get('149p'))
    r.el('time', 'Jul 4 06:00 onward', "Batchelder: Jul 4, picket skirmishing was kept up all day, rain fell nearly all day; Imboden: shortly after noon of the 4th the rain fell in blinding sheets; the hours of the row are of two weather pages", DOC, PART, ['ba_rain', 'i_noon'], note="the reports give rain all day or after noon; no hour of 06:00")
    r.el('place', 'Gettysburg', "Batchelder's regiment at Gettysburg; Imboden at Cashtown on the road to Gettysburg", DOC, PART, ['ba_rain', 'i_noon'])
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Rain: showers from 06:00 to noon, heavier 13:00- 14:00, very heavy from 21:00 (Strategypage) or showers 06:00, 14:15- 16:00 and 04:00 Jul 5 (TeachersFirst); 1.39 in total;', "Batchelder: rain fell nearly all day on Jul 4; Meade: the enemy retired under cover of the night and heavy rain; Lee: a heavy rain continued throughout the night; the two sets of hours and the 1.39 inches are in no held text", DOC, CONF, ['ba_rain', 'me_rain', 'le_rain'], scenario=['A', 'B'], search=[s_h], note="the reports give rain all day and heavy rain in the night; the two weather pages' hours are carried as the record's two scenarios, none chosen")
    r.el('action', 'temperature 69-72- 70 F.', "The temperature of 69 to 72 to 70 F on Jul 4", DOC, X, (), search=[s_h], note="no held text states the readings")
    r.el('action', 'Plum Run overruns its banks; some wounded in low ground reportedly drown.', "Plum Run overruns its banks; some wounded in low ground reportedly drown", DOC, X, (), search=[s_p])
    r.el('action', 'Wikipedia: torrential rain begins Jul 4.', "Imboden (memoir, one witness): shortly after noon of the 4th the rain fell in blinding sheets; Butterfield (testimony of 1864): on the morning of the 4th of July a very heavy rain came up", INF, PART, ['i_noon', 'd_bf_rain'], note="Imboden and Butterfield differ by hours (the morning, shortly after noon); the plan names Wikipedia, a lead")
    r.el('plan note', 'Timing conflict between the two weather sources, same total. Treat Jul 4 as wet all day, heaviest afternoon-to-night.', "The reports agree that Jul 4 was wet all day and heaviest from the afternoon into the night (Batchelder, Imboden, Meade, Lee)", DOC, PART, ['ba_rain', 'i_noon', 'le_rain'], note="a conclusion that the reports support; the timing conflict of the two weather pages is carried")
    r.el('plan note', 'Rain made powder misfire and mud immobilized artillery (Boston Globe, secondary).', "Rain made powder misfire and mud immobilized artillery", DOC, X, (), search=[s_p], note="a newspaper of today, a secondary page; no held text states it")
    return r


def T3_150():
    r = R('T3-150', tags='W-GNC; W-BG; W-CL; HN- AFTER; NPS-ESSAY')
    r.cite_re('me_117', 1, r"July 5 and 6 were employed in succoring the wounded and burying the dead", expect='R006')
    r.cite_re('ha_16', 1, r"The days of the 5th and 6th were employed by General Meade in succoring the wounded and burying the dead left on the battle-field", expect='R001')
    s_d = r.look_lib("about 8,900 dead on the field, about 8,000 killed outright, or more than 3,100 Union and 4,700 Confederate battle deaths", r"(8,900|8,000)\s+(dead|killed|bodies)|(3,100|3,155).{0,100}(4,700|2,592).{0,50}(killed|dead)", read=RD.get('150d'))
    s_h = r.look_lib("3,000 to 5,000 horses burned with kerosene where possible", r"(horses?).{0,200}(burn|kerosene|coal\s+oil).{0,200}(3,000|5,000|three\s+thousand)|(3,000|5,000).{0,100}horses.{0,200}(burn)", read=RD.get('150h'))
    r.el('time', 'Jul 4 morning', "Meade: July 5 and 6 were employed in succoring the wounded and burying the dead; Halleck: the days of the 5th and 6th were employed in succoring the wounded and burying the dead left on the battle-field", DOC, PART, ['me_117', 'ha_16'], note="the reports give Jul 5 and 6 for the burying, not the morning of Jul 4")
    r.el('place', 'Battlefield', "Halleck: the dead left on the battle-field", DOC, SUP, ['ha_16'])
    r.el('unit', 'Townspeople, farmers, details', "Meade: details burying the dead on Jul 5 and 6; the townspeople and farmers are not named", DOC, PART, ['me_117'])
    r.el('action', 'About 8,900 dead remain on the field;', "About 8,900 dead remain on the field", DOC, CONF, [], scenario=['A', 'B', 'C'], search=[s_d], note="8,000 (W-BG), 8,900 (W-GNC) and 3,100 + 4,700 (W-CL) are carried; the record's C-046 range (Union 3,155 to 5,291, Confederate 2,592 to 7,000) is not edited here; no default")
    r.el('action', 'townspeople and farmers bury some. Field dead are in shallow graves where they fell or in trenches with headboards where known;', "Meade and Halleck: the dead were buried on Jul 5 and 6; shallow graves, trenches and headboards are in no report read", DOC, PART, ['me_117', 'ha_16'])
    r.el('action', 'horses (3,000-5,000 animals) are burned with kerosene where possible.', "Horses of 3,000 to 5,000 animals are burned with kerosene where possible", DOC, X, (), search=[s_h], note="no held text gives the number of horses or the burning with kerosene")
    r.el('plan note', 'Dead-count conflict: about 8,000 killed outright (W- BG) vs 8,900 on the field (W-GNC) vs more than 3,100 Union and 4,700 Confederate battle deaths (W-CL). Horse carcasses burned: over 3,000 (W- BG); 3,000-5,000 killed.', "The dead-count conflict of the three values and the horse counts of over 3,000 and 3,000 to 5,000; none is in the reports read", DOC, CONF, [], scenario=['A', 'B', 'C'], search=[s_d, s_h], note="carried, none chosen")
    return r


def T3_151():
    r = R('T3-151', tags='HN-SPANG; HN-AFTER')
    r.cite_re('le_106', 1, r"One hundred and six medical officers were left behind when the army left", expect='R016')
    s_k = r.look_lib("Corporal Kiefer with a lantern at night, red flags on the houses, Dr. Harry McAbee with about 1,000 men and three assistants, perhaps 35 able to operate", r"(McAbee|Kiefer).{0,400}(lantern|1,000|assistants)|(red\s+flags?).{0,200}(houses?|hospital)|(thirty-five|35)\s+(of\s+them\s+)?(could|able\s+to)\s+operate", read=RD.get('151k'))
    s_r = r.look_lib("cold constant rain on the exposed wounded against the barn and in the orchard of the Spangler farm", r"(wounded).{0,200}(exposed|open).{0,200}(rain).{0,200}(barn|orchard)|(rain).{0,200}(wounded).{0,200}(barn).{0,100}(orchard)", read=RD.get('151r'))
    r.el('time', 'Jul 4 morning-day', "Letterman: one hundred and six medical officers were left behind when the army left (on or after Jul 4)", DOC, PART, ['le_106'])
    r.el('place', 'Gettysburg town; Spangler farm; Weikert farm', "Letterman's report speaks of the hospitals of the corps; the town, the Spangler farm and the Weikert farm are not named in the passage", DOC, PART, ['le_106'], search=[s_k])
    r.el('unit', 'Wounded in the open; Cpl. Kiefer (lantern, night); surgeons', "Letterman: medical officers left with the wounded; Corporal Kiefer is in no held text", DOC, PART, ['le_106'], search=[s_k])
    r.el('action', 'Cold, constant rain on exposed wounded against the barn and in the orchard; churches fill; houses are marked with red flags;', "Cold, constant rain on exposed wounded against the barn and in the orchard; churches fill; houses are marked with red flags", DOC, X, (), search=[s_r, s_k], note="Batchelder, Imboden, Meade, Butterfield and Lee have the rain of Jul 4 (row T3-149); the wounded, the barn and the flags are in no report read")
    r.el('action', 'of 106 medical officers left perhaps 35 could operate;', "Letterman: one hundred and six medical officers were left behind when the army left; no more could be left; that perhaps 35 could operate is not in the passage", DOC, PART, ['le_106'], search=[s_k])
    r.el('action', 'Dr. Harry McAbee had about 1,000 men with three assistants.', "Dr. Harry McAbee had about 1,000 men with three assistants", DOC, X, (), search=[s_k])
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_152():
    r = R('T3-152', tags='W-BG; W-PC')
    r.cite_re('le_prop', 3, r"I respectfully propose that an exchange be made at once", expect='D1061')
    r.cite_re('me_acc', 3, r"it is not in my power to accede to the proposed arrangement", expect='D1061')
    r.cite_re('me_dec', 1, r"A proposition made by General Lee, under flag of truce, to exchange prisoners, was declined by me", expect='R006')
    s_t = r.look("an informal truce of Jul 4 and Meade's orders to the cavalry to Lee's rear", r"(informal|tacit)\s+truce|(truce).{0,200}(July\s+4|4th)", read=RD.get('152t'))
    s_c = r.look("Meade ordering the cavalry to Lee's rear on Jul 4", r"(Meade|commanding\s+general).{0,200}(cavalry).{0,200}(rear|flank).{0,200}(Lee|enemy|retreat)", read=RD.get('152c'))
    r.el('time', 'Jul 4 morning', "Lee's proposal is dated Jul 4 (the dispatch printed in part 3 carries the hour); Meade's postscript to the dispatch of Jul 4, 7 a. m., has the proposal declined", DOC, PART, ['le_prop', 'me_dec'], note="the plan's own words: hour not given")
    r.el('place', 'Gettysburg', "Lee to Meade: the hour and point between the lines of the armies where such an exchange can be made", DOC, PART, ['le_prop'])
    r.el('unit', 'Meade', "Meade: a proposition made by General Lee, under flag of truce, to exchange prisoners, was declined by me", DOC, SUP, ['me_dec'])
    r.el('action', 'Informal truce;', "An informal truce of Jul 4", DOC, X, (), search=[s_t], note="no truce is stated; the proposal was made under a flag of truce")
    r.el('action', 'Meade orders cavalry to Lee’s rear', "Meade orders the cavalry to Lee's rear", DOC, PART, ['me_dec'], search=[s_c], note="the cavalry orders are of the Cavalry Corps headquarters (row T3-154); Meade's own order is not read here")
    r.el('action', 'and rejects Lee’s prisoner-exchange proposal.', "Lee: I respectfully propose that an exchange be made at once; Meade: the proposition was declined by me", DOC, SUP, ['le_prop', 'me_dec'])
    r.el('plan note', 'Hour not given.', "The hour of the exchange proposal and its refusal is not given in the row", DOC, PART, ['le_prop'], note="the plan's own words")
    return r


def T3_153():
    r = R('T3-153', tags='SS-KLINGLE; ABT-CIV')
    s_k = r.look_lib("the Klingel family returning on Jul 4 to find the crops destroyed and all fences missing, the Sherfy family returning on Jul 6 and Tillie Pierce on Jul 7", r"Kling[el]{1,2}.{0,400}(return|crops|fences)|(return).{0,200}Kling[el]{1,2}", read=RD.get('153k'))
    s_o = r.look("the Klingle farm in the Official Records", r"Klingle|Klingel", read=RD.get('153o'))
    r.gap('time', 'Jul 4 morning-day', 'Jul 4 morning to day', search=[s_k, s_o], tier=INF)
    r.gap('place', 'Klingle farm, Emmitsburg Rd', 'The Klingle farm on the Emmitsburg road', search=[s_k, s_o], tier=INF)
    r.gap('unit', 'Klingel family; Confederates leaving town', 'The Klingel family and the Confederates leaving the town', search=[s_k, s_o], tier=INF)
    r.gap('action', 'The family returns on Jul 4 to find crops destroyed and all fences missing; the Confederate army begins leaving town.', 'The family returns on Jul 4 to find the crops destroyed and all the fences missing; the Confederate army begins leaving the town', search=[s_k, s_o], tier=INF, note="rests on a Stone Sentinels page; Lee has the trains ordered off on Jul 4 and the army moving at dark (rows T3-158 and T3-162)")
    r.gap('plan note', 'Return date: Jul 4 per Stone Sentinels; Sherfy family returns Jul 6; Tillie Pierce Jul 7.', 'The return date of Jul 4 per Stone Sentinels; the Sherfy family returns on Jul 6; Tillie Pierce on Jul 7', search=[s_k], tier=INF)
    return r


def T3_154():
    r = R('T3-154', tags='W-MP; W-RET')
    r.cite_re('cp_10', 1, r"At 10 o.clock we moved down the enemy.s left to Emmitsburg; thence up through a mountain gap to Monterey Springs", expect='R367')
    r.cite_re('ki_ord', 1, r"On the morning of the 4th, I received orders from headquarters Cavalry Corps to move with my division to Emmitsburg, where I would find Colonel Huey.s brigade", expect='R359')
    r.cite_re('ki_mp', 1, r"Ewell.s large train was entirely destroyed, save eight forges, thirty wagons, and a few ambulances", expect='R359')
    s_f = r.look("Kilpatrick's division reaching Fairfield on Jul 4 or 5", r"Kilpatrick.{0,300}Fairfield|Fairfield.{0,300}Kilpatrick", read=RD.get('154f'))
    r.el('time', 'Jul 4 10:00', "Capehart (First West Virginia, Kilpatrick's division): at 10 o'clock we moved down the enemy's left to Emmitsburg", DOC, SUP, ['cp_10'])
    r.el('place', 'Gettysburg area', "Capehart: the command moved down the enemy's left to Emmitsburg; thence up through a mountain gap to Monterey Springs", DOC, PART, ['cp_10'])
    r.el('unit', 'Kilpatrick', "Capehart's regiment belongs to Kilpatrick's division, whose route is given in the passage", DOC, PART, ['cp_10'])
    r.el('action', 'Moves out in pursuit;', "Capehart: at 10 o'clock we moved down the enemy's left to Emmitsburg; Kilpatrick: on the morning of the 4th I received orders from headquarters Cavalry Corps to move with my division to Emmitsburg, where I would find Colonel Huey's brigade", DOC, SUP, ['cp_10', 'ki_ord'])
    r.el('action', 'later reaches Fairfield.', "Kilpatrick's division reaches Fairfield", DOC, CONF, ['cp_10'], scenario=['A', 'B'], search=[s_f], note="the reports have Emmitsburg and Monterey Pass; the Fairfield Gap action was a separate action; carried both, none chosen")
    r.notclaimed('-', "the plan's empty note cell")
    return r


def T3_155():
    r = R('T3-155', tags='W-RET; W-WMP')
    r.cite_re('me_pont', 1, r"pushed a cavalry force to Williamsport and Falling Waters, where they destroyed the enemy.s pontoon bridge and captured its guard", expect='R006')
    s_d = r.look("the date of French's destruction of the pontoon bridge at Falling Waters", r"(French|Harper.s\s+Ferry).{0,300}(Falling\s+Waters).{0,200}(pontoon).{0,200}(July\s+\d|\d+(st|d|th)\s+(inst|of\s+July))", read=RD.get('155d'))
    s_r = r.look("the rebuilding of Lee's bridge at Falling Waters before Jul 13", r"(Falling\s+Waters).{0,300}(bridge).{0,200}(rebuilt|completed|new\s+boats)", read=RD.get('155r'))
    r.cite_re('le_pb', 2, r"the pontoon bridge left at Falling Waters had been partially destroyed", expect='R426')
    r.el('time', 'Jul 4 (hour not given)', "Meade and Lee do not date the destruction; Lee has the army's wounded and prisoners awaiting at Williamsport the construction of boats because the bridge left at Falling Waters had been partially destroyed", DOC, PART, ['le_pb'], search=[s_d], note="the row's Jul 4 is not stated in either report; no hour")
    r.el('place', 'Falling Waters', "Meade: a cavalry force pushed to Williamsport and Falling Waters, where they destroyed the enemy's pontoon bridge and captured its guard", DOC, SUP, ['me_pont'])
    r.el('unit', 'French’s cavalry from Harpers Ferry', "Meade: Major-General French had pushed a cavalry force to Williamsport and Falling Waters", DOC, SUP, ['me_pont'], note="Meade does not say the force came from Harper's Ferry in this sentence")
    r.el('action', 'Destroys Lee’s pontoon bridge.', "Meade: they destroyed the enemy's pontoon bridge and captured its guard; Lee: the pontoon bridge left at Falling Waters had been partially destroyed", DOC, CONF, ['me_pont', 'le_pb'], scenario=['row', 'Lee'], note="destroyed (Meade) against partially destroyed (Lee); carried both, none chosen")
    r.el('plan note', 'Hour not found.', "The hour is not found", DOC, X, (), search=[s_d], note="the plan's own words")
    r.el('plan note', 'Rebuilding of the bridge before Jul 13: not in the notes (gap).', "The rebuilding of the bridge before Jul 13", DOC, X, (), search=[s_r], note="the plan's own statement; Lee's report is read in other rows and says partially destroyed")
    return r


def T3_156():
    r = R('T3-156', tags='W-GC')
    r.cite_re('me_830', 3, r"The enemy has withdrawn form his positions occupied for attack\. I am not yet sufficiently informed of the nature of his movement\. He was repulsed yesterday in his attack upon me", expect='D1062')
    r.cite_re('bu_130', 3, r"This morning the enemy has withdrawn his left, and taken a position in the.{1,3} rear of Gettysburg, fortifying the roads via Fairfield and Cashtown\. This army is resting from its recent severe conflict and rapid marches", expect='D1064')
    r.cite_re('or_517', 3, r"The major-general commanding directs that you hold your corps in readiness to cover a reconnaissance by Brigadier-General Warren, such portions of it to be used as may be necessary, the object of the reconnaissance being to find out the position and movements of the enemy\. Be ready at 4\. ?30 a\. m\. to-morrow", expect='D1070')
    s_c = r.look("Meade's circular and truce terms of Jul 4 in the dispatches", r"(circular).{0,300}(truce|flag\s+of\s+truce|exchange)", read=RD.get('156c'))
    s_w = r.look("a reconnaissance of Warren carried out on Jul 4", r"Warren.{0,300}(reconnoi|reconnaiss).{0,300}(July\s+4|4th)", read=RD.get('156w'))
    r.el('time', 'Jul 4 day', "Meade, 8.30 a. m. of Jul 4: the enemy has withdrawn from his positions occupied for attack; Butterfield, 1.30 p. m.: this morning the enemy has withdrawn his left and taken a position in the rear of Gettysburg", DOC, SUP, ['me_830', 'bu_130'])
    r.el('place', 'Gettysburg', "Butterfield: the enemy took a position in the rear of Gettysburg, fortifying the roads via Fairfield and Cashtown", DOC, SUP, ['bu_130'])
    r.el('unit', 'Maj. Gen. Meade; Lee’s army remains on Seminary Ridge', "Meade: the enemy has withdrawn from his positions occupied for attack; Butterfield: the enemy withdrew his left and fortified the roads in the rear of Gettysburg; Seminary Ridge is not named", DOC, PART, ['me_830', 'bu_130'])
    r.el('action', 'Meade holds position;', "Butterfield: this army is resting from its recent severe conflict and rapid marches, getting up supplies and ammunition", DOC, SUP, ['bu_130'])
    r.el('action', 'Warren probes;', "The order to the Sixth Corps of Jul 4: be ready at 4.30 a. m. to-morrow to cover a reconnaissance by Brigadier-General Warren; the row has the probe on Jul 4", DOC, CONF, ['or_517'], scenario=['A', 'B'], search=[s_w], note="the probe was ordered for Jul 5 at 4.30 a. m. and was not carried out on Jul 4 (record); carried both, none chosen")
    r.el('action', 'Meade’s circular and truce terms not detailed.', "Meade's circular and the truce terms are not detailed in the dispatches read", DOC, X, (), search=[s_c], note="the plan's own statement of the gap")
    r.notclaimed('Source: Meade OR report and circular; Warren.', "the plan's list of where to look; not a claim of this row")
    return r


ROWS = [T3_149, T3_150, T3_151, T3_152, T3_153, T3_154, T3_155, T3_156]
