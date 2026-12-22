"""Tests of the QC-15 (part 2) rules ASOF_NOTE_DAY_UNPROVEN and ASOF_NOTE_DAY_ONLY (tools/bt/kit_evidence_asofnote.py, hooked in kit_evidence_check.py): an inferred line whose day is carried by the free text
of its note alone, while the report prints that day as the controlling day of the quote, must carry the structured as_of_basis item (the checker verifies it); where the report prints no such day the line
keeps the honest range basis and the rule lists it as a warning. The unit tests use a small stand-in for a held text; the data tests read the kit as it stands.
Run: python3 -I tests/governance/test_kit_evidence_asofnote.py"""
import copy, datetime, json, os, re, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_asofnote as AN
import kit_evidence_check as C
import kit_evidence_lib as K
import kit_evidence_qc15 as Q15
import kit_evidence_rules as RU

D = datetime.date


class Fake:
    """a held text: raw string, plain kind (6,000-character scope); locate finds a text exactly (white space collapsed on both sides)"""
    kind = 'plain'

    def __init__(self, raw):
        self.raw = raw

    def record_at(self, off):
        return None, None, None

    def locate(self, t):
        out = []
        norm = lambda s: ' '.join(s.split())
        want = norm(t)
        for m in re.finditer(re.escape(t.split()[0]), self.raw):
            seg = self.raw[m.start():m.start() + len(t) * 3]
            nseg = norm(seg)
            if nseg.startswith(want):
                # end: shortest prefix of seg whose normal form is `want`
                for k in range(len(want), len(seg) + 1):
                    if norm(seg[:k]) == want:
                        out.append({'start': m.start(), 'end': m.start() + k, 'via': 'exact'})
                        break
        return out


TEXT = ('Headquarters, July 9, 1863. Sir: I have the honor to report. On the morning of July 2, the brigade moved to the left and took position in the wood. '
        'The regiment lost 12 killed and 40 wounded in the fight that followed. On the 3d the line was held all day. ' + 'x' * 50)
QUOTE = 'The regiment lost 12 killed and 40 wounded in the fight that followed.'


def line(**kw):
    o = {'type': 'evidence', 'id': 't:0001', 'unit_id': 'u', 'field': 'casualties', 'value': {}, 'basis': 'report_statement', 'tier': 'inferred', 'as_of': '1863-07-02', 'source_id': 's',
         'quote': QUOTE, 'offset': TEXT.index(QUOTE), 'note': 'as_of is 2 July 1863: the sentence before the quote names the morning of July 2.'}
    o.update(kw)
    return o


class Search(unittest.TestCase):
    def setUp(self):
        self.src = Fake(TEXT)
        self.qs = TEXT.index(QUOTE)
        self.qe = self.qs + len(QUOTE)

    def test_the_controlling_printed_day_before_the_quote_is_found(self):
        it, why = AN.try_day(self.src, self.qs, self.qe, D(1863, 7, 2))
        self.assertIsNotNone(it, why)
        self.assertEqual(it['day'], '1863-07-02')
        self.assertIn('July 2', it['text'])
        self.assertTrue(it['context']['text'].count('1863'))                  # the year comes from a passage that prints it (the date line)

    def test_a_day_that_the_report_does_not_print_is_not_found(self):
        it, why = AN.try_day(self.src, self.qs, self.qe, D(1863, 7, 1))
        self.assertIsNone(it)
        self.assertEqual(why, 'no printed mention in scope')

    def test_another_day_between_the_mention_and_the_quote_stops_the_search(self):
        raw = 'Headquarters, July 9, 1863. On July 2, the brigade moved. On July 3, the line was held. ' + QUOTE + ' ' + 'y' * 60
        src = Fake(raw)
        qs = raw.index(QUOTE)
        it, why = AN.try_day(src, qs, qs + len(QUOTE), D(1863, 7, 2))
        self.assertIsNone(it)
        self.assertIn('another day', why)
        it, why = AN.try_day(src, qs, qs + len(QUOTE), D(1863, 7, 3))        # July 3 is the nearest: it controls
        self.assertIsNotNone(it, why)

    def test_the_days_of_the_span_do_not_separate(self):
        raw = 'Headquarters, July 9, 1863. On July 2, the brigade moved. On July 3, the line was held. ' + QUOTE + ' ' + 'y' * 60
        src = Fake(raw)
        qs = raw.index(QUOTE)
        it, _why = AN.try_day(src, qs, qs + len(QUOTE), D(1863, 7, 2), allowed=[D(1863, 7, 2), D(1863, 7, 3)])
        self.assertIsNotNone(it)

    def test_a_text_that_names_several_days_does_not_serve_a_one_day_line(self):
        raw = 'Abstract of returns for July 20 and 31, 1863. ' + QUOTE + ' ' + 'y' * 60
        src = Fake(raw)
        qs = raw.index(QUOTE)
        it, why = AN.try_day(src, qs, qs + len(QUOTE), D(1863, 7, 20), allowed=[D(1863, 7, 20)])
        self.assertIsNone(it)
        self.assertIn('several days', why)

    def test_a_mention_after_the_quote_counts_within_400_characters(self):
        raw = 'Headquarters, July 9, 1863. ' + QUOTE + ' On the morning of July 2, the regiment moved. ' + 'z' * 600
        src = Fake(raw)
        qs = raw.index(QUOTE)
        it, why = AN.try_day(src, qs, qs + len(QUOTE), D(1863, 7, 2))
        self.assertIsNotNone(it, why)
        far = 'Headquarters, July 9, 1863. ' + QUOTE + ' ' + 'z' * 450 + ' On the morning of July 2, the regiment moved.'
        qs = far.index(QUOTE)
        it, why = AN.try_day(Fake(far), qs, qs + len(QUOTE), D(1863, 7, 2))
        self.assertIsNone(it)


