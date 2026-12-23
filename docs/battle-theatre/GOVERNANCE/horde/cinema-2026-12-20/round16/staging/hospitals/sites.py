"""R16-8: what the held texts print for the 14 hospital sites whose Q03.3 'hospital-no-use-window' item fails (H-02, H-04, H-05, H-12, H-13, H-14, H-15, H-16, H-17, H-18, H-19, H-20, H-21, H-22).
Each site: the window(s) proposed for structures/hospitals.json (apply True) or the marked gap that stays (apply False / no window), with tier, basis and evidence ids (evidence.py).

Rules kept here (decision_log.md DEC-CIN16-HOSP-*):
 - a bound is written only where a non-lead source prints the day (or a statement a day can be read from, tier inferred with the reading stated);
 - a day printed without an hour stays a day (date granularity, 00:00 to 23:59 for a printed day, an open bound as null);
 - where held sources disagree about an end, the window carries only the bound on which they agree (the earliest the end can be) and each disagreeing statement is a SCENARIO beside it: no default is chosen (Law cl. 6);
 - the tier of a window is the weakest tier of the bounds it holds; a window that rests on a later book, article or Park Service text alone is inferred (precedent EG-0462);
 - open_end true: the source prints that the site was in use on a day, not the day it ceased; the window's earliest closing is that day and the end stays open and marked (EG-0957 product marking)."""

D = '1863-%s'


def W(a, b=None, c=None):
    return [a, b, c]


SITES = {}

SITES['H-02'] = dict(
    name='St. Francis Xavier church', status='closing window found (open end); setup unchanged',
    closing=dict(set=dict(window=W('1863-07-05T00:00'), time_parse='date'), tier='inferred', open_end=True, apply=True,
                 bounds=dict(earliest=dict(day='1863-07-05', tier='inferred', evidence=['SMITH-168'],
                                           basis='Prof. Stoever found a hospital "in the Roman Catholic church of Gettys burg ... filled with wounded and dying" on "The Sabbath after the battle". The battle ended on Friday 3 July 1863; the Sabbath after it is Sunday 5 July (a stated reading, inferred). The church was in use on that day, so it cannot have closed before it.'),
                             latest=None),
                 basis='In use on Sunday 5 July. No held text prints the day the church was cleared; Reily 1885 prints only a duration ("severe) weeks", OCR; read "several weeks"), from which no date is derived.',
                 scenarios=[dict(id='S-DURATION', text='used "for several weeks" from the opening before noon on 1 July (Reily 1885): a duration without a count; no date is computed', evidence=['REILY-164'])]),
    corroboration=dict(setup=['REILY-164']),
    evidence_used=['SMITH-168', 'REILY-164'],
    gap=dict(what='the day the church was cleared of patients', searches=['S01'], register=['EG-0957', 'EG-0197', 'EG-0462'],
             marking='closing window earliest 5 July; open end shown'),
    notes='Setup (before noon of 1 July, existing window [null, 1863-07-01T12:00]) is corroborated by Reily 1885, a later source: REILY-164 prints "before noon of July 1, 1863". Barton 1898 and the USCC 1863 report put the Sisters and the delegates in the church without a day.')

