"""Batch 1 (part d): the last 13 rows of horde/tlv/batch-01.jsonl cut into atomic elements (DEC-TLV-ELEMENTS)."""
from decomp_lib import R

DOC, INF, X, SUP = 'documented', 'inferred', 'unsupported', 'supported'


def T3_088():
    r = R('T3-088', tags='W- CRIDGE; IB-HAZARD')
    s1 = r.look("Hazard's brigade loss 28 killed, 119 wounded, 3 missing; about a third of its men", r"hazard.{0,500}(28 killed|119)|(119).{0,200}wounded.{0,100}hazard")
    s2 = r.look("34 Union cannon disabled in the bombardment", r"(34|thirty.four) (guns|cannon|pieces).{0,100}(disabled|dismounted)|(disabled|dismounted).{0,100}(34|thirty.four)")
    r.el('time', 'Jul 3 cannonade', 'The bombardment of Jul 3', DOC, 'partial', ['c2'], note="Webb's passage is about the cannonade; the row's 'cannonade' is a phrase, not an hour")
    r.gap('place', 'Cemetery Ridge, other points', 'Cemetery Ridge and other points')
    r.el('unit', 'Cushing’s Btry A 4th US; Rorty’s 1st NY B; Osborn’s guns on Cemetery Hill;', "Webb: the enemy 'had silenced the Rhode Island battery and all the guns but one of Cushing's'", DOC, 'partial', ['c2'], note="names Cushing's battery; Rorty's and Osborn's guns are not in this passage")
    r.gap('count', '34 Union cannon disabled in the bombardment (W- CRIDGE)', '34 Union cannon disabled in the bombardment', note='a Wikipedia Cemetery Ridge figure (lead)', search=[s2])
    r.el('action', 'Cushing’s and Rorty’s batteries are badly hurt', "Webb: the enemy had silenced the Rhode Island battery and all the guns but one of Cushing's", DOC, 'partial', ['c2'], note="Cushing's loss is stated; Rorty's is only the quotation 'entirely exhausted' of the other citation")
    r.el('action', '(Rorty ‘entirely exhausted’);', "'entirely exhausted' (Hazard, OR27-1 p.347-348 as cited by the record)", DOC, 'partial', ['c1'], note="the stored quotation is two words; who or what was exhausted is not in the quotation")
    r.gap('action', 'Osborn’s guns have a hard time.', "Osborn's guns have a hard time")
    r.gap('count', 'Hazard’s brigade loses about a third of its men (28 killed, 119 wounded, 3 missing per a secondary article).', "Hazard's brigade loses about a third of its men (28 killed, 119 wounded, 3 missing)", note='a secondary article; the OR27 tables were not extracted', search=[s1])
    r.gap('plan note', '34 disabled is a Wikipedia Cemetery Ridge figure; the bombardment’s Union gun and casualty totals were not found in OR text.', 'The 34 disabled is a Wikipedia figure; the totals were not found in the OR text', note="the plan's own admission")
    return r


def T3_104():
    r = R('T3-104', tags='HUNT; W-PC; ECW-HUNT; 13NY')
    s1 = r.look("the last four reserve batteries ordered up on Jul 3", r"(last|remaining) four (reserve )?batteries|four (reserve )?batteries.{0,200}(ordered|sent|brought) (up|forward)",
                read="1 hit, read: a later statement of the Reserve Artillery (part 3) that of 'the remaining four batteries' the writer cannot give the number of guns 'as they merely reported for duty, and moved directly to' another place: it does not say that four reserve batteries were ordered up on Jul 3")
    s2 = r.look("Cowan's five guns with double canister", r"cowan.{0,300}(five guns|double)|(five guns).{0,200}cowan",
                read="1 hit, read: an index list of names (Cowan, H. W.): no passage on Cowan's guns or canister")
    r.el('time', 'Jul 3 ~15:00 (arrives ~15:00)', 'Cowan arrives about 15:00', DOC, 'partial', ['c1'], note="the record cites Hunt p.239 for about 3 p.m.; the stored quotation is Wheeler's 4 p.m. order (the other time of the row)")
    r.gap('place', 'Cemetery Ridge, against the attack column', 'Cemetery Ridge, against the attack column')
    r.gap('unit', 'Cowan’s 1st NY Independent Btry (5 guns, double canister);', "Cowan's 1st New York Independent Battery (5 guns, double canister)", note="Hunt lists six 3-inch guns for Cowan (the correction record); five guns and double canister are not found", search=[s2])
    r.gap('unit', 'Hunt assists; last four reserve batteries ordered up', 'Hunt assists; the last four reserve batteries are ordered up', search=[s1])
    r.gap('action', 'Arrive and deploy against the column.', 'The batteries arrive and deploy against the column')
    r.el('plan note', 'Wheeler’s 13th NY: sent about 16:00 to support II Corps, enfilading the attack (13NY).', "Wheeler: at about 4 p. m. I received an order from you to go to assist the Second Corps", base=1, note=None)
    return r


