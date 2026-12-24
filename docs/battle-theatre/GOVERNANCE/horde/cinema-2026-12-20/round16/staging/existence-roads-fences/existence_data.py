"""Hand-read existence records for the 19 road-existence-unestablished and 27 fence-existence-unestablished Q03.3 items (Cinema round 16, R16-9 first half).
Every quote is verbatim from a held text (OCR as held: letters the OCR lost are not repaired) and is re-checked by verify_quotes.py.
tier: documented = the source prints exactly the claim; inferred = a stated reading, basis written out; negative = no held non-lead source states it (dated search, leads kept)."""

SRC = {
 'OR27-1-R057': dict(title='Official Records, Ser. I vol. 27 pt. 1, report R057: Col. Theodore B. Gates, 20th New York State Militia, Brandy Station, 30 Jan 1864', kind='primary (participant report)'),
 'OR27-1-R017': dict(title='Official Records, Ser. I vol. 27 pt. 1, report R017: Capt. Lemuel B. Norton, Signal Corps', kind='primary (participant report)'),
 'OR27-2-R488': dict(title='Official Records, Ser. I vol. 27 pt. 2, report R488: Brig. Gen. James A. Walker', kind='primary (participant report)'),
 'OR27-3-D1019': dict(title='Official Records, Ser. I vol. 27 pt. 3, document D1019: Pleasonton to Brig. Gen. Gregg, 2 July 1863, 10.40', kind='primary (dated dispatch)'),
 'OR27-1-R243': dict(title='Official Records, Ser. I vol. 27 pt. 1, report R243: Maj. Gen. Oliver O. Howard', kind='primary (participant report)'),
 'OR27-2-R506': dict(title='Official Records, Ser. I vol. 27 pt. 2, report R506: Maj. Gen. R. E. Rodes', kind='primary (participant report)'),
 'OR27-1-R253': dict(title='Official Records, Ser. I vol. 27 pt. 1, report R253: Maj. Gen. Carl Schurz', kind='primary (participant report)'),
 'OR27-1-R060': dict(title='Official Records, Ser. I vol. 27 pt. 1, report R060: Lieut. Col. George F. McFarland, 151st Pennsylvania, 15 Mar 1864', kind='primary (participant report)'),
 'OR27-1-R158': dict(title='Official Records, Ser. I vol. 27 pt. 1, report R158: Brig. Gen. Andrew A. Humphreys', kind='primary (participant report)'),
 'NY-GETTYSBURG-V3': dict(title='New York Monuments Commission, Final Report on the Battlefield of Gettysburg, vol. 3 (Albany: J. B. Lyon, 1900), history of the 13th New York Independent Battery', kind='state commission volume (regimental narrative)', file='misc/finalreportonbat0003unse_djvu.txt'),
 'PA-GETTYSBURG-V2': dict(title='Pennsylvania at Gettysburg: Ceremonies at the dedication of the monuments erected by the Commonwealth, vol. II (1914), printed p. 885', kind='state commission volume (dedication address)', file='misc/pennsgettysburg02reynrich_djvu.txt'),
 'NPS-CLR-1STDAY': dict(title='Cultural Landscape Report for First Day - Union 1st Corps Battlefield, Gettysburg NMP (Auwaerter, NPS Olmsted Center / SUNY ESF, 2021)', kind='secondary (NPS cultural landscape report)', file='web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt'),
 'SCOTT-1927': dict(title='James K. P. Scott (1st Pennsylvania Cavalry), The Story of the Battles at Gettysburg (Telegraph Press, 1927)', kind='secondary (narrative history, 1927; no source named in the passage)', file='conflicts/C-038/story.txt'),
 'BUEHLER-1900': dict(title='Fannie J. Buehler, Recollections of the Rebel Invasion and One Woman\'s Experience During the Battle of Gettysburg (written 1896; Gettysburg: Star and Sentinel, 1900)', kind='secondary (recollection written 1900 of events of 26 June 1863)', file='town/BUEHLER-1900/recollectionsofr00bueh_djvu.txt'),
 'HISTORY-ADAMS-1886': dict(title='History of Cumberland and Adams Counties, Pennsylvania (Chicago: Warner, Beers & Co., 1886), Adams County part', kind='secondary (county history, 1886)', file='town/HISTORY-ADAMS-1886/cu31924028852619_djvu.txt'),
 'HOWARD-1907': dict(title='Autobiography of Oliver Otis Howard, vol. 1 (1907), chapter on the battle of Gettysburg', kind='secondary (participant\'s later account)', file='conflicts/C-039/howard-1907_djvu.txt'),
 'NPS-CLI-ERR': dict(title='Cultural Landscapes Inventory: Emmitsburg Road Ridge Battlefield, Gettysburg NMP (NPS, 2024); cites CLR 2002 and CLR draft 2000, which are not held', kind='secondary (NPS cultural landscapes inventory)', file='web/nps/NPS-CLI-ERR/NPS-CLI-ERR.txt'),
 'NPS-CLI-PCB': dict(title='Cultural Landscapes Inventory: Pickett\'s Charge Battlefield, Gettysburg NMP (NPS, 2024); cites NR 2004, which is not held', kind='secondary (NPS cultural landscapes inventory)', file='web/nps/NPS-CLI-PCB/NPS-CLI-PCB.txt'),
 'NPS-HSR-SLYDER': dict(title='Historic Structures Report, Part I, Slyder Farm Buildings, Gettysburg NMP (NPS memorandum of 8 May 1959)', kind='secondary (NPS historic structure report)', file='web/nps/NPS-HSR-SLYDER/NPS-HSR-SLYDER.txt'),
 'NPS-CLR-ROT-V2': dict(title='Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume II (NPS)', kind='secondary (NPS cultural landscape report)', file='web/nps/NPS-CLR-ROT-V2/NPS-CLR-ROT-V2.txt'),
 'NPS-CLR-ROT-V1': dict(title='Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume I (NPS)', kind='secondary (NPS cultural landscape report)', file='web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt'),
 'TOOMBS-1888': dict(title='Samuel Toombs, New Jersey Troops in the Gettysburg Campaign (1888)', kind='secondary (participant\'s regimental narrative, 1888)', file='ws9/NJ-TOOMBS-1888__newjerseytroopsi00toom_djvu.txt'),
}

