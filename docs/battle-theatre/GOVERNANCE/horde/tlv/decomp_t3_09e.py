"""T3 series, second lane, table 09e (T3-211 to T3-219): atomic elements of the printed rows (DEC-TLV-ELEMENTS)."""
import decomp_t3_lib
from decomp_lib import R, SEED
from decomp_t3_09a import DOC, INF, X, SUP, PART, CONF, PROC

DUN = 'tmp/library/conflicts/C-044/duncan_cu31924030749588_djvu.txt'
MSH = 'tmp/library/medical/MSHWR-P3V2-1883-2NDISSUE/medicalsurgical32barnrich_djvu.txt'
CEM65 = 'tmp/library/ws9/CEM-INDIANA-1865__soldiersnational00indi_djvu.txt'
CEM74 = 'tmp/library/ws9/CEM-BARTLETT-1874__soldiersnational00bart_djvu.txt'
T4 = 'Tier 4 / secondary: later history by an Army medical officer (1914)'
T4M = 'Tier 4 / secondary: compiled medical and surgical history (1883) quoting hospital records'
T2L = 'Tier 2: letter or report of 1863 or 1864 as printed in the official report of the cemetery'


def dun(r, key, pieces, page):
    return r.cite_file(key, DUN, pieces, 'DUNCAN-1914', 'Louis C. Duncan, The Medical Department of the United States Army in the Civil War (1914)', 'p. %s' % page, 'running heads of the scan ("GREATEST BATTLE—GETTYSBURG. 23", "24 MEDICAL DEPARTMENT IN THE CIVIL WAR"); the page was not read on the page image', author='L. C. Duncan', evidence_class=T4)


def msh(r, key, pieces):
    return r.cite_file(key, MSH, pieces, 'MSHWR-P3V2-1883', 'The Medical and Surgical History of the War of the Rebellion, Part III, vol. II, Surgical History (1883), case histories', None, 'page not found: the case histories of the held scan were not matched to a printed page', evidence_class=T4M)


def cem(r, key, path, sid, work, pieces, page, basis):
    return r.cite_file(key, path, pieces, sid, work, page, basis, evidence_class=T2L)


