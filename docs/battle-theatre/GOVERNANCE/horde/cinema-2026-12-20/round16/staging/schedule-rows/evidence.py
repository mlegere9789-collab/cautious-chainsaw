"""R16-3 evidence table: every quote is cut from a held text between two anchors (start and end, both inclusive) after the normalisation the search tools use
(end-of-line hyphenation joined, whitespace collapsed, typographic quotes straightened; OCR errors are NOT corrected).  `build_patch.py verify` re-reads every stored quote against a
fresh load of the held text.  An 'or27' entry is an Official Records passage: its quote is checked by tools/bt/or27_find.py --verify (report id and printed page must match).

file  = path under tmp/library (the held corpus).  seg = [(start anchor, end anchor), ...]: each segment is one contiguous piece of the held text.
klass = how the source stands to 1863 (the decision DEC-CIN16-SCHED-1 asks for a non-lead source; a lead is Wikipedia, a forum, a blog, an auction page, memory):
  period      a newspaper issue, drawing or report of 1863 or before
  official    the Official Records (a participant's report or a dispatch of July 1863)
  published   a book or report published after 1863 by a participant, a commission or a local historian
  nps         a National Park Service report, inventory or web page (secondary: it cites National Register or period sources, which are named where the passage names them)
basis = what the passage lets the row say:
  built_before  the passage dates the object before July 1863 (a year, a date-stone, an advertisement of an earlier date)
  stood_during  the passage places the object, standing and not under construction, in the action of 1-3 July 1863 (a building that is a landmark on 1-3 July stood the day before:
                an inference, tier inferred; the row says so)
"""

E = {}


def ev(id, file, segs, klass, basis, work, locator, note='', kind='txt'):
    E[id] = dict(id=id, mode=kind, file=file, segs=segs, klass=klass, basis=basis, work=work, locator=locator, note=note)


def evo(id, report, page, quote, work, basis='stood_during', note=''):
    E[id] = dict(id=id, mode='or27', report=report, page=page, quote=quote, klass='official', basis=basis, work=work,
                 locator='Official Records, Ser. I vol. 27, %s, printed p. %d' % (report, page), note=note, file=None, segs=None)


NPS_BRIEN = 'Sherfy, Marcella (NPS, Gettysburg NMP Resource Management Division), The Brien Farm and Family, historic structure study, June 1972'
# ------------------------------------------------------------------------------------------------------------ Brian (Brien) farm
ev('BRIEN-1972-A', 'web/nps/NPS-BRIEN-FARM/NPS-BRIEN-FARM.txt',
   [('On July 1, 1863, Abraham Brien owned a small farm', 'set of farm buildings,')],
   'nps', 'stood_during', NPS_BRIEN, 'PDF page 5 of the held scan (report p. 3), "The Brien Farm and Family"',
   'The study rests on tax records, the 1860 census, damage claims and photographs (named on its pp. 3-4); it does not print one of them for this sentence. The sentence goes on: Union soldiers removed his fences for firewood and fortifications within the next three days (the fences are FEN-brian, row S-063; no building is said to be lost).')
ev('BRIEN-1972-B', 'web/nps/NPS-BRIEN-FARM/NPS-BRIEN-FARM.txt',
   [('Captain David Shields, in a,report written many years after the Battle,', 'the structural changes in the house itself.')],
   'nps', 'stood_during', NPS_BRIEN, 'PDF page 9 of the held scan (report p. 7)',
   'Shields (111th New York) is quoted as describing "the Brien House and barn"; his report is "written many years after the Battle" (the study says so) and is not held. OCR as held ("a,report", "Emmits-? burg").')
# ------------------------------------------------------------------------------------------------------------ Codori house
NPS_PCB = 'NPS, Cultural Landscapes Inventory: Pickett\'s Charge Battlefield, Gettysburg NMP (2024), citing National Register documentation 2004 Sec.7 (NR 2004; not held)'
ev('CODORI-PCB-A', 'web/nps/NPS-CLI-PCB/NPS-CLI-PCB.txt',
   [('The house at 802 Emmitsburg Road is a two-story brick L-shaped building on a granite foundation that measures 43x33 feet (see Figure 17). The 1834 section measures 18x33 feet.',
     'The 1834 section measures 18x33 feet.'),
    ('Located along the Emmitsburg Road about 400 yards in front of the Union battle lines on Cemetery Ridge, the house spent most of the battle within the Union forward skirmish line.',
     'Confederate wounded joined Union wounded in the house until the conclusion of the battle.')],
   'nps', 'built_before', NPS_PCB, 'PDF page 96 of the held scan (inventory page 91 of 131), "Nicholas Codori Farm: House. (c.1834; 1877, Contributing)"',
   'The passage is cited to NR 2004, Sec.7: 3 (printed after the next sentences). The 1877 and 1941 additions are later than 1863 (the record bld-codori-farm and the drawn footprint say so); the barn of 1863 was a separate, earlier building (row S-079).')
