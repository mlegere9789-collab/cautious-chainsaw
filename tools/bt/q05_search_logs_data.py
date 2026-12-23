"""The searches and the readings of the search logs of EG-0933..EG-0940, EG-0949 and EG-ANIM-07 (see q05_search_logs.py). Every `read` sentence was written after the hits of its search were read (review mode);
every quoted passage is verified verbatim by the tool. `found` is True only when a read hit gives a time, a place, a road, a march or a rate for the subject of the entry; a search whose hits were read and
give none is `negative` and the note says what the hits were."""

CLOCK = r"(\d{1,2}[.:]?\d{0,2}\s*(o.clock|p\. ?m|a\. ?m)|\bnoon\b|\b12 m\b|sunrise|daylight|sunset|\bdark\b)"


def near(a, b, w=150):
    return r"(%s).{0,%d}(%s)|(%s).{0,%d}(%s)" % (a, w, b, b, w, a)


def OR(sid, parts, pat, found, read='', quotes=(), recs=None, id=None, show=12):
    return dict(kind='or', source_id=sid, parts=parts, pat=pat, recs=recs, found=found, read=read, quotes=list(quotes), id=id or pat[:30], show=show)


def SV(sid, vols, pat, found, read='', quotes=(), only=None, id=None, show=12):
    return dict(kind='sv', source_id=sid, vols=vols, pat=pat, only=only, found=found, read=read, quotes=list(quotes), id=id or pat[:30], show=show)


def PL(sid, paths, pat, found, read='', quotes=(), id=None, show=12):
    return dict(kind='pl', source_id=sid, paths=paths, pat=pat, found=found, read=read, quotes=list(quotes), id=id or pat[:30], show=show)


def SCAN(sid, loc, note):
    return dict(kind='scan', source_id=sid, locator=loc, note=note)


SPECS = {}

R12C2D = ['OR27-1-R271', 'OR27-1-R272', 'OR27-1-R293', 'OR27-1-R294', 'OR27-1-R302', 'OR27-1-R303', 'OR27-1-R307']
R12C2D_REG = ['OR27-1-R%d' % n for n in range(295, 314) if n not in (302, 303, 307)]
SV_ALL = ['PA1', 'PA1B', 'PA2', 'NY1', 'NY2', 'NY3', 'ME', 'MI']
SV_IDS = 'PA-GB-1904+PA-GB-1914a+PA-GB-1914-v2+NY-GB-1900+NY-GB-1900-v2+NY-GB-1902-v3+ME-GB-1898+MI-GB-1889'
SCANS_TM = SCAN('TM-BACHELDER-1876', 'tmp/library/troopmaps/ia_atlastoaccompany00unit.pdf and tmp/library/troopmaps/loc_99447492_cw0326000c.jp2 (the Atlas plates and the LOC Bachelder 1883 map, held as image/PDF only); docs/battle-theatre/library/TROOP-MAPS-NOTES.md',
                'not read: the troop maps (Bachelder 1876 and 1883, the Atlas plates) are held as scans; their lines carry no OCR text a search can reach and no reading of the lines of this entry was made for this log; the tmp/library/troopmaps files were not opened by a search. The hours and roads this entry needs are NOT taken from them.')

SPECS['EG-0935'] = [
    OR('OR-27-1', [1], near(r'Baltimore\s+(pike|road|turnpike)', CLOCK), True,
       'The 19 hits within 150 characters of a clock time were read: one is a time at a place for the Second Division of the Twelfth Corps (Geary: the line on the extreme left at 5 p. m.); the others are the headquarters and the artillery on 2 July, Howard and the Eleventh Corps on Cemetery Hill, the First Division of the Twelfth Corps (Ruger, about 9 a. m. on 2 July) or batteries after arrival; none gives a rate of march.',
       ['At 5 p. m. this movement was consummated, and my line extended at that time from about half a mile west of the Baltimore turnpike'], id='0935-a'),
    OR('OR-27-1', [1], r'Two Taverns|Littlestown', True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0935-proposed.md): the report of the commander of the Second Division puts the division at Two Taverns on the Baltimore pike at 11 a. m. and on the road to the town at about 3 p. m.; the brigade reports and the corps reports give the same place (Candy: an hour or two there), and Greene gives distances along the road. This places the unit on the printed road at an earlier time than the ledger time at Cemetery Ridge; the passages do not state the time at the edge of the loaded ground, and no app data file was read to see whether Two Taverns lies inside the loaded ground.',
       ['On July 1, we moved from camp at 5 a. m., and reached Two Taverns at 11 a. m., where we halted to await further orders.',
        'accordingly, at about 3 p. m. advanced rapidly on the road to the town.',
        'July 1. — Marched to Two Taverns, Pa.; 8 miles; thence to the left of the battle-field near Gettysburg; 5 miles.',
        'Arrived at the Two Taverns; remained there for an hour or two, and marched in the direction of Gettysburg, Pa.',
        'July 1, marched by the Baltimore turnpike to Two Taverns, and from there to within about 2 miles from Gettysburg, when the brigade was placed in position, by direction of Brigadier-General Geary'],
       recs=R12C2D, id='0935-b'),
    OR('OR-27-1', [1], near(r'\b(July 1|1st (instant|of July)|On the 1st)\b', r'Two Taverns|Gettysburg|the field|vicinity', 200), True,
       'The 5 hits are the regimental reports of the Second Division that open with 1 July: the Twenty-ninth Pennsylvania (Kane\'s brigade) gives the hour of departure and the distance from the field when it halted; the 149th New York (Greene\'s brigade) gives the hours at Two Taverns (about 12 m. to 3.30 p. m.); the 137th New York gives the afternoon and the place; the 102d New York gives no hour.',
       ['On the afternoon of July 1, we arrived within 3 miles of Gettysburg, having left Littlestown at 7 a. m.',
        'On the afternoon of July 1, we marched from the village of Two • Taverns to near the town of Gettysburg',
        'marclied to Two Taverns, where we arrived at about 12 m., and the command rested until 3.30 p. m., when we were hastened forward in support of the First and Eleventh Corps'], recs=R12C2D_REG, id='0935-c'),
    OR('OR-27-3', [3], r'Two Taverns', True,
       'The orders and dispatches of the Army of the Potomac place the corps by road on 30 June and 1 July (the OCR text read prints the date of the second but no hour): the Twelfth Corps at Two Taverns, the Fifth at Hanover, the Second between Taneytown and Gettysburg, the Third at Emmitsburg.',
       ['Third Corps to Emmitsburg ; Second Corps to Taneytown ; Fifth Corps to Hanover ; Twelfth Corps to Two Taverns ; First Corps to Gettysburg : Eleventh Corps to Gettysburg (or supporting distance) ; Sixth Corps to Manchester.',
        'On his right, at Two Taverns, the Twelfth Corps ; at Hanover, the Fifth Corps ; the Second Corps is on the road between Taneytown and Gettysburg ; the Third Corps is at Emmitsburg.'], id='0935-d'),
    SV(SV_IDS, SV_ALL, r'Two Taverns|Baltimore (pike|turnpike)', True,
       'Of the 13 hits in the sections of the regiments of the Second Division, the 28th Pennsylvania (Candy\'s brigade) and a New York volume give the hour of leaving camp or the hour at Two Taverns; the others are 2 July onward. Regimental histories written years later: their tier is for the coordinator.',
       ['At 5 a. m., on July 1st, we left camp, marching through Littlestown and via the Baltimore pike to near Two Taverns where we halted, by reason of the pike being blockaded by the artillery and supply-trains of the troops preceding.',
        'On the morning of July ist we marched to a place on the Baltimore and Gettysburg Pike called Two Taverns, and halted for dinner. About 3 p. m. we heard the cannonading in our advance'],
       only=r'(28TH|29TH|109TH|111TH|147TH|60TH|78TH|102D|137TH|149TH)\s+(REGIMENT|PENN|NEW|INFANTRY|VOLUNTEER)', id='0935-e', show=20),
    SV('BL-3', ['BL3'], near(r'Two Taverns|Baltimore (pike|turnpike)', CLOCK), True,
       'Of the 5 hits, one gives the place of the Twelfth Corps and its distance from the town at about 1 p. m. (Howard\'s account); the others are the evening of 1 July and 2 July.',
       ['General Sickles was at that time, about 1 p. M., near Emmitsburg, and General Slocum reported to be near Two Taverns, distant between four and five miles from Gettysburg.'], id='0935-f'),
    OR('OR-27-1', [1], r'(miles an hour|rate of march|forced march|double.quick|rapidly|hastened)', False,
       'The 7 hits in the Second Division\'s reports are the words "rapidly", "hastened" and "double-quick" (the last at the Culp\'s Hill trenches, 2 July): no passage gives a rate of march (miles an hour, paces a minute) for 1 July.', recs=R12C2D, id='0935-g'),
    SCANS_TM,
]