def T3_105():
    r = R('T3-105', tags='NPS-H5; W-PC; W-LRT')
    s1 = r.look("McGilvery's guns firing into Pickett's right flank / both flanks of the advance", r"mcgilvery.{0,300}(pickett|right flank|enfilad)",
                read="0 hits for McGilvery with Pickett, right flank or enfilade in the three volumes")
    r.el('time', 'Jul 3 early in the advance', 'The fire opens early in the advance', INF, 'supported', ['c1'], note="the record's citation c1 carries no quotation text (it was recorded by report only): not re-readable")
    r.gap('place', 'Little Round Top; Cemetery Hill; McGilvery’s line', "Little Round Top; Cemetery Hill; McGilvery's line")
    r.gap('unit', 'Rittenhouse’s six guns; McGilvery’s guns; Cemetery Hill batteries', "Rittenhouse's six guns; McGilvery's guns; the Cemetery Hill batteries", note='Rittenhouse and Little Round Top not re-checked (the correction record)')
    r.el('action', 'Union artillery fires into both flanks of the advance;', 'Union artillery fires into both flanks of the advance (three reports)', INF, 'supported', ['c1'], note="the correction record's single citation has no stored quotation")
    r.gap('action', 'McGilvery’s guns hit Pickett’s right.', "McGilvery's guns hit Pickett's right", search=[s1])
    return r


def T3_157():
    r = R('T3-157', tags='CWN-STU; ABT-MCAV')
    s1 = r.look("Stuart giving the wagons and ambulances to Baker or Imboden", r"imboden.{0,250}(wagons|train).{0,200}stuart|stuart.{0,250}imboden.{0,200}(wagons|train)",
                read="0 hits for Stuart with Imboden and the wagons or train in the three volumes")
    s2 = r.look("the train 17, 30 or 40 miles long", r"(train|wagons).{0,120}(seventeen|thirty|forty|17|30|40) miles|(seventeen|forty) miles.{0,100}(train|wagons)",
                read="2 hits, read: two reports of June marches (a command with its entire train, over 30 miles, Monocacy Junction to Uniontown; a march with the wagon train, 30 miles, June 12): neither is Stuart's retreat train")
    r.el('time', 'Jul 4', 'The assignments are given on Jul 4', INF, 'supported', ['c1'], note="the correction record's single citation has no stored quotation")
    r.gap('place', 'Stuart’s retreat assignments', "Stuart's retreat assignments")
    r.gap('unit', 'Stuart: Fitz Lee (left flank); Baker (ex- Hampton) with wagons and ambulances; Imboden independent; Robertson and Jones guard mountain passes; Chambliss and Ferguson (ex-Jenkins) with Stuart', "Stuart: Fitz Lee (left flank); Baker (ex-Hampton) with wagons and ambulances; Imboden independent; Robertson and Jones guard mountain passes; Chambliss and Ferguson (ex-Jenkins) with Stuart", note="the correction record found Stuart giving the train to Imboden, not to Baker; its single citation has no stored quotation", search=[s1])
    r.gap('action', 'Cavalry dispositions for the retreat; Stuart rides his retreat along the Hagerstown line; Jul 5 Smithsburg; Jul 6 Hagerstown house-to- house.', 'Cavalry dispositions for the retreat; Stuart rides his retreat along the Hagerstown line; Jul 5 Smithsburg; Jul 6 Hagerstown house-to-house', note='Jul 5 Smithsburg and Jul 6 Hagerstown not re-checked (the correction record)')
    r.gap('count', 'Train length: 17, ~30 or ~40 miles.', 'The train is 17, about 30 or about 40 miles long', note='not in the OR (the correction record)', search=[s2])
    return r


