"""Tests for the records of the library restore of 2026-12-20 (DEC-LIB-ADOPT): GOVERNANCE/library/adopted_sources_2026-12-20.json, adopted_quotations_2026-12-20.jsonl, the NOT HELD
reading of the ledger check (tools/bt/town/validate_evidence.py check_ledger) and the claim ledger builder's use of the two files.
Run: python3 -I tests/governance/test_adopted_sources.py"""
import hashlib, json, os, sys, tempfile, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'conflicts'))
LIB = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'library')


def load(name):
    with open(os.path.join(LIB, name), encoding='utf-8') as f:
        return json.load(f)


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def held(*rel):
    """DEC-TEST-RED-1: the held texts live in tmp/library (gitignored, the owner's machine). A test that re-reads them skips where a file is not on this machine; a file that IS here must match its recorded hash."""
    missing = [r for r in rel if not os.path.isfile(os.path.join(ROOT, r))]
    if missing:
        raise unittest.SkipTest('held text not on this machine: %s' % missing[0])


class Records(unittest.TestCase):
    def test_every_adopted_source_is_held_with_its_recorded_hashes_and_its_old_id_differs(self):
        d = load('adopted_sources_2026-12-20.json')
        self.assertGreater(len(d['adopted']), 0)
        for a in d['adopted']:
            self.assertEqual(a['id'], a['replaces'] + '@2026-12-20')
            held(a['text_path'], a['html_path'])
            self.assertEqual(sha(os.path.join(ROOT, a['text_path'])), a['text_sha256'], a['id'])
            self.assertEqual(sha(os.path.join(ROOT, a['html_path'])), a['html_sha256'], a['id'])
            self.assertNotEqual(a['html_sha256'], a['replaced']['html_sha256'], 'a page with the recorded hash is restored, not adopted: ' + a['id'])
            self.assertNotEqual(a['text_sha256'], a['replaced']['text_sha256'], a['id'])
            self.assertEqual(a['replaced']['status'], 'not held')
            self.assertIn('never "documented" for a fact of 1863 by itself', a['tier_note'])
            # the id suffix is the batch label; a page that only answered on the retry carries its true later date
            self.assertTrue(a['retrieved'][:10] in ('2026-12-20', '2026-12-21'), a['id'])
            self.assertFalse(os.path.exists(os.path.join(ROOT, a['replaced']['text_path'])), 'the old id is NOT HELD: its file must not stand in the library: ' + a['replaces'])

    def test_every_restored_member_has_the_recorded_hash(self):
        rs = load('adopted_sources_2026-12-20.json')['restored']
        if not any(os.path.isfile(os.path.join(ROOT, r['text_path'])) for r in rs):
            raise unittest.SkipTest('no restored text on this machine')
        for r in rs:
            if not os.path.isfile(os.path.join(ROOT, r['text_path'])):
                continue
            self.assertEqual(sha(os.path.join(ROOT, r['text_path'])), r['text_sha256'], r['id'])

    def test_every_member_is_accounted_for_once(self):
        d = load('adopted_sources_2026-12-20.json')
        ids = [r['id'] for r in d['restored']] + [a['replaces'] for a in d['adopted']] + [f['id'] for f in d['failed']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), d['members'])
        self.assertEqual(d['members'], 58)

    def test_a_moved_quotation_re_finds_in_the_new_text_at_its_new_offset(self):
        import tl_cite_text as T
        a = {x['id']: x for x in load('adopted_sources_2026-12-20.json')['adopted']}
        n = 0
        with open(os.path.join(LIB, 'adopted_quotations_2026-12-20.jsonl'), encoding='utf-8') as f:
            rows = [json.loads(l) for l in f if l.strip()]
        for q in rows:
            self.assertIn(q['outcome'], ('moved', 're-found_in_restored_text', 'source_text_changed_quotation_no_longer_found', 'page_not_held', 'not_found_in_restored_text'))
            if q['outcome'] == 'moved':
                n += 1
                src = a[q['new_source_id']]
                held(src['text_path'])
                self.assertEqual(q['new_file_sha256'], src['text_sha256'])
                spans = T.find_all(os.path.join(ROOT, src['text_path']), q['quote_start'])
                self.assertIn(q['new_offset'], [s[0] for s in spans], q['file'] + ' ' + str(q.get('record')))
            if q['outcome'] == 'source_text_changed_quotation_no_longer_found':
                self.assertIn('source text changed, quotation no longer found', q['note'])
        self.assertGreater(n, 0)


