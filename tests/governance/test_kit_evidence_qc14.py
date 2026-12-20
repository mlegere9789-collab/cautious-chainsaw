"""Tests of the QC-14 mechanical rules of the kit evidence checker (tools/bt/kit_evidence_qc14.py, hooked in kit_evidence_check.py):
NAME_SHAPE, NAME_GIVEN_PRINTED, ROLE_AIDE_PRINTED, TEXT_FRAGMENT, DAY_SENTENCE_FALSE, GAP_NOTE_PROCESS.
The defect fixtures are the lines of the QC-14 sample as the bulk edit b65fdb72 left them (tests/governance/fixtures/qc14_defect_lines.json: copies of the lines, so the tests do not depend on the
data that the repair has since changed). The tests that read a source text (DAY_SENTENCE_FALSE) are skipped where the held text is not on disk.
Run: python3 -I tests/governance/test_kit_evidence_qc14.py"""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc14 as Q
import kit_evidence_lib as K

FIX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc14_defect_lines.json'), encoding='utf-8'))
L, SRC, GROUPS = FIX['lines'], FIX['sources'], FIX['groups']


def codes(o, anchors=None, src=None, start=None, end=None):
    return sorted({c for c, _m in Q.line_findings(o, None, anchors if anchors is not None else o.get('anchor'), src, start, end)})


def person(name, quote, role=None, field='officer', anchors=None):
    v = {'name': name, 'rank': 'Lieutenant', 'order': 1}
    if role:
        v['role'] = role
    return {'type': 'evidence', 'id': 't:0001', 'unit_id': 'u', 'field': field, 'value': v, 'quote': quote, 'anchor': anchors or []}


class NameShape(unittest.TestCase):
    def test_sampled_names_are_flagged(self):
        for i in GROUPS['name_shape']:
            self.assertIn('NAME_SHAPE', codes(L[i]), i)

    def test_printed_names_are_clean(self):
        for n in ('J. C. Fraser', 'Chambliss', 'J. R. Chambliss, Jr.', 'MacConnell', 'P. Regis de Trobriand', 'Henry K. Burgwyn'):
            self.assertNotIn('NAME_SHAPE', codes(person(n, 'Capt. ' + n + '.')), n)

    def test_each_defect_has_its_own_message(self):
        msgs = {i: ' '.join(m for c, m in Q.name_shape_findings(L[i])) for i in GROUPS['name_shape']}
        self.assertIn('lower case', msgs['cs-art-1c:0016'])
        self.assertIn('comma', msgs['cs-cav:0068'])
        self.assertIn('rank or unit word', msgs['us-art-corps:0271'])

    def test_a_group_is_not_a_man(self):
        o = person('Seven field officers of the brigade', 'There were 7 field officers', field='officer')
        self.assertEqual(Q.name_shape_findings(o), [])


class GivenPrinted(unittest.TestCase):
    def test_sampled_cutbacks_are_flagged(self):
        for i in GROUPS['name_given']:
            self.assertIn('NAME_GIVEN_PRINTED', codes(L[i]), i)

    def test_the_printed_form_is_clean(self):
        for i, name in (('us-1c:0022', 'Henry Baxter'), ('us-2c-1d:0296', 'William McClelland'), ('us-3c-1d:0014', 'P. Regis de Trobriand'), ('cs-rodes:0036', 'Benjamin Robinson')):
            o = copy.deepcopy(L[i]); o['value']['name'] = name
            self.assertNotIn('NAME_GIVEN_PRINTED', codes(o), i)

    def test_surname_alone_when_the_text_prints_no_given_name(self):
        self.assertEqual(Q.given_printed_findings(person('Burgwyn', 'Colonel Burgwyn killed and Lieutenant-Colonel Lane severely wounded')), [])

    def test_another_man_of_the_name_is_not_this_one(self):
        o = person('Chapman Biddle', '121st Pennsylvania: Maj. Alexander Biddle. Col. Chapman Biddle.')
        self.assertEqual(Q.given_printed_findings(o), [])

    def test_initials_printed_and_dropped(self):
        o = person('Roath', 'Captain E. D. Roath commanded the regiment')
        self.assertIn('NAME_GIVEN_PRINTED', codes(o))
        o['value']['name'] = 'E. D. Roath'
        self.assertEqual(Q.given_printed_findings(o), [])

    def test_ocr_damaged_given_name_counts_as_printed(self):
        o = person('Ames', 'Brig. Gen. Adelbeet Ames.')
        self.assertIn('NAME_GIVEN_PRINTED', codes(o))
        o['value']['name'] = 'Adelbert Ames'
        self.assertEqual(Q.given_printed_findings(o), [])


class AidePrinted(unittest.TestCase):
    def test_sampled_downgrades_are_flagged(self):
        for i in GROUPS['aide']:
            self.assertIn('ROLE_AIDE_PRINTED', codes(L[i]), i)

    def test_role_aide_is_clean(self):
        for i in GROUPS['aide']:
            o = copy.deepcopy(L[i]); o['value']['role'] = 'aide'
            self.assertNotIn('ROLE_AIDE_PRINTED', codes(o), i)

    def test_the_man_before_the_aides_is_not_one(self):
        q = 'Lieutenant [John E.] Parsons, acting assistant adjutant-general, and Lieutenants Dalgliesh and Walters, aides-de-camp.'
        self.assertEqual(Q.aide_findings(person('John E. Parsons', q, role='staff')), [])
        self.assertNotEqual(Q.aide_findings(person('Dalgliesh', q, role='staff')), [])

    def test_ocr_join_of_the_phrase(self):
        q = 'Lieuts. George W. Hooker and G. G. Benedict, aidesde-camp; Lieutenant Clark, provost-marshal'
        self.assertNotEqual(Q.aide_findings(person('G. G. Benedict', q, role='staff')), [])
        self.assertEqual(Q.aide_findings(person('Clark', q, role='staff')), [])