RODES = ['OR27-2-R%d' % n for n in range(506, 534)]
EARLY = ['OR27-2-R%d' % n for n in range(470, 481)]
SPECS['EG-0936'] = [
    OR('OR-27-2', [2], near(CLOCK, r'Oak Hill|Oak Ridge|Heidlersburg|Middletown|arrived|reached|on the field|within \d+', 120), True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0936-proposed.md): of the 20 hits in the reports of Rodes\'s division (records R506 to R533) four give an hour at or near the field on 1 July: the 12th Alabama (Col. Pickens: about 11 a. m. near the town), Daniel\'s brigade report (about 12 m., within a distance of the town whose digit the OCR damages and is not read here), the 2d North Carolina Battalion (Capt. Williams: in action about 1 p. m.), the 4th North Carolina (Col. Grimes: about 4 p. m. near the battle-field). They do not agree with one another and none states a rate or the road; the ledger prints about 12:30 for the place. The other hits are the marches of June.',
       ['when we marched upon Gettysburg, by way of Heidlersburg, and arrived within 2^ miles of the town about 12 m.',
        'arrived near that place at 11 a. m. on July 1.',
        'went into action July 1, 1803, near the town of Gettysburg, Pa. , about 1 p. m.',
        'About 4 p. m. arrived near the battle-field, and formed in line of battle'], recs=RODES, id='0936-a', show=20),
    OR('OR-27-1', [1, 2, 3], r'Carlisle\s+(road|pike|turnpike)', False,
       'The 6 hits: Calef\'s battery (record R374, Buford\'s cavalry) uses "Carlisle road" and "Carlisle pike" for the road of its position outside the town on 30 June and of the advance of an enemy column at about 8 a. m. on 1 July; Smith and a dispatch use the name for Carlisle, Pennsylvania; a dispatch for Shippensburg. None is a report of Rodes\'s division and none gives an hour of a column of that division; whether Calef\'s name is the road of the ledger (north of the town) is not stated in the passage.', id='0936-b', show=20),
    OR('OR-27-1', [1, 2, 3], r'Oak\s+(Hill|Ridge)', False,
       '0 hits in the three parts: the name Oak Hill (or Oak Ridge) does not occur in the OCR text of the Official Records vol. 27; the 24 hits of the word "Oak" alone (checked) are White Oak Church, Green Oak, White Oak River, Oak Shade and oak woods elsewhere.', id='0936-c'),
    OR('OR-27-3', [3], r'Heidlersburg', True,
       'The hits in part 3 were read: dispatches of 26 June (Haller), a captured order of Early, orders of Pleasonton of 2 July, and a letter of Lee naming the road for a march; the dispatch of 1 July at 12 m. gives the Army of the Potomac\'s knowledge of the road (Meade: Ewell advancing from Heidlersburg); none prints an hour for the head of Rodes\'s column on the road.',
       ['July 1, 1863—12 m. (Copy received, War Department, 5 p. m.) General Couch, Harrisburg: The enemy are advancing on Gettysburg — Hill, from Cashtown; Ewell, from Heidlersburg'], id='0936-d', show=20),
    OR('OR-27-1', [1], r'Heidlersburg', True,
       'Buford\'s dispatch of 1 July (10.10 a. m.) places a large force on the Heidlersburg road driving his pickets, and Devin\'s report places the enemy line of battle coming from the direction of Heidlersburg against the cavalry on the right, held about two hours before the Eleventh Corps relieved it: a time and a road for the head of the Second Corps from the Union side, no clock time for Rodes\'s head of column.',
       ['Headquarters First Cavalry Division, Gettysburg, July 1, 1863—10.10 a. m.',
        'There is ^Iso a large force at Heidlersburg that is driving my pickets at that point from that direction.',
        'my skirmishers on the right were forced back by the advance of the enemy\'s line of battle, coming from the direction of Heidlersburg'], recs=['OR27-1-R337', 'OR27-1-R339', 'OR27-1-R253', 'OR27-1-R336'], id='0936-d2', show=20),
    SV('BL-3', ['BL3'], near(r'Oak (Hill|Ridge)|Carlisle (road|pike)|Heidlersburg', CLOCK, 200), True,
       'Of the 3 hits, one gives the hour at which Buford had reported Ewell\'s approach by the Heidlersburg road (a Union account written long after).',
       ['By 1 o\'clock, when this corps was arriving, Buford had reported Ewell\'s approach by the Heidlersburg road'], id='0936-e'),
    OR('OR-27-2', [2], r'(miles an hour|rate of march|forced march|double.quick|head of (the |my |his )?(column|division)|rear of the column)', True,
       'Of the 5 hits one is Rodes on 1 July (no hour); none gives a rate of march or the length of a column for 1 July.',
       ['upon arriving at Middletown, and hearing that Lieutenant-General Hill\'s corps was moving upon Gettysburg, by order of General Ewell, the head of the column was turned in that direction.'], recs=RODES, id='0936-f'),
    SCANS_TM,
]
SPECS['EG-0949'] = [
    OR('OR-27-2', [2], near(CLOCK, r'advance|ordered|line of battle|Gettysburg', 90), True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0949-proposed.md): Hays\'s report (Early\'s division, the brigade that "had been marching in the rear of the column") gives the hour at which Gordon\'s brigade was ordered to advance after the line was formed. Early\'s own report names the road ("the direct road from Heidlersburg") and no hour for 1 July (his "about 4 p. m." is of another day). The other hits are the Winchester battle of June and the retreat.',
       ['Brigadier-General Gordon, a little after 2 o\'clock, was ordered to advance.',
        'a space in the division line of battle had been left for my command, which had been marching in the rear of the column.'], recs=EARLY, id='0949-a', show=12),
    OR('OR-27-1', [1, 2, 3], r'Harrisburg\s+(road|pike|turnpike)', True,
       'Of the 12 hits, three give the Harrisburg road as the road by which the enemy came on 1 July together with an hour: Howard (about 12.30 p. m. Buford reports the enemy massing between the York and Harrisburg roads, 3 or 4 miles north of the town), Meade (the junction of Ewell\'s corps by the York and Harrisburg roads between 1 and 2 p. m.), Devin to Howard at 12.30 p. m. (a heavy line of infantry advancing on the Harrisburg road; the OCR prints the date "July 9", the content is the 1 July fight). Halleck and Schurz name the road (Schurz: batteries near it enfilading Barlow\'s line) without an hour of their own; the others are positions on the afternoon of 1 July (Howard\'s batteries and Schurz\'s), plans of June (Meade, a dispatch of 30 June) and marches of June (Carlisle, Chambersburg). These are Union times at the road; none is a time of a unit of Early\'s division at Barlow\'s Knoll.',
       ['the junction of Ewell\'s corps, coming on the York and Harrisburg roads, which occurred between 1 and 2 p. m.',
        'About 12.30 [p. m.] General Buford sent me word that the enemywas massing between the York and Harrisburg roads, to the north of Gettysburg, some 3 or 4 miles from the town.',
        'Headquarters Second Cavalry Brigade, July 9, 1863—12.30 p. m. General Howard : A heavy line of infantry, not less than a division, is advancing on the Harrisburg road'], id='0949-b', show=20),
    OR('OR-27-1', [1], r'Heidlersburg', True,
       'Buford at 10.10 a. m. and Devin place enemy infantry on the Heidlersburg road on 1 July (see EG-0936, same search): the road by which Early\'s division came; no clock time for Early\'s head of column.',
       ['There is ^Iso a large force at Heidlersburg that is driving my pickets at that point from that direction.'], recs=['OR27-1-R337', 'OR27-1-R339'], id='0949-c'),
    OR('OR-27-2', [2], r'(miles an hour|rate of march|forced march|double.quick|head of (the |my |his )?(column|division)|rear of the column)', False,
       'The 3 hits in Early\'s division reports (R470 to R480): the head of a column crossing a burning bridge (the Wrightsville bridge of June), the rear of the column (Hays, quoted above) and a forced march to Front Royal in June: no rate of march and no column length for 1 July.', recs=EARLY, id='0949-f'),
    SCANS_TM,
]

