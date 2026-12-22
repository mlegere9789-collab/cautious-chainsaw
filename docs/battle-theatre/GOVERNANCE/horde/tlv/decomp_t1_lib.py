"""T1 series helpers for the decomposition tables (DEC-TLV-ELEMENTS): quotations from any held text at raw offsets, searches over named held texts.
Names are short keys for files of the held library; every quotation is cut from the file (tl_cite_text.cite_text) so the merge rule's re-read finds it again."""
import os, sys
from decomp_lib import R, ROOT, scan, BASE
import tl_cite_text as T
import merge_timeline_verification as M

L = lambda p: os.path.join(ROOT, 'tmp', 'library', p)
FILES = {
    'jacobs': ('JACOBS-1864', 'Jacobs, Notes on the Rebel Invasion of Maryland and Pennsylvania (1864)', L('ws9/JACOBS-1864__notesonrebelinva00jaco_djvu.txt')),
    'hoke': ('HOKE-1887', 'Hoke, The Great Invasion of 1863 (1887)', L('town/HOKE-1887/greatinvasionof102hoke_djvu.txt')),
    'compiler': ('GBG-COMPILER-1863-06-29', 'Gettysburg Compiler, 29 Jun 1863', L('ws9/GBG-COMPILER-1863-06-29__gettysburg-compiler-1863-06-29_djvu.txt')),
    'pa14': ('PA-GB-1914-v2', 'Pennsylvania at Gettysburg (1914) vol. 2', L('ws9/prior/PA-GB-1914-v2__pennsgettysburg02reynrich_djvu.txt')),
    'bl3': ('BL-3', 'Battles and Leaders of the Civil War vol. 3', L('ws9/prior/BL-3__battlesleadersof03cent_djvu.txt')),
    'hist86': ('HISTORY-ADAMS-1886', 'History of Cumberland and Adams Counties (1886)', L('town/HISTORY-ADAMS-1886/cu31924028852619_djvu.txt')),
    'fremantle': ('FREMANTLE-1864', 'Fremantle, Three Months in the Southern States (1864)', L('ws9/FREMANTLE-1864__threemonthsinsou00frem_djvu.txt')),
    'pierce': ('TPIERCE-1889', 'Tillie Pierce, At Gettysburg (1889)', L('ws9/TPIERCE-1889__atgettysburgorwh00alle_djvu.txt')),
    'meade': ('MEADE-LL-v2', 'Life and Letters of George Gordon Meade vol. 2', L('ws9/MEADE-LL-v2__lifelettersofgeo02mead_djvu.txt')),
    'shsp4': ('SHSP-04', 'Southern Historical Society Papers vol. 4', L('ws9/SHSP-04__southernhistoricv4sout_djvu.txt')),
    'shsp6': ('SHSP-06', 'Southern Historical Society Papers vol. 6', L('ws9/SHSP-06__southernhistoricv6sout_djvu.txt')),
    'ny': ('NY-GB-1900', 'New York at Gettysburg (1900)', L('ws9/prior/NY-GB-1900__newyorkatgettysb0001unse_djvu.txt')),
    'alexander': ('ALEXANDER-1907', 'Alexander, Military Memoirs of a Confederate (1907)', L('ws9/ALEXANDER-1907__militarymemoirso00alex_djvu.txt')),
    'longstreet': ('LONGSTREET-1896', 'Longstreet, From Manassas to Appomattox (1896)', L('ws9/LONGSTREET-1896__frommanassastoap00longuoft_djvu.txt')),
    'sent0908': ('ADAMS-SENTINEL-1863-09-08', 'Adams Sentinel, 8 Sep 1863', L('ws9/ADAMS-SENTINEL-1863-09-08__adams-sentinel-1863-09-08_djvu.txt')),
    'sent0721': ('ADAMS-SENTINEL-1863-07-21', 'Adams Sentinel, 21 Jul 1863', L('ws9/ADAMS-SENTINEL-1863-07-21__adams-sentinel-1863-07-21_djvu.txt')),
    'ussc': ('USSC-GETTYSBURG-1863', 'Sanitary Commission, Report on the operations at Gettysburg (1863)', L('medical/USSC-GETTYSBURG-1863/reportonoperatio00doug_djvu.txt')),
    'bach73': ('BACH-WHATTOSEE-1873', 'Bachelder, Gettysburg: What to See (1873)', L('ws9/BACH-WHATTOSEE-1873__gettysburgwhatto00bach_djvu.txt')),
}
OR27ALL = None  # default of R.look: the three OR27 volumes


def fpath(name):
    return FILES[name][2] if name in FILES else (name if os.path.isabs(name) else os.path.join(ROOT, name))


def cite_file(r, key, name, pieces, page, basis, pick=None, author=None, part=None, report_id=None, cls=None):
    """New citation from a held text other than OR27 (quote cut at raw offsets). `page` is what the caller read from the page marks / running heads; never guessed."""
    sid, work, path = FILES[name]
    c = T.cite_text(path, pieces, 'd_' + key, sid, work, page, basis, pick=pick, author=author)
    if cls:
        c['evidence_class'] = cls
    if report_id:
        c['report_id'] = report_id
    r.cites[c['key']] = c
    return c['key']