def T3_211():
    r = R('T3-211', tags='ABT-CL; W-CL; CWN-CL; CWMED-CL; NPS-ESSAY')
    dun(r, 'open', ['It was opened on July 22nd and not closed until November 20, 1863'], 23)
    dun(r, 'tents', ['It was made up of more than 400 hospital tents, in six double rows, ten feet apart'], 23)
    dun(r, 'per', ['Each tent held from eight to ten patients'], 23)
    dun(r, 'loc', ['the great evacuation hospital was located east of the town, alongside the York Pike, in the edge of a wood still known as Hospital Wood'], 23)
    dun(r, 'rod', ['It was located within thirty rods of the railway'], 23)
    dun(r, 'cham', ['Cyrus N. Chamberlain, U. S. V.,'], 23)
    dun(r, 'comm', ['The station was continued until all the transportable wounded had been removed and the Letterman Hospital established. A station was then fitted up at that point'], 27)
    msh(r, 'j23', ['Private S. Waisner, Co. E, 28th North Carolina, was wTounded and captured at Gettysburg, July 3, 1863, and entered Camp Letterman on July 23d. Surgeon H. Janes, U. S. V., reported'])
    msh(r, 'j24', ['He was treated at a Fifth Corps field hospital until July 24th, when he was admitted to Camp Letterman. Surgeon H. Janes, U. S. V., reported'])
    r.cite_re('janes14', 3, r"Have selected a fine site for the camp\. Am anxiously awaiting the tents")
    r.cite_re('janes_sig', 3, r"Henry Janes, Surgeon, in charge of the hospitals|HENRY JANES, S\w+ in Charge")
    s_w = r.look_lib('about 80 acres of the farm of George Wolf on the York Pike', r"Wolf.{0,200}(farm|acres).{0,300}(Letterman|general hospital)|(Letterman|general hospital).{0,300}Wolf.{0,100}(farm|acres)|(eighty|80)\s+acres.{0,200}(hospital|camp)", read="read the hits: the Slyder guide's map lettering 'Wolf Hill', and the 80 acres of the Spangler farm (a newsletter of the park); no held text puts Camp Letterman on 80 acres of George Wolf's farm")
    s_n = r.look_lib('about 40 women nurses at Camp Letterman', r"(forty|40)\s+(women|nurses|ladies).{0,200}(hospital|camp|letterman)", read="read the 4 hits: a ladies' relief society (Moore, 1867) and the forty women at Satterlee Hospital in Philadelphia (Barton); none is Camp Letterman")
    s_20 = r.look_lib('Camp Letterman opening on Jul 20 (American Battlefield Trust) or Jul 22 (Wikipedia, Civil War News)', r"Camp\s+Letterman.{0,200}(opened|opening|established).{0,100}(July\s+2[0-2]|20th|22d|22nd)", read=None)
    r.el('time', 'Jul 20 or 22', "Duncan (1914): the hospital was opened on July 22nd; the case histories of 1883: a patient entered Camp Letterman on July 23d and another was admitted on July 24th; Janes of Jul 14: the site selected, the tents awaited", INF, CONF, ['d_open', 'd_j23', 'd_j24', 'd_janes14'], scenario=['A', 'B'], search=[s_20], note="July 22 in Duncan; no held text gives July 20 (the National Park Service ranger page and the Trust page are not held); the earliest dated admissions read are Jul 23 and Jul 24; no default chosen")
    r.el('place', 'Camp Letterman, ~80 | acres of George Wolf’s | farm on the York Pike', "Duncan: east of the town, alongside the York Pike, in the edge of a wood, within thirty rods of the railway; the 80 acres and the name of Wolf are in no held text", INF, PART, ['d_loc', 'd_rod'], search=[s_w], note='the York Pike and the railway are stated; the acreage and the owner are not')
    r.el('unit', 'Dr. Henry Janes; US', "Janes signs as surgeon in charge of the hospitals at Gettysburg (Jul 9 and Jul 14, 1863) and recorded patients at Camp Letterman (case histories of 1883); Duncan: Cyrus N. Chamberlain, medical director of the Fourth Corps, commanded the Letterman Hospital during the greater part of its existence", DOC, PART, ['d_janes14', 'd_janes_sig', 'd_j23'], note="Janes in charge in July and August is documented; Duncan has Chamberlain in command for most of the camp's life")
    r.el('unit', 'Sanitary and Christian | Commissions;', "Duncan: the Commission fitted up a station at the Letterman Hospital once it was established", INF, PART, ['d_comm'], note='the passage names the Commission; the Christian Commission is not named in it')
    r.gap('unit', 'about 40 | women nurses', 'About 40 women nurses', search=[s_n], tier=INF)
    r.el('action', 'Camp Letterman opens: | Jul 20 (ABT-CL; over 400 | tents, 12 per tent) or Jul | 22 (W-CL; CWN-CL);', "Duncan: opened on July 22nd; more than 400 hospital tents, in six double rows; each tent held from eight to ten patients (not 12)", INF, CONF, ['d_open', 'd_tents', 'd_per'], scenario=['A', 'B'], note="July 22 and 400+ tents agree with one reading of the row; 12 per tent does not (Duncan: eight to ten); no default chosen")
    r.el('action', 'construction Jul 10-22 (CWMED-CL);', "Janes of Jul 14: still awaiting the tents; Duncan: opened Jul 22", INF, CONF, ['d_janes14', 'd_open'], note='the building from Jul 10 is not supported by Janes of Jul 14')
    r.gap('action', 'NPS: ~500', 'About 500 tents (the National Park Service essay)', search=[s_20], tier=INF, note="the essay is not held; Duncan has more than 400")
    r.el('action', 'tents, patients moved in Jul 22-27.', "The case histories of 1883: patients entered Camp Letterman on July 23 and 24 (Fifth Corps field hospital to July 24); Duncan: by August 1st practically all the remaining wounded had been transferred", INF, PART, ['d_j23', 'd_j24'], note='the move began by Jul 23 and 24; the end on Jul 27 is not stated by a held text')
    r.el('plan note', 'Opening-date conflict Jul | 20 vs 22; tent count 400+ | vs ~500.', 'The plan carries an opening-date conflict (Jul 20 against Jul 22) and a tent count of 400+ against about 500: Duncan has July 22 and more than 400 tents', INF, CONF, ['d_open', 'd_tents'], scenario=['A', 'B'], note='carried; no default')
    return r


def T3_212():
    r = R('T3-212', tags='NPS-ESSAY')
    r.cite_re('cuy', 1, r"Up to the .{1,4} instant \(the day I left Gettysburg\), 15,875 of the wounded had been sent away, and since that time 250 more have been forwarded, amounting in all to 16,125, leaving still at Gettys.{0,3}burg about 3,500")
    r.cite_re('janes14', 3, r"Five thousand eight hundred Union and 1,500 Confederates have been sent from here, besides 4,000 supposed to have gone from Lit.{0,3}tlestown and Westminster")
    r.cite_re('janes9', 3, r"I have sent away from this place 3,500 slightly wounded")
    s_11 = r.look('11,425 wounded sent away by rail by Jul 22', r"11,?425", read="no hit in the held library")
    r.el('time', 'Jul 22-24', "Cuyler: up to the day he left Gettysburg 15,875 had been sent away; the day is a damaged figure in the scan ('the 35th instant'); Janes, Jul 14: 5,800 Union and 1,500 Confederates sent", DOC, PART, ['d_cuy', 'd_janes14'], note="the day of Cuyler's total is not readable (the 23rd to the 25th are possible readings of '35th'); not a reading chosen")
    r.el('place', 'Gettysburg rail depot', "Cuyler: the wounded sent away from Gettysburg; Janes: sent from Gettysburg, others from Littlestown and Westminster", DOC, SUP, ['d_cuy', 'd_janes14'])
    r.el('unit', 'Medical Dept', 'Cuyler (medical inspector) and Janes (surgeon in charge) report to the Medical Department', DOC, SUP, ['d_cuy', 'd_janes14'])
    r.el('action', '11,425 wounded | evacuated by rail by Jul | 22;', "Janes on Jul 14: 5,800 Union and 1,500 Confederates sent from Gettysburg, besides 4,000 supposed from Littlestown and Westminster; no figure of 11,425 by Jul 22 is in a held text", DOC, PART, ['d_janes14'], search=[s_11], note="no value for Jul 22; 7,300 from Gettysburg by Jul 14 (Janes)")
    r.el('action', '16,125 by Jul 24.', "Cuyler: 15,875 of the wounded had been sent away up to the day he left Gettysburg, 250 more since, in all 16,125, leaving about 3,500", DOC, PART, ['d_cuy'], note="the figure 16,125 is stated; its day is damaged in the scan, so Jul 24 is not confirmed")
    return r


