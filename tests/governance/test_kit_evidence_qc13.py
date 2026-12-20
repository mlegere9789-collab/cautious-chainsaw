"""Tests of the QC-13 mechanical rules of the kit evidence checker (tools/bt/kit_evidence_qc13.py, hooked in kit_evidence_check.py):
CLAIM_TOKENS_IN_SUPPORT, QUOTE_NAMES_UNIT, ASOF_DAY_IN_SUPPORT, GAP_SCOPE_DECLARED, GAP_SEARCH_ALL_SOURCES.
The defect fixtures are the lines of the QC-13 verdict rows as they stood in the evidence files when the QC-13 sample was drawn (tests/governance/fixtures/qc13_defect_lines.json: copies of the lines
and of the unit entries, so the tests do not depend on the data the fixes have since changed).
Run: python3 -I tests/governance/test_kit_evidence_qc13.py"""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc13 as Q
import kit_evidence_rules as RU

FIX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc13_defect_lines.json'), encoding='utf-8'))
REG = {'name': '57th PA', 'name_printed': '57th', 'level': 'regiment', 'search_terms': ['57th Pennsylvania', 'Fifty-seventh Pennsylvania']}


def ev(**kw):
    o = {'type': 'evidence', 'id': 't:0001', 'unit_id': 'u', 'field': 'commander', 'basis': 'report_text', 'tier': 'documented', 'as_of': '1863-07-01/1863-07-03', 'source_id': 'S',
         'quote': 'Fifty-seventh Pennsylvania, Col. John Smith.', 'value': {'name': 'John Smith', 'rank': 'Colonel', 'order': 1}}
    o.update(kw)
    return o


def codes(o, entry=REG, anchors=None):
    return sorted({c for c, _m in Q.line_findings(o, entry, anchors)})


def anchor(text):
    return [{'text': text, 'offset': 1}]