SITES['H-04'] = dict(
    name='I Corps July 2 site (White Church, Conover and Young houses, Baltimore Pike)', status='closing window found (open end); setup unchanged',
    closing=dict(set=dict(window=W('1863-07-11T00:00'), time_parse='date'), tier='documented', open_end=True, apply=True,
                 bounds=dict(earliest=dict(day='1863-07-11', tier='documented', evidence=['MSH-937', 'MSH-937B', 'BROCKETT-409'],
                                           basis='Case 937 of the Medical and Surgical History (from the reports of the surgeons): a man wounded 1 July "was treated in White Church Hospital"; haemorrhage "on July 11th"; "the patient died on the following day" (12 July). Brockett 1867 prints that on 5 July the White Church hospital held over six hundred Union troops and over one hundred wounded prisoners. The site was in use on 11 and 12 July.'),
                             latest=None),
                 basis='In use on 11 July (and 12 July). No site-specific text prints the closing; statements about "a First Corps field hospital" disagree and are kept as scenarios.',
                 scenarios=[dict(id='S-NORRIS-23JUL', text='the First Corps hospitals moved to the General Hospital on 23 July (order of 22 July, "the next day"): Atkinson 2010 after the Norris letters', evidence=['ATK-102-NORRIS']),
                            dict(id='S-NORRIS-26JUL', text='Norris\'s letter of 26 July 1863 describes the move of "our Hospital" that day; Atkinson prints both 23 and 26 July', evidence=['ATK-102-NORRIS']),
                            dict(id='S-MSH-13JUL', text='a patient treated "in a field hospital of the First Corps until July 13th" (a patient, not the hospital)', evidence=['MSH-1ST-13']),
                            dict(id='S-MSH-2MONTHS', text='"remained for two months at the First Corps field hospital" (about 1 September) and a transfer from "the field hospital of the First Corps" on 24 August', evidence=['MSH-633', 'MSH-1ST-AUG24'])]),
    evidence_used=['MSH-937', 'MSH-937B', 'BROCKETT-409', 'DOUGLAS-23-FIRST', 'ATK-102-NORRIS', 'MSH-1ST-13', 'MSH-633', 'MSH-1ST-AUG24'],
    gap=dict(what='the day the White Church site was closed (the First Corps statements name no site and disagree: 13 July, 23 or 26 July, 24 August, about 1 September)', searches=['S02', 'S03'],
             register=['EG-0957', 'EG-0270', 'EG-0480'], marking='closing window earliest 11 July; open end shown; the four scenarios are listed, none is a default'),
    notes='The record dates the setup 2 July (HMDB-17936). Brockett prints the White Church hospital in use on 5 July and describes arrival "after dark" on a day it does not name; the setup window is not changed here.')

SITES['H-05'] = dict(
    name='McPherson farm', status='closing window found (open end); setup unchanged',
    closing=dict(set=dict(window=W('1863-07-05T00:00'), time_parse='date'), tier='inferred', open_end=True, apply=True,
                 bounds=dict(earliest=dict(day='1863-07-05', tier='inferred', evidence=['NPSHS-MCP-78', 'NPSHS-MCP-79'],
                                           basis='The Park Service Historic Structures Report prints that 5 July was the second day of the touring clergyman (L. M. Gardner) whose account follows: he finds the barn, wagon shed, tenant house and barnyard "crowded with badly wounded soldiers" and, "In due time the ambulances came and all of these wounded men were removed to the hospital in the town." The removal is printed without a day: the barn held its wounded on 5 July and was cleared on or after it (inferred).'),
                             latest=None),
                 basis='In use on Sunday 5 July. The clearing is printed only as "in due time" in that narrative; the Slentz claim says over 200 soldiers were cared for in the house and barn "until they could be transported" (no day).',
                 scenarios=[]),
    evidence_used=['NPSHS-MCP-78', 'NPSHS-MCP-79', 'NPSHS-MCP-81'],
    gap=dict(what='the day the McPherson barn was cleared', searches=['S04'], register=['EG-0957', 'EG-0514', 'EG-0273'], marking='closing window earliest 5 July; open end shown'),
    notes='EG-0514 holds that the NPS report says no Confederate hospital was set up in the barn; this entry does not touch that: it only dates the Union wounded in the barn.')

SITES['H-12'] = dict(
    name='Hummelbaugh farm', status='gap: closing not printed',
    gap=dict(what='the day the Hummelbaugh house ceased to be a hospital', searches=['S05'], register=['EG-0957', 'EG-0273'],
             marking='closing window stays empty; the hospital card marks the open end and the weak source (SS-157)'),
    evidence_used=['DUNCAN-26-HUMM'],
    leads=[dict(text='Duncan (1910-14) prints that Barksdale, "mortally wounded late that evening" (2 July), "was taken to the house of J. Hummerbach, which was a hospital of the Second Corps". That corroborates the setup (the evening of 2 July, part of the day only) with a source that is not on the weak list, and it names no closing. The paragraph then says the Second Corps hospitals of the Taneytown Road were "hurriedly abandoned" and "all moved to the rear at evening", without naming this house: not applied.',
               evidence=['DUNCAN-26-HUMM'])],
    notes='Spellings searched: Hummerbach, Hummerbaugh, Hummelbaugh, Hummelbach, Humelbaugh. The NPS Cultural Landscape Report prints "hospital use" for the farm without a day.')