class NotHeldReading(unittest.TestCase):
    def ctx(self, adopted, rows, files):
        import types
        root = tempfile.mkdtemp()
        os.makedirs(os.path.join(root, 'docs', 'battle-theatre', 'GOVERNANCE', 'library'))
        with open(os.path.join(root, 'docs', 'battle-theatre', 'GOVERNANCE', 'library', 'adopted_sources_2026-12-20.json'), 'w') as f:
            json.dump({'adopted': adopted}, f)
        for rel, data in files.items():
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), 'wb') as f:
                f.write(data)
        led = dict(rows)
        led['__duplicates__'] = []
        return types.SimpleNamespace(root=root, ledger=lambda: led)

    def rows(self, new_sha):
        base = {'class': 'official', 'pages': 'markers'}
        return {'X': dict(base, text='tmp/x.txt', sha256='0' * 64), 'X@2026-12-20': dict(base, text='tmp/x2.txt', sha256=new_sha)}

    def test_a_not_held_row_passes_when_its_replacement_is_held_with_the_recorded_hash(self):
        import cfl_lib as L
        town = L.town()
        data = b'new text'
        h = hashlib.sha256(data).hexdigest()
        c = self.ctx([{'id': 'X@2026-12-20', 'replaces': 'X', 'text_path': 'tmp/x2.txt', 'text_sha256': h}], self.rows(h), {'tmp/x2.txt': data})
        ok, errs, n = town.check_ledger(c)
        self.assertTrue(ok, errs)

    def test_a_missing_file_without_an_adoption_is_still_an_error(self):
        import cfl_lib as L
        town = L.town()
        c = self.ctx([], self.rows('1' * 64), {})
        ok, errs, n = town.check_ledger(c)
        self.assertFalse(ok)
        self.assertTrue(any('X: file tmp/x.txt missing' in e for e in errs), errs)

    def test_a_not_held_row_whose_replacement_is_missing_or_has_another_hash_fails(self):
        import cfl_lib as L
        town = L.town()
        h = hashlib.sha256(b'new text').hexdigest()
        adopted = [{'id': 'X@2026-12-20', 'replaces': 'X', 'text_path': 'tmp/x2.txt', 'text_sha256': h}]
        ok, errs, n = town.check_ledger(self.ctx(adopted, self.rows(h), {}))
        self.assertFalse(ok)
        self.assertTrue(any('NOT HELD, and its replacement X@2026-12-20 is missing' in e for e in errs), errs)
        ok, errs, n = town.check_ledger(self.ctx(adopted, self.rows(h), {'tmp/x2.txt': b'other bytes'}))
        self.assertFalse(ok)
        self.assertTrue(any('differs from the recorded hash' in e for e in errs), errs)

    def test_a_not_held_row_whose_replacement_has_no_ledger_row_fails(self):
        import cfl_lib as L
        town = L.town()
        h = hashlib.sha256(b'new text').hexdigest()
        rows = {'X': {'class': 'official', 'pages': 'markers', 'text': 'tmp/x.txt', 'sha256': '0' * 64}}
        c = self.ctx([{'id': 'X@2026-12-20', 'replaces': 'X', 'text_path': 'tmp/x2.txt', 'text_sha256': h}], rows, {'tmp/x2.txt': b'new text'})
        ok, errs, n = town.check_ledger(c)
        self.assertFalse(ok)
        self.assertTrue(any('has no ledger row' in e for e in errs), errs)


class Merge(unittest.TestCase):
    def test_a_dated_adoption_of_a_web_page_is_never_a_primary_source_for_the_element_rule(self):
        import merge_timeline_verification as M
        self.assertTrue(M.is_secondary({'source_id': 'NPSGOV-WISLER-HOUSE@2026-12-20'}))
        self.assertTrue(M.is_secondary({'source_id': 'MEADE-LL-v2'}))
        self.assertFalse(M.is_secondary({'source_id': 'NPSGOV-WISLER-HOUSE'}))
        self.assertFalse(M.is_secondary({'source_id': 'IL-MON-1892'}))


class Builder(unittest.TestCase):
    def test_a_moved_quotation_is_a_span_of_the_new_id_that_says_where_it_came_from_and_a_not_held_id_reads_not_held(self):
        import build_claim_ledger as B
        with open(B.OUT, encoding='utf-8') as f:
            led = json.load(f)
        moved = [s for s in led['claim_support'] if s.get('moved_from')]
        self.assertGreater(len(moved), 0)
        for s in moved:
            self.assertTrue(s['text_id'].endswith('@2026-12-20'), s['claim_id'])
            self.assertEqual(s['moved_from']['adopted'], 'DEC-LIB-ADOPT 2026-12-20')
            self.assertNotEqual(s['moved_from']['source_id'], s['text_id'])
        self.assertEqual(B.verify(led, only={s['claim_id'] for s in moved}), [])
        F = B.Finder({})
        old = next(iter(B.adoption()[1]))
        with self.assertRaises(LookupError) as cm:
            F.source(old)
        self.assertIn('NOT HELD', str(cm.exception))


if __name__ == '__main__':
    unittest.main()
