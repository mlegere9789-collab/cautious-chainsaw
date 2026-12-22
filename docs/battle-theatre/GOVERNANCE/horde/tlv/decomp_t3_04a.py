"""T3 series, batch 4 part a (T3-085 to T3-101, selected rows): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'
SLW = "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3"


def T3_085():
    r = R('T3-085', tags='W-ECF; W-D3; ABT-CUSTER; ST-GREGG; STU-RPT')
    s_x = r.look("the East Cavalry Field fight: McIntosh on Hampton's right, Miller's 3rd Pennsylvania and 1st New Jersey, 10 guns, 40 minutes, totals 3,250 and 3,430, casualties 254, 181 and 56", r"(3,250|3,430)|(254|181)\s+(killed|casualties)|Miller.{0,100}(3d|Third)\s+Pennsylvania.{0,200}(First|1st)\s+New\s+Jersey", read="4 hits, all read: 3,250 enlisted men sent as prisoners from Winchester (June) and three index entries with page numbers; none is a total of the forces or the casualties of the East Cavalry Field")
    r.reuse('st_2w', 'gr_7mi', 'ki_998')
    r.el('time', 'Jul 3 ~13:30-13:45', "Gregg: during the skirmish the enemy brought a column for a charge, met by the Seventh Michigan; Kilpatrick: at 10 a. m. moved out; the reports give no hour of 13:30 to 13:45 and have the enemy withdrawing at dark", DOC, CONF, ['gr_7mi', 'ki_998'], scenario=['row', 'OR'], note="the row's about 40 minutes of intense fighting is not in the reports; the main fight is carried with its scenarios in row T3-079")
    r.el('place', 'East Cavalry Field', "Gregg: the right of the line, north of the Hanover turnpike; East Cavalry Field is not named", DOC, PART, ['gr_7mi'])
    r.el('unit', 'McIntosh (right of Hampton); Capt. William E. Miller’s 3rd PA and 1st NJ (left, from north of the Lott house); Union horse artillery (10 guns, ABT- CUSTER)', "Gregg: the First New Jersey, the Third Pennsylvania and the First Maryland of the First Brigade; the positions and the ten guns are in no passage read", DOC, PART, ['gr_7mi'], search=[s_x])
    r.el('action', 'Flank attacks; the Confederates withdraw after about 40 minutes of intense fighting.', "Gregg: the charge of the column was met by the Seventh Michigan, but not successfully; the withdrawal of the enemy is at dark in the reports", DOC, CONF, ['gr_7mi'], scenario=['row', 'OR'], search=[s_x])
    r.el('action', 'Stuart: Jenkins’s brigade out of ammunition; Hampton wounded twice.', "Stuart: my command was increased by the addition of Jenkins' brigade, supplied with but 10 rounds of ammunition; Brigadier-General Hampton was seriously wounded twice in this engagement", DOC, SUP, ['st_2w'], note='Jenkins\' brigade is quoted in row T3-001')
    r.gap('count', 'Totals: Union about 3,250 vs Confederate about 3,430 plus 13 guns; casualties Union 254 (219 Custer’s brigade), Confederate 181; Gregg division 56.', 'Totals: Union about 3,250 against Confederate about 3,430 plus 13 guns; casualties Union 254 (219 of Custer\'s brigade), Confederate 181; Gregg division 56', search=[s_x], tier=INF, note="not in the reports (Gregg's own loss is given for both days)")
    r.gap('plan note', 'CONFLICT: main fight ~15:00 per W-D3, ABT- CUSTER (Hampton charge ~15:00, about 2,000 horsemen vs about 1,900 Michigan troopers) and ST-GREGG (Custer relieved ~14:00, reserves charge ~15:00). The 15:00 may reuse the infantry- charge time; 13:00 is the primary anchor (inferred). Pennington, Randol, 1st Md Bn (CS), Chambliss detail: gap.', "The main fight at about 15:00 (several secondary sources), about 2,000 horsemen against about 1,900 Michigan troopers; Pennington, Randol, the 1st Maryland Battalion (CS) and Chambliss detail", search=[s_x], tier=INF, note="carried with the scenarios of row T3-079")
    return r


def T3_086():
    r = R('T3-086', tags='W-PC; HISNOW; CWN-FUZE; ABT-ART')
    r.reuse('mg_140')
    r.cite_re('mg_over', 1, r"most of the projectiles passing from 30 to 100 feet over our lines", expect='R318')
    r.cite_file('has_fz', 'tmp/library/ws9/HASKELL-1908__battleofgettysbu00haskuoft_djvu.txt', ['How glad we were that the enemy were no better gunners, and that they cut the shell fuses too long'], 'HASKELL-1908', 'F. A. Haskell, The Battle of Gettysburg (1908)', '104', 'the page number [104] is printed in the text before the passage', evidence_class='Tier 3: account written years later (one witness, carried at inferred)')
    s_f = r.look_lib("Confederate fuzes burning long (Selma and Charleston lots), bursts 150 to 200 yards beyond, the Richmond laboratory explosion, smoke hiding the fall of shot, the loudest man-made sound", r"(Selma|Charleston).{0,200}(fuze|fuse)|(fuze|fuse).{0,200}(too\s+long|burn(ed)?\s+long)|(laboratory).{0,100}(explosion|Richmond)|loudest.{0,60}sound", roots=('tmp/library/ws9', 'tmp/library/misc', 'tmp/library/web'), read="4 hits in 3 files, all read: a passage on Charleston harbor in the Southern Historical Society Papers (unrelated); a Union major's report of a June skirmish (the shell fuses too long, the shell exploding just beyond us); Haskell (1908) twice: the enemy cut the shell fuses too long. None names the Selma or Charleston lots, the Richmond laboratory or the loudest sound")
    r.el('time', 'Jul 3 13:30-15:00', "McGilvery: at about 12.30 the enemy opened; this fire was very rapid and inaccurate, most of the projectiles passing from 30 to 100 feet over our lines", DOC, PART, ['mg_140'], note='no hour of 13:30 to 15:00 in the passage')
    r.el('place', 'Whole field, esp. Cemetery Ridge rear', "McGilvery: most of the projectiles passing from 30 to 100 feet over our lines", DOC, PART, ['mg_over'])
    r.el('unit', 'Confederate gunners', "McGilvery: the enemy's fire from at least one hundred and forty guns", DOC, SUP, ['mg_140'])
    r.el('action', 'Smoke hangs low in nearly windless heat and hides fall of shot for both sides;', 'Smoke hangs low in nearly windless heat and hides the fall of shot for both sides', INF, X, (), search=[s_f], note="no report read for this row states it")
    r.el('action', 'many rounds fly long into the Union rear.', "McGilvery: the fire was very rapid and inaccurate, most of the projectiles passing from 30 to 100 feet over our lines", DOC, SUP, ['mg_140', 'mg_over'])
    r.el('action', 'Confederate fuzes burn long (Selma/Charleston replacements about 1 s longer; bursts 150-200 yd beyond intended); others report shells falling short.', "Haskell (1908): the enemy cut the shell fuses too long; McGilvery: most of the projectiles passing from 30 to 100 feet over our lines; the Selma and Charleston lots, the 1 second and the 150 to 200 yards are not in these texts", INF, PART, ['d_has_fz', 'mg_over'], search=[s_f], note='a memoir of 1908, one witness; long fuzes are stated, the lots and the figures are not; shells falling short are not in these texts')
    r.gap('action', 'The cannonade is called possibly the loudest man- made sound on the continent.', 'The cannonade is called possibly the loudest man-made sound on the continent', search=[s_f], tier=INF)
    r.gap('plan note', 'Fuze defect: long (History Is Now, secondary) vs short or over (ABT-ART). Richmond laboratory explosion Mar 1863 (CWN- FUZE) vs Apr 1863 (History Is Now). Model burst error biased +150- 200 yd with some duds (inferred).', 'The fuze defect (long against short or over); the Richmond laboratory explosion in March or April 1863; a burst error biased by 150 to 200 yards with some duds', search=[s_f], tier=INF, note="the plan's own note; the bias is an inferred model parameter")
    return r


def T3_087():
    r = R('T3-087', tags='W-PC; SS-LEIS; HN-THUNDER; ECW-HOSP')
    r.cite_re('no_hq', 1, r"The station at Round Top was once, and that at General Meade.s headquarters twice, broken up by the rapid advance of the enemy and the severity of the fire", expect='R017')
    s_l = r.look_lib("the Leister house hit by overshots, 17 dead horses, apple trees destroyed, 2 tons of hay lost, the house and barn as an aid station", r"Leister.{0,400}(horse|shot|shell|hay|aid\s+station|apple)", roots=('tmp/library/town', 'tmp/library/medical', 'tmp/library/ws9', 'tmp/library/web/nps'), read="1 hit in 2 copies of one file, read: a caption of a Historic Structure Report on the Leister barn (north elevation, hay loft door); no overshots, dead horses, hay or aid station of Jul 3")
    r.el('time', 'Jul 3 ~13:00-15:00 (bombardment)', "Norton: the signal station at General Meade's headquarters was twice broken up by the severity of the fire (during the fight)", DOC, PART, ['no_hq'], note='no hour in the passage')
    r.el('place', 'Leister house (Meade HQ), Taneytown Rd', "Norton: General Meade's headquarters; the Leister house and the Taneytown road are not named", DOC, PART, ['no_hq'], search=[s_l])
    r.el('unit', 'Meade and staff; horses in the yard', "Norton: the station at General Meade's headquarters", DOC, PART, ['no_hq'], search=[s_l])
    r.gap('action', 'Hit by overshots; many shot holes, porch supports and steps knocked down, a shell breaks a bedstead; 17 dead horses in the yard; apple trees destroyed, a peach tree dies; all fence rails burned (Jul 2-3); 2 tons of hay lost; spring spoiled.', 'The house is hit by overshots with many shot holes; 17 dead horses in the yard; trees destroyed; all fence rails burned; 2 tons of hay lost; the spring spoiled', search=[s_l], tier=INF, note="Norton gives the fire on the headquarters; the details are in no held text")
    r.gap('action', 'Meade is evacuated to Powers Hill. After the firing ceases the house and barn serve as an aid station.', 'Meade is evacuated to Powers Hill; after the firing ceases the house and barn serve as an aid station', search=[s_l], tier=INF)
    r.gap('plan note', 'Meade HQ casualties not found.', 'The casualties at Meade headquarters', tier=INF, note="the plan's own statement")
    return r


def T3_089():
    r = R('T3-089', tags='CWN-BIGELOW; SS-HAZLETT; W-MCG')
    r.reuse('mc_four')
    r.cite_re('ma_hz', 1, r"First Lieut\. B\. F\. Rittenhouse says: The battery had been engaged only about an hour, when First Lieut\. Charles E\. Hazlett \(who .{3,14} the battery\) was shot in the head", expect='R221')
    s_g = r.look("McGilvery's batteries on Jul 3 by name and 39 guns in eight batteries; hauling Hazlett's guns by hand", r"(thirty-nine|39)\s+guns.{0,200}(eight|batter)|hauled\s+by\s+hand|by\s+hand.{0,100}(Round\s+Top|Hazlett)", read=None)
    r.el('time', 'Jul 3 cannonade', "McGilvery: at about 12.30 the enemy opened; Rittenhouse: the battery had been engaged about an hour when Hazlett was shot (Jul 2)", DOC, PART, ['mc_four', 'ma_hz'], note="Hazlett's wound is of Jul 2; the cannonade of Jul 3 is in McGilvery's report")
    r.el('place', 'Plum Run line / Little Round Top', "McGilvery's line and Hazlett's battery on Little Round Top (the names Plum Run and Little Round Top are in other passages)", DOC, PART, ['mc_four', 'ma_hz'])
    r.el('unit', 'McGilvery’s batteries (Hart’s 15th NY, Phillips, Bigelow’s remnant and others, 6-23 guns varying); Hazlett’s Btry D 5th US (now Lt. Rittenhouse, six 10-pdr Parrotts)', "McGilvery: he was forced to leave four guns and retire (Bigelow); Rittenhouse: Hazlett's battery, Hazlett shot in the head", DOC, CONF, ['mc_four', 'ma_hz'], scenario=['row', 'McGilvery'], search=[s_g], note="the row's 6 to 23 guns against McGilvery's 39 guns in eight batteries (his own report); Bigelow's battery is not in his list")
    r.gap('action', 'Hold the Plum Run line and the hilltop; Hazlett’s battery, hauled by hand up the slope, supports against Longstreet’s assault; one officer and 8 men killed, 5 wounded (14 total across the battle).', "Hold the Plum Run line and the hilltop; Hazlett's battery, hauled by hand up the slope, supports against Longstreet's assault; one officer and 8 men killed, 5 wounded (14 in all)", search=[s_g], tier=INF, note="the hand-hauling and the 14 casualties are not in the reports read")
    r.gap('plan note', 'McGilvery’s July 3 battery list by name: gap. Bigelow’s 9th Mass.: only two serviceable guns under Milton in Ziegler’s Grove on Jul 3.', "McGilvery's battery list for Jul 3 by name; Bigelow's 9th Massachusetts with only two serviceable guns under Milton in Ziegler's Grove on Jul 3", tier=INF, note="the plan's own notes; Milton is in row T2-169")
    return r


def T3_090():
    r = R('T3-090', tags='HN-SPANG; ECW-HOSP; LETT')
    s_g = r.look_lib("the Granite Schoolhouse hospital of the First Division, Second Corps, moving toward McAllister's Mill, and Assistant Surgeon Moore mortally wounded", r"Granite\s+School.{0,300}(hospital|Second\s+Corps)|Moore.{0,200}(assistant\s+surgeon).{0,200}(mortally|died|killed)", roots=('tmp/library/medical', 'tmp/library/town', 'tmp/library/or27', 'tmp/library/web/nps'), read=None)
    r.gap('time', 'Jul 3 after overshots', 'On Jul 3 after the overshots', search=[s_g], tier=INF, note="the plan's own note: hour not given")
    r.gap('place', 'Granite Schoolhouse (1st Div, II Corps hospital); near Two Taverns', 'The Granite Schoolhouse (First Division, Second Corps hospital) near Two Taverns', search=[s_g], tier=INF)
    r.gap('unit', 'Hospital staff; Asst. Surg. Moore (mortally hit); V Corps 3rd Div', 'The hospital staff; Assistant Surgeon Moore (mortally hit); the Fifth Corps Third Division', search=[s_g], tier=INF)
    r.gap('action', 'The schoolhouse hospital moves toward McAllister’s Mill after overshots; Moore is mortally wounded (dies Jul 6).', "The schoolhouse hospital moves toward McAllister's Mill after overshots; Moore is mortally wounded and dies Jul 6", search=[s_g], tier=INF)
    r.gap('plan note', 'Hour not given.', 'The hour', tier=INF, note="the plan's own statement")
    return r


def T3_092():
    r = R('T3-092', tags='ECW-HUNT; W-HUN; W-PC')
    r.reuse('hu_230')
    r.cite_re('hu_repl', 1, r"I then sent orders for such batteries as were necessary to replace exhausted ones", expect='R028')
    r.el('time', 'Jul 3 ~14:00', 'Hunt: about 2.30 p. m. I directed that the fire should be gradually stopped; I then sent orders for such batteries as were necessary to replace exhausted ones', DOC, PART, ['hu_230', 'hu_repl'], note="the replacement follows about 14:30, later than the row's about 14:00")
    r.el('place', 'Cemetery Ridge', "Hunt: the batteries of the Union line", DOC, PART, ['hu_repl'])
    r.el('unit', 'Hunt', 'Hunt', DOC, SUP, ['hu_repl'])
    r.el('action', 'Pulls several batteries back so the Confederates will think them destroyed, replacing them with ... reserve guns;', "Hunt: I sent orders for such batteries as were necessary to replace exhausted ones; the aim of making the Confederates think them destroyed is not in the report", DOC, PART, ['hu_repl'], note="the replacement is stated; the deception motive is in the postwar accounts")
    r.gap('action', 'Hunt later holds that keeping up long-range fire would have prevented the charge.', 'Hunt later holds that keeping up long-range fire would have prevented the charge', tier=INF, note="not in the report of July 1863 (a later argument of Hunt)")
    return r


def T3_094():
    r = R('T3-094', tags='W-PC; HUNT; ABT-ART; CABELL; 13NY; IB-HAZARD')
    r.reuse('hu_230', 'ha_145', 'ca_20')
    r.cite_re('hz_hq', 1, r"At 1 p\. m\. the artillery of the enemy opened along the whole line.{1,160}and for an hour and a quarter we were subjected to a very warm artillery fire", expect='R132')
    r.cite_re('wh_13', 1, r"During the heavy cannonade from 1 to 3 p\. m\., I lost some horses", expect='R266')
    r.cite_re('cab_2h', 2, r"For over two hours the cannonading on both sides was almost continuous", expect='R435')
    r.el('time', 'Jul 3 ~14:00 (end per Hess)', "Hunt: about 2.30 p. m.; Hancock: after an hour and forty-five minutes the fire became less furious; Hazard: for an hour and a quarter we were subjected to a very warm fire; Wheeler: the heavy cannonade from 1 to 3 p. m.; Cabell: over two hours", DOC, CONF, ['hu_230', 'ha_145', 'hz_hq', 'wh_13', 'cab_2h'], scenario=['A', 'B', 'C'], note="the end is carried as a range from about 14:00 to 15:00 and the duration from 1.25 hours to over two hours; no default; the animation anchor of the plan is inferred and is the owner's choice")
    r.el('place', 'Whole field', 'The whole field', DOC, PART, ['hz_hq'])
    r.el('unit', 'Both artilleries', 'The artillery of both armies', DOC, SUP, ['hz_hq', 'cab_2h'])
    r.el('action', 'Cannonade end values: about 14:00 (Hess, ‘essentially over’), 14:30 (Sears; Hunt’s report), about 15:00 (Coddington; Wikipedia; ABT).', "Hunt: about 2.30 p. m. the fire was directed to be gradually stopped; the end values of the secondary authors (14:00, 15:00) are in no report read", DOC, CONF, ['hu_230'], scenario=['A', 'B', 'C'])
    r.el('count', 'Duration from 45 minutes to over 2 hours; Wert: one hour most reliable; nearly two hours (NPS handbook; Cabell ‘over two hours’); about 1.25 hours at II Corps (Hazard); 13:00- 15:00 (Wheeler).', "Hazard: an hour and a quarter at the Second Corps; Hancock: one hour and forty-five minutes; Cabell: over two hours; Wheeler: from 1 to 3 p. m.", DOC, CONF, ['hz_hq', 'ha_145', 'cab_2h', 'wh_13'], scenario=['A', 'B', 'C'], note='durations in the reports of 1863 from about 1.25 hours to over two hours; Wert (one hour) and the NPS handbook are not in these reports')
    r.el('plan note', 'CONFLICT carried as a range 14:00-15:00. Preferred animation anchor: full exchange 13:00-13:40, Union slowdown from ~13:30- 14:00, lull and Union fire fading by 14:30, 14:30- 15:00 quiet before step-off (inferred, artillery note). Note the Eshleman clue below.', "The range carried is 14:00 to 15:00; the preferred anchor is the plan's inference; Eshleman: about thirty minutes after the signal guns the infantry moved forward (row T3-093)", INF, CONF, ['hu_230', 'ha_145'], scenario=['A', 'B', 'C'], note="the choice of a default is the owner's decision; not made here")
    return r


def T3_095():
    r = R('T3-095', tags='STRAT-MET; TF-WX; HN-HEAT')
    r.cite_file('jac3', SL, ['Thermometer readings: 7:00 a.m. 2:00 p.m. 9:00 p.m. 73 87 76'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.cite_file('jac3c', SL, ['at 2:00 p.m., only 4/ 10 of heavens are covered'], 'NPS-SLYDER-GUIDE', SLW, 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.el('time', 'Jul 3 14:00 reading', 'The guide quoting Jacobs: the thermometer at 2:00 p. m. read 87', INF, SUP, ['d_jac3'], note='a modern guide quoting a record not held')
    r.el('place', 'Pennsylvania College, Gettysburg', "Jacobs's record is the record of Pennsylvania College at Gettysburg", INF, PART, ['d_jac3'])
    r.el('unit', 'Rev. Prof. Michael Jacobs', 'Prof. Michael Jacobs recorded the weather (the guide)', INF, SUP, ['d_jac3'])
    r.el('action', '87 F, the highest of the battle and of July; 4/10 cloud.', "The guide quoting Jacobs: 87 at 2:00 p. m. on Jul 3 and only 4/10 of the heavens covered; that it is the highest of the battle and of July is not in the extract", INF, PART, ['d_jac3', 'd_jac3c'], note="the highest of July is a statement of the plan's weather sources")
    r.el('plan note', 'Shade temperature.', 'Shade temperature', INF, SUP, ['d_jac3'])
    return r


def T3_098():
    r = R('T3-098', tags='W-PC; NPS-H3; HISNOW; ALEX')
    r.cite_re('lo_360', 2, r"Upon riding over to Colonel Alexander.s position, I found that he had advised General Pickett that the time had arrived for the attack, and I gave the order to General Pickett to advance to the assault", expect='R430')
    r.cite_re('lo_amm', 2, r"I found then tha.{1,3} our supply of ammunition was so short that the batteries could not reopen", expect='R430')
    s_a = r.look("Alexander warning that at least 18 Union guns still fire and that resupply would take over an hour", r"(eighteen|18)\s+(guns|pieces).{0,200}(still|firing)|(more|over)\s+than\s+an\s+hour.{0,100}(ammunition|supply)", read=None)
    r.el('time', 'Jul 3 end of barrage', "Longstreet: upon riding over to Alexander's position I found that he had advised Pickett that the time had arrived for the attack", DOC, PART, ['lo_360'], note='no hour in the passage')
    r.el('place', 'Seminary Ridge', "Longstreet: Colonel Alexander's position", DOC, PART, ['lo_360'], note='Seminary Ridge is not named in the passage')
    r.el('unit', 'Alexander', 'Longstreet: Colonel Alexander', DOC, SUP, ['lo_360'])
    r.el('action', 'Warns that at least 18 Union guns still fire and that resupply would take over an hour; sends word to Pickett.', "Longstreet: Alexander had advised Pickett that the time had arrived; our supply of ammunition was so short that the batteries could not reopen; the 18 guns and the hour are not in the report", DOC, PART, ['lo_360', 'lo_amm'], search=[s_a], note="the sending of word to Pickett is stated; the warning with its figures is a postwar account of Alexander")
    r.gap('action', 'Another account has Alexander reading the Union lull as success. Alexander’s report says the batteries held their positions through the afternoon.', "Another account has Alexander reading the Union lull as a success; Alexander's report says the batteries held their positions through the afternoon", search=[s_a], tier=INF, note="the alternative account has no report behind it")
    r.gap('plan note', 'No ammunition count found (gap).', 'The ammunition count', tier=INF, note="the plan's own statement")
    return r


def T3_099():
    r = R('T3-099', tags='NPS-ANGLE; SS-COPSE; WHN-CUSHING; W-PC')
    r.reuse('hall', 'curt')
    s_h = r.look("the height of the stone wall at the Angle (2 to 3 feet), the copse trees under ten feet, and Cushing's guns below the crest between the 71st and 72nd Pennsylvania with limbers and caissons in second and third lines", r"(two|2)\s+(or|to)\s+(three|3)\s+feet.{0,100}wall|(copse|clump).{0,200}(ten|10)\s+feet|Cushing.{0,300}(Seventy-first|Seventy-second).{0,200}(limber|caisson)", read=None)
    r.el('time', 'Jul 3 afternoon (hour not given)', 'The state of the works at the time of the charge on the afternoon of Jul 3', DOC, PART, ['hall'], note='no hour')
    r.el('place', 'Cemetery Ridge: copse and Angle (state at the time of the charge)', "Hall: the line of the Second Corps strengthened with rails, stones and earth during the night; the copse and the Angle are not named in the passages", DOC, PART, ['hall', 'curt'])
    r.el('unit', 'Webb’s brigade; Cushing’s Btry A', "Hall's brigade reports the strengthening; Webb's brigade and Cushing's battery are in other reports (rows T3-114 and T3-052)", DOC, PART, ['hall'])
    r.gap('action', 'Stone wall zig-zags around the Copse (trees under ten feet in 1863); wall at the Angle 2-3 ft;', 'The stone wall zig-zags around the Copse (trees under ten feet in 1863); the wall at the Angle is 2 to 3 ft', search=[s_h], tier=INF, note="the heights are in no held report")
    r.gap('action', 'Cushing’s guns just below the crest between the 71st and 72nd PA, limbers second line, caissons third.', "Cushing's guns just below the crest between the 71st and 72nd Pennsylvania, limbers in a second line, caissons in a third", search=[s_h], tier=INF)
    r.el('action', 'No documented rail breastworks: do not animate rail piles as documented.', "Hall: during the night the line was strengthened as much as possible with rails, stones and earth thrown up with sticks and boards; Curtis: one spade, the rails nearly covered with earth by daylight (the Hall sector)", DOC, CONF, ['hall', 'curt'], scenario=['row', 'OR Hall/Curtis'],
         note="the row's 'no documented rail breastworks' is contradicted for the Hall sector by two reports; whether this is at the Angle is not stated; the rule against animating rail piles at the Angle without a source stays")
    r.gap('plan note', 'Rail works on Cemetery Ridge: gap.', 'Rail works on Cemetery Ridge', tier=INF, note="the plan's own gap statement; Hall and Curtis report rails and earth on the Second Corps front (see the action above)")
    return r


def T3_100():
    r = R('T3-100', tags='W-PC; ABT-PC; NPS-H3; ESH')
    r.reuse('es_30')
    r.cite_re('pe_230', 2, r"At 2\.30 p\. m\. , the artillery fire having to some extent abated", expect='R441')
    r.cite_re('pe_adv', 2, r"order to advance was given, first by Major-General Pickett in person, and repeated by General Garnett", expect='R441')
    r.cite_re('we_3', 1, r"At 3 o.clock the enemy.s line of battle left the woods in our front", expect='R104')
    r.cite_re('lo_go', 2, r"I gave the order to General Pickett to advance to the assault", expect='R430')
    s_m = r.look("Pickett asking whether he should advance and Longstreet nodding consent", r"Pickett.{0,200}(shall|should)\s+I\s+(advance|go)|Longstreet.{0,100}(bowed|nodded)", read=None)
    r.el('time', 'Jul 3 ~14:00 (W-PC) or near 15:00 (ABT-PC, W- D3); Eshleman: ~30 min after the signal', "Peyton: at 2.30 p. m., the artillery fire having to some extent abated, the order to advance was given; Webb: at 3 o'clock the enemy's line of battle left the woods; Eshleman: about thirty minutes after the signal guns the infantry moved forward", DOC, CONF, ['pe_230', 'pe_adv', 'we_3', 'd_es_30'], scenario=['A', 'B', 'C', 'D', 'E'],
         note="14:30 (Peyton), about 15:00 (Webb), 30 minutes after the signal (Eshleman) and the row's 14:00 are carried; the decision record of conflict C-030 gives the window about 13:30 to 15:00; none chosen")
    r.el('place', 'Seminary Ridge woods', "Webb: the enemy's line of battle left the woods in our front", DOC, PART, ['we_3'])
    r.el('unit', 'Alexander, Pickett, Longstreet', "Longstreet: Colonel Alexander advised General Pickett; I gave the order to General Pickett to advance to the assault", DOC, SUP, ['lo_go'])
    r.el('action', 'Pickett asks if he should advance; Longstreet nods consent; Pickett orders the advance.', "Longstreet: I gave the order to General Pickett to advance to the assault; Peyton: the order to advance was given, first by Major-General Pickett in person", DOC, PART, ['lo_go', 'pe_adv'], search=[s_m], note="Pickett's question and Longstreet's nod are not in Longstreet's report; the order by Pickett is in Peyton's")
    r.el('plan note', 'CONFLICT on step-off: 14:00 (W-PC), near 15:00 (ABT-PC, W-D3), 15:00-15:30 (ABT map), and about 13:30 if Eshleman’s ‘about 30 minutes after the signal guns’ is read literally. If the cannonade ended 14:30 (Hunt), step- off at 14:00 is impossible. Preferred: ~15:00 (inferred; one source reusing an adjacent anchor). Lee/Pickett meeting disputed (Hess, Sears, Wert).',
         "The step-off hour: 14:30 (Peyton), 15:00 (Webb), about 13:30 (Eshleman read literally); Hunt had the cannonade end about 14:30; the row's preferred 15:00 is inferred; the Lee and Pickett meeting is in no report read", INF, CONF, ['pe_230', 'pe_adv', 'we_3', 'd_es_30'], scenario=['A', 'B', 'C', 'D', 'E'], note="the preference is the plan's inference; the choice of a default is the owner's decision")
    return r


def T3_101():
    r = R('T3-101', tags='W-PC; ABT-PC; NPS-H2; NPS-H3')
    r.reuse('lo_arr')
    r.cite_re('ha_15', 1, r"The whole attacking force is estimated to have exceeded 15,000 men", expect='R076')
    r.cite_re('fry', 2, r"with Archer.s brigade on the right, commanded by Col\. B\. D\. Fry.{1,120}Colonel Brockenbrough.s brigade on the left", expect='R')
    s_b = r.look("the brigade-level composition (Fry for Archer's, Lowrance for Scales's, Lang's Florida brigade) and Pickett's three brigades about 5,400 in a force of about 12,500", r"(Fry|Lowrance).{0,200}(Archer|Scales)|Lang.{0,100}Florida|(5,400|12,500)", read="13 hits, all read: contents entries of the reports of Lang, Scales and Lowrance; a June dispatch of 5,400 men at Point of Rocks and Frederick; and the reports of Pettigrew's division (Colonel Fry commanding Archer's brigade, wounded and taken; Archer's brigade on the right under Colonel B. D. Fry, Brockenbrough's on the left, Pettigrew's next). They give the brigade commanders of Pettigrew's division; no report read gives 5,400 or 12,500 for the assaulting force")
    r.el('time', 'Jul 3 ~14:45 (formation)', 'The formation before the step-off; no hour is stated in the passages', DOC, PART, ['lo_arr'], note="the decision record of conflict C-030 notes that the line was up before the step-off, so before the hour of the row")
    r.el('place', 'Seminary Ridge woods to Emmitsburg Rd', "Longstreet: Pickett's line to be the guide and to attack the line of the enemy's defenses; the woods and the road are in other passages", DOC, PART, ['lo_arr'])
    r.el('unit', 'Pickett’s division: Kemper (right), Garnett (left), Armistead (second line a few yd behind);', "Longstreet: Pickett's division was arranged, two brigades in the front line, supported by his third brigade ; the names of the brigade commanders are in other reports", DOC, PART, ['lo_arr'])
    r.el('unit', 'Pettigrew’s division: Fry (Archer’s), Marshall (Pettigrew’s), J. R. Davis, Brockenbrough; Trimble’s command (Pender’s div): Lane, Lowrance (Scales’s brigade; Scales wounded);', "Longstreet: Heth's division, under Brigadier-General Pettigrew, arranged in two lines, supported by part of Pender's division under Major-General Trimble; the brigade commanders are not in these passages", DOC, PART, ['lo_arr', 'fry'], search=[s_b])
    r.el('unit', 'Wilcox (Ala.) and Lang (Fla.) on the right flank', "Longstreet: Wilcox's brigade was ordered to move in rear of Pickett's right flank to protect it; Lang is not named in the passage", DOC, PART, ['lo_arr'], search=[s_b])
    r.el('action', 'Line-up. Pickett’s three brigades about 5,400; whole force about 12,500 (estimates 10,500-13,500); brigades attacking 9, 11 or 9-11. Pickett moves northeast first, then east.', "Hancock: the whole attacking force is estimated to have exceeded 15,000 men (a Union estimate); the 5,400, 12,500 and the brigade counts are in no passage read; Pickett's route is in other passages", DOC, CONF, ['ha_15', 'lo_arr'], scenario=['A', 'B'], search=[s_b], note="exceeded 15,000 (Hancock) against the row's 10,500 to 13,500; carried")
    r.gap('plan note', 'Pickett share: ‘one third’ vs 5,400 of 12,500 (43%). Regiment-level order of battle (including Fry/Archer composition): gap here, see B.3.', "Pickett's share of the force (one third against 5,400 of 12,500, 43 percent) and the regiment-level order of battle", search=[s_b], tier=INF, note="the plan's own note; the brigade commanders of Pettigrew's division are quoted above, the regiments are not")
    return r


ROWS = [T3_085, T3_086, T3_087, T3_089, T3_090, T3_092, T3_094, T3_095, T3_098, T3_099, T3_100, T3_101]
