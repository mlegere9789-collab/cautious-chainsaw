"""T3 series helpers (DEC-TLV-ELEMENTS): extends the builder of decomp_lib with a citation cut from any held text (not only the Official Records), found at raw offsets
with tl_cite_text. A quotation that is not found raises; page and basis are given by the caller who read the page."""
import os
import decomp_lib as D
from decomp_lib import R, SEED, BASE, T

MEMOIR = 'Tier 3: account written years later (one witness, carried at inferred)'
REPORT = 'Tier 2: official report or report of 1863 written within weeks'


def _cite_file(self, key, relpath, pieces, source_id, work, page, basis, author=None, report_id=None, evidence_class=MEMOIR, source_class=None, pick=None):
    path = os.path.join(D.ROOT, relpath)
    c = T.cite_text(path, pieces, 'd_' + key, source_id, work, page, basis, pick=pick, author=author)
    c['report_id'] = report_id
    c['evidence_class'] = evidence_class
    if source_class:
        c['source_class'] = source_class
    self.cites[c['key']] = c
    return c['key']


R.cite_file = _cite_file


import re, subprocess, glob


def _count_matches(pattern, roots, glob_pat):
    cmd = ['rg', '-U', '-i', '-c', '--no-messages', '-g', glob_pat, '-e', pattern] + [os.path.join(D.ROOT, x) for x in roots]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    files = {}
    for ln in out.splitlines():
        f, _, n = ln.rpartition(':')
        files[f] = int(n)
    return files


def _look_lib(self, what, pattern, roots=('tmp/library',), read=None, glob_pat='*.txt', ctx=110, show=6):
    """Search every held text under `roots` (ripgrep, whole library by default) for a regular expression written with \\s+ between words. Records pattern, number of files and hits, and what the caller
    READ among them; with TLV_DRY set, the hits are printed instead and the reading is left as UNREAD. A pattern with hits and no reading raises."""
    files = _count_matches(pattern, roots, glob_pat)
    files = {f: n for f, n in files.items() if not re.search(r'\.(raw|layout)\.txt$', f)}
    n = sum(files.values())
    if read is None:
        if n and os.environ.get('TLV_DRY'):
            print('UNREAD %s %r: %d hit(s) in %d file(s)' % (self.id, pattern, n, len(files)))
            wrap = '.{0,%d}(?:%s).{0,%d}' % (ctx, pattern, ctx)
            cmd = ['rg', '-U', '-i', '-o', '--no-messages', '-m', '2', '-g', glob_pat, '-e', wrap] + [os.path.join(D.ROOT, x) for x in roots]
            outl = subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()
            shown = 0
            for ln in outl:
                if shown >= show:
                    break
                print('     ', re.sub(r'\s+', ' ', ln)[:2 * ctx + 160])
                shown += 1
            read = 'UNREAD'
        elif n:
            raise ValueError('%s: %d hit(s) in %d file(s) for %r: read them and say what they are (read=...)' % (self.id, n, len(files), pattern))
    if read is None:
        read = 'no hit in the held library'
    rec = {'what': what, 'where': 'all held texts under %s (ripgrep, case-insensitive, line breaks allowed)' % ', '.join(roots), 'pattern': pattern, 'hits': n, 'files': len(files), 'result': read}
    self.searched.append(rec)
    return len(self.searched) - 1


R.look_lib = _look_lib


# a quotation that is not found is collected (all of them are printed by the builder) instead of stopping at the first one; the builder refuses to write while any is missing
FAILS = []
_orig_cite_re = R.cite_re
_orig_cite_file = R.cite_file


def _safe_cite_re(self, key, part, regex, expect=None, pick=0):
    try:
        return _orig_cite_re(self, key, part, regex, expect=expect, pick=pick)
    except (SystemExit, ValueError) as e:
        FAILS.append((self.id, key, str(e)[:100]))
        self.cites['d_' + key] = {'key': 'd_' + key, 'source_id': 'OR27', 'quote': '', 'failed': True}
        return 'd_' + key


def _safe_cite_file(self, key, *a, **k):
    try:
        return _orig_cite_file(self, key, *a, **k)
    except (SystemExit, ValueError) as e:
        FAILS.append((self.id, key, str(e)[:100]))
        self.cites['d_' + key] = {'key': 'd_' + key, 'source_id': 'X', 'quote': '', 'failed': True}
        return 'd_' + key


R.cite_re = _safe_cite_re
R.cite_file = _safe_cite_file

import inspect
_orig_el = R.el
_sig = inspect.signature(_orig_el)


def _safe_el(self, *a, **k):
    b = _sig.bind(self, *a, **k)
    b.apply_defaults()
    cites = list(b.arguments.get('cites') or [])
    ok = []
    for c in cites:
        if c in self.cites or 'd_' + c in self.cites or c in self.cmap:
            ok.append(c)
        else:
            FAILS.append((self.id, 'unknown citation key', c))
    b.arguments['cites'] = ok
    return _orig_el(*b.args, **b.kwargs)


R.el = _safe_el


import ast
_T2_CITES = {}


def _index_t2():
    if _T2_CITES:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    for f in sorted(glob.glob(os.path.join(here, 'decomp_t[23]_*.py'))):
        if os.path.basename(f).startswith('decomp_t3_lib'):
            continue
        for ln in open(f, encoding='utf-8'):
            m = re.match(r"\s+r\.cite_re\('(\w+)', (\d), (r?\".*\"), expect='(\w+)'(?:, pick=(\d+))?\)\s*$", ln)
            if m:
                key, part, rx, ex, pick = m.groups()
                _T2_CITES.setdefault(key, []).append((os.path.basename(f), int(part), ast.literal_eval(rx), ex, int(pick or 0)))


def _reuse(self, *keys):
    """Cut again the OR27 quotations that an earlier table of the series already cut (same patterns, same raw offsets): by the key used there."""
    _index_t2()
    for k in keys:
        if k not in _T2_CITES:
            FAILS.append((self.id, 'reuse', k))
            continue
        fn, part, rx, ex, pick = _T2_CITES[k][0]
        self.cite_re(k, part, rx, expect=ex, pick=pick)


R.reuse = _reuse


USSC_WORK = 'J. H. Douglas, Report on the Operations of the Sanitary Commission during and after the Battles at Gettysburg, July 1st, 2d and 3d, 1863 (New York 1863; signed Washington, D. C., Aug. 15, 1863)'
USSC_CLASS = 'report of 1863 by an associate secretary of the U.S. Sanitary Commission, with statements of its representatives printed in it'


def _ussc(self, key, pieces, page):
    """A quotation of the Sanitary Commission report of 1863 (held text), printed page from the running heads of the text."""
    return self.cite_file(key, 'tmp/library/medical/USSC-GETTYSBURG-1863/reportonoperatio00doug_djvu.txt', pieces, 'USSC-GETTYSBURG-1863', USSC_WORK, str(page),
                          'running heads of the text; the page was not read on the page image', source_class=USSC_CLASS, evidence_class='Tier 2: report of 1863 (contemporaneous, not an official report)')


R.ussc = _ussc