def rec(src, locator, quotes, event, supports, tier='documented', page=None, extra=None):
    r = dict(source_id=src, locator=locator, quote=quotes if isinstance(quotes, list) else [quotes], event_or_date=event, supports=supports, tier=tier)
    if page: r['verify'] = page
    if extra: r.update(extra)
    return r

def OR(report, page, tier='documented'):
    return dict(mode='or27', report=report, page=page)

def TXT(file=None, pdf_page=None):
    return dict(mode='txt', pdf_page=pdf_page)

NOTE_GEOM = 'The registry geometry stays the modern centreline; this record concerns the existence of the named road, not its alignment (positional_error_m unchanged).'

ITEMS = {}

# ------------------------------------------------------------------ roads (documented)
ITEMS['RD-004'] = dict(result='documented', summary='The Taneytown road is named by participants as the road on which a brigade was posted on the evening of 1 July and on which Meade\'s headquarters stood on 3 July 1863.',
  records=[
    rec('OR27-1-R057', 'printed p. 321', 'Reaching Cemetery Hill, the brigade was posted in line along the Taneytown road', '1863-07-01 evening (the brigade remained until 11 a. m. the next day)', 'the Taneytown road existed and was in use as a line of position on 1-2 July 1863', page=OR('OR27-1-R057', 321)),
    rec('OR27-1-R017', 'printed p. 203', 'the commanding general removed his headquarters to a strip of woods on the Taneytown road', '1863-07-03 evening (the same paragraph follows the attack on the centre, then July 4)', 'the Taneytown road existed on 3 July 1863 and carried General Meade\'s headquarters', page=OR('OR27-1-R017', 203)),
  ],
  patch_period_note='Stood in July 1863: named by participants as the road along which a brigade was posted on the evening of 1 July (OR27-1-R057 p. 321) and as the road on which General Meade\'s headquarters stood on 3 July 1863 (OR27-1-R017 p. 203). Scope: the road south of the borough; the Washington Street part inside the borough is not addressed by these passages.',
  scope_note='Covers the Taneytown road south of the borough. The borough part (Washington Street) is not covered: no held passage found for it under that name.')
ITEMS['RD-005'] = dict(result='documented', summary='The Hanover road east of the borough is named in a dispatch of 2 July and in a Confederate brigade report of 1 July 1863.',
  records=[
    rec('OR27-2-R488', 'printed p. 518', 'took position on the southeast side of the town, near the Hanover road', '1863-07-01 night', 'the Hanover road existed east/south-east of the borough on 1 July 1863', page=OR('OR27-2-R488', 518)),
    rec('OR27-3-D1019', 'printed p. 489', 'I understand your position to be 3 miles from Gettysburg, on the Hanover road', '1863-07-02 10.40 (dispatch heading)', 'the Hanover road existed 3 miles from Gettysburg on 2 July 1863', page=OR('OR27-3-D1019', 489)),
    rec('HISTORY-ADAMS-1886', 'file line ~60240 (township history; the running head "238" follows ~13 lines later, so printed p. 237)', 'In 1853 John Finley erected the Eock wooden bridge on the Hanover road, near Gettysburg, for $1,490.', '1853', 'a wooden bridge was built on the Hanover road near Gettysburg in 1853 (pre-1863 dated record; "Eock" is the OCR of "Rock")', page=TXT(), extra=dict(weight='supporting')),
  ],
  patch_period_note='Stood in July 1863: named in a Confederate brigade report as the road near which the brigade took position on the night of 1 July (OR27-2-R488 p. 518) and in General Pleasonton\'s dispatch of 2 July 1863 placing General Gregg 3 miles from Gettysburg on the Hanover road (OR27-3-D1019 p. 489); a wooden bridge was built on it near Gettysburg in 1853 (History of Adams County, 1886).')