LS = ['OR27-2-R430', 'OR27-2-R426']
HOODMC = ['OR27-2-R%d' % n for n in range(431, 467)]
AHILL = ['OR27-2-R%d' % n for n in range(534, 565)]
SPECS['EG-0937'] = [
    OR('OR-27-2', [2], r'Marsh Creek|New Guilford|Greenwood|joined (about|at) noon|about 12 o.clock|a little after dark|greatly delayed', True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0937-proposed.md): Longstreet\'s report (9 hits, one passage) puts the heads of McLaws\'s and Hood\'s divisions on the Chambersburg road on the night of 1 July at about 4 miles from the town (Marsh Creek, a little after dark; about 12 o\'clock at night) and Law\'s brigade joining on 2 July about noon, and states what delayed the march (a division of the Second Corps and its wagon trains on the road): places and hours earlier than the ledger\'s 2 July times at Seminary Ridge and Herr Ridge, and a reason for lateness; no rate.',
       ['McLaws\' division, however, reached Marsh Creek, 4 miles from Gettysburg, a little after dark, and Hood\'s division got within nearly the same distance of the town about 12 o\'clock at night.',
        'Law\'s brigade was ordered forward to its division during the day, and joined about noon on the 2d.',
        'Our march was greatly delayed on this day by Johnson\'s division, of the Second Corps, which came into the road from Shippensburg, and the long wagon trains that followed him.'], recs=LS, id='0937-a'),
    OR('OR-27-2', [2], r'New Guilford|Marsh Creek|Greenwood|miles to reach|distance of \d+ miles|marched .{0,80} miles', True,
       'Of the 25 hits (reports of the artillery battalions, brigades and regiments of McLaws\'s and Hood\'s divisions, R431 to R466) two give the march of 1 or 2 July with an hour or a distance: Kershaw (the road occupied by Anderson\'s and Johnson\'s divisions and Ewell\'s train until 4 p. m.; camp about 2 miles from the town at 12 p. m.) and the 48th Alabama (Law\'s brigade: from New Guilford to the field, a distance of 20 miles). The 44th Alabama (R445) gives a distance whose digit the OCR damages ("2i miles"): not read, no number taken. The others are the marches of June.',
       ['occupied the road until 4 p. m., when we marched to a point on the Gettysburg road, some 2 miles from that place, going into camp at 12 p. m.',
        'marched from New Guilford to the field, a distance of 20 miles'], recs=HOODMC, id='0937-b', show=14),
    OR('OR-27-2', [2], near(r'Fayetteville|Cashtown|Seminary|daylight|the 2d|July 2|morning of the 2d', CLOCK, 160), True,
       'Of the 13 hits in the reports of Hill\'s corps (R534 to R564) four bear on the Chambersburg road: Anderson\'s division left Fayetteville soon after daylight on 1 July, was at Cashtown early in the afternoon and was moved on the morning of 2 July to a new line a mile and a half farther forward; Wilcox\'s brigade came within sight and hearing of the artillery fire at 2.30 p. m. on 1 July; Wright found his brigade in line at 7 a. m. on 2 July (the digit before "miles" in his sentence is damaged and not read); Heth\'s division left Cashtown at 5 a. m. on 1 July. Anderson\'s division is the ledger\'s PO-60 (noon, 2 July, Seminary Ridge): its report gives the morning of 2 July for the order, no clock hour for the arrival.',
       ['Soon after daylight on July 1, in accordance with the commands oi: the lieutenant-general, the division moved from Fayetteville in the direction of Cashtown. Arrived at the latter place early in the afternoon, and halted for further orders.',
        'when I received orders to take up a new line of battle on the right of Pender\'s division, about a mile and a half farther forward',
        'moved forward on the Chambersburg and Gettysburg turnpike. At 2.30 p. m. came within sight and hearing of a distant',
        'was ordered to move at 5 a. m. in the direction of Gettysliurg'], recs=AHILL, id='0937-c', show=14),
    OR('OR-27-1', [1, 2, 3], near(r'Chambersburg\s+(pike|road|turnpike)|Herr.s\s+(ridge|tavern)', CLOCK, 220), True,
       'Of the 9 hits three place a Confederate column on the Chambersburg road with an hour or a distance on the day: Johnson\'s division artillery (in front of Gettysburg just before dark on 1 July), Pickett\'s division (Armistead\'s brigade: after about 25 miles on 2 July bivouacked about 4 miles out, moved at 3 a. m. on 3 July) and a signal-station dispatch of 2 July 2.10 p. m. (troops on a by-road from Dr. Hall\'s house to Herr\'s tavern on the pike); one is a Union regiment (the 150th Pennsylvania reached the field about noon, 1 July, its line reaching to the Chambersburg road). The others are 30 June (a citizen\'s report) and 4 to 6 July.',
       ['moving along the Chambersburg road, appeared in front of Gettysburg just before dark of the same day.',
        'After a march of about 25 miles on the 2d the brigade bivouacked about 4 miles from Gettysburg, on the Chambersburg turnpike. From this position it moved at 3 a. m. on the 3d instant',
        'Those troops were passing on a by-road from Dr. Hall\'s house to Herr\'s tavern, on the Chambersburg pike.'], id='0937-d', show=14),
    SV('BL-3', ['BL3'], near(r'Chambersburg|Marsh Creek|Cashtown|Herr', CLOCK, 220), True,
       'Of the 16 hits three bear on the march of Hood\'s division: Law (left New Guilford at 3 o\'clock on the morning of 2 July and arrived shortly before noon, twenty-four miles: a different figure from the 20 miles of the 48th Alabama in OR), the account printed under the heading "Devil\'s Den, facing Little Round Top" (camp about midnight two miles out; the road occupied by trains of Ewell\'s corps; no march until about sunrise) and a text that repeats Longstreet\'s report; the others are the cavalry fight of 1 July and the retreat. Accounts written after the war; the section headings of the BL3 index are approximate for these pages (printed pages 316 to 332 are one run).',
       ['At 3 o\'clock on the morning of the 2d, under orders from General Longstreet, I moved as rapidly as possible toward Gettysburg, and arrived there shortly before noon, having marched the intervening distance of twenty-four miles in that time.',
        'owing, as we understood at the time, to the occupancy of the road by trains of the Second Corps, E well\'s, did not march until about sunrise'], id='0937-e', show=14),
    OR('OR-27-2', [2], r'(miles an hour|rate of march|forced march|double.quick|head of (the |my |his )?(column|division)|rear of the column|wagon trains)', True,
       'Of the 22 hits one is a head-of-column hour on the field (Kershaw, 2 July); the double-quick hits are the assaults; the rear-of-column hits are the retreat of 4 and 5 July; no rate of march in miles an hour or paces a minute for 1 or 2 July.',
       ['About 3 p. m. the head of my column came into the open field in front of a stone wall, and in view of the enemy.'], recs=LS + HOODMC + AHILL, id='0937-f', show=14),
    SCANS_TM,
]

