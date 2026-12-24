#!/usr/bin/env python3
"""Windows and drag-and-drop safety audit of a release zip (read-only; nothing is built, deployed or uploaded).

  python3 -I tools/release/windows_zip_audit.py --zip deliver/<site>.zip [--zip <theatre>.zip ...] [options]

The owner publishes drag-and-drop zips from Windows.  This reads each zip BYTE BY BYTE from its own central directory (not through a library that
hides the raw flags) and reports what breaks on Windows (Explorer, Expand-Archive, 7-Zip, MAX_PATH) and in a drag-and-drop upload:

  names      reserved device names (CON PRN AUX NUL COM1-9 LPT1-9, with or without an extension, also with spaces before the dot), a trailing dot or space,
             the characters < > : " | ? * \\ and control characters, a leading drive letter / absolute path / '..' / '.' / empty component, names that differ only
             by case or by Unicode normalisation or only by a trailing dot/space (collisions on a case-insensitive filesystem), a name that is a file AND a folder,
             a component over 255 characters, a path over 240 characters (260 minus a 20-character extraction folder), a depth over 32
  entries    non-ASCII names without the UTF-8 flag (bit 11) or with invalid UTF-8, duplicate entries, symlinks / special files / directory entries, encryption,
             compression methods other than stored and deflate, zip64 (used, or needed), files over 100 MB (decimal), a bad CRC, a local header that disagrees
             with the central directory, an index.html that is not at the root
  text       a byte-order mark, CRLF, mixed line endings and lone CR in every text asset; the digests of files that something reads by hash
             (_ops/asset-manifest.json, the pack's own <zip>.files.tsv, --build-manifest manifest.json) checked against the bytes in the zip
  immutable  every file under an immutable path (every tiles1863/<version>/ directory of the zip, or the one --immutable-prefix names) compared with earlier packs
             (--reference <x>.files.tsv or <x>.zip, repeatable): changed, added and removed files (a path an earlier pack carried and this zip does not carry is INFO: the name is
             unclaimed); and a pyramid whose directory name is not the stager's hash of its own files, whose index.json version or tree hash disagrees with the directory or the files,
             or that holds a file no pyramid holds (ERROR: `immutable` keeps a name for a year, so a name must be the hash of what it holds)
  copy       the zip comment, every entry comment, every extra field, every entry name and the zip's file name scanned for AI / maker names; --copy-audit also
             runs the repository's own copy audits (tools/accept/copy_audit.mjs on a site zip, tools/bt/copy_audit.py --zip on a theatre zip, and --pack once)
  tree       --tree: the same name rules over `git ls-files` (a clone on Windows must check out)
  dist       --dist DIR: a symlink, special file or unreadable file in the directory that was packed

Severity: ERROR (blocks: exit 1), WARN (read it), INFO.  Exit 0 no ERROR, 1 at least one ERROR, 2 usage error.  --json FILE writes every finding.
Thresholds are the ones of the task that wrote this tool; they are constants below, not Netlify documentation.
"""
import argparse, collections, hashlib, json, os, re, stat, struct, subprocess, sys, unicodedata, zlib

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MAX_PATH_BUDGET = 240          # 260 (MAX_PATH) minus a 20 character extraction folder such as C:\\gbg\\
MAX_COMPONENT = 255
MAX_DEPTH = 32
BIG_FILE = 100 * 1000 * 1000   # bytes, decimal 100 MB
CHECKOUT_BUDGET = 200          # a tracked path longer than this leaves under 60 characters for the folder the repository is cloned into
RESERVED = {'CON', 'PRN', 'AUX', 'NUL'} | {'COM%d' % i for i in range(1, 10)} | {'LPT%d' % i for i in range(1, 10)}
RESERVED_EXTENDED = {'COM0', 'LPT0', 'CONIN$', 'CONOUT$', 'CLOCK$', 'COM\u00b9', 'COM\u00b2', 'COM\u00b3', 'LPT\u00b9', 'LPT\u00b2', 'LPT\u00b3'}
BAD_CHARS = set('<>:"|?*\\')
TEXT_EXT = {'html', 'htm', 'css', 'js', 'mjs', 'cjs', 'json', 'jsonl', 'map', 'txt', 'xml', 'svg', 'webmanifest', 'toml', 'md', 'csv', 'tsv', 'vtt', 'yml', 'yaml', 'geojson', 'ndjson'}
CONFIG_NAMES = {'_headers', '_redirects', 'netlify.toml', 'robots.txt'}
BOM_STRICT_EXT = {'json', 'jsonl', 'js', 'mjs', 'cjs', 'css', 'toml', 'webmanifest', 'geojson', 'ndjson'}
# the strict words of the copy rules (tools/bt/copy_audit.py STRICT): used here only on the metadata around the files
META_WORDS = re.compile(r'(?i)claude|anthropic|chatgpt|openai|\bllms?\b|language model|sub-?agent|copilot|gemini|midjourney|\bai[- ](?:generated|assisted|written|made|built)')


class Finding:
    def __init__(self, sev, code, path, msg):
        self.sev, self.code, self.path, self.msg = sev, code, path, msg

    def as_dict(self):
        return {'severity': self.sev, 'code': self.code, 'path': self.path, 'message': self.msg}

    def __str__(self):
        return '%-5s %-18s %s%s' % (self.sev, self.code, (self.path + ': ') if self.path else '', self.msg)


