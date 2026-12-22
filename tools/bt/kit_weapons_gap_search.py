"""Search of the held library for the eight kit weapons rows that no register entry named before EG-UI-0002 (bowie knife, M1840 heavy saber, M1840 NCO sword, M1850 foot officer sword, the unit assignments
UA-125NY, UA-6MN-FLAG and UA-MICH-1-7, and the artillery round totals).

The held library is every text under tmp/library (the .txt files, the *_searchtext.txt.gz of the hOCR volumes, and the local paths of the acquisition ledgers); the Official Records volumes of the Gettysburg campaign
(tmp/library/or27 and the two other scans of volume 27 under law2 and conflicts) and the Ordnance Manual (1861) are part of it. A file whose bytes are the same as one already read is read once (the corpus holds
several copies of the same volumes). A hit is an anchor expression with, where given, a second expression within a window of characters either side; whitespace in the OCR is any run of white space.

    python3 -I tools/bt/kit_weapons_gap_search.py run [--query ID] [--out FILE]   every query over the corpus: counts and every hit (path, character offset, extract)
    python3 -I tools/bt/kit_weapons_gap_search.py verify                           re-run, compare the counts with the record and check each filed statement (its quote is at its offset)
    python3 -I tools/bt/kit_weapons_gap_search.py record                           write register/search_logs/EG-UI-0002.json from the run and the findings below

A hit is a word match. What a hit does or does not state is judged in FINDINGS (the statements that were read and kept) and in NOT_STATEMENTS (what the hits of each query were read to be); nothing here
fills a field of a kit row. A query with no hit is recorded as such.
"""
import argparse, datetime, gzip, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import kit_gap_search as G

LOG = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'register', 'search_logs', 'EG-UI-0002.json')
DATE = '2026-12-20'
WS = r'\s+'

