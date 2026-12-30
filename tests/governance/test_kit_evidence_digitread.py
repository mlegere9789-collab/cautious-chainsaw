"""Mutation-style tests of DEC-OCR-DIGIT (tools/bt/kit_evidence_digitread.py, hooked in kit_evidence_check.py): a line may correct a digit or an ordinal of its quote to the scan's printed reading
when it carries image_read and a matching entry in digit-scan-record.json; a quote that differs from the text layer by more than the declared digits (or punctuation of words) fails, so does a missing
or a mismatching scan record, a wrong crop, a corrected digit the record does not name.
The lines come from the kit as it stands (cs-hood:0153 and cs-cav:0042 hold the corrections of QC 15 part 2); each test copies one line into a scratch file of its group and runs the checker (plain and strict).
Run: python3 -I tests/governance/test_kit_evidence_digitread.py"""
import copy, json, os, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_check as C
import kit_evidence_digitread as DR
import kit_evidence_lib as K
import kit_evidence_qc12 as Q12

EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')


def line(lid):
    with open(os.path.join(EV, lid.split(':')[0] + '.jsonl'), encoding='utf-8') as f:
        for ln in f:
            if ln.startswith('{') and ('"id": "%s"' % lid in ln[:200] or '"id":"%s"' % lid in ln[:200]):
                o = json.loads(ln)
                if o['id'] == lid:
                    return o
    raise KeyError(lid)


def run(o, strict=True, record=None):
    """errors of the one line o (a copy of a kit line) when it stands alone in a file of its group"""
    o = copy.deepcopy(o)
    o.pop('conflict', None)
    group = o['id'].split(':')[0]
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, group + '.jsonl')
        with open(p, 'w', encoding='utf-8') as f:
            if o.get('source_id', '').startswith(group + ':'):                              # a source declared by a line of the group travels with the line
                f.write(json.dumps(line(o['source_id']), ensure_ascii=False) + '\n')
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
        saved = dict(Q12._rec_cache)
        try:
            if record is not None:
                Q12._rec_cache[os.path.abspath(Q12.SCAN_RECORD)] = record
            R = C.check_group(group, p, strict=strict)
        finally:
            Q12._rec_cache.clear()
            Q12._rec_cache.update(saved)
    return [(e['code'], e['msg']) for e in R.errors if e['id'] == o['id']]


def codes(errs):
    return sorted({c for c, _m in errs})


def record():
    return dict(Q12.load_scan_record())


HOOD = line('cs-hood:0153')
CAV = line('cs-cav:0042')
RODES = line('cs-rodes:0048')
HAVE_SRC = True
try:
    K.get_source('OR27-2', {})
except Exception:
    HAVE_SRC = False


