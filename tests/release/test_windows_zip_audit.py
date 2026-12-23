"""Tests of tools/release/windows_zip_audit.py.  Every rule has a positive case (the defect is found) and a negative case (a clean zip passes), built from
hand-written zips (raw bytes where the standard library would hide the defect), so a loosened rule fails here.

    python3 -m pytest tests/release/test_windows_zip_audit.py
"""
import hashlib, io, json, os, struct, subprocess, sys, zipfile, zlib

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'release'))
import windows_zip_audit as W  # noqa: E402


def sha(b):
    return hashlib.sha256(b).hexdigest()


def raw_zip(entries, comment=b'', zip64=False):
    """Hand-made zip.  entries: list of dicts {name: bytes|str, data, flags, method, mode, system, extra, comment, csize_override}.  Nothing is normalised."""
    out, cd = bytearray(), bytearray()
    for e in entries:
        name = e['name'] if isinstance(e['name'], bytes) else e['name'].encode('utf-8')
        data = e.get('data', b'x\n')
        flags = e.get('flags', 0x800 if any(b > 127 for b in name) else 0)
        method = e.get('method', 0)
        body = data if method == 0 else zlib.compress(data, 9)[2:-4]
        crc = zlib.crc32(data) & 0xFFFFFFFF
        extra = e.get('extra', b'')
        off = len(out)
        out += struct.pack('<IHHHHHIIIHH', 0x04034b50, 20, flags, method, 0, 0x21, crc, len(body), len(data), len(name), len(extra)) + name + extra + body
        system = e.get('system', 3)
        mode = e.get('mode', 0o100644)
        com = e.get('comment', b'')
        cd += struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, (system << 8) | 20, 20, flags, method, 0, 0x21, crc, len(body), len(data), len(name), len(extra), len(com), 0, 0, mode << 16, off) + name + extra + com
    cd_off = len(out)
    out += cd
    out += struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(entries), len(entries), len(cd), cd_off, len(comment)) + comment
    return bytes(out)


def audit(tmp_path, entries, name='t.zip', comment=b'', **opts):
    p = tmp_path / name
    p.write_bytes(raw_zip(entries, comment=comment))
    F, facts = W.audit_zip(str(p), dict({'require_index': True}, **opts))
    return F, facts


def codes(F, sev=None):
    return sorted({f.code for f in F if sev is None or f.sev == sev})


CLEAN = [{'name': 'index.html', 'data': b'<!doctype html>\n'}, {'name': 'assets/app-1234.js', 'data': b'1\n', 'method': 8}, {'name': '_headers', 'data': b'/*\n  X: y\n'}, {'name': 'data/a.json', 'data': b'{}\n'}]


def test_clean_zip_has_no_findings(tmp_path):
    F, facts = audit(tmp_path, CLEAN)
    assert [f for f in F if f.sev in ('ERROR', 'WARN')] == [], [str(f) for f in F]
    assert facts['entries'] == 4 and facts['zip64_used'] is False


@pytest.mark.parametrize('name', ['aux.js', 'data/NUL', 'x/con.txt', 'x/Prn.tar.gz', 'COM1.json', 'lpt9.mjs', 'nul .txt', 'x/AUX /y.json'])
def test_reserved_device_names(tmp_path, name):
    F, _ = audit(tmp_path, CLEAN + [{'name': name}])
    assert 'N-RESERVED' in codes(F, 'ERROR'), (name, [str(f) for f in F])


@pytest.mark.parametrize('name', ['console.js', 'auxiliary/a.json', 'null-island.json', 'com10.json', 'lpt.json', 'x/prn1.txt'])
def test_reserved_words_inside_longer_names_pass(tmp_path, name):
    F, _ = audit(tmp_path, CLEAN + [{'name': name}])
    assert 'N-RESERVED' not in codes(F), (name, [str(f) for f in F])


@pytest.mark.parametrize('name', ['a/b.', 'a/b ', 'x./y.json', 'x /y.json'])
def test_trailing_dot_or_space(tmp_path, name):
    F, _ = audit(tmp_path, CLEAN + [{'name': name}])
    assert 'N-TRAILING' in codes(F, 'ERROR'), name