# (id, kit row, what is looked for, anchor regex, second regex or None, window in characters)
QUERIES = [
    ('B1', 'weapons.bowie_knife', 'a bowie knife named anywhere in the held texts (to find any statement that the 2nd U.S. Sharpshooters or any Union body carried one)',
     r'bowie[\s\-]*(knife|knives)', None, 0),
    ('B2', 'weapons.bowie_knife', 'Bowie near the U.S. Sharpshooters (Berdan) or the 2nd U.S. Sharpshooters',
     r'bowie', r'sharpshooter|berdan|2d\s+U\.?\s*S|second\s+U\.?\s*S', 400),
    ('H1', 'weapons.m1840_heavy_saber', 'the name "wristbreaker"',
     r'wrist[\s\-]*breaker', None, 0),
    ('H2', 'weapons.m1840_heavy_saber', 'a heavy or dragoon cavalry saber named as a pattern',
     r'(heavy|dragoon)\s+(cavalry\s+)?(sabre|saber|sword)s?|(sabre|saber)s?\s+(model|pattern)\s+(of\s+)?18\d\d', None, 0),
    ('H3', 'weapons.m1840_heavy_saber, weapons.m1840_nco_sword, weapons.m1850_foot_officer_sword', 'a sword or saber of the model or pattern of 1840 or 1850',
     r'(model|pattern)\s+(of\s+)?(1840|1850)|(1840|1850)\s+(model|pattern)|\bM\.?\s?(1840|1850)\b', r'sword|sabre|saber|cavalry|officer', 250),
    ('H4', 'weapons.m1840_heavy_saber', 'a cavalry sabre described or measured in the Ordnance Manual (1861)',
     r'cavalry\s+(sabre|saber)', None, 0),
    ('N1', 'weapons.m1840_nco_sword', 'a non-commissioned officers\' (or sergeants\') sword',
     r'non-?\s?commissioned\s+officers?[\u2019\']?\s*(s\s+)?swords?|sergeants?[\u2019\']?\s+swords?', None, 0),
    ('F1', 'weapons.m1850_foot_officer_sword', 'a sword of the foot (infantry) officers',
     r'(foot|infantry)\s+officers?[\u2019\']?\s*(s\s+)?swords?|swords?\s+(for|of)\s+(the\s+)?(foot|infantry|staff)\s+officers?|sword\s+for\s+officers', None, 0),
    ('A1', 'assignments.UA-125NY', 'the 125th New York (any printed form) near a word for its arm',
     r'(125th|125\s?th|one\s+hundred\s+and\s+twenty-?\s?fifth)\s+(regiment\s+)?(of\s+)?(N\.?\s?Y\.?|New\s+York)',
     r'smooth|buck\s+and\s+ball|enfield|springfield|rifle[d]?[\s\-]*musket|armed\s+with|muskets|\.69|\.58', 300),
    ('A2', 'assignments.UA-125NY', 'smoothbore or buck and ball near the 125th New York, its brigade (Willard) or its division (Hays)',
     r'smooth[\s\-]*bores?|buck[\s\-]*and[\s\-]*ball|\.69[\s\-]*cal', r'Willard|Hays|Crandell|Crandall|125th|126th|111th|One\s+hundred\s+and\s+twenty-?\s?fifth|Third\s+Division,?\s+Second\s+(Army\s+)?Corps', 700),
    ('M1', 'assignments.UA-6MN-FLAG', 'the 6th Minnesota near Gettysburg, the railroad cut, July 1 or buck and ball',
     r'(6th|sixth)\s+(regiment\s+)?(of\s+)?(minn|minnesota)', r'gettysburg|railroad|cut\b|july\s+1|buck', 500),
    ('M2', 'assignments.UA-6MN-FLAG', 'the 6th Wisconsin at the railroad cut (the note of the row names it and the 2nd Mississippi)',
     r'(sixth|6th)\s+wisconsin', r'railroad\s+cut', 500),
    ('M3', 'assignments.UA-6MN-FLAG', 'the 2nd Mississippi and the railroad cut',
     r'(second|2d|2nd)\s+mississippi', r'railroad\s+cut', 500),
    ('C1', 'assignments.UA-MICH-1-7', 'the 1st or 7th Michigan Cavalry, or the Michigan brigade or Custer, near the arm words',
     r'(first|1st|seventh|7th)\s+(regiment\s+)?(of\s+)?michigan\s+(cavalry|cav)|michigan\s+(cavalry\s+)?brigade|\b(Custer|Brig(adier)?[\s.-]+Gen(eral)?\.?\s+Custer)\b',
     r'carbine|sharps|spencer|armed\s+with|repeating|henry\s+rifle|burnside\s+(carbine|rifle)', 300),
    ('C2', 'assignments.UA-MICH-1-7', 'the 1st or 7th Michigan with sabres (the arm of a mounted charge)',
     r'sabres?\s+(gleaming|to\s+be\s+drawn)|saber\s+regiment|sabre\s+regiment', r'(first|1st|seventh|7th)\s+(regiment\s+)?(of\s+)?michigan|\b(Col\.?\s+)?(Town|Mann)\b', 600),
    ('R1', 'artillery.round_totals', 'the expenditure of ammunition of the artillery of the whole army (Hunt)',
     r'expenditure\s+of\s+ammunition\s+in\s+the\s+three\s+days', None, 0),
    ('R2', 'artillery.round_totals', 'rounds expended by the artillery of a Confederate corps at Gettysburg (the tables of ammunition expended)',
     r'ammunition\s+expended\s+in\s+the\s+battle\s+of\s+Gettysburg|guns\s+engaged\s+and\s+ammunition\s+expended', None, 0),
    ('R3', 'artillery.round_totals', 'Alexander on the reports of rounds expended, and on the one that was not made',
     r'No\s+report\s+was\s+made\s+of\s+Longstreet', None, 0),
    ('R4', 'artillery.round_totals', 'a total of rounds expended by the First Corps (Longstreet) artillery',
     r'(first|1st)\s+corps', r'(total|aggregate)[^.]{0,60}rounds|rounds[^.]{0,60}(total|aggregate)', 300),
]