# ------------------------------------------------------------------------------------------------------------ Slyder farm
NPS_SLYDER = 'NPS, Historic Structures Report, Part I, Slyder Farm Buildings, Gettysburg NMP (historical data by Frederick Tilberg, 11 Dec 1958; approved memorandum of 8 May 1959)'
ev('SLYDER-HSR-A', 'web/nps/NPS-HSR-SLYDER/NPS-HSR-SLYDER.txt',
   [('The Slyder house bears a date-stone of 1852.', 'are also of pre-war construction,')],
   'nps', 'built_before', NPS_SLYDER, 'PDF page 9 of the held scan, "5. Administrative Data a. Historic structures"',
   'The barn is "believed to have been built about the same time" (1852): a belief, so the barn is inferred; the house rests on a date-stone. The hog pen and the west section of the summer kitchen are "pre-war". Nothing in the report says a building was lost in the battle.')
# ------------------------------------------------------------------------------------------------------------ Thompson house (Lee's headquarters)
CLR_1D = 'NPS, Cultural Landscape Report for First Day - Union 1st Corps Battlefield, Gettysburg NMP (Auwaerter et al., Olmsted Center for Landscape Preservation, 2021)'
ev('THOMPSON-CLR-A', 'web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt',
   [('During the early 1830s, he erected two stone houses on Seminary Ridge at the east end of the farm (Thompson houses).', '(Thompson houses).')],
   'nps', 'built_before', CLR_1D, 'PDF page 45 of the held scan, "Site History to 1863" (Michael C. Clarkson, owner 1831/32-1846)',
   'The two stone houses are the Mary Thompson house (Lee\'s headquarters) and the James Thompson house across the pike; the passage does not say which is which. The footnotes of the report cite the 1858 Hopkins map and the 1868-69 Warren map for the Thompson lots (note 37, held in the same file).')
ev('THOMPSON-CLR-B', 'web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt',
   [('After the battle, Mary Thompson\'s small stone house along Chambersburg Pike was repaired and the whitewashed picket fence was rebuilt, but the grape arbor facing the road was not',
     'was not (fig. 1.68).')],
   'nps', 'stood_during', CLR_1D, 'PDF page 90 of the held scan, "Thompson and Dustman Lots" (Site History 1863-1895)',
   'The house was "repaired" after the battle, so it stood through it; the fence and the arbor are other objects (the record bld-thompson-house names the firewood fences, FEN-thompson, and an interior fire of 1896 which is not the battle).')
# ------------------------------------------------------------------------------------------------------------ Adams County Courthouse (period newspaper)
ev('COURT-GC-1859-04-04', 'town/GBG-COMPILER-OTHER/gettysburg-compiler-1859-04-04_djvu.txt',
   [('REMOVED his office to his Residence, on baltimorc street, opposite the New Court House. March 28, 1859.', 'March 28, 1859.')],
   'period', 'built_before', 'Gettysburg Compiler, issue of 4 April 1859 (advertisement of David A. Buehler, attorney, dated 28 March 1859)', 'issue of 1859-04-04 (held OCR)',
   'The "New Court House" of Baltimore Street is the building the Compiler had followed since the tower was raised (issue of 15 Nov 1858) and which its contractor "feels confident" to have "entirely completed by the first of July" 1859 (issue of 25 April 1859). The advertisement is one of several in 1859 that place an office "opposite" or "one door west of" it.')
ev('COURT-GC-1859-11-28', 'town/GBG-COMPILER-OTHER/gettysburg-compiler-1859-11-28_djvu.txt',
   [('corner of Baltimore and Ea.st Middle streets,directly opposite the new Court House, (Jcttys-burg.', '(Jcttys-burg.')],
   'period', 'built_before', 'Gettysburg Compiler, issue of 28 November 1859 (advertisement of Cannon & Adair, marble works)', 'issue of 1859-11-28 (held OCR)',
   'OCR as held ("Ea.st", "(Jcttys-burg").')