@pytest.mark.parametrize('name', ['a<b', 'a>b', 'a:b.json', 'a"b', 'a|b', 'a?b', 'a*b', 'a\\b', 'a\x01b', 'a\x1fb', 'a\x7fb'])
def test_forbidden_characters_and_control(tmp_path, name):
    F, _ = audit(tmp_path, CLEAN + [{'name': name}])
    assert codes(F, 'ERROR') and ({'N-CHARS', 'N-CTRL'} & set(codes(F, 'ERROR'))), (name, [str(f) for f in F])


def test_case_collision_and_normalisation_collision(tmp_path):
    F, _ = audit(tmp_path, CLEAN + [{'name': 'Data/a.json'}, {'name': 'data/b.json'}])
    assert 'N-CASE' in codes(F, 'ERROR')                       # two spellings of one folder
    F, _ = audit(tmp_path, CLEAN + [{'name': 'assets/App-1234.js'}])
    assert 'N-CASE' in codes(F, 'ERROR')                       # two spellings of one file
    F, _ = audit(tmp_path, CLEAN + [{'name': 'caf\u00e9.json'}, {'name': 'cafe\u0301.json'}])
    assert 'N-CASE' in codes(F, 'ERROR')                       # NFC against NFD
    F, _ = audit(tmp_path, CLEAN + [{'name': 'a.json'}, {'name': 'a.json.'}])
    assert 'N-CASE' in codes(F, 'ERROR')                       # a trailing dot is stripped by Windows
    F, _ = audit(tmp_path, CLEAN + [{'name': 'data/b.json'}, {'name': 'data/c.json'}])
    assert 'N-CASE' not in codes(F)


def test_file_and_folder_with_one_name(tmp_path):
    F, _ = audit(tmp_path, CLEAN + [{'name': 'data'}])
    assert 'N-FILEDIR' in codes(F, 'ERROR')


def test_duplicate_entries(tmp_path):
    F, _ = audit(tmp_path, CLEAN + [{'name': 'data/a.json', 'data': b'{"x":1}\n'}])
    assert 'N-DUPLICATE' in codes(F, 'ERROR')


def test_path_length_depth_and_component(tmp_path):
    F, facts = audit(tmp_path, CLEAN + [{'name': 'd/' + 'x' * 238 + '.json'}])
    assert 'N-PATHLEN' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'd/' + 'x' * 236 + '.js'}])          # 2 + 236 + 3 = 241 > 240
    assert 'N-PATHLEN' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'd/' + 'x' * 234 + '.js'}])          # 239
    assert 'N-PATHLEN' not in codes(F)
    F, _ = audit(tmp_path, CLEAN + [{'name': '/'.join(['d'] * 33) + '/f.json'}])
    assert 'N-DEPTH' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'd/' + 'x' * 256}])
    assert 'N-COMPLEN' in codes(F, 'ERROR')


def test_unsafe_components_and_absolute_paths(tmp_path):
    for n in ['../x.json', 'a/../x.json', 'a//b.json', '/abs.json', 'C:/x.json', './x.json']:
        F, _ = audit(tmp_path, CLEAN + [{'name': n}])
        assert set(codes(F, 'ERROR')) & {'N-DOTCOMP', 'N-EMPTYCOMP', 'N-ABSOLUTE'}, n


def test_non_ascii_name_needs_the_utf8_flag(tmp_path):
    name = 'img/caf\u00e9.png'.encode('utf-8')
    F, _ = audit(tmp_path, CLEAN + [{'name': name, 'flags': 0}])
    assert 'N-UTF8FLAG' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': name, 'flags': 0x800}])
    assert 'N-UTF8FLAG' not in codes(F) and 'N-UTF8INVALID' not in codes(F)
    F, _ = audit(tmp_path, CLEAN + [{'name': b'img/caf\xe9.png', 'flags': 0}])         # latin-1 bytes, no flag: encoding unknowable
    assert 'N-UTF8FLAG' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': b'img/caf\xe9.png', 'flags': 0x800}])     # flagged but not UTF-8
    assert 'N-UTF8INVALID' in codes(F, 'ERROR')


