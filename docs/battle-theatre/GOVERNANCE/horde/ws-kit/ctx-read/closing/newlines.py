import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *(['..'] * 7), 'tools', 'bt'))
import kit_evidence_lib as K

def lines_cav(first_id, src):
    n=first_id
    out=[]
    def sid(): 
        nonlocal n
        x='us-cav:%04d'%n; n+=1; return x
    # A: 2d US, Rodenbough
    out.append({"type":"evidence","id":sid(),"unit_id":"us-cav-1d-merritt-2us","field":"arms","kit_field":"sidearm_sword",
     "value":{"weapons":[{"printed":"sabres in hand","weapon_id":None,"share":None,"note":"the regiment charged the enemy's cavalry with sabres in hand"},{"printed":"pistol-shots","weapon_id":None,"share":None,"note":"sabre-blows and pistol-shots dealt on every side in the melee"}]},
     "basis":"regimental_history","tier":"inferred","as_of":"1863-06-09","source_id":"us-cav:0009","report_id":None,"printed_page":None,"offset":909204,
     "quote":"we rode pell-mell, with sabres in hand, at the astonished enemy. For a moment the regiment which had charged our skirmishers halted. The next moment it had broken and was flying, while the horsemen of the Second, mingling with the enemy, dealt sabre-blows and pistol-shots on every side.",
     "note":"Rodenbough, From Everglade to Canon with the Second Dragoons (1875), the chapter of Merritt's recollections of Beverly Ford (Fifth Period, 1863): the Second, advancing in column of platoons, was over the ravine and 'we rode pell-mell, with sabres in hand, at the astonished enemy', and the horsemen of the Second 'dealt sabre-blows and pistol-shots on every side'; later in the passage the writer says the regiment 'commenced the use of pistols and sabres'. The passage speaks of the regiment ('we', 'the Second'); it gives no count of sabres or pistols: inferred. The page prints no day; the battle is that of Beverly Ford, whose day the same chapter prints on a later page in the dispatch 'CULPEPER, June 9, 1S63' (the text layer prints 1S for 18).",
     "anchor":[{"text":"Right gallantly did the Second advance to this work","offset":907471}]})
    # B: 8th NY, Hard
    out.append({"type":"evidence","id":sid(),"unit_id":"us-cav-1d-gamble-8ny","field":"arms","kit_field":"sidearm_sword",
     "value":{"weapons":[{"printed":"drawn sabres","weapon_id":None,"share":None,"note":"the company officers were ordered to draw sabres at the ford; a squadron of the regiment rushed upon the rebels with drawn sabres"}]},
     "basis":"regimental_history","tier":"inferred","as_of":"1863-06-09","source_id":"us-cav:0004","report_id":None,"printed_page":None,"offset":516657,
     "quote":"Nothing daunted, they rushed upon the rebels with drawn sabres, and drove them for a considerable distance into the woods",
     "note":"Hard, History of the Eighth Cavalry Regiment, Illinois Volunteers (1868), the crossing of the Rappahannock at Beverly Ford by the First Brigade, First Division (Eighth New York, Eighth Illinois, Third Indiana): at the ford each company officer 'received the order to \"draw sabres,\" which was obeyed'; one squadron of the Eighth New York, led by Colonel Davis, then charged to a barricade of rails, and 'they rushed upon the rebels with drawn sabres'. The book speaks of a squadron of the Eighth New York, a neighbouring regiment's history: inferred. The page prints no day; the book dates the fight 'the 9th of June' on a later page.",
     "anchor":[{"text":"Between the river and the woods in front was an open space across which one squadron of the Eighth","offset":516139}]})
    # C: 1st PA, Pennsylvania at Gettysburg
    out.append({"type":"evidence","id":sid(),"unit_id":"us-cav-2d-mcintosh-1pa","field":"arms","kit_field":"sidearm_sword",
     "value":{"weapons":[{"printed":"the saber","weapon_id":None,"share":None,"note":"'our men' in the charge of the Second Brigade at Brandy Station; the Confederates used the pistol"}]},
     "basis":"state_volume","tier":"inferred","as_of":"1863-06-09","source_id":"PA-GB-1914-v2","report_id":"PA2-S022","printed_page":"797-798","offset":739259,
     "quote":"the Confederates using the pistol, and our men the saber",
     "note":"Pennsylvania at Gettysburg (1914), vol. 2, the address printed in the section of the First Pennsylvania Cavalry, on the charge of the Second Brigade (First New Jersey, First Pennsylvania, First Maryland) at Brandy Station: the lines met 'with a heavy, dead shock', and for nearly half an hour the fight raged hand-to-hand, 'the Confederates using the pistol, and our men the saber'. The address speaks of the brigade's lines and of the First Pennsylvania in them; it says that the saber was the weapon of 'our men', not that every man had one: inferred. The page gives the day by count: 'June the 7th was spent in the hurry and bustle of preparation for the movement which, two days later, resulted in the battle of Brandy Station', that is 9 June.",
     "anchor":[{"text":"Colonel Taylor the remaining ten companies of the First Pennsylvania against the Barbour house","offset":737637},{"text":"two days later, resulted in the battle of Brandy Station","offset":735607}],
     "waive_rules":{"ASOF_SRC_DAY":"The address prints 'June the 7th' and, two days later, the battle of Brandy Station: the day is counted from the printed 7th; no page prints '9 June' for it."}})
    # D: 18th PA, Hanover
    out.append({"type":"evidence","id":sid(),"unit_id":"us-cav-3d-farnsworth-18pa","field":"arms","kit_field":"sidearm_sword",
     "value":{"weapons":[{"printed":"the sabre","weapon_id":None,"share":None,"note":"hand-to-hand contests with the sabre in the street of Hanover when the regiment's rear guard was attacked"}]},
     "basis":"state_volume","tier":"inferred","as_of":"1863-06-30","source_id":"PA-GB-1914-v2","report_id":"PA2-S029","printed_page":895,"offset":1123516,
     "quote":"hand-to-hand contests were had with the sabre. In a few moments the Eighteenth rallied and with the Fifth New York Cavalry drove the charging party back on their reserves",
     "note":"Pennsylvania at Gettysburg (1914), vol. 2, the recollection printed in the section of the Eighteenth Pennsylvania Cavalry, the attack on the regiment at Hanover 'on this 30th of June': the enemy's charge brought some of their troops into the midst of the regiment's men, and 'hand-to-hand contests were had with the sabre'. The writer speaks of the regiment's men and of the enemy together; he does not say that every man of the Eighteenth drew a sabre: inferred.",
     "anchor":[{"text":"We left Littlestown early in the morning and moved in the direction of Hanover","offset":1122519}],
     "as_of_basis":[{"day":"1863-06-30","offset":1122492,"text":"on this 30th of June","context":{"offset":1111967,"text":"thence January 8, 1863, to Germantown"}}]})
    return out