# What was read and kept: id, kit row, tier, claim, source id (the library ledger's), path of the file read, quote (exact words of the OCR, white space collapsed), and what the passage does not say.
# A tier is the weakest the passage carries: documented only for a report written in the campaign itself (the Official Records); a commission volume, a memoir or a speech of a later year is inferred.
FINDINGS = [
    dict(id='F-R1', row='artillery.round_totals', tier='documented', source_id='OR27-1', path='tmp/library/or27/cu31924077699761_djvu.txt',
         claim='The Army of the Potomac artillery expended 32,781 rounds in the three days at Gettysburg (the chief of artillery\'s report; the same report says the table before it excludes the Horse Artillery, 44 3-inch guns serving with the cavalry).',
         quote='The expenditure of ammunition in the three days amounted to 32,781 rounds, averaging over 100 rounds per gun. Many rounds were lost in the caissons and limbers by explosions and otherwise.',
         not_stated='The figure is the report\'s own total, not a count by battery; how many rounds were lost to explosion is not stated; the horse artillery is outside it.'),
    dict(id='F-R2', row='artillery.round_totals', tier='documented', source_id='OR27-2-ILL', path='tmp/library/law2/warofrebellion272unit_djvu.txt',
         claim='Report No. 469 of Lieut. John M. Gregory, jr., C. S. Army, Chief of Ordnance, is a table of guns engaged and ammunition expended at Gettysburg by the battalions of one corps (printed straight after the report of Col. J. Thompson Brown, Acting Chief of Artillery, Second Corps).',
         quote='Report of Lieut. John M. Gregory, jr., C. S. Army, Chief of Ord- nance, of guns engaged and ammunition expended at Gettysburg.',
         not_stated='The heading does not name the corps; that it is the Second Corps is read from its place after the Second Corps artillery report and from Alexander (F-R3), not from the table.'),
    dict(id='F-R2b', row='artillery.round_totals', tier='documented', source_id='OR27-2-ILL', path='tmp/library/law2/warofrebellion272unit_djvu.txt',
         claim='The table of report No. 469 ends in four column totals of rounds and a grand total of 5,851; the four add up to the grand total (596 + 2,045 + 2,355 + 855 = 5,851).',
         quote='596 2,045 2,355 855 5,851',
         not_stated='Which kind of gun each of the four columns is, is not read (the OCR prints the cells one under the other). The Cornell scan of the same page (OR27-2, cu31924077728255) prints the row as "696 3,045 2,355 855", two digits misread, and is not used for the figure.'),
    dict(id='F-R4', row='artillery.round_totals', tier='documented', source_id='OR27-2-ILL-CO', path='tmp/library/law2/warofrebellionco272unit_djvu.txt',
         claim='The enclosure to the report of Col. R. L. Walker, Chief of Artillery, Third Corps, is headed "Ammunition expended in the battle of Gettysburg by artillery of Third Corps".',
         quote='Ammunition expended in the battle of Gettysburg by artillery of Third Corps.',
         not_stated='The heading only; the figure is F-R4b.'),
    dict(id='F-R4b', row='artillery.round_totals', tier='documented', source_id='OR27-2-ILL-CO', path='tmp/library/law2/warofrebellionco272unit_djvu.txt',
         claim='The table of that enclosure ends in a total of 7,112 rounds.',
         quote='Total 261 1,770 281 7,112',
         not_stated='The OCR prints the cells of the table in columns that are not aligned; only the last figure is read, as the total. Two scans print 7,112 (this one and conflicts/C-005/warofrebellion0027geor_djvu.txt), one prints 7,115 (OR27-2-ILL), the Cornell scan prints it illegibly; Alexander (F-R3) gives 7112. The figure 7,112 is kept with the variance named.'),
    dict(id='F-R3', row='artillery.round_totals', tier='inferred', source_id='ALEXANDER-1907', path='tmp/library/ws9/ALEXANDER-1907__militarymemoirso00alex_djvu.txt',
         claim='No report was made of the First Corps (Longstreet) artillery ammunition; Alexander, who gives 5851 rounds for Ewell\'s corps and 7112 for Hill\'s from their reports, estimates about 9,000 for Longstreet\'s 83 guns and about 22,000 for the army.',
         quote='No report was made of Longstreet\'s ammunition, but his 83 guns were all engaged',
         not_stated='The 22,000 is Alexander\'s estimate (a participant\'s memoir of 1907), from the average of another corps: not a count. The First Corps part rests on a guess.'),
    dict(id='F-N1', row='weapons.m1840_nco_sword', tier='documented', source_id='ORDNANCE-1861', path='tmp/library/misc/ordnancemanualfo00unit_djvu.txt',
         claim='The Ordnance Manual (1861) describes an "Infantry Sword" (Plate 15) and says it is the sword of the non-commissioned officers of foot troops.',
         quote='is for the non-commissioned officers ol foot troops',
         not_stated='The passage names no model year (so it does not make the sword the M1840 of the row) and gives no dimension in words; the table of principal dimensions and weights of swords and sabres that follows it is printed by the held OCR in cells that do not line up, so no figure of it is read. The row stays a gap.'),
    dict(id='F-C1', row='assignments.UA-MICH-1-7', tier='inferred', source_id='KIDD-1908-C035', path='tmp/library/conflicts/C-035/kidd_personalrecollec00kidd.txt',
         claim='Kidd (6th Michigan) says the 1st Michigan Cavalry had been designated a saber regiment of the Michigan brigade, the Fifth and Sixth being the Spencer regiments.',
         quote='the First regiment had been designated as dis- tinctively a saber regiment',
         not_stated='A postwar narrative of the brigade\'s organisation, not dated to July 1863 in the passage; it names no carbine type for the First or the Seventh.'),
    dict(id='F-C2', row='assignments.UA-MICH-1-7', tier='inferred', source_id='MI-GB-1889', path='tmp/library/ws9/prior/MI-GB-1889__cu31924030924736_djvu.txt',
         claim='The Michigan commission volume says that on July 3 the Seventh Michigan (Col. Mann) advanced mounted "with sabres gleaming" and that Town ordered sabres drawn for the First Michigan\'s charge.',
         quote='an entire regi- ment came into view, with sabres gleaming and colors gaily fluttering in the breeze. It was the Seventh Michigan',
         not_stated='A sabre in the hand on one charge is not the carbine the regiment carried; no carbine type is named for either regiment. An 1889 commission volume, not a report of the day.'),
    dict(id='F-C3', row='assignments.UA-MICH-1-7', tier='inferred', source_id='MI-GB-1889', path='tmp/library/ws9/prior/MI-GB-1889__cu31924030924736_djvu.txt',
         claim='The same volume names the Fifth Michigan as the regiment with Spencer rifles on July 3.',
         quote='the 5th, under Col. Alger, now our honored and highly distinguished fellow citizen, with their Spencer rifles',
         not_stated='It names the arm of the Fifth only; it does not say that the First and Seventh had no Spencers.'),
    dict(id='F-C4', row='assignments.UA-MICH-1-7', tier='inferred', source_id='NY-GB-1900', path='tmp/library/ws9/prior/NY-GB-1900__newyorkatgettysb0001unse_djvu.txt',
         claim='New York at Gettysburg says that Custer\'s Michigan Brigade, in the cavalry fight east of the town on July 3, was armed with breech-loading carbines.',
         quote='While Custer\u2019s Brigade was armed with breech-loading carbines',
         not_stated='A statement about the brigade as a whole, written in 1900; it names no carbine type and no regiment, and Kidd (F-C1) calls the First a saber regiment.'),
    dict(id='F-M1', row='assignments.UA-6MN-FLAG', tier='documented', source_id='OR27-1', path='tmp/library/or27/cu31924077699761_djvu.txt',
         claim='Lt. Col. Dawes of the Sixth Wisconsin reports that his regiment charged the railroad cut on the morning of July 1 and captured the Second Mississippi and its battle-flag there (the two regiments the note of UA-6MN-FLAG names).',
         quote='the accompanying battle-flag of the Second Mississippi Volunteers was captured by the regiment under my command',
         not_stated='A report about the Sixth Wisconsin; it is not a statement about a "6th Minnesota", which no held text puts at Gettysburg (query M1).'),
    dict(id='F-M1b', row='assignments.UA-6MN-FLAG', tier='documented', source_id='OR27-1', path='tmp/library/or27/cu31924077699761_djvu.txt',
         claim='The same report places the enemy "in a railroad cut" and the charge upon it.',
         quote='forced him to take refuge in a railroad cut. I ordered a charge upon the cut.',
         not_stated='The wounds of the fight (buck and ball or other) are not described in this report.'),
]

