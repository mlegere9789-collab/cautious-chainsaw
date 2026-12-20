"""T3 series, second lane, table 09b (T3-183 to T3-190): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED
from decomp_t3_09a import imb, DOC, INF, X, SUP, PART, CONF, PROC

ITIN = r"July {d}\.\s*.\s*"
MEM = 'Tier 3: account written years later (one witness, carried at inferred)'
SEC = 'Tier 4 / secondary: later book or guide'


def itin(r, key, rx):
    return r.cite_re(key, 1, rx, expect='R007')


def T3_183():
    r = R('T3-183', tags='LETT; W-HANCOCK-C; ECW-HOSP; SS- | HUMMELBAUGH; GD- | WALL')
    r.cite_re('let106', 1, r"One hundred and six medical officers were left behind when the army left", expect='R016')
    r.cite_re('letjanes', 1, r"Dr\. Janes was left in general charge of the hospitals", expect='R016')
    r.cite_re('janes_sig', 3, r"Henry Janes, surgeon, in charge of the hospitals")
    r.cite_re('mead56', 1, r"July 5 and 6 were employed in succoring the wounded and burying the dead", expect='R006')
    itin(r, 'it6', r"July 6\.\s*.\s*The First Corps marched from Gettysburg to Emmits.{0,3}burg; the Fifth Corps from Marsh Run to Moritz.s Cross-Roads")
    r.cite_file('brock', 'tmp/library/town/BROCKETT-WOMANSWORK-1867/womansworkincivi5900broc_djvu.txt', ['She was also among the very first to arrive at Gettysburg after the fearful struggle, and for days and weeks ministered unceasingly to the suffering'], 'BROCKETT-WOMANSWORK-1867', "L. P. Brockett and Mary C. Vaughan, Woman's Work in the Civil War (1867), the letter of Mr. John Vassar on Miss Cornelia Hancock", 'p. 284', 'running head "284 MISS CORNELIA HANCOCK. 285" of the scan after the passage; the page was not read on the page image', evidence_class='Tier 4 / secondary: book of 1867 quoting a witness')
    r.cite_file('star', 'tmp/library/web/ca/pages/sn83045462/1863-07-09/ed-1/seq-2.txt', ['Mr. Alex. Gardner, the photographer, who left here last Saturdav morning for the purpose of taking views on the battle field at', 'on Sunday by the rebels at Emmittsburg, bin was paroled and arrived at headquarters on Monday'], 'CA-EVENING-STAR-1863-07-09', 'Evening Star (Washington, D. C.), Jul 9, 1863, page 2, local column (Chronicling America OCR)', 'p. 2', 'page 2 of the issue (seq-2 of the held scan); the column was not read on the page image', evidence_class='Tier 2: newspaper of the week (contemporaneous, not an official report)')
    r.cite_file('gard', 'tmp/library/web/nps/NPS-HSR-LEISTER-BARN/NPS-HSR-LEISTER-BARN.txt', ['Leister farmstead from the southeast taken by Alexander Gardner shortly after the Battle'], 'NPS-HSR-LEISTER-BARN', 'National Park Service, Historic Structure Report, Leister barn, caption of photograph 1', 'p. 11', 'the text after the page marker "=== PAGE 11 ===" of the held copy', evidence_class='Tier 4 / secondary: modern report captioning a photograph')
    r.cite_file('osul', 'tmp/library/web/nps/NPS-CLI-LRT/NPS-CLI-LRT.txt', ['Stone breastworks on the summit of Little Round Top, July 6, 1863. Photograph by O’Sullivan'], 'NPS-CLI-LRT', 'National Park Service, Cultural Landscapes Inventory, Little Round Top, caption of Figure 4', 'p. 39', 'the text after the page marker "=== PAGE 39 ===" of the held copy', evidence_class='Tier 4 / secondary: modern inventory caption of a photograph')
    s_tr = r.look_lib('the Trostle farm hospital abandoned on Jul 6', r"Trostle.{0,300}(hospital).{0,300}(abandon|vacat|closed|cleared|removed)", read='no hit in the held library')
    s_hum = r.look_lib("Pleasonton's headquarters at the Hummelbaugh house on Jul 4 to 6", r"Hummelbaugh.{0,300}(Pleasonton|cavalry corps|headquarters of the cavalry)|(Pleasonton|cavalry corps).{0,300}Hummelbaugh", read="read the hits (two National Park Service texts, three passages): the park's Pleasonton Avenue beside the Hummelbaugh farm and a stable built there by the park commission; no passage places Pleasonton's headquarters at the Hummelbaugh house in 1863")
    s_sh = r.look_lib('the Sherfy family returning to its farm on Jul 6', r"Sherfy.{0,300}(return|came back|came home)", read="read the hits (one file, a regimental history of Pennsylvania): Mrs. Sherfy told the author in 1888 that nothing worth mentioning was taken from the house and that a clock wound before the family left was still ticking; no date of the family's return")
    r.el('time', 'Jul 6', 'Meade: July 5 and 6 were employed in succoring the wounded and burying the dead; the Itinerary: on July 6 the First, Fifth, Sixth and Eleventh Corps marched', DOC, SUP, ['d_mead56', 'd_it6'])
    r.el('place', 'Gettysburg field hospitals', 'Letterman: the hospitals left in charge of Dr. Janes at Gettysburg', DOC, SUP, ['d_letjanes'])
    r.el('unit', '106 medical officers left | under Dr. Henry Janes;', 'Letterman: one hundred and six medical officers were left behind when the army left, and Dr. Janes was left in general charge of the hospitals; Henry Janes signs as surgeon in charge of the hospitals', DOC, SUP, ['d_let106', 'd_letjanes', 'd_janes_sig'])
    r.el('unit', 'Cornelia Hancock; Army', "Brockett (1867, quoting John Vassar): Miss Cornelia Hancock was among the very first to arrive at Gettysburg after the fearful struggle and for days and weeks ministered to the suffering", INF, PART, ['d_brock'], note='a book of 1867: no date of her arrival; the Army is the Army of the Potomac, named in the Itinerary')
    r.el('action', 'The army marches.', "The Itinerary: on July 6 the First Corps marched from Gettysburg to Emmitsburg, the Fifth Corps from Marsh Run to Moritz's Cross-Roads (and the Sixth and Eleventh Corps to Emmitsburg)", DOC, SUP, ['d_it6'])
    r.el('action', 'Hancock arrives that | night.', 'Brockett (1867): she was among the very first to arrive at Gettysburg after the battle; no passage read gives Jul 6 or the night', INF, PART, ['d_brock'], note='arrival after the battle only; the day and the hour are not stated')
    r.gap('action', 'Trostle farm hospital is abandoned.', 'The Trostle farm hospital is abandoned on Jul 6', search=[s_tr], tier=INF)
    r.gap('action', 'Pleasonton’s HQ at | Hummelbaugh (Jul 4-6).', "Pleasonton's headquarters at the Hummelbaugh house on Jul 4 to 6", search=[s_hum], tier=INF)
    r.gap('action', 'Sherfy family returns.', 'The Sherfy family returns to its farm on Jul 6', search=[s_sh], tier=INF)
    r.el('action', 'Gardner/O’Sullivan photograph the field (Jul | 6).', "The Evening Star of Jul 9: Mr. Gardner left Washington on Saturday to take views on the battlefield, was taken prisoner at Emmitsburg on Sunday, was paroled and reached headquarters on Monday (Jul 6); the National Park Service caption dates O'Sullivan's photograph of the stone breastworks on Little Round Top to July 6, 1863", INF, PART, ['d_star', 'd_osul', 'd_gard'], note="the newspaper does not say he photographed the field on Jul 6; the caption is a modern inventory entry for one photograph; the catalogue entries of the plates are not held")
    r.el('plan note', 'Photograph details (IDs) | not retrieved;', "The plan's own note: the identification numbers of the photographs were not retrieved", INF, PART, ['d_osul'], note="the plan states the gap; the National Park Service inventory gives one catalogue number (GETT 41135 #SF-2B-2095) for the Little Round Top view; no others are held")
    r.gap('plan note', 'the Devil’s | Den ‘sharpshooter’ photo | of Jul 6 was staged (brief | correction).', "The Devil's Den 'sharpshooter' photograph of Jul 6 was staged", tier=INF, search=[r.look_lib("the Devil's Den 'sharpshooter' photograph staged", r"\b(staged|posed)\b.{0,200}(photograph|sharpshooter)", read="read the 15 hits (12 files): every one is the word 'exposed' or 'composed' broken at a line end ('ex- posed to the fire', 'exposed to their sharpshooters') in reports and a newspaper of Jul 1863; none says a photograph was staged")])
    r.gap('plan note', 'Leister wall | photo Jul 6 evidences a | low wall.', 'A photograph of the Leister wall of Jul 6 shows a low wall', tier=INF, search=[r.look_lib('a photograph of the wall at the Leister house of Jul 6', r"Leister.{0,200}wall.{0,100}(photograph|photo)|(photograph|photo).{0,100}Leister.{0,100}wall", read="read the 18 hits (one file, the Historic Structure Report of the Leister barn): captions of the Gardner photograph of 1863, a stereoview of 1866-68 and Tipton photographs; no date of Jul 6 and no wall height is given for a photograph of the wall")])
    return r


def T3_184():
    r = R('T3-184', tags='W-RET')
    r.cite_re('mead_sed', 1, r"Major-General Sedgwick, commanding the Sixth Corps, having pushed the pursuit of the enemy as far as the Fairfield pass, in the mountains", expect='R006')
    itin(r, 'it6', r"July 6\.\s*.\s*The First Corps marched from Gettysburg to Emmits.{0,3}burg; the Fifth Corps from Marsh Run to Moritz.s Cross-Roads")
    itin(r, 'it9', r"the Second Corps from Frederick to Roh.{0,4}rersville; the Third Corps from near Frederick to Fox.s Gap")
    itin(r, 'it14', r"The First Corps marched from Funkstown to Williams.{0,6}port; the Second Corps from near Jones. Cross-Roads to near Falling Waters")
    r.cite_re('sed663', 1, r"On July 5, Wright.s division, supported by the rest of my command, was sent forward to determine the position of the enemy", expect='R223')
    s_reg = r.look('regiment-level reports of the pursuit of Jul 5 to 14 (Sedgwick, Slocum, Howard, French)', r"(july 5|5th).{0,40}(regiment|brigade).{0,300}(pursuit|pursued|rear guard)", read="read the first hits: reports of brigades and regiments of the Sixth and First Corps on Jul 5 and 6 near Fairfield (about 5 p. m., 6 p. m., 'drove the enemy to Fairfield'); no report read gives the day-by-day pursuit regiment by regiment for all four corps")
    r.el('time', 'Jul 6', "The Itinerary gives the movements of the corps day by day from Jul 5 to Jul 14 (Jul 6: First, Fifth, Sixth and Eleventh Corps to Emmitsburg and Moritz's Cross-Roads)", DOC, SUP, ['d_it6', 'd_it9', 'd_it14'])
    r.el('place', 'Hagerstown, Williamsport | road', "The Itinerary: Jul 14, the First Corps from Funkstown to Williamsport and the Sixth Corps from the neighbourhood of Hagerstown to Williamsport", DOC, PART, ['d_it14'], note='no report read names a single road of the pursuit; the Itinerary names places')
    r.el('unit', 'Meade’s army (Sedgwick, | Slocum, Howard, French)', "Meade: Major-General Sedgwick commanding the Sixth Corps pushed the pursuit as far as the Fairfield pass; the Itinerary names the corps (Twelfth, Eleventh, Third) and not the corps commanders; French took command of the Third Corps on Jul 9 (French p. 489, carried in T3-188)", DOC, PART, ['d_mead_sed', 'd_it9'], note='only Sedgwick is named by a report read for the pursuit; Slocum, Howard and French are the corps commanders of the plan')
    r.el('action', 'Pursuit corps-by-corps for | Jul 5-14 only partly known | (Sedgwick, Slocum, | Howard, French).', "The Itinerary and the corps reports give the corps movements of every day from Jul 5 to Jul 14 (corps level); the regiment-level detail is in the brigade and regiment reports and was read only in part", DOC, PART, ['d_it6', 'd_it9', 'd_it14', 'd_sed663'], search=[s_reg], note="the plan calls the pursuit 'only partly known': at corps level the Official Records answer it; the regiment level is not complete in this table")
    r.el('plan note', 'open gap', "The plan marks the row 'open gap'", DOC, PART, ['d_it6'], note='the row stays a marked gap at regiment level; the corps level is documented by the Itinerary')
    r.el('plan note', 'Source: Meade’s OR | report and corps reports.', "Meade's report and the corps reports are the sources the plan names", DOC, SUP, ['d_mead_sed', 'd_sed663'])
    return r


def T3_185():
    r = R('T3-185', tags='SS-SHERFY; W-PIERCE')
    s_sh = r.look_lib('the Sherfy family returning to its farm on Jul 6', r"Sherfy.{0,300}(return|came back|came home)", read="read the hits (one file, a regimental history of Pennsylvania): Mrs. Sherfy told the author in 1888 that nothing worth mentioning was taken from the house and that a clock wound before the family left was still ticking; no date of the family's return")
    s_tp = r.look_lib('Tillie Pierce returning to Gettysburg on Jul 7', r"Tillie\s+Pierce.{0,400}(return|came back|home again|July\s+7)", read='no hit in the held library (the National Park Service guides name her and say she published her account in 1888; her book is not held)')
    s_sv = r.look_lib('souvenir hunters on the field after the battle', r"(souvenir|relic)[- ]hunters|collecting relics|relic.{0,40}(hunt|seek|gather)", read="read the 27 hits (16 files): relic hunters of later years at the monuments, the Copse trees, Culp's Hill and the Round Tops (Howard 1907, Bachelder, National Park Service texts) and one sentence that the artifacts of the battle were removed by the army or collected by relic hunters (no date); none gives souvenir hunters on the field in July 1863")
    r.gap('time', 'Jul 6 afternoon-night', 'Jul 6, afternoon to night', search=[s_sh], tier='open gap')
    r.gap('place', 'Gettysburg', 'Gettysburg town and farms', search=[s_sh], tier='open gap')
    r.gap('unit', 'Civilians; Tillie Pierce; | Sherfy family', 'The civilians of Gettysburg: Tillie Pierce and the Sherfy family', search=[s_sh, s_tp], tier='open gap')
    r.gap('action', 'Civilians return; Sherfy | family returns Jul 6; Tillie | Pierce returns Jul 7.', 'Civilians return; the Sherfy family returns on Jul 6; Tillie Pierce returns on Jul 7', search=[s_sh, s_tp], tier='open gap')
    r.gap('action', 'Dates and numbers of others: | gap.', 'The dates and numbers of the other returning civilians', search=[s_sh], tier='open gap', note="the plan states the gap itself")
    r.gap('action', 'Souvenir hunters: | gap.', 'Souvenir hunters', search=[s_sv], tier='open gap', note="the plan states the gap itself")
    r.notclaimed('open gap | Source: Compiler files; | diaries.', "the plan's tier mark and the list of the sources it expects: leads, not citations")
    return r


def T3_186():
    r = R('T3-186', tags='ST-WAGON; BUF-RPT; W-RET')
    r.cite_re('buf6', 1, r"July 6, the whole division \(the reserve brigade having joined the night before\) marched at 4 a\. m\. toward Williamsport, to destroy the enemy.s trains", expect='R337')
    r.cite_re('buf5pm', 1, r"At about 5 p\. m\., when near Saint James. College, the enemy.s pickets were discovered, driven in, and preparations made to capture the town\. The enemy was driven handsomely to within half a mile of his trains", expect='R337')
    r.cite_re('bufdark', 1, r"It now being dark, outnumbered, and the First and Reserve Bri.{0,4}gades being out of ammunition, Devin was ordered to relieve Gamble", expect='R337')
    r.cite_re('buf7', 1, r"July 7, the division moved to Boonsborough", expect='R337')
    r.cite_re('kil6', 1, r"It was now 6 p\. m\. A few moments later General Buford sent a staff officer to say that he was about to retire", expect='R359')
    r.cite_re('stu', 2, r"His withdrawal was fa.{1,4}red b.{1,3} night, which set in just as we reached the ri.{1,3}ge ove.{1,4}oking Williams", expect='R565')
    r.cite_re('lee_wm', 2, r"reaching \S+ on the \S+ but were unable to cross the Potomac on account of the high stage of water", expect='R426')
    imb(r, 'b130', ['The enemy appeared in our front about half -past one o\'clock on both the Hagerstown and Boonsboro\' roads, and the fight began'], 427)
    imb(r, 'b700', ['By noon about 700 wagoners were organized into companies of 100 each and officered by wounded line-officers and commissaries and quartermasters'], 427)
    imb(r, 'b2100', ['About 2100 effective present, and all well mounted, including McClanahan\'s six-gun battery of horse artillery'], 422)
    imb(r, 'bguns', ['These 17 guns and McClanahan\'s 6 guns gave us 23 pieces in all for the defense of the trains'], 423)
    imb(r, 'bdism', ['dismounted my own command to support them'], 426)
    imb(r, 'b3000', ['My whole force engaged, wagoners included, did not exceed three thousand men'], 428)
    imb(r, 'bname', ['The wagoners fought so well that this came to be known as " the wagoners\' fight."'], 428)
    imb(r, 'bfitz', ['a messenger from Fitzhugh Lee arrived to urge me to " hold my own," as he would be up in a half hour with three thousand fresh men'], 427)
    imb(r, 'bdark', ['It was too dark to follow'], 427)
    s_cr = r.look_lib('a ridge of about three miles in a crescent half a mile west of Williamsport', r"(crescent|semi-?circle).{0,200}(ridge|hills?).{0,300}(Williamsport)|Williamsport.{0,300}(crescent|semi-?circle)", read="no hit in the held library")
    r.el('time', 'Jul 6 ~16:00 (or Jul 7)', "Buford: on July 6 the division marched at 4 a. m. and at about 5 p. m. found the enemy's pickets; Kilpatrick: it was now 6 p. m. when Buford sent to say he would retire; Imboden (memoir): the enemy appeared in front about half-past one o'clock", DOC, CONF, ['d_buf6', 'd_buf5pm', 'd_kil6', 'd_buf7'], scenario=['A', 'B', 'C'], note="three hours (about 13:30 Imboden, about 16:00 the row, about 17:00 Buford) and two days (Jul 6 in Buford, Kilpatrick, Stuart and Imboden; Jul 7 only in the secondary sources of the plan; Buford: July 7 the division moved to Boonsborough); no default chosen")
    r.el('place', 'Williamsport,', 'Buford: the enemy was driven to within half a mile of his trains at the town; Lee: the trains were attacked at Williamsport and the attack repulsed', DOC, SUP, ['d_buf5pm', 'd_lee_wm'])
    r.el('place', '‘Wagoners’ | Fight’', "Imboden (memoir): the wagoners fought so well that this came to be known as the wagoners' fight", INF, SUP, ['d_bname'], note='a name given in a memoir of 1887; no report of 1863 uses it')
    r.el('unit', 'Buford vs Imboden: about', 'Buford: the whole division marched toward Williamsport; Lee: the attack was gallantly repulsed by General Imboden', DOC, SUP, ['d_buf6', 'd_lee_wm'])
    r.el('unit', '700 wagoners as infantry | on the flanks,', 'Imboden (memoir): by noon about 700 wagoners were organized into companies of 100 under wounded officers, about 250 each on the right and on the left, the residue as skirmishers', INF, PART, ['d_b700'], note='one witness, a memoir of 1887; the figure and the flanks agree with the row')
    r.el('unit', 'about 2,100 dismounted cavalrymen | in the center,', "Imboden (memoir): about 2,100 effective present, all well mounted, including McClanahan's battery; he dismounted his own command to support the guns; his whole force engaged, wagoners included, did not exceed three thousand men", INF, CONF, ['d_b2100', 'd_bdism', 'd_b3000'], note="the memoir has 2,100 present, not all engaged as the centre, and a total engaged of not more than 3,000 with the wagoners")
    r.el('unit', '24 guns on a', "Imboden (memoir): 17 guns sent by General Lee and McClanahan's 6 made 23 pieces in all", INF, CONF, ['d_bguns'], note="23 pieces in the one account read; the row has 24")
    r.gap('place', '~3-mile crescent ridge | half a mile west of town', 'A ridge of about three miles in a crescent, half a mile west of the town', search=[s_cr], tier=INF)
    r.el('action', 'Buford attacks about | 16:00 and probes about 5 | hours;', "Buford: the enemy's pickets were discovered at about 5 p. m. and the fight lasted until dark; Imboden (memoir): the fight began about half-past one", DOC, CONF, ['d_buf5pm', 'd_bufdark', 'd_b130'], scenario=['A', 'B'], note="16:00 is the row's own value (scenario B); the hours of the two witnesses differ")
    r.el('action', 'Federals withdraw | at dusk on reports of | Stuart’s reinforcements;', "Buford: it being dark and the ammunition of two brigades out, he ordered the command to fall back; Stuart: the enemy's withdrawal was favoured by the night which set in as his troops reached the ridge over Williamsport; Imboden: a messenger from Fitzhugh Lee promised three thousand fresh men and Stuart's guns were heard on the enemy's rear", DOC, PART, ['d_bufdark', 'd_stu', 'd_kil6'], note="Buford gives the dark and the ammunition as the reasons, Stuart's arrival on the enemy's rear is in Stuart and Imboden; no Federal report read says the withdrawal was on reports of reinforcements")
    r.el('action', 'Potomac flooded.', 'Lee: the trains were unable to cross the Potomac on account of the high stage of water', DOC, SUP, ['d_lee_wm'])
    r.el('plan note', 'DATE CONFLICT: Jul 6 | (Buford’s report, ST- | WAGON) vs Jul 7 about | 17:00 within half a mile of | the train (W-RET; Civil | War News). Carry both.', "The plan carries two dates: Jul 6 (Buford, Stone Sentinels) and Jul 7 about 17:00 (Wikipedia, Civil War News); Buford: on July 7 the division moved to Boonsborough; Stuart: the fight was on the day before his Jul 7", DOC, CONF, ['d_buf6', 'd_buf7', 'd_stu'], scenario=['A', 'B', 'C'], note="Jul 7 is not supported by a report read; carried as a selectable scenario as the plan requires")
    return r


def T3_187():
    r = R('T3-187', tags='')
    r.cite_re('bufbiv', 1, r"Devin handsomely carried out his instruc.{0,4}tions, and the division bivouacked on the road to Boonsborough", expect='R337')
    r.cite_re('kiljones', 1, r"both commands going into camp near Jones. Cross-Roads", expect='R359')
    itin(r, 'it6', r"Buford.s cavalry division from Frederick to Williamsport and thence back to Jones. Cross-Roads")
    r.cite_re('stubiv', 2, r"My command bivouac.{1,4}ed near Hagerstown, and I took position that night on the road leading from Hagerstown to Boonsborough", expect='R565')
    imb(r, 'bnight', ['It was too dark to follow'], 427)
    s_c = r.look('the night positions of the Confederate army and train at Williamsport and Hagerstown on the night of Jul 6', r"(night of the 6th|that night).{0,300}(williamsport|hagerstown).{0,300}(encamp|bivouac|position)", read="read the hits: Stuart bivouacked near Hagerstown and took position that night on the Boonsborough road (p. 703); Union and Confederate units of other days; no report read gives the positions of Imboden's command or of the train on that night")
    r.el('time', 'Jul 6 night NIGHT', 'Buford: the division bivouacked on the road to Boonsborough after dark; Kilpatrick: both commands went into camp near Jones\' Cross-Roads; Stuart: his command bivouacked near Hagerstown that night', DOC, SUP, ['d_bufbiv', 'd_kiljones', 'd_stubiv'])
    r.el('place', 'Williamsport and | Hagerstown', 'Stuart: bivouac near Hagerstown on the road to Boonsborough; Buford: the road to Boonsborough; the Itinerary: back to Jones\' Cross-Roads', DOC, PART, ['d_stubiv', 'd_bufbiv', 'd_it6'], note='the positions of the train and of Imboden at Williamsport are not given')
    r.el('unit', 'Lee’s army and train; | Union cavalry', "Stuart: his command near Hagerstown; Buford and Kilpatrick: their divisions back to Boonsborough road and Jones' Cross-Roads; no report read gives the army and the train", DOC, PART, ['d_stubiv', 'd_bufbiv', 'd_kiljones'], search=[s_c])
    r.el('action', 'Night positions after the | Wagoners’ Fight;', "Union side documented (Buford on the Boonsborough road, Kilpatrick near Jones' Cross-Roads, the Itinerary); Confederate side: Stuart near Hagerstown; Imboden (memoir): it was too dark to follow", DOC, PART, ['d_bufbiv', 'd_kiljones', 'd_it6', 'd_stubiv'], search=[s_c], note='the Union side and Stuart are documented; the Confederate train and the army are not')
    r.gap('action', 'activity: | not documented.', 'The night activity at Williamsport and Hagerstown', search=[s_c], tier='open gap', note="the plan states the gap itself")
    r.notclaimed('open gap | - | (none: gap)', "the plan's tier mark and its empty cells: not claims")
    return r


def T3_188():
    r = R('T3-188', tags='W-RET; CWM-JACOBS')
    itin(r, 'it7', r"the Twelfth Corps from Littlestown to Walkers.{0,3}ville")
    r.cite_re('french', 1, r"and assumed command on July 9", expect='R134')
    r.cite_re('rain8', 1, r"on the 8th, marched over wretched roads and through a heavy rain-storm to near Frederick City")
    r.cite_re('rain8b', 1, r"in consequence of the heavy rains of the night and morning, the roads being nearly impassable, the route was changed")
    r.cite_re('roads7', 1, r"the roads were in very bad condition owing to late rains")
    r.cite_re('m29a', 1, r"accomplishing a march of 29 miles, we encamped near Walkersville at 5.45 p. m", expect='R293')
    r.cite_re('m29b', 1, r"Marched to Walkersville and through Frederick, Md.{0,4}29 miles", expect='R307')
    s_29 = r.look('a march of 29 miles by the Twelfth Corps (Slocum) on Jul 7', r"(29|twenty-nine)\s+miles", read="read the 4 hits: a march of 29 miles ending near Walkersville at 5.45 p. m. on the 7th (OR27-1 p. 834, a brigade of the Twelfth Corps) and '29 miles' to Walkersville in a regiment's itinerary (p. 859); two other hits are other marches (June) and a railroad length; none is Slocum's own report")
    s_j = r.look_lib('Jacobs never recorded above 76 F on Jul 4 to 8', r"Jacobs.{0,300}(July\s+[4-8]|76\s*(degrees|F))|(never|not)\s+(above|over|exceed\w*)\s+76", read='no hit about the weather of Jul 4 to 8; the only Jacobs hits are index entries and a note of the Southern Historical Society Papers about Dr. Jacobs (Howard, Atlantic Monthly 1876)')
    r.el('time', 'Jul 7', 'The Itinerary: on July 7 headquarters moved from Gettysburg to Frederick and the corps marched', DOC, SUP, ['d_it7'])
    r.el('place', 'Army of the Potomac, | Littlestown to Walkersville', 'The Itinerary: the Twelfth Corps from Littlestown to Walkersville; the other corps from Emmitsburg, Two Taverns and Gettysburg toward Frederick', DOC, SUP, ['d_it7'])
    r.el('unit', 'French (replaces Sickles in | III Corps);', 'French: assumed command of the Third Corps on July 9', DOC, CONF, ['d_french'], scenario=['A', 'B'], note="the row has Jul 7; French's report has Jul 9; carried as scenarios, none chosen")
    r.el('unit', 'Slocum (29 | miles)', 'The Itinerary: the Twelfth Corps (Slocum) from Littlestown to Walkersville on Jul 7; two Twelfth Corps reports: a march of 29 miles to Walkersville on the 7th', DOC, PART, ['d_it7', 'd_m29a', 'd_m29b'], search=[s_29], note="the 29 miles is stated by a brigade report and a regiment's itinerary; Slocum is not named in the passages cited (the plan names him as the commander of the corps)")
    r.el('action', 'Heavy rains and mud; long | marches.', "Reports: July 7, the roads were in very bad condition owing to late rains; July 8, a march over wretched roads through a heavy rain-storm; the roads nearly impassable from the heavy rains of the night and morning", DOC, SUP, ['d_roads7', 'd_rain8', 'd_rain8b'])
    r.gap('action', 'Jacobs never recorded | above 76 F on Jul 4-8.', 'Jacobs recorded no temperature above 76 F on Jul 4 to 8', search=[s_j], tier=INF, note="Jacobs's table is not held")
    return r


def T3_189():
    r = R('T3-189', tags='W-GNC; LETT; W-PIERCE')
    r.cite_re('prov', 1, r"when this army left the vicinity of Gettysburg, a considerable number of dead remained \S+, and the provost.marshal.general contracted with a Mr\. \[Samuel\] Herbst, of Gettysburg, to bury them", expect='R006')
    r.cite_re('let7', 1, r"engaged assiduously, day and night, with little rest, until the 6th", expect='R016')
    s_s = r.look('Letterman: the medical work of the Second Corps ended on Jul 7', r"(second corps).{0,400}(7th|seventh).{0,200}(medical|hospital|surgeon)|(medical|surgeons?).{0,300}(second corps).{0,200}(7th|until the 7th)", read="no hit in the held text of the Official Records")
    s_t = r.look_lib('Tillie Pierce returning to Gettysburg on Jul 7', r"Tillie\s+Pierce.{0,400}(return|came back|home again|July\s+7)", read='no hit in the held library (the National Park Service guides name her and say she published her account in 1888; her book is not held)')
    s_w = r.look('the provost marshal seeking men, horses and wagons to bury the dead', r"(provost).{0,300}(men|laborers|horses|teams|wagons).{0,200}(bury|burial)", read="no hit in the held text of the Official Records")
    r.el('time', 'Jul 7', 'Letterman: medical officers engaged assiduously, day and night, until the 6th', DOC, PART, ['d_let7'], search=[s_s], note="the passage read gives the 6th; the row has the 7th for the end of the medical work of the Second Corps")
    r.el('place', 'Gettysburg', 'Meade: the dead left unburied in the vicinity of Gettysburg when the army left', DOC, SUP, ['d_prov'])
    r.el('unit', 'Provost Marshal', 'Meade: the provost-marshal-general contracted with Mr. Samuel Herbst of Gettysburg to bury the dead who remained unburied', DOC, SUP, ['d_prov'])
    r.el('action', 'Seeks men, horses and | wagons to bury the dead.', "Meade: the provost-marshal-general contracted with a Mr. Herbst of Gettysburg to bury the dead who remained unburied; a search of the Official Records found no request for men, horses and wagons", DOC, PART, ['d_prov'], search=[s_w], note='a contract for the burial is stated; the men, horses and wagons are not')
    r.el('action', 'Medical work ends (II | Corps).', 'Letterman: the medical officers of the Second Corps worked day and night with little rest until the 6th', DOC, PART, ['d_let7'], search=[s_s], note='the 6th in the passage against the 7th of the row')
    r.gap('plan note', 'Tillie Pierce returns Jul 7.', 'Tillie Pierce returns on Jul 7', search=[s_t], tier=INF)
    return r


def T3_190():
    r = R('T3-190', tags='W-RET')
    r.cite_re('buf7', 1, r"July 7, the division moved to Boonsborough, the Reserve Brigade camping well in advance on the Hagerstown road", expect='R337')
    r.cite_re('buf6', 1, r"At about 5 p\. m\., when near Saint James. College, the enemy.s pickets were discovered", expect='R337')
    itin(r, 'it7', r"Buford.s and Kilpat.{0,3}rick.s cavalry divisions and Huey.s brigade, of Gregg.s cavalry di.{0,3}vision, moved from Jones. Cross-Roads to Boonsborough")
    s_jo = r.look('the 6th U.S. Cavalry in a fight near Funkstown or Williamsport on the evening of Jul 7 (Jones, p. 754)', r"(sixth|6th)\s+(u\. s\. |united states )?cavalry.{0,400}(funkstown|williamsport)|(funkstown|williamsport).{0,400}(sixth|6th)\s+(u\. s\. |united states )?cavalry", read="read the 1 hit: a brigade report that the brigade fought the enemy near Funkstown on the 10th (on foot; the 6th U. S. Cavalry is not named in the passage); no report puts a fight of the 6th U. S. Cavalry at Williamsport or Funkstown on the evening of Jul 7")
    r.el('time', 'Jul 7 ~17:00', "Buford: on July 7 the division moved to Boonsborough; the Itinerary: on Jul 7 Buford's and Kilpatrick's divisions moved from Jones' Cross-Roads to Boonsborough; the fight at Williamsport was on Jul 6 at about 5 p. m.", DOC, CONF, ['d_buf7', 'd_it7', 'd_buf6'], scenario=['A', 'B'], note='the reports place the fight on Jul 6; no report read gives a fight at Williamsport on Jul 7')
    r.el('place', 'Williamsport', "Buford: on Jul 7 the division moved to Boonsborough (not to Williamsport); the fight near Williamsport of Jul 6", DOC, CONF, ['d_buf7', 'd_buf6'], scenario=['A', 'B'])
    r.el('unit', 'Buford (6th US Cav) vs | Imboden', "Buford's division, reserve brigade (with the 6th U.S. Cavalry), against Imboden's command on Jul 6", DOC, PART, ['d_buf6'], search=[s_jo], note="the 6th U.S. Cavalry belongs to the Reserve Brigade; the fight read is the one of Jul 6")
    r.el('action', 'Within half a mile of the | train, repulsed.', "Buford: on Jul 6 the enemy was driven to within half a mile of his trains at the town, when he came out strong enough to prevent farther progress", DOC, PART, ['d_buf6'], note='the words are the report of Jul 6 (T3-186), not a second fight of Jul 7')
    r.el('plan note', 'Date conflict with Jul 6 | (see above).', "The plan marks the date conflict with Jul 6 (T3-186); Buford puts the Williamsport fight on Jul 6", DOC, CONF, ['d_buf7', 'd_buf6'], scenario=['A', 'B'])
    return r


ROWS = [T3_183, T3_184, T3_185, T3_186, T3_187, T3_188, T3_189, T3_190]
