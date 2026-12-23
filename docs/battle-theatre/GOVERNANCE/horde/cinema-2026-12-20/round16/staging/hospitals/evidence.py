"""R16-8 evidence table: every quote is cut from a held text between two anchors (start anchor and end anchor, both inclusive) after the same normalisation the search
tools use (end-of-line hyphenation joined, whitespace collapsed; OCR errors are NOT corrected).  `build_patch.py verify` re-reads every stored quote against a fresh load of the text.
file = path under tmp/library; kind 'txt' or 'pdf' (pdf: pdftotext -layout, then the same normalisation).
class: 'official' = an official report or the Medical and Surgical History compiled from surgeons' reports; 'participant' = an account by someone who was there, printed in 1863-1870;
'later' = a book, article or Park Service report of 1885 or later (or a compilation) that is not itself the record; a window rests on a 'later' source alone only at tier inferred."""

E = {}
def ev(id, file, start, end, klass, work, locator, page, note='', kind='txt', after=None, skip=0):
    E[id] = dict(id=id, file=file, kind=kind, start=start, end=end, klass=klass, work=work, locator=locator, page=page, note=note, after=after, skip=skip)

# ---- H-20 and context: Letterman
ev('LET-198', 'or27/cu31924077699761_djvu.txt', 'The wounded of July 1 fell into the hands of the enemy', 'on the 4th of that month.', 'official',
   'Letterman, report of the medical director, Army of the Potomac, 3 Oct 1863 (OR Ser. I vol. 27 pt. 1, OR27-1-R016)', 'OR27-1-R016 Surg. Jonathan Letterman; tools/bt/or27_find.py --verify FOUND', 'p. 198',
   'Said of "the wounded of July 1" as a whole; it names no building. Reading it as the end of Confederate control of the Seminary and McPherson barn wounded is a stated reading (inferred).')
ev('LET-197-SECOND', 'or27/cu31924077699761_djvu.txt', 'These officers were engaged assiduously', 'until July 7, in attendance upon the wounded.', 'official',
   'Letterman, report (OR27-1-R016)', 'OR27-1-R016', 'p. 197', 'Medical officers at work; not a hospital closing. Context for H-11 only.')
# ---- H-02
ev('REILY-164', 'town/CONEWAGO-REILY-1885/ConewagoACollection_djvu.txt', 'In common with the other churches of the town, St. Francis Xavier', 'for severe) weeks.', 'later',
   'Reily, Conewago: a collection of historical sketches (1885), the Gettysburg church history credited to Mr. Wm. McSherry, Jr.', 'chapter on St. Francis Xavier Church, Gettysburg', 'p. 164 (running head "164 CONEWAGO" precedes the passage)',
   'The OCR prints "severe)" for what the register reads as "several" (EG-0462); the scan was not read. A duration, not a date.')
ev('SMITH-168', 'town/SMITH-INCIDENTS-USCC-1869/incidentsuscc00smitrich_djvu.txt', 'The Sabbath after the battle my attention was directed to the destitution of a hospital in the Roman Catholic church of Gettys burg.',
   'filled with wounded and dying,', 'participant', 'Smith, Incidents of the United States Christian Commission (1869), the narrative of Prof. M. L. Stoever of Pennsylvania College', 'ch. "The Christian Peace" (running head THE CHRISTIAN PEACE), before p. 169', 'p. 168',
   '"The Sabbath after the battle" read as Sunday 5 July 1863 (the battle ended Friday 3 July): a stated reading, tier inferred.')
# ---- H-04
ev('MSH-937', 'medical/MSHWR-P2V2-1876/medicalsurgical22barnrich_djvu.txt', 'Private W. S. Rouse, Co. E, 2d Wisconsin, was wounded at Gettysburg, July 1, 1863, and was treated in White Church Hospital.',
   'and the patient died on the following day.', 'official', 'Medical and Surgical History of the War of the Rebellion, Part II vol. II (Surgical), 1876 issue, Case 937', 'Case 937 (wounds of the blood-vessels, pelvis)', 'p. 324 (the running head 325 follows the case)',
   'The 1876 issue prints the hospital name cleanly and "July llth" (OCR); the 1877 second issue (MSH-937B) prints "July 11th" and an OCR-damaged hospital name. The two together give the hospital and the day.')
