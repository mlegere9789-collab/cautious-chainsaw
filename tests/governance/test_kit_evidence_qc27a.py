"""Tests of the QC-27 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc27a.py, hooked in kit_evidence_check.py): NOTE_MEADE_MISQUOTE, NOTE_PAGE_BEYOND_REPORT, NOTE_DPI_RECORD,
CROP_TOKEN_ABSENT, NOTE_SPAN_ONE_DATE and AS_OF_CONTEXT_AFTER. The defect fixtures are lines of the 26 groups as HEAD held them before the fixes of part A (tests/governance/fixtures/qc27a_defect_lines.json);
the tables and records the rules read are the files of the repository (qc27/REPORT-LAST-PAGES.json, qc27/CROPTOKENS2.json, qc26/CROPTOKENS.json, digit-scan-record.json).
Run: python3 -I tests/governance/test_kit_evidence_qc27a.py"""
import copy, glob, json, os, sys, types, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_qc26a as Q26
import kit_evidence_qc27a as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc27a_defect_lines.json'), encoding='utf-8'))
L = F['lines']


def live(i):
    g = i.split(':')[0]
    for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
        if '"%s"' % i in l[:80]:
            o = json.loads(l)
            if o.get('id') == i:
                return o


def codes(found):
    return sorted({c for c, _m in found})


def all_lines():
    for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        for l in open(f, encoding='utf-8'):
            if l.startswith('{"type":"evidence"'):
                yield json.loads(l)


def unwaived(fn):
    out = []
    for o in all_lines():
        got = [c for c, _m in fn(o)]
        if got and not all(c in (o.get('waive_rules') or {}) for c in got):
            out.append(o['id'])
    return out


