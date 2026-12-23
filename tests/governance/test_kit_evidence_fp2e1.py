"""Tests of the FP6 fix lane E1 rules of the kit evidence checker (tools/bt/kit_evidence_fp2e1.py, hooked in kit_evidence_check.py): families that the second readers of FP6 confirmed in us-1c, us-2c-2d3d, us-art-corps,
us-cav, us-art-reserve-horse and us-11c. The defect fixtures are lines as origin/main-2hmypf (c024faa3) held them before the fixes (tests/governance/fixtures/fp2e1_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2e1.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2e1 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2e1_defect_lines.json'), encoding='utf-8'))
MINE = ('us-1c', 'us-2c-2d3d', 'us-art-corps', 'us-cav', 'us-art-reserve-horse', 'us-11c')


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(Q.line_findings(line)), '%s %s' % (code, line['id']))

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for line in FX['false_sentences']:
            self.assertIn('FP2E1_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_each_layer_word_of_the_table_is_read_in_a_unit_case(self):
        base = {'type': 'evidence', 'id': 'us-x:0001', 'quote': 'x', 'note': 'x', 'value': {}}
        for w, s in Q.LAYER_WORDS:
            hit = codes(Q.line_findings(dict(base, quote='a %s b' % w)))
            self.assertEqual(hit, ['FP2E1_LAYER_WORD_SILENT'], w)
            self.assertEqual(codes(Q.line_findings(dict(base, quote='a %s b' % w, note='The OCR reads "%s"; the scan reads "%s".' % (w, s)))), [], w)
            self.assertEqual(codes(Q.line_findings(dict(base, quote='a %s b' % s, quote_mode='ocr_corrected'))), [], w)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2E1_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'the only figures the record gives for this battery in the campaign.'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'CoL'}), [])

    def test_unit_cases(self):
        base = {'type': 'evidence', 'id': 'us-x:0001', 'quote': 'x', 'note': 'x', 'value': {}}

        def cs(**kw):
            return codes(Q.line_findings(dict(base, **kw)))
        # a word of another word is no hit; the corrected quote is no hit
        self.assertEqual(cs(quote="Knap's Independent Pennsylvania"), [])
        self.assertEqual(cs(quote="nap's Independent Pennsylvania"), ['FP2E1_LAYER_WORD_SILENT'])
        self.assertEqual(cs(quote='Lieut. Col. Smith'), [])
        # the template sentence of the order table
        self.assertEqual(cs(note='this line dates the change from the report.', value={'change': {'event': 'wounded', 'date': None}}), ['FP2E1_FALSE_SENTENCE'])
        self.assertEqual(cs(note='this line dates the change from the report.', value={'change': {'event': 'wounded', 'date': '1863-07-02'}}), [])
        self.assertEqual(cs(note='as_of keeps the span of the battle.', as_of='1863-07-02'), ['FP2E1_FALSE_SENTENCE'])
        self.assertEqual(cs(note='as_of keeps the span of the battle.', as_of='1863-07-01/1863-07-03'), [])
        # the 69th Pennsylvania's figures stand on the row of the 69th only
        s69 = "the figures were read from the scan (the OCR text prints the 69th Pennsylvania's present as 328; the scan reads 329)"
        self.assertEqual(cs(quote='Seventy-first', note=s69), ['FP2E1_FALSE_SENTENCE'])
        self.assertEqual(cs(quote='Sixty -ninth,', note=s69), [])
        # a note reading must be in the record and list the line
        self.assertEqual(cs(note='see note reading fp6e1-nonexistent-key'), ['FP2E1_NOTE_READING_KEY'])
        # Hunt's p. 235 guns lines: a day read from a later anchor is no documented day
        hunt = dict(report_id='OR27-1-R028', tier='documented', printed_page=235, offset=776690, anchor=[{'text': 'The batteries of the Second Corps were posted on the morning of the 2d', 'offset': 780948}])
        self.assertEqual(cs(**hunt), ['FP2E1_HUNT_DAY_AFTER'])
        self.assertEqual(cs(**dict(hunt, tier='inferred')), [])
        self.assertEqual(cs(**dict(hunt, anchor=[{'text': 'July 2, during the morning', 'offset': 768731}] + hunt['anchor'])), [])

    def test_the_note_readings_of_the_lane_hold_their_crops(self):
        rec = json.load(open(Q.SCAN_RECORD, encoding='utf-8'))['note_readings']
        mine = {k: v for k, v in rec.items() if k.startswith('fp6e1-')}
        self.assertGreater(len(mine), 40)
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
            for l in open(p, encoding='utf-8'):
                if '"type":"evidence"' not in l[:24] and '"type": "evidence"' not in l[:24]:
                    continue
                o = json.loads(l)
                for c, _m in Q.line_findings(o):
                    out.append((o['id'], c))
        return out

    def test_no_hit_in_the_six_groups(self):
        self.assertEqual(self.hits(MINE), [])

    def test_hits_outside_are_only_the_warning_codes(self):
        others = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if os.path.basename(f)[:-6] not in MINE and not os.path.basename(f).startswith('examples')]
        for _id, c in self.hits(others):
            self.assertIn(c, Q.FP2E1_WARNING_CODES, _id)


if __name__ == '__main__':
    unittest.main()
