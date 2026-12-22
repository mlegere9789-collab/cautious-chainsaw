"""Tests of the QC-27 mechanical rule, part C, of the kit evidence checker (tools/bt/kit_evidence_qc27c.py, hooked in kit_evidence_check.py): PAGE_RANGE_DETERMINABLE, and of the 294 lines whose
printed_page was the range string of the page model before part C read each of them on the held scan. The defect fixtures are lines of the 26 groups as HEAD held them before the fixes
(tests/governance/fixtures/qc27c_defect_lines.json); a test that needs a source that is not held is skipped, not failed.
Run: python3 -I tests/governance/test_kit_evidence_qc27c.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_qc27c as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc27c_defect_lines.json'), encoding='utf-8'))
L = F['lines']


def live(i):
    g = i.split(':')[0]
    for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
        if '"%s"' % i in l[:90]:
            o = json.loads(l)
            if o.get('id') == i:
                return o


def codes(found):
    return sorted({c for c, _m in found})


def all_live_lines():
    for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        for l in open(f, encoding='utf-8'):
            if l.startswith('{"type"') and '"evidence"' in l[:20]:
                yield json.loads(l)


class Rule(unittest.TestCase):
    def test_code_is_an_error_in_the_contract_and_a_waiver_can_excuse_it(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')

    def test_every_defect_line_of_the_fixture_is_a_hit(self):
        self.assertGreaterEqual(len(L), 30)
        for i, o in L.items():
            self.assertEqual(codes(Q.line_findings(o)), ['PAGE_RANGE_DETERMINABLE'], i)

    def test_an_integer_page_and_a_page_pair_are_no_hit(self):
        o = copy.deepcopy(L['us-3c-1d:0236'])
        o['printed_page'] = 348
        self.assertEqual(Q.line_findings(o), [])
        o['printed_page_end'] = 349
        self.assertEqual(Q.line_findings(o), [])

    def test_a_degenerate_range_and_a_non_range_string_are_not_read(self):
        o = copy.deepcopy(L['us-3c-1d:0236'])
        for pg in ('348-348', 'cover', '', None, 0):
            o['printed_page'] = pg
            self.assertEqual(Q.line_findings(o), [], repr(pg))
        o['printed_page'] = '348\u2013349'                                        # an en dash is the same range
        self.assertEqual(codes(Q.line_findings(o)), ['PAGE_RANGE_DETERMINABLE'])

    def test_only_evidence_lines_are_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'printed_page': '1-2'}), [])

    def test_a_waiver_with_a_reason_clears_the_hit_and_a_stale_waiver_is_an_error(self):
        o = copy.deepcopy(L['us-3c-1d:0236'])
        o['waive_rules'] = {'PAGE_RANGE_DETERMINABLE': 'no held scan shows this page: the leaf is a blank plate and the volume prints no folio on it'}
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertEqual(errs, [])
        self.assertEqual(waived, ['PAGE_RANGE_DETERMINABLE'])
        o['printed_page'] = 348
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertEqual([c for c, _m in errs], ['WAIVER'])


class TheFixedLines(unittest.TestCase):
    def test_no_line_of_the_26_groups_carries_a_range_unwaived(self):
        hits = []
        for o in all_live_lines():
            if Q.line_findings(o) and 'PAGE_RANGE_DETERMINABLE' not in (o.get('waive_rules') or {}):
                hits.append(o['id'])
        self.assertEqual(hits, [])

    def test_the_lines_that_the_second_reader_named(self):
        want = {'us-3c-1d:0236': 348, 'us-3c-1d:0238': 348, 'us-2c-1d:0233': 531, 'us-1c:0150': 117, 'us-6c:0219': 575, 'us-2c-2d3d:0166': 405, 'us-2c-2d3d:0177': 783, 'us-2c-2d3d:0536': 121,
                'us-2c-2d3d:0537': 121, 'us-6c:0207': 396, 'cs-pickett:0124': 365, 'us-1c:0270': 735, 'us-2c-1d:0236': 334, 'us-1c:0737': 11, 'us-3c-1d:0301': 75, 'us-5c:0282': 71}
        for i, pg in want.items():
            self.assertEqual(live(i)['printed_page'], pg, i)

    def test_the_quotes_that_run_over_a_page_break_give_both_pages(self):
        want = {'us-12c:0184': (1128, 1129), 'us-5c:0202': (1064, 1065), 'us-2c-1d:0229': (333, 334), 'us-cav:0301': (798, 799), 'us-3c-1d:0292': (151, 152), 'us-3c-1d:0293': (151, 152), 'us-3c-1d:0294': (151, 152)}
        for i, (a, b) in want.items():
            o = live(i)
            self.assertEqual((o['printed_page'], o['printed_page_end']), (a, b), i)

    def test_the_note_that_cited_the_range_cites_the_page(self):
        self.assertIn('PA-GB-1914a p. 348', live('us-3c-1d:0236')['note'])
        self.assertNotIn('348-349', live('us-3c-1d:0236')['note'])
        self.assertNotIn('348-349', live('us-3c-1d:0236')['value']['note'])
        self.assertIn("General Connor's oration (p. 575", live('us-6c:0219')['note'])
        self.assertIn('Maine at Gettysburg (1898), p. 142:', live('us-3c-1d:0288')['note'])

    def test_no_note_of_a_fixed_line_still_names_the_range_of_the_page_model(self):
        import re
        bad = []
        for o in all_live_lines():
            for k in ('note',):
                t = o.get(k)
                if isinstance(t, str) and re.search(r'the page model (?:knows only|gives)', t):
                    bad.append(o['id'])
        self.assertEqual(bad, [])


class MichiganFolios(unittest.TestCase):
    def test_the_folio_at_the_foot_of_a_page_ends_it(self):
        """Michigan at Gettysburg prints '(75)' at the foot of p. 75: the text after it is p. 76, so the page model puts the quote of us-3c-1d:0301 (p. 75) in 73~75 and not in 73~74 (DEC-QC27C-MIFOLIO)"""
        try:
            s = K.get_source('MI-GB-1889')
        except (KeyError, OSError, FileNotFoundError) as e:
            raise unittest.SkipTest('source not held: %s' % e)
        for i in ('us-3c-1d:0301', 'us-3c-1d:0303', 'us-5c:0282', 'us-5c:0283', 'us-5c:0284', 'us-2c-2d3d:0171'):
            o = live(i)
            page, lo, hi, note = s.page_at(o['offset'])
            self.assertTrue(lo <= o['printed_page'] <= hi, (i, o['printed_page'], lo, hi))


if __name__ == '__main__':
    unittest.main()
