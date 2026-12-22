"""Mutation check of DIGITS_WAIVER_NOT_SCANNED (all source families, every quote mode) and ROW_ARITHMETIC (QC-SWEEP-4, digit scan of all families).

Each mutant is the source of the rule with one condition weakened; a small battery of cases that the rule must decide (fire / stay silent) runs against the original and every mutant. The original must pass the
battery, every mutant must fail it (a surviving mutant is a condition no case constrains).
Run: python3 -I tests/governance/test_digit_rules_mutation.py   (or pytest)"""
import os, re, sys, types, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TOOLS = os.path.join(ROOT, 'tools', 'bt')
sys.path.insert(0, TOOLS)


def load(fname, edits=()):
    src = open(os.path.join(TOOLS, fname), encoding='utf-8').read()
    for old, new in edits:
        assert old in src, 'mutation anchor missing: %r' % old
        src = src.replace(old, new, 1)
    m = types.ModuleType('mut_' + fname[:-3])
    m.__file__ = os.path.join(TOOLS, fname)
    exec(compile(src, fname, 'exec'), m.__dict__)
    return m


def ev(**kw):
    o = {'type': 'evidence', 'id': 't:0001', 'unit_id': 'u', 'field': 'strength', 'basis': 'report_text', 'tier': 'documented', 'as_of': '1863-07-02', 'source_id': 'NY-GB-1900', 'quote': '14 officers and 318 men.',
         'value': {'low': 332, 'high': 332, 'men': 'officers_and_men'}, 'waive_numbers': '332 is the sum of 14 + 318'}
    o.update(kw)
    return o


def battery_digits(M):
    f = lambda o, rec={}: 't:0001' in M.digits_waiver_findings([('t:0001', o)], rec)
    sha = lambda o: {'t:0001': {'sha': M.quote_sha(o['quote'])}}
    ok = True
    ok &= f(ev())                                                          # a state volume: not scanned
    ok &= f(ev(source_id='FOX-1889')) and f(ev(source_id='SHSP-04')) and f(ev(source_id='us-1c:0215'))
    ok &= f(ev(source_id='OR27-1', quote_mode='image_row')) and f(ev(source_id='OR27-1', quote_mode='ocr_corrected')) and f(ev(source_id='OR27-1'))
    ok &= f(ev(quote='fourteen officers and three hundred and eighteen men'))     # no digit in the quote: spelled numbers are misread too
    o = ev()
    ok &= not f(o, sha(o))                                                 # recorded: accepted
    o2 = ev(quote='14 officers and 319 men.')
    ok &= f(o2, sha(o))                                                    # the quote changed: the record is stale
    ok &= not f(ev(waive_numbers='the OCR prints 33; the scan prints 3'))  # the waiver says the scan was read
    ok &= not f(ev(source_id=None, basis='derived'))                       # a derived line quotes no page
    ok &= not f(ev(waive_numbers=None))                                    # no waiver: nothing to check
    return bool(ok)


DIGIT_MUTANTS = [
    ("only Official Records", [("or not o.get('source_id') or o.get('example')", "or not str(o.get('source_id') or '').startswith('OR27') or o.get('example')")]),
    ("exact mode only", [("or not o.get('source_id') or o.get('example'):", "or not o.get('source_id') or o.get('example') or (o.get('quote_mode') or 'exact') != 'exact':")]),
    ("quotes with a digit only", [("or not o.get('source_id') or o.get('example'):", "or not o.get('source_id') or o.get('example') or not re.search(r'\\d', str(o.get('quote') or '')):")]),
    ("a stale record accepted", [("r.get('sha') == quote_sha(o.get('quote'))", "isinstance(r, dict)")]),
    ("scan word ignored", [("if _SCAN_WORD.search(o['waive_numbers']):\n            continue", "pass")]),
    ("derived line demands a record", [("or not o.get('source_id') or o.get('example')", "or o.get('example')")]),
    ("record never consulted", [("if isinstance(r, dict) and r.get('sha') == quote_sha(o.get('quote')):\n            continue", "pass")]),
]


def cas(**kw):
    v = {'killed': {}, 'wounded': {}, 'missing': {}, 'total': None, 'period': '1863-07-01/1863-07-03'}
    v.update(kw)
    return ev(field='casualties', basis='casualty_return', waive_numbers=None, value=v)