# What the hits of each query were read to be (every hit of the run was read, not a sample). The words are those of kit_gap_search.py.
NOT_STATEMENTS = {
    'B1': ('not_this_unit', 'every hit was read; none says that the 2nd U.S. Sharpshooters, or any Union body, was issued or carried a bowie knife: they are Confederate infantry and cannoneers (Mississippi regiments of the Mexican War authorized to add bowie knives; a Confederate battery\'s cannoneers; a North Carolina regiment\'s history; Fremantle on Texans and on early Confederate infantry; a regimental history\'s battlefield strewn with arms), a Confederate armory with bowie knives destroyed by Union cavalry (OR27), a Union colonel who used a bowie-knife taken from a captured man (Fox), single anecdotes, newspaper notices of 1860-63, and the surgeons\' case reports of wounds'),
    'B2': ('not_this_unit', 'the 6 hits are four copies of one place in the Official Records where the report of Capt. M. L. Bowie, 6th Alabama, follows the report of a Confederate battalion of sharpshooters, and two entries of the index of NPS Common Pride (Col. J. Bowie Magruder; Co. D, 2d U.S. Sharpshooters): the name Bowie, never a knife'),
    'H1': ('none', 'no hit'),
    'H2': ('not_a_statement', 'the 7 hits are "heavy saber blows" of Maine cavalry (OR27 part 1, two scans), a heavy saber of a Confederate (Hinman) and of a Union officer (Howard), a surgeon quoting the saws turned to sabres by Texans, and Longstreet\'s memoir; none names a pattern or the year 1840'),
    'H3': ('none', 'no hit: no held text names a sword or saber by the model or pattern of 1840 or 1850'),
    'H4': ('not_a_statement', 'the Ordnance Manual 1861 has "Cavalry Sabre, Plate 15" with a nomenclature (parts of the blade, hilt and scabbard) and a table of principal dimensions and weights of swords and sabres, names no model year, and its table is printed by the OCR in cells that do not line up (no figure read); the other hits are the manual\'s lists of belts, surgeons\' cases, a Maine state stores list, a Pennsylvania regimental history, Series III prices, newspaper notices and anecdotes'),
    'N1': ('not_a_statement', 'the 5 hits are two Maine adjutant-general stores lists (6 and 100 non-commissioned officers\' swords), the Series III volume 2 table of swords bought (a quantity, 6,884 + 19,951 = 25,835, with no model), a trophy sword of a woman soldier, and a newspaper notice of a found sword; none gives a specification or a model. The Ordnance Manual\'s own words on the sword of the non-commissioned officers of foot troops are F-N1'),
    'F1': ('not_a_statement', 'the 2 hits are Walker 1886 (staff officers knocking down fugitives with their swords at Chancellorsville) and the Ordnance Manual 1861 sentence on the sword for officers, whose deciding word the OCR damages ("officers wt mounted") and which names no model year; not filed as a finding'),
    'A1': ('none', 'no hit: no held text names the 125th New York together with a word for its arm'),
    'A2': ('not_this_unit', 'the 3 hits are Early on the range of Confederate smooth bores, the New York volume on rifles and smooth-bores in the artillery of the two armies, and the New Jersey volume on the buck and ball of the 12th New Jersey (Hays\'s division, not the 125th)'),
    'M1': ('not_this_unit', 'the 2 hits are a Vermont roster entry (an officer who raised a company for the 6th Minnesota in the Indian war of 1862) and a newspaper list of officers who died at Memphis; none puts a 6th Minnesota at Gettysburg or at the railroad cut'),
    'M2': ('statement', 'the reports of the First Corps in the Official Records part 1 (among them that of Lt. Col. Dawes, F-M1) and the commission volumes put the Sixth Wisconsin at the railroad cut on July 1 (F-M1, F-M1b)'),
    'M3': ('statement', 'the same reports and volumes name the Second Mississippi taken in the railroad cut'),
    'C1': ('not_a_statement', 'the 31 hits say that Custer\'s brigade was armed with repeating or breech-loading carbines and that the Fifth and Sixth had Spencers (F-C1, F-C3, F-C4), name the First Michigan\'s charge, or are unrelated (Custer in 1864-65, rosters, an index, a monument list); none names the carbine of the First or of the Seventh'),
    'C2': ('statement', 'the sabre charges of the First and of the Seventh on July 3 and the First as a saber regiment (F-C1, F-C2); the Pennsylvania, Hoke and Rawle volumes give Gregg\'s order to Town to charge'),
    'R1': ('statement', 'F-R1 (two scans of the Official Records part 1 print the sentence)'),
    'R2': ('statement', 'F-R2, F-R2b, F-R4, F-R4b (report No. 469 and the Third Corps enclosure, in four scans of part 2)'),
    'R3': ('statement', 'F-R3'),
    'R4': ('none', 'no hit: no held text gives a total of rounds expended by the First Corps artillery'),
}


