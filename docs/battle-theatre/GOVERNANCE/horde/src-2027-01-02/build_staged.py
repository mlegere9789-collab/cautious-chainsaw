"""Builds staged_proposals.json: every quote is re-found in the named text layer (whitespace normalised, line-end hyphens joined) before it is written; a quote that is not re-found aborts.
usage: python3 -I build_staged.py  (reads tmp/src-new2 and the held tmp/library; writes staged_proposals.json next to this file). Nothing here touches kit/, app/, history/ or render/."""
import os, re, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
TMP = os.environ.get('SRC_TMP', '/home/user/cautious-chainsaw/tmp')
def load(rel):
    raw = open(os.path.join(TMP, rel), encoding='utf-8', errors='replace', newline='').read()
    return raw, re.sub(r'\s+', ' ', re.sub(r'-\s*\n\s*', '', raw)), hashlib.sha256(raw.encode('utf-8')).hexdigest()
SRC = {
 'PA2-1914': ('library/misc/pennsgettysburg02reynrich_djvu.txt', 'pennsgettysburg02reynrich', 'Pennsylvania at Gettysburg, vol. II, ceremonies at the dedication of the monuments, ed. J. P. Nicholson, 1914 edition (title leaf read in the text layer: VOLUME II 1914); held since earlier lanes'),
 'PA2-1904': ('src-new2/pennsylvaniaatge01lcpenn_djvu.txt', 'pennsylvaniaatge01lcpenn', 'Pennsylvania at Gettysburg, vol. II, 1904 edition (title leaf read in the text layer: VOLUME II 1904), acquired 2027-01-02 on the DEC-ACQUIRE-CORS-1 route'),
 'CV31': ('src-new2/confederateveter31cunn_djvu.txt', 'confederateveter31cunn', 'Confederate Veteran vol. XXXI (1923), Broadfoot reprint scan; volume year read on the title leaves (1923/1922)'),
 'MOSBY1908': ('src-new2/stuartscavalryi00singgoog_djvu.txt', 'stuartscavalryi00singgoog', "Stuart's Cavalry in the Gettysburg Campaign (Moffat, Yard & Co., 1908; title leaf and copyright line read in the text layer; Google scan)"),
}
# (id, unit, field, source key, quote list, page note, proposal)
ITEMS = [
 dict(id='SRC4-001', unit='us-12c-art-pae', unit_name='PA E (Independent Battery E, Pennsylvania Light Artillery, Knap\'s; table commander Charles A. Atwell)', field='strength', closes_gap=True,
      lines=[
       dict(src='PA2-1914', quotes=['the following statement of the effective strength of Battery "E,"', 'Pennsylvania Artillery at the battle of Gettysburg, compiled from the best information afforded by the records of this office, viz: 4 officers and 135 men.'],
            page='letter of the Adjutant General\'s Office, War Department, 26 June 1888 (R. C. Drum) to Col. John P. Nicholson; printed pp. 1061-1062 of the 1914 edition (running head "1062 Pennsylvania at Gettysburg" falls inside the sentence; pages read from the OCR running heads, scan image not viewed)'),
       dict(src='PA2-1914', quotes=['Strength at Gettysburg. Four (4) officers and 135 men. Loss at Gettysburg: Three (3) men wounded.'],
            page='letter of the Adjutant General\'s Office, 28 January 1890 (J. C. Kelton) "relative to Battery E (Knap\'s) Pennsylvania Light Artillery"; about p. 1158 of the 1914 edition (head 1158 about 1,100 characters before; OCR)'),
       dict(src='PA2-1914', quotes=['Present at Gettysburg 4 officers and 135 men Wounded 3 men'],
            page='monument text of "BATTERY E Knap\'s Penna. Light Artillery", p. 1049 of the 1914 edition (between the heads 1049 and 1050)'),
       dict(src='PA2-1904', quotes=['Pennsylvania Artillery at the battle of Gettysburg, compiled from the best information afforded by the records of this office, viz: 4 officers and 135 men.', 'Present at Gettysburg 4 officers and 135 men Wounded'],
            page='the same letter of 26 June 1888 (head "946 Pennsylvania at Gettysburg" inside the sentence) and the monument text (about pp. 1151-1152) in the 1904 edition: a second, independent edition of the same record'),
      ],
      proposal=dict(basis='effective_total (the 1888 letter: "effective strength"); the 1890 letter and the monument text say "strength at Gettysburg" / "present at Gettysburg"', men='officers_and_men', low=139, high=139, officers=4, enlisted=135, as_of='1863-07-01/1863-07-03 (the letters say "at the battle of Gettysburg", no day)', tier='documented',
                    tier_note='An official compilation of the Adjutant General\'s Office from its records (1888, repeated 1890) printed in the state commission\'s volume, a non-lead class; three statements in two editions agree. The lane that enters it decides documented vs inferred under the kit rules (a compilation 25 years after the event).')),
 dict(id='SRC4-002', unit='cs-3c-heth-davis-11ms', unit_name='11th MS (Davis\'s brigade, Heth\'s division; table commander F. M. Green)', field='strength', closes_gap=True,
      lines=[dict(src='CV31', quotes=['The ten companies had in battle an aggregate of 350; killed, 103; wounded, 166; captured unwounded, 41; total company casualties, 310; escaped unwounded, 40; besides field officers.', 'Col. F. M. Green and Maj. R. 0. Reynolds, the only field officers present, were wounded.', 'LOSSES OF THE ELEVENTH MISSISSIPPI REGIMENT AT GETTYSBURG. BY BAXTER M\u2019FARLAND, ABERDEEN, MISS.'],
                  page='Confederate Veteran vol. XXXI (1923), article "Losses of the Eleventh Mississippi Regiment at Gettysburg" by Baxter McFarland, about pp. 258-260; the aggregate sentence follows the running head 260 (OCR; scan not viewed). The article lists company aggregates "in battle" for Companies C to K and A+B (29, 55, 37, 34, 24, 37, 45, 39, 50) from participants\' information.')],
      proposal=dict(basis='taken_into_action (company aggregates "in battle", 3 July 1863)', men='not_stated (ten companies; "besides field officers", two present: Col. Green and Maj. Reynolds)', low=350, high=352, as_of='1863-07-03', tier='inferred',
                    tier_note='A compilation of 1923 from participants\' information, not a return; says so ("the unfortunate absence of the usual official statements"). Company figures sum to 350 as printed (29+55+37+34+24+37+45+39+50 = 350 with A and B together at 50). Supports a strength for the charge of 3 July only; the regiment was not in the battle of 1 July.')),
 dict(id='SRC4-003', unit='cs-cav-jenkins-14va', unit_name='14th VA Cavalry (Jenkins\'s brigade)', field='strength', closes_gap=True,
      lines=[dict(src='CV31', quotes=['The 14th was made up of seven companies from down the valley counties, two companies from Greenbrier County, now West Virginia, and one company from Charlotte County, Va., and numbered about 1,100 men.'],
                  page='Confederate Veteran vol. XXXI (1923), "First Blood Shed in Pennsylvania" by George W. Wilson, Raphine, Va., p. 409 (running head 409 precedes the title; OCR). Says the regiment was formed at Salem and assigned to Jenkins\'s brigade in May 1863; the figure is a 1923 recollection of its size at that time')],
      proposal=dict(basis='estimate_in_report ("about"), recollection', men='not_stated', low=1100, high=1100, as_of='1863-05 (formation; six weeks before the campaign)', tier='inferred', tier_note='A participant\'s recollection after 60 years, round, for the regiment at formation, not at Gettysburg; a regiment of ten companies at 1,100 is high against the brigade figures (3,200-3,800 for five units) and should be entered as a marked conflicting alternative, not as the default.')),
 dict(id='SRC4-004', unit='cs-cav-jenkins-14va', unit_name='14th VA Cavalry (Jenkins\'s brigade)', field='arms', closes_gap=False,
      lines=[dict(src='CV31', quotes=['Besides our pistols and sabers, each man carried a short Enfield rifle.'], page='same article, p. 409-410; refers to the Churchville Cavalry company (Captain J. A. Wilson) at Greencastle, Pa., June 1863, a detail of 20-30 men dismounted')],
      proposal=dict(basis='regimental recollection, one company', tier='inferred', tier_note='arms field of the unit is already inferred in the table; this is one company\'s account of pistols, sabers and a short Enfield rifle per man in June 1863.')),
 dict(id='SRC4-005', unit='cs-2c-early-35vacavalrybn', unit_name='35th VA Cavalry Bn (White\'s battalion)', field='strength', closes_gap=False, note='not a table gap (the field is inferred at 200, SHSP-05 p. 166); a conflicting alternative',
      lines=[dict(src='MOSBY1908', quotes=['My Command numbered 850.', 'the greater portion of his Command was placed under me'],
                  page="E. V. White's letter of 17 April 1906 to John H. Alexander, printed in Mosby, Stuart's Cavalry in the Gettysburg Campaign, p. 156 (the running head GETTYSBURG 157 follows the passage, the head 158 STUART'S CAVALRY the next page; pages inferred from the OCR heads, scan not viewed)")],
      proposal=dict(basis='recollection (1906)', men='not_stated', low=850, high=850, as_of='1863-07-01 (the approach to Gettysburg)', tier='inferred', tier_note='scope unclear: the same letter says the greater part of Colonel French\'s command was placed under White, so 850 is not the battalion alone; to be entered only as a marked alternative of scope "White with detachments".')),
]
out = {'_doc': 'Staged evidence-line PROPOSALS from the source search of 2027-01-02 (lane src). Nothing here is entered in kit/ or any keyed file. Each quote was re-found in the named text layer by build_staged.py. Tiers are proposals for the lane that owns the kit evidence chain.', 'items': []}
cache = {}
for it in ITEMS:
    it = json.loads(json.dumps(it))
    for ln in it['lines']:
        key = ln['src']; rel, ident, desc = SRC[key]
        if key not in cache: cache[key] = load(rel)
        raw, norm, sha = cache[key]
        ln['archive_id'] = ident; ln['source_description'] = desc; ln['text_layer_sha256'] = sha
        ln['text_layer_local_path'] = 'tmp/' + rel
        ln['found'] = []
        for q in ln['quotes']:
            i = norm.find(q)
            if i < 0: raise SystemExit('QUOTE NOT RE-FOUND: ' + q[:80] + ' in ' + rel)
            ln['found'].append({'quote': q, 'offset_in_normalised_text': i, 'normalisation': 'whitespace collapsed to single spaces, end-of-line hyphens joined'})
    out['items'].append(it)
json.dump(out, open(os.path.join(HERE, 'staged_proposals.json'), 'w'), indent=1, ensure_ascii=False)
print('items', len(out['items']), 'all quotes re-found')