SITES['H-13'] = dict(
    name='Trostle farm (Abraham Trostle, Plum Run)', status='setup window found; closing unchanged (existing: by 6 July)',
    setup=dict(set=dict(window=W('1863-07-03T00:00'), time_parse='date', granularity='date'), tier='inferred', open_end=False, apply=True,
               bounds=dict(earliest=dict(day='1863-07-03', tier='inferred', evidence=['CLIERR-CONTROL', 'CLIERR-ADD', 'CLIERR-CLOSE'],
                                         basis='The record prints "After Jul 2" (read as from 3 July 00:00). The Park Service inventory prints that Confederates controlled the Trostle farmstead "through the evening of July 3" and that the house was used for hospital purposes "at the close of the battle" and "after the evacuation of the Confederate army on July 5". No Union hospital can have opened there before the evening of 3 July; the three statements place the opening on 3 July or later.'),
                           latest=None),
               basis='Earliest 3 July (the record\'s "After Jul 2"; no source read prints an earlier day). The statements about the opening are kept as scenarios, none is a default.',
               scenarios=[dict(id='S-CLOSE-OF-BATTLE', text='"at the close of the battle" (Cultural Landscape Report draft 2000, via the inventory): no day', evidence=['CLIERR-CLOSE']),
                          dict(id='S-AFTER-5JUL', text='"for temporary hospital purposes after the evacuation of the Confederate army on July 5" (National Register nomination 2004, via the inventory)', evidence=['CLIERR-ADD']),
                          dict(id='S-BRIEF', text='"the farmhouse was used briefly as a hospital" (Cultural Landscape Report 2002): no day; it may refer to 2 July before the farmstead was overrun, which would put the opening before 3 July', evidence=['CLIERR-CONTROL'])]),
    evidence_used=['CLIERR-CONTROL', 'CLIERR-ADD', 'CLIERR-CLOSE', 'DUNCAN-9-VI'],
    gap=dict(what='the day of opening (3 July, 5 July or earlier), carried as scenarios; the closing "by Jul 6" is the existing record', searches=['S06'], register=['EG-0957', 'EG-0273', 'EG-0270'],
             marking='setup window earliest 3 July with the scenarios listed'),
    conflicts=[dict(kind='site identity', text='The record\'s location note joins the Abraham Trostle farm on Plum Run (III and V Corps) with the Trostle house east of Rock Creek (VI Corps tablet). Duncan and Douglas place the VI Corps hospital at the house of John Trostle ("Frastle" in the OCR) east of Rock Creek: a different farm. Carried in EG-0270.',
               evidence=['DUNCAN-9-VI'])])

SITES['H-14'] = dict(
    name='VI Corps hospital (John Trostle house east of Rock Creek, Hospital Road)', status='setup and closing windows found (closing open end)',
    setup=dict(set=dict(window=W(None, '1863-07-04T23:59'), time_parse='date', granularity='date'), tier='documented', open_end=False, apply=True,
               bounds=dict(earliest=None, latest=dict(day='1863-07-04', tier='documented', evidence=['MSH-657', 'MSH-WRIGHT'],
                                                      basis='Medical and Surgical History Case 657: a man wounded at Gettysburg in July 1863 "was admitted to a field hospital of the Sixth Corps on the 4th"; Case 3: an officer wounded 3 July "was received into the Sixth Army Corps hospital soon after he was wounded". The hospital stood by 4 July.')),
               basis='Set up by the end of 4 July; the earlier time is not printed (latest bound only).', scenarios=[]),
    closing=dict(set=dict(window=W('1863-07-26T00:00'), time_parse='date'), tier='inferred', open_end=True, apply=True,
                 bounds=dict(earliest=dict(day='1863-07-26', tier='inferred', evidence=['MSH-657'],
                                           basis='Case 657 prints that the patient admitted "to a field hospital of the Sixth Corps on the 4th ... on the 26th was transferred to Baltimore". Read as a patient leaving that hospital on 26 July (no other hospital is named between), so the hospital was in use on 26 July. Case 3 (MSH-WRIGHT) prints "On August 5th, he was admitted to Camp Letterman Hospital" without saying where he lay before; not used.'),
                             latest=None),
                 basis='In use on 26 July (reading of Case 657). No text read prints the day the VI Corps hospital closed.', scenarios=[]),
    evidence_used=['MSH-657', 'MSH-WRIGHT', 'DUNCAN-9-VI'],
    gap=dict(what='the day the VI Corps hospital closed', searches=['S07'], register=['EG-0957', 'EG-0270'], marking='closing window earliest 26 July; open end shown'),
    notes='Duncan (about 300 wounded, "near the house of John Trostle on the eastern side of Rock Creek, below the mouth of White\'s Run") and Douglas ("the house of John Frastle", 300 inmates) place the site; neither prints a day.')