def test_symlink_special_and_directory_entries(tmp_path):
    F, _ = audit(tmp_path, CLEAN + [{'name': 'lnk.html', 'mode': 0o120777, 'data': b'index.html'}])
    assert 'Z-SYMLINK' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'dev', 'mode': 0o020644}])
    assert 'Z-SPECIAL' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'sub/', 'mode': 0o040755, 'data': b''}])
    assert 'Z-DIRENTRY' in codes(F, 'WARN')


def test_method_and_encryption(tmp_path):
    F, _ = audit(tmp_path, CLEAN + [{'name': 'enc.bin', 'flags': 1}])
    assert 'Z-ENCRYPTED' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'x.bin', 'method': 0}, {'name': 'y.bin', 'method': 8}])
    assert 'Z-METHOD' not in codes(F)


def test_zip_comment_entry_comment_and_extra(tmp_path):
    F, _ = audit(tmp_path, CLEAN, comment=b'made by something')
    assert 'C-ZIPCOMMENT' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'c.json', 'comment': b'note'}])
    assert 'C-ENTRYCOMMENT' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'e.json', 'extra': struct.pack('<HH', 0x5455, 5) + b'\x01\0\0\0\0'}])
    assert 'Z-EXTRA' in codes(F, 'WARN')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'claude-notes.json'}])
    assert 'C-NAME' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN, name='gettysburg-anthropic.zip')
    assert 'C-ZIPNAME' in codes(F, 'ERROR')


def test_index_at_root(tmp_path):
    F, _ = audit(tmp_path, [{'name': 'site/index.html'}, {'name': 'site/_headers'}])
    assert 'Z-ROOT' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, [{'name': 'site/index.html'}], require_index=False)
    assert 'Z-ROOT' not in codes(F)


def test_bad_crc_and_local_header_mismatch(tmp_path):
    b = bytearray(raw_zip(CLEAN))
    i = b.find(b'<!doctype html>')
    b[i] ^= 0x20                                   # flip a byte of the first file's data
    p = tmp_path / 'crc.zip'
    p.write_bytes(bytes(b))
    F, _ = W.audit_zip(str(p), {})
    assert 'Z-DATA' in codes(F, 'ERROR')
    b = bytearray(raw_zip(CLEAN))
    j = b.find(b'data/a.json')                     # local header name differs from the central directory name
    b[j] = ord('D')
    p.write_bytes(bytes(b))
    F, _ = W.audit_zip(str(p), {})
    assert 'Z-LOCALNAME' in codes(F, 'ERROR') or 'N-CASE' in codes(F, 'ERROR')


def test_not_a_zip(tmp_path):
    p = tmp_path / 'n.zip'
    p.write_bytes(b'not a zip at all')
    F, _ = W.audit_zip(str(p), {})
    assert 'Z-STRUCTURE' in codes(F, 'ERROR')


def test_big_file_threshold(tmp_path, monkeypatch):
    monkeypatch.setattr(W, 'BIG_FILE', 100)
    F, _ = audit(tmp_path, CLEAN + [{'name': 'big.bin', 'data': b'x' * 101}])
    assert 'Z-BIG' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'ok.bin', 'data': b'x' * 100}])
    assert 'Z-BIG' not in codes(F)


