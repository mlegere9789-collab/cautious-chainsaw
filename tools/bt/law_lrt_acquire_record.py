"""Writes GOVERNANCE/library/acquired_4.json (2026-12-20, DEC-LAW2; extended the same day by DEC-LAW3 with the second-source files under tmp/library/law3/): the files fetched to look for the missing Gettysburg reports of Law, Hood and Warren in the
Official Records (OR27), the extent of the held OR27 volumes, and every lookup that failed.

    python3 -I tools/bt/law_lrt_acquire_record.py            # rewrite acquired_4.json from the files on disk (hashes and sizes are computed, not typed)
    python3 -I tools/bt/law_lrt_acquire_record.py --check    # exit 1 if the file differs from what the files on disk yield

Fetch rules (tools/bt/restore_library.py conventions): public-domain archive.org items only, one request per second per host, a generic User-Agent, no credentials,
no circumvention of any refusal; a refusal or a failure is recorded as failed and is not retried by another route. The fetched files live under tmp/library/law2/
(untracked); `restore_library.py` can rebuild them from the url and sha256 recorded here.
"""
import hashlib, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'library', 'acquired_4.json')
LAWDIR = 'tmp/library/law2'
FETCHED_AT = '2026-12-20'
LIC = 'public domain (pre-1929 US publication)'

