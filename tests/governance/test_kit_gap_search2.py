"""Tests of the precision search of the gap lines (tools/bt/kit_gap_search2.py) and of what the checker reads of it (tools/bt/kit_gap_precision.py, hooked by kit_evidence_qc13.gap_search_findings).
Run: python3 -I tests/governance/test_kit_gap_search2.py"""
import copy, os, re, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_gap_search2 as S
import kit_gap_precision as GP
import kit_evidence_qc13 as Q


def units():
    return S.G1.all_units()


class Designations(unittest.TestCase):
    def test_printed_forms_of_number_and_state(self):
        for tx, want in [('the One hundred and fifty-third Pennsylvania volunteers', (153, 'pennsylvania')), ('Twentieth Maine', (20, 'maine')), ('20 th Me.', (20, 'maine')), ('1st N. Y.', (1, 'new york')),
                         ('Second U. S. Sharpshooters', (2, 'united states')), ('143d Regiment, Pennsylvania', (143, 'pennsylvania')), ('seventy-fifth Ohio', (75, 'ohio'))]:
            got = S.scan_designations(tx)
            self.assertEqual((got[0][0], got[0][1]), want, tx)

    def test_a_number_inside_another_is_not_the_number(self):
        self.assertEqual(S.scan_designations('the 101st Pennsylvania'), [(101, 'pennsylvania', 4, 22)])
        self.assertEqual(S.scan_designations('11,000 Maine men'), [])

    def test_arm_word_after_the_designation(self):
        self.assertEqual(S.arm_after('1st Massachusetts Cavalry', 17), 'cav')
        self.assertEqual(S.arm_after('1st Massachusetts Heavy Artillery', 17), 'heavy')
        self.assertEqual(S.arm_after('1st Massachusetts Infantry were', 17), 'inf')
        self.assertEqual(S.arm_after('1st Massachusetts was ordered', 17), None)

    def test_a_cavalry_or_battery_of_the_number_is_set_aside_for_an_infantry_regiment(self):
        sp, u = S.specs_for(['us-1c'])
        r = sp['us-1c-2d-baxter-12ma']
        t = 'The 12th Massachusetts Cavalry. The Twelfth Massachusetts Infantry. The 12th Massachusetts (Webster) held.'
        out = [S.classify_designation(r, t, n, st, s, e)[0] for n, st, s, e in S.scan_designations(t)]
        self.assertEqual(out[0], 'X1_ARM')
        self.assertEqual(out[1:], ['accept', 'accept'])

    def test_battery_letters_decide_the_battery(self):
        sp, u = S.specs_for()
        e, l = sp['us-1c-art-1nye'], sp['us-1c-art-1nyl']
        t = 'Battery E, 1st New York Light Artillery, and Battery L, 1st New York Light Artillery, 5th Maine Battery'
        des = S.scan_designations(t)
        self.assertEqual([S.classify_designation(e, t, n, st, s, en)[0] for n, st, s, en in des[:2]], ['accept', 'X1_ARM'])
        self.assertEqual([S.classify_designation(l, t, n, st, s, en)[0] for n, st, s, en in des[:2]], ['X1_ARM', 'accept'])
        m5 = sp['us-1c-art-5me']
        self.assertEqual(S.classify_designation(m5, t, *[(d[0], d[1], d[2], d[3]) for d in des[2:]][0])[0], 'accept')

    def test_a_regular_regiment_is_named_by_its_arm(self):
        sp, u = S.specs_for(['us-cav'])
        r = next(v for v in sp.values() if v['name'] == '1st US')
        t = '1st U. S. were there. The 1st U. S. Cavalry charged.'
        out = [S.classify_designation(r, t, n, st, s, e)[0] for n, st, s, e in S.scan_designations(t)]
        self.assertEqual(out, ['X1_ARM', 'accept'])

    def test_names_of_brigades_and_batteries(self):
        rx = S.name_regex(['Ames', 'Hall'])
        t = "Captain Ames' battery G; Ames's brigade of the Eleventh Corps; the brigade of Gen. Hall; Hall's own"
        got = [(n, k) for n, _s, _e, k in S.scan_names(t, rx)]
        self.assertEqual(got, [('Ames', 'battery'), ('Ames', 'brigade'), ('Hall', 'brigade')])