class Fragment(unittest.TestCase):
    def test_sampled_fragments_are_flagged(self):
        for i in GROUPS['fragment']:
            self.assertIn('TEXT_FRAGMENT', codes(L[i]), i)

    def test_whole_sentences_are_clean(self):
        for t in ('wounded while exercising the command', 'Third Division, Cavalry Corps (from the 29th)', 'the report says that the guns were turned in',
                  'the book does not say when the clothing had been turned in', 'Printed under Massachusetts.', 'Two batteries under one commander'):
            o = person('X Y', 'q'); o['value']['detail'] = t
            self.assertEqual(Q.fragment_findings(o), [], t)

    def test_each_cut_is_named(self):
        for t, why in (('Third Division ( )', 'empty brackets'), ('by the evening ; the day is not stated', 'space before'), ('Printed under Minnesota..', 'doubled'),
                       ('Doubleday, 14 December 1863 (p.', 'never closed'), ('the report heads the engagement , the day', 'space before'), ('prints 838; 174" (853).', 'quotation'),
                       ('it gives no footnote on the engagement', 'pronoun'), ('he later relinquished it, being unwell and of the', 'connecting')):
            o = person('X Y', 'q'); o['value']['detail'] = t
            msgs = ' '.join(m for _c, m in Q.fragment_findings(o))
            self.assertIn(why, msgs, t)


def _src(i):
    o = L[i]
    sid = o['source_id']
    try:
        s = K.get_source(sid, {sid: SRC[sid]} if SRC.get(sid) else None)
        hit = [h for h in s.locate(o['quote']) if h['start'] == o['offset']]
        if not hit:
            return None
        return s, o['offset'], hit[0]['end']
    except Exception:
        return None


class DaySentence(unittest.TestCase):
    def test_named_elsewhere_that_is_false(self):
        for i in ('us-1c:0241', 'cs-cav:0203', 'us-2c-1d:0380', 'us-2c-2d3d:0161', 'us-3c-1d:0399', 'us-5c:0249'):
            r = _src(i)
            if r is None:
                self.skipTest('source text not on disk: ' + i)
            self.assertIn('DAY_SENTENCE_FALSE', codes(L[i], None, *r), i)

    def test_span_sentence_with_the_day_printed_near(self):
        r = _src('us-12c:0240')
        if r is None:
            self.skipTest('source text not on disk')
        self.assertIn('DAY_SENTENCE_FALSE', codes(L['us-12c:0240'], None, *r))

    def test_template_without_a_place_is_flagged_without_a_source(self):
        o = person('X Y', 'q')
        o['note'] = 'The quoted passage and its anchors give no day; 2 July 1863 is named elsewhere in the same report, outside the quoted sentence.'
        self.assertIn('DAY_SENTENCE_FALSE', ' '.join(c for c, _m in Q.day_sentence_findings(o, _FakeSrc(), 10, 20)))

    def test_a_printed_day_with_its_place_is_clean(self):
        r = _src('us-3c-2d:0145')
        if r is None:
            self.skipTest('source text not on disk')
        o = copy.deepcopy(L['us-3c-2d:0145'])
        o['note'] = 'The quoted passage and its anchors give no day; 2 July 1863 (307 characters after the quotation: "rising sun of that fateful 2d of July") and 3 July 1863 (59 characters before the quotation: "On JuLY 3D, SUPPORTED") are printed in the same report.'
        self.assertEqual(Q.day_sentence_findings(o, *r), [])

    def test_month_edge_is_not_a_printed_day(self):
        r = _src('us-3c-1d:0399')
        if r is None:
            self.skipTest('source text not on disk')
        o = copy.deepcopy(L['us-3c-1d:0399'])
        o['note'] = 'The quoted passage and its anchors give no day; 9 January 1899 (p. 30: "x") is printed in the same report.'
        self.assertNotEqual(Q.day_sentence_findings(o, *r), [])


class _FakeSrc:
    raw = ' '.join(['nothing'] * 400)

    def record_at(self, off):
        return 'R', 0, len(self.raw)


class GapNote(unittest.TestCase):
    def test_sampled_tails_are_flagged(self):
        for i in GROUPS['gap']:
            o = L[i]
            if 'Searched in all held texts' in o.get('note', ''):
                self.assertTrue(Q.gap_findings(o), i)

    def test_the_sources_searched_are_clean(self):
        o = {'type': 'gap', 'id': 't:0001', 'note': 'Held texts searched in full for the names of the unit within 220 characters of a word of the field: 20 passages (12 of them with no figure or statement word near the unit). 40 further passages name only the brigade or division of the unit, not the unit.'}
        self.assertEqual(Q.gap_findings(o), [])
        for bad in ('20 remain unread.', 'Searched in all held texts (2143 files)', 'kept on disk', 'a regex over the library', 'the passages are unread'):
            self.assertTrue(Q.gap_findings(dict(o, note=o['note'] + ' ' + bad)), bad)


if __name__ == '__main__':
    unittest.main()
