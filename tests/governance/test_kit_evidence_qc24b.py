"""Tests of the QC-24 part B tools: the OCR day-token family (tools/bt/kit_ocr_daytoken.py, the table qc24/DAYTOKENS.json) and the rules NOTE_DAYTOKEN_MISREAD, SUPPORT_DAYTOKEN_MISREAD and CONTEXT_DAYTOKEN_MISREAD
(tools/bt/kit_evidence_qc24b.py, hooked in kit_evidence_check.py). The defect fixtures are the 15 lines of the second reader's family 1 as the kit held them before the fixes
(tests/governance/fixtures/qc24b_defect_lines.json); the population tests read the committed evidence files and the committed table.
Run: python3 -I tests/governance/test_kit_evidence_qc24b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc24b as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU
import kit_ocr_daytoken as DT

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc24b_defect_lines.json'), encoding='utf-8'))
TABLE = DT.jload(DT.TABLE_PATH)


def codes(o):
    return [c for c, _m in Q.line_findings(o)]


def groups():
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
    def keys(self, t):
        return [x[3] for x in DT.find_tokens(t)]

    def test_month_list_and_ordinal_and_hour(self):
        self.assertEqual(self.keys('the actions of July 2 and 3, and the pursuit'), ['M:jul:2,3'])
        self.assertEqual(self.keys('on the 3d instant, at 6. 30 p. m. the'), ['O:3', 'H:6:30:p'])

    def test_days_above_31_are_tokens(self):
        self.assertEqual(self.keys('June 38, 1863'), ['M:jun:38'])
        self.assertEqual(self.keys('On the 38th, we resumed'), ['O:38'])

    def test_unit_numbers_are_no_day(self):
        self.assertEqual(self.keys('the 3d Brigade, Second Corps, and the 2d New York'), [])

    def test_damaged_month_word(self):
        self.assertEqual(self.keys('Angust 7, 1882'), ['M:aug:7'])


class Table(unittest.TestCase):
    def test_every_leaf_of_the_three_volumes_is_read(self):
        self.assertEqual(sorted(TABLE['sources']), ['1', '2', '3'])
        parts = {r[0] for r in TABLE['rows']}
        self.assertEqual(parts, {1, 2, 3})
        self.assertEqual(TABLE['unresolved'], 0)

    def test_the_family_probe_token_is_in_the_table(self):
        rows = [r for r in TABLE['rows'] if r[0] == 1 and r[1] == 406 and r[6] == 'July 3']
        self.assertTrue(rows)
        self.assertEqual(rows[0][7], 'July 2')
        self.assertIn(rows[0][8], DT.MISREAD)

    def test_layer_side_is_the_text_layer(self):
        texts = {k: DT.text_of(str(k)) for k in (1, 2, 3)}
        import random, re
        rnd = random.Random(7)
        rows = [r for r in TABLE['rows'] if r[4] is not None and r[3] is not None]
        for r in rnd.sample(rows, 300):
            seg = re.sub(r'\s+', ' ', texts[r[0]][r[3]:r[3] + r[4]]).strip()
            self.assertEqual(seg, r[6], r)

    def test_corrected_text_keeps_offsets(self):
        t = DT.text_of('1')[:2000000]
        c = DT.corrected_text(1, t)
        self.assertEqual(len(c), len(t))
        r = [x for x in TABLE['rows'] if x[0] == 1 and x[1] == 406 and x[6] == 'July 3'][0]
        self.assertEqual(' '.join(c[r[3]:r[3] + r[4]].split()), 'July 2')

    def test_statuses_are_declared(self):
        self.assertTrue({r[8] for r in TABLE['rows']} <= set(DT.STATUSES))


class NoteRule(unittest.TestCase):
    def test_pre_fix_notes_of_the_fifth_new_hampshire(self):
        for i in ('us-2c-1d:0151', 'us-2c-1d:0310'):
            self.assertIn('NOTE_DAYTOKEN_MISREAD', codes(L[i]), i)

    def test_a_sentence_that_names_the_misprint_is_no_citation(self):
        o = copy.deepcopy(L['us-2c-1d:0151'])
        o['note'] = o['note'].replace("prints 'The regiment went into action, July 3,", "prints 'The regiment went into action, July 2,")
        self.assertNotIn('NOTE_DAYTOKEN_MISREAD', codes(o))
        o = copy.deepcopy(L['us-2c-1d:0151'])
        o['note'] = "Major Cross's report (OR27-1-R079 p. 383) prints \"went into action, July 3\" (the OCR prints \"July 3\"; the scan reads \"July 2\")."
        self.assertNotIn('NOTE_DAYTOKEN_MISREAD', codes(o))

    def test_a_token_that_the_scan_confirms_is_no_hit(self):
        o = copy.deepcopy(L['us-2c-1d:0151'])
        o['note'] = "Cross (OR27-1-R079 p. 383) prints 'On the morning of the 3d instant, the regiment occupied the same ground'."
        self.assertNotIn('NOTE_DAYTOKEN_MISREAD', codes(o))


class SupportRule(unittest.TestCase):
    ANCHOR_HITS = ('us-2c-2d3d:0221', 'us-2c-2d3d:0306', 'us-11c:0100', 'us-12c:0166', 'us-2c-1d:0089', 'us-2c-1d:0130', 'us-2c-1d:0298', 'us-art-corps:0246')

    def test_pre_fix_anchors(self):
        for i in self.ANCHOR_HITS:
            self.assertIn('SUPPORT_DAYTOKEN_MISREAD', codes(L[i]), i)

    def test_contexts_are_warnings_not_errors(self):
        for i in ('us-1c:0546', 'us-1c:0547'):
            c = codes(L[i])
            self.assertIn('CONTEXT_DAYTOKEN_MISREAD', c)
            self.assertNotIn('SUPPORT_DAYTOKEN_MISREAD', c)
        self.assertEqual(RU.level('CONTEXT_DAYTOKEN_MISREAD'), 'warning')

    def test_a_corrected_quote_holds_no_misread(self):
        live = [o for o in groups() if o['id'] == 'us-2c-2d3d:0201'][0]
        self.assertIn('image_read', live)
        self.assertNotIn('SUPPORT_DAYTOKEN_MISREAD', codes(live))
        self.assertIn('SUPPORT_DAYTOKEN_MISREAD', codes(L['us-2c-2d3d:0201']))


class Registered(unittest.TestCase):
    def test_codes(self):
        for c in ('NOTE_DAYTOKEN_MISREAD', 'SUPPORT_DAYTOKEN_MISREAD'):
            self.assertIn(c, RU.RULE_CODES)
            self.assertIn(c, dict(K.ERRORS))
        self.assertIn('CONTEXT_DAYTOKEN_MISREAD', RU.RULE_CODES)
        self.assertIn('CONTEXT_DAYTOKEN_MISREAD', dict(K.WARNINGS))


class Population(unittest.TestCase):
    def test_no_unwaived_error_in_the_26_groups(self):
        bad = []
        for o in groups():
            good, _b = RU.waivers(o)
            for c, m in Q.line_findings(o):
                if RU.level(c) == 'error' and c not in good:
                    bad.append((o['id'], c, m[:120]))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