class Claims(unittest.TestCase):
    def test_supported_detail_is_clean(self):
        o = ev(field='roster', value={'designation': '57th Pennsylvania', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'Col. John Smith commanded'}, quote='Fifty-seventh Pennsylvania, Col. John Smith.')
        self.assertEqual(codes(o), [])

    def test_name_from_another_passage(self):
        o = ev(field='roster', value={'designation': '57th Pennsylvania', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'Brunson commanded the battalion until Pegram joined on 30 June (Walker)'},
               quote='Pegram\'s Battalion. Maj. W. J. Pegram. Capt. E. B. Brunson. Fifty-seventh Pennsylvania.')
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        msg = Q.claim_findings(o, REG, [])[0][1]
        self.assertIn('Walker', msg)
        self.assertIn('June', msg)
        self.assertIn('30', msg)

    def test_anchor_carries_the_claim(self):
        o = ev(field='roster', value={'designation': '57th Pennsylvania', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'Brunson commanded until Pegram joined on 30 June (Walker)'},
               quote='Pegram\'s Battalion. Maj. W. J. Pegram. Capt. E. B. Brunson. Fifty-seventh Pennsylvania.')
        a = anchor('Captain Brunson until Major Pegram assumed command on June 30, at Cashtown, Walker')
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, REG, a))

    def test_note_is_not_a_support(self):
        o = ev(field='roster', value={'designation': '57th Pennsylvania', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'Baxter adds that he rejoined'}, note='Baxter says he rejoined the regiment.')
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_person_initials_not_printed_beside_the_surname(self):
        o = ev(quote='Manning reported in command of Fiftieth Georgia, June 22', value={'name': 'W. R. Manning', 'rank': 'Colonel', 'order': 1})
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, {'name': '50th Georgia', 'level': 'regiment', 'search_terms': ['50th Georgia']}))
        a = anchor('50th Georgia, Col. W. R. Manning.')
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, {'name': '50th Georgia', 'level': 'regiment', 'search_terms': ['50th Georgia']}, a))

    def test_rank_not_printed(self):
        o = ev(quote='Fifty-seventh Pennsylvania, John Smith.', value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1})
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(ev(quote='Fifty-seventh Pennsylvania, Col. John Smith.')))
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(ev(quote='Fifty-seventh Pennsylvania, Lieutenant-Colonel John Smith.')))      # a lieutenant colonel is not a colonel
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(ev(quote='Fifty-seventh Pennsylvania, Lieut. Col. John Smith.', value={'name': 'John Smith', 'rank': 'Lieutenant Colonel', 'order': 1})))

    def test_company_letter(self):
        o = ev(field='officer', quote='Lieut. Augustus W. Proseus, 111th Infantry.', value={'name': 'Augustus W. Proseus', 'rank': 'Lieutenant', 'role': 'company', 'company': 'E'})
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, {'name': '111th NY', 'level': 'regiment', 'search_terms': ['111th New York', '111th Infantry']}))
        o2 = ev(field='officer', quote='Lieut. Augustus W. Proseus, of Company E, 111th Infantry.', value={'name': 'Augustus W. Proseus', 'rank': 'Lieutenant', 'role': 'company', 'company': 'E'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o2, {'name': '111th NY', 'level': 'regiment', 'search_terms': ['111th New York', '111th Infantry']}))

    def test_quoted_words_of_a_note_must_be_in_the_support(self):
        o = ev(field='arms', kit_field='weapon', value={'weapons': [{'printed': 'rifles', 'note': 'the report says "brand new Springfield rifles"'}]}, quote='Fifty-seventh Pennsylvania was armed with rifles.')
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o['quote'] = 'Fifty-seventh Pennsylvania was armed with brand new Springfield rifles.'
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_printed_compound_not_in_the_quote(self):
        o = ev(field='dress', kit_field='badge', value={'items': [{'printed': 'five-pointed star, white (Second Division)'}]}, quote='white stars cut out of flannel to wear upon our hats')
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_ocr_hyphenation_and_abbreviation_are_normalised(self):
        o = ev(quote='7th Tennessee, Lieut. Col. S. G. Shep-ard.', value={'name': 'S. G. Shepard', 'rank': 'Lieutenant Colonel', 'order': 1, 'role': 'Lieut. Col. commanding'}, field='commander')
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, {'name': '7th Tennessee', 'level': 'regiment', 'search_terms': ['7th Tennessee']}))
        o = ev(quote='Eighty-first Pennsylvania, Col. John Smith, wounded.', value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1, 'role': 'commanding the 81st Pennsylvania'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, {'name': '81st PA', 'level': 'regiment', 'search_terms': ['81st Pennsylvania']}))

    def test_waiver_and_stale_waiver(self):
        o = ev(field='roster', value={'designation': '57th Pennsylvania', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'Baxter adds that he rejoined'})
        o['waive_rules'] = {'CLAIM_TOKENS_IN_SUPPORT': 'the sentence states the rejoining in the report of the same page'}
        errs, waived = RU.resolve(o, Q.line_findings(o, REG, []))
        self.assertEqual(waived, ['CLAIM_TOKENS_IN_SUPPORT'])
        self.assertEqual([c for c, _m in errs], [])
        ok = ev()
        ok['waive_rules'] = {'CLAIM_TOKENS_IN_SUPPORT': 'the sentence states the rejoining in the report of the same page'}
        errs, _w = RU.resolve(ok, Q.line_findings(ok, REG, []))
        self.assertIn('WAIVER', [c for c, _m in errs])                                    # a waiver with no finding is stale

    def test_mutation_removing_the_anchor_flags(self):
        o = ev(field='roster', value={'designation': '57th Pennsylvania', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'taken prisoner passing through Gettysburg (Wheelock)'})
        a = anchor('Wheelock was taken prisoner passing through Gettysburg')
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, REG, a))
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, REG, []))
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, REG, anchor('Gettysburg')))             # a partial anchor still misses Wheelock

    def test_marker_detail_is_read_from_the_table_entries(self):
        o = ev(field='roster', value={'designation': 'Brigade', 'kind': 'brigade', 'engaged': 'not_stated',
                                      'detail': 'Read from the table entries that follow the heading (each regiment has its own line in this group), not from the quoted words: 41st New York, 54th New York'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_inferred_lines_are_read_too(self):
        o = ev(tier='inferred', field='officer', quote='Lieut. Augustus W. Proseus, 111th Infantry.', note='unit read from the list', value={'name': 'Augustus W. Proseus', 'rank': 'Lieutenant', 'role': 'company', 'company': 'E'})
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, {'name': '111th NY', 'level': 'regiment', 'search_terms': ['111th Infantry']}))


class QuoteNamesUnit(unittest.TestCase):
    def table(self, **kw):
        base = dict(basis='organization_table', tier='inferred', quote='Capt. E. B. Brunson.', note='row label above', field='commander', value={'name': 'E. B. Brunson', 'rank': 'Captain', 'order': 2})
        base.update(kw)
        return ev(**base)

    def test_bare_table_entry_is_flagged(self):
        self.assertIn('QUOTE_NAMES_UNIT', codes(self.table()))

    def test_row_label_anchor_clears_it(self):
        self.assertNotIn('QUOTE_NAMES_UNIT', codes(self.table(), REG, anchor('Fifty-seventh Pennsylvania: Col. John Smith.')))

    def test_quote_naming_the_unit_is_clean(self):
        self.assertNotIn('QUOTE_NAMES_UNIT', codes(self.table(quote='Fifty-seventh Pennsylvania: Capt. E. B. Brunson.')))

    def test_footnote_basis(self):
        o = self.table(basis='footnote', quote='*2d Company Minnesota Sharpshooters attached.')
        self.assertIn('QUOTE_NAMES_UNIT', codes(o))

    def test_narrative_basis_is_not_read(self):
        self.assertNotIn('QUOTE_NAMES_UNIT', codes(self.table(basis='report_text')))

    def test_note_that_denies_what_the_quote_prints(self):
        o = ev(tier='inferred', note='The quoted passage does not name the unit by itself, so the line is inferred.', quote='Fifty-seventh Pennsylvania, Col. John Smith.')
        self.assertIn('QUOTE_NAMES_UNIT', codes(o))


