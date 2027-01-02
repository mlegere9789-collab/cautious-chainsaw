#!/usr/bin/env python3
"""Mutation check of tools/bt/copy_audit.py: every change below LOOSENS the audit (a rule dropped, a boundary relaxed, an allow-list entry widened or narrowed, a byte class skipped, a hint
removed, an exit code forced to 0 ...). The tests of tests/governance/test_copy_audit.py must FAIL for each of them ("killed"); a mutant that passes is a hole in the tests.

  python3 -I tools/bt/copy_audit_mutation.py [--only NAME] [--out report.json]
exit code: 0 when every mutant is killed, 1 otherwise (the survivors are listed). A mutant whose edit does not apply (the source text it names has changed) is an ERROR, never a silent skip.
Each mutant is written to a scratch folder and the test file runs against it (COPY_AUDIT_DIR); the real tool is never touched. COPY_AUDIT_REAL=0: the real-tree test is not a mutation target."""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SRC = os.path.join(ROOT, 'tools', 'bt', 'copy_audit.py')
TESTS = os.path.join(ROOT, 'tests', 'governance', 'test_copy_audit.py')


def rep(old, new, count=1):
    def f(t):
        if t.count(old) != count:
            raise ValueError('mutation text found %d times, expected %d: %r' % (t.count(old), count, old[:70]))
        return t.replace(old, new)
    return f


def drop_rule(rid):
    def f(t):
        m = re.search(r"^_add\('%s',.*$" % re.escape(rid), t, re.M)
        if not m:
            raise ValueError('rule line not found: ' + rid)
        return t[:m.start()] + t[m.end() + 1:]
    return f


def break_hint(rid):
    def f(t):
        m = re.search(r"^(_add\('%s',.*?), hints=\(([^)]*)\)" % re.escape(rid), t, re.M)
        if not m:
            raise ValueError('hints not found: ' + rid)
        return t[:m.start(2)] + "'zzzz-never',"+ t[m.end(2):]
    return f


def after_allow(code):
    """append code right after the ALLOW list is built"""
    def f(t):
        marker = "# ------------------------------------------------------------------------------------------------ hits and report"
        if t.count(marker) != 1:
            raise ValueError('marker not found')
        return t.replace(marker, code + '\n' + marker)
    return f


# mutants that cannot change what the tool reports, with the reason (listed in the report, not counted as survivors)
EQUIVALENT = {
    'allow-widen:model-program-vocabulary': 'its pattern is already the whole word: a wider pattern covers the same hit',
    'allow-window-ignores-position': 'every hit of an ambiguous rule carries its own window (match_rules); the fallback is for findings that no allow entry can cover',
}
EQUIVALENT_PREFIX = {
    'allow-any-file:': 'an entry whose scope is the default (every file) is not changed by an empty scope pattern',
}


def sources():
    t = open(SRC, encoding='utf-8').read()
    rule_ids = re.findall(r"^_add\('([\w-]+)',", t, re.M)
    allow_ids = re.findall(r"^    Allow\('([\w-]+)',", t, re.M)
    return t, rule_ids, allow_ids


