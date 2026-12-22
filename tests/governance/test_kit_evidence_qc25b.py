"""Tests of the QC-25 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc25b.py, hooked in kit_evidence_check.py): NOTE_REPORT_DATE_MISREAD, NAME_TOKEN_MISREAD, NOTE_UNIT_ATTRIBUTION,
NOTE_TIME_OF_DAY_UNPRINTED, the name stages of tools/bt/kit_ocr_figuretoken.py (qc25/NAMETOKENS.json) and RETURN_ROW_FIRST_DAY_LATE for the Vermont brigade. The defect fixtures are the lines of the 26 groups as HEAD held them
before the fixes of part A (tests/governance/fixtures/qc25b_defect_lines.json); the texts the rules read are the held sources under tmp/ (a test that needs a text that is not held is skipped, not failed).
Run: python3 -I tests/governance/test_kit_evidence_qc25b.py"""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_qc22a as Q22A
import kit_evidence_qc25b as Q
import kit_evidence_rules as RU
import kit_ocr_figuretoken as FT

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc25b_defect_lines.json'), encoding='utf-8'))


def run(o, **kw):
    """the findings of the rules for a line of the fixture (or a changed copy of it), read against the real texts of its group"""
    g = o['id'].split(':')[0]
    gi = F['groups'][g]
    lines = {i: l for i, l in F['roster'].items()}
    lines.update(F['lines'])
    try:
        src = K.get_source(o['source_id'], gi['declared'])
    except (KeyError, OSError, FileNotFoundError) as e:
        raise unittest.SkipTest('source not held: %s' % e)
    st = o.get('offset')
    en = None
    if isinstance(st, int) and isinstance(o.get('quote'), str):
        hits = [h for h in src.locate(o['quote']) if h['start'] == st]
        en = hits[0]['end'] if hits else st + len(o['quote'])
    return Q.line_findings(o, src, st, en, lines)


def codes(o, **kw):
    return sorted({c for c, _m in run(o, **kw)})


def edited(i, **changes):
    o = copy.deepcopy(F['lines'][i])
    o.update(changes)
    return o