def T3_213():
    r = R('T3-213', tags='CWMED-CL; CWN-CL; | ABT-CL')
    dun(r, 'tents', ['It was made up of more than 400 hospital tents, in six double rows, ten feet apart'], 23)
    dun(r, 'wells', ['The tents were supplied with water from wells, were heated with Sibley stoves'], 23)
    r.cite_re('l106', 1, r"One hundred and six medical officers were left behind when the army left", expect='R016')
    msh(r, 'museum', ['The bones of the knee joints of the amputated limbs were contributed to the Museum by Dr. Howard, and constitute specimens 1383 and 1384 of the Surgical Section'])
    s_l = r.look_lib('a dead house, an embalming tent, a cookhouse and a warehouse tent at Camp Letterman', r"(dead.?house|embalming|cook.?house|warehouse\s+tent).{0,200}Letterman|Letterman.{0,200}(dead.?house|embalming|cook.?house|warehouse\s+tent)", read=None)
    s_b = r.look_lib('amputated limbs buried in barrels at Camp Letterman and sent to the Army Medical Museum', r"amputated\s+limbs.{0,200}(barrel)|(barrel).{0,200}(amputated|limbs).{0,200}(museum)", read=None)
    s_17 = r.look_lib('about 17 deaths a day at Camp Letterman recalled in October; a cemetery of about 1,200 graves', r"(17|seventeen)\s+(deaths|died)\s+(a|per|each|every)\s+day|Letterman.{0,300}1,?200\s+graves", read="read the 1 hit earlier for '1,200 graves': the plots of the state lots of the National Cemetery (a cultural landscape report), not the graves of Camp Letterman; no held text gives 17 deaths a day")
    s_v = r.look_lib('about 400 volunteers at Camp Letterman', r"(400|four hundred)\s+(volunteers|nurses|attendants).{0,200}(Letterman|Gettysburg)", read=None)
    r.el('time', 'Jul 22+', 'Duncan: the hospital opened on July 22nd (T3-211)', INF, PART, ['d_tents'], note="the plus sign is the plan's; the opening is carried in T3-211")
    r.el('place', 'Camp Letterman layout', "Duncan: more than 400 hospital tents in six double rows ten feet apart, supplied with water from wells, heated with Sibley stoves, ditch latrines at some distance", INF, PART, ['d_tents', 'd_wells'], note='the plan of the camp (dead house, cookhouse) is not described')
    r.el('unit', 'Medical staff', "Letterman: 106 medical officers were left behind when the army left Gettysburg", DOC, PART, ['d_l106'], note="the staff of the camp is not listed")
    r.gap('action', 'Dead house, embalming | tent, cookhouse, | warehouse tent and | cemetery of ~1,200 | graves;', 'A dead house, an embalming tent, a cookhouse, a warehouse tent and a cemetery of about 1,200 graves', search=[s_l, s_17], tier=INF)
    r.el('action', 'amputated limbs buried in barrels and later | sent to the Army Medical Museum;', "The case histories of 1883: the bones of the knee joints of the amputated limbs of a patient who died at Camp Letterman on Aug 2 were contributed to the Army Medical Museum (specimens 1383 and 1384); burial in barrels is in no held text", INF, PART, ['d_museum'], search=[s_b], note='specimens reached the Museum; the barrels are not stated')
    r.el('action', 'over 400 tents ten feet apart;', "Duncan: more than 400 hospital tents, in six double rows, ten feet apart", INF, SUP, ['d_tents'])
    r.gap('action', 'about 17 | deaths per day recalled in | October;', 'About 17 deaths a day recalled in October', search=[s_17], tier=INF)
    r.el('action', 'Dr. Letterman | leaves ~100 surgeons;', 'Letterman: one hundred and six medical officers were left behind when the army left', DOC, SUP, ['d_l106'])
    r.gap('action', 'roughly 400 volunteers.', 'Roughly 400 volunteers', search=[s_v], tier=INF)
    return r


