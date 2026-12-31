#!/usr/bin/env python3
"""Scripted, idempotent clean-pass checklist of docs/battle-theatre/GOVERNANCE/FINAL-ACCEPTANCE.md.

  python3 tools/accept/accept_checklist.py --candidate deliver/<site>.zip [--baseline baseline/dist] [--rebuilt-zip other.zip]
        [--browser-pass docs/accept/passes/pass-3.json] [--tutorial-pdf deliver/Battle-Theatre-Tutorial.pdf] [--new-run] [--dry-run]
  python3 tools/accept/accept_checklist.py --status

What it is: the no-browser, no-GPU, low-memory half of one pass, plus the book-keeping of the eight-in-a-row rule. It runs, item by item:
  P0  governance integrity: gates.json, gate_results/thresholds.json and the requirement wording are byte-for-byte what they were when the run began
      (a change is a DEFECT: a gate is never edited or lowered during acceptance; this script only READS them), check_governance.py, requirement table current
  1   candidate identity: readable zip, files at the root, Windows-safe names, SHA-256 equal to the previous pass; rebuild equality when --rebuilt-zip is given
  2   static hygiene (local half): every internal link/asset of every html page exists, JSON parses, _headers present
  3   regression against the published build (local half: tools/accept/regress_static.py)
  8   copy audit (local half: zip names and comment, owner-confirm markers, PDF metadata)
  T   tutorial PDF: built twice, byte-identical, metadata and text audited (tools/accept/tutorial_pdf_check.py)
Items that need a browser, a GPU or a human (2 console/network/service worker, 3 screenshots, 4 input matrix, 5 performance and 10-minute soak, 6 node
suites, 7 visual QA, 8 the full byte-class copy audit) are taken ONLY from a real run of tools/accept/run_pass.mjs, imported with --browser-pass (its candidate
SHA-256 must equal this candidate's; check status RAN, no not-run parts, zero defects; the soak item needs soakSeconds >= 600). Without that import they are
NOT-RUN and the pass is INCOMPLETE. Nothing here is ever "assumed green".

Verdicts: item PASS / DEFECT / NOT-RUN. A pass is CLEAN only when every item is PASS. Any DEFECT or NOT-RUN sets the consecutive-clean counter to 0 (the
owner's rule: any defect resets; a check that did not run is not a pass). Eight consecutive CLEAN passes on the SAME candidate hash are required; a different
candidate hash without --new-run is refused (nothing may change between passes). Records: final-passes/pass-N.md and pass-N.json, state in final-passes/state.json.
Re-running with identical inputs appends a new numbered pass whose item results are identical (no timestamps inside item results); --dry-run writes nothing and never counts.
A literal 100% or "zero errors" is never claimed: the report lists what ran and what did not (no real devices; no Safari/Firefox unless a browser pass says so)."""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile, time, zipfile
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(REPO, 'docs/battle-theatre/GOVERNANCE')
PASSES = os.path.join(G, 'final-passes')
WANT = 8
GUARDED = ['gates.json', 'gate_results/thresholds.json']
MARK = re.compile(rb'\[OWNER TO CONFIRM\]|OWNER TO CONFIRM', re.I)
sys.path.insert(0, os.path.join(REPO, 'tools', 'accept')); sys.path.insert(0, os.path.join(REPO, 'tools', 'release'))


def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()


class Item:
    def __init__(self, id, title): self.id, self.title, self.defects, self.notrun, self.notes = id, title, [], [], []
    def defect(self, code, where, detail): self.defects.append({'code': code, 'where': where, 'detail': str(detail)[:300]})
    def nr(self, why): self.notrun.append(why)
    @property
    def status(self): return 'DEFECT' if self.defects else ('NOT-RUN' if self.notrun else 'PASS')
    def dump(self): return {'id': self.id, 'title': self.title, 'status': self.status, 'defects': self.defects, 'not_run_parts': self.notrun, 'notes': self.notes}


class Links(HTMLParser):
    def __init__(self): super().__init__(); self.refs = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k in ('href', 'src', 'poster'):
            if a.get(k): self.refs.append((tag, k, a[k]))
        if a.get('srcset'):
            self.refs += [(tag, 'srcset', s.strip().split()[0]) for s in a['srcset'].split(',') if s.strip()]