V5 = ['OR27-1-R%d' % n for n in range(187, 223)]
SPECS['EG-0939'] = [
    OR('OR-27-1', [1], near(r'Hanover|Bonaughtown|bivouac|arrived|reached|marched|marching|moved', CLOCK, 100), True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0939-proposed.md): of the 81 hits in the Fifth Corps reports (R187 to R222) those of 1 and 2 July give, for the corps, its divisions, brigades and regiments, the road, the hours and the places: at Hanover on the afternoon of 1 July, the march resumed at about 5 to 7 p. m., bivouac at or near Bonaughtown or 3 to 5 miles from the field after midnight, the march resumed at 3.30 or 4 a. m. on 2 July and the arrival on the heights at about 7 or 8 a. m.; the Third Division (Crawford) marched nearly all of the night and was at McSherrystown at daylight. These put the units on the Hanover road at earlier hours than the ledger\'s 2 July places (Power\'s Hill about 8 a. m.; Little Round Top at night). The figures differ by a few hours between reports (Sykes: 7 p. m. from Hanover, midnight at Bonaughtown; the Third Brigade of the First Division (Rice) and the 83d Pennsylvania: left Hanover at 5 p. m., within 3 miles of the town at 1 a. m.; Barnes: arrived at Hanover at about 4 p. m.). No rate of march (miles an hour) is stated; Sykes\'s corps summary gives miles a day.',
       ['July 1. — Marched to Hanover, and relieved the cavalry there under General Kilpatrick. At 7 p. m. resumed the march, and at midnight bivouacked at Bonaughtown; 30 miles. July 2. — Marched at 4 a. m. for Gettysburg, 6 miles; arrived early.',
        'reaching the field of Gettysburg, via Liberty, Union Mills; Hanover, &c., about 8 a. m. on the latter date.',
        'on the following morning, July 1, left at an early hour for Hanover, where it arrived at about 4 o\'clock in the afternoon.',
        'the brigade bivouacked after 12 p. m., with the division in the woods by the roadside, 4 or 5 miles distant from the battle-field.',
        'Broke camp at 6 a. m., arriving at Hanover about 3 p. m. Left again at 5 [p. m.J, and arrived within 3 miles of Gettysburg at 1 a. m. [July 2], when we bivouacked.',
        'The night of July 1 was passed on the Hanover and Gettysburg road, 5 miles east of the latter place.',
        'At daylight on the 2d instant, while resting my command near Mc- Sherrystown, having marched nearly all the previous night'], recs=V5, id='0939-a', show=6),
    OR('OR-27-3', [3], near(r'Hanover|Bonaughtown|Sykes|Fifth Corps', CLOCK, 130), True,
       'Two of the hits are dispatches of 1 and 2 July that place the Fifth Corps on the Hanover road: Sykes at Bonaughtown on 2 July (the OCR prints the hour "13.30 a. m."; the hour digit is damaged and is not read) says he left Hanover at 7 p. m., marched 9 miles, will resume at 4 a. m. and that Crawford\'s division (the Pennsylvania Reserves) had not reached Hanover at that hour, and Pleasonton\'s order of 2 July places Gregg\'s cavalry 3 miles from Gettysburg on the Hanover road; the others are of other dates (the orders of 30 June that name Hanover for the Fifth Corps, the pursuit of 10 to 26 July).',
       ['I left Hanover at 7 p. m., and marched 9 miles to Bonaughtown, en route to Gettysburg. I shall resume my march at 4 a. m. Crawford\'s division had not reached Hanover at the hour I',
        'I understand your position to be 3 miles from Gettysburg, on the Hanover road.'], id='0939-b', show=4),
    OR('OR-27-1', [1, 2, 3], r"Powers?.{0,3}\s+Hill", False,
       '0 hits in the three parts of the Official Records: the name Power\'s (Powers\') Hill does not occur in the OCR text of the reports and dispatches; the Fifth Corps reports place the corps by the Hanover road, "massed near the bridge over Rock Creek, on the Baltimore pike" (Sykes) and in line facing the Gettysburg and Hanover road (Ayres), not at Power\'s Hill.', id='0939-c'),
    SV(SV_IDS + '+BL-3', SV_ALL + ['BL3'], r"Powers?.{0,3}\s+Hill", False,
       'The 24 hits (16 sections of the state volumes and Battles and Leaders) name Powers\' Hill as the place of Slocum\'s headquarters, the Twelfth Corps and Reserve Artillery, ammunition trains and a Sixth Corps brigade (Neill); none places a Fifth Corps unit there at 8 a. m. on 2 July.', id='0939-d', show=3),
    SV(SV_IDS + '+BL-3', SV_ALL + ['BL3'], near(r'Hanover|Bonaughtown', CLOCK, 160), False,
       'Read: the hits of the regiments of the Fifth Corps repeat the hours of the reports (OR) or are the cavalry fights at Hanover on 30 June; no further hour or rate for the march of the Fifth Corps on 1 and 2 July was found in these volumes beyond what the reports give.', id='0939-e', show=3),
    SCANS_TM,
]