def T3_214():
    r = R('T3-214', tags='W-RET')
    r.cite_re('m23', 1, r"At daylight this morning, the Third Corps entered Manassas Gap, and, advancing beyond the crest, has been skirmishing with and driving back the enemy", expect='R006')
    r.cite_re('m23h', 1, r"Headquarters at Linden, crest of Manassas Gap, July 23, 1863", expect='R006')
    r.cite_re('m24', 1, r"on advancing this morning at daylight, the enemy had again disappeared, declining battle, and though an immediate advance was made and Front Royal occupied", expect='R006')
    r.cite_re('fr1', 1, r"The First Division, under Brigadier-General Ward, arrived at Linden Station, in the Gap, at 11 p\. m\.", expect='R134')
    r.cite_re('fr2', 1, r"The Second and Third Divisions pushed forward at early daylight on the 23d, the head of column arriving at Linden about 9 a\. m\.", expect='R134')
    r.cite_re('frc', 1, r"With these and General Morris. brigade, and the three batteries of artillery.{0,3} I joined the Third Corps, and assumed command on July 9", expect='R134')
    r.el('time', 'Jul 23-24', "Meade, Jul 23, 10 p. m.: at daylight this morning the Third Corps entered Manassas Gap; Meade, Jul 24, 8 p. m.: on advancing this morning at daylight an immediate advance was made and Front Royal occupied", DOC, SUP, ['d_m23', 'd_m24'])
    r.el('place', 'Manassas Gap, Front | Royal', 'Meade: Manassas Gap (headquarters at Linden, crest of Manassas Gap) and Front Royal', DOC, SUP, ['d_m23h', 'd_m24'])
    r.el('unit', 'French’s III Corps', "French: he joined the Third Corps and assumed command on July 9; the Third Corps entered Manassas Gap (Meade)", DOC, SUP, ['d_frc', 'd_m23'])
    r.el('action', 'Attack at dawn Jul 23;', "Meade: at daylight the Third Corps entered Manassas Gap and was skirmishing with and driving back the enemy; French: Ward's division took the Gap at 11 p. m. of Jul 22, the Second and Third Divisions pushed forward at early daylight, the head of column arriving at Linden about 9 a. m., and the advance of the whole force followed", DOC, CONF, ['d_m23', 'd_fr1', 'd_fr2'], note="dawn (Meade, the row) against the main attack after 9 a. m. (French, the head of the column at Linden); the record's scenario list holds no value for this; no default chosen")
    r.el('action', 'occupies Front Royal Jul | 24.', "Meade, Jul 24, 8 p. m. (a dispatch of its own): on advancing this morning at daylight the enemy had disappeared and an immediate advance was made and Front Royal occupied", DOC, SUP, ['d_m24'], note="the occupation is in the next dispatch of the army (headed July 24, 1863, 8 p. m. in the scan, with a damaged heading), after a dispatch of its own that begins 'I last night telegraphed you'; it is not in the dispatch of Jul 23, 10 p. m.: the record's unresolved reading is resolved by the text of the two dispatches")
    return r


def T3_215():
    r = R('T3-215', tags='W-GNC')
    cem(r, 'w74', CEM74, 'CEM-BARTLETT-1874', "Origin and History of the Soldiers' National Cemetery at Gettysburg, in Bartlett, The Soldiers' National Cemetery (1874): the letter of David Wills to Governor Curtin", ['Gettysburg, July 24', 'To His Excellenct A. G. Curtin, Governor. Dear Sir, — Mr. Se3-moiir is here on behalf of his brother, the Governor of New York, to look after the wounded, etc., on the battle field, and I have suggested to him, and also the Rev. Mr. Cross, of Baltimore, and others, the propriety and aetual necessity of the purchase of a common burial ground for the dead'], 'p. 1', 'the first page of the chapter "ORIGIN AND HISTORY" of the held scan (the page number was not read on the page image)')
    cem(r, 'w65', CEM65, 'CEM-INDIANA-1865', "Report of the Indiana commissioner on the Soldiers' National Cemetery, Gettysburg (1865)", ['Mr. Wills submitted the proposition and plan for this purpose by letter, July 24th, 1863, to His Excellency, Governor Curtin'], 'p. 3', 'the text of the report near its opening (the page number was not read on the page image)')
    r.el('time', 'Jul 24', "Wills's letter to Governor Curtin is headed Gettysburg, July 24 (1863) in the history of 1874, and the report of 1865 says Mr. Wills submitted the proposition by letter, July 24th, 1863", DOC, SUP, ['d_w74', 'd_w65'], note="the history of 1874 introduces the letter with 'on the twenty-first of the same month' and heads it July 24: the heading and the 1865 report agree on July 24")
    r.el('place', 'Gettysburg', "The letter is headed Gettysburg", DOC, SUP, ['d_w74'])
    r.el('unit', 'David Wills', "David Wills, a citizen of Gettysburg, wrote to Governor Curtin", DOC, SUP, ['d_w74', 'd_w65'])
    r.el('action', 'Recommends a state | cemetery.', "Wills: he suggested the propriety and actual necessity of the purchase of a common burial ground for the dead; he named the elevated ground on the Baltimore turnpike opposite the Cemetery and referred the matter to the Governor", DOC, SUP, ['d_w74', 'd_w65'], note="the letter asks for a purchase of a burial ground (by the State); the words 'state cemetery' are the plan's")
    return r


