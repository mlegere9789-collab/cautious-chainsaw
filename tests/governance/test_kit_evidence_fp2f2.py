"""Tests of the FP7 fix lane F2 rules of the kit evidence checker (tools/bt/kit_evidence_fp2f2.py, hooked in kit_evidence_check.py): families that the second readers of FP7 confirmed in us-2c-1d, us-3c-2d,
us-5c, us-6c, us-12c, army-hq and us-11c. The defect fixtures are lines as origin/main-2hmypf (de641a7e) held them before the fixes (tests/governance/fixtures/fp2f2_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2f2.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2f2 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

with open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2f2_defect_lines.json'), encoding='utf-8') as _f:
    FX = json.load(_f)
MINE = ('us-2c-1d', 'us-3c-2d', 'us-5c', 'us-6c', 'us-12c', 'army-hq', 'us-11c')


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for line in FX['false_sentences']:
            self.assertIn('FP7F2_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_same_row_pairs(self):
        for p in FX['same_row']:
            lines = {p['line']['id']: p['line'], p['sibling']['id']: p['sibling']}
            self.assertEqual(codes(Q.line_findings(p['line'], lines=lines)), ['FP7F2_SAME_ROW_LAYER_SILENT'], p['line']['id'])
            self.assertNotIn('FP7F2_SAME_ROW_LAYER_SILENT', codes(Q.line_findings(p['line'])))          # no group context: the rule reads no row

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP7F2_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'it guarded the corps trains'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'it guarded the corps trains'}), [])

    def test_unit_cases(self):
        base = {'type': 'evidence', 'id': 'us-x:0001', 'quote': 'x', 'note': 'x', 'value': {}}

        def cs(**kw):
            return codes(Q.line_findings(dict(base, **kw)))
        self.assertEqual(cs(note='so no loss is dated 1 July (the reports of Brooke, McKeen and Mulholland)'), ['FP7F2_FALSE_SENTENCE'])
        self.assertEqual(cs(note='so no loss is dated 1 July (Kelly, OR27-1-R082; Brooke, OR27-1-R092; Mulholland, OR27-1-R087)'), [])
        self.assertEqual(cs(note='the period is the span 2 to 3 July 1863 (it was 2 July before this review).'), ['FP7F2_NOTE_EDIT_HISTORY'])
        self.assertEqual(cs(note='the period is the span 2 to 3 July 1863.'), [])
        self.assertEqual(cs(field='roster', quote='Every pioneer and musician who could carry a musket went into the ranks.', value={'engaged': 'not_stated'}), ['FP7F2_ENGAGED_PRINTED'])
        self.assertEqual(cs(field='roster', quote='Every pioneer and musician who could carry a musket went into the ranks.', value={'engaged': 'partly'}), [])
        self.assertEqual(cs(field='casualties', quote='went into the ranks', value={'engaged': 'not_stated'}), [])
        self.assertEqual(cs(quote='The men of t!ie Irish Brigade'), ['FP7F2_QUOTE_MARK_SILENT'])
        self.assertEqual(cs(quote='The men of t!ie Irish Brigade', note="the layer prints 't!ie'"), [])


class LiveGroups(unittest.TestCase):
    def hits(self, groups):
        out = []
        for g in groups:
            lines = {}
            with open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8') as f:
                for l in f:
                    o = json.loads(l)
                    if o.get('id'):
                        lines[o['id']] = o
            for o in lines.values():
                for c, _m in Q.line_findings(o, lines=lines):
                    out.append((o['id'], c))
        return out

    def test_no_hit_in_the_seven_groups(self):
        self.assertEqual(self.hits(MINE), [])

    def test_hits_outside_are_only_the_warning_codes(self):
        others = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if os.path.basename(f)[:-6] not in MINE and not os.path.basename(f).startswith('examples')]
        for _id, c in self.hits(others):
            self.assertIn(c, Q.FP7F2_WARNING_CODES, _id)


if __name__ == '__main__':
    unittest.main()