class Scope(unittest.TestCase):
    TABLE = '27TH PENNSYLVANIA INFANTRY.\n\nMustered in 1861.\n\nPresent at Gettysburg 19 officers and 305 men.\n\n28TH PENNSYLVANIA INFANTRY.\nPresent at Gettysburg 100 men.\n'

    def test_a_heading_governs_the_lines_up_to_the_next_unit(self):
        n, st, s, e = S.scan_designations(self.TABLE)[0]
        kind, lo, hi = S.region_of(self.TABLE, s, e)
        self.assertEqual(kind, 'heading')
        reg = self.TABLE[lo:hi]
        self.assertIn('305 men', reg)
        self.assertNotIn('100 men', reg)

    def test_the_monument_figure_is_found_far_from_the_unit_name(self):
        n, st, s, e = S.scan_designations(self.TABLE)[0]
        kind, lo, hi = S.region_of(self.TABLE, s, e)
        import kit_gap_search as G1
        hits = S.stmt_hits(self.TABLE[lo:hi], 'strength', None, re.compile(r'men|present', re.I), kind)
        self.assertTrue(hits)
        self.assertGreater(hits[0][0], 27)                         # beyond the heading line: the figure is in the lines under the heading

    def test_a_sentence_stops_at_a_full_stop_but_not_after_an_abbreviation(self):
        r = 'Col. Smith came up. The regiment wore black felt hats. They threw their hats in the air. Mr. Jones spoke.'
        self.assertEqual([r[a:b] for a, b in S.sentences(r)], ['Col. Smith came up.', 'The regiment wore black felt hats.', 'They threw their hats in the air.', 'Mr. Jones spoke.'])

    def test_an_item_counts_only_with_a_cue_in_its_sentence(self):
        r = 'Col. Smith came up. The regiment wore black felt hats. They threw their hats in the air.'
        hits = S.stmt_hits(r, 'dress', 'headgear', re.compile(r'\bhats?\b', re.I))
        self.assertEqual(len(hits), 1)
        self.assertIn('wore', r[:hits[0][0]])

    def test_a_figure_field_needs_a_figure_beside_its_word(self):
        rx = re.compile(r'men|numbered', re.I)
        self.assertTrue(S.stmt_hits('The regiment numbered 358 men.', 'strength', None, rx))
        self.assertFalse(S.stmt_hits('The men were tired and the regiment was good.', 'strength', None, rx))

    def test_words_of_another_sense_do_not_count(self):
        rx = re.compile(r'shoe|boot', re.I)
        self.assertFalse(S.stmt_hits('Smith, a shoemaker, enlisted. Fitzgerald, bootmaker, wounded.', 'dress', 'shoes', rx))

    def test_company_officers_need_a_rank_a_name_and_a_company(self):
        rx = re.compile(r'capt|lieut|officer', re.I)
        self.assertTrue(S.stmt_hits('Capt. John Brown, Company K, was wounded.', 'officer', None, rx))
        self.assertFalse(S.stmt_hits('Col. John Brown commanded the regiment.', 'officer', None, rx))

    def test_entry_grammar_is_a_soldier_entry(self):
        t = 'Cowan, Albert I. - Priv. - Res. Cambridge; enl. and must. Sept. 14, 1864; must. out June 4, 1865. See Co. K 1st Mass. Inf. disch.'
        self.assertTrue(S.entry_grammar(t, t.index('1st Mass'), t.index('1st Mass') + 8))
        self.assertFalse(S.entry_grammar('The 1st Massachusetts charged the wall and took 40 prisoners.', 10, 24))


class Interval(unittest.TestCase):
    def test_zero_misses_in_400_is_under_one_percent_and_in_300_is_not(self):
        self.assertLess(S.clopper_pearson(0, 400)[1], 0.01)
        self.assertGreater(S.clopper_pearson(0, 300)[1], 0.01)
        self.assertAlmostEqual(S.clopper_pearson(0, 400)[1], 0.00918, places=4)

    def test_one_miss_in_400_is_not_accepted(self):
        self.assertGreater(S.clopper_pearson(1, 400)[1], 0.01)

    def test_the_two_copies_of_the_interval_agree(self):
        for k, n in [(0, 400), (1, 400), (3, 1000), (0, 369)]:
            a, b = S.clopper_pearson(k, n), GP.clopper_pearson(k, n)
            self.assertAlmostEqual(a[0], b[0], places=9)
            self.assertAlmostEqual(a[1], b[1], places=9)