def T3_216():
    r = R('T3-216', tags='W-PENNHALL')
    r.cite_file('pc', 'tmp/library/town/PACOLLEGE-BOOK-1882/pennsylvaniacoll01gett_djvu.txt', ['The College was filled with the wounded and those waiting on them — probably not less than 500', 'For four weeks after the defeat and repulse of the enemy, the building was kept thus by the Government as a hospital'], 'PACOLLEGE-BOOK-1882', 'Pennsylvania College, Gettysburg, history of the College (1882)', None, 'page not found: the printed page was not matched in the held scan', evidence_class='Tier 4 / secondary: college history of 1882')
    s_j = r.look_lib('Pennsylvania Hall hospital use ending on Jul 29 and about 700 casualties', r"Pennsylvania\s+Hall.{0,300}(hospital).{0,300}(July\s+29|700)|(July\s+29).{0,300}(Pennsylvania\s+Hall|college)", read='read the 4 hits (2 files): a society-history sentence dated July 29, 1831 and a biography of a man born July 29, 1817; none dates the end of the hospital use')
    r.el('time', 'Jul 29', "The college history of 1882: for four weeks after the repulse of the enemy the building was kept as a hospital by the Government (that is, into the first days of August)", INF, PART, ['d_pc'], search=[s_j], note="four weeks from Jul 3 is about Jul 31; Jul 29 is not stated")
    r.el('place', 'Pennsylvania Hall', "The college building (the history does not name Pennsylvania Hall in the passage)", INF, PART, ['d_pc'])
    r.el('unit', 'Hospital', "The history: the building was used as a hospital by the enemy after the first day and then by the Government", INF, SUP, ['d_pc'])
    r.el('action', 'Hospital use of the college | building ends (about 700 | casualties).', "The college history: the College was filled with the wounded and those waiting on them, probably not less than 500; for four weeks the building was kept as a hospital by the Government", INF, CONF, ['d_pc'], search=[s_j], note="about 700 (row) against not less than 500 (the history); the end is four weeks after the fight, not a day")
    return r


def T3_217():
    r = R('T3-217', tags='HMDB-17931; HMDB- 17934; NPS-ESSAY; CWN- CL')
    dun(r, 'aug1', ['By August 1st practically all the remaining wounded had been transferred to it, or to the Seminary'], 23)
    dun(r, 'aug30', ['On August 30th there were 1,600 patients and on October 18th there were but 326 remaining, of whom 160 were still considered untransportable'], 23)
    dun(r, 'closed', ['The field hospitals of divisions and corps were gradually closed during July and their remaining wounded collected in one large tent hospital'], 23)
    msh(r, 'j24', ['He was treated at a Fifth Corps field hospital until July 24th, when he was admitted to Camp Letterman'])
    s_s = r.look_lib('the Spangler farm hospital closed on Aug 6 and the V Corps hospital on Aug 2', r"(Spangler).{0,300}(hospital).{0,300}(August\s+[2-6]|Aug\.?\s+[2-6])|(Fifth|V)\s+Corps.{0,100}hospital.{0,200}(August\s+2|Aug\.?\s+2)", read=None)
    s_c = r.look_lib('1,772 patients and about 400 staff at Camp Letterman on Aug 10, or over 4,000', r"1,772\s+(patients|sick|wounded|men)|(patients|wounded|sick).{0,150}1,772|(over|more than)\s+4,000.{0,200}Letterman|Letterman.{0,200}(over|more than)\s+4,000", read=None)
    r.el('time', 'Aug 2 / Aug 6', "Duncan: the field hospitals of divisions and corps were gradually closed during July; by August 1st practically all the remaining wounded had been transferred to Camp Letterman or the Seminary; a case history of 1883: a Fifth Corps field hospital was still in use on July 24", INF, PART, ['d_aug1', 'd_closed', 'd_j24'], search=[s_s], note='the days Aug 2 and Aug 6 are not stated')
    r.el('place', 'V Corps and III Corps | hospitals', 'The V Corps field hospital (a case history of 1883: Fifth Corps field hospital to July 24)', INF, PART, ['d_j24'])
    r.el('unit', 'Medical Dept', 'Duncan: the Medical Department collected the remaining wounded in one tent hospital', INF, SUP, ['d_closed'])
    r.el('action', 'V Corps hospital closes | Aug 2; III Corps about Aug | 6; Spangler wounded gone by August (Spangler | hospital Aug 6);', "Duncan: the corps hospitals were gradually closed in July and by August 1st practically all the remaining wounded were transferred; the V Corps hospital was in use on Jul 24; no day of Aug 2 or Aug 6 is stated for any hospital", INF, PART, ['d_aug1', 'd_closed', 'd_j24'], search=[s_s])
    r.el('action', 'Camp Letterman Aug 10: | 1,772 patients and ~400 staff | (NPS essay) vs over 4,000 (CWN- | CL).', "Duncan: on August 30th there were 1,600 patients and on October 18th 326; no census of Aug 10 (1,772 or over 4,000) is in a held text", INF, CONF, ['d_aug30'], search=[s_c], note='1,600 on Aug 30 (Duncan) is a figure of another day; the two values of the row are carried, none chosen')
    r.el('plan note', 'Census conflict.', 'The plan marks a census conflict; the figures of Duncan are of Aug 30 and Oct 18', INF, CONF, ['d_aug30'])
    return r


