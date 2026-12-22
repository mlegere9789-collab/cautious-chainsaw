"""Tests for tools/bt/tl_cite_text.py: a citation for any held text (not only OR27) with raw-text offsets that the merge rule's quote check
(merge_timeline_verification.check_quote) re-reads. Run: python3 -I tests/governance/test_tl_cite_text.py"""
import hashlib, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools', 'bt'))
import merge_timeline_verification as M
import tl_cite_text as T

TEXT = ("PREFACE line one.\n\nAt 3 o'clock on the morning of the 2d, under orders from General Long-\nstreet, I moved as rapidly as possible toward\n"
        "Gettysburg, and arrived there shortly before noon.\n\nAnother paragraph with the same words: shortly before noon (twice).\n")


class CiteText(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.p = os.path.join(self.d, 'src.txt')
        with open(self.p, 'w', encoding='utf-8', newline='') as f:
            f.write(TEXT)

    def recheck(self, c):
        old = M.ROOT; M.ROOT = self.d      # the merge rule resolves source_file against its ROOT; the test file lives in a temp root
        try:
            return M.check_quote(c, {}, {'hits': 0, 'misses': 0})
        finally:
            M.ROOT = old

    def cite(self, *a, **k):
        return T.cite_text(self.p, *a, key='c1', source_id='BL-3', work='W', printed_page='1', page_basis='test', root=self.d, **k)

    def test_offsets_are_raw_and_quote_is_rechecked_by_the_merge_rule(self):
        c = self.cite("under orders from General Longstreet, I moved as rapidly as possible")
        raw = TEXT[c['text_offset']:c['text_offset_end']]
        self.assertTrue(raw.startswith('under orders') and raw.endswith('as possible'), raw)      # offsets are in the raw file text
        self.assertTrue(c['quote'].startswith('under orders from General Longstreet'), c['quote'])   # the line-end hyphen is joined
        ok, why = self.recheck(c)
        self.assertTrue(ok, why)
        self.assertEqual(c['sha256'], hashlib.sha256(TEXT.encode()).hexdigest())
        self.assertEqual(c['source_id'], 'BL-3')

    def test_case_and_whitespace_tolerant_search(self):
        c = self.cite("AT 3 O'CLOCK on   the morning of the 2d")
        self.assertTrue(c['quote'].startswith("At 3 o'clock on the morning"))
        self.assertTrue(self.recheck(c)[0])

    def test_two_hits_without_pick_is_refused(self):
        with self.assertRaises(ValueError):
            self.cite("shortly before noon")

    def test_pick_chooses_the_nth_hit(self):
        a = self.cite("shortly before noon", pick=0)
        b = self.cite("shortly before noon", pick=1)
        self.assertLess(a['text_offset'], b['text_offset'])

    def test_no_hit_is_refused_never_invented(self):
        with self.assertRaises(ValueError):
            self.cite("Longstreet left camp at 3 o'clock")

    def test_pieces_join_with_ellipsis_and_each_is_found(self):
        c = self.cite(["At 3 o'clock on the morning of the 2d", "arrived there shortly before noon"])
        self.assertIn(' ... ', c['quote'])
        self.assertTrue(self.recheck(c)[0])

    def test_pieces_out_of_order_are_refused(self):
        with self.assertRaises(ValueError):
            self.cite(["arrived there shortly before noon", "At 3 o'clock on the morning of the 2d"])

    def test_curly_quotes_in_the_text_match_straight_in_the_query(self):
        with open(self.p, 'w', encoding='utf-8', newline='') as f:
            f.write("He said \u201cthe stars were shining\u201d and Lee\u2019s tent was near.")
        c = self.cite("\"the stars were shining\" and Lee's tent")
        self.assertTrue(self.recheck(c)[0])

    def test_source_file_is_stored_relative_to_root(self):
        c = self.cite("shortly before noon", pick=0)
        self.assertEqual(c['source_file'], 'src.txt')


if __name__ == '__main__':
    unittest.main()