def good_record(gid='us-1c:0001', n_read=3, aside=None):
    aside = {'X1_ARM': 10} if aside is None else aside
    cks = ['u|k%d' % i for i in range(n_read)]
    lo, hi = GP.clopper_pearson(0, 400)
    rec = {'precision': {'engine': 'precision-1', 'corpus': {'id': 'cid', 'files': 1, 'bytes': 1},
                         'rules': {'X1_ARM': {'text': 'x', 'population': 100, 'sample': 400, 'seed': 1, 'misses': 0, 'lower95': lo, 'upper95': hi, 'method': 'Clopper-Pearson'}},
                         'passages': {ck: {'source': 's', 'offset': 1, 'unit_id': 'u', 'verdict': 'not_a_statement'} for ck in cks},
                         'gaps': {gid: {'sig': 'sg', 'candidates': n_read + sum(aside.values()), 'read': n_read, 'set_aside': aside, 'passages': cks}}}}
    gap = {'type': 'gap', 'id': gid, 'result': 'not_found', 'scope': {'precision': {'engine': 'precision-1', 'index': 'cid', 'sig': 'sg', 'candidates': n_read + sum(aside.values()), 'read': n_read, 'set_aside': aside}}}
    return gap, rec


class Checker(unittest.TestCase):
    def run_it(self, gap, rec):
        return GP.precision_findings(gap, rec)

    def test_a_complete_record_is_clean(self):
        gap, rec = good_record()
        self.assertEqual(self.run_it(gap, rec), [])

    def test_the_hook_in_the_gap_rule_reads_the_precision_section(self):
        gap, rec = good_record()
        self.assertEqual(Q.gap_search_findings(gap, rec), [])
        rec['precision']['passages']['u|k0']['verdict'] = 'open'
        self.assertIn('without a verdict', Q.gap_search_findings(gap, rec)[0][1])

    def test_a_passage_without_a_verdict_is_an_error(self):
        gap, rec = good_record()
        del rec['precision']['passages']['u|k1']
        self.assertIn('without a verdict', self.run_it(gap, rec)[0][1])

    def test_a_statement_is_no_verdict_of_a_gap(self):
        gap, rec = good_record()
        rec['precision']['passages']['u|k1']['verdict'] = 'statement'
        self.assertTrue(self.run_it(gap, rec))

    def test_a_rule_with_one_miss_in_400_is_not_accepted(self):
        gap, rec = good_record()
        r = rec['precision']['rules']['X1_ARM']
        r['misses'] = 1
        r['lower95'], r['upper95'] = GP.clopper_pearson(1, 400)
        self.assertIn('not under', self.run_it(gap, rec)[0][1])

    def test_a_rule_with_a_sample_under_300_is_not_accepted(self):
        gap, rec = good_record()
        r = rec['precision']['rules']['X1_ARM']
        r['sample'] = 250
        r['lower95'], r['upper95'] = GP.clopper_pearson(0, 250)
        self.assertIn('sample', self.run_it(gap, rec)[0][1])

    def test_a_rule_whose_interval_is_not_that_of_its_counts_is_an_error(self):
        gap, rec = good_record()
        rec['precision']['rules']['X1_ARM']['upper95'] = 0.001
        self.assertIn('not that of', self.run_it(gap, rec)[0][1])

    def test_a_rule_missing_from_the_record_is_an_error(self):
        gap, rec = good_record()
        del rec['precision']['rules']['X1_ARM']
        self.assertTrue(self.run_it(gap, rec))

    def test_counts_of_the_scope_must_be_those_of_the_record(self):
        gap, rec = good_record()
        gap['scope']['precision']['read'] = 5
        self.assertIn('read', self.run_it(gap, rec)[0][1])
        gap, rec = good_record()
        gap['scope']['precision']['candidates'] = 99
        self.assertIn('candidates', self.run_it(gap, rec)[0][1])
        gap, rec = good_record()
        gap['scope']['precision']['set_aside'] = {'X1_ARM': 11}
        self.assertIn('set_aside', self.run_it(gap, rec)[0][1])

    def test_a_record_made_for_another_gap_state_is_stale(self):
        gap, rec = good_record()
        rec['precision']['gaps']['us-1c:0001']['sig'] = 'old'
        self.assertIn('older', self.run_it(gap, rec)[0][1])
        gap, rec = good_record()
        rec['precision']['corpus']['id'] = 'other'
        self.assertIn('corpus', self.run_it(gap, rec)[0][1])

    def test_a_gap_may_name_a_later_corpus_listed_under_corpora(self):
        gap, rec = good_record()
        rec['precision']['corpus']['id'] = 'first'
        self.assertIn('corpus', self.run_it(gap, rec)[0][1])
        rec['precision']['corpora'] = {'cid': {'files': 2, 'bytes': 2}}
        self.assertEqual(self.run_it(gap, rec), [])

    def test_no_rule_is_needed_for_a_gap_that_set_nothing_aside(self):
        gap, rec = good_record(aside={})
        self.assertEqual(self.run_it(gap, rec), [])

    def test_error_level_for_a_dispositioned_gap_of_a_union_group_only(self):
        a, _ = good_record('us-1c:0001')
        b, _ = good_record('us-1c:0002')
        del b['scope']['precision']
        self.assertTrue(GP.error_level('us-1c', a))
        self.assertFalse(GP.error_level('us-1c', b))
        for g in ('cs-hood', 'cs-pender', 'cs-early', 'cs-heth', 'cs-anderson', 'cs-mclaws'):    # the groups of STRICT_GROUPS: every not_found gap is an error, with a record or without one
            self.assertIn(g, GP.STRICT_GROUPS)
            self.assertTrue(GP.error_level(g, a))
            self.assertTrue(GP.error_level(g, b))
        self.assertFalse(GP.error_level('cs-hood', {'type': 'gap', 'result': 'found'}))
        self.assertNotIn('cs-zz', GP.STRICT_GROUPS)             # a Confederate group not yet in STRICT_GROUPS keeps the Union rule: an error only for a gap with a precision record
        self.assertTrue(GP.error_level('cs-zz', a))
        self.assertFalse(GP.error_level('cs-zz', b))
        self.assertIn('army-hq', GP.STRICT_GROUPS)               # army-hq joined STRICT_GROUPS when all of its 32 gaps carried a valid precision record: an error with a record or without one
        self.assertTrue(GP.error_level('army-hq', a))
        self.assertTrue(GP.error_level('army-hq', b))