@unittest.skipUnless(HAVE_SRC, 'the Official Records text is not held here')
class Digits(unittest.TestCase):
    def test_the_corrected_lines_pass_plain_and_strict(self):
        for o in (HOOD, CAV, RODES):
            for strict in (False, True):
                self.assertEqual(run(o, strict), [], (o['id'], strict))

    def test_the_corrected_digit_is_in_the_quote_and_numbers_read_it(self):
        self.assertIn('2 officers', HOOD['quote'])
        self.assertEqual(HOOD['quote_mode'], 'ocr_corrected')
        self.assertNotIn('waive_numbers', HOOD)
        self.assertEqual(HOOD['value']['killed']['officers'], 2)

    def test_a_wrong_corrected_digit_fails(self):
        o = copy.deepcopy(HOOD)
        o['quote'] = o['quote'].replace('2 officers', '4 officers')             # the quote says 4, image_read and the record say 2
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['image_read']['changes'] = [{'ocr': '3', 'printed': '5'}]               # the declared change is not the difference of the two readings
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['image_read']['printed_reading'] = o['image_read']['printed_reading'].replace('2 officers', '5 officers')
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_the_value_must_follow_the_corrected_text(self):
        o = copy.deepcopy(HOOD)
        o['value']['killed']['officers'] = 3                                       # the old reading of the text layer is no longer in the quote
        o['tier'] = 'documented'                                                   # NUMBERS reads documented lines
        self.assertIn('NUMBERS', codes(run(o)))
        o['value']['killed']['officers'] = 2
        self.assertNotIn('NUMBERS', codes(run(o)))

    def test_a_missing_scan_record_fails(self):
        r = record()
        r.pop('cs-hood:0153')
        self.assertIn('IMAGE_READ', codes(run(HOOD, record=r)))
        self.assertEqual(run(HOOD, record=record()), [])

    def test_a_scan_record_of_another_quote_or_verdict_fails(self):
        for k, v in (('sha', '0' * 16), ('verdict', 'agree'), ('crop_sha256', '1' * 64), ('corrections', [{'ocr': '3', 'printed': '7'}]), ('pdf_page', 1)):
            r = record()
            r['cs-hood:0153'] = dict(r['cs-hood:0153'], **{k: v})
            self.assertIn('IMAGE_READ', codes(run(HOOD, record=r)), k)

    def test_an_extra_changed_token_fails(self):
        o = copy.deepcopy(HOOD)
        o['quote'] = o['quote'].replace('in killed', 'in dead')                    # a word changed beside the digit
        o['image_read']['printed_reading'] = o['quote']
        errs = run(o)
        self.assertIn('IMAGE_READ', codes(errs))
        o = copy.deepcopy(HOOD)
        o['quote'] = o['quote'].replace('wounded, officers, 4 ;', 'wounded, officers, 5 ;')      # a second digit changed and not declared
        o['image_read']['printed_reading'] = o['quote']
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['quote'] = o['quote'].replace('men; wounded', 'men and wounded')
        o['image_read']['printed_reading'] = o['quote']
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['quote'] = o['quote'] + ' and one more'                                   # an inserted word
        o['image_read']['printed_reading'] = o['quote']
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_a_declared_change_of_a_word_fails(self):
        o = copy.deepcopy(CAV)
        o['quote'] = '2d Virginia, Col. T. T. Mumford.'                             # the name is corrected too, and declared: a word is not a digit
        o['image_read']['printed_reading'] = o['quote']
        o['image_read']['changes'] = [{'ocr': '2il Virginia.', 'printed': '2d Virginia,'}, {'ocr': 'Munford.', 'printed': 'Mumford.'}]
        errs = run(o)
        self.assertIn('IMAGE_READ', codes(errs))
        self.assertTrue(any('not a digit or an ordinal' in m for _c, m in errs), errs)

    def test_the_ocr_reading_must_stand_in_the_text_layer_at_the_offset(self):
        o = copy.deepcopy(HOOD)
        o['image_read']['ocr_reading'] = o['image_read']['ocr_reading'].replace('3 officers', '9 officers')
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['offset'] += 5
        self.assertTrue(codes(run(o)))

    def test_the_crop_must_exist_and_match_its_hash(self):
        o = copy.deepcopy(HOOD)
        o['image_read']['crop']['sha256'] = '2' * 64
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['image_read']['crop']['file'] = o['image_read']['crop']['file'].replace('cs-hood-0153', 'cs-hood-9999')
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['image_read']['crop']['file'] = '../../etc/passwd'
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_the_page_must_be_read_at_300_dpi_and_be_the_image_block(self):
        o = copy.deepcopy(HOOD)
        o['image'] = {'pdf_page': o['image']['pdf_page'], 'dpi': 200}
        o['image_read']['dpi'] = 200
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['image_read']['pdf_page'] += 1
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_image_read_belongs_to_ocr_corrected(self):
        o = copy.deepcopy(HOOD)
        o['quote_mode'] = 'exact'
        self.assertTrue({'IMAGE_READ', 'QUOTE_NOT_FOUND'} & set(codes(run(o))))      # the corrected quote is not the text layer's
        o = copy.deepcopy(HOOD)
        del o['image_read']                                                          # no record of the page at all: the plain mode cannot align a one-digit token
        self.assertTrue({'QUOTE_NOT_FOUND'} & set(codes(run(o))))

    def test_a_correction_that_changes_nothing_or_nothing_declared_fails(self):
        o = copy.deepcopy(HOOD)
        o['image_read']['changes'] = []
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['quote'] = o['image_read']['ocr_reading']                                  # quote = text layer: nothing to correct
        o['image_read']['printed_reading'] = o['quote']
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HOOD)
        o['image_read']['extra'] = 1
        self.assertIn('IMAGE_READ', codes(run(o)))