# ------------------------------------------------------------------------------------------------------------ Christ Lutheran Church, Chambersburg Street (period newspaper)
ev('LUTH-GC-1857-11-16', 'town/GBG-COMPILER-OTHER/gettysburg-compiler-1857-11-16_djvu.txt',
   [('door west of the Lutheran church in Chambersburg street, and opposite Picking\'s store', 'opposite Picking\'s store')],
   'period', 'built_before', 'Gettysburg Compiler, issue of 16 November 1857 (advertisement of J. Lawrence Hill, M.D., dentist)', 'issue of 1857-11-16 (held OCR)',
   'The Lutheran church on Chambersburg Street is identified with the 1835-36 Christ Lutheran Church (44 Chambersburg Street) by its name and street; the other Lutheran church of the borough in the same papers is St. James\' (York Street).')
ev('LUTH-GC-1860-02-27', 'town/GBG-COMPILER-1860-62-PUB/gettysburg-compiler-1860-02-27_djvu.txt',
   [('door west of the Lutheran church in Chambersburg street, and opposite Picking\'s store', 'opposite Picking\'s store')],
   'period', 'built_before', 'Gettysburg Compiler, issue of 27 February 1860 (the same advertisement)', 'issue of 1860-02-27 (held OCR)', '')
# ------------------------------------------------------------------------------------------------------------ Rogers house
ev('ROGERS-NY-1900', 'misc/finalreportonba01chatgoog_djvu.txt',
   [('About the same time a regiment in Doubleday\'s Division', 'recapturing the guns of a Union battery')],
   'published', 'stood_during', 'New York Monuments Commission, Final Report on the Battlefield of Gettysburg (Albany, 1900), narrative of the third day', 'the narrative of 3 July (the held scan carries no page numbers in the text layer around it)',
   'The Thirteenth Vermont charged to "the Rogers House on the Emmitsburg Road" during the Confederate assault of 3 July. A second passage of the same book puts the first signal gun of the cannonade on "the Emmitsburg Road near the Rogers House" (printed p. 75).')
# ------------------------------------------------------------------------------------------------------------ McMillan farm
ev('MCMILLAN-NPS-FORBES', 'web/nps/NPS-COMMON-PRIDE-3/NPS-COMMON-PRIDE-3.txt',
   [('This pen and ink drawing by Edwin Forbes depicts the field of Pickett\'s Charge, apparently from appoint near the McMillan Farm buildings and orchards',
     '(visible at the Left of the drawing).')],
   'nps', 'stood_during', 'Georg, Kathleen R. (NPS, GNMP), "A Common Pride and Fame": the Attack and Repulse of Pickett\'s Division, July 3, 1863, Part III (illustration notes: Edwin Forbes, "The Battle of Gettysburg", 1863)', 'Part III, illustration note on the Forbes drawing (PDF page 25 of the held scan)',
   'The sentence is the NPS historian\'s description of an 1863 drawing by the artist Edwin Forbes; the drawing is not held. It names "farm buildings", not the house.')
ev('MCMILLAN-PCB-NURSERY', 'web/nps/NPS-CLI-PCB/NPS-CLI-PCB.txt',
   [('Large orchards, including a commercial orchard nursery at the McMillan Farm, and woodlots interrupted the open expanse of the fields.', 'open expanse of the fields.')],
   'nps', 'stood_during', 'NPS, Cultural Landscapes Inventory: Pickett\'s Charge Battlefield, Gettysburg NMP (2024), "The 1863 character of the Pitzer-McMillan-Bliss farms"', 'narrative of the northern area (CLR RoT 2018: 137, 317)',
   'Context only: a farm of the 1863 landscape; it does not name a building.')