# ------------------------------------------------------------------------------------------------------------------------ names
def name_findings(name, where=''):
    """Findings of ONE path (posix separators).  Pure function of the string: used for zip entries and for `git ls-files`."""
    out = []

    def add(sev, code, msg):
        out.append(Finding(sev, code, name, msg))
    if name == '':
        add('ERROR', 'N-EMPTY', 'empty name')
        return out
    if name.startswith('/') or re.match(r'^[A-Za-z]:', name) or name.startswith('\\\\'):
        add('ERROR', 'N-ABSOLUTE', 'absolute path or drive letter')
    parts = name.split('/')
    is_dir = name.endswith('/')
    if is_dir:
        parts = parts[:-1]
    if len(parts) > MAX_DEPTH:
        add('ERROR', 'N-DEPTH', 'depth %d is over %d' % (len(parts), MAX_DEPTH))
    plen = len(name.encode('utf-16-le')) // 2
    if plen > MAX_PATH_BUDGET:
        add('ERROR', 'N-PATHLEN', 'path is %d UTF-16 units, over %d (260 minus a 20 character extraction folder)' % (plen, MAX_PATH_BUDGET))
    for comp in parts:
        if comp == '':
            add('ERROR', 'N-EMPTYCOMP', 'empty path component (double slash)')
            continue
        if comp in ('.', '..'):
            add('ERROR', 'N-DOTCOMP', "component %r (path traversal / meaningless)" % comp)
            continue
        if len(comp.encode('utf-16-le')) // 2 > MAX_COMPONENT:
            add('ERROR', 'N-COMPLEN', 'component of %d units is over %d' % (len(comp), MAX_COMPONENT))
        base = comp.split('.')[0].rstrip(' ').upper()
        if base in RESERVED:
            add('ERROR', 'N-RESERVED', 'component %r is a reserved device name (%s)' % (comp, base))
        elif base in RESERVED_EXTENDED:
            add('WARN', 'N-RESERVED-EXT', 'component %r is a legacy/extended reserved device name (%s)' % (comp, base))
        if comp.endswith('.') or comp.endswith(' '):
            add('ERROR', 'N-TRAILING', 'component %r ends in a dot or a space (Windows strips it)' % comp)
        if comp.startswith(' '):
            add('WARN', 'N-LEADSPACE', 'component %r starts with a space' % comp)
        bad = sorted({c for c in comp if c in BAD_CHARS})
        if bad:
            add('ERROR', 'N-CHARS', 'component %r has the character(s) %s that Windows forbids' % (comp, ' '.join(bad)))
        ctl = sorted({'U+%04X' % ord(c) for c in comp if ord(c) < 32 or ord(c) == 0x7f or 0x80 <= ord(c) < 0xa0})
        if ctl:
            add('ERROR', 'N-CTRL', 'component %r has control character(s) %s' % (comp, ' '.join(ctl)))
        odd = sorted({'U+%04X' % ord(c) for c in comp if unicodedata.category(c) in ('Cf', 'Co', 'Cs', 'Cn') or c in '\u2028\u2029'})
        if odd:
            add('WARN', 'N-INVISIBLE', 'component %r has invisible/format/unassigned character(s) %s (bidi override, zero width, ...)' % (comp, ' '.join(odd)))
        if unicodedata.normalize('NFC', comp) != comp:
            add('WARN', 'N-NFC', 'component %r is not in Unicode NFC (a macOS or Windows copy may be renamed)' % comp)
    return out


def _key(comp):
    return unicodedata.normalize('NFC', unicodedata.normalize('NFKC', comp).casefold()).rstrip('. ')


def collision_findings(names):
    """Collisions on a case-insensitive filesystem; a name that is a file and a folder; exact duplicates."""
    out = []
    cnt = collections.Counter(names)
    for n, c in sorted(cnt.items()):
        if c > 1:
            out.append(Finding('ERROR', 'N-DUPLICATE', n, 'the entry occurs %d times' % c))
    spell = {}
    files = set()
    dirs = set()
    for n in cnt:
        parts = [p for p in n.split('/') if p != '']
        for i in range(1, len(parts) + 1):
            pre = '/'.join(parts[:i])
            spell.setdefault('/'.join(_key(p) for p in parts[:i]), set()).add(pre)
        if n.endswith('/'):
            dirs.add('/'.join(parts))
        else:
            files.add('/'.join(parts))
        for i in range(1, len(parts)):
            dirs.add('/'.join(parts[:i]))
    for k, s in sorted(spell.items()):
        if len(s) > 1:
            out.append(Finding('ERROR', 'N-CASE', sorted(s)[0], 'names that collide on a case-insensitive / normalising filesystem: ' + ' | '.join(sorted(s))))
    for f in sorted(files & dirs):
        out.append(Finding('ERROR', 'N-FILEDIR', f, 'is both a file and a folder'))
    return out


# ------------------------------------------------------------------------------------------------------------------------ zip reader
class ZipEntry:
    pass


class ZipFacts:
    pass


def _u16(b, o): return struct.unpack_from('<H', b, o)[0]
def _u32(b, o): return struct.unpack_from('<I', b, o)[0]
def _u64(b, o): return struct.unpack_from('<Q', b, o)[0]