ITEMS = [
    dict(id='OR27-2-ILL', ident='warofrebellion272unit', title='The War of the rebellion (Official Records), Series I, vol. 27, part 2 (University of Illinois scan, 1132 leaves)', volume='27 pt 2',
         date='1880 (imprint)', role='second witness of the part the held Cornell scan holds (cu31924077728255): contents, index and reports of the Confederate side'),
    dict(id='OR27-2-ILL-CO', ident='warofrebellionco272unit', title='The war of the rebellion: a compilation of the official records ... Series I, vol. 27, part 2 (Harold B. Lee Library scan, 1146 leaves)', volume='27 pt 2',
         date='1880 (imprint)', role='third witness of part 2'),
    dict(id='OR27-1-ILL', ident='warofrebellion271unit', title='The War of the rebellion (Official Records), Series I, vol. 27, part 1 (University of Illinois scan, 1190 leaves)', volume='27 pt 1',
         date='1880 (imprint)', role='second witness of the part the held Cornell scan holds (cu31924077699761): contents, index and reports of the Union side'),
    dict(id='NORTON-1913', ident='littleroundtop00nortrich', title='The attack and defense of Little Round Top, Gettysburg, July 2, 1863, by Oliver Willcox Norton (Neale, 1913)', volume=None,
         date='1913', role='book-class secondary account by a Union participant; states that Law, Hood and Warren made no official report of Gettysburg and prints the Warren letters'),
]
LAW3DIR = 'tmp/library/law3'
ITEMS3 = [
    dict(id='OATES-1905', ident='01897724.3053.emory.edu', file='01897724_3053_djvu.txt', title="William C. Oates, The War Between the Union and the Confederacy and Its Lost Opportunities (New York: Neale, 1905; Emory University copy on archive.org)", volume=None,
         date='1905', role="the 15th Alabama's colonel's postwar book: second-day chapter pp. 206-219 transcribed (rows LAW-002..005, 007, 013); the same witness as his report R444 and his article of 1878 (SHSP vol. 6), so it is not an independent second source",
         use='transcribed'),
    dict(id='HOOD-AR-1880', ident='advanceretreatpe00hood', file='advanceretreatpe00hood_djvu.txt', title="John B. Hood, Advance and Retreat: Personal Experiences in the United States and Confederate States Armies (New Orleans: Hood Orphan Memorial Fund, 1880)", volume=None,
         date='1880', role="Hood's book reprints the letter of 28 June 1875 that the held SHSP vol. 4 (p. 145) prints (the same text, lines 2361-2560 of the OCR text; the book quotes the letter in broken paragraphs): the same witness, so no second source; read to confirm that, not transcribed again", use='read: same letter as SHSP vol. 4'),
    dict(id='CMH-7-PT1', ident='confederatemilit71evan', file='confederatemilit71evan_djvu.txt', title="Confederate Military History, vol. 7 part 1 (Atlanta, 1899): the Mississippi volume (title page: Charles E. Hooker, Mississippi)", volume='7 pt 1',
         date='1899', role="fetched in the search for an Alabama regimental account; the part is Mississippi, not Alabama (title page); no Alabama text in it; not used", use='not used (wrong part)'),
    dict(id='CMH-7-PT2', ident='confederatemilit72evan', file='confederatemilit72evan_djvu.txt', title="Confederate Military History, vol. 7 part 2 (Atlanta, 1899): the Alabama volume (Joseph Wheeler) with its regimental sketches", volume='7 pt 2',
         date='1899', role="the Alabama regimental sketches are digests of the Official Records with page references and excerpts (e.g. 'Report of Lieut.-Col. L. H. Scruggs ... says: ...'); no account of 2 July beyond the OR27 reports, no clock, no place name; plan Tier 4 compilation, derivative of OR27, so no independent witness; not transcribed", use='examined: digest of OR27 (derivative)'),
    dict(id='CMH-8', ident='confedmilhist08evanrich', file='confedmilhist08evanrich_djvu.txt', title="Confederate Military History, vol. 8 (Atlanta, 1899): the Tennessee volume (Porter)", volume='8',
         date='1899', role="fetched by volume number in the search for the Alabama volume; it is Tennessee (the Alabama volume is 7 pt 2); not used", use='not used (wrong volume)'),
]
FAILED = [
    dict(id='HATHI-CATALOG', host='catalog.hathitrust.org', locator='/api/volumes/brief/oclc/1767805.json', date='2026-12-20', response='no connection: the session network settings do not allow this host (proxy: connect_rejected, HTTP 403)', action='not retried, no other route tried'),
    dict(id='HATHI-BABEL', host='babel.hathitrust.org', locator='/cgi/pt?id=coo.31924077728255 and /cgi/ls?q1=... (full-text search)', date='2026-12-20', response='HTTP 403 (twice, one request each, one second apart)', action='recorded as failed; not retried, no bot-block circumvention'),
    dict(id='LOC-GOV', host='www.loc.gov', locator='/search/?q=hood+report+gettysburg&fo=json, then /collections/civil-war-maps/?fo=json', date='2026-12-20', response='first request: no connection (curl code 000); one later request: HTTP 429', action='recorded as failed; not retried'),
    dict(id='GUTENBERG-SEARCH', host='www.gutenberg.org', locator='/ebooks/search/?query=hood+advance+retreat', date='2026-12-20', response='HTTP 200, but the page asks automated clients not to scrape it (catalog.rdf.bz2 is the sanctioned route)', action='not used: no catalogue scrape; no Gutenberg text of the Gettysburg reports of Law, Hood or Warren is known to exist (OR27 is not on Gutenberg)'),
    dict(id='IA-WARREN-REPORT', host='archive.org', locator='full-text search "Report of Brig. Gen. G. K. Warren" (and "Warren\'s Report of the Operations")', date='2026-12-20', response='0 hits for the first; the second finds only a bibliography line of a 1999 book (lending copy, not public domain) citing "General G. K. Warren\'s Report of the Operations in which He Took Part Connected with the Battle of Gettysburg" and unrelated 1888-1905 regimental histories (Warren, 5 April 1865)', action='no public-domain text of such a Warren report found; the title is recorded as an unresolved lead (not a source), see register law-lrt-no-law-or-hood-report'),
    dict(id='IA-DOWNLOAD-REDIRECT', host='archive.org', locator='/download/01897724.3053.emory.edu/01897724_3053_djvu.txt (DEC-LAW3)', date='2026-12-20', response='HTTP 302 to dn760000.eu.archive.org, a data host that the session network does not allow (CONNECT refused, HTTP 403); 0 bytes stored', action='not retried through that host; the /cors/ route (the one DEC-LAW2 used, named in the ledger urls) delivered the same file'),
    dict(id='IA-WARREN-IN-OR27', host='archive.org', locator='warofrebellionco271unit metadata (guessed identifier)', date='2026-12-20', response='HTTP 200 with a 2-byte body (no such item)', action='nothing fetched'),
]
SEARCHES3 = [
    ('archive.org advancedsearch: title "war between the union and the confederacy" creator oates', "1 hit: the Emory copy 01897724.3053.emory.edu (1905), fetched (OATES-1905)"),
    ('archive.org advancedsearch: title "advance and retreat" creator hood', "9 hits; the 1880 editions advanceretreatpe00hood, advanceandretre01hoodgoog and 01090379.3186.emory.edu; advanceretreatpe00hood fetched (HOOD-AR-1880); the others are later reprints"),
    ('archive.org advancedsearch: title "confederate military history" 1899', "47 hits (volumes and parts under many identifiers); the Alabama text is vol. 7 part 2 (confederatemilit72evan); two other files fetched by a wrong guess are recorded as not used"),
    ('archive.org advancedsearch: title alabama regiment OR alabama infantry, mediatype texts, 1860-1928', "8 hits: regimental histories of the 1st, 12th, 14th, 40th Alabama and Oates's book; none is a history of the 4th, 15th (other than Oates's book), 44th, 47th or 48th Alabama"),
    ('archive.org advancedsearch: creator "law, evander"', "0 hits: no separate public-domain writing of Law's other than the Battles and Leaders article (held)"),
    ('archive.org advancedsearch: title "passing of the armies" (Chamberlain)', "11 hits; Chamberlain's book of 1915 is about the Appomattox campaign and was not fetched: his report of 1863 (OR27-1-R196) is the held Union account of the fight"),
]
SEARCHES = [
    ('"Report of Maj. Gen. John B. Hood"', 'q1.json'), ('"Report of Brig. Gen. E. M. Law"', 'q2.json'), ('"Report of Brig. Gen. G. K. Warren"', 'q3.json'),
    ('"Report of Maj. Gen. John B. Hood" Gettysburg "Round Top"', 'q4.json'), ('"Neither Law nor Hood made any official report"', 'q5.json'),
]
SEARCH_NOTES = {
    '"Report of Maj. Gen. John B. Hood"': '4 hits, all page 1 of four scans of OR vol. 21 (Fredericksburg: heading "No. 299. Report of Maj. Gen. John B. Hood, C. S. Army, commanding Hood\'s division"); none in vol. 27',
    '"Report of Brig. Gen. E. M. Law"': '2 hits: OR vol. 21 "No. 300. Report of Brig. Gen. E. M. Law ... commanding Law\'s brigade" (Fredericksburg) and a 1989 guide citing it; none in vol. 27',
    '"Report of Brig. Gen. G. K. Warren"': '0 hits',
    '"Report of Maj. Gen. John B. Hood" Gettysburg "Round Top"': '0 hits',
    '"Neither Law nor Hood made any official report"': '9 hits, all editions of Norton (1913) and its 1992 reprint; no other book',
}


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