def battery_rows(M):
    f = lambda o: 't:0001' in M.row_arithmetic_findings([('t:0001', o)])
    ok = True
    ok &= f(cas(killed={'officers': 1, 'enlisted': 6, 'total': 8}))
    ok &= not f(cas(killed={'officers': 1, 'enlisted': 6, 'total': 7}))
    ok &= f(cas(killed={'total': 2}, wounded={'total': 15}, missing={'total': 33}, total=20))
    ok &= not f(cas(killed={'total': 2}, wounded={'total': 15}, missing={'total': 3}, total=20))
    ok &= not f(cas(missing={'total': 457}, total=897, combined=[{'kinds': ['killed', 'wounded'], 'total': 440}]))
    ok &= f(cas(missing={'total': 457}, total=898, combined=[{'kinds': ['killed', 'wounded'], 'total': 440}]))
    ok &= not f(cas(killed={'officers': 1, 'enlisted': 27}, total=120, combined=[{'kinds': ['wounded', 'missing'], 'total': 92}]))
    ok &= f(cas(total=89, combined=[{'kinds': ['killed', 'wounded'], 'total': 89, 'officers': 7, 'enlisted': 83}]))
    ok &= f(cas(row=[130, 328, 308, 821], row_columns=['killed', 'wounded', 'missing', 'aggregate']))
    ok &= not f(cas(row=[130, 328, 308, 766], row_columns=['killed', 'wounded', 'missing', 'aggregate']))
    ok &= not f(cas(total=100))
    ok &= f(ev(field='guns', value={'pieces': [{'printed': 'a', 'count': 6}, {'printed': 'b', 'count': 5}], 'total': 12, 'state': 'present'}, waive_numbers=None))
    ok &= not f(ev(field='guns', value={'pieces': [{'printed': 'a', 'count': 6}, {'printed': 'b', 'count': None}], 'total': 12, 'state': 'present'}, waive_numbers=None))
    ok &= f(ev(field='horses', value={'present': 100, 'serviceable': 90, 'unserviceable': 11}, waive_numbers=None))
    ok &= not f(ev(field='horses', value={'present': 100, 'serviceable': 90, 'unserviceable': 10}, waive_numbers=None))
    ok &= f(ev(field='strength', value={'low': 100, 'high': 100, 'men': 'aggregate', 'row': [60, 41, 100], 'identity': {'sum': [0, 1], 'equals': 2}}, waive_numbers=None))
    o = cas(killed={'total': 130}, wounded={'total': 328}, missing={'total': 308}, total=820)
    o['waive_numbers'] = 'the printed row does not add: 130+328+308 is 766, the printed aggregate is 820'
    ok &= not f(o)
    o = cas(killed={'total': 115}, wounded={'total': 429}, missing={'total': 284}, total=838)
    o['tier'] = 'inferred'
    ok &= f(o)
    for mode in ('exact', 'ocr_corrected', 'image_row'):
        o = cas(killed={'total': 115}, wounded={'total': 429}, missing={'total': 284}, total=838)
        o['quote_mode'] = mode
        ok &= f(o)
    return bool(ok)


ROW_MUTANTS = [
    ("kind officers+enlisted unchecked", [("if None not in (of, en, tt) and of + en != tt:\n                    msgs.append('%s: officers", "if False:\n                    msgs.append('%s: officers")]),
    ("kinds-sum unchecked", [("if parts != tot:", "if False:")]),
    ("combined kinds not replaced", [("parts = sum(x for k, x in kt.items() if k not in covered) + sum(c['total'] for c in comb)", "parts = sum(kt.values())")]),
    ("combined figure unchecked", [("if None not in (of, en, tt) and of + en != tt:\n                    msgs.append('combined", "if False:\n                    msgs.append('combined")]),
    ("row aggregate unchecked", [("if _int(agg) is not None and parts != agg:", "if False:")]),
    ("strength identity unchecked", [("sum(cells) != eq:", "False:")]),
    ("gun counts unchecked", [("sum(cs) != tt:", "False:")]),
    ("a missing gun count counted as 0", [("if tt is not None and ps and None not in cs and", "if tt is not None and ps and")]),
    ("horses unchecked", [("if None not in (pr, sv, un) and sv + un != pr:", "if False:")]),
    ("waiver ignored", [("if msgs and not isinstance(o.get('waive_numbers'), str):", "if msgs:")]),
    ("waiver excuses everything even a bare flag", [("if msgs and not isinstance(o.get('waive_numbers'), str):", "if msgs and not o.get('waive_numbers') is None and False:")]),
    ("only documented lines", [("if o.get('type') != 'evidence' or v is None:", "if o.get('type') != 'evidence' or v is None or o.get('tier') != 'documented':")]),
    ("only exact quotes", [("if o.get('type') != 'evidence' or v is None:", "if o.get('type') != 'evidence' or v is None or (o.get('quote_mode') or 'exact') != 'exact':")]),
]


def survives(battery, module):
    try:
        return battery(module)
    except Exception:                                   # a mutant that crashes is killed too
        return False


class Mutation(unittest.TestCase):
    def test_the_originals_pass_their_batteries(self):
        self.assertTrue(battery_digits(load('kit_evidence_qc12.py')))
        self.assertTrue(battery_rows(load('kit_evidence_rowsum.py')))

    def test_every_digits_waiver_mutant_is_killed(self):
        for name, edits in DIGIT_MUTANTS:
            self.assertFalse(survives(battery_digits, load('kit_evidence_qc12.py', edits)), 'surviving mutant: ' + name)

    def test_every_row_arithmetic_mutant_is_killed(self):
        for name, edits in ROW_MUTANTS:
            self.assertFalse(survives(battery_rows, load('kit_evidence_rowsum.py', edits)), 'surviving mutant: ' + name)


if __name__ == '__main__':
    unittest.main()