def test_bom_and_line_endings(tmp_path):
    F, _ = audit(tmp_path, CLEAN + [{'name': 'data/bom.json', 'data': b'\xef\xbb\xbf{}\n'}])
    assert 'T-BOM' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, [{'name': 'index.html', 'data': b'\xef\xbb\xbf<!doctype html>\n'}])
    assert 'T-BOM' in codes(F, 'WARN')            # html: warned, not blocked
    F, _ = audit(tmp_path, CLEAN + [{'name': '_redirects', 'data': b'\xef\xbb\xbf/a /b 301\n'}])
    assert 'T-BOM' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': 'x.css', 'data': b'a{}\r\nb{}\r\n'}])
    assert 'T-CRLF' in codes(F, 'WARN') and 'T-MIXED' not in codes(F)
    F, _ = audit(tmp_path, CLEAN + [{'name': 'x.css', 'data': b'a{}\r\nb{}\n'}])
    assert 'T-MIXED' in codes(F, 'WARN')
    F, _ = audit(tmp_path, CLEAN + [{'name': '_headers2', 'data': b'x\r\n'}, {'name': 'robots.txt', 'data': b'a\r\nb\n'}])
    assert 'T-MIXED' in codes(F, 'ERROR')         # a config file with mixed endings blocks
    F, _ = audit(tmp_path, CLEAN + [{'name': 'x.txt', 'data': b'a\rb\r'}])
    assert 'T-LONECR' in codes(F, 'WARN')


def test_digest_of_a_text_file_is_checked_and_crlf_is_informational_when_it_matches(tmp_path):
    good = b'a\r\nb\r\n'
    man = {'assets': {'assets/x.css': {'bytes': len(good), 'sha256': sha(good)}}}
    entries = CLEAN + [{'name': 'assets/x.css', 'data': good}, {'name': '_ops/asset-manifest.json', 'data': json.dumps(man).encode()}]
    F, facts = audit(tmp_path, entries)
    assert 'T-HASH' not in codes(F) and facts['digests_bad'] == 0 and facts['digests_checked'] == 1
    assert [f.sev for f in F if f.code == 'T-CRLF'] == ['INFO']
    converted = CLEAN + [{'name': 'assets/x.css', 'data': b'a\nb\n'}, {'name': '_ops/asset-manifest.json', 'data': json.dumps(man).encode()}]     # CRLF converted to LF after the digest was taken
    F, facts = audit(tmp_path, converted)
    assert 'T-HASH' in codes(F, 'ERROR') and facts['digests_bad'] == 1
    gone = CLEAN + [{'name': '_ops/asset-manifest.json', 'data': json.dumps(man).encode()}]
    F, _ = audit(tmp_path, gone)
    assert 'T-HASH' in codes(F, 'ERROR')           # listed, absent


def test_files_tsv_beside_the_zip_is_checked(tmp_path):
    p = tmp_path / 'p.zip'
    p.write_bytes(raw_zip(CLEAN))
    lines = ['%s\t%d\t%s\n' % (e['name'], len(e.get('data', b'x\n')), sha(e.get('data', b'x\n'))) for e in CLEAN]
    (tmp_path / 'p.zip.files.tsv').write_text(''.join(lines))
    F, facts = W.audit_zip(str(p), {})
    assert 'T-HASH' not in codes(F) and facts['digests_checked'] == len(CLEAN)
    (tmp_path / 'p.zip.files.tsv').write_text(''.join(lines).replace(sha(b'{}\n'), '0' * 64))
    F, _ = W.audit_zip(str(p), {})
    assert 'T-HASH' in codes(F, 'ERROR')


def make_pyramid(items, index_extra=None, version=None):
    """A pyramid as stage_assets.py writes it: {dir name: {relative name: bytes}} with the dir named v1-<8 hex of the stager's sha_tree> and an index.json that says so."""
    th = W.sha_tree({k: sha(v) for k, v in items.items()})
    ver = version or 'v1-' + th[:8]
    d = dict(items)
    d['index.json'] = json.dumps(dict({'version': ver, 'tree_hash': th}, **(index_extra or {}))).encode()
    return 'tiles1863/' + ver + '/', {'tiles1863/' + ver + '/' + k: v for k, v in d.items()}


PYR = {'11/1/1.webp': b'tile-a', '11/1/2.webp': b'tile-b', 'changed/13/1/1.png': b'png', 'overlays.json': b'{}', 'ABOUT.txt': b'about'}


def tsv(tmp_path, files, name='ref.files.tsv'):
    ref = tmp_path / name
    ref.write_text(''.join('%s\t%d\t%s\n' % (k, len(v), sha(v)) for k, v in files.items()))
    return str(ref)