III_C = ['OR27-1-R%d' % n for n in range(131, 187)]
SPECS['EG-0938'] = [
    OR('OR-27-1', [1], near(r'Emmitsburg|Gettysburg|bivouac|arrived|marched|reached', CLOCK, 90), True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0938-proposed.md): in the reports of the Third Corps (R131 to R186) the hits of 1 July give the units on the Emmitsburg road with hours: the Second Brigade at Emmitsburg at 3 p. m. (Ward) while regiments of the First Brigade (Graham: the 105th, 57th and 114th Pennsylvania) moved off at 1.15, about 2 or 4 p. m., the arrival at Gettysburg about dark (Ward), a short time after sunset (Moore, 99th Pennsylvania), about 7 p. m. (114th Pennsylvania) or at 5.30 p. m. (Birney: the OCR digit was not checked against the scan). The reports disagree by hours; Ward calls it a forced march over horrible roads and gives the distance (10 miles). The ledger prints "Dusk Jul 1 (about 20:00)" for Graham\'s brigade.',
       ['arrived at Emmitsburg, Md., on July 1, at 3 p. m., and, while making dispositions for bivouacking for tne night, received orders to proceed to Gettysburg, 10 miles distant',
        'The command arrived at Gettysburg about dark by a forced march over horrible roads, and bivouacked for the night.',
        'My command reached Gettysburg at 5.30 p. m., marching with enthusiasm and alacrity oyer the road, rendered almost impassable by mud',
        'moved with the rest of the brigade at 1.15 p. m., with 20 officers and 257 men, from a point about 1 mile east of Emmitsburg, Md.',
        'At 4 p. m. the order was countermanded, and we took up the line of march in the direction of Gettysburg, Pa.',
        'left Emmitsburg, Md., at about 2 p. m., and moved in the direction of Gettysburg, which place we reached at about 7 p. m.',
        'We arrived before Gettysburg, by way of the Emmitsburg road, a short time after sunset of the 1st instant'], recs=III_C, id='0938-a', show=6),
    OR('OR-27-1', [1], r'Emmitsburg', True,
       'Of the 59 hits in the reports of the First Corps (R029 to R075) those of 1 July give the corps on the Emmitsburg road with hours and distances: a regiment of the First Brigade of the First Division approached from the Emmitsburg pike and was near the town about 10 a. m.; a regiment left Emmitsburg at 7 a. m. and reached Gettysburg at 1 p. m.; Robinson\'s division marched from Emmitsburg bringing up the rear of the column and was about 3 miles out when it heard the firing; a regiment of Stone\'s brigade marched from about 4 miles north of Emmitsburg and was within about 3 miles of the town at the firing; the 150th Pennsylvania left camp near Emmitsburg and arrived on the field about noon. The reports differ by hours (10 a. m. near the town; noon; 1 p. m.); the ledger prints 10.20 for the vanguard on McPherson Ridge. The other hits are the marches of 29 June to 7 July.',
       ['approached Gettysburg from the Emmitsburg pike. About 10 a. m., when near the town of Gettysburg',
        'On the morning of Wednesday, the 1st, the division marched from Emmitsburg, bringing up the rear of the column, and when about 3 miles from Gettysburg',
        'On the morning of July 1, at 7 a. m., we left Emmitsburg,_Md., reaching Gettysburg, Pa., at 1 p. m. same day',
        'marched from a point about 4 miles north of Emmitsburg, Md. When we arrived within about 3 miles of Gettysburg, Pa., we heard the fire',
        'left camp near Emmitsburg, and about noon arrived on the battle-field at Gettysburg.'], recs=['OR27-1-R%03d' % n for n in range(29, 76)], id='0938-b', show=6),
    OR('OR-27-1', [1], r'Emmitsburg|Horner|Saint Joseph', True,
       'Howard\'s report of the Eleventh Corps gives the hour of the order and the roads: orders at 3.30 a. m. on 1 July and at 8 a. m. to march to Gettysburg, the First Division (Barlow, with Ames\'s brigade) following the First Corps by the direct (Emmitsburg) road, the Third and Second Divisions by the Horner\'s Mill road; Schurz\'s Third Division left camp at Emmitsburg at 7 a. m. by Horner\'s Mills. No hour of arrival at the town is read here for the First Division (the ledger prints 12.13 for Ames\'s regiments).',
       ['orders were received from him directing the corps to march to Gettysburg. The column was at once set in motion, my First Division, General Barlow commanding, following the First Corps by the direct route; my Third, General Schurz, and my Second, General Steinwehr, in the order named, taking the route by Horner\'s Mill.',
        'On July 1, at 7 a. m., the Third Division left its camp, near Saint Joseph\'s College, at Emmitsburg, with orders to march to Gettysburg by way of Horner\'s Mills.'], recs=['OR27-1-R243', 'OR27-1-R244', 'OR27-1-R253'], id='0938-c', show=6),
    OR('OR-27-3', [3], near(r'Emmitsburg', CLOCK, 110), True,
       'Of the 23 hits the dispatches of 30 June and 1 July place the Third Corps: ordered up to Emmitsburg at 12.45 p. m. on 30 June (Meade), at Emmitsburg at 3.15 p. m. on 1 July with the answer to Howard that it would move to Gettysburg immediately (Sickles).',
       ['Headquarters Army of the Potomac, June 30, 1863—12.45 p. m. Commanding Officer Third Corps: The major-general commanding directs that you move your corps up to Emmitsburg.',
        'Headquarters Third Corps, Emmitsburg, July 1, 1863 — 3.15 p. m. Major-General How^ard, Com,manding : General : I have at this moment received a communication from an officer of your staif, and also two written communications, dated at 1 and 1.30 p. m. I shall move to Gettysburg immediately.'], id='0938-d', show=4),
    SV(SV_IDS, SV_ALL, near(r'Emmitsburg', CLOCK, 130), True,
       'Of the 92 hits in the regimental volumes those of 1 July repeat the reports (left Emmitsburg about 1 p. m., arrived after dark about two miles south of the town; at Emmitsburg at 11 o\'clock; on the field at about 7 p. m.; the Eleventh Corps regiments left camp at Emmitsburg at 6 a. m.): regimental histories written years later; they agree with the order of the reports and differ in the hours.',
       ['On July 1, Ave left Emmitsburg about 1 p. m., and after a hard march through the mud, we arrived after dark at a point about two miles south of Get'], id='0938-e', show=10),
    SV('BL-3', ['BL3'], near(r'Two Taverns|Emmitsburg', CLOCK), True,
       'One hit: Howard\'s account places Sickles near Emmitsburg at about 1 p. m. on 1 July (see EG-0935).',
       ['General Sickles was at that time, about 1 p. M., near Emmitsburg'], id='0938-f'),
    SCANS_TM,
]