def T2_089():
    r = R('T2-089', tags='HESS')
    r.cite_re('j1145', 3, r"Mountain Signal Station, July 2, 1863.{1,3}11\.45 a\. m\. General Butterpield : Enemy's skirmishers are advancing from the west, 1 mile from here\. JEROME, Lieutenant, Signal Officer", expect='Mountain Signal Station')
    r.cite_re('j1155', 3, r"Round Top Mountain Signal Station, July 2, 1863.{1,3}11\.55 a\. m\. General Butteefield: The rebels are in force, and our skirmishers give way\. One mile west of Round Top signal station", expect='Mountain Signal Station')
    r.el('time', 'Jul 2 ~11:45', 'The first dispatch is headed Mountain Signal Station, July 2, 1863, 11.45 a. m.', DOC, SUP, ['j1145'])
    r.el('place', 'Little Round Top signal station', "The dispatches are headed 'Mountain Signal Station' and 'Round Top Mountain Signal Station'; the second speaks of 'Round Top signal station'", INF, SUP, ['j1145', 'j1155'], note="the report's name is Round Top (Mountain) signal station; that it is the station on Little Round Top is the plan's identification")
    r.el('unit', 'Signal Officer Jerome', 'The dispatch is signed Jerome, Lieutenant, Signal Officer', DOC, SUP, ['j1145'])
    r.el('action', 'Reports Confederate skirmishers advancing from the west;', "Enemy's skirmishers are advancing from the west, 1 mile from here (11.45 a. m.)", DOC, SUP, ['j1145'])
    r.el('action', 'about ten minutes later reports them in force.', 'The rebels are in force, and our skirmishers give way (11.55 a. m.)', DOC, SUP, ['j1155'])
    return r


def T2_090():
    r = R('T2-090', tags='ECW3ME')
    s1 = r.look("the 3rd Maine crossing about 3/4 mile of open ground", r"(three.fourths|3/4|three quarters|three-quarters).{0,60}mile.{0,200}(wood|open)|open ground.{0,200}(three.fourths|3/4) (of a )?mile",
                read="7 hits, read: (1) a description of the ground west of the Third Corps line: a crest 'varying from half to three-quarters of a mile distant', wooded, crossing the Emmitsburg road (cited as the terrain passage); (2) a report: woods at 'three-quarters of a mile or more' in front of a line (Jul 1); (3) a Goose Creek skirmish in June; (4) Battery D 5th US moved three-quarters of a mile to the left; (5) pickets advancing on the York road; (6) a battery in a fight on another front; (7) a retreat at a river: only (1) and (2) concern the ground in front of a line, and none is the 3rd Maine crossing")
    r.el('time', 'Jul 2 ~12:00', 'The advance is about 12:00', INF, X, (), note='Lakeman prints no hour in the passage cited')
    r.el('place', 'Pitzer’s Woods', 'Lakeman advanced on the Emmitsburg road and approached a dense wood on the west side', INF, SUP, ['la_wood'], note="the passage does not name Pitzer's Woods")
    r.el('unit', '3rd Maine', 'Lakeman (Third Maine) advanced on the Emmitsburg road and approached a dense wood on the west side', base=1)
    r.cite_re('crest', 1, r"commanded the ground to the west, which sloped down gradually for a few h.{1,3}dred yards, and then rising, formed another crest, varying from half to three-quarters of a mile distant\. The summit of this crest was wooded")
    r.el('action', 'Crosses about 3/4 mile of open ground to the wood line.', "The ground to the west sloped down gradually for a few hundred yards and then rose to another crest, wooded, 'varying from half to three-quarters of a mile distant'", DOC, 'partial', ['crest'], note="a report on the ground in front of the Third Corps line (half to three-quarters of a mile to the wooded crest); that the 3rd Maine crossed it is not stated", search=[s1])
    return r


def T2_097():
    r = R('T2-097', tags='EPP; PADRE; CWT')
    r.el('time', 'Jul 2 ~noon', "Law's brigade joined about noon on the 2d", base=1)
    r.gap('place', 'Hood’s area', "Hood's area", note="Longstreet does not name a place for the rejoining")
    r.el('unit', 'Law’s brigade', "Law's brigade was ordered forward to its division during the day", base=1)
    r.el('action', 'Rejoins Hood’s division;', "Law's brigade joined its division about noon on the 2d (Longstreet)", base=1)
    r.el('action', 'the column starts south.', 'As soon after his arrival as we could make our preparations, the movement was begun', DOC, 'partial', ['l_begun'], note="'south' (the direction) is not stated in the sentence")
    r.gap('plan note', '11:00-noon (forum), noon (EPP), about 45 minutes after Longstreet’s permission (Padre Steve). Law’s own report not retrieved.', "The window is 11:00-noon (forum), noon (EPP) or about 45 minutes after Longstreet's permission (Padre Steve); Law's own report not retrieved", note="leads, not sources: the plan's own conflicting times; Law's own report is not held")
    return r