def p0_governance(state, first):
    it = Item('P0', 'Governance integrity (gates never edited or lowered)')
    cur = {}
    for rel in GUARDED:
        p = os.path.join(G, rel)
        cur[rel] = sha_file(p) if os.path.exists(p) else None
        if cur[rel] is None: it.defect('guard-missing', rel, 'file not found')
    req = json.load(open(os.path.join(G, 'requirements.json'), encoding='utf8'))
    cur['requirements.wording'] = sha_bytes(json.dumps({k: v['text'] for k, v in sorted(req['requirements'].items())}, sort_keys=True).encode())
    if first: state['guard'] = cur
    else:
        for k, v in state['guard'].items():
            if cur.get(k) != v: it.defect('guard-changed', k, f'{v} at the start of the run, {cur.get(k)} now: a gate, threshold or requirement wording changed during acceptance (start a new run only by owner order)')
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/bt/check_governance.py')], capture_output=True, text=True, cwd=REPO)
    if r.returncode: it.defect('check_governance', 'tools/bt/check_governance.py', (r.stdout + r.stderr).strip()[-250:])
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/accept/req_status.py'), '--check'], capture_output=True, text=True, cwd=REPO)
    if r.returncode: it.defect('req-status-stale', 'REQUIREMENTS-STATUS.md', 'regenerate with tools/accept/req_status.py')
    it.notes.append('gate verdicts themselves are not judged here: a FAIL in gate_results is the project state, listed in REQUIREMENTS-STATUS.md; the Section Z milestone claim needs the gates run')
    return it