def read_zip(path):
    """The zip, parsed from its raw central directory (zip64 aware).  Returns ZipFacts; raises ValueError on a structure error."""
    with open(path, 'rb') as fh:
        buf = fh.read()
    z = ZipFacts()
    z.path, z.size, z.buf = path, len(buf), buf
    z.problems = []
    i = buf.rfind(b'PK\x05\x06', max(0, len(buf) - 65557))
    if i < 0:
        raise ValueError('no end-of-central-directory record: not a zip')
    z.eocd_at = i
    disk, cd_disk, n_disk, n_total, cd_size, cd_off, clen = struct.unpack_from('<HHHHIIH', buf, i + 4)
    z.comment = buf[i + 22:i + 22 + clen]
    z.trailing = len(buf) - (i + 22 + clen)
    z.zip64_eocd = False
    z.zip64_needed_fields = []
    if 0xFFFF in (n_disk, n_total) or 0xFFFFFFFF in (cd_size, cd_off):
        loc = buf.rfind(b'PK\x06\x07', 0, i)
        if loc < 0 or i - loc != 20:
            raise ValueError('EOCD asks for zip64 but there is no zip64 locator')
        r64 = _u64(buf, loc + 8)
        if buf[r64:r64 + 4] != b'PK\x06\x06':
            raise ValueError('bad zip64 end-of-central-directory record')
        z.zip64_eocd = True
        n_total, cd_size, cd_off = _u64(buf, r64 + 32), _u64(buf, r64 + 40), _u64(buf, r64 + 48)
    z.declared_entries = n_total
    z.entries = []
    p = cd_off
    for _ in range(n_total):
        if buf[p:p + 4] != b'PK\x01\x02':
            raise ValueError('bad central directory entry signature at %d' % p)
        e = ZipEntry()
        (e.vmade, e.vneed, e.flags, e.method, e.time, e.date, e.crc, e.csize, e.usize, nlen, elen, clen2, e.disk, e.iattr, e.eattr, e.loff) = struct.unpack_from('<HHHHHHIIIHHHHHII', buf, p + 4)
        e.name_raw = buf[p + 46:p + 46 + nlen]
        e.extra = buf[p + 46 + nlen:p + 46 + nlen + elen]
        e.comment = buf[p + 46 + nlen + elen:p + 46 + nlen + elen + clen2]
        p += 46 + nlen + elen + clen2
        e.zip64 = False
        e.extra_ids = []
        q = 0
        while q + 4 <= len(e.extra):
            hid, hl = struct.unpack_from('<HH', e.extra, q)
            body = e.extra[q + 4:q + 4 + hl]
            e.extra_ids.append(hid)
            if hid == 1:
                e.zip64 = True
                o = 0
                if e.usize == 0xFFFFFFFF and o + 8 <= len(body): e.usize = _u64(body, o); o += 8
                if e.csize == 0xFFFFFFFF and o + 8 <= len(body): e.csize = _u64(body, o); o += 8
                if e.loff == 0xFFFFFFFF and o + 8 <= len(body): e.loff = _u64(body, o); o += 8
            q += 4 + hl
        e.create_system = e.vmade >> 8
        z.entries.append(e)
    if p - cd_off != cd_size:
        z.problems.append('central directory is %d bytes, the end record says %d' % (p - cd_off, cd_size))
    for e in z.entries:
        e.utf8_flag = bool(e.flags & 0x800)
        e.ascii = all(b < 0x80 for b in e.name_raw)
        e.name_problem = None
        if e.utf8_flag:
            try:
                e.name = e.name_raw.decode('utf-8')
            except UnicodeDecodeError:
                e.name = e.name_raw.decode('utf-8', 'replace')
                e.name_problem = 'flagged UTF-8 but not valid UTF-8'
        elif e.ascii:
            e.name = e.name_raw.decode('ascii')
        else:
            e.name = e.name_raw.decode('cp437')
            try:
                e.name_raw.decode('utf-8')
                e.name_problem = 'non-ASCII name that is valid UTF-8 but the UTF-8 flag (bit 11) is not set: Explorer and Expand-Archive read it as the OEM code page (mojibake)'
            except UnicodeDecodeError:
                e.name_problem = 'non-ASCII name without the UTF-8 flag and not valid UTF-8: the encoding is unknowable'
    return z


def entry_bytes(z, e):
    """(data or None, problem or None): the decompressed bytes of an entry, read from its local header."""
    b = z.buf
    o = e.loff
    if b[o:o + 4] != b'PK\x03\x04':
        return None, 'no local header at the recorded offset'
    nlen, elen = _u16(b, o + 26), _u16(b, o + 28)
    e.local_name_raw = b[o + 30:o + 30 + nlen]
    e.local_flags = _u16(b, o + 6)
    e.local_method = _u16(b, o + 8)
    start = o + 30 + nlen + elen
    raw = b[start:start + e.csize]
    if len(raw) != e.csize:
        return None, 'compressed data runs past the end of the file'
    if e.method == 0:
        data = raw
    elif e.method == 8:
        try:
            d = zlib.decompressobj(-15)
            data = d.decompress(raw) + d.flush()
        except zlib.error as ex:
            return None, 'deflate stream is corrupt: %s' % ex
    else:
        return None, 'compression method %d is not readable by this audit' % e.method
    if len(data) != e.usize:
        return data, 'inflated to %d bytes, the directory says %d' % (len(data), e.usize)
    if zlib.crc32(data) & 0xFFFFFFFF != e.crc:
        return data, 'CRC-32 does not match'
    return data, None