class Registered(unittest.TestCase):
    def test_codes_are_errors_that_a_waiver_can_excuse(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')


class ReportDates(unittest.TestCase):
    def test_the_lines_before_the_fixes_are_found(self):
        for lid, want in F['expect'].items():
            if want == ['NOTE_REPORT_DATE_MISREAD']:
                self.assertEqual(codes(F['lines'][lid]), want, lid)

    def test_dates_of_a_sentence(self):
        got = {k: cue for k, _s, _y, cue in Q.dates_of('Col. Wister, 13 September 1863 (p. 334). The report of 31 August. As_of is 2 to 3 July 1863: the day of the battle.')}
        self.assertTrue(got['M:sep:13'])
        self.assertTrue(got['M:aug:31'])
        self.assertFalse(got['M:jul:3'])
        self.assertFalse(Q.dates_of('the fight of July 2')[0][3])

    def test_the_scan_date_is_no_hit(self):
        o = edited('us-1c:0148')
        t = json.dumps(o).replace('13 September 1863', '12 September 1863')
        self.assertEqual(codes(json.loads(t)), [])

    def test_a_note_that_says_the_layer_misprints_it_is_no_hit(self):
        o = edited('us-11c:0106', note=F['lines']['us-11c:0106']['note'].replace('report of 31 August', 'report of 31 August (the text layer prints 31; the scan prints 21)'))
        self.assertNotIn('NOTE_REPORT_DATE_MISREAD', codes(o))

    def test_the_day_of_a_battle_is_no_dateline(self):
        o = edited('us-1c:0148', note='Col. Wister: the brigade marched on 13 September 1863 across the river; as_of is 1 July.')
        o['value'] = dict(o['value'], note='the brigade marched across the river')
        self.assertNotIn('NOTE_REPORT_DATE_MISREAD', codes(o))


class Names(unittest.TestCase):
    def test_the_lines_before_the_fixes_are_found(self):
        for lid, want in F['expect'].items():
            if want == ['NAME_TOKEN_MISREAD']:
                self.assertEqual(codes(F['lines'][lid]), want, lid)

    def test_a_note_that_names_the_layer_word_is_no_hit(self):
        self.assertEqual(codes(F['lines']['us-11c:0002']), [])

    def test_a_cut_anchor_is_no_hit(self):
        o = edited('us-1c:0187', anchor=[{'text': 'Paul. Col. Adrian R.', 'offset': 580277 + 5}])
        self.assertNotIn('NAME_TOKEN_MISREAD', codes(o))

    def test_a_waiver_excuses_the_hit_with_a_reason(self):
        o = edited('us-1c:0007')
        self.assertIn('NAME_TOKEN_MISREAD', codes(o))
        o['waive_rules'] = {'NAME_TOKEN_MISREAD': "The anchor is cited for the name of the commander: the scan prints 'Thomas A. Rowley' where the text layer prints 'TJiomas'."}
        errs, waived = RU.resolve(o, run(o))
        self.assertFalse([e for e in errs if e[0] == 'NAME_TOKEN_MISREAD'])

    def test_the_table_lists_the_misread_places_with_the_scan_reading(self):
        d = json.load(open(Q.NAME_TABLE, encoding='utf-8'))
        self.assertTrue(d['misread'])
        for part, off, rawlen, leaf, pr, layer, scan, st in d['misread']:
            self.assertEqual(st, FT.MISREAD_TEXT)
            self.assertNotEqual(layer.lower(), scan.lower())
        self.assertEqual(sorted(d['counts']), ['OR27-1', 'OR27-2', 'OR27-3'])

    def test_every_place_read_by_eye_has_a_verdict(self):
        d = json.load(open(Q.NAME_TABLE, encoding='utf-8'))
        ix = d['columns'].index('status')
        self.assertEqual({r[ix] for r in d['rows']} - {FT.MISREAD_TEXT, 'agree', 'unsettled'}, set())

    def test_the_case_of_the_reading_follows_the_layer(self):
        self.assertEqual(FT._case_like('HAREIS', 'harris'), 'HARRIS')
        self.assertEqual(FT._case_like('Kice', 'rice'), 'Rice')
        self.assertEqual(FT._case_like('E', 'R'), 'R')


class UnitAttribution(unittest.TestCase):
    def test_the_lines_before_the_fixes_are_found(self):
        for lid, want in F['expect'].items():
            if want == ['NOTE_UNIT_ATTRIBUTION']:
                self.assertEqual(codes(F['lines'][lid]), want, lid)

    def test_the_gloss_that_agrees_is_no_hit(self):
        o = edited('us-1c:0734', note=F['lines']['us-1c:0734']['note'].replace('(First Brigade, Second Division, First Corps)', '(Second Brigade, First Division, First Corps)'))
        self.assertEqual(codes(o), [])

    def test_a_division_named_for_another_unit_is_not_read(self):
        o = edited('us-1c:0734', note='The 137th New York (Second Division) printed the colour; this regiment stood in the First Division.')
        self.assertNotIn('NOTE_UNIT_ATTRIBUTION', codes(o))

    def test_the_control_is_clean(self):
        self.assertEqual(codes(F['lines']['us-cav:0073']), [])


class TimeOfDay(unittest.TestCase):
    def test_the_lines_before_the_fixes_are_found(self):
        for lid, want in F['expect'].items():
            if want == ['NOTE_TIME_OF_DAY_UNPRINTED']:
                self.assertEqual(codes(F['lines'][lid]), want, lid)

    def test_a_sentence_that_states_the_derivation_is_no_hit(self):
        o = edited('us-6c:0165', note="Kohler's report, for the evening of 2 July, is read so from the sequence of the day.")
        self.assertNotIn('NOTE_TIME_OF_DAY_UNPRINTED', codes(o))

    def test_the_printed_time_word_is_no_hit(self):
        o = edited('us-6c:0165', note="Kohler's report of 1 August 1863, for the afternoon of 2 July; on the 3d Lieutenant Manthe was wounded in the same way.")
        self.assertNotIn('NOTE_TIME_OF_DAY_UNPRINTED', codes(o))

    def test_a_quoted_time_word_is_not_read(self):
        o = edited('us-6c:0165', note="Kohler's report prints 'for the evening of 2 July' of the picket.")
        self.assertNotIn('NOTE_TIME_OF_DAY_UNPRINTED', codes(o))


class FirstDayLate(unittest.TestCase):
    def test_the_vermont_brigade_is_a_late_unit(self):
        self.assertIn('us-1c', Q22A.LATE_UNITS)
        row = {'type': 'evidence', 'id': 'us-1c:0900', 'unit_id': 'us-1c-3d-stannard-13vt', 'field': 'casualties', 'basis': 'casualty_return', 'as_of': '1863-07-01/1863-07-04', 'note': 'The return prints no day.'}
        self.assertEqual([c for c, _m in Q22A.first_day_findings(row)], ['RETURN_ROW_FIRST_DAY_LATE'])
        ok = dict(row, note='The return prints no day. The brigade reached the field too late to take part in the battle of 1 July, so no loss of it is dated 1 July.')
        self.assertEqual(Q22A.first_day_findings(ok), [])
        self.assertEqual(Q22A.first_day_findings(dict(row, unit_id='us-1c-3d-biddle')), [])


if __name__ == '__main__':
    unittest.main()