SITES['H-15'] = dict(
    name='Bushman farm (XII Corps hospital)', status='closing window found (open end); setup unchanged',
    closing=dict(set=dict(window=W('1863-07-18T00:00'), time_parse='date'), tier='documented', open_end=True, apply=True,
                 bounds=dict(earliest=dict(day='1863-07-18', tier='documented', evidence=['MSH-970', 'MSH-37', 'DOUGLAS-24-XII'],
                                           basis='Medical and Surgical History Cases 970 and 37: two men "placed in" or "sent to the Twelfth Corps Hospital" died there on 18 July 1863 (Case 970: haemorrhage 17 July reported by Surgeon H. E. Goodman, "died July 18"). Douglas places the Twelfth Corps hospital, under Dr. Ernest Goodman, "around the house of Geo. Bushman". In use on 18 July.'),
                             latest=None),
                 basis='In use on 18 July. The sources disagree about the end (scenarios); the window holds only the day on which they agree the hospital still stood.',
                 scenarios=[dict(id='S-SOUDER-27JUL', text='"The Twelfth Corps is entirely removed ; the Eleventh nearly so" in Emily Souder\'s letter of Gettysburg, July 27, 1863 (the noun is elided): the Twelfth Corps hospital had gone by 27 July', evidence=['SOUDER-62', 'SOUDER-61-DATE']),
                            dict(id='S-MSH-23JUL', text='a patient admitted to "a Twelfth Corps field hospital" on 3 July was "transferred to Letterman Hospital" on 23 July (Case 1901)', evidence=['MSH-1901']),
                            dict(id='S-BRAGDON-4WEEKS', text='"In about four weeks all our work was done and the Twelfth corps hospital was no more": from the detail that reported on the morning of 4 July, about 1 August (a duration, "about")', evidence=['BRAGDON-526', 'BRAGDON-527'])]),
    evidence_used=['MSH-970', 'MSH-37', 'DOUGLAS-24-XII', 'SOUDER-62', 'SOUDER-61-DATE', 'MSH-1901', 'BRAGDON-526', 'BRAGDON-527'],
    gap=dict(what='the day the XII Corps hospital closed (27 July at the latest by Souder; about 1 August by Bragdon)', searches=['S08', 'S09'], register=['EG-0957', 'EG-0273', 'EG-0270'],
             marking='closing window earliest 18 July; the scenarios are listed, none is a default'),
    notes='Setup (record: 2-3 July, inferred from the tablet) is corroborated by Bragdon (field hospital in use on the morning of 4 July) and Douglas.')

SITES['H-16'] = dict(
    name='Leister house/barn', status='gap: closing not printed',
    gap=dict(what='the day the Leister house or barn ceased to serve as a hospital', searches=['S10'], register=['EG-0957'],
             marking='closing window stays empty; the hospital card marks the open end'),
    evidence_used=[],
    notes='The Park Service texts print "used as a hospital after fighting ceased on July 3" (Cultural Landscape Report, Record of Treatment) and "temporary hospital" (Historic Structures Report, Leister Barn): the setup the record already holds. The house was "repaired within a few weeks" (the HSR) is not a closing.')