ITEMS['RD-008'] = dict(result='documented', summary='The Carlisle road north of the borough is named in two state-commission narratives of 1 July 1863 (a battery that went out on it; a cavalry picket covering it). No OR report was found that places the Carlisle road unambiguously (Calef\'s "Carlisle road/pike" is the Chambersburg pike).',
  records=[
    rec('NY-GETTYSBURG-V3', 'printed p. 1320, history of the 13th New York Independent Battery (file line 21833)', 'galloped all the way to and through the town of Gettysburg, and out on the Carlisle Road, to the left of which it took position', '1863-07-01', 'the Carlisle Road ran north out of the borough and was where Wheeler\'s battery deployed on 1 July 1863', page=TXT()),
    rec('PA-GETTYSBURG-V2', 'printed p. 885', 'on picket covering the Carlisle road, were the first troops on the right of the divi sion line to receive and return the fire of General Ewell\'s troops', '1863-07-01 sunrise (the OCR line reads "Sunrise of July"; the day is 1 July from the context, Ewell\'s advance)', 'the Carlisle road existed and was picketed on the morning of 1 July 1863', page=TXT()),
  ],
  patch_period_note='Stood in July 1863: named in the New York commission\'s history of the 13th New York Battery as the road out of the borough on which the battery took position on 1 July (New York Monuments Commission, Final Report vol. 3, 1900, p. 1320) and in Pennsylvania at Gettysburg vol. 2 p. 885 as the road a picket of the 17th Pennsylvania Cavalry covered at sunrise on 1 July 1863.',
  scope_note='Both passages are published narratives of 1900 and 1914, not 1863 documents; they date the events to 1 July 1863. Calef (OR27-1-R374 pp. 1030-1032) prints "Carlisle road" and "Carlisle pike" for the road on which Hill\'s corps was reported advancing about 3 miles from town; it is not used because it is unclear which road he names (Hill\'s corps came from the west).')
ITEMS['RD-009'] = dict(result='documented', summary='The Mummasburg road north-west of the borough is named in the reports of Howard, Rodes and Schurz for 1 July 1863.',
  records=[
    rec('OR27-1-R243', 'printed p. 703', 'the vertex being near the Mummasburg road', '1863-07-01', 'the Mummasburg road existed and marked the junction of the First and Eleventh Corps lines on 1 July 1863', page=OR('OR27-1-R243', 703)),
    rec('OR27-2-R506', 'printed p. 552', 'Mummasburg road, which crossed the ridge at the base of the hill I held', '1863-07-01', 'the Mummasburg road crossed Oak Ridge on 1 July 1863', page=OR('OR27-2-R506', 552)),
    rec('OR27-1-R253', 'printed p. 728', 'returned to the Mummasburg road, where I discovered that General Barlow', '1863-07-01', 'the Mummasburg road was Schurz\'s station on 1 July 1863', page=OR('OR27-1-R253', 728)),
  ],
  patch_period_note='Stood in July 1863: named in the reports of Howard (OR27-1-R243 p. 703), Rodes (OR27-2-R506 p. 552) and Schurz (OR27-1-R253 p. 728) as the road near which the First and Eleventh Corps lines met and which crossed Oak Ridge on 1 July 1863. Laid out 1769 (NPS-CLI-FD p. 36, as already cited).')
ITEMS['RD-010'] = dict(result='documented', summary='The Hagerstown road west of the borough is named by two Union reports as the road on which brigades formed on 1 July 1863.',
  records=[
    rec('OR27-1-R057', 'printed p. 320', 'Line of battle by brigade -was immediately formed in the Hagerstown road', '1863-07-01 10-11 a. m. (1 1/4 miles west of Gettysburg)', 'the Hagerstown road existed 1 1/4 miles west of Gettysburg on 1 July 1863', page=OR('OR27-1-R057', 320)),
    rec('OR27-1-R060', 'printed pp. 326-327', 'debouching about a mile southwest of Gettysburg on the Hagerstown road, where it formed in line of battle, at 10.30 a. m.', '1863-07-01 10.30', 'the Hagerstown road existed south-west of Gettysburg on 1 July 1863', page=OR('OR27-1-R060', 327)),
  ],
  patch_period_note='Stood in July 1863: named as the Hagerstown road, west of Gettysburg, on which Union brigades formed line of battle at 10-10.30 a. m. on 1 July 1863 (OR27-1-R057 p. 320; OR27-1-R060 pp. 326-327). The record\'s own note already states that the NPS Fairfield road of the ten-road list and the 1st Corps Hagerstown road are the same road.',
  scope_note='Covers the road west of the borough; West Middle Street inside the borough is not addressed.')
