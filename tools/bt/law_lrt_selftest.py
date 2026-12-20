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
Follow-up (2026-12-20, DEC-LAW3), also red-first (these tests failed against the build of DEC-LAW2 until the second-source read existed):
 14. the second witnesses (Hood's letter, Oates 1878 and 1905, Longstreet 1878 and 1896, Maine at Gettysburg 1898, and the OR27 reports of Bryan and Benning) are cited with their source class, found once at stored
     offsets, on the printed page of their running heads (the numbered heads of each article follow each other by one);
 15. independence is stated, not assumed: Oates's report, article and book are ONE witness, Longstreet's report, paper and book ONE, Hood's letter ONE; a non-OR27 sub-claim is `documented` only with two witness
     groups, otherwise `inferred` with the single-witness mark; Hood's letter never names Law;
 16. the matrix of second sources (second-sources.json) finds no moment at which two independent witnesses print the same clock with the same non-road gazetteer place at which the unit stands, every clock and place
     it names is a word of a quote it cites, and a constructed pair of witnesses IS admitted (the matrix is not vacuous);
 17. the draft stops made from the second witnesses all stay excluded (0 admitted), the ones that pass the builder's mechanical test are excluded by a named hand reason, and no claim of this module enters the curation table;
 18. acquired_4.json records the files fetched for the second-source read (url, size, sha256, local path), the redirect that failed, the searches, and the held files read, with their hashes.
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
                self.assertIn(ci['source_id'], ('OR27', 'BL-3', 'NORTON-1913', 'SHSP-4-HOOD', 'SHSP-6-OATES', 'OATES-1905', 'LONG-1896', 'SHSP-5-LONG', 'BL-3-LONG', 'ME-GB-1898'))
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
                    groups = {L.D.WITNESS.get(k) for k in s['citations']}
                    if len(groups) >= 2 and None not in groups:      # DEC-LAW3: two independent witnesses are what the plan's ledger rule asks for
                        self.assertIn('two independent witnesses', (s.get('note') or '').lower(), '%s #%s: the second witness must be named' % (c['id'], s['n']))
                    else:
                        self.assertEqual(s['tier'], 'inferred', '%s #%s rests only on %s (one witness): not documented' % (c['id'], s['n'], sorted(srcs)))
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

    # ---- DEC-LAW3: the second-source read
    def test_14_second_witnesses_are_cited_with_class_pages_and_hashes(self):
        want = {'ho_noreport': '145', 'ho_sunrise': '147', 'ho_three': '148', 'ho_peach': '150', 'o78_span_move': '173', 'o78_span_line': '174', 'o78_top': '175', 'o05_span_arr': '206', 'o05_span_330': '207',
                'o05_obs': '211', 'o05_bivouac': '225', 'o78_sunset': '178', 'lg96_eleven': '365', 'lg96_two': '368', 'lg_bl3_330': '341', 'ls78_forty': '62', 'mn_span_44': '163', 'br_4': '412', 'be_23': '414'}
        got = {ci['key']: ci for c in self.out['corrections'] for ci in c['citations']}
        for k, pg in want.items():
            self.assertIn(k, got, k)
            self.assertEqual(got[k]['printed_page'], pg, k)
        for sid in ('SHSP-4-HOOD', 'SHSP-6-OATES', 'OATES-1905', 'LONG-1896', 'SHSP-5-LONG', 'BL-3-LONG', 'ME-GB-1898'):
            cs = self._cites(sid)
            self.assertTrue(cs, sid)
            for _, ci in cs:
                self.assertIn('Tier 3', ci['source_class'], sid)
                self.assertEqual(ci['sha256'], L.D.SOURCES[sid]['sha256_ledger'], sid)
            self.assertEqual(L.heads_check(sid), [], sid)
        for _, ci in self._cites('OATES-1905'):
            self.assertIn('ONE witness', ci['source_class'])
        for k in ('br_4', 'br_law', 'be_23', 'be_hood', 'be_follow'):
            self.assertEqual(got[k]['source_id'], 'OR27')

    def test_15_independence_is_stated_and_the_letter_never_names_law(self):
        W = L.D.WITNESS
        self.assertEqual({W['oa_top'], W['o78_top'], W['o05_obs'], W['o78_span_arr']}, {'oates'})
        self.assertEqual({W['lo_noon'], W['ls78_forty'], W['lg96_eleven'], W['lg_bl3_330']}, {'longstreet'})
        self.assertEqual({W['ho_three'], W['ho_sunrise']}, {'hood'})
        self.assertNotEqual(W['bl_3am'], W['o78_top'])
        # documented without OR27 only with two witness groups
        n_two = 0
        for c in self.out['corrections']:
            cites = {ci['key']: ci for ci in c['citations']}
            for s in c['sub_claims']:
                srcs = {cites[k]['source_id'] for k in s['citations'] if k in cites}
                if s['tier'] == 'documented' and 'OR27' not in srcs:
                    self.assertGreaterEqual(len({W[k] for k in s['citations']}), 2, '%s #%s' % (c['id'], s['n']))
                    n_two += 1
        self.assertEqual(n_two, 2, 'exactly two claims of this follow-up have two independent witnesses (the line in front of Round Top; half-past three for the opening of the attack)')
        # Oates's three accounts together never count as a second source for Oates
        for c in self.out['corrections']:
            cites = {ci['key']: ci for ci in c['citations']}
            for s in c['sub_claims']:
                if s['tier'] == 'documented':
                    groups = {W.get(k) for k in s['citations'] if k in W}
                    if groups == {'oates'}:
                        self.assertTrue(all(cites[k]['source_id'] == 'OR27' for k in s['citations'] if k in cites), '%s #%s counts Oates twice' % (c['id'], s['n']))
        # Hood's letter prints no 'Law' at all (it is not a witness for the brigade)
        S = L.D.SOURCES['SHSP-4-HOOD']
        txt = open(os.path.join(L.ROOT, S['file']), 'rb').read().decode('utf-8', 'replace')
        lo, hi, _ = L._head_window(txt, S)
        end = txt.find('R.  J.  Deas.', lo)
        self.assertGreater(end, lo)
        letter = txt[lo:end]
        self.assertGreater(len(letter), 9000)
        self.assertIsNone(re.search(r"\bLaw\b", letter), "Hood's letter names Law")
        self.assertIn('never names Law', ' '.join(self.corr['LAW-012']['remains_unsupported']))

    def test_16_the_matrix_of_second_sources_finds_no_pair_and_is_not_vacuous(self):
        m = self.out['second_sources']
        self.assertEqual(m['summary']['admissible'], 0)
        self.assertTrue(m['summary']['fixture_is_admissible'], 'a constructed pair of independent witnesses must be admitted')
        self.assertEqual(m['summary']['moments_where_a_witness_puts_a_unit_at_a_gazetteer_place_with_a_clock'], [])
        by = {x['id']: x for x in m['moments']}
        self.assertEqual(len(by), 6)
        # the real second witnesses of a clock are listed, so the finding is not an absence of looking
        self.assertTrue(any(p[:2] == ['law', 'bryan'] for p in by['M2']['clock_agreeing_pairs_of_independent_witnesses']))
        self.assertTrue(any(sorted(p[:2]) == ['longstreet', 'oates'] and p[2] == p[3] == '15:30' for p in by['M3']['clock_agreeing_pairs_of_independent_witnesses']), 'Longstreet and Oates agree on half-past three, without a place')
        self.assertEqual(by['M3']['pairs_agreeing_on_clock_and_place_at'], [])
        self.assertEqual(by['M4']['witnesses_printing_a_clock'], [])
        self.assertIn('oates', by['M4']['witnesses_printing_a_gazetteer_place'])
        self.assertEqual(by['M1']['independent_witnesses'], 4)
        for x in m['moments']:
            for w in x['witnesses']:
                if w['unit_at_place']:
                    self.assertTrue(w['prints_a_gazetteer_place'])
                if w['place_is_a_road']:
                    self.assertFalse(w['qualifies'])
        # a witness that puts the unit AT a place has no clock of that moment, or the place is not a unit's place
        for x in m['moments']:
            for w in x['witnesses']:
                if w['qualifies']:
                    self.fail('%s %s qualifies alone' % (x['id'], w['group']))

    def test_17_draft_stops_of_the_second_witnesses_stay_excluded(self):
        sc = self.out['stop_candidates']
        self.assertGreaterEqual(len(sc['candidates']), 14)
        self.assertEqual(sc['summary']['admitted'], 0)
        by = {c['id']: c for c in sc['candidates']}
        for k in ('SC-09', 'SC-14', 'SC-15'):
            self.assertTrue(by[k]['mechanical']['ok'], k)
            self.assertGreater(len(by[k]['disposition']), 300, k)
        for k, reason in (('SC-10', 'no_printed_time'), ('SC-11', 'no_printed_time'), ('SC-12', 'no_printed_time'), ('SC-13', 'no_gazetteer_place')):
            self.assertEqual(by[k]['mechanical']['reason'], reason, k)
        ids = set(by)
        cur = json.load(open(os.path.join(L.ROOT, 'docs', 'battle-theatre', 'app', 'data', 'claim-curation.json'), encoding='utf-8'))
        used = {e['claim'] for lst in ('approach', 'stops', 'departures') for e in cur.get(lst, [])}
        self.assertFalse(used & ids, 'a draft of this module is in the curation table')
        self.assertFalse([u for u in used if u.startswith(('LAW-', 'SC-', 'FIXTURE'))])
        for f in ('placement-claims.json', 'claim-dispositions.json'):
            txt = open(os.path.join(L.ROOT, 'docs', 'battle-theatre', 'app', 'data', f), encoding='utf-8').read()
            for k in ids:
                self.assertNotIn('"%s"' % k, txt, '%s names %s' % (f, k))

    def test_18_acquired_4_records_the_second_source_files(self):
        import hashlib
        p = os.path.join(L.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'library', 'acquired_4.json')
        d = json.load(open(p, encoding='utf-8'))
        ids = {i['id']: i for i in d['items']}
        for k in ('OATES-1905', 'HOOD-AR-1880', 'CMH-7-PT2', 'CMH-7-PT1', 'CMH-8'):
            it = ids[k]
            self.assertEqual(it['queue_source'], 'DEC-LAW3')
            for f in ('url', 'sha256', 'bytes', 'fetched_at', 'local_path', 'archive_identifier', 'use'):
                self.assertTrue(it.get(f), '%s lacks %s' % (k, f))
            fp = os.path.join(L.ROOT, it['local_path'])
            with open(fp, 'rb') as fh:
                self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), it['sha256'], k)
        self.assertEqual(ids['OATES-1905']['sha256'], L.D.SOURCES['OATES-1905']['sha256_ledger'])
        self.assertIn('IA-DOWNLOAD-REDIRECT', {x['id'] for x in d['blocked_or_failed']})
        self.assertGreaterEqual(len(d['searches_dec_law3']), 5)
        held = {h['id']: h for h in d['held_read_for_dec_law3']}
        for k in ('SHSP-04', 'SHSP-05', 'SHSP-06', 'LONGSTREET-1896', 'ME-GB-1898', 'BL-3'):
            self.assertIn(k, held)
            with open(os.path.join(L.ROOT, held[k]['local_path']), 'rb') as fh:
                self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), held[k]['sha256'], k)
        self.assertEqual(held['SHSP-04']['sha256'], L.D.SOURCES['SHSP-4-HOOD']['sha256_ledger'])

    def test_19_the_new_conflict_and_scenarios_carry_no_default(self):
        k = {c['id']: c for c in self.out['conflicts']['conflicts']}
        self.assertIn('LAW-CF-06', k); self.assertIn('LAW-CF-07', k)
        self.assertGreaterEqual(len(k['LAW-CF-06']['scenarios']), 4)
        self.assertEqual(len(k['LAW-CF-07']['scenarios']), 4)
        self.assertEqual(len(k['LAW-CF-03']['scenarios']), 10)
        self.assertGreaterEqual(len(k['LAW-CF-01']['scenarios']), 5)
        for c in k.values():
            self.assertIsNone(c['default'])
        for r in self.out['rows']:
            self.assertEqual(r['status'], 'seeded_unverified', r['id'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
