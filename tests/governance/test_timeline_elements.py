"""Tests for the element extension of tools/bt/merge_timeline_verification.py (DEC-TLV-ELEMENTS, 2026-12-20): every row is read as atomic elements (sub-claims), each with its
own tier, quotes, re-read result and a visible status; unsupported elements are explicit gaps. The row rule (v4) is NOT touched: a row is verified only when every element of
its seed claim is documented and supported; the element result is additional information and can only add blockers. Run: python3 -I tests/governance/test_timeline_elements.py"""
import copy, hashlib, json, os, sys, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import merge_timeline_verification as M

def cit(key, sid='OR27', **kw):
    return dict({'key': key, 'source_id': sid, 'quote': 'x', 'text_offset': 0, 'text_offset_end': 1, 'source_file': 'nope', 'report_id': 'R1', 'printed_page': '9'}, **kw)

def sub(n, tier='documented', support='supported', cites=('c1',), claim=None, **kw):
    return dict({'n': n, 'claim': claim or 'claim %d' % n, 'tier': tier, 'support': support, 'citations': list(cites)}, **kw)

def rec(subs, cites=None, **kw):
    r = {'id': 'T9-001', 'shard': 'tl-01', 'verdict': 'confirmed', 'default': None, 'scenarios': [], 'remains_unsupported': [], 'sub_claims': subs,
         'citations': cites if cites is not None else [cit('c1'), cit('c2', 'MEADE-LL-v2'), cit('c3', 'WIKI-X')]}
    r.update(kw); return r

SEED = {'id': 'T9-001', 'tier': 'documented', 'text_raw': 'Jul 1 | Hill | Unit | does a thing | documented'}

def run(corr, seed=SEED, ok=True, decomp=None, overlay=None):
    orig = M.check_quote
    def fake(c, cache, stats):
        if not c.get('source_file'): return False, 'source file not present: None'
        return (ok(c) if callable(ok) else ok), ('ok' if (ok(c) if callable(ok) else ok) else 'quote not found at the stored offsets')
    M.check_quote = fake
    try:
        return M.evaluate(corr, seed, {}, {'hits': 0, 'misses': 0}, overlay, decomp=decomp)
    finally:
        M.check_quote = orig

def st(block): return [e['status'] for e in block['elements']]

class ElementStatus(unittest.TestCase):
    def test_every_subclaim_becomes_an_element_with_its_own_status(self):
        c = rec([sub(1), sub(2, 'inferred', 'unsupported', []), sub(3, 'documented', 'conflict'), sub(4, 'open gap', 'unsupported', []),
                 sub(5, 'inferred', 'supported'), sub(6, 'plausible-procedural', 'procedural', []), sub(7, 'documented', 'contradicted')])
        p, b = run(c)
        self.assertFalse(p)
        self.assertEqual(st(b), ['verified', 'gap', 'conflict', 'gap', 'inferred', 'plausible_procedural', 'contradicted'])
        self.assertEqual([e['n'] for e in b['elements']], list(range(1, 8)))

    def test_clean_row_has_only_verified_elements(self):
        p, b = run(rec([sub(1), sub(2)]))
        self.assertTrue(p); self.assertEqual(st(b), ['verified', 'verified']); self.assertEqual(b['element_counts'], {'verified': 2})

    def test_one_gap_blocks_the_row_and_the_others_stay_verified(self):
        p, b = run(rec([sub(1), sub(2, 'open gap', 'unsupported', []), sub(3)]))
        self.assertFalse(p); self.assertEqual(st(b), ['verified', 'gap', 'verified'])
        self.assertEqual(b['element_counts'], {'verified': 2, 'gap': 1})
        self.assertEqual(b['state'], 'not_promoted')

    def test_secondary_only_and_lead_only_are_not_verified(self):
        p, b = run(rec([sub(1, cites=('c2',)), sub(2, cites=('c3',)), sub(3, cites=('c1', 'c2'))]))
        self.assertEqual(st(b), ['secondary_only', 'gap', 'verified'])
        self.assertIn('lead', b['elements'][1]['why'])

    def test_failed_reread_is_visible_per_element(self):
        c = rec([sub(1, cites=('c1',)), sub(2, cites=('c4',))], cites=[cit('c1'), cit('c4')])
        p, b = run(c, ok=lambda x: x['key'] == 'c1')
        self.assertEqual(st(b), ['verified', 'quote_failed']); self.assertFalse(p)
        self.assertEqual(b['elements'][1]['cites'][0]['reread'], 'fail')

    def test_citation_without_a_held_file_is_unchecked_not_verified(self):
        c = rec([sub(1)], cites=[cit('c1', source_file=None)])
        p, b = run(c); self.assertFalse(p); self.assertEqual(st(b), ['unchecked']); self.assertEqual(b['elements'][0]['cites'][0]['reread'], 'not_held')

    def test_element_carries_tier_support_citations_and_page(self):
        p, b = run(rec([sub(1, 'inferred', 'supported', ('c1',))]))
        e = b['elements'][0]
        self.assertEqual((e['tier'], e['support'], e['status']), ('inferred', 'supported', 'inferred'))
        self.assertEqual(e['cites'][0]['key'], 'c1'); self.assertEqual(e['cites'][0]['source_id'], 'OR27'); self.assertEqual(e['cites'][0]['printed_page'], '9')
        self.assertNotIn('quote', e['cites'][0])

    def test_corrected_verdict_marks_the_scope(self):
        c = rec([sub(1)], verdict='corrected'); p, b = run(c)
        self.assertFalse(p); self.assertEqual(b['claim_scope'], 'corrected')
        self.assertEqual(run(rec([sub(1)]))[1]['claim_scope'], 'seed')

