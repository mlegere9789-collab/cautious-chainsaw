"""Builds staged_proposals.json for DEC-HORSE-ARTY-1: every quote is re-found in the named held text layer (whitespace collapsed,
line-end hyphens joined, case-sensitive) or, for OR Ser. I vol. 27, by tools/bt/or27_find.py --verify; a quote that is not re-found aborts.
usage: python3 -I build_staged.py  [SRC_TMP=/home/user/cautious-chainsaw/tmp]  (run from the repo root or anywhere; writes next to this file).
Nothing here touches app/, kit/, history/ or render/. Tiers are PROPOSALS; page numbers come from OCR running heads (leaf images not viewed)."""
import os, re, sys, json, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
TMP = os.environ.get('SRC_TMP', os.path.join(ROOT, 'tmp'))

def load(rel):
    raw = open(os.path.join(TMP, rel), encoding='utf-8', errors='replace', newline='').read()
    return re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', raw)), hashlib.sha256(raw.encode('utf-8')).hexdigest()

SRC = {
 'INST1863': ('src-new/cu31924030759330_djvu.txt', 'Instruction for Field Artillery, prepared by a Board of Artillery Officers (Lippincott, Philadelphia, 1863 on the title leaf; entered 1860); the US regulation manual of light and horse artillery'),
 'REGS1863': ('src-new/revisedunitedsta00unitrich_djvu.txt', 'Revised United States Army Regulations of 1861 with an appendix to 25 June 1863 (Government Printing Office 1863); Ordnance Department forms'),
 'GIBBON1859': ('library/misc/bub_gb_8FEkwTZd9FMC_djvu.txt', "John Gibbon, The Artillerist's Manual (1859 copyright on the title leaf; Google scan, Harvard copy)"),
 'WISE1': ('src-new/longarmofleeorhi01wise.txt', 'J. C. Wise, The Long Arm of Lee, vol. I (J. P. Bell, Lynchburg 1915)'),
 'WISE2': ('src-new/longarmlee02wiserich.txt', 'J. C. Wise, The Long Arm of Lee, vol. II (J. P. Bell, Lynchburg 1915)'),
 'MCCLELLAN': ('src-txt/lifecampaignsofm00mccl.txt', 'H. B. McClellan, The Life and Campaigns of Major-General J. E. B. Stuart (Houghton, Mifflin; Richmond 1885)'),
 'LAUREL': ('src-txt/historyoflaurelb00mcdo.txt', 'A History of the Laurel Brigade (held text layer historyoflaurelb00mcdo; author and year not read from the layer)'),
 'CV27': ('src-new2/confederateveter27cunn_djvu.txt', 'Confederate Veteran vol. XXVII (1919; January 1919 number on the first leaf), Broadfoot reprint scan; acquired 2027-01-02 (DEC-SOURCES-4)'),
 'NY9CAV': ('src-txt/historyofninthre00chen.txt', 'History of the Ninth New York Cavalry (held text layer historyofninthre00chen)'),
 'MASS5': ('src-txt/historyoffifthma00massrich.txt', 'History of the Fifth Massachusetts Battery (held text layer historyoffifthma00massrich)'),
 'MASS1CAV': ('src-txt/historyoffirstre00crow.txt', 'History of the First Massachusetts Cavalry (held text layer historyoffirstre00crow)'),
 'PA3CAV': ('src-txt/cu31924030915171.txt', 'History of the Third Pennsylvania Cavalry (held text layer cu31924030915171; running head "history of the third pennsylvania cavalry")'),
}
OR = 'OR Ser. I vol. 27'

def US8(): return ['us-cav-art-1useg', 'us-cav-art-1usk', 'us-cav-art-2usa', 'us-cav-art-2usbl', 'us-cav-art-2usm', 'us-cav-art-4use', 'us-cav-art-6ny', 'us-cav-art-9mi']
def CS6(): return ['cs-cav-horse-art-breathed', 'cs-cav-horse-art-chew', 'cs-cav-horse-art-griffin', 'cs-cav-horse-art-hart', 'cs-cav-horse-art-mcgregor', 'cs-cav-horse-art-moorman']
JACK = 'cs-cav-jenkins-jacksonbattery'; HSEC = 'us-cav-2d-mcintosh-3paheavy-h'
def q(src, text, page, basis='OCR running head'): return dict(src=src, quote=text, page=page, page_basis=basis)