ITEMS['RD-011'] = dict(result='documented', summary='NPS CLR (2021) prints that Hereter\'s Mill Road (present Old Mill Road and Knoxlyn Road) existed by the 1850s; Scott (1927) places it in the July 1 fight. The CLR passage dates existence before 1863 (the gate\'s "pre-1863" basis), it does not print the words "July 1863".',
  records=[
    rec('NPS-CLR-1STDAY', 'pdf p. 39 (printed p. 17); two columns: the first segment ends the left column, the second starts the right column', ['In addition to the three turnpikes, there were two other public roads that crossed the 1st Corps battlefield. Heading north off the Hagerstown Road was Hereter\u2019s Mill Road (present Old Mill Road and', 'Knoxlyn Road), which crossed Willoughby Run by a ford, continued to a mill along Marsh Creek, and then turned north to end at Chambersburg Road opposite the Wisler House (present First Shot site)', 'These roads, which existed by the 1850s, probably originated early in the agricultural settlement of the region in the eighteenth century.'], 'pre-1863 (the 1850s at the latest)', 'Hereter\'s Mill Road existed by the 1850s, i.e. before the battle (documented for "by the 1850s"; July 1863 is read from that)', page=dict(mode='pdfcols', pdf_page=39)),
    rec('SCOTT-1927', 'printed p. 163 (chapter XIII, file line 6008)', 'the remnants of Archer\'s regiments in the continuation of these same woods south of the Hereter Mill road', '1863-07-01', 'a 1927 narrative places Archer\'s men south of the Hereter Mill road on 1 July 1863 (secondary, no source named in the passage; supports, does not carry the item)', tier='documented', page=TXT(), extra=dict(weight='supporting only')),
  ],
  built='pre-1863 (existed by the 1850s; NPS-CLR-1STDAY pdf p. 39)',
  patch_period_note='Stood in July 1863: existed by the 1850s (NPS-CLR-1STDAY pdf p. 39); named as the Hereter Mill road in a narrative of the 1 July 1863 fight (Scott 1927). The road is a township road branching north-west from the Hagerstown road.',
  scope_note='The CLR text is a 2021 secondary source that does not name the document behind "by the 1850s". The Warren plate and Hopkins 1858 county map (scans, not read for this question) would be the primary witnesses.')
ITEMS['RD-012'] = dict(result='documented', summary='The same NPS CLR passage prints that the farm lane later known as Herr\'s Ridge Road, from the Hagerstown Road north across the Chambersburg Pike and the Mummasburg Road, existed by the 1850s.',
  records=[
    rec('NPS-CLR-1STDAY', 'pdf p. 39 (printed p. 17), right column', ['Along the second major ridge west of Gettysburg was a farm lane later known as Herr\u2019s Ridge Road, which extended from Hagerstown Road north across Chambersburg Pike and Mummasburg Road. These roads, which existed by the 1850s, probably originated early in the agricultural settlement of the region in the eighteenth century.'], 'pre-1863 (the 1850s at the latest)', 'the farm lane that became Herr\'s Ridge Road existed by the 1850s (documented for "by the 1850s")', page=dict(mode='pdfcols', pdf_page=39)),
  ],
  built='pre-1863 (existed by the 1850s as a farm lane; NPS-CLR-1STDAY pdf p. 39)',
  patch_period_note='Stood in July 1863 as a farm lane (the name Herr\'s Ridge Road is later): existed by the 1850s, running from the Hagerstown Road north across the Chambersburg Pike and the Mummasburg Road (NPS-CLR-1STDAY pdf p. 39). The 1895 cession of 2,000 feet of it to the park is already cited.',
  scope_note='The CLR calls it a farm lane in the 1850s; "road" status in 1863 is not printed. No first-hand 1863 witness was found (OR27 has no "Herr\'s Ridge Road").')
ITEMS['RD-024'] = dict(result='documented', summary='A published recollection of 26 June 1863 prints the Diamond, or Centre Square, of Gettysburg and the Chambersburg street entering it.',
  records=[
    rec('BUEHLER-1900', 'narrative of 26 June (file line 326)', 'He went as far as the Diamond, or Centre Square, when a friend (Dr. Stoever) called to him, "David, flee for your life." The advance Division of Karly Corps (Infantry) was then marching up Chambersburg street.', '1863-06-26', 'the Diamond (Centre Square) of Gettysburg existed on 26 June 1863', page=TXT()),
  ],
  patch_period_note='Stood in July 1863: the Diamond, or Centre Square, of Gettysburg is the place a resident reached on 26 June 1863 as Early\'s advance came up Chambersburg street (Fannie J. Buehler, Recollections of the Rebel Invasion, 1896/1900; held text BUEHLER-1900). Weekly advertisements in the Adams Sentinel of 9-30 June 1863 place shops "in the Diamond" (held scans, OCR too damaged to quote).',
  scope_note='Dates the square to June 1863 (no later than the battle). The roundabout of 2013 is not drawn (registry note); the plain crossing is the 1863 form per the registry note, which this passage does not test.')
