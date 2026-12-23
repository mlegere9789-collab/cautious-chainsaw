"""Runs the existence searches of R16-9 over the held texts and writes the dated search logs (GATE-SPEC 1.4: {source_id, locator, date_searched, result, note}):
    register/search_logs/EG-0964.json   roads and lanes (19 items)
    register/search_logs/EG-0961.json   fences (27 items)
    python3 -I search_log_run.py [--out DIR]     (default: the GOVERNANCE/register/search_logs of this tree; ~5-10 minutes, 4 processes)
Matching: whitespace collapsed, end-of-line hyphenation joined, soft hyphens dropped, case-insensitive. Hit counts are mechanical: the passages that carry an item are the records in items/*.json
(read in full and quoted); the other hits of a frequent name were NOT each read, and the note says so."""
import glob, json, os, re, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.isdir(os.path.join(ROOT, 'tools', 'bt')):
    ROOT = os.path.dirname(ROOT)
LIB = os.path.join(ROOT, 'tmp', 'library')
GOV = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
DATE = '2026-12-23'

GROUPS = [
    ('OR27', 'Official Records Ser. I vol. 27 pts 1-3 (tmp/library/or27, 3 files)', lambda p: '/or27/' in p),
    ('STATE-AND-BOOKS', 'state volumes and regimental/campaign books (tmp/library/misc, law2, law3, ws9 books, web/retry)', lambda p: any(x in p for x in ('/misc/', '/law2/', '/law3/', '/web/retry/')) or ('/ws9/' in p and 'ADAMS-SENTINEL' not in p)),
    ('COUNTY-AND-TOWN', 'county and town histories and personal accounts (tmp/library/town except the newspapers, conflicts)', lambda p: ('/town/' in p and 'SENTINEL' not in p and 'COMPILER' not in p) or '/conflicts/' in p),
    ('NEWSPAPERS', 'Adams Sentinel (1850-1863, incl. every 1863 weekly of ws9) and Gettysburg Compiler (1857-1862) page texts', lambda p: 'SENTINEL' in p.upper() or 'COMPILER' in p.upper()),
    ('NPS', 'National Park Service texts (tmp/library/web/nps: CLR, CLI, HSR, GMP, boundary and design reports)', lambda p: '/web/nps/' in p),
]

ROADS = [  # item ids -> (label, regex)
    (['RD-004'], 'Taneytown road', r'Taneytown.{0,3}road'),
    (['RD-005'], 'Hanover road', r'Hanover.{0,3}road'),
    (['RD-008'], 'Carlisle road / pike', r'Carlisle.{0,3}(road|pike)'),
    (['RD-009'], 'Mummasburg road', r'Mummasburg.{0,3}road'),
    (['RD-010'], 'Hagerstown road', r'Hagerstown.{0,3}road'),
    (['RD-011'], 'Hereter / Hereter\'s Mill road', r'Hereter'),
    (['RD-012'], 'Herr\'s Ridge Road', r'Herr.{0,2}s Ridge Road'),
    (['RD-013'], 'Black Horse Tavern Road', r'Black Horse Tavern( Road| road|, on the road)'),
    (['RD-018'], 'McAllister\'s Mill', r'McAllister.{0,3} (Mill|mill)'),
    (['RD-019'], 'Willoughby Run Road / Willoughby Road / Pitzer lane', r'Willoughby( Run)? Road|Pitzer.{0,6}(lane|road)'),
    (['RD-024'], 'the Diamond / Centre Square / public square (Gettysburg)', r'the Diamond|Centre Square|Center Square'),
    (['RD-029'], 'Rose Farm Lane / Warfield road (candidate names for the unnamed edge)', r'Rose.{0,3} (Farm )?Lane|Warfield.{0,20}(road|lane)'),
    (['RD-030'], 'Stratton Street', r'Stratton St'),
    (['RD-031'], 'Slyder lane', r'Slyder.{0,3} (Farm )?[Ll]ane'),
    (['RD-032'], 'Bushman lane / Bushman-Hammer Farm Lane', r'Bushman.{0,12}([Ll]ane|[Rr]oad)'),
    (['LN-001e', 'LN-001w'], 'Trostle lane / Wigert-Trostle Lane / Weikert lane', r'Trostle.{0,3}s? (farm )?[Ll]ane|Wigert.{0,3}Trostle|Weikert.{0,60}lane'),
    (['LN-004'], 'Codori field access / Codori Farm Lane', r'Codori.{0,15}(Access|[Ll]ane)'),
    (['LN-010'], 'H. Spangler Farm Lane', r'Spangler.{0,6}(Farm )?[Ll]ane'),
]
FENCE_RX = (r'(Codori|Trostle|Klingel|Rogers|Spangler|Bliss|McMillan|Weikert|Wigert)[^.]{0,160}(worm|rail|stone and rider|stone wall|fence)', 'fence near the farms of the 27 fence lines')

def norm(raw):
    s = raw.replace('\u00ad', '')
    s = re.sub(r'(?<=[A-Za-z])-[ \t]*\n[ \t]*', '', s)
    s = s.replace('\u2019', "'")
    return re.sub(r'\s+', ' ', s)

def work(args):
    path, pats = args
    try:
        t = norm(open(path, encoding='utf-8', errors='replace').read())
    except OSError:
        return path, None
    return path, [len(re.findall(rx, t, re.I)) for _, _, rx in pats]

