"""Tests of the QC-24 mechanical rules of the kit evidence checker, part C (tools/bt/kit_evidence_qc24c.py, hooked in kit_evidence_check.py): MEN_SPLIT_UNPRINTED, DOC_TABLE_DESIGNATION_UNANCHORED, VALUE_NOTE_GLOSS.
The defect fixtures are the lines as the kit held them at the QC-24 part C snapshot (tests/governance/fixtures/qc24c_defect_lines.json: the lines of HEAD before the fixes, with ten lines kept as they were for the negative
tests); the population tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc24c.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc24c as Q
import kit_evidence_lib as K

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc24c_defect_lines.json'), encoding='utf-8'))
MEN = ('us-12c:0142', 'us-12c:0143', 'us-12c:0144', 'us-12c:0145', 'us-12c:0146', 'us-12c:0147', 'us-1c:0398', 'us-1c:0404', 'us-1c:0463', 'us-2c-1d:0152', 'us-3c-2d:0163', 'us-3c-2d:0164', 'us-3c-2d:0165',
       'us-6c:0207', 'us-art-corps:0249', 'us-art-reserve-horse:0265')
DESIG = ('cs-art-3c:0093', 'cs-art-3c:0094', 'cs-art-3c:0095', 'cs-art-3c:0096', 'cs-art-3c:0097', 'cs-art-3c:0098', 'cs-rodes:0058', 'us-11c:0010', 'us-3c-2d:0036', 'us-3c-2d:0038', 'us-3c-2d:0040', 'us-3c-2d:0043',
         'us-3c-2d:0045', 'us-art-corps:0073', 'us-art-reserve-horse:0002')
GLOSS = ('us-1c:0277', 'us-1c:0479', 'us-1c:0693', 'us-1c:0706', 'us-2c-2d3d:0377', 'us-3c-1d:0421', 'us-6c:0246')
CONTROLS = ('us-5c:0183', 'us-2c-1d:0009', 'us-3c-2d:0012', 'us-12c:0158', 'us-3c-1d:0143', 'cs-cav:0095', 'cs-art-3c:0028', 'us-1c:0515', 'us-3c-1d:0400', 'us-2c-2d3d:0376')


def groups():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        lines = {}
        with open(f, encoding='utf-8') as fh:
            for ln in fh:
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('type') == 'evidence':
                        lines[o['id']] = o
        out[os.path.basename(f)[:-6]] = lines
    return out


def codes(o):
    return [c for c, _m in Q.line_findings(o)]


class MenSplitUnprinted(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in MEN:
            self.assertEqual(codes(L[i]), ['MEN_SPLIT_UNPRINTED'], i)

    def test_not_stated_is_no_hit(self):
        for i in MEN:
            o = copy.deepcopy(L[i])
            o['value']['men'] = 'not_stated'
            self.assertEqual(codes(o), [], i)

    def test_the_split_in_an_anchor_is_no_hit(self):
        o = copy.deepcopy(L['us-12c:0143'])
        o['anchor'] = [{'text': 'The number of officers and men carried into action by this brigade was as follows :', 'offset': 1}]
        self.assertEqual(codes(o), [])

    def test_the_split_words_and_their_ocr_forms(self):
        for t in ('Marched from Emmitsburg with about 160 ofiicers and men', 'They went in with 348 men and 27 oflSicers', 'We went into the fight with 386, all told', 'one hundred and twenty enlisted men', '457 officers and men'):
            o = copy.deepcopy(L['us-1c:0398'])
            o['quote'] = t
            self.assertEqual(codes(o), [], t)
        for t in ('Number engaged, 275', 'out of 382 engaged', 'the regiment numbered about three hundred and fifty', 'Of the 36 men that I took into the engagement'):
            o = copy.deepcopy(L['us-1c:0398'])
            o['quote'] = t
            self.assertEqual(codes(o), ['MEN_SPLIT_UNPRINTED'], t)

    def test_a_breakdown_in_the_value_is_no_hit(self):
        self.assertEqual(codes(L['us-3c-1d:0143']), [])
        self.assertEqual(codes(L['us-12c:0158']), [])

    def test_a_table_basis_is_not_read(self):
        o = copy.deepcopy(L['us-1c:0398'])
        o['basis'] = 'present_for_duty'
        self.assertEqual(codes(o), [])

    def test_all_told(self):
        self.assertEqual(codes(L['us-5c:0183']), [])


class DocTableDesignationUnanchored(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in DESIG:
            self.assertEqual(codes(L[i]), ['DOC_TABLE_DESIGNATION_UNANCHORED'], i)

    def test_detail_that_names_the_name_is_no_hit(self):
        o = copy.deepcopy(L['us-3c-2d:0043'])
        o['value']['detail'] = 'The table prints "73d New York" and no nickname; the name "4th Excelsior" is read from another report.'
        self.assertEqual(codes(o), [])

    def test_the_designation_without_the_name_is_no_hit(self):
        o = copy.deepcopy(L['us-3c-2d:0043'])
        o['value']['designation'] = '73d New York Infantry'
        self.assertEqual(codes(o), [])

    def test_the_name_in_an_anchor_is_no_hit(self):
        o = copy.deepcopy(L['us-art-reserve-horse:0002'])
        o['anchor'] = [{'text': 'Second Brigade. Capt. John C. Tidball.', 'offset': 1}]
        self.assertEqual(codes(o), [])

    def test_inferred_is_no_hit(self):
        o = copy.deepcopy(L['cs-art-3c:0093'])
        o['tier'] = 'inferred'
        self.assertEqual(codes(o), [])

    def test_an_ocr_variant_of_a_printed_name_is_no_hit(self):
        self.assertEqual(codes(L['cs-cav:0095']), [])
        self.assertEqual(codes(L['cs-art-3c:0028']), [])

    def test_the_grouping_place_is_not_read(self):
        o = copy.deepcopy(L['cs-art-3c:0028'])
        o['value']['place'] = "Garnett's battalion, Heth's division, Third Corps"
        self.assertEqual(codes(o), [])

    def test_a_disclosed_nickname_is_no_hit(self):
        self.assertEqual(codes(L['us-2c-1d:0009']), [])
        self.assertEqual(codes(L['us-3c-2d:0012']), [])

    def test_a_commander_line_of_a_unit_named_by_name(self):
        o = copy.deepcopy(L['cs-art-3c:0094'])
        self.assertEqual(o['unit_id'], None)
        self.assertEqual(codes(o), ['DOC_TABLE_DESIGNATION_UNANCHORED'])


class ValueNoteGloss(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in GLOSS:
            self.assertEqual(codes(L[i]), ['VALUE_NOTE_GLOSS'], i)

    def test_the_catalog_remark_without_the_gloss_is_no_hit(self):
        o = copy.deepcopy(L['us-1c:0693'])
        o['value']['weapons'][0]['note'] = 'pattern and calibre not stated; the print does not say from what the muskets were altered (the catalog has no item for altered smooth-bore muskets)'
        self.assertEqual(codes(o), [])

    def test_the_catalog_remark_that_the_quote_prints_is_no_hit(self):
        self.assertEqual(codes(L['us-3c-1d:0400']), [])
        self.assertEqual(codes(L['us-1c:0515']), [])

    def test_the_kit_in_a_mapping_remark_is_no_hit(self):
        self.assertEqual(codes(L['us-2c-2d3d:0376']), [])

    def test_the_product_statement_in_any_field(self):
        o = copy.deepcopy(L['us-1c:0277'])
        self.assertEqual(o['field'], 'strength')
        self.assertEqual(codes(o), ['VALUE_NOTE_GLOSS'])
        o['value']['note'] = 'Fox prints 1,883 engaged.'
        self.assertEqual(codes(o), [])


class Population(unittest.TestCase):
    G = groups()

    def test_no_unwaived_hit(self):
        bad = []
        for g, lines in self.G.items():
            for i, o in lines.items():
                for c, _m in Q.line_findings(o):
                    if not (isinstance(o.get('waive_rules'), dict) and c in o['waive_rules']):
                        bad.append((i, c))
        self.assertEqual(bad, [])

    def test_the_controls_do_not_hit(self):
        for i in CONTROLS:
            self.assertEqual(codes(L[i]), [], i)

    def test_the_rules_are_registered(self):
        import kit_evidence_rules as RU
        for c in Q.CODES:
            self.assertIn(c, RU.RULE_CODES)
            self.assertIn(c, dict(K.ERRORS))


if __name__ == '__main__':
    unittest.main()