ev('MSH-937B', 'medical/MSHWR-P2V2-1877-2NDISSUE/medicalsurgicalh22unit_djvu.txt', 'Haemorrhage occurred on July 11th, probably from the internal pudic artery.', 'and the patient died on the following day.', 'official',
   'Medical and Surgical History, Part II vol. II, 1877 second issue, Case 937', 'Case 937', 'p. 324', 'OCR of the hospital name in this issue: "V lute Church Hospital".')
ev('ATK-102-NORRIS', 'medical/NPS-SEM13-ESSAY5/essay5.original.pdf', 'Dr. William F. Norris noted that the orders to move the patients in the 1st Corps hospitals were received on July 22.',
   'On July 26, 1863, Norris wrote:', 'later', 'Atkinson, "War is a hellish way of settling a dispute": Dr. Jonathan Letterman and the Tortuous Path of Medical Care from Manassas to Camp Letterman, 2010 Gettysburg Seminar (NPS), citing the William F. Norris Letters, Gettysburg NMP vertical files',
   'essay, section on the move to the general hospital; footnotes 62-64', 'p. 102 (running head "2010 Gettysburg Seminar Page 102")',
   'Atkinson dates the move of the 1st Corps patients 23 July (order of 22 July, "the next day") and quotes a letter of 26 July 1863; the two dates differ and both are kept. The essay reads Norris at the First Corps hospitals in general, not at one site.', kind='pdf')
ev('BROCKETT-409', 'town/BROCKETT-WOMANSWORK-1867/womansworkincivi5900broc_djvu.txt', 'On the 5th of July, the buildings and tents which formed this hospital contained over six hundred Union troops',
   'and more than one hundred wounded prisoners,', 'participant', 'Brockett and Vaughan, Woman\'s Work in the Civil War (1867), sketch of Mrs. E. H. Spencer (White Church)', 'sketch "Mrs. E. H. Spencer", p. 409', 'p. 409',
   'The hospital named in the sentence is the one at the White Church on the Baltimore turnpike, described in the preceding paragraph.')
ev('DOUGLAS-23-FIRST', 'medical/USSC-GETTYSBURG-1863/reportonoperatio00doug_djvu.txt', 'The First Corps Hospital was divided.', 'Dr. Ward was the Surgeon in charge.', 'official',
   'Douglas, Report on the operations of the Sanitary Commission during and after the battles at Gettysburg, 15 Aug 1863', 'footnote to the account of the corps hospitals', 'pp. 23-24 (footnote)',
   'Identifies the First Corps hospital east of Rock Creek (White Church, Lightner house, Conover house, Young house) and its Dr. Ward. Prints no closing date.')
# ---- H-05
ev('NPSHS-MCP-78', 'web/nps/NPS-HS-MCPHERSON/NPS-HS-MCPHERSON.txt', 'July 5 was his second day', 'I started out Chambers burg Street on a tour o f observation.', 'later',
   'NPS, Historic Structures Report, McPherson Farm (ch. on the battle), quoting L. M. Gardner, "The Carnage at Gettysburg - As Seen by a Minister", Civil War Times III no. 1 (1961)', 'PDF page 80, printed p. 78 ("=== PAGE 80 ===")', 'p. 78',
   'Dates the narrator\'s Sunday at the McPherson barn to 5 July. OCR spacing is as in the held text.')
ev('NPSHS-MCP-79', 'web/nps/NPS-HS-MCPHERSON/NPS-HS-MCPHERSON.txt', 'In due time the ambulances came and a l l o f these wounded men were removed to the h o sp ital in the town.', 'removed to the h o sp ital in the town.', 'later',
   'NPS, Historic Structures Report, McPherson Farm, quoting Gardner (Civil War Times 1961)', 'PDF page 81, printed p. 79 ("=== PAGE 81 ==="); footnote 112 names Gardner', 'p. 79',
   'The removal is printed without a day or hour, in a narrative of the Sunday (5 July). OCR spacing is as in the held text.')
ev('NPSHS-MCP-81', 'web/nps/NPS-HS-MCPHERSON/NPS-HS-MCPHERSON.txt', 'According to Sarah Slentz, over 200 s o ld ie rs were cared f o r in the house and barn alone u n til they could be transported to other f i e l d h o sp itals.',
   'transported to other f i e l d h o sp itals.', 'later', 'NPS, Historic Structures Report, McPherson Farm, ch. VII', 'PDF page 83, printed p. 81', 'p. 81', 'No date. Context only.')
