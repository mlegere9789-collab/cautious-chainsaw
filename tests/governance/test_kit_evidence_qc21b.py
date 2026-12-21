"""Tests of the QC-21 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc21b.py, hooked in kit_evidence_check.py): BADGE_DAY_CHOICE, CONFLICT_PERIOD_KEY, DOC_YEAR_UNPRINTED, DOC_RANK_OUTSIDE,
and of the day probe (tools/bt/kit_day_probe.py: day words, sequence, heading, regression recall).
The defect fixtures are the lines as the kit held them at the QC-21 snapshot d688adf8 (tests/governance/fixtures/qc21b_defect_lines.json); the probe fixture is the 86 lines that readers found in QC-19, QC-20 and QC-21
(tests/governance/fixtures/day_probe_fixture.json, 44 of them named by readers). The population tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc21b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc21b as Q
import kit_day_probe as P

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc21b_defect_lines.json'), encoding='utf-8'))


def groups():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        lines = []
        with open(f, encoding='utf-8') as fh:
            for ln in fh:
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('type') == 'evidence':
                        lines.append((o['id'], o))
        out[os.path.basename(f)[:-6]] = lines
    return out


def codes(o):
    return [c for c, _m in Q.line_findings(o)]


class BadgeDayChoice(unittest.TestCase):
    def test_snapshot_lines(self):
        self.assertEqual(set(codes(L['us-1c:0425'])), {'BADGE_DAY_CHOICE'})
        self.assertEqual(set(codes(L['us-3c-1d:0445'])), {'BADGE_DAY_CHOICE'})

    def test_declared_line_is_not_a_hit(self):
        self.assertEqual(codes(L['us-1c:0414']), [])

    def test_declared_sentence_added_is_not_a_hit(self):
        o = copy.deepcopy(L['us-1c:0425'])
        o['note'] += ' as_of is 1 July 1863, the day the First Corps fought: a declared choice of the day on which the derived state is stated, not a day any source gives for the badge.'
        self.assertEqual(codes(o), [])

    def test_first_corps_on_two_july_is_a_hit(self):
        o = copy.deepcopy(L['us-1c:0414'])
        o['as_of'] = '1863-07-02'
        self.assertEqual(codes(o), ['BADGE_DAY_CHOICE'])

    def test_other_group_on_one_july_is_a_hit(self):
        o = copy.deepcopy(L['us-3c-1d:0445'])
        o['note'] += ' a declared choice of the day on which the derived state is stated'
        o['as_of'] = '1863-07-01'
        self.assertEqual(codes(o), ['BADGE_DAY_CHOICE'])

    def test_other_lines_are_not_read(self):
        o = copy.deepcopy(L['us-1c:0425'])
        o['kit_field'] = 'weapon'
        self.assertEqual(codes(o), [])
        self.assertEqual(codes(dict(L['us-1c:0425'], basis='regimental_history')), [])


class ConflictPeriodKey(unittest.TestCase):
    def test_guild_row_in_battle_set(self):
        lines = [('cs-cav:0118', L['cs-cav:0118']), ('cs-cav:0142', L['cs-cav:0142'])]
        got = Q.conflict_period_findings(lines)
        self.assertEqual(sorted(got), ['cs-cav:0142'])

    def test_row_without_key_is_not_a_hit(self):
        o = copy.deepcopy(L['cs-cav:0142'])
        del o['conflict']
        self.assertEqual(Q.conflict_period_findings([('cs-cav:0142', o)]), {})

    def test_row_of_the_battle_is_not_a_hit(self):
        self.assertEqual(Q.conflict_period_findings([('cs-cav:0118', L['cs-cav:0118'])]), {})

    def test_campaign_key_is_not_read(self):
        o = copy.deepcopy(L['cs-cav:0142'])
        o['conflict'] = {'key': 'cs-3c|casualties|loss-in-the-campaign', 'alt': 'C'}
        self.assertEqual(Q.conflict_period_findings([('x', o)]), {})


class DocYear(unittest.TestCase):
    def test_snapshot_line(self):
        self.assertEqual(codes(L['us-3c-1d:0235']), ['DOC_YEAR_UNPRINTED'])

    def test_inferred_is_not_a_hit(self):
        self.assertEqual(codes(dict(L['us-3c-1d:0235'], tier='inferred')), [])

    def test_anchor_that_prints_the_year(self):
        o = copy.deepcopy(L['us-3c-1d:0235'])
        o['anchor'][0]['text'] += ' during the autumn months of 1861.'
        self.assertEqual(codes(o), [])

    def test_as_of_1863_is_not_read(self):
        self.assertEqual(codes(dict(L['us-3c-1d:0235'], as_of='1863-07-02')), [])


class DocRank(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in ('us-12c:0094', 'us-12c:0095', 'cs-early:0123', 'us-1c:0010', 'us-3c-1d:0070'):
            self.assertEqual(codes(L[i]), ['DOC_RANK_OUTSIDE'], i)

    def test_inferred_is_not_a_hit(self):
        self.assertEqual(codes(dict(L['us-12c:0094'], tier='inferred')), [])

    def test_ocr_spelling_of_the_rank_is_read(self):
        # the anchor prints 'lAeut. Col.' for Lieut. Col.
        self.assertEqual(codes(L['us-1c:0117']), [])

    def test_printed_rank_is_not_a_hit(self):
        o = copy.deepcopy(L['us-12c:0095'])
        o['quote'] = 'Brig. Gen. Thomas L. Kane assumed command'
        self.assertEqual(codes(o), [])

    def test_brigade_is_not_a_brigadier(self):
        o = copy.deepcopy(L['us-1c:0010'])
        self.assertIn('Brigade', o['quote'])
        self.assertEqual(codes(o), ['DOC_RANK_OUTSIDE'])


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        hits = []
        for g, lines in groups().items():
            for lid, o in lines:
                w = set(o.get('waive_rules') or {})
                hits += [(lid, c) for c, _m in Q.line_findings(o) if c not in w]
            hits += [(lid, 'CONFLICT_PERIOD_KEY') for lid in Q.conflict_period_findings(lines) if 'CONFLICT_PERIOD_KEY' not in (dict(lines)[lid].get('waive_rules') or {})]
        self.assertEqual(hits, [])


class ProbeDayWords(unittest.TestCase):
    def days(self, s):
        return sorted({d for d, _s, _e, k in P.day_words(s) if k == 'abs'})

    def test_ocr_damaged_month(self):
        self.assertEqual(self.days('at Sandy Hook on Jidy 3 the regiment'), [3])
        self.assertEqual(self.days('on Jnly 2 the regiment'), [2])

    def test_june_is_not_july(self):
        self.assertEqual(self.days('Brandy Station, June 2, 1863'), [])

    def test_weekday(self):
        self.assertEqual(self.days('On Thursday the brigade moved'), [2])

    def test_spelled_out(self):
        self.assertEqual(self.days('on the third of July the line advanced'), [3])
        self.assertEqual(self.days('on July the second'), [2])

    def test_ocr_ordinal(self):
        self.assertEqual(self.days('at 4 p. m. of the 3.d instant'), [3])
        self.assertEqual(self.days('On tlie3d instant'), [3])

    def test_unit_ordinal_is_not_a_day(self):
        self.assertEqual(self.days('the 2d Corps and the 3d Brigade'), [])

    def test_sequence(self):
        t = 'On July 2 the regiment charged. The next day Colonel X was killed.'
        self.assertEqual(P.sequence_day(t, len(t) - 5), 3)
        self.assertEqual(P.sequence_day('The next day Colonel X', 20), None)

    def test_heading_one_day_and_list(self):
        h = 'Report of Col. A. B., First Infantry. forward the following report of the engagement of July 1 :' + ' x' * 60
        self.assertEqual(P.heading_days(h + ' Colonel Z was wounded.', len(h) + 10)[0], {1})
        h2 = 'Report of Col. A. B. the action at Gettysburg, on July 2 and 3 :' + ' x' * 60
        self.assertEqual(P.heading_days(h2 + ' Colonel Z', len(h2) + 5)[0], {2, 3})

    def test_dateline_is_not_a_day_of_the_fight(self):
        h = 'Report of Col. A. B.\nNear Hagerstown, July 6, 1863.\nSir: I report my movements.' + ' x' * 60
        self.assertEqual(P.heading_days(h + ' Colonel Z', len(h) + 5)[0], set())


@unittest.skipUnless(os.path.exists(os.path.join(ROOT, 'tmp', 'library')), 'the held texts (tmp/library) are not in this checkout')
class ProbeRecall(unittest.TestCase):
    def test_recall_of_the_reader_found_lines(self):
        rows, _counts, _res = P.recall()
        s = P.summarize(rows)
        named = s['named_by_readers']
        self.assertGreaterEqual(named[1] / named[0], 0.9)          # lines named by readers: a candidate of the right day (QC-20 probe: 32 of 44)
        self.assertGreaterEqual(s['all'][1] / s['all'][0], 0.8)    # the whole fixture of 86 lines (QC-20 probe: 56 of 86)


if __name__ == '__main__':
    unittest.main()
