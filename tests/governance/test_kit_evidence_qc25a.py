"""Tests of the QC-25 lane D tools: the OCR figure-token family (tools/bt/kit_ocr_figuretoken.py, the table qc25/FIGURETOKENS.json), the correction helper (tools/bt/kit_figure_fix.py) and the rules
FIGURE_TOKEN_MISREAD, NOTE_FIGURE_MISREAD and CONTEXT_FIGURE_MISREAD (tools/bt/kit_evidence_qc25a.py, hooked in kit_evidence_check.py). The defect fixtures are the lines of the 26 groups as HEAD held them before the
fixes (tests/governance/fixtures/qc25a_defect_lines.json); the population tests read the committed evidence files and the committed table.
Run: python3 -I tests/governance/test_kit_evidence_qc25a.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc25a as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU
import kit_ocr_figuretoken as FT

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc25a_defect_lines.json'), encoding='utf-8'))
L = FX['lines']
TABLE = FT.jload(FT.TABLE_PATH)


def quote_span(o):
    """the span of the text layer that the checker takes for the quote of a line (kit_ocr_figuretoken.line_regions)"""
    src = K.get_source(o['source_id'])
    regs = [r for r in FT.line_regions(o, src) if r['kind'] == 'quote']
    return (regs[0]['start'], regs[0]['end']) if regs else (None, None)


def findings(o):
    s, e = quote_span(o)
    return Q.line_findings(o, None, s, e)


def codes(o):
    return sorted({c for c, _m in findings(o)})


def evidence_lines():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        with open(f, encoding='utf-8') as fh:
            for ln in fh:
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('type') == 'evidence':
                        out.append(o)
    return out


class Finder(unittest.TestCase):
    def sigs(self, t):
        return [(x[2], x[3]) for x in FT.find_figures(t)]

    def test_thousands_hour_and_suffix(self):
        self.assertEqual(self.sigs('about 1,100 men at 6. 30 p. m. on the 2d, 3-inch'), [('1,100', '1,100'), ('6. 30', '6.30'), ('2d', '2'), ('3-inch', '3')])

    def test_a_damaged_word_with_a_digit_is_a_token(self):
        self.assertEqual(self.sigs('the G84 and 1SG3- men, 134,'), [('G84', '84'), ('1SG3', '13'), ('134', '134')])

    def test_a_word_without_a_digit_is_none(self):
        self.assertEqual(self.sigs('the Second Corps and the Sixth Wisconsin'), [])

    def test_a_range_is_one_token(self):
        self.assertEqual(self.sigs('losses of 1861-65 and 2-3 July'), [('1861-65', '1861-65'), ('2-3', '2-3')])

    def test_signature_ignores_the_letters(self):
        self.assertEqual(FT.signature('2d'), '2')
        self.assertEqual(FT.signature('14l8t'), '148')


class Table(unittest.TestCase):
    def test_sources_and_columns(self):
        self.assertEqual(sorted(TABLE['sources']), ['OR27-1', 'OR27-2', 'OR27-3'])
        self.assertEqual(TABLE['columns'][:6], ['line', 'region', 'part', 'leaf', 'printed_page', 'offset'])
        self.assertTrue(TABLE['rows'])

    def test_statuses_are_the_four(self):
        ix = TABLE['columns'].index('status')
        self.assertEqual({r[ix] for r in TABLE['rows']} - set(FT.STATUSES), set())

    def test_every_misread_place_is_listed_with_the_scan_reading(self):
        self.assertTrue(TABLE['misread'])
        for m in TABLE['misread']:
            self.assertEqual(m[7], FT.MISREAD_TEXT)
            self.assertNotEqual(FT.norm_sig(FT.signature(m[5])), FT.norm_sig(m[6]))

    def test_the_text_layer_side_is_the_text_layer(self):
        self.assertEqual(FT.stage_verify(None), 0)

    def test_the_eye_readings_are_recorded(self):
        d = FT.jload(FT.DISP_PATH)
        self.assertTrue(d)
        self.assertTrue(all(v[0] in ('L', 'E', 'X', 'U') for v in d.values()))


class Rules(unittest.TestCase):
    def test_registered(self):
        for c in ('FIGURE_TOKEN_MISREAD', 'NOTE_FIGURE_MISREAD'):
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')
        self.assertIn('CONTEXT_FIGURE_MISREAD', dict(K.WARNINGS))
        self.assertEqual(RU.level('CONTEXT_FIGURE_MISREAD'), 'warning')

    def test_the_lines_before_the_fixes_are_found(self):
        for lid, want in FX['expect'].items():
            self.assertEqual(codes(L[lid]), want, lid)

    def test_the_controls_are_not_found(self):
        for lid in FX['controls']:
            self.assertEqual(codes(L[lid]), [], lid)

    def test_a_waiver_excuses_the_error_with_a_reason(self):
        lid = 'us-11c:0045'
        o = copy.deepcopy(L[lid])
        self.assertIn('FIGURE_TOKEN_MISREAD', codes(o))
        o['waive_rules'] = {'FIGURE_TOKEN_MISREAD': 'The anchor names the regiment of the row; the scan prints 27th Pennsylvania where the text layer prints 37th.'}
        errs, waived = RU.resolve(o, findings(o))
        self.assertFalse([e for e in errs if e[0] == 'FIGURE_TOKEN_MISREAD'])

    def test_a_cut_anchor_is_not_found(self):
        o = copy.deepcopy(L['cs-anderson:0166'])
        self.assertIn('FIGURE_TOKEN_MISREAD', codes(o))
        a = o['anchor'][0]
        i = a['text'].index('1803')
        o['anchor'][0] = {'text': a['text'][i + 4:].lstrip(' .'), 'offset': a['offset'] + i + 6}
        self.assertNotIn('FIGURE_TOKEN_MISREAD', codes(o))

    def test_a_note_that_cites_the_layers_figure(self):
        o = copy.deepcopy(L['us-3c-1d:0083'])          # the anchor holds '368' (the scan prints 268, OR27-1 p. 511)
        o['note'] = "Higgins's report prints 368 men at the start of the day."
        self.assertIn('NOTE_FIGURE_MISREAD', codes(o))
        o['note'] = "Higgins's report prints 268 men at the start of the day (the text layer prints 368)."
        self.assertNotIn('NOTE_FIGURE_MISREAD', codes(o))

    def test_a_note_of_one_digit_is_not_read(self):
        o = copy.deepcopy(L['us-3c-1d:0083'])
        o['note'] = "The report prints 2 men."
        self.assertNotIn('NOTE_FIGURE_MISREAD', codes(o))

    def test_the_context_is_a_warning_not_an_error(self):
        self.assertEqual(RU.level('CONTEXT_FIGURE_MISREAD'), 'warning')
        self.assertEqual(codes(L['us-1c:0546']), ['CONTEXT_FIGURE_MISREAD'])


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        bad = []
        srcs = {}
        for o in evidence_lines():
            if o.get('source_id') not in ('OR27-1', 'OR27-2', 'OR27-3'):
                continue
            f = [x for x in findings(o) if RU.level(x[0]) == 'error']
            if f:
                w = o.get('waive_rules') or {}
                f = [x for x in f if x[0] not in w]
            if f:
                bad.append((o['id'], f[0][0]))
        self.assertEqual(bad, [])

    def test_a_corrected_line_names_the_scan_reading(self):
        n = 0
        for o in evidence_lines():
            ir = o.get('image_read')
            if isinstance(ir, dict) and o['id'].split(':')[0] in ('cs-rodes',) and o['id'] == 'cs-rodes:0211':
                self.assertEqual(ir['changes'], [{'ocr': '1803,', 'printed': '1863,'}])
                self.assertIn('1863', o['quote'])
                n += 1
        self.assertEqual(n, 1)


class Fix(unittest.TestCase):
    def test_put_reading_keeps_the_letters_and_marks(self):
        import kit_figure_fix as X
        self.assertEqual(X.put_reading('3d', '2'), '2d')
        self.assertEqual(X.put_reading('3,500', '2,500'), '2,500')
        self.assertEqual(X.put_reading('2(1', '=2d'), '2d')

    def test_a_correction_is_a_digit_change_and_nothing_else(self):
        import kit_figure_fix as X
        import tempfile
        o = copy.deepcopy(L['us-1c:0733'])
        rows = [r for r in FT.jload(os.path.join(FT.WORK, 'linerows.json')) if r['id'] == 'us-1c:0733' and r['layer'] == '30'] if os.path.exists(os.path.join(FT.WORK, 'linerows.json')) else []
        if not rows:
            self.skipTest('the working rows of the lane are not under tmp/')
        new, rec, path, err = X.correct_line(o, {rows[0]['off']: '20'}, tempfile.mkdtemp())
        self.assertIsNone(err)
        self.assertEqual(new['image_read']['changes'], [{'ocr': '30', 'printed': '20'}])
        self.assertEqual(rec['verdict'], 'corrected')


if __name__ == '__main__':
    unittest.main()