class RuleUnchanged(unittest.TestCase):
    CASES = []
    def test_a_verified_row_never_has_a_non_verified_element(self):
        import itertools
        tiers = ['documented', 'inferred', 'open gap', 'plausible-procedural']; sup = ['supported', 'unsupported', 'conflict', 'partial', 'computed']
        for t, s, cs in itertools.product(tiers, sup, [('c1',), ('c2',), ('c3',), ()]):
            for okq in (True, False):
                p, b = run(rec([sub(1, t, s, cs)]), ok=okq)
                if p: self.assertEqual(st(b), ['verified'], (t, s, cs, okq))
                else: self.assertEqual(b['state'], 'not_promoted')

    def test_element_extension_changes_no_row_outcome_without_a_decomposition(self):
        for kw in ({'verdict': 'partially_supported'}, {'scenarios': [{}]}, {'default': 'x'}, {'remains_unsupported': ['x']}):
            self.assertFalse(run(rec([sub(1)], **kw))[0], kw)
        self.assertTrue(run(rec([sub(1)]))[0])

    def test_block_keeps_the_v4_fields(self):
        p, b = run(rec([sub(1, 'open gap', 'unsupported', [])]))
        for k in ('row_group', 'source_verdict', 'evidence_hash', 'sub_claims', 'non_lead_citations', 'rule_version', 'state', 'gaps'): self.assertIn(k, b)
        self.assertEqual(b['rule_version'], 4); self.assertEqual(b['sub_claims'], 1)
        self.assertTrue(any('sub-claim 1' in g for g in b['gaps']))