def grep(pattern, names=None, ctx=140, maxn=8, flags=None):
    """Interactive search used while drafting: -> prints hit count and contexts (normalized view)."""
    import re
    files = [fpath(n) for n in names] if names else None
    n, out = scan(pattern, files, ctx=ctx)
    print('%d hit(s) for %r' % (n, pattern))
    for o in out[:maxn]:
        print('  ', o[:2 * ctx + 140])
    return n


def look(r, what, pattern, names=None, read=None, show=8, ctx=90):
    """Search over named held texts (keys of FILES, or paths); default the three OR27 volumes. A search without hit records 'no hit' with its scope. A search with hits needs a reading:
    READS[(row, ordinal of the search in the row)] = (number of hits it was written for, text) (reads_t1.py), or read=...; with TLV_DRY=1 the hits are printed instead (up to `show`)
    and the record is marked unread so that it cannot be built. A reading written for another number of hits is refused."""
    import reads_t1
    files = [fpath(n) for n in names] if names else None
    n, out = scan(pattern, files, ctx=ctx)
    scope = 'the three volumes of the Official Records' if not names else 'the held text of ' + ', '.join(FILES[x][0] if x in FILES else os.path.basename(x) for x in names)
    key = (r.id, len(r.searched))
    if read is None:
        if not n:
            read = 'no hit in ' + scope
        elif key in reads_t1.READS and reads_t1.READS[key][0] == n:
            read = reads_t1.READS[key][1]
    else:
        if n and read.lower().startswith('no hit'):
            raise ValueError('%s: %d hit(s) for %r but the reading says no hit' % (r.id, n, pattern))
        if not n and not read.lower().startswith('no hit'):
            raise ValueError('%s: no hit for %r but the reading describes hits' % (r.id, pattern))
    if read is None:
        if not os.environ.get('TLV_DRY'):
            raise ValueError('%s: %d hit(s) for %r (search #%d): read them and say what they are (reads_t1.READS[%r] = (%d, text))' % (r.id, n, pattern, key[1], key, n))
        print('## %s #%d %s [%d hit(s)] %r  (%s)' % (r.id, key[1], what, n, pattern, scope))
        for o in out[:show]:
            print('     ', o[:2 * ctx + 70])
        read = 'UNREAD DRY RUN'
    return r.look(what, pattern, read=read, files=files)


def borrow(r, rid, key, as_key=None):
    """Use a citation of another row's correction record (already cut at raw offsets, re-read by the merge rule) in this row's decomposition."""
    c = next(x for x in BASE[rid]['citations'] if x['key'] == key)
    r.cites[as_key or key] = dict(c, key=as_key or key)
    return as_key or key


def recut(r, rid, key, pieces, new_key=None, pick=None, page=None):
    """Re-cut a citation of another record that is not found again at its stored offsets: same source, report, author and page, a quotation of the same passage cut again from the held
    text at raw offsets (several pieces joined with ' ... ' where the passage crosses a page head or an OCR-damaged word)."""
    c = next(x for x in BASE[rid]['citations'] if x['key'] == key)
    path = os.path.join(ROOT, c['source_file'])
    if pick is None:
        hs = T.find_all(path, pieces[0] if isinstance(pieces, list) else pieces)
        near = [i for i, h in enumerate(hs) if abs(h[0] - (c.get('text_offset') or 0)) < 400]
        pick = near[0] if len(hs) > 1 and near else None
    pieces = [p.rstrip('- ') for p in ([pieces] if isinstance(pieces, str) else pieces)]
    n = T.cite_text(path, pieces, 'd_' + (new_key or key), c.get('source_id'), c.get('work'), page or c.get('printed_page'), c.get('page_basis'), pick=pick, author=c.get('author'))
    for k in ('part', 'report_id', 'source_class', 'evidence_class', 'library_index'):
        if c.get(k) is not None:
            n[k] = c[k]
    ok, why = M.check_quote(n, {}, {'hits': 0, 'misses': 0})
    if not ok:
        raise ValueError('%s/%s: the re-cut quotation is not found again at its offsets (%s): %r' % (rid, key, why, n['quote'][:160]))
    n['recut_of'] = '%s/%s (the stored offsets no longer gave the quotation)' % (rid, key)
    r.cites[n['key']] = n
    return n['key']


def nc_tail(r, marker, why):
    """Declare the text of the printed row from `marker` to its end as not claimed (text of a period summary that the page extraction ran into the row)."""
    s = r.seed['text_raw']
    i = s.index(marker)
    r.notclaimed(s[i:], why)


NC_TAIL = "the period summary of the plan (corrections carried from the research, what the animation must show, the gaps and the sources to acquire) which the page extraction ran into this row; it is not a claim of this row"


# drafting aid: in a dry run a citation key that is not in the row's record is reported (all at once) instead of stopping the run
if os.environ.get('TLV_DRY'):
    import atexit
    _MISSING = []
    _orig_use = R._use

    def _use_dry(self, keys):
        ok = []
        for k in keys:
            try:
                ok += _orig_use(self, [k])
            except KeyError:
                _MISSING.append((self.id, k, sorted(self.cmap)[:40]))
        return ok
    R._use = _use_dry

    def _report():
        for m in _MISSING:
            print('MISSING KEY', m[0], m[1], '| keys of the row:', ','.join(m[2]))
    atexit.register(_report)
