"""T2 series, batch 7 part b (T2-220 to T2-227)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
SP_READ = "13 hits, all read (the same search as row T2-003): the Emmitsburg-road farm of Jun 30 to Jul 1, a quartermaster and other officers named Spangler, a signal message of Jul 2 about wagons on the Chambersburg pike at Spangler's, Spangler's Mills in West Virginia and index entries; none is the Spangler farm hospital"
NC_G = "the plan's note that no source tag was given"


def T2_220():
    r = R('T2-220', tags='HN-SPG; TRE; GETEXP')
    r.cite_re('let_chl', 1, r"medical officers had a sufficient supply of dressings, chloroform, and such articles until the supplies came up", expect='R016')
    s_s = r.look('the Spangler farm surgeons, four tables, lanterns, chloroform, amputees', r"spangler", read=SP_READ)
    s_t = r.look('four operating tables, lanterns burning, hand washing', r"(four|4) (operating )?tables|(lantern|candle)s?.{0,150}(operat|surgeon|hospital|wounded)|wash.{0,40}(hands|instruments)", read="1 hit, read: Crawford's report that the charge of McCandless' brigade retook the ground, with all of our wounded, mingled with those of the rebels, lying uncared for (a match on the words of the pattern); no operating table, lantern or hand washing")
    r.el('time', 'Jul 2 night [NIGHT]', 'Operating night and day (the plan); no held text states it', INF, X, (), search=[s_s])
    r.gap('place', 'Spangler farm, Granite Schoolhouse', 'The Spangler farm and the Granite Schoolhouse', search=[s_s], tier=INF)
    r.gap('unit', 'Surgeons (four operating tables under the barn forebay); II Corps 1st Division hospital at the schoolhouse', 'Surgeons at four operating tables under the barn forebay; the II Corps 1st Division hospital at the schoolhouse', search=[s_s, s_t], tier=INF)
    r.gap('action', 'Operating ‘night and day’ with lanterns burning (safer for flammable anesthesia under the forebay);', "Operating 'night and day' with lanterns burning, safer for flammable anaesthesia under the forebay", search=[s_t], tier=INF)
    r.el('action', 'chloroform used;', 'Letterman: in most of the corps the medical officers had a sufficient supply of dressings, chloroform and such articles until the supplies came up', DOC, PART, ['let_chl'], note='the supply of chloroform is stated for the corps; its use at the Spangler barn is not')
    r.gap('action', 'about 80 amputees in the barn per a soldier’s letter. Surgeons did not wash hands or instruments.', 'About 80 amputees in the barn per a soldier\'s letter; surgeons did not wash hands or instruments', search=[s_t], tier=INF)
    r.gap('plan note', 'Table count of four is from HistoryNet; lantern use and chloroform from the Spangler sources. Ambulance arrivals from the Taneytown Road side (inferred).', 'The table count of four from HistoryNet; lantern use and chloroform from the Spangler sources; ambulance arrivals from the Taneytown Road side (inferred)', tier=INF, note='secondary sources; no held text')
    return r


def T2_221():
    r = R('T2-221', tags='NPS9; ROSEB; NPS8; ECW-HOSP; SS-HUM; SS-BUSHMAN; SS-SLYDER; GBPA-LADY')
    s_r = r.look('the Rose barn, Trostle barn, Hummelbaugh, Bushman and Slyder farms as hospitals', r"(rose|trostle|hummelbaugh|bushman|slyder|lady).{0,40}(barn|farm).{0,200}(hospital|wounded|surgeon)|hummelbaugh|bushman|slyder", read=None)
    r.gap('time', 'Jul 2 night [NIGHT]', 'The night of Jul 2', search=[s_r], tier=INF)
    r.gap('place', 'Rose barn, Trostle barn and farm; Hummelbaugh farm; Bushman barn; Slyder farm', 'The Rose barn, the Trostle barn and farm, the Hummelbaugh farm, the Bushman barn and the Slyder farm', search=[s_r], tier=INF)
    r.gap('unit', 'Confederate and Union surgeons; wounded', 'Confederate and Union surgeons and wounded', search=[s_r], tier=INF)
    r.gap('action', 'Rose barn used as a Confederate hospital, dead buried around its walls; wounded crawl toward Plum Run. Trostle farm takes III and V Corps wounded plus some Confederates after July 2. Hummelbaugh is a II Corps hospital. Bushman’s barn is a temporary hospital with 8 Confederates buried. Slyder farm is a Confederate hospital.', 'The Rose barn is a Confederate hospital; the Trostle farm takes III and V Corps wounded; Hummelbaugh is a II Corps hospital; Bushman\'s barn a temporary hospital with 8 Confederates buried; the Slyder farm a Confederate hospital', search=[s_r], tier=INF, note='secondary pages not held as text')
    r.gap('plan note', 'Sickles’ leg is amputated that night (location not given in the notes). Daniel Lady farm is also a Confederate field hospital (night not stated).', "Sickles' leg is amputated that night (location not given); the Daniel Lady farm is also a Confederate field hospital (night not stated)", tier=INF, note='a communication printed with the correspondence says Sickles was struck by a cannon-ball and borne from the field (row T2-170); the amputation and its place are in no held text')
    return r


def T2_222():
    r = R('T2-222', tags='SS-HAZ')
    r.el('time', 'Jul 2 ~22:00 [NIGHT]', 'Martin: the command of the battery devolved on Rittenhouse after the death of Hazlett (no hour)', DOC, PART, ['ma_rit'], note='no hour in the quoted passage')
    r.el('place', 'Round Top / Little Round Top', "Martin (Hazlett's battery on Little Round Top)", DOC, PART, ['ma_rit'])
    r.el('unit', 'Hazlett’s Battery D, 5th US; Little Round Top defenders', 'Martin reports for the battery; Rittenhouse, upon whom the command devolved after the death of the lamented Hazlett', base=1)
    r.gap('action', 'Battery fires until after dark;', 'The battery fires until after dark', tier=INF, note='no hour in the passage')
    r.el('action', 'Rittenhouse in command.', 'Rittenhouse, upon whom the command of the battery devolved after the death of the lamented Hazlett', base=1)
    return r


def T2_223():
    r = R('T2-223', tags='CHAM')
    r.cite_re('c_9pm', 1, r"It was now 9 p\. m\. Without waiting to get ammunition", expect='R196')
    r.cite_re('f_30', 1, r"at 10 p\. m\. ascended the hill, which was occupied by a full brigade of the enemy\. We went up steadily in line of battle, taking over 30 prisoners in our ascent", expect='R220')
    r.el('time', 'Jul 2 ~22:00 [NIGHT]', 'Chamberlain: it was now 9 p. m.; Fisher: at 10 p. m. ascended the hill', DOC, CONF, ['c_9pm', 'f_10'], scenario=['A', 'B'], note='about 21:00 (Chamberlain) or about 22:00 (Fisher): the conflict of row T2-215')
    r.el('place', 'Round Top crest', 'Fisher: ascended the hill (Great Round Top) occupied by a full brigade of the enemy; Chamberlain: reaching the crest I placed the men in a strong position among the rocks', DOC, PART, ['f_30'])
    r.el('unit', '20th Maine', 'Fisher: the Fifth and Twelfth Reserves and the 20th Maine under Colonel Chamberlain ascended the hill; Chamberlain reports for the 20th Maine', DOC, SUP, ['f_10', 'f_30'])
    r.el('action', 'Holds crest; Chamberlain’s night advance (25 prisoners).', 'Chamberlain: we laid hold of 25 prisoners; Fisher: taking over 30 prisoners in our ascent', DOC, CONF, ['c_25', 'f_30'], scenario=['A', 'B'], note='25 (Chamberlain) or over 30 (Fisher): two scenarios')
    r.el('plan note', 'See 21:00 row.', 'The hour is carried in row T2-215: about 21:00 (Chamberlain) or about 22:00 (Fisher)', DOC, CONF, ['c_9pm', 'f_10'], scenario=['A', 'B'])
    return r


def T2_224():
    r = R('T2-224', tags='LET')
    r.el('time', 'Jul 2 night [NIGHT]', 'Letterman: the six hours run after the battle ended; every capital operation within twenty-four hours after the injury was received', DOC, 'contradicted', ['le_after'], note='the six hours are counted from the end of the battle, not from the night of Jul 2')
    r.el('place', 'Union XII Corps wounded', "Letterman: the wounded of the army (the Twelfth Corps is not named in the passages)", DOC, PART, ['le_24'])
    r.el('unit', 'XII Corps medical staff', "Letterman reports for the Medical Department of the army; the Twelfth Corps' medical staff are not named in the passages", DOC, PART, ['le_24'])
    r.el('action', 'Wounded removed, sheltered, fed and dressed within six hours;', 'Letterman: the wounded were removed, sheltered, fed and dressed within six hours after the battle ended', base=2, support=PART, note="the six hours are counted from the end of the battle (Jul 3), not from the night of Jul 2")
    r.el('action', 'capital operations within 24 hours.', 'Every capital operation performed within twenty-four hours after the injury was received', base=1)
    return r


def T2_225():
    r = R('T2-225', tags='')
    r.notclaimed('none (open gap)', NC_G)
    r.notclaimed('Source that would settle it: regimental histories of 40th NY, 124th NY, 4th Maine; Confederate narratives from Benning’s and Robertson’s brigades.', "the plan's list of where to look; not a claim of this row")
    s_b = r.look('bodies in the Plum Run valley by moonlight and recovery by lantern', r"(plum run).{0,200}(moonlight|lantern)|(moonlight|lantern).{0,200}(plum run|wounded|dead)", read=None)
    r.gap('time', 'Jul 2 night [NIGHT]', 'The night of Jul 2', search=[s_b], tier=INF)
    r.gap('place', 'Plum Run valley and Slaughter Pen', 'The Plum Run valley and the Slaughter Pen', search=[s_b], tier=INF)
    r.gap('unit', 'Dead and wounded', 'The dead and wounded of the valley', search=[s_b], tier=INF)
    r.gap('action', 'Appearance of bodies in the valley by moonlight and recovery by lantern: not found in the sources reached.', 'The appearance of the bodies in the valley by moonlight and their recovery by lantern', search=[s_b], tier=INF, note="the plan's own statement: not found")
    return r


def T2_226():
    r = R('T2-226', tags='NPS8; AMS')
    s_p = r.look('Plum Run flooding on Jul 4; wounded crawling toward Plum Run', r"plum run.{0,200}(flood|rain|swollen|overflow)|crawl.{0,100}(plum run|ravine|water)")
    r.el('time', 'Jul 2 night [NIGHT]', 'Crawford: the charge (Jul 3) recovered all of our wounded, who, mingled with those of the rebels, were lying uncared for', DOC, PART, ['cr_wd'], note='the wounded lay on the field from the evening of Jul 2 into Jul 3; the night itself is not described')
    r.el('place', 'Wheatfield, Rose Woods', "Crawford's division retook the ground lost the previous day (the Wheatfield and Rose Woods area; not named in the quoted words)", DOC, PART, ['cr_wd'])
    r.el('unit', 'Wounded of both sides', 'Crawford: all of our wounded, mingled with those of the rebels', base=1)
    r.gap('action', 'Wounded crawl toward Plum Run; Plum Run valley later floods on July 4.', 'The wounded crawl toward Plum Run; the Plum Run valley later floods on Jul 4', search=[s_p], tier=INF, note='NPS and a secondary page; no held text')
    return r


def T2_227():
    r = R('T2-227', tags='GUILD')
    r.notclaimed('-', "the plan's note that no source tag was given")
    s_g = r.look("Confederate hospital organisation on the night of Jul 2-3 in the Official Records", r"(medical director|chief surgeon|surgeon).{0,200}(night of the 2d|july 2).{0,300}(hospital|wounded)",
                 read="1 hit, read: Letterman's letter that the hospitals were taken from under his control on Jul 18 and that Surgeon Taylor, medical inspector, was sent to Gettysburg on Jul 29; Union medical department matters after the battle, not the Confederate organisation on the night of Jul 2 to 3")
    r.gap('time', 'Jul 2 night [NIGHT]', 'The night of Jul 2 to 3', search=[s_g], tier=INF)
    r.gap('place', 'Lee’s army', "Lee's army", search=[s_g], tier=INF)
    r.gap('unit', 'Confederate medical department (Guild)', 'The Confederate medical department (Guild)', search=[s_g], tier=INF, note="Guild's report starts at the withdrawal")
    r.gap('action', 'Hospital organisation on July 2-3 night: Guild’s report describes withdrawal ambulance trains from July 4; before that, little is documented.', 'Hospital organisation on the night of Jul 2 to 3', search=[s_g], tier=INF, note="the plan's own statement; Guild (p. 326) describes the withdrawal trains from Jul 4")
    return r


ROWS = [T2_220, T2_221, T2_222, T2_223, T2_224, T2_225, T2_226, T2_227]