class Units(unittest.TestCase):
    def test_printed_tokens(self):
        for t in ('2d', '3rd', '86th', '2,500', '3-inch', '8,000', '73;', '4.', '(15)'):
            self.assertTrue(DR.printed_token_ok(t), t)
        for t in ('officers', 'Hurtt.', '', ';', '3x', 'two'):
            self.assertFalse(DR.printed_token_ok(t), t)

    def test_change_classes(self):
        for a, b in (('3', '2'), ('2il', '2d'), ('2(1', '2d'), ('TOO', '700'), ('S.OOO', '8,000'), ('iS-inch', '3-inch'), ('2il Virginia.', '2d Virginia,'), (';', ':'), ('Maj,', 'Maj.')):
            self.assertTrue(DR.change_ok(a, b), (a, b))
        for a, b in (('Thoiaas', 'Thomas'), ('Munford', 'Mumford'), ('killed', 'dead'), ('3,000', 'three'), ('2 il', '2d Virginia')):
            self.assertFalse(DR.change_ok(a, b), (a, b))

    def test_punctuation_only_never_changes_a_figure(self):
        self.assertFalse(DR.punct_only('3,000', '3.000'))                           # a token with a digit is a digit change, declared as such
        self.assertTrue(DR.punct_only('Hurtt,', 'Hurtt.'))
        self.assertFalse(DR.punct_only('Hurtt', 'Hurtt'))

    def test_token_diff(self):
        self.assertEqual(DR.token_diff('in killed, 3 officers', 'in killed, 2 officers'), [('3', '2', 'replace')])
        self.assertEqual([t for _a, _b, t in DR.token_diff('a b c', 'a c')], ['delete'])
        self.assertEqual([t for _a, _b, t in DR.token_diff('a c', 'a b c')], ['insert'])


@unittest.skipUnless(HAVE_SRC and os.path.isfile(os.path.join(ROOT, 'tmp', 'kit-plan', 'or27-pdf', 'cu31924077728255.pdf')), 'the volume is not held here')
class Crops(unittest.TestCase):
    def test_the_crop_is_the_stated_box_of_the_page(self):
        st, msg = DR.verify_image(HOOD)
        self.assertEqual((st, msg), ('ok', ''))

    def test_a_crop_of_another_box_fails(self):
        o = copy.deepcopy(HOOD)
        o['image_read']['crop']['box'] = [o['image_read']['crop']['box'][0] + 3] + o['image_read']['crop']['box'][1:]
        st, _msg = DR.verify_image(o)
        self.assertEqual(st, 'FAIL')


CARTER = line('cs-mclaws:0172')
HUMPH = line('cs-mclaws:0173')
BRYAN = line('cs-mclaws:0174')
LUSE = line('cs-mclaws:0175')
HIGGINS = line('us-3c-1d:0040')
NUMW = [line('us-1c:0500'), line('us-2c-2d3d:0167'), line('us-3c-1d:0382')]
NUMW[1].pop('waive_rules', None)     # a group rule: it needs the arrival lines of the unit, which a line that stands alone in a file has not (FP2 lane X waives it in the group, us-2c-2d3d:0167)


def setq(o, quote):
    """the quote and the printed reading of image_read together (the two must agree)"""
    o['quote'] = quote
    o['image_read']['printed_reading'] = quote
    return o