class DayInSupport(unittest.TestCase):
    def line(self, **kw):
        base = dict(as_of='1863-07-02', quote='Fifty-seventh Pennsylvania, Col. John Smith, was wounded.', tier='documented', note='x')
        base.update(kw)
        return ev(**base)

    def test_day_not_in_quote_documented(self):
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(self.line()))

    def test_day_in_quote(self):
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(self.line(quote='On July 2 the Fifty-seventh Pennsylvania, Col. John Smith, was wounded.')))
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(self.line(quote='On the 2d the Fifty-seventh Pennsylvania, Col. John Smith, was wounded.')))

    def test_day_in_anchor(self):
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(self.line(), REG, anchor('On the morning of July 2 the brigade formed.')))

    def test_inferred_with_basis_in_note(self):
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(self.line(tier='inferred', note='The sentence names no day; as_of 2 July is the day of the report heading.')))
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(self.line(tier='inferred', note='The sentence names no day.')))

    def test_range_ends_are_both_read(self):
        o = self.line(as_of='1863-07-02/1863-07-03', quote='On July 2 the Fifty-seventh Pennsylvania, Col. John Smith, was wounded.')
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(o))
        o['quote'] = 'On July 2 and 3 the Fifty-seventh Pennsylvania, Col. John Smith, was wounded.'
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(o))

    def test_battle_window_is_the_undated_default(self):
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(self.line(as_of='1863-07-01/1863-07-03')))

    def test_table_single_day_needs_the_heading_anchor(self):
        o = self.line(basis='present_for_duty', as_of='1863-06-30', quote='Fifty-seventh Pennsylvania 450')
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(o))
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(o, REG, anchor('Abstract from returns of the Army of the Potomac, June 30, 1863.')))

    def test_table_range_is_the_span_of_the_heading(self):
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(self.line(basis='casualty_return', as_of='1863-07-01/1863-07-04')))

    def test_change_date_must_be_stated(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='Fifty-seventh Pennsylvania, Col. John Smith, was killed.',
               value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1, 'change': {'event': 'killed', 'date': '1863-07-04'}})
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(o))

    def test_month_edge_bounds_are_not_printed_days(self):
        o = self.line(tier='inferred', as_of='1861-06-01/1861-12-31', quote='The battalion was armed in 1861 with flintlocks.', note='Armed after Sumter in 1861.')
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(o))