CONTENTS = {'1': 'Series I vol. 27 part 1: Union reports, numbered 1 to 378 in its printed contents (378 entries parsed by tools/bt/or27_index.py)',
            '2': 'Series I vol. 27 part 2: Confederate reports, numbered 379 to 589 in its printed contents (211 entries parsed)',
            '3': 'Series I vol. 27 part 3: correspondence, orders and returns (no contents list; 2158 documents found by dateline)'}


def held():
    idx = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'library', 'or27_index.json'), encoding='utf-8'))
    out = {}
    for part, ident in (('1', 'cu31924077699761'), ('2', 'cu31924077728255'), ('3', 'cu31924077700262')):
        meta = json.load(open(os.path.join(ROOT, 'tmp', 'library', 'or27', 'meta_%s.json' % ident), encoding='utf-8'))
        p = os.path.join(ROOT, 'tmp', 'library', 'or27', ident + '_djvu.txt')
        P = idx['parts'][part]
        out[part] = {'archive_identifier': ident, 'local_path': 'tmp/library/or27/%s_djvu.txt' % ident, 'bytes': os.path.getsize(p), 'sha256': sha(p),
                     'leaves_in_item': int(meta['metadata']['imagecount']), 'first_printed_page_found': P['first_page'], 'last_printed_page_found': P['last_page'],
                     'records_indexed': P['records'], 'contents': CONTENTS[part]}
    return out


def held3():
    """held files read for DEC-LAW3 (not fetched by it): path, sha256 (computed) and the use made of each"""
    rows = [('SHSP-04', 'tmp/library/ws9/SHSP-04__southernhistoricv4sout_djvu.txt', "Southern Historical Society Papers vol. 4: Hood's letter of 28 June 1875 (pp. 145-150) transcribed (LAW-010, 012)"),
            ('SHSP-05', 'tmp/library/ws9/SHSP-05__southernhistoricv5sout_djvu.txt', "SHSP vol. 5: Longstreet's paper (about 11 o'clock, forty minutes for Law's brigade) quoted (LAW-003)"),
            ('SHSP-06', 'tmp/library/ws9/SHSP-06__southernhistoricv6sout_djvu.txt', "SHSP vol. 6: Oates, 'Gettysburg: The Battle on the Right' (pp. 172-182) transcribed (LAW-002..005, 007, 013)"),
            ('LONGSTREET-1896', 'tmp/library/ws9/LONGSTREET-1896__frommanassastoap00longuoft_djvu.txt', "Longstreet, From Manassas to Appomattox: the passage on Law's march and the order of 11 o'clock (pp. 365, 368) quoted (LAW-002, 003, 011)"),
            ('ME-GB-1898', 'tmp/library/misc/maineatgettysbu01commgoog_djvu.txt', "Maine at Gettysburg: the Fourth Maine at Devil's Den (p. 163), the 44th Alabama at nearly 5 o'clock, quoted (LAW-007)"),
            ('ALEXANDER-1907', 'tmp/library/ws9/ALEXANDER-1907__militarymemoirso00alex_djvu.txt', "Alexander, Military Memoirs of a Confederate: read for Law's arrival and for Oates; a staff officer writing from the reports (Tier 3/4), no clock or place of the brigade that the OR27 reports and Oates do not give; not transcribed"),
            ('BL-3', 'tmp/library/misc/battlesleadersof03cent_djvu.txt', "Battles and Leaders vol. 3: Law's article (transcribed by DEC-LAW2; cited again here as the independent witness against Oates) and Longstreet's 'Lee's Right Wing at Gettysburg' (p. 341: the advance ordered at half-past 3 o'clock) quoted (LAW-007)")]
    out = []
    for sid, rel, use in rows:
        out.append({'id': sid, 'local_path': rel, 'bytes': os.path.getsize(os.path.join(ROOT, rel)), 'sha256': sha(os.path.join(ROOT, rel)), 'use_in_dec_law3': use})
    return out


