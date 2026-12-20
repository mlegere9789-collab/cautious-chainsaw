"""Self-test of tools/bt/law_lrt.py (Law's brigade, 2 July 1863: the transcription from OR vol. 27 that the Little Round Top film shot lacked).

    python3 -I tools/bt/law_lrt_selftest.py

Red-first: this file was written before law_lrt.py and failed (ImportError) until the builder existed. What it holds the data to:
  1. every quote of every citation is found again in the held OR27 text, once, inside the record it names, at the stored offsets, on the stored printed page;
  2. a changed quote is NOT found (the check is not vacuous);
  3. no row and no scenario carries a default (conflicts between reports are carried selectable, none picked);
  4. every sub-claim marked documented is supported by at least one citation of a non-lead source, and every number or clock a sub-claim states is in a quote it cites (nothing is read from memory);
  5. only the held OR27 text is cited, and no citation names a 21 June (Upperville) report of Vincent as his Gettysburg report;
  6. the files on disk are exactly what the builder yields (idempotent).
"""
import os, re, sys, json, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import law_lrt as L  # noqa: E402  (red until the builder exists)

NUM = re.compile(r'\d+(?:[.:]\d+)?')


def nq(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


class LawLrt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = L.build()
        cls.corr = {c['id']: c for c in cls.out['corrections']}

    def test_01_every_quote_relocates_once_at_its_offsets(self):
        n = 0
        for c in self.out['corrections']:
            for ci in c['citations']:
                ok, why = L.relocate(ci)
                self.assertTrue(ok, '%s %s: %s' % (c['id'], ci['key'], why))
                n += 1
        self.assertGreaterEqual(n, 40)

    def test_02_a_changed_quote_is_not_found(self):
        ci = dict(self.out['corrections'][0]['citations'][0])
        ci['quote'] = ci['quote'] + ' and then the brigade was in Texas'
        ok, why = L.relocate(ci)
        self.assertFalse(ok)
        ci2 = dict(self.out['corrections'][0]['citations'][0])
        ci2['text_offset'] += 4000; ci2['text_offset_end'] += 4000
        self.assertFalse(L.relocate(ci2)[0], 'offsets that miss the quote must fail')

    def test_03_no_default_anywhere(self):
        for c in self.out['corrections']:
            self.assertIsNone(c.get('default'), c['id'])
            for s in c.get('scenarios', []):
                self.assertNotIn('default', s, c['id'])
                self.assertFalse(s.get('is_default'), c['id'])
            if c.get('scenarios'):
                self.assertGreaterEqual(len(c['scenarios']), 2, c['id'])
        self.assertTrue(any(c.get('scenarios') for c in self.out['corrections']), 'at least one conflict is carried')
        doc = self.out['conflicts']
        for k in doc['conflicts']:
            self.assertIsNone(k['default'], k['id'])
            self.assertIn('PENDING', k['status'])

    def test_04_documented_means_supported_by_a_non_lead_and_numbers_are_quoted(self):
        for c in self.out['corrections']:
            cites = {ci['key']: ci for ci in c['citations']}
            for s in c['sub_claims']:
                if s['tier'] == 'documented':
                    self.assertEqual(s['support'], 'supported', '%s #%s' % (c['id'], s['n']))
                    good = [cites[k] for k in s['citations'] if k in cites and not L.is_lead(cites[k])]
                    self.assertTrue(good, '%s #%s has no non-lead citation' % (c['id'], s['n']))
                    quoted = nq(' '.join(cites[k]['quote'] for k in s['citations']))
                    for num in NUM.findall(re.sub(r'\bOR27[-\w]*|\bp\. ?\d+', '', s['claim'])):
                        self.assertIn(num, quoted, '%s #%s states %s which no cited quote carries' % (c['id'], s['n'], num))
                else:
                    self.assertIn(s['support'], ('unsupported', 'partly', 'supported'), c['id'])
            for s in c.get('scenarios', []):
                self.assertTrue(s.get('basis'), c['id'])

    def test_05_only_held_or27_and_no_wrong_vincent(self):
        for c in self.out['corrections']:
            for ci in c['citations']:
                self.assertEqual(ci['source_id'], 'OR27')
                self.assertTrue(ci['source_file'].startswith('tmp/library/or27/'))
                self.assertNotEqual(ci['report_id'], 'OR27-1-R194', 'R194 is Vincent on 21 June (Upperville), not Gettysburg')
        gaps = ' '.join(' '.join(c.get('remains_unsupported') or []) for c in self.out['corrections'])
        self.assertIn('Law', gaps)   # the absence of Law's and Hood's reports is stated, not hidden

    def test_06_rows_are_unverified_unless_the_merge_rule_passes(self):
        for r in self.out['rows']:
            v = r['verification']
            if r['status'] == 'verified':
                self.assertEqual(v['state'], 'verified'); self.assertEqual(v['gaps'], [])
                c = self.corr[r['id']]
                self.assertFalse(c['scenarios']); self.assertFalse(c['remains_unsupported'])
            else:
                self.assertEqual(r['status'], 'seeded_unverified'); self.assertTrue(v['gaps'], r['id'])
        self.assertTrue(any(r['status'] == 'seeded_unverified' for r in self.out['rows']))

    def test_07_files_on_disk_equal_the_build(self):
        bad = L.check_files(self.out)
        self.assertEqual(bad, [], bad)


if __name__ == '__main__':
    unittest.main(verbosity=2)
