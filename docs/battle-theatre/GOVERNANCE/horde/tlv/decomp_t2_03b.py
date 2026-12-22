"""T2 series, batch 3 part b (T2-080 to T2-087)."""
from decomp_lib import R

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
NC_W = "the plan's own qualifier of its tier mark (the tier rule is not changed by this record)"


def T2_080():
    r = R('T2-080', tags='EPP')
    r.notclaimed('(single weak source)', NC_W)
    s_c = r.look("Meade cancelling a planned attack of Slocum's, or Sickles given discretion in his position", r"(sickles|third corps).{0,300}(discretion|general instructions|such position)|(cancel|countermand|abandon).{0,200}(attack).{0,200}(slocum|culp)")
    r.el('time', 'Jul 2 ~10:00', 'At 9.30 a. m. army headquarters asked the commanding officer Twelfth Corps for his opinion on the practicability of attacking the enemy in his front', DOC, PART, ['hq_930'], note='the 9.30 inquiry is documented; about 10:00 for a cancellation is not')
    r.el('place', 'Meade / Slocum / Sickles', 'The headquarters of the army asked the commanding officer of the Twelfth Corps (Slocum); Sickles is not in the passage', DOC, PART, ['hq_930'])
    r.el('unit', 'Meade', 'The commanding general desires that you will at once examine the ground in your front and give him your opinion (the headquarters of the army)', DOC, PART, ['hq_930'], note='Meade is the commanding general of the army; the passage is headed from headquarters')
    r.el('action', 'Meade cancels Slocum’s planned Culp’s Hill attack;', "Headquarters asked at 9.30 a. m. for Slocum's opinion on the practicability of attacking the enemy in his front; no held text states a planned attack of Slocum's or its cancellation", DOC, PART, ['hq_930'], search=[s_c], note='EPP only for the cancellation')
    r.gap('action', 'Sickles receives discretion to place his corps within Meade’s general instructions.', "Sickles receives discretion to place his corps within Meade's general instructions", search=[s_c], tier=INF, note='not in the Official Records read')
    return r


def T2_081():
    r = R('T2-081', tags='DMNA60; GD219; HN-KH')
    r.notclaimed('Do not pre-place; animate construction 06:00 to 10:00-12:00 then incremental upgrades.', 'a display instruction of the plan, not a historical claim')
    s_p = r.look('picks and spades used to add earthwork on Culp\'s Hill', r"picks? and (spades?|shovels?)|(spades?|shovels?) and picks?|(axes|hatchets) and (spades?|shovels?)",
                 read="3 hits, all read: burial parties sent out on Jul 4 with every available pick and shovel (a brigade of the Twelfth Corps' neighbour, not earthwork); Lee's report of the enemy 'taking to his picks and shovels' near Williamsport (Jul 12 to 13); a New York dispatch of June 15 (spades and picks for the defence of the city). None is a regiment adding earthwork on Culp's Hill on Jul 2")
    s_3 = r.look('a line of about 300 yards for Greene, head logs or a traverse supervised by Greene', r"(300|three hundred) yards.{0,200}(greene|breastwork|intrench)|greene.{0,300}(head.?logs?|traverse)",
                 read="3 hits, all read: a regiment advancing about 300 yards to a stone wall (Jul 1 or 2); a brigade at not over 300 yards from a wall (Early's front, Jul 2); a picket line report of the Sixth Corps in the autumn. None concerns a line of 300 yards for Greene, head logs or a traverse")
    r.el('time', 'Jul 2 ~10:00-12:00', "Greene: by (OCR '13') o'clock we had a good cover for the men; Geary: breastworks immediately thrown up", DOC, PART, ['gr_cover', 'g_up'], note="the OCR prints '13 o'clock', which cannot be read as printed; 10:00 (DMNA) and noon (Gettysburg Daily) are secondary values")
    r.el('place', 'Culp’s Hill', "Geary: breastworks were immediately thrown up along our entire line (the division's line on the hill)", DOC, PART, ['g_up'], note="Culp's Hill is the row's name")
    r.el('unit', 'Greene, Kane, Williams’s division', "Greene (Third Brigade) and Geary (division) report; Kane's brigade and Williams's division are the neighbours named in Greene's report", DOC, PART, ['gr_cover', 'g_up'])
    r.el('action', 'Main works largely complete about 10:00 (DMNA) to noon (Gettysburg Daily);', "Greene: by (OCR '13') o'clock we had a good cover for the men", DOC, PART, ['gr_cover'], note="the hour is OCR '13'; 10:00 and noon are secondary values")
    r.gap('action', 'work continues through the day on angles and salients, head logs and the traverse;', 'Work continues through the day on angles and salients, head logs and the traverse', search=[s_3], tier=INF)
    r.gap('action', 'some regiments with picks and spades add earthwork.', 'Some regiments with picks and spades add earthwork', search=[s_p], tier=INF)
    r.gap('action', 'Greene supervises the traverse in person.', 'Greene supervises the traverse in person', search=[s_3], tier=INF)
    r.gap('action', 'Initial line about 300 yards for Greene.', 'The initial line is about 300 yards for Greene', search=[s_3], tier=INF)
    return r