# ------------------------------------------------------------------------------------------------------------------------ the audit
def sha256(b):
    return hashlib.sha256(b).hexdigest()


def load_reference(path):
    """{path: sha256} from a <pack>.files.tsv (path, size, sha256) or from a zip."""
    if path.endswith('.zip'):
        z = read_zip(path)
        out = {}
        for e in z.entries:
            if not e.name.endswith('/'):
                d, prob = entry_bytes(z, e)
                if d is not None:
                    out[e.name] = sha256(d)
        return out
    out = {}
    with open(path, encoding='utf-8') as fh:
        for ln in fh:
            f = ln.rstrip('\n').split('\t')
            if len(f) >= 3 and len(f[2]) == 64:
                out[f[0]] = f[2]
    return out


def sha_tree(items):
    """stage_assets.py sha_tree: sha256 over '<key> <sha>\\n' of the sorted keys."""
    h = hashlib.sha256()
    for k in sorted(items):
        h.update(('%s %s\n' % (k, items[k])).encode())
    return h.hexdigest()


PYRAMID_ROOT = 'tiles1863/'
PYRAMID_FILE = re.compile(r'^(?:\d+/\d+/\d+\.webp|changed/\d+/\d+/\d+\.png|overlays\.json|ABOUT\.txt)$')


def pyramid_prefixes(names):
    """['tiles1863/<dir>/', ...] for every directory directly under tiles1863/ that holds a file (pure function of the names)."""
    out = set()
    for n in names:
        if n.startswith(PYRAMID_ROOT):
            parts = n.split('/')
            if len(parts) >= 3 and parts[1]:
                out.add(PYRAMID_ROOT + parts[1] + '/')
    return sorted(out)


def pyramid_findings(prefix, shas, read):
    """A tile pyramid under an immutable name must be named after its own content.  stage_assets.py names a pyramid 'v1-' + the first 8 hex of sha_tree over its files
    (every file except index.json: z/x/y.webp, changed/z/x/y.png, overlays.json, ABOUT.txt).  `shas` = {full name: sha256} of the files under `prefix`; `read(name)` gives the bytes of one.
    Returns (findings, facts).  All are ERRORs: a directory whose name is not the hash of its files is not content-addressed, and `immutable` makes a browser keep it for a year."""
    F = []
    dirname = prefix.rstrip('/').rsplit('/', 1)[-1]
    idx_name = prefix + 'index.json'
    items, stray = {}, []
    for n, h in shas.items():
        rel = n[len(prefix):]
        if rel == 'index.json':
            continue
        if PYRAMID_FILE.match(rel):
            items[rel] = h
        else:
            stray.append(n)
    th = sha_tree(items)
    content = 'v1-' + th[:8]
    info = {'dir': dirname, 'content_version': content, 'files': len(items), 'name_is_content_hash': dirname == content}
    for n in sorted(stray)[:5]:
        F.append(Finding('ERROR', 'I-STRAY', n, 'a file that no stage_assets.py pyramid holds, inside an immutable directory'))
    if dirname != content:
        F.append(Finding('ERROR', 'I-NAMECONTENT', prefix, 'the directory is named %r but the stager rule (sha256 of the sorted "path sha256" lines of its %d files) gives %r: the bytes under this immutable name are not the pyramid the name was minted for' % (dirname, len(items), content)))
    if idx_name not in shas:
        F.append(Finding('ERROR', 'I-INDEX', idx_name, 'a pyramid directory without index.json'))
        return F, info
    try:
        ij = json.loads(read(idx_name).decode('utf-8'))
    except (ValueError, UnicodeDecodeError) as ex:
        F.append(Finding('ERROR', 'I-INDEX', idx_name, 'index.json unreadable: %s' % ex))
        return F, info
    info['index_version'] = ij.get('version')
    info['tree_hash_ok'] = ij.get('tree_hash') == th
    if ij.get('version') != dirname:
        F.append(Finding('ERROR', 'I-NAMEVERSION', idx_name, 'index.json says version %r but the directory is %r: the bytes under this immutable name are not the pyramid the name was minted for' % (ij.get('version'), dirname)))
    if ij.get('tree_hash') != th:
        F.append(Finding('ERROR', 'I-TREEHASH', idx_name, 'index.json tree_hash %s differs from the tree hash of the files (%s)' % (str(ij.get('tree_hash'))[:12], th[:12])))
    return F, info


