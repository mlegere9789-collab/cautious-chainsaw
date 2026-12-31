"""Tests of the generator of the infantry fire record (tools/bt/build_infantry_record.py, tools/bt/infantry_fire_extract.py; DEC-INFFIRE-1): the rules of reading, the assembly of windows from events, the tiers, the brigade rule,
and the checked-in file equals its generator. The cases are constructed events: the real record holds no brigade window and no two starts in one stretch, so only these tests exercise those branches.

    python3 -I tests/governance/test_infantry_record.py          (a few seconds, no network, writes nothing)
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools', 'bt'))
import build_infantry_record as B
import infantry_fire_extract as X


def ev(i, cls, role, minute, day=2, unit='u1', report='OR27-1-R001', clock_tier='documented', rule=None, quote=None):
    return {'id': 'IE-%04d' % i, 'unit': unit, 'scope': 'regiment', 'day': day, 'class': cls, 'role': role, 'clock_text': '%s' % minute, 'clock_min': minute, 'clock_rule': rule, 'clock_kind': 'printed', 'clock_tier': clock_tier,
            'clock_basis': 'printed', 'report_id': report, 'author': 'Col. T', 'printed_page': '1', 'part': 1, 'offset': [i, i + 5], 'quote': quote or ('quote %d' % i), 'duration_min': None}


class Assembly(unittest.TestCase):
    def test_start_and_end_make_one_window(self):
        w, left = B.per_report([ev(1, 'opened_fire', 'start', 960), ev(2, 'ceased_fire', 'end', 1080)])
        self.assertEqual(len(w), 1); self.assertEqual(left, []); self.assertEqual((w[0]['start']['clock_min'], w[0]['end']['clock_min']), (960, 1080))

    def test_an_end_that_is_not_after_the_start_closes_nothing(self):
        w, left = B.per_report([ev(1, 'opened_fire', 'start', 960), ev(2, 'ceased_fire', 'end', 960)])
        self.assertEqual(w, []); self.assertEqual(len(left), 1)
        w, left = B.per_report([ev(1, 'ceased_fire', 'end', 900), ev(2, 'opened_fire', 'start', 960)])
        self.assertEqual(w, [], 'an end before the start is no window'); self.assertEqual(len(left), 1)

    def test_a_start_with_no_end_is_left_over_not_a_window(self):
        w, left = B.per_report([ev(1, 'engaged', 'start', 960)])
        self.assertEqual(w, []); self.assertEqual(len(left), 1)

    def test_a_printed_opening_of_fire_outranks_an_engaged_even_at_the_same_clock(self):
        w, _ = B.per_report([ev(1, 'engaged', 'start', 960), ev(2, 'opened_fire', 'start', 960), ev(3, 'ceased_fire', 'end', 1020)])
        self.assertEqual(w[0]['start']['class'], 'opened_fire'); self.assertEqual([a['class'] for a in w[0]['also']], ['engaged'])
        w, _ = B.per_report([ev(1, 'engaged', 'start', 900), ev(2, 'opened_fire', 'start', 960), ev(3, 'ceased_fire', 'end', 1020)])
        self.assertEqual(w[0]['start']['class'], 'opened_fire')
        w, _ = B.per_report([ev(1, 'opened_fire', 'start', 900), ev(2, 'engaged', 'start', 960), ev(3, 'ceased_fire', 'end', 1020)])
        self.assertEqual(w[0]['start']['clock_min'], 900, 'a later "engaged" inside an open stretch does not move a printed start')

    def test_a_start_takes_the_end_of_another_report_when_its_own_has_none(self):
        evs = [ev(1, 'opened_fire', 'start', 960, report='OR27-1-R001'), ev(2, 'fell_back', 'end', 1080, report='OR27-1-R002')]
        out, lefts = B.make_windows(evs)
        self.assertEqual(len(out), 1); self.assertEqual(out[0][3]['end']['report_id'], 'OR27-1-R002'); self.assertEqual(len(lefts), 1)

    def test_two_ends_in_two_reports_make_two_alternatives_not_a_pick(self):
        evs = [ev(1, 'opened_fire', 'start', 960, report='OR27-1-R001'), ev(2, 'fell_back', 'end', 1080, report='OR27-1-R002'), ev(3, 'ceased_fire', 'end', 1100, report='OR27-1-R003')]
        out, _ = B.make_windows(evs)
        self.assertEqual(sorted(w[3]['end']['clock_min'] for w in out), [1080, 1100])

    def test_identical_windows_of_two_reports_are_one_window_with_both_sources(self):
        evs = [ev(1, 'opened_fire', 'start', 960, report='OR27-1-R001'), ev(2, 'ceased_fire', 'end', 1080, report='OR27-1-R001'), ev(3, 'opened_fire', 'start', 960, report='OR27-1-R002'), ev(4, 'ceased_fire', 'end', 1080, report='OR27-1-R002')]
        out, _ = B.make_windows(evs)
        self.assertEqual(len(out), 1); self.assertEqual(len(out[0][3]['more']), 1)

    def test_a_printed_duration_is_an_end(self):
        s = ev(1, 'opened_fire', 'start', 960); d = ev(2, 'continued_for', 'dur', 960, quote='quote 1'); d['duration_min'] = 30
        w, _ = B.per_report([s, d])
        self.assertEqual(len(w), 1); doc = B.window_doc('u1', 'regiment', 2, w[0], 'IW-T', []); self.assertEqual(doc['to_min'] - doc['from_min'], 30); self.assertEqual(doc['end_tier'], 'documented')


class Tiers(unittest.TestCase):
    def test_the_tier_of_a_start_and_an_end(self):
        self.assertEqual(B.start_tier(ev(1, 'opened_fire', 'start', 960)), 'documented')
        self.assertEqual(B.start_tier(ev(1, 'engaged', 'start', 960)), 'inferred')
        self.assertEqual(B.start_tier(ev(1, 'opened_fire', 'start', 960, clock_tier='inferred')), 'inferred')
        self.assertEqual(B.end_tier(ev(1, 'ceased_fire', 'end', 960)), 'documented')
        self.assertEqual(B.end_tier(ev(1, 'ammo_exhausted', 'end', 960)), 'inferred')
        self.assertEqual(B.end_tier(ev(1, 'fell_back', 'end', 960)), 'plausible-procedural')
        self.assertEqual(B.weakest('documented', 'plausible-procedural', 'inferred'), 'plausible-procedural')

    def test_the_window_shows_the_weakest_of_its_parts_and_inferred_at_most_for_a_brigade(self):
        w, _ = B.per_report([ev(1, 'opened_fire', 'start', 960), ev(2, 'ceased_fire', 'end', 1080)])
        self.assertEqual(B.window_doc('u1', 'regiment', 2, w[0], 'IW-A', [])['tier'], 'documented')
        d = B.window_doc('b1', 'brigade', 2, w[0], 'IW-B', ['u1', 'u2']); self.assertEqual(d['tier'], 'inferred'); self.assertEqual(d['units'], ['u1', 'u2'])
        w, _ = B.per_report([ev(1, 'engaged', 'start', 960), ev(2, 'fell_back', 'end', 1080)])
        self.assertEqual(B.window_doc('u1', 'regiment', 2, w[0], 'IW-C', [])['tier'], 'plausible-procedural')

    def test_a_daylight_start_is_never_documented(self):
        s = ev(1, 'opened_fire', 'start', None, rule='civil_dawn', clock_tier='inferred'); s['clock_min'] = None
        w, _ = B.per_report([s, ev(2, 'ceased_fire', 'end', 660)])
        d = B.window_doc('u1', 'regiment', 3, w[0], 'IW-D', []); self.assertEqual(d['from_rule'], 'civil_dawn'); self.assertIsNone(d['from_min']); self.assertEqual(d['start_tier'], 'inferred'); self.assertEqual(d['to_min'], B.base(3) + 660)


class BrigadeRule(unittest.TestCase):
    def test_a_brigade_statement_is_read_for_the_regiments_on_the_field_with_no_window_of_their_own(self):
        by_id = {'a': {'status': 'on_field'}, 'b': {'status': 'on_field'}, 'c': {'status': 'never_on_field'}, 'd': {'status': 'partly_on_field'}}
        self.assertEqual(B.brigade_kids(['a', 'b', 'c', 'd'], by_id, {'b': {2}}, 2), ['a', 'd'])
        self.assertEqual(B.brigade_kids(['a', 'b'], by_id, {'b': {3}}, 2), ['a', 'b'], 'an own window on another day does not take the regiment out')


class Rules(unittest.TestCase):
    def cands(self, text):
        return X.candidates(text)

    def test_a_subject_that_is_the_enemy_is_not_the_unit(self):
        c = self.cands('On July 2, about 4 p. m. the enemy opened fire from their artillery on the left. About 4.30 p. m. we opened fire.')
        self.assertEqual([x['subject'] for x in c if x['cls'] == 'opened_fire'], ['enemy', 'self'])

    def test_the_day_is_the_one_the_report_fixes(self):
        c = self.cands('On July 2 we marched. At 4 p. m. we opened fire. On the morning of the 3d, at 5 a. m. we opened fire.')
        self.assertEqual([x['day'] for x in c if x['cls'] == 'opened_fire'], [2, 3])
        self.assertEqual(X.day_marks('July 10, the regiment'), [], 'only 1 to 4 July are days of the battle read')

    def test_a_clock_of_another_clause_is_not_taken(self):
        c = self.cands('On July 2 we opened fire; at 6 p. m. we marched away.')
        self.assertEqual([x for x in c if x['cls'] == 'opened_fire'], [], 'a clock behind a semicolon is another clause')

    def test_relieved_is_passive_only(self):
        c = self.cands('On July 2 at 7 p. m. we relieved the Fifth Michigan. At 9 p. m. we were relieved.')
        self.assertEqual([x['clock']['text'] for x in c if x['cls'] == 'fell_back'], ['9 p. m.'])

    def test_a_meridian_that_is_not_printed_is_read_from_the_sentence_or_left_unplaced(self):
        self.assertIsNone(X.clocks_in("At 4 o'clock we fired.")[0]['min'])
        self.assertEqual(X.clocks_in("At 4 o'clock in the afternoon we fired.")[0]['min'], 960)

    def test_ordinals_and_regiments(self):
        self.assertEqual(X.parse_ordinal(['One', 'hundred', 'and', 'twenty', '-sixth']), 126); self.assertEqual(X.parse_ordinal(['Twenty', '-fourth']), 24); self.assertIsNone(X.parse_ordinal(['battery']))
        self.assertEqual([(r[2], r[3]) for r in X.find_regiments('the Twenty-fourth Michigan and the 143d Pennsylvania, the Fifth Pennsylvania Reserves')], [(24, 'MI'), (143, 'PA'), (5, 'PA Reserves')])


class SharpshooterAttribution(unittest.TestCase):
    """DEC-RECON-ROSTER-3, rule P0-SHARP: the report of a sharpshooter battalion printed under a regiment's heading (OR27-2-R527) is the battalion's, by signature and commander surname"""
    ROSTER = [{'id': 'bat', 'name': "5th Alabama Battalion (Blackford's sharpshooters)", 'level': 'battalion', 'army': 'CS', 'arm': 'infantry', 'commanders_verified': [{'name': 'Eugene Blackford'}]},
              {'id': 'reg', 'name': '5th Alabama Infantry', 'level': 'regiment', 'army': 'CS', 'arm': 'infantry', 'commanders_verified': [{'name': 'J. M. Hall'}]}]
    R = {'part': 2, 'author': 'Eugene Blackford'}
    SIG = 'EUGENE BLACKFORD, Major Fifth Alabama, Comdg. Battalion of Sharpshooters. Lieut. S. H. Moore'

    def test_signature_and_surname_give_the_battalion(self):
        self.assertEqual(B.sharpshooter_report_unit(self.R, self.SIG, self.ROSTER), 'bat')

    def test_negative_a_report_with_no_such_signature_keeps_the_heading_rule(self):
        self.assertIsNone(B.sharpshooter_report_unit(self.R, 'EUGENE BLACKFORD, Major Fifth Alabama.', self.ROSTER))

    def test_negative_another_surname_or_army_or_two_battalions_gives_nothing(self):
        self.assertIsNone(B.sharpshooter_report_unit(dict(self.R, author='J. M. Hall'), self.SIG, self.ROSTER))
        self.assertIsNone(B.sharpshooter_report_unit(dict(self.R, part=1), self.SIG, self.ROSTER))
        dup = self.ROSTER + [dict(self.ROSTER[0], id='bat2')]
        self.assertIsNone(B.sharpshooter_report_unit(self.R, self.SIG, dup), 'two candidates: the rule does not pick')

    def test_the_real_record_gives_r527_to_the_battalion_not_the_regiment(self):
        import json
        d = json.load(open(B.OUT, encoding='utf-8'))
        g = {x['unit']: x for x in d['gaps']}
        self.assertEqual(g['cs-2c-rodes-blackford']['own_reports'], ['OR27-2-R527'])
        self.assertNotIn('OR27-2-R527', g['cs-2c-rodes-oneal-5al']['own_reports'])
        self.assertEqual(B.ATTRIBUTION_GAPS, {})


class FileEqualsGenerator(unittest.TestCase):
    def test_the_checked_in_record_is_the_build(self):
        self.assertEqual(B.main(['--check']), 0)


if __name__ == '__main__':
    unittest.main(verbosity=1)
