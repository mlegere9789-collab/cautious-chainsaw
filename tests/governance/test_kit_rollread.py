"""Tests of the roll-page reading mode (tools/bt/kit_rollread.py): the rows of a printed roll read from the scan into one text, the evidence lines made from the rows, and the checks that keep the reading honest.

A roll is built here from a synthetic page (a table drawn with PIL, saved as a one-page PDF) in a scratch tree, so that every step runs for real: the row starts of the name column, the bands, the reading text,
the record with its hashes, the crops, the static and the page verification, the claims and the lines. The kit's own three readings (Bates vol. 1 and 3, the Wisconsin roster) are checked as they stand:
text, record and crops agree, every line of the group file that quotes a reading quotes one row of it at its offset.
Run: python3 -I tests/governance/test_kit_rollread.py"""
import copy, json, os, shutil, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_rollread as R

EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')


# --- a synthetic page ------------------------------------------------------------------------------------------------------------------------------
def make_page(path, rows, shift=0):
    """A PDF of one page, 300 dpi: a header rule, then `rows` as (y, name, rank, date, remark) lines in four columns. Returns the page size."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('L', (1400, 1000), 235)
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 26)
    except OSError:
        f = ImageFont.load_default()
    d.line([(100, 200), (1300, 200)], fill=0, width=3)
    for x in (380, 480, 640):
        d.line([(x, 205), (x, 900)], fill=0, width=2)
    for y, name, rank, date, remark in rows:
        y += shift
        d.text((110, y), name, fill=0, font=f)
        d.text((395, y), rank, fill=0, font=f)
        d.text((492, y), date, fill=0, font=f)
        d.text((655, y), remark, fill=0, font=f)
    im.save(path, 'PDF', resolution=300.0)
    return im.size


ROWS = [(260, 'John Smith', 'Capt.', 'Aug. 5, 1861', 'Mustered out with regiment, July 1, 1865'),
        (330, 'William Jones', '1st Lt.', 'Aug. 5, 1861', 'Discharged March 3, 1863'),
        (400, 'Henry Brown', '2d Lt.', 'Sept. 9, 1861', 'Promoted to Capt., Nov. 1, 1864')]


def spec_for(roll, pdf_rel, claims=True):
    cl1 = {'unit_id': 'u-1', 'name': 'John Smith', 'rank': 'Captain', 'rank_printed': 'Capt.', 'role': 'company', 'company': 'A', 'event': 'other', 'as_of': R.BATTLE_FIRST + '/' + R.BATTLE_LAST, 'tier': 'inferred',
           'from': {'date': '1861-08-05', 'text': 'Aug. 5, 1861'}, 'to': {'date': '1865-07-01', 'text': 'Mustered out with regiment, July 1, 1865'}, 'how_from': 'muster'}
    rows = []
    for i, (y, n, rk, dt, rm) in enumerate(ROWS):
        row = {'cells': {'name': n, 'rank': rk, 'date': dt, 'remarks': rm}}
        if claims and i == 0:
            row['claim'] = copy.deepcopy(cl1)
        rows.append(row)
    return {'roll_id': roll, 'title': 'Test roll', 'volume': 'Test volume', 'citation': 'Test volume, the roll of a test regiment', 'pdf': pdf_rel, 'dpi': 300,
            'intro': ['Roll reading: a synthetic page.'],
            'cell_order': ['name', 'rank', 'date', 'remarks'],
            'pages': [{'pdf_page': 1, 'printed_page': '7', 'heading': 'THE TEST REGIMENT, [the test regiment]', 'tables': [
                {'heading': 'COMPANY A. RECRUITED NOWHERE.', 'label': 'company A', 'x': [90, 1320], 'name_x': [105, 370], 'y': [215, 980], 'take': 3, 'rows': rows}]}]}


class Scratch(unittest.TestCase):
    """A scratch tree that the tool treats as the repository root (ROOT and ROLL_DIR are module attributes)."""

    def setUp(self):
        self.td = tempfile.mkdtemp(prefix='rollread-test-')
        self.saved = (R.ROOT, R.ROLL_DIR, R.AGREE_MIN, R.tess_text)
        R.ROOT = self.td
        os.makedirs(os.path.join(self.td, R.ROLL_DIR))
        os.makedirs(os.path.join(self.td, 'vol'))
        self.pdf_rel = 'vol/test.pdf'
        make_page(os.path.join(self.td, self.pdf_rel), ROWS)
        R.AGREE_MIN = 0.0                                              # the engine is not what these tests are about; a test of the gate patches it
        R.tess_text = lambda img, scale=1: ''

    def tearDown(self):
        R.ROOT, R.ROLL_DIR, R.AGREE_MIN, R.tess_text = self.saved
        shutil.rmtree(self.td, ignore_errors=True)

    def write_spec(self, spec):
        R.dump_json(spec, R.roll_path(spec['roll_id'], '.spec.json'))

    def build(self, claims=True, **kw):
        spec = spec_for('t1', self.pdf_rel, claims)
        spec.update(kw)
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 0)
        return spec


# --- the geometry of the rows ---------------------------------------------------------------------------------------------------------------------
class Geometry(Scratch):
    def test_row_starts_one_per_row_of_the_name_column(self):
        im = R.render_gray(os.path.join(self.td, self.pdf_rel), 1, 300)
        st = R.row_starts(im, (105, 370), 215, 980)
        self.assertEqual(len(st), 3)
        for s, (y, *_x) in zip(st, ROWS):
            self.assertLessEqual(abs(s - y), 14)

    def test_a_speck_is_not_a_row(self):
        from PIL import Image, ImageDraw
        im = R.render_gray(os.path.join(self.td, self.pdf_rel), 1, 300)
        d = ImageDraw.Draw(im)
        d.rectangle([200, 560, 204, 563], fill=0)                      # a dot of the scan in the name column, 4 px high
        d.rectangle([400, 560, 404, 563], fill=0)                      # and one beside it in the rank column
        self.assertEqual(len(R.row_starts(im, (105, 370), 215, 980)), 3)

    def test_a_line_of_the_name_column_without_ink_in_the_next_columns_is_not_a_row(self):
        im = R.render_gray(os.path.join(self.td, self.pdf_rel), 1, 300)
        from PIL import ImageDraw
        ImageDraw.Draw(im).rectangle([110, 600, 340, 622], fill=0)      # a heading line in the name column: ink, no rank, no date
        self.assertEqual(len(R.row_starts(im, (105, 370), 215, 980, check_x=(390, 470))), 3)
        self.assertEqual(len(R.row_starts(im, (105, 370), 215, 980, check_x='none')), 4)

    def test_bands_tile_the_table_and_the_last_row_ends_at_y_end(self):
        b = R.band_boxes([300, 400, 500], [90, 1320], 900)
        self.assertEqual(b[0][0], 90)
        self.assertEqual(b[0][3], 400 + 4)                              # to 4 px below the first line of the next row
        self.assertEqual(b[2][3], 900)
        self.assertEqual([x[1] for x in b], [295, 395, 495])

    def test_take_ends_the_last_row_at_the_next_start(self):
        spec = spec_for('t1', self.pdf_rel)
        spec['pages'][0]['tables'][0]['rows'] = spec['pages'][0]['tables'][0]['rows'][:2]
        spec['pages'][0]['tables'][0]['take'] = 2
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 0)
        rec = R.load_json(R.roll_path('t1', '.record.json'))
        last = rec['pages'][0]['tables'][0]['rows'][1]['box']
        nxt = R.row_starts(R.render_gray(os.path.join(self.td, self.pdf_rel), 1, 300), (105, 370), 215, 980)[2]
        self.assertEqual(last[3], nxt + 4)

    def test_a_wrong_number_of_rows_is_refused_and_nothing_is_written(self):
        spec = spec_for('t1', self.pdf_rel)
        spec['pages'][0]['tables'][0]['take'] = 3
        spec['pages'][0]['tables'][0]['rows'].append({'cells': {'name': 'A Fourth Man', 'rank': 'Capt.', 'date': 'Jan. 1, 1862', 'remarks': 'x'}})
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 1)
        self.assertFalse(os.path.exists(R.roll_path('t1', '.txt')))


# --- the reading text -----------------------------------------------------------------------------------------------------------------------------
class Text(Scratch):
    def test_one_line_per_row_in_print_order_with_the_ditto_expansion_in_brackets(self):
        spec = spec_for('t1', self.pdf_rel, False)
        spec['pages'][0]['tables'][0]['rows'][1]['cells']['rank'] = 'do. [Capt.]'
        text, spans, heads = R.build_text(spec)
        lines = text.split('\n')
        self.assertEqual(lines[0], 'Roll reading: a synthetic page.')
        self.assertTrue(lines[1].startswith('== Test volume p. 7 (pdf page 1). THE TEST REGIMENT'))
        self.assertEqual(lines[3], 'John Smith Capt. Aug. 5, 1861 Mustered out with regiment, July 1, 1865')
        self.assertEqual(lines[4], 'William Jones do. [Capt.] Aug. 5, 1861 Discharged March 3, 1863')
        a, b = spans[(1, 0, 1)]
        self.assertEqual(text[a:b], lines[4])
        ha, hb = heads[1]
        self.assertEqual(text[ha:hb], lines[1])

    def test_printed_part_drops_the_readers_expansions(self):
        self.assertEqual(R.printed_part('do. [Lt. Col.]'), 'do.')
        self.assertEqual(R.printed_part('[Captains.]'), '')
        self.assertEqual(R.printed_part('Capt.'), 'Capt.')

    def test_an_empty_cell_leaves_no_double_space(self):
        self.assertEqual(R.row_text({'name': 'A B', 'rank': '', 'date': "May 1, '61.", 'remarks': 'x'}, ['name', 'rank', 'date', 'remarks']), "A B May 1, '61. x")


# --- the second reading ---------------------------------------------------------------------------------------------------------------------------
class SecondReading(unittest.TestCase):
    def test_a_token_the_engine_does_not_read_is_listed(self):
        share, miss = R.agreement('John Smith Capt. Aug. 5, 1861 Discharged March 3, 1863', 'John Smith Capt Aug 5 1861 Discharged')
        self.assertLess(share, 1.0)
        self.assertIn('march', miss)

    def test_a_figure_is_read_when_its_digits_stand_in_a_run_of_the_engines_digits(self):
        share, miss = R.agreement("Oct. 4, '61, Resigned", "Oct. 4.761. Resigned")
        self.assertEqual(miss, [])

    def test_small_engine_errors_on_a_letter_do_not_count_against_the_reader(self):
        share, miss = R.agreement('Wounded at Fredericksburg', 'Wouuded at Fredericksbnrg')
        self.assertEqual(share, 1.0)

    def test_a_row_the_engine_cannot_read_is_refused_unless_the_reader_says_he_looked(self):
        R.AGREE_MIN = 0.8
        R.tess_text = lambda img, scale=1: 'xx yy zz'
        spec = spec_for('t1', self.pdf_rel, False)
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 1)
        self.assertFalse(os.path.exists(R.roll_path('t1', '.txt')))
        # --accept writes the unread tokens as looked_at; the build then goes through
        self.assertEqual(R.build('t1', quiet=True, accept={'1/0/0', '1/0/1', '1/0/2'}), 0)
        spec = R.load_json(R.roll_path('t1', '.spec.json'))
        self.assertTrue(all(r.get('looked_at') for r in spec['pages'][0]['tables'][0]['rows']))

    def test_looking_at_other_tokens_does_not_excuse_the_row(self):
        R.AGREE_MIN = 0.8
        R.tess_text = lambda img, scale=1: 'xx yy zz'
        spec = spec_for('t1', self.pdf_rel, False)
        for r in spec['pages'][0]['tables'][0]['rows']:
            r['looked_at'] = ['unrelated']
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 1)

    pdf_rel = 'vol/test.pdf'

    def setUp(self):
        self.td = tempfile.mkdtemp(prefix='rollread-test-')
        self.saved = (R.ROOT, R.ROLL_DIR, R.AGREE_MIN, R.tess_text)
        R.ROOT = self.td
        os.makedirs(os.path.join(self.td, R.ROLL_DIR))
        os.makedirs(os.path.join(self.td, 'vol'))
        make_page(os.path.join(self.td, self.pdf_rel), ROWS)

    def tearDown(self):
        R.ROOT, R.ROLL_DIR, R.AGREE_MIN, R.tess_text = self.saved
        shutil.rmtree(self.td, ignore_errors=True)

    def write_spec(self, spec):
        R.dump_json(spec, R.roll_path(spec['roll_id'], '.spec.json'))


# --- the record and its checks --------------------------------------------------------------------------------------------------------------------
class Record(Scratch):
    def test_build_writes_text_record_and_the_crop_of_each_claimed_row(self):
        self.build()
        rec = R.load_json(R.roll_path('t1', '.record.json'))
        self.assertEqual(rec['rows'], 3)
        self.assertEqual(rec['rows_with_claim'], 1)
        rows = rec['pages'][0]['tables'][0]['rows']
        self.assertEqual([bool(r.get('crop')) for r in rows], [True, False, False])
        self.assertTrue(os.path.isfile(os.path.join(self.td, rows[0]['crop']['file'])))
        self.assertEqual(R.verify_static('t1'), [])
        self.assertEqual(R.verify_pages('t1'), ('ok', []))

    def test_the_text_is_changed(self):
        self.build()
        p = R.roll_path('t1', '.txt')
        s = open(p, encoding='utf-8').read().replace('Discharged', 'Discharged!')
        open(p, 'w', encoding='utf-8', newline='').write(s)
        e = R.verify_static('t1')
        self.assertTrue(any('not the one the spec builds' in x for x in e), e)
        self.assertTrue(any('sha256 of the record' in x for x in e), e)

    def test_a_crop_is_replaced(self):
        from PIL import Image
        self.build()
        rec = R.load_json(R.roll_path('t1', '.record.json'))
        f = os.path.join(self.td, rec['pages'][0]['tables'][0]['rows'][0]['crop']['file'])
        Image.new('L', (50, 20), 255).save(f)
        self.assertTrue(any('stated sha256' in x for x in R.verify_static('t1')))

    def test_a_crop_is_missing(self):
        self.build()
        rec = R.load_json(R.roll_path('t1', '.record.json'))
        os.remove(os.path.join(self.td, rec['pages'][0]['tables'][0]['rows'][0]['crop']['file']))
        self.assertTrue(any('is missing' in x for x in R.verify_static('t1')))

    def test_the_spec_is_edited_after_the_build(self):
        self.build()
        spec = R.load_json(R.roll_path('t1', '.spec.json'))
        spec['pages'][0]['tables'][0]['rows'][1]['cells']['remarks'] = 'Discharged March 3, 1864'
        self.write_spec(spec)
        e = R.verify_static('t1')
        self.assertTrue(any('not the one the spec builds' in x for x in e), e)

    def test_a_row_with_a_claim_and_no_crop_is_an_error(self):
        self.build()
        spec = R.load_json(R.roll_path('t1', '.spec.json'))
        spec['pages'][0]['tables'][0]['rows'][2]['claim'] = copy.deepcopy(spec['pages'][0]['tables'][0]['rows'][0]['claim'])
        self.write_spec(spec)
        self.assertTrue(any('with a claim has a crop' in x for x in R.verify_static('t1')))

    def test_a_reader_who_did_not_look_at_a_low_row_is_caught_in_the_record(self):
        self.build()
        rec = R.load_json(R.roll_path('t1', '.record.json'))
        r = rec['pages'][0]['tables'][0]['rows'][1]
        r['agreement'], r['looked_at'] = 0.2, []
        rec['agree_min'] = 0.8
        R.dump_json(rec, R.roll_path('t1', '.record.json'))
        self.assertTrue(any('did not say he looked' in x for x in R.verify_static('t1')))

    def test_the_page_is_not_the_page_that_was_read(self):
        self.build()
        make_page(os.path.join(self.td, self.pdf_rel), ROWS, shift=9)         # the same volume re-scanned: rows 9 px lower
        st, e = R.verify_pages('t1')
        self.assertEqual(st, 'FAIL')
        self.assertTrue(e)

    def test_another_volume_is_refused(self):
        self.build()
        make_page(os.path.join(self.td, self.pdf_rel), ROWS[:2])
        st, e = R.verify_pages('t1')
        self.assertEqual(st, 'FAIL')
        self.assertTrue(any('sha256' in x for x in e))

    def test_a_volume_that_is_not_held_is_listed_not_failed(self):
        self.build()
        os.remove(os.path.join(self.td, self.pdf_rel))
        self.assertEqual(R.verify_pages('t1'), ('pdf_missing', []))


# --- the claims -----------------------------------------------------------------------------------------------------------------------------------
ROW = 'John Smith Capt. Aug. 5, 1861 Mustered out with regiment, July 1, 1865'


def claim(**kw):
    c = {'unit_id': 'u-1', 'name': 'John Smith', 'rank': 'Captain', 'rank_printed': 'Capt.', 'role': 'company', 'company': 'A', 'event': 'other', 'as_of': '1863-07-01/1863-07-03', 'tier': 'inferred',
         'from': {'date': '1861-08-05', 'text': 'Aug. 5, 1861'}, 'to': {'date': '1865-07-01', 'text': 'Mustered out with regiment, July 1, 1865'}, 'how_from': 'muster'}
    c.update(kw)
    return c


class Claims(unittest.TestCase):
    def test_a_sound_claim_has_no_error(self):
        self.assertEqual(R.claim_errors(claim(), ROW), [])

    def test_the_printed_rank_must_be_in_the_row(self):
        self.assertTrue(R.claim_errors(claim(rank_printed='Maj.'), ROW))

    def test_the_name_must_be_in_the_row_as_printed(self):
        self.assertTrue(R.claim_errors(claim(name='Jno. Smith'), ROW))

    def test_a_dated_text_must_print_the_date_the_claim_states(self):
        self.assertTrue(any('prints' in e for e in R.claim_errors(claim(**{'from': {'date': '1861-08-06', 'text': 'Aug. 5, 1861'}}), ROW)))
        self.assertTrue(any('prints' in e for e in R.claim_errors(claim(to={'date': '1864-07-01', 'text': 'Mustered out with regiment, July 1, 1865'}), ROW)))

    def test_a_dated_text_must_be_in_the_row(self):
        self.assertTrue(any('not in the row' in e for e in R.claim_errors(claim(**{'from': {'date': '1861-08-05', 'text': 'Aug. 6, 1861'}}), ROW)))

    def test_the_rank_must_be_held_before_the_battle(self):
        e = R.claim_errors(claim(**{'from': {'date': '1863-07-01', 'text': 'July 1, 1863'}}), ROW.replace('Aug. 5, 1861', 'July 1, 1863'))
        self.assertTrue(any('not before' in x for x in e), e)

    def test_the_service_must_run_past_the_battle(self):
        row = 'John Smith Capt. Aug. 5, 1861 Discharged July 2, 1863'
        e = R.claim_errors(claim(to={'date': '1863-07-02', 'text': 'Discharged July 2, 1863'}), row)
        self.assertTrue(any('not after 3 July 1863' in x for x in e), e)
        row = 'John Smith Capt. Aug. 5, 1861 Discharged July 3, 1863'
        self.assertTrue(R.claim_errors(claim(to={'date': '1863-07-03', 'text': 'Discharged July 3, 1863'}), row))
        row = 'John Smith Capt. Aug. 5, 1861 Discharged July 4, 1863'
        self.assertEqual(R.claim_errors(claim(to={'date': '1863-07-04', 'text': 'Discharged July 4, 1863'}), row), [])

    def test_an_event_needs_its_words_in_the_row(self):
        self.assertTrue(any('event_text' in e for e in R.claim_errors(claim(event='wounded'), ROW)))
        row = ROW + ' wnd. Gettysburg'
        self.assertEqual(R.claim_errors(claim(event='wounded', event_text='wnd. Gettysburg'), row), [])
        self.assertTrue(R.claim_errors(claim(event='wounded', event_text='wnd. Antietam'), row))

    def test_a_one_day_claim_is_the_day_the_row_prints_for_the_event(self):
        row = 'John Smith Capt. Aug. 5, 1861 Killed at Gettysburg, Pa., July 1, 1863.'
        ok = claim(event='killed', event_text='Killed at Gettysburg, Pa., July 1, 1863', event_date='1863-07-01', as_of='1863-07-01',
                   to={'date': '1863-07-01', 'text': 'Killed at Gettysburg, Pa., July 1, 1863'})
        self.assertEqual(R.claim_errors(ok, row), [])
        self.assertTrue(R.claim_errors(dict(ok, as_of='1863-07-02'), row))                            # another day than the event's
        self.assertTrue(R.claim_errors(dict(ok, event_date='1863-07-02'), row))
        self.assertTrue(R.claim_errors(dict(ok, to={'date': '1863-06-30', 'text': 'Aug. 5, 1861'}), row))   # service ended before the day of the event

    def test_a_span_must_be_the_three_days(self):
        self.assertTrue(R.claim_errors(claim(as_of='1863-07-01/1863-07-02'), ROW))

    def test_a_span_claim_of_tier_inferred_needs_both_bounds(self):
        c = claim()
        del c['to']
        self.assertTrue(any('"from" and "to"' in e for e in R.claim_errors(c, ROW)))

    def test_a_documented_claim_needs_an_event(self):
        self.assertTrue(any('documented' in e for e in R.claim_errors(claim(tier='documented'), ROW)))

    def test_quote_end_must_be_in_the_row(self):
        self.assertTrue(R.claim_errors(claim(quote_end='nowhere in the row'), ROW))
        self.assertEqual(R.claim_errors(claim(quote_end='Aug. 5, 1861'), ROW), [])

    def test_parse_date(self):
        self.assertEqual(R.parse_date("Nov. 27, '61,"), '1861-11-27')
        self.assertEqual(R.parse_date('July 1, 1865.'), '1865-07-01')
        self.assertEqual(R.parse_date('Sept. 13, 1861'), '1861-09-13')
        self.assertEqual(R.parse_date("to 2d Lt., Aug. 28, '62—to"), '1862-08-28')
        self.assertEqual(R.parse_date("Nov. 23,'63—com."), '1863-11-23')
        self.assertEqual(R.parse_date("Mar. 4, 63."), '1863-03-04')
        self.assertIsNone(R.parse_date('Promoted to Capt.'))
        self.assertIsNone(R.parse_date("Feb. 30, '62"))


# --- the lines ------------------------------------------------------------------------------------------------------------------------------------
class Lines(Scratch):
    def test_the_line_quotes_its_row_at_its_offset_and_anchors_the_heading(self):
        self.build()
        (o,) = R.evidence_lines('t1', 'g:0001')
        text = open(R.roll_path('t1', '.txt'), encoding='utf-8', newline='').read()
        self.assertEqual(text[o['offset']:o['offset'] + len(o['quote'])], o['quote'])
        self.assertEqual(o['quote'], ROW)
        self.assertNotIn('\n', o['quote'])
        self.assertEqual(o['source_id'], 'g:0001')
        self.assertEqual({a['text'][:2] for a in o['anchor']}, {'==', 'CO'})
        for a in o['anchor']:
            self.assertEqual(text[a['offset']:a['offset'] + len(a['text'])], a['text'])
        self.assertEqual((o['field'], o['basis'], o['tier'], o['part'], o['printed_page']), ('officer', 'state_volume', 'inferred', None, None))
        self.assertEqual(o['value']['company'], 'A')
        self.assertIn('The roll does not say on which of the days', o['note'])
        self.assertNotIn('tesseract', o['note'].lower())
        self.assertNotIn('tmp/', o['note'])

    def test_quote_end_cuts_the_quote_inside_the_row(self):
        spec = self.build()
        spec['pages'][0]['tables'][0]['rows'][0]['claim']['quote_end'] = 'Aug. 5, 1861'
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 0)
        (o,) = R.evidence_lines('t1', 'g:0001')
        self.assertEqual(o['quote'], 'John Smith Capt. Aug. 5, 1861')

    def test_omit_company_leaves_the_key_out(self):
        spec = self.build()
        spec['pages'][0]['tables'][0]['rows'][0]['claim']['omit_company'] = True
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 0)
        (o,) = R.evidence_lines('t1', 'g:0001')
        self.assertNotIn('company', o['value'])

    def test_a_claim_that_the_row_does_not_bear_stops_the_lines(self):
        spec = self.build()
        spec['pages'][0]['tables'][0]['rows'][0]['claim']['rank_printed'] = 'Col.'
        self.write_spec(spec)
        self.assertEqual(R.build('t1', quiet=True), 0)
        with self.assertRaises(SystemExit):
            R.evidence_lines('t1', 'g:0001')

    def test_the_notes_say_only_what_the_row_prints(self):
        spec = self.build()
        c = spec['pages'][0]['tables'][0]['rows'][0]['claim']
        vnote, note = R.claim_notes(spec, spec['pages'][0], spec['pages'][0]['tables'][0], spec['pages'][0]['tables'][0]['rows'][0], c)
        self.assertIn('1861-08-05', vnote)
        self.assertLessEqual(len(vnote), 300)
        self.assertIn('no remark of a promotion', note)
        self.assertIn('printed page 7, company A', note)
        c['how_from'] = 'promo'
        self.assertIn('the remarks print how he came to the rank', R.claim_notes(spec, spec['pages'][0], spec['pages'][0]['tables'][0], spec['pages'][0]['tables'][0]['rows'][0], c)[1])


# --- the readings of the kit ----------------------------------------------------------------------------------------------------------------------
class TheKit(unittest.TestCase):
    ROLLS = ('bates1-11pa', 'bates3-90pa', 'wis1886-7wi')

    def test_text_record_and_crops_agree(self):
        for roll in self.ROLLS:
            self.assertEqual(R.verify_static(roll), [], roll)

    def test_every_roll_has_its_counts(self):
        for roll in self.ROLLS:
            rec = R.load_json(R.roll_path(roll, '.record.json'))
            spec = R.load_json(R.roll_path(roll, '.spec.json'))
            n = sum(len(tb['rows']) for pg in spec['pages'] for tb in pg['tables'])
            self.assertEqual(rec['rows'], n)
            tagged = sum(1 for pg in spec['pages'] for tb in pg['tables'] for r in tb['rows'] if r.get('claim') or r.get('skip'))
            self.assertEqual(tagged, n, '%s: every row is entered or has the reason it is not' % roll)
            for pg in spec['pages']:
                for tb in pg['tables']:
                    for r in tb['rows']:
                        if r.get('skip'):
                            self.assertIn(r['skip'], ('before', 'after', 'nco', 'same_man', 'undetermined'))

    def test_every_line_that_quotes_a_reading_quotes_one_row_at_its_offset(self):
        src = {}
        lines = []
        with open(os.path.join(EV, 'us-1c.jsonl'), encoding='utf-8') as f:
            for ln in f:
                if not ln.strip():
                    continue
                o = json.loads(ln)
                if o.get('type') == 'source' and 'roll-reads/' in o.get('local_path', ''):
                    src[o['id']] = o
                elif o.get('type') == 'evidence' and o.get('source_id') in src:
                    lines.append(o)
        self.assertEqual(len(src), 3)
        self.assertGreaterEqual(len(lines), 90)
        for sid, o in src.items():
            self.assertEqual(R.sha256_file(os.path.join(ROOT, o['local_path'])), o['sha256'], sid)
        for o in lines:
            text = open(os.path.join(ROOT, src[o['source_id']]['local_path']), encoding='utf-8', newline='').read()
            q = o['quote']
            self.assertEqual(text[o['offset']:o['offset'] + len(q)], q, o['id'])
            self.assertNotIn('\n', q, o['id'])
            self.assertTrue(o['offset'] == 0 or text[o['offset'] - 1] == '\n', '%s starts at the head of a row' % o['id'])
            self.assertIn(o['value']['name'], q, o['id'])
            self.assertEqual(o['field'], 'officer')
            self.assertEqual(o['basis'], 'state_volume')
            self.assertEqual(o['tier'], 'inferred')
            for a in o['anchor']:
                self.assertEqual(text[a['offset']:a['offset'] + len(a['text'])], a['text'], o['id'])

    def test_a_line_names_a_row_with_a_crop(self):
        """every line of a reading has the crop of its row in the record, found by the row's text"""
        for roll in self.ROLLS:
            spec = R.load_json(R.roll_path(roll, '.spec.json'))
            rec = R.load_json(R.roll_path(roll, '.record.json'))
            n = 0
            for prec, pg in zip(rec['pages'], spec['pages']):
                for trec, tb in zip(prec['tables'], pg['tables']):
                    for rr, row in zip(trec['rows'], tb['rows']):
                        if row.get('claim'):
                            n += 1
                            self.assertTrue(rr['crop']['file'].startswith('docs/battle-theatre/GOVERNANCE/horde/ws-kit/roll-reads/'))
                            self.assertTrue(os.path.isfile(os.path.join(ROOT, rr['crop']['file'])))
            self.assertEqual(n, rec['rows_with_claim'])