def zip_items(args, state, prev_sha):
    it1, it2, it3, it8 = Item('1', 'Candidate identity'), Item('2', 'Static hygiene (local half)'), Item('3', 'Regression vs published build (static half)'), Item('8', 'Copy audit (local half)')
    zp = args.candidate
    if not os.path.isfile(zp) or not zp.lower().endswith('.zip'):
        it1.defect('no-zip', zp, 'candidate must be the zip that will be handed over'); return it1, it2, it3, it8, None
    sha = sha_file(zp)
    try:
        z = zipfile.ZipFile(zp); bad = z.testzip()
    except zipfile.BadZipFile as e:
        it1.defect('bad-zip', zp, e); return it1, it2, it3, it8, sha
    if bad: it1.defect('crc', bad, 'entry fails its CRC')
    infos = {i.filename: i for i in z.infolist() if not i.filename.endswith('/')}
    if 'index.html' not in infos: it1.defect('no-root-index', 'index.html', 'site files must be at the zip root')
    if any(i.filename.endswith('/') for i in z.infolist()): it1.notes.append('zip has directory entries (the packer writes none)')
    try:
        import windows_zip_audit as wza
        for n in sorted(infos):
            for f in wza.name_findings(n):
                if f.sev == 'ERROR': it1.defect('portable-name', n, f)
            if infos[n].file_size > wza.BIG_FILE: it1.defect('big-file', n, 'over 100 MB')
        for f in wza.collision_findings(sorted(infos)):
            if f.sev == 'ERROR': it1.defect('name-collision', f.path if hasattr(f, 'path') else '', f)
    except Exception as e:
        it1.nr(f'Windows-name audit could not load: {e}')
    if prev_sha is not None and prev_sha != sha: it1.defect('hash-changed', zp, f'{prev_sha} in the previous pass, {sha} now')
    if args.rebuilt_zip:
        if os.path.isfile(args.rebuilt_zip):
            rs = sha_file(args.rebuilt_zip)
            if rs != sha: it1.defect('rebuild-differs', args.rebuilt_zip, f'{rs} vs {sha}: the deterministic packer must give identical bytes')
        else: it1.defect('rebuilt-missing', args.rebuilt_zip, 'not found')
    else: it1.nr('rebuild from source with the deterministic packer (tools/ship/pack_zip.py) and hash comparison: pass --rebuilt-zip <zip packed in a clean checkout>')
    # ---- 2 static hygiene
    if '_headers' not in infos: it2.defect('no-_headers', '_headers', 'missing')
    names = set(infos)
    nhtml = 0
    for n in sorted(names):
        low = n.lower()
        if low.endswith('.json') and infos[n].file_size < 40 << 20:
            try: json.loads(z.read(n))
            except ValueError as e: it2.defect('json-parse', n, e)
        if low.endswith('.html'):
            nhtml += 1
            lp = Links()
            try: lp.feed(z.read(n).decode('utf8', 'replace'))
            except Exception as e: it2.defect('html-parse', n, e); continue
            base = os.path.dirname(n)
            for tag, k, v in lp.refs:
                u = urlparse(v)
                if u.scheme in ('http', 'https') and v.startswith('http://'): it2.defect('mixed-content', n, v)
                if u.scheme or v.startswith(('#', '//', 'data:', 'mailto:', 'tel:', 'javascript:')) or not u.path: continue
                path = unquote(u.path)
                t = os.path.normpath(os.path.join(base, path)).replace(os.sep, '/') if not path.startswith('/') else path.lstrip('/')
                cands = [t, t + '.html', t.rstrip('/') + '/index.html'] if (t == '.' or not os.path.splitext(t)[1]) else [t]
                if t in ('.', ''): cands = ['index.html']
                if not any(c in names for c in cands): it2.defect('broken-ref', n, f'<{tag} {k}="{v}"> -> {t} not in the zip')
    it2.notes.append(f'{nhtml} html pages parsed')
    it2.nr('console errors/warnings on load, failed requests, JS parse and unresolved globals, service-worker install/update path: browser check 2 of run_pass.mjs (import with --browser-pass)')
    # ---- 3 regression
    if args.baseline:
        r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/accept/regress_static.py'), '--baseline', args.baseline, '--candidate', zp, '--json', os.path.join(tempfile.gettempdir(), 'regress_static_%d.json' % os.getpid())], capture_output=True, text=True)
        jp = os.path.join(tempfile.gettempdir(), 'regress_static_%d.json' % os.getpid())
        if r.returncode == 2 or not os.path.exists(jp): it3.nr(f'regress_static.py could not run: {(r.stdout + r.stderr).strip()[-150:]}')
        else:
            res = json.load(open(jp)); os.remove(jp)
            for d in res['defects'][:200]: it3.defect(d['code'], d['where'], d['detail'])
            it3.notes.append(f"{len(res['notes'])} waived by tools/accept/regression_waivers.json (read only); {res['additions']} files only in the candidate")
    else: it3.nr('no --baseline (baseline/dist = production deploy 6abd6d62...) given')
    it3.nr('routes/features/screenshot and text diffs against the published build: browser check 3 of run_pass.mjs')
    # ---- 8 copy (local)
    if z.comment: it8.defect('zip-comment', zp, z.comment[:120])
    for n, i in infos.items():
        if i.comment: it8.defect('entry-comment', n, i.comment[:80])
        if re.search(r'(?i)claude|anthropic|\bllm\b|(^|[/_.-])ai([/_.-]|$)', n): it8.defect('name', n, 'file name names the build method')
        if i.file_size < 8 << 20 and not n.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif', '.woff', '.woff2', '.mp3', '.ogg', '.wav', '.glb', '.bin', '.zip')):
            if MARK.search(z.read(n)): it8.defect('owner-marker', n, 'owner-confirm marker in a shipped file')
        if n.lower().endswith('.pdf') and i.file_size < 60 << 20:
            try:
                from pypdf import PdfReader
                import io
                md = {k: str(v) for k, v in (PdfReader(io.BytesIO(z.read(n))).metadata or {}).items()}
                for k, v in md.items():
                    if re.search(r'(?i)claude|anthropic|\bllm\b|\bA\.?I\b|reportlab|generated by|language model|agent', v): it8.defect('pdf-metadata', n, f'{k}={v}')
            except Exception as e: it8.nr(f'PDF metadata of {n} unreadable: {e}')
    it8.nr('full byte-class copy audit (JS string literals via acorn, images EXIF/XMP, source maps, fonts, audio tags): tools/accept/copy_audit.mjs, check 8 of run_pass.mjs (import with --browser-pass)')
    return it1, it2, it3, it8, sha