P = []
def add(**k): P.append(k)

add(id='HORSE-001', units=US8(), field='mounting', claim='The cannoneers of a US horse-artillery detachment are mounted, with two additional men as horse-holders (numbered 9 and 10), the saddle horses for a detachment numbering 12 including spares (72 for a six-gun battery).',
    lines=[q('INST1863', 'It is told off as in mounted artillery, excepting that two additional men, required as horse holders, and numbered 9 and 10, are posted.', 'p. 174 (School of the Piece, Art. VI, The Detachment, Horse Artillery, para. 231)'),
           q('INST1863', 'In horse artillery, the number of saddle horses required for the gun detachment, including spare ones, is 12 for each detachment, or 72 for a six-gun battery.', 'p. 36 (Equipment of field batteries)'),
           q('INST1863', 'it becomes equally applicable to horse artillery, by inserting the proper intervals and distances with the', 'about p. 273-274 (School of the Battery, general remarks; head "(274)")'),
           q('GIBBON1859', 'In horse-artillery, the cannoneers, of which there are 11 to each piece, are mounted on horses, from which they have to dismount before attending on the piece, the 2 extra men holding the horses of the rest.', 'about p. 388 (running head HORSE ARTILLERY 389 follows; head before not recovered)')],
    tier='documented', tier_scope='documented that the US regulation and the 1859 manual prescribe it; applying it to each named battery on 1-3 July 1863 is inferred (no battery-level return held)',
    rows=dict(Q20_4='supports the premise (every cannoneer and horse-holder mounted)', Q20_3='none'), caveat='The regulation says nothing of the drivers beyond the team; the mounted share of artificers and wagon drivers is not stated.')

add(id='HORSE-002', units=US8(), field='saddle_bridle', claim='Sets of horse equipments correspond with the mounted men of a battery (drivers excluded); cannoneers of horse artillery drill mounted with bridle and snaffle.',
    lines=[q('INST1863', 'The number of sets of horse equipments will correspond with the number of mounted men in the battery, exclusive of drivers.', 'p. 36'),
           q('INST1863', 'the cannoneers leap without arms, the instructor causing them to take the snaffle in the right hand.', 'about p. 172-173 (School of the Piece, leaping the ditch, para. 228)')],
    tier='documented', tier_scope='regulation; per-battery application inferred', rows=dict(Q20_3='supports "saddle and bridle" for the eight US batteries at the level of the regulation; the manual does not list the parts of a set in the held text (the gate item is a per-figure product item)', Q20_4='supports'),
    caveat='The contents of a "set of horse equipments" are not spelled out in the held text: not claimed beyond "horse equipments" and the bridle of the drill.')

add(id='HORSE-003', units=US8(), field='sabre', claim='In horse artillery the cannoneers wear their sabres (in mounted batteries the sabres are carried on the ammunition chests); cannoneers of horse artillery are drilled to draw and return the sabre mounted.',
    lines=[q('INST1863', 'the cannoneers also, wear their sabres, unless special directions are given to the contrary.', 'p. 249 (School of the Section, para. 442; head "250" follows)'),
           q('INST1863', 'In mounted batteries the cannoneers wear the sabre belts only, the sabres being carried on the ammunition chests.', 'p. 249'),
           q('INST1863', 'The cannoneers will be required to draw, and return sabre whilst marching at a walk in column', 'about p. 172 (School of the Piece, para. 226)')],
    tier='documented', tier_scope='regulation (1863 printing of the 1860 manual); per-battery wearing on 1-3 July 1863 inferred', rows=dict(Q20_3='supports "sabre" for the eight US batteries; does not supply a carbine or a revolver'), caveat='A sabre is prescribed; the held text is a drill manual, not an issue return.')

