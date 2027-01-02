"""Tests of tools/accept/{accept_checklist,regress_static,req_status,tutorial_pdf_check}.py (no browser, no network, tiny memory)."""
import hashlib, importlib.util, json, os, sys, zipfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'accept'))


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, 'tools/accept', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def mkzip(path, files, comment=b''):
    with zipfile.ZipFile(path, 'w') as z:
        for n, b in files.items(): z.writestr(n, b)
        z.comment = comment
    return str(path)


GOOD = {'index.html': '<a href="about.html">a</a><img src="img/a.png">', 'about.html': '<p>x</p>', 'img/a.png': b'png', '_headers': '/*\n  X-Frame-Options: DENY\n'}


def stub(ck, tmp):
    from_p0 = ck.Item('P0', 'p0'); ck.p0_governance = lambda state, first: (state.setdefault('guard', {'x': 1}) and from_p0 or from_p0)
    ck.tutorial_item = lambda path: ck.Item('T', 't')


def run(ck, tmp, zp, browser=None, extra=()):
    args = ['--candidate', zp, '--out-dir', str(tmp / 'fp')] + (['--browser-pass', browser] if browser else []) + list(extra)
    return ck.main(args)


def browser_pass(tmp, sha, defects=0, soak=600, name='bp.json'):
    checks = [{'id': i, 'title': str(i), 'status': 'RAN', 'notRunParts': [], 'defectCount': 0, 'reason': None} for i in range(1, 9)]
    checks[3]['defectCount'] = defects
    p = tmp / name; p.write_text(json.dumps({'candidate': {'sha256': sha}, 'verdict': 'x', 'env': {'soakSeconds': soak}, 'checks': checks})); return str(p)


def test_without_browser_pass_is_incomplete_never_clean(tmp_path):
    ck = load('accept_checklist'); stub(ck, tmp_path)
    zp = mkzip(tmp_path / 'c.zip', GOOD)
    assert run(ck, tmp_path, zp) == 1
    st = json.load(open(tmp_path / 'fp/state.json'))
    assert st['consecutive_clean'] == 0 and st['passes'][0]['verdict'] == 'INCOMPLETE'


def test_broken_link_comment_and_marker_are_defects(tmp_path):
    ck = load('accept_checklist'); stub(ck, tmp_path)
    files = dict(GOOD); files['index.html'] = '<a href="nowhere.html">a</a> [OWNER TO CONFIRM]'
    zp = mkzip(tmp_path / 'c.zip', files, b'made with Claude')
    run(ck, tmp_path, zp)
    rec = json.load(open(tmp_path / 'fp/pass-1.json'))
    codes = {d['code'] for i in rec['items'] for d in i['defects']}
    assert {'broken-ref', 'zip-comment', 'owner-marker'} <= codes and rec['verdict'] == 'DEFECTS'


def test_clean_counter_counts_and_resets(tmp_path):
    ck = load('accept_checklist'); stub(ck, tmp_path)
    zp = mkzip(tmp_path / 'c.zip', GOOD); sha = hashlib.sha256(open(zp, 'rb').read()).hexdigest()
    rb = zp  # a second copy with identical bytes stands for the rebuild
    ok = browser_pass(tmp_path, sha)
    for k in (1, 2, 3):
        assert run(ck, tmp_path, zp, ok, ['--rebuilt-zip', rb, '--baseline', zp]) == 0
        assert json.load(open(tmp_path / 'fp/state.json'))['consecutive_clean'] == k
    bad = browser_pass(tmp_path, sha, defects=2, name='bad.json')
    assert run(ck, tmp_path, zp, bad, ['--rebuilt-zip', rb, '--baseline', zp]) == 1
    assert json.load(open(tmp_path / 'fp/state.json'))['consecutive_clean'] == 0


def test_short_soak_and_other_candidate_are_not_clean(tmp_path):
    ck = load('accept_checklist'); stub(ck, tmp_path)
    zp = mkzip(tmp_path / 'c.zip', GOOD); sha = hashlib.sha256(open(zp, 'rb').read()).hexdigest()
    assert run(ck, tmp_path, zp, browser_pass(tmp_path, sha, soak=120), ['--rebuilt-zip', zp, '--baseline', zp]) == 1
    assert run(ck, tmp_path, zp, browser_pass(tmp_path, 'f' * 64, name='o.json'), ['--rebuilt-zip', zp, '--baseline', zp]) == 1


def test_changed_candidate_hash_between_passes_is_a_defect(tmp_path):
    ck = load('accept_checklist'); stub(ck, tmp_path)
    z1 = mkzip(tmp_path / 'c.zip', GOOD); run(ck, tmp_path, z1)
    z1 = mkzip(tmp_path / 'c.zip', dict(GOOD, **{'about.html': '<p>y</p>'})); run(ck, tmp_path, z1)
    rec = json.load(open(tmp_path / 'fp/pass-2.json'))
    assert any(d['code'] == 'hash-changed' for i in rec['items'] for d in i['defects'])


