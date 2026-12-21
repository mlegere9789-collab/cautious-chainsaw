"""Tests of the QC-23 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc23b.py, hooked in kit_evidence_check.py): BADGE_BEFORE_CIRCULAR, DOC_BATTERY_UNNAMED, MOMENT_SPAN_WIDE,
ONEDAY_REPORT_WIDE, and of the day probe over the unit's own report matched on the clean title of the OR27 index (tools/bt/kit_day_probe.py: report_unit_match, day_sections_seq, one_day_unit_lines).
The defect fixtures are the lines as the kit held them at the QC-23 snapshot (tests/governance/fixtures/qc23b_defect_lines.json: the lines of HEAD before the fixes); the probe fixture is the lines that readers and
the lanes narrowed to one day in QC-19 to QC-23 (tests/governance/fixtures/day_probe_fixture.json, 117 lines). The population tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc23b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc23b as Q
import kit_evidence_lib as K
import kit_day_probe as P

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc23b_defect_lines.json'), encoding='utf-8'))
_D, UNITS = K.unit_index()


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


def entry(o):
    return UNITS[o['unit_id']][1] if o.get('unit_id') in UNITS else None


def codes(o, lines=None):
    return [c for c, _m in Q.line_findings(o, entry(o), lines)]


def waived(o, code):
    return isinstance(o.get('waive_rules'), dict) and code in o['waive_rules']


class BadgeBeforeCircular(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in ('us-2c-2d3d:0368', 'us-2c-2d3d:0406', 'us-2c-2d3d:0408', 'us-2c-2d3d:0409', 'us-2c-2d3d:0458', 'us-2c-2d3d:0466'):
            self.assertIn('BADGE_BEFORE_CIRCULAR', codes(L[i]), i)

    def test_start_on_the_circular_is_not_a_hit(self):
        o = copy.deepcopy(L['us-2c-2d3d:0408'])
        o['as_of'] = '1863-03-21/1863-04-27'
        self.assertNotIn('BADGE_BEFORE_CIRCULAR', codes(o))

    def test_a_line_that_is_no_corps_badge_is_not_read(self):
        o = copy.deepcopy(L['us-2c-2d3d:0408'])
        o['kit_field'] = 'coat'
        o['value'] = {'items': [{'printed': 'a green band, two inches wide', 'item_id': None}]}
        self.assertNotIn('BADGE_BEFORE_CIRCULAR', codes(o))

    def test_printed_words_of_a_badge_line_are_read(self):
        o = copy.deepcopy(L['us-2c-2d3d:0408'])
        o['value'] = {'items': [{'printed': 'a clover-leaf of white cloth', 'item_id': None}]}
        self.assertIn('BADGE_BEFORE_CIRCULAR', codes(o))


class DocBatteryUnnamed(unittest.TestCase):
    def lines(self, g):
        return groups()[g]

    def test_snapshot_lines(self):
        for g, i in (('us-art-corps', 'us-art-corps:0129'), ('us-art-corps', 'us-art-corps:0153'), ('us-art-corps', 'us-art-corps:0297'), ('us-art-reserve-horse', 'us-art-reserve-horse:0140')):
            self.assertIn('DOC_BATTERY_UNNAMED', codes(L[i], self.lines(g)), i)

    def test_head_of_the_battery_as_an_anchor_is_not_a_hit(self):
        o = copy.deepcopy(L['us-art-corps:0297'])
        o['anchor'].append({'text': '204 HISTORY OF BATTERY B,', 'offset': 591658})
        self.assertNotIn('DOC_BATTERY_UNNAMED', codes(o, self.lines('us-art-corps')))

    def test_inferred_line_is_not_read(self):
        o = copy.deepcopy(L['us-art-corps:0297'])
        o['tier'] = 'inferred'
        self.assertNotIn('DOC_BATTERY_UNNAMED', codes(o, self.lines('us-art-corps')))

    def test_table_rows_are_not_read(self):
        o = copy.deepcopy(L['us-art-corps:0297'])
        o['basis'] = 'casualty_return'
        self.assertNotIn('DOC_BATTERY_UNNAMED', codes(o, self.lines('us-art-corps')))

    def test_letter_before_the_regiment_in_a_list_is_read(self):
        o = copy.deepcopy(L['us-art-reserve-horse:0140'])
        o['anchor'] = [{'text': 'of Company G, First New York Light Artillery, in', 'offset': 3175761}]
        self.assertNotIn('DOC_BATTERY_UNNAMED', codes(o, self.lines('us-art-reserve-horse')))

    def test_the_commander_in_the_quote_is_read(self):
        o = copy.deepcopy(L['us-art-corps:0129'])
        o['quote'] = "Brown's battery suffered so severely in men and horses that it became necessary to send two guns to the rear"
        self.assertNotIn('DOC_BATTERY_UNNAMED', codes(o, self.lines('us-art-corps')))


class MomentSpanWide(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in ('us-3c-2d:0158', 'us-2c-1d:0148', 'us-2c-2d3d:0173'):
            self.assertIn('MOMENT_SPAN_WIDE', codes(L[i]), i)

    def test_one_day_is_not_a_hit(self):
        o = copy.deepcopy(L['us-3c-2d:0158'])
        o['as_of'] = '1863-07-02'
        self.assertNotIn('MOMENT_SPAN_WIDE', codes(o))

    def test_a_figure_without_a_moment_is_not_a_hit(self):
        o = copy.deepcopy(L['us-3c-2d:0158'])
        o['quote'] = 'The brigade numbered 1,837 officers and men in the battle'
        self.assertNotIn('MOMENT_SPAN_WIDE', codes(o))

    def test_other_fields_are_not_read(self):
        o = copy.deepcopy(L['us-3c-2d:0158'])
        o['field'] = 'casualties'
        self.assertNotIn('MOMENT_SPAN_WIDE', codes(o))


class OnedayReportWide(unittest.TestCase):
    def test_snapshot_lines_of_the_68th_pennsylvania(self):
        for n in range(199, 208):
            i = 'us-3c-1d:%04d' % n
            self.assertIn('ONEDAY_REPORT_WIDE', codes(L[i]), i)

    def test_one_day_is_not_a_hit(self):
        o = copy.deepcopy(L['us-3c-1d:0199'])
        o['as_of'] = '1863-07-02'
        self.assertNotIn('ONEDAY_REPORT_WIDE', codes(o))

    def test_a_regiment_with_a_fight_on_both_days_is_not_a_hit(self):
        o = copy.deepcopy(L['us-2c-2d3d:0231'])
        self.assertNotIn('ONEDAY_REPORT_WIDE', codes(o))

    def test_table_rows_are_not_read(self):
        o = copy.deepcopy(L['us-3c-1d:0199'])
        o['basis'] = 'organization_table'
        self.assertNotIn('ONEDAY_REPORT_WIDE', codes(o))


class Population(unittest.TestCase):
    G = groups()

    def test_no_unwaived_hit(self):
        bad = []
        for g, lines in self.G.items():
            for i, o in lines.items():
                for c, _m in Q.line_findings(o, entry(o), lines):
                    if not waived(o, c):
                        bad.append((i, c))
        self.assertEqual(bad, [])


class DayProbe(unittest.TestCase):
    def test_title_of_the_index_names_the_regiment_the_ocr_garbles(self):
        self.assertTrue(P.report_unit_match('Report of Col. Andrew H. Tippin, Sioety-eighth Pennsylvania In- fantry.', 'Col. Andrew H. Tippin, Sixty-eighth Pennsylvania Infantry.', 'report', {68}, 'pa'))
        self.assertFalse(P.report_unit_match('Report of Col. Andrew H. Tippin, Sioety-eighth Pennsylvania In- fantry.', '', 'report', {68}, 'pa'))      # the OCR title alone is the fallback and fails

    def test_a_brigade_report_is_no_regiments_report(self):
        self.assertFalse(P.report_unit_match('', 'Brig. Gen. C. K. Graham, commanding Third Brigade.', 'report', {68}, 'pa'))

    def test_sections_follow_the_relative_day(self):
        sec = P.day_sections_seq('On July 2 we engaged the enemy, fired and charged; many were killed and wounded.\n\nEarly upon the following morning we moved to the rear.')
        self.assertGreaterEqual(sec[2], 5)
        self.assertLessEqual(sec[3], 2)

    def test_fixture_recall(self):
        rows, _counts, _result = P.recall(quiet=True)
        s = P.summarize(rows)
        n, right, found = s['all']
        self.assertGreaterEqual(right / n, 0.8)
        n23, right23, _f23 = s['QC-23']
        self.assertGreaterEqual(right23 / n23, 0.8)

    def test_one_day_units_of_the_population(self):
        rows = P.one_day_unit_lines(['us-3c-2d'])
        self.assertIn('us-3c-2d-carr-11ma', {o['unit_id'] for o, _d, _r, _t, _s in rows})     # Tripp's report (11th Massachusetts) dates its fight to 2 July (its loss table is of the 2d and 3d: kept, QC-23 part C); the lines of the 141st and 68th Pennsylvania are narrowed
        self.assertNotIn('us-3c-1d-graham-141pa', {o['unit_id'] for o, _d, _r, _t, _s in P.one_day_unit_lines(['us-3c-1d'])})        # every line of the 141st is 2 July since QC-23 part C (Craft's two lines)


if __name__ == '__main__':
    unittest.main()