class Rules(unittest.TestCase):
    def test_codes_are_errors_in_the_contract(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')


class Meade(unittest.TestCase):
    def test_the_layers_words_are_a_hit(self):
        self.assertEqual(codes(Q.meade_findings(L['us-6c:0120'])), ['NOTE_MEADE_MISQUOTE'])

    def test_the_fixed_notes_quote_the_scan(self):
        o = live('us-6c:0120')
        self.assertEqual(Q.meade_findings(o), [])
        self.assertIn("At 2 p. m. the Sixth Corps arrived, after a march of 32 miles", o['note'])

    def test_all_48_lines_are_fixed(self):
        ids = ['us-6c:%04d' % n for n in list(range(120, 157)) + list(range(167, 178))]
        for i in ids:
            self.assertEqual(Q.meade_findings(live(i)), [], i)
        self.assertEqual(len(ids), 48)

    def test_dobkes_real_33_miles_is_no_hit(self):
        self.assertEqual(Q.meade_findings(live('us-11c:0217')), [])

    def test_no_line_of_the_26_groups_has_an_unwaived_hit(self):
        self.assertEqual(unwaived(Q.meade_findings), [])


class ReportEnd(unittest.TestCase):
    def test_the_table_knows_the_reports_that_end_on_the_page_before_the_index_end(self):
        t = Q.last_pages()
        self.assertEqual(t['OR27-2-R451']['last_page'], 403)
        self.assertEqual(t['OR27-2-R445']['last_page'], 394)
        self.assertEqual(t['OR27-2-R495']['last_page'], 532)
        self.assertEqual(t['OR27-1-R138']['last_page'], 499)

    def test_a_page_beyond_the_report_is_a_hit(self):
        for i in ('cs-hood:0164', 'cs-hood:0168', 'cs-johnson:0120', 'us-3c-1d:0152'):
            self.assertEqual(codes(Q.report_end_findings(L[i])), ['NOTE_PAGE_BEYOND_REPORT'], i)

    def test_the_fixed_notes_are_no_hit(self):
        for i in ('cs-hood:0164', 'cs-hood:0168', 'cs-johnson:0120', 'us-3c-1d:0152'):
            self.assertEqual(Q.report_end_findings(live(i)), [], i)

    def test_a_bare_r_number_is_read_in_the_part_of_the_line(self):
        o = {'type': 'evidence', 'id': 'x:1', 'part': 2, 'note': 'Jones (R495 pp. 531-533) has the brigade form line.'}
        self.assertEqual(codes(Q.report_end_findings(o)), ['NOTE_PAGE_BEYOND_REPORT'])
        self.assertEqual(Q.report_end_findings(dict(o, note='Jones (R495 pp. 531-532) has the brigade form line.')), [])

    def test_no_line_of_the_26_groups_has_an_unwaived_hit(self):
        self.assertEqual(unwaived(Q.report_end_findings), [])


class Dpi(unittest.TestCase):
    def test_a_note_that_names_400_where_the_record_is_300_is_a_hit(self):
        self.assertEqual(codes(Q.dpi_findings(L['army-hq:0015'])), ['NOTE_DPI_RECORD'])
        self.assertEqual(codes(Q.dpi_findings(L['cs-anderson:0097'])), ['NOTE_DPI_RECORD'])
        self.assertEqual(codes(Q.dpi_findings(L['us-1c:0280'])), ['NOTE_DPI_RECORD'])

    def test_the_fixed_lines_name_the_dpi_of_their_record(self):
        for i in ('army-hq:0015', 'cs-anderson:0097', 'us-1c:0280', 'cs-rodes:0198'):
            self.assertEqual(Q.dpi_findings(live(i)), [], i)

    def test_a_note_reading_of_the_record_counts(self):
        o = {'type': 'evidence', 'id': 'cs-art-1c:0018', 'note': 'The scanned page (pdf page 289, read at 300 dpi) prints it.'}
        self.assertEqual(Q.dpi_findings(o), [])
        o = {'type': 'evidence', 'id': 'cs-art-1c:0900', 'note': 'The scanned page (read at 600 dpi) prints it.'}
        self.assertEqual(codes(Q.dpi_findings(o)), ['NOTE_DPI_RECORD'])

    def test_dpis_of_a_note_reading_are_all_carried(self):
        self.assertEqual(Q.dpi_findings(live('us-2c-1d:0139')), [])

    def test_no_line_of_the_26_groups_has_an_unwaived_hit(self):
        self.assertEqual(unwaived(Q.dpi_findings), [])


class CropAbsent(unittest.TestCase):
    def setUp(self):
        Q.reset()
        Q26.reset()

    def run_old(self, i):
        o = copy.deepcopy(L[i])
        sha = o['image_read']['crop']['sha256']
        w = F['old_crop_words'][sha]
        Q26.crop_table()
        Q26._STATE['crops'] = dict(Q26._STATE['crops'], **{sha: w['engine1']})
        Q.crop_table2()
        Q._STATE['crops2'] = dict(Q._STATE['crops2'], **{sha: w['engine2']})
        return Q.crop_absent_findings(o)

    def test_the_two_cut_crops_are_hits(self):
        for i in ('us-1c:0077', 'cs-anderson:0045'):
            self.assertEqual(codes(self.run_old(i)), ['CROP_TOKEN_ABSENT'], i)

    def test_the_second_engine_reads_what_the_first_misses(self):
        o = live('cs-anderson:0053')
        sha = o['image_read']['crop']['sha256']
        self.assertFalse(Q26.token_in_words('5th', Q26.crop_table().get(sha, [])))
        self.assertTrue(Q26.token_in_words('5th', Q.crop_table2().get(sha, [])))
        self.assertEqual(Q.crop_absent_findings(o), [])

    def test_the_recut_crops_show_their_token(self):
        for i in ('us-1c:0077', 'cs-anderson:0045', 'us-12c:0156'):
            self.assertEqual(Q.crop_absent_findings(live(i)), [], i)

    def test_every_image_read_crop_is_in_the_second_table(self):
        tab = Q.crop_table2()
        missing = [o['id'] for o in all_lines() if isinstance(o.get('image_read'), dict) and o['image_read']['crop']['sha256'] not in tab]
        self.assertEqual(missing, [])

    def test_no_line_of_the_26_groups_has_an_unwaived_hit(self):
        self.assertEqual(unwaived(Q.crop_absent_findings), [])

    def test_a_waiver_says_that_the_crop_was_viewed(self):
        n = 0
        for o in all_lines():
            if 'CROP_TOKEN_ABSENT' in (o.get('waive_rules') or {}):
                n += 1
                self.assertIn('viewed', o['waive_rules']['CROP_TOKEN_ABSENT'], o['id'])
        self.assertGreaterEqual(n, 1)


class SpanOneDate(unittest.TestCase):
    def test_the_truncated_template_is_a_hit(self):
        self.assertEqual(codes(Q.span_findings(L['us-2c-2d3d:0541'])), ['NOTE_SPAN_ONE_DATE'])
        self.assertEqual(codes(Q.span_findings(L['us-1c:0620'])), ['NOTE_SPAN_ONE_DATE'])

    def test_a_single_day_as_of_and_a_two_date_sentence_are_no_hit(self):
        o = {'type': 'evidence', 'id': 'x:1', 'as_of': '1863-07-02', 'note': 'The quoted passage and its anchors give no day; 2 July 1863 is the span the statement describes.'}
        self.assertEqual(Q.span_findings(o), [])
        o = dict(o, as_of='1863-07-02/1863-07-03', note='The quoted passage and its anchors give no single day; 2 July 1863 and 3 July 1863 are the ends of the span the statement describes.')
        self.assertEqual(Q.span_findings(o), [])

    def test_the_fixed_lines_are_no_hit(self):
        for i in ('us-2c-2d3d:0541', 'us-1c:0620'):
            self.assertEqual(Q.span_findings(live(i)), [], i)

    def test_no_line_of_the_26_groups_has_an_unwaived_hit(self):
        self.assertEqual(unwaived(Q.span_findings), [])


class ContextAfter(unittest.TestCase):
    src = types.SimpleNamespace(kind='or27')

    def test_the_dateline_of_the_second_report_is_a_hit(self):
        for i in ('cs-heth:0129', 'us-1c:0678'):
            self.assertEqual(codes(Q.context_findings(L[i], self.src)), ['AS_OF_CONTEXT_AFTER'], i)

    def test_the_fixed_lines_cite_the_dateline_of_their_own_report(self):
        for i in ('cs-heth:0129', 'us-1c:0678'):
            self.assertEqual(Q.context_findings(live(i), self.src), [], i)

    def test_a_state_volume_is_not_read(self):
        self.assertEqual(Q.context_findings(L['cs-heth:0129'], types.SimpleNamespace(kind='statevol')), [])

    def test_the_family_stands_in_the_report_of_the_item(self):
        o = live('cs-heth:0129')
        self.assertEqual(o['as_of_basis'][0]['context']['offset'], 2366486)


if __name__ == '__main__':
    unittest.main()