# ------------------------------------------------------------------------------------------------------------------------------
def load_corpus():
    """[(relpath, text)] of the held texts, a file whose text is identical to one already read being read once."""
    seen, out, total = set(), [], 0
    files = G.corpus_files()
    for rel, kind in files:
        try:
            t = G.read_text(rel, kind)
        except OSError:
            continue
        total += len(t)
        h = hashlib.sha256(t.encode('utf-8', 'replace')).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        out.append((rel, t))
    return out, {'files': len(files), 'distinct': len(out), 'chars': total}


def run_query(q, corpus):
    qid, row, what, anchor, near, win = q
    a = re.compile(anchor, re.I | re.S)
    n = re.compile(near, re.I | re.S) if near else None
    hits = []
    for rel, t in corpus:
        last = -10 ** 9
        for m in a.finditer(t):
            s, e = max(0, m.start() - max(win, 160)), min(len(t), m.end() + max(win, 160))
            if n and not n.search(t[max(0, m.start() - win):m.end() + win]):
                continue
            if win and m.start() - last < win:
                continue
            last = m.start()
            hits.append({'path': rel, 'offset': m.start(), 'extract': re.sub(r'\s+', ' ', t[s:e])[:520]})
    return {'id': qid, 'row': row, 'what': what, 'anchor': anchor, 'near': near, 'window': win, 'hits': len(hits), 'list': hits}