def mutants():
    t, rule_ids, allow_ids = sources()
    M = []
    for rid in rule_ids:
        M.append(('drop-rule:' + rid, drop_rule(rid)))
    for rid in rule_ids:
        M.append(('break-hint:' + rid, break_hint(rid)))
    blocks = re.split(r"^    Allow\(", t, flags=re.M)[1:]
    for i, aid in enumerate(allow_ids):
        M.append(('allow-widen:' + aid, after_allow("ALLOW[%d].pat = re.compile(r'\\w+')" % i)))
        M.append(('allow-never:' + aid, after_allow("ALLOW[%d].pat = re.compile(r'(?!)')" % i)))
        if 'files=' in blocks[i]:
            M.append(('allow-any-file:' + aid, after_allow("ALLOW[%d].files = re.compile(r'')" % i)))
    M += [
        ('allow-cover-by-overlap', rep('m.start() <= lo and m.end() >= hi for m in self.pat.finditer(window)', 'm.start() <= hi and m.end() >= lo for m in self.pat.finditer(window)')),
        ('allow-ignores-pattern', rep('return any(m.start() <= lo and m.end() >= hi for m in self.pat.finditer(window))', 'return True')),
        ('allow-ignores-file-scope', rep("if rule not in self.rules or not self.files.search(rel):", "if rule not in self.rules:")),
        ('allow-ignores-rule', rep("if rule not in self.rules or not self.files.search(rel):", "if not self.files.search(rel):")),
        ('allow-accepts-strict-rules', rep("if not rules or not all(r in AMBIGUOUS_IDS for r in rules):", "if not rules:")),
        ('allow-needs-no-reason', rep("if not str(why).strip():", "if False:")),
        ('allow-applies-to-strict-hits', rep("        if h.rule in STRICT_IDS:\n            continue\n        window, lo, hi = rel_to_text(h)", "        window, lo, hi = rel_to_text(h)")),
        ('strict-ids-lose-claude', rep("STRICT_IDS = frozenset(r.id for r in RULES if r.strict)", "STRICT_IDS = frozenset(r.id for r in RULES if r.strict and r.id != 'shard')")),
        ('ambiguous-ids-include-shard', rep("AMBIGUOUS_IDS = frozenset(r.id for r in RULES if not r.strict)", "AMBIGUOUS_IDS = frozenset(r.id for r in RULES if not r.strict) | {'shard'}")),
        ('word-no-camel-case', rep("|(?<=[a-z0-9_])(?-i:%s))(?-i:(?![a-z]))", ")(?-i:(?![a-z]))")),
        ('word-no-trailing-boundary', rep("return '(?:%s%s|(?<=[a-z0-9_])(?-i:%s))(?-i:(?![a-z]))' % (open_, head % body, _cap(body))", "return '(?:%s%s|(?<=[a-z0-9_])(?-i:%s))' % (open_, head % body, _cap(body))")),
        ('word-no-leading-boundary', rep("open_, head = (r'(?<![A-Za-z])', '(?-i:%s)' if cs else '(?i:%s)')", "open_, head = (r'', '(?-i:%s)' if cs else '(?i:%s)')")),
        ('ai-case-insensitive', rep("_add('ai', r'(?<![A-Za-z0-9_$])AI(?![A-Za-z0-9_$])", "_add('ai', r'(?i)(?<![A-Za-z0-9_$])AI(?![A-Za-z0-9_$])")),
        ('ai-no-word-boundary', rep("_add('ai', r'(?<![A-Za-z0-9_$])AI(?![A-Za-z0-9_$])", "_add('ai', r'AI")),
        ('ambiguous-boundary-lost', rep("(?i)(?<![A-Za-z_])agents?(?![A-Za-z_])", "(?i)agents?")),
        ('model-boundary-lost', rep("(?i)(?<![A-Za-z_])models?(?![A-Za-z_])", "(?i)models?")),
        ('ambiguous-words-scanned-in-keys', rep("ambiguous=not is_key)", "ambiguous=True)")),
        ('json-no-escape-decoding', rep("dec = json.loads(tok)", "dec = tok[1:-1]")),
        ('json-keys-not-flagged-as-maker', rep("if MAKER_KEY.match(dec):", "if False:")),
        ('json-other-tokens-skipped', rep("match_rules(tok, rel, 'json-other', lambda i, st=m.start(): line_of(st + i), hits, ambiguous=False)", "pass")),
        ('json-key-where-lost', rep("where = 'json-key' if is_key else 'json-value'", "where = 'json-value'")),
        ('json-line-number-lost', rep("ln = line_of(m.start())", "ln = 1")),
        ('gzip-not-opened', rep("if ext == '.gz':\n            data = gzip.decompress(data)", "if ext == '.gz':\n            pass")),
        ('gzip-error-silenced', rep("hits.append(Hit(rel, 'gzip', 'scan-error', '', 'gzip could not be opened: %s' % e))\n        return hits", "return hits")),
        ('decode-error-silenced', rep("hits.append(Hit(rel, 'decode', 'scan-error', '', 'the file is not valid UTF-8 (%s); it cannot be audited as text' % e))", "pass")),
        ('path-not-scanned', rep("match_rules(rel, rel, 'path', lambda i: None, hits, ambiguous=False)", "pass")),
        ('internal-file-not-flagged', rep("if INTERNAL_FILE.search(rel):", "if False:")),
        ('internal-file-notes-json-flagged', rep("(readme|notes?|changelog|todo|handoff|progress|decision_log)(\\.(md|markdown|txt|rst))?$", "(readme|notes?|changelog|todo|handoff|progress|decision_log)[^/]*$")),
        ('source-map-not-internal', rep("\\.md$|\\.map$|", "\\.md$|")),
        ('js-whole-file-strict-scan-skipped', rep("match_rules(src, rel, where + '-code', line_of, strict_hits, ambiguous=False, skip=[r.id for r in RULES if r.id not in CORE_IDS])", "pass")),
        ('scoped-rule-searched-in-html-never', rep("match_rules(rest, rel, 'html', line_of, tmp, scoped=True)", "match_rules(rest, rel, 'html', line_of, tmp)")),
        ('scoped-rule-searched-everywhere', rep("(r.id in SCOPED_IDS and not scoped) or ", "")),
        ('js-prose-not-scanned', rep("match_rules(text, rel, kind, lambda i, lo=lo: line_of(lo + i), tmp, skip=CORE_IDS, scoped=kind == 'js-string' or (kind == 'js-template' and not _SHADER_SRC.search(text)))", "pass")),
        ('js-comments-not-prose', rep("pieces.append(('js-comment', i + 2, j)); i = j; continue", "i = j; continue")),
        ('js-block-comments-not-prose', rep("pieces.append(('js-comment', i + 2, j)); i = j + 2; continue", "i = j + 2; continue")),
        ('js-strings-not-prose', rep("pieces.append(('js-string', i + 1, j)); i = j + 1; prev = 'str'; continue", "i = j + 1; prev = 'str'; continue")),
        ('js-template-text-not-prose', rep("pieces.append(('js-template', start, i)); return i + 1, True", "return i + 1, True")),
        ('js-template-text-before-expression-not-prose', rep("pieces.append(('js-template', start, i)); stack.append('tpl'); return i + 2, False", "stack.append('tpl'); return i + 2, False")),
        ('js-regex-literals-not-recognised', rep("            if allow_re:\n                j, in_cls, ok", "            if False:\n                j, in_cls, ok")),
        ('js-unterminated-string-silent', rep("errs.append('unterminated string at line %d' % (src.count('\\n', 0, i) + 1))", "pass")),
        ('js-no-division-vs-regex-distinction', rep("prev in ('(', ',', '=', ':', '[', '!', '&', '|', '?', '{', '}', ';', '+', '-', '*', '%', '<', '>', '~', '^') or prev in _REGEX_AFTER_WORD", "True")),
        ('js-nested-template-lost', rep("if top == 'tpl':", "if False:")),
        ('js-lexer-errors-not-reported', rep("hits.append(Hit(rel, where, 'scan-error', '', 'the javascript lexer could not close a literal: %s' % e, None))", "pass")),
        ('html-meta-not-classified', rep("h.where = 'html-meta'", "pass")),
        ('html-script-body-scanned-as-prose-too', rep("rest = ''.join(blank)", "rest = src")),
        ('html-inline-script-not-scanned', rep("scan_js(body, rel, hits, where='html-script')", "pass")),
        ('html-comment-and-attributes-not-scanned', rep("match_rules(rest, rel, 'html', line_of, tmp)", "match_rules(re.sub(r'<[^>]*>|<!--.*?-->', ' ', rest, flags=re.S), rel, 'html', line_of, tmp)")),
        ('png-text-chunk-skipped', rep("if t == b'tEXt':", "if False:")),
        ('png-ztxt-skipped', rep("elif t == b'zTXt':", "elif False:")),
        ('png-itxt-skipped', rep("elif t == b'iTXt':", "elif False:")),
        ('png-unknown-chunks-skipped', rep("elif t not in plain:", "elif False:")),
        ('png-after-iend-skipped', rep("if ended and p < len(b):", "if False:")),
        ('jpeg-com-skipped', rep("if m == 0xfe:", "if False:")),
        ('jpeg-app-skipped', rep("elif 0xe1 <= m <= 0xef:", "elif False:")),
        ('jpeg-trailer-skipped', rep("if eoi >= 0 and eoi + 2 < len(b):", "if False:")),
        ('webp-xmp-skipped', rep("if t == b'XMP ':", "if False:")),
        ('gif-comment-skipped', rep("seg += [('gif:comment', m.group(1))", "seg += [('gif:comment-x', '')")),
        ('image-other-format-strings-skipped', rep("if data[:8] != b'\\x89PNG\\r\\n\\x1a\\n' and data[:2] != b'\\xff\\xd8' and data[:4] != b'RIFF' and data[:3] != b'GIF':", "if False:")),
        ('pdf-info-skipped', rep("for m in re.finditer(rb'/(Producer|Creator|Author|Title|Subject|Keywords|Company|Manager|Application)", "for m in re.finditer(rb'/(Zzzz)")),
        ('pdf-hex-strings-not-decoded', rep("if raw.startswith(b'<'):", "if False:")),
        ('pdf-producer-tool-not-flagged', rep("if key in ('Producer', 'Creator') and val.strip() and val.strip() != SITE_NAME:", "if False:")),
        ('pdf-producer-site-name-flagged', rep("val.strip() != SITE_NAME", "True")),
        ('pdf-xmp-skipped', rep("for m in re.finditer(rb'<x:xmpmeta.*?</x:xmpmeta>|<\\?xpacket.*?\\?>', data, re.S):", "for m in []:")),
        ('pdf-streams-not-decoded', rep("dec = zlib.decompress(m.group(1))", "continue")),
        ('pdf-raw-strings-skipped', rep("scan_strings(printable_strings(outside, 6), rel, 'pdf-strings', hits)", "pass")),
        ('binary-utf16-skipped', rep("out += [m.group(0).decode('latin-1').replace('\\x00', '') for m in re.finditer(rb'(?:[\\x20-\\x7e]\\x00){%d,}' % minlen, buf)]", "pass")),
        ('binary-strings-skipped', rep("scan_strings(printable_strings(data, 8), rel, 'binary-strings', hits)\n    except UnicodeDecodeError", "pass\n    except UnicodeDecodeError")),
        ('binary-ai-searched', rep("BINARY_SKIP = {'ai', ", "BINARY_SKIP = {")),
        ('binary-min-length-too-long', rep("scan_strings(printable_strings(data, 8), rel, 'binary-strings', hits)\n    except UnicodeDecodeError", "scan_strings(printable_strings(data, 80), rel, 'binary-strings', hits)\n    except UnicodeDecodeError")),
        ('text-with-nul-not-treated-as-binary', rep("if cls == 'text' and b'\\x00' in data[:4096]:", "if False:")),
        ('zip-comment-not-flagged', rep("extra.append(Hit(base, 'zip-comment', 'zip-comment', c, 'the zip carries a comment: %s' % c[:120]))", "pass")),
        ('zip-comment-words-not-scanned', rep("match_rules(c, base, 'zip-comment', lambda i: None, t2, ambiguous=False)", "pass")),
        ('zip-entry-comment-not-scanned', rep("match_rules(c, zi.filename, 'zip-entry-comment', lambda i: None, t2, ambiguous=False)", "pass")),
        ('zip-name-not-scanned', rep("match_rules(base, base, 'zip-name', lambda i: None, tmp, ambiguous=False)", "pass")),
        ('zip-extra-not-scanned', rep("scan_strings(printable_strings(zi.extra, 6), zi.filename, 'zip-extra', t2)", "pass")),
        ('zip-members-not-audited', rep("files[zi.filename] = z.read(zi)", "files[zi.filename] = b''")),
        ('zip-directory-entries-ignored', rep("extra.append(Hit(zi.filename, 'path', 'scan-error', '', 'a directory entry in the zip'))", "pass")),
        ('dedupe-off', rep("if k in seen:\n            continue", "if False:\n            continue")),
        ('overlap-keeps-both', rep("if any(lo < b and a < hi for a, b in taken):\n            continue", "if False:\n            continue")),
        ('overlap-keeps-later-rule', rep("found.sort(key=lambda t: (t[0], t[1]))", "found.sort(key=lambda t: (-t[0], t[1]))")),
        ('every-occurrence-one-per-text', rep("        for m in r.re.finditer(text):\n            if m.end() == m.start():\n                continue\n            found.append((pri, m.start(), m.end(), r.id))", "        for m in list(r.re.finditer(text))[:1]:\n            if m.end() == m.start():\n                continue\n            found.append((pri, m.start(), m.end(), r.id))")),
        ('quick-check-drops-everything', rep("if not (_QUICK.search(low) or 'AI' in text or 'A.I.' in text):\n        return hits", "if not (_QUICK.search(low) or 'AI' in text):\n        return hits")),
        ('quick-check-case-sensitive', rep("low = text.lower()", "low = text")),
        ('possible-ignores-cs-hints', rep("or any(h in text for h in self.cs_hints)", "or False")),
        ('allow-window-too-small', rep("h.window = (text[a:hi + 100], lo - a, hi - a)", "h.window = (text[lo:hi], 0, hi - lo)")),
        ('allow-window-ignores-position', rep("i = max(h.context.find(h.match), 0)\n        return h.context, i, i + len(h.match)", "return h.context, 0, len(h.context)")),
        ('production-statement-always-allowed', rep("if m and m.group(1) in shipped_names and 'tools/' not in h.match:", "if m:")),
        ('production-statement-allowed-in-data', rep("if h.allowed_by or h.rule != 'production-statement' or not re.search(CODE_FILES, rel):", "if h.allowed_by or h.rule != 'production-statement':")),
        ('exit-code-always-zero', rep("return 1 if rep.blocking else 0", "return 0")),
        ('usage-error-exit-code-lost', rep("print('give exactly one of --dist DIR, --zip FILE, --pack', file=sys.stderr)\n        return 2", "print('give exactly one of --dist DIR, --zip FILE, --pack', file=sys.stderr)\n        return 0")),
        ('empty-set-passes', rep("print('nothing to scan in %s' % what, file=sys.stderr); return 2", "print('nothing to scan in %s' % what, file=sys.stderr); return 0")),
        ('json-report-not-written', rep("json.dump(rep.as_dict(), f, ensure_ascii=False, indent=1)", "pass")),
        ('listing-without-context', rep("print('  %s%s [%s] %r ... %s' % (h.file, ':%d' % h.line if h.line else '', h.where, h.match[:40], h.context[:170]))", "print('  %s' % h.file)")),
        ('blocking-excludes-nothing', rep("return [h for h in self.hits if not h.allowed_by]", "return [h for h in self.hits if not h.allowed_by and h.rule != 'shard']")),
        ('by-class-wrong', rep("c = self.rel_class.get(h.file, file_class(h.file))", "c = 'x'")),
        ('by-file-collapsed', rep("out[h.file] = out.get(h.file, 0) + 1\n        return out\n\n    def by_class", "out[h.file] = 1\n        return out\n\n    def by_class")),
    ]
    return M