CUT_STONE = ['OR27-1-R%03d' % n for n in list(range(37, 43)) + list(range(61, 69))]
DIV_CORPS = ['OR27-1-R029', 'OR27-1-R032', 'OR27-1-R043', 'OR27-1-R044', 'OR27-1-R243', 'OR27-1-R253', 'OR27-1-R076']
RETREAT = r'retreat|fell back|falling back|retire|withdr[ae]w|Cemetery|through the town|through Gettysburg'
STATE_RET_ONLY = r'(143D|149TH|150TH|56TH|76TH|84TH|95TH|147TH|121ST|142D|151ST|80TH|2D|6TH|7TH|19TH|24TH|11TH|83D|88TH|90TH|97TH|12TH|13TH|16TH|94TH|104TH|107TH)\s+(REGIMENT|PENN|NEW|INFANTRY|VOLUNTEER|WISCONSIN|MICHIGAN|INDIANA|MAINE|MASS)'
SPECS['EG-0933'] = [
    OR('OR-27-1', [1], near(RETREAT, CLOCK, 120), True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0933-proposed.md): the reports of Cutler\'s and Stone\'s brigades and their regiments (R037 to R042, R061 to R068) give times for the retreat to Cemetery Hill that are later than the ledger\'s 17:00 arrival at the place for the brigade as a whole: Cutler\'s brigade was in action from 10 a. m. until 4 p. m. and rested on the hill; the 143d Pennsylvania (Stone\'s brigade, the last organized body to leave the field in its colonel\'s words) reached and halted on Cemetery Hill between 5 and 6 p. m.; Stone gives the retreat through the town without an hour. The conflict C-043 (retreat order 15:45 / 16:00 / 16:30 / 17:00) is a conflict of the order hour; these passages are hours of arrival.',
       ['the balance of the brigade, having been in action from 10 a. m. until 4 p. in., were allowed to rest for the night.',
        'passed through the streets under a destructive fire, and between 5 and 6 p. m. reached and was halted on Cemetery Hill.'], recs=CUT_STONE, id='0933-a', show=10),
    OR('OR-27-1', [1], near(RETREAT, CLOCK, 120), True,
       'The reports of the division, corps and Eleventh Corps commanders give the order hours of the retreat: Wadsworth ordered the command to retire at 3.45 (the First Division); Doubleday received the order to withdraw at nearly 5 p. m. (the same words in Robinson\'s report); Howard sent word at about 4 p. m. that Doubleday must fall back, fighting, to Cemetery Hill; Coulter (Baxter\'s brigade) says the division was reformed at the cemetery at about 5 p. m. The hours are those of C-043; they are order hours, not arrival hours of a given regiment.',
       ['at 3.45 o\'clock I ordered the command to retire.',
        'from about noon until nearly 5 p. m., when I received orders to withdraw.',
        'About 4 p. m. I sent word to General Doubleday that, if he could not hold out longer, he must fall back, fighting, to Cemetery Hill',
        'through the town to the cemetery, where the division was reformed about 5 p. m.'], recs=DIV_CORPS, id='0933-b', show=10),
    SV(SV_IDS, SV_ALL, near(RETREAT, CLOCK, 120), True,
       'Of the hits in the sections of the regiments of the two brigades the regimental histories of the 149th and 150th Pennsylvania (Stone\'s brigade) give "ordered to retire in the afternoon, about 3.30" and the First Corps "in position on Cemetery Hill" by 5 o\'clock: written years later; they differ from the reports by half an hour.',
       ['until it was ordered to retire in the afternoon, about 3.30',
        'By 5 o\'clock the troops of the First Corps were in position on Cemetery Hill'], only=STATE_RET_ONLY, id='0933-c', show=20),
    SV('BL-3', ['BL3'], near(r'retreat|fell back|falling back|retire|withdr[ae]w', CLOCK, 130), True,
       'Of the hits in Battles and Leaders (read: those of 1 July) one gives an hour for the retreat of the troops to Cemetery Hill, tied to the entry of Ewell\'s troops into the town (a Union account written after the war, no unit named in the sentence); the others are 2 July, the Chickamauga and other chapters.',
       ['and the troops retreated to Cemetery Hill, Ewell entering the town about 4:30 p.m.'], id='0933-d', show=10),
    OR('OR-27-3', [3], near(r'Cemetery', CLOCK, 150), False,
       'Read: the single hit is a signal-station dispatch of 2 July (not an hour of the First Corps retreat); the dispatches of part 3 give no hour for the retreat of 1 July in this search. Hancock\'s report (OR27-1 R076, p. 368) says the line was ordered established on Cemetery Hill after the retreat of the First and Eleventh Corps, with no clock hour in the sentence read.', id='0933-e', show=6),
    OR('OR-27-1', [1], r'(miles an hour|rate of march|forced march|double.quick|at a run)', False, recs=CUT_STONE, read=
       'Read: the hits of Cutler\'s and Stone\'s reports are assaults and the retreat under fire; none gives a rate of march for the retreat or its distance in time.', id='0933-f', show=6),
    SCANS_TM,
]
SPECS['EG-0934'] = [
    OR('OR-27-1', [1], near(RETREAT, CLOCK, 120), True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0934-proposed.md): the reports of the commanders over the units of this entry (the First Division: Wadsworth; Doubleday; Robinson\'s division; Coulter for Baxter\'s brigade) give the order and arrival hours of the retreat to Cemetery Hill (3.45 order, about 5 p. m. withdrawal order and reformation, between 5 and 6 p. m. arrival of the last organized body); the reports of Meredith\'s own regiments (the 24th Michigan, 2d, 6th and 7th Wisconsin) give no hour for the retreat. The hours are those of C-043 and arrival hours differ from order hours.',
       ['at 3.45 o\'clock I ordered the command to retire.',
        'from about noon until nearly 5 p. m., when I received orders to withdraw.',
        'through the town to the cemetery, where the division was reformed about 5 p. m.'], recs=DIV_CORPS, id='0934-a', show=10),
    OR('OR-27-1', [1], r'Cemetery|through the town|through town|retire|fell back|falling back|retreat', False, recs=['OR27-1-R033', 'OR27-1-R034', 'OR27-1-R035', 'OR27-1-R036'], read=
       'Read: the 24 hits in the reports of Meredith\'s brigade regiments (24th Michigan, 2d, 6th, 7th Wisconsin) say the regiments retired to Seminary Ridge and fell back to Cemetery Hill or Culp\'s Hill; none gives an hour for the retirement, and none an arrival hour on the hill.', id='0934-b', show=4),
    OR('OR-27-1', [1], near(r'Cemetery (Hill|Ridge)|through the town|through Gettysburg', CLOCK, 200), True,
       'Of the hits in the First Corps reports (R029 to R075) several of 1 July give arrival or movement hours at the hill for Paul\'s, Baxter\'s and Biddle\'s brigades, the artillery and the Eleventh Corps: Coulter (Baxter\'s brigade, division reformed about 5 p. m.), Cooper\'s battery (about 5 p. m., all infantry support driven back, retired through Gettysburg to Cemetery Hill), the 143d Pennsylvania (between 5 and 6 p. m.); those of 2 July are later positions.',
       ['At about 5 p. m., all infantry support having been driven back, the battery was compelled to retire through Gettysburg to Cemetery Hill.'], recs=['OR27-1-R%03d' % n for n in range(29, 76)], id='0934-c', show=20),
    SV(SV_IDS, SV_ALL, near(RETREAT, CLOCK, 120), True,
       'Of the hits in the sections of the regiments of Biddle\'s, Paul\'s and Baxter\'s brigades the 121st Pennsylvania (Biddle) says its fragments were compelled to retire towards 4 p. m. to partial cover on the edge of the town: a regimental history written years later.',
       ['fragments of the four regiments were com pelled to retire, towards 4 p. m., to a partial cover on the edge of the town'], only=STATE_RET_ONLY, id='0934-d', show=20),
    OR('OR-27-1', [1], r'(miles an hour|rate of march|forced march|double.quick|at a run)', False, recs=['OR27-1-R%03d' % n for n in range(29, 76)], read=
       'Read: the 19 hits are assaults and advances at the double-quick; one (a regiment on the approach of 1 July) gives a distance at a gait ("marching in quick and double-quick time some 2 miles") and one a run "double-quick to the center" at about 6 p. m. of 2 July; none gives a rate for the retreat in miles an hour or paces a minute.', id='0934-e', show=8),
    SCANS_TM,
]