add(id='HORSE-004', units=US8(), field='sabre_issue_class', claim='The US ordnance property-return form names "Horse artillery sabres, pattern 1840" as an issue class beside cavalry sabres (and, in the 1861 Peterson edition, "Horse artillery sabre belts, black").',
    lines=[q('REGS1863', 'Cavalry sabres, pattern 1840. Horse artillery sabres, pattern 1840.', 'p. 410 (Ordnance Department, Forms, Form 1, Arms / Class VII accoutrements)')],
    tier='documented', tier_scope='existence of the issue class', rows=dict(Q20_3='supports "sabre" (type: horse artillery sabre, pattern 1840) at regulation level for the US batteries'), caveat='No battery return is held: the class is not a count for any battery.')

add(id='HORSE-005', units=['us-cav-art-6ny'], field='revolver_and_mounted', claim='6th New York Independent Battery, 9 June 1863 (Brandy Station): cannoneers dismounted to restore a limber and defended the gun "with revolvers in hand"; a hand-to-hand fight with pistol and saber between the enemy and the cannoneers and drivers; a private of the battery was mounted on a horse.',
    lines=[q('OR27', 'with revolvers in hand, they defended the gun', 'OR27-1-R371 Lieut. J. Wade Wilson, p. 1027 (report dated June 21, 1863; the OCR prints "June 31")'),
           q('OR27', 'a lame and skittish horse, upon which he was at the time mounted', 'OR27-1-R371, p. 1027 (Private [Sylvanus] Currant)'),
           q('OR27', 'fight with pistol and saber between the enemy and my cannoneers and drivers', 'OR27-1-R370 Capt. Joseph W. Martin, p. 1025 (report dated June 20, 1863)')],
    tier='documented', tier_scope='6th NY battery on 9 June 1863 only (three weeks before); not 1-3 July, not the other batteries', rows=dict(Q20_3='revolver: supported for SOME cannoneers of this one battery (not "every figure")', Q20_4='one mounted cannoneer named'), caveat='Martin does not say whose pistols and sabers; Wilson says the cannoneers had revolvers in hand. No carbine is attributed to the battery (Wilson: the rebel cavalry fired carbine and pistol).')

add(id='HORSE-006', units=CS6(), field='pistol_sword', claim='Stuart Horse Artillery, 9 June 1863: Stuart reports the cannoneers had to fight "pistol and sword in hand" in defence of the pieces; Beckham: Lieut. Ford killed one of the enemy with his pistol, Lieut. Hoxton killed one, and Private Sudley of McGregor\'s battery knocked one off his horse with a sponge-staff; Hart\'s narrative: a hand-to-hand contest "from the cannoneers with pistols, spongestaffs" against the 1st New Jersey Cavalry, striking McGregor\'s and Hart\'s batteries.',
    lines=[q('OR27', 'pistol and sword in hand in its defense', 'OR27-2-R565 Maj. Gen. J. E. B. Stuart, p. 684'),
           q('OR27', 'Lieutenant [C. E.] Ford killed one of the enemy with his pistol', 'OR27-2-R588 Maj. R. F. Beckham, p. 773'),
           q('OR27', 'knocked one off his horse with a sponge-staff', 'OR27-2-R588, p. 773 (McGregor\'s battery)'),
           q('MCCLELLAN', 'met by a determined hand to hand contest from the cannoneers with pistols, spongestaffs, and whatever else came handy to fight with.', 'p. 278 (Major Hart\'s narrative; head "278 MAJOR-GENERAL J. E. B. STUART")')],
    tier='documented', tier_scope='Stuart and Beckham (official reports, non-lead) for the battalion on 9 June; Hart\'s narrative via McClellan 1885 is secondary (inferred for the Hart and McGregor batteries)', rows=dict(Q20_3='pistol and sword: supported for SOME cannoneers, battalion level, 9 June; no carbine', Q20_4='the private of McGregor\'s battery is on a horse'), caveat='The reports give no per-battery count of pistols or swords.')

add(id='HORSE-007', units=['cs-cav-horse-art-chew'], field='mounted', claim='Chew\'s battery (the Ashby Horse Artillery) was organised on 11 November 1861 with all its men mounted, the first mounted battery of flying artillery in the Confederate army.',
    lines=[q('LAUREL', 'At the suggestion of General Ashby the men were all mounted, and this was the first mounted battery of flying artillery organized in the Confederate Army.', 'p. 31 (head "A History of the Laurel Brigade 31")')],
    tier='inferred', tier_scope='a later regimental history (date and author of the layer not read), date 1861, not the battle', rows=dict(Q20_4='supports the premise for Chew\'s battery at its formation only'), caveat='Says nothing of July 1863.')

