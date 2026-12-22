"""Tests of the QC-25 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc25c.py, hooked in kit_evidence_check.py): REPORT_RETURN_NO_KEY, TIER_SIBLING_QUOTE, ASSUMED_COMMAND_UNPRINTED,
and the held-volume figure tokens (qc25/FIGURETOKENS-HELD.json). The defect fixtures are the lines as HEAD held them before the part B fixes (tests/governance/fixtures/qc25c_defect_lines.json: 24 defect lines and
11 controls); the population tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc25c.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc25c as Q
import kit_evidence_rules as RU
import kit_ocr_figuretoken_held as H

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc25c_defect_lines.json'), encoding='utf-8'))
L = FX['lines']
RETURN = ('us-5c:0192', 'us-6c:0164', 'us-art-corps:0197', 'us-art-corps:0203', 'us-art-corps:0204', 'us-art-corps:0213', 'us-art-reserve-horse:0125', 'us-art-reserve-horse:0126', 'us-cav:0195', 'us-2c-2d3d:0450', 'us-2c-2d3d:0530')
RETURN_CTRL = ('us-art-reserve-horse:0134', 'us-2c-1d:0232', 'us-11c:0206', 'us-5c:0199', 'us-5c:0198')
ASSUMED = ('cs-anderson:0161', 'cs-heth:0140', 'cs-pickett:0056', 'us-art-corps:0257', 'cs-heth:0136')
ASSUMED_CTRL = ('us-12c:0097', 'cs-hood:0132', 'us-3c-1d:0070', 'us-2c-2d3d:0213', 'us-2c-1d:0065', 'cs-johnson:0143')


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
                    lines[o['id']] = o
        out[os.path.basename(f)[:-6]] = lines
    return out


def codes(o, lines=None):
    return [c for c, _m in Q.line_findings(o, lines)]


class ReportReturnNoKey(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in RETURN:
            self.assertIn('REPORT_RETURN_NO_KEY', codes(L[i]), i)

    def test_controls_are_no_hit(self):
        for i in RETURN_CTRL:
            self.assertNotIn('REPORT_RETURN_NO_KEY', codes(L[i]), i)

    def test_key_distinct_basis_supersession_declare_it(self):
        o = copy.deepcopy(L['us-5c:0192'])
        self.assertEqual(codes(o), ['REPORT_RETURN_NO_KEY'])
        k = copy.deepcopy(o)
        k['conflict'] = {'key': 'us-5c-1d-tilton|casualties|loss-at-gettysburg', 'alt': 'B'}
        self.assertEqual(codes(k), [])
        d = copy.deepcopy(o)
        d['distinct_basis'] = 'the report counts the second day only and the return the four days of the battle'
        self.assertEqual(codes(d), [])
        s = copy.deepcopy(o)
        s['supersedes'] = 'us-5c:0110'
        self.assertEqual(codes(s), [])

    def test_a_return_row_is_not_read(self):
        o = copy.deepcopy(L['us-5c:0192'])
        o['basis'] = 'casualty_return'
        self.assertEqual(codes(o), [])

    def test_computed_total_of_the_kinds(self):
        o = copy.deepcopy(L['us-art-corps:0203'])                  # 2 killed + 10 wounded = 12 against the return's 13
        self.assertEqual(Q.own_total(o['value']), 12)
        self.assertEqual(Q.return_figure(' 13 (2 killed, 10 wounded, 1 missing)'), 13)
        self.assertEqual(Q.return_figure(' 1 killed, 5 wounded and 1 missing, 7 in all (OR27-1-R013 p. 181)'), 7)
        self.assertEqual(Q.return_figure(' 6 killed, 1 officer and 13 men wounded (14), 3 missing'), 23)
        self.assertEqual(Q.return_figure(' 1 + 7 killed, 4 + 59 wounded, 2 + 65 missing (138)'), 138)

    def test_the_same_figure_is_no_hit(self):
        o = copy.deepcopy(L['us-art-corps:0203'])
        o['note'] = "Captain Smith's report; the return gives the same 12 (2 killed, 10 wounded)."
        self.assertEqual(codes(o), [])

    def test_a_waiver_excuses_it(self):
        o = copy.deepcopy(L['us-art-corps:0203'])
        o['waive_rules'] = {'REPORT_RETURN_NO_KEY': 'the return counts another quantity'}
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertEqual([c for c, _m in errs if c == 'REPORT_RETURN_NO_KEY'], [])


class TierSiblingQuote(unittest.TestCase):
    def lines(self):
        return {i: L[i] for i in ('cs-anderson:0024', 'cs-anderson:0025')}

    def test_snapshot_pair(self):
        ls = self.lines()
        self.assertEqual(codes(ls['cs-anderson:0025'], ls), ['TIER_SIBLING_QUOTE'])
        self.assertEqual(codes(ls['cs-anderson:0024'], ls), [])

    def test_documented_like_its_sibling_is_no_hit(self):
        ls = self.lines()
        ls['cs-anderson:0025'] = dict(ls['cs-anderson:0025'], tier='documented')
        self.assertEqual(codes(ls['cs-anderson:0025'], ls), [])

    def test_another_day_or_a_roster_line_is_no_hit(self):
        for a, b in (('cs-johnson:0033', 'cs-johnson:0034'), ('cs-pender:0016', 'cs-pender:0015'), ('cs-mclaws:0025', 'cs-mclaws:0026')):
            ls = {a: L[a], b: L[b]}
            self.assertEqual(codes(L[b], ls), [], b)
            self.assertEqual(codes(L[a], ls), [], a)

    def test_without_the_file_nothing_is_read(self):
        self.assertEqual(codes(L['cs-anderson:0025']), [])


class AssumedCommandUnprinted(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in ASSUMED:
            self.assertEqual(codes(L[i]), ['ASSUMED_COMMAND_UNPRINTED'], i)

    def test_controls_are_no_hit(self):
        for i in ASSUMED_CTRL:
            self.assertEqual(codes(L[i]), [], i)

    def test_event_other_is_no_hit(self):
        for i in ASSUMED:
            o = copy.deepcopy(L[i])
            o['value']['change']['event'] = 'other'
            self.assertEqual(codes(o), [], i)

    def test_an_undated_succession_is_not_read(self):
        o = copy.deepcopy(L['cs-heth:0140'])
        o['value']['change']['date'] = None
        o['tier'] = 'inferred'
        self.assertEqual(codes(o), [])

    def test_the_assuming_in_an_anchor_counts(self):
        o = copy.deepcopy(L['cs-anderson:0161'])
        o['anchor'] = [{'text': 'the command devolved upon Colonel Walker', 'offset': 1}]
        self.assertEqual(codes(o), [])


class Population(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = groups()

    def test_no_unwaived_hit_in_the_26_groups(self):
        bad = []
        for g, lines in self.g.items():
            for lid, o in lines.items():
                w = o.get('waive_rules') or {}
                for c, _m in Q.line_findings(o, lines):
                    if c not in w:
                        bad.append((lid, c))
        self.assertEqual(bad, [])

    def test_every_waiver_of_the_rules_is_reasoned(self):
        for g, lines in self.g.items():
            for lid, o in lines.items():
                for c, r in (o.get('waive_rules') or {}).items():
                    if c in Q.CODES:
                        self.assertGreater(len(r), 30, lid)

    def test_codes_are_rule_codes(self):
        for c in Q.CODES:
            self.assertIn(c, RU.RULE_CODES)

    def test_fixed_lines_carry_what_the_rules_read(self):
        lines = {}
        for g, ls in self.g.items():
            lines.update(ls)
        self.assertEqual(lines['cs-anderson:0025']['tier'], 'documented')
        for i in ('us-art-corps:0203', 'us-art-corps:0204', 'us-art-corps:0213', 'us-art-reserve-horse:0125', 'us-art-reserve-horse:0126', 'us-6c:0164'):
            self.assertTrue(lines[i].get('distinct_basis') or lines[i].get('conflict'), i)
        for i in ('us-5c:0192', 'us-5c:0200', 'us-cav:0195'):
            self.assertTrue(lines[i].get('conflict'), i)



class HeldVolumes(unittest.TestCase):
    RAW = 'It had 1,285 men and Kice led them.'

    def table(self, tmp, kind='misread'):
        d = {'misread': [], 'names_misread': []}
        d[kind] = [['TEST-SRC', self.RAW.find('1,285'), '1,285', '1,235', 12, 11]] if kind == 'misread' else [['TEST-SRC', self.RAW.find('Kice'), 'Kice', 'Rice', 12, 11]]
        p = os.path.join(tmp, 'held.json')
        json.dump(d, open(p, 'w'))
        return p

    def line(self, quote, **kw):
        o = {'type': 'evidence', 'id': 'x:0001', 'source_id': 'TEST-SRC', 'field': 'strength', 'offset': self.RAW.find('had'), 'quote': quote}
        o.update(kw)
        return o

    def test_a_quote_that_holds_the_layers_figure_hits(self):
        import tempfile
        raw = 'It had 1,285 men and Kice led them.'
        with tempfile.TemporaryDirectory() as tmp:
            p = self.table(tmp)
            self.assertEqual([c for c, _m in Q.held_findings(self.line('had 1,285 men'), raw, p)], ['FIGURE_TOKEN_MISREAD'])
            self.assertEqual([c for c, _m in Q.held_findings(self.line('had 1,235 men'), raw, p)], [])             # the quote prints the page's figure
            self.assertEqual([c for c, _m in Q.held_findings(self.line('had', anchor=[{'text': 'It had 1,285 men', 'offset': 0}]), raw, p)], ['FIGURE_TOKEN_MISREAD'])
            self.assertEqual([c for c, _m in Q.held_findings(self.line('had', as_of_basis=[{'day': '1863-07-02', 'offset': 0, 'text': 'It had 1,285 men', 'context': {'offset': 0, 'text': 'It had 1,285 men'}}]), raw, p)], ['FIGURE_TOKEN_MISREAD'])
            self.assertEqual([c for c, _m in Q.held_findings(dict(self.line('x'), source_id='OTHER'), raw, p)], [])
            self.assertEqual(Q.held_findings(self.line('had 1,285 men', quote_mode='image_row'), raw, p), [])

    def test_a_name_letter(self):
        import tempfile
        raw = 'It had 1,285 men and Kice led them.'
        with tempfile.TemporaryDirectory() as tmp:
            p = self.table(tmp, 'names_misread')
            o = self.line('men and Kice led', offset=raw.find('men'))
            self.assertEqual([c for c, _m in Q.held_findings(o, raw, p)], ['NAME_TOKEN_MISREAD_HELD'])
            self.assertEqual(Q.held_findings(dict(o, quote='men and Rice led'), raw, p), [])

    def test_no_table_no_finding(self):
        self.assertEqual(Q.held_findings(self.line('had 1,285 men'), 'It had 1,285 men', '/nonexistent/held.json'), [])

    def test_page_model_follows_the_printed_numbers(self):
        n = 60
        d = {'n': n, 'head': [[('%d' % (k - 5)) if k > 8 else 'CONTENTS'] for k in range(1, n + 1)], 'tail': [[] for _ in range(n)]}
        segs = H.page_model(d)
        self.assertTrue(segs and segs[0][2] == 5)
        self.assertEqual(H.printed_of_leaf(segs, 30), 25)
        self.assertEqual(H.leaf_of_printed(segs, 25), [30])

    def test_inventory_lists_the_held_volumes(self):
        inv = json.load(open(H.INV_PATH, encoding='utf-8'))
        self.assertGreater(inv['totals']['pdfs_with_lines'], 60)
        for sid in ('ME-GB-1898', 'NJ-FINAL-1891', 'MN-1ST-1916', 'PA-GB-1914-v2', 'MI-GB-1889', 'OH-DED-1887', 'NY-GB-1900-v2'):
            self.assertIn(sid, inv['sources'], sid)


if __name__ == '__main__':
    unittest.main()