ITEMS['RD-031'] = dict(result='documented', period_note_prefix='A double dashed lane is drawn on the Warren plate (1868-69) running from the north-west to the J. Slyder farm buildings; the earlier registry sentence that standing in July 1863 was unconfirmed is replaced by the record below.', summary='NPS HSR Slyder prints that on 2 July 1863 a company of U.S. Sharpshooters stood "to the west along Slyder Lane"; the NPS CLR Record of Treatment (Vol. II) prints the lane in its description of the 1863 landscape.',
  records=[
    rec('NPS-HSR-SLYDER', 'pdf p. 9', ['advance Union positions were located in the vicinity of the Slyder buildings', 'to the west along Slyder Lane'], '1863-07-02 early afternoon', 'Slyder Lane existed on 2 July 1863 (printed by an NPS historic structure report; the report does not name its source in the passage)', page=TXT()),
    rec('NPS-CLR-ROT-V2', 'pdf p. 90', 'Rose Farm Lane and Slyder Farm Lane extending southeast from Emmitsburg Road to their respective farm complexes', 'the 1863 landscape described in the Rose-Snyder-Warfield area summary', 'Slyder Farm Lane ran southeast from the Emmitsburg Road to the Slyder farm complex in that landscape', page=TXT(), extra=dict(weight='supporting')),
  ],
  patch_period_note='Stood in July 1863: on the afternoon of 2 July 1863 Company D, 2nd U.S. Sharpshooters was stationed "to the west along Slyder Lane" (NPS-HSR-SLYDER pdf p. 9); the NPS Record of Treatment describes Slyder Farm Lane running southeast from the Emmitsburg Road to the Slyder farm (NPS-CLR-ROT-V2 pdf p. 90).',
  scope_note='The HSR is an NPS secondary report; the 2nd U.S. Sharpshooters\' own reports (OR27-1) were not found to name the lane (no "Slyder" lane hit in OR27).')
ITEMS['LN-001w'] = dict(result='documented', summary='Participants\' narratives (Toombs 1888) and the NPS CLI (battle-period section) print Trostle\'s lane on 2 July 1863; the CLI also prints that the lane ran from the Emmitsburg Road past the Weikert farm to the Taneytown Road.',
  records=[
    rec('TOOMBS-1888', 'printed p. 223, narrative of the 7th New Jersey on 2 July (file line 7031)', 'were forced across Trostle\'s lane. The artillery became temporarily blocked in the lane', '1863-07-02 late afternoon', 'Trostle\'s lane existed on 2 July 1863 near the Emmitsburg road and was jammed by retiring artillery', page=TXT()),
    rec('NPS-CLI-ERR', 'pdf p. 89 (CLI "Historic Condition, Battle Period")', ['Trostle Lane extended from Emmitsburg Road, passed Wiekert\u2019s Farm, and connected to Taneytown Road on the east, following a circuitous route.', 'On July 1, Trostle Lane was used by the U.S. Third Corps to reach bivouac positions on Cemetery Ridge', 'The troops also used Trostle Lane on July 2 as a major route for moving both their artillery and the artillery reserve to and from the battlefront.'], '1863-07-01 and 1863-07-02', 'Trostle Lane, Emmitsburg Road to the Taneytown Road, existed and was used on 1-2 July 1863 (NPS inventory, citing CLR draft 2000 pp. 67-68, not held)', page=TXT()),
  ],
  patch_period_note='Stood in July 1863 (western section, Emmitsburg Road to the Codori-Trostle woodlot): Trostle\'s lane carried retiring artillery on 2 July 1863 (Toombs, New Jersey Troops in the Gettysburg Campaign, 1888, narrative of the 7th New Jersey) and the NPS inventory prints that Trostle Lane ran from the Emmitsburg Road past Weikert\'s farm to the Taneytown Road and was used by the Third Corps on 1 and 2 July (NPS-CLI-ERR pdf p. 89). The traced alignment is read on the plate; the two sources do not give vertices.',
  scope_note='Existence is documented; the alignment of the traced line (positional_error_m 25) is not tested by these passages.')
