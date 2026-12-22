"""T2 series, batch 7 part c (T2-228 to T2-237)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_G = "the plan's note that no source tag was given"


def T2_228():
    r = R('T2-228', tags='W-D2')
    r.el('time', 'Jul 2 ~22:30 [NIGHT]', 'Geary: the brigade sustained an incessant attack of two and a half hours (about 19:00 to 21:30 on Culp\'s Hill)', DOC, PART, ['ge_25'], note='no held statement that the fighting ended about 22:30 on the whole field; Culp\'s Hill about 21:30 to 22:00')
    r.el('place', 'Whole field', "Geary's report is for the Culp's Hill front only", DOC, PART, ['ge_25'])
    r.el('unit', 'Both armies', "The Twelfth Corps front (Geary's report); the other fronts are not in the passage", DOC, PART, ['ge_25'])
    r.gap('action', 'Fighting ends.', 'The fighting ends about 22:30 on the whole field', tier=INF, note='no Official Records statement of an end on the whole field; each front has its own end')
    return r


def T2_229():
    r = R('T2-229', tags='LET')
    r.notclaimed('Source that would settle night rescue detail: regimental histories and ... Ambulance Corps reports.', "the plan's list of where to look; not a claim of this row")
    s_b = r.look('burial parties, lanterns and torches at night; stretcher-bearers', r"(burial|burying) part.{0,200}(night|lantern)|(lantern|torch)es?.{0,150}(stretcher|wounded|dead)", read=None)
    r.el('time', 'Jul 2 night [NIGHT]', 'The night of Jul 2', INF, X, (), search=[s_b])
    r.gap('place', 'Cemetery Ridge, Culp’s Hill, Little Round Top', 'Cemetery Ridge, Culp\'s Hill and Little Round Top', search=[s_b], tier=INF)
    r.gap('unit', 'Burial and wounded recovery parties; stretcher-bearers', 'Burial and wounded recovery parties and stretcher-bearers', search=[s_b], tier=INF)
    r.gap('action', 'Recovery of wounded from the field by ambulance and stretcher; some wounded are fetched after daylight from beyond the pickets under fire. Burial parties, lanterns and torch use at night: details not found.', 'Recovery of wounded from the field by ambulance and stretcher; some wounded fetched after daylight from beyond the pickets under fire; burial parties, lanterns and torch use at night', search=[s_b], tier=INF, note="the plan's own statement: details not found")
    r.el('plan note', 'Letterman states by early morning July 4 no wounded remained within Union lines. Ambulance Corps loss: 1 officer and 4 privates killed, 17 wounded for the battle.', 'Letterman: the Ambulance Corps lost 1 officer and 4 privates killed and 17 wounded; the statement that by early Jul 4 no wounded remained within Union lines is in the same report (not re-quoted here)', DOC, PART, ['le_loss'], note='the loss is quoted; the remaining statement is not re-cut in this record')
    return r


def T2_230():
    r = R('T2-230', tags='EPP; NPS-H1; CWN-SPG')
    r.cite_re('ge_9pm', 1, r"at 9 p\. m\. I ordered Kane.s brigade to return to its original position and Candy.s to follow it", expect='R293')
    s_q = r.look('a quarter-mile gap between Geary and Ruger; a line south of the spring', r"quarter of a mile.{0,200}(geary|ruger)|(geary|ruger).{0,300}quarter of a mile|(gap|interval).{0,100}(geary|ruger)")
    r.el('time', 'Jul 2 ~23:00 [NIGHT]', 'Geary: at 9 p. m. I ordered Kane\'s brigade to return to its original position and Candy\'s to follow it; Ruger returned in the dark (no hour)', DOC, CONF, ['ge_9pm', 'ru_occ'], scenario=['A', 'B', 'C', 'D'], note='about 21:00, about 23:00, to about 01:00 and about 04:00 are carried as scenarios; the animation window of the plan is 02:00 to 04:00')
    r.el('place', 'Spangler’s Spring', "Ruger returned to the breastworks of the Twelfth Corps' line (the spring is not named in the passages)", DOC, PART, ['ru_occ'])
    r.el('unit', 'Ruger’s division (XII Corps)', 'Ruger reports for the First Division of the Twelfth Corps', DOC, SUP, ['ru_occ'])
    r.el('action', 'Finds the old position held,', 'Ruger: returning in the dark, he found the breastworks occupied by the enemy in force; he deemed it unwise to attack the enemy, owing to the darkness', DOC, SUP, ['ru_occ', 'ru_dark'])
    r.gap('action', 'forms a line south of the spring.', 'Ruger forms a line south of the spring', search=[s_q], tier=INF)
    r.el('action', 'Candy and Kane return; a quarter-mile gap between Geary and Ruger.', "Geary: at 9 p. m. I ordered Kane's brigade to return to its original position and Candy's to follow it; the quarter-mile gap between Geary and Ruger is in no held text", DOC, PART, ['ge_9pm'], search=[s_q])
    r.el('plan note', 'Return time: overnight (NPS Handbook 9) / about 23:00 (EPP) / about 04:00 (Civil War News). Treat 02:00-04:00 as the animation window for Geary’s return.', 'Geary ordered the brigades back at 9 p. m. and they met the enemy in the breastworks; the hours of the secondary sources are carried as scenarios', DOC, CONF, ['ge_9pm'], scenario=['A', 'B', 'C', 'D'])
    return r


def T2_233():
    r = R('T2-233', tags='NPS-H1; HUNT')
    s_p = r.look("Powers Hill and McAllister Hill in the Official Records", r"powers? hill|mcallister",
                 read="15 hits, all read: all are Colonel Robert McAllister of the 11th New Jersey (his report, the reports that mention him, orders of battle and the index); none says Powers Hill (a separate search for it has no hit) or McAllister Hill")
    r.el('time', 'Jul 2 night [NIGHT]', "Hunt: at 1 a. m. of the 3d, Muhlenberg's and Kinzie's batteries were posted opposite the center of the line of the Twelfth Corps; soon after daylight Rigby's battery was also placed", DOC, PART, ['hu_1am', 'hu_rig'], note='the 1 a. m. hour is stated; NPS places Rigby on Powers Hill overnight')
    r.gap('place', 'Powers Hill and Baltimore Pike', 'Powers Hill and the Baltimore Pike', search=[s_p], tier=INF, note="Hunt's sentence names the center of the Twelfth Corps' line and the hill; the place names are the NPS handbook's")
    r.el('unit', 'Artillery under Muhlenberg (along the Pike); Rigby’s Maryland battery (Powers Hill); another battery on McAllister Hill', "Hunt: Muhlenberg's (F, Fourth United States, six 12-pounders) and Kinzie's batteries; Rigby's battery (A, Maryland, six 3-inch); another battery on McAllister Hill is in no held text", DOC, PART, ['hu_1am', 'hu_rig'], search=[s_p])
    r.el('action', 'Guns positioned to cover XII Corps.', "Hunt: the batteries were posted opposite the center of the line of the Twelfth Corps, so as to command the ravine", DOC, SUP, ['hu_1am'])
    r.el('plan note', 'Hunt’s report places Muhlenberg and Kinzie opposite XII Corps center at about 01:00 and Rigby added by dawn; NPS places Rigby on Powers Hill overnight. Animation: Muhlenberg and Kinzie on the Pike at 01:00, Rigby by dawn (inferred).', 'Hunt: at 1 a. m. Muhlenberg and Kinzie opposite the center of the Twelfth Corps; soon after daylight Rigby\'s battery was also placed', DOC, CONF, ['hu_1am', 'hu_rig'], scenario=[], note='Rigby by dawn (Hunt) against on Powers Hill overnight (NPS): two readings; no scenario ids in the record')
    return r


def T2_234():
    r = R('T2-234', tags='NPS-H1')
    r.cite_re('mn_q', 1, r"Minutes of council, July 2, 1863.{1,6}QUESTIONS ASKED\. 1\. Under existing circumstances, is it advisable for this army to remain in its present position, or to retire to another nearer its base of supplies", expect='R')
    r.cite_re('mn_th', 1, r"Minutes of council, held Thursday p\. m\., July 2", expect='R')
    r.el('time', 'Jul 2-3 midnight [NIGHT]', 'The minutes of the council are headed held Thursday p. m., July 2; the NPS Handbook gives midnight (not held)', DOC, CONF, ['mn_th'], scenario=['A', 'B'], note='about 21:00 or nearly midnight: two scenarios')
    r.el('place', 'Meade headquarters (Leister house)', 'Headquarters Army of the Potomac (the minutes do not name the house)', DOC, PART, ['mn_th'])
    r.el('unit', 'Corps commanders', 'The minutes record the replies of Gibbon, Williams, Birney, Sykes, Newton, Howard, Hancock, Sedgwick and Slocum', DOC, SUP, ['mn_q'])
    r.el('action', 'See council row; NPS Handbook gives midnight.', 'The council of Jul 2 (row T2-216): the questions asked and the replies; the NPS Handbook gives midnight', DOC, CONF, ['mn_q', 'mn_th'], scenario=['A', 'B'])
    r.el('plan note', 'Same event as the 21:00 council row; kept here as the alternative anchor.', 'The same council as row T2-216, carried here at the alternative hour', DOC, CONF, ['mn_th'], scenario=['A', 'B'])
    return r


def T2_235():
    r = R('T2-235', tags='CHAM')
    r.cite_re('c_mid', 1, r"At some time about midnight, two regiments .{3,60} brigade came up the mountain beyond my left, and took position near the summit", expect='R196')
    r.el('time', 'Jul 2-3 midnight [NIGHT]', 'Chamberlain: at some time about midnight two regiments of Colonel Fisher\'s brigade came up the mountain beyond my left and took position near the summit', DOC, SUP, ['c_mid'], note="the record's second reading, Fisher's own 10 p. m. for the ascent of his brigade with the Fifth and Twelfth Reserves, is a different statement (the start of the ascent), not shown here to contradict the arrival about midnight")
    r.el('place', 'Beyond left of the 20th Maine, Round Top', 'Chamberlain: the mountain beyond my left, near the summit', DOC, SUP, ['c_mid'])
    r.el('unit', 'Two regiments of Fisher’s brigade', "Chamberlain: two regiments of Colonel Fisher's brigade", DOC, SUP, ['c_mid'])
    r.el('action', 'Arrive near the summit.', 'They came up the mountain beyond my left and took position near the summit; as the enemy did not threaten from that direction I made no effort to connect with them', DOC, SUP, ['c_mid'], note='Chamberlain also records that the supports were massed in his rear (earlier in the night)')
    return r


def T2_236():
    r = R('T2-236', tags='HUNT; ALEXR')
    r.el('time', 'Jul 2-3 night [NIGHT]', 'The night of the 2d was devoted in great part to repairing damages, replenishing the ammunition chests and reorganizing batteries that had lost many men and horses', base=1)
    r.el('place', 'Union batteries', 'The Union batteries of the army (Hunt, the chief of artillery, reports for them)', base=1)
    r.el('unit', 'Artillery Reserve and corps batteries', 'The batteries of the army, those of the Reserve and of the corps', base=1)
    r.el('action', 'Night spent repairing, resupplying ammunition and reorganizing batteries with lost men and horses.', 'The night of the 2d was devoted in great part to repairing damages, replenishing the ammunition chests and reorganizing batteries that had lost many men and horses', base=1)
    r.el('plan note', 'Alexander replaces ammunition on the Confederate side the same night.', "Alexander: sleeping on the field that night, and replacing ammunition, at dawn I again placed the whole in position", base=2)
    return r


def T2_237():
    r = R('T2-237', tags='HUNT')
    r.el('time', 'Jul 3 ~01:00 [NIGHT]', 'At 1 a. m. of the 3d Muhlenberg\'s and Kinzie\'s batteries were posted', base=1)
    r.el('place', 'Opposite XII Corps center covering the Rock Creek ravine', 'The batteries were posted opposite the center of the line of the Twelfth Corps, so as to command the ravine', base=1)
    r.el('unit', 'Muhlenberg’s and Kinzie’s batteries', "Muhlenberg's (F, Fourth United States) and Kinzie's (K, Fifth United States) batteries", base=1)
    r.el('action', 'Posted.', 'Muhlenberg\'s and Kinzie\'s batteries were posted at 1 a. m. of the 3d', base=1)
    return r


ROWS = [T2_228, T2_229, T2_230, T2_233, T2_234, T2_235, T2_236, T2_237]