class TheChecker(unittest.TestCase):
    """the group checker reads a declared reading: its record must agree with its text (code DECLARE), and the lines that quote it are judged like any other line"""

    @classmethod
    def setUpClass(cls):
        import kit_evidence_check as C
        cls.C = C
        cls.path = os.path.join(EV, 'us-1c.jsonl')

    def errors(self, R_):
        return [(e['id'], e['code'], e['msg']) for e in R_.errors]

    def test_the_kits_group_file_passes_with_the_three_readings_declared(self):
        res = self.C.check_group('us-1c', self.path, False, False, True)
        self.assertEqual(self.errors(res), [])
        self.assertEqual(sum(1 for sid, rec in res.declared.items() if 'roll-reads/' in (rec.get('local_path') or '')), 3)

    def test_a_reading_whose_record_does_not_agree_is_refused_at_its_source_line(self):
        saved = R.verify_static
        R.verify_static = lambda roll: ['%s: the reading text is not the one the spec builds' % roll] if roll == 'bates1-11pa' else saved(roll)
        try:
            res = self.C.check_group('us-1c', self.path, False, False, False)
        finally:
            R.verify_static = saved
        errs = [e for e in self.errors(res) if e[1] == 'DECLARE']
        self.assertEqual(len(errs), 1, errs)
        self.assertIn('roll reading: bates1-11pa', errs[0][2])

    def test_the_lines_of_a_refused_reading_do_not_stand(self):
        saved = R.verify_static
        R.verify_static = lambda roll: ['x'] if roll == 'bates3-90pa' else saved(roll)
        try:
            res = self.C.check_group('us-1c', self.path, False, False, False)
        finally:
            R.verify_static = saved
        errs = self.errors(res)
        self.assertEqual(sum(1 for e in errs if e[1] == 'SOURCE'), 33, 'the 33 lines of the Ninetieth that cite the refused reading are errors (source not declared)')
        self.assertEqual(sum(1 for e in errs if e[1] == 'GAP'), 2, 'and so are the two gaps that name it among what they searched')

if __name__ == '__main__':
    unittest.main()