def audit_zip(path, opts):
    F = []

    def add(sev, code, p, msg):
        F.append(Finding(sev, code, p, msg))
    facts = {'zip': os.path.relpath(path, REPO) if path.startswith(REPO) else path}
    try:
        z = read_zip(path)
    except (ValueError, struct_error) as ex:
        add('ERROR', 'Z-STRUCTURE', '', 'cannot read the zip: %s' % ex)
        return F, facts
    facts['bytes'] = z.size
    facts['entries'] = len(z.entries)
    for pr in z.problems:
        add('ERROR', 'Z-STRUCTURE', '', pr)
    if len(z.entries) != z.declared_entries:
        add('ERROR', 'Z-STRUCTURE', '', 'entry count differs from the end record')
    if z.trailing:
        add('WARN', 'Z-TRAILING', '', '%d bytes follow the end-of-central-directory record' % z.trailing)
    # ---- zip-level metadata (also the copy audit)
    if z.comment:
        add('ERROR', 'C-ZIPCOMMENT', '', 'the zip has a comment (%d bytes): %r' % (len(z.comment), z.comment[:80]))
    base = os.path.basename(path)
    if META_WORDS.search(base):
        add('ERROR', 'C-ZIPNAME', base, "the zip's own file name names a tool or maker")
    zip64_used = z.zip64_eocd or any(e.zip64 for e in z.entries)
    big_total = z.size >= 0xFFFFFFFF or len(z.entries) >= 0xFFFF or any(e.usize >= 0xFFFFFFFF or e.csize >= 0xFFFFFFFF or e.loff >= 0xFFFFFFFF for e in z.entries)
    facts['zip64_used'], facts['zip64_needed'] = zip64_used, big_total
    if zip64_used:
        add('WARN', 'Z-ZIP64', '', 'the zip uses zip64 records (Windows Explorer reads them; very old tools do not)')
    if big_total and not zip64_used:
        add('ERROR', 'Z-ZIP64', '', 'a size, offset or the entry count needs zip64 but the zip does not carry it')
    names = []
    data_of = {}
    largest = []
    for idx, e in enumerate(z.entries):
        n = e.name
        names.append(n)
        for f in name_findings(n):
            F.append(f)
        if e.name_problem:
            add('ERROR', 'N-UTF8FLAG' if not e.utf8_flag else 'N-UTF8INVALID', n, e.name_problem)
        if META_WORDS.search(n):
            add('ERROR', 'C-NAME', n, 'the entry name names a tool or maker')
        if e.comment:
            add('ERROR', 'C-ENTRYCOMMENT', n, 'entry comment %r' % e.comment[:60])
        ids = set(e.extra_ids) - {1}
        if ids:
            add('WARN', 'Z-EXTRA', n, 'extra field(s) %s (timestamps / unix owner / unicode path carry data about the machine that made the zip)' % ', '.join('0x%04x' % i for i in sorted(ids)))
        if e.flags & 0x1 or e.flags & 0x40:
            add('ERROR', 'Z-ENCRYPTED', n, 'encrypted entry')
        if e.method not in (0, 8):
            add('ERROR', 'Z-METHOD', n, 'compression method %d (Explorer reads stored and deflate only)' % e.method)
        if e.vneed > 45:
            add('WARN', 'Z-VERSION', n, 'needs version %d.%d' % (e.vneed // 10, e.vneed % 10))
        mode = (e.eattr >> 16) & 0xFFFF
        if e.create_system == 3 and mode:
            if stat.S_ISLNK(mode):
                add('ERROR', 'Z-SYMLINK', n, 'a symbolic link (Windows extracts it as a text file or refuses)')
            elif stat.S_ISDIR(mode) and not n.endswith('/'):
                add('WARN', 'Z-MODE', n, 'unix mode says directory but the name has no trailing slash')
            elif not stat.S_ISREG(mode) and not stat.S_ISDIR(mode):
                add('ERROR', 'Z-SPECIAL', n, 'unix mode 0o%o is not a regular file' % mode)
        if e.eattr & 0x400 and e.create_system == 0:
            add('WARN', 'Z-REPARSE', n, 'DOS attribute word has the reparse-point bit')
        if n.endswith('/'):
            add('WARN', 'Z-DIRENTRY', n, 'directory entry (the packers of this repo write none; a drag-and-drop zip needs none)')
            continue
        if e.usize > BIG_FILE:
            add('ERROR', 'Z-BIG', n, '%d bytes is over 100 MB' % e.usize)
        largest.append((e.usize, n))
        d, prob = entry_bytes(z, e)
        if prob:
            add('ERROR', 'Z-DATA', n, prob)
        if d is not None:
            data_of[idx] = d
        if getattr(e, 'local_name_raw', None) is not None:
            if e.local_name_raw != e.name_raw:
                add('ERROR', 'Z-LOCALNAME', n, 'local header name differs from the central directory name')
            if bool(e.local_flags & 0x800) != e.utf8_flag:
                add('ERROR', 'Z-LOCALFLAG', n, 'local header UTF-8 flag differs from the central directory')
        if e.date < 0x21:
            add('WARN', 'Z-DATE', n, 'DOS date before 1980-01-01')
    F.extend(collision_findings(names))
    facts['largest'] = sorted(largest, reverse=True)[:5]
    facts['longest_path'] = max((len(n.encode('utf-16-le')) // 2 for n in names), default=0)
    facts['deepest'] = max((len([p for p in n.split('/') if p]) for n in names), default=0)
    facts['utf8_flag_entries'] = sum(1 for e in z.entries if e.utf8_flag)
    facts['non_ascii_names'] = sum(1 for e in z.entries if not e.ascii)
    facts['unix_modes'] = sorted({'0o%o' % ((e.eattr >> 16) & 0xFFFF) for e in z.entries})
    facts['created_by_systems'] = sorted({e.create_system for e in z.entries})
    facts['methods'] = sorted({e.method for e in z.entries})
    if opts.get('require_index', True) and 'index.html' not in names:
        add('ERROR', 'Z-ROOT', '', 'index.html is not at the zip root (a wrapper folder?)')
    tops = {n.split('/')[0] for n in names if '/' in n}
    facts['top_level'] = sorted(tops | {n for n in names if '/' not in n})[:60]
    # ---- text assets: BOM, CRLF, digests read by hash
    by_name = {e.name: idx for idx, e in enumerate(z.entries) if idx in data_of}
    digests = {}      # path -> (sha, size or None, source)
    am = by_name.get('_ops/asset-manifest.json')
    if am is not None:
        try:
            j = json.loads(data_of[am].decode('utf-8'))
            for p, v in (j.get('assets') or {}).items():
                digests[p] = (v.get('sha256'), v.get('bytes'), '_ops/asset-manifest.json')
        except (ValueError, UnicodeDecodeError) as ex:
            add('ERROR', 'T-HASH', '_ops/asset-manifest.json', 'cannot be read as JSON: %s' % ex)
    tsv = path + '.files.tsv'
    if os.path.isfile(tsv):
        for ln in open(tsv, encoding='utf-8'):
            f = ln.rstrip('\n').split('\t')
            if len(f) >= 3:
                digests.setdefault(f[0], (f[2], int(f[1]), os.path.basename(tsv)))
        listed = {ln.split('\t')[0] for ln in open(tsv, encoding='utf-8') if ln.strip()}
        if listed != set(by_name):
            add('ERROR', 'T-HASH', os.path.basename(tsv), 'lists %d files, the zip has %d (only in list: %s; only in zip: %s)' % (len(listed), len(by_name), ', '.join(sorted(listed - set(by_name))[:3]) or '-', ', '.join(sorted(set(by_name) - listed)[:3]) or '-'))
    def take_manifest(m, src):
        fl = m.get('files')
        if isinstance(fl, dict):          # tools/t0/build.py manifest.json: {path: {bytes, sha256}}
            for p, v in fl.items():
                digests.setdefault(p, (v.get('sha256') if isinstance(v, dict) else v, v.get('bytes') if isinstance(v, dict) else None, src))
        elif isinstance(fl, list):        # tools/bt/pack_theatre.mjs MANIFEST.json: [{path, bytes, sha256}]
            for v in fl:
                if isinstance(v, dict) and v.get('path'):
                    digests.setdefault(v['path'], (v.get('sha256'), v.get('bytes'), src))
    if opts.get('build_manifest'):
        try:
            take_manifest(json.load(open(opts['build_manifest'], encoding='utf-8')), os.path.basename(opts['build_manifest']))
        except (OSError, ValueError) as ex:
            add('ERROR', 'T-HASH', opts['build_manifest'], 'cannot read the build manifest: %s' % ex)
    if 'MANIFEST.json' in by_name:
        try:
            take_manifest(json.loads(data_of[by_name['MANIFEST.json']].decode('utf-8')), 'MANIFEST.json')
        except (ValueError, UnicodeDecodeError) as ex:
            add('ERROR', 'T-HASH', 'MANIFEST.json', 'cannot be read as JSON: %s' % ex)
    checked = bad = 0
    verified = set()
    for p, (h, sz, src) in sorted(digests.items()):
        if p.endswith('_headers') and opts.get('staging'):
            continue
        idx = by_name.get(p)
        if idx is None:
            if src in ('_ops/asset-manifest.json', 'manifest.json', 'MANIFEST.json'):
                add('ERROR', 'T-HASH', p, 'listed in %s but not in the zip' % src)
            continue
        checked += 1
        d = data_of[idx]
        if (h and sha256(d) != h) or (sz is not None and len(d) != sz):
            bad += 1
            add('ERROR', 'T-HASH', p, 'bytes in the zip do not match the digest recorded in %s%s' % (src, ' (it has CRLF: line-ending conversion?)' if b'\r\n' in d else ''))
        else:
            verified.add(p)
    facts['digests_checked'], facts['digests_bad'] = checked, bad
    text_stats = collections.Counter()
    crlf_files, bom_files, mixed_files, lonecr_files = [], [], [], []
    for n, idx in sorted(by_name.items()):
        ext = n.rsplit('.', 1)[-1].lower() if '.' in n.rsplit('/', 1)[-1] else ''
        leaf = n.rsplit('/', 1)[-1]
        if ext not in TEXT_EXT and leaf not in CONFIG_NAMES:
            continue
        d = data_of[idx]
        text_stats['text_files'] += 1
        bom = d.startswith(b'\xef\xbb\xbf') or d.startswith(b'\xff\xfe') or d.startswith(b'\xfe\xff')
        if bom:
            bom_files.append(n)
            add('ERROR' if (ext in BOM_STRICT_EXT or leaf in CONFIG_NAMES) else 'WARN', 'T-BOM', n, 'starts with a byte-order mark (%s)' % d[:3].hex())
        crlf = d.count(b'\r\n')
        cr = d.count(b'\r') - crlf
        lf = d.count(b'\n') - crlf
        if crlf and lf:
            mixed_files.append(n)
            add('ERROR' if leaf in CONFIG_NAMES else ('INFO' if n in verified else 'WARN'), 'T-MIXED', n, 'mixed line endings: %d CRLF, %d bare LF' % (crlf, lf))
        elif crlf:
            crlf_files.append(n)
            add('WARN' if leaf in CONFIG_NAMES else ('INFO' if n in verified else 'WARN'), 'T-CRLF', n, 'CRLF line endings (%d)%s' % (crlf, '; its recorded digest matches these bytes: any editor, git setting or text-mode copy that converts them changes the digest' if n in verified else ''))
        if cr:
            lonecr_files.append(n)
            add('WARN', 'T-LONECR', n, '%d carriage returns that are not part of CRLF' % cr)
    facts['text_files'] = text_stats['text_files']
    facts['bom_files'], facts['crlf_files'], facts['mixed_files'], facts['lonecr_files'] = len(bom_files), len(crlf_files), len(mixed_files), len(lonecr_files)
    # ---- immutable paths: every tiles1863/<version>/ directory of the zip (or the one named by --immutable-prefix), against earlier packs and against its own content
    refs = []
    for ref in opts.get('reference') or []:
        try:
            refs.append((ref, load_reference(ref)))
        except (OSError, ValueError) as ex:
            add('ERROR', 'I-REFERENCE', ref, 'cannot read the reference: %s' % ex)
    shas = {n: sha256(data_of[idx]) for n, idx in by_name.items()}
    explicit = opts.get('immutable_prefix')
    if explicit:
        prefixes = [explicit if explicit.endswith('/') else explicit + '/']
    else:
        prefixes = sorted(set(pyramid_prefixes(shas)) | set(p for _, r in refs for p in pyramid_prefixes(r)))
    facts['immutable_prefixes'] = prefixes
    facts['immutable_files'] = 0
    facts['immutable_vs_reference'] = []
    facts['pyramids'] = []
    for prefix in prefixes:
        mine = {n: h for n, h in shas.items() if n.startswith(prefix)}
        facts['immutable_files'] += len(mine)
        for ref, allr in refs:
            r = {k: v for k, v in allr.items() if k.startswith(prefix)}
            if not r:
                facts['immutable_vs_reference'].append({'prefix': prefix, 'reference': os.path.basename(ref), 'files_under_path': 0})
                continue
            if not mine:
                # this zip does not serve the path at all: the name stays unclaimed, nothing is served under it with other bytes
                facts['immutable_vs_reference'].append({'prefix': prefix, 'reference': os.path.basename(ref), 'files_under_path': len(r), 'not_in_this_zip': True})
                add('INFO', 'I-ABSENT', prefix, 'against %s: the earlier pack carried %d files under this path, this zip carries none: the name is not served from this zip, so it cannot serve other bytes' % (os.path.basename(ref), len(r)))
                continue
            changed = sorted(k for k in r if k in mine and mine[k] != r[k])
            added = sorted(set(mine) - set(r))
            removed = sorted(set(r) - set(mine))
            same = sum(1 for k in r if k in mine and mine[k] == r[k])
            facts['immutable_vs_reference'].append({'prefix': prefix, 'reference': os.path.basename(ref), 'files_under_path': len(r), 'identical': same, 'changed': len(changed), 'added': len(added), 'removed': len(removed)})
            if changed or added or removed:
                add(opts.get('immutable_severity', 'ERROR'), 'I-IMMUTABLE', prefix, 'against %s: %d identical, %d CHANGED, %d added, %d removed (a path that was served must keep its bytes; first changed: %s)' % (os.path.basename(ref), same, len(changed), len(added), len(removed), changed[0] if changed else '-'))
        if mine:
            fs, info = pyramid_findings(prefix, mine, lambda n: data_of[by_name[n]])
            F.extend(fs)
            facts['pyramids'].append(info)
    facts['pyramid'] = facts['pyramids'][0] if facts['pyramids'] else None
    # ---- the repository's own copy audits
    if opts.get('copy_audit'):
        F.extend(run_copy_audit(path, by_name))
    return F, facts


struct_error = struct.error


def run_copy_audit(path, by_name):
    F = []
    theatre = any(n.startswith('app/') for n in by_name) and 'version.json' not in by_name
    cmds = []
    if theatre:
        cmds.append(('tools/bt/copy_audit.py --zip', [sys.executable, '-I', os.path.join(REPO, 'tools/bt/copy_audit.py'), '--zip', path]))
    else:
        cmds.append(('tools/accept/copy_audit.mjs', ['node', os.path.join(REPO, 'tools/accept/copy_audit.mjs'), path, '--quiet']))
    for label, cmd in cmds:
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=REPO, timeout=900)
        except (OSError, subprocess.TimeoutExpired) as ex:
            F.append(Finding('ERROR', 'C-COPYAUDIT', label, 'could not run: %s' % ex))
            continue
        last = [l for l in (p.stdout + p.stderr).strip().splitlines() if l.strip()][-2:]
        if p.returncode != 0:
            F.append(Finding('ERROR', 'C-COPYAUDIT', label, 'exit %d: %s' % (p.returncode, ' / '.join(last))))
        else:
            F.append(Finding('INFO', 'C-COPYAUDIT', label, 'exit 0: ' + ' / '.join(last)))
    return F


def run_copy_audit_pack():
    cmd = [sys.executable, '-I', os.path.join(REPO, 'tools/bt/copy_audit.py'), '--pack']
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=REPO, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as ex:
        return [Finding('ERROR', 'C-COPYAUDIT', 'copy_audit.py --pack', 'could not run: %s' % ex)]
    last = [l for l in (p.stdout + p.stderr).strip().splitlines() if l.strip()][-1:]
    return [Finding('ERROR' if p.returncode else 'INFO', 'C-COPYAUDIT', 'tools/bt/copy_audit.py --pack', 'exit %d: %s' % (p.returncode, ' / '.join(last)))]


def audit_tree():
    """Name rules over every tracked file of the repository (`git ls-files`)."""
    p = subprocess.run(['git', 'ls-files', '-z'], capture_output=True, cwd=REPO)
    names = [n.decode('utf-8', 'surrogateescape') for n in p.stdout.split(b'\0') if n]
    F = []
    for n in names:
        F.extend(name_findings(n))
        if len(n) > CHECKOUT_BUDGET and len(n) <= MAX_PATH_BUDGET:
            F.append(Finding('WARN', 'N-CHECKOUT', n, '%d characters: a checkout folder longer than %d characters puts it over the 260 character limit' % (len(n), 260 - len(n) - 1)))
    F.extend(collision_findings(names))
    return F, len(names), sorted(((len(n), n) for n in names), reverse=True)[:3]


def audit_dist(dist):
    F = []
    n = 0
    for root, dirs, files in os.walk(dist, followlinks=False):
        for nm in dirs + files:
            full = os.path.join(root, nm)
            rel = os.path.relpath(full, dist).replace(os.sep, '/')
            if os.path.islink(full):
                F.append(Finding('ERROR', 'D-SYMLINK', rel, 'symbolic link in the directory that is packed (the packer follows it and ships the target\'s bytes under this name)'))
            elif nm in files:
                n += 1
                st = os.lstat(full)
                if not stat.S_ISREG(st.st_mode):
                    F.append(Finding('ERROR', 'D-SPECIAL', rel, 'not a regular file'))
                elif st.st_nlink > 1:
                    pass    # hard links are an overlay detail (tools/t0/base1863/b63_build.py); the bytes are the same
    return F, n


def main(argv=None):
    ap = argparse.ArgumentParser(description='Windows and drag-and-drop safety audit of a release zip')
    ap.add_argument('--zip', action='append', default=[], help='a zip to audit (repeatable)')
    ap.add_argument('--dist', action='append', default=[], help='the directory that was packed (symlinks, special files)')
    ap.add_argument('--reference', action='append', default=[], help='an earlier pack: <x>.files.tsv or <x>.zip, for the immutable path (repeatable)')
    ap.add_argument('--immutable-prefix', default=None, help='check this one directory (tiles1863/<version>/); default: every tiles1863/<version>/ directory of the zip')
    ap.add_argument('--immutable-severity', default='ERROR', choices=['ERROR', 'WARN'], help='severity of a changed immutable file (WARN when the references were never published)')
    ap.add_argument('--build-manifest', help='release/<train>/manifest.json of the build that was packed')
    ap.add_argument('--staging', action='store_true', help='the zip is the staging variant (its _headers differs from the build)')
    ap.add_argument('--no-index-check', action='store_true')
    ap.add_argument('--copy-audit', action='store_true', help="also run the repository's own copy audits")
    ap.add_argument('--copy-audit-pack', action='store_true', help='also run tools/bt/copy_audit.py --pack (packs the shell into a throw-away dist)')
    ap.add_argument('--tree', action='store_true', help='name rules over git ls-files')
    ap.add_argument('--json', help='write every finding to this file')
    ap.add_argument('--limit', type=int, default=12, help='listed findings per code (0 = all)')
    a = ap.parse_args(argv)
    if not (a.zip or a.dist or a.tree or a.copy_audit_pack):
        ap.error('give at least one of --zip, --dist, --tree, --copy-audit-pack')
    opts = {'reference': a.reference, 'immutable_prefix': a.immutable_prefix, 'immutable_severity': a.immutable_severity, 'build_manifest': a.build_manifest,
            'staging': a.staging, 'require_index': not a.no_index_check, 'copy_audit': a.copy_audit}
    allf, report = [], []
    for z in a.zip:
        if not os.path.isfile(z):
            print('not a file: %s' % z, file=sys.stderr)
            return 2
        F, facts = audit_zip(z, opts)
        allf.append((z, F))
        report.append(facts)
    for d in a.dist:
        if not os.path.isdir(d):
            print('not a directory: %s' % d, file=sys.stderr)
            return 2
        F, n = audit_dist(d)
        allf.append((d, F))
        report.append({'dist': d, 'files': n})
    if a.tree:
        F, n, longest = audit_tree()
        allf.append(('git ls-files', F))
        report.append({'tree': 'git ls-files', 'files': n, 'longest': longest})
    if a.copy_audit_pack:
        allf.append(('copy_audit --pack', run_copy_audit_pack()))
    errors = 0
    for what, F in allf:
        print('=' * 100)
        print(what)
        by = collections.defaultdict(list)
        for f in F:
            by[(f.sev, f.code)].append(f)
        order = {'ERROR': 0, 'WARN': 1, 'INFO': 2}
        for (sev, code), lst in sorted(by.items(), key=lambda kv: (order[kv[0][0]], kv[0][1])):
            print('  %-5s %-16s x%d' % (sev, code, len(lst)))
            for f in (lst if a.limit == 0 else lst[:a.limit]):
                print('        %s%s' % ((f.path + ': ') if f.path else '', f.msg))
            if a.limit and len(lst) > a.limit:
                print('        ... %d more (--limit 0 or --json)' % (len(lst) - a.limit))
        e = sum(1 for f in F if f.sev == 'ERROR')
        errors += e
        print('  => %d error(s), %d warning(s)' % (e, sum(1 for f in F if f.sev == 'WARN')))
    for r in report:
        print(json.dumps(r, default=str))
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump({'facts': report, 'findings': {w: [f.as_dict() for f in F] for w, F in allf}}, fh, indent=1, default=str)
    print('\nwindows zip audit: %s (%d error(s))' % ('FAIL' if errors else 'PASS', errors))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