VI = ['OR27-1-R%03d' % n for n in range(223, 243)]
SPECS['EG-0940'] = [
    OR('OR-27-1', [1], near(r'Gettysburg|Taneytown|Manchester|Two Taverns|field|arrived|reached', CLOCK, 150), True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-0940-proposed.md): the reports of the Sixth Corps (R223 to R242) give hours at the field on 2 July that are earlier than the evening convention (19:32) of the day positions of Eustis\'s and Shaler\'s brigades: the corps and its brigades arrived at about 4 p. m. (Wright), after a march of about 35 miles that began at about 10 p. m. on 1 July (Torbert), on the field a little after 5 p. m. (Bartlett), and Shaler\'s brigade was formed in line on the left at 7 p. m. on the 2d. The reports differ among themselves by about an hour (3 p. m. to a little after 5 p. m.).',
       ['where it arrived about 4 p. m., after a march variously estimated at from',
        'On the night of July 1, about 10 o\'clock, the brigade started from near Manchester, Md., for Gettysburg. The distance by the route we marched was about 35 miles, and we made it by 4 p. m. on the 2d',
        'The brigade arrived on the field a little after 5 p. m.',
        'At 7 p. m. on the 2d instant, by direction of Brigadier-General Wheaton, commanding the division, this brigade was formed in line of battle on the left of the position held by the army'], recs=VI, id='0940-a', show=6),
    OR('OR-27-3', [3], near(r'Sedgwick|Sixth Corps', CLOCK, 120), True,
       'Among the hits the dispatches of 1 and 2 July give the orders to the Sixth Corps: Meade ordered it at 4.30 p. m. on 1 July to move up to Taneytown that night, again at 7.30 p. m. and 11 p. m., and at 2.40 a. m. on 2 July Butterfield wrote that neither the staff officer nor Sedgwick had reported; the others are of other dates (the marches of June, the pursuit of 11 to 24 July).',
       ['July 1, 1863 — 4.30 p. m. Major-General Sedgwick, Commanding Sixth Corps: The major-general commanding directs that yoii move your command up to Taneytown',
        'It is now full time for Lieutenant [Paul A.] Oliver to return and General Sedgwick to have reported here, yet neither of them has appeared.'], id='0940-b', show=6),
    SV(SV_IDS, SV_ALL, near(r'Sixth Corps', CLOCK, 160), True,
       'A summary in the Final Report (volume 1) puts the leading division of the Sixth Corps on the field at about 3 p. m. after a march of thirty-three miles and the other divisions during the next two hours: a text of 1900 that restates the reports, not an independent witness.',
       ['arrived about 3 p..m. after its long march of thirty-three miles. The other divisions arrived during the next two hours'], id='0940-c', show=6),
    OR('OR-27-1', [1], r'Marsh Creek|moved from Marsh|3\.45 o|filed (off|into)|retire', True,
       'For the First Division (Meredith\'s brigade: 19th Indiana, 24th Michigan, 2d, 6th and 7th Wisconsin) Wadsworth\'s report gives the hours of 1 July: 8 a. m. from Marsh Creek, about 10 a. m. at the position west of the town, 3.45 the order to retire; the regimental reports of the brigade agree for the morning (about 9 to 10 a. m. near the town) and give no hour for the retreat. These are the hours of the troop-map windows of the day positions DAY-TMJ1-047 and 048 (not read here: scan).',
       ['On the morning of July 1, at 8 a. m., the division moved from Marsh Creek on Gettysburg',
        'at 3.45 o\'clock I ordered the command to retire.'], recs=['OR27-1-R032', 'OR27-1-R033', 'OR27-1-R034', 'OR27-1-R035', 'OR27-1-R036'], id='0940-d', show=6),
    SCAN('TM-BACHELDER-1876', 'tmp/library/troopmaps/ia_atlastoaccompany00unit.pdf and tmp/library/troopmaps/loc_99447492_cw0326000c.jp2; the day positions DAY-TM2-158, DAY-TM2-160, DAY-TMJ1-047, DAY-TMJ1-048 of the unit layer (docs/battle-theatre/library/TROOP-MAPS-NOTES.md)',
         'not read: the day positions of this entry (Meredith\'s, Eustis\'s and Shaler\'s brigades) rest on the Bachelder troop maps (the line printed beside the unit, the clock printed beside the line, the "evening" convention of PDF B.2.2 = 19:32); the maps are held as scans only, no OCR text reaches them and no reading of them was made for this log. The window of each position is NOT checked here.'),
    OR('OR-27-1', [1], r'(miles an hour|rate of march|forced march)', True,
       'The Sixth Corps\' march is the one the reports describe with a distance and a duration: "a forced march from Manchester to Gettysburg ... about 35 miles. Started at 10 p. m.; marched all night and the next day (July 2) until 4 p. m., only stopping about one hour at 1 p. m. to make coffee" (Torbert, brigade); the reports state no rate in miles an hour.',
       ['Made a forced march from Manchester to Gettysburg, Pa. ; distance, about 35 miles. Started at 10 p. m.'], recs=VI, id='0940-f'),
]

CAV55B = 'tmp/tl-02/acq/CAVTACT-1855b/cavalrytactics00deptgoog_djvu.txt'
CAVALL = ['tmp/tl-02/acq/CAVTACT-1841b/cavalrytactics02deptgoog_djvu.txt', 'tmp/tl-02/acq/CAVTACT-1841c/cavalrytactics03deptgoog_djvu.txt', 'tmp/tl-02/acq/CAVTACT-1855/cavalrytactics01deptgoog_djvu.txt',
          'tmp/tl-02/acq/CAVTACT-1855b/cavalrytactics00deptgoog_djvu.txt', 'tmp/tl-02/acq/CAVTACT-1861a/cavalrytacticso00deptgoog_djvu.txt', 'tmp/tl-02/acq/CAVTACT-1861b/cavalrytactics04deptgoog_djvu.txt']
