"""Data of DEC-RECON-EXISTENCE-1 (Cinema round 16, Q03.3 existence classes): the rules, the evidence passages, the groups of drawn objects, the records and rows they need.

Read by tools/bt/recon_existence.py. Nothing here is a measurement: a passage is quoted from a held text (the tool re-finds every quote in the held texts before it writes
anything), a rule says in words what it assumes, and every reconstruction names its tier. Law cl. 3, 4, 7: a rule-built existence is tier plausible-procedural, is marked on the
object card and on the record, has a register entry that names the method and the uncertainty, and is never called documented."""

SECTION = 'CIN16-RECON-EXIST'
DEC = 'DEC-RECON-EXISTENCE-1'

# ---------------------------------------------------------------------------------------------------------------------------------------------- held texts
# key -> (path under tmp/library or the marker 'or27', printed title)
SOURCES = {
    'HISTORY-ADAMS-1886': ('town/HISTORY-ADAMS-1886/cu31924028852619_djvu.txt', 'History of Cumberland and Adams Counties, Pennsylvania (Warner, Beers & Co., 1886)'),
    'PA-GETTYSBURG-V2': ('misc/pennsgettysburg02reynrich_djvu.txt', 'Pennsylvania at Gettysburg, vol. 2 (Commonwealth of Pennsylvania, 1914)'),
    'TOOMBS-1888': ('ws9/NJ-TOOMBS-1888__newjerseytroopsi00toom_djvu.txt', 'Toombs, Reminiscences of the war: New Jersey troops in the Gettysburg campaign (1888)'),
    'NPS-CLR-ROT-V1': ('web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt', 'Cultural Landscape Report for Gettysburg National Military Park, Record of Treatment, vol. I (NPS Olmsted Center, 2018)'),
    'GBG-COMPILER-1863': ('ws9/GBG-COMPILER-1863-12-14__gettysburg-compiler-1863-12-14_djvu.txt', 'Gettysburg Compiler, issue of 14 December 1863'),
    'OR27': ('or27', 'The War of the Rebellion, Official Records, Ser. I, vol. 27, parts 1 to 3'),
    'ORSER3-V2': ('ws9/ORSER3-v2__warofrebellionof0000unse_djvu.txt', 'The War of the Rebellion, Official Records, Ser. III, vol. 2'),
    'SHSP-12': ('ws9/SHSP-12__southernhistoric12sout_djvu.txt', 'Southern Historical Society Papers, vol. 12 (1884)'),
    'PIERCE-F-1914': ('ws9/PIERCE-F-1914__battleofgettysbu00pier_djvu.txt', 'Pierce, The Battle of Gettysburg (1914)'),
}