SITES['H-17'] = dict(
    name='Rock Creek-White Run complex (corps hospitals on Rock Creek and White Run)', status='closing window found (open end); setup unchanged',
    closing=dict(set=dict(window=W('1863-07-27T00:00'), time_parse='date'), tier='inferred', open_end=True, apply=True,
                 bounds=dict(earliest=dict(day='1863-07-27', tier='inferred', evidence=['SOUDER-62', 'SOUDER-61-SECOND', 'SOUDER-61-DATE', 'DOUGLAS-23-III'],
                                           basis='Souder, Gettysburg, July 27, 1863: "the Second Corps is being moved to the General Hospital", about a hundred men "could not be moved for two weeks", and "The Third and Fifth Corps are being brought into the General Hospital". The corps hospitals of the complex (Douglas: Rock Creek and White Run) still held patients on 27 July (reading of "being moved" and "being brought", inferred).'),
                             latest=None),
                 basis='In use on 27 July. The sources disagree about the last day (scenarios); the window holds only the day on which the complex still stood.',
                 scenarios=[dict(id='S-DUNCAN-7AUG', text='the Second Corps hospital "was closed on August Seventh" (Duncan 1910-14, a later source; Letterman p. 197 prints "in the Second Corps until July 7" for the medical officers, a different claim)', evidence=['DUNCAN-27-II', 'LET-197-SECOND']),
                            dict(id='S-USCC-1MONTH', text='"About one month after the battle, the last of the corps hospitals out over the fields was broken up" (Christian Commission 1863): a duration, about 3 August', evidence=['USCC-84-LAST']),
                            dict(id='S-STOEVER-10AUG', text='"Those in the country have all been consolidated" (letter of 10 August 1863): the corps hospitals out over the fields had been consolidated by 10 August', evidence=['USCC-83-STOEVER', 'USCC-83-DATE']),
                            dict(id='S-DUNCAN-2AUG', text='the First Division hospital of the Fifth Corps "continued in operation until Aug. 2nd" (the record H-09 already carries it)', evidence=['DUNCAN-8-V'])]),
    evidence_used=['SOUDER-62', 'SOUDER-61-SECOND', 'SOUDER-61-DATE', 'DOUGLAS-23-III', 'DUNCAN-27-II', 'LET-197-SECOND', 'USCC-84-LAST', 'USCC-83-STOEVER', 'USCC-83-DATE', 'DUNCAN-8-V'],
    gap=dict(what='the day the last hospital of the complex closed (3, 7 or 10 August by the three statements)', searches=['S11'], register=['EG-0957', 'EG-0270'],
             marking='closing window earliest 27 July; scenarios listed, none is a default'),
    notes='The record rests on a Wikipedia entry (weak source); the dates here come from the Sanitary and Christian Commission accounts, Souder and Duncan.')

SITES['H-18'] = dict(
    name='Other minor sites (Hankey, Poorhouse Orchard, Daniel Lady, Wolf field)', status='gap: no setup and no closing printed',
    gap=dict(what='setup and closing of the four named places', searches=['S12', 'S13'], register=['EG-0957', 'EG-0273', 'EG-TL-T1-208'],
             marking='both windows stay empty; the hospital card marks both ends'),
    evidence_used=['NYGB-ALMS'],
    leads=[dict(text='The Adams County Almshouse held wounded on the night of 1 July ("was carried to the Almshouse, where he died that night", Wilkeson) and Dr. Goodman served "at the Almshouse" before Camp Letterman (Atkinson). Whether the record\'s "Poorhouse Orchard" is that hospital is not printed: a lead, not applied.', evidence=['NYGB-ALMS'])],
    notes='No held text prints a hospital at Hankey\'s (Mummasburg Road) or Wolf\'s field.')

SITES['H-19'] = dict(
    name='Daniel Lady farm', status='gap: no setup and no closing printed',
    gap=dict(what='setup and closing of a Confederate hospital at the Daniel Lady farm', searches=['S13'], register=['EG-0957', 'EG-0541', 'EG-TL-T1-208'],
             marking='both windows stay empty; the hospital card marks both ends'),
    evidence_used=[],
    notes='The only held text that names the farm (an NPS seminar essay) places Lee or Ewell there on 1-2 July. EG-0541 and EG-TL-T1-208 hold the earlier dated searches; this adds the Round 16 search S13 (2026-12-23).')