# ------------------------------------------------------------------------------------------------------------ Warfield house
ev('WARFIELD-NPS-WEB', 'web/nps/pages/NPSGOV-WARFIELD-HOUSE@2026-12-20/NPSGOV-WARFIELD-HOUSE@2026-12-20.txt',
   [('During the Battle of Gettysburg in July, 1863 the small 1 ½ story tall, two-room stone farmhouse belonged to James Warfield', 'taken by the two armies'),
    ('Confederate troops occupied the Warfield property on the afternoon of July 2, 1863', 'afternoon of July 2, 1863')],
   'nps', 'stood_during', 'NPS, Warfield House, Gettysburg NMP (nps.gov page captured 2026-12-20), "History of the Warfield Farm"', 'nps.gov/gett Warfield House page',
   'The page also says the farm was "purchased within a year of the battle" (which of the dates it measures from is not clear: the sentence is not used) and that "the 1868 Warren map depicts where the Warfield house is located". Damage and theft are recorded (a claim of $516); no loss of the house.')
# ------------------------------------------------------------------------------------------------------------ Snyder farm
ev('SNYDER-ROT2', 'web/nps/NPS-CLR-ROT-V2/NPS-CLR-ROT-V2.txt',
   [('The Snyder farmstead was incorporated into the Confederate battle line on Seminary Ridge and Confederate infantry and artillery occupied and fred from this site from July 2', 'used the buildings as emergency shelter.')],
   'nps', 'stood_during', 'NPS, Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume II (2018), Snyder Orchard Replanting', 'Vol. II, Area 11 (Rose-Snyder-Warfield), Snyder Orchard Replanting',
   'The sentence is footnoted in the report (notes 20 and 21 follow in the same section; the report names the 1863 Bachelder, Cope and Elliott maps for the orchard). OCR "fred" for "fired" as held. Counter-fire "damaged the farmstead": damage, not a loss.')
# ------------------------------------------------------------------------------------------------------------ Bushman house
ev('BUSHMAN-NORTON-1913', 'conflicts/C-016/norton-1913_djvu.txt',
   [('was soon taken in an ambulance to the farmhouse of Louis A. Bushman, which, as well as his barns and outhouses, had been taken possession of and was being used as our division hospital.',
     'our division hospital.')],
   'published', 'stood_during', 'Norton, Oliver W. (83rd Pennsylvania), The Attack and Defense of Little Round Top (New York, 1913), account of 2 July', 'the account of General Weed\'s wound, 2 July 1863',
   'A participant\'s book of 1913. The farmhouse, barns and outhouses are named as standing and in use on 2 July; use as a hospital is a use, not a change of the structure.')
# ------------------------------------------------------------------------------------------------------------ Dobbin house
ev('DOBBIN-CLR-CEM', 'web/nps/NPS-CLR-CEMETERY/NPS-CLR-CEMETERY.txt',
   [('In 1774, Reverend Alexander Dobbin settled on the property and two years later built a substantial stone house on Emmitsburg Road (Steinwehr Avenue) at the foot of Cemetery Hill.', 'at the foot of Cemetery Hill.')],
   'nps', 'built_before', 'NPS, Cultural Landscape Report for Gettysburg National Cemetery (Olmsted Center for Landscape Preservation), site history before 1863 (footnote 18: the Penn deed of 1793)', 'PDF page of "=== PAGE n ===" nearest in the held scan',
   'The same report grants Dobbin "a deed for the property by an agent for the Penn family" in 1793.')
ev('DOBBIN-DESIGN-GUIDE', 'web/nps/NPS-DESIGN-GUIDE/NPS-DESIGN-GUIDE.txt',
   [('The Alexander Dobbin house of 1776, located at 89 Steinwehr Avenue,', '89 Steinwehr Avenue,')],
   'nps', 'built_before', 'Gettysburg Design Guide (Borough of Gettysburg with the NPS Historic Preservation Training Center), chapter on architectural styles', 'PDF page of "=== PAGE n ===" nearest in the held scan',
   'The address 89 Steinwehr Avenue fixes the house the registry draws (STR-TOWN-DOBBIN_HOUSE, 89 Steinwehr Avenue).')
# ------------------------------------------------------------------------------------------------------------ Garlach house
ev('GARLACH-MILLER-1909', 'conflicts/C-026/historicviewsofg00mill_0_djvu.txt',
   [('The hidingplace of General Schimmelpfennig was at the old Garlach home at the foot of Baltimore hill.', 'foot of Baltimore hill.')],
   'published', 'stood_during', 'Miller, Robert C., Historic Views of Gettysburg (Gettysburg: J. I. Mumper and R. C. Miller, 1909)', 'text of the guide, the paragraph on the hiding place of General Schimmelpfennig',
   'The passage places Schimmelpfennig at the Garlach house and yard (a culvert, a woodshed) from the afternoon of 1 July to the morning of 4 July. The registry identifies the house as that of Henry Garlach on Baltimore Street (OSM description); the book says "at the foot of Baltimore hill" and does not give the street number.')
