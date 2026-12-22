"""Verification-lane proposals for the 22 timeline rows that carry an EG-TL lead (task DEC-DELEG-K, 2026-12-20).

For every row: the lead quotations of register/EG-TL-<row>.md are cut again from the held texts with tools/bt/tl_cite_text.py (raw offsets, file sha256,
printed page read from the running heads, page image where one was looked at), assembled in the established correction-record format and run through
merge_timeline_verification.evaluate on the real seed row and its conflict overlay. Nothing here edits timeline_corrections or timeline_seed.jsonl.
Output: egtl-22.proposals.jsonl (one record per row, with `evaluation`), egtl-22.summary.json.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/build_egtl22.py
Evidence classes follow plan E.1 / DEC-LAW2: OR27 = official report (documented); a memoir or address written years later = Tier 3, single witness = inferred
(never documented); a modern guide or study quoting a source = secondary, carried at inferred with the class printed on the citation."""
import json, os, sys, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import tl_cite_text as T, merge_timeline_verification as M, tl_group_edit as E

L = os.path.join(ROOT, 'tmp', 'library') + os.sep
G = M.G
CLS = {'T2': 'Tier 2: official report or report of 1863 written within weeks', 'T3': 'Tier 3: letter, memoir or address written years later (single witness)',
       'T3s': 'Tier 3 derivative: repeats an earlier account, not independent', 'T4': 'Tier 4 / secondary: later guide, study or compilation quoting a source'}

def C(key, rel, pieces, sid, work, page, basis, cls, pick=0, **kw):
    c = T.cite_text(L + rel, pieces, key, sid, work, page, basis, pick=pick, **kw)
    c['evidence_class'] = CLS[cls]
    return c

def pdfpage(rel, off):
    import re
    t = open(L + rel, encoding='utf-8', errors='replace').read()
    ms = list(re.finditer(r'=== PAGE (\d+) ===', t[:off]))
    return ms[-1].group(1) if ms else None

def S(n, claim, tier, support, cites, note=None):
    d = {'n': n, 'claim': claim, 'tier': tier, 'support': support, 'citations': cites}
    if note: d['note'] = note
    return d

SD = 'medical/USSC-GETTYSBURG-1863/reportonoperatio00doug_djvu.txt'
USSC_W = 'J. H. Douglas, Report on the Operations of the Sanitary Commission at Gettysburg (report signed Washington, Aug. 15, 1863)'
DUN_W = 'Duncan, The Medical Department of the United States Army in the Civil War (1914)'
SL_IMG = ('page image of PDF page 25 of NPS-SLYDER-GUIDE.pdf (rendered 2026-12-20 at 110 dpi and read): heading "July 2", the text "At 8:00 a.m., the sky still covered '
          '(cumulostratus clouds); at 2:00 p.m., sky 3/10 clear. At 9:00 p.m. there were cirrus clouds." and the table 7:00 a.m. 74, 2:00 p.m. 81, 9:00 p.m. 76')