def T2_101():
    r = R('T2-101', tags='PHIF')
    r.el('time', 'Jul 2 shortly after noon', "Kershaw: halted until about noon; Longstreet: as soon after Law's arrival as preparations could be made, the movement was begun", DOC, SUP, ['k_halt', 'l_begun'])
    r.gap('place', 'Herr’s Ridge', "Herr's Ridge", note="the OR27 passages do not name Herr's Ridge")
    r.gap('count', 'Longstreet’s column (about 14,500 troops, about 3 miles long)', "Longstreet's column: about 14,500 troops, about 3 miles long")
    r.el('action', 'Departs on the approach march.', 'As soon after his arrival as we could make our preparations, the movement was begun', base=2)
    return r


def T2_051():
    r = R('T2-051', tags='FREE')
    s1 = r.look("an original order of 04:00 changed to sunrise", r"(four|4) o.clock.{0,200}(changed|countermand|postpone).{0,100}sunrise|sunrise.{0,200}(changed|countermanded)",
                read="1 hit, read: a Jul 1 report of a regiment under arms and marching by sunrise near Heidlersburg (not McLaws's division on Jul 2): no statement that an order was changed to sunrise")
    r.el('time', 'Jul 2 ~04:00 [NIGHT]', 'The command was ordered to move at 4 o\'clock on the 2d', DOC, SUP, ['k_sun'], note="the stored quotation is 'did not leave camp until about sunrise'; the 4 o'clock is in the same sentence of the claim")
    r.gap('unit', 'Hood / McLaws order McLaws', 'The order is given by Hood / McLaws to McLaws', note="Kershaw's sentence names no ordering officer")
    r.el('action', 'Original order to move at 04:00 changed to sunrise (OR 27/2 p.366).', "The command (Kershaw's) was ordered to move at 4 o'clock on the 2d but did not leave camp until about sunrise", base=1, tier=DOC, support='partial', note="states the delay to about sunrise; that the ORDER was changed to sunrise is not stated", search=[s1])
    return r


def T1_053():
    r = R('T1-053', tags='17CT')
    s1 = r.look("Barlow's division lying north of Emmitsburg on Jun 30", r"barlow.{0,300}(north of (the )?(town|emmitsburg)|emmitsburg)|emmitsburg.{0,300}barlow",
                read="no hit places Barlow's division north of the town on Jun 30; Howard's report (cited) orders the corps to the north side of Emmitsburg, which is the only related passage")
    r.el('time', 'Jun 30', 'On the evening of June 30 the Eleventh Corps was at Emmitsburg; at 8.30 a.m. on June 30 an order was received to take position on the north side of Emmitsburg', base=1, tier=DOC, support=SUP)
    r.el('place', 'Emmitsburg, MD (≈9 mi south of Gettysburg)', 'On the evening of June 30 the Eleventh Corps was at Emmitsburg', base=1)
    r.el('unit', 'XI Corps (Howard),', 'The First and Eleventh Corps marched from Frederick to Emmitsburg (Itinerary, Jun 29)', base=3)
    r.gap('unit', 'Barlow’s division north of town', "Barlow's division is north of the town", search=[s1])
    r.el('action', 'Camps in and around Emmitsburg', 'At 8.30 a.m. on June 30 an order was received to take position on the north side of Emmitsburg', base=2, tier=DOC, support='partial', note="states an order to take position on the north side; 'camps' is the row's word")
    return r


def T2_109():
    r = R('T2-109', tags='HESS')
    r.el('time', 'Jul 2 ~14:00', 'Berdan reported about 2 o\'clock to Major-General Birney the result of the operations and discoveries', base=1)
    r.gap('place', 'Cemetery Ridge', 'The place is Cemetery Ridge', note="not OR wording in the passage cited; the record marked the place a conflict")
    r.el('unit', 'Berdan to Birney/Sickles', "Berdan reported about 2 o'clock to Major-General Birney", base=1, tier=DOC, support='partial', note="Birney is named; Sickles is not in the sentence")
    r.el('action', 'Berdan reports;', "Berdan reported the result of the operations and discoveries to Major-General Birney", base=1)
    r.gap('action', 'Sickles told.', 'Sickles was told', note="not stated in the passage cited")
    return r


ROWS = [T3_088, T3_104, T3_105, T3_157, T2_089, T2_090, T2_097, T2_101, T2_051, T1_053, T2_109]