def tutorial_item(path):
    it = Item('T', 'Tutorial PDF built, byte-stable and metadata-clean')
    jp = os.path.join(tempfile.gettempdir(), 'tut_%d.json' % os.getpid())
    out = path or os.path.join(tempfile.gettempdir(), 'tut_%d.pdf' % os.getpid())
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools/accept/tutorial_pdf_check.py'), '--out', out, '--json', jp], capture_output=True, text=True, cwd=REPO)
    if not os.path.exists(jp): it.nr(f'tutorial_pdf_check.py did not run: {(r.stdout + r.stderr).strip()[-200:]}'); return it
    res = json.load(open(jp)); os.remove(jp)
    for d in res['defects']: it.defect(d['code'], 'tutorial pdf', d['detail'])
    it.notes.append(f"{res['pages']} pages, sha256 {res['sha256']}")
    it.nr('that the tutorial text matches every changed control, screen and feature of the candidate (page-by-page read against the shipped UI, current screenshots, links click-tested, accessibility tags) needs a person or the browser lane')
    return it


def import_browser(args, sha, items):
    """merge the checks of a real run_pass.mjs pass into the items."""
    if not args.browser_pass: return {}
    bp = json.load(open(args.browser_pass)); info = {'file': args.browser_pass, 'verdict': bp.get('verdict')}
    byid = {it.id: it for it in items}
    if bp.get('candidate', {}).get('sha256') != sha:
        for it in items: it.defect('browser-pass-other-candidate', args.browser_pass, 'candidate sha256 of the imported pass differs from this candidate') if it.id in '2345678' else None
        return info
    soak = (bp.get('env') or {}).get('soakSeconds') or 0
    for c in bp.get('checks', []):
        it = byid.get(str(c['id']))
        if not it: continue
        # the browser lane owns the NOT-RUN parts of this item: drop the placeholders that name it, then judge it on its own result
        it.notrun = [n for n in it.notrun if 'run_pass.mjs' not in n and 'copy_audit.mjs' not in n]
        if c['status'] != 'RAN' or c.get('notRunParts'): it.nr(f"browser check {c['id']} did not fully run: {c.get('reason') or c.get('notRunParts')}")
        if c.get('defectCount'): it.defect('browser-check', f"check {c['id']}", f"{c['defectCount']} defects in {args.browser_pass}")
        if str(c['id']) == '5' and soak < 600: it.nr(f'soak was {soak} s; the acceptance soak is 10 minutes (600 s)')
    return info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--candidate'); ap.add_argument('--baseline'); ap.add_argument('--rebuilt-zip'); ap.add_argument('--browser-pass'); ap.add_argument('--tutorial-pdf')
    ap.add_argument('--new-run', action='store_true'); ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--status', action='store_true'); ap.add_argument('--out-dir', default=PASSES)
    a = ap.parse_args(argv)
    sf = os.path.join(a.out_dir, 'state.json')
    state = json.load(open(sf)) if os.path.exists(sf) else {'schema': 'accept-state/1', 'passes': [], 'consecutive_clean': 0, 'candidate_sha256': None, 'guard': None}
    if a.status:
        print(f"consecutive clean: {state['consecutive_clean']} of {WANT}; passes recorded: {len(state['passes'])}; candidate {state['candidate_sha256']}")
        print('ACCEPTANCE NOT REACHED' if state['consecutive_clean'] < WANT else f'{WANT} consecutive clean passes recorded (this is the checklist record; it is not a claim of zero errors)')
        return 0
    if not a.candidate: ap.error('--candidate is required')
    a.candidate = os.path.abspath(a.candidate)
    if a.new_run and not a.dry_run:
        arch = os.path.join(a.out_dir, 'archive-' + time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
        os.makedirs(arch, exist_ok=True)
        for f in os.listdir(a.out_dir):
            if re.match(r'pass-\d+\.(md|json)$|state\.json$', f): os.rename(os.path.join(a.out_dir, f), os.path.join(arch, f))
        state = {'schema': 'accept-state/1', 'passes': [], 'consecutive_clean': 0, 'candidate_sha256': None, 'guard': None}
    first = state['guard'] is None
    p0 = p0_governance(state, first)
    prev = state['candidate_sha256']
    it1, it2, it3, it8, sha = zip_items(a, state, prev)
    if sha and prev and sha != prev and not a.new_run:
        pass  # already a defect in item 1 (hash-changed); the counter resets and the run is NOT continued silently
    itT = tutorial_item(a.tutorial_pdf)
    items = [p0, it1, it2, it3, Item('4', 'Input matrix, desktop and phone'), Item('5', 'Performance and 10-minute soak'), Item('6', 'Accuracy (data checks, suites, clock oracle)'), Item('7', 'Visual QA at 360-1920'), it8, itT]
    byid = {i.id: i for i in items}
    byid['4'].nr('every control/key/drag/wheel/pinch with latency: browser check 4 (run_pass.mjs), plus real phones are not covered')
    byid['5'].nr('Lighthouse-style metrics, frame time at 1x/4x, 10-minute soak: browser check 5 (run_pass.mjs); GPU frame times need real_gpu_kit')
    byid['6'].nr('tools/t0/run_suites.mjs, verify_release.mjs, clock oracle, monuments checks: browser/node check 6 (run_pass.mjs)')
    byid['7'].nr('six widths, contrast, clipped text, layout shift: browser check 7 (run_pass.mjs)')
    binfo = import_browser(a, sha, items)
    defects = sum(len(i.defects) for i in items)
    verdict = 'DEFECTS' if defects else ('INCOMPLETE' if any(i.notrun for i in items) else 'CLEAN')
    n = len(state['passes']) + 1
    rec = {'schema': 'accept-pass/1', 'pass': n, 'candidate': os.path.relpath(a.candidate, REPO) if a.candidate.startswith(REPO) else a.candidate, 'candidate_sha256': sha, 'baseline': a.baseline, 'browser_pass': binfo,
           'verdict': verdict, 'items': [i.dump() for i in items], 'not_covered': ['real devices', 'Safari and Firefox unless a browser pass states them', 'human ear (audio), historian review']}
    state_new = dict(state)
    if verdict == 'CLEAN' and (state['consecutive_clean'] == 0 or state['candidate_sha256'] == sha): state_new['consecutive_clean'] = state['consecutive_clean'] + 1
    else: state_new['consecutive_clean'] = 0
    state_new['candidate_sha256'] = sha if (state['candidate_sha256'] is None or a.new_run) else state['candidate_sha256']
    state_new['passes'] = state['passes'] + [{'pass': n, 'verdict': verdict, 'candidate_sha256': sha, 'counter_after': state_new['consecutive_clean']}]
    rec['consecutive_clean_after'] = state_new['consecutive_clean']
    md = [f'# Final-acceptance pass {n}: {verdict}', '', f'Candidate `{rec["candidate"]}` sha256 `{sha}`. Consecutive clean passes after this one: **{state_new["consecutive_clean"]} of {WANT}**.', '',
          'A pass is CLEAN only if every item PASSES; a DEFECT or a NOT-RUN part sets the counter to 0. This file records what ran and what did not; it is not a claim of zero errors.', '', '| Item | Status | Defects | Parts not run |', '|---|---|---|---|']
    md += [f"| {i.id} {i.title} | {i.status} | {len(i.defects)} | {len(i.notrun)} |" for i in items]
    for i in items:
        md += ['', f'## {i.id} {i.title}: {i.status}']
        md += [f"- DEFECT `{d['code']}` {d['where']}: {d['detail']}" for d in i.defects[:60]] + [f'- NOT RUN: {x}' for x in i.notrun] + [f'- note: {x}' for x in i.notes]
    md += ['', '## Not covered by any pass', ''] + [f'- {x}' for x in rec['not_covered']]
    print(f'pass {n}: {verdict}; defects {defects}; counter {state_new["consecutive_clean"]}/{WANT}' + ('  (dry run, nothing written)' if a.dry_run else ''))
    if not a.dry_run:
        os.makedirs(a.out_dir, exist_ok=True)
        json.dump(rec, open(os.path.join(a.out_dir, f'pass-{n}.json'), 'w'), indent=1, sort_keys=True)
        open(os.path.join(a.out_dir, f'pass-{n}.md'), 'w', encoding='utf8', newline='\n').write('\n'.join(md) + '\n')
        json.dump(state_new, open(sf, 'w'), indent=1, sort_keys=True)
    return 0 if verdict == 'CLEAN' else 1


if __name__ == '__main__':
    sys.exit(main())