# the QC-13 defect lines (copies as sampled): which of the four classes flags each one; the others are listed with the reason no token rule can see them
EXPECT = {
    # claim from a passage the line neither quotes nor anchors
    'cs-art-3c:0025': 'CLAIM_TOKENS_IN_SUPPORT', 'cs-art-3c:0015': 'CLAIM_TOKENS_IN_SUPPORT', 'cs-cav:0268': 'CLAIM_TOKENS_IN_SUPPORT', 'cs-heth:0127': 'CLAIM_TOKENS_IN_SUPPORT',
    'cs-mclaws:0029': 'CLAIM_TOKENS_IN_SUPPORT', 'us-12c:0227': 'CLAIM_TOKENS_IN_SUPPORT', 'us-1c:0083': 'CLAIM_TOKENS_IN_SUPPORT', 'us-1c:0156': 'CLAIM_TOKENS_IN_SUPPORT',
    'us-1c:0529': 'CLAIM_TOKENS_IN_SUPPORT', 'us-2c-1d:0022': 'CLAIM_TOKENS_IN_SUPPORT', 'us-2c-2d3d:0027': 'CLAIM_TOKENS_IN_SUPPORT', 'us-2c-2d3d:0252': 'CLAIM_TOKENS_IN_SUPPORT',
    'us-3c-1d:0047': 'CLAIM_TOKENS_IN_SUPPORT', 'us-3c-1d:0076': 'CLAIM_TOKENS_IN_SUPPORT', 'us-3c-1d:0233': 'CLAIM_TOKENS_IN_SUPPORT', 'us-6c:0093': 'CLAIM_TOKENS_IN_SUPPORT',
    'us-11c:0221': 'CLAIM_TOKENS_IN_SUPPORT', 'us-11c:0223': 'CLAIM_TOKENS_IN_SUPPORT', 'us-11c:0219': 'CLAIM_TOKENS_IN_SUPPORT', 'cs-art-2c:0123': 'CLAIM_TOKENS_IN_SUPPORT',
    'us-11c:0165': 'CLAIM_TOKENS_IN_SUPPORT', 'us-1c:0282': 'CLAIM_TOKENS_IN_SUPPORT', 'us-3c-1d:0407': 'CLAIM_TOKENS_IN_SUPPORT',
    # as_of day (or bound) that no quote or anchor states
    'cs-art-2c:0093': 'ASOF_DAY_IN_SUPPORT', 'cs-art-3c:0071': 'ASOF_DAY_IN_SUPPORT', 'cs-rodes:0268': 'ASOF_DAY_IN_SUPPORT', 'cs-rodes:0269': 'ASOF_DAY_IN_SUPPORT', 'us-1c:0250': 'ASOF_DAY_IN_SUPPORT',
    'us-1c:0251': 'ASOF_DAY_IN_SUPPORT', 'us-2c-2d3d:0435': 'ASOF_DAY_IN_SUPPORT', 'us-3c-1d:0292': 'ASOF_DAY_IN_SUPPORT', 'us-5c:0231': 'ASOF_DAY_IN_SUPPORT', 'us-art-reserve-horse:0271': 'ASOF_DAY_IN_SUPPORT',
    'cs-rodes:0182': 'ASOF_DAY_IN_SUPPORT',
    # the unit is named by neither the quote nor an anchor
    'cs-heth:0039': 'QUOTE_NAMES_UNIT',
}
# defect rows of QC 13 that are not of the four token classes (reader judgment of meaning: a hedge word, the kind of a figure, a stale or garbled note, a waiver that is wrong) or are read by a rule that already exists
OUT_OF_CLASS = {
    'cs-pender:0137': 'the quote prints 1st and 2d; the defect is which day the effective total belongs to (meaning)',
    'us-1c:0574': 'range as_of wider than the report heading: ASOF_REPORT_DAY (already a rule, the line carried a waiver)',
    'us-2c-2d3d:0377': 'the day is in the quoted sentence that precedes the uniform clause: meaning of a clause',
    'us-2c-2d3d:0176': 'the note names a day for a multi-day battle: meaning',
    'us-2c-2d3d:0184': 'as_of 2 July with a note that states no basis; the table-free narrative line carries the day in its note',
    'us-3c-2d:0207': 'the quote lists the ordinals of several regiments of one state: a list, not a designation the unit patterns read',
    'us-3c-2d:0209': 'same as us-3c-2d:0207',
    'us-12c:0246': 'share all over-read (quantifier of the passage): meaning', 'us-2c-2d3d:0179': 'value bound misread (a fraction of over 300): meaning',
    'us-3c-1d:0127': 'stale process sentence in a note: PROCESS_TRACE (extended with the phrases of QC 13)', 'us-3c-1d:0386': 'same: PROCESS_TRACE', 'us-1c:0106': 'note contradicts tier: meaning',
    'us-5c:0223': 'garbled note: meaning', 'cs-cav:0261': 'TIER_UNIT (already a rule)',
}