class Decomposition(unittest.TestCase):
    SEEDT = {'id': 'T9-001', 'tier': 'documented', 'text_raw': 'Jul 1 evening (about 18:00- | 21:00) | Culp\u2019s Hill | Wadsworth\u2019s division | First works begin; the rest follows by nightfall. | documented | HN-WF'}
    def dec(self, elements, **kw):
        d = {'id': 'T9-001', 'decomposition_v': 1, 'seed_spans': True, 'citations': [], 'elements': elements, 'searched': [],
             'seed_not_claimed': [{'span': 'documented', 'why': 'tier column'}, {'span': 'HN-WF', 'why': 'the plan\'s source tag'}]}
        d.update(kw); return d
    def els(self, **over):
        e = [dict(sub(1, claim='the evening of Jul 1 (about 18:00-21:00)'), facet='time', seed_span='Jul 1 evening (about 18:00-21:00)'),
             dict(sub(2, claim='Culp\u2019s Hill'), facet='place', seed_span='Culp\u2019s Hill'),
             dict(sub(3, claim='Wadsworth\u2019s division'), facet='unit', seed_span='Wadsworth\u2019s division'),
             dict(sub(4, claim='First works begin; the rest follows by nightfall'), facet='action', seed_span='First works begin; the rest follows by nightfall.')]
        for k, v in over.items(): e[int(k[1:]) - 1].update(v)
        return e
    def test_decomposition_replaces_the_elements_and_can_pass(self):
        c = rec([sub(1)])
        p, b = run(c, self.SEEDT, decomp=self.dec(self.els()))
        self.assertTrue(p, b['gaps'] + b.get('element_gaps', [])); self.assertEqual(st(b), ['verified'] * 4); self.assertEqual(b['elements_source'], 'decomposition')
        self.assertEqual([e['facet'] for e in b['elements']], ['time', 'place', 'unit', 'action'])

    def test_a_gap_element_blocks_a_row_the_record_alone_would_promote(self):
        c = rec([sub(1)])
        self.assertTrue(run(c, self.SEEDT)[0])                       # the shard record alone passes
        p, b = run(c, self.SEEDT, decomp=self.dec(self.els(e1={'tier': 'inferred', 'support': 'unsupported', 'citations': []})))
        self.assertFalse(p); self.assertEqual(st(b)[0], 'gap'); self.assertTrue(b['element_gaps']); self.assertEqual(b['state'], 'not_promoted')
        self.assertEqual(b['gaps'], [])                              # the v4 reasons are untouched; the element reasons are separate

    def test_a_decomposition_never_promotes_what_the_record_blocks(self):
        c = rec([sub(1, 'open gap', 'unsupported', [])])
        self.assertFalse(run(c, self.SEEDT, decomp=self.dec(self.els()))[0])
        self.assertFalse(run(rec([sub(1)], verdict='partially_supported'), self.SEEDT, decomp=self.dec(self.els()))[0])

    def test_seed_text_with_no_element_is_a_visible_gap(self):
        els = self.els()[:3]                                         # nothing says what happened
        p, b = run(rec([sub(1)]), self.SEEDT, decomp=self.dec(els))
        self.assertFalse(p); self.assertIn('nightfall', ' '.join(b['seed_residue'])); self.assertTrue(any('not assigned' in g for g in b['element_gaps'])); self.assertIs(b['seed_covered'], False)

    def test_not_claimed_spans_are_declared_with_a_reason(self):
        d = self.dec(self.els(), seed_not_claimed=[{'span': 'documented', 'why': 'tier column'}])
        p, b = run(rec([sub(1)]), self.SEEDT, decomp=d)
        self.assertFalse(p); self.assertIn('hn-wf', ' '.join(b['seed_residue']).lower())
        d = self.dec(self.els(), seed_not_claimed=[{'span': 'documented', 'why': ''}, {'span': 'HN-WF', 'why': 'tag'}])
        self.assertFalse(run(rec([sub(1)]), self.SEEDT, decomp=d)[0])      # a reason is required

    def test_span_not_in_the_seed_blocks(self):
        p, b = run(rec([sub(1)]), self.SEEDT, decomp=self.dec(self.els(e2={'seed_span': 'Little Round Top'})))
        self.assertFalse(p); self.assertTrue(any('seed_span' in g for g in b['element_gaps']))

    def test_span_matching_ignores_the_plan_line_wraps(self):
        self.assertEqual(M.seed_residue(self.SEEDT['text_raw'], ['Jul 1 evening (about 18:00-21:00)', 'Culp\u2019s Hill', 'Wadsworth\u2019s division', 'First works begin; the rest follows by nightfall.', 'documented', 'HN-WF'])[1], [])

    def test_without_seed_spans_no_coverage_claim_is_made(self):
        d = self.dec(self.els(), seed_spans=False)
        for e in d['elements']: e.pop('seed_span')
        p, b = run(rec([sub(1)]), self.SEEDT, decomp=d)
        self.assertIsNone(b['seed_covered']); self.assertTrue(p)

    def test_duplicate_or_missing_citation_keys_block(self):
        e = self.els(e1={'citations': ['zz']})
        p, b = run(rec([sub(1)]), self.SEEDT, decomp=self.dec(e))
        self.assertFalse(p); self.assertEqual(st(b)[0], 'gap')

    def test_gap_element_links_to_register_and_search_record(self):
        e = self.els(e4={'tier': 'open gap', 'support': 'unsupported', 'citations': [], 'register': 'EG-TL-T9-001', 'search': [0]})
        d = self.dec(e, searched=[{'what': 'OR27 part 1 for the nightfall works', 'where': 'tmp/library/or27', 'pattern': 'nightfall', 'hits': 0, 'result': 'no passage'}])
        p, b = run(rec([sub(1)]), self.SEEDT, decomp=d)
        g = b['elements'][3]
        self.assertEqual(g['status'], 'gap'); self.assertEqual(g['register'], 'EG-TL-T9-001'); self.assertEqual(g['search'][0]['hits'], 0)

