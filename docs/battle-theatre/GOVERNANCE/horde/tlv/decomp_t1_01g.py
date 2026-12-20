"""T1 series, batch 1 part g: atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
from decomp_t1_lib import R, look, cite_file, borrow, recut

DOC, INF, X, SUP, PART, CONF, PP, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural', 'procedural'
NC_NEXTDAY = "the heading line of the next day's weather table, which the extraction ran into this row; it is the claim of the next day's own row, not of this row"
NC_SRC = "the plan's list of where to look; not a claim of this row"
NC_ACTOR = "the plan's label of the actor of a weather row (the weather of the area), not a claim"
IT28 = ['The First Corps marched from Middletown to Frederick', 'the Second Corps from Barnesville to Monocacy Junction', 'from Middletown to near Woodsborough', 'the Sixth Corps from near Poolesville to Hyattstown', 'the Eleventh Corps from Middletown to near Frederick']


def T1_029():
    r = R('T1-029', tags='A-Gaps')
    recut(r, 'T1-029', 'it28', IT28, 'it28')
    recut(r, 'T1-029', 'early_smoke', ['A short time before night, I rode out in the direction of Columbia Bridge', 'I saw an immense smoke rising in the direction of the Susquehanna', 'to proceed from the burning of the bridge in question'], 'smoke')
    s_b = look(r, "exact bivouac sites of the corps on the night of Jun 28", r"(bivouac|encamp|camp).{0,100}night of (the )?28th|night of (the )?28th.{0,100}(bivouac|encamp|camp)")
    r.el('time', 'Jun 28 NIGHT', 'The marches of Jun 28 ended at the places the Itinerary gives (the night itself is not described)', DOC, PART, ['it28'])
    r.el('place', 'Army-wide', base=1, note=None)
    r.el('unit', 'Both armies', 'The Union corps (Itinerary) and Longstreet at Chambersburg, Anderson at Fayetteville, Rodes at Carlisle, Early at York and Gordon at Wrightsville', DOC, SUP, ['it28', 'frem_28', 'anderson', 'rodes27', 'early_york'])
    r.el('event', 'Nightly positions of III, V, VI, II Corps and Longstreet, Jun 28:', 'The Itinerary: First Corps at Frederick, Second at Monocacy Junction, Third near Woodsborough, Sixth at Hyattstown, Eleventh near Frederick, Fifth at Ballinger\'s Creek (Crawford joined it); Longstreet\'s headquarters at Chambersburg and McLaws\' artillery a mile beyond it', DOC, PART,
          ['it28', 'it28b', 'hancock_assumed', 'cabell', 'frem_28', 'anderson', 'rodes27', 'early_york', 'smoke'], note="the places the marches of Jun 28 ended are given; the bivouac sites of the night are not", search=[s_b])
    r.el('event', 'not found', 'The nightly positions of Jun 28 were not found in the sources the plan searched', DOC, PART, ['it28', 'cabell'], note='found in part (the day\'s destinations); the exact bivouacs are not stated', search=[s_b])
    r.notclaimed('OR vol. 27 pt. 1/2; Coddington', NC_SRC)
    r.notclaimed('Monday June 29. Weather: dry, warming; 66/72/69 F.', NC_NEXTDAY)
    return r


def T1_030():
    r = R('T1-030', tags='ENV-Strategy')
    s_t = look(r, "temperatures of Jun 29", r"thermometer|fahrenheit|meteorolog")
    s_t2 = look(r, "temperatures of Jun 29", r"thermometer|fahrenheit|degrees", names=['jacobs', 'compiler'])
    r.el('time', 'Jun 29 all day', 'Jun 29: the day was rainy (XI Corps); the XII Corps marched during a heavy rain-storm; the I Corps over mud roads; Longstreet\'s column in excessive heat, dry weather and dust', DOC, CONF, ['howard_rain', 'slocum_rain', 'batch_mud', 'eshleman'], scenario=['B', 'C'])
    r.el('place', 'Region', 'Frederick to Emmitsburg (XI, I, XII Corps and the 107th Pennsylvania), Chambersburg road (Longstreet\'s column)', DOC, PART, ['howard_rain', 'slocum_rain', 'bown29', 'eshleman'], note='regional statements; none for Gettysburg')
    r.notclaimed('Environment', NC_ACTOR)
    r.el('event', 'Dry;', 'The day was dry', DOC, 'contradicted', ['howard_rain', 'slocum_rain', 'batch_mud', 'roath_mud', 'bown29', 'lee_inclement'], scenario=['A', 'B'], note='the Union corps and Lee record rain and mud on Jun 29; only Longstreet\'s column speaks of dry weather (it marched to Fayetteville, with heat and dust)')
    r.el('event', 'ground drying,', 'The ground was drying', DOC, CONF, ['batch_mud', 'eshleman'], scenario=['A', 'C'], note='mud roads (I Corps) against dry weather (Longstreet\'s column)')
    r.el('event', 'roads begin to dust under columns (dust inferred);', 'The roads began to dust under the columns', INF, CONF, ['eshleman', 'batch_mud'], scenario=['A', 'C'], note="dust is stated for Longstreet's column (Washington Artillery) and mud for the Union columns")
    r.el('count', '66 F at 07:00, 72 F at 14:00, 69 F at 21:00', 'The temperature was 66 F at 07:00, 72 F at 14:00 and 69 F at 21:00', PP, PROC, (), search=[s_t, s_t2], note='values of the weather model; no held text gives a reading for Jun 29')
    r.gap('plan note', 'Temperatures documented, dust inferred', 'The temperatures are documented by readings', search=[s_t, s_t2], note="the readings the plan attributes to Jacobs are in no held text; dust is carried above as stated for Longstreet's column only")
    return r


def T1_031():
    r = R('T1-031', tags='OR-Gordon')
    r.el('time', 'Jun 29 morning', 'Leaving Wrightsville on the morning of the 29th, Gordon sent the cavalry to burn the railroad bridges', DOC, SUP, ['gord14'])
    r.el('place', 'Wrightsville to York', 'Leaving Wrightsville Gordon sent the cavalry along the railroad leading to York; he marched his brigade to York', DOC, SUP, ['gord14', 'gord_rejoin'])
    r.el('unit', 'Gordon’s brigade and cavalry', 'Gordon with his brigade and the cavalry under his command', DOC, SUP, ['gord14', 'gord_rejoin'])
    r.el('action', 'Cavalry burns 14 railroad bridges toward York;', base=1)
    r.el('action', 'brigade marches to York and rejoins Early after separation since Jun 26', base=2, note=None)
    return r


def T1_032():
    r = R('T1-032', tags='W-GC')
    r.el('time', 'Jun 29', 'Early occupied York on Jun 28 (Gordon entered in the morning, Early followed); a Harrisburg dispatch has the rebels in York at five o\'clock on the evening of Jun 27; Early was still at York on the evening of Jun 29', DOC, CONF, ['early_28', 'jac_york', 'dnl_york', 'early_29'], scenario=['A', 'B', 'C'])
    r.el('place', 'York', 'The town of York, entered without opposition; Hays\' and Smith\'s brigades at Lauck\'s Mills two miles north', DOC, SUP, ['early_28', 'early_laucks'])
    r.el('unit', 'Early’s division', "Early's division: Gordon, Avery's command, Hays' and Smith's brigades", DOC, SUP, ['early_28', 'early_laucks'])
    r.el('action', 'Occupies York', base=3)
    return r


def T1_033():
    r = R('T1-033', tags='OR-Rodes')
    r.el('time', 'Jun 29', "Rodes' division reached Carlisle on the 27th and set out for Cashtown on the 30th; Jenkins' cavalry reconnoitred the defences of Harrisburg on the 29th", DOC, SUP, ['rodes27', 'rodes30', 'rodes_jenkins'])
    r.el('place', 'Carlisle', base=1, note=None)
    r.el('unit', 'Rodes’ division (Daniel, Iverson, Ramseur at U.S. Barracks;', base=2, note=None)
    r.el('unit', 'Doles on Dickinson College campus; O’Neal’s Alabama brigade picketing the Baltimore Turnpike ≈1.5 mi out)', "Doles' brigade bivouacked on the campus of Dickinson College; the Alabama brigade (Col. O'Neal) bivouacked on and picketed the Baltimore turnpike, 1 1/2 miles from town", DOC, SUP, ['rodes_doles', 'rodes_alabama', 'rodes_oneal'])
    r.el('action', 'Division in camp at Carlisle;', base=1, note=None)
    r.el('action', 'Jenkins’ cavalry scouts toward Harrisburg', base=3)
    return r


def T1_034():
    r = R('T1-034', tags='OR-Hill')
    r.el('time', 'Jun 29', 'On the morning of June 29 the Third Corps was encamped near Fayetteville', DOC, SUP, ['hill_camp'])
    r.el('place', 'Fayetteville, Chambersburg-Gettysburg road', 'The corps was encamped on the road from Chambersburg to Gettysburg, near the village of Fayetteville', DOC, SUP, ['hill_camp'])
    r.el('unit', 'A.P. Hill’s III Corps (Anderson, Heth, Pender; five artillery battalions under Col. R.L. Walker)', 'The Third Corps (Hill\'s report), composed of the divisions of Anderson, Heth and Pender and five battalions of artillery under Col. R. L. Walker', DOC, SUP, ['hill_camp'])
    r.el('action', 'Corps camps near Fayetteville;', base=1, note=None)
    r.el('action', 'Hill’s orders were toward York', base=2)
    return r


def T1_035():
    r = R('T1-035', tags='OR-Heth; W-BG')
    r.el('time', 'Jun 29', 'The division reached Cashtown on the 29th of June (Heth; Hill: on the 29th I moved Heth\'s division to Cashtown)', DOC, SUP, ['heth_or', 'hill8'])
    r.el('place', 'Cashtown (9 mi from Gettysburg per Heth; 8 per Wikipedia)', 'Cashtown is nine miles from Gettysburg (Heth, in his report and in SHSP vol. 6; Buford); eight miles (Hill, Fremantle, Alexander)', DOC, CONF, ['heth_or', 'heth_shsp', 'buford9', 'hill8', 'frem8', 'alex8'], scenario=['A', 'B'])
    r.el('unit', 'Heth’s division', "Heth's division", DOC, SUP, ['heth_or', 'hill8'])
    r.el('action', 'Reaches Cashtown at the base of South Mountain', 'Cashtown is situated at the base of the South Mountain, on the direct road from Chambersburg via Fayetteville to Gettysburg (Heth)', DOC, SUP, ['heth_or', 'heth_shsp'])
    r.el('plan note', 'Distance 8 vs 9 mi', 'Cashtown is some 8 miles (Hill, Fremantle, Alexander) or 9 miles (Heth, Buford) from Gettysburg', DOC, CONF, ['hill8', 'frem8', 'alex8', 'heth_or', 'buford9'], scenario=['A', 'B'])
    return r


def T1_036():
    r = R('T1-036', tags='W-BG; W-GC')
    r.el('time', 'Jun 29', 'On the night of the 28th a scout\'s information was received; Hill\'s corps was ordered to move toward Cashtown on the 29th; Ewell was recalled and on the 29th was starting for Harrisburg when ordered to Cashtown', DOC, SUP, ['lee_scout', 'lee_orders', 'ewell_order'])
    r.el('place', 'Chambersburg to Carlisle arc', 'Lee at Chambersburg (Hill and Longstreet near it) and Ewell recalled from Carlisle', DOC, PART, ['lee_orders', 'lee_ewell', 'ewell_order'], note="the orders went along the line Chambersburg-Carlisle; the 'arc' is the plan's description")
    r.el('unit', 'Lee’s army', 'Lee\'s army: Hill\'s corps, Longstreet, Pickett\'s division at Chambersburg, Ewell\'s corps', DOC, SUP, ['lee_orders'])
    r.el('action', 'Lee learns the Union army has crossed the Potomac', base=1, note=None)
    r.el('action', 'and orders concentration at Cashtown', base=2)
    r.el('plan note', 'Order date also given as Jun 30 evening (W-GC)', 'A further order reached Ewell at Heidlersburg on the night of Jun 30; the first orders are those of Jun 29', DOC, CONF, ['ewell_order'], scenario=['A', 'B', 'C'])
    return r


def T1_037():
    r = R('T1-037', tags='W-GC')
    r.cite_re('sh_tab', 1, r"Sporting Hill, near Harrisburg, Pa\., June 30")
    r.cite_re('sh_bris', 2, r"A reconnaissance was made on the 30th by.{0,120}to Sporting Hill")
    r.el('time', 'Jun 29 late afternoon', "The head of Stuart's column reached Westminster about 5 p. m.; word came about 3.30 p. m. that the enemy advanced in force", DOC, SUP, ['stuart5', 'knight_330'])
    r.el('place', 'Westminster, MD', 'Westminster, Md.', DOC, SUP, ['stuart5', 'gr_westminster'])
    r.el('unit', 'Stuart vs 1st Delaware Cavalry (Maj. N.B. Knight)', "A squadron of the First Delaware Cavalry disputed Stuart's advance; Knight commanded two companies, 95 men", DOC, SUP, ['stuart_routed', 'knight95'])
    r.el('action', 'Two companies routed', "Knight: two companies, 95 men; Stuart: what were not killed were captured or fled", DOC, SUP, ['knight95', 'stuart_routed'])
    r.el('plan note', 'Jenkins at Sporting Hill dated Jun 29 in text, Jun 30 in table (W-GC)', 'The skirmish at Sporting Hill, near Harrisburg, is dated June 30 in the Official Records (the table of engagements; a report of the reconnaissance made on the 30th); June 29 is in no held text', DOC, PART, ['sh_tab', 'sh_bris'], note='Jun 30 stated; the Jun 29 dating of the text the plan names is not in the held reports')
    return r


def T1_038():
    r = R('T1-038', tags='OR-Williams')
    recut(r, 'T1-038', 'williams', ['Reports of Brig. Gen. Alpheus S. Williams', 'commanding First. Division of, and Twelfth Army Corps', 'On June 29, through Frederick to Taney'], 'w_unit', page='770-771')
    r.el('time', 'Jun 29', 'Williams: on June 29, through Frederick to Taneytown; Itinerary, Jun 29: the Twelfth Corps from Frederick to Taneytown and Bruceville', DOC, SUP, ['w_unit', 'it29'])
    r.el('place', 'Frederick to Taneytown', 'Through Frederick to Taneytown, Md.', DOC, SUP, ['w_unit', 'it29'])
    r.el('unit', 'XII Corps, 1st Division (A.S. Williams)', "Reports of Brig. Gen. Alpheus S. Williams, commanding First Division of the Twelfth Army Corps", DOC, SUP, ['w_unit'])
    r.el('action', 'Marches Frederick to Taneytown', base=1, note=None)
    return r


ROWS = [T1_029, T1_030, T1_031, T1_032, T1_033, T1_034, T1_035, T1_036, T1_037, T1_038]