class Qc13Fixtures(unittest.TestCase):
    def test_every_fixture_is_classified(self):
        listed = {k.split('#')[0] for k in EXPECT} | set(OUT_OF_CLASS)
        gap_ids = {'cs-hood:0161', 'cs-pickett:0121', 'us-2c-1d:0455', 'cs-heth:0171', 'us-11c:0268'}
        self.assertEqual(set(FIX) - listed - gap_ids, set(), 'a QC-13 defect line is neither expected nor listed as out of class')

    def test_defect_lines_are_flagged_by_the_new_rules(self):
        for key, code in EXPECT.items():
            lid = key.split('#')[0]
            r = FIX[lid]
            o = r['line']
            got = {c for c, _m in Q.line_findings(o, r['unit'], o.get('anchor') or [])}
            self.assertIn(code, got, '%s should be flagged %s, got %s' % (lid, code, sorted(got)))

    def test_old_rules_did_not_see_them(self):
        seen = 0
        for lid, r in FIX.items():
            o = r['line']
            if o.get('type') != 'evidence' or not isinstance(o.get('quote'), str):
                continue
            errs, _w = RU.resolve(o, RU.line_findings(o, r['unit'], ' '.join(a['text'] for a in o.get('anchor') or []), anchors=[{'text': a['text'], 'ctx': a['text']} for a in o.get('anchor') or []]))
            seen += bool(errs)
        self.assertLess(seen, len(EXPECT) // 2, 'the earlier rules flagged fewer than half of the QC-13 lines (they passed strict at the time of the sample)')


# ---------------------------------------------------------------------------------------------------------------------------------
# gaps: GAP_SCOPE_DECLARED, GAP_SEARCH_ALL_SOURCES and the index tool
import tempfile
import kit_gap_search as G

UID = 'cs-1c-pickett-garnett-8va'


def gap(**kw):
    o = {'type': 'gap', 'id': 'g:0001', 'unit_id': UID, 'field': 'arms', 'kit_field': 'bayonet', 'searched': [{'source_id': 'OR27-2', 'terms': 'bayonet'}], 'result': 'not_found'}
    o.update(kw)
    return o


def scope_for(g, passages=0, parent=0, index='ix'):
    units = G.all_units()
    return {'index': index, 'sources': 'all held texts', 'sig': G.gap_sig(g), 'unit_terms': sorted({t for u in G.gap_units(g) for t in G.unit_term_list(units[u], units)}), 'field_terms': G.field_regex(g), 'passages': passages, 'parent_level': parent}


def record_for(g, passages, parent=0, index='ix'):
    return {'index': {'id': index}, 'gaps': {g['id']: {'sig': G.gap_sig(g), 'parent': {'n': parent, 'sha': 'x'}, 'auto': {'n': 0}, 'passages': passages}}}


class GapRules(unittest.TestCase):
    def test_a_gap_without_scope_is_flagged(self):
        self.assertEqual([c for c, _m in Q.gap_scope_findings(gap())], ['GAP_SCOPE_DECLARED'])

    def test_a_gap_with_its_scope_is_clean(self):
        g = gap()
        g['scope'] = scope_for(g)
        self.assertEqual(Q.gap_scope_findings(g), [])

    def test_scope_with_the_words_of_another_field_is_flagged(self):
        g = gap()
        g['scope'] = scope_for(g)
        g['scope']['field_terms'] = 'uniform|jacket'
        self.assertIn('field', Q.gap_scope_findings(g)[0][1])
        g['scope'] = scope_for(g)
        g['scope']['unit_terms'] = ['1st Nowhere']
        self.assertIn('unit_terms', Q.gap_scope_findings(g)[0][1])

    def test_scope_made_for_other_units_is_stale(self):
        g = gap()
        g['scope'] = scope_for(g)
        g['unit_id'] = 'cs-1c-pickett-garnett-18va'
        self.assertTrue(Q.gap_scope_findings(g))

    def test_search_record_missing(self):
        g = gap()
        g['scope'] = scope_for(g)
        self.assertEqual([c for c, _m in Q.gap_search_findings(g, {'index': {'id': 'ix'}, 'gaps': {}})], ['GAP_SEARCH_ALL_SOURCES'])

    def test_open_passage_is_a_contradicted_gap(self):
        g = gap()
        ps = [{'key': 'k1', 'source': 'tmp/library/x.txt', 'snippet': 'the eighth virginia fixed bayonets', 'verdict': 'open'}]
        g['scope'] = scope_for(g, 1)
        self.assertIn('without a disposition', Q.gap_search_findings(g, record_for(g, ps))[0][1])
        ps[0]['verdict'] = 'not_a_statement'
        self.assertEqual(Q.gap_search_findings(g, record_for(g, ps)), [])

    def test_a_verdict_outside_the_list_is_open(self):
        g = gap()
        ps = [{'key': 'k1', 'source': 's', 'snippet': 'x', 'verdict': 'contradicts'}]
        g['scope'] = scope_for(g, 1)
        self.assertTrue(Q.gap_search_findings(g, record_for(g, ps)))

    def test_record_older_than_the_gap_and_wrong_counts(self):
        g = gap()
        g['scope'] = scope_for(g, 0)
        rec = record_for(g, [])
        rec['gaps'][g['id']]['sig'] = 'old'
        self.assertIn('older', Q.gap_search_findings(g, rec)[0][1])
        rec = record_for(g, [], index='other')
        self.assertIn('index', Q.gap_search_findings(g, rec)[0][1])
        g['scope']['passages'] = 3
        self.assertIn('scope.passages', Q.gap_search_findings(g, record_for(g, []))[0][1])
        g['scope']['passages'] = 0
        g['scope']['parent_level'] = 2
        self.assertIn('parent_level', Q.gap_search_findings(g, record_for(g, [], parent=0))[0][1])

    def test_unit_search_over_a_small_corpus(self):
        corpus = [('a.txt', 'The Eighth Virginia, Colonel Hunton, rushed up the slope and used the bayonet on the guns at the wall. ' + 'x ' * 300 + 'The Eighth Virginia marched.'),
                  ('b.txt', 'The Seventh Maine took off the hats. ' + 'Far away at the other end of the field, many miles from any camp or road, ' * 8 + 'A bayonet factory was in Hartford.')]
        with tempfile.TemporaryDirectory() as td:
            ix = os.path.join(td, 'ix.sqlite')
            G.build_index(corpus, ix)
            S = G.Searcher(ix)
            ps = S.gap_passages(gap())
            self.assertEqual([p['source'] for p in ps], ['a.txt'])
            self.assertIn('bayonet', ps[0]['snippet'])
            self.assertEqual(ps[0]['via'], 'unit')
            # another field's words find nothing in the same text
            self.assertEqual(S.gap_passages(gap(kit_field='shoes')), [])

    def test_the_five_defect_gaps_carry_no_scope_in_the_sample_lines(self):
        for gid in ('cs-hood:0161', 'cs-pickett:0121', 'us-2c-1d:0455', 'cs-heth:0171', 'us-11c:0268'):
            self.assertIn(gid, FIXGAPS)
            self.assertEqual([c for c, _m in Q.gap_scope_findings(FIXGAPS[gid])], ['GAP_SCOPE_DECLARED'])



class Mutations(unittest.TestCase):
    """Mutation checks: with one detector of a rule switched off, the case the detector exists for is no longer flagged (so the case tests above do test that detector)."""

    def case_detail(self):
        return ev(field='roster', value={'designation': '57th Pennsylvania', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'Brunson commanded the battalion until Pegram joined on 30 June (Walker)'},
                  quote="Pegram's Battalion. Maj. W. J. Pegram. Capt. E. B. Brunson. Fifty-seventh Pennsylvania.")

    def msg(self, o, entry=REG, anchors=None):
        return ' '.join(Q._describe(d['miss']) for d in Q.claim_details(o, entry, anchors))

    def test_each_token_detector_matters(self):
        from unittest import mock
        o = self.case_detail()
        base = self.msg(o)
        for tok in ('Walker', 'June', '30'):
            self.assertIn(tok, base)
        with mock.patch.object(Q, 'proper_tokens', lambda s: []):
            self.assertNotIn('Walker', self.msg(o))
        with mock.patch.object(Q, 'month_tokens', lambda s: []):
            self.assertNotIn('June', self.msg(o))
        with mock.patch.object(Q, 'number_tokens', lambda s: []):
            self.assertNotIn('30', self.msg(o))

    def test_name_company_quote_detectors(self):
        from unittest import mock
        man = ev(quote='Manning reported in command of Fiftieth Georgia, June 22', value={'name': 'W. R. Manning', 'rank': 'Colonel', 'order': 1})
        e50 = {'name': '50th Georgia', 'level': 'regiment', 'search_terms': ['50th Georgia']}
        self.assertTrue(Q.claim_findings(man, e50, []))
        with mock.patch.object(Q, 'name_findings', lambda n, s: []), mock.patch.object(Q, 'rank_findings', lambda r, n, s: []):
            self.assertEqual(Q.claim_findings(man, e50, []), [])
        co = ev(field='officer', quote='Lieut. A. W. Proseus, 111th Infantry.', value={'name': 'A. W. Proseus', 'rank': 'Lieutenant', 'role': 'company', 'company': 'E'})
        e111 = {'name': '111th NY', 'level': 'regiment', 'search_terms': ['111th Infantry']}
        self.assertTrue(Q.claim_findings(co, e111, []))
        with mock.patch.object(Q, 'support_company', lambda s, l: True):
            self.assertEqual(Q.claim_findings(co, e111, []), [])
        qn = ev(field='arms', kit_field='weapon', value={'weapons': [{'printed': 'rifles', 'note': 'the report says "brand new Springfield rifles"'}]}, quote='Fifty-seventh Pennsylvania was armed with rifles.')
        self.assertTrue(Q.claim_findings(qn, REG, []))
        with mock.patch.object(Q, 'quoted_spans', lambda s: []):
            self.assertEqual(Q.claim_findings(qn, REG, []), [])

    def test_unit_and_day_detectors(self):
        from unittest import mock
        o = ev(basis='organization_table', tier='inferred', quote='Capt. E. B. Brunson.', note='row label above', field='commander', value={'name': 'E. B. Brunson', 'rank': 'Captain', 'order': 2})
        self.assertTrue(Q.quote_unit_findings(o, REG, []))
        with mock.patch.object(RU, 'names_unit', lambda e, t: True):
            self.assertEqual(Q.quote_unit_findings(o, REG, []), [])
        d = ev(as_of='1863-07-02', quote='Fifty-seventh Pennsylvania, Col. John Smith, was wounded.', note='x')
        self.assertTrue(Q.day_support_findings(d, []))
        with mock.patch.object(Q, '_has_day', lambda pts, day: True):
            self.assertEqual(Q.day_support_findings(d, []), [])

    def test_gap_detectors(self):
        from unittest import mock
        g = gap()
        g['scope'] = scope_for(g, 1)
        rec = record_for(g, [{'key': 'k', 'source': 's', 'snippet': 'x', 'verdict': 'open'}])
        self.assertTrue(Q.gap_search_findings(g, rec))
        with mock.patch.object(Q, 'GAP_VERDICTS', ('open',)):
            self.assertEqual(Q.gap_search_findings(g, rec), [])
        g2 = dict(g, unit_id='cs-1c-pickett-garnett-18va')
        self.assertIn('sig', Q.gap_scope_findings(g2)[0][1])
        with mock.patch.object(G, 'gap_sig', lambda gp: g['scope']['sig']):
            self.assertNotIn('sig', ' '.join(m for _c, m in Q.gap_scope_findings(g2)).replace('unit_terms', ''))



class Followup(unittest.TestCase):
    """Rule repairs made while the 94 + 10 + 7 hits of the first three rules were read against the held text (every case here is a true fact the rule could not see, or a mistake the repair must not allow)."""

    def off(self, **kw):
        base = dict(field='officer', quote='Lieutenant-Colonel Dudley lost a leg; Captains Holloway, Ives, and Shaf er, and Lieutenants Wilson, Schlagle, Campbell, Patrick, Gisse, and Nash were also wounded.',
                    value={'name': 'Patrick', 'rank': 'Lieutenant', 'role': 'company', 'event': 'wounded'})
        base.update(kw)
        return ev(**base)

    def test_enumeration_headed_by_a_rank_word(self):
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(self.off()))
        o = self.off(value={'name': 'Ives', 'rank': 'Lieutenant', 'role': 'company', 'event': 'wounded'})                 # Ives is in the list of Captains
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_enumeration_is_broken_by_a_sentence(self):
        o = self.off(quote='Lieutenants Wilson, Campbell were wounded. The brigade fell back; Patrick brought off the guns.')
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_enumeration_with_company_letters_and_of_company(self):
        o = self.off(quote='The killed were: Captains Andrew Ackerman, of Company C; Luther Martin, of Company D, and Dorastus Logan, of Company H.',
                     value={'name': 'Luther Martin', 'rank': 'Captain', 'role': 'company', 'event': 'killed'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_compound_lieutenant_colonel_is_not_a_colonel(self):
        o = self.off(quote='Lieutenant-Colonel [D. R. E.] Winn was killed and Lieutenant-Colonel [S. P.] Lumpkin fell.', value={'name': 'S. P. Lumpkin', 'rank': 'Colonel', 'role': 'field', 'event': 'wounded'})
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o['value']['rank'] = 'Lieutenant Colonel'
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_rank_in_apposition(self):
        o = self.off(quote='John Jones, jr. , adjutant, reported himself wounded.', value={'name': 'John Jones, jr.', 'rank': 'Adjutant', 'role': 'staff', 'event': 'wounded'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o = self.off(quote='Hancock, Colonel Smith said.', value={'name': 'Hancock', 'rank': 'Colonel', 'role': 'staff', 'event': 'wounded'})                 # the rank belongs to the next name
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_damaged_commanding_after_a_signature(self):
        o = ev(quote='Respectfully, J. S. HOFFMAN, Colonel, Comtiumding Brigade.', value={'name': 'John S. Hoffman', 'rank': 'Colonel', 'order': 2})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o = ev(quote='Respectfully, J. S. HOFFMAN, Colonel of a company of comrades.', value={'name': 'John S. Hoffman', 'rank': 'Colonel', 'order': 2})
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_damaged_lieut_before_col(self):
        o = ev(quote='Report of Ideut. Col. Henry S. Huidekoper, One hundred and fiftieth.', value={'name': 'Henry S. Huidekoper', 'rank': 'Lieutenant Colonel', 'order': 2})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o = ev(quote='Report of Col. Henry S. Huidekoper, One hundred and fiftieth.', value={'name': 'Henry S. Huidekoper', 'rank': 'Lieutenant Colonel', 'order': 2})
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_compound_numbers_survive_dehyphenation(self):
        o = ev(field='detachment', quote='a detail of fifty-three men from the 83d and 94th New York regiments, ninety-one in all',
               value={'companies_absent': [], 'attached': 'a detail of fifty-three men', 'detail': 'ninety-one men'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o['value']['attached'] = 'a detail of fifty-four men'
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o = ev(field='strength', quote='numbered about two hundred and seventy-\nfive officers and men', value={'low': 275, 'high': 275, 'men': 'officers_and_men', 'text_figure': 'about two hundred and seventy-five'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_three_letter_unit_name(self):
        lee = {'name': 'Lee battery', 'level': 'battery', 'search_terms': ['Lee battery']}
        o = ev(basis='organization_table', tier='inferred', quote='Lee (Virginia) Battery : Capt. C. I. Raine.', field='commander', value={'name': 'C. I. Raine', 'rank': 'Captain', 'order': 1})
        self.assertNotIn('QUOTE_NAMES_UNIT', codes(o, lee))
        o['quote'] = 'Capt. C. I. Raine.'
        self.assertIn('QUOTE_NAMES_UNIT', codes(o, lee))
        reg = {'name': '12th NY', 'level': 'regiment', 'search_terms': ['12th New York']}              # a unit with a longer name is not named by any three-letter word
        o = ev(basis='organization_table', tier='inferred', quote='Col. Joe New, Capt. Ned.', field='commander', value={'name': 'Joe New', 'rank': 'Colonel', 'order': 1})
        self.assertIn('QUOTE_NAMES_UNIT', codes(o, reg))

    def test_battery_in_the_form_of_the_records(self):
        pac = {'name': 'PA C', 'name_printed': 'PA C and F', 'level': 'battery', 'search_terms': ["Thompson's"]}
        o = ev(basis='effective_total', tier='inferred', quote='Effective strength, 5 officers and 100 men', field='strength', value={'low': 105, 'high': 105, 'men': 'officers_and_men'})
        self.assertIn('QUOTE_NAMES_UNIT', codes(o, pac))
        self.assertNotIn('QUOTE_NAMES_UNIT', codes(o, pac, anchor('relative to Battery "C," Pennsylvania Light Artillery,')))
        self.assertIn('QUOTE_NAMES_UNIT', codes(o, pac, anchor('relative to Battery "D," Pennsylvania Light Artillery,')))
        ma5 = {'name': '5th MA', 'level': 'battery', 'search_terms': ['5th Massachusetts', "Phillips's"]}
        o = ev(basis='footnote', tier='inferred', quote='10th New York Battery attached.', field='detachment', value={'companies_absent': []})
        self.assertNotIn('QUOTE_NAMES_UNIT', codes(o, ma5, anchor('Massachusetts Light, 5tti Battery (E),t Capt. Charles A. Phillips.')))
        self.assertIn('QUOTE_NAMES_UNIT', codes(o, ma5, anchor('Massachusetts Light, 9th Battery: Capt. John Bigelow.')))

    def test_name_in_damaged_letters(self):
        def line(quote, name, rank='Captain'):
            return ev(quote=quote, value={'name': name, 'rank': rank, 'role': 'company', 'event': 'wounded'}, field='officer')
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(line('Captain E. D. Eoath assumed the command.', 'E. D. Roath')))
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(line('Colonel Eichard Byrnes assumed command.', 'Richard Byrnes', 'Colonel')))
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(line('Lieut. Col. John Pulf ord, Fifth Michigan, was wounded.', 'John Pulford', 'Lieutenant Colonel')))
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(line('Captain Thomas Byrnes assumed the command.', 'Richard Byrnes')))               # another man
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(line('Captain Edward Smith assumed the command.', 'John Smith')))                 # the surname alone is not the name
        o = line('Brig. Gen. Samuel W.', 'Samuel W. Crawford', 'Brigadier General')
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o, REG, anchor('William R. Hartshorne. Ceawford. Third Brigade. Col.')))
        o2 = line('Brig. Gen. Thomas W.', 'Samuel W. Crawford', 'Brigadier General')                                                      # other given names before the damaged surname
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o2, REG, anchor('William R. Hartshorne. Ceawford. Third Brigade. Col.')))

    def test_compound_with_one_damaged_letter(self):
        o = ev(field='dress', basis='report_text', quote='tearing them from the hands of the colorhearer, and falling', value={'items': [{'printed': 'tearing them from the hands of the color-bearer', 'item_id': None}]})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o['value']['items'][0]['printed'] = 'tearing them from the hands of the color-guard'
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_july_i_is_july_1(self):
        o = ev(as_of='1863-07-01', quote='WHO FELL HERE JULY I, 1863. 1ST Brigade', basis='report_text')
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(o))
        o = ev(as_of='1863-07-02', quote='WHO FELL HERE JULY I, 1863. 1ST Brigade', basis='report_text')
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(o))

    def test_aide_joined_by_the_ocr_and_hyphenated_compounds(self):
        o = ev(field='officer', quote='Lieuts. George W. Hooker and G. G. Benedict, aidesde-camp, were wounded.', value={'name': 'George W. Hooker', 'rank': 'Lieutenant', 'role': 'aide', 'event': 'wounded'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o = ev(field='detachment', quote='companies A and B were in reserve, making altogether two-fifth of the regiment which took part', value={'companies_absent': [], 'detail': 'making "two-fifth of the regiment" which took part'})
        self.assertNotIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))
        o['value']['detail'] = 'making "three-fifths of the regiment" which took part'
        self.assertIn('CLAIM_TOKENS_IN_SUPPORT', codes(o))

    def test_whole_month_and_whole_year_spans(self):
        o = ev(as_of='1863-02-01/1863-02-28', tier='documented', quote='condemned in February, 1863, the sabres', basis='report_text')
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(o))
        o = ev(as_of='1863-02-01/1863-02-28', tier='documented', quote='condemned in March, 1863, the sabres', basis='report_text')
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(o))
        o = ev(as_of='1861-06-01/1861-08-31', tier='inferred', quote='the gray uniform was exchanged', basis='report_text', note='The quote names no day; as_of takes June to August 1861.')
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(o))
        o = ev(as_of='1862-12-01/1862-12-11', tier='inferred', quote='armed with new rifles', basis='report_text', note='Simons (1888): before the move of 11 December 1862.')           # a note about one day does not carry the first of the month
        self.assertIn('ASOF_DAY_IN_SUPPORT', codes(o))
        o = ev(as_of='1863-01-01/1863-12-31', tier='inferred', quote='a Union officer says', basis='report_text', note='No date is given in the source; the year 1863 is an inferred window (the year of the battle).')
        self.assertNotIn('ASOF_DAY_IN_SUPPORT', codes(o))

FIXGAPS = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc13_defect_gaps.json'), encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
