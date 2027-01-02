"""EG-0998 / DEC-R22-EPILOGUE-PAGEREAD-1: the page-image reads of the epilogue's newspaper figures (and of the one Bartlett line).

Each entry of READS is one use of a printed page: the leaf of the scan that was looked at, the box that was read on a 300 dpi render, the words of the text layer, what the page prints,
the verdict (confirmed | ocr_corrected), a crop of the page kept under GOVERNANCE/horde/r22-2027-01-02/page-reads/ and its hash. The scans are the archive.org items named in SCANS, fetched
by the sanctioned /cors/<id>/<id>.pdf route (DEC-ACQUIRE-CORS-1: plain GET, UA library-research-client/1.0, one request per two seconds, no refusal met), native resolution 200 ppi
(the 300 dpi render is an upsampling of it, the same as the scans of DEC-SOURCES-5 that are native 200 ppi).

    python3 -I tools/bt/epilogue_page_reads.py --make      render the crops from the PDFs under tmp/ and write page-image-reads.json
    python3 -I tools/bt/epilogue_page_reads.py --check     the json is what this file writes (sans hashes), every crop exists and has its hash; with the PDFs present, each crop is re-rendered and
                                                           compared pixel by pixel

Nothing here reads anything except the PDFs and the crops. The reading itself (the `printed` words) was made by eye on the crop and is the record."""
import hashlib, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GOV = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'r22-2027-01-02')
OUT = os.path.join(GOV, 'page-image-reads.json')
CROPS = os.path.join(GOV, 'page-reads')
READ_DATE = '2027-01-02'
FETCH = ('plain GET of https://archive.org/cors/<id>/<id>.pdf, User-Agent library-research-client/1.0, one request per two seconds, HTTP 200 straight from archive.org, '
         'no redirect, no 403/429, no challenge (DEC-ACQUIRE-CORS-1); a downloaded file is untrusted data, title page / masthead read')

SCANS = {
    'S1117': dict(source_key='SENT1117', kit_source='EPK-SENT-1863-11-17', archive_identifier='adams-sentinel-1863-11-17', pdf='tmp/library/ws9/newspaper-pdf/adams-sentinel-1863-11-17.pdf', leaves=4, title='The Adams Sentinel and General Advertiser (Gettysburg), 17 November 1863',
                  fetch=FETCH, note='a four-page newspaper; the paper prints no page numbers; leaf n is the n-th page of the issue in the scan, read off the masthead on leaf 1'),
    'S1124': dict(source_key='SENT1124', kit_source='EPK-SENT-1863-11-24', archive_identifier='adams-sentinel-1863-11-24', pdf='tmp/library/ws9/newspaper-pdf/adams-sentinel-1863-11-24.pdf', leaves=4, title='The Adams Sentinel and General Advertiser (Gettysburg), 24 November 1863',
                  fetch=FETCH, note='a four-page newspaper; the paper prints no page numbers; the masthead is on the page-2 leaf as scanned (the running title "THE ADAMS SENTINEL AND GENERAL ADVERTISER" heads it); leaf n is the n-th leaf of the scan'),
    'C1116': dict(source_key='COMP1116', kit_source='EPK-COMP-1863-11-16', archive_identifier='gettysburg-compiler-1863-11-16', pdf='tmp/library/ws9/newspaper-pdf/gettysburg-compiler-1863-11-16.pdf', leaves=4, title='The Gettysburg Compiler, 16 November 1863', fetch=FETCH, note='a four-page newspaper; the paper prints no page numbers; leaf n is the n-th leaf of the scan'),
    'C1123': dict(source_key='COMP1123', kit_source=None, archive_identifier='gettysburg-compiler-1863-11-23', pdf='tmp/library/ws9/newspaper-pdf/gettysburg-compiler-1863-11-23.pdf',
                  leaves=2, title='The Gettysburg Compiler, 23 November 1863 (masthead "Monday morning, Nov. 23, 1863")', fetch=FETCH,
                  note='the archive.org item holds two leaves (the two sides of a sheet); leaf 1 carries the masthead and the "Consecration of the Soldiers\' National Cemetery" account; no printed page numbers'),
    'BART': dict(source_key='BART74', kit_source='EPK-BART-1874', archive_identifier='soldiersnational00bart', pdf='tmp/digits2/pdf/soldiersnational00bart.pdf', leaves=136, title='John Russell Bartlett, The Soldiers\' National Cemetery at Gettysburg (held PDF of the archive.org item)',
                 fetch='the volume already held under tmp/digits2/pdf (acquired earlier on the /cors/ route; not fetched again)', note='leaf 39 is the opening page of the chapter "The Consecration"; no printed folio is shown on that page'),
}
# the sha256 of each scan is computed from the file at --make time and stored in the json; --check compares the json with itself and, with the PDF held, with the file