class RowCaveat(unittest.TestCase):
    """A row whose recorded parts are all verified but which stays open must say why (no 'all verified' that reads as a verified row)."""
    def test_block_lists_what_the_record_leaves_unsupported_and_carried(self):
        c = rec([sub(1)], verdict='partially_supported', remains_unsupported=['the hour of the move', {'what': 'the place'}], scenarios=[{'id': 'A'}, {'id': 'B'}])
        p, b = run(c)
        self.assertFalse(p); self.assertEqual(st(b), ['verified'])
        self.assertEqual(b['record_caveat']['remains_unsupported'], ['the hour of the move', '{"what": "the place"}'])
        self.assertEqual(b['record_caveat']['scenarios'], 2); self.assertEqual(b['record_caveat']['verdict'], 'partially_supported')
    def test_clean_row_has_no_caveat_items(self):
        p, b = run(rec([sub(1)])); self.assertTrue(p); self.assertEqual(b['record_caveat']['remains_unsupported'], []); self.assertEqual(b['record_caveat']['scenarios'], 0)

class OnDisk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = M.load_jsonl(M.SEED); cls.rows_by_id = {r['id']: r for r in cls.rows}; cls.els = {r['id']: r for r in M.load_jsonl(M.ELEMENTS)}
        cls.base = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'tlv', 'rule-v4-baseline.json'), encoding='utf-8'))
    def test_file_matches_evidence(self):
        self.assertEqual(M.check(), [])
    def test_every_row_has_its_elements(self):
        self.assertEqual(set(self.els), {r['id'] for r in self.rows})
        for r in self.rows:
            e = self.els[r['id']]; self.assertTrue(e['elements'], r['id'])
            self.assertEqual(r['verification']['element_counts'], e['counts'], r['id'])
            self.assertEqual(sum(e['counts'].values()), len(e['elements']))
    def test_every_open_row_with_only_verified_elements_says_why(self):
        n = 0
        for i, e in self.els.items():
            if e['row_status'] != 'verified' and set(e['counts']) == {'verified'}:
                n += 1; c = e['record_caveat']
                self.assertTrue(c['verdict'] != 'confirmed' or c['remains_unsupported'] or c['scenarios'] or self.rows_by_id[i]['verification']['gaps'], i)
        self.assertGreater(n, 0)
    def test_a_verified_row_has_only_verified_elements(self):
        n = 0
        for r in self.rows:
            if r['status'] == 'verified':
                n += 1; self.assertEqual(set(self.els[r['id']]['counts']), {'verified'}, r['id'])
        # a row verified before the cut into elements may be demoted by it (the cut can only add blockers), but only because one of its printed parts is not verified
        lost = [i for i in self.base['verified_ids'] if self.rows_by_id[i]['status'] != 'verified']
        for i in lost:
            self.assertNotEqual(set(self.els[i]['counts']), {'verified'}, '%s lost its verified status without an element that is not verified' % i)
        self.assertGreaterEqual(n + len(lost), 26)
    def test_rule_v4_outcome_of_every_row_is_unchanged_or_only_stricter(self):
        was = set(self.base['verified_ids']); now = {r['id'] for r in self.rows if r['status'] == 'verified'}
        self.assertTrue(was <= now or all(self.els[i]['row_status'] != 'verified' for i in was - now), 'a previously verified row was lost')
        for r in self.rows:
            b = self.base['rows'][r['id']]; v = r['verification']
            g = hashlib.sha256(json.dumps(v['gaps'], ensure_ascii=False).encode()).hexdigest()[:12]
            if b[0] == 'not_promoted': self.assertEqual(v['state'], 'not_promoted', r['id'])            # never relaxed
            if r['id'] in was: continue
            if b[0] == 'not_promoted' and v['state'] == 'not_promoted' and not v.get('element_gaps'): self.assertEqual(g, b[1], r['id'])
    def test_every_gap_element_of_a_decomposed_row_is_marked_and_linked(self):
        d = 0
        for i, e in self.els.items():
            if e['source'] != 'decomposition': continue
            d += 1
            for x in e['elements']:
                if x['status'] in ('gap', 'conflict', 'contradicted', 'partial'):
                    self.assertTrue(x.get('register') or x.get('search') or x.get('scenario'), '%s element %s has no register link, search record or scenario' % (i, x['n']))
                    if x.get('register'): self.assertTrue(x.get('register_ok'), '%s %s register %s unknown' % (i, x['n'], x['register']))
            self.assertTrue(e['seed_covered'], '%s: seed text left without an element: %s' % (i, e['seed_residue']))
        self.assertGreaterEqual(d, 62)