# ---- H-13
ev('CLIERR-ADD', 'web/nps/NPS-CLI-ERR/NPS-CLI-ERR.txt', 'It was used for temporary hospital purposes after the evacuation of the Confederate army on July 5.', '(NR 2004, Sec.7: 11)', 'later',
   'NPS, Cultural Landscapes Inventory, Emmitsburg Road Ridge Battlefield (quoting the National Register nomination, 2004, Sec. 7 p. 11): Abraham (Catherine) Trostle Farm House', 'Inventory page 76 of 117 (PDF page 82)', 'CLI p. 76 of 117',
   'Names the Abraham Trostle farmhouse, not the John Trostle house east of Rock Creek (VI Corps). A day printed without an hour.')
ev('CLIERR-CLOSE', 'web/nps/NPS-CLI-ERR/NPS-CLI-ERR.txt', 'Although the house was used for hospital purposes at the close of the battle,', '(CLR draft 2000: 68-69)', 'later',
   'NPS, Cultural Landscapes Inventory, Emmitsburg Road Ridge Battlefield (quoting CLR draft 2000)', 'Inventory, Landscape and the Battle', 'CLI (page not recovered)', 'No day: "at the close of the battle". Kept as an alternative reading of the opening.')
ev('CLIERR-CONTROL', 'web/nps/NPS-CLI-ERR/NPS-CLI-ERR.txt', 'Confederates controlled the Trostle farmstead through the evening of July 3.', '(RoT 2018: 363)', 'later',
   'NPS, Cultural Landscapes Inventory, Emmitsburg Road Ridge Battlefield (quoting the Record of Treatment 2018)', 'Inventory, Significance', 'CLI (page not recovered)', 'Bounds the Union opening of the farmstead from below.')
ev('DUNCAN-9-VI', 'conflicts/C-044/duncan_cu31924030749588_djvu.txt', 'The hospitals were established together near the house of John Trostle on the eastern side of Rock Creek', 'They are said to have cared for about 300 wounded.', 'later',
   'Duncan, The Medical Department of the United States Army in the Civil War (1910-1914), "The Greatest Battle of the War - Gettysburg", Sixth Corps', 'Sixth Corps paragraph', 'p. 9 (running head)',
   'John Trostle east of Rock Creek is not the Abraham Trostle farm on Plum Run (H-13); the record H-13 conflates them in its location note (EG-0270: Trostle house identity).')
# ---- H-14
ev('MSH-657', 'medical/MSHWR-P2V2-1876/medicalsurgical22barnrich_djvu.txt', 'received a shot fracture of the pelvis at Gettysburg, July, 1863. He was admitted to a field hospital of the Sixth Corps on the 4th, and on the 26th was transferred to Baltimore, to Patterson Park Hospital.',
   'to Patterson Park Hospital.', 'official', 'Medical and Surgical History, Part II vol. II, 1876 issue, Case 657 (Private C. Daly, Co. A, 62d New York)', 'Case 657 (wounds of the pelvis)', 'page not recovered',
   'The 1877 second issue prints the same case ("July 3, 1833", OCR for 1863). "On the 4th" is the 4th of the month of the wound (July).')
ev('MSH-WRIGHT', 'medical/MSHWR-P1V2-1870-ALT/medicalsurgical12barnrich_djvu.txt', 'He was received into the Sixth Army Corps hospital soon after he was wounded.', 'he was admitted to Camp Letterman Hospital, Gettysburg,', 'official',
   'Medical and Surgical History, Part I vol. II (Surgical), 1870, Case 3 (First Lieutenant William P. Wright, 1st New York Independent Battery, wounded 3 July 1863)', 'Case 3, chest wounds', 'page not recovered',
   '"July 3d, 1863" is the date of the wound; "On August 5th" (the clause before the end anchor) is the day of admission to Camp Letterman.')