def build():
    items = []
    for it in ITEMS:
        ident = it['ident']
        rel = '%s/%s_djvu.txt' % (LAWDIR, ident)
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            raise SystemExit('missing %s: fetch https://archive.org/cors/%s/%s_djvu.txt (1 request per second) and re-run' % (rel, ident, ident))
        items.append({'id': it['id'], 'queue_source': 'DEC-LAW2', 'title': it['title'], 'archive_identifier': ident, 'volume': it['volume'], 'date': it['date'],
                      'url': 'https://archive.org/cors/%s/%s_djvu.txt' % (ident, ident), 'details_url': 'https://archive.org/details/' + ident,
                      'bytes': os.path.getsize(p), 'sha256': sha(p), 'fetched_at': FETCHED_AT, 'local_path': rel, 'licence_basis': LIC,
                      'ocr_quality': 'UNVERIFIED raw djvu text', 'role': it['role']})
    for it in ITEMS3:
        ident = it['ident']
        rel = '%s/%s' % (LAW3DIR, it['file'])
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            raise SystemExit('missing %s: fetch https://archive.org/cors/%s/%s (1 request per second) and re-run' % (rel, ident, it['file']))
        items.append({'id': it['id'], 'queue_source': 'DEC-LAW3', 'title': it['title'], 'archive_identifier': ident, 'volume': it['volume'], 'date': it['date'],
                      'url': 'https://archive.org/cors/%s/%s' % (ident, it['file']), 'details_url': 'https://archive.org/details/' + ident,
                      'bytes': os.path.getsize(p), 'sha256': sha(p), 'fetched_at': FETCHED_AT, 'local_path': rel, 'licence_basis': LIC,
                      'ocr_quality': 'UNVERIFIED raw djvu text', 'role': it['role'], 'use': it['use']})
    searches = []
    for q, f in SEARCHES:
        searches.append({'host': 'archive.org', 'locator': 'services/search/beta/page_production (service_backend=fts)', 'query': q, 'date': FETCHED_AT, 'result': SEARCH_NOTES[q]})
    doc = {
        '_doc': ("Workstream bt-law2 (2026-12-20, DEC-LAW2): the search for the Gettysburg reports of Law, Hood and Warren that the held OR27 lacks, and what it found. Files live under tmp/library/law2/ (untracked); "
                 "every hash and size is computed from the file by tools/bt/law_lrt_acquire_record.py. 'held_or27' states exactly which volumes and printed pages are held. A failed lookup is recorded under blocked_or_failed and is not retried by another route."),
        'items': items,
        'held_or27': {'_doc': "The three held scans of Series I vol. 27 (Cornell University Library copies on archive.org), as the scans and the project's index (library/or27_index.json) show them. The reports asked for are not printed in the volumes: the printed contents and index of the held scans and of the two Illinois/Lee witnesses carry no Report of Law, Hood or Warren for Gettysburg (counted by tools/bt/law_lrt.py, searches of kind scan_absence in horde/law-lrt/verify.json). Whether every leaf of each held scan is present is not claimed beyond leaves_in_item and the first and last printed page the index found.",
                      'parts': held()},
        'searches': searches,
        'searches_dec_law3': [{'host': 'archive.org', 'locator': 'advancedsearch.php (json)', 'query': q, 'date': FETCHED_AT, 'result': r} for q, r in SEARCHES3],
        'held_read_for_dec_law3': held3(),
        'blocked_or_failed': FAILED,
    }
    return json.dumps(doc, ensure_ascii=False, indent=1) + '\n'


if __name__ == '__main__':
    txt = build()
    if '--check' in sys.argv:
        cur = open(OUT, encoding='utf-8').read() if os.path.isfile(OUT) else ''
        print('law_lrt_acquire_record --check:', 'OK' if cur == txt else 'FAIL (differs from the files on disk)')
        sys.exit(0 if cur == txt else 1)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(txt)
    print('wrote', OUT)
