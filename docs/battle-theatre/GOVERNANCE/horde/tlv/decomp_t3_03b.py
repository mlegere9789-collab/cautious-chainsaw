"""T3 series, batch 3 part b (T3-075 to T3-078): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T3_075():
    r = R('T3-075', tags='W-PC; NPS-H2; HUNT; ABT-ART; STRATEGY-GUNS; HN-THUNDER; HISNOW')
    r.cite_re('ne_120', 1, r"Near 1 p\. m\. the enemy opened with about one hundred and twenty guns upon the position of the army, and kept up an incessant fire for a long period", expect='R030')
    r.cite_re('me_150', 1, r"The enemy opened at 1 p\. m\. from abo.{1,3}t 150 guns, concentrated upon my left and center, continuing without intermission for about three hours", expect='R006')
    r.cite_re('mg_140', 1, r"At about 12\.30 o.clock the enemy opened a terrific fire upon our lines with at least one hundred and forty guns", expect='R318')
    r.cite_re('pe_150', 2, r"at length, about 1 p\. m\., on the concerted signal, our guns in position, nearly one hundred and fifty, opened fire along the entire line from right to left", expect='R428')
    r.cite_re('es_sig', 2, r"en 1 and 2 p\. m\. you ordered me to give the signal for opening along the entire .{1,3}line\. Two g.{1,4}s in quick succession were fired from Captain Miller.s battery", expect='R466')
    s_t = r.look("the Confederate totals 159, 164, 170 and 179, the reasoned range 142-155, about 80 guns that did not fire, and Law's 300 on both ridges", r"(159|164|179|142)\s+guns|(80|eighty)\s+(guns|pieces).{0,100}(did\s+not\s+fire|silent)", read=None)
    r.el('time', 'Jul 3 ~13:00 (13:00-14:00 per Eshleman)', "Newton: near 1 p. m.; Meade: at 1 p. m.; Pendleton: about 1 p. m. on the concerted signal; McGilvery: at about 12.30; Eshleman: between 1 and 2 p. m. you ordered me to give the signal", DOC, CONF, ['ne_120', 'me_150', 'pe_150', 'mg_140', 'es_sig'], scenario=['A', 'B'],
         note="about 12:30 (McGilvery), about 13:00 (Newton, Meade, Pendleton) and between 13:00 and 14:00 (Eshleman); carried as the record's two readings, none chosen")
    r.el('place', 'Confederate line, Peach Orchard north along Emmitsburg Rd, ~2 mi', "Pendleton: our guns in position opened fire along the entire line from right to left", DOC, PART, ['pe_150'], note='the extent of two miles and the road are not in the passage')
    r.el('unit', 'Alexander (signal control); Confederate artillery generally', "Eshleman: you ordered me to give the signal for opening along the entire line (Alexander, row T3-076); Pendleton: our guns in position", DOC, PART, ['es_sig', 'pe_150'], note="the order is addressed to Eshleman by his superior; Alexander is named in other passages")
    r.el('action', 'Cannonade opens.', "Pendleton: about 1 p. m., on the concerted signal, our guns opened fire along the entire line; Newton: the enemy opened", DOC, SUP, ['pe_150', 'ne_120'])
    r.el('count', 'Total guns: 150-170 per most; over 150 (Coddington); 159 (Eicher et al.); 164 (Trudeau); over 160 (Symonds); about 170 (Clark; Pfanz); 130-140 in line (de Trobriand); about 140 (NPS handbook); Hunt 100-120 bearing, quoting a newspaper figure of 115 (60 Longstreet, 55 Hill); 138-179 range, Pendleton nearly 150, Alexander’s 179 included ~two dozen howitzers held back; at least 142 shown to have fired; reasoned 142-155 (STRATEGY-GUNS).',
         "The reports of 1863 give about 120 guns (Newton), at least 140 (McGilvery), about 150 (Meade) and nearly 150 (Pendleton); the secondary totals of 159, 164, 170 and 179 and the reasoned 142 to 155 are in no held report", DOC, CONF, ['ne_120', 'mg_140', 'me_150', 'pe_150'], scenario=['A', 'B'], search=[s_t],
         note="a range of values in the reports and in the secondary literature, carried as a range; no default; the animation figure of the plan is an inference")
    r.gap('count', 'About 80 ANV guns did not fire. Law claimed 300 on both ridges.', 'About 80 guns of the Army of Northern Virginia did not fire; Law claimed 300 guns on both ridges', search=[s_t], tier=INF)
    r.el('plan note', 'Gun-count range 115-179; animation default 142-155 firing (inferred), with the full range carried in the register.', "The count is a range; the animation default of 142 to 155 firing is the plan's inference", INF, CONF, ['ne_120', 'mg_140', 'me_150', 'pe_150'], scenario=['A', 'B'], note="the choice of a default is the owner's decision; it is not made here")
    return r


def T3_076():
    r = R('T3-076', tags='ESH; CABELL')
    r.el('time', 'Jul 3 ~13:00', 'Cabell: the fire of the artillery was opened about 1 p. m.; Eshleman: between 1 and 2 p. m. you ordered me to give the signal', DOC, SUP, ['c6', 'c7'])
    r.el('place', 'Peach Orchard plateau, main line ~100 yd left of the Peach Orchard', "Eshleman: about 100 yards to the left of the peach orchard, on the immediate left of Captain Taylor", base=1)
    r.el('unit', 'Eshleman’s battalion (8 Napoleons plus 2 howitzers: Miller, Norcom/Battles, Richardson, Apps’s howitzers);', "Eshleman: eight Napoleon guns and two howitzers; Norcom and Battles on Miller's left, Richardson on Norcom's left, the two howitzers under Lieutenant Apps held in reserve", base=2)
    r.el('unit', 'Dearing on the left; five guns of Cabell’s; Taylor (Alexander’s bn)', "Eshleman: Major Dearing afterward took position on my left, and five guns of Colonel Cabell's battalion between Captains Norcom and Richardson; Taylor of Alexander's battalion on the right of Miller", base=4)
    r.el('action', 'Eshleman’s line opens.', 'Eshleman: Two guns in quick succession were fired from Captain Miller\'s battery and the battalions along the line opened', DOC, SUP, ['c7'])
    r.el('action', 'Cabell’s guns stand several hundred yd in front of the infantry near a small brick house;', "Cabell: these guns were placed several hundred yards in front of the infantry, near a small brick house", base=5, support=PART, note="the guns of Anderson and Furlong, not all of Cabell's battalion (row T3-034)")
    r.el('action', 'fire opens about 13:00 and is nearly continuous for over two hours.', 'Cabell: the fire of the artillery was opened about 1 p. m.; for over two hours the cannonading on both sides was almost continuous', DOC, SUP, ['c6'])
    return r


def T3_077():
    r = R('T3-077', tags='CARTER; ABT-ART; CWT-WHIT')
    r.cite_re('ca_65', 2, r"Total loss in killed, wounded, and prisoners, 65", expect='R531')
    r.cite_re('ca_3', 2, r"On Friday, July 3, ten rifled guns were posted on the high ridge on the right and left of the railroad cut, and their fires directed on the batteries pl.{0,4}nted on the Cemetery Hill\. This was done to divert the fire of the enemy.s guns from Hill.s and Pickett.s troops in their charge across the valley, and also to divert their fire from three batteries of the First Virginia Artillery, under Captain Dan.{1,3}e, and temporarily in my command", expect='R531')
    s_c = r.look("Carter's battalion (10 rifles) with three batteries of the 1st Virginia Artillery (Captain Dance) on Oak Hill and Benner's Hill firing at the Cemetery Hill on Jul 3", r"Carter.{0,300}(Dance|Oak\s+Hill|Benner)|Dance.{0,200}(Cemetery|Benner)", read="7 hits, all read: a Union regiment's change of position on Jul 2 (not Carter); the contents and index entries naming Carter's and Dance's reports; the table of guns engaged and ammunition expended by battalion; Carter's report (heading and last passage: total loss 65). Carter's own report, read for this row, has the ten rifled guns on the high ridge on both sides of the railroad cut on Jul 3 and Dance's three batteries temporarily in his command; Oak Hill and Benner's Hill are not named in it")
    s_w = r.look("two Whitworths of Hurt's or Hardaway's Alabama battery on Oak Hill on Jul 3", r"Whitworth.{0,300}(Hurt|Hardaway|Oak\s+Hill|McIntosh)", read="3 hits, read: McIntosh's report (reserve artillery battalion of the Third Corps): on Jul 1 a section of Whitworths was placed to the right of the turnpike and the Whitworth guns shelled the woods to the right of the town; his ammunition return lists 133 rounds of Whitworth; Captain Hurt's Whitworth guns were put in position near the bridge at the retreat. None places two Whitworths on Oak Hill on Jul 3")
    r.el('time', 'Jul 3 ~13:00 (parallel)', "Carter: on Friday, July 3, ten rifled guns were posted; the fire was directed prior to the charge of infantry (no clock hour)", DOC, PART, ['ca_3'], note="no clock hour in Carter's passage")
    r.el('place', 'Oak Hill / railroad cut; Benner’s Hill', "Carter: the high ridge on the right and left of the railroad cut; Oak Hill and Benner's Hill are not named", DOC, PART, ['ca_3'], search=[s_c])
    r.el('unit', 'Carter’s battalion (10 rifles) plus 3 batteries of the 1st Va Art. (Capt. Dance); supporting batteries;', "Carter: ten rifled guns; three batteries of the First Virginia Artillery, under Captain Dance, temporarily in my command", DOC, SUP, ['ca_3'])
    r.gap('unit', 'Whitworths (2) of Hurt’s/Hardaway’s Alabama battery (McIntosh’s bn) on Oak Hill', 'Two Whitworths of Hurt\'s (Hardaway\'s) Alabama battery of McIntosh\'s battalion on Oak Hill', search=[s_w], tier=INF, note="the plan's own note: a forum transcription of a marker, weak")
    r.el('action', 'Fire on Cemetery Hill to draw Union guns away from the crossing troops.', "Carter: their fires were directed on the batteries planted on the Cemetery Hill, to divert the fire of the enemy's guns from Hill's and Pickett's troops in their charge across the valley", DOC, SUP, ['ca_3'])
    r.el('count', 'Carter’s battalion total 65 casualties.', "Carter: total loss in killed, wounded and prisoners, 65 (the whole campaign)", DOC, PART, ['ca_65'], note="65 is the loss of the campaign, not of Jul 3 alone")
    r.gap('plan note', 'Whitworth detail rests on a forum transcription of the Oak Hill marker (weak).', 'The Whitworth detail rests on a forum transcription of the Oak Hill marker', search=[s_w], tier=INF, note="the plan's own note")
    return r


def T3_078():
    r = R('T3-078', tags='HN; W-ECF; W-CAVD3')
    r.cite_re('ki_1', 1, r"At 1 p\. m\. General Farnsworth had reached the rear and right of the enemy.s position and become engaged with his skirmishers", expect='R359')
    r.cite_re('ki_3', 1, r"At 3 p\. m\. General Merritt came in on Genera", expect='R359')
    s_a = r.look("the 47th Alabama skirmishers (three companies) withdrawing north, Law's brigade list and the strength of 1,925", r"(1,925|1925).{0,200}(Farnsworth|brigade)|(47th|Forty-seventh)\s+Alabama.{0,300}(skirmish)", read=None)
    r.el('time', 'Jul 3 ~13:00 (Farnsworth ~13:00)', "Kilpatrick: at 1 p. m. General Farnsworth had reached the rear and right of the enemy's position and become engaged with his skirmishers", DOC, SUP, ['ki_1'], note="Capehart has the brigade ordered out at 10 a. m. and finding the enemy in position at 3 p. m.")
    r.el('place', 'Southwest of Big Round Top / Bushman farm', "Kilpatrick: the rear and right of the enemy's position", DOC, PART, ['ki_1'], note='the Bushman farm and Big Round Top are not named in the passage')
    r.el('unit', 'Kilpatrick; Farnsworth’s brigade (about 1,925: 18th PA, 1st W.Va, 1st Vt, 5th NY);', "Kilpatrick and General Farnsworth's brigade; General Merritt came in at 3 p. m.", DOC, PART, ['ki_1', 'ki_3'], search=[s_a], note="the strength 1,925 and the regiments are in no passage read")
    r.gap('unit', 'Confederate skirmishers (3 cos. 47th Ala) withdraw north', 'Three companies of the 47th Alabama withdraw north', search=[s_a], tier=INF)
    r.el('action', 'Arrive; skirmishers engage; skirmishing for over two hours.', "Kilpatrick: at 1 p. m. General Farnsworth had reached the rear and right of the enemy's position and become engaged with his skirmishers; at 3 p. m. General Merritt came in", DOC, PART, ['ki_1', 'ki_3'], note="over two hours follows from 1 and 3 p. m.")
    r.gap('action', 'Law (commanding Hood’s div: Alabama under Sheffield, Texas, Anderson’s Georgia, Benning) holds the base of Big Round Top and the stone wall.', "Law, commanding Hood's division, holds the base of Big Round Top and the stone wall", search=[s_a], tier=INF, note="the dispositions of Law's brigades on Jul 3 are in no report read for this row; Law and Hood made no official report (DEC-LAW2)")
    r.el('plan note', 'Arrival ~13:00 is a positioning time; attack time conflicts (see 15:00- 17:30 rows).', "Kilpatrick: 1 p. m. engaged with skirmishers; the attack at about 5 p. m. is carried in the later rows", DOC, CONF, ['ki_1'], scenario=['A', 'B'], note='carried')
    return r


ROWS = [T3_075, T3_076, T3_077, T3_078]