def run_tests(workdir):
    env = dict(os.environ, COPY_AUDIT_DIR=workdir, COPY_AUDIT_REAL='0', PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([sys.executable, '-I', TESTS], capture_output=True, text=True, env=env, timeout=300)
    return p.returncode, (p.stderr or p.stdout)[-300:]


def main(argv):
    only = argv[argv.index('--only') + 1] if '--only' in argv else None
    out = argv[argv.index('--out') + 1] if '--out' in argv else None
    base = open(SRC, encoding='utf-8').read()
    work = tempfile.mkdtemp(prefix='ca-mut-')
    try:
        shutil.copy(SRC, os.path.join(work, 'copy_audit.py'))
        code, tail = run_tests(work)
        if code != 0:
            print('the tests fail on the unmutated tool; fix that first:\n' + tail)
            return 2
        results, errors = [], []
        ms = mutants()
        for name, fn in ms:
            if only and only not in name:
                continue
            try:
                mutated = fn(base)
            except ValueError as e:
                errors.append((name, str(e))); continue
            if mutated == base:
                errors.append((name, 'the mutant changes nothing')); continue
            try:
                compile(mutated, 'copy_audit.py', 'exec')
            except SyntaxError as e:
                errors.append((name, 'the mutant does not compile: %s' % e)); continue
            with open(os.path.join(work, 'copy_audit.py'), 'w', encoding='utf-8') as f:
                f.write(mutated)
            code, tail = run_tests(work)
            results.append({'mutant': name, 'killed': code != 0})
            print('%-8s %s' % ('killed' if code != 0 else 'SURVIVED', name), flush=True)
        equivalent = {r['mutant']: EQUIVALENT[r['mutant']] for r in results if not r['killed'] and r['mutant'] in EQUIVALENT}
        survivors = [r['mutant'] for r in results if not r['killed'] and r['mutant'] not in equivalent]
        print('\n%d mutants, %d killed, %d equivalent (no effect possible), %d survived, %d could not be applied' % (len(results), len(results) - len(survivors) - len(equivalent), len(equivalent), len(survivors), len(errors)))
        for n, why in equivalent.items():
            print('EQUIVALENT %s: %s' % (n, why))
        for n, e in errors:
            print('ERROR  %s: %s' % (n, e))
        for n in survivors:
            print('SURVIVOR %s' % n)
        if out:
            with open(out, 'w', encoding='utf-8', newline='\n') as f:
                json.dump({'mutants': len(results), 'killed': len(results) - len(survivors) - len(equivalent), 'equivalent': equivalent, 'survivors': survivors, 'errors': errors, 'results': results}, f, indent=1)
        return 0 if not survivors and not errors else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
