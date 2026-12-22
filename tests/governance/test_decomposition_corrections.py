"""Tests for the correction files of the timeline decompositions (GOVERNANCE/timeline_decomposition_corrections/*.jsonl, 2026-12-20).

A decomposition file belongs to the lane that wrote it and is never rewritten by another lane; a later check of one element (a page that could be read again, a quotation cut anew)
is appended as a correction record that names the row, may replace citations by key, append searches and change the listed fields of the listed elements, and nothing else.
Run: python3 -I tests/governance/test_decomposition_corrections.py"""
import copy, json, os, sys, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import merge_timeline_verification as M

BASE = {'id': 'T9-001', 'decomposition_v': 1, 'lane': 'x', 'seed_spans': True, 'seed_not_claimed': [],
        'citations': [{'key': 'a', 'source_id': 'S1', 'quote': 'one', 'text_offset': 1, 'text_offset_end': 4, 'source_file': 'f1'}, {'key': 'b', 'source_id': 'S2', 'quote': 'two'}],
        'elements': [{'n': 1, 'facet': 'time', 'seed_span': 'Jul 1', 'claim': 'c1', 'tier': 'documented', 'support': 'supported', 'citations': ['a'], 'note': 'old note'},
                     {'n': 2, 'facet': 'place', 'seed_span': 'Hill', 'claim': 'c2', 'tier': 'documented', 'support': 'conflict', 'citations': ['a', 'b'], 'search': [0]}],
        'searched': [{'what': 'w', 'where': 'x', 'pattern': 'p', 'hits': 0, 'result': 'no hit'}]}


def fix(**kw):
    return dict({'id': 'T9-001', 'correction_v': 1, 'date': '2026-12-20', 'reason': 'the page can be read again'}, **kw)


class Apply(unittest.TestCase):
    def test_a_note_is_replaced_and_nothing_else_moves(self):
        base = copy.deepcopy(BASE)
        out = M.apply_decomposition_correction(base, fix(element_updates=[{'n': 1, 'note': 'new note'}]))
        self.assertEqual(out['elements'][0]['note'], 'new note')
        self.assertEqual(out['elements'][0]['claim'], 'c1')
        self.assertEqual(out['elements'][1], BASE['elements'][1])
        self.assertEqual(out['citations'], BASE['citations'])
        self.assertEqual(base, BASE, 'the base record is not changed in place')

    def test_a_citation_is_replaced_by_its_key_and_a_new_key_is_appended(self):
        c = {'key': 'a', 'source_id': 'S1', 'quote': 'one', 'text_offset': 7, 'text_offset_end': 10, 'source_file': 'f1'}
        d = {'key': 'z', 'source_id': 'S3', 'quote': 'three'}
        out = M.apply_decomposition_correction(copy.deepcopy(BASE), fix(citations=[c, d]))
        self.assertEqual([x['key'] for x in out['citations']], ['a', 'b', 'z'])
        self.assertEqual(out['citations'][0]['text_offset'], 7)

    def test_searches_are_appended_and_an_element_may_point_at_them(self):
        s = {'what': 'w2', 'where': 'y', 'pattern': 'q', 'hits': 0, 'result': 'no hit'}
        out = M.apply_decomposition_correction(copy.deepcopy(BASE), fix(searched_append=[s], element_updates=[{'n': 2, 'search': [0, 1]}]))
        self.assertEqual(len(out['searched']), 2)
        self.assertEqual(out['elements'][1]['search'], [0, 1])

    def test_the_support_of_an_element_can_be_changed_only_by_naming_it(self):
        out = M.apply_decomposition_correction(copy.deepcopy(BASE), fix(element_updates=[{'n': 2, 'support': 'supported'}]))
        self.assertEqual(out['elements'][1]['support'], 'supported')
        self.assertEqual(out['elements'][0]['support'], 'supported')


class Refused(unittest.TestCase):
    def refused(self, f, base=None):
        with self.assertRaises(ValueError):
            M.apply_decomposition_correction(copy.deepcopy(base or BASE), f)

    def test_an_element_that_does_not_exist(self):
        self.refused(fix(element_updates=[{'n': 9, 'note': 'x'}]))

    def test_the_seed_cut_cannot_change(self):
        self.refused(fix(element_updates=[{'n': 1, 'seed_span': 'other'}]))
        self.refused(fix(element_updates=[{'n': 1, 'n_new': 3, 'facet': 'unit'}]))

    def test_an_unknown_field(self):
        self.refused(fix(element_updates=[{'n': 1, 'colour': 'red'}]))

    def test_a_correction_without_a_reason_or_a_date(self):
        f = fix(element_updates=[{'n': 1, 'note': 'x'}]); f.pop('reason')
        self.refused(f)
        f = fix(element_updates=[{'n': 1, 'note': 'x'}]); f.pop('date')
        self.refused(f)

    def test_a_correction_that_changes_nothing(self):
        self.refused(fix())

    def test_the_same_element_twice_in_one_record(self):
        self.refused(fix(element_updates=[{'n': 1, 'note': 'x'}, {'n': 1, 'note': 'y'}]))

    def test_an_element_that_points_at_a_citation_the_record_does_not_hold(self):
        self.refused(fix(element_updates=[{'n': 1, 'citations': ['a', 'nope']}]))

    def test_an_element_that_points_at_a_search_that_does_not_exist(self):
        self.refused(fix(element_updates=[{'n': 2, 'search': [3]}]))


class OnDisk(unittest.TestCase):
    def test_every_correction_on_disk_applies_to_a_decomposition_that_exists(self):
        dec = M.load_decompositions()
        fixes = M.load_decomposition_corrections()
        for r in fixes:
            self.assertIn(r['id'], dec, 'a correction for a row without a decomposition: %s' % r['id'])
            M.apply_decomposition_correction(dec[r['id']], r)

    def test_the_build_reads_the_corrections(self):
        dec = M.load_decompositions()
        fixed = M.corrected_decompositions()
        self.assertEqual(set(dec), set(fixed))
        touched = {r['id'] for r in M.load_decomposition_corrections()}
        for i in dec:
            if i not in touched:
                self.assertEqual(dec[i], fixed[i], 'a row with no correction is unchanged: %s' % i)


if __name__ == '__main__':
    unittest.main()