def T3_218():
    r = R('T3-218', tags='W-GNC; W-BG; CWMED-CL; ABT-CL; W-CL')
    dun(r, 'closed', ['It was opened on July 22nd and not closed until November 20, 1863'], 23)
    cem(r, 'seventeen', CEM65, 'CEM-INDIANA-1865', "Report of the Indiana commissioner on the Soldiers' National Cemetery, Gettysburg (1865)", ['Seventeen acres of land on Cemetery Hill, at the apex of the triangular line of battle of the Union army, were purchased by Pennsylvania for this purpose'], 'p. 5', 'the text of the report (the page number was not read on the page image)')
    cem(r, 'saund', CEM65, 'CEM-INDIANA-1865', "Report of the Indiana commissioner on the Soldiers' National Cemetery, Gettysburg (1865): Wills's letter to the commissioners", ['The Government also, on my application, sent Mr. W. M. Saunders here, who is one of the best landscape gardeners in the country, to design and plat the grounds'], 'p. 3', 'the text of the report (the page number was not read on the page image)')
    cem(r, 'weav', CEM65, 'CEM-INDIANA-1865', "Report of Samuel Weaver, superintendent of the exhuming, Gettysburg, March 19, 1864, in the report of the Indiana commissioner (1865)", ['The eont-actor commenced the work of exhuming on Tuesday, the 27th of October, last, and finished yesterday'], 'p. 28', 'the running head of the page after the passage ("28"); the page was not read on the page image')
    cem(r, 'weav2', CEM65, 'CEM-INDIANA-1865', "Report of Samuel Weaver, Gettysburg, March 19, 1864", ['thirty-three hundred and fifty-four, (3,354,) and to those add the number of Massachusetts soldiers taken up by the authorities of the city of Boston, by speci:il contract, amounting to one hundred and fifty-eight, (158,) makes the number of removals thirty-five hundred and twelve (3 512) bodies'], 'p. 28', 'the running head of the page ("28"); the page was not read on the page image')
    cem(r, 'tot', CEM65, 'CEM-INDIANA-1865', "Table of interments in the report of the Indiana commissioner (1865)", ['Unknown — North, 411 Unknown — South, 425 " Inner Circle, 143 Total, 3,512'], 'p. 33', 'the text of the table (the page number was not read on the page image)')
    r.cite_file('buck', 'tmp/library/conflicts/C-044/bucklin_inhospitalcampwo00buck_djvu.txt', ['Camp Letterman, Gettysburg, Pa., Nov. 8th, 1863. This will certify that the bearer, Miss S. E. Bucklin, has been on duty in this hospital in the capacity of nurse'], 'BUCKLIN-1869', 'Sophronia E. Bucklin, In Hospital and Camp (1869), certificate of W. M. Welch, A. A. Surgeon, Camp Letterman, Nov. 8, 1863', 'p. 7', 'running head "MISS BUCKLINS OFFICIAL PAPERS. 7" before the certificate; the page was not read on the page image', evidence_class='Tier 4 / secondary: book of 1869 printing certificates of 1863')
    r.cite_file('adhi', 'tmp/library/web/nps/NPS-ADHI/NPS-ADHI.txt', ['the Evergreen Cemetery Association reluctantly agreed on August 14 to sell Wills twelve acres of the Cemetery Hill lands adjoining the civilian cemetery', 'A day or two later Wills bought an additional five acres'], 'NPS-ADHI', 'National Park Service, historic study of the Cemetery Hill lands (text after the page marker "=== PAGE 22 ===")', 'p. 22', 'the text after the page marker "=== PAGE 22 ===" of the held copy', evidence_class='Tier 4 / secondary: National Park Service study citing the letters of Aug 14, 1863')
    r.cite_file('w3564', 'tmp/library/ws9/CEM-REPORT-1867__revisedreportmad00penn_djvu.txt', ['The total number buried in the Cemetery, is thirty-five hundred and sixty-four (3,564.)'], 'CEM-REPORT-1867', "Report of David Wills, agent of Governor Curtin, in the revised report of the Soldiers' National Cemetery (1867)", 'p. 8', 'the running head "SOLDIERS NATIONAL CEMETERY. 9" after the passage; the page was not read on the page image', evidence_class=T2L)
    s_a = r.look_lib('Wills buying 17 acres on Aug 14 and Saunders contacted on Aug 21', r"(August|Aug\.?)\s+(14|21).{0,300}(Wills|Saunders|cemetery)|(Wills|Saunders).{0,300}(August|Aug\.?)\s+(14|21)", read="read the 10 hits (7 files): rosters (burials in other cemeteries), a county history, and the National Park Service study: the Evergreen Cemetery Association agreed on Aug 14 to sell Wills twelve acres and a day or two later Wills bought five acres more (cited); no hit gives Aug 21 for Saunders")
    s_l = r.look_lib("Lincoln's Address of 271 words", r"(two hundred and seventy-one|271)\s+words", read="no hit in the held library")
    s_w = r.look_lib('Wills 3,564 Union bodies against Weaver 3,512', r"3,?564", read="read the 25 hits: catalogue numbers of specimens and page numbers of the medical histories; and two cemetery texts: Wills's report (the total number buried in the Cemetery, 3,564) and the history of 1874 (3,564 interred); the first is cited")
    s_n = r.look_lib('1,188 interred by Nov 24 (582 unknown) and posts of the Sanitary and Christian Commissions closing Nov 10', r"1,?188.{0,200}(interred|buried)|(Sanitary|Christian)\s+Commission.{0,300}(clos|abandon|withdr).{0,100}(November|Nov\.?)\s+10", read=None)
    r.el('time', 'Aug 14 - Nov 20 (tail)', "Duncan: Camp Letterman not closed until November 20, 1863; Weaver: the exhuming commenced on Tuesday the 27th of October and was finished on Mar 18, 1864 (the report is of Mar 19)", INF, PART, ['d_closed', 'd_weav'])
    r.el('place', 'Gettysburg', 'Duncan: Camp Letterman near the York Pike; the cemetery on Cemetery Hill', INF, SUP, ['d_closed', 'd_seventeen'])
    r.el('unit', 'David Wills for | Gov. Curtin; William | Saunders; Samuel Weaver', "The report of 1865: Wills, who acted for Governor Curtin; the Government sent Mr. W. M. Saunders to design and plat the grounds; Samuel Weaver, superintendent of the exhuming", DOC, SUP, ['d_saund', 'd_weav'])
    r.el('action', 'Aug 14 Wills buys 17 | acres;', "The report of 1865: about seventeen acres on Cemetery Hill were purchased in five lots; the National Park Service study: on August 14 the Evergreen Cemetery Association agreed to sell Wills twelve acres and a day or two later Wills bought five acres more", INF, PART, ['d_seventeen', 'd_adhi'], search=[s_a], note='12 acres on Aug 14 and 5 a day or two later make 17; the single day of the row is not the whole purchase')
    r.el('action', 'Aug 21 Saunders | contacted;', "The report of 1865: the Government, on Wills's application, sent Mr. W. M. Saunders to design and plat the grounds; the letter is of Oct 1863 and gives no day of the first contact", DOC, PART, ['d_saund'], search=[s_a], note='no Aug 21')
    r.el('action', 'Oct 17/27 first | reinterments / Weaver’s | exhumations begin (to Mar | 18, 1864);', "Weaver, Mar 19, 1864: the contractor commenced the work of exhuming on Tuesday, the 27th of October, and finished yesterday (Mar 18); Wills (Oct 1863): the removals were to begin about the 26th of the month", DOC, CONF, ['d_weav', 'd_saund'], note="Oct 27 (Weaver) is one of the row's two values; Oct 17 is in no held text; carried, no default chosen")
    r.gap('action', 'Nov 10 Sanitary and Christian | Commission posts close;', 'The posts of the Sanitary and Christian Commissions close on Nov 10', search=[s_n], tier=INF)
    r.gap('action', 'Nov 19 | consecration (Lincoln’s | Address of 271 words);', "The consecration of Nov 19 and Lincoln's Address of 271 words", search=[s_l], tier=INF, note="the 1865 report is held; a word count of the Address is not made here")
    r.el('action', 'Nov 20 last patients leave and Camp Letterman | closes (>1,200 died; | ~1,200 graves).', "Duncan: Letterman Hospital opened on July 22nd and not closed until November 20, 1863; a certificate of Nov 8, 1863 is headed Camp Letterman, General Hospital; the number of deaths and graves is not stated in the passage", INF, PART, ['d_closed', 'd_buck'], note='the close on Nov 20 is stated (one witness); >1,200 died and ~1,200 graves are not')
    r.el('plan note', 'Closing: Nov 20 (CWMED- | CL, ABT-CL) vs ‘by January | 1864’ (W-CL).', "Duncan: closed November 20, 1863; the 'by January 1864' reading is in a source not held", INF, CONF, ['d_closed'], scenario=['A', 'B', 'C'], note='carried; no default')
    r.el('plan note', 'Counts: | 1,188 interred by Nov 24 (582 unknown);', "The cemetery tables of 1865 give 3,512 removals in all (Weaver); the count of 1,188 by Nov 24 with 582 unknown is in a newspaper list not read in full", INF, PART, ['d_tot'], search=[s_n])
    r.el('plan note', 'Weaver | 3,512 Union bodies vs | Wills 3,564.', "Weaver: 3,354 removed to the cemetery and 158 Massachusetts soldiers taken up by the city of Boston, 3,512 removals in all; Wills: the total number buried in the Cemetery is 3,564", DOC, CONF, ['d_weav2', 'd_tot', 'd_w3564'], search=[s_w], note='Weaver counts removals, Wills the total buried: 3,512 and 3,564 are both in held reports; the 52 between them are not accounted for in them; no default chosen')
    return r


