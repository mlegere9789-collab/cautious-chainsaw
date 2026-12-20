"""The item-field gaps (arms, dress, flags) of the Union groups us-12c, us-1c, us-6c, us-3c-1d, us-3c-2d and us-art-reserve-horse carry the precision record of the search over the corpus that holds the 11 texts added to the library later."""
import glob, gzip, json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EVD = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
REC = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz')
GROUPS = ('us-12c', 'us-1c', 'us-6c', 'us-3c-1d', 'us-3c-2d', 'us-art-reserve-horse')


def load(g):
    with open(os.path.join(EVD, g + '.jsonl'), encoding='utf-8') as f:
        return [json.loads(x) for x in f if x.strip()]


class ItemGaps(unittest.TestCase):
    def test_every_not_found_gap_carries_a_precision_record_and_none_the_first_index_claim(self):
        for g in GROUPS:
            for o in load(g):
                if o.get('type') == 'gap' and o.get('result') == 'not_found':
                    self.assertIsInstance((o.get('scope') or {}).get('precision'), dict, o['id'])
                    self.assertNotIn('2143 files', o.get('note') or '', o['id'])

    def test_the_corpus_of_the_item_gaps_is_listed_in_the_record(self):
        with gzip.open(REC, 'rt', encoding='utf-8') as f:
            P = json.load(f)['precision']
        known = {(P.get('corpus') or {}).get('id')} | set(P.get('corpora') or {})
        for g in GROUPS:
            for o in load(g):
                if o.get('type') == 'gap' and isinstance((o.get('scope') or {}).get('precision'), dict):
                    self.assertIn(o['scope']['precision']['index'], known, o['id'])
        later = [o['scope']['precision']['index'] for g in GROUPS for o in load(g) if o.get('type') == 'gap' and o.get('id', '').split(':')[1] in ('0249', '0260', '0362')]
        self.assertTrue(later and all(x == '6772fbdf3452' for x in later))

    def test_a_dress_star_gap_lists_no_unit_with_a_dress_line(self):
        for g in GROUPS:
            L = load(g)
            have = {d['unit_id'] for d in L if d.get('type') == 'evidence' and d.get('field') == 'dress'}
            for o in L:
                if o.get('type') == 'gap' and o.get('kit_field') == '*':
                    self.assertFalse([u for u in (o.get('unit_ids') or [o.get('unit_id')]) if u in have], o['id'])


if __name__ == '__main__':
    unittest.main()