def find_quote(text, quote):
    """Character offset of the quote in the text, white space (and the line-end hyphen of the OCR) being any run of white space; None when absent."""
    words = [re.escape(w) for w in re.split(r'\s+', quote.strip()) if w]
    rx = re.compile(r'\s+'.join(words), re.S)
    m = rx.search(text)
    return m.start() if m else None


def check_findings(corpus_map):
    out = []
    for f in FINDINGS:
        t = corpus_map.get(f['path'])
        if t is None:
            t = G.read_text(f['path'], 'gz' if f['path'].endswith('.gz') else 'txt')
        off = find_quote(t, f['quote'])
        out.append(dict(f, offset=off, found=off is not None))
    return out


_CORPUS = []


def _run_one(i):
    return run_query(QUERIES[i], _CORPUS)


def run(args):
    global _CORPUS
    corpus, man = load_corpus()
    _CORPUS = corpus
    todo = [i for i, q in enumerate(QUERIES) if not args.query or q[0] == args.query]
    try:                                                    # the queries are independent: one process each (fork shares the corpus), at most three at a time on the shared machine
        import multiprocessing as mp
        with mp.get_context('fork').Pool(min(3, len(todo))) as pool:
            res = pool.map(_run_one, todo, chunksize=1)
    except (ImportError, ValueError, OSError):
        res = [_run_one(i) for i in todo]
    fnd = check_findings(dict(corpus))
    out = {'date': DATE, 'corpus': man, 'queries': [dict(r, list=r['list'][:60]) for r in res], 'findings': fnd}
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            json.dump(out, f, indent=1, ensure_ascii=False)
    for r in res:
        print('%-3s %-60s %5d hits' % (r['id'], r['row'], r['hits']))
    for f in fnd:
        print('%-6s %-7s %s @%s' % (f['id'], f['tier'], f['path'], f['offset']))
    return out, res, fnd, man


