"""Tests of the QC-22 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc22b.py, hooked in kit_evidence_check.py): DOC_DAY_SEPARATED, DERIVED_ON_ALTERNATIVE, DAY_FROM_MUSTER,
DOC_PLACE_UNANCHORED, and of the tier R of the day probe (tools/bt/kit_day_probe.py: the unit's own report).
The defect fixtures are the lines as the kit held them at the QC-22 snapshot f3227c06 (tests/governance/fixtures/qc22b_defect_lines.json); the probe fixture is the lines that readers and the lanes narrowed to one day in
QC-19 to QC-22 (tests/governance/fixtures/day_probe_fixture.json). The population tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc22b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc22b as Q
import kit_day_probe as P

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc22b_defect_lines.json'), encoding='utf-8'))


def groups():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        lines = []
        with open(f, encoding='utf-8') as fh:
            for ln in fh:
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('type') == 'evidence':
                        lines.append((o['id'], o))
        out[os.path.basename(f)[:-6]] = lines
    return out


def codes(o, raw=None, start=None, end=None):
    return [c for c, _m in Q.line_findings(o, raw, start, end)]


# a small source: the side-heading 'July 1.' opens the account of the first day, 'July 2.' that of the second; an anchor after both prints July 1 again
RAW = ('July 1.   The regiment marched to the field.\n\nWe began the battle with about two hundred men.\n\nJuly 2.   The regiment was in various parts of the line.\n\n'
       'Lee fought the battle of July 1 with four divisions.')


def doc_line(**kw):
    o = {'type': 'evidence', 'id': 'us-1c:0900', 'unit_id': 'us-1c-x', 'field': 'strength', 'basis': 'estimate_in_report', 'tier': 'documented', 'as_of': '1863-07-01',
         'quote': 'We began the battle with about two hundred men.', 'anchor': [{'text': 'Lee fought the battle of July 1 with four divisions.', 'offset': RAW.index('Lee fought')}]}
    o.update(kw)
    return o


class DocDaySeparated(unittest.TestCase):
    start = RAW.index('We began')
    end = start + len('We began the battle with about two hundred men.')

    def test_day_printed_after_a_side_heading_of_another_day(self):
        self.assertEqual(codes(doc_line(), RAW, self.start, self.end), ['DOC_DAY_SEPARATED'])

    def test_anchor_in_the_same_section_is_not_a_hit(self):
        o = doc_line(anchor=[{'text': 'July 1. The regiment marched to the field.', 'offset': 0}])
        self.assertEqual(codes(o, RAW, self.start, self.end), [])

    def test_quote_that_prints_the_day_is_not_a_hit(self):
        o = doc_line(quote='We began the battle of July 1 with about two hundred men.')
        self.assertEqual(codes(o, RAW, self.start, self.end), [])

    def test_inferred_line_is_not_read(self):
        self.assertEqual(codes(doc_line(tier='inferred'), RAW, self.start, self.end), [])

    def test_default_window_is_not_read(self):
        self.assertEqual(codes(doc_line(as_of='1863-07-01/1863-07-03'), RAW, self.start, self.end), [])

    def test_a_day_of_the_span_between_is_not_a_separator(self):
        o = doc_line(as_of='1863-07-01/1863-07-02')
        self.assertEqual(codes(o, RAW, self.start, self.end), [])

    def test_table_rows_are_not_read(self):
        self.assertEqual(codes(doc_line(basis='casualty_return'), RAW, self.start, self.end), [])

    def test_without_the_source_text_nothing_is_read(self):
        self.assertEqual(codes(doc_line()), [])

    def test_snapshot_lines_need_the_source(self):
        # us-1c:0274 and 0405 of the snapshot print their day only in the anchor 'Lee fought the battle of July 1' behind the side-headings 'July 2.' and 'July 3.'
        for i in ('us-1c:0274', 'us-1c:0405', 'us-1c:0450'):
            self.assertTrue(any(a['offset'] == 227530 for a in L[i]['anchor']))


class DerivedOnAlternative(unittest.TestCase):
    def lines(self, i, cited):
        return [(i, L[i])] + [(c, L[c]) for c in cited]

    def test_snapshot_lines(self):
        for i, cited in (('us-art-reserve-horse:0243', ['us-art-reserve-horse:0155']), ('us-6c:0168', ['us-6c:0124']), ('cs-art-1c:0074', ['cs-art-1c:0068'])):
            L[i]['derived_from'] = [c for c in L[i]['derived_from'] if c in cited] or cited
            self.assertIn(i, Q.derived_alternative_findings(self.lines(i, cited)))

    def test_note_naming_the_alternative_is_not_a_hit(self):
        o = copy.deepcopy(L['us-art-reserve-horse:0243'])
        o['derived_from'] = ['us-art-reserve-horse:0155']
        o['note'] += " Bigelow's four guns are alternative A of their conflict set; under alternative B the sum is 22."
        self.assertEqual(Q.derived_alternative_findings([(o['id'], o), ('us-art-reserve-horse:0155', L['us-art-reserve-horse:0155'])]), {})

    def test_line_with_its_own_conflict_key_is_not_a_hit(self):
        o = copy.deepcopy(L['us-art-reserve-horse:0243'])
        o['derived_from'] = ['us-art-reserve-horse:0155']
        o['conflict'] = {'key': 'x|guns|y', 'alt': 'A'}
        self.assertEqual(Q.derived_alternative_findings([(o['id'], o), ('us-art-reserve-horse:0155', L['us-art-reserve-horse:0155'])]), {})

    def test_a_line_that_is_no_derived_line_is_not_read(self):
        o = copy.deepcopy(L['us-art-reserve-horse:0243'])
        o['basis'] = 'report_text'
        self.assertEqual(Q.derived_alternative_findings([(o['id'], o), ('us-art-reserve-horse:0155', L['us-art-reserve-horse:0155'])]), {})


class DayFromMuster(unittest.TestCase):
    def test_snapshot_lines(self):
        self.assertEqual(codes(L['us-12c:0241']), ['DAY_FROM_MUSTER'])
        self.assertEqual(codes(L['us-2c-2d3d:0375']), ['DAY_FROM_MUSTER'])      # the note path: 'gives no day ... mustered ... on 28 May 1861'

    def test_note_path_declared_choice_is_not_a_hit(self):
        o = copy.deepcopy(L['us-2c-2d3d:0375'])
        o['note'] += ' as_of 28 May 1861 is a declared choice of the day from which the uniform is stated.'
        self.assertEqual(codes(o), [])

    def test_declared_choice_is_not_a_hit(self):
        o = copy.deepcopy(L['us-12c:0241'])
        o['note'] += ' 13 July 1861 is a declared choice of the day from which the grey uniform is stated; the history prints no day for the adoption.'
        self.assertEqual(codes(o), [])

    def test_battle_days_are_not_read(self):
        o = copy.deepcopy(L['us-12c:0241'])
        o['as_of'] = '1863-07-02'
        o['as_of_basis'][0]['day'] = '1863-07-02'
        self.assertEqual(codes(o), [])

    def test_documented_line_is_not_read(self):
        o = copy.deepcopy(L['us-12c:0241'])
        o['tier'] = 'documented'
        self.assertEqual(codes(o), [])

    def test_basis_that_is_no_muster_is_not_a_hit(self):
        o = copy.deepcopy(L['us-12c:0241'])
        o['as_of_basis'][0]['text'] = 'The uniform was adopted on July 13th, 1861.'
        self.assertEqual(codes(o), [])


class DocPlaceUnanchored(unittest.TestCase):
    def test_snapshot_rows_of_the_list(self):
        for i in ('cs-mclaws:0036', 'cs-mclaws:0041', 'cs-mclaws:0045', 'cs-early:0129', 'cs-anderson:0048'):
            self.assertEqual(codes(L[i]), ['DOC_PLACE_UNANCHORED'], i)

    def test_heading_as_anchor_is_not_a_hit(self):
        o = copy.deepcopy(L['cs-mclaws:0041'])
        o['anchor'] = [{'text': "SEMMES' BRIGADE.", 'offset': 1351613}]
        self.assertEqual(codes(o), [])

    def test_inferred_line_is_not_read(self):
        o = copy.deepcopy(L['cs-mclaws:0036'])
        o['tier'] = 'inferred'
        self.assertEqual(codes(o), [])

    def test_table_rows_are_not_read(self):
        o = copy.deepcopy(L['cs-mclaws:0036'])
        o['basis'] = 'organization_table'
        self.assertEqual(codes(o), [])


class Population(unittest.TestCase):
    G = groups()

    def test_no_line_rule_hit(self):
        bad = [(i, c) for g in self.G.values() for i, o in g for c in codes(o) if c != 'DOC_DAY_SEPARATED']
        self.assertEqual(bad, [])

    def test_no_derived_hit(self):
        bad = {}
        for g, lines in self.G.items():
            bad.update({i: m for i, m in Q.derived_alternative_findings(lines).items() if not (o_waived(dict(lines)[i], 'DERIVED_ON_ALTERNATIVE'))})
        self.assertEqual(bad, {})


def o_waived(o, code):
    return isinstance(o.get('waive_rules'), dict) and code in o['waive_rules']


class DayProbeTierR(unittest.TestCase):
    def test_sections_of_a_report(self):
        text = ('Early on the 2d we advanced, engaged the enemy and fired; the charge was repulsed and many were killed and wounded.\n\nLate on the 3d the regiment was in reserve.\n\n'
                'I regret the loss of several officers killed and wounded; Captain A fell.')
        sec = P.day_sections(text)
        self.assertGreaterEqual(sec[2], 5)
        self.assertLessEqual(sec[3], 2)

    def test_fixture_recall(self):
        rows, _counts, _result = P.recall(quiet=True)
        s = P.summarize(rows)
        n, right, found = s['all']
        self.assertGreaterEqual(right / n, 0.8)
        n22, right22, _f22 = s['QC-22']
        self.assertGreaterEqual(right22 / n22, 0.65)


if __name__ == '__main__':
    unittest.main()