ITEMS['LN-001e'] = dict(result='documented', summary='The same NPS CLI battle-period statement covers the lane to the Taneytown Road through Weikert\'s farm. The gate failed this item on the word "uncertain" in the registry notes, which concerns the position of the woodlot vertices, not existence.',
  records=[
    rec('NPS-CLI-ERR', 'pdf p. 89 (CLI "Historic Condition, Battle Period")', ['Trostle Lane extended from Emmitsburg Road, passed Wiekert\u2019s Farm, and connected to Taneytown Road on the east, following a circuitous route.', 'The troops also used Trostle Lane on July 2 as a major route for moving both their artillery and the artillery reserve to and from the battlefront.'], '1863-07-01 and 1863-07-02', 'the lane past the Weikert farm to the Taneytown Road existed on 1-2 July 1863', page=TXT()),
    rec('NPS-CLR-ROT-V1', 'pdf p. 210 (Defense of Cemetery Ridge area summary; file line 10787)', 'The Wigert-Trostle Lane, bordered by stone walls and stone and rider fencing, extended roughly west from Taneytown Road to the Wigert and Trostle farms.', 'the "1863 character" of the area (the sentence follows "The 1863 character of the Defense of Cemetery Ridge area included")', 'the lane existed in the 1863 landscape east of the woodlot, with stone and rider fencing', page=TXT(), extra=dict(weight='supporting')),
  ],
  patch_period_note='Stood in July 1863 (eastern section, woodlot to the Taneytown Road through the George Weikert farmstead): the NPS inventory prints that Trostle Lane passed Weikert\'s farm and connected to the Taneytown Road and was used on 1 and 2 July 1863 (NPS-CLI-ERR pdf p. 89); the NPS Record of Treatment prints the Wigert-Trostle Lane running west from the Taneytown Road in the 1863 landscape (NPS-CLR-ROT-V1).',
  geometry_note_move='The sentence "the woodlot section (2238,3646)-(2320,3520) is read along the edge of the wood and is uncertain" is about where two vertices were read on the plate. The gate\'s HEDGE test reads `notes` as a whole, so the coordinator must move that sentence to a field the gate does not read (suggested `geometry_note`) while keeping it in the product: existence and alignment uncertainty are separate facts.',
  scope_note='Alignment of the woodlot section stays uncertain (registry note, unchanged); existence of the lane there is the NPS statement above.')
ITEMS['LN-004'] = dict(result='documented', summary='The NPS CLI prints that "at the time of the battle" the Codori field access lane (east) existed, its fencing more prominent than the lane.',
  records=[
    rec('NPS-CLI-ERR', 'pdf p. 91 (Landscape features)', ['Codori Field Access (East) [Trace]. (Contributing) This access lane provided access to Codori Farm\u2019s fields east of the Emmitsburg Road, especially #s 7 and 8, as well as the Codori Thicket. Because of its limited use, at the time of the battle the lane\u2019s fencing was more prominent in defining the route than the lane itself.'], 'at the time of the battle (July 1863)', 'the lane existed at the time of the battle; the fences defined its route more than the lane did (NPS inventory, citing NR 2004 and HSI, not held)', page=TXT()),
  ],
  patch_period_note='Stood in July 1863: the NPS inventory prints that at the time of the battle the lane\'s fencing was more prominent in defining the route than the lane itself, and that it gave access to the Codori fields east of the Emmitsburg Road (NPS-CLI-ERR pdf p. 91).',
  scope_note='The same text says the lane was only wide enough for farm wagons and was unlikely used by either army; it was abandoned in the early 1910s. The drawn lane is therefore a faint feature in 1863.')

# ------------------------------------------------------------------ roads (inferred)
ITEMS['RD-013'] = dict(result='inferred', summary='The Black Horse Tavern stood on the road from Fairfield to Gettysburg on the night of 1-2 July 1863 (documented); the NPS CLI prints the "Black Horse Tavern Road" as the western end of an earlier settlement road. That the road of that name stood in July 1863 is an inference.',
  records=[
    rec('OR27-1-R158', 'printed p. 531', 'by way of the Black Horse Tavern, on the road from Fairfield to Gettysburg', 'night of 1863-07-01/02 (the division bivouacked at 1 a. m. on 2 July after turning back)', 'the tavern stood on the Fairfield-Gettysburg road on that night (documented for the tavern and that road, not for the side road that carries the name today)', page=OR('OR27-1-R158', 531)),
    rec('NPS-CLI-ERR', 'pdf p. 40', 'The Trostle Farm Lane was part of a yet earlier settlement road, connecting the Taneytown Road on the east with the Black Horse Tavern Road on the west.', 'settlement period (before the battle)', 'a road called the Black Horse Tavern Road existed as the western end of a settlement road older than the farm lanes of 1863 (NPS inventory citing CLR 2002 p. 10, not held)', tier='inferred', page=TXT()),
  ],
  inference='Basis: (1) OR27-1-R158 p. 531 documents the tavern on the night of 1-2 July; (2) NPS-CLI-ERR p. 40 names the "Black Horse Tavern Road" as the western end of an earlier settlement road and describes the 1863 circulation of the Trostle-Klingel-Codori farms in the same section. Reading: the road bearing the tavern\'s name was the road that reached the tavern and existed in July 1863. Not stated by either source in so many words; no source names the modern Black Horse Tavern Rd alignment.',
  scope_note='Kept at tier inferred. The registry geometry is the TIGER edge of Black Horse Tavern Rd (6.1 km).')