def cites():
    c = {}
    pg_ = 'running heads of the OCR text: '
    c['jac_hq'] = C('jac_hq', 'town/USSM-1864-V1/United_States_Service_Magazine_vol1_djvu.txt',
        ["On Wednesday evening, after our men had been compelled to fall back and retire to the Cemetery Hill, this house was within the rebel lines",
         "it was selected by General Lee and his staff as his head-quarters. Here he lodged all night"],
        'USSM-1864-V1', 'M. Jacobs, "Later Rambles over the Field of Gettysburg", United States Service Magazine vol. 1 (January 1864)', '74',
        pg_ + '"74 UNITED STATES SERVICE MAGAZINE [Jan." before the passage and "75" after it; both pieces stand on page 74', 'T3',
        witness='Prof. Michael Jacobs of Pennsylvania College, a Gettysburg resident, writing about six months after the battle; the section "Lee\'s head-quarters" is his report of Mrs. Thompson\'s testimony')
    c['clr_thompson'] = C('clr_thompson', 'web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt',
        ["Late in the day on July 1, 1863, General Lee took possession of Seminary Ridge, with headquarters established in and around the Mary Thompson House"],
        'NPS-CLR-1STDAY', 'NPS, Cultural Landscape Report for First Day - Union 1st Corps Battlefield, Gettysburg NMP', None,
        'PDF page marker of the text layer', 'T3s')
    c['clr_thompson']['printed_page'] = 'PDF p.' + str(pdfpage('web/nps/NPS-CLR-1STDAY/NPS-CLR-1STDAY.txt', c['clr_thompson']['text_offset']))
    c['clr_thompson']['page_basis'] = 'PDF page marker (=== PAGE n ===) before the passage in the text layer; this is the PDF page, not the printed page'
    c['law_3am'] = C('law_3am', 'misc/battlesleadersof03cent_djvu.txt',
        ["At 3 o'clock on the morning of the 2d, under orders from General Longstreet, I moved as rapidly as possible toward Gettysburg, and arrived there shortly before noon"],
        'BL-3', 'E. M. Law, "The Struggle for Round Top", Battles and Leaders of the Civil War vol. 3 (1887-1888)', '319',
        pg_ + '"THE STRUGGLE FOR \\"ROUND TOP.\\" 319" before the passage and "320" after it', 'T3',
        witness='Brig. Gen. E. M. Law, who commanded the brigade; written 24 years later; Law says he made no report at the time (B&L-3 p.319, DEC-LAW2)')
    c['cullen_3am'] = C('cullen_3am', 'conflicts/C-005/annals-1879_djvu.txt',
        ["About throe o'clock in the morning, while the stars wore shining, you left your headquarters and rode to General Lee's"],
        'ANNALS-1879', 'J. S. D. Cullen to Longstreet, 18 May 1875, printed in Longstreet, "Lee in Pennsylvania", Annals of the War (1879)', '439',
        pg_ + '"LEE IN PENNSYLVANIA. 439" before the passage and "440 ANNALS OF THE WAR" after it', 'T3',
        witness='Dr. J. S. D. Cullen, medical director of the First Corps; letter of 1875 (12 years after); OCR prints "throe" for three and "wore" for were')
    c['alex_law'] = C('alex_law', 'ws9/ALEXANDER-1907__militarymemoirso00alex_djvu.txt',
        ["did not rejoin its division until noon on the 2d, having marched at 3 A.M."],
        'ALEXANDER-1907', 'E. P. Alexander, Military Memoirs of a Confederate (1907)', '388',
        pg_ + '"388 MILITARY MEMOIRS" before the passage and "GETTYSBURG: THE FIRST DAY 389" after it', 'T3s',
        witness='E. P. Alexander (1907); on Law\'s march he follows Law\'s own account, so it is not an independent witness')
    c['slyder_jul2'] = C('slyder_jul2', 'web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.layout.txt',
        ["At 8:00 a.m., the sky still covered", "at 2:00 p.m., sky 3/10 clear. At 9:00 p.m. there were cirrus clouds. Thermometer readings: 7:00 a.m. 2:00 p.m. 9:00 p.m. 74 81 76"],
        'NPS-SLYDER-GUIDE', 'NPS teaching guide (Slyder farm): extract of Prof. Michael Jacobs\'s weather record, July 2', '25',
        'printed page 25 of the guide, which is also PDF page 25; the date heading "July 2" is lost in the layout text and was read on the page image', 'T4',
        image_check=SL_IMG, witness='a modern NPS guide printing Prof. Jacobs\'s record of the day; the original article (Jacobs, meteorology of the battle) is not held')
    c['mclaws_8am'] = C('mclaws_8am', 'rosters/C-VASCGA/files/sim_southern-historical-society-papers_january-december-1899_27_djvu.txt',
        ["Not long after sunrise I moved forward, and before 8 A. M. the head of my division reached Seminary Ridge, where General Lee was in person."],
        'SHSP-27', 'McLaws, address of 1896, Southern Historical Society Papers vol. 27 (1899)', '57',
        pg_ + '"Gettysburg Battle. 57" before the passage and "58 Southern Historical Society Papers" after it', 'T3',
        witness='Maj. Gen. L. McLaws, who commanded the division; written 33 years later')
    c['hood_daybreak'] = C('hood_daybreak', 'ws9/SHSP-05__southernhistoricv5sout_djvu.txt',
        ["I arrived with my staff in front of the heights of Gettysburg shortly after daybreak, as I have already stated, on the morning of the 2d of July."],
        'SHSP-05', 'Hood, letter to Longstreet quoted in Southern Historical Society Papers vol. 5', '79',
        pg_ + '"Causes of Lee\'s Defeat at Gettysburg. 79" before the passage and "80 Southern Historical Society Papers" after it', 'T3',
        witness='Maj. Gen. J. B. Hood, 1875')
    c['alex_6to8'] = C('alex_6to8', 'ws9/ALEXANDER-1907__militarymemoirso00alex_djvu.txt',
        ["Marching again at dawn on the 2d, they arrived near the field between 6 and 8 A.M."],
        'ALEXANDER-1907', 'E. P. Alexander, Military Memoirs of a Confederate (1907)', '388',
        pg_ + '"388 MILITARY MEMOIRS" before the passage and "389" after it', 'T3', witness='E. P. Alexander (1907), of Longstreet\'s infantry in general, not Hood\'s division alone')
    c['long_daylight'] = C('long_daylight', 'conflicts/C-005/annals-1879_djvu.txt',
        ["On the morning of the 2d, I went to General Lee's headquarters at daylight, and renewed my views against making an attack."],
        'ANNALS-1879', 'Longstreet, "Lee in Pennsylvania", Annals of the War (1879)', '422',
        pg_ + '"422 ANNALS OF THE WAR" before the passage and "LEE IN PENNSYLVANIA. 423" after it', 'T3', witness='Lt. Gen. J. Longstreet, 1877')
    c['ussc_wounded_town'] = C('ussc_wounded_town', SD, ["Most of the wounded of this day's fight, were carried into the churches and public buildings of the town"],
        'USSC-GETTYSBURG-1863', USSC_W, '15', pg_ + '"15" before the passage and "16" after it', 'T2')
    c['ussc_fc_town'] = C('ussc_fc_town', SD, ["The First Corps Hospital was divided. A portion was in the town, occupying several churches and the Court-House"],
        'USSC-GETTYSBURG-1863', USSC_W, '23', pg_ + '"23" before the passage and "24" after it (a footnote)', 'T2')
    c['ussc_1c'] = C('ussc_1c', SD, ["There were in these divisions 2,379 wounded, of whom 260 were confederates"],
        'USSC-GETTYSBURG-1863', USSC_W, '23', pg_ + '"23" before the passage and "24" after it (a footnote)', 'T2')
    c['ussc_2c'] = C('ussc_2c', SD, ["The Second Corps Hospital was situated on the banks of Rock Creek, in tents, about 80 rods north of the house indicated on the map as that of Isaac Schriever"],
        'USSC-GETTYSBURG-1863', USSC_W, '23', pg_ + '"23" before the passage and "24" after it (a footnote)', 'T2')
    c['ussc_12c'] = C('ussc_12c', SD, ["Its three divisions, under separate organizations, were together around the house of Geo. Bushman"],
        'USSC-GETTYSBURG-1863', USSC_W, '24', pg_ + '"24" before the passage and "25" after it (a footnote)', 'T2')
    c['ussc_hoag'] = C('ussc_hoag', SD, ["As soon as the surgeons had decided upon the"],
        'USSC-GETTYSBURG-1863', USSC_W, '15', pg_ + '"15" before the passage and "16" after it', 'T2')
    c['duncan_6c'] = C('duncan_6c', 'conflicts/C-044/duncan_cu31924030749588_djvu.txt', ["The hospitals were established together near the house of John Trostle on the eastern side of Rock Creek"],
        'DUNCAN-MEDDEPT-CIVILWAR', DUN_W, '9', 'even-page running heads "8 MEDICAL DEPARTMENT IN THE CIVIL WAR" before the passage and "10 ..." after it (the odd page 9 between them; its head was not read by the OCR)', 'T4')
    c['duncan_12c'] = C('duncan_12c', 'conflicts/C-044/duncan_cu31924030749588_djvu.txt', ["They were around and north of the house of George Bushman, west of Rock Creek"],
        'DUNCAN-MEDDEPT-CIVILWAR', DUN_W, '11', 'even-page running heads "10 MEDICAL DEPARTMENT IN THE CIVIL WAR" before the passage and "12 ..." after it (the odd page 11 between them)', 'T4')
    c['duncan_weikert'] = C('duncan_weikert', 'conflicts/C-044/duncan_cu31924030749588_djvu.txt', ["field hospital of the division, which was established at the house of Jacob Weikert, back of the Round Tops and on the Taneytown Road"],
        'DUNCAN-MEDDEPT-CIVILWAR', DUN_W, '5-7', 'running heads "4 MEDICAL DEPARTMENT IN THE CIVIL WAR" before and "8 ..." after the passage; the passage lies on one of pages 5 to 7 (their heads were not read by the OCR)', 'T4')
    c['johnston_4am'] = C('johnston_4am', 'ws9/SHSP-05__southernhistoricv5sout_djvu.txt',
        ["was ordered by General Lee to make a reconnoisance on the enemy's left early on the morning of the 2d. On that errand he left army headquarters about 4 A. M."],
        'SHSP-05', 'Southern Historical Society Papers vol. 5, "Reply to General Longstreet"', '183', pg_ + '"Reply to General Longstreet. 183" before the passage and "184 Southern Historical Society Papers" after it', 'T3')
    c['shsp07_mclaws'] = C('shsp07_mclaws', 'conflicts/C-005/shsp-07_djvu.txt', ["I am unable to find out who ever did reconnoitre the left, excepting that Major Johnston was ordered to so."],
        'SHSP-07', 'McLaws, Southern Historical Society Papers vol. 7', '78', pg_ + '"Gettysburg. 77" before the passage and "Gettysburg. 79" after it (the even page 78 between them)', 'T3')
    c['norton_hum'] = C('norton_hum', 'law2/littleroundtop00nortrich_djvu.txt',
        ["General Humphreys received an order directly from Gen eral Meade, instructing him to move his division at once to Little Round Top"],
        'NORTON-1913', 'Norton, The Attack and Defense of Little Round Top (1913)', '45', pg_ + '"LITTLE ROUND TOP, GETTYSBURG 45" before the passage and "46" after it', 'T4')
    c['norton_roe'] = C('norton_roe', 'law2/littleroundtop00nortrich_djvu.txt', ["sent it to the crest of Little Round Top under the guidance of Lieutenant Roebling"],
        'NORTON-1913', 'Norton, The Attack and Defense of Little Round Top (1913)', '20', pg_ + '"20 THE ATTACK AND DEFENSE OF" before the passage and "21" after it', 'T4')
    c['meade_ll'] = C('meade_ll', 'ws9/MEADE-LL-v2__lifelettersofgeo02mead_djvu.txt', ["ordering him to move his division quickly to the endangered point"],
        'MEADE-LL-v2', 'The Life and Letters of George Gordon Meade, vol. 2 (1913)', '82', pg_ + '"82 LIFE AND LETTERS OF GENERAL MEADE" before the passage and "THE BATTLE OF GETTYSBURG 83" after it', 'T4')
    c['warren_signal'] = C('warren_signal', 'misc/battlesleadersof03cent_djvu.txt', ["There were no troops on it, and it was used as a signal station."],
        'BL-3', 'Warren, letter of 13 July 1872, in Hunt, "The Second Day at Gettysburg", Battles and Leaders vol. 3', '307',
        pg_ + '"THE SECOND DAY AT GETTYSBURG. 307" before the passage and the unnumbered head of page 308 after it', 'T3')
    c['kidd_hunt'] = C('kidd_hunt', 'conflicts/C-035/kidd_personalrecollec00kidd.txt', ["the dismounted men on the right of the road kept up such a fusillade with their Spencer carbines"],
        'KIDD-1908', 'Kidd, Personal Recollections of a Cavalryman (1908)', '134', pg_ + '"134 WITH THE MICHIGAN CAVALRY" before the passage and "THE FIGHT AT HUNTERSTOWN 135" after it', 'T3')
    c['kidd_hanover'] = C('kidd_hanover', 'conflicts/C-035/kidd_personalrecollec00kidd.txt',
        ["also had a smart encounter with the same force, holding their own against much superior numbers by the use of the Spencer repeating rifles with which they were armed"],
        'KIDD-1908', 'Kidd, Personal Recollections of a Cavalryman (1908)', '128', pg_ + '"128 WITH THE MICHIGAN CAVALRY" before the passage and "OUR PICTURESQUE LEADER 129" after it', 'T3')
    c['bach_sherfy'] = C('bach_sherfy', 'ws9/BACH-WHATTOSEE-1873__gettysburgwhatto00bach_djvu.txt', ["His barn was burned, and many bodies of dead Union soldiers were consumed with it."],
        'BACH-WHATTOSEE-1873', 'Bachelder, Gettysburg: What to See (1873)', '81', pg_ + '"THE PEACH ORCHARD. 81" before the passage and "82 GETTYSBURG" after it', 'T3')
    c['hinman_sherfy'] = C('hinman_sherfy', 'conflicts/C-026/campfieldsketche00hinm_djvu.txt', ["Sherfy's barn had taken fire during the cannonade and was burned to the ground"],
        'HINMAN-1869', 'Hinman, Camp, Field and Prison Sketches', '297', pg_ + '"296 CAMP AND FIELD" before the passage and "298" after it (the odd page 297 between them)', 'T3')
    c['broadhead_27'] = C('broadhead_27', 'web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.txt', ["I passed the most uncomfortable night of my life. My husband had gone in the cars to Hanover Junction"],
        'NPS-SLYDER-GUIDE', 'NPS teaching guide (Slyder farm): extract of the diary of Sarah Broadhead, entry of June 27', None, 'x', 'T4')
    c['cli_mcmillan'] = C('cli_mcmillan', 'web/nps/NPS-CLI-PCB/NPS-CLI-PCB.txt', ["On the morning of July 1, 1863 Union troops advanced across McMillan's land, tearing down his fences to facilitate movement of troops."],
        'NPS-CLI-PCB', 'NPS, Cultural Landscapes Inventory: Pickett\'s Charge Battlefield, Gettysburg NMP', None, 'x', 'T4')
    c['slpen'] = C('slpen', 'web/nps/NPS-SLAUGHTER-PEN/NPS-SLAUGHTER-PEN.txt',
        ["cavalry was thrown out as pi'ckets guarding the 1e.ft flank", "Farm soutnwa.rd to the Rose Farm"],
        'NPS-SLAUGHTER-PEN', 'NPS study of the Slaughter Pen area (OCR with errors, kept as the file has them)', '3', 'running heads of the text layer: "3" before the passage and "4" after it', 'T4')
    for k, rel in (('broadhead_27', 'web/nps/NPS-SLYDER-GUIDE/NPS-SLYDER-GUIDE.txt'), ('cli_mcmillan', 'web/nps/NPS-CLI-PCB/NPS-CLI-PCB.txt')):
        c[k]['printed_page'] = 'PDF p.' + str(pdfpage(rel, c[k]['text_offset']))
        c[k]['page_basis'] = 'PDF page marker (=== PAGE n ===) before the passage in the text layer; this is the PDF page, not the printed page'
    # OR27: the sharpshooters of the night of Jul 1 (a report of an Eleventh Corps regiment)
    sh = E.citeparts(1, [r'sharpshooters of the enemy, who during the night', r'had couched themselves in houses and steeples of public buildings, harassed us constantly with their fire'], 'or_sharp')
    sh['evidence_class'] = CLS['T2']
    c['or_sharp'] = sh
    return c