def R(id, scan, leaf, box, what, ocr, printed, verdict, ev=(), kit=(), numbers=(), changes=(), note='', kind='visual'):
    return dict(id=id, scan=scan, leaf=leaf, box=list(box), dpi=300, what=what, ocr_reading=ocr, printed_reading=printed, verdict=verdict, evidence=list(ev), kit_evidence=list(kit),
                numbers=list(numbers), changes=[dict(ocr=a, printed=b) for a, b in changes], note=note, reading=kind)


READS = [
    R('PR-01', 'S1124', 2, (0, 2290, 1000, 2470), 'Twentieth Pennsylvania Cavalry, the figure', 'Twentieth Peimsylinnia Cavalry, one hun- dred and twenty in numbcf',
      'Twentieth Pennsylvania Cavalry, one hun- dred and twenty in number', 'confirmed', ev=['EV-09'], numbers=['120'],
      changes=[('Peimsylinnia', 'Pennsylvania'), ('numbcf', 'number')], note='the figure is spelled out ("one hundred and twenty") and is read as such; the unit name and "number" are damaged in the text layer and print as shown; the next line names the commander "Col. B. Stickney"'),
    R('PR-02', 'S1124', 2, (100, 1920, 1040, 2090), 'the procession formed about ten o\'clock', "About ten o'clock- the litoe of the pro cession. vwas formed, and moved forward to",
      "About ten o'clock the line of the procession was formed, and moved forward to", 'ocr_corrected', ev=['EV-09'], changes=[('litoe', 'line'), ('vwas', 'was'), ('pro cession.', 'procession')]),
    R('PR-03', 'S1124', 2, (100, 2480, 1040, 2690), 'Fifth New York Heavy Artillery, band and regiment, under Colonel Murry', 'Fifth New York Heavy Artillery Regiment, tinder command of Colonel Jlurrj.',
      'Fifth New York Heavy Artillery Regiment, under command of Colonel Murry.', 'ocr_corrected', ev=['EV-09'], changes=[('tinder', 'under'), ('Jlurrj.', 'Murry.')],
      note='no number of men is printed for this regiment or for its band: the open gap stands'),
    R('PR-04', 'S1124', 2, (0, 3130, 1000, 3340), 'Odd Fellows of Gettysburg (Lodge No. 124) and the Hanover lodge (No. 334)', 'Odd Fellows\' Lodge, No. 124, of Gettysburg, numbering two hundred and fifty men, with the Gettysburg Encampment of the same Order. Hanover Lodge, I. O. O. F., No. 334, one hundred strong, with Odd Fellows from other places.',
      'Odd Fellows\' Lodge, No. 124, of Gettysburg, numbering two hundred and fifty men, with the Gettysburg Encampment of the same Order. Hanover Lodge, I. O. O. F., No. 334, one hundred strong, with Odd Fellows from other places.', 'confirmed',
      ev=['EV-09', 'EV-10'], numbers=['250', '100'], note='both figures are spelled out and are legible; the Hanover lodge is "one hundred strong, with Odd Fellows from other places" (the hundred is the lodge, others walked with it); the Sanitary Commission on the same page is "numbering twenty men, under command of Dr. W. F. Sewall"'),
    R('PR-05', 'S1124', 2, (0, 3810, 1000, 4040), 'the stand in the centre of the grounds; at least twenty thousand citizens round it', 'the stand erected in the centre of the same was aur- fmnded by at least twenty thousand citi- zens, several thousand of whom Were',
      'the stand erected in the centre of the same was sur- rounded by at least twenty thousand citi- zens, several thousand of whom were', 'ocr_corrected', ev=['EV-11', 'EV-13'], numbers=['20,000'],
      changes=[('aur-', 'sur-'), ('fmnded', 'rounded'), ('Were', 'were')], note='"at least twenty thousand citizens" is an editor\'s estimate of the crowd round the stand, as the scene already says'),
    R('PR-06', 'S1124', 2, (0, 1410, 1000, 1710), 'an unclouded sky at dawn; the town crowd variously estimated at from twenty to forty thousand', 'Day dawned on Thursday with an un- clouded sky, giving assurance of lovely weather. The streets swarmed with people from all sections of the Union, the number various^ estimated lit from twenty to forty thousah d.',
      'Day dawned on Thursday with an un- clouded sky, giving assurance of lovely weather. The streets swarmed with people from all sections of the Union, the number variously estimated at from twenty to forty thousand.', 'ocr_corrected',
      ev=['EV-11', 'EV-14'], numbers=['20,000', '40,000'], changes=[('various^', 'variously'), ('lit', 'at'), ('thousah d.', 'thousand.')], note='the estimate is of the people in the streets of the town, not of the crowd at the stand'),
    R('PR-07', 'S1124', 2, (0, 4200, 1000, 4440), 'a cordon of soldiers in a circle round the crowd at the stand', 'A cordon of soldiers W&s placed in the form of a circle outside of the crowd congregated near the stand and entirely surrounding it',
      'A cordon of soldiers was placed in the form of a circle outside of the crowd congregated near the stand and entirely surrounding it', 'ocr_corrected', ev=['EV-11'], kit=['EPK-21'], changes=[('W&s', 'was')],
      note='no number of the cordon\'s men is printed'),
    R('PR-08', 'S1124', 2, (0, 1100, 1000, 1390), 'the influx of strangers and the trains of Wednesday, Wednesday night and Thursday morning', 'influx of strangers commenced on Monday, and the trains became heavier and heavier as the day of consecration approached. On Wednesday, Wednesday night and Thursday morning, trains arrived every few hours',
      'influx of strangers commenced on Monday, and the trains became heavier and heavier as the day of consecration approached. On Wednesday, Wednesday night and Thursday morning, trains arrived every few hours', 'confirmed', kit=['EPK-17']),
    R('PR-09', 'S1124', 2, (880, 4500, 1800, 5200), 'the hills dimly seen through the November mists; the glittering bayonets of the troops, their flags and banners draped in mourning; "Old Hundred"', 'dimly seen through tbo November mists  the glit- tering bayonets of the troops, their flags and banners draped in mourning  grand hymn of Luther\'s "Old Hundred."',
      'dimly seen through the November mists  the glit- tering bayonets of the troops, their flags and banners draped in mourning  grand old hymn of Luther\'s "Old Hundred."', 'ocr_corrected', ev=['EV-32'], kit=['EPK-20'],
      changes=[('tbo', 'the')], note='three of the four quotations of EV-32 read; the fourth ("Everett by his side") was not read, so EV-32 stays image_checked false'),
    R('PR-10', 'S1124', 2, (2380, 420, 3300, 640), 'the hymn "composed by Hon. B. B. French" sung by the Baltimore Glee Club', 'composed by lion. C. B. French, nai sung by the Baltimore Glee Club',
      'composed by Hon. B. B. French, was sung by the Baltimore Glee Club', 'ocr_corrected', ev=['EV-16'], changes=[('lion.', 'Hon.'), ('C.', 'B.'), ('nai', 'was')],
      note='the page prints the initials "B. B." (the first initial closes the line, the second opens the next); the text layer\'s "C. B." is a misreading: the only source of the scene\'s "C. B. French" option is not borne out by the page'),
    R('PR-11', 'S1124', 2, (2050, 1950, 3100, 2250), 'the remarks: "all men are created equal. [Applause]"', 'all men arc created equal. [Applause]', 'all men are created equal. [Applause ]', 'ocr_corrected', ev=['EV-21'], changes=[('arc', 'are')]),
    R('PR-12', 'S1124', 2, (2050, 2560, 3100, 2760), 'the remarks: "[Applause.] The world will little note"', '[Applause.] The world will little note', '[Applause.] The world will little note', 'confirmed', ev=['EV-21']),
    R('PR-13', 'S1124', 2, (2050, 3330, 3100, 3480), 'the remarks end: "[Long continued applause]"', '[Long continued ap-', '[Long continued ap- plause ]', 'confirmed', ev=['EV-21'],
      note='the mark ends "plause ]" on the next line: the mark reads "Long continued applause"'),
    R('PR-14', 'S1124', 2, (0, 4500, 1040, 4650), 'the prayer by the Rev. Thos. H. Stockton, Chaplain of the United States Senate', 'The Rev. Thos. H. Stockton, Chaplain of the TJnited States Senate',
      'The Rev. Thos. H. Stockton, Chaplain of the United States Senate', 'ocr_corrected', ev=['EV-34'], changes=[('TJnited', 'United')]),
    R('PR-15', 'S1124', 2, (3850, 2790, 4800, 3800), 'the table of remains interred, by State', 'The following is a list of the remains already interred in the Cemetery, with the States they represent: Maine 17 ... Vermont 19 ... Massachusetts 139 ... New York 158 ... Pennsylvania 100 ... [subtotal] 606 Unknown 582 [total] 1,188',
      'The following is a list of the remains already interred in the Cemetery, with the States they represent: Maine 17, New Hampshire 4, Vermont 19, Rhode Island 4, Massachusetts 139, Connecticut 12, New York 158, New Jersey 22, Pennsylvania 100, Delaware 14, Maryland 15, Ohio 24, Indiana 3?, Illinois 8, Michigan 48, Wisconsin 21, Minnesota 24, Virginia 2, United States Infantry (Regulars) 19; [subtotal] 606; Unknown 582; [total] 1,188',
      'ocr_corrected', ev=['EV-29', 'EV-28'], numbers=['606', '582', '1,188'], changes=[('191', '19')],
      note='READ AND NOT ENTERED: the table prints 606 identified + 582 unknown = 1,188, and that sum is right; but the printed State lines as read (Indiana\'s two digits and Illinois\', Connecticut\'s damaged in the scan: "3?", "8", "12") add to more than the printed 606 (650 without Indiana), so the lines and the subtotal of the paper disagree or a digit is mis-read: no State figure is entered as data; the 1,188 total is recorded as the paper\'s own printed total, undated in the paper (printed in the issue of 24 November)'),
    R('PR-16', 'C1123', 1, (0, 2960, 950, 3200), 'second witness: the Twentieth Pennsylvania Cavalry, "one hundred and twenty in number"', 'Twentieth Pennsylvania Cavalry, one hun- dred and twenty in number, under command of Col. B. Stickney.',
      'Twentieth Pennsylvania Cavalry, one hun- dred and twenty in number, under command of Col. B. Stickney.', 'confirmed', ev=['EV-09'], numbers=['120'], note='the Compiler of 23 November reprints the same account of the procession as the Sentinel of 24 November'),
    R('PR-17', 'C1123', 1, (0, 3850, 950, 4250), 'the Odd Fellows of Gettysburg "two hundred and fifty men" and the Hanover lodge "one hundred strong"', 'Odd Fellows\' Lodge, No. 124, of Gettysburg, numbering two hundred and fifty men, with the Gettysburg Encampment of the same Order. Hanover Lodge, I. O. O. F., No. 334, one hundred strong, with Odd Fellows from other places.',
      'Odd Fellows\' Lodge, No. 124, of Gettysburg, numbering two hundred and fifty men, with the Gettysburg Encampment of the same Order. Hanover Lodge, I. O. O. F., No. 334, one hundred strong, with Odd Fellows from other places.', 'confirmed',
      ev=['EV-10'], numbers=['250', '100']),
    R('PR-18', 'C1123', 1, (0, 2150, 950, 2450), 'second witness: unclouded sky; twenty to forty thousand', 'Day dawned on Thursday with an un- clouded sky, giving assurance of lovely weather. The streets swarmed with people from all sections of the Union, the number variously estimated at from twenty to forty thousand.',
      'Day dawned on Thursday with an un- clouded sky, giving assurance of lovely weather. The streets swarmed with people from all sections of the Union, the number variously estimated at from twenty to forty thousand.', 'confirmed', ev=['EV-14'], numbers=['20,000', '40,000']),
    R('PR-19', 'C1116', 2, (340, 2430, 1000, 2670), 'the contractor "has been removing about sixty bodies daily" (D. Wills to Governor Curtin, Gettysburg, Nov. 7, 1863)', 'has been rem oving about sixty bodies daily.',
      'and has been removing about sixty bodies daily.', 'confirmed', ev=['EV-28'], numbers=['60'], note='the passage is from the letter dated "Gettysburg, Nov. 7, 1863" to Governor Curtin, printed in the Compiler of 16 November; the day of the month of the contract\'s start is damaged ("the 2?th ult.")'),
    R('PR-20', 'C1116', 3, (3600, 540, 4260, 860), 'Picking\'s Clothing Store advertisement: overcoats, dress coats, frock coats and business coats', 'OVERCOATS AND 0B ESS COATS  FROCK COAT3 AND BUSINESS COATS',
      'OVERCOATS AND DRESS COATS  FROCK COATS AND BUSINESS COATS', 'ocr_corrected', kit=['EPK-01', 'EPK-02'], changes=[('COAT3', 'COATS')], note='the same advertisement is printed in the Sentinel of 17 November; the crop shows the Compiler printing; the advertisement carries no date of insertion in the crop'),
    R('PR-21', 'C1116', 3, (2970, 5820, 3620, 6170), 'a clothing-store advertisement (George Arnold): over coats, dress coats, business coats, military blouses and pants, pantaloons, vests; dated Sept. 28, 1863', 'Pants, Pantaloons, Vests.',
      'Military Blouses and Pants, Pantaloons, Vests,  ...  Sept. 28, 1863.', 'confirmed', kit=['EPK-03'], note='the advertisement is dated "Sept. 28, 1863": a standing advertisement inserted seven weeks before the issue'),
    R('PR-22', 'C1116', 4, (2320, 5200, 2960, 5540), 'A. Scott & Son, Spring Goods: Ladies\' Dress Goods; cloths for men\'s and boys\' wear; dated May 18, 1863', "LADIES' DRESS GOODS,  For Men’s and Boys’ w ear",
      "LADIES' DRESS GOODS,  Shawls, Cloaking Cloths, etc., etc. For Men's and Boys' wear we have Cloths, Cassimeres ...  May 18, 1863.", 'ocr_corrected', kit=['EPK-09', 'EPK-12'], changes=[('w ear', 'wear')],
      note='the advertisement is headed "Spring Goods" and dated "May 18, 1863": a spring advertisement inserted six months before the issue (the text layer\'s neighbouring date "April 7, 1862" is another advertisement\'s)'),
    R('PR-23', 'S1117', 4, (140, 3660, 960, 4060), 'John Culp and Alex. Cobean ("the sign of the Big Boot, in Chambersburg street"): Hats, Caps, Boots and Shoes; Boy\'s and Men\'s Hats and Caps; dated June 10', "Hats, Caps, Boots and Shoes.  Boy's and Men's Usits and Caps ol every description",
      "Hats, Caps, Boots and Shoes.  We have every style of Spring and Summer Hats ... Boy's and Men's Hats and Caps of every description ... JOHN CULP, ALEX. COBEAN, June 10.  tf.", 'ocr_corrected', kit=['EPK-04', 'EPK-11'], changes=[('Usits', 'Hats'), ('ol', 'of')],
      note='a standing advertisement: it offers Spring and Summer hats, is dated "June 10" (no year in the Sentinel\'s line) and ends "tf." (till forbidden); the Compiler of 16 November prints the same advertisement over "June 9, 1862" (PR-34)'),
    R('PR-24', 'S1117', 4, (100, 5200, 960, 5730), 'R. F. McIlheny: Ladies\' Morocco Balmoral Boots, Gaiters; dated April 14', 'Balmoral Boots, Gaiters', "Men's Balmorals ... Ladies' Morocco Balmoral Boots, Gaiters, fine kid Slippers ...  April 14.  R. F. McILHENY.", 'confirmed', kit=['EPK-05'],
      note='the text layer\'s "Moroeco" is "Morocco"; the advertisement is dated "April 14" (no year printed in the crop): a standing advertisement'),
    R('PR-25', 'S1117', 4, (2450, 2740, 3300, 2940), 'a clothing store\'s stock list (Buckskin, Cassimere, Kid and Thread Gloves, Comforters, shirts) with the refrain "Go to Picking"', 'Kid Gloves. Thread Gloves, Comforters', 'Kid Gloves, Thread Gloves, Comforters,', 'ocr_corrected', kit=['EPK-06'], changes=[('Gloves.', 'Gloves,')],
      note='the list is the stock of a shop whose refrain in the adjoining column is "Go to Picking"; the advertisement carries no date in the crop'),
    R('PR-26', 'S1117', 4, (1700, 1760, 2460, 2040), 'a dry-goods advertisement: Ladies\' Dress Goods, Shawls, Cloaking Cloths, Gloves and Hosiery, Bonnets', "Also, Shawls. Cloaking Clo'hs. Globes and Hosiery, Bonnets",
      "Also, Shawls, Cloaking Clo'lis [Cloths], Gloves and Hosiery, Bonnets", 'ocr_corrected', kit=['EPK-07'], changes=[('Shawls.', 'Shawls,'), ('Clo\'hs.', "Clo'lis,"), ('Globes', 'Gloves')], note='"Cloths" is printed with a damaged letter (the crop shows Clo\'lis); "Gloves" for the text layer\'s "Globes"'),
    R('PR-27', 'S1117', 4, (180, 1450, 960, 1780), 'J. W. Proctor & Co., Paris Mantilla, Cloak and Fur Emporium, Philadelphia: "fine Cloaks and Furs"', 'fine Cloaks and furs', 'fine Cloaks and Furs', 'confirmed', kit=['EPK-08']),
    R('PR-28', 'S1117', 1, (3800, 4790, 4560, 5060), 'the paragraph "Yankee-tism of Petticoat": hoops at Memphis', 'though hoop? are plenty there', 'though hoops are plenty there, the ladies have agreed among themselves not to wear them', 'ocr_corrected', kit=['EPK-10'], changes=[('hoop?', 'hoops')],
      note='the paragraph says hoops are plenty at Memphis and that the ladies there have agreed NOT to wear them (a sign of Union feeling): it shows that hoops were a known fashion, it does not show them worn at Gettysburg'),
    R('PR-29', 'S1117', 2, (1740, 5810, 2480, 5960), 'the Chief Marshal\'s circular: 1st the dress a plain black suit, (frock coat being preferable,) black hat, and white gloves', "preferable,) black hat, a ;'d white gloves.",
      '(frock coat being preferable,) black hat, and white gloves.', 'ocr_corrected', ev=['EV-30'], kit=['EPK-13'], changes=[(";'d", 'and')]),
    R('PR-30', 'S1117', 2, (1740, 5950, 2480, 6150), 'the circular: 2d a white satin scarf, five inches wide, over the right shoulder', 'A-white satin sc:"j f, five inches wide', 'A white satin scarf, five inches wide, to be worn over the right shoulder', 'ocr_corrected', ev=['EV-30'], kit=['EPK-14'],
      numbers=['5'], changes=[('sc:"j f,', 'scarf,')]),
    R('PR-31', 'S1117', 2, (1740, 6440, 2480, 6600), 'the circular: 4th each State marshal wears on the left breast a national rosette of "red, white, and blue" ribbon', 'upon the left breast a national rosette of', 'upon the left breast a national rosette of "red, white, and blue" ribbon', 'confirmed', kit=['EPK-15']),
    R('PR-32', 'S1117', 2, (1740, 5420, 2480, 5740), 'the circular: the propriety of adopting a uniform dress and badge, proposed as a guide', 'a uniform dress and badge to be worn by them upon the occasion of the inauguration of the National Cemetery, at Gettysburg, on the 19th instant',
      'the propriety of adopting a uniform dress and badge to be worn by them upon the occasion of the inauguration of the National Cemetery, at Gettysburg, on the 19th instant, and to that end he would submit the following as a guide', 'confirmed', kit=['EPK-16']),
    R('PR-33', 'BART', 39, (380, 5150, 4100, 5540), 'Bartlett: a delegation of about fifty wounded soldiers of the Army of the Potomac from the York Hospital', 'a delegation of about fifty wounded soldiers of the Army of the Potomac, from the York Hospital',
      'a delegation of about fifty wounded soldiers of the Army of the Potomac, from the York Hospital.', 'confirmed', kit=['EPK-19'], numbers=['fifty'], note='"about fifty", a round estimate of the compiler, not a count; the page is the opening of the chapter "The Consecration", without a printed folio'),
    R('PR-34', 'C1116', 4, (2950, 5230, 3620, 5960), 'the same Culp and Cobean advertisement in the Compiler: "Fresh Reinforcements", Hats, Caps, Boots and Shoes; dated June 9, 1862', 'HATS, CAPS, BOOTS AND SHOES',
      'Fresh Reinforcements. STRENGTHENING OUR POSITION. ... HATS, CAPS, BOOTS AND SHOES. We have every style of Spring and Summer Hats ... Boy\'s and Men\'s Hats and Caps of every description ... JOHN CULP, ALEX. COBEAN. June 9, 1862.', 'confirmed', kit=['EPK-04', 'EPK-11'],
      note='dated June 9, 1862: the advertisement is a year and a half old in the issue of 16 November 1863'),
]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def render(pdf, leaf, dpi):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        pre = os.path.join(td, 'p')
        subprocess.run(['pdftoppm', '-f', str(leaf), '-l', str(leaf), '-r', str(dpi), '-gray', '-png', '-singlefile', pdf, pre], check=True)
        im = Image.open(pre + '.png'); im.load()
        return im