# ------------------------------------------------------------------------------------------------------------ Sheads house
ev('SHEADS-CLR-WAUD', 'web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt',
   [('The building at left is the Sheads house. (Alfred Waud, "Seminary nr. Gettysburg used as a', 'Seminary nr. Gettysburg used as a')],
   'nps', 'stood_during', CLR_1D + ', caption of figure 1.38 (the sketch is by Alfred Waud, Library of Congress LC-DIG-ppmsca-21667)', 'PDF page 56 of the held scan, figure 1.38 caption (two columns interleaved by the text layer)',
   'The caption describes a Waud drawing of the Seminary campus on and after 1 July 1863. The registry identifies the Sheads house of the 331 Buford Avenue footprint with the house named in the caption by name; the NPS Historic Study of the McPherson Farm also names "the Robert Sheads house" on the Chambersburg Pike on 1 July.')
# ------------------------------------------------------------------------------------------------------------ McAllister's Mill
ev('MCALLISTER-ROT1-A', 'web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt',
   [('Only two known dams were constructed to provide water power for grist and saw mills in the area. Both were located on Rock Creek, north of the Baltimore Pike and part of the McAllister Mill complex.',
     'part of the McAllister Mill complex.')],
   'nps', 'built_before', 'NPS, Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume I (2018), Ponds and Dams', 'Vol. I, "Ponds and Dams"', '')
ev('MCALLISTER-ROT1-B', 'web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt',
   [('The dams associated with the McAllister Mill complex on Rock Creek disrupted another Union battle line during the second day.', 'during the second day.')],
   'nps', 'stood_during', 'NPS, Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume I (2018), "How Ponds and Dams Influenced the Battle"', 'Vol. I, "How Ponds and Dams Influenced the Battle"', '')
ev('MCALLISTER-TILBERG-1939', 'web/nps/NPS-ROCK-CREEK/NPS-ROCK-CREEK.txt',
   [('until 1865 Rook Creek was considered to be a fairly good mill stream', 'allowed to fall into decay and ruin')],
   'nps', 'built_before', 'Tilberg, Frederick (NPS), Historical Importance of Rock Creek, Gettysburg NMP, September 1939', 'PDF page of "=== PAGE n ===" nearest in the held scan (the sentence about the dam of McAllister\'s Mill breaking in 1877 precedes it)',
   'OCR as held ("Rook"). The 1939 report says the mills of Rock Creek were still in use until 1865 and then fell into decay; the dam of McAllister\'s Mill first broke in 1877.')
# ------------------------------------------------------------------------------------------------------------ Cemetery Ridge stone walls
ev('RIDGE-ROT1-A', 'web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt',
   [('including a low stone wall that divided the Leister and Frey properties that came to be known as The Angle.', 'known as The Angle.')],
   'nps', 'stood_during', 'NPS, Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume I (2018), Defense of Cemetery Ridge (Area 4)', 'Vol. I, Area 4 introduction, the artillery duel of 3 July', 'A wall of 1863 that divided two properties (the Angle wall is a pre-existing feature, PDF B.7.3).')
ev('RIDGE-ROT1-B', 'web/nps/NPS-CLR-ROT-V1/NPS-CLR-ROT-V1.txt',
   [('The 1863 character of the Defense of Cemetery Ridge area included small to medium', 'as well as stone walls.')],
   'nps', 'built_before', 'NPS, Cultural Landscape Report for Gettysburg NMP, Record of Treatment, Volume I (2018), Defense of Cemetery Ridge (Area 4)', 'Vol. I, Area 4 introduction, "The 1863 character"', 'OCR as held ("felds defned"). The wall height and type of the record are the PDF\'s (about 24 in, critic); no height is taken from this passage.')