class PrintedForms(unittest.TestCase):
    """A unit whose printed form puts a qualifier where the number-and-state designation expects the arm is read over every text by its own form."""
    def forms(self):
        import re
        rx, ctx = S.FORMS['us-12c-1d-lockwood-1mdeasternshore']
        return re.compile(rx, re.I), [re.compile(c, re.I) for c in ctx]

    def test_the_eastern_shore_forms_are_found(self):
        rx, ctx = self.forms()
        for text in ("1st Reg't Eastern Shore Maryland Vol. Infantry. Col. Jas. Wallace.",
                     "First Regiment Eastern Shore Maryland Volunteers",
                     "Colonel First, Regt. Eastern Shore Maryland Vols.",
                     "the 1st Eastern Shore Regiment of Infantry, Maryland Volunteers",
                     "First Eastern Shore Infantry, Maryland"):
            m = rx.search(text) or rx.search(text.replace('Infantry', 'Infantry Md.'))
            self.assertTrue(m and any(c.search(text) for c in ctx), text)

    def test_other_regiments_are_not(self):
        rx, ctx = self.forms()
        self.assertIsNone(rx.search("the Eastern Shore of Virginia was occupied"))
        self.assertIsNone(rx.search("Second Potomac Home Brigade, Maryland Volunteers"))