ITEMS['RD-018'] = dict(result='inferred', summary='McAllister\'s Mill stood on Rock Creek north of the Baltimore Pike and is named in July 1863 events; the held sources print no statement about the lane to it. The lane is inferred from the mill.',
  records=[
    rec('HOWARD-1907', 'printed p. 424, foot of the page (folio 424 is printed below the passage on the scan, PDF leaf 452 of autobiographyofo01howa.pdf, read at 300 dpi 2026-12-24; in the text layer the folio line follows the page's text, so the draft's 'p. 423' was the folio before the passage; file line 17814)', 'Slocum\'s entire corps went quickly to the right to hold the rough-wooded slopes from Gulp\'s Hill to McAllister\'s Mill', '1863-07-02 morning', 'McAllister\'s Mill existed and was a landmark on the right of the Union line on 2 July 1863 (documented for the mill)', tier='documented', page=TXT()),
    rec('HISTORY-ADAMS-1886', 'printed p. 237 (file line 60253; the running head "238" follows in the same paragraph)', 'a small bridge was built over the creek on the Baltimore road near the mill known as "McAllister\'s Mill."', 'November 1802', 'a mill known as McAllister\'s Mill stood on the creek by 1802 (documented for the mill; says nothing of a lane)', tier='documented', page=TXT()),
  ],
  inference='Basis: the mill (a grist mill that served the neighbourhood, per the NPS CLR cited in the registry) stood in 1802 and in July 1863; a working mill implies a way to it. The registry source NPS-TREAT-2004 p. 24-26 ("McAllister Mill Lane ... improved with a cobbled base") is not held and was not read. No held source prints the lane itself at a date before 1869.',
  scope_note='Kept at tier inferred. The drawn road is a 180 m remnant (TIGER edge) at the mill.')
ITEMS['RD-030'] = dict(result='inferred', summary='Stratton Street existed in the borough by 1812-14 and on 26 June 1863; a 1927 narrative puts Coster\'s regiments "across Stratton Street and Steven\'s Run at the edge of town" on 1 July 1863. That the part north of the Harrisburg/Mummasburg junction stood in July 1863 is inferred from the last passage.',
  records=[
    rec('BUEHLER-1900', 'narrative of 26 June (file line 495)', 'reached the corner of York and Stratton streets at St. James church a little in advance of the Rebel cavalry', '1863-06-26', 'Stratton Street existed in the borough on 26 June 1863 (documented for the borough street at York Street)', page=TXT()),
    rec('HISTORY-ADAMS-1886', 'printed p. 201 (file line 57333; church history, Gettysburg borough)', 'the two erected the "Union Brick Church," on the corner of High and Stratton Streets', '1814', 'Stratton Street existed in the borough by 1814', page=TXT()),
    rec('SCOTT-1927', 'printed p. 214 (file line 7753; the book\'s index lists "Stratton Street, 214")', 'three of his regiments forming across Stratton Street and Steven\'s Run at the edge of town', '1863-07-01 afternoon', 'a 1927 narrative puts Coster\'s regiments on Stratton Street at Stevens Run at the north edge of the borough on 1 July 1863 (secondary, no source named)', tier='inferred', page=TXT()),
  ],
  inference='Basis: Stratton Street is documented in the borough (1814; 26 June 1863). Scott (1927) places a brigade across "Stratton Street and Steven\'s Run at the edge of town" on 1 July, i.e. where the street meets Stevens Run north of the borough, which is the registry\'s North Stratton Street. Scott names no source; the OR27 text prints no street named Stratton for Gettysburg (searched 2026-12-23; the hits are a sergeant and a Virginia major). The registry\'s own note (present on the 1868-69 survey) is unchanged.',
  scope_note='Kept at tier inferred (one 1927 secondary passage for the northern part).')
ITEMS['RD-032'] = dict(result='inferred', summary='The NPS Record of Treatment (Vol. II) describes the Bushman/Hammer Farm Lane as bounding the farm\'s orchard and as shown on the park\'s 1863 period plan. Neither passage dates the lane in words.',
  records=[
    rec('NPS-CLR-ROT-V2', 'pdf p. 170', 'The Bushman/Hammer Orchard is bounded on the north and east by the Bushman/Hammer Farm Lane and on the south and west by Bushman/Hammer Field 3.', 'treatment of the 1863 landscape (orchard section)', 'the farm lane bounds the Bushman/Hammer orchard in the NPS treatment record', tier='inferred', page=TXT()),
    rec('NPS-CLR-ROT-V2', 'pdf p. 171', 'Following the 1863 period plan, the park should install new and extend existing picket fencing to the Bushman/Hammer Farm Lane.', 'NPS 1863 period plan', 'the NPS 1863 period plan shows the farm lane (the plan is the NPS reconstruction; its sources are not named in the passage)', tier='inferred', page=TXT()),
  ],
  inference='Basis: the NPS 1863 period plan (not held; drawn by the park from the 1863 Bachelder and 1868 Warren maps per the ROT) shows the lane; the registry already records the lane on the Warren sheet. This restates the registry\'s own evidence (Warren 1868-69) at one remove.',
  scope_note='Kept at tier inferred. No 1863 witness found.')