def T2_082():
    r = R('T2-082', tags='HN-KH; HN-WF')
    r.el('time', 'Jul 2 ~10:00 to 14:00', 'Greene: skirmishers were thrown out immediately on taking position (about 6 a. m.); the seed has 10:00 to 14:00', DOC, CONF, ['gr_skirm'], scenario=['A', 'B'], note='the report ties the skirmish line to the taking of the position; the 10:00-14:00 window is the plan\'s')
    r.el('place', 'Culp’s Hill', "Greene: skirmishers moved toward the creek in our front", DOC, PART, ['gr_skirm'])
    r.el('unit', 'Greene’s skirmish line', "Greene's skirmishers", DOC, SUP, ['gr_skirm'])
    r.el('action', 'Greene sends a skirmish line down the slope', 'Our skirmishers were thrown out immediately on taking position, and moved toward the creek in our front', base=1)
    r.gap('action', 'and spreads the brigade into a single thin line, with a foot to several feet between men.', 'The brigade is spread into a single thin line with a foot to several feet between men', tier=INF, note='the extension of the line is in Greene\'s report at 6.30 p. m. (an order to occupy the whole of the intrenchments); the spacing is in no held text')
    r.el('plan note', 'Time of deployment not stated; placed before the 18:30 extension.', 'Greene: until 6.30 p. m. the brigade remained in position with occasional picket firing; then ordered to occupy the whole of the intrenchments', DOC, PART, ['gr_skirm'], note="the 6.30 p. m. extension is in Greene's report (not re-quoted in this record); the deployment time is not stated")
    return r


def T2_083():
    r = R('T2-083', tags='W-15NY')
    s_h = r.look("Hart's 15th New York Battery, four Napoleons, about 70 men", r"hart.{0,300}(fifteenth new york|15th new york)|(fifteenth new york|15th new york).{0,100}(battery).{0,300}(napoleon|reserve)",
                 read="11 hits, all read: the list of reports (Hart, Fifteenth New York Battery); Hunt: three batteries came up from the Artillery Reserve, Bigelow's, Phillips' and Hart's (Fifteenth New York, four 12-pounders), put in position on the left of Clark's; Hunt: Thompson's relieved Hart; Hunt: McGilvery's command included Hart's (four 12-pounders); praise of Captain Hart; Tyler's report: Hart's Fifteenth New York Independent Battery reporting at that time was placed in a peach orchard; the roster of batteries (four light 12-pounders). The 12-pounder guns and the Reserve are stated; no hit gives about 70 men or the hour 10:30 for this battery")
    r.el('time', 'Jul 2 ~10:30', 'Tyler: the remaining reserve batteries under McGilvery reported to me with the ammunition train about 10.30 a. m.', base=1)
    r.el('place', 'Reserve', 'The reserve batteries reported with the ammunition train', base=1, support=PART)
    r.cite_re('hu_hart', 1, r"came up from the Artillery Reserve with three batteries.{0,200}Hart.s \(Fifteenth New York, four 12-pounders\)", expect='R028')
    r.el('unit', 'Hart’s 15th New York Battery (four Napoleons, about 70 men)', "Hunt: Hart's battery (Fifteenth New York, four 12-pounders) came up from the Artillery Reserve (Jul 2); about 70 men is in no held text", DOC, PART, ['hu_hart'], search=[s_h], note="four 12-pounders (the Napoleon is a 12-pounder) and the Reserve are stated; the strength is not")
    r.el('action', 'In reserve.', 'The remaining reserve batteries reported with the ammunition train about 10.30 a. m.', base=1, support=PART, note='the battery of the row is not named in the sentence')
    return r