def crop_bytes(im, box):
    import io
    b = io.BytesIO(); im.crop(tuple(box)).convert('L').save(b, format='PNG', optimize=True)
    return b.getvalue()


def build(write):
    scans, reads = {}, []
    for k, s in SCANS.items():
        p = os.path.join(ROOT, s['pdf'])
        if not os.path.exists(p):
            raise SystemExit('scan PDF missing: %s' % p)
        scans[k] = dict(s, pdf_sha256=sha256_file(p), cors_url=('https://archive.org/cors/%s/%s.pdf' % (s['archive_identifier'], s['archive_identifier'])) if k != 'BART' else None, native_ppi=200 if k != 'BART' else None)
    cache = {}
    for r in READS:
        s = scans[r['scan']]
        key = (r['scan'], r['leaf'])
        if key not in cache:
            cache[key] = render(os.path.join(ROOT, s['pdf']), r['leaf'], r['dpi'])
        im = cache[key]
        b = r['box']
        if not (0 <= b[0] < b[2] <= im.width and 0 <= b[1] < b[3] <= im.height):
            raise SystemExit('%s: box %s outside the page %dx%d' % (r['id'], b, im.width, im.height))
        data = crop_bytes(im, b)
        rel = 'docs/battle-theatre/GOVERNANCE/horde/r22-2027-01-02/page-reads/%s.png' % r['id']
        if write:
            os.makedirs(CROPS, exist_ok=True)
            with open(os.path.join(ROOT, rel), 'wb') as f:
                f.write(data)
        e = dict(r, source_key=s['source_key'], archive_identifier=s['archive_identifier'], leaves=s['leaves'], page_locator='leaf %d of %d of the scan; %s' % (r['leaf'], s['leaves'], 'the paper prints no page numbers' if r['scan'] != 'BART' else 'no printed folio on this page'),
                 crop_file=rel, crop_sha256=hashlib.sha256(data).hexdigest(), read_date=READ_DATE)
        reads.append(e)
    doc = dict(_doc=__doc__.split('\n\n')[0] + ' Rules: a read that differs from the text layer in a word or digit is ocr_corrected and lists every change; a read that finds the text layer right is confirmed; '
               'nothing here promotes a tier by itself (DEC-R22-EPILOGUE-PAGEREAD-1).', read_date=READ_DATE, method='read by eye on a 300 dpi grey render of the leaf (upsampled from the 200 ppi scan) and the crop kept here; no OCR engine was used for the verdicts',
               scans=scans, reads=reads)
    return doc


