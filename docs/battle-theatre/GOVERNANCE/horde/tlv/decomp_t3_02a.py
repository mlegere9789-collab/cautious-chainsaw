"""T3 series, batch 2 part a (T3-029 to T3-034): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
EPH = 'computed with the project ephemeris, not independently checked against a table'


def T3_029():
    r = R('T3-029', tags='NPS-LRT; W-LRT-W')
    r.cite_re('ga_wall', 1, r"At night this ridge, naturally strong, was strengthened by building a stone wall about half way down the slope, wherever the rocks offered no protection", expect='R217')
    r.cite_re('fi_10', 1, r"at 10 p\. m\. ascended the hill, which was occupied by a full brigade of the enemy", expect='R220')
    r.cite_re('fi_wall', 1, r"so I changed my position, throwing the left flank of the two regiments which had not gone up the hill around so as to completely cover the ravine between the two hills, and at once threw up a stone wall across the entire ravine and up the hill", expect='R220')
    r.cite_re('ga_weed', 1, r"A few moments after General Weed, the brigade commander, had placed his command in position on this ridge, he was mortally wounded on the summit, near the battery", expect='R217')
    r.cite_re('ma_hz', 1, r"First Lieut\. B\. F\. Rittenhouse says: The battery had been engaged only about an hour, when First Lieut\. Charles E\. Hazlett \(who .{3,14} the battery\) was shot in the head", expect='R221')
    r.cite_re('hu_rit', 1, r"Rittenhouse.s \(late Hazlett.s, D, Fifth United States", expect='R028')
    r.cite_re('ob_gi', 1, r"1st Ohio Light, Battery L, Capt\. Frank C\. Gibbs\. 5t.{1,3} United States, Battery D: Lieut\. Charles E\. Hazlett\. Lieut\. Benjamin F\. Rittenhouse", expect='R009')
    s_u = r.look("the construction time of the south-slope breastworks by unit, and the credit to Weed and the Pennsylvania Reserves", r"(breastwork|stone\s+wall).{0,200}(south\s+slope|Little\s+Round\s+Top).{0,200}(Pennsylvania\s+Reserve|Weed)", read="no hit in the held text")
    r.el('time', 'Jul 3 pre-dawn (hour not given)', "Garrard: at night this ridge was strengthened by building a stone wall about half way down the slope; Fisher: ascended at 10 p. m. and the next morning threw up a stone wall across the entire ravine", DOC, CONF, ['ga_wall', 'fi_10', 'fi_wall'], scenario=['Row (NPS-LRT/W-LRT-W)', 'OR Garrard', 'OR Fisher'],
         note="the night of Jul 2 (Garrard) and the morning of Jul 3 (Fisher) are two readings for the walls; the row prints pre-dawn Jul 3 with no hour; none chosen")
    r.el('place', 'Little Round Top, south slope', "Garrard: the ridge, a stone wall about half way down the slope; Fisher: across the entire ravine between the two hills and up the hill", DOC, PART, ['ga_wall', 'fi_wall'], note="the south slope is not named; Fisher's wall is in the ravine between the two Round Tops")
    r.el('unit', 'Weed’s brigade,', "Garrard commands Weed's brigade (the 91st and 155th Pennsylvania, 140th and 146th New York); Weed was mortally wounded", DOC, SUP, ['ga_wall', 'ga_weed'])
    r.el('unit', 'five Pennsylvania Reserve regiments,', "Fisher's Third Brigade of the Pennsylvania Reserves took the Fifth and Twelfth Pennsylvania Reserves with the 20th Maine up the hill at 10 p. m.; the brigade of five regiments is not counted in the passage", DOC, PART, ['fi_10'], note="two Reserve regiments went up the hill (with the 20th Maine); five regiments are in the Reserves' brigade, not in the passage")
    r.el('unit', 'an Ohio battery;', "The order of battle lists Battery L, 1st Ohio Light Artillery (Gibbs); Hunt places Gibbs' battery on the extreme left, too far from the enemy to fire", DOC, PART, ['ob_gi'], note="its position on the south slope is not stated")
    r.el('unit', 'Hazlett’s Btry D 5th US (now Rittenhouse)', "Rittenhouse: Hazlett was shot in the head and died at 8 p. m.; Hunt: Rittenhouse's (late Hazlett's, D, Fifth United States)", DOC, SUP, ['ma_hz', 'hu_rit'])
    r.el('action', 'Stone breastworks on the south slope grow from the evening of Jul 2 into Jul 3 using abundant nearby rocks;', "Garrard: at night a stone wall was built about half way down the slope wherever the rocks offered no protection; Fisher: the next morning a stone wall across the ravine", DOC, PART, ['ga_wall', 'fi_wall'], note="'abundant nearby rocks' is the plan's phrase; Garrard speaks of the rocks of the slope")
    r.gap('action', 'the surviving visible breastworks are credited mostly to Weed and the PA Reserves.', 'The surviving visible breastworks are credited mostly to Weed and the Pennsylvania Reserves', search=[s_u], tier=INF, note="the reports credit Weed's brigade (Garrard) and Fisher's brigade; which walls survive is a statement of the present day, not of the reports")
    r.el('plan note', 'NPS says Union troops built them on Jul 2; Wikipedia says on the evening of Jul 2 or after. Construction-time by unit: gap.', "Garrard: at night (Weed's brigade); Fisher: the next morning (the Reserves); the construction time by unit is thus given by two reports, the secondary pages say Jul 2 or after", DOC, CONF, ['ga_wall', 'fi_wall'], scenario=['Row (NPS-LRT/W-LRT-W)', 'OR Garrard', 'OR Fisher'], note="the plan lists the by-unit time as a gap; the two reports give one each; carried")
    r.gap('plan note', 'Present-day rebuilt breastworks use original stones but are not a 1863 profile guarantee.', 'The present-day rebuilt breastworks use original stones and are not a guarantee of the 1863 profile', tier=INF, note="a caution of the plan about the modern works; no 1863 profile is derived from them (rule of the plan)")
    return r


def T3_030():
    r = R('T3-030', tags='ESH')
    r.el('time', 'Jul 3 before daylight', 'Eshleman: about midnight I received orders from Colonel Alexander to take position on the field before daylight', base=1)
    r.notclaimed('NIGHT', "the plan's night marker")
    r.el('place', 'Peach Orchard area', 'Miller about 100 yards to the left of the peach orchard', base=1)
    r.el('unit', 'Eshleman’s Washington Artillery (Miller, Norcom, Richardson batteries);', "Eshleman's battalion: Captain Miller, Captain Norcom with Lieutenant Battles, Captain Richardson with Lieutenant Hawes", base=1)
    r.el('unit', 'Dearing’s battalion; 5 guns of Cabell’s', "Major Dearing afterward took position with his battalion on my left, and five guns of Colonel Cabell's battalion were placed between Captains Norcom and Richardson", base=3)
    r.el('action', 'Batteries placed before daylight;', "Eshleman: the batteries were placed before daylight on the orders of Colonel Alexander", base=1)
    r.el('action', 'the left is pulled back to avoid enfilade;', "Eshleman: as soon as day broke it was apparent that to provide against an enfilade fire the left of my line had better be thrown back; Captain Norcom's battery was retired about 30 yards and Captain Richardson's moved about 200 yards to the left and rear", base=2)
    r.el('action', 'moderate fire;', 'Eshleman: my guns, with those of Captain Taylor, opened upon them moderately with evident effect', base=4)
    r.el('action', 'Norcom wounded.', 'Eshleman: Captain Norcom, struck by a piece of shell, had to retire from the field early in the day', base=5)
    return r


def T3_031():
    r = R('T3-031', tags='AR')
    r.reuse('ma_a')
    s_r = r.look("a South Carolina sharpshooter battalion firing over 200 rounds a man by the morning of Jul 3", r"(200|two hundred) rounds.{0,100}(each|per man|a man)|(95|ninety-five) rounds",
                 read="1 hit, read: testimony at the Winchester inquiry (June) that the garrison was ordered to keep two hundred rounds per gun for artillery and 140 rounds per man of small-arms ammunition; not a South Carolina sharpshooter battalion")
    r.gap('time', 'Jul 3 early morning', 'Over 200 rounds per man by the early morning of Jul 3', search=[s_r], tier=INF)
    r.gap('place', 'Seminary Ridge / Confederate sharpshooter lines', "Seminary Ridge and the Confederate sharpshooter lines", search=[s_r], tier=INF, note="which battalion and where: the plan does not say")
    r.el('unit', 'South Carolina sharpshooter battalion (CS)', "Maffett (3rd South Carolina Battalion): Captain Richardson's company (A) was thrown out early in the day as sharpshooters", DOC, PART, ['ma_a'], search=[s_r], note="the use of companies as sharpshooters is stated for Jul 2; that this is the battalion of the row is not")
    r.gap('action', 'Has fired more than 200 rounds per man by the morning of Jul 3 (reported figure).', 'The battalion has fired more than 200 rounds per man by the morning of Jul 3', search=[s_r], tier=INF, note="the only source of the figure is a magazine article; the Official Records give no such figure")
    r.gap('plan note', 'Unit identity beyond ‘SC sharpshooter battalion’ not given.', 'The unit identity beyond a South Carolina sharpshooter battalion', tier=INF, note="the plan's own statement")
    return r


def T3_032():
    r = R('T3-032', tags='ALEX; ABT-ART')
    r.cite_re('al_list', 2, r"about 4 p\. m\. I placed four batteries \(those of Captains .{1,4}George V\..{1,3} Moody, .{1,4}W\. W\..{1,3} Parker, .{1,4}0\. .{0,3}B\..{1,3} Taylor, and .{1,4}A\. B\..{1,3} Rhett, the latter commanded by Lieutenant .{1,4}S\. C\..{1,3} Gilbert, and the whole commanded by Ma.{0,3}j\. Frank Huger", expect='R464')
    r.cite_re('al_jw', 2, r"my two remaining batteries, .{1,12}Jordan.s and .{1,12}Woolfolk, jr\.", expect='R464')
    r.cite_re('al_dawn', 2, r"Sleeping on the field that night, and replacing ammunition, at dawn I again placed the whole battalion in position for the attack upon the enemy.s new line", expect='R464')
    r.cite_re('al_loss', 2, r"In the battle of Gettysburg, July 2 and 3, killed, 19 ; wounded, 114 ; missing.{1,4}6 ; total.{1,4}139 men\. There were also 2 killed and 3 wounded of a detachment of 8 gallant Mississippians at Captain Moody.s guns.{1,200}Horses killed and disabled in action, 116", expect='R464')
    s_m = r.look("Alexander spending most of the morning of Jul 3 deploying artillery", r"Alexander.{0,200}(most of the morning|all the morning|spent the morning).{0,100}(artillery|guns)", read="no hit in the held text")
    r.el('time', 'Jul 3 dawn NIGHT/TWILIGHT', 'Alexander: sleeping on the field that night, and replacing ammunition, at dawn I again placed the whole battalion in position', DOC, SUP, ['al_dawn'])
    r.el('place', 'Alexander’s battalion area (Peach Orchard to Emmitsburg Rd)', "Alexander: the batteries in action against the enemy in a peach orchard on the Emmitsburg pike (Jul 2); at dawn the whole battalion again in position for the attack upon the enemy's new line", DOC, PART, ['al_list', 'al_dawn'], note="the Peach Orchard and the pike are Jul 2 positions; the dawn position of Jul 3 is not described by place")
    r.el('unit', 'Huger’s batteries (Moody, Parker, Taylor, Rhett under Gilbert); Jordan; Woolfolk', "Alexander: the batteries of Moody, Parker, Taylor and Rhett (commanded by Lieutenant Gilbert), the whole commanded by Maj. Frank Huger; the batteries of Jordan and Woolfolk", DOC, SUP, ['al_list', 'al_jw'])
    r.el('action', 'Repositioned at dawn for the attack on the enemy’s new line;', "Alexander: at dawn I again placed the whole battalion in position for the attack upon the enemy's new line", DOC, SUP, ['al_dawn'])
    r.el('action', 'ammunition had been replaced on the night of Jul 2.', 'Alexander: sleeping on the field that night, and replacing ammunition', DOC, SUP, ['al_dawn'])
    r.gap('action', 'Alexander spends most of the morning deploying artillery.', 'Alexander spends most of the morning deploying artillery', search=[s_m], tier=INF, note="Alexander's report says the battalion was placed at dawn; the report does not say how he spent the morning")
    r.el('count', 'Battalion losses Jul 2-3: 19 killed, 114 wounded, 6 missing, 116 horses lost.', 'Alexander: in the battle of Gettysburg, July 2 and 3, killed 19, wounded 114, missing 6, total 139; horses killed and disabled 116', DOC, SUP, ['al_loss'], note="the same sentence adds 2 killed and 3 wounded of a detachment of Mississippians at Moody's guns, outside the 139; the digits are an OCR reading of one witness")
    r.notclaimed('-', "the plan's empty source cell")
    return r


def T3_033():
    r = R('T3-033', tags='CWN')
    r.reuse('ru_back', 'co_23', 'ca_345', 'g_4')
    r.cite_re('ru_430', 1, r"At 4.{1,4}30 o.clock on the morning of July 3, fire was opened on the position held by the enemy", expect='R273')
    s_s = r.look("Spangler's Spring named in the reports of the return of the Twelfth Corps", r"spangler.s\s+spring", read="no hit in the held text")
    r.el('time', 'Jul 3 ~04:00 NIGHT/TWILIGHT', "Ruger and Colgrove: the works were found occupied by the enemy about 22:00 on Jul 2; Candy: 3.45 a. m., Greene: 4 a. m., Ruger: 4.30 a. m. on Jul 3 our batteries opened on the position held by the enemy", DOC, CONF, ['ru_back', 'co_23', 'ca_345', 'g_4', 'ru_430'], scenario=['CWN', 'OR'],
         note="about 04:00 on Jul 3 (a secondary page) against about 22:00 on Jul 2 (the reports); at 03:45 to 04:30 the reports have the batteries opening, not a first discovery")
    r.el('place', 'Spangler’s Spring, lower Culp’s Hill', "Ruger: the breastworks on the left of the swale; Colgrove: our works on the left", DOC, PART, ['ru_back', 'co_23'], search=[s_s], note="Spangler's Spring and Culp's Hill are not named in the passages")
    r.el('unit', 'XII Corps elements', "Ruger's First Division, Colgrove's brigade, Kane's and Candy's brigades of the Second Division", DOC, SUP, ['ru_back', 'co_23', 'ca_345'])
    r.el('action', 'They return and find Confederates holding their works.', "Ruger: the breastworks on the left of the swale were found occupied by the enemy in force; Colgrove: the prisoners said Jones's and Steuart's brigades occupied our works", DOC, SUP, ['ru_back', 'co_23'])
    r.el('plan note', 'See overnight-return conflict above.', 'The return and the discovery are carried in row T3-023 and T2-244: about 22:00 on Jul 2 (reports) and about 04:00 on Jul 3 (secondary)', DOC, CONF, ['ru_back', 'co_23'], scenario=['CWN', 'OR'])
    return r


def T3_034():
    r = R('T3-034', tags='CABELL')
    r.cite_re('ca_house', 2, r"These guns were placed several hundred yards in front of the infantry, near a small brick house, and fronted the road leading from Gettysburg to Emmitsburg", expect='R435')
    r.cite_re('ca_20', 2, r"Captain McCarthy, who had, early in the morning, been placed 300 or 400 yards in advance of the skirmishers, fired 20 rounds, and, wi.{1,4} a section of another battery, succeeded in driving back an advancing line of the enemy", expect='R435')
    r.cite_re('mc_20', 2, r"On the morning of the 3d, I was ordered into position\. Reported to Major Eshleman ; was placed 300 or 400 yards in advance of the skirmishers ; fired 20 rounds, and, with a section of another battery, succeeded in driving back an advancing line of the enemy", expect='R436')
    r.el('time', 'Jul 3 early morning', "Cabell: Captain McCarthy had, early in the morning, been placed 300 or 400 yards in advance of the skirmishers; McCarthy: on the morning of the 3d I was ordered into position", DOC, SUP, ['ca_20', 'mc_20'])
    r.el('place', 'Cabell’s battalion, near a small brick house in front of the infantry', "Cabell: two 3-inch rifles of McCarthy's battery (Lieut. Anderson) and two Parrott guns of Fraser's battery were placed several hundred yards in front of the infantry, near a small brick house; McCarthy himself was 300 or 400 yards in advance of the skirmishers", DOC, PART, ['ca_house', 'ca_20'],
         note="the small brick house belongs to the guns of Anderson and Furlong; McCarthy's own position was in advance of the skirmishers: the row merges the two")
    r.el('unit', 'McCarthy’s battery (Cabell)', "McCarthy's battery of Cabell's battalion; McCarthy reported to Major Eshleman", DOC, SUP, ['ca_20', 'mc_20'])
    r.el('action', 'Fires 20 rounds at an advancing line early on Jul 3.', 'Cabell and McCarthy: fired 20 rounds, and with a section of another battery succeeded in driving back an advancing line of the enemy', DOC, SUP, ['ca_20', 'mc_20'])
    return r


ROWS = [T3_029, T3_030, T3_031, T3_032, T3_033, T3_034]
