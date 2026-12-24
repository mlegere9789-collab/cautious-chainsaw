"""Tests of the FP7 fix lane F1 rules of the kit evidence checker (tools/bt/kit_evidence_fp2f1.py, hooked in kit_evidence_check.py): families that the second readers of FP7 confirmed in us-1c, us-2c-2d3d,
us-3c-1d, us-art-corps, us-art-reserve-horse and us-cav. The defect fixtures are lines as origin/main-2hmypf (de641a7e) held them before the fixes (tests/governance/fixtures/fp2f1_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2f1.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2f1 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2f1_defect_lines.json'), encoding='utf-8'))
MINE = ('us-1c', 'us-2c-2d3d', 'us-3c-1d', 'us-art-corps', 'us-art-reserve-horse', 'us-cav')
CTX = dict(FX['context'])
for _c, _ls in FX['lines'].items():
    for _l in _ls:
        CTX[_l['id']] = _l


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(Q.line_findings(line, lines=CTX)), '%s %s' % (code, line['id']))

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        pool = [l for ls in FX['lines'].values() for l in ls]
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in pool), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2F1_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': "start the fighting 'on the morning of the 2d'"}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'Hunt (and the state volumes)'}), [])

    def test_unit_cases(self):
        base = {'type': 'evidence', 'id': 'us-x:0001', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}}

        def cs(lines=None, **kw):
            return codes(Q.line_findings(dict(base, **kw), lines=lines))
        # the quotation that no source prints
        self.assertEqual(cs(note="(its own report or Birney's start the fighting 'on the morning of the 2d')"), ['FP2F1_FALSE_SENTENCE'])
        self.assertEqual(cs(note="Birney: 'On the morning of July 2, about 9 o'clock' the Third Brigade rejoined"), [])
        # a derived sum that names the state volumes while every derived_from line is Hunt's
        a = {'type': 'evidence', 'id': 'g:1', 'basis': 'report_text', 'report_id': 'OR27-1-R028'}
        b = {'type': 'evidence', 'id': 'g:2', 'basis': 'state_volume', 'source_id': 'ME-GB-1898'}
        self.assertEqual(cs(lines={'g:1': a, 'g:2': b}, basis='derived', derived_from=['g:1'], note='the state volumes give six'), ['FP2F1_FALSE_SENTENCE'])
        self.assertEqual(cs(lines={'g:1': a, 'g:2': b}, basis='derived', derived_from=['g:1', 'g:2'], note='the state volumes give six'), [])
        # conflict letters: the line's own letter, and a letter whose line carries another figure
        s1 = {'type': 'evidence', 'id': 'g:1', 'conflict': {'key': 'k', 'alt': 'A'}, 'value': {'total': 1647}, 'quote': 'row'}
        s2 = {'type': 'evidence', 'id': 'g:2', 'conflict': {'key': 'k', 'alt': 'B'}, 'value': {'total': 1600}, 'quote': 'over 1,600'}
        L = {'g:1': s1, 'g:2': s2}
        self.assertEqual(cs(lines=L, conflict={'key': 'k', 'alt': 'C'}, note='Carried against Gibbon\'s "over 1,600" (alternative A).'), ['FP2F1_ALT_LETTER'])
        self.assertEqual(cs(lines=L, conflict={'key': 'k', 'alt': 'C'}, note='Carried against Gibbon\'s "over 1,600" (alternative B).'), [])
        self.assertEqual(cs(lines=L, conflict={'key': 'k', 'alt': 'B'}, note="Carried against Harrow's statement (alternative B)."), ['FP2F1_ALT_LETTER'])
        # a row sibling that read the layer's word on the scan
        sib = {'type': 'evidence', 'id': 'g:3', 'source_id': 'OR27-1', 'offset': 5, 'quote': 'x', 'note': 'The text layer prints "Hof mann." where the scan prints "Hofmann."'}
        self.assertEqual(cs(lines={'g:3': sib}, offset=5, quote='Col. J. William Hof mann.'), ['FP2F1_SIBLING_ROW_SILENT'])
        self.assertEqual(cs(lines={'g:3': sib}, offset=5, quote='Col. J. William Hof mann.', note='The layer prints Hof mann here.'), [])
        self.assertEqual(cs(lines={'g:3': sib}, offset=6, quote='Col. J. William Hof mann.'), [])
        self.assertEqual(cs(lines={'g:3': sib}, offset=5, quote='Col. J. William Hofmann.', quote_mode='ocr_corrected'), [])
        # the footnote mark printed as X
        self.assertEqual(cs(quote='Second Brigade.X Col. Pennock Huey.'), ['FP2F1_MARK_AS_X_SILENT'])
        self.assertEqual(cs(quote='Second Brigade.X Col. Pennock Huey.', note='the layer prints the mark as X'), [])
        # Battery K, Fourth U. S.: the heading names it, the passage does not
        k = dict(report_id='OR27-1-R186', tier='documented', quote='I had 9 horses killed', anchor=[{'text': 'Seeley was severely wounded,', 'offset': 1}])
        self.assertEqual(cs(**k), ['FP2F1_TIER_HEADING_ONLY'])
        self.assertEqual(cs(**dict(k, tier='inferred')), [])
        self.assertEqual(cs(**dict(k, quote='Battery K, Fourth U. S. Artillery, lost 9 horses')), [])

    def test_the_note_readings_of_the_lane_hold_their_crops(self):
        rec = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'digit-scan-record.json'), encoding='utf-8'))['note_readings']
        mine = {k: v for k, v in rec.items() if k.startswith('fp7f1-')}
        self.assertGreater(len(mine), 10)
        for k, v in mine.items():
            p = os.path.join(ROOT, v['crop_file'])
            self.assertTrue(os.path.isfile(p), k)
            self.assertEqual(K.sha256_file(p), v['crop_sha256'], k)
            self.assertTrue(v['lines'] and v['dpi'] >= 300, k)


class LiveGroups(unittest.TestCase):
    def hits(self, groups):
        out = []
        for g in groups:
            p = os.path.join(K.EV, g + '.jsonl')
            lines = {}
            objs = []
            for l in open(p, encoding='utf-8'):
                if not l.strip():
                    continue
                o = json.loads(l)
                objs.append(o)
                if o.get('id'):
                    lines[o['id']] = o
            for o in objs:
                for c, _m in Q.line_findings(o, lines=lines):
                    out.append((o['id'], c))
        return out

    def test_no_hit_in_the_six_groups(self):
        self.assertEqual(self.hits(MINE), [])

    def test_hits_outside_are_only_the_warning_codes(self):
        others = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if os.path.basename(f)[:-6] not in MINE and not os.path.basename(f).startswith('examples')]
        for _id, c in self.hits(others):
            self.assertIn(c, Q.FP2F1_WARNING_CODES, _id)


if __name__ == '__main__':
    unittest.main()
