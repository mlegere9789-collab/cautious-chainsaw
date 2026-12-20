"""Writes GOVERNANCE/library/acquired_4.json (2026-12-20, DEC-LAW2): the files fetched to look for the missing Gettysburg reports of Law, Hood and Warren in the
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
FAILED = [
    dict(id='HATHI-CATALOG', host='catalog.hathitrust.org', locator='/api/volumes/brief/oclc/1767805.json', date='2026-12-20', response='no connection: the session network settings do not allow this host (proxy: connect_rejected, HTTP 403)', action='not retried, no other route tried'),
    dict(id='HATHI-BABEL', host='babel.hathitrust.org', locator='/cgi/pt?id=coo.31924077728255 and /cgi/ls?q1=... (full-text search)', date='2026-12-20', response='HTTP 403 (twice, one request each, one second apart)', action='recorded as failed; not retried, no bot-block circumvention'),
    dict(id='LOC-GOV', host='www.loc.gov', locator='/search/?q=hood+report+gettysburg&fo=json, then /collections/civil-war-maps/?fo=json', date='2026-12-20', response='first request: no connection (curl code 000); one later request: HTTP 429', action='recorded as failed; not retried'),
    dict(id='GUTENBERG-SEARCH', host='www.gutenberg.org', locator='/ebooks/search/?query=hood+advance+retreat', date='2026-12-20', response='HTTP 200, but the page asks automated clients not to scrape it (catalog.rdf.bz2 is the sanctioned route)', action='not used: no catalogue scrape; no Gutenberg text of the Gettysburg reports of Law, Hood or Warren is known to exist (OR27 is not on Gutenberg)'),
    dict(id='IA-WARREN-REPORT', host='archive.org', locator='full-text search "Report of Brig. Gen. G. K. Warren" (and "Warren\'s Report of the Operations")', date='2026-12-20', response='0 hits for the first; the second finds only a bibliography line of a 1999 book (lending copy, not public domain) citing "General G. K. Warren\'s Report of the Operations in which He Took Part Connected with the Battle of Gettysburg" and unrelated 1888-1905 regimental histories (Warren, 5 April 1865)', action='no public-domain text of such a Warren report found; the title is recorded as an unresolved lead (not a source), see register law-lrt-no-law-or-hood-report'),
    dict(id='IA-WARREN-IN-OR27', host='archive.org', locator='warofrebellionco271unit metadata (guessed identifier)', date='2026-12-20', response='HTTP 200 with a 2-byte body (no such item)', action='nothing fetched'),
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