add(id='HORSE-008', units=['cs-cav-horse-art-griffin', 'cs-cav-horse-art-hart', 'cs-cav-horse-art-moorman'], field='mounted', claim='Griffin\'s battery was "fully mounted and thus converted into a horse battery" for Jones\'s West Virginia raid (spring 1863); Hart\'s light battery was converted into a horse battery (autumn 1862); Moorman\'s light battery was converted on 18 November 1862.',
    lines=[q('WISE1', "It was for the purpose of this expedition that Griffin's Battery was fully mounted and thus converted into a horse battery.", 'p. 446 (between heads 445 and 447)'),
           q('WISE2', 'light battery of Washington, South Carolina, was con verted into a horse battery', 'p. 578'),
           q('WISE2', 'on November 18 the light battery of Capt. Marcellus N. Moorman, from Lynchburg, was converted.', 'p. 578')],
    tier='inferred', tier_scope='Wise 1915, secondary, cites no return here; battery-level statements for three of the six', rows=dict(Q20_4='supports mounting of these three batteries as horse batteries (conversion), not a count of horses'), caveat='"Converted" and "fully mounted" mean horses for the cannoneers in the usage of the period (HORSE-001) but Wise does not say "each cannoneer".')

add(id='HORSE-009', units=CS6(), field='mounted_general_and_horses', claim='Stuart Horse Artillery battalion: the horse quota of the battalion was completed by Beckham in spite of scarce horses (May 1863); a 1919 retrospective says the Confederate horse battery differed from the foot or mounted battery in that the cannoneers were all mounted, with two extra men to hold their horses, eleven men to a gun by US regulation.',
    lines=[q('WISE2', 'for the sole reason that the additional horses for this increase in armament were not available', 'p. 579'),
           q('CV27', 'the cannoneers were all mounted', 'article "A Horse Battery" by David Cardwell, begins p. 6 per the number\'s contents list (page head not recovered; p. 6-7)'),
           q('CV27', 'the cannoneers rode on the limber chest', 'same article: of the ordinary foot or "mounted artillery" batteries, in contrast')],
    tier='inferred', tier_scope='Wise (secondary) and a 1919 recollection (retrospective); general statements for the Army of Northern Virginia\'s horse batteries', rows=dict(Q20_4='supports the premise for the battalion in general terms; no battery-level count'), caveat='The contrast it draws (limber-chest riding for the ordinary batteries) is the reverse of the horse battery; nothing held says any of the six rode the limbers.')

add(id='HORSE-010', units=CS6(), field='strength', claim='At the end of May 1863 the five Stuart horse batteries with Stuart at Culpeper (Breathed, Chew, Hart, McGregor, Moorman; Griffin was with Jenkins) had 18 officers and 519 men present for duty, a paper aggregate of 701, about 107 effective per battery; 24 pieces (three batteries of four guns, two of six).',
    lines=[q('WISE2', 'At the end of May, the strength of the five batteries of horse artillery present with Stuart at Culpeper was 18 officers and 519 men present for duty, with a paper aggregate of 701, or an average effective battery strength of about 107.', 'p. 578')],
    tier='inferred', tier_scope='secondary (1915), the underlying return is not held; a battalion figure, no battery split', rows=dict(Q20_3='none (strength is Q01/Q14 territory)'), caveat='Relevant to the strength reconstruction (EG-RECON-STR-1: the peer figure of 114 for the Confederate batteries lies near 107 to 119 per battery).')

add(id='HORSE-011', units=CS6(), field='arms_negative', claim='Stuart Horse Artillery, 29 February 1864 (Custer\'s raid on the camp near Charlottesville): "There was not a musket or carbine in the outfit, few pistols, and fewer sabers" (about 200 cannoneers, including sick and dismounted men, 16 guns); Moorman\'s report: a skirmish line "unarmed except a few pistols".',
    lines=[q('WISE2', 'There was not a musket or carbine in the outfit, few pistols, and fewer sabers.', 'p. 727 (between head 726 and 728)'),
           q('MCCLELLAN', 'unarmed except a few pistols', 'p. 400 (Moorman\'s report quoted; head "400 MAJOR-GENERAL J. E. B. STUART")')],
    tier='inferred', tier_scope='eight months after the battle; describes a camp surprise with sick and dismounted men; the principal source (Chew\'s and Moorman\'s reports, Rebellion Records vol. XXXIII) is not held', rows=dict(Q20_3='CONTRADICTS the gate\'s "carbine, sabre and revolver on every figure" for the six Stuart batteries: the record says no carbine, few pistols, fewer sabres'), caveat='Not proof for July 1863: the arms may have changed; but no held text supports carbines for any horse-artillery cannoneer.')