FA = 'tmp/library/misc/cu31924030759330_djvu.txt'
SPECS['EG-ANIM-07'] = [
    PL('CAVTACT-1855b', [CAV55B], r'at the walk, from \d+ to \d+ paces', True,
       'FILLS PART OF THE GAP (proposal register/proposed/cinema16-logs/EG-ANIM-07-proposed.md): the United States Cavalry Tactics (Cooke system; this volume is the second part, school of the trooper, platoon and squadron, Google scan held under tmp/tl-02/acq) prints the paces of a squadron: at the walk 100 to 110 paces a minute; the trot and gallop figures are damaged in the OCR (":^00 to 2:^0" and "about 300") and are NOT read here; the printed page is about 196 to 197 (the page head "SQUADRON, MOUNTED. 197" follows the sentence). The length of the pace is not in this sentence.',
       ['at the walk, from 100 to 110 paces is passed over per minute, at tht ttot, from :^00 to 2:^0 per minute, and -U the gallop, about 300'], id='anim07-a'),
    PL('CAVTACT-COOPER-1861', ['tmp/tl-02/acq/CAVTACT-COOPER-1861/cooperscavalryta01coop_djvu.txt'], r'miles an,? hour', True,
       'FILLS PART OF THE GAP: Cooper\'s Cavalry Tactics (New Orleans and Jackson 1861, a Confederate publication of the Cooke system), the Definitions of the paces, prints speeds in miles an hour for the three paces (the OCR damages "three and a half" as "throe and a h ilf"); the same page says the gallop is not applicable to general manoeuvre. Printed page 7 per the register of sources in app/data/anim3d/gait-sources.json (GS-COOPER-1861), not re-derived here.',
       ['The walk at the rate of throe and a h ilf to four miles an hour. The trot at eight miles and a half an, hour. The gallop at eleven miles an hour.'], id='anim07-b'),
    PL('CAVTACT-1841+1855+1861', CAVALL, r'miles\s+(an|per|in an)\s+hour|(yards|paces?)\b.{0,30}\b(in a|a|per)\s+minute|per\s+minute|(rate|speed)\s+of\s+the\s+(walk|trot|gallop)', False,
       'Read: of the six Google scans of the United States Cavalry Tactics editions (1841 parts 2 and 3, 1855 parts 1 and 2, 1861 two volumes) the 5 hits are the dismounted quick-step cadence "120 per minute" (two hits, first part, 1855), the squadron paces of the second part (two hits, quoted in the first row) and "the speed of the gallop" of the 1861 charge paragraph 566 (no number). No other scan states a rate for a gait; the paces in miles an hour that Cooper\'s edition prints in its Definitions were not found by this pattern in any of the six scans (OCR of the first part of the 1855 edition is poor), so a reading of those Definitions in the United States text is NOT claimed.', id='anim07-c', show=8),
    PL('FIELD-ART-1863', [FA], r'(walk|trot|gallop)[^.]{0,160}(yards|minutes?)', True,
       'The Instruction for Field Artillery 1863 (the Light Artillery Board, War Department order of 1 March 1863; app/data/anim3d/gait-sources.json GS-FA-1863 records pp. 42 and 47) prints the time of a horse over 400 yards at the walk, trot and gallop and the charge of cavalry against a battery in three phases; the 4 1/2 of the first passage is damaged in the OCR of the second ("4^") and is read from the first.',
       ['it will move over the first 400 yards at a walk, approaching to a gentle trot, in about four and a half minutes ; it passes over the next 400 yards at a round trot, in a little more than two minutes; and over the last 200 yards at a gallop, in about half a minute',
        'yards at a walk, in 4^ minutes; at u trot, in 2 minutes; at a gallop, in 1 minnte'], id='anim07-d'),
    PL('ORDNANCE-1861', ['tmp/library/misc/ordnancemanualfo00unit_djvu.txt'], r'\b(trot|gallop)\b.{0,100}(yards|miles|minute|hour)|(yards|miles|minute|hour).{0,100}\b(trot|gallop)\b', True,
       'The Ordnance Manual 1861 repeats the horse passage (the walk figure damaged in the OCR: "4J"): "A horse travel.- the distance of 400 yards, at a walk, in 4J minutes; at a trot, in 2 minutes; at a gallop, in 1 minute".',
       ['at a trot, in 2 minutes; at a gallop, in 1 minute'], id='anim07-e'),
    PL('GIBBON-1860', ['tmp/library/misc/bub_gb_8FEkwTZd9FMC_djvu.txt'], r'\btrot\b|\bgallop\b', True,
       'Of the 16 hits Gibbon\'s Artillerist\'s Manual gives the gallop of cavalry over 200 yards (one half minute) and, for a convoy, a trot rate in miles an hour (the figure damaged in the OCR as "5 mile*"; the convoy is a vehicle rate and is the subject of the proposed entry of round 15, register/proposed/cinema15, not of this gap); a figure "0.66 yards per second" for a gallop is damaged (a digit lost) and is not read.',
       ['and cavalry at a gallop passes over the same space in £ minute.'], id='anim07-f', show=3),
    OR('OR-27-1', [1, 2], r'at a (walk|trot|gallop)|miles an hour|miles per hour|rate of (march|speed)', False,
       'Read: of the 12 hits in the cavalry reports (R336 to R375 of part 1, R565 to R578 of part 2) all are charges "at a gallop" or "at a trot" or a column moving at a trot; none states a speed or a rate of march in miles an hour or yards a minute.', recs=['OR27-1-R%03d' % n for n in range(336, 376)] + ['OR27-2-R%03d' % n for n in range(565, 579)], id='anim07-g'),
    SCAN('WHEELER-1863', 'archive.org/details/revisedsystemofc00whee (Wheeler, A Revised System of Cavalry Tactics, Mobile 1863), as cited in docs/battle-theatre/app/data/anim3d/gait-sources.json GS-WHEELER-1863; no file of it under tmp/ on this machine',
         'not read: the text of Wheeler 1863 is not held on this machine (no OCR text or scan under tmp/); the passage recorded in app/data/anim3d/gait-sources.json (walk 3 3/4, trot 7 1/2, gallop 10 miles an hour; a half mile walked in 8 minutes) was NOT re-verified for this log; archive.org data hosts are refused by the proxy.'),
]


# ---- the two held sets every entry shares: the page-image PDFs of the Official Records and the second-engine digit readings of the kit digit scan
D2_PATHS = ['tmp/digits2/read/*.json', 'tmp/digits2/summary.json', 'tmp/digits2/worklist.json', 'tmp/digits2/pagemap.json']
OR_PDF = SCAN('OR-27-1+OR-27-2+OR-27-3', 'tmp/kit-plan/or27-pdf/cu31924077699761.pdf, cu31924077700262.pdf, cu31924077728255.pdf (the page images of the three parts)',
              'not read as images: the three parts were searched through their OCR text (the rows above, the same volumes); the page images were not opened for this log, so every digit this log marks as damaged in the OCR ("2^", "2i", "13.30", "July 9") was NOT checked against the page image and no number was taken from a damaged digit.')
D2_ROWS = {
    'EG-0935': (r'Two Taverns|Baltimore (pike|turnpike)', 'Read: no hit (the digit scan holds readings of strength figures and quotations of kit rows; none names this road or place).'),
    'EG-0936': (r'Heidlersburg|Carlisle (road|pike)|Oak Hill', 'Read: no hit.'),
    'EG-0937': (r'Chambersburg (pike|road)|Herr.s (ridge|tavern)', 'Read: no hit.'),
    'EG-0938': (r'Emmitsburg', 'Read: the one hit is a reading of the strength of the 94th New York ("30 officers and 415 men present for duty, was resting near Emmitsburg"): a strength figure of another unit and no hour or road of march.'),
    'EG-0939': (r'Hanover|Bonaughtown', 'Read: the one hit is a cavalry sentence of 3 July ("gathering up the fragments left from Hanover ... a force of forty men"): not the Fifth Corps march.'),
    'EG-0949': (r'Harrisburg (road|pike)|Heidlersburg', 'Read: no hit.'),
    'EG-0933': (r'Cemetery Hill', 'Read: the one hit is a reading of the 106th Pennsylvania of 3 July (strength): not the retreat of 1 July.'),
    'EG-0934': (r'Cemetery Hill', 'Read: the one hit is a reading of the 106th Pennsylvania of 3 July (strength): not the retreat of 1 July.'),
    'EG-0940': (r'Sedgwick|Sixth Corps|Meredith|Eustis|Shaler', 'Read: no hit.'),
    'EG-ANIM-07': (r'cavalry tactics|at a trot|at a gallop', 'Read: no hit.'),
}
for _eid, (_pat, _read) in D2_ROWS.items():
    SPECS[_eid].append(PL('DIGITS2-KIT-DIGIT-SCAN', D2_PATHS, _pat, False, _read, id=_eid + '-digits2'))
    SPECS[_eid].append(OR_PDF)
