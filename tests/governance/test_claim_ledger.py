"""Tests for tools/bt/build_claim_ledger.py. Run: python3 tests/governance/test_claim_ledger.py"""
import copy, json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools', 'bt'))
import build_claim_ledger as B

_LED = {}

def ledger():
    if 'l' not in _LED:
        with open(B.OUT, encoding='utf-8') as f:      # red until the builder has written the file
            _LED['l'] = json.load(f)
    return _LED['l']

class Ledger(unittest.TestCase):
    def test_file_exists_with_tables(self):
        l = ledger()
        for k in ('meta', 'claims', 'claim_support', 'conflicts'):
            self.assertIn(k, l)
        self.assertGreater(len(l['claims']), 0)

    def test_every_row_has_the_fields(self):
        for r in ledger()['claims']:
            for k in ('claim_id', 'datum_id', 'text', 'tier', 'source_id', 'span', 'status', 'kind', 'independence_group', 'as_of'):
                self.assertIn(k, r, r['claim_id'])
            self.assertEqual(r['status'], 'span' if r['span'] else 'no-span')
            if not r['span']:
                self.assertTrue(r['no_span_reason'], r['claim_id'])

    def test_counts_are_honest(self):
        l = ledger(); m = l['meta']
        self.assertEqual(m['claims'], len(l['claims']))
        self.assertEqual(m['no_span'], sum(1 for r in l['claims'] if r['span'] is None))
        self.assertEqual(m['with_span'] + m['no_span'], m['claims'])
        self.assertEqual(len({r['claim_id'] for r in l['claims']}), len(l['claims']))

    def test_every_span_refinds_its_quote(self):
        self.assertEqual(B.verify(ledger()), [])

    def test_planted_wrong_offset_fails(self):
        l = copy.deepcopy(ledger())
        r = next(r for r in l['claims'] if r['span'])
        s = next(x for x in l['claim_support'] if x['claim_id'] == r['claim_id'] and x['fragment'] == 0); s['offset'] += 1
        self.assertTrue(any(c == r['claim_id'] for c, _ in B.verify(l, only={r['claim_id']})))

    def test_planted_wrong_quote_fails(self):
        l = copy.deepcopy(ledger())
        r = next(r for r in l['claims'] if r['span'])
        s = next(x for x in l['claim_support'] if x['claim_id'] == r['claim_id'] and x['fragment'] == 0); s['quote'] += ' zzqx'
        self.assertTrue(any(c == r['claim_id'] for c, _ in B.verify(l, only={r['claim_id']})))

    def test_status_span_disagreement_fails(self):
        l = copy.deepcopy(ledger())
        r = next(r for r in l['claims'] if r['span'])
        r['status'] = 'no-span'
        self.assertTrue(B.verify(l, only={r['claim_id']}))

class Builder(unittest.TestCase):
    def test_idempotent(self):
        a = B.dump(B.build()); b = B.dump(B.build())
        self.assertEqual(a, b)
        self.assertEqual(a, open(B.OUT, encoding='utf-8').read())

    def test_check_mode_clean(self):
        self.assertEqual(B.main(['--check']), 0)

if __name__ == '__main__':
    unittest.main()