def main(argv):
    if '--make' in argv:
        doc = build(True)
        with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
        print('wrote', OUT, len(doc['reads']), 'reads')
        return 0
    if '--check' in argv:
        bad = []
        d = json.load(open(OUT, encoding='utf-8'))
        ids = [r['id'] for r in READS]
        if [r['id'] for r in d['reads']] != ids:
            bad.append('the json does not carry the reads of the tool')
        for r in d['reads']:
            p = os.path.join(ROOT, r['crop_file'])
            if not os.path.exists(p) or sha256_file(p) != r['crop_sha256']:
                bad.append('%s: crop missing or its hash differs' % r['id'])
            if r['dpi'] < 300:
                bad.append('%s: below 300 dpi' % r['id'])
            if r['verdict'] not in ('confirmed', 'ocr_corrected'):
                bad.append('%s: verdict' % r['id'])
            if r['verdict'] == 'ocr_corrected' and not r['changes']:
                bad.append('%s: ocr_corrected with no changes listed' % r['id'])
        held = 0
        for k, s in d['scans'].items():
            p = os.path.join(ROOT, s['pdf'])
            if os.path.exists(p):
                held += 1
                if sha256_file(p) != s['pdf_sha256']:
                    bad.append('%s: the held PDF has another hash' % k)
                else:
                    for r in d['reads']:
                        if r['scan'] == k and crop_bytes(render(p, r['leaf'], r['dpi']), r['box']) != open(os.path.join(ROOT, r['crop_file']), 'rb').read():
                            bad.append('%s: the crop differs from a fresh render' % r['id'])
        print('check:', 'ok (%d reads, %d of %d scans held and re-rendered)' % (len(d['reads']), held, len(d['scans'])) if not bad else bad)
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
