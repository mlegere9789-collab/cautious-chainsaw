"""Tests of the QC-18 mechanical rules of the kit evidence checker (tools/bt/kit_evidence_qc18b.py, hooked in kit_evidence_check.py):
NOTE_TRUNCATED, NOTE_DAY1_ARRIVAL, SUPERSEDE_UNDERIVED, NOTE_FIGURE_OCR.
The defect fixtures are the lines as the kit held them at the QC-18 snapshot 779546d9 (tests/governance/fixtures/qc18b_defect_lines.json).
The population tests read the committed evidence files: the four rules have no hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc18b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc18b as Q

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc18b_defect_lines.json'), encoding='utf-8'))


def codes(o):
    return sorted({c for c, _m in Q.line_findings(o)})


class NoteTruncated(unittest.TestCase):
    def test_snapshot_lines(self):
        self.assertIn('NOTE_TRUNCATED', codes(L['us-3c-1d:0153']))
        self.assertIn('NOTE_TRUNCATED', codes(L['us-3c-1d:0164']))
        self.assertIn('NOTE_TRUNCATED', codes(L['us-2c-2d3d:0287']))        # value.note ends at the initial 'John P.'

    def test_complete_notes_are_not_flagged(self):
        o = {'type': 'evidence', 'id': 'x:0001', 'note': 'The list of officers killed of the return (OR27-1-R013 p. 188, by state and regiment). The quote prints the regiment.'}
        self.assertEqual(codes(o), [])
        o['note'] = 'The list of officers killed of the return (OR27-1-R013 p. The quote prints the regiment and stops'
        self.assertIn('NOTE_TRUNCATED', codes(o))
        o['note'] = 'A sentence that is long enough to be judged and that has no closing mark at its end'
        self.assertIn('NOTE_TRUNCATED', codes(o))


class Day1Arrival(unittest.TestCase):
    def test_snapshot_lines(self):
        # QC 19 (DEC-QC19-HEADING): the two snapshot lines are rows of the return, dated by its heading; the rule reads the lines that are not rows of a table or return
        self.assertNotIn('NOTE_DAY1_ARRIVAL', codes(L['us-3c-1d:0089']))
        self.assertNotIn('NOTE_DAY1_ARRIVAL', codes(L['us-2c-2d3d:0109']))
        for k in ('us-3c-1d:0089', 'us-2c-2d3d:0109'):
            o = copy.deepcopy(L[k])
            o['basis'] = 'casualty_list'
            self.assertIn('NOTE_DAY1_ARRIVAL', codes(o))

    def test_narrowed_line_is_not_flagged(self):
        o = copy.deepcopy(L['us-2c-2d3d:0109'])
        o['as_of'] = '1863-07-02/1863-07-04'
        self.assertNotIn('NOTE_DAY1_ARRIVAL', codes(o))
        o = {'type': 'evidence', 'id': 'x:0001', 'as_of': '1863-07-01', 'note': 'The 19th Indiana fought on 1 July in the Iron Brigade.'}
        self.assertEqual(codes(o), [])


class SupersedeUnderived(unittest.TestCase):
    def test_snapshot_pairs(self):
        for s, t in (('cs-hood:0136', 'cs-hood:0016'), ('cs-pender:0124', 'cs-pender:0009')):
            found = Q.supersede_underived([(s, L[s]), (t, L[t])])
            self.assertIn(s, found, s)
            o = copy.deepcopy(L[s])
            o['derived_from'] = [t]
            self.assertEqual(Q.supersede_underived([(s, o), (t, L[t])]), {})

    def test_a_printed_name_is_not_flagged(self):
        t = {'type': 'evidence', 'id': 'g:0001', 'field': 'commander', 'tier': 'documented', 'value': {'name': 'A. B. Smith'}, 'quote': 'Col. A. B. Smith.'}
        s = {'type': 'evidence', 'id': 'g:0002', 'field': 'commander', 'tier': 'inferred', 'supersedes': 'g:0001', 'value': {'name': 'A. B. Smith'}, 'quote': 'Colonel A. B. Smith was wounded'}
        self.assertEqual(Q.supersede_underived([('g:0001', t), ('g:0002', s)]), {})


class FigureOcr(unittest.TestCase):
    def test_ocr_token_as_a_figure(self):
        a = {'type': 'evidence', 'id': 'g:0001', 'source_id': 'S', 'offset': 1000, 'image_read': {'changes': [{'ocr': '164', 'printed': '154'}]}}
        b = {'type': 'evidence', 'id': 'g:0002', 'source_id': 'S', 'offset': 2000, 'note': "Egan's report has 164 for the regiment."}
        self.assertIn('g:0002', Q.figure_ocr_findings([('g:0001', a), ('g:0002', b)]))
        b['note'] = "Egan's report prints 154 (the text layer prints 164)."
        self.assertEqual(Q.figure_ocr_findings([('g:0001', a), ('g:0002', b)]), {})


class Population(unittest.TestCase):
    def test_no_hit_in_the_26_groups(self):
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            lines = []
            for ln in open(f, encoding='utf-8'):
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('type') == 'evidence':
                        lines.append((o['id'], o))
            for lid, o in lines:
                w = o.get('waive_rules') or {}
                hits = [c for c, _m in Q.line_findings(o) if c not in w]
                self.assertEqual(hits, [], lid)
            for fn in (Q.supersede_underived, Q.figure_ocr_findings):
                self.assertEqual(fn(lines), {}, os.path.basename(f))


if __name__ == '__main__':
    unittest.main()