add(id='HORSE-012', units=US8() + CS6() + [JACK], field='usage_mounted_as_horse_artillery', claim='A battery "mounted as horse artillery" is one that needs no support but the cavalry itself (Lee to Imboden, 9 July 1863); Robertson, July 1863: light batteries "ordered to be equipped as horse artillery" needed horses and equipments, "equipments could not be obtained".',
    lines=[q('OR27', 'I presume your battery that operates with your cavalry is mounted as horse artillery.', 'OR27-3-D1926 R. E. Lee to Imboden, July 9, 1863, p. 988'),
           q('OR27', 'were assigned to my brigade, and ordered to be equipped as horse artillery', 'OR27-1-R368 Capt. J. M. Robertson, p. 1022 (Williston\'s D 2nd US and King\'s A 4th US, after Gettysburg)'),
           q('OR27', 'equipments could not be obtained at that place', 'OR27-1-R368, p. 1022')],
    tier='documented', tier_scope='usage of the term on both sides in July 1863', rows=dict(Q20_4='supports that "horse artillery" meant horsed cannoneers on both sides'), caveat='Williston\'s and King\'s batteries were not at Gettysburg.')

add(id='HORSE-013', units=['us-cav-art-2usa', 'us-cav-art-2usbl'], field='mounted_1862', claim='Hunt\'s horse batteries of 1862 (Tidball\'s, Battery B and L and others) were flying artillery, each gun drawn by six horses, each caisson by four, "the gunners all well mounted"; a 1862 letter in the 5th Massachusetts Battery history: horse artillery "has all the cannoneers mounted on horseback".',
    lines=[q('NY9CAV', 'the gunners all well mounted', 'p. 30 (head "30 WITH THE BATTERIES"; the passage describes March 1862)'),
           q('MASS5', 'has all the can noneers mounted on horseback', 'p. 404 (between heads 403 and 405; letter of Lieut. Phillips, 5 August 1862)')],
    tier='inferred', tier_scope='1862, regimental histories; the names match Tidball\'s (A, 2nd US) and B and L only by name', rows=dict(Q20_4='context for the 2nd US A and B and L'), caveat='Not 1863.')

add(id='HORSE-014', units=['us-cav-art-6ny'], field='conflict_riders', claim='CONFLICT, carried: a regimental history says that at Culpeper on 13 September 1863 Martin\'s 6th New York battery had "eight horses and four riders" to each piece, which does not read as the regulation detachment of eleven mounted cannoneers per gun.',
    lines=[q('MASS1CAV', 'each piece had eight horses and four riders', 'p. 171 (head "SUMMER ALONG THE RAPPAHANNOCK 171"; 13 September 1863)')],
    tier='inferred', tier_scope='a regimental history written long after; after Gettysburg; may count drivers and men of one gun only', rows=dict(Q20_4='CONFLICT with HORSE-001 and HORSE-005 for the 6th NY: scenario, no default chosen (Law cl. 6)'), caveat='Its own next sentence: "seven out of eight horses and three out of the four men of one gun were either killed or wounded".')