# ------------------------------------------------------------------ roads (negative)
ITEMS['RD-019'] = dict(result='negative', summary='No held non-lead source prints "Willoughby Run Road" for July 1863. Leads only.',
  records=[
    rec('NPS-CLI-PCB', 'pdf p. 90', 'but historically extended farther west to Willoughby Road', 'undated ("historically")', 'the H. Spangler Field Access Lane historically ran west to a "Willoughby Road" (name not the same; not an existence date)', tier='inferred', page=TXT(), extra=dict(weight='lead only, not used')),
  ],
  negative=dict(searched='OR27 pts 1-3, the state volumes (NY, PA, ME at Gettysburg), the county histories, Wentz, Hoke, Bachelder\'s What to See, the weekly Adams Sentinel 1863 files, and the NPS CLR/CLI/HSR texts, for "Willoughby Run Road", "Willoughby Road", "Pitzer lane/road"',
    found='OR27 prints "Willoughby\'s Run" (a stream) only. The registry\'s own source (NPS-TREAT-2004 p. 80 note 15, "Possible fords include Willoughby Run Road to Pitzer Lane (outside the park)") is not held.',
    not_read='NPS-TREAT-2004 (not held); the Warren plate and Hopkins 1858 scans were not read for this road.'),
  scope_note='Stays open: a dated source for the road or lane is owed (Warren plate legend; the Adams County road returns would name it).')
ITEMS['RD-029'] = dict(result='negative', summary='The road is an unnamed TIGER edge on the Warfield Ridge / Rose farm side; the registry says the sheet does not date it. No held source can be tied to it without naming it.',
  records=[],
  negative=dict(searched='The held texts for "Rose Farm Lane", "Rose lane", "Warfield ... road/lane" (NPS CLR ROT Vol. II p. 90 prints Rose Farm Lane and Slyder Farm Lane extending southeast from the Emmitsburg Road)',
    found='NPS-CLR-ROT-V2 pdf p. 90 prints "Rose Farm Lane and Slyder Farm Lane extending southeast from Emmitsburg Road to their respective farm complexes": a candidate identity for RD-029 (Rose side) that nothing held confirms. RD-029 is described only as "unnamed TIGER edge" 876 m long.',
    not_read='The Warren plate sheet over this edge was not re-read for identity.'),
  scope_note='Stays open. Do not name the edge Rose Farm Lane without a source that ties the TIGER edge to it (offered as a lead in the register proposal).')
ITEMS['LN-010'] = dict(result='inferred', summary='The NPS Record of Treatment describes Henry Spangler Fields 2 and 3 (whose fences it documents from the 1863 Bachelder map and a battle-time account) as "bounded ... on the south by Henry Spangler Farm Lane"; the NPS CLI prints the lane as giving access from the Emmitsburg Road to the farm buildings. No held source prints the lane on a date in July 1863.',
  records=[
    rec('NPS-CLR-ROT-V1', 'pdf p. 357 (Henry Spangler Fields 2 and 3 Worm Fence Installation)', 'Henry Spangler Fields 2 and 3 are generally bounded on the north by Codori Field 2, on the east by Codori Field 4, Rogers Field, and Emmitsburg Road, on the south by Henry Spangler Farm Lane', 'the field layout of the battle (the section documents the 1863 fence of these fields from the 1863 Bachelder map and General Alexander\'s account of 3 July 1863)', 'the lane is the south boundary of the 1863 fields', tier='inferred', page=TXT()),
    rec('NPS-CLI-PCB', 'pdf p. 90', 'This lane provided access to the H. Spangler farm buildings from the Emmitsburg Road.', 'undated ("Contributing" to the battlefield NR 2004 listing)', 'the lane gave access from the Emmitsburg Road to the Henry Spangler buildings', tier='inferred', page=TXT()),
  ],
  inference='Basis: the ROT names the lane as the south boundary of Spangler Fields 2 and 3 in a section whose fence evidence is the 1863 Bachelder map and a July 1863 account (the field layout is the 1863 one), and the CLI lists it as a contributing feature giving access from the Emmitsburg Road. Neither passage says in words that the lane stood on a date in July 1863. The Warren plate (1868-69) draws it (registry).',
  negative=dict(searched='OR27 (every "Spangler" hit: George Spangler\'s farm on 1 July; Lt. J. W. Spangler of Pleasonton\'s staff; no lane), the state volumes ("lane at Spangler\'s house" in Pennsylvania at Gettysburg is the George Spangler farm on the Baltimore pike, not this farm), NPS-HS-SPANGLER-HENRY (text too damaged to read a lane), NPS-CLI-PCB, NPS-CLR-ROT-V1',
    found='no first-hand statement of the lane in July 1863',
    not_read='NR 2004 section 7 (cited by the CLI, not held); the Warren plate was not re-read.'),
  scope_note='Kept at tier inferred.')

# ------------------------------------------------------------------ fences
FENCE_FARM_LEADS = {}   # filled by the builder from fn_near.json and rot_fences.json