# ---------------------------------------------------------------------------------------------------------------- the rows
ALL = {}
for f in sorted(glob.glob(os.path.join(G, 'timeline_corrections', 'tl-*.jsonl'))):
    for l in open(f, encoding='utf-8'):
        r = json.loads(l); ALL[r['id']] = r
SEED = {r['id']: r for r in M.load_jsonl(M.SEED)}
OVER = {r['id']: r['conflict_updates'] for r in M.load_jsonl(M.OVERLAY)}

def old(i, key):
    return next(c for c in ALL[i]['citations'] if c['key'] == key)

def Sc(i, value, basis, tier, cites_=None, **kw):
    d = {'id': i, 'value': value, 'basis': basis, 'tier': tier, 'cites': cites_ or []}
    d.update(kw)
    return d

def rows(c):
    R = {}
    def row(i, verdict, claim, subs, scen, remains, missing, extra_cites=(), seed_note_tested=None):
        base = json.loads(json.dumps(ALL[i]))
        used = {k for s in subs for k in s['citations']} | {k for s in scen for k in s.get('cites', [])}
        cits = []
        for k in sorted(used):
            cits.append(c[k] if k in c else next(x for x in base['citations'] if x['key'] == k))
        base.update({'verdict': verdict, 'sub_claims': subs, 'citations': cits, 'scenarios': scen, 'default': None, 'remains_unsupported': remains})
        base['corrected_claim'] = dict(base.get('corrected_claim') or {}, tlv_proposal=claim)
        base['tlv'] = {'lane': 'timeline verification lane, task of 2026-12-20 (DEC-DELEG-K)', 'lead_entry': 'register/EG-TL-%s.md' % i, 'what_is_missing': missing,
                       'rule': 'merge_timeline_verification.evaluate (rule v%d) on the real seed row and its conflict overlay; the proposal is NOT merged into timeline_corrections' % M.RULE_VERSION}
        if seed_note_tested: base['seed_note_tested'] = seed_note_tested
        R[i] = base
    # T2-018 -------------------------------------------------------------------------------------------------------------------------------
    row('T2-018', 'gap', "Lee's headquarters at Mrs. Thompson's house on Seminary Ridge from the evening of 1 July (Jacobs 1864); the NPS gateway article says morning",
        [S(1, "Lee's headquarters were taken at the stone house of Mrs. Thompson on the crest of Seminary Ridge where the Chambersburg turnpike crosses it, on the evening of Wednesday 1 July 1863; he lodged there that night", 'inferred', 'supported', ['jac_hq', 'clr_thompson'],
           'single contemporaneous-local writer (January 1864) who reports Mrs. Thompson\'s own testimony; the NPS report repeats it ("late in the day on July 1") and is not independent'),
         S(2, "the headquarters stood north of the Chambersburg Pike", 'open gap', 'unsupported', [], 'Jacobs: "on the right-hand side of the road" without the direction of travel; no held primary text says north'),
         S(3, "the hour of establishment (the row prints 'evening [DUSK]', the row's own note says the date is not stated)", 'open gap', 'unsupported', [], 'no statement by Lee, Long, Venable, Marshall or a staff diary is held')],
        [Sc('A', 'evening of 1 July 1863', "Jacobs 1864 p.74 (Mrs. Thompson's testimony); NPS CLR 'late in the day on July 1' (derivative)", 'inferred', ['jac_hq', 'clr_thompson']),
         Sc('B', 'morning of 1 July 1863', "NPS interpretive article 'Restoring a gateway to Gettysburg' (NPS-ART-GATEWAY): 'On the morning of July 1, 1863, Lee and his entourage rode just north of Gettysburg and established their headquarters in the farmstead residence of Mary Thompson'", 'plausible-procedural', [],
            record_pointer='quotation kept in timeline_corrections/tl-04.jsonl (id T1-188, key of the second NPS-ART-GATEWAY citation); its source file tmp/tl-04/acq/NPS-ART-GATEWAY/NPS-ART-GATEWAY.txt is not in this checkout, so the quotation could NOT be re-found in this run',
            note='interpretive article, no primary source named in the passage; carried selectable, no default')],
        ['an hour or a date of establishment from Lee or his staff (Tier 1-3 statement)', "'north of the Chambersburg Pike' from a source", 'the morning/evening conflict'],
        ['Documented tier needs a Tier 1/2 source or two independent sources: only Jacobs (and an NPS report derived from him) is held for the evening; the morning value rests on an NPS article whose text is not held here. Open conflict A/B.'])
    # T2-048 -------------------------------------------------------------------------------------------------------------------------------
    old48 = ALL['T2-048']
    row('T2-048', 'unsupported', "Law's brigade moved at 3 a.m. (Law 1887, Alexander 1907 following Law); Longstreet left his headquarters about 3 a.m. (Cullen 1875); EPP's 06:00 not testable",
        [S(1, "Law's brigade was ordered forward to its division during the day and joined about noon on the 2d (Longstreet's report)", 'documented', 'supported', ['l_noon']),
         S(2, "Law's brigade moved from New Guilford at 3 o'clock on the morning of the 2d and arrived shortly before noon", 'inferred', 'supported', ['law_3am', 'alex_law'],
           "Law (Tier 3, 24 years later; he made no report at the time, DEC-LAW2); Alexander 1907 follows Law and is not independent"),
         S(3, "Longstreet left his headquarters about three o'clock in the morning of the 2d and rode to Lee's", 'inferred', 'supported', ['cullen_3am'], 'Cullen 1875, one witness (12 years later); Freeman reports it as Longstreet leaving camp at 3 a.m.')],
        [Sc('A', '03:00', "Law (B&L-3 p.319), Alexander 1907 (p.388) for the brigade; Cullen (Annals p.439) for Longstreet", 'inferred', ['law_3am', 'alex_law', 'cullen_3am']),
         old48['scenarios'][1],
         dict(old48['scenarios'][2], note="EPP is the plan's own terse unreferenced timeline (a weak source named in plan E): it is not held, so its 06:00 cannot be quoted or tested; carried as the plan prints it")],
        ["a Tier 1/2 source (order, report or return) for either 03:00 departure: the held OR27 has no report by Law or Hood", "EPP's 06:00 (source not held)"],
        ['Tier 3 only for both 03:00 times (single witnesses; Alexander derivative of Law): the ledger rule needs two independent sources or a Tier 1 source, so the sub-claims stay inferred. The seed note records a competing EPP value that cannot be tested (EPP not held).'],
        seed_note_tested=None)
    # weather rows ---------------------------------------------------------------------------------------------------------------------------
    fog = ['mca_fog', 'has_sultry', 'has_mist', 'jac_morn']
    def wx(i, verdict, claim, subs, scen, remains, missing):
        row(i, verdict, claim, subs, scen, remains, missing)
    c['mca_fog'] = old('T1-225', 'mca_fog'); c['has_sultry'] = old('T1-225', 'has_sultry'); c['has_mist'] = old('T1-225', 'has_mist'); c['jac_morn'] = old('T1-225', 'jac_morn')
    SLY = "Jacobs's record of July 2 as printed in an NPS guide (secondary transcription; page image read)"
    wx('T2-053', 'gap', 'dawn of 2 July: fog (McAllister), thick and sultry overcast (Haskell), pleasant and calm (Jacobs); 74 F at 07:00 (NPS guide transcribing Jacobs)',
       [S(1, "74 F at 7:00 a.m. on 2 July (Jacobs's thermometer)", 'inferred', 'supported', ['slyder_jul2'], SLY),
        S(2, "the sky still covered at 8:00 a.m. on 2 July (overcast)", 'inferred', 'supported', ['slyder_jul2'], SLY),
        S(3, "foggy dawn, low fog in the valleys", 'documented', 'supported', ['mca_fog', 'has_mist'], 'McAllister (OR27, 11th New Jersey, within 2 miles of Gettysburg): "considerable fog"; Haskell: "in the mist" (an account written in July 1863, printed 1908); only the first is an official report and it is one brigade\'s bivouac'),
        S(4, "humid", 'inferred', 'supported', ['has_sultry'], 'Haskell: "thick and sultry" (read as humid)'),
        S(5, "gentle south breeze", 'open gap', 'unsupported', [], "no held text gives a wind direction for the morning of 2 July; Jacobs 1864 says the air was calm (carried as scenario S3)")],
       [Sc('S1', 'Considerable fog at dawn', 'McAllister OR27-1 p.552', 'documented', ['mca_fog']),
        Sc('S2', 'Thick, sultry, overcast with low vapoury clouds and mist', 'Haskell p.19', 'documented', ['has_sultry', 'has_mist']),
        Sc('S3', 'Pleasant morning, air calm, sun shining mildly through a smoky atmosphere', 'Jacobs 1864 p.32', 'documented', ['jac_morn'])],
       ['the south breeze', 'low fog in the valleys as a general condition (McAllister is one bivouac)'],
       ["the wind of the morning (only a calm is held); the three dawn accounts conflict (fog / overcast mist / pleasant) and are carried as scenarios, so the row cannot be verified; the 74 F and the covered sky rest on a modern transcription of Jacobs's record (original article not held)"])
    wx('T2-068', 'gap', '07:00 of 2 July: 74 F (NPS guide transcribing Jacobs); sky covered at 08:00; wind speed conflict carried (C-045); the dust is the row\'s own inference',
       [S(1, "74 F at 7:00 a.m. on 2 July", 'inferred', 'supported', ['slyder_jul2'], SLY),
        S(2, "overcast: the sky still covered at 8:00 a.m. (the guide gives 8:00, the row 07:00)", 'inferred', 'supported', ['slyder_jul2'], SLY),
        S(3, "wind S/SSW, light", 'open gap', 'unsupported', [], "no held text gives the wind of the morning of 2 July; the 'S-SSW very gentle wind' in conflict C-045-P7 is for 3 July"),
        S(4, "dust: roads dry after 28-30 June, so columns raise dust (the row marks it inferred)", 'plausible-procedural', 'procedural', [], 'the row\'s own inference; no source')],
       [Sc('A', 'light wind from S/SSW (the row)', 'plan row', 'plausible-procedural', []),
        Sc('B', 'air calm in the morning', 'Jacobs 1864 p.32 (conflict C-045-P6)', 'documented', ['jac_morn']),
        Sc('C', '12 mph (Emerging Civil War) / about 2 mph (TeachersFirst)', 'web leads named in the seed note, not held (C-045-P1, P2)', 'open gap', [])],
       ['wind direction and speed', 'dust'], ['wind direction and speed for the morning of 2 July; the dust inference has no source; conflict C-045 is carried'],)
    wx('T2-073', 'gap', '08:00 of 2 July: sky still covered; 81 F at 14:00 (NPS guide transcribing Jacobs); the foggy dawn is McAllister/Haskell',
       [S(1, "the sky still covered (overcast) at 8:00 a.m. on 2 July", 'inferred', 'supported', ['slyder_jul2'], SLY),
        S(2, "temperature 81 F at 2:00 p.m. on 2 July", 'inferred', 'supported', ['slyder_jul2'], SLY),
        S(3, "foggy dawn burning off slowly", 'open gap', 'unsupported', ['mca_fog'], 'fog at dawn is held (McAllister); that it burned off slowly is in no text'),
        S(4, "humid", 'inferred', 'supported', ['has_sultry'], 'Haskell: thick and sultry')],
       [Sc('S1', 'Considerable fog at dawn', 'McAllister OR27-1 p.552', 'documented', ['mca_fog']), Sc('S3', 'Pleasant morning, sun shining mildly through haze', 'Jacobs 1864 p.32', 'documented', ['jac_morn'])],
       ["'burning off slowly'"], ["no text on the burning off of the fog; the dawn accounts conflict (see T2-053); the 81 F and the sky are a modern transcription of Jacobs's record"])
    wx('T2-113', 'gap', '14:00 of 2 July: 81 F (NPS guide transcribing Jacobs); "sky 3/10 clear" read against the row\'s "cloud 3/10 or less"; no drizzle in the record',
       [S(1, "Jacobs's reading 81 F at 2:00 p.m. on 2 July", 'inferred', 'supported', ['slyder_jul2'], SLY),
        S(2, "afternoon cloud 3/10 or less", 'inferred', 'conflict', ['slyder_jul2'], 'the guide prints "sky 3/10 clear" at 2:00 p.m.: read literally that is 3/10 clear = 7/10 cloud, the reverse of the row; the original wording is not held'),
        S(3, "Strategypage notes afternoon drizzle ('mizzling')", 'open gap', 'unsupported', [], 'Jacobs\'s record for the day names no drizzle; Strategypage is a lead and not held'),
        S(4, "heat index at least 90 F, about 100 F in sun", 'plausible-procedural', 'procedural', [], 'a computation from the air temperature and humidity, not an observation')],
       [Sc('A', 'cloud 3/10 or less (the row)', 'plan row (TeachersFirst/Strategypage)', 'plausible-procedural', []),
        Sc('B', "3/10 of the sky clear (7/10 cloud): the literal words of the guide's transcription", "NPS guide p.25 of Jacobs's record", 'inferred', ['slyder_jul2'])],
       ['drizzle', 'heat index'], ["a reading of '3/10 clear' that is not in conflict with the row; drizzle; the original Jacobs wording; the heat index is a computation"])
    # arrivals ---------------------------------------------------------------------------------------------------------------------------------
    row('T2-072', 'gap', "head of McLaws's division reached Seminary Ridge before 8 a.m. (McLaws 1896); conflict C-007 carried",
        [S(1, "the head of McLaws's division reached Seminary Ridge before 8 a.m. on 2 July, where Lee was in person", 'inferred', 'supported', ['mclaws_8am'], 'McLaws himself, 33 years later; the head of the division, not the whole'),
         S(2, "the whole second division by 08:00-08:30 (Freeman's estimate)", 'open gap', 'unsupported', [], "Freeman (1935) is a secondary computation, not re-read in this run")],
        [Sc('C-007-P1', '08:00: the division behind Seminary Ridge', 'plan default', 'inferred', []),
         Sc('C-007-P2', '08:30: the far end of Freeman\'s estimate', 'plan later value', 'inferred', []),
         Sc('C-007-P4', 'before 08:00: the head of the division on the ridge', 'McLaws 1896 p.57', 'inferred', ['mclaws_8am']),
         Sc('C-007-P6', 'between 06:00 and 08:00: Longstreet\'s two divisions near the field', 'Alexander 1907 p.388', 'inferred', ['alex_6to8'])],
        ["a Tier 1/2 source for the arrival hour"], ['no report or return of 2 July gives the hour; the hour rests on postwar statements and the row is under open conflict C-007 (selectable positions, no default)'])
    row('T2-064', 'gap', "Hood and his staff arrived shortly after daybreak (Hood 1875); Alexander 6 to 8 a.m. for the corps; conflict C-005 carried",
        [S(1, "Hood arrived with his staff in front of the heights of Gettysburg shortly after daybreak on the morning of the 2d, and his division soon began filing into a field near him", 'inferred', 'supported', ['hood_daybreak'], "Hood's own letter (1875): Hood and staff, the division 'soon'; no clock hour"),
         S(2, "Longstreet's infantry arrived near the field between 6 and 8 a.m.", 'inferred', 'supported', ['alex_6to8'], 'Alexander 1907, the corps and not Hood\'s division alone'),
         S(3, "the division arrived about 06:30 (the row); head about 05:30 and whole division 07:00-07:30 (Freeman's computation)", 'open gap', 'unsupported', [], 'no held report or return gives the hour; Freeman is secondary')],
        [Sc('C-005-P1', '05:30: head of the column on the ridge', "Freeman's computation", 'inferred', []), Sc('C-005-P2', '06:30: the plan\'s middle value', 'unreferenced timeline page (EPP)', 'plausible-procedural', []),
         Sc('C-005-P3', '07:30: whole division up', "Freeman's computation", 'inferred', []), Sc('C-005-P5', 'about 05:00: Hood and the head of his division', "Hood 1875 'shortly after daybreak' p.79", 'inferred', ['hood_daybreak']),
         Sc('C-005-P6', 'about 08:00: both divisions halted behind the seminary', 'Alexander 1907 p.388 (6 to 8 a.m.)', 'inferred', ['alex_6to8'])],
        ['an arrival clock for the division from a Tier 1/2 source'], ['no clock hour in a report, order or return; open conflict C-005 carried with its positions, no default'])
    row('T2-058', 'unsupported', "Longstreet went to Lee's headquarters at daylight (1877) / about 3 a.m. left camp (Cullen); the hour conflicts (C-006)",
        [S(1, "Longstreet went to Lee's headquarters at daylight on the morning of the 2d", 'inferred', 'supported', ['long_daylight'], 'Longstreet 1877; "daylight" is not a clock time'),
         S(2, "Longstreet left his headquarters about three o'clock and rode to Lee's, where Cullen found him with Lee", 'inferred', 'supported', ['cullen_3am'], 'one witness 1875; OCR damaged after "with him"'),
         S(3, "the conference at about 05:15 (Freeman's estimate)", 'open gap', 'unsupported', [], 'an estimate; the row is a multi-way conflict (Taylor 08:00, daylight, before dawn, Hood after daybreak, Fremantle after 05:00, Freeman 05:15)')],
        [Sc('C-006-P1', '05:15: Freeman\'s estimate', 'Freeman 1935', 'inferred', []), Sc('C-006-P2', '08:00: Longstreet to Taylor, 1875', 'Longstreet 1875 (via Freeman)', 'inferred', []),
         Sc('C-006-P4', 'at daylight, no clock', 'Longstreet 1877 p.422; Hood p.79; Cullen p.439; Alexander', 'inferred', ['long_daylight', 'hood_daybreak', 'cullen_3am'])],
        ['a single documented hour'], ['no clock hour in a Tier 1/2 source; the sources named in the row disagree by up to three hours (C-006), so the plan itself carries it as a conflict'])
    row('T2-060', 'unsupported', "Johnston reconnoitred the enemy's left early on 2 July (left headquarters about 4 a.m.); his two reports are in no held text",
        [S(1, "Lee ordered Johnston to reconnoitre the enemy's left early on the morning of the 2d; he left army headquarters about 4 a.m.", 'inferred', 'supported', ['johnston_4am'], 'a reply written years later giving Johnston\'s account'),
         S(2, "McLaws: Johnston was the only officer ordered to reconnoitre the left", 'inferred', 'supported', ['shsp07_mclaws'], 'an inference by McLaws; no report of Johnston is quoted'),
         S(3, "Johnston's reports: one Union regiment and a battery on the Emmitsburg road; later no large formations on the Union left", 'open gap', 'unsupported', [], 'the contents of the two reports are in no held text')],
        [], ["Johnston's own reports or a staff record of them"], ["the two reports Johnston made are not quoted by any held text"])
    # hospitals ---------------------------------------------------------------------------------------------------------------------------------
    row('T2-178', 'gap', "I Corps (White Church, 2,379), II Corps (Rock Creek), XII Corps (Bushman's), VI Corps (John Trostle's): post-battle counts and sites, not the afternoon and evening of 2 July",
        [S(1, "the First Corps hospital at the White Church and neighbouring houses on the Baltimore pike held 2,379 wounded (260 Confederate)", 'documented', 'supported', ['ussc_1c'], 'USSC report of Aug 1863: the count at the Commission\'s visits after 4 July'),
         S(2, "the Second Corps hospital stood on the banks of Rock Creek, about 80 rods north of Schriever's house", 'documented', 'supported', ['ussc_2c'], 'post-battle; the row says both sides of Rock Creek east of the Bushman house'),
         S(3, "the Twelfth Corps hospital was around the house of George Bushman", 'documented', 'supported', ['ussc_12c', 'duncan_12c'], 'USSC 1863 (post-battle); Duncan 1914: around and north of Bushman\'s, west of Rock Creek'),
         S(4, "the Sixth Corps hospitals near the house of John Trostle on the east side of Rock Creek", 'inferred', 'supported', ['duncan_6c'], "Duncan 1914 (secondary); the row says north of the Trostle house near Goulden Road; John Trostle's is not Peter Trostle's farm"),
         S(5, "these hospitals were set up on the afternoon and evening of 2 July as the wounded arrived", 'open gap', 'unsupported', [], 'the sources give the post-battle situation, not the day each was set up')],
        [], ['a report of the afternoon and evening of 2 July giving the hospital sites and when each was set up'], ['the held reports describe the hospitals after the battle; no source dates the setting up to 2 July, and the VI Corps site words differ from the row'])
    row('T2-022', 'gap', "the wounded of 1 July in the town's churches and public buildings under First Corps and cavalry corps (USSC); the Seminary Old Dorm date, St. Francis Xavier and the surgeons' stay are not held",
        [S(1, "most of the wounded of 1 July were carried into the churches and public buildings of the town under the First and cavalry corps organizations and were prisoners at the close of the day", 'documented', 'supported', ['ussc_wounded_town'], 'USSC report of Aug 1863'),
         S(2, "a portion of the First Corps hospital was in the town, occupying several churches and the Court-House, with the wounded of 1 July (400 to 450 including private houses)", 'documented', 'supported', ['ussc_fc_town'], 'approximate; taken when the Commission visited after 4 July; churches not named'),
         S(3, "Presbyterian church, Seminary, college, courthouse and St. Francis Xavier church as the sites; Union surgeons stay with the wounded; the Seminary Old Dorm's last patient leaves 16 Sept 1863; St. Francis Xavier taking amputations since about noon", 'open gap', 'unsupported', [], 'no held text names the Seminary, the college or St. Francis Xavier for 1 July in the USSC passages; the Old Dorm date and the amputations since noon are in no held text')],
        [], ['a report naming each site on the evening of 1 July, the Old Dorm date, the surgeons staying, the amputations at St. Francis Xavier'], ['the USSC passages are general and approximate'])
    row('T2-069', 'partially_supported', "V Corps second-division hospital at Jacob Weikert's house on the Taneytown road (Duncan 1914); not 950, not 'morning'",
        [S(1, "the Second Division hospital of the V Corps was established at the house of Jacob Weikert, back of the Round Tops on the Taneytown road", 'inferred', 'supported', ['duncan_weikert'], 'Duncan 1914, secondary; names Jacob, the row leaves George/Jacob open'),
         S(2, "the Sanitary Commission's wagons issued stores at the corps hospitals as they were formed (afternoon of 2 July)", 'documented', 'supported', ['ussc_hoag'], 'USSC 1863: early in the afternoon, not the morning'),
         S(3, "surgeons arrived the morning of 2 July and began operating; amputated limbs piled outside a window; about 950 patients including Confederates", 'open gap', 'unsupported', [], 'Duncan has the corps called out at four in the afternoon and 150 patients by midnight, which disagrees with the row\'s morning and 950')],
        [Sc('A', 'surgeons operating from the morning of 2 July; up to about 950', 'plan row (HN-WEI, NPS-ESS5, HMDB17934)', 'plausible-procedural', []),
         Sc('B', 'hospital set up after the corps was called out at four in the afternoon; 150 patients by midnight', 'Duncan 1914 (secondary)', 'inferred', ['duncan_weikert'])],
        ['morning operating', '950 patients', 'limbs outside a window'], ['the row\'s morning and 950 are contradicted or unsupported by the held texts: a conflict to carry, then a primary report of the hospital'])
    # Union generals ---------------------------------------------------------------------------------------------------------------------------------
    row('T2-121', 'gap', "Meade ordered Humphreys toward Little Round Top and recalled it (Norton 1913 quoting a narrative; Meade's son 1913); no hour",
        [S(1, "Humphreys received an order directly from Meade to move his division at once to Little Round Top; the division started by the left flank but the order was recalled", 'inferred', 'supported', ['norton_hum', 'meade_ll'], 'Norton 1913 (secondary narrative); Meade 1913 (secondary, son of the general); no clock hour'),
         S(2, "this happened after 15:00 on 2 July", 'open gap', 'unsupported', [], 'the narrative places it as the Confederate artillery opened, after Meade came to the left "shortly after 2 p. m."; no report gives 15:00'),
         S(3, "the order and its recall in an official report (Humphreys, Birney, Meade)", 'open gap', 'unsupported', [], 'Humphreys\'s report (OR27-1 p.533) has only Birney\'s order to withdraw to the Round Top ridge during the assault')],
        [], ['a report by Humphreys, Birney or Meade, or a dispatch, stating the order and the recall'], ['secondary narratives only'])
    row('T2-133', 'gap', "Warren found Little Round Top without troops, used as a signal station, and sent for help (Warren 1872; Norton 1913)",
        [S(1, "there were no troops on Little Round Top and it was used as a signal station", 'inferred', 'supported', ['warren_signal'], "Warren's letter of 13 July 1872 (9 years later)"),
         S(2, "Warren sent the 140th New York to the crest under Lieutenant Roebling", 'inferred', 'supported', ['norton_roe'], 'Norton 1913 (secondary)'),
         S(3, "Warren sees Confederate bayonets to the south-west and sends Roebling and others for help, about 16:00", 'open gap', 'unsupported', [], 'Warren says he sent a dispatch to Meade; Roebling guides a regiment in Norton; no clock hour in either; the seed note records that the cited account has no clock time')],
        [], ['a contemporaneous report or dispatch with the hour; no report by Warren of Gettysburg exists (DEC-LAW2)'], ['postwar accounts only; the details differ from the row'])
    row('T2-148', 'gap', "Spencer carbines used by the dismounted men of the 6th Michigan at Hunterstown (Kidd 1908); Troop A of the Sixth used Spencer rifles at Hanover; the row says arms at Hunterstown are not stated",
        [S(1, "the dismounted men on the right of the road at Hunterstown kept up a fusillade with their Spencer carbines", 'inferred', 'supported', ['kidd_hunt'], 'Kidd 1908 (45 years later); he does not say Co. A'),
         S(2, "the Fifth Michigan and Troop A of the Sixth, under Captain H. E. Thompson, held their own at Hanover by use of the Spencer repeating rifles with which they were armed", 'inferred', 'supported', ['kidd_hanover'], 'Kidd 1908; Hanover, 30 June'),
         S(3, "Co. A of the 6th Michigan carried Spencer rifles at Hunterstown about 16:30 on 2 July", 'open gap', 'unsupported', [], 'Kidd names carbines of the dismounted men of the Sixth, not Co. A, and not rifles; the Spencer model and the October 1863 production date are flagged in the row')],
        [], ["a report or return of 1863 on the arms of the Sixth Michigan; the Spencer model and date"], ['single memoir, 1908; the row asks about Co. A'])
    row('T2-176', 'gap', "Sherfy's barn burned (Bachelder 1873; Hinman); the day of the fire is disputed (2 July evening / 3 July cannonade)",
        [S(1, "Sherfy's barn was burned, and many bodies of dead Union soldiers were consumed with it", 'inferred', 'supported', ['bach_sherfy'], 'Bachelder 1873; no day or cause; dead, not wounded; no Zouaves named'),
         S(2, "Sherfy's barn took fire during the cannonade and was burned to the ground (a Confederate battery officer's account to Hinman)", 'inferred', 'supported', ['hinman_sherfy'], 'a reported conversation; the cannonade is not dated in the text'),
         S(3, "the barn used as a hospital was riddled with shot; about a dozen wounded died; the Compiler reports about 20 Zouaves perished", 'open gap', 'unsupported', [], 'the Compiler passage and the 1867 cemetery report entry (OCR damaged) are not cut in this run')],
        old_scen('T2-176'), ["the day and cause of the fire", "the hospital use, the dozen dead and the Zouaves from a held text"],
        ['the day of the fire is a carried conflict (2 July evening / 3 July cannonade); the held texts give no day; the hospital claims are not quoted'])
    # town and civilians -----------------------------------------------------------------------------------------------------------------------------
    row('T2-031', 'gap', "Confederate sharpshooters had couched themselves in houses and steeples during the night (an Eleventh Corps regiment's report); people stayed in their cellars (Souder 1864); no held text on the night of 1 July for civilians or searches",
        [S(1, "enemy sharpshooters, who during the night had couched themselves in houses and steeples of public buildings, harassed the regiment constantly with their fire", 'documented', 'supported', ['or_sharp'], 'OR27-1 pp.742-743; a regiment of the Eleventh Corps; the date is 2 July (the morning after) and the place the Union line facing the town'),
         S(2, "the people stayed in their cellars, huddled together, women and children", 'inferred', 'supported', ['souder_cellars'], 'Souder 1864; the date within the battle is not stated in the extract'),
         S(3, "Confederates control the town and search houses on the night of 1 July; snipers occupy buildings from dawn on 2 July", 'open gap', 'unsupported', [], 'searches are in the afternoon of 1 July in Buehler 1900 (not night); no held text on the night; the row itself says night activity beyond sheltering is not sourced')],
        [], ['civilian night activity; the house searches at night'], ['the row says it is not sourced; the sharpshooter report covers only part of the claim'])
    row('T1-018', 'partially_supported', "night of 26-27 June at Gettysburg: Broadhead alone among hostile soldiers (NPS guide extract); no campfires, lights, picket posts or sentries on prisoners in any held text",
        [S(1, "Sarah Broadhead passed the night of 26-27 June alone in the town, surrounded by thousands of rude, hostile soldiers", 'inferred', 'supported', ['broadhead_27'], 'extract in a modern NPS guide; the diary itself is not held (Cornell scan returned 403, not circumvented)'),
         S(2, "campfires, picket posts, lights in houses, sentries on prisoners", 'open gap', 'unsupported', [], 'the row names the borough civilian diaries (Broadhead, Myers, McCreary) as sources to acquire; Myers and McCreary are not held')],
        [], ['campfires', 'lights in houses', 'picket posts', 'sentries on prisoners', 'the Myers and McCreary diaries'], ['the diaries named by the row; the entry held says nothing of fires, lights or sentries'])
    row('T1-138', 'unsupported', "NPS inventory: Union troops tore down McMillan's own fences on the morning of 1 July; the row says a neighbour fells his own fences in the afternoon",
        [S(1, "on the morning of 1 July 1863 Union troops advanced across McMillan's land, tearing down his fences to facilitate movement of troops", 'inferred', 'supported', ['cli_mcmillan'], 'NPS Cultural Landscapes Inventory (from a National Register form of 2004); secondary; the owner\'s fences, the troops tore them, the morning'),
         S(2, "a McMillan neighbour fells his own fences for Union troops on the afternoon of 1 July", 'open gap', 'unsupported', [], 'the row\'s only source is a Bliss-farm article (weak, not held)')],
        [], ['the neighbour, the felling and the afternoon from any source'], ["the one held passage describes a different event (the owner's fences, torn down, in the morning)"])
    for i in ('T1-207', 'T2-033'):
        row(i, 'gap', "after the first day Union cavalry pickets stood along the Emmitsburg road from about the Klingel farm south to the Rose farm (NPS study, OCR damaged); no camp, no unit, no wheat field",
            [S(1, "during the night after the first day Union cavalry was thrown out as pickets guarding the left flank along the Emmitsburg road from about the Klingel farm southward to the Rose farm", 'inferred', 'supported', ['slpen'], 'NPS study of the Slaughter Pen area, text damaged by OCR (read through the errors); pickets, not a camp; no unit'),
             S(2, "cavalry camp at the edge of the tenant Ogden's wheat field on the Rose farm on the night of 1 July; unit not named", 'open gap', 'unsupported', [], 'no held text puts a camp at the wheat field; whose cavalry is the row\'s own open question (Buford\'s brigades withdrew by 2 July)')],
            [], ['the camp at the wheat field', 'the unit'], ['only a picket line (no unit) is held'])
    return R