# ---- H-15
ev('MSH-970', 'medical/MSHWR-P2V2-1877-2NDISSUE/medicalsurgicalh22unit_djvu.txt', 'The patient was placed in the Twelfth Corps Hospital. Surgeon H. E. Goodman, 28th Pennsylvania, reported that the', 'This patient died July 18, 1863.', 'official',
   'Medical and Surgical History, Part II vol. II, 1877 second issue, Case 970 (Private E. Ryan, 137th New York, wounded 2 July 1863)', 'Case 970', 'p. 331',
   'Surgeon Goodman is the Twelfth Corps hospital surgeon in charge (Douglas; Bragdon). The death place is implied by the report of the hospital surgeon.')
ev('MSH-37', 'medical/MSHWR-P2V2-1877-2NDISSUE/medicalsurgicalh22unit_djvu.txt', 'and was sent to the Twelfth Corps Hospital. Gangrene supervened.', 'the patient died on July 18, 1863.', 'official',
   'Medical and Surgical History, Part II vol. II, 1877 second issue, Case 37 (Sergeant W. Blunt, 3d Massachusetts, wounded 3 July 1863)', 'Case 37', 'p. 10', '')
ev('MSH-1901', 'medical/MSHWR-P2V2-1877-2NDISSUE/medicalsurgicalh22unit_djvu.txt', 'was wounded at Gettys¬ burg, July 3, 1863, and admitted to a Twelfth Corps field hospital',
   'transferred to Letterman Hospital, Gettysburg,', 'official', 'Medical and Surgical History, Part II vol. II, 1877 second issue, Case 1901 (Private John Vandyke, 107th New York)', 'Case 1901', 'pp. 951-952',
   'The day "July 23d" is printed in the clause before the end anchor. Reading the transfer as leaving the Twelfth Corps hospital is a stated reading.')
ev('SOUDER-62', 'medical/SOUDER-LEAVES-1864/leavesfrombattle00soud_djvu.txt', 'The Third and Fifth Corps are being brought into the General Hospital, which is near the railroad. The Twelfth Corps is entirely removed ; the Eleventh nearly so.',
   'the Eleventh nearly so.', 'participant', 'Emily B. Souder, Leaves from the Battle-field of Gettysburg (1864), letter of Gettysburg, July 27, 1863, Wednesday evening', 'letter "Gettysburg, July 27, 1863. Wednesday evening." (pp. 61-63)', 'p. 62',
   'The noun is elided ("The Twelfth Corps is entirely removed"); the essay of Atkinson (NPS 2010) quotes it in the account of the hospitals moved to the General Hospital. Reading it as the Twelfth Corps hospital is a stated reading.')
ev('SOUDER-61-DATE', 'medical/SOUDER-LEAVES-1864/leavesfrombattle00soud_djvu.txt', 'Gettysburg, July 27, 1863. Wednesday evening.', 'Wednesday evening.', 'participant',
   'Souder, Leaves from the Battle-field of Gettysburg (1864)', 'letter heading', 'p. 61', 'The date line of the letter that holds SOUDER-62.')
ev('SOUDER-61-CHURCHES', 'medical/SOUDER-LEAVES-1864/leavesfrombattle00soud_djvu.txt', 'The sick have been removed from several of the churches', 'several of the churches', 'participant',
   'Souder, Leaves from the Battle-field of Gettysburg (1864), letter of 27 July 1863', 'letter of 27 July', 'p. 61', 'Churches are not named. Context for H-22.')
ev('SOUDER-61-SECOND', 'medical/SOUDER-LEAVES-1864/leavesfrombattle00soud_djvu.txt', 'the Second Corps is being moved to the General Hospital with all convenient despatch.', 'could not be moved for two weeks.', 'participant',
   'Souder, Leaves from the Battle-field of Gettysburg (1864), letter of 27 July 1863', 'letter of 27 July', 'p. 61', 'Context for H-17: the Second Corps hospital was still being emptied on 27 July, about a hundred men "could not be moved for two weeks".')
ev('BRAGDON-526', 'ws9/prior/ME-GB-1898__maineatgettysbu01commgoog_djvu.txt', 'On the morning of July 4th I reported with thirty-eight men, all glad for a change, at the field hospital of the Twelfth corps',
   'Surgeon H. Ernest Goodman, 28th Penn., in charge.', 'participant', 'Maine at Gettysburg (1898), Sergeant Edward P. M. Bragdon, 10th Maine Battalion, on the hospital detail', 'Tenth Maine Battalion chapter', 'p. 526',
   'Gives 4 July as a day on which the Twelfth Corps hospital was in use.')