def T2_084():
    r = R('T2-084', tags='W-ECH; W-CEMH; GD-HOUSCH')
    s_s = r.look('Stewart\'s Battery B, 4th US at a lunette near the gatehouse', r"stewart.{0,300}(lunette|gate|cemetery)|(lunette).{0,300}(stewart|battery b)",
                 read="2 hits, both read: a regiment ordered to support Captain Stewart's battery (Jul 1); the report that, with the assistance of Lieutenant Stewart's and Captain Stevens' batteries, the enemy's lines were much reduced (about 5 p. m.). Neither mentions a lunette near the gatehouse")
    s_w = r.look('Wainwright commanding the guns on East Cemetery Hill and Stevens Knoll', r"wainwright.{0,300}(stevens|east cemetery|cemetery hill)",
                 read="6 hits, all read: the order of battle (Wainwright's artillery brigade); Wainwright moving two sections under Lieutenant Breck to a stone wall on the Seminary crest near Stevens' position (Jul 1); Hunt (cited here): the guns outside the cemetery gate and north of the Baltimore pike under Colonel Wainwright, from right to left Stevens', Reynolds' and others; a battery report that Wainwright took command of the artillery on that side of the pike; a battery report that Wainwright placed it on Cemetery Hill to the right of the turnpike")
    r.cite_re('hu_wain', 1, r"those outside of the cemetery gate and north of the Baltimore pike, under the command of Colonel Wainwright, First New York Artillery, were, from right to left: Stevens.{0,4} \(Fifth Maine", expect='R028')
    s_l = r.look('lunettes on East Cemetery Hill', r"lunette", read="1 hit, read: a court of inquiry on the works at Winchester in June ('a flank to one of the lunettes'); the word is in no text about Cemetery Hill")
    r.el('time', 'Jul 2 forenoon', 'Hunt: a small earthwork was thrown up in front of the guns; Whittier: temporary earthworks were thrown up covering the pieces (no hour)', DOC, PART, ['hu_work', 'wh_work'], note='the two passages give no hour; in place by 16:00 is the plan\'s')
    r.el('place', 'Cemetery Hill', 'Earthworks covering the pieces on the hill (Hunt, Whittier)', DOC, PART, ['hu_work', 'wh_work'])
    r.el('unit', 'Von Steinwehr’s division; batteries; Wainwright commanding guns on East Cemetery Hill and Stevens Knoll', 'Hunt: the guns outside the cemetery gate and north of the Baltimore pike were under Colonel Wainwright, Stevens\' (Fifth Maine) and Reynolds\' (L, First New York) among them (the positions of the day after); the division of Steinwehr is not in the passage', DOC, PART, ['hu_wain'], search=[s_w])
    r.gap('action', 'Hill fortified since July 1 (details undocumented).', 'The hill was fortified since Jul 1', tier=INF, note='Hunt and Whittier state earthworks thrown up for the guns; the dates are not in the passages')
    r.el('action', 'East Cemetery Hill lunettes are in place by about 16:00 (builders and dimensions unknown; battery crews and infantry details likely).', 'A small earthwork thrown up in front of the guns (Hunt); temporary earthworks covering the pieces (Whittier)', DOC, CONF, ['hu_work', 'wh_work'], scenario=['A', 'B'], search=[s_l], note="'lunettes' is the term of two modern sources; the reports speak of small per-gun earthworks: scale differs, two scenarios carried")
    r.el('plan note', 'The lunettes’ existence is documented; construction is inferred between the evening of July 1 and noon July 2 (soft).', 'Small earthworks for the guns are documented (Hunt, Whittier); the dates are inferred', INF, PART, ['hu_work', 'wh_work'], note='the existence of earthworks is documented; the word lunette and the dates are not')
    r.gap('plan note', 'Stewart’s Battery B, 4th US, holds a lunette near the gatehouse; Reynolds’/Breck’s Battery L, 1st NY, is marked on the hill.', "Stewart's Battery B, 4th US holds a lunette near the gatehouse; Battery L, 1st NY is marked on the hill", search=[s_s], tier=INF)
    return r


def T2_085():
    r = R('T2-085', tags='SS2; EPP; CWT')
    s_o = r.look("Lee ordering the attack of Jul 2 about 11:00 (Hood and McLaws on the left, Hill to threaten the centre, Ewell to divert)", r"(general lee|commanding general).{0,300}(determined|resolved|ordered).{0,300}(attack).{0,300}(left|longstreet)", read=None)
    r.el('time', 'Jul 2 ~11:00', 'Longstreet: fearing his force too weak, he delayed until General Law\'s brigade joined its division; Lee gives no hour', DOC, PART, ['l_delay'], note="no held text gives 11:00 for Lee's order; a forum claims 09:00 (low quality)")
    r.el('place', 'Lee / Longstreet', "Longstreet's report", DOC, PART, ['l_delay'])
    r.el('unit', 'Lee', "Lee's order is the subject; the held passage is Longstreet's", DOC, PART, ['l_delay'])
    r.el('action', 'Orders the attack: Hood and McLaws on the Union left, Hill to threaten the center, Ewell to divert on the right.', "Ewell: orders had come from the general commanding for him to delay his attack until he heard General Longstreet's guns open on the right (row T2-077); Longstreet delayed until Law's brigade joined", DOC, PART, ['l_delay'], search=[s_o], note='the plan of attack is partly stated by Ewell and Longstreet; the dispositions of Hood, McLaws and Hill by name are not re-quoted here')
    r.el('action', 'Longstreet orders the march and waits for Law’s brigade.', "Longstreet: I delayed until General Law's brigade joined its division", base=1)
    r.gap('plan note', 'A forum claims a 09:00 order (low quality).', 'A forum claims a 09:00 order', tier=INF, note='a forum is not a source; no held text')
    return r


