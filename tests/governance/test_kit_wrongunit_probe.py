"""Tests of the wrong-unit probe (tools/bt/kit_wrongunit_probe.py): its recall on the inscription of the 57th New York that stood under the 54th, and the state of the evidence after the withdrawal.
Run: python3 -I tests/governance/test_kit_wrongunit_probe.py"""
import gzip, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_gap_search as G1
import kit_wrongunit_probe as W

FX = os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'wrongunit_54ny_57ny.json')


def fixture():
    with open(FX, encoding='utf-8') as f:
        return [tuple(x) for x in json.load(f)['lines']]


class Recall(unittest.TestCase):
    def test_samefig_pairs_the_54th_and_57th_strength_lines(self):
        hits = W.samefig(fixture(), G1.all_units())
        self.assertTrue(any({h[0], h[1]} == {'us-11c:0175', 'us-2c-1d:0470'} for h in hits), hits)

    def test_frame_flags_both_lines_filed_under_the_54th(self):
        try:
            K.get_source('NY-GB-1900')
        except Exception:
            self.skipTest('NY-GB-1900 text not held')
        units = G1.all_units()
        hits = W.frame(fixture(), units, lambda u: __import__('kit_gap_search2').unit_spec(u, units), {})
        ids = {h[0] for h in hits}
        self.assertTrue({'us-11c:0175', 'us-11c:0203'} <= ids, hits)      # the 57th's own line (us-2c-1d:0470) is a hit too: the caption is damaged and prints no number, so it is read


class State(unittest.TestCase):
    def test_no_line_of_the_54th_new_york_carries_the_57th_inscription(self):
        for g in ('us-11c', 'us-2c-1d'):
            with open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8') as f:
                for raw in f:
                    o = json.loads(raw)
                    if o.get('type') == 'evidence' and o.get('offset') == 1197744:
                        self.assertEqual(o['unit_id'], 'us-2c-1d-zook-57ny', o['id'])

    def test_the_54th_strength_pair_is_a_stamped_gap(self):
        gap = None
        with open(os.path.join(K.EV, 'us-11c.jsonl'), encoding='utf-8') as f:
            for raw in f:
                o = json.loads(raw)
                if o.get('type') == 'gap' and o.get('field') == 'strength' and 'us-11c-1d-gilsa-54ny' in (o.get('unit_ids') or []):
                    gap = o
        self.assertIsNotNone(gap)
        self.assertEqual(gap['result'], 'not_found')
        self.assertIn('recall', gap['scope'])
        with gzip.open(os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz'), 'rt', encoding='utf-8') as f:
            P = json.load(f)['precision']
        self.assertIn(gap['id'], P['gaps'])
        self.assertEqual(P['gaps'][gap['id']]['sig'], gap['scope']['precision']['sig'])


if __name__ == '__main__':
    unittest.main()
