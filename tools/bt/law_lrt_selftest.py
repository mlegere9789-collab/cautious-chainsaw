"""Self-test of tools/bt/law_lrt.py (Law's brigade, 2 July 1863: the transcription from OR vol. 27 that the Little Round Top film shot lacked).

    python3 -I tools/bt/law_lrt_selftest.py

Red-first: this file was written before law_lrt.py and failed (ImportError) until the builder existed. What it holds the data to:
  1. every quote of every citation is found again in the held OR27 text, once, inside the record it names, at the stored offsets, on the stored printed page;
  2. a changed quote is NOT found (the check is not vacuous);
  3. no row and no scenario carries a default (conflicts between reports are carried selectable, none picked);
  4. every sub-claim marked documented is supported by at least one citation of a non-lead source, and every number or clock a sub-claim states is in a quote it cites (nothing is read from memory);
  5. only the held OR27 text is cited, and no citation names a 21 June (Upperville) report of Vincent as his Gettysburg report;
  6. the files on disk are exactly what the builder yields (idempotent).
Follow-up (2026-12-20, DEC-LAW2), also red-first (these tests failed until the builder cited Law's own account and the second witnesses):
  8. Law's 'The Struggle for Round Top' (Battles and Leaders vol. 3, book class, written years later) and Norton (1913) are cited with their source class stated, found again once at stored
     offsets, on the printed page of their own running heads; a claim that rests only on them is never `documented` (plan E.1 Tier 3 / Tier 4, ledger rule: two independent sources or one Tier 1);
  9. the absence of any Law, Hood or Warren report of Gettysburg in OR27 is counted on three scans of part 2 and two of part 1 (held Cornell scans plus the Illinois scans of acquired_4.json), each recorded with its sha256;
 10. acquired_4.json records URL, size, sha256 and local path of every file fetched, and each failed lookup (a failure is recorded as failed);
 11. no clock-and-place quote of Law's account becomes a stop: every draft claim is run through the placement builder's own stopTest (node), a draft that passes the mechanical test is excluded by a named
     reason, and the harness itself is not vacuous (a constructed good claim is accepted).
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
                self.assertIn(ci['source_id'], ('OR27', 'BL-3', 'NORTON-1913'))
                if ci['source_id'] == 'OR27':
                    self.assertTrue(ci['source_file'].startswith('tmp/library/or27/'))
                self.assertNotEqual(ci.get('report_id'), 'OR27-1-R194', 'R194 is Vincent on 21 June (Upperville), not Gettysburg')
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

    # ---- follow-up: Law's own account, Norton, the second witnesses, the stop test
    def _cites(self, sid):
        return [(c['id'], ci) for c in self.out['corrections'] for ci in c['citations'] if ci['source_id'] == sid]

    def test_08_law_and_norton_are_cited_with_their_class_and_never_documented_alone(self):
        bl = self._cites('BL-3'); no = self._cites('NORTON-1913')
        self.assertGreaterEqual(len(bl), 20, 'Law (B&L-3) must be transcribed')
        self.assertGreaterEqual(len(no), 2)
        for _, ci in bl:
            self.assertIn('Tier 3', ci['source_class']); self.assertIn('single source', ci['source_class'])
            self.assertRegex(ci['printed_page'], r'^3(1[89]|2\d|30)$')
            self.assertEqual(ci['sha256'], L.D.SOURCES['BL-3']['sha256_ledger'], 'the held text is the file the ledger hashed')
        for _, ci in no:
            self.assertIn('secondary', ci['source_class']); self.assertIn('Law', ci['source_class'])
        for c in self.out['corrections']:
            cites = {ci['key']: ci for ci in c['citations']}
            for s in c['sub_claims']:
                srcs = {cites[k]['source_id'] for k in s['citations'] if k in cites}
                if srcs and 'OR27' not in srcs:
                    self.assertEqual(s['tier'], 'inferred', '%s #%s rests only on %s: not documented' % (c['id'], s['n'], sorted(srcs)))
                    self.assertIn('single', (s.get('note') or '').lower(), '%s #%s: single-source mark' % (c['id'], s['n']))
            for sc in c.get('scenarios', []):
                srcs = {cites[k]['source_id'] for k in sc['citations'] if k in cites}
                if srcs and 'OR27' not in srcs:
                    self.assertEqual(sc['tier'], 'inferred', '%s scenario %s' % (c['id'], sc['id']))

    def test_09_printed_pages_of_the_running_heads(self):
        want = {'bl_prevented': '319', 'bl_3am': '319', 'bl_reached': '320', 'bl_past4': '320', 'bl_near5': '323', 'bl_hour': '324', 'bl_swept': '324',
                'bl_held': '326', 'bl_breastwork': '326', 'no_rep': '36', 'no_rep_warren': '12'}
        got = {ci['key']: ci['printed_page'] for _, ci in self._cites('BL-3') + self._cites('NORTON-1913')}
        for k, pg in want.items():
            self.assertEqual(got.get(k), pg, k)
        self.assertEqual(L.bl3_heads_check(), [], 'every running head whose number the OCR kept equals its place in the sequence')

    def test_10_law_states_why_he_made_no_report_and_the_index_lines_are_quoted(self):
        r = self.corr['LAW-010']
        text = ' '.join(ci['quote'] for ci in r['citations'])
        self.assertIn('This prevented me from making a report at the time, and it was afterward neglected', text)
        self.assertIn('Neither Law nor Hood made any official report', text)
        self.assertIn('Mentioned', text)
        for s in r['sub_claims']:
            if s['tier'] == 'documented':
                self.assertTrue(all(k.startswith('ix_') for k in s['citations']), 'documented only from the printed index of OR27: %s' % s['claim'])
        self.assertTrue(any(s['tier'] == 'inferred' and 'no report' in s['claim'].lower() for s in r['sub_claims']))

    def test_11_the_absence_is_counted_on_five_scans(self):
        sv = [s for s in self.out['verify']['searches'] if s.get('kind') == 'scan_absence']
        names = {s['file'] for s in sv}
        for f in ('cu31924077728255_djvu.txt', 'warofrebellion272unit_djvu.txt', 'warofrebellionco272unit_djvu.txt', 'cu31924077699761_djvu.txt', 'warofrebellion271unit_djvu.txt'):
            self.assertIn(f, names)
        for s in sv:
            self.assertEqual(s['report_headings'], 0, s['file'])
            self.assertTrue(s['sha256'] and len(s['sha256']) == 64)
            if s['part'] == 2:
                self.assertEqual(s['contents_run_dearing_to_sheffield'], True, s['file'])
                self.assertEqual(s['index_law_mentioned_only'], True, s['file']); self.assertEqual(s['index_hood_mentioned_only'], True, s['file'])
            else:
                self.assertEqual(s['index_warren_report_line'], False, s['file'])

    def test_12_acquired_4_records_every_fetch_and_every_failure(self):
        import hashlib
        p = os.path.join(L.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'library', 'acquired_4.json')
        d = json.load(open(p, encoding='utf-8'))
        ids = {i['id']: i for i in d['items']}
        for k in ('OR27-2-ILL', 'OR27-2-ILL-CO', 'OR27-1-ILL', 'NORTON-1913'):
            it = ids[k]
            for f in ('url', 'sha256', 'bytes', 'fetched_at', 'local_path', 'archive_identifier'):
                self.assertTrue(it.get(f), '%s lacks %s' % (k, f))
            fp = os.path.join(L.ROOT, it['local_path'])
            self.assertTrue(os.path.isfile(fp), fp)
            with open(fp, 'rb') as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
            self.assertEqual(h, it['sha256']); self.assertEqual(os.path.getsize(fp), it['bytes'])
        hosts = ' '.join(x.get('host', '') + ' ' + x.get('locator', '') for x in d['blocked_or_failed'])
        for h in ('hathitrust', 'loc.gov'):
            self.assertIn(h, hosts)
        self.assertIn('held_or27', d)
        for part in ('1', '2', '3'):
            self.assertIn(part, d['held_or27']['parts'])

    def test_13_no_stop_is_added_and_the_harness_is_not_vacuous(self):
        sc = self.out['stop_candidates']
        self.assertGreaterEqual(len(sc['candidates']), 6)
        self.assertEqual(sc['summary']['admitted'], 0)
        self.assertTrue(sc['harness_sanity']['accepts_constructed_good_claim'], 'the placement builder test must accept a claim with a clock and a non-road gazetteer place in its quote')
        passed_mech = [c for c in sc['candidates'] if c['mechanical']['ok']]
        self.assertTrue(passed_mech, 'at least one draft passes the mechanical test and is then excluded by hand, so the exclusion reason is on file')
        for c in sc['candidates']:
            self.assertTrue(c['disposition'].startswith('excluded: '), c['id'])
            if c['mechanical']['ok']:
                self.assertGreater(len(c['disposition']), 60, c['id'])
            else:
                self.assertTrue(c['mechanical']['reason'], c['id'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