add(id='HORSE-015', units=['us-cav-art-2usa', 'us-cav-art-6ny', 'cs-cav-horse-art-breathed', 'cs-cav-horse-art-chew', 'cs-cav-horse-art-griffin', 'cs-cav-horse-art-hart', 'cs-cav-horse-art-mcgregor', 'cs-cav-horse-art-moorman'], field='officers', claim='Officers of the batteries named in the reports: Lieuts. Calef and Roder (Horse Battery A, 2nd US); Capt. Martin and Lieut. Wilson (6th NY); Lieuts. C. E. Ford and William Hoxton (Stuart Horse Artillery); the printed commanders of the organization tables.',
    lines=[q('OR27', 'Lieutenants Calef and Roder, of Horse Battery A', 'OR27-1-R372 Capt. J. C. Tidball, p. 1028'),
           q('OR27', 'Lieutenants [C. E.] Ford and [William] Hoxton, of the Stuart Horse Artillery', 'OR27-2-R565 Maj. Gen. J. E. B. Stuart, p. 684 (report of 9 June 1863)')],
    tier='documented', tier_scope='officers present with these batteries, June-July 1863', rows=dict(Q20_3='the record side of "an officer" is supported; the figure with an officer rank is a product item'), caveat='-')

add(id='HORSE-016', units=[JACK], field='label_only', claim='Jackson\'s (Charlottesville) battery of Jenkins\' cavalry brigade is called horse artillery ("Jackson\'s battery of horse artillery attached to Jenkins\' cavalry brigade"; "Brigade composed of the 14th, 16th, 17th, 21st and 22d regiments Virginia cavalry and Jackson\'s Battery of Horse Artillery"); it was added temporarily to Beckham\'s battalion after Gettysburg. No held text gives its mounting, arms, saddles or crew strength.',
    lines=[q('WISE2', 'with Stuart s Division there were now seven horse batteries', 'p. 706 (chapter XXXV opening; head 707 follows)'),
           q('OR27', 'Capt. Thomas E. Jackson', 'OR27-2-R424 organization of the army, p. ~285; OR27-3-D2062 p. ~1061 (listed under STUART HORSE ARTILLERY on 31 July 1863)')],
    tier='inferred', tier_scope='a label, no detail', rows=dict(Q20_3='none', Q20_4='none'), caveat='Failed lookup for mounting, arms and strength.')

add(id='HORSE-017', units=[HSEC], field='negative', claim='The section of Battery H, 3rd Pennsylvania Heavy Artillery (Rank\'s two guns) went with McIntosh and Irvin Gregg\'s brigades: "Rank\'s two guns and the Purnell Troop". It is a heavy-artillery section, not a horse battery by organization; no held text says its men were mounted or how they were armed.',
    lines=[q('PA3CAV', "together with Rank's two guns and the Purnell Troop", 'p. 266 (head "266 history of the third pennsylvania cavalry"; 1 and 2 July 1863)')],
    tier='inferred', tier_scope='presence with the cavalry only', rows=dict(Q20_3='none', Q20_4='none: a failed lookup; the section cannot be mounted by a record'), caveat='-')

add(id='HORSE-018', units=US8(), field='context', claim='Context, not a claim about arms: Hunt\'s report counts the horse artillery serving with the cavalry at 44 3-inch guns; Gibbon 1859 argues against arming cannoneers with revolvers or short rifles ("Let the rifles ... be given to the infantry, and the sabres and revolvers to the cavalry"): an opinion, and the 6th NY record of June 1863 shows revolvers in hand anyway.',
    lines=[q('OR27', 'This table excludes the Horse Artillery, 44 3-inch guns, serving with the cavalry', 'OR27-1-R028 Brig. Gen. H. J. Hunt, p. ~241 (240-241)'),
           q('GIBBON1859', 'Let the rifles, therefore, be given to the infantry, and the sabres and revolvers to the cavalry', 'p. 401 (head "TACTICS. 401")')],
    tier='inferred', tier_scope='context', rows=dict(Q20_3='negative context for a standard revolver and carbine; not a finding for July 1863'), caveat='-')