def test_dry_run_writes_nothing(tmp_path):
    ck = load('accept_checklist'); stub(ck, tmp_path)
    run(ck, tmp_path, mkzip(tmp_path / 'c.zip', GOOD), extra=['--dry-run'])
    assert not (tmp_path / 'fp').exists()


def test_guard_detects_a_changed_gate_file(tmp_path, monkeypatch):
    ck = load('accept_checklist')
    g = tmp_path / 'G'; (g / 'gate_results').mkdir(parents=True)
    (g / 'gates.json').write_text('{"Q01":"a"}'); (g / 'gate_results/thresholds.json').write_text('{}')
    (g / 'requirements.json').write_text(json.dumps({'requirements': {'R01': {'text': 'x'}}}))
    monkeypatch.setattr(ck, 'G', str(g))
    class R:  # no subprocess work in the unit test
        returncode = 0; stdout = ''; stderr = ''
    monkeypatch.setattr(ck.subprocess, 'run', lambda *a, **k: R())
    st = {}
    assert ck.p0_governance(st, True).status == 'PASS'
    (g / 'gates.json').write_text('{"Q01":"lowered"}')
    it = ck.p0_governance(st, False)
    assert it.status == 'DEFECT' and it.defects[0]['code'] == 'guard-changed'


def test_regress_static_finds_removed_shrunk_and_dropped_header(tmp_path):
    rs = load('regress_static')
    base = tmp_path / 'b'; (base / 'assets').mkdir(parents=True)
    (base / 'index.html').write_text('x'); (base / 'gone.html').write_text('x')
    (base / 'data.json').write_text(json.dumps({'a': [1, 2, 3], 'k': 1})); (base / 'assets/app-AbCdEfGh.js').write_text('1' * 3000)
    (base / '_headers').write_text('/*\n  X-Frame-Options: DENY\n  Cache-Control: x\n')
    cz = mkzip(tmp_path / 'c.zip', {'index.html': 'x', 'data.json': json.dumps({'a': [1]}), 'assets/app-ZZZZZZZZ.js': '1' * 100, '_headers': '/*\n  Cache-Control: x\n', 'new.html': 'n'})
    d, notes, adds = rs.compare(rs.Tree(str(base)), rs.Tree(cz), [])
    codes = {(x['code'], x['where']) for x in d}
    assert ('file-missing', 'gone.html') in codes and ('route-missing', '/gone') in codes
    assert ('data-regressed', 'data.json') in codes and ('file-shrank', 'assets/app-AbCdEfGh.js') in codes
    assert any(x['code'] == 'config-rule-dropped' and 'X-Frame-Options' in x['detail'] for x in d)
    assert adds == ['new.html']
    d2, n2, _ = rs.compare(rs.Tree(str(base)), rs.Tree(cz), [{'kind': 'file', 'target': 'gone.html', 'reason': 'r'}, {'kind': 'route', 'target': '/gone', 'reason': 'r'}])
    assert not any(x['where'] in ('gone.html', '/gone') for x in d2) and len(n2) == 2


def test_req_status_is_deterministic_and_never_claims_completion():
    rq = load('req_status')
    t1, t2 = rq.build(), rq.build()
    assert t1 == t2
    for rid in ['R%02d' % i for i in range(1, 23)] + ['OA%02d' % i for i in range(1, 10)]:
        assert f'| {rid} |' in t1, rid
    summary = [l for l in t1.splitlines() if l.startswith('| R') or l.startswith('| OA')]
    assert not any('100%' in l for l in summary)
    assert 'complete' not in ''.join(l for l in t1.splitlines() if l.startswith('| R') or l.startswith('| OA')).replace('not shown complete', '').replace('incomplete', '')


def test_req_status_file_is_current():
    assert load('req_status').main(['--check']) == 0


def test_tutorial_audit_rejects_tool_names(tmp_path):
    tc = load('tutorial_pdf_check')
    assert tc.BAD.search('Producer: ReportLab') and tc.BAD.search('made by Claude') and tc.BAD.search('an AI tool')
    assert not tc.BAD.search('Cemetery Ridge and the Plum Run valley')


def test_tutorial_audit_requires_tags_language_and_alt_text(tmp_path):
    tc = load('tutorial_pdf_check')
    from reportlab.pdfgen import canvas
    from pypdf import PdfReader
    p = tmp_path / 'plain.pdf'; c = canvas.Canvas(str(p)); c.drawString(72, 720, 'Plain untagged page'); c.save()
    out, meta = tc.audit_access(PdfReader(str(p)))
    codes = {d[0] for d in out}
    assert {'no-language', 'not-marked', 'no-structure-tree', 'no-outline', 'no-title-display'} <= codes, codes