def main():
    out = os.path.join(GOV, 'register', 'search_logs')
    if '--out' in sys.argv:
        out = sys.argv[sys.argv.index('--out') + 1]
    files = []
    for dp, dn, fn in os.walk(LIB):
        if '/cache' in dp or '/rosters' in dp:
            continue
        for f in fn:
            if f.endswith('.txt') and not f.endswith('.raw.txt') and '.layout.' not in f and 'mismatch' not in f and 'pdftext' not in f:
                files.append(os.path.join(dp, f))
    pats = [(ids, lab, rx) for ids, lab, rx in ROADS] + [(['FENCES'], FENCE_RX[1], FENCE_RX[0])]
    t0 = time.time()
    with Pool(4) as pool:
        res = pool.map(work, [(p, pats) for p in sorted(files)], chunksize=8)
    byg = {g[0]: [0] * len(pats) for g in GROUPS}
    nfiles = {g[0]: 0 for g in GROUPS}
    nbytes = {g[0]: 0 for g in GROUPS}
    topfiles = {g[0]: [[] for _ in pats] for g in GROUPS}
    for path, counts in res:
        if counts is None:
            continue
        for gname, _, sel in GROUPS:
            if sel(path):
                nfiles[gname] += 1
                nbytes[gname] += os.path.getsize(path)
                for k, c in enumerate(counts):
                    byg[gname][k] += c
                    if c:
                        topfiles[gname][k].append((c, os.path.relpath(path, LIB)))
                break
    road_log, fence_log = [], []
    for gname, gdesc, _ in GROUPS:
        for k, (ids, lab, rx) in enumerate(pats):
            n = byg[gname][k]
            top = sorted(topfiles[gname][k], reverse=True)[:3]
            fence_row = ids == ['FENCES']
            row = dict(source_id=gname, locator='%s: %d files, %d bytes; regex /%s/i over whitespace-collapsed, hyphen-joined text (%s)' % (gdesc, nfiles[gname], nbytes[gname], rx, lab),
                       date_searched=DATE, hits=n, items=ids, result='found' if n else 'negative',
                       note=(('%d mechanical hits; richest files: %s. ' % (n, '; '.join('%s (%d)' % (f, c) for c, f in top)) + ('A fence word within 160 characters of one of the nine farm names; the hits were NOT each read. The fence types come from the Record of Treatment installations parsed in rot_fence_installations.json (next rows); only FN-0193 carries a quoted record.' if fence_row else 'The passages that carry the items are quoted in staging/existence-roads-fences/items/*.json (read in full, quotes re-verified by verify_quotes.py); the other hits were not each read.')) if n else '0 hits'))
            (fence_log if ids == ['FENCES'] else road_log).append(row)
    # items searched in no held text: sources that exist but are not held or not readable
    road_log += [
        dict(source_id='NPS-TREAT-2004', locator='Treatment Philosophy: The 1863 Landscape (NPS 2004), the registry source of RD-018, RD-019, RD-030..032 and the ten-road list', date_searched=DATE, result='not_read', note='not held in tmp/library (only cited by the registry); not read'),
        dict(source_id='NPS-CLR-2002-ERR', locator='Cultural Landscape Report, Emmitsburg Road Ridge (2002) and its 2000 draft, cited by NPS-CLI-ERR for the Trostle lane and Black Horse Tavern Road', date_searched=DATE, result='not_read', note='not held; the statements are read through the CLI that cites them'),
        dict(source_id='WARREN-1868-69 / BACHELDER-1876 / HOPKINS-1858', locator='LOC map scans (docs/basemap1863/maps)', date_searched=DATE, result='not_read', note='the scans are the registry\'s own evidence (a road or lane is drawn there); they were not re-read for a date of 1863 or earlier: a drawn line on a 1868-69 survey is the thing the gate says does not date the road. The Hopkins 1858 county map (pre-battle) would date a road but its georeference is grade D and the roads were not located on it in this pass.'),
        dict(source_id='archive.org image hosts / HathiTrust', locator='scan hosts', date_searched=DATE, result='not_read', note='refused by the proxy (final, owner standing instruction); a source held only as a scan that cannot be read is recorded as not read'),
    ]
    fence_log += [
        dict(source_id='NPS-CLR-ROT-V1 and V2', locator='Record of Treatment Vols. I and II: 215 fence/wall installation headings parsed (rot_fence_installations.json): GIS IDs, pdf pages, stated lengths, the sentences naming the 1863 documentation', date_searched=DATE, result='found', items=['FN-0193'],
             note='Each installation names its field boundary and GIS ID, never an OSM way; one length-and-farm match was accepted at tier inferred (FN-0193), 26 lines could not be tied to an installation (see items/FN-*.json: rot_candidates_same_farm).'),
        dict(source_id='NPS-CLR-ROT drawings 1A-25A / 1B-25B', locator='vector sheets pdf p. 438-471+ (Vol. I), Vol. II drawings', date_searched=DATE, result='not_read', note='the sheets draw the rebuilt fences by symbol (worm, post and rail, wire, stone); they were not georeferenced to the OSM lines. This is the route by which more lines could be typed.'),
        dict(source_id='NPS GIS (fence layer with GIS IDs) / OSM way table', locator='NPS GETT GIS files', date_searched=DATE, result='not_read', note='not held'),
        dict(source_id='NPS-TREAT-2004', locator='Treatment Philosophy p. 69 (fence rule)', date_searched=DATE, result='not_read', note='not held; NPS-TPG-COMMEM (commemorative treatment philosophy, held) prints that recent rehabilitation "prioritized 1863 fence lines" and that the Park Commission erected wood rail fences along 1863 fence lines'),
    ]
    os.makedirs(out, exist_ok=True)
    json.dump(road_log, open(os.path.join(out, 'EG-0964.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(fence_log, open(os.path.join(out, 'EG-0961.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('files', len(files), 'seconds', round(time.time() - t0), 'road rows', len(road_log), 'fence rows', len(fence_log))

if __name__ == '__main__':
    main()