# ------------------------------------------------------------------------------------------------------------ Roads (Official Records)
evo('R-BALTIMORE-R006', 'OR27-1-R006', 116, 'the right of the Twelfth Corps resting on a small stream at a point where it crossed the Baltimore pike', 'Meade, report of 8 Oct 1863 (OR27-1-R006), the position of 1 July night')
evo('R-CHAMBERSBURG-R035', 'OR27-1-R035', 276, 'When my line had reached a fence on the Chambersburg turnpike, about 40 rods from the line of the enemy, I ordered a fire by file.', 'Lieut. Col. Rufus R. Dawes, 6th Wisconsin (OR27-1-R035), 1 July')
evo('R-YORK-R264', 'OR27-1-R264', 748, 'which was engaged about three-fourths of a mile from the town and on the left of the York pike', 'Maj. Thomas W. Osborn, Eleventh Corps artillery (OR27-1-R264), 1 July')
evo('R-EMMITSBURG-R006', 'OR27-1-R006', 131, 'videttes were thrown forward on the Emmitsburg road', 'Meade, report (OR27-1-R006), 2 July (Third Corps front)')
evo('R-HARRISBURG-R006', 'OR27-1-R006', 115, 'the junction of Ewell\'s corps, coming on the York and Harrisburg roads, which occurred between 1 and 2 p. m.', 'Meade, report (OR27-1-R006), 1 July')
evo('R-FAIRFIELD-R035', 'OR27-1-R035', 275, 'my left resting on the Fairfield road', 'Lieut. Col. Rufus R. Dawes, 6th Wisconsin (OR27-1-R035), 1 July')
evo('R-TANEYTOWN-R057', 'OR27-1-R057', 321, 'Reaching Cemetery Hill, the brigade was posted in line along the Taneytown road', 'Col. Theodore B. Gates, 20th New York State Militia (OR27-1-R057), evening of 1 July')
evo('R-TANEYTOWN-R017', 'OR27-1-R017', 203, 'the commanding general removed his headquarters to a strip of woods on the Taneytown road', 'Capt. Lemuel B. Norton, Signal Corps (OR27-1-R017), evening of 3 July')
ev('R-CHAMBERSBURG-CLR1D', 'web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt',
   [('was subdivided around the time of the construction of the Chambersburg Pike in 1812 during ownership by', 'in 1812 during ownership by')],
   'nps', 'built_before', CLR_1D, 'PDF page of "=== PAGE n ===" nearest in the held scan (Harman and Crist farm history)', 'The same report says the turnpike "made" the farms along it more valuable and that a toll gate and house stood on the Herbst farm by 1860.')
ev('R-WHEATFIELD-CLI-LRT', 'web/nps/NPS-CLI-LRT/NPS-CLI-LRT.txt',
   [('CE 1829 Built Wheatfield Road is built.', 'Wheatfield Road is built.')],
   'nps', 'built_before', 'NPS, Cultural Landscapes Inventory: Little Round Top, Gettysburg NMP (2020), Chronology and Physical History', 'Chronology table, year 1829',
   'The inventory does not name the source of the date in this row (its chronology cites the CLR and the National Register documentation in general).')
ev('R-TANEYTOWN-CLR-LRT', 'web/nps/NPS-CLR-LRT/NPS-CLR-LRT.txt',
   [('an 82-acre tract purchased by Jacob Weikert as part of his farm on Taneytown Road in 1840', 'on Taneytown Road in 1840')],
   'nps', 'built_before', 'NPS, Little Round Top Cultural Landscape Report, Treatment & Management Plan, land history', 'land history of the Little Round Top tracts (OCR "Li le Round Top" elsewhere in the sentence)',
   'A road named as a farm\'s address in 1840: the road existed then (the same sentence names George Bushman\'s purchase of 1861 "on Taneytown Road").')
ev('R-YORK-HIST-1886', 'town/HISTORY-ADAMS-1886/cu31924028852619_djvu.txt',
   [('The Gettysburg & York Pike road was organized 1804.', 'The road was only completed December 15, 1819.')],
   'published', 'built_before', 'History of Cumberland and Adams Counties, Pennsylvania (Chicago: Warner, Beers & Co., 1886), Adams County part, "Turnpikes"', 'Adams County part, p. 49-50 ("Turnpikes")',
   'The text between the two anchors is the history\'s own paragraph (the York pike was organized in 1804, completed 15 Dec 1819, with two toll-gates in Adams County). The same paragraph charters the Gettysburg & Petersburg turnpike in 1807; the record RD-baltimore-pike equates that turnpike with the Baltimore Pike, a reading this table does NOT use (the 1886 text does not name the Baltimore Pike).')