def T3_219():
    r = R('T3-219', tags='ABT-G; W-BG; LETT; NPS- | ESSAY; W-CL')
    r.cite_re('let', 1, r"Notwithstanding the great number of wounded, amounting to 14,193", expect='R016')
    r.cite_re('let2', 1, r"The number of Confederate wounded who fell into our hands was 6,802, making the total number of wounded thrown by that battle upon this department 20,995", expect='R016')
    r.cite_re('meds', 1, r"One hundred and six medical officers were left behind when the army left", expect='R016')
    r.cite_re('gcas', 2, r"Our loss at Gettysburg was very heavy, indeed, numbering about 14,000 killed and wounded", expect='R427')
    r.cite_file('livermore', 'tmp/library/ws9/ALEXANDER-1907__militarymemoirso00alex_djvu.txt', ['Aggregate 2,592 12,709 5,150 20,451 Livermore\'s Estimate 3,903 18,735 5,425 28,063'], 'ALEXANDER-1907', 'E. P. Alexander, Military Memoirs of a Confederate (1907), table of Confederate casualties at Gettysburg', 'p. 445', 'running head "GETTYSBURG: THIRD DAY 445" before the table; the page was not read on the page image', evidence_class='Tier 3: account written years later (one witness, carried at inferred)')
    r.cite_re('uni', 1, r"4,369 4,211 2,187 242 3,801 1,082 852 23,049")
    s_u = r.look('Union casualty totals 23,049 against 23,055, with 3,155 killed, 14,531 wounded and 5,369 missing', r"23,0(49|55)|14,531|5,369", read="read the 2 hits: the grand-total cell 23,049 of the Union return of casualties in the Official Records (cited) and a page list of an index; no text read gives 23,055, 14,531 or 5,369")
    s_b = r.look_lib('Busey and Martin: Confederate 23,231 with 4,708 killed, 12,693 wounded and 5,830 missing; ABT 28,063', r"23,231|28,063|4,708\s+killed|12,693", read="read the 2 hits: Alexander's table of 1907, which gives Livermore's estimate of 28,063 against an approximate aggregate by brigades of 20,451 (2,592 killed, 12,709 wounded, 5,150 missing) (cited), and a figure of arms in the Southern Historical Society Papers; no text read gives 23,231 or the Busey and Martin figures")
    s_t = r.look_lib('the town of about 2,400 caring for about 14,000 Union wounded and 8,000 Confederates', r"2,?400.{0,300}(inhabitants|people|population).{0,300}(wounded)|(14,000).{0,200}(Union|wounded).{0,200}(8,000)", read=None)
    r.el('time', 'Jul-Nov (summary)', "The row's summary of the months of Jul to Nov", INF, PART, ['d_let'], note='a summary window, not an event')
    r.el('place', 'Whole battlefield', 'Letterman: the wounded thrown by the battle upon the department; Guild: the loss at Gettysburg', DOC, SUP, ['d_let2', 'd_gcas'])
    r.el('action', 'Casualty totals: Union | 23,049 vs 23,055 (3,155 | killed, 14,531 wounded, | 5,369 captured/missing);', "The Union return of casualties in the Official Records: grand total cell 23,049; no text read gives 23,055, or the split of 3,155 killed, 14,531 wounded and 5,369 missing as such", DOC, CONF, ['d_uni'], scenario=['A', 'B'], search=[s_u], note="the grand total is one cell of a damaged scan; 23,055 is not found; the split is not read here; carried, no default")
    r.el('action', 'Confederate 28,063 (ABT- | G) vs 23,231 (Busey and ... Martin: 4,708 killed, | 12,693 wounded, 5,830 | captured/missing) vs up to | 28,000.', "Guild: about 14,000 killed and wounded at Gettysburg; the totals of Busey and Martin and the Trust are in no held text", INF, CONF, ['d_gcas', 'd_livermore'], scenario=['C'], search=[s_b], note="Alexander (1907): approximate aggregate by brigades 20,451 (2,592 killed, 12,709 wounded, 5,150 missing) against Livermore's estimate 28,063; Guild: about 14,000 killed and wounded; the figure of the Trust (28,063) is Livermore's; carried, no default")
    r.el('action', 'Wounded: | Letterman 14,193 Union | and 6,802 Confederate | taken (20,995 total, >650 | medical officers, 106 left, | 544 with the army)', "Letterman: 14,193 Union wounded, 6,802 Confederate wounded who fell into our hands, 20,995 in all; one hundred and six medical officers were left behind", DOC, SUP, ['d_let', 'd_let2', 'd_meds'], note="the figures of 20,995 and 106 are Letterman's; '>650' and '544 with the army' are not in the passage read")
    r.gap('action', 'vs NPS | essay ~14,501 Union and | ~12,355 Confederate.', 'The National Park Service essay: about 14,501 Union and about 12,355 Confederate wounded', search=[s_b], tier=INF, note="the essay is not held")
    r.gap('action', 'Town of ~2,400 cared for | ~14,000 Union wounded | and ~8,000 Confederate | prisoners.', 'The town of about 2,400 cared for about 14,000 Union wounded and about 8,000 Confederate prisoners', search=[s_t], tier=INF)
    r.el('plan note', 'Several are conflicts | carried unresolved.', 'The plan carries several conflicts unresolved (Union 23,049 against 23,055; Confederate 28,063 against 23,231 against 28,000; the wounded of Letterman against the NPS essay)', DOC, CONF, ['d_let', 'd_gcas'], scenario=['A', 'B', 'C'])
    return r


ROWS = [T3_211, T3_212, T3_213, T3_214, T3_215, T3_216, T3_217, T3_218, T3_219]
