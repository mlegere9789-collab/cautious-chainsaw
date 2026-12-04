"""Tests of tools/bt/kit_digit_recheck.py on a synthetic page (no scan PDF needed): a page image with printed text is read by
the real tesseract pass; a stored quote with a misread figure (3,600 for 2,500) must be flagged, a faithful quote must not.
Run: python3 -I tests/governance/test_kit_digit_recheck.py"""
import os, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_digit_recheck as D
from PIL import Image, ImageDraw, ImageFont

LINES = ['The division, diminished as it had been by a loss of 2,500 men,',
         'was ordered forward on July 3d with the 19th Georgia and 1,800 muskets',
         'under Colonel Smith toward the Cemetery Hill line near the town.']


def make_page(path):
    font = ImageFont.load_default(size=40)
    im = Image.new('L', (2400, 700), 255)
    dr = ImageDraw.Draw(im)
    for i, t in enumerate(LINES):
        dr.text((60, 80 + i * 110), t, fill=0, font=font)
    im.save(path)
    return path


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.png = make_page(os.path.join(cls.tmp, 'page.png'))
        cls.im = Image.open(cls.png).convert('L')
        cls.words = D.page_words(cls.png, os.path.join(cls.tmp, 'tsv'))
        cls.wc = os.path.join(cls.tmp, 'words')
        os.makedirs(cls.wc)

    def run_q(self, q):
        return D.recheck_quote(q, self.words, self.im, self.wc, os.path.join(self.tmp, 'crop.png'))

    def test_numbers_in(self):
        self.assertEqual(D.numbers_in('loss of 3,600 men, July 3d'), [('3,600', '3600'), ('3', '3')])

    def test_misread_is_flagged(self):
        r = self.run_q('diminished as it had been by a loss of 3,600 men')
        self.assertTrue(r['located'])
        n = r['numbers'][0]
        self.assertTrue(n['verdict'].startswith('discrepancy'), n)
        self.assertEqual(n['second'], '2500')
        self.assertTrue(os.path.exists(os.path.join(self.tmp, 'crop.png')))

    def test_faithful_quote_is_ok(self):
        r = self.run_q('diminished as it had been by a loss of 2,500 men')
        self.assertEqual([n['verdict'] for n in r['numbers']], ['ok'])

    def test_day_and_ordinal(self):
        r = self.run_q('was ordered forward on July 3d with the 19th Georgia and 1,800 muskets')
        self.assertEqual([n['stored_digits'] for n in r['numbers']], ['3', '19', '1800'])
        self.assertEqual({n['verdict'] for n in r['numbers']}, {'ok'}, r['numbers'])
        r = self.run_q('was ordered forward on July 2d with the 18th Georgia and 1,800 muskets')
        bad = [n['stored_digits'] for n in r['numbers'] if n['verdict'].startswith('discrepancy')]
        self.assertEqual(bad, ['2', '18'])

    def test_unlocated(self):
        self.assertFalse(self.run_q('nothing of this appears on the page whatsoever 77')['located'])

    def test_deterministic(self):
        a = self.run_q('diminished as it had been by a loss of 3,600 men')
        b = self.run_q('diminished as it had been by a loss of 3,600 men')
        self.assertEqual(a, b)

    def test_classify_and_check(self):
        self.assertEqual(D.classify('3600', ['2500', '2500', '2500'], 90), 'discrepancy:high')
        self.assertEqual(D.classify('3600', ['3600', '2500', '2500'], 90), 'discrepancy:medium')
        self.assertEqual(D.classify('3600', ['3600', '3600', '2500'], 90), 'weak')
        self.assertEqual(D.classify('3600', ['3600'], 90), 'ok')
        d = [{'id': 'x:1', 'confidence': 'high', 'stored_number': '3,600'}]
        self.assertTrue(D.check(d, {}))
        self.assertFalse(D.check(d, {'x:1': {'verdict': 'OCR-NOISE'}}))
        self.assertTrue(D.check(d, {'x:1': {'verdict': 'CONFIRMED-MISREAD', 'stored': '3,600', 'correct': '2,500'}}))


if __name__ == '__main__':
    unittest.main()