class RereadRecord(unittest.TestCase):
    """DEC-TLV-REREAD-RECORD: the result does not depend on which cited texts are on the machine."""
    def setUp(self):
        self.c = cit('c1', source_file='tmp/absent/none.txt', sha256='ab' * 32)
        M._RECORD.clear(); M._RECORD_USED.clear(); M._SEED_OLD.clear(); M._CUR_ROW[0] = 'T9-001'
    def tearDown(self):
        M._RECORD.clear(); M._RECORD_USED.clear(); M._SEED_OLD.clear()
    def fake(self, why):
        orig = M.check_quote; M.check_quote = lambda c, cache, stats: (False, why)
        self.addCleanup(setattr, M, 'check_quote', orig)
    def test_absent_text_without_record_stays_unchecked(self):
        self.fake('source file not present: x')
        e = M.element_result(sub(1), {'c1': self.c}, {}, {}, {'hits': 0, 'misses': 0})
        self.assertEqual(e['status'], 'unchecked'); self.assertNotIn('reread_basis', e['cites'][0])
    def test_absent_text_with_record_shows_the_recorded_result_marked(self):
        self.fake('source file not present: x'); M._RECORD[M.cite_hash(self.c)] = 'ok'
        e = M.element_result(sub(1), {'c1': self.c}, {}, {}, {'hits': 0, 'misses': 0})
        self.assertEqual(e['status'], 'verified'); self.assertEqual(e['cites'][0]['reread_basis'], 'recorded')
    def test_other_copy_with_another_sha_counts_as_absent_not_as_a_failed_quote(self):
        self.fake('source file sha256 differs from the citation'); M._RECORD[M.cite_hash(self.c)] = 'ok'
        self.assertEqual(M.element_result(sub(1), {'c1': self.c}, {}, {}, {'hits': 0, 'misses': 0})['status'], 'verified')
        M._RECORD.clear()
        self.assertEqual(M.element_result(sub(1), {'c1': self.c}, {}, {}, {'hits': 0, 'misses': 0})['status'], 'unchecked')
    def test_recorded_failure_stays_a_failure(self):
        self.fake('source file not present: x'); M._RECORD[M.cite_hash(self.c)] = 'fail'
        self.assertEqual(M.element_result(sub(1), {'c1': self.c}, {}, {}, {'hits': 0, 'misses': 0})['status'], 'quote_failed')
    def test_a_held_text_is_re_read_and_overrides_the_record(self):
        self.fake('quote not found at the stored offsets'); M._RECORD[M.cite_hash(self.c)] = 'ok'
        e = M.element_result(sub(1), {'c1': self.c}, {}, {}, {'hits': 0, 'misses': 0})
        self.assertEqual(e['status'], 'quote_failed'); self.assertEqual(M._RECORD_USED[M.cite_hash(self.c)], 'fail')
    def test_a_changed_citation_does_not_inherit_the_record(self):
        self.fake('source file not present: x'); M._RECORD[M.cite_hash(self.c)] = 'ok'
        d = dict(self.c, quote='another quotation')
        self.assertEqual(M.element_result(sub(1), {'c1': d}, {}, {}, {'hits': 0, 'misses': 0})['status'], 'unchecked')
    def test_committed_files_equal_the_merge_output_here(self):
        self.assertEqual(M.check(), [])

if __name__ == '__main__':
    unittest.main(verbosity=2)