def test_immutable_path_is_compared_with_earlier_packs(tmp_path):
    pre, tiles = make_pyramid(PYR)
    entries = CLEAN + [{'name': k, 'data': v} for k, v in tiles.items()]
    ref = tsv(tmp_path, tiles)
    F, facts = audit(tmp_path, entries, reference=[ref])
    assert 'I-IMMUTABLE' not in codes(F) and not codes(F, 'ERROR'), [str(f) for f in F]
    assert facts['immutable_prefixes'] == [pre] and facts['immutable_vs_reference'][0]['identical'] == len(tiles)
    # one file of a served name changed: the name would carry other bytes
    changed = dict(tiles)
    changed[pre + '11/1/1.webp'] = b'tile-A'
    F, facts = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in changed.items()], reference=[ref], immutable_prefix=pre)
    assert 'I-IMMUTABLE' in codes(F, 'ERROR') and facts['immutable_vs_reference'][0]['changed'] == 1
    F, _ = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in changed.items()], reference=[ref], immutable_prefix=pre, immutable_severity='WARN')
    assert 'I-IMMUTABLE' in codes(F, 'WARN') and 'I-IMMUTABLE' not in codes(F, 'ERROR')
    added = entries + [{'name': pre + '11/1/3.webp', 'data': b'new'}]
    F, _ = audit(tmp_path, added, reference=[ref])
    assert 'I-IMMUTABLE' in codes(F, 'ERROR')      # a file added under a served immutable path also counts
    removed = CLEAN + [{'name': k, 'data': v} for k, v in list(tiles.items())[:2]]
    F, _ = audit(tmp_path, removed, reference=[ref])
    assert 'I-IMMUTABLE' in codes(F, 'ERROR')


def test_a_new_pyramid_under_its_own_name_does_not_compete_with_the_old_one(tmp_path):
    """The adoption of 2026-12-24: the earlier packs carry one pyramid under its name; this zip carries a different pyramid under its own content-hash name and none under the old one."""
    old_pre, old = make_pyramid(PYR)
    new_pre, new = make_pyramid(dict(PYR, **{'11/1/1.webp': b'tile-a-rebuilt'}))
    assert old_pre != new_pre
    ref = tsv(tmp_path, old)
    F, facts = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in new.items()], reference=[ref])
    assert not codes(F, 'ERROR') and not codes(F, 'WARN'), [str(f) for f in F]
    assert 'I-ABSENT' in codes(F, 'INFO') and facts['immutable_prefixes'] == sorted([old_pre, new_pre])
    assert facts['pyramids'][0]['dir'] == new_pre.split('/')[1] and facts['pyramids'][0]['name_is_content_hash'] is True
    # the same new bytes under the OLD name (the R1g stand-in) are exactly what must fail, twice: another pyramid than the earlier packs, and a name that is not the content hash
    standin = {old_pre + k.split('/', 2)[2]: v for k, v in new.items()}
    F, _ = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in standin.items()], reference=[ref])
    assert {'I-IMMUTABLE', 'I-NAMECONTENT', 'I-NAMEVERSION'} <= set(codes(F, 'ERROR')), [str(f) for f in F]


