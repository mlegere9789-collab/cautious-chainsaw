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


if __name__ == '__main__':
    unittest.main()