def line_art(first_id):
    return [{"type":"evidence","id":"us-art-corps:%04d"%first_id,"unit_id":"us-6c-art-3ny","field":"guns",
     "value":{"pieces":[{"printed":"six guns, all of them rifled pieces","count":6,"type_id":None,"type_candidates":["10pdr_parrott"],"note":"two additional ten-pounder Parrotts received after the four of Fredericksburg"}],"total":6,"state":"present","scope":"battery"},
     "basis":"state_volume","tier":"inferred","as_of":"1863-05-03","source_id":"NY-GB-1902-v3","report_id":"NY3-S025","printed_page":1284,"offset":1215888,
     "quote":"received two additional ten-pounder Parrotts, bringing its armament up to the maximum strength again of six guns, all of them rifled pieces.",
     "note":"New York at Gettysburg (1902), vol. 3, the account of the Third Independent Battery (Harn's): its armament at Fredericksburg (December 1862) was four ten-pounder rifled guns (Parrotts); under Hooker's care in the winter and spring of 1863 it 'received two additional ten-pounder Parrotts, bringing its armament up to the maximum strength again of six guns, all of them rifled pieces', and the next sentence has the battery engaged in the battle of Marye's Heights on 3 May 1863. The six guns are the strength of the spring before the Chancellorsville campaign; the account gives no number of guns for 1 to 3 July 1863: inferred.",
     "anchor":[{"text":"Its armament in this action consisted of four ten-pounder rifled guns (Parrotts)","offset":1214889}],
     "as_of_basis":[{"day":"1863-05-03","offset":1216052,"text":"The battery was engaged in the battle of Marye's Heights, May 3, 1863,"}]}]
