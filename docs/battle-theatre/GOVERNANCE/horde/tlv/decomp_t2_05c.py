"""T2 series, batch 5 part c (T2-161 to T2-170)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'


def T2_161():
    r = R('T2-161', tags='ROSEB; SS-ROSE')
    s_r = r.look("Semmes's regiments sheltering in the Rose barn from artillery", r"rose.{0,10}(barn|farm).{0,200}(semmes|shelter|sheltered)|(semmes).{0,300}(rose|barn).{0,100}(shelter)")
    r.el('time', 'Jul 2 ~17:20', "Kershaw: about 4 o'clock, when I received orders to advance, I moved at once in this direction", DOC, CONF, ['k_4'], scenario=['A', 'B'], note='about 17:20 (EPP, a blog) or about 16:00 (Kershaw): two scenarios')
    r.el('place', 'Rose farm and Stony Hill', 'Kershaw: beyond the morass some 200 yards was a stony hill covered with heavy timber and thick undergrowth', base=2, support=PART, note='the Rose farm is not named in the passage')
    r.el('unit', 'Kershaw’s brigade; Semmes’s regiments', "Kershaw reports for his brigade; Semmes in reserve to Kershaw (row T2-118)", DOC, PART, ['k_4'])
    r.el('action', 'Kershaw assaults Stony Hill;', "Kershaw: I moved at once in this direction; beyond the morass was a stony hill covered with heavy timber", DOC, PART, ['k_4', 'k_hill'], note='the assault on the stony hill is implied, not worded so')
    r.gap('action', 'Semmes’s regiments shelter in the Rose barn from artillery.', "Semmes's regiments shelter in the Rose barn from artillery", search=[s_r], tier=INF)
    r.gap('plan note', 'The Rose barn survives in the viewer until its 1910 fire (not battle damage).', 'The Rose barn survives until its 1910 fire (not battle damage)', tier=INF, note='a modern-source claim; no held text')
    return r


def T2_163():
    r = R('T2-163', tags='NPS8; W-D2; CWT-WHEAT')
    r.cite_re('ca_46', 1, r"between 4 and 6 o.clock, I received orders to report with .{1,4} command to General Sykes", expect='R077')
    r.el('time', 'Jul 2 ~17:30', 'Caldwell: between 4 and 6 o\'clock I received orders to report with my command to General Sykes', DOC, PART, ['ca_46'], note='the Wheatfield fight\'s hour is not stated in the passages read')
    r.el('place', 'Wheatfield', "Kershaw: looking down the road from the stone house, a large wheat-field was seen, and in rear of it the enemy's main line", base=1)
    r.el('unit', 'Anderson, Kershaw, Semmes; Caldwell’s II Corps division (Cross, Kelly, Zook, Brooke)', "Kershaw reports; Caldwell reports for his division of the Second Corps; Cross, Kelly, Zook and Brooke are his brigade commanders (the plan's names)", DOC, PART, ['k_wheat', 'ca_46'])
    r.gap('action', 'Confederates drive the defenders from the Wheatfield;', 'The Confederates drive the defenders from the Wheatfield', tier=INF, note='not stated in the passages read')
    r.el('action', 'Caldwell arrives and counterattacks.', 'Caldwell: between 4 and 6 o\'clock I received orders to report with my command to General Sykes', DOC, PART, ['ca_46'], note='the order to report is stated; the arrival and the counterattack are not in the passage')
    r.gap('plan note', 'Wheat was standing and was cut and trampled in the fighting; height about 3.5-4.5 ft (inferred from agricultural knowledge; Pfanz via forum).', 'The wheat was standing and was cut and trampled in the fighting; its height about 3.5 to 4.5 ft', tier=INF, note='a large wheat-field is documented (Kershaw); the height is inferred and rests on a forum')
    return r


def T2_164():
    r = R('T2-164', tags='13NY')
    r.el('time', 'Jul 2 ~17:30', 'At about 5.30 p. m. my ammunition became exhausted', base=1)
    r.el('place', 'Cemetery Hill', 'Wheeler was assigned a position on Cemetery Hill, on the left wing of the batteries of the corps', base=2)
    r.el('unit', 'Wheeler’s 13th NY Battery', 'Wheeler reports for his battery; the battery was on the left wing of the corps batteries', base=2)
    r.el('action', 'Relieved for ammunition.', 'At about 5.30 p. m. my ammunition became exhausted and you sent another battery to relieve me', base=1)
    return r


def T2_165():
    r = R('T2-165', tags='SS2; CHAM; W-LRT; HN-LRT')
    r.cite_re('c_haz', 1, r"informing me that this was the extreme left of .{1,6} general line, and that a desperate attack was expected in order to turn that position, concluding by telling me I was to .hold that ground at all hazards", expect='R196')
    r.cite_re('c_right', 1, r"In order to .{0,3}ommence by making my right firm, I formed my regiment on the right into line", expect='R196')
    r.cite_re('c_ref', 1, r"refusing. my left wing, so that it was nearly at right angles with my right", expect='R196')
    r.cite_re('c_wood', 1, r"Captain Woodward, commanding the Eighty-third Pennsylvania Volunteers, on my right, gallantly maintaining his fight", expect='R196')
    r.cite_re('c_bay', 1, r"At that crisis, I ordered the bayonet", expect='R196')
    r.cite_re('c_wheel', 1, r"swinging forward our left, we made an extended .{1,3}right wheel", expect='R196')
    r.cite_re('c_sharp', 1, r"ptain Morrill with his skirmishers .{1,3}sent out from my left flank.{1,3}, with some dozen or fifteen of the U\. S\. Sharpshooters who had put themselves under his direction, fell upon the enemy as they were breaking", expect='R196')
    r.cite_re('c_400', 1, r"Four hundred prisoners, including two field and several line officers, were sent to the rear\. These were mainly from the Fifteenth and Forty-seventh Alabama Regiments", expect='R196')
    r.cite_re('c_25', 1, r"we laid hold of 25 prisoners, among them a staff officer of General", expect='R196')
    r.cite_re('c_386', 1, r"We went into the fight with 386, all told .{1,3} 358 guns", expect='R196')
    r.cite_re('c_136', 1, r"The loss, so far as I can ascertain it, is 136 .{1,3} 30 of whom were killed", expect='R196')
    s_m = r.look('Lieutenant Melcher charging from the centre; Company B behind a stone wall; the Alabamians low on ammunition', r"melcher|(alabama).{0,200}(ammunition).{0,100}(low|exhausted|out)|(company b|morrill).{0,200}(stone wall)", read=None)
    r.el('time', 'Jul 2 ~17:30', 'Chamberlain: the cannonade near 4 p. m. started the movement; he gives no clock time for the bayonet charge', DOC, PART, ['c_bay'], note='17:30 is single-sourced in the plan (range 17:30 to 18:15 in B.2.5)')
    r.el('place', 'Little Round Top crest', "Chamberlain: the southern slope of Little Round Top, the extreme left of our general line, to be held at all hazards", DOC, PART, ['c_haz'], note="the southern slope, not the crest")
    r.el('unit', '20th Maine; 15th and 47th Alabama', 'Chamberlain reports for the 20th Maine; the 400 prisoners were mainly from the Fifteenth and Forty-seventh Alabama Regiments, with some of the Fourth and Fifth Texas', DOC, SUP, ['c_haz', 'c_400'])
    r.el('action', 'Chamberlain forms his right first, then refuses the left;', 'To make my right firm I formed my regiment on the right into line; I stretched my regiment to the left and refused my left wing so that it was nearly at right angles with my right', DOC, SUP, ['c_right', 'c_ref'])
    r.el('action', 'Company B (Morrill) detached as skirmishers toward Round Top; line at nearly right angles;', 'I immediately detached Company B, Captain Morrill commanding, to extend from my left flank across this hollow as a line of skirmishers; my left wing was nearly at right angles with my right', DOC, SUP, ['c_mor', 'c_ref'])
    r.el('action', 'the 83rd PA (Woodward) coordinates.', 'Captain Woodward, commanding the Eighty-third Pennsylvania Volunteers, on my right, made his movements conform to my necessities', DOC, SUP, ['c_wood'])
    r.gap('action', 'Alabamians low on ammunition.', 'The Alabamians are low on ammunition', search=[s_m], tier=INF, note="Chamberlain says his own ammunition was exhausted; the Alabamians' state is not in the report")
    r.el('action', 'Chamberlain orders a bayonet charge with an extended right wheel;', 'At that crisis, I ordered the bayonet; holding fast by our right and swinging forward our left we made an extended right wheel', DOC, SUP, ['c_bay', 'c_wheel'])
    r.gap('action', 'Lt. Melcher charges from the center;', 'Lieutenant Melcher charges from the center', search=[s_m], tier=INF, note="Melcher is not named in Chamberlain's report")
    r.el('action', 'Company B and 12-15 US Sharpshooters hit the Alabamians from the flank.', "Captain Morrill with his skirmishers, with some dozen or fifteen of the U. S. Sharpshooters who had put themselves under his direction, fell upon the enemy as they were breaking", DOC, SUP, ['c_sharp'])
    r.el('plan note', 'Clock time 17:30 is single-sourced (SS2); neither Chamberlain’s report nor Wikipedia gives one (B.2.5 range 17:30-18:15).', 'Chamberlain gives no clock time for the charge (the near 4 p. m. is the cannonade)', DOC, SUP, ['c_bay', 'c_haz'], note='the report holds no hour for the charge; the range 17:30 to 18:15 is the plan\'s')
    r.el('plan note', 'Prisoners 218-368 (SS2) vs 400 plus 25 on the night advance (Chamberlain).', 'Chamberlain: four hundred prisoners were sent to the rear; at the night advance 25 more were taken', DOC, CONF, ['c_400', 'c_25'], scenario=[], note='218 to 368 (a secondary source) against 400 and 25 (the report)')
    r.el('plan note', '20th Maine strength 385 vs 386 (358 guns); losses 136.', 'Chamberlain: we went into the fight with 386, all told, 358 guns; the loss is 136, 30 of whom were killed', DOC, CONF, ['c_386', 'c_136'], scenario=[], note='385 (a secondary source) against 386 (the report); the loss of 136 is stated')
    r.el('plan note', 'The sharpshooters: 2nd USSS (W-LRT) vs ‘US Sharpshooters’ (Chamberlain).', "Chamberlain names the U. S. Sharpshooters (some dozen or fifteen); the 2nd regiment is the plan's identification from another source", DOC, CONF, ['c_sharp'], scenario=[])
    r.gap('plan note', 'Chamberlain also used a stone wall for Co. B.', 'Chamberlain also used a stone wall for Company B', search=[s_m], tier=INF, note="Chamberlain mentions rude shelters of loose rocks; a stone wall for Company B is not in the passages read")
    return r


def T2_167():
    r = R('T2-167', tags='W-D2; NPS9; SS2')
    r.cite_re('gr_pris', 1, r"here, too, the gallant general was severely w.{0,3}unded and subsequently made prisoner", expect='R')
    s_b = r.look("Barksdale's 1,600 men; Wofford behind him; Bucklyn's battery overrun", r"barksdale.{0,300}(1,?600|sixteen hundred)|bucklyn.{0,300}(overrun|captured|lost)", read="1 hit, read: Meade's dispatch of Jul 4 (Barksdale's dead body within our lines; we have sent off about 1,600 prisoners); the 1,600 are prisoners, not Barksdale's men. No hit gives Barksdale's strength or an overrun Bucklyn's battery")
    r.el('time', 'Jul 2 ~17:30', "Kershaw: arriving at the school-house on the road crossing the Emmitsburg road by the peach orchard, then in possession of the enemy, the lieutenant-general commanding directed me (no hour in the quoted words)", DOC, PART, ['k_sch'], note='Kershaw puts Barksdale shortly after about 16:00')
    r.el('place', 'Peach Orchard to Trostle farm', 'Kershaw: the school-house on the road crossing the Emmitsburg road by the peach orchard', DOC, PART, ['k_sch'], note='the Trostle farm is not named')
    r.el('unit', 'Barksdale (Mississippi) and Wofford (Georgia)', 'Kershaw: the lieutenant-general commanding directed (Barksdale and Wofford are not in the quoted words)', DOC, PART, ['k_sch'])
    r.el('action', 'Attack the Peach Orchard salient; the 21st Mississippi meets the 2nd NH, 141st PA (Madill) and 68th PA;', "Kershaw reached the school-house by the peach orchard 'then in possession of the enemy'; the 21st Mississippi is in the order of battle (Barksdale's brigade); the meeting with the 2nd NH, 141st PA and 68th PA is not in the passages", DOC, PART, ['k_sch'])
    r.gap('action', 'Bucklyn’s battery is overrun;', "Bucklyn's battery is overrun", search=[s_b], tier=INF)
    r.el('action', 'Graham’s brigade (which includes the 114th PA, Collis Zouaves) collapses and Graham is captured.', "Carr: his left held until the regiment on his left (the Collis Zouaves, First Division) gave way; a regimental report: here, too, the gallant general (Graham) was severely wounded and subsequently made prisoner", DOC, PART, ['ca_col', 'gr_pris'], note="Graham's wounding and capture and the Collis Zouaves giving way are stated; the collapse of the whole brigade is not")
    r.gap('plan note', 'Barksdale’s 1,600 men; Wofford behind him. Humphreys’s ~1,000 broken over 500 yards.', "Barksdale's 1,600 men; Wofford behind him; Humphreys's about 1,000 broken over 500 yards", search=[s_b], tier=INF, note="the strengths are in no held text; Humphreys's division is the only unit named in the second figure")
    return r


def T2_168():
    r = R('T2-168', tags='SS2')
    r.el('time', 'Jul 2 ~18:00', "Alexander: I ordered up my two remaining batteries, Jordan's and Woolfolk's, just before the enemy ceased his fire (no hour)", base=1, support=PART)
    r.el('place', 'Seminary Ridge', "Alexander's artillery (the passage does not name Seminary Ridge or the Emmitsburg road)", DOC, PART, ['al_two'])
    r.el('unit', 'Alexander’s artillery', 'Alexander reports for his battalion', DOC, SUP, ['al_two'])
    r.gap('action', 'Six batteries moved forward to the Emmitsburg Road.', 'Six batteries moved forward to the Emmitsburg road', tier=INF, note='Alexander orders up two remaining batteries in the passage; the count of six is in no held text')
    return r


def T2_169():
    r = R('T2-169', tags='CWE-9MA; CWN-9MA; SS-TROSTLE; SS2; NPS9')
    r.cite_re('hu_big', 1, r"came up from the Artillery Reserve with three batteries.{0,40}Bigelow.s \(Ninth Massachusetts, four 12-pounders\)", expect='R028')
    r.cite_re('mc_545', 1, r"at about a quarter to 6 o.clock the enemy.s infantry gained possession of the woods immediately on the left of my line of batteries", expect='R318')
    r.cite_re('mc_hold', 1, r"I gave Captain Bigelow orders to hold his position as long as possible at all hazards, in order to give me time to form a new line of artillery", expect='R318')
    r.cite_re('mc_four', 1, r"he was forced to leave four guns and retire\. Two guns under command of Lieutenant Milton were taken safely to the rear", expect='R318')
    r.cite_re('mil_walls', 1, r"we retired 300 yards, until we reached a position near which two stone walls met at an obtuse angle\. This position, without infantry support and under an enfilading artillery fire, we were ordered to hold at all hazards", expect='R320')
    r.cite_re('mc_400', 1, r"I formed a new line of artillery about 400 yards to the rear", expect='R318')
    s_t = r.look("the Trostle barn shell hole, dead horses in the yard; sponge staffs and handspikes; 92 canister rounds", r"trostle|(sponge.?staffs?|hand.?spikes?).{0,200}(bigelow|mississippi)|bigelow.{0,400}(sponge|handspike|92 rounds)", read=None)
    r.el('time', 'Jul 2 ~18:00', "McGilvery: at about a quarter to 6 o'clock the enemy's infantry gained possession of the woods on the left of my line of batteries", DOC, PART, ['mc_545'], note='16:30 to 18:30 is the plan\'s range; the 5.45 p. m. event is documented')
    r.gap('place', 'Trostle farm', "The battery's position is at the Trostle farm", search=[s_t], tier=INF, note='McGilvery does not name the farm')
    r.el('unit', '9th Massachusetts Battery (Bigelow, six Napoleons, 110 men)', "Hunt: Bigelow's (Ninth Massachusetts, four 12-pounders); McGilvery: Captain Bigelow left four guns and two guns were taken safely to the rear (six guns in all)", DOC, CONF, ['hu_big', 'mc_four'], scenario=[], note="six guns (McGilvery's four left and two brought off) against four 12-pounders (Hunt's roster); 110 men is in no held text")
    r.el('action', 'Fires 16:30-18:00 on the Wheatfield Road shelling Confederate batteries and canistering Kershaw;', 'McGilvery: Captain Bigelow retired by prolonge, firing canister', base=1, support=PART, note='canister is stated; the hours, the road and Kershaw are not')
    r.gap('plan note', 'Casualties: 8 killed, 18 wounded, 2 missing, 65 horses (CWE) vs 80 of 88 horses and 4 of 6 guns lost', 'Casualties: 8 killed, 18 wounded, 2 missing, 65 horses (CWE) against 80 of 88 horses and 4 of 6 guns lost', tier=INF, search=[s_t], note="McGilvery: one officer killed and the others wounded, more than half his men killed or wounded, horses all shot down, four guns left; no figure of 8, 18, 65 or 80")
    r.el('action', 'withdraws by prolonge about 400 yards; second position at the stone wall near the Trostle house about 18:00-18:30, ordered by McGilvery to hold;', "McGilvery: Captain Bigelow retired by prolonge, firing canister; I gave Captain Bigelow orders to hold his position as long as possible at all hazards; Milton (the battery's lieutenant): we retired 300 yards to a position near which two stone walls met at an obtuse angle, ordered to hold at all hazards; McGilvery formed a new line of artillery about 400 yards to the rear", DOC, PART, ['mc_pro', 'mc_hold', 'mil_walls', 'mc_400'], note="the order to hold at all hazards at a position by two stone walls meeting at an obtuse angle is stated by Milton and McGilvery; the withdrawal of 300 yards is Milton's, the 400 yards is McGilvery's new line; 'the Trostle house' and the hours are not stated")
    r.gap('action', 'overrun by the 21st Mississippi in hand-to-hand fighting, forced back about 18:30. Gunners use sponge staffs and handspikes. McGilvery gains about 30 minutes. Williams’s division later recaptures the guns.', "Overrun by the 21st Mississippi in hand-to-hand fighting, forced back about 18:30; gunners use sponge staffs and handspikes; McGilvery gains about 30 minutes; Williams's division later recaptures the guns", search=[s_t], tier=INF, note="McGilvery: forced to leave four guns and retire; the 21st Mississippi, the hour, the handspikes and the recapture are not in the passages read")
    r.gap('plan note', '(CWN). Solid shot fired low for ricochet, then canister; about 3 tons of ammunition including 92 canister rounds. Trostle barn: shell hole on the south side, bullet marks on the east; 16+ dead horses in the yard, 100+ on the farm.', 'Solid shot fired low for ricochet, then canister; about 3 tons of ammunition including 92 canister rounds; the Trostle barn shell hole and bullet marks; 16+ dead horses in the yard, 100+ on the farm', search=[s_t], tier=INF, note='modern pages; no held text')
    return r


def T2_170():
    r = R('T2-170', tags='SS2; W-D2; NPS9')
    r.cite_re('pro_s', 1, r"near 7 p\. m\. .{1,8}that Sickles was struck by a cannon-ball that tore off his right leg", expect='R006')
    r.el('time', 'Jul 2 ~17:30 to 18:00', "Birney: at 6 o'clock I found Major-General Sickles seriously wounded; a pro-Sickles communication: near 7 p. m. Sickles was struck by a cannon-ball", DOC, CONF, ['bi_6', 'pro_s'], scenario=['A', 'B', 'C'], note='about 17:30, about 18:00 and about 19:00 are carried; Birney found him wounded at 6 o\'clock')
    r.gap('place', 'Near the Trostle barn', 'Sickles is wounded near the Trostle barn', tier=INF, note='not in the passages read')
    r.el('unit', 'Sickles', 'Birney: Major-General Sickles seriously wounded, who at his request gave Birney the command of the troops', base=1)
    r.el('action', 'Wounded in the right leg (cannonball per Wikipedia; shot to the right knee per NPS); leg amputated that night.', 'A communication printed with the correspondence: Sickles was struck by a cannon-ball that tore off his right leg; Birney: seriously wounded', DOC, CONF, ['pro_s', 'bi_6'], scenario=[], note='cannon-ball against a shot to the right knee: a modern disagreement; the amputation that night is not in the passages read')
    r.el('plan note', 'Time about 18:00 (SS2) vs 17:30-18:00 (W-D2). Command afterward: Birney (W-D2) vs Hancock put in command of III Corps as well (SS2).', "Birney: at 6 o'clock I found General Sickles seriously wounded and, at his request, took command of the troops", DOC, CONF, ['bi_6'], scenario=['A', 'B', 'C'], note="Birney took command at Sickles's request (W-D2's reading); Hancock's command of the Third Corps is in the other row of the plan")
    return r


ROWS = [T2_161, T2_163, T2_164, T2_165, T2_167, T2_168, T2_169, T2_170]