def record(args):
    out, res, fnd, man = run(args)
    recs = []
    cl = 'whitespace-collapsed, case-insensitive regex search of every distinct held text (%d files held, %d distinct by content, %d characters; tools/bt/kit_weapons_gap_search.py)' % (man['files'], man['distinct'], man['chars'])
    for r in res:
        disp = NOT_STATEMENTS[r['id']]
        res_word = 'negative' if r['hits'] == 0 else 'found'
        loc = '%s: /%s/%s%s' % (cl, r['anchor'], (' with /%s/ within %d characters' % (r['near'], r['window'])) if r['near'] else '', ' for ' + r['what'])
        note = ('0 hits.' if r['hits'] == 0 else '%d hit(s) (path and offset of every hit: run of the tool). Reading of the hits: %s: %s.' % (r['hits'], disp[0], disp[1]))
        recs.append({'source_id': 'all held texts (query %s of %s)' % (r['id'], r['row']), 'locator': loc, 'date_searched': DATE, 'result': res_word, 'note': note})
    for f in fnd:
        recs.append({'source_id': f['source_id'], 'locator': 'local text %s, character offset %s (white space of the OCR collapsed to find it); finding %s of %s' % (f['path'], f['offset'], f['id'], f['row']), 'date_searched': DATE,
                     'result': 'found' if f['found'] else 'FAILED: the quote is not in the file', 'tier': f['tier'], 'quote': f['quote'], 'claim': f['claim'], 'not_stated': f['not_stated']})
    with open(LOG, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(recs, fh, indent=1, ensure_ascii=False)
        fh.write('\n')
    print('wrote', LOG, len(recs), 'records')


def verify(args):
    out, res, fnd, man = run(args)
    rec = json.load(open(LOG, encoding='utf-8'))
    bad = []
    for f in fnd:
        if not f['found']:
            bad.append('finding %s: quote not found in %s' % (f['id'], f['path']))
    by = {r['source_id']: r for r in rec}
    for r in res:
        k = 'all held texts (query %s of %s)' % (r['id'], r['row'])
        e = by.get(k)
        if not e:
            bad.append('no record for query ' + r['id'])
        elif (r['hits'] == 0) != (e['result'] == 'negative'):
            bad.append('query %s: %d hits now, record says %s' % (r['id'], r['hits'], e['result']))
    print('verify:', 'OK' if not bad else '; '.join(bad))
    return 1 if bad else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=['run', 'verify', 'record'])
    ap.add_argument('--query')
    ap.add_argument('--out')
    args = ap.parse_args(argv)
    if args.cmd == 'run':
        run(args)
        return 0
    if args.cmd == 'record':
        record(args)
        return 0
    return verify(args)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
