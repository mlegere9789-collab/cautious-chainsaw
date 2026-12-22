"""Tests of the QC-26 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc26a.py, hooked in kit_evidence_check.py): CROP_TOKEN_MISSING, NOTE_LEAF_LOCATOR, SOURCE_BEYOND_VOLUME_END,
VALUE_DATUM_NOT_CARRIED, and the extension of VALUE_NOTE_GLOSS to value.detail (kit_evidence_qc24c.py). The defect fixtures are lines of the 26 groups as HEAD held them before the fixes of part A
(tests/governance/fixtures/qc26a_defect_lines.json); the texts and crops the rules read are the held sources and the files of the repository (a test that needs a source that is not held is skipped, not failed).
Run: python3 -I tests/governance/test_kit_evidence_qc26a.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_qc24c as Q24C
import kit_evidence_qc26a as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc26a_defect_lines.json'), encoding='utf-8'))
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


class Rules(unittest.TestCase):
    def test_codes_are_errors_in_the_contract(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')


class CropToken(unittest.TestCase):
    def setUp(self):
        Q.reset()

    def tearDown(self):
        Q.reset()

    def run_crop(self, i, words):
        o = copy.deepcopy(L[i])
        sha = o['image_read']['crop']['sha256']
        Q.crop_table()
        Q._STATE['crops'] = dict(Q._STATE['crops'], **{sha: words})
        return Q.crop_findings(o)

    def test_the_crop_of_the_neighbour_row_is_a_hit(self):
        for i in ('us-2c-2d3d:0254', 'us-3c-1d:0031', 'us-2c-1d:0475'):
            self.assertEqual(codes(self.run_crop(i, F['old_crop_words'][i])), ['CROP_TOKEN_MISSING'], i)

    def test_the_crop_of_the_row_itself_is_no_hit(self):
        o = L['us-2c-2d3d:0254']
        words = o['image_read']['printed_reading'].split()
        self.assertEqual(self.run_crop('us-2c-2d3d:0254', words), [])

    def test_a_figure_is_read_exactly(self):
        self.assertFalse(Q.token_in_words('125th', ['Capt.', 'Isaac', 'Shimer,', '126th', 'Infantry.']))
        self.assertTrue(Q.token_in_words('126th', ['Capt.', 'Isaac', 'Shimer,', '126th', 'Infantry.']))
        self.assertTrue(Q.token_in_words('55th', ['5Sth', 'North']))                      # the engine's S for 5

    def test_the_ten_fixed_crops_hold_their_rows(self):
        for i in ('us-2c-2d3d:0254', 'us-2c-2d3d:0255', 'us-2c-2d3d:0256', 'us-2c-2d3d:0257', 'us-2c-2d3d:0259', 'us-2c-2d3d:0270', 'us-2c-1d:0475', 'us-3c-1d:0031', 'us-3c-1d:0032', 'us-3c-1d:0042'):
            o = live(i)
            self.assertEqual(Q.crop_findings(o), [], i)

    def test_every_image_read_crop_is_in_the_table(self):
        tab = Q.crop_table()
        missing = []
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if '"image_read"' in l:
                    o = json.loads(l)
                    if o['image_read']['crop']['sha256'] not in tab:
                        missing.append(o['id'])
        self.assertEqual(missing, [])


class LeafNotes(unittest.TestCase):
    def test_leaf_n_of_the_item_is_a_hit(self):
        self.assertEqual(codes(Q.leaf_findings(L['us-1c:0694'])), ['NOTE_LEAF_LOCATOR'])

    def test_the_fixed_line_cites_the_printed_page(self):
        o = live('us-1c:0694')
        self.assertEqual(Q.leaf_findings(o), [])
        self.assertIn('printed p. 487', o['value']['note'])

    def test_no_note_of_the_26_groups_locates_by_leaf(self):
        hits = []
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if '"evidence"' in l[:20]:
                    o = json.loads(l)
                    if Q.leaf_findings(o) and 'NOTE_LEAF_LOCATOR' not in (o.get('waive_rules') or {}):
                        hits.append(o['id'])
        self.assertEqual(hits, [])

    def test_a_sentence_that_names_the_held_pdf_is_not_read(self):
        self.assertEqual(Q.leaf_findings({'type': 'evidence', 'id': 'x:1', 'note': 'The scan of the held volume (leaf 975, printed page 418) prints Aquia.'}), [])


class BeyondEnd(unittest.TestCase):
    def src(self, sid):
        try:
            return K.get_source(sid)
        except (KeyError, OSError, FileNotFoundError) as e:
            raise unittest.SkipTest('source not held: %s' % e)

    def test_the_line_of_bigelow_cited_as_new_york_at_gettysburg_is_a_hit(self):
        o = L['us-5c:0251']
        self.assertEqual(o['source_id'], 'NY-GB-1900-v2')
        self.assertEqual(codes(Q.beyond_findings(o, self.src('NY-GB-1900-v2'))), ['SOURCE_BEYOND_VOLUME_END'])

    def test_the_fixed_line_is_cited_to_bigelow_and_is_no_hit(self):
        o = live('us-5c:0251')
        self.assertEqual(o['source_id'], 'BIGELOW-1910')
        self.assertEqual(o['printed_page'], 417)
        self.assertEqual(Q.beyond_findings(o, self.src('BIGELOW-1910')), [])

    def test_the_four_lines_stand_in_the_range_of_bigelow(self):
        s = self.src('BIGELOW-1910')
        lo, hi = s.V.range
        for i in ('us-5c:0251', 'us-5c:0252', 'us-6c:0280', 'army-hq:0152'):
            self.assertTrue(lo <= live(i)['offset'] < hi, i)

    def test_a_quote_beyond_the_end_of_the_volume_is_not_found_in_it(self):
        s = self.src('NY-GB-1900-v2')
        self.assertEqual(s.locate(L['us-5c:0251']['quote']), [])


class KindFigures(unittest.TestCase):
    def test_a_legible_4_missing_that_the_value_leaves_empty_is_a_hit(self):
        self.assertEqual(codes(Q.datum_findings(L['us-3c-2d:0140'])), ['VALUE_DATUM_NOT_CARRIED'])

    def test_the_three_kinds_of_a_monument_are_a_hit_when_the_value_has_only_the_total(self):
        self.assertEqual(codes(Q.datum_findings(L['us-2c-1d:0345'])), ['VALUE_DATUM_NOT_CARRIED'])

    def test_the_fixed_lines_carry_them(self):
        for i in ('us-3c-2d:0140', 'us-2c-1d:0345'):
            self.assertEqual(Q.datum_findings(live(i)), [], i)
        self.assertEqual(live('us-3c-2d:0140')['value']['missing'], {'total': 4})

    def test_the_printed_total_that_is_not_the_sum_carries_a_waiver(self):
        o = live('us-3c-2d:0220')
        self.assertEqual(codes(Q.datum_findings(o)), ['VALUE_DATUM_NOT_CARRIED'])
        self.assertIn('VALUE_DATUM_NOT_CARRIED', o['waive_rules'])

    def test_the_note_that_mentions_the_figure_does_not_carry_it(self):
        o = copy.deepcopy(L['us-3c-2d:0140'])
        self.assertIn('(4)', o['note'])
        self.assertEqual(codes(Q.datum_findings(o)), ['VALUE_DATUM_NOT_CARRIED'])

    def test_no_line_of_the_26_groups_has_an_unwaived_hit(self):
        hits = []
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if '"evidence"' in l[:20]:
                    o = json.loads(l)
                    if Q.datum_findings(o) and 'VALUE_DATUM_NOT_CARRIED' not in (o.get('waive_rules') or {}):
                        hits.append(o['id'])
        self.assertEqual(hits, [])


class GlossDetail(unittest.TestCase):
    def test_a_detail_that_glosses_the_kit_record_is_a_hit(self):
        o = L['us-cav:0040']
        self.assertIn('kit record', o['value']['detail'])
        self.assertEqual(codes(Q24C.gloss_findings(o)), ['VALUE_NOTE_GLOSS'])

    def test_the_fixed_detail_says_what_the_table_prints(self):
        self.assertEqual(Q24C.gloss_findings(live('us-cav:0040')), [])
        self.assertEqual(live('us-cav:0040')['value']['detail'], "Two companies, as the table prints '(two companies)'.")


if __name__ == '__main__':
    unittest.main()