def test_the_pyramid_names_itself_after_its_content(tmp_path):
    pre, tiles = make_pyramid(PYR)
    F, facts = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in tiles.items()])
    assert not codes(F, 'ERROR') and facts['pyramid']['tree_hash_ok'] is True and facts['pyramid']['content_version'] == pre.split('/')[1]
    # index.json that names another version than the directory
    _, other = make_pyramid(PYR, version='v1-00000000')
    other = {pre + k.split('/', 2)[2]: v for k, v in other.items()}
    F, _ = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in other.items()])
    assert 'I-NAMEVERSION' in codes(F, 'ERROR') and 'I-NAMECONTENT' not in codes(F)
    # a directory whose name is not the hash of its files, with an index.json that agrees with the name
    wrong_pre, wrong = make_pyramid(PYR, version='v1-65d491b8')
    F, facts = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in wrong.items()])
    assert 'I-NAMECONTENT' in codes(F, 'ERROR') and 'I-NAMEVERSION' not in codes(F) and facts['pyramid']['name_is_content_hash'] is False
    # a changed tile under a right name: the name no longer matches, the tree hash of index.json no longer matches
    broken = dict(tiles)
    broken[pre + '11/1/1.webp'] = b'tile-X'
    F, facts = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in broken.items()])
    assert {'I-NAMECONTENT', 'I-TREEHASH'} <= set(codes(F, 'ERROR')) and facts['pyramid']['tree_hash_ok'] is False
    # a stray file and a missing index.json
    F, _ = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in tiles.items()] + [{'name': pre + 'notes.txt', 'data': b'x'}])
    assert 'I-STRAY' in codes(F, 'ERROR')
    F, _ = audit(tmp_path, CLEAN + [{'name': k, 'data': v} for k, v in tiles.items() if not k.endswith('index.json')])
    assert 'I-INDEX' in codes(F, 'ERROR')


def test_pack_zip_refuses_a_pyramid_that_is_not_named_after_its_content(tmp_path):
    sys.path.insert(0, os.path.join(REPO, 'tools', 'ship'))
    import pack_zip
    pre, tiles = make_pyramid(PYR)
    notes = pack_zip.check_pyramids(dict({'index.html': b'x'}, **tiles))
    assert len(notes) == 1 and pre in notes[0]
    assert pack_zip.check_pyramids({'index.html': b'x'}) == []
    _, wrong = make_pyramid(PYR, version='v1-65d491b8')
    for files in (dict({'index.html': b'x'}, **wrong), dict({'index.html': b'x'}, **dict(tiles, **{pre + '11/1/1.webp': b'tile-X'}))):
        with pytest.raises(SystemExit):
            pack_zip.check_pyramids(files)


def test_the_adopted_pyramid_is_what_the_patch_and_the_committed_list_say():
    """docs/release/TILES-ADOPT-2026-12-24.md: the version in tools/t0/patches/BASE1863@R1h.json is the version the stager's rule gives for the committed file list of the rebuilt pyramid
    (docs/basemap1863/REBUILD-2026-12-24.pyramid-v1-22e20fb7.tsv), and the registered patch of R1d..R1g still names the other pyramid (frozen)."""
    lst = os.path.join(REPO, 'docs', 'basemap1863', 'REBUILD-2026-12-24.pyramid-v1-22e20fb7.tsv')
    rows = [ln.rstrip('\n').split('\t') for ln in open(lst, encoding='utf-8') if ln.strip()]
    items = {r[0].split('/', 2)[2]: r[2] for r in rows if r[0].split('/', 2)[2] != 'index.json'}
    assert len(rows) == 1885 and len(items) == 1884
    ver = 'v1-' + W.sha_tree(items)[:8]
    assert ver == 'v1-22e20fb7' and all(r[0].startswith('tiles1863/%s/' % ver) for r in rows)
    variant = json.load(open(os.path.join(REPO, 'tools', 't0', 'patches', 'BASE1863@R1h.json'), encoding='utf-8'))
    frozen = json.load(open(os.path.join(REPO, 'tools', 't0', 'patches', 'BASE1863.json'), encoding='utf-8'))
    text, ftext = json.dumps(variant), json.dumps(frozen)
    assert ver in text and 'v1-65d491b8' not in text
    assert 'v1-65d491b8' in ftext and ver not in ftext
    # nothing but the pyramid's own constants differs: same patch ids, same targets, same anchors, same replacement text apart from the runtime patch
    assert [p['id'] for p in variant['patches']] == [p['id'] for p in frozen['patches']]
    for v, f in zip(variant['patches'], frozen['patches']):
        if v['id'] != 'B63:engine+roads-data':
            assert v == f, v['id']