FAILED = [
 dict(id='FL-01', what='carbines issued to or carried by horse-artillery cannoneers of either army in 1863', result='failed: no held text says so. Scripted regex over 409 held text layers (about 1.5 GB): cannoneers/artillerymen/gunners/drivers within 150 characters of carbine(s)/sabre/saber/revolver/pistol either order; horse artillery/battery within 350 characters of the same arms words; battery names (Breathed, Chew, Griffin, Hart, McGregor, Moorman, Tidball, Robertson, Calef, Pennington, Randol, Heaton, Elder, Fuller, Daniels, Jackson) within 250 characters of the same. The only carbine-for-cannoneers statements are Wise II p. 727 (none in the outfit, Feb 1864) and a recommendation of 1864 for the Second Corps battalions (Wise II, index "Carbines, for cannoneers recommended").'),
 dict(id='FL-02', what='Ordnance returns of the Cavalry Corps horse batteries (arms on hand by battery)', result='failed: none held. OR27 parts 1 to 3 (or27_find.py): no return lists arms of a horse battery; Cooke\'s Brandy Station table (OR27-2-R566, p. ~716-720) counts captured arms by command with a garbled column head and a row "Stuart Horse Artillery"; it is not an issue return and was not used.'),
 dict(id='FL-03', what='Hunt\'s report on the organization of the horse artillery (men, horses, arms)', result='failed beyond the gun count: OR27-1-R028 p. ~241 prints 44 3-inch guns of horse artillery with the cavalry and names the two brigade commanders (p. 242); no mounting, arms or strength.'),
 dict(id='FL-04', what='saddle and bridle of the Confederate horse-artillery cannoneers', result='failed: no held text for any of the six batteries or Jackson\'s. SHSP vol. 25 (a western battery "made horse artillery, cannoneers being mounted on horse-back and having horse holders", saddles and bridles taken from a captured pile at Rome) is not a Gettysburg unit and was not used.'),
 dict(id='FL-05', what='crew strength of the Union horse batteries at Gettysburg (officers and men by battery)', result='failed: no held text prints it (OR27 has losses by brigade and gun counts only; the Instruction\'s 12 saddle horses per detachment is a regulation, not a return).'),
 dict(id='FL-06', what='battery-level statements of arms or mounting for 2nd US B and L, 2nd US M, 4th US E, 1st US E and G, 1st US K, 9th Michigan', result='failed: only the brigade-level (Robertson R368, Tidball R372) and regulation texts above; Calef\'s "our carbineers" (R374 p. 1033) are the cavalry, not the battery.'),
 dict(id='FL-07', what='gate list versus the record: Fuller\'s Battery C, 3rd US and Robertson\'s batteries', result='note: the gate\'s 15 horse batteries omit Fuller\'s (C, 3rd US, Tidball\'s brigade; with Huey\'s brigade at Manchester on 1-2 July per the 3rd Pennsylvania Cavalry history p. 266) and include the 9th Michigan; "4th US C" is not a horse battery (Artillery Reserve, Thomas).'),
]

def refind(src, quote):
    text, sha = TEXTS[src]
    return quote in text

def or27_verify(quote):
    r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'or27_find.py'), '--verify', quote], capture_output=True, text=True, cwd=ROOT)
    out = r.stdout.strip()
    if 'NOT FOUND' in out or not out:
        return None
    return [l.strip() for l in out.splitlines() if l.startswith('[OR')]

TEXTS = {k: load(v[0]) for k, v in SRC.items() if k != 'OR27'}
bad = []
for p in P:
    for ln in p['lines']:
        if ln['src'] == 'OR27':
            c = or27_verify(ln['quote'])
            ln['verified'] = bool(c); ln['tool_citation'] = c
            if not c: bad.append((p['id'], ln['quote']))
        else:
            ok = refind(ln['src'], ln['quote'])
            ln['verified'] = ok
            if not ok: bad.append((p['id'], ln['quote']))
if bad:
    for b in bad: print('NOT RE-FOUND', b, file=sys.stderr)
    sys.exit(1)
out = dict(schema='horse-artillery-staged-proposals-v1', date='2027-01-02', decision='DEC-HORSE-ARTY-1', note='Staged only: nothing here is entered in kit/, app/, history/ or render/. Tiers are proposals; pages are OCR running heads (leaf images not viewed). Every quote was re-found by this script (whitespace collapsed, hyphens joined) or by or27_find.py --verify.',
           sources={k: dict(path=v[0], description=v[1], sha256=TEXTS[k][1]) for k, v in SRC.items() if k != 'OR27'},
           proposals=P, failed_lookups=FAILED)
out['sources']['OR27'] = dict(path='tmp/library/or27 via tools/bt/or27_find.py', description=OR + ' parts 1-3 (held)')
json.dump(out, open(os.path.join(HERE, 'staged_proposals.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('ok', len(P), 'proposals', sum(len(p['lines']) for p in P), 'quotes re-found')
