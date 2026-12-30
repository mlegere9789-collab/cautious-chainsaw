"""DEC-COPYAUDIT-PROV-1: the shipped set carries no blocking copy-audit hit, and the shipped data states a repo path wherever a maker key is used.
Positive: the fresh pack audits clean; the kit data and the builders no longer use the word 'model' for a weapon pattern; every procedural.generator of the two claim files starts with a repo path.
Negative controls: a planted old wording is a blocking hit; a generator statement with no path is rejected by the same rule the test applies."""
import json, os, re, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
PATHLIKE = re.compile(r'^[^"\n]{0,119}?(?:/|\.(?:mjs|cjs|js|py|sh)\b)')   # what pack_theatre's isMakerMember looks for in the first 120 characters of the value


def audit(*args):
    return subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'copy_audit.py'), *args], capture_output=True, text=True, cwd=ROOT)


def generators(node, out):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == 'generator' and isinstance(v, str):
                out.append(v)
            else:
                generators(v, out)
    elif isinstance(node, list):
        for v in node:
            generators(v, out)
    return out


def test_pack_audit_has_no_blocking_hit():
    r = audit('--pack')
    assert r.returncode == 0, r.stdout[-1500:]
    assert re.search(r'\b0 blocking hit', r.stdout), r.stdout[-300:]


def test_kit_wording_has_no_model_word():
    for fn in ('kit_specs.json', 'weapons.json'):
        t = open(os.path.join(BT, 'kit', fn), encoding='utf-8').read()
        assert 'earliest model or pattern year' not in t and 'without a model; the 1861 model' not in t, fn
    for fn in ('recon_kit_validity.py', 'recon_q14_weapons.py'):
        t = open(os.path.join(ROOT, 'tools', 'bt', fn), encoding='utf-8').read()
        assert 'earliest model or pattern year' not in t and 'no model claimed' not in t, fn


def test_generator_statements_start_with_a_repo_path():
    for fn in ('claim-curation.json', 'placement-claims.json'):
        gs = generators(json.load(open(os.path.join(BT, 'app', 'data', fn), encoding='utf-8')), [])
        assert gs, fn
        for g in gs:
            assert PATHLIKE.match(g), (fn, g[:80])


def test_negative_controls():
    assert not PATHLIKE.match('Selection from the record, not generation: the reading takes the road that the held reports print for the formation named in `from` (see the file)')
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'a.json'), 'w').write(json.dumps({'validity_basis': 'the earliest model or pattern year that the label names'}))
        r = audit('--dist', d)
        assert '1 blocking hit' in r.stdout, r.stdout