class InscriptionScope(unittest.TestCase):
    """A monument inscription is one statement of its unit across its sentences."""
    GAP = {'fields': [('strength', 'strength', None)]}
    TEXT = ("Rigby's Battery \"A\" 1st Maryland Light Artillery, Capt. Jas. H. Rigby occupied this position. On the right side. Organized at Baltimore. "
            "On the left side, Losses in Action, Killed 5. Wounded 18. Missing 3. Total 26. Strength at Gettysburg. Officers 4. Enlisted men 102, All of the monuments")

    def test_the_figure_after_the_losses_is_found(self):
        hits = S.inscription_hits(self.TEXT, 0, 30, self.GAP)
        self.assertTrue(hits and 'Strength at Gettysburg' in hits[0][1])

    def test_a_sentence_without_an_inscription_is_not(self):
        self.assertEqual(S.inscription_hits("The battery was posted. Strength at Gettysburg was great.", 0, 10, self.GAP), [])

    def test_only_for_the_field_of_strength(self):
        self.assertEqual(S.inscription_hits(self.TEXT, 0, 30, {'fields': [('casualties', 'casualties', None)]}), [])

    def test_the_effective_strength_of_a_damaged_print(self):
        t = "inscription: 1st Reg't Eastern Shore Maryland Vol. Infantry. Organized at Cambridge. Etiective strength July 3d, 1863. 583. Casualties: Killed 5."
        self.assertTrue(S.inscription_hits(t, 0, 20, self.GAP))


class ApplyHelpers(unittest.TestCase):
    def test_error_keys_are_the_code_and_the_line_of_each_error(self):
        txt = "  ERROR WAIVER           line 75    us-3c-1d:0075      stale\n  warn  PAGE line 3 us-3c-1d:0003 x\n  ERROR ANCHOR line 12 us-1c:0003 q"
        self.assertEqual(S.error_keys(txt), {('WAIVER', 'us-3c-1d:0075'), ('ANCHOR', 'us-1c:0003')})


class Qc13Fixtures(unittest.TestCase):
    def test_the_five_qc13_gap_defect_lines_still_fail_as_they_did(self):
        import json
        fx = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc13_defect_gaps.json'), encoding='utf-8'))
        rows = fx if isinstance(fx, list) else list(fx.values())
        n = 0
        for row in rows:
            g = row.get('line') if isinstance(row, dict) and 'line' in row else row
            if not isinstance(g, dict) or g.get('type') != 'gap':
                continue
            n += 1
            self.assertIn('GAP_SCOPE_DECLARED', [c for c, _m in Q.gap_scope_findings(g)], g.get('id'))
        self.assertEqual(n, 5)


class ItemFields(unittest.TestCase):
    """Rule X2_ITEM (the whole passage of the mention, not the sentence) and the words of the colors in a gap of every dress field."""
    def test_the_rule_for_a_gap_depends_on_its_fields(self):
        fig = {'fields': [('strength', None, re.compile('men'))]}
        item = {'fields': [('arms', 'weapon', re.compile('rifle'))]}
        both = {'fields': [('strength', None, re.compile('men')), ('dress', None, re.compile('coat'))]}
        self.assertEqual(S.x2_rule(fig), 'X2_SCOPE')
        self.assertEqual(S.x2_rule(item), 'X2_ITEM')
        self.assertEqual(S.x2_rule(both), 'X2_ITEM')
        self.assertIn('X2_ITEM', S.RULES)

    def test_an_item_gap_reads_the_sentence_before_the_mention_a_figure_gap_does_not(self):
        r = 'The colors had been shot from the staff. The Fifty-seventh Pennsylvania held the wall.'
        s = r.index('Fifty-seventh')
        rx = re.compile(r'colors?\b', re.I)
        self.assertTrue(S.scope_hits(r, s, s + 13, 'dress', 'flag_or_instrument', rx, 'inline'))
        self.assertFalse(S.hits_in_sentence(r, s, s + 13, 'dress', 'flag_or_instrument', rx, 'inline'))

    def test_the_colors_need_no_garment_cue_in_a_gap_of_every_dress_field(self):
        rx = re.compile(r'uniform|flag|colou?rs?\b', re.I)
        self.assertTrue(S.item_hits('Lieutenant Kydd ordered the colors back.', 'dress', None, rx))
        self.assertEqual(S.item_hits('He had a uniform.', 'dress', None, re.compile(r'uniform')), [])     # a garment word still needs its cue

    def test_new_lines_of_a_plan_are_numbered_after_the_last_line_of_the_file(self):
        lines = [{'id': 'g:0007'}, {'id': 'g:0012'}, {'id': 'h:0099'}]
        plan = {'new_lines': [{'id': 'NEW:0', 'note': 'x'}, {'id': 'NEW:1'}], 'note_prefix': {'g:1': 'lines {NEW:0} and {NEW:1}'}, 'patch_lines': {'g:0007': {'note': 'see {NEW:1}'}}}
        nl, npx, pt, sub = S._renumber(plan, 'g', lines)
        self.assertEqual([o['id'] for o in nl], ['g:0013', 'g:0014'])
        self.assertEqual(npx['g:1'], 'lines 0013 and 0014')
        self.assertEqual(pt['g:0007']['note'], 'see 0014')


