"""T3 series, batch 2 part b (T3-035 to T3-047): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'
SL = 'tmp/library/web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt'


def T3_035():
    r = R('T3-035', tags='ENV-ASTRO; TF-WX; ECW-WX; STRAT-MET')
    r.cite_file('jac3', SL, ['At 8:00 a.m., sky again completely covered with cumulostratus clouds'], 'NPS-SLYDER-GUIDE', "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3", 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    r.cite_file('jac3t', SL, ['Thermometer readings: 7:00 a.m. 2:00 p.m. 9:00 p.m. 73 87 76'], 'NPS-SLYDER-GUIDE', "NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs's weather record, July 3", 'Slyder guide p. 26', 'the text of the guide after the page marker "=== PAGE 25 ===" (the next marker was not read)', evidence_class='Tier 4 / secondary: later guide quoting a source')
    s_w = r.look_lib("a very gentle south to south-southwest wind and very humid air on the morning of Jul 3, and ground fog in low ground", r"(very\s+humid|south(erly)?\s+(wind|breeze)|S\.?S\.?W\.?\s+(wind|breeze)).{0,200}(July\s+3|third\s+day|Friday)", roots=('tmp/library/web/nps', 'tmp/library/ws9', 'tmp/library/town'), read=None)
    s_ww = r.look_lib("a wind speed of 12 mph or 2 mph on Jul 3", r"(12|twelve)\s+(miles\s+per\s+hour|mph).{0,200}(July\s+3|Gettysburg)", roots=('tmp/library/web/nps', 'tmp/library/ws9', 'tmp/library/town'), read=None)
    r.el('time', 'Jul 3 04:03 civil twilight; 04:36 sunrise', 'Civil dawn 04:03 and sunrise 04:36 local mean time on Jul 3 1863', PROC, 'computed', (), note=EPH)
    r.el('place', 'Whole field (sun az 62 alt 3 deg at 05:00)', 'At 05:00 the sun altitude is 3.2 degrees and the azimuth 62 degrees', PROC, 'computed', (), note=EPH)
    r.notclaimed('-', "the plan's empty unit cell")
    r.el('action', 'Dawn. Jacobs: 73 F at 07:00; overcast at 08:00;', "A modern teaching guide quoting Jacobs's record of Jul 3: at 8:00 a. m. the sky again completely covered with cumulostratus clouds; thermometer 73 at 7:00 a. m., 87 at 2:00 p. m., 76 at 9:00 p. m.", INF, SUP, ['jac3', 'jac3t'], note="the original record of Jacobs is not held; the guide quotes it; a secondary page")
    r.gap('action', 'very humid; very gentle S- SSW wind (2-6 mph used for rendering).', 'Very humid; a very gentle south to south-southwest wind of 2 to 6 mph', search=[s_w], tier=INF, note="not in the guide's extract of Jacobs for Jul 3; the rendering speed is the plan's choice")
    r.gap('action', 'Ground fog in low ground plausible.', 'Ground fog in the low ground', search=[s_w], tier=INF, note="a plausible reading of the plan; no held text of Jul 3 reports fog")
    r.el('plan note', 'Astronomy computed (LMT; add 9 min for EST clock). Wind speed conflict: 12 mph (ECW- WX) vs about 2 mph (TF- WX); direction agrees.', 'The astronomy is computed in local mean time; the wind speed is 12 mph on one web page and about 2 mph on another', PROC, CONF, (), scenario=['ECW-WX', 'TF-WX'], search=[s_ww], note="two web pages that are leads; no held text states the speed; both carried, none chosen")
    return r


def T3_037():
    r = R('T3-037', tags='W-CH; NPS-H1; HN-HUNDREDS')
    r.reuse('ge330', 'ka330', 'ca345', 'gr4', 'hu430', 'hu530')
    r.cite_re('ir_4', 1, r"At 3 a\. m\. of Friday, July 3, we relieved the One hundred and forty-seventh New York Volunteers in the breastworks, and at 4 a\. m\. the enemy advanced with a yell and opened o.{0,3}us", expect='R312')
    r.cite_re('ru_430', 1, r"At 4.{1,4}30 o.clock on the morning of July 3, fire was opened on the position held by the enemy", expect='R273')
    s_t = r.look("terrain preventing Confederate guns from replying to the Union batteries on the morning of Jul 3", r"(woods?|wooded|timber).{0,200}(prevent|unable|could not).{0,100}(artillery|guns|batter).{0,100}(reply|respond|fire)", read=None)
    r.el('time', 'Jul 3 dawn (~04:30-05:00)', "Geary 3.30 a. m.; Kane 3.30; Candy 3.45; Greene 4 a. m.; Ireland 4 a. m.; Ruger 4.30; Hunt 4.30 for fifteen minutes, then 5.30 all batteries", DOC, CONF, ['ge330', 'ka330', 'ca345', 'gr4', 'ir_4', 'ru_430', 'hu430', 'hu530'], scenario=['A', 'B', 'C', 'D', 'E'],
         note="03:30, 03:45, 04:00, 04:30 and 05:30 are all in reports of 1863: carried as scenarios, none chosen")
    r.el('place', 'Baltimore Pike batteries to Spangler’s Spring', "Hunt: the batteries posted opposite the center of the line of the Twelfth Corps to command the ravine formed by Rock Creek, firing into the wood at 600 to 800 yards", DOC, PART, ['hu430'], note="Spangler's Spring is not named")
    r.el('unit', 'Five Union batteries (soldier’s letter: 24 guns)', "Hunt: Muhlenberg's (F, Fourth United States, six 12-pounders) and Kinzie's (K, Fifth United States, four 12-pounders) at 4.30; Rigby's (A, Maryland, six 3-inch) added after daylight; 24 guns and five batteries are in a soldier's letter", DOC, CONF, ['hu430', 'hu530'], scenario=['Hunt', "soldier's letter"], note='ten guns at 4.30 and sixteen with Rigby (Hunt) against five batteries and 24 guns (a letter)')
    r.el('action', 'About 30 minutes of fire on Steuart’s brigade before a planned attack by two of Geary’s brigades.', "Geary: at 3.30 a. m. a simultaneous attack by artillery and the infantry of the Second and Third Brigades; artillery fire ten minutes; Hunt: fifteen minutes without intermission, then all batteries from 5.30 to 10; Steuart is not named in these passages", DOC, CONF, ['ge330', 'hu430', 'hu530'], scenario=['A', 'B', 'C', 'D', 'E'], note='ten minutes, fifteen minutes and hours are all in the reports; the 30 minutes of the row is secondary')
    r.el('action', 'The Confederates attack first.', "Kane: the attack in force upon us commenced at 3.30 a. m., Johnson's division leading; Geary: at 3.30 a simultaneous attack by artillery and the infantry of the Second and Third Brigades (Union); Ireland: at 4 a. m. the enemy advanced with a yell", DOC, CONF, ['ka330', 'ge330', 'ir_4'], scenario=['Kane/Ireland', 'Geary'], note='Kane and Ireland have the Confederates begin; Geary has a Union simultaneous attack at 3.30')
    r.gap('action', 'Wooded terrain keeps Confederate guns from replying.', 'The wooded terrain keeps the Confederate guns from replying', search=[s_t], tier=INF, note="no report states that the terrain kept the Confederate guns from replying")
    r.el('plan note', 'Duration: about 30 minutes (W-CH) to up to 3 hours (accounts differ); start 04:00 (earthworks note) or 04:30 (Hunt). Possibly the same bombardment as the 05:30 line.', "Duration ten minutes (Geary), fifteen minutes (Hunt), until 10 a. m. (Hunt, Greene to 10.30); start 3.30, 3.45, 4, 4.30 or 5.30", DOC, CONF, ['ge330', 'hu430', 'hu530', 'gr4'], scenario=['A', 'B', 'C', 'D', 'E'], note='carried as scenarios, none chosen')
    return r


def T3_038():
    r = R('T3-038', tags='HUNT')
    r.reuse('hu_rig', 'ty_dl', 'ri_2', 'ri_3')
    r.el('time', 'Jul 3 soon after daylight', "Hunt: soon after daylight Rigby's battery was also placed on the hill; Tyler: at daylight on July 3 Rigby's battery opened fire; Rigby: at daylight I commenced shelling the woods", DOC, SUP, ['hu_rig', 'ty_dl', 'ri_3'])
    r.el('place', 'Hill (Culp’s Hill sector)', "Rigby: a hill about 1 mile south of Gettysburg and 500 yards west of the Baltimore turnpike, the Twelfth Corps in the woods in front; Tyler: troops across Rock Creek", DOC, PART, ['ri_2', 'ty_dl'], note="Culp's Hill is not named in these passages")
    r.el('unit', 'Rigby’s battery', "Rigby's battery (A, First Maryland Artillery)", DOC, SUP, ['hu_rig', 'ty_dl'])
    r.el('action', 'Added to the fire.', "Rigby commenced shelling the woods at daylight and continued firing slowly for about three hours; Hunt: at 5.30 all the batteries opened", DOC, CONF, ['hu_rig', 'ri_3', 'ri_2'], scenario=['fire start'],
         note="all three report fire from about daylight on Jul 3; they differ on when the battery came to the hill (Rigby: the morning of Jul 2; Hunt: soon after daylight); see row T3-022")
    return r


def T3_039():
    r = R('T3-039', tags='HUNT; W-CH')
    r.notclaimed('open gap', "the plan's own tier mark for the row")
    r.reuse('ge330', 'ka330', 'ca345', 'gr4', 'hu430', 'hu530', 'ir_4', 'st_rest', 'wi_4h')
    r.el('time', 'Jul 3 ~05:00-05:30 (hour ... disputed)', "Kane 3.30; Geary 3.30; Candy 3.45; Greene 4; Ireland 4 (the enemy advanced); Steuart: at daylight the enemy opened a terrific fire; Williams: at early light opened again; Hunt: 4.30 and 5.30 (artillery times)", DOC, CONF, ['ka330', 'ge330', 'ca345', 'gr4', 'ir_4', 'st_rest', 'wi_4h', 'hu430', 'hu530'],
         scenario=['A', 'B', 'C', 'D', 'PDF'], note="every report puts the start of the dawn fight before the 05:00 to 05:30 of the row; Hunt's 4.30 and 5.30 are artillery times; the hour range is carried, none chosen")
    r.el('place', 'Lower Culp’s Hill / ... Spangler’s Spring', "Greene: the intrenchments of Kane's brigade and Williams' division; Steuart: the captured works", DOC, PART, ['gr4', 'st_rest'], note="Culp's Hill and Spangler's Spring are not named in the passages")
    r.el('unit', 'Steuart’s brigade attacks', "Steuart: at daylight the enemy (Union artillery and infantry) opened a terrific fire upon the brigade in the captured works; the attack was upon the brigade, not by it, in this passage", DOC, PART, ['st_rest'], note="who attacked first at dawn is carried in row T3-037")
    r.el('action', 'Dawn attack by Steuart ... Greene’s and Kane’s lines before Geary’s counterattack.', "Kane: the attack in force upon us commenced at 3.30; Greene: our artillery opened at 4 and the attack was general on our line until 10.30; Geary's counter-attack is in his report", DOC, CONF, ['ka330', 'gr4', 'ge330'], scenario=['A', 'B', 'C', 'D', 'PDF'])
    r.el('plan note', 'Dawn attack hour: 04:30 ... vs 05:30; only Hunt’s artillery times found.', "The reports of Geary, Greene, Kane, Steuart, Ireland, Candy and Williams are held and give the hours 3.30, 3.45, 4, daylight and early light; the plan's statement that they were not retrieved is out of date", DOC, CONF, ['ge330', 'ka330', 'ca345', 'gr4'], scenario=['A', 'B', 'C', 'D', 'PDF'], note="the open gap of the plan can be answered from the reports; the hours are carried")
    r.el('plan note', 'Source: Geary, Greene, Kane, Steuart OR reports (not retrieved).', 'The reports of Geary, Greene, Kane and Steuart are held in the Official Records', DOC, SUP, ['ge330', 'ka330', 'gr4', 'st_rest'], note="the plan's list of the reports to read; read here")
    return r


def T3_040():
    r = R('T3-040', tags='BUF-RPT; HN-CAV; ST-GREGG; W-BUFORD')
    r.cite_re('bu_928', 1, r"it moved to Taneytown, and bivouacked for the ni.{1,3}t\. The next day, July 3, it moved to Westminster, to guard the trains of the army at that point", expect='R337')
    r.cite_re('it_j2', 1, r"Gamble.s and Devin.s brigades, of Buford.s cavalry division, marched from Gettysburg to Taneytown, and Merritt.s reserve brigade from Mechanicstown to Emmitsburg", expect='R007')
    r.cite_re('it_j3', 1, r"Gamble.s and Devin.s brigades, of Buford.s cavalry division, moved from Taneytown to Westminster; .{0,3}Merritt.s reserve brigade from Emmitsburg to the field of Gettysburg; and Huey.s brigade, of Gregg.s cavalry division, from Manchester to Westminster", expect='R007')
    r.cite_re('gr_hue', 1, r"the Second Brigade having been sent to Westminster", expect='R344')
    s_r = r.look("a Rummel farm assembly of the Union cavalry on the morning of Jul 3", r"Rummel", read=None)
    r.el('time', 'Jul 3 morning', "Buford: the next day, July 3, it moved to Westminster; the Itinerary: on Jul 3 Gamble's and Devin's brigades moved from Taneytown to Westminster and Merritt's reserve brigade from Emmitsburg to the field", DOC, PART, ['bu_928', 'it_j3'], note="the morning is not stated")
    r.el('place', 'Rummel farm region / Union cavalry assembly', "The Itinerary and Buford place Buford's division at Taneytown and Westminster and the reserve brigade at Emmitsburg and the field; an assembly at the Rummel farm is in no report", DOC, PART, ['it_j3', 'bu_928'], search=[s_r], note="the place names differ by unit and day")
    r.el('unit', 'Buford’s 1st Cav Div (Gamble, Devin, Merritt),', "Buford's division: Gamble's and Devin's brigades and Merritt's reserve brigade", DOC, SUP, ['it_j2', 'it_j3'])
    r.el('unit', 'Gregg’s 2nd Bde (Huey)', "Gregg: the Second Brigade having been sent to Westminster; the Itinerary: Huey's brigade from Manchester to Westminster on Jul 3", DOC, SUP, ['gr_hue', 'it_j3'])
    r.el('action', 'Buford has been sent to guard trains: Emmitsburg, Taneytown or Westminster (sources differ on place and day);', "Buford: on Jul 2 the division moved to Taneytown and bivouacked; on Jul 3 it moved to Westminster to guard the trains; the Itinerary: the reserve brigade at Emmitsburg on Jul 2", DOC, CONF, ['bu_928', 'it_j2', 'it_j3'], scenario=['Taneytown', 'Westminster', 'Emmitsburg'], note="the reports separate the places by unit and day; the row's single destination is not in them; carried")
    r.el('action', 'Huey’s 2nd Bde of Gregg’s division is at Westminster and not engaged.', "Gregg: the Second Brigade having been sent to Westminster; the Itinerary: Huey's brigade moved from Manchester to Westminster on Jul 3", DOC, SUP, ['gr_hue', 'it_j3'], note="'not engaged' follows from its absence from the field")
    r.el('plan note', 'CONFLICT on Buford’s destination (Emmitsburg per W-BUFORD, Taneytown per his report, Westminster per HistoryNet).', "Buford's report has Taneytown for the night of Jul 2 and Westminster on Jul 3; the reserve brigade was at Emmitsburg on Jul 2", DOC, CONF, ['bu_928', 'it_j2'], scenario=['Taneytown', 'Westminster', 'Emmitsburg'], note='carried')
    return r


def T3_041():
    r = R('T3-041', tags='W-CH')
    r.reuse('ew_late', 'le_two')
    r.cite_re('ew_447', 2, r"Half an hour after Johnson attacked.{1,6}when too late to re.{0,3}call him, I received notice that Longstreet would not attack until 10 o.clock", expect='R467')
    s_d = r.look("Lee asking Ewell to delay and Ewell answering that it is too late", r"(Lee|commanding general).{0,200}(delay|postpone).{0,200}(Ewell).{0,200}(too\s+late)", read=None)
    r.el('time', 'Jul 3 early morning (hour not given)', "Lee: before notice could be sent to General Ewell, Johnson had already become engaged; Ewell: half an hour after Johnson attacked, when too late to recall him, I received notice", DOC, PART, ['le_two', 'ew_447'], note='no hour in either passage')
    r.el('place', 'Confederate lines', 'The Confederate left, at Ewell\'s headquarters (Ewell) and Johnson\'s line', DOC, PART, ['ew_447'], note='no place is named in the passage')
    r.el('unit', 'Ewell, Lee', 'Ewell and Lee report', DOC, SUP, ['le_two', 'ew_447'])
    r.gap('plan note', 'Hour not given.', 'The hour of the exchange', tier=INF, note="the plan's own statement that no hour is given")
    r.el('action', 'Lee asks Ewell to delay; Ewell answers it is too late to recall the attack.', "Lee: Longstreet's dispositions were not completed as early as expected, but before notice could be sent to Ewell, Johnson had already become engaged and it was too late to recall him; Ewell: half an hour after Johnson attacked I received notice that Longstreet would not attack until 10 o'clock", DOC, PART, ['le_two', 'ew_447'], search=[s_d],
         note="'too late to recall' is stated by both; the exchange (Lee asking, Ewell answering) is not: the notice came to Ewell after Johnson was engaged")
    return r


def T3_042():
    r = R('T3-042', tags='HUNT; HN-THUNDER')
    r.reuse('hu530', 'hu430')
    r.cite_re('hu_10', 1, r"at 5\.30 a\. m\. all the .{1,3}atteries opened, and continued.{1,300}10 a\. m", expect='R028')
    r.cite_re('mu_sh', 1, r"Knap.s Independent Pennsylvania Battery, Lieut\. Charles A\. Atwell commanding, was placed on a knob situated southwest of the.{1,3}pike 100 yards from it, and known on that day as Slocum.s Hill", expect='R314')
    s_p = r.look("Powers Hill as a name in the reports", r"powers.? hill", read="no hit in the held text")
    r.el('time', 'Jul 3 05:30', 'Hunt: at 5.30 a. m. all the batteries opened and continued at intervals until 10 a. m.', DOC, SUP, ['hu_10'])
    r.el('place', 'XII Corps front', "Hunt: the batteries posted opposite the center of the line of the Twelfth Corps", DOC, SUP, ['hu430'])
    r.el('unit', 'All batteries on the line (Powers Hill guns included)', "Hunt: all the batteries opened; Muhlenberg: Knap's and Winegar's batteries on Slocum's Hill and on a second elevation; the name Powers Hill is in no report", DOC, PART, ['hu_10', 'mu_sh'], search=[s_p], note="the Powers Hill attribution rests on a web page; the reports say Slocum's Hill")
    r.el('action', 'Open fire and continue at intervals until about 10:00, when the infantry retakes the position.', "Hunt: all the batteries opened at 5.30 and continued at intervals until 10 a. m., when the infantry drove out the enemy", DOC, SUP, ['hu_10'])
    r.gap('plan note', 'Powers Hill fire from HN- THUNDER.', 'The fire of guns on Powers Hill rests on a web page', search=[s_p], tier=INF, note="a web page that is a lead; the name Powers Hill is in no held report")
    r.el('action', 'Powers Hill guns fire at Culp’s Hill on the morning of Jul 3.', "Muhlenberg: Knap's battery on Slocum's Hill overlooked the ground; Powers Hill as the place of guns firing at Culp's Hill is in no report", DOC, PART, ['mu_sh'], search=[s_p], note="the plan's own note: Powers Hill fire from a web page")
    return r


def T3_043():
    r = R('T3-043', tags='NPS-H2')
    r.el('time', 'Jul 3 early (hour not given)', "Stuart: on the morning of July 3, pursuant to instructions from the commanding general, I moved forward to a position to the left of General Ewell's left", base=1)
    r.el('place', 'Confederate left', "Stuart: a position to the left of General Ewell's left, and in advance of it", base=1)
    r.el('unit', 'Stuart', 'Stuart reports for the cavalry', base=1)
    r.el('action', 'Stuart is ordered to take position on the Confederate left.', "Stuart: pursuant to instructions from the commanding general, I moved forward to a position to the left of General Ewell's left", base=1)
    return r


def T3_044():
    r = R('T3-044', tags='W-CH; HN-HUNDREDS')
    r.reuse('jo_rep', 'wi_4h', 'ir_4')
    r.cite_re('ge_rounds', 1, r"The command expended in the fight on July 3, and in subsequent skirmishing, 27.{1,3}000 rounds of ammunition", expect='R293')
    r.cite_re('wa_519', 2, r"After dark, I .{1,3}withdre.{1,3}w, and leaving a picket on the Hanover road, joined the rest of the division in rear of the enemy.s breastworks, which they had driven them from the evening before", expect='R488')
    s_l = r.look("a close log fence of works damaged by shell fire at Culp's Hill", r"(log|logs).{0,100}(fence|breastwork).{0,200}(shell|shelled).{0,100}(Culp|Johnson|Steuart)", read=None)
    r.el('time', 'Jul 3 morning (~06:00-11:00)', "Williams (Nicholls' brigade): at early light opened on the enemy again and engaged for four hours almost without cessation, and at intervals until 12 m.; Ireland: relieved at 5.45 by the 29th Ohio, then again at 7 and 9.30; Walker: fire kept up by the Stonewall Brigade", DOC, PART, ['wi_4h', 'ir_4'], note='the hours 06:00 to 11:00 are not stated; the reports give early light to about noon')
    r.el('place', 'Culp’s Hill', "Johnson: the enemy's rugged and rocky mountain position", DOC, PART, ['jo_rep'], note="Culp's Hill is not named in the passage")
    r.el('unit', 'Johnson’s division with Daniel’s and Smith’s brigades and O’Neal’s regiment (Rodes’s division) added;', "Johnson: Daniel's and Rodes' brigades (Colonel O'Neal commanding) reported to me; Smith's brigade of Early's division was disposed to meet a demonstration on the left", DOC, PART, ['jo_rep'], note="Smith's brigade is in the following page of Johnson's report; the row's O'Neal 'regiment' is O'Neal's brigade in the report")
    r.el('unit', 'Greene’s brigade rotating regiments', "Greene: the regiments in the intrenchments were relieved every thirty to ninety minutes by others with fresh ammunition", DOC, SUP, ['ir_4'], note='the rotation is quoted in row T3-006')
    r.el('action', 'Three failed Confederate attacks until late morning;', "Johnson: the Stonewall Brigade ordered to the support, the assault renewed; Daniel's and O'Neal's brigades having reported to me, two other assaults were made; both failed", DOC, PART, ['jo_rep'], note="'the assault renewed' and two other assaults are three; 'until late morning' is not in the passage")
    r.el('count', 'Greene’s men fire very heavily (Geary’s men reported about 227,000 rounds, W-CH, or about 250,000, soldier’s letter, for the fight).', "Geary: the command expended in the fight on July 3 and in subsequent skirmishing 277,000 rounds of ammunition (an OCR reading; one scan); the row has 227,000 and 250,000", DOC, CONF, ['ge_rounds'], scenario=['W-CH', "soldier's letter", 'OR OCR'], note='three values carried; the OR digits are one OCR witness; the period (Jul 3 and subsequent skirmishing) is not the row\'s')
    r.gap('plan note', 'Round count period (Jul 2 evening-Jul 3, or Jul 3 alone) not stated. ‘Close log fence’ works damaged by shell fire (inferred).', 'The round count period is not stated; the works of a close log fence were damaged by shell fire', search=[s_l], tier=INF, note="the plan's own note; Geary's period is 'the fight on July 3 and subsequent skirmishing'")
    return r


def T3_045():
    r = R('T3-045', tags='W-PC')
    r.cite_re('pe_9', 2, r"Notwithstanding the long and severe marches made by the troops of this brigade, they reached the field about 9 a\. m\., in high spirits and in good condition", expect='R441')
    r.cite_re('le_308', 2, r"Pickett, with three of his brigades, joined Longstreet the following morning", expect='R426')
    r.cite_re('le_320', 2, r"Longstreet, re-enforced by Pickett.s three brigades, which arrived near the battle-.{1,3}ield during the afternoon of the 2d, was ordered to attack the next morning", expect='R426')
    s_o = r.look("an order to Pickett to be on the field by daylight that did not arrive", r"Pickett.{0,200}(order|orders).{0,200}(daylight|day.?break|sunrise)", read=None)
    r.el('time', 'Jul 3 morning (hour not given)', "Peyton: Garnett's brigade reached the field about 9 a. m.; Lee (Jul 1863): Pickett joined Longstreet the following morning; Lee (Jan 1864): Pickett's brigades arrived near the battlefield during the afternoon of the 2d", DOC, CONF, ['pe_9', 'le_308', 'le_320'], scenario=['Peyton', 'Lee Jul 1863', 'Lee Jan 1864'], note="Pickett's arrival is carried as three readings (about 9 a. m. on Jul 3, the morning of Jul 3, the afternoon of Jul 2)")
    r.el('place', 'Confederate side', 'The Confederate side of the field', DOC, PART, ['pe_9'], note='no place named in the plan; Peyton: reached the field')
    r.el('unit', 'Pickett', "Lee: Pickett, with three of his brigades; Peyton: Garnett's brigade", DOC, SUP, ['le_308', 'pe_9'])
    r.gap('action', 'No order reached Pickett to be on the field by daylight;', 'No order reached Pickett to be on the field by daylight', search=[s_o], tier=INF)
    r.el('action', 'preparation of the assault takes all morning.', "Peyton: reached the field about 9 a. m.; at about 12 m. ordered to take position behind the crest; Longstreet: orders were given to Pickett to form his line under the best cover", DOC, PART, ['pe_9'], note="the reports show the preparation until the cannonade; 'takes all morning' is the row's summary")
    return r


def T3_046():
    r = R('T3-046', tags='SS-TANEY')
    s_t = r.look("the Taney farm house and Battery M, 1st New York shelling Confederate sharpshooters", r"Taney(\s+farm|.s\s+house|\s+house|\s+farmhouse)|Winegar", read="11 hits, all read: order-of-battle lists and Hunt's report naming Winegar's Battery M (1st New York) on a hill a short distance east of Slocum's headquarters; Muhlenberg's report placing it on a second elevation a quarter of a mile east of Slocum's Hill; a Wisconsin lieutenant Winegar of the 3d Infantry in a casualty list; index entries. None names the Taney farm, a farmhouse or sharpshooters in it")
    s_m = r.look_lib("Confederate sharpshooters in the Taney farmhouse shelled by Battery M", r"Taney.{0,300}(sharpshooter|Battery\s+M)|(Battery\s+M|Winegar).{0,300}Taney", read="5 hits in 5 files, all read: the word Taneytown in a battery report of Jul 2 (the march from Taneytown to Gettysburg) in four copies of the Official Records, and a cemetery landscape report on a battery monument on the Taneytown road; none concerns a Taney farm")
    r.gap('time', 'Jul 3 morning (hour not given)', 'The morning of Jul 3, hour not given', search=[s_t], tier=INF)
    r.gap('place', 'Taney farm, across Rock Creek from Culp’s Hill', "The Taney farm across Rock Creek from Culp's Hill", search=[s_t, s_m], tier=INF)
    r.reuse('mu_sh')
    r.el('unit', '1st NY Battery M', "Muhlenberg: Battery M, First New York Artillery, Lieutenant Winegar commanding, on a second elevation a quarter of a mile east of Slocum's Hill, overlooking the ground", DOC, PART, ['mu_sh'], note="the battery is in the report; its target is not")
    r.gap('action', 'Confederate sharpshooters in the Taney farmhouse are shelled; the house is ruined (only ruins remain today).', 'Confederate sharpshooters in the Taney farmhouse are shelled and the house is ruined', search=[s_t, s_m], tier=INF)
    r.gap('plan note', 'Hour not found; placed with the Culp’s Hill fight.', 'The hour of the shelling', search=[s_t], tier=INF, note="the plan's own statement")
    return r


def T3_047():
    r = R('T3-047', tags='CWN')
    r.cite_re('ru_10', 1, r"This state of things continued until about 10 a\. m\.", expect='R273')
    s_13 = r.look("the 13th New Jersey watching on the far right", r"(Thirteenth|13th)\s+New\s+Jersey.{0,300}(right|swale|skirmish|watch)", read="6 hits, all read: Ruger: at about 5 p. m. the 13th New Jersey and 107th New York of the Third Brigade were sent to act as support (for Gregg's cavalry on the extreme right) and a regimental report of 6 p. m. says the same; Colgrove: the 13th New Jersey formed in double column in rear of the 107th New York, then took the position of the 3rd Wisconsin, part of it firing from the breastworks; the brigade strength table. The reports place the regiment in the line and, in the evening, on the right; none says it watched the attack of the 2nd Massachusetts and 27th Indiana from the far right")
    s_o = r.look("Ruger ordering a skirmish line forward that Colgrove made a full attack of", r"(skirmish|skirmishers).{0,300}(Colgrove).{0,300}(Twenty-seventh|27th|Second\s+Massachusetts)|Colgrove.{0,300}(skirmish line).{0,300}(attack|charge)", read="1 hit, read: Ruger: I sent orders by a staff officer to Colonel Colgrove, commanding the Third Brigade, to advance skirmishers against the enemy at that point and, if not found in too great force, to advance two regiments and dislodge him from the breastworks; the order itself allowed an advance of two regiments, so that a skirmish line turned into an attack by a misunderstanding is not what this passage says")
    r.el('time', 'Jul 3 morning (hour not given)', "Ruger: this state of things continued until about 10 a. m.", DOC, PART, ['ru_10'], note="about 10 a. m. is in the report; the row gives no hour")
    r.el('place', 'Spangler’s Spring, Spangler’s meadow', "Ruger: the swale between the lines; Colgrove: the open ground to the left of the breastworks", DOC, PART, ['ru_10'], note="Spangler's Spring and the meadow are not named")
    r.el('unit', 'Ruger’s skirmish order; Colgrove’s brigade; 2nd Mass.; 27th Ind.; 13th NJ on the far right', "Ruger's division; Colgrove's brigade with the Second Massachusetts and the Twenty-seventh Indiana (Colgrove); the 13th New Jersey is not located in the reports read", DOC, PART, ['ru_10'], search=[s_13])
    r.el('action', 'Ruger orders a skirmish line forward; Colgrove turns it into a full frontal attack by the 2nd Mass. and 27th Ind., which fails; 13th NJ watches.', "Ruger: an order for a skirmish line forward after about 10 a. m.; Colgrove: the Second Massachusetts and the Twenty-seventh Indiana charged and suffered heavy loss; the misunderstanding of the order is described in the reports of Ruger and Colgrove", DOC, PART, ['ru_10'], search=[s_o, s_13],
         note="Ruger's order allowed two regiments to be advanced if the enemy was not found in too great force; a misunderstanding of that order is not in the passage read; the 13th New Jersey watching is not located")
    return r


ROWS = [T3_035, T3_037, T3_038, T3_039, T3_040, T3_041, T3_042, T3_043, T3_044, T3_045, T3_046, T3_047]
