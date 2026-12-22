"""Red-first tests of the PUBLICATION WORDING of tools/bt/merge_timeline_verification.py (copy audit, GOVERNANCE/FINAL-ACCEPTANCE.md): timeline_seed.jsonl, timeline_elements.jsonl and
timeline_windows.jsonl SHIP with the site, so the block the merge writes into them (its keys, its reasons, the notes of the element rows) must say only what the sources say, never
how the work was divided or checked. The inputs (timeline_corrections, timeline_decomposition) are the working record and are not rewritten; the merge words what it publishes, the
table is PUBLISH_WORDING, every use is counted in timeline_merge_report.json ("publication_wording"), and the audit of tools/bt/copy_audit.py runs over the outputs in check().
Run: python3 -I tests/governance/test_timeline_publication.py"""
import json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import merge_timeline_verification as M
import copy_audit as A

G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')


def block(**kw):
    cit = {'key': 'c1', 'source_id': 'OR27', 'quote': 'x', 'text_offset': 0, 'text_offset_end': 1, 'source_file': 'nope', 'report_id': 'R1', 'printed_page': '9'}
    corr = {'id': 'T9-001', 'shard': 'tl-01', 'verdict': kw.pop('verdict', 'partially_supported'), 'default': None, 'scenarios': [], 'remains_unsupported': [],
            'sub_claims': [{'n': 1, 'claim': 'c', 'tier': 'documented', 'support': 'supported', 'citations': ['c1']}], 'citations': [cit]}
    corr.update(kw)
    orig = M.check_quote
    M.check_quote = lambda c, cache, stats: (True, 'ok')
    try:
        return M.evaluate(corr, {'id': 'T9-001', 'tier': 'documented', 'text_raw': 'x'}, {}, {'hits': 0, 'misses': 0})[1]
    finally:
        M.check_quote = orig


class Block(unittest.TestCase):
    def test_keys_are_named_for_what_they_hold(self):
        b = block()
        self.assertEqual(b['row_group'], 'tl-01')
        self.assertEqual(b['source_verdict'], 'partially_supported')
        self.assertNotIn('shard', b)
        self.assertNotIn('shard_verdict', b)

    def test_the_reason_for_a_verdict_is_worded_by_the_sources(self):
        for v in ('partially_supported', 'corrected', 'gap', 'unsupported'):
            g = block(verdict=v)['gaps'][0]
            self.assertTrue(g.startswith('source verdict is %s: the sources support' % v), g)

    def test_a_published_block_has_no_audit_hit(self):
        r = A.audit_files({'GOVERNANCE/timeline_seed.jsonl': (json.dumps({'id': 'T9-001', 'verification': block()}) + '\n').encode()})
        self.assertEqual([h.rule for h in r.blocking], [])