class ContextSearch(unittest.TestCase):
    def test_slip_of_one_letter_in_a_surname_of_a_report_header(self):
        self.assertTrue(S._lev1('HaU', 'Hall'))
        self.assertTrue(S._lev1('Eowley', 'Rowley'))
        self.assertTrue(S._lev1('Hobart', 'Hobar'))
        self.assertFalse(S._lev1('Ward', 'Wood'))

    def test_clusters_of_hits_are_400_apart_at_most(self):
        self.assertEqual(S._clusters([10, 300, 650, 2000]), [[10, 300, 650], [2000]])
        self.assertEqual(S._clusters([]), [])

    def test_bare_ordinal_of_the_unit_but_not_a_full_designation(self):
        r = S.ordinal_regexes({'desig': [(11, 'pennsylvania')]})
        self.assertTrue(r.search('the Eleventh lost 20 men'))
        self.assertTrue(r.search('the 11th was ordered'))
        self.assertIsNone(r.search('the 111th and 21,000 men, 11,000 men'))
        self.assertTrue(S.BARE_STOP.match(' Pennsylvania'))
        self.assertTrue(S.BARE_STOP.match(' Corps'))
        self.assertIsNone(S.BARE_STOP.match(' lost 20 men'))

    def test_bare_battery(self):
        self.assertTrue(S.BARE_BATTERY.search('The battery lost four horses'))
        self.assertTrue(S.BARE_BATTERY.search('my guns were silenced'))
        self.assertIsNone(S.BARE_BATTERY.search('the batteries opened'))

    def test_guns_of_a_battery_stated_by_the_calibre(self):
        import re
        rx = re.compile('guns|pieces|pounder|inch', re.I)
        for t in ["Stevens' (Fifth Maine, six 12-pounders)", "Taft's six 20-pounder Parrotts", 'four 3-inch guns', 'six 3-inch']:
            self.assertTrue(S.stmt_hits(t, 'guns', None, rx, 'inline'), t)
        self.assertFalse(S.stmt_hits('the guns were silent', 'guns', None, rx, 'inline'))

    def test_badge_words_of_a_corps(self):
        self.assertTrue(S.BADGE_WORDS.search('the Twelfth Corps wore a star'))
        self.assertTrue(S.BADGE_WORDS.search('the badge was a trefoil'))
        self.assertIsNone(S.BADGE_WORDS.search('the corps marched at dawn'))

    def test_division_and_brigade_numbers(self):
        u = units()
        self.assertEqual(S.division_number('us-3c-1d-ward'), 1)
        self.assertEqual(S.ordinal_of('us-3c-1d-ward', u), 2)
        self.assertEqual(S.ordinal_of('us-1c-3d', u), 3)

    def test_recall_population_is_quotes_of_the_text_layer_in_held_texts(self):
        pop = S.recall_population(['us-cav'])
        self.assertTrue(pop)
        for p in pop[:50]:
            self.assertTrue(os.path.isfile(os.path.join(S.ROOT, p['rel'])))
            self.assertGreater(p['end'], p['offset'])
            self.assertIn(p['field'], S.RECALL_FIELDS)

    def test_recall_interval_of_a_count(self):
        lo, hi = S.clopper_pearson(97, 300)
        self.assertTrue(0.26 < lo < 0.30 and 0.37 < hi < 0.40, (lo, hi))


if __name__ == '__main__':
    unittest.main()