@unittest.skipUnless(HAVE_SRC, 'the Official Records text is not held here')
class Names(unittest.TestCase):
    """DEC-OCR-NAME: a name token or a spelled number of the text layer corrected to the printed reading, with the same safeguards as a digit."""

    def test_the_lines_pass_plain_and_strict(self):
        for o in [CARTER, HUMPH, BRYAN, LUSE, HIGGINS] + NUMW:
            for strict in (False, True):
                self.assertEqual(run(o, strict), [], (o['id'], strict))

    def test_every_change_is_declared_with_its_kind(self):
        for o in (CARTER, HUMPH, BRYAN, LUSE, HIGGINS):
            self.assertTrue(any(c.get('kind') == 'name' for c in o['image_read']['changes']), o['id'])
        for o in NUMW:
            self.assertEqual([c.get('kind') for c in o['image_read']['changes']], ['numberword'], o['id'])
            self.assertNotIn('waive_numbers', o)                                          # the waiver is gone: NUMBERS reads the corrected quote

    def test_a_wrong_name_fails(self):
        o = copy.deepcopy(CARTER)
        o['quote'] = o['quote'].replace('Carter.', 'Carver.')                                # the quote says Carver, image_read says Carter
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HUMPH)
        setq(o, o['quote'].replace('Humphreys.', 'Humphries.'))                              # quote and reading agree, the declared change does not
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HUMPH)
        setq(o, o['quote'].replace('Humphreys.', 'Humphries.'))
        o['image_read']['changes'] = [dict(c, printed=c['printed'].replace('Humphreys.', 'Humphries.')) for c in o['image_read']['changes']]
        errs = run(o)                                                                        # all three agree on a name the value does not state
        self.assertIn('IMAGE_READ', codes(errs))
        self.assertTrue(any('that the line itself states' in m for _c, m in errs), errs)

    def test_a_name_the_value_does_not_state_cannot_be_introduced(self):
        o = copy.deepcopy(LUSE)
        setq(o, o['quote'].replace('Luse.', 'Lusk.'))
        self.assertIn('IMAGE_READ', codes(run(o)))                                           # the quote no longer matches the declared changes
        o = copy.deepcopy(LUSE)
        o['value']['name'] = 'W. H. Lusk'
        errs = run(o)                                                                        # a value that follows another name than the page's
        self.assertTrue({'IMAGE_READ', 'VALUE_NAMES'} & set(codes(errs)), errs)

    def test_a_missing_or_foreign_scan_record_fails(self):
        r = record()
        r.pop('cs-mclaws:0172')
        self.assertIn('IMAGE_READ', codes(run(CARTER, record=r)))
        for k, v in (('sha', '0' * 16), ('verdict', 'agree'), ('crop_sha256', '1' * 64), ('corrections', [{'ocr': 'x', 'printed': 'y'}]), ('pdf_page', 1)):
            r = record()
            r['cs-mclaws:0174'] = dict(r['cs-mclaws:0174'], **{k: v})
            self.assertIn('IMAGE_READ', codes(run(BRYAN, record=r)), k)
        r = record()
        r['cs-mclaws:0174'] = dict(r['cs-mclaws:0174'], corrections=[{k: v for k, v in c.items() if k != 'kind'} for c in r['cs-mclaws:0174']['corrections']])
        self.assertIn('IMAGE_READ', codes(run(BRYAN, record=r)))                              # the record names the changes without their kind

    def test_an_extra_changed_token_fails(self):
        o = copy.deepcopy(BRYAN)
        setq(o, o['quote'].replace('Georgia,', 'Alabama,'))                                  # a state changed beside the names and not declared
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(CARTER)
        setq(o, o['quote'].replace('Col.', 'Capt.'))                                         # a rank changed and not declared
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(CARTER)
        setq(o, o['quote'] + ' and one more')
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(LUSE)
        setq(o, o['quote'].replace('Lieut. Col.', 'Lieut.'))                                 # a deleted word
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_a_declared_name_change_must_be_made_of_name_tokens(self):
        o = copy.deepcopy(BRYAN)
        setq(o, o['quote'].replace('Goode Bryan.', 'goode bryan.'))                           # lower case is not a name token
        o['image_read']['changes'] = [dict(c, printed=c['printed'].replace('Goode Bryan.', 'goode bryan.')) for c in o['image_read']['changes']]
        errs = run(o)
        self.assertTrue(any('name tokens' in m for _c, m in errs), errs)
        o = copy.deepcopy(BRYAN)
        o['image_read']['changes'] = [{k: v for k, v in c.items() if k != 'kind'} for c in o['image_read']['changes']]        # a name declared as a digit change
        errs = run(o)
        self.assertTrue(any('kind "name"' in m for _c, m in errs), errs)
        o = copy.deepcopy(BRYAN)
        o['image_read']['changes'] = [dict(c, kind='numberword') for c in o['image_read']['changes']]
        self.assertTrue(any('number words' in m for _c, m in run(o)))
        o = copy.deepcopy(BRYAN)
        o['image_read']['changes'][0]['kind'] = 'word'
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_a_spelled_number_must_be_made_of_number_words(self):
        o = copy.deepcopy(NUMW[2])
        setq(o, o['quote'].replace('sixty-four', 'sixty-fore'))
        o['image_read']['changes'] = [dict(o['image_read']['changes'][0], printed='sixty-fore')]
        errs = run(o)
        self.assertTrue(any('number words' in m for _c, m in errs), errs)
        o = copy.deepcopy(NUMW[2])
        o['image_read']['changes'] = [{'ocr': 'sixtv-four', 'printed': 'sixty-four'}]        # declared without its kind: a figure is expected
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_numbers_read_the_corrected_spelled_number(self):
        o = copy.deepcopy(NUMW[0])
        o['tier'] = 'documented'
        o['value']['enlisted'] = 76
        o['value']['low'] = o['value']['high'] = 79
        self.assertIn('NUMBERS', codes(run(o)))                                              # the page prints seventy-five
        o = copy.deepcopy(NUMW[0])
        setq(o, o['quote'].replace('seventy-five', 'seventy-six'))
        o['image_read']['changes'] = [dict(o['image_read']['changes'][0], printed='seventy-six')]
        o['tier'] = 'documented'
        self.assertTrue(codes(run(o)))                                                       # the value (75) follows no longer the quote

    def test_the_limits_of_a_quote_with_name_changes(self):
        saved = (DR.MAX_NAME_CHANGES, DR.MIN_UNCHANGED)
        try:
            DR.MAX_NAME_CHANGES = 0
            self.assertTrue(any('at most' in m for _c, m in run(BRYAN)))
            DR.MAX_NAME_CHANGES = saved[0]
            DR.MIN_UNCHANGED = 99
            self.assertTrue(any('unchanged' in m for _c, m in run(BRYAN)))
        finally:
            DR.MAX_NAME_CHANGES, DR.MIN_UNCHANGED = saved
        self.assertEqual(run(BRYAN), [])

    def test_a_non_name_word_still_cannot_be_changed(self):
        o = copy.deepcopy(CARTER)
        setq(o, o['quote'].replace('Mississippi,', 'Mississippi, regiment of'))
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(HIGGINS)
        o['image_read']['changes'] = [{'ocr': 'NewYbrk.Lieut.', 'printed': 'New York, Lieut.'}]   # a token merge declared without a kind
        self.assertIn('IMAGE_READ', codes(run(o)))