def test_dist_directory_symlink(tmp_path):
    d = tmp_path / 'dist'
    d.mkdir()
    (d / 'index.html').write_bytes(b'x')
    F, n = W.audit_dist(str(d))
    assert F == [] and n == 1
    try:
        os.symlink(str(d / 'index.html'), str(d / 'l.html'))
    except OSError:
        pytest.skip('symlinks are not available on this volume')
    F, _ = W.audit_dist(str(d))
    assert 'D-SYMLINK' in codes(F, 'ERROR')


def test_cli_exit_codes(tmp_path):
    ok = tmp_path / 'ok.zip'
    ok.write_bytes(raw_zip(CLEAN))
    bad = tmp_path / 'bad.zip'
    bad.write_bytes(raw_zip(CLEAN + [{'name': 'aux.js'}]))
    run = lambda *a: subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'release', 'windows_zip_audit.py')] + list(a), capture_output=True, text=True, encoding='utf-8')
    assert run('--zip', str(ok)).returncode == 0
    r = run('--zip', str(bad), '--json', str(tmp_path / 'o.json'))
    assert r.returncode == 1 and 'N-RESERVED' in r.stdout
    j = json.load(open(tmp_path / 'o.json', encoding='utf-8'))
    assert any(f['code'] == 'N-RESERVED' for f in j['findings'][str(bad)])
    assert run().returncode == 2
    assert run('--zip', str(tmp_path / 'missing.zip')).returncode == 2


def test_name_findings_are_a_pure_function_of_the_name():
    assert W.name_findings('index.html') == [] and W.name_findings('a/b/c.json') == []
    assert [f.code for f in W.name_findings('CON')] == ['N-RESERVED']
    assert [f.code for f in W.name_findings('x/COM\u00b9')] == ['N-RESERVED-EXT']


def test_pack_zip_refuses_unsafe_names_by_the_same_rules(tmp_path):
    sys.path.insert(0, os.path.join(REPO, 'tools', 'ship'))
    import pack_zip
    pack_zip.check_portable({'index.html': b'x', 'a/b.js': b'x'})
    for files in ({'index.html': b'x', 'aux.js': b'x'}, {'index.html': b'x', 'A.js': b'x', 'a.js': b'x'}, {'index.html': b'x', 'x.': b'x'}):
        with pytest.raises(SystemExit):
            pack_zip.check_portable(files)


def test_the_real_zip_writers_pass_this_audit(tmp_path):
    """The two packers write zips this audit reads without a single ERROR: pack_zip.py (Python zipfile) and makeZip of pack_theatre.mjs (own writer, UTF-8 flag always set)."""
    d = tmp_path / 'dist'
    (d / 'assets').mkdir(parents=True)
    for n, b in {'index.html': b'<!doctype html>\n', 'assets/a-1.js': b'1\n', '_headers': b'/*\n  X-Content-Type-Options: nosniff\n', 'caf\u00e9.txt': b'x\n'}.items():
        (d / n).write_bytes(b)
    out = tmp_path / 'p.zip'
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'ship', 'pack_zip.py'), '--dist', str(d), '--out', str(out)], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stdout + r.stderr
    F, facts = W.audit_zip(str(out), {})
    assert not [f for f in F if f.sev == 'ERROR'], [str(f) for f in F]
    assert facts['utf8_flag_entries'] == 1                       # only the non-ASCII name carries the flag
    js = "import {makeZip} from %s; import fs from 'node:fs'; fs.writeFileSync(process.argv[1], makeZip([{name:'index.html',data:Buffer.from('<!doctype html>\\n')},{name:'app/caf\\u00e9.json',data:Buffer.from('{}\\n')}]))" % json.dumps('file://' + os.path.join(REPO, 'tools', 'bt', 'pack_theatre.mjs').replace(os.sep, '/'))
    out2 = tmp_path / 'bt.zip'
    r = subprocess.run(['node', '--input-type=module', '-e', js, str(out2)], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stdout + r.stderr
    F, facts = W.audit_zip(str(out2), {})
    assert not [f for f in F if f.sev == 'ERROR'], [str(f) for f in F]
    assert facts['utf8_flag_entries'] == 2 and facts['non_ascii_names'] == 1