# ---------------------------------------------------------------------------------------------------------------------------------------------- evidence
# id -> dict(src, quote (list of segments), page (printed page, str) or None, report (OR27 report id) or None, date (what the passage dates), kind, supports)
# kind: built_before (a year or a date that precedes the battle), stood_during (named standing and in use on 1-3 July 1863, nothing says it was new: read as standing the day before, DEC-CIN16-SCHED-6),
#       context (a figure or a naming the rule uses; it does not date the object)
EVIDENCE = {
    'EV-ADAMS-GBG-POP': dict(src='HISTORY-ADAMS-1886', page='237', report=None,
        quote=['in 1840, 1,218, and Gettysburg, 1,908', 'and of Gettysburg, 2,814'],
        date='1840 and 1880 (decennial census figures)', kind='context',
        supports='the population of the borough of Gettysburg was 1,908 in 1840 and 2,814 in 1880: 906 persons in 40 years, about 23 a year (the only two figures of the borough that the held 1886 text prints for the span)'),
    'EV-ADAMS-CUMBERLAND-POP': dict(src='HISTORY-ADAMS-1886', page='237', report=None,
        quote=['in 1850 (excluding Gettysburg) 1,408', '1,325, including 67 colored', 'in 1870, 1,455', 'The figures for 1860 and former decennial periods include the population of part of Highland'],
        date='1850, 1860 and 1870 (decennial census figures; the text layer prints 1860 as "I860")', kind='context',
        supports='Cumberland Township (outside Gettysburg) had 1,408 persons in 1850, 1,325 in 1860 and 1,455 in 1870, the earlier figures including part of Highland Township: the rural population of the township that holds most of the loaded ground changed little over 20 years (context for the rule; it is not a count of buildings)'),
    'EV-ADAMS-GBG-PLAT': dict(src='HISTORY-ADAMS-1886', page='182', report=None,
        quote=['we learn the town was laid out in 1780'],
        date='1780', kind='built_before',
        supports='the street plan of the borough (lots, alleys and eight named streets) was laid out in 1780: the street fronts that the 1868-69 plate shows are older than July 1863; it dates the streets, not an individual building'),
    'EV-ADAMS-CULP-NAME': dict(src='HISTORY-ADAMS-1886', page=None, report=None,
        quote=['Henry Culp, after whom', 'The first Culp named above came to this country in 1787'],
        date='undated (family history)', kind='context',
        supports="the hill is named after Henry Culp, whose family came to this country in 1787 (context only: it names the owner, it does not date a building)"),
    'EV-COMPILER-CULP-JURY': dict(src='GBG-COMPILER-1863', page=None, report=None,
        quote=['Gettysburg—Henry Culp'],
        date='jury list printed in the issue of 14 December 1863', kind='context',
        supports='Henry Culp is named as a farmer of Gettysburg in the jury list printed in December 1863, five months after the battle (context: the owner is in place; it does not date a building)'),
    'EV-PA-WENTZ-HOUSE': dict(src='PA-GETTYSBURG-V2', page='691', report=None,
        quote=['the regiment took position in the rear of the Wentz house'],
        date='2 July 1863 (the history of the 141st Pennsylvania in the Peach Orchard fight)', kind='stood_during',
        supports='the Wentz house stood on 2 July 1863 and a regiment formed behind it; nothing in the passage says it was new'),
    'EV-OR27-ROSE-HOUSE': dict(src='OR27', page='607', report='OR27-1-R192',
        quote=["in a piece of woods at the south of Mr. Rose's house"],
        date='2 July 1863 (Col. William S. Tilton, First Brigade, First Division, Fifth Corps)', kind='stood_during',
        supports="Rose's house stood on 2 July 1863 and a brigade stood in the woods south of it"),
    'EV-OR27-MILLERSTOWN-1': dict(src='OR27', page='244', report='OR27-1-R029',
        quote=['orders for me to attend to the Millerstown road'],
        date='1 July 1863 (Maj. Gen. Abner Doubleday)', kind='stood_during',
        supports='a road called the Millerstown road lay on the left of the First Corps line on 1 July 1863'),
    'EV-OR27-MILLERSTOWN-2': dict(src='OR27', page='325', report='OR27-1-R058',
        quote=['where the Millerstown (Fairfield and Bull Frog) road and Gettysburg road intersect each other'],
        date='1 July 1863 (Lieut. Col. Alexander Biddle, 121st Pennsylvania)', kind='stood_during',
        supports="the report calls the Millerstown road the 'Fairfield and Bull Frog' road and says it crossed the Gettysburg road near Ross White's house"),
    'EV-OR27-RRCUT': dict(src='OR27', page='245', report='OR27-1-R029',
        quote=['the enemy was in possession of the railroad cut on his left'],
        date='1 July 1863 (Maj. Gen. Abner Doubleday)', kind='stood_during',
        supports='the railroad cut west of Gettysburg stood and was fought over on 1 July 1863'),
    'EV-OR27-R057-HAGERSTOWN': dict(src='OR27', page='320', report='OR27-1-R057',
        quote=['was immediately formed in the Hagerstown road'],
        date='1 July 1863 (Col. Theodore B. Gates, 20th New York State Militia)', kind='stood_during',
        supports='the Hagerstown road existed on 1 July 1863 and a brigade formed along it'),
    'EV-OR27-R060-HAGERSTOWN': dict(src='OR27', page='326', report='OR27-1-R060',
        quote=['debouching about a mile southwest of Gettysburg on the Hagerstown road'],
        date='1 July 1863 (Lieut. Col. George F. McFarland, 151st Pennsylvania)', kind='stood_during',
        supports='the Hagerstown road southwest of Gettysburg carried a column on 1 July 1863'),
    'EV-OR27-R243-MUMMASBURG': dict(src='OR27', page='703', report='OR27-1-R243',
        quote=['the vertex being near the Mummasburg road'],
        date='1 July 1863 (Maj. Gen. Oliver O. Howard)', kind='stood_during',
        supports='the Mummasburg road existed on 1 July 1863 and fixed the line of the Eleventh Corps'),
    'EV-OR27-R506-MUMMASBURG': dict(src='OR27', page='552', report='OR27-2-R506',
        quote=['Mummasburg road, which crossed the ridge at the base of the hill I held'],
        date='1 July 1863 (Maj. Gen. R. E. Rodes)', kind='stood_during',
        supports='the Mummasburg road crossed the ridge at the base of the hill Rodes held on 1 July 1863'),
    'EV-OR27-R488-HANOVER': dict(src='OR27', page='518', report='OR27-2-R488',
        quote=['took position on the southeast side of the town, near the Hanover road'],
        date='1-2 July 1863 (Brig. Gen. James A. Walker)', kind='stood_during',
        supports='the Hanover road southeast of the borough existed in the action of 1-2 July 1863'),
    'EV-OR27-D1019-HANOVER': dict(src='OR27', page='489', report='OR27-3-D1019',
        quote=['I understand your position to be 3 miles from Gettysburg, on the Hanover road'],
        date='July 1863 (dispatch of the Cavalry Corps headquarters)', kind='stood_during',
        supports='a dispatch of the campaign places a position 3 miles from Gettysburg on the Hanover road'),
    'EV-PA-CARLISLE': dict(src='PA-GETTYSBURG-V2', page='885', report=None,
        quote=['on picket covering the Carlisle road, were the first troops on the right of the divi sion line to receive and return the fire of General Ewell'],
        date='1 July 1863 (history of a regiment of the First Corps)', kind='stood_during',
        supports='the Carlisle road north of the borough stood on 1 July 1863 and a picket covered it when Ewell\'s troops opened fire'),
    'EV-OR27-R158-TAVERN': dict(src='OR27', page='531', report='OR27-1-R158',
        quote=['by way of the Black Horse Tavern, on the road from Fairfield to Gettysburg'],
        date='night of 1-2 July 1863 (Brig. Gen. Andrew A. Humphreys)', kind='stood_during',
        supports="the Black Horse Tavern stood on the road from Fairfield to Gettysburg on that night (documented for the tavern and that road; not for the side road that carries the tavern's name today)"),
    'EV-ADAMS-MCALLISTER': dict(src='HISTORY-ADAMS-1886', page='237', report=None,
        quote=['a small bridge was built over the creek on the Baltimore road near the mill known as "McAllister\'s Mill."'],
        date='undated, before 1886 (township history)', kind='context',
        supports="a mill known as McAllister's Mill stood on the creek beside the Baltimore road; the 1886 history does not date the way to it"),
    'EV-ADAMS-STRATTON': dict(src='HISTORY-ADAMS-1886', page='201', report=None,
        quote=['the two erected the "Union Brick Church," on the corner of High and Stratton Streets'],
        date='undated (church history of the borough)', kind='context',
        supports='Stratton Street is a street of the borough with a church at its corner with High Street; the passage is about the borough street, the registry line is its extension north of the junction (context: it does not date the extension)'),
    'EV-TOOMBS-TROSTLE-LANE': dict(src='TOOMBS-1888', page='223', report=None,
        quote=["were forced across Trostle's lane. The artillery became temporarily blocked in the lane"],
        date='2 July 1863 (narrative of the 7th New Jersey)', kind='stood_during',
        supports="Trostle's lane stood on 2 July 1863 and artillery was blocked in it"),
    'EV-ROT-WIGERT-LANE': dict(src='NPS-CLR-ROT-V1', page=None, report=None,
        quote=['The Wigert-Trostle Lane, bordered by stone walls and stone and rider fencing, extended roughly west from Taneytown Road to the Wigert and Trostle farms.'],
        date='undated (treatment record of the Defense of Cemetery Ridge area)', kind='context',
        supports='the lane from the Taneytown Road to the Weikert and Trostle farms (the registry line LN-001e); the passage does not date it'),
    'EV-ROT-SPANGLER-LANE': dict(src='NPS-CLR-ROT-V1', page=None, report=None,
        quote=['on the south by Henry Spangler Farm Lane'],
        date='undated (treatment record, Henry Spangler Fields 2 and 3)', kind='context',
        supports='Henry Spangler Farm Lane bounds Spangler Fields 2 and 3 on the south, in a section whose fence evidence is the 1863 Bachelder map'),
    # ---- the types of the artillery train (Q03.7): the battery wagon and the forge, each army
    'EV-ORSER3-BATTERY-WAGON': dict(src='ORSER3-V2', page=None, report=None,
        quote=['a battery of artillery with 130 men, 6-pounder cannon and 12-pounder howitzers, caissons, battery wagon, forges, and all appointments new and complete'],
        date='27 May 1862 (Governor Buckingham of Connecticut to the Secretary of War, a telegram of Ser. III)', kind='built_before',
        supports='a Union battery of the war is described with caissons, a battery wagon and forges: the types were in the Union artillery by 27 May 1862 (the date of the telegram, not the first date of use)'),
    'EV-SHSP12-BATTERY-WAGON-1861': dict(src='SHSP-12', page=None, report=None,
        quote=['two twelve-pounder howitzers, with forge and battery wagon complete'],
        date='the beginning of the war (1861), told in 1884 by Captain Graham Daves of the battery of the Fayetteville arsenal', kind='built_before',
        supports='the battery that the Fayetteville, North Carolina, arsenal turned over to the State forces had a forge and a battery wagon complete: the types were in Confederate service from the beginning of the war (a retrospective statement, 1884)'),
    'EV-SHSP12-FORGES-1864': dict(src='SHSP-12', page=None, report=None,
        quote=['battery forges, &c. , all had the U. S. brand until Rosser\'s great disaster at Tom\'s Brook 9th October, 1864'],
        date='to 9 October 1864 (a Confederate cavalry battery)', kind='stood_during',
        supports='Confederate batteries still had battery forges on 9 October 1864: the type was in use after the scene dates'),
    'EV-PIERCE-1864': dict(src='PIERCE-F-1914', page=None, report=None,
        quote=['Artillery carriages, battery wagons and forges 657'],
        date='4 May 1864 (the Army of the Potomac crossing the Rapidan, as the book tabulates it)', kind='stood_during',
        supports='the Union army of 1864 had battery wagons and forges (a 1914 secondary table; it shows the types were in use after the scene dates)'),
}