class Rule(unittest.TestCase):
    """the rule through the checker's own pieces: the day the note names, the item, the verification"""

    def setUp(self):
        self.src = Fake(TEXT)
        self.qs = TEXT.index(QUOTE)
        self.qe = self.qs + len(QUOTE)

    def test_the_note_alone_is_flagged_when_the_report_prints_the_day(self):
        o = line()
        self.assertEqual(set(AN.note_days(o)), {D(1863, 7, 2)})
        f = AN.line_findings(o, self.src, self.qs, self.qe)
        self.assertEqual([c for c, _m in f], ['ASOF_NOTE_DAY_UNPROVEN'])
        self.assertIn('July 2', f[0][1])

    def test_an_item_that_the_checker_verifies_settles_it(self):
        o = line()
        it, _ = AN.try_day(self.src, self.qs, self.qe, D(1863, 7, 2))
        o['as_of_basis'] = [it]
        days, errs = Q15.basis_verify(o, self.src, self.qs, self.qe)
        self.assertEqual((days, errs), ({D(1863, 7, 2)}, []))
        self.assertEqual(AN.note_days(o, basis_days=days), {})
        self.assertEqual(AN.line_findings(o, self.src, self.qs, self.qe, basis_days=days), [])

    def test_a_day_the_report_does_not_print_is_the_honest_range_basis_and_only_a_warning(self):
        o = line(as_of='1863-07-01', note='as_of is 1 July 1863: the fight of the first day.')
        f = AN.line_findings(o, self.src, self.qs, self.qe)
        self.assertEqual([c for c, _m in f], ['ASOF_NOTE_DAY_ONLY'])
        self.assertEqual(RU.level('ASOF_NOTE_DAY_ONLY'), 'warning')

    def test_a_note_that_names_no_day_is_not_read(self):
        o = line(note='the regiment fought that day.')
        self.assertEqual(AN.note_days(o), {})

    def test_documented_and_derived_lines_are_not_read(self):
        self.assertEqual(AN.note_days(line(tier='documented')), {})
        self.assertEqual(AN.note_days(line(basis='derived')), {})

    def test_the_rule_is_waivable_and_a_waiver_needs_a_reason(self):
        self.assertIn('ASOF_NOTE_DAY_UNPROVEN', RU.RULE_CODES)
        o = line(waive_rules={'ASOF_NOTE_DAY_UNPROVEN': 'the printed July 2 is the day of the march of the brigade, not of the fight that the quote states'})
        f = AN.line_findings(o, self.src, self.qs, self.qe)
        errs, waived = RU.resolve(o, f)
        self.assertEqual([c for c, _m in errs if c == 'ASOF_NOTE_DAY_UNPROVEN'], [])
        self.assertIn('ASOF_NOTE_DAY_UNPROVEN', waived)

    def test_a_range_gets_both_ends_or_none(self):
        o = line(as_of='1863-07-02/1863-07-03', note='as_of is 2 to 3 July 1863: the morning of July 2 and the 3d.')
        out, only, rescued = AN.analyse(o, self.src, self.qs, self.qe)
        self.assertEqual(len(out) + len(only), len(rescued))
        # July 3 is printed after the quote only 'the 3d' without a month: needs a context; the range is given whole or not at all
        self.assertTrue(len(out) in (0, len(rescued)))


class Data(unittest.TestCase):
    """the kit as it stands: the items written by the converter are the ones the rule would ask for, and nothing is left for the error"""

    def test_no_line_of_the_kit_is_left_for_the_error(self):
        left = []
        for g in ('us-12c', 'cs-art-2c', 'us-art-corps'):
            R = C.check_group(g, os.path.join(K.EV, g + '.jsonl'), strict=True)
            left += [(w['id']) for w in R.warnings if w['code'] == 'ASOF_NOTE_DAY_UNPROVEN']
            left += [(e['id']) for e in R.errors if e['code'] == 'ASOF_NOTE_DAY_UNPROVEN']
        self.assertEqual(left, [])

    def test_converted_lines_exist_and_round_trip(self):
        g = 'us-12c'
        R = C.check_group(g, os.path.join(K.EV, g + '.jsonl'), strict=True)
        done = 0
        for lid, o in R.lines.items():
            if o.get('type') != 'evidence' or o.get('tier') != 'inferred' or not o.get('as_of_basis') or lid in R.rejected:
                continue
            src = K.get_source(o['source_id'], R.declared)
            h = [h for h in src.locate(o['quote']) if h['start'] == o.get('offset')]
            if not h:
                continue
            stripped = copy.deepcopy(o)
            stripped.pop('as_of_basis')
            out, only, rescued = AN.analyse(stripped, src, h[0]['start'], h[0]['end'])
            if out:
                done += 1
                self.assertEqual({it['day'] for it in out.values()} <= {it['day'] for it in o['as_of_basis']}, True, lid)
        self.assertGreater(done, 5)


if __name__ == '__main__':
    unittest.main()