class Wording(unittest.TestCase):
    CASES = [
        ('as recorded by the shard (verdict conflict); quote status of each citation: see its quote', 'as recorded in the source check (verdict conflict); quote status of each citation: see its quote'),
        ('shard audit entry not re-found as a quotation in this close-out', 'source-audit entry not re-found as a quotation in this close-out'),
        ('102nd, 149th NY (OR27-1-R310) not read by this shard', '102nd, 149th NY (OR27-1-R310) not read in this source check'),
        ('(T1-049, shard tl-01) carries as scenarios', '(T1-049, group tl-01) carries as scenarios'),
        ('project ephemeris, recomputed by the shard', 'project ephemeris, recomputed in the source check'),
        ('read as noon by the shard, not confirmed on the page image', 'read as noon in the source check, not confirmed on the page image'),
        ('verbatim re-check pending (shard audit)', 'verbatim re-check pending (source audit)'),
        ("Latimer's guns open about 16:00 (Johnson, per the shard) or about 17:00 (Ewell)", "Latimer's guns open about 16:00 (Johnson, as read in the source check) or about 17:00 (Ewell)"),
        ("Hart's report as the shard read it 3 killed", "Hart's report as the source check read it 3 killed"),
        ('Preston, new in this shard), brigade about 700', 'Preston, new in this source check), brigade about 700'),
        ('a page-image crop of the web workstream', 'a page-image crop of the web lookups'),
        ('"evening" per the task brief), brigades arriving', '"evening" per the brief), brigades arriving'),
        ('The task brief says | evening. Preferred', 'The brief says | evening. Preferred'),
        ("Modern Culp's Hill profile must not be used (CLAUDE.md).", "Modern Culp's Hill profile must not be used (a standing rule of the project)."),
        ('the agreement of all five phases (horde/tl-02/astro_check.json, key almanac_1863_page103_phases)', 'the agreement of all five phases (the astronomical check, key almanac_1863_page103_phases)'),
        ('a second reading with tesseract agrees where it reads', 'a second reading with another OCR program agrees where it reads'),
        ('the check is closeout/tools/sunpos.py (Meeus chapter 25), no refraction', 'the check is the closing computation (Meeus chapter 25), no refraction'),
        ('19:53.19; closeout/tools/sunpos.py: 19:32.00', '19:53.19; the closing computation: 19:32.00'),
        ('computed with the project ephemeris (tools/bt/ephemeris.py, two methods), not independently', 'computed with the project ephemeris (two methods), not independently'),
        ('computed with the project ephemeris (tools/bt/ephemeris.py), not independently', 'computed with the project ephemeris, not independently'),
        ("the strengths and the prisoners of the row are another workstream's). The file", 'the strengths and the prisoners of the row are handled elsewhere). The file'),
    ]

    def test_every_phrase_is_reworded_without_changing_the_rest(self):
        for before, after in self.CASES:
            with self.subTest(before=before[:50]):
                self.assertEqual(M.publish(before), after)

    def test_the_reworded_text_is_clean(self):
        for _before, after in self.CASES:
            r = A.audit_files({'GOVERNANCE/timeline_elements.jsonl': (json.dumps({'note': after}) + '\n').encode()})
            self.assertEqual([h.rule for h in r.blocking], [], after)

    def test_idempotent_and_plain_text_unchanged(self):
        for _b, after in self.CASES:
            self.assertEqual(M.publish(after), after)
        plain = 'Hunt p.229-230 reports six guns; the shards of a shell are not a reference.'
        self.assertEqual(M.publish('A plain sentence about the 14th Brooklyn.'), 'A plain sentence about the 14th Brooklyn.')
        self.assertIn('shards of a shell', M.publish(plain))      # the table names phrases of the working record, not the word: the audit still reports the leftover

    def test_walks_nested_values_and_leaves_other_types_alone(self):
        o = {'a': ['by the shard)', {'b': 1, 'c': None, 'd': True, 'e': 2.5}], 'f': 'not read by this shard'}
        out = M.publish(o)
        self.assertEqual(out, {'a': ['by the shard)', {'b': 1, 'c': None, 'd': True, 'e': 2.5}], 'f': 'not read in this source check'})

    def test_every_use_is_counted_for_the_report(self):
        M.PUBLISH_LOG.clear()
        M.publish({'x': 'not read by this shard and not read by this shard'})
        self.assertEqual(sum(M.PUBLISH_LOG.values()), 2)
        rep = M.publication_report()
        self.assertTrue(all(set(r) >= {'pattern', 'replacement', 'why', 'count'} for r in rep))
        self.assertEqual(sum(r['count'] for r in rep), 2)

    def test_the_table_is_complete_and_reasoned(self):
        self.assertTrue(M.PUBLISH_WORDING)
        for pat, rep, why in M.PUBLISH_WORDING:
            self.assertTrue(why.strip())
            for strict in ('shard', 'horde', 'workstream', 'claude', 'task brief'):
                self.assertNotIn(strict, rep.lower(), 'a replacement must not carry the word it removes')


class RealFiles(unittest.TestCase):
    """the three timeline files that ship"""

    @classmethod
    def setUpClass(cls):
        cls.files = {}
        for n in ('timeline_seed.jsonl', 'timeline_elements.jsonl', 'timeline_windows.jsonl'):
            cls.files['GOVERNANCE/' + n] = open(os.path.join(G, n), 'rb').read()

    def test_no_audit_hit_in_the_shipped_timeline_files(self):
        r = A.audit_files(self.files)
        by = {}
        for h in r.blocking:
            by.setdefault((h.file, h.rule, h.where), []).append(h.context[:100])
        self.assertEqual(by, {}, '\n'.join('%s %s %s: %s' % (k + (v[0],)) for k, v in list(by.items())[:20]))

    def test_the_seed_block_uses_the_new_keys(self):
        for l in open(os.path.join(G, 'timeline_seed.jsonl'), encoding='utf-8'):
            v = json.loads(l).get('verification')
            if v:
                self.assertIn('row_group', v); self.assertIn('source_verdict', v)
                self.assertNotIn('shard', v)


if __name__ == '__main__':
    unittest.main()