class NameUnits(unittest.TestCase):
    def pool(self, **v):
        return DR.name_pool({'value': v})

    def test_name_tokens(self):
        pool = self.pool(name='J. W. Carter', rank_printed='Col.')
        for t in ('J.', 'W.', 'Carter.', 'Col.', 'Mississippi,', 'Georgia', 'Lieut.'):
            self.assertTrue(DR.name_token_ok(t, pool) or t in ('Mississippi,', 'Georgia', 'Lieut.') and DR.name_token_ok(t, pool), t)
        for t in ('carter', 'Carver.', 'Humphreys.', '16th', 'the', 'X.', '12', ''):
            self.assertFalse(DR.name_token_ok(t, pool), t)

    def test_name_changes(self):
        pool = self.pool(name='B. G. Humphreys', rank_printed='Col.')
        self.assertTrue(DR.change_name_ok('31-^ ::\u25a0 -Issippi,', '21st Mississippi,', pool))
        self.assertTrue(DR.change_name_ok('(i. Hnmphrevs.', 'G. Humphreys.', pool))
        self.assertTrue(DR.change_name_ok('Col,', 'Col.', pool))
        self.assertFalse(DR.change_name_ok('(i. Hnmphrevs.', 'G. Humphries.', pool))
        self.assertFalse(DR.change_name_ok('xx', 'killed', pool))

    def test_number_words(self):
        for t in ('seventy-five', 'twenty-three', 'sixty-four', 'three hundred', 'twenty-first', 'seven,', 'Seventy-five'):
            self.assertTrue(DR.numberword_token_ok(t), t)
        for t in ('sixty-fore', 'twenty-throe', 'seveu', 'officers', '75', ''):
            self.assertFalse(DR.numberword_token_ok(t), t)
        self.assertTrue(DR.change_numberword_ok("sev'enty-fiv.e", 'seventy-five'))
        self.assertFalse(DR.change_numberword_ok('sixtv-four', 'sixty-fore'))