# ---------------------------------------------------------------------------------------------------------------------------------------------- rules
RULES = {
    'RX-BOROUGH': dict(
        title='A mass of the 1868-69 plate inside the borough stood in July 1863',
        text=('A borough building mass of the Warren plate (the extent of the ink of the building symbols along the street fronts, not a footprint) is taken as standing on 1 July 1863. '
              'Deterministic rule: (1) the mass lies on the plate\'s street fronts of the borough, whose street plan the held 1886 history dates to 1780 (EV-ADAMS-GBG-PLAT); (2) no held source says that a building of the '
              'mass was erected after 4 July 1863 (the registry says so itself: the plate cannot separate buildings of July 1863 to 1869 from the older ones); (3) the only growth figures held for the borough are 1,908 persons in 1840 and 2,814 in 1880 '
              '(EV-ADAMS-GBG-POP), about 23 persons a year: if buildings grew with population, the 5.5 years from 1 July 1863 to the survey of 1868-69 added about 125 persons, about 4 to 5 percent of the 1880 population, as an order of magnitude and not a measurement. '
              'So the rule says "stood" for every mass and states that a few percent of them may in fact be later.'),
        uncertainty='about 4 to 5 percent of the buildings of the plate may be later than July 1863 (order of magnitude from population, not from buildings); which ones is not known; the mass is the extent of the ink and merges neighbouring buildings',
        tier='plausible-procedural'),
    'RX-PLATE': dict(
        title='A building symbol of the 1868-69 plate at a labelled farmstead stood in July 1863',
        text=('A building symbol of the Warren / Bachelder plates beside an owner label (or a farm label of the registry) is taken as standing on 1 July 1863. Deterministic rule: (1) the symbol is on the 1868-69 plate (registry present_1863, a viewed '
              'symbol); (2) no held source says that the building was erected after 4 July 1863; (3) the farmsteads of the district are settled farms of the 1730s to 1830s (the families named in the held 1886 history came in the 1700s, '
              'EV-ADAMS-CULP-NAME is one) and the building stock of a farming township changes slowly: the held 1886 text prints for Cumberland Township 1,408 persons in 1850, 1,325 in 1860 and 1,455 in 1870 (it says that the earlier figures include part of Highland), '
              'which is context and not a count of buildings. The rule says "stood" for the symbol and names the share that may be later as unknown, expected to be small.'),
        uncertainty='a symbol of the plate cannot be dated by the plate; a farm building erected between July 1863 and 1868-69 would be drawn too early; the share is unknown and expected to be small',
        tier='plausible-procedural'),
    'RX-LINE': dict(
        title='A road, lane or fence line on the 1868-69 sheet stood in July 1863',
        text=('A road, lane or fence line that the registry confirms on the 1868-69 sheet and that no held source dates after July 1863 is taken as standing on 1 July 1863. Deterministic rule: (1) the line is confirmed on the sheet '
              '(registry present_1863 and, for fences, a continuous drawn line on the period sheet); (2) a road or lane of a settled farming district changes slowly, and a fence line stands where the field it bounds stood; '
              '(3) where the held Record of Treatment (NPS-CLR-ROT-V1) documents fence installations of the nearest farmstead "as a wooden fence in the 1863 Bachelder Map" the line is read as one of that farm\'s fences (the per-line leads are on the link). '
              'The 1863 type of a fence is NOT read: the drawing keeps its generic type and tier.'),
        uncertainty='a line of the sheet may have been laid out between July 1863 and 1868-69; for the fences the OSM line is the modern NPS rebuild and only follows the 1868-69 line; the ROT table that ties an installation to a way is not held',
        tier='plausible-procedural'),
    'RX-RECORD': dict(
        title='A building or fence the plan itself names at the battle stood on 1 July 1863',
        text=('A building or fence line that the plan\'s own B.8.2 or B.8.3 row names as taking part in the battle (a hospital, a house where a man fought from, a fence used for firewood or photographed with bullet holes) is taken as standing on 1 July 1863. '
              'Deterministic rule: the plan row says it was there on a day of 1-3 July 1863 and gives no construction date; no held source says it was new. The source key of the plan row is carried on the record and has NOT been re-read '
              '(claim_support_verified false), so the row is plausible-procedural and not documented. The change the row also records (burned, claimed lost, bullet holes) is not scheduled here: its date is open (register EG-0049).'),
        uncertainty='the plan row is the only statement; its source key was not re-read; no construction date is held',
        tier='plausible-procedural'),
    'RX-HOSPITAL': dict(
        title='The use window of a field hospital site with no printed time',
        text=('A site whose setup or closing the plan does not print gets the envelope of the windows the plan does print: setup between the earliest setup start (30 June 1863, H-01) and the latest setup end of the field sites '
              '(4 July 1863, H-14 and H-22) unless the site has its own printed day; closing no earlier than the end of its setup window and no later than the closing of the general hospital at Camp Letterman (20 November 1863, H-23, '
              'where the plan prints "Closed Nov 20"); a corps site takes the closing of its corps record where the plan prints one (II Corps: 7 July, H-11). The window is a bound, not a time: the engine draws a use phase "within the window".'),
        uncertainty='the closing of a site is bounded by months; the corps records print one day; no site-level closing is held in the medical sources read (Letterman 1866 and the Medical and Surgical History say corps hospitals were broken up, not when each site closed)',
        tier='plausible-procedural'),
}