def old_scen(i):
    return ALL[i].get('scenarios') or []


def main():
    c = cites()
    c['souder_cellars'] = C('souder_cellars', 'medical/SOUDER-LEAVES-1864/leavesfrombattle00soud_djvu.txt', ["The people staid in their cellars, huddled together, women and children."],
                            'SOUDER-LEAVES-1864', 'Souder, Leaves from the Battle-field of Gettysburg (1864)', '60', 'running heads of the OCR text: "60 LEAVES FROM THE" before the passage and "BATTLE-FIELD OF GETTYSBURG. 61" after it', 'T3')
    R = rows(c)
    SNT = {'T2-058': "tested 2026-12-20: Longstreet 1877 (daylight, Annals p.422), Cullen 1875 (about 3 a.m. left camp, p.439) and Hood 1875 (shortly after daybreak, SHSP-5 p.79) read in the held texts; Taylor 08:00, Fremantle and Freeman 05:15 are not re-read; the conflict is carried as scenarios (C-006), no default",
           'T2-178': "tested: USSC 1863 and Duncan 1914 both name John Trostle's house for the VI Corps hospitals (east of Rock Creek), not Peter Trostle's farm on the Taneytown side; the row's name conflict is therefore real and stays carried",
           'T2-148': "tested: Kidd 1908 prints 'Spencer carbines' for the dismounted men at Hunterstown and 'Spencer repeating rifles' for Troop A and the Fifth at Hanover; the carbine/rifle model and the October 1863 production date are not settled by any held text",
           'T2-176': "tested: the held texts (Bachelder 1873, Hinman) give the fire 'during the cannonade' without a day; the July 2 evening / July 3 afternoon conflict and the cause are not settled; carried",
           'T2-069': "tested: Duncan 1914 names Jacob Weikert's house for the V Corps second division; no held text names George for this hospital"}
    for i, t in SNT.items():
        R[i]['seed_note_tested'] = t
    out, summ = [], {}
    cache = {}
    stats = {'hits': 0, 'misses': 0}
    for i, rec in R.items():
        ok, blk = M.evaluate(rec, SEED[i], cache, stats, OVER.get(i))
        rec['evaluation'] = {'promote': ok, 'state': blk['state'], 'gaps': blk['gaps'], 'rule_version': M.RULE_VERSION}
        # every citation used must be found again at its stored offsets (independent of whether the row could promote)
        bad = []
        for ct in rec['citations']:
            if ct.get('source_id') in ('COMPUTED', 'PROJECT-DATA') or not ct.get('source_file'):
                continue
            okq, why = M.check_quote(ct, cache, stats)
            if not okq:
                bad.append((ct['key'], why))
        rec['evaluation']['quote_recheck_failures'] = bad
        out.append(rec)
        summ[i] = {'promote': ok, 'gaps': blk['gaps'], 'quote_recheck_failures': bad, 'citations': len(rec['citations'])}
    with open(os.path.join(HERE, 'egtl-22.proposals.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    json.dump({'rows': summ, 'verified': sorted(i for i, v in summ.items() if v['promote']), 'n_rows': len(summ)},
              open(os.path.join(HERE, 'egtl-22.summary.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(len(out), 'rows;', sum(1 for v in summ.values() if v['promote']), 'would verify;', sum(len(v['quote_recheck_failures']) for v in summ.values()), 'citation re-read failures')


if __name__ == '__main__':
    main()