@unittest.skipUnless(HAVE_SRC and os.path.isfile(os.path.join(ROOT, 'tmp', 'kit-plan', 'or27-pdf', 'cu31924077728255.pdf')), 'the volume is not held here')
class NameCrops(unittest.TestCase):
    def test_the_crops_are_the_stated_boxes_of_the_page(self):
        for o in (CARTER, HUMPH, BRYAN, LUSE):
            self.assertEqual(DR.verify_image(o), ('ok', ''), o['id'])


class NoteNameAndMark(unittest.TestCase):
    """DEC-OCR-NAME-NOTE: a printed correction of one near-miss name token that the line's own note spells (Christie) and of a garbled footnote mark (double dagger); nothing else is loosened."""
    ROD = line('cs-rodes:0044')

    def test_the_line_passes_plain_and_strict(self):
        for strict in (False, True):
            self.assertEqual(run(self.ROD, strict), [])
        self.assertEqual([c['kind'] for c in self.ROD['image_read']['changes']], ['mark', 'notename', 'name', 'name'])
        self.assertEqual(DR.verify_image(self.ROD)[0], 'ok')

    def test_notename_units(self):
        o = {'note': 'The footnote prints Colonel Christie as wounded.', 'value': {'name': 'X'}}
        self.assertTrue(DR.change_notename_ok('Cliristie.', 'Christie.', o))
        self.assertFalse(DR.change_notename_ok('Cliristie.', 'Christie', o))              # punctuation must match
        self.assertFalse(DR.change_notename_ok('Cliristie.', 'Chrysler.', o))             # a word the note does not spell
        self.assertFalse(DR.change_notename_ok('Smith.', 'Christie.', o))                 # not a near miss
        self.assertFalse(DR.change_notename_ok('Cliristie. Col.', 'Christie. Col.', o))   # one token only
        self.assertFalse(DR.change_notename_ok('Cliristie.', 'Christie.', {'value': {}}))  # no note
        self.assertFalse(DR.change_notename_ok('christie.', 'Christie.', o))              # case-only change is no change

    def test_mark_units(self):
        o = {'note': 'marked with a double dagger'}
        self.assertTrue(DR.change_mark_ok(': :j:', ':\u2021', o))
        self.assertFalse(DR.change_mark_ok(': :j:', ':\u2021', {'note': 'no mark named'}))
        self.assertFalse(DR.change_mark_ok(': :j:', ': X', o))                            # no mark char
        self.assertFalse(DR.change_mark_ok(': :j:', ':\u2021\u2021', o))                  # exactly one
        self.assertFalse(DR.change_mark_ok('Christie', '\u2021 Smith', o))               # a word hides behind the mark
        self.assertFalse(DR.change_mark_ok('12 :j:', ':\u2021', o))                      # no digit on the OCR side

    def test_the_old_limits_still_hold(self):
        o = copy.deepcopy(self.ROD)                                                        # a name the note does not spell is refused under the notename kind
        o['note'] = o['note'].replace('Colonel Christie', 'Colonel C.')
        o['note'] = o['note'].replace('Christie', 'Colonel')
        self.assertIn('IMAGE_READ', codes(run(o)))
        o = copy.deepcopy(self.ROD)                                                        # the same change under kind name is still refused (the line does not state Christie)
        for c in o['image_read']['changes']:
            if c['printed'] == 'Christie.':
                c['kind'] = 'name'
        self.assertTrue(any('that the line itself states' in m for _c, m in run(o)))
        o = copy.deepcopy(self.ROD)                                                        # a different word under the mark kind is refused
        setq(o, o['quote'].replace('North Carolina :\u2021', 'North Carolina Smith'))
        for c in o['image_read']['changes']:
            if c['kind'] == 'mark':
                c['printed'] = 'Smith'
        self.assertIn('IMAGE_READ', codes(run(o)))

    def test_a_stale_scan_record_fails(self):
        r = record()
        e = dict(r['cs-rodes:0044'])
        e['corrections'] = e['corrections'][:2]
        r['cs-rodes:0044'] = e
        self.assertIn('IMAGE_READ', codes(run(self.ROD, record=r)))


if __name__ == '__main__':
    unittest.main()