ev('BRAGDON-527', 'ws9/prior/ME-GB-1898__maineatgettysbu01commgoog_djvu.txt', 'In about four weeks all our work was done and the Twelfth corps hospital was no more.', 'was no more.', 'participant',
   'Maine at Gettysburg (1898), Bragdon', 'Tenth Maine Battalion chapter, running head "TENTH MAINE BATTALION ENGAGED. 527"', 'p. 527',
   '"About four weeks" from 4 July is a duration (28 days = 1 August) and is kept as a reading only; it differs from SOUDER-62 (removed by 27 July).')
ev('DOUGLAS-24-XII', 'medical/USSC-GETTYSBURG-1863/reportonoperatio00doug_djvu.txt', 'The Twelfth Corps Hospital was under the charge of Dr. Ernest Goodman.', 'around the house of Geo. Bushman.', 'official',
   'Douglas, Report on the operations of the Sanitary Commission at Gettysburg, 15 Aug 1863', 'footnote to the account of the corps hospitals', 'p. 24', 'Site identity: the Twelfth Corps hospital is the Bushman house site (H-15).')
ev('DUNCAN-26-HUMM', 'conflicts/C-044/duncan_cu31924030749588_djvu.txt', 'General Barksdale, of McLaw\'s Confederate Division, who was mortally wounded late that evening, was taken to the house of J. Hummerbach, which was a hospital of the Second Corps.',
   'which was a hospital of the Second Corps.', 'later', 'Duncan, The Medical Department of the United States Army in the Civil War, Second Corps', 'Second Corps paragraph', 'p. 26 (running head 27 follows)',
   '"Hummerbach" is the Hummelbaugh house (H-12). Dates the opening to the evening of 2 July (part of day only). Prints no closing.')
# ---- H-17
ev('DUNCAN-27-II', 'conflicts/C-044/duncan_cu31924030749588_djvu.txt', 'While the hospital remained in this low damp place in the woods there were many deaths daily',
   'The hospital was closed on August Seventh.', 'later', 'Duncan, The Medical Department of the United States Army in the Civil War, Second Corps hospital on the west side of Rock Creek', 'Second Corps paragraph', 'p. 27 (running head 28 follows)',
   'A single later source; no other held text prints this closing. Letterman p. 197 prints "in the Second Corps until July 7" for the medical officers\' attendance (a different claim, and the source of H-11\'s "Jul 7").')
ev('DUNCAN-8-V', 'conflicts/C-044/duncan_cu31924030749588_djvu.txt', 'This hospital was continued in operation until Aug. 2nd.', 'until Aug. 2nd.', 'later',
   'Duncan, The Medical Department of the United States Army in the Civil War, Fifth Corps First Division hospital', 'Fifth Corps paragraph, Billings\' hospital', 'p. 8', 'Context (H-09 already carries "Operated to Aug 2").')
ev('USCC-84-LAST', 'town/USCC-1863/unitedstateschri00unit_djvu.txt', 'About one month after the battle, the last of the corps hospitals out over the fields was broken up', 'near the line of the Hanover Road.', 'participant',
   'United States Christian Commission, Second Annual Report (1863), "The Pennsylvania Invasion"', 'chapter The Pennsylvania Invasion, after the letters of 8-10 Aug 1863', 'p. 84',
   '"About one month after the battle" is a duration, not a day.')
ev('USCC-83-STOEVER', 'town/USCC-1863/unitedstateschri00unit_djvu.txt', 'The hospital arrangements are very much improved. Those in the country have all been consolidated, and the patients are much more comfortable.',
   'much more comfortable.', 'participant', 'USCC Second Annual Report (1863), letter of M. L. Stoever, Pennsylvania College, Gettysburg, 10 Aug 1863', 'letter dated "Pennsylvania Collecb, Gettysbueo, August 10, 1863."', 'p. 83',
   '"Consolidated" is read as ceasing to be separate hospital sites (a stated reading, inferred). The letter date is printed in the OCR as "August 10, 1863".')