SITES['H-20'] = dict(
    name='Seminary (Confederate use) and McPherson barn', status='closing window found; setup unchanged',
    closing=dict(set=dict(window=W('1863-07-04T00:00', '1863-07-04T23:59'), time_parse='date'), tier='inferred', open_end=False, apply=True,
                 bounds=dict(earliest=dict(day='1863-07-04', tier='inferred', evidence=['LET-198'],
                                           basis='Letterman, p. 198: "The wounded of July 1 fell into the hands of the enemy, and came under our control on the 4th of that month." Read as the end of Confederate control of the wounded at the Seminary and the McPherson barn (stated reading, inferred); the sentence names no building.'),
                             latest=dict(day='1863-07-04', tier='inferred', evidence=['LET-198'], basis='the same sentence')),
                 basis='Confederate control of the wounded of 1 July ended on 4 July. The record\'s printed "held about two days" from late afternoon on 1 July (about 3 July) is not computed and is not in conflict at day granularity within the printed "about".',
                 scenarios=[dict(id='S-PDF-TWO-DAYS', text='"From late afternoon Jul 1; held about two days" (the plan, B.8.5.2; row seeded_unverified)', evidence=[])]),
    evidence_used=['LET-198'],
    gap=dict(what='the hour, and which of the Seminary or the barn the sentence covers', searches=['S14', 'S04'], register=['EG-0957', 'EG-0513', 'EG-0273'],
             marking='closing window the day of 4 July (date granularity)'),
    notes='The Seminary hospital itself went on as a Union hospital (about 200 men still there in the first week of August: Atkinson; Wentz: eight weeks); that is H-03, not changed.')

SITES['H-21'] = dict(
    name='Rose, Slyder and Bushman barns (Confederate)', status='gap: closing not printed for any of the three',
    gap=dict(what='the closing of the three barns (the record is one row for three places)', searches=['S15', 'S09'], register=['EG-0957', 'EG-0273'],
             marking='closing window stays empty; the hospital card marks the open end'),
    evidence_used=['BRAGDON-526'],
    leads=[dict(text='Only the Bushman barn is printed: the barn of the XII Corps hospital was "also crowded. Even the basement of the barn was packed with Confederate wounded" on 4 July (Bragdon, 10th Maine Battalion). A bound for one of three barns would misstate the row, so it is not applied; it can be written when the row is split into parts.', evidence=['BRAGDON-526'])],
    notes='Nothing held prints the Rose or Slyder farm as a hospital.')

SITES['H-22'] = dict(
    name='The town as "one vast hospital"', status='closing window found (open end); setup unchanged',
    closing=dict(set=dict(window=W('1863-08-09T00:00'), time_parse='date'), tier='inferred', open_end=True, apply=True,
                 bounds=dict(earliest=dict(day='1863-08-09', tier='inferred', evidence=['WENTZ-203', 'ATK-105-TOWN'],
                                           basis='Wentz 1926: "On the 9th and 10th of August ... the hospital [the Seminary] was enlarged by the addition of all patients from the Court House and all from the Christ (College) Church hospital": those two town hospitals held patients until 9 August. Atkinson (NPS 2010): in "the first week of August" the "Express Office" and "School House" hospitals still held wounded. The town hospitals were in use on 9 August (reading: the Court House and the church are part of the record\'s town hospital, inferred).'),
                             latest=None),
                 basis='In use on 9 August. Souder (letter of 27 July) prints that "The sick have been removed from several of the churches" without naming them: the town emptied by parts, so the end of the whole is not printed.',
                 scenarios=[dict(id='S-SOUDER-27JUL-CHURCHES', text='"The sick have been removed from several of the churches" (27 July): some church hospitals closed by 27 July, unnamed', evidence=['SOUDER-61-CHURCHES', 'SOUDER-61-DATE'])]),
    evidence_used=['WENTZ-203', 'ATK-105-TOWN', 'SOUDER-61-CHURCHES', 'SOUDER-61-DATE'],
    gap=dict(what='the day the last hospital in the town closed (the Seminary, outside the town, held patients for about eight weeks: Wentz)', searches=['S16'], register=['EG-0957', 'EG-0202', 'EG-TL-T2-022'],
             marking='closing window earliest 9 August; open end shown'),
    notes='H-03 (Seminary, College, Court House and churches) holds a closing of 29 July from one tablet text for Pennsylvania Hall; Wentz prints Court House and College church patients still there on 9-10 August. H-03 is not part of this item and is not changed: noted for the owner.')