def T2_086():
    r = R('T2-086', tags='PHIF')
    s_c = r.look("Sickles at Meade's headquarters about 11:00 complaining of his position", r"sickles.{0,300}(complain|dissatisf|not satisfied|uneasy|objection)|(complain).{0,200}(sickles|third corps).{0,200}position", read=None)
    r.gap('time', 'Jul 2 ~11:00', 'About 11:00', search=[s_c], tier=INF)
    r.gap('place', 'Sickles to Meade’s headquarters', "Sickles goes to Meade's headquarters", search=[s_c], tier=INF)
    r.gap('unit', 'Sickles', 'Sickles', search=[s_c], tier=INF, note='the person is documented in the army; the visit is not')
    r.gap('action', 'Complains about his position.', 'Sickles complains about his position', search=[s_c], tier=INF, note='the complaint and its hour are in no held text')
    return r


def T2_087():
    r = R('T2-087', tags='HESS; EPP; PHIF; AR USSS')
    r.cite_re('bir_12', 1, r"at 12 m\., believing from the constant fire of the enemy that a movement was being made toward the left, I received permission from Major-General Sickles to send 100 of Berdan.s sharpshooters, with the Third Maine regiment as a support", expect='R')
    r.cite_re('mea_12', 1, r"About 12 m\. a detachment of Berdan.s sharpshooters was sent into the woods near the point where the enemy.s crest opposite the left of our army cuts the Emmitsburg road", expect='R028')
    s_a = r.look("Berdan's men carrying Sharps rifles and wearing green", r"sharps.{0,3} (rifle|carbine)|(green|blue) (uniform|coat|jacket|dress)|target rifle",
                 read="3 hits, all read: a list of arms captured by a Virginia cavalry colonel (Colt's pistols, Sharps rifles, sabers); another cavalry report (5 Sharps carbines captured); a dispatch about rebels 'in gray and blue coats' at a railway ambush. None says Berdan's men carried Sharps rifles or wore green")
    r.notclaimed('Berdan’s men carried Sharps rifles (heavy target rifles stayed in wagons, one per company) and wore green, though many were in blue by 1863. 2nd', "the plan's note on the equipment of the sharpshooters: a statement of the plan's secondary sources, listed as a gap element below")
    r.notclaimed('USSS and 4th Maine roles at Pitzer’s are not covered.', "the plan's own statement of what it does not cover")
    r.el('time', 'Jul 2 ~11:00-11:15', 'Berdan: about 11 a. m. I received an order; Birney: at 12 m. he received permission from Sickles to send 100 of Berdan\'s sharpshooters; Meade: about 12 m. a detachment of Berdan\'s sharpshooters was sent into the woods', DOC, CONF, ['be_11', 'bir_12', 'mea_12'], scenario=['A', 'B', 'C'], note='about 11:00 (Berdan), 11:15 (EPP) and about 12:00 (Birney, Meade): carried as scenarios')
    r.el('place', 'Pitzer’s Woods', "Meade: the woods near the point where the enemy's crest opposite the left of our army cuts the Emmitsburg road; Pitzer's Woods is not named", DOC, PART, ['mea_12'], note="the name Pitzer's Woods is in no held report of the day")
    r.el('unit', 'Berdan’s 1st US Sharpshooters (about 100) and 3rd Maine (Lakeman, about 210 men) from Ward’s brigade, III Corps', "Birney: 100 of Berdan's sharpshooters with the Third Maine as a support; Lakeman: 14 officers and 196 rifles", DOC, PART, ['bir_12', 'la_196'], note="about 100 and the Third Maine are stated; 14 officers and 196 rifles is 210 under arms, matching 'about 210'")
    r.el('action', 'Reconnaissance begins.', 'Birney: believing a movement was being made toward the left, I sent 100 of Berdan\'s sharpshooters with the Third Maine as a support to feel the enemy\'s right', DOC, SUP, ['bir_12'])
    r.gap('plan note', 'EPP gives 11:15; Berdan’s report about 11:00; Birney’s report about noon.', 'The values of the three sources: EPP 11:15, Berdan about 11:00, Birney about noon', tier=INF, note="the values are carried as scenarios A, B and C in the time element; EPP is not a held text")
    r.gap('plan note', 'Berdan’s men carried Sharps rifles (heavy target rifles stayed in wagons, one per company) and wore green, though many were in blue by 1863.', "Berdan's men carried Sharps rifles (heavy target rifles stayed in wagons, one per company) and wore green, though many were in blue by 1863", search=[s_a], tier=INF)
    return r


ROWS = [T2_080, T2_081, T2_082, T2_083, T2_084, T2_085, T2_086, T2_087]