ev('USCC-83-DATE', 'town/USCC-1863/unitedstateschri00unit_djvu.txt', 'Pennsylvania Collecb, Gettysbueo, August 10, 1863.', 'August 10, 1863.', 'participant', 'USCC Second Annual Report (1863), letter of M. L. Stoever', 'letter heading', 'p. 83', 'The date line of the letter that holds USCC-83-STOEVER.')
ev('DOUGLAS-23-III', 'medical/USSC-GETTYSBURG-1863/reportonoperatio00doug_djvu.txt', 'The Second Corps Hospital was situated on the banks of Rock Creek', 'Dr. Hildreth was Surgeon in charge.', 'official',
   'Douglas, Report on the operations of the Sanitary Commission at Gettysburg, footnote', 'footnote (II and III Corps hospitals)', 'p. 23', 'Site identity: the corps hospitals on Rock Creek and White Run (H-17).')
# ---- H-22
ev('WENTZ-203', 'town/WENTZ-1926/historyofgettysb00went_djvu.txt', 'On the 9th and 10th of August, just as the Seminary authorities had begun to expect an early evacuation',
   'including about a hundred of the men commanded by Reynolds.', 'later', 'Wentz, History of the Gettysburg Theological Seminary (1926), ch. "During the Battle"', 'section "The Seminary a Hospital"', 'p. 203',
   'Says that on 9-10 August all patients of the Court House and of the Christ (College) Church hospital were added to the Seminary hospital: those two town hospitals held patients until then.')
ev('ATK-105-TOWN', 'medical/NPS-SEM13-ESSAY5/essay5.original.pdf', 'The first week of August found approximately 200 soldiers still held at the seminary, 30 more wounded at the', 'wounded at the “School House” hospital.', 'later',
   'Atkinson, 2010 Gettysburg Seminar essay (NPS)', 'section "Life at Camp Letterman"', 'p. 105', 'A week, not a day. Context.', kind='pdf')
# ---- H-18 lead (not applied)
ev('NYGB-ALMS', 'misc/newyorkatgettysb0001unse_djvu.txt', 'was carried to the Almshouse, where he died that night within the Confederate lines.', 'within the Confederate lines.', 'later',
   'New York at Gettysburg (1900), the death of Lieut. Bayard Wilkeson, 1 July 1863', 'Eleventh Corps first day, Wilkeson', 'page not recovered',
   'The Almshouse (Adams County Poor Farm) held a wounded man on the night of 1 July. Whether the record\'s "Poorhouse Orchard" is the Almshouse hospital is not stated: a lead, not applied.')

# ---- H-04 conflicting First Corps statements (kept as scenarios; they name "a First Corps field hospital", not the White Church site)
ev('MSH-1ST-13', 'medical/MSHWR-P2V2-1877-2NDISSUE/medicalsurgicalh22unit_djvu.txt', 'treated in a field hospital of the First Corps until July 13th', 'West’s Buildings Hospital, Baltimore', 'official',
   'Medical and Surgical History, Part II vol. II, 1877 second issue (a case of the pelvis, wounded at Gettysburg)', 'case in the chapter on wounds of the pelvis', 'page not recovered',
   'A patient, not the hospital: the hospital may have stayed open after he left.')
ev('MSH-633', 'medical/MSHWR-P3V2-1883/MSHWRSurgical3_djvu.txt', 'He remained for two months at the First Corps field hospital', 'was then admitted to Camp Letterman', 'official',
   'Medical and Surgical History, Part II vol. II, Part III vol. II 1883, Case 633 (Private G. Lewis, 19th Indiana, wounded 1 July 1863)', 'Case 633 (excision at the knee)', 'page not recovered',
   'A duration from 1 July (about 1 September); it conflicts with ATK-102-NORRIS and with MSH-1ST-13; kept as a scenario.')
ev('MSH-1ST-AUG24', 'medical/MSHWR-P3V2-1883/MSHWRSurgical3_djvu.txt', 'and admitted to the field hospital of the First Corps. On August 24th he was transferred to Camp Letterman', 'transferred to Camp Letterman', 'official',
   'Medical and Surgical History, Part II vol. II, 1883, a case of the 16th Maine (wounded 2 July 1863)', 'case in the chapter on injuries of the lower extremities', 'page not recovered',
   'The First Corps field hospital named here is not placed (the town hospitals held patients until 9-10 August, WENTZ-203).')
