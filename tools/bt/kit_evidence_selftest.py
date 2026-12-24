"""Self-test of the kit evidence tools (contract validator, number words, report-heading parser, override layer).

    python -I tools/bt/kit_evidence_selftest.py            runs every test, exit 1 on a failure
Every validator test mutates one of the real example lines of docs/battle-theatre/kit/evidence/examples.jsonl and checks that the contract rejects it
with the right code, so the tests fail if a check is weakened. Temporary files live under tmp/kit-plan/selftest/ (gitignored)."""
import copy, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_check as C

TMP = os.path.join(K.ROOT, 'tmp', 'kit-plan', 'selftest')
os.makedirs(TMP, exist_ok=True)
FAILS, N = [], [0]


def ok(name, cond, detail=''):
    N[0] += 1
    print(('PASS ' if cond else 'FAIL ') + name + (' -- ' + str(detail) if (detail and not cond) else ''))
    if not cond:
        FAILS.append(name)


def load_examples():
    out = {}
    with open(os.path.join(K.EV, 'examples.jsonl'), encoding='utf-8') as f:
        for line in f:
            if line.strip():
                o = json.loads(line)
                out[o['id']] = o
    return out


def run(lines, group='examples', any_unit=True, name='t'):
    p = os.path.join(TMP, '%s.jsonl' % name)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        for o in lines:
            f.write((o if isinstance(o, str) else json.dumps(o, ensure_ascii=False)) + '\n')
    return C.check_group(group, p, any_unit=any_unit)


def codes(R):
    return sorted({e['code'] for e in R.errors})


def mut(base, **kw):
    o = copy.deepcopy(base)
    for k, v in kw.items():
        if v is KeyError:
            o.pop(k, None)
        else:
            o[k] = v
    return o


def tests():
    EX = load_examples()
    E1, E2, E3, E4, E5, G6, E7, E8, E9 = (EX['examples:000%d' % i] for i in range(1, 10))
    R = run(list(EX.values()), name='base')
    ok('the nine worked examples validate with no error (OCR-corrected one warns)', not R.errors and any(w['code'] == 'OCR_CORRECTED' for w in R.warnings), R.errors)
    ok('eight evidence lines are accepted and the gap line is recorded', len(R.accepted) == 8 and R.counts['gap'] == 1)

    # --- citation checks -------------------------------------------------------------------------------------------
    R = run([mut(E2, quote=E2['quote'].replace('Fifty-sixth', 'Fifty-seventh'))], name='q1')
    ok('an altered quote is not found', codes(R) == ['QUOTE_NOT_FOUND'], codes(R))
    R = run([mut(E2, offset=E2['offset'] + 1)], name='q2')
    ok('an offset one character off is rejected and the right offset is named', codes(R) == ['OFFSET'] and str(E2['offset']) in R.errors[0]['msg'], R.errors)
    R = run([mut(E2, printed_page=280)], name='q3')
    ok('the page of the running-head model (280) is rejected, the leaf map (282) governs', codes(R) == ['PAGE'] and '282' in R.errors[0]['msg'], R.errors)
    R = run([mut(E2, report_id='OR27-1-R036')], name='q4')
    ok('a wrong report id is rejected', codes(R) == ['REPORT'], R.errors)
    R = run([mut(E2, part=2)], name='q5')
    ok('a wrong part is rejected', 'PART' in codes(R), codes(R))
    R = run([mut(E2, source_id='OR27-9')], name='q6')
    ok('an unknown source is rejected', codes(R) == ['SOURCE'], codes(R))
    R = run([mut(E2, quote='short')], name='q7')
    ok('a too short quote is rejected', codes(R) == ['QUOTE'], codes(R))
    R = run([mut(E2, offset=KeyError)], name='q8')
    ok('a missing offset is rejected', 'OFFSET' in codes(R), codes(R))

    # --- numbers ---------------------------------------------------------------------------------------------------
    v = copy.deepcopy(E2['value'])
    v['officers'] = 18
    v['low'] = v['high'] = 253
    R = run([mut(E2, value=v)], name='n1')
    ok('a number that is not in the quote is rejected (17 officers became 18)', codes(R) == ['NUMBERS'], codes(R))
    R = run([mut(E2, value=v, waive_numbers='test')], name='n2')
    ok('a waiver turns the number error into a warning', not R.errors and any(w['code'] == 'NUMBERS_WAIVED' for w in R.warnings), R.errors)
    v = copy.deepcopy(E3['value'])
    v['pieces'][0]['count'] = 4
    v['total'] = 4
    R = run([mut(E3, value=v)], name='n3')
    ok('a gun count that the quote does not state is rejected', codes(R) == ['NUMBERS'], codes(R))
    ok('number words and digits are read from text', K.numbers_in_text('One hundred and thirty-nine men, twenty-three officers, 1,830 present, six guns, a hundred rounds') >= {139, 23, 1830, 6, 100}, K.numbers_in_text('One hundred and thirty-nine men'))

    # --- tier and lead sources -------------------------------------------------------------------------------------
    p = os.path.join(TMP, 'lead_source.txt')
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write('The 19th Indiana was armed with Springfield rifled muskets of calibre .58 on the first day of the battle.\nIn June the regiment drew new clothing.\n')
    rel = os.path.relpath(p, K.ROOT)
    off = open(p, encoding='utf-8', newline='').read().index('The 19th Indiana')
    src_lead = {'type': 'source', 'id': 'examples:0001', 'title': 'a web page', 'class': 'wikipedia', 'local_path': rel}
    src_ok = {'type': 'source', 'id': 'examples:0001', 'title': 'a regimental history', 'class': 'regimental_or_state_history', 'local_path': rel}
    arms = {'type': 'evidence', 'id': 'examples:0002', 'unit_id': 'us-1c-1d-meredith-19in', 'field': 'arms', 'kit_field': 'weapon', 'value': {'weapons': [{'printed': 'Springfield rifled muskets', 'weapon_id': 'm1861_springfield', 'caliber_in': 0.58, 'share': 'all'}]},
            'basis': 'regimental_history', 'tier': 'documented', 'as_of': '1863-07-01', 'source_id': 'examples:0001', 'part': None, 'report_id': None, 'printed_page': None, 'offset': off, 'quote': 'The 19th Indiana was armed with Springfield rifled muskets of calibre .58 on the first day of the battle.'}
    # the source id of a declaration must be a source id, not a line id: declare under its own id
    src_lead['id'] = 'examples:0001'
    R = run([src_lead, mut(arms, id='examples:0002')], name='l1')
    ok('a declared lead source (wikipedia) cannot carry a documented line', 'LEAD' in codes(R), codes(R))
    R = run([src_lead, mut(arms, tier='inferred', note='the page says so')], name='l2')
    ok('nor an inferred line', 'LEAD' in codes(R), codes(R))
    src_ok2 = dict(src_ok)
    R = run([src_ok2, mut(arms, source_id='examples:0001')], name='l3')
    ok('a declared printed history validates through the plain text engine (no page model: warning only)', not R.errors and any(w['code'] == 'PAGE_UNCHECKED' for w in R.warnings), R.errors)
    bad = dict(src_ok, sha256='0' * 64)
    R = run([bad, mut(arms, source_id='examples:0001')], name='l4')
    ok('a declared source with a wrong sha256 is rejected', 'DECLARE' in codes(R), codes(R))
    R = run([src_ok, mut(arms, source_id='examples:0001', value={'weapons': [{'printed': 'x', 'weapon_id': 'no_such_weapon'}]})], name='l5')
    ok('a weapon id that is not in the catalog is rejected', 'VALUE' in codes(R), R.errors)
    R = run([mut(E1, tier='plausible-procedural')], name='l6')
    ok('plausible-procedural needs a note and a register proposal', codes(R) == ['PROCEDURAL'], codes(R))
    R = run([mut(E1, tier='plausible-procedural', note='design choice', register_proposal='ws-kit-x.md', quote=KeyError, source_id=KeyError, offset=KeyError, report_id=KeyError, printed_page=KeyError, part=KeyError)], name='l7')
    ok('a reasoned plausible-procedural line needs no quote', not R.errors, R.errors)
    R = run([mut(E1, basis='derived')], name='l8')
    ok('a derived line needs derived_from', 'DERIVED' in codes(R), codes(R))

    # --- values and vocabulary ------------------------------------------------------------------------------------
    v = copy.deepcopy(E2['value'])
    v['low'], v['high'] = 300, 252
    R = run([mut(E2, value=v)], name='v1')
    ok('strength low above high is rejected', 'VALUE' in codes(R), codes(R))
    R = run([mut(E2, basis='casualty_return')], name='v2')
    ok('a basis of another field is rejected', 'BASIS' in codes(R), codes(R))
    R = run([mut(E2, field='weapons')], name='v3')
    ok('an unknown field is rejected', 'FIELD' in codes(R), codes(R))
    R = run([mut(E2, surprise=1)], name='v4')
    ok('an unknown key is rejected', 'KEYS' in codes(R), codes(R))
    R = run([mut(E3, kit_field='weapon')], name='v5')
    ok('kit_field belongs to arms and dress only', 'KITFIELD' in codes(R), codes(R))
    R = run([mut(arms, kit_field='headgear', source_id='examples:0001'), src_ok], name='v6')
    ok('arms needs an arms kit field', 'KITFIELD' in codes(R), codes(R))
    v = copy.deepcopy(E3['value'])
    v['pieces'][0]['type_id'] = 'laser_cannon'
    R = run([mut(E3, value=v)], name='v7')
    ok('a piece type that is not in the catalog is rejected', 'VALUE' in codes(R), R.errors)
    v = copy.deepcopy(E3['value'])
    v['total'] = 7
    R = run([mut(E3, value=v)], name='v8')
    ok('a gun total that is not the sum of the counts is rejected', 'VALUE' in codes(R), R.errors)
    R = run([mut(E1, as_of='1863-13-01')], name='v9')
    ok('an impossible date is rejected', 'DATE' in codes(R), codes(R))
    R = run([mut(E1, id='us-1c:0001')], name='v10')
    ok('an id of another group is rejected', 'ID' in codes(R), codes(R))
    R = run([E1, E1], name='v11')
    ok('a duplicate id is rejected', 'ID' in codes(R), codes(R))
    R = run(['{not json', E1], name='v12')
    ok('a line that is not JSON is reported and the rest is still read', 'JSON' in codes(R) and len(R.accepted) == 1, codes(R))

    # --- table rows read from the image ----------------------------------------------------------------------------
    v = copy.deepcopy(E5['value'])
    v['row'] = [2, 25, 12, 121, 4, 46, 211]
    v['total'] = 211
    R = run([mut(E5, value=v)], name='t1')
    ok('a misread table figure (aggregate does not add up) is caught', 'CHECK' in codes(R), codes(R))
    R = run([mut(E5, image=KeyError)], name='t2')
    ok('image_row needs the image block', 'IMAGE' in codes(R), codes(R))
    R = run([mut(E5, image={'pdf_page': 198, 'dpi': 200})], name='t3')
    ok('the scan page of an image block must be the page of the quote', 'IMAGE' in codes(R), codes(R))
    R = run([mut(E5, quote_mode='exact')], name='t4')
    ok('a casualty-return row in exact mode is refused (the OCR scrambles the columns)', 'TABLE' in codes(R) or 'CHECK' in codes(R), codes(R))
    v = copy.deepcopy(E5['value'])
    v['wounded']['enlisted'] = 120
    R = run([mut(E5, value=v)], name='t5')
    ok('value that differs from the row read is caught', 'CHECK' in codes(R), codes(R))
    R = run([mut(E4, quote="Stevens' (Fifth Maine, six 14-pounders battery)")], name='t6')
    ok('an OCR-corrected quote that is not close to the text is rejected', 'QUOTE_NOT_FOUND' in codes(R), codes(R))
    R = run([mut(E4, offset=E4['offset'] + 3000)], name='t7')
    ok('an OCR-corrected quote far from its offset is rejected', 'QUOTE_NOT_FOUND' in codes(R), codes(R))


    # --- the other table layouts ------------------------------------------------------------------------------------
    v = copy.deepcopy(E7['value'])
    v['row'] = [6, 48, None, 55]
    v['total'] = 55
    R = run([mut(E7, value=v)], name='t8')
    ok('a Confederate four-column row whose figures do not add to the aggregate is caught', 'CHECK' in codes(R), codes(R))
    R = run([mut(E7, value=v, waive_numbers='the print footnotes this row')], name='t9')
    ok('a row the print itself does not tally can be waived with the reason, as a warning', not R.errors and any(w['code'] == 'NUMBERS_WAIVED' for w in R.warnings), R.errors)
    v = copy.deepcopy(E7['value'])
    v['killed'] = {'total': 7}
    R = run([mut(E7, value=v)], name='t10')
    ok('a value that differs from the figure read in its column is caught (killed 7, row says 6)', 'CHECK' in codes(R), codes(R))
    v = copy.deepcopy(E7['value'])
    v['row_columns'] = ['killed', 'wounded', 'aggregate', 'missing']
    R = run([mut(E7, value=v)], name='t11')
    ok('a column layout that is not one of the printed layouts is rejected', 'IMAGE' in codes(R) or 'VALUE' in codes(R), codes(R))
    v = copy.deepcopy(E8['value'])
    v['row'] = [None, None, 12, 517, 629]
    v['low'] = v['high'] = 629
    R = run([mut(E8, value=v)], name='t12')
    ok('a strength row whose identity fails (12 + 517 is not the OCR\'s 629) is caught', 'CHECK' in codes(R), codes(R))
    v = copy.deepcopy(E8['value'])
    v['low'] = v['high'] = 530
    R = run([mut(E8, value=v)], name='t13')
    ok('a strength figure that is not one of the cells read is caught', 'CHECK' in codes(R), codes(R))
    v = copy.deepcopy(E8['value'])
    v.pop('identity')
    R = run([mut(E8, value=v)], name='t14')
    ok('a strength row without an identity is accepted with a warning (only a reviewer can check it)', not R.errors and any(w['code'] == 'NO_IDENTITY' for w in R.warnings), R.errors)
    R = run([mut(E3, quote_mode='image_row', image={'pdf_page': 255, 'dpi': 100})], name='t15')
    ok('image_row is for return rows only (not for guns)', 'IMAGE' in codes(R), codes(R))


    # --- a state volume: the page model knows only a range --------------------------------------------------------
    R = run([mut(E9, printed_page='16-19')], name='s1')
    ok('state volume: a page range that is not the range of the page model is rejected', 'PAGE' in codes(R), codes(R))
    R = run([mut(E9, printed_page=15)], name='s2')
    ok('state volume: a page outside the range is rejected', 'PAGE' in codes(R), codes(R))
    R = run([mut(E9, printed_page=17)], name='s3')
    ok('state volume: a page inside the range is accepted with a warning that the model knows only the range', not R.errors and any(w['code'] == 'PAGE_RANGE' for w in R.warnings), (R.errors, [w['code'] for w in R.warnings]))
    R = run([mut(E9, report_id='NY1-S002')], name='s4')
    ok('state volume: the section id must be the section that contains the quote', 'REPORT' in codes(R), codes(R))
    R = run([mut(E9, printed_page=KeyError)], name='s5')
    ok('state volume: a missing page is a warning, not an error', not R.errors and any(w['code'] == 'PAGE_UNCHECKED' for w in R.warnings), R.errors)
    R = run([mut(E9, printed_page='sixteen')], name='s6')
    ok('a page that is neither an integer nor a range is rejected', 'PAGE' in codes(R), codes(R))
    R = run([mut(E9, printed_page=True)], name='s7')
    ok('a boolean is not a page', 'PAGE' in codes(R), codes(R))
    R = run([mut(E2, part=True)], name='s8')
    ok('a boolean is not a part number (True == 1 in Python)', 'PART' in codes(R), codes(R))
    R = run([mut(E9, part=1)], name='s9')
    ok('a state volume has no part number', 'PART' in codes(R), codes(R))

    # --- conflicts, supersession, gaps, coverage -------------------------------------------------------------------
    s2 = mut(E2, id='examples:0007')
    v = copy.deepcopy(E2['value'])
    v['officers'], v['enlisted'], v['low'], v['high'] = 17, 235, 252, 252
    other = {'type': 'evidence', 'id': 'examples:0008', 'unit_id': E2['unit_id'], 'field': 'strength', 'value': {'low': 330, 'high': 330, 'men': 'officers_and_men'}, 'basis': 'taken_into_action', 'tier': 'inferred', 'as_of': '1863-07-01', 'note': 'a second figure for the same quantity',
             'source_id': 'OR27-1', 'part': 1, 'report_id': 'OR27-1-R037', 'printed_page': 282, 'offset': E2['offset'], 'quote': E2['quote']}
    R = run([E2, other], name='c1')
    ok('two different values of one quantity without a declared conflict are rejected', 'CONFLICT' in codes(R), codes(R))
    R = run([mut(E2, conflict={'key': 'us-1c-1d-cutler-56pa|strength|1863-07-01', 'alt': 'A'}), mut(other, conflict={'key': 'us-1c-1d-cutler-56pa|strength|1863-07-01', 'alt': 'B'})], name='c2')
    ok('declared as alternatives they stand side by side', not R.errors, R.errors)
    R = run([mut(E2, conflict={'key': 'us-1c-1d-cutler-56pa|strength|1863-07-01', 'alt': 'A'}), mut(other, conflict={'key': 'us-1c-1d-cutler-56pa|strength|1863-07-01', 'alt': 'A'})], name='c3')
    ok('alternatives need different labels', 'CONFLICT' in codes(R), codes(R))
    R = run([E2, mut(other, supersedes='examples:0002')], name='c4')
    ok('a superseded line leaves no collision and is listed', not R.errors and 'examples:0002' in R.superseded, R.errors)
    R = run([E2, mut(other, supersedes='examples:0099')], name='c5')
    ok('supersedes names an existing earlier line', 'SUPERSEDES' in codes(R), codes(R))
    R = run([E3, E4], name='c6')
    ok('the same quantity on two dates is not a conflict (guns on 1 July and 3 July)', not R.errors, R.errors)
    R = run([mut(G6, searched=[])], name='g1')
    ok('a gap line needs what was searched', 'GAP' in codes(R), codes(R))
    R = run([mut(G6, result='gave_up')], name='g2')
    ok('a gap line needs a result from the vocabulary', 'GAP' in codes(R), codes(R))
    R = run([mut(G6, unit_ids=['us-nonexistent'])], name='g3')
    ok('a gap line names real units', 'UNIT' in codes(R), codes(R))
    # coverage in group mode: a one-unit view
    R = run([mut(E1, id='us-1c:0001'), mut(G6, id='us-1c:0002', unit_ids=['us-1c-1d-meredith-19in'], fields=['arms', 'dress'])], group='us-1c', any_unit=False, name='cov')
    gdoc = K.groups_doc()
    u = next(u for g in gdoc['groups'] if g['id'] == 'us-1c' for u in g['units'] if u['unit_id'] == 'us-1c-1d-meredith-19in')
    open_pairs = R.coverage['open'].get('us-1c-1d-meredith-19in', [])
    ok('coverage: roster and commander of the unit are addressed only through lines, arms and dress through a gap line',
       'commander' not in open_pairs and 'arms' not in open_pairs and 'dress' not in open_pairs and 'strength' in open_pairs, (u['required'], open_pairs))
    R = run([mut(E1, id='us-1c:0001', unit_id='us-2c-1d-caldwell')], group='us-1c', any_unit=False, name='cov2')
    ok('a unit of another group is rejected in group mode', 'UNIT' in codes(R), codes(R))

    # --- copy audit of the text of a line (the packer's own rules, read from tools/bt/pack_theatre.mjs) ---------------------
    R = run([mut(E2, note='an earlier agent read this passage')], name='au1')
    ok('copy audit: a note that says who read the passage is rejected', codes(R) == ['AUDIT'] and R.errors[0]['id'] == 'examples:0002' and 'note' in R.errors[0]['msg'] and not R.accepted, R.errors)
    R = run([mut(E2, basis_note='written by Claude')], name='au2')
    ok('copy audit: a basis note that names a tool is rejected', codes(R) == ['AUDIT'], codes(R))
    R = run([mut(G6, note='the second pass by an agent found nothing')], name='au3')
    ok('copy audit: the note of a gap line is audited', codes(R) == ['AUDIT'], codes(R))
    g = copy.deepcopy(G6)
    g['searched'][0]['terms'] += ' (earlier agent re-read)'
    R = run([g], name='au4')
    ok('copy audit: the search terms of a gap line are audited', codes(R) == ['AUDIT'] and 'terms' in R.errors[0]['msg'], R.errors)
    R = run([mut(E2, note='The Confederate agent Huse bought the rifles; 252 is 17 plus 235.')], name='au5')
    ok('copy audit: an agent of 1863 is not a hit (the rules name the maker, not the word)', 'AUDIT' not in codes(R) and not [w for w in R.warnings if w['code'].startswith('AUDIT')], (codes(R), R.warnings))
    v = copy.deepcopy(E1['value'])
    v['name'] = 'Samuel J. Williams, by an agent'
    R = run([mut(E1, value=v)], name='au6')
    ok('copy audit: a printed name is reported (AUDIT_QUOTE), the line stays', not R.errors and [w['code'] for w in R.warnings if w['code'].startswith('AUDIT')] == ['AUDIT_QUOTE'] and len(R.accepted) == 1, (R.errors, R.warnings))
    R = run(list(EX.values()), name='au7')
    ok('copy audit: the nine worked examples are clean', not R.errors and not [w for w in R.warnings if w['code'].startswith('AUDIT')], [w for w in R.warnings if w['code'].startswith('AUDIT')])
    real = K.audit_strings
    try:
        K.audit_strings = lambda strings: None            # no node: the audit cannot run
        R = run([E2], name='au8')
    finally:
        K.audit_strings = real
    ok('copy audit: when it cannot run the checker says so (AUDIT_SKIPPED) and checks nothing else away', not R.errors and [w['code'] for w in R.warnings] == ['AUDIT_SKIPPED'], (R.errors, R.warnings))
    ok('copy audit: the contract tables carry the codes', 'AUDIT' in K.ERRORS and 'AUDIT_QUOTE' in K.WARNINGS and 'AUDIT_SKIPPED' in K.WARNINGS)


    # --- casualties: a statement of the aggregate only, and statements that give two kinds together ---------------------------
    ptxt = os.path.join(TMP, 'cas_source.txt')
    ctext = ('Our loss in this action was 100 in killed, wounded, and missing, out of 224 taken into the engagement.\n'
             'The regiment lost thirty-seven killed and wounded on the second day.\n'
             'The adjutant reports a loss of 14 officers and 227 men by the official records.\n'
             'Of the regiment 8 were killed, 57 wounded and 35 missing.\n')
    with open(ptxt, 'w', encoding='utf-8', newline='') as f:
        f.write(ctext)
    csrc = {'type': 'source', 'id': 'examples:0900', 'title': 'a regimental history', 'class': 'regimental_or_state_history', 'local_path': os.path.relpath(ptxt, K.ROOT)}     # its own id: a process keeps one text per source id

    def cas(i, quote, value, **kw):
        o = {'type': 'evidence', 'id': 'examples:%04d' % (900 + i), 'unit_id': 'us-1c-1d-meredith-19in', 'field': 'casualties', 'value': value, 'basis': 'state_volume', 'tier': 'documented', 'as_of': '1863-07-02',
             'source_id': 'examples:0900', 'part': None, 'report_id': None, 'printed_page': None, 'offset': ctext.index(quote), 'quote': quote, 'quote_mode': 'exact'}
        o.update(kw)
        return o
    qa = 'Our loss in this action was 100 in killed, wounded, and missing'
    qk = 'The regiment lost thirty-seven killed and wounded on the second day.'
    qr = 'The adjutant reports a loss of 14 officers and 227 men by the official records.'
    qs = 'Of the regiment 8 were killed, 57 wounded and 35 missing.'
    none3 = {'killed': {}, 'wounded': {}, 'missing': {}, 'period': '1863-07-02'}
    R = run([csrc, cas(2, qa, dict(none3, total=100))], name='cs1')
    ok('casualties: a statement that gives only the aggregate is accepted in exact mode with no waiver (nothing to add up)', not R.errors and len(R.accepted) == 1 and not [w for w in R.warnings if w['code'] == 'NUMBERS_WAIVED'], (R.errors, R.warnings))
    R = run([csrc, cas(2, qa, dict(none3, total=101))], name='cs2')
    ok('casualties: an aggregate-only statement whose figure the quote does not state is rejected (NUMBERS)', codes(R) == ['NUMBERS'], R.errors)
    R = run([csrc, cas(2, qs, dict(none3, killed={'total': 8}, wounded={'total': 57}, missing={'total': 35}, total=100))], name='cs3')
    ok('casualties: kinds that are stated and add up to the total are accepted', not R.errors, R.errors)
    R = run([csrc, cas(2, qs, dict(none3, killed={'total': 8}, wounded={'total': 57}, missing={'total': 35}, total=99))], name='cs4')
    ok('casualties: kinds that are stated and do not add up to the total are still rejected (CHECK)', codes(R) == ['CHECK'], R.errors)
    R = run([csrc, cas(2, qk, dict(none3, total=None, combined=[{'kinds': ['killed', 'wounded'], 'total': 37}]))], name='cs5')
    ok('casualties: "thirty-seven killed and wounded" is a combined statement of two kinds (no aggregate is made up)', not R.errors and len(R.accepted) == 1, R.errors)
    R = run([csrc, cas(2, qk, dict(none3, total=None, combined=[{'kinds': ['killed', 'wounded'], 'total': 38}]))], name='cs6')
    ok('casualties: a combined figure that the quote does not state is rejected (NUMBERS)', codes(R) == ['NUMBERS'], R.errors)
    R = run([csrc, cas(2, qk, dict(none3, total=None, combined=[{'kinds': ['killed', 'killed'], 'total': 37}]))], name='cs7')
    ok('casualties: a combined statement may not repeat a kind', codes(R) == ['VALUE'], R.errors)
    R = run([csrc, cas(2, qk, dict(none3, total=None, combined=[{'kinds': ['killed'], 'total': 37}]))], name='cs8')
    ok('casualties: a combined statement names at least two kinds (one kind is the kind itself)', codes(R) == ['VALUE'], R.errors)
    R = run([csrc, cas(2, qr, dict(none3, total=241, combined=[{'kinds': ['killed', 'wounded', 'missing'], 'total': 241, 'officers': 14, 'enlisted': 227}]))], name='cs9')
    ok('casualties: 14 officers and 227 men lost is an aggregate with its rank split; the sum 241 is derived and needs no waiver', not R.errors and not [w for w in R.warnings if w['code'] == 'NUMBERS_WAIVED'], (R.errors, R.warnings))
    R = run([csrc, cas(2, qr, dict(none3, total=None, combined=[{'kinds': ['killed', 'wounded', 'missing'], 'total': 240, 'officers': 14, 'enlisted': 227}]))], name='cs10')
    ok('casualties: a rank split that does not add to its combined total is rejected (VALUE; the figure is no derived sum either, so NUMBERS also fires)', 'VALUE' in codes(R) and not R.accepted and any('add to 241' in e['msg'] for e in R.errors), R.errors)
    ok('casualties: the contract table shows the combined member', 'combined' in C.contract_markdown())

    # --- robustness: no malformed line may crash the checker ----------------------------------------------------------
    junk = [None, 0, -1, 1.5, True, '', 'x', [], {}, [1], {'a': 1}, 10 ** 12]
    lines, n = [], 0
    for base in EX.values():
        for k in list(base):
            for j in junk + [KeyError]:
                o = copy.deepcopy(base)
                if j is KeyError:
                    o.pop(k, None)
                else:
                    o[k] = j
                if k != 'id':
                    n += 1
                    o['id'] = 'examples:%04d' % (1000 + n)
                    lines.append(o)
        v = base.get('value')
        if isinstance(v, dict):
            for k in list(v):
                for j in junk + [KeyError]:
                    o = copy.deepcopy(base)
                    if j is KeyError:
                        o['value'].pop(k, None)
                    else:
                        o['value'][k] = j
                    n += 1
                    o['id'] = 'examples:%04d' % (1000 + n)
                    lines.append(o)
    try:
        R = run(lines, name='fuzz')
        crashed = ''
    except Exception as e:      # noqa
        R, crashed = None, '%s: %s' % (type(e).__name__, e)
    ok('fuzz: %d mutated lines (every key and every value key set to junk or removed) are checked without a crash' % len(lines), not crashed, crashed)
    ok('fuzz: the mutations are overwhelmingly rejected (a mutation that survives is a field the contract does not constrain)', R is not None and len(R.accepted) < len(lines) * 0.25, (len(R.accepted) if R else None, len(lines)))

    # --- text engine -----------------------------------------------------------------------------------------------
    src = K.get_source('OR27-1')
    hy = re.search(r'\b(Fifty|Sixty|Seventy|Eighty|Ninety|Forty|Thirty|Twenty)-\s*\n\s*(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)\b', src.raw)
    if hy:
        phrase = re.sub(r'\s+', '', hy.group(0)[:len(hy.group(1)) + 1]) + hy.group(2)
        hits = src.locate(phrase)
        ok('a hyphenated ordinal broken over two lines is found through the hyphen-insensitive view (%s)' % phrase, bool(hits) and hits[0]['via'] in ('exact', 'hyphen'), hits)
    ok('leaf map: printed page of the 56th Pennsylvania passage is 282 (the running-head model says 280)', src.page_at(E2['offset'])[0] == 282)
    ok('the record of the 56th Pennsylvania passage is Cutler (R037)', src.record_at(E2['offset'])[0] == 'OR27-1-R037')
    lm = src.leafmap
    ok('leaf map: printed page 173 maps to leaf 196 (PDF page 197)', lm.leaf_of_page(173) == 196)
    ok('quote with typographic apostrophe matches the plain-apostrophe text', bool(src.locate("Stevens’ battery (Fifth Maine, six 12-pounders)")))
    ok('a case difference is not matched but is reported', not src.locate("stevens' battery (fifth maine, six 12-pounders)") and src.locate_ci("stevens' battery (fifth maine, six 12-pounders)") is not None)


def plan_tests():
    import kit_evidence_plan as P
    cases = [('Seventy-sixth New York Infantry.', (76, 'NY', 'infantry', None)), ('Battery C, First Rhode Island Light Artillery.', (1, 'RI', 'artillery', 'C')), ('One hundred and fiftieth Pennsylvania Infantry', (150, 'PA', 'infantry', None)),
             ('Fifth Maine Battery.', (5, 'ME', 'artillery', None)), ('Twentieth Maine Infantry', (20, 'ME', 'infantry', None)), ('First West Virginia Cavalry.', (1, 'WV', 'cavalry', None)),
             ('Sixth U. S. Infantry, commanding First Brigade.', (6, 'US', 'infantry', None)), ('Brig. Gen. Lysander Cutler, commanding Second Brigade', None)]
    for scope, want in cases:
        ok('parse_scope(%r) = %r' % (scope, want), P.parse_scope(scope) == want, P.parse_scope(scope))
    ok('ordinal words: 76 -> Seventy-sixth, 150 -> One hundred and fiftieth, 3 -> Third', [P.int_to_ordinal_word(x) for x in (76, 150, 3)] == ['Seventy-sixth', 'One hundred and fiftieth', 'Third'], [P.int_to_ordinal_word(x) for x in (76, 150, 3)])


def qc16_tests():
    import kit_evidence_qc16 as Q16
    base = {'type': 'evidence', 'id': 't:0001', 'tier': 'documented', 'basis': 'report_text', 'as_of': '1863-07-04', 'quote': 'x', 'anchor': [], 'value': {}}
    o = dict(base, note='as_of is the window the Battle Theatre models')
    ok('QC-16 PROCESS_PRODUCT flags the product wording', any(c == 'PROCESS_PRODUCT' for c, _m in Q16.line_findings(o)))
    o = dict(base, quote='On the 4th of November, four men charged', source_id='t:plain')
    ok('QC-16 DAY_SUPPORT_FOREIGN: the 4th of November is no 4 July', any(c == 'DAY_SUPPORT_FOREIGN' for c, _m in Q16.line_findings(o)))
    o = dict(base, quote='On the 4th of July, four men charged')
    ok('QC-16 DAY_SUPPORT_FOREIGN: the 4th of July is', not any(c == 'DAY_SUPPORT_FOREIGN' for c, _m in Q16.line_findings(o)))
    o = dict(base, tier='inferred', quote='a carbine made in Richmond', value={'weapons': [{'printed': 'a carbine like a short Springfield rifle'}]})
    ok('QC-16 PRINTED_NAMES: Springfield is not in the quote', any(c == 'PRINTED_NAMES' for c, _m in Q16.line_findings(o)))
    o = dict(base, unit_id=None, unit_name='12th Vermont', quote='the Twelfth Regiment, under command of Colonel Blunt')
    ok('QC-16 TIER_UNIT_NAME: the state is not named', any(c == 'TIER_UNIT_NAME' for c, _m in Q16.line_findings(o)))


def qc17_tests():
    import kit_evidence_qc17 as Q17
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'casualties', 'tier': 'inferred', 'basis': 'report_statement', 'quote': 'x', 'value': {'total': 100}}
    o = dict(base, unit_id='cs-3c-heth-davis-42ms', quote='Lieutenant-Colonel Moseley, of the Forty-se^cond Mississippi', note='The quoted passage does not name the unit by itself; the unit is read from the surrounding list or report heading, so the line is inferred.')
    ok('QC-17 QUOTE_NAMES_UNIT_NUM: a damaged spelled ordinal and the state name the unit', any(c == 'QUOTE_NAMES_UNIT_NUM' for c, _m in Q17.line_findings(o)))
    o = dict(base, basis='casualty_return', report_id='OR27-2-R427', printed_page=341)
    ok('QC-17 BASIS_ADDENDA_PAGE: the Addenda page carries corrected_return', any(c == 'BASIS_ADDENDA_PAGE' for c, _m in Q17.line_findings(o)))
    o = dict(base, note='the return gives 120.')
    ok('QC-17 NOTE_RETURN_FIGURE: another total without a conflict key', any(c == 'NOTE_RETURN_FIGURE' for c, _m in Q17.line_findings(o)))
    o = dict(base, note='the return gives 120.', conflict={'key': 'u|casualties|d', 'alt': 'B'})
    ok('QC-17 NOTE_RETURN_FIGURE: a conflict key declares it', not any(c == 'NOTE_RETURN_FIGURE' for c, _m in Q17.line_findings(o)))


def qc18_tests():
    import kit_evidence_qc18 as Q18
    ent = {'unit_id': 'x-143pa', 'level': 'regiment', 'search_terms': ['143rd Pennsylvania', 'One hundred and forty-third Pennsylvania']}
    sent = 'The quoted passage does not name the unit by itself; the unit is read from the surrounding list or report heading, so the line is inferred.'
    base = {'type': 'evidence', 'id': 't:0001', 'unit_id': 'x-143pa', 'field': 'strength', 'tier': 'inferred', 'basis': 'report_text', 'quote': 'x', 'value': {'low': 1, 'high': 1}, 'note': sent}
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: a damaged state beside the number names the unit', bool(Q18.line_findings(dict(base, quote='The 143d Pemisylvania was in line'), ent)))
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: a spelled number as a regiment names the unit', bool(Q18.line_findings(dict(base, quote='the One hundred and forty-third Regiment went in'), ent)))
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: an anchor names the unit', bool(Q18.line_findings(dict(base, quote='went in with 300 men', anchor=[{'text': 'Report of Col. Dana, One hundred and forty-third Pennsylvania Infantry', 'offset': 1}]), ent)))
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: a number without the state of its list is not a hit', not Q18.line_findings(dict(base, quote='Capt. John Smith, 143d Infantry.'), ent))
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: the same number of another state is not the unit', not Q18.line_findings(dict(base, quote='the 143rd New York went in'), ent))
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: a note without the sentence is not judged', not Q18.line_findings(dict(base, quote='the 143rd Pennsylvania', note='The day is read from the report.'), ent))
    brig = {'unit_id': 'x-stone', 'level': 'brigade', 'search_terms': ["Stone's"]}
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: the commander in the form that names the command', bool(Q18.line_findings(dict(base, unit_id='x-stone', field='officer', quote='aide', anchor=[{'text': 'Report of Col. Roy Stone, commanding Second Brigade', 'offset': 1}]), brig)))
    ok('QC-18 QUOTE_NAMES_UNIT_DESIG: a commander line does not count the commander as the command', not Q18.line_findings(dict(base, unit_id='x-stone', field='commander', quote='Col. Roy Stone was wounded'), brig))


def qc19a_tests():
    import kit_evidence_qc19a as Q
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'dress', 'tier': 'inferred', 'quote': 'First Company, Capt. C. W. Squires.'}
    codes = lambda o: [c for c, _m in Q.line_findings(o)]
    ok('QC-19 PAGE_LINEID_FUSED: a page fused with a line number', 'PAGE_LINEID_FUSED' in codes(dict(base, value={'items': [{'printed': 'x', 'note': 'the statement on OR27-1 p. 157-0063 and the colour'}]})))
    ok('QC-19 PAGE_LINEID_FUSED: a page range is not a hit', 'PAGE_LINEID_FUSED' not in codes(dict(base, note='the list of OR27-1 pp. 188-190 and p. 157')))
    ok('QC-19 NOTE_STATEMENT_POINTER: the doubled article', 'NOTE_STATEMENT_POINTER' in codes(dict(base, note='That figure is the the statement on OR27-2 p. 339; the two are carried.')))
    ok('QC-19 NOTE_STATEMENT_POINTER: a pointer with no verb', 'NOTE_STATEMENT_POINTER' in codes(dict(base, note='this line is the battery, the statement on OR27-1 p. 231 the battery in the evening')))
    ok('QC-19 NOTE_STATEMENT_POINTER: a plain citation of a page is not a hit', 'NOTE_STATEMENT_POINTER' not in codes(dict(base, note='This line and the statement on OR27-2 p. 333 count different things.')))
    ok('QC-19 NOTE_EDITOR_AS_AUTHOR: a chapter given to Clark', 'NOTE_EDITOR_AS_AUTHOR' in codes(dict(base, note="Clark's Fifty-second North Carolina chapter (1901).")))
    ok('QC-19 NOTE_EDITOR_AS_AUTHOR: the chapter with its author is not a hit', 'NOTE_EDITOR_AS_AUTHOR' not in codes(dict(base, note="Clark's North Carolina Troops, the Fifty-second North Carolina chapter by Adjutant John H. Robinson (1901).")))
    ok('QC-19 ADDENDA_PREFACE_UNCONDITIONAL: the sum does not tally as a fact', 'ADDENDA_PREFACE_UNCONDITIONAL' in codes(dict(base, note='Its preface says the sum of the regimental losses does not tally with the brigade totals.')))
    ok('QC-19 ADDENDA_PREFACE_UNCONDITIONAL: the conditional preface is not a hit', 'ADDENDA_PREFACE_UNCONDITIONAL' not in codes(dict(base, note='Its preface says that where the sum of the regimental losses does not tally with the brigade totals, the difference is due to Guild.')))
    ok('QC-19 NOTE_TABLE_NO_DATE: the table that carries no date', 'NOTE_TABLE_NO_DATE' in codes(dict(base, note='The organization table prints the units; it carries no date and its footnotes mark Robertson.')))
    ok('QC-19 BADGE_ORDER_MONTH: the order of April 1863', 'BADGE_ORDER_MONTH' in codes(dict(base, note='Inferred: the order of April 1863 gives the Sixth Corps the Greek cross.')))
    ok('QC-19 SHARE_ALL_HEDGED: mostly with share all', 'SHARE_ALL_HEDGED' in codes(dict(base, value={'weapons': [{'printed': 'excellent rifles, mostly Enfields', 'share': 'all'}]})))
    ok('QC-19 SHARE_ALL_HEDGED: mostly with share most is not a hit', 'SHARE_ALL_HEDGED' not in codes(dict(base, value={'weapons': [{'printed': 'excellent rifles, mostly Enfields', 'share': 'most'}]})))
    ok('QC-19 VALUE_FACT_OUTSIDE_QUOTE: the sentence that follows', 'VALUE_FACT_OUTSIDE_QUOTE' in codes(dict(base, value={'weapons': [{'printed': 'x', 'note': 'sixty rounds a man were issued (the sentence that follows)'}]})))
    ok('QC-19 NOTE_NOT_PRINTED_PRINTED: the name is in the quote', 'NOTE_NOT_PRINTED_PRINTED' in codes(dict(base, note='The quote does not print C. W. Squires; it is read from the report heading.')))
    ok('QC-19 NOTE_NOT_PRINTED_PRINTED: a name that is not in the quote is not a hit', 'NOTE_NOT_PRINTED_PRINTED' not in codes(dict(base, note='The quote does not print Charles W. Squires; it is read from the report heading.')))
    ok('QC-19 TOTAL_NOT_CARRIED: the printed total is not entered', 'TOTAL_NOT_CARRIED' in codes(dict(base, note='The print says total, 153, but the three kinds add to 152, so the total is not entered.')))


def qc20a_tests():
    import kit_evidence_qc20a as Q
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'commander', 'tier': 'documented', 'basis': 'report_text', 'quote': 'Col. Wm. Smith, commanding', 'value': {'name': 'William Smith'}}
    codes = lambda o, raw=None, a=None, b=None: [c for c, _m in Q.line_findings(o, raw, a, b)]
    ok('QC-20 NOTE_NO_ANCHOR_TIE: the template that says no anchor can tie the man', 'NOTE_NO_ANCHOR_TIE' in codes(dict(base, note='the unit is named only by the heading, so no anchor can tie him to it and the line is inferred')))
    ok('QC-20 NOTE_NO_ANCHOR_TIE: a note that says what the anchors print is not a hit', 'NOTE_NO_ANCHOR_TIE' not in codes(dict(base, note='the anchors print the unit in one passage and the name in another, so the line is inferred')))
    ok('QC-20 NOTE_ASOF_UNSET_STALE: as_of stays empty beside a set as_of', 'NOTE_ASOF_UNSET_STALE' in codes(dict(base, as_of='1863-06-22', note='the year is not printed, so as_of stays empty.')))
    ok('QC-20 NOTE_ASOF_UNSET_STALE: as_of stays empty beside no as_of is not a hit', 'NOTE_ASOF_UNSET_STALE' not in codes(dict(base, note='the year is not printed, so as_of stays empty.')))
    ok('QC-20 NOTE_ASOF_UNSET_STALE: the date is not set beside a one-day as_of', 'NOTE_ASOF_UNSET_STALE' in codes(dict(base, as_of='1863-07-16', note='The text does not state the day; the date is not set (as_of is the span the text supports).')))
    ok('QC-20 NOTE_COLUMN_GLOSS: the unsourced gloss of aggregate present', 'NOTE_COLUMN_GLOSS' in codes(dict(base, note='The aggregate present counts the men present who are not for duty (sick, in arrest) as well.')))
    raw = 'The batteries passed immediately through the town and were placed on Cemetery Hill. Stevens battery was posted to the right.'
    s0 = raw.index('Stevens')
    ok('QC-20 MOMENT_NOT_PRINTED: an evening the passage does not print', 'MOMENT_NOT_PRINTED' in codes(dict(base, moment='evening'), raw, s0, s0 + 15))
    ok('QC-20 MOMENT_NOT_PRINTED: later in the day carries no claim', 'MOMENT_NOT_PRINTED' not in codes(dict(base, moment='later in the day'), raw, s0, s0 + 15))
    ok('QC-20 MOMENT_NOT_PRINTED: a quoted time word the passage does not print', 'MOMENT_NOT_PRINTED' in codes(dict(base, note='Hunt gives only "the evening" of the first day.'), raw, s0, s0 + 15))
    ok('QC-20 NAME_GIVEN_OUTSIDE_DOC: a documented line whose given name is in neither quote nor anchor', 'NAME_GIVEN_OUTSIDE_DOC' in codes(dict(base, quote='Col. W. Smith, commanding')))
    ok('QC-20 NAME_GIVEN_OUTSIDE_DOC: a given name in the quote is not a hit', 'NAME_GIVEN_OUTSIDE_DOC' not in codes(dict(base, quote='Colonel William Smith, commanding')))
    ok('QC-20 NAME_GIVEN_OUTSIDE_DOC: an inferred line is not read', 'NAME_GIVEN_OUTSIDE_DOC' not in codes(dict(base, tier='inferred', quote='Col. W. Smith, commanding')))
    ok('QC-20 NOTE_PARTS_SUM: parts that do not add to the count', 'NOTE_PARTS_SUM' in codes(dict(base, note='4 killed and 14 wounded (2 officers, 13 men) in the report')))
    ok('QC-20 NOTE_PARTS_SUM: parts that add to the count are not a hit', 'NOTE_PARTS_SUM' not in codes(dict(base, note='4 killed and 11 wounded (2 officers, 9 men) in the report')))
    ok('QC-20 VALUE_NOTE_OTHER_PASSAGE: a documented value note from another report', 'VALUE_NOTE_OTHER_PASSAGE' in codes(dict(base, value={'name': 'William Smith', 'note': 'assistant inspector-general (acting aide, in the report of the 2nd Wisconsin)'})))
    mus = dict(base, unit_id='US.SUP.MUSICIAN', field='roster', tier='inferred', value={'designation': 'musicians', 'place': 'the Army of the Potomac'})
    ok('QC-20 MUSICIAN_SCOPE_UNSTATED: a musicians roster line with no scope sentence', 'MUSICIAN_SCOPE_UNSTATED' in codes(dict(mus, note='Toombs on the Brigade Band.')))
    ok('QC-20 MUSICIAN_SCOPE_UNSTATED: a line with its scope sentence is not a hit', 'MUSICIAN_SCOPE_UNSTATED' not in codes(dict(mus, note='Toombs. Scope of the passage: one brigade, the brigade of the Thirteenth New Jersey.')))
    ok('QC-20 STRAY_ANCHOR_NAME: an anchor with another man of the surname', 'STRAY_ANCHOR_NAME' in codes(dict(base, tier='inferred', value={'name': 'William C. L. Taylor'}, anchor=[{'text': 'Twelfth Mississippi, Col. W. H. Taylor.', 'offset': 1}])))
    ok('QC-20 STRAY_ANCHOR_NAME: an OCR-damaged given name of the same man is not a hit', 'STRAY_ANCHOR_NAME' not in codes(dict(base, tier='inferred', value={'name': 'George F. McFarland'}, anchor=[{'text': 'Report of Lieut. Col. Oeorge F. McFarland, One hundred', 'offset': 1}])))


def qc21a_tests():
    import kit_evidence_qc21a as Q
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'strength', 'tier': 'documented', 'source_id': 'PA-GB-1914-v2', 'quote': 'Present for duty June 30, 28 officers and 392 men.', 'value': {}}
    codes = lambda o, raw=None, a=None, b=None: [c for c, _m in Q.line_findings(o, raw, a, b)]
    q = base['quote']
    raw = 'WASHINGTON, June 21, 1888. Major SAMUEL HARPER, Pittsburgh, Pa.: SIR: I have the honor to furnish the following. Strength at Gettysburg. ' + q + ' Losses at Gettysburg.'
    s0 = raw.index(q)
    ok('QC-21 NOTE_LETTER_ADDRESSEE: a letter to Harper called a letter to the Board', 'NOTE_LETTER_ADDRESSEE' in codes(dict(base, note="Letter of the Adjutant General's Office to the Pennsylvania Board of Commissioners."), raw, s0, s0 + 40))
    raw2 = "WASHINGTON, November 8, 1889. Colonel JOHN P. NICHOLSON, Secretary Penn'a Board of Commissioners: SIR: I have the honor. " + q
    ok('QC-21 NOTE_LETTER_ADDRESSEE: a letter to the Secretary of the Board is not a hit', 'NOTE_LETTER_ADDRESSEE' not in codes(dict(base, note='Letter to Colonel John P. Nicholson, Secretary of the Pennsylvania Board of Commissioners.'), raw2, raw2.index(q), raw2.index(q) + 40))
    ok('QC-21 NOTE_LETTER_UNPRINTED: the day before the march', 'NOTE_LETTER_UNPRINTED' in codes(dict(base, note='the figure is the return of 30 June 1863, the day before the march.'), raw, s0, s0 + 40))
    ok('QC-21 NOTE_LETTER_UNPRINTED: another source is not read', 'NOTE_LETTER_UNPRINTED' not in codes(dict(base, source_id='OR27-1', note='the day before the march.'), raw, s0, s0 + 40))
    own = {'type': 'evidence', 'id': 'cs-cav:0001', 'field': 'casualties', 'quote_mode': 'image_row', 'tier': 'documented', 'quote': '9th Virginia', 'value': {'label_read': '9th Virginia'},
           'note': 'The OCR of this page lacks most row labels; the quote is the nearest printed label (the heading of the brigade) and the row was read from the scan.'}
    ok('QC-21 NOTE_NEAREST_LABEL_OWN: the quote is the row\'s own label', 'NOTE_NEAREST_LABEL_OWN' in codes(own))
    ok('QC-21 NOTE_NEAREST_LABEL_OWN: a brigade heading is the nearest label', 'NOTE_NEAREST_LABEL_OWN' not in codes(dict(own, quote="Hampton's Brigade.")))
    tot = {'type': 'evidence', 'id': 'cs-mclaws:0001', 'field': 'casualties', 'quote_mode': 'image_row', 'tier': 'documented', 'quote': 'Total. Semmes^ Brigade.', 'value': {'label_read': 'Total (Kershaw)'}, 'note': 'x'}
    ok('QC-21 TOTAL_ROW_OTHER_BRIGADE: the Total of Kershaw quoted by the next heading', 'TOTAL_ROW_OTHER_BRIGADE' in codes(tot))
    ok('QC-21 TOTAL_ROW_OTHER_BRIGADE: an anchor on the heading above the row', 'TOTAL_ROW_OTHER_BRIGADE' not in codes(dict(tot, anchor=[{'text': "Kershaw's Brigade.", 'offset': 1}])))
    row = {'type': 'evidence', 'id': 'cs-johnson:0001', 'field': 'strength', 'tier': 'inferred', 'quote': 'x', 'value': {'men': 'aggregate', 'row': [21, 165, 187], 'row_columns': ['present_officers', 'present_men', 'aggregate_present']}, 'note': 'Field return.'}
    ok('QC-21 PRINTED_SUM_NOT_SAID: an aggregate that differs from officers and men', 'PRINTED_SUM_NOT_SAID' in codes(row))
    ok('QC-21 PRINTED_SUM_NOT_SAID: the note that says it is not a hit', 'PRINTED_SUM_NOT_SAID' not in codes(dict(row, note='The printed aggregate, 187, differs from the sum of the two columns, 21 + 165 = 186.')))
    ok('QC-21 NOTE_RETURN_COLUMNS: the boilerplate sentence', 'NOTE_RETURN_COLUMNS' in codes(dict(row, note='The field return of 20 July and the monthly return of July (31 July) give present for duty (officers, men), effective total present, aggregate present.')))
    ok('QC-21 NOTE_SCOPE_ARMY_WIDE: the shoe sentence only', 'NOTE_SCOPE_ARMY_WIDE' in codes({'type': 'evidence', 'id': 'cs-early:0001', 'field': 'dress', 'kit_field': 'shoes', 'quote': 'x', 'note': 'Army-wide statement of Early about the whole army.'}) and 'NOTE_SCOPE_ARMY_WIDE' not in codes({'type': 'evidence', 'id': 'cs-early:0002', 'field': 'arms', 'kit_field': 'weapon', 'quote': 'x', 'note': 'Army-wide statement of Early about the whole army.'}))
    ok('QC-21 SHOES_ITEM_NOT_FOOTWEAR: ragged under shoes', 'SHOES_ITEM_NOT_FOOTWEAR' in codes({'type': 'evidence', 'id': 't:0002', 'field': 'dress', 'kit_field': 'shoes', 'value': {'items': [{'printed': 'barefooted'}, {'printed': 'ragged'}]}}))
    ok('QC-21 SHOES_ITEM_NOT_FOOTWEAR: leggings and bare feet are footwear', 'SHOES_ITEM_NOT_FOOTWEAR' not in codes({'type': 'evidence', 'id': 't:0003', 'field': 'dress', 'kit_field': 'shoes', 'value': {'items': [{'printed': 'white leggings'}, {'printed': 'bare feet'}]}}))
    ok('QC-21 VALUE_NOTE_TRUNCATED: a note cut at 300 characters', 'VALUE_NOTE_TRUNCATED' in codes({'type': 'evidence', 'id': 't:0004', 'field': 'casualties', 'value': {'note': 'x' * 296 + ' the'}}))
    ok('QC-21 SHARE_BELOW_PRINTED_WORD: predominate with share some', 'SHARE_BELOW_PRINTED_WORD' in codes({'type': 'evidence', 'id': 't:0005', 'field': 'dress', 'quote': 'x', 'value': {'items': [{'printed': 'felt hats', 'share': 'some', 'note': 'felt hats predominate'}]}}))
    ok('QC-21 STATEMENT_QUANTIFIER: many for a few', 'STATEMENT_QUANTIFIER' in codes({'type': 'evidence', 'id': 't:0006', 'field': 'dress', 'quote': 'retaining them there with a few men', 'value': {'statement': 'many men stayed with the colors', 'items': []}}))
    r3 = 'On the 2d the lieutenant visited the field. ' + 'x' * 1500 + ' Captain Mass was wounded. The night of July 1 was anxious.'
    s3 = r3.index('Captain Mass')
    ok('QC-21 NOTE_FIRST_NAMED_AFTER: a day the passage names before the quote', 'NOTE_FIRST_NAMED_AFTER' in codes({'type': 'evidence', 'id': 't:0007', 'field': 'officer', 'quote': 'Captain Mass was wounded', 'note': 'the 2d is first named after the quote.', 'value': {}}, r3, s3, s3 + 20))


def qc22a_tests():
    import kit_evidence_qc22a as Q
    import kit_evidence_qc20a as Q20
    import kit_evidence_rules as RU
    base = {'type': 'evidence', 'id': 'us-3c-2d:0001', 'unit_id': 'us-3c-2d-carr', 'field': 'casualties', 'tier': 'documented', 'quote': 'x', 'value': {}}
    codes = lambda o, raw=None, a=None: [c for c, _m in Q.line_findings(o, raw, a, None)]
    ok('QC-22 NOTE_HUMPHREYS_MIDNIGHT: midnight given to Humphreys alone', 'NOTE_HUMPHREYS_MIDNIGHT' in codes(dict(base, note='the division reached the field about midnight of 1 July (Humphreys, OR27-1-R158: bivouacked at 1 a.m. on July 2).')))
    ok('QC-22 NOTE_HUMPHREYS_MIDNIGHT: Brewster beside the midnight is not a hit', 'NOTE_HUMPHREYS_MIDNIGHT' not in codes(dict(base, note="Humphreys (R158): bivouacking at 1 a. m. on July 2; Brewster, R169: 'reaching there about midnight'.")))
    tbl = [('us-3c-1d:0054', {'type': 'evidence', 'id': 'us-3c-1d:0054', 'unit_id': 'u1', 'basis': 'organization_table', 'report_id': 'OR27-1-R009', 'printed_page': 160, 'note': 'x'}),
           ('us-3c-1d:0443', {'type': 'evidence', 'id': 'us-3c-1d:0443', 'unit_id': 'u1', 'basis': 'derived', 'note': 'the regiment belonged to that division (organization table, OR27-1-R009 p. 159).'})]
    ok('QC-22 NOTE_ORGTABLE_PAGE: a page that is not the unit\'s own', 'us-3c-1d:0443' in Q.orgtable_page_findings(tbl))
    tbl[1][1]['note'] = 'the regiment belonged to that division (organization table, OR27-1-R009: the division heading p. 159, the row p. 160).'
    ok('QC-22 NOTE_ORGTABLE_PAGE: the page of the unit\'s row beside the heading is not a hit', 'us-3c-1d:0443' not in Q.orgtable_page_findings(tbl))
    row = dict(base, id='us-art-corps:0171', unit_id='us-2c-art-1usi', basis='casualty_return', as_of='1863-07-01/1863-07-04', note='Return of Casualties in the Union forces at Gettysburg, 1-3 July 1863.')
    ok('QC-22 RETURN_ROW_FIRST_DAY_LATE: an artillery brigade of the Second Corps without the first day', 'RETURN_ROW_FIRST_DAY_LATE' in codes(row))
    ok('QC-22 RETURN_ROW_FIRST_DAY_LATE: the sentence clears it', 'RETURN_ROW_FIRST_DAY_LATE' not in codes(dict(row, note=row['note'] + ' The unit was not engaged on 1 July: the brigade went into position at 11 p. m. on 1 July, so no loss of it is dated 1 July.')))
    ok('QC-22 RETURN_ROW_FIRST_DAY_LATE: the First Corps artillery was on the field', 'RETURN_ROW_FIRST_DAY_LATE' not in codes(dict(row, unit_id='us-1c-art-2me')))
    ros = {'type': 'evidence', 'id': 'cs-pender:0017', 'unit_id': 'u', 'field': 'roster', 'basis': 'organization_table', 'tier': 'documented', 'quote': '1st South Carolina Rifles, Capt. William M. Hadden.',
           'value': {'designation': '1st South Carolina Rifles', 'kind': 'regiment', 'place': "McGowan's brigade (First Brigade, under Col. Perrin)"}}
    raw = 'First Brigade. Col. Abner Perrin. 1st South Carolina (Provisional Army), Maj. C. W. McCreary. 1st South Carolina Rifles, Capt. William M. Hadden.'
    ok('QC-22 BRIGADE_NAME_NOT_PRINTED: McGowan is not printed on the page', 'BRIGADE_NAME_NOT_PRINTED' in codes(ros, raw, raw.index('1st South Carolina Rifles')))
    ok('QC-22 BRIGADE_NAME_NOT_PRINTED: an inferred line is not read', 'BRIGADE_NAME_NOT_PRINTED' not in codes(dict(ros, tier='inferred'), raw, raw.index('1st South Carolina Rifles')))
    ok('QC-22 HEDGE: a spaced number is one number', RU._next_number('11, 653 rounds') == 11653 and RU.hedge_in_text('expended, about 11, 653', {11653}) == [('about', 11653)])
    nm = {'type': 'evidence', 'id': 'cs-mclaws:0057', 'field': 'commander', 'tier': 'documented', 'basis': 'report_text', 'quote': 'General Semmes severely wounded', 'value': {'name': 'P. J. Semmes'}}
    ok('QC-22 NAME_GIVEN_OUTSIDE_DOC: initials that neither quote nor anchor print', 'NAME_GIVEN_OUTSIDE_DOC' in [c for c, _m in Q20.line_findings(nm)])
    ok('QC-22 NAME_GIVEN_OUTSIDE_DOC: printed initials are not a hit', 'NAME_GIVEN_OUTSIDE_DOC' not in [c for c, _m in Q20.line_findings(dict(nm, quote='Gen. P. J. Semmes severely wounded'))])


def qc23a_tests():
    import kit_evidence_qc23a as Q
    base = {'type': 'evidence', 'id': 'us-3c-2d:0001', 'unit_id': 'us-3c-2d-carr', 'field': 'casualties', 'tier': 'documented', 'quote': 'x', 'value': {}}
    codes = lambda o, raw=None, a=None: [c for c, _m in Q.line_findings(o, raw, a, None)]
    ok('QC-23 NOTE_BRIGADE_ARRIVAL: the division given the night arrival of its head', 'NOTE_BRIGADE_ARRIVAL' in codes(dict(base, note="the division reached the field in the night of 1 to 2 July (Humphreys, R158 p. 531).")))
    ok('QC-23 NOTE_BRIGADE_ARRIVAL: the head of the division is not a hit', 'NOTE_BRIGADE_ARRIVAL' not in codes(dict(base, note="the head of the division, the First and Second Brigades, reached the field in the night of 1 to 2 July (Humphreys, R158 p. 531).")))
    ok('QC-23 NOTE_BRIGADE_ARRIVAL: the Third Brigade given the night arrival', 'NOTE_BRIGADE_ARRIVAL' in codes(dict(base, unit_id='us-3c-2d-burling-5nj', note="bivouacking at 1 a. m. on July 2 (Humphreys, R158 p. 531).")))
    ok('QC-23 NOTE_BRIGADE_ARRIVAL: the Third Brigade with its own 9 a. m. is not a hit', 'NOTE_BRIGADE_ARRIVAL' not in codes(dict(base, unit_id='us-3c-2d-burling-5nj', note="the brigade joined the division at 9 a. m. on 2 July; the head bivouacked at 1 a. m.")))
    ok('QC-23 NOTE_TEMPLATE_DAY: the day is said to be stated here', 'NOTE_TEMPLATE_DAY' in codes(dict(base, note="its loss falls on 2 July or later; the day the unit's own reports begin its action is stated here and is not entered as as_of.")))
    cas = dict(base, note='The figure of the report, with the footnote "But see revised statement, p. 174".')
    ok('QC-23 REVISED_STATEMENT_NO_KEY: a report figure with the pointer and no key', 'REVISED_STATEMENT_NO_KEY' in codes(cas))
    ok('QC-23 REVISED_STATEMENT_NO_KEY: a conflict key clears it', 'REVISED_STATEMENT_NO_KEY' not in codes(dict(cas, conflict={'key': 'u|casualties|loss', 'alt': 'B'})))
    ok('QC-23 REVISED_STATEMENT_NO_KEY: a strength line is not read', 'REVISED_STATEMENT_NO_KEY' not in codes(dict(cas, field='strength')))
    ok('QC-23 NOTE_PAGE_OF_PASSAGE: a claim cited at the next page of the report', bool(Q.claim_page_findings(dict(base, note="the regiment arrived on the ground on the morning of the 2d (the anchor of the statement on OR27-1 p. 398, the report of the 66th New York)."))))
    ok('QC-23 NOTE_PAGE_OF_PASSAGE: the page of the passage is not a hit', not Q.claim_page_findings(dict(base, note="the regiment arrived on the ground on the morning of the 2d (the anchor of the statement on OR27-1 p. 397, the report of the 66th New York).")))
    ok('QC-23 NOTE_SOURCE_NOT_HELD: a volume the source does not print', 'NOTE_SOURCE_NOT_HELD' in codes(dict(base, note='(the report itself is in the Official Records, series I, vol. 19, part 2)'), 'x' * 400, 100))
    ok('QC-23 NOTE_SOURCE_NOT_HELD: a held volume is not a hit', 'NOTE_SOURCE_NOT_HELD' not in codes(dict(base, note='(Official Records, series I, vol. 27, part 1)'), 'x' * 400, 100))
    ok('QC-23 NOTE_EDIT_HISTORY: the earlier bounds came from no sentence', 'NOTE_EDIT_HISTORY' in codes(dict(base, note='so as_of is 12 June to 22 July 1863; the earlier bounds 4 June and 19 July came from no sentence of this report.')))


def qc24a_tests():
    import kit_evidence_qc24a as Q
    import kit_evidence_noteclaims as N
    src = K.get_source('OR27-1')
    off = 1342831
    q = 'The regiment went into action, July 3, with 14 commissioned officers and 165 men'
    base = {'type': 'evidence', 'id': 'us-2c-1d:0150', 'unit_id': 'u', 'field': 'strength', 'tier': 'documented', 'source_id': 'OR27-1', 'part': 1, 'report_id': 'OR27-1-R079', 'printed_page': 383, 'offset': off, 'quote': q, 'value': {}}
    codes = lambda note, **kw: sorted({c for c, _m in Q.line_findings(dict(base, note=note, **kw), src, off, off + len(q), {}, {})})
    ok('QC-24 NOTE_QUOTE_UNPRINTED: a quotation that no held text prints', 'NOTE_QUOTE_UNPRINTED' in codes("Cross's report (OR27-1-R079 p. 383) prints 'a loyal gentleman here' of the regiment."))
    ok('QC-24 NOTE_QUOTE_UNPRINTED: a phrase of the quote is not a hit', 'NOTE_QUOTE_UNPRINTED' not in codes("Cross's report (OR27-1-R079 p. 383) prints 'The regiment went into action, July 3' on the day."))
    ok('QC-24 NOTE_QUOTE_UNPRINTED: a scan reading is not read against the text layer', 'NOTE_QUOTE_UNPRINTED' not in codes("The scan prints 'went into action, July 2, with fourteen' where the text layer reads July 3."))
    ok('QC-24 NOTE_PAGE_OF_CLAIM: a figure cited at the page before the one that prints it', 'NOTE_PAGE_OF_CLAIM' in codes("The revised return (OR27-1-R013 p. 176) has 714 for Willard's brigade."))
    ok('QC-24 NOTE_PAGE_OF_CLAIM: the page of the figure is not a hit', 'NOTE_PAGE_OF_CLAIM' not in codes("The revised return (OR27-1-R013 p. 177) has 714 for Willard's brigade."))
    ok('QC-24 NOTE_DAYHOUR_UNPRINTED: a day that the report does not print', 'NOTE_DAYHOUR_UNPRINTED' in codes("Cross's report (OR27-1-R079 p. 383) prints the action as July 29."))
    ok('QC-24 NOTE_DAYHOUR_UNPRINTED: a day that the report prints is not a hit', 'NOTE_DAYHOUR_UNPRINTED' not in codes("Cross's report (OR27-1-R079 p. 383) prints the action as July 3."))
    ok('QC-24 NOTE_DAYHOUR_UNPRINTED: an hour is compared with its period', 'NOTE_DAYHOUR_UNPRINTED' in codes("Cross's report (OR27-1-R079 p. 383) puts the relief at 7 a. m."))
    ok('QC-24 NOTE_DISTANCE_OF_CLAIM: words said to stand after the quote that stand before it', 'NOTE_DISTANCE_OF_CLAIM' in codes("The report opens 'taken by the Fifth New Hampshire Volunteers in the' about 900 characters after the quote."))
    ok('QC-24 NOTE_DISTANCE_OF_CLAIM: words at the distance said are not a hit', 'NOTE_DISTANCE_OF_CLAIM' not in codes("The report opens 'taken by the Fifth New Hampshire Volunteers in the' (about 130 characters before the quote)."))
    ok('QC-24 NOTE_NAME_UNPRINTED: a place that the passage does not print', 'NOTE_NAME_UNPRINTED' in codes('The passage names Timbuktu for the regiment.'))
    ok('QC-24 NOTE_NAME_UNPRINTED: a negated name is not a claim', 'NOTE_NAME_UNPRINTED' not in codes('The passage names no place, Timbuktu least of all.'))
    ok('QC-24 skeleton: case, spacing, punctuation, hyphenation and OCR letters', N.sk('sympathiz-\ner  Western Maryland.') == N.sk('Sympathizer western maryland'))
    ok('QC-24 a gap line is not read', Q.line_findings({'type': 'gap', 'id': 'x:0001', 'note': "'nothing printed here at all'"}, src, 0, 1, {}, {}) == [])


def qc18b_tests():
    import kit_evidence_qc18b as Q
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'officer', 'tier': 'inferred'}
    ok('QC-18 NOTE_TRUNCATED: a note that names a page and stops', any(c == 'NOTE_TRUNCATED' for c, _m in Q.line_findings(dict(base, note='The list of the return (OR27-1-R013 p. The quote prints the regiment.'))))
    ok('QC-18 NOTE_TRUNCATED: a finished note is not a hit', not Q.line_findings(dict(base, note='The list of the return (OR27-1-R013 p. 188, by state and regiment). The quote prints the regiment.')))
    ok('QC-18 NOTE_DAY1_ARRIVAL: not engaged on 1 July beside an as_of from 1 July', any(c == 'NOTE_DAY1_ARRIVAL' for c, _m in Q.line_findings(dict(base, as_of='1863-07-01/1863-07-03', note='The unit was not engaged on 1 July: its reports begin on 2 July.'))))
    ok('QC-18 NOTE_DAY1_ARRIVAL: an as_of from 2 July is not a hit', not Q.line_findings(dict(base, as_of='1863-07-02/1863-07-03', note='The unit was not engaged on 1 July: its reports begin on 2 July.')))
    t = dict(base, id='g:0001', field='commander', tier='documented', value={'name': 'A. B. Smith'}, quote='Col. A. B. Smith.')
    s = dict(base, id='g:0002', field='commander', supersedes='g:0001', value={'name': 'Albert B. Smith'}, quote='Colonel Smith was wounded')
    ok('QC-18 SUPERSEDE_UNDERIVED: a fuller name than the quote prints, without derived_from', 'g:0002' in Q.supersede_underived([('g:0001', t), ('g:0002', s)]))
    ok('QC-18 SUPERSEDE_UNDERIVED: derived_from names the table line', not Q.supersede_underived([('g:0001', t), ('g:0002', dict(s, derived_from=['g:0001']))]))


def qc19b_tests():
    import kit_evidence_qc19b as Q
    t = {'type': 'evidence', 'id': 'g:0001', 'field': 'commander', 'tier': 'documented', 'as_of': '1863-07-01/1863-07-03', 'value': {'name': 'A. B. Smith', 'order': 2}}
    s = {'type': 'evidence', 'id': 'g:0002', 'field': 'commander', 'tier': 'inferred', 'as_of': '1863-08-06', 'supersedes': 'g:0001', 'value': {'name': 'A. B. Smith', 'order': 2}}
    ok('QC-19 SUPERSEDE_DAY: a report line of 6 August supersedes the table line of 1-3 July', 'g:0002' in Q.supersede_day([('g:0001', t), ('g:0002', s)]))
    ok('QC-19 SUPERSEDE_DAY: a line inside the days of the table line is not a hit', not Q.supersede_day([('g:0001', t), ('g:0002', dict(s, as_of='1863-07-02'))]))
    ok('QC-19 commander lines whose windows share no day are two moments', len(Q.disjoint_parts('commander', [('g:0001', t), ('g:0003', dict(s, id='g:0003', supersedes=None))])) == 2)
    row = {'type': 'evidence', 'id': 'g:0004', 'field': 'casualties', 'basis': 'casualty_return', 'as_of': '1863-07-01/1863-07-04',
           'note': "as_of and period run from 2 July, the first day of the unit's action (below), to the end of the printed span of the return."}
    ok('QC-19 RETURN_SPAN_NARROWED: a row whose note says as_of runs from the unit\'s first day', any(c == 'RETURN_SPAN_NARROWED' for c, _m in Q.line_findings(row)))
    ok('QC-19 RETURN_SPAN_NARROWED: a row that carries the printed span is not a hit', not Q.line_findings(dict(row, note='as_of and period are the span the return prints.')))
    lst = {'type': 'evidence', 'id': 'g:0005', 'unit_id': 'u', 'field': 'officer', 'basis': 'casualty_list', 'as_of': '1863-07-02/1863-07-03', 'value': {'name': 'John Doe', 'event': 'killed'}}
    rep = {'type': 'evidence', 'id': 'g:0006', 'unit_id': 'u', 'field': 'officer', 'basis': 'report_text', 'as_of': '1863-07-02', 'value': {'name': 'J. Doe', 'event': 'killed'}}
    ok('QC-19 LIST_DAY_WIDER: a list line wider than the report line of the same man and event', 'g:0005' in Q.list_day_wider([('g:0005', lst), ('g:0006', rep)]))
    ok('QC-19 LIST_DAY_WIDER: a list line on the report line\'s day is not a hit', not Q.list_day_wider([('g:0005', dict(lst, as_of='1863-07-02')), ('g:0006', rep)]))


def qc20b_tests():
    import kit_evidence_qc20b as Q
    import kit_evidence_qc19b as Q19
    b = {'type': 'evidence', 'id': 'us-5c:0001', 'field': 'dress', 'kit_field': 'badge', 'basis': 'derived', 'tier': 'inferred', 'note': 'The First Division wore the red trefoil.'}
    ok('QC-20 DERIVED_BADGE_NO_ASOF: a derived badge line without as_of', any(c == 'DERIVED_BADGE_NO_ASOF' for c, _m in Q.line_findings(b)))
    ok('QC-20 DERIVED_BADGE_NO_ASOF: a derived badge line with as_of is not a hit', not Q.line_findings(dict(b, as_of='1863-07-02')))
    r = {'type': 'evidence', 'id': 'us-5c:0002', 'field': 'casualties', 'basis': 'casualty_return', 'as_of': '1863-07-01/1863-07-04', 'note': 'Return of Casualties in the Union forces at Gettysburg.'}
    ok('QC-20 RETURN_ROW_FIRST_DAY: a row of a late corps whose note is silent on 1 July', any(c == 'RETURN_ROW_FIRST_DAY' for c, _m in Q.line_findings(r)))
    ok('QC-20 RETURN_ROW_FIRST_DAY: a row that says the unit was not engaged on 1 July is not a hit', not Q.line_findings(dict(r, note=r['note'] + ' The unit was not engaged on 1 July.')))
    ok('QC-20 RETURN_ROW_FIRST_DAY: a group on the field on 1 July is not read', not Q.line_findings(dict(r, id='us-1c:0002')))
    c = {'type': 'evidence', 'id': 'cs-hood:0002', 'field': 'casualties', 'basis': 'corrected_return', 'as_of': '1863-07-01/1863-07-03', 'note': 'The Addenda compilation.'}
    ok('QC-20 RETURN_ROW_FIRST_DAY: a row of a Confederate division that reached the field on 2 July', any(c_ == 'RETURN_ROW_FIRST_DAY' for c_, _m in Q.line_findings(c)))
    ok('QC-20 RETURN_ROW_FIRST_DAY: the same row with the first-day sentence is not a hit', not Q.line_findings(dict(c, note=c['note'] + ' The unit was not engaged on 1 July.')))
    ok('QC-20 RETURN_ROW_FIRST_DAY: a footnote line of the Addenda return is not a row', not Q.line_findings(dict(c, basis='report_statement')))
    f = {'type': 'evidence', 'id': 'cs-mclaws:0001', 'field': 'commander', 'basis': 'organization_table', 'tier': 'documented', 'note': 'The date of this line follows the footnote (the table\'s own span is 1-3 July).'}
    ok('QC-20 FOOTNOTE_DAY_DOCUMENTED: a documented line dated by a footnote', any(c == 'FOOTNOTE_DAY_DOCUMENTED' for c, _m in Q.line_findings(f)))
    ok('QC-20 FOOTNOTE_DAY_DOCUMENTED: the same line at tier inferred is not a hit', not Q.line_findings(dict(f, tier='inferred')))
    lst = {'type': 'evidence', 'id': 'g:0005', 'unit_id': 'u', 'field': 'officer', 'basis': 'casualty_list', 'as_of': '1863-07-02/1863-07-03', 'value': {'name': 'John Doe', 'event': 'killed'}}
    cmd = {'type': 'evidence', 'id': 'g:0006', 'unit_id': 'u', 'field': 'commander', 'basis': 'report_text', 'as_of': '1863-07-03', 'value': {'name': 'J. Doe', 'change': {'event': 'killed'}}}
    ok('QC-20 LIST_DAY_WIDER: a commander line of the same man dates the list line', 'g:0005' in Q19.list_day_wider([('g:0005', lst), ('g:0006', cmd)]))
    ok('QC-20 LIST_DAY_WIDER: a commander line of another event is not a hit', not Q19.list_day_wider([('g:0005', lst), ('g:0006', dict(cmd, value={'name': 'J. Doe', 'change': {'event': 'wounded'}}))]))


def qc21b_tests():
    import kit_evidence_qc21b as Q
    b = {'type': 'evidence', 'id': 'us-1c:0001', 'field': 'dress', 'kit_field': 'badge', 'basis': 'derived', 'tier': 'inferred', 'as_of': '1863-07-01',
         'note': 'Inferred: the circular gives the First Corps the sphere. as_of is 1 July 1863, the day the First Corps fought: a declared choice of the day on which the derived state is stated, not a day any source gives for the badge.'}
    ok('QC-21 BADGE_DAY_CHOICE: a declared choice on the first day of the First Corps is not a hit', not Q.line_findings(b))
    ok('QC-21 BADGE_DAY_CHOICE: a badge line without the declared-choice sentence', any(c == 'BADGE_DAY_CHOICE' for c, _m in Q.line_findings(dict(b, note='Inferred: the circular gives the First Corps the sphere.'))))
    ok('QC-21 BADGE_DAY_CHOICE: the First Corps on 2 July is a hit', any(c == 'BADGE_DAY_CHOICE' for c, _m in Q.line_findings(dict(b, as_of='1863-07-02'))))
    ok('QC-21 BADGE_DAY_CHOICE: another group on 1 July is a hit', any(c == 'BADGE_DAY_CHOICE' for c, _m in Q.line_findings(dict(b, id='us-3c-1d:0001'))))
    g = {'type': 'evidence', 'id': 'cs-cav:0001', 'field': 'casualties', 'as_of': '1863-06-09/1863-08-01', 'conflict': {'key': 'cs.cav.7va|casualties|loss-1863-07-01_to_1863-07-03', 'alt': 'B'}}
    ok('QC-21 CONFLICT_PERIOD_KEY: a count of a period that begins before the battle in a set of the battle', 'cs-cav:0001' in Q.conflict_period_findings([('cs-cav:0001', g)]))
    ok('QC-21 CONFLICT_PERIOD_KEY: the same line of the battle is not a hit', not Q.conflict_period_findings([('cs-cav:0001', dict(g, as_of='1863-07-01/1863-07-03'))]))
    ok('QC-21 CONFLICT_PERIOD_KEY: a campaign key is not read', not Q.conflict_period_findings([('cs-cav:0001', dict(g, conflict={'key': 'cs-3c|casualties|loss-in-the-campaign', 'alt': 'C'}))]))
    y = {'type': 'evidence', 'id': 'us-3c-1d:0001', 'field': 'arms', 'tier': 'documented', 'as_of': '1861-12-01', 'quote': 'Companies A and K had the Belgian rifle.', 'anchor': [{'text': 'About the 1st of December, the regiment received its arms.', 'offset': 1}]}
    ok('QC-21 DOC_YEAR_UNPRINTED: a documented line whose year is printed nowhere in its support', any(c == 'DOC_YEAR_UNPRINTED' for c, _m in Q.line_findings(y)))
    ok('QC-21 DOC_YEAR_UNPRINTED: the same line at tier inferred is not a hit', not Q.line_findings(dict(y, tier='inferred')))
    ok('QC-21 DOC_YEAR_UNPRINTED: an anchor that prints the year is not a hit', not Q.line_findings(dict(y, anchor=y['anchor'] + [{'text': 'during the autumn months of 1861.', 'offset': 0}])))
    r = {'type': 'evidence', 'id': 'us-12c:0001', 'field': 'commander', 'tier': 'documented', 'value': {'name': 'C. F. Morse', 'rank': 'Major'}, 'quote': 'I now took command of the regiment.', 'anchor': [{'text': 'Report of Lieut. Col. Charles F. Morse', 'offset': 1}]}
    ok('QC-21 DOC_RANK_OUTSIDE: a rank that neither the quote nor an anchor prints', any(c == 'DOC_RANK_OUTSIDE' for c, _m in Q.line_findings(r)))
    ok('QC-21 DOC_RANK_OUTSIDE: the same line at tier inferred is not a hit', not Q.line_findings(dict(r, tier='inferred')))
    ok('QC-21 DOC_RANK_OUTSIDE: an OCR spelling of the rank is read', not Q.line_findings(dict(r, value={'name': 'C. F. Morse', 'rank': 'Lieutenant Colonel'}, anchor=[{'text': 'Report of Ideut. Col. Charles F. Morse', 'offset': 1}])))
    import kit_day_probe as DP
    ok('QC-21 probe: an OCR-damaged month is read as July', [d for d, _s, _e, k in DP.day_words('on Jidy 3 the regiment') if k == 'abs'] == [3])
    ok('QC-21 probe: June is not July', not [d for d, _s, _e, k in DP.day_words('Brandy Station, June 2, 1863') if k == 'abs'])
    ok('QC-21 probe: the sequence of day words resolves the next day', DP.sequence_day('On July 2 the regiment charged. The next day Colonel X was killed.', 60) == 3)
    ok('QC-21 probe: a report headed by one day', DP.heading_days('Report of Col. A. B. of the engagement of July 1 :' + ' x' * 60 + ' Colonel Z', 90)[0] == {1})


def qc22b_tests():
    import kit_evidence_qc22b as Q
    raw = ('July 1.   The regiment marched.\n\nWe began the battle with about two hundred men.\n\nJuly 2.   The regiment was in various parts of the line.\n\nLee fought the battle of July 1 with four divisions.')
    st = raw.index('We began')
    d = {'type': 'evidence', 'id': 'us-1c:0900', 'field': 'strength', 'basis': 'estimate_in_report', 'tier': 'documented', 'as_of': '1863-07-01', 'quote': 'We began the battle with about two hundred men.',
         'anchor': [{'text': 'Lee fought the battle of July 1 with four divisions.', 'offset': raw.index('Lee fought')}]}
    ok('QC-22 DOC_DAY_SEPARATED: a day printed only behind the side-heading of another day', any(c == 'DOC_DAY_SEPARATED' for c, _m in Q.line_findings(d, raw, st, st + len(d['quote']))))
    ok('QC-22 DOC_DAY_SEPARATED: an anchor of the same section is not a hit', not Q.line_findings(dict(d, anchor=[{'text': 'July 1. The regiment marched.', 'offset': 0}]), raw, st, st + len(d['quote'])))
    ok('QC-22 DOC_DAY_SEPARATED: tier inferred is not read', not Q.line_findings(dict(d, tier='inferred'), raw, st, st + len(d['quote'])))
    g = {'type': 'evidence', 'id': 'us-6c:0001', 'basis': 'derived', 'field': 'guns', 'derived_from': ['us-6c:0002'], 'note': 'Sum of the batteries.'}
    c = {'type': 'evidence', 'id': 'us-6c:0002', 'field': 'guns', 'conflict': {'key': 'x|guns|y', 'alt': 'A'}}
    ok('QC-22 DERIVED_ON_ALTERNATIVE: a derived sum that cites an alternative and does not say so', 'us-6c:0001' in Q.derived_alternative_findings([('us-6c:0001', g), ('us-6c:0002', c)]))
    ok('QC-22 DERIVED_ON_ALTERNATIVE: the note that names the alternative is not a hit', not Q.derived_alternative_findings([('us-6c:0001', dict(g, note='Sum; Bigelow four is alternative A of its set.')), ('us-6c:0002', c)]))
    m = {'type': 'evidence', 'id': 'us-12c:0001', 'field': 'dress', 'tier': 'inferred', 'basis': 'state_volume', 'as_of': '1861-07-13', 'note': 'The regiment was mustered between 29 June and 13 July 1861.',
         'as_of_basis': [{'day': '1861-07-13', 'offset': 5, 'text': 'the first company not being mustered in until June 29th, and the last company on July 13th, 1861.'}]}
    ok('QC-22 DAY_FROM_MUSTER: the muster day as the one day of a state, undeclared', any(c_ == 'DAY_FROM_MUSTER' for c_, _m in Q.line_findings(m)))
    ok('QC-22 DAY_FROM_MUSTER: a declared choice is not a hit', not Q.line_findings(dict(m, note=m['note'] + ' 13 July is a declared choice of the day from which the state is stated.')))
    p = {'type': 'evidence', 'id': 'cs-mclaws:0001', 'field': 'roster', 'tier': 'documented', 'basis': 'report_text', 'quote': 'Fifty-first Georgia Regiment 13', 'value': {'designation': '51st Georgia', 'place': "Semmes' brigade"}}
    ok('QC-22 DOC_PLACE_UNANCHORED: a brigade that only the heading prints', any(c_ == 'DOC_PLACE_UNANCHORED' for c_, _m in Q.line_findings(p)))
    ok('QC-22 DOC_PLACE_UNANCHORED: the heading as an anchor is not a hit', not Q.line_findings(dict(p, anchor=[{'text': "SEMMES' BRIGADE.", 'offset': 1}])))
    import kit_day_probe as DP
    ok('QC-22 probe tier R: a report whose only action is one day', DP.day_sections('Early on the 2d we advanced, engaged the enemy and fired; the charge was repulsed, many killed and wounded.\n\nLate on the 3d the regiment lay in reserve.')[3] <= 2)


def qc23c_tests():
    import kit_evidence_qc23c as Q
    import kit_day_probe as DP
    ok('QC-23 NOLOSS_DAY_IN_SPAN: the phrases of a day without loss', all(Q.NOLOSS.search(t) for t in ('but met with no loss', 'the regiment sustained no further casualties', 'During the artillery fire of July 2 and 3, the regiment suffered no loss',
                                                                                                              'The movements of the regiment on the 3d were unimportant', 'but without any loss to our number')))
    ok('QC-23 NOLOSS_DAY_IN_SPAN: a heavy loss and a lost hour are no phrase of a day without loss', not any(Q.NOLOSS.search(t) for t in ('were not so much engaged or losses so heavy', 'we lost no time', 'the regiment lost heavily')))
    ok('QC-23 NOLOSS_DAY_IN_SPAN: the report of the Twenty-sixth is not the report of the sixth', not Q._strict_match(DP, '', 'Col. William H. Jacobs, Twenty-sixth Wisconsin Infantry.', 'report', {6}, 'wi'))
    ok('QC-23 NOLOSS_DAY_IN_SPAN: the report of the Twenty-sixth is the report of the twenty-sixth', Q._strict_match(DP, '', 'Col. William H. Jacobs, Twenty-sixth Wisconsin Infantry.', 'report', {26}, 'wi'))
    ok('QC-23 NOLOSS_DAY_IN_SPAN: a table row is not read', not Q.line_findings({'type': 'evidence', 'id': 'us-3c-1d:0900', 'unit_id': 'us-3c-1d-graham-141pa', 'field': 'casualties', 'basis': 'casualty_return', 'tier': 'documented', 'as_of': '1863-07-02/1863-07-03'}))
    import os
    p = DP.load_sources().get('OR27-1')
    if p and os.path.exists(os.path.join(DP.ROOT, p)):
        l = {'type': 'evidence', 'id': 'us-3c-1d:0900', 'unit_id': 'us-3c-1d-graham-141pa', 'field': 'casualties', 'basis': 'state_volume', 'tier': 'inferred', 'as_of': '1863-07-02/1863-07-03', 'value': {'total': 151}}
        ok('QC-23 NOLOSS_DAY_IN_SPAN: the 141st Pennsylvania on 2 and 3 July (Madill: the movements of the 3d were unimportant)', any(c == 'NOLOSS_DAY_IN_SPAN' for c, _m in Q.line_findings(l)))
        ok('QC-23 NOLOSS_DAY_IN_SPAN: the same line on 2 July is not a hit', not Q.line_findings(dict(l, as_of='1863-07-02')))


def qc24b_tests():
    import kit_evidence_qc24b as Q
    import kit_ocr_daytoken as DT
    ft = DT.find_tokens
    keys = lambda t: [x[3] for x in ft(t)]
    ok('QC-24 day tokens: month and day, with the list form that the layer misprints', keys('the action of July 2 and 3, and the pursuit') == ['M:jul:2,3'] and keys('Pa., July 3, 1863.') == ['M:jul:3'])
    ok('QC-24 day tokens: a layer that prints 3 for 2 makes a day above 31, and the finder reads it', keys('June 38, 1863') == ['M:jun:38'] and keys('On the 38th, we resumed') == ['O:38'])
    ok('QC-24 day tokens: the ordinal day and the hour', keys('on the 3d instant, at 6. 30 p. m. the') == ['O:3', 'H:6:30:p'])
    ok('QC-24 day tokens: a unit number is no day', keys('the 3d Brigade, Second Corps, and the 2d New York') == [])
    ok('QC-24 day tokens: a damaged month word is read', keys('Jvine 13. Lieut. Jacob') == ['M:jun:13'] and keys('Angust 7, 1882') == ['M:aug:7'])
    DT._TABLE['t'] = {1: [(100, 6, 406, 383, 'month', 'July 3', 'July 2', 'misread', 'M:jul:3'), (400, 2, 410, 384, 'ordinal', '3d', '2d', 'agree', 'O:3')]}
    txt = 'x' * 100 + 'July 3' + 'y' * 294 + '3d' + 'z' * 10
    ok('QC-24 corrected_text: a misread token is replaced digit for digit and the offsets stand', DT.corrected_text(1, txt, 't')[100:106] == 'July 2' and len(DT.corrected_text(1, txt, 't')) == len(txt) and DT.corrected_text(1, txt, 't')[400:402] == '3d')
    DT._TABLE.pop('t', None)
    ok('QC-24 NOTE_DAYTOKEN_MISREAD: registered as an error that a waiver can excuse', 'NOTE_DAYTOKEN_MISREAD' in dict(K.ERRORS) and 'SUPPORT_DAYTOKEN_MISREAD' in dict(K.ERRORS))
    ok('QC-24 NOTE_DAYTOKEN_MISREAD: a sentence that names the misprint is no citation', Q.ACKNOWLEDGED.search('prints "July 2" (the OCR prints "July 3"; the scan reads "July 2")') is not None and Q.ACKNOWLEDGED.search('Cross prints \'July 3\' for the action') is None)
    ok('QC-24 NOTE_DAYTOKEN_MISREAD: the quoted tokens of a sentence', [(a, b) for a, b, c in Q.quoted_tokens('Cross prints "The regiment went into action, July 3, with 14 officers" and "the 2d"', DT)] == [('July 3', 'M:jul:3'), ('the 2d'.replace('the ', ''), 'O:2')])


def qc25a_tests():
    import kit_evidence_qc25a as Q
    import kit_evidence_rules as RU
    import kit_ocr_figuretoken as FT
    f = lambda t: [(x[2], x[3]) for x in FT.find_figures(t)]
    ok('QC-25 figure tokens: a figure with its thousands comma, the hour broken after its stop, the suffix of an ordinal', f('about 1,100 men at 6. 30 p. m. on the 2d, 3-inch') == [('1,100', '1,100'), ('6. 30', '6.30'), ('2d', '2'), ('3-inch', '3')])
    ok('QC-25 figure tokens: a damaged word that holds a digit is a token, a word without one is not', f('the G84 and 1SG3- men, 134,') == [('G84', '84'), ('1SG3', '13'), ('134', '134')])
    ok('QC-25 FIGURE_TOKEN_MISREAD: registered as errors that a waiver can excuse', 'FIGURE_TOKEN_MISREAD' in dict(K.ERRORS) and 'NOTE_FIGURE_MISREAD' in dict(K.ERRORS) and 'FIGURE_TOKEN_MISREAD' in RU.RULE_CODES and RU.level('FIGURE_TOKEN_MISREAD') == 'error')
    # a table of one misread place, and a source text that holds it (the real volume is not read here)
    path = 'qc25a-selftest'
    text = 'x' * 50 + 'The division went into battle with less than 3,500 officers and men, and lost 134 killed.' + 'y' * 40
    off = 50
    Q._STATE[path] = {1: [(off + text[50:].index('3,500'), 5, 315, 291, '3,500', '3,500', '2,500', FT.MISREAD_TEXT), (off + text[50:].index('134'), 3, 315, 291, '134', '134', '134', 'agree')]}
    Q._STATE[('text', 1)] = text
    line = {'type': 'evidence', 'id': 'us-1c:0900', 'unit_id': 'us-1c-1d', 'field': 'strength', 'source_id': 'OR27-1', 'offset': off, 'quote': 'The division went into battle with less than 3,500 officers and men', 'value': {'low': 3500, 'high': 3500}}
    st, en = off, off + len(line['quote']) + 1
    hit = Q.support_findings(line, path, st, en)
    ok('QC-25 FIGURE_TOKEN_MISREAD: a quote that holds the layer\'s figure at a place the table marks misread', [c for c, _m in hit] == ['FIGURE_TOKEN_MISREAD'])
    fixed = dict(line, quote='The division went into battle with less than 2,500 officers and men', value={'low': 2500, 'high': 2500})
    ok('QC-25 FIGURE_TOKEN_MISREAD: the quote that prints the scan\'s figure is no hit', not Q.support_findings(fixed, path, st, en))
    stale = dict(fixed, value={'low': 3500, 'high': 3500})
    ok('QC-25 FIGURE_TOKEN_MISREAD: a value that keeps the layer\'s figure under a corrected quote is a hit', [c for c, _m in Q.support_findings(stale, path, st, en)] == ['FIGURE_TOKEN_MISREAD'])
    other = dict(line, quote='and lost 134 killed.', offset=off + text[50:].index('and lost'), value={'killed': {'total': 134}})
    ok('QC-25 FIGURE_TOKEN_MISREAD: a figure that agrees is no hit', not Q.support_findings(other, path, other['offset'], other['offset'] + len(other['quote'])))
    Q._STATE.pop(path, None)
    Q._STATE.pop(('text', 1), None)
    Q._STATE.pop(('mis', 1, path), None)


def qc26a_tests():
    import kit_evidence_qc26a as Q
    import kit_evidence_qc24c as Q24C
    import kit_evidence_rules as RU
    ok('QC-26 part A: the four rules are errors that a waiver can excuse', all(c in dict(K.ERRORS) and c in RU.RULE_CODES and RU.level(c) == 'error' for c in Q.CODES))
    words = ['Capt.', 'Isaac', 'Shimer,', '126th', 'Infantry.']
    ok('QC-26 CROP_TOKEN_MISSING: a corrected token that the crop shows is found, one that it does not show is not', Q.token_in_words('126th', words) and not Q.token_in_words('125th', words) and Q.token_in_words('Shimer', words))
    ir = {'crop': {'file': 'x.png', 'sha256': 'f' * 64, 'box': [0, 0, 1, 1]}, 'printed_reading': 'Capt. Ephraim Wood, 125th Infantry.', 'changes': [{'ocr': '135th', 'printed': '125th'}]}
    Q._STATE['crops'] = {'f' * 64: ['Lieut.', 'Charles', 'Clark,', '83d', 'Infantry']}
    hit = Q.crop_findings({'type': 'evidence', 'id': 'g:1', 'image_read': ir})
    ok('QC-26 CROP_TOKEN_MISSING: the crop of the neighbour row is a hit', [c for c, _m in hit] == ['CROP_TOKEN_MISSING'])
    Q._STATE['crops'] = {'f' * 64: ['Capt.', 'Ephraim', 'Wood,', '125th', 'Infantry.']}
    ok('QC-26 CROP_TOKEN_MISSING: the crop of the row itself is no hit', not Q.crop_findings({'type': 'evidence', 'id': 'g:1', 'image_read': ir}))
    Q.reset()
    leaf = Q.leaf_findings({'type': 'evidence', 'id': 'us-1c:0900', 'note': 'x', 'value': {'note': 'Bates, One Hundred and Forty-third Regiment (leaf 523 of the item): the arms drawn on the way to Washington.'}})
    ok('QC-26 NOTE_LEAF_LOCATOR: "leaf N of the item" in a value note is a hit', [c for c, _m in leaf] == ['NOTE_LEAF_LOCATOR'])
    ok('QC-26 NOTE_LEAF_LOCATOR: a sentence that names the held PDF or a printed page is not read', not Q.leaf_findings({'type': 'evidence', 'id': 'us-1c:0901', 'note': 'The scan of the held PDF (leaf 975, printed page 418) prints Aquia.', 'value': {'note': 'Bates, printed p. 487.'}}))
    fig = Q.kind_figures('Casualties: Killed 16, Wounded 86; Total, 102.')
    ok('QC-26 VALUE_DATUM_NOT_CARRIED: "Killed 16, Wounded 86" and "3 killed, 42 wounded" are read in their own form', fig == [(16, 'killed'), (86, 'wounded')] and Q.kind_figures('3 killed, 42 wounded, and 11 missing') == [(3, 'killed'), (42, 'wounded'), (11, 'missing')])
    ok('QC-26 VALUE_DATUM_NOT_CARRIED: a run of kind words before one figure is a combined statement and gives none', Q.kind_figures('being, in killed, wounded, and missing, 162 men, officers and privates') == [])
    ok('QC-26 VALUE_DATUM_NOT_CARRIED: "Killed and died of wounds, 3 officers and 50 men" gives both figures to killed', Q.kind_figures('Killed and died of wounds, 3 officers and 50 men. Wounded, 8 officers and 120 men.') == [(3, 'killed'), (50, 'killed'), (8, 'wounded'), (120, 'wounded')])
    line = {'type': 'evidence', 'id': 'us-3c-2d:0900', 'field': 'casualties', 'basis': 'state_volume', 'quote': 'Casualties 32 Killed. 81 Wounded, 4 Missing. Total 117.',
            'value': {'killed': {'total': 32}, 'wounded': {'total': 81}, 'missing': {}, 'total': 117}, 'note': 'only the missing (4) and the total (117) are legible, so only the total is entered'}
    ok('QC-26 VALUE_DATUM_NOT_CARRIED: a legible 4 missing that the value leaves empty is a hit, whatever the note says', [c for c, _m in Q.datum_findings(line)] == ['VALUE_DATUM_NOT_CARRIED'])
    ok('QC-26 VALUE_DATUM_NOT_CARRIED: the figure carried (missing total 4) clears it', not Q.datum_findings(dict(line, value=dict(line['value'], missing={'total': 4}))))
    ok('QC-26 VALUE_DATUM_NOT_CARRIED: a combined entry that covers the kind clears it', not Q.datum_findings(dict(line, value=dict(line['value'], missing={}, combined=[{'kinds': ['missing'], 'total': 4}]))))
    ok('QC-26 VALUE_DATUM_NOT_CARRIED: a return row (value.row) is read by ROW_ARITHMETIC and not here', not Q.datum_findings(dict(line, basis='casualty_return')))
    import types
    V = types.SimpleNamespace(range=(0, 1443824), text='x' * 10, vrec={'range': [0, 1443824], 'anchors': [[1438193, 933]]})
    src = types.SimpleNamespace(kind='statevol', V=V)
    ok('QC-26 SOURCE_BEYOND_VOLUME_END: a line at an offset after the end of the work named by its source id is a hit', [c for c, _m in Q.beyond_findings({'type': 'evidence', 'id': 'us-5c:0900', 'source_id': 'NY-GB-1900-v2', 'offset': 2595551}, src)] == ['SOURCE_BEYOND_VOLUME_END'])
    ok('QC-26 SOURCE_BEYOND_VOLUME_END: an offset inside the range, and an anchor beyond it', not Q.beyond_findings({'type': 'evidence', 'id': 'us-5c:0901', 'source_id': 'NY-GB-1900-v2', 'offset': 1400000}, src) and [c for c, _m in Q.beyond_findings({'type': 'evidence', 'id': 'us-5c:0902', 'source_id': 'NY-GB-1900-v2', 'offset': 1400000, 'anchor': [{'text': 'x', 'offset': 1500000}]}, src)] == ['SOURCE_BEYOND_VOLUME_END'])
    ok('QC-26 VALUE_NOTE_GLOSS: value.detail is read too ("A and C in the kit record")', [c for c, _m in Q24C.gloss_findings({'type': 'evidence', 'id': 'us-cav:0900', 'field': 'roster', 'value': {'detail': 'Two companies (A and C in the kit record).'}, 'quote': 'x', 'anchor': []})] == ['VALUE_NOTE_GLOSS'])


def qc27a_tests():
    import kit_evidence_qc27a as Q
    import kit_evidence_qc26a as Q26
    import kit_evidence_rules as RU
    import types
    ok('QC-27 part A: the six rules are errors that a waiver can excuse', all(c in dict(K.ERRORS) and c in RU.RULE_CODES and RU.level(c) == 'error' for c in Q.CODES))
    hit = Q.meade_findings({'type': 'evidence', 'id': 'us-6c:0900', 'note': "Meade's report: 'At 3 p. m. the Sixth Corps arrived, after a march of 33 miles, accomplished from 9 p. m. the day previous'"})
    ok('QC-27 NOTE_MEADE_MISQUOTE: the text layer\'s 3 p. m. and 33 miles in a note are a hit, the scan\'s 2 p. m. and 32 miles are not',
       [c for c, _m in hit] == ['NOTE_MEADE_MISQUOTE'] and not Q.meade_findings({'type': 'evidence', 'id': 'us-6c:0901', 'note': "Meade's report: 'At 2 p. m. the Sixth Corps arrived, after a march of 32 miles, accomplished from 9 p. m. the day previous'"}))
    Q._STATE['last'] = {'OR27-2-R451': {'last_page': 403, 'index_end_page': 404, 'letters_on_last_leaf': 22}}
    line = {'type': 'evidence', 'id': 'cs-hood:0900', 'part': 2, 'note': 'Gee, OR27-2-R451 pp. 403-404, dated July 7.'}
    ok('QC-27 NOTE_PAGE_BEYOND_REPORT: a page after the last page of the report is a hit, the last page is not',
       [c for c, _m in Q.report_end_findings(line)] == ['NOTE_PAGE_BEYOND_REPORT'] and not Q.report_end_findings(dict(line, note='Gee, OR27-2-R451 p. 403, dated July 7.')))
    ok('QC-27 NOTE_PAGE_BEYOND_REPORT: a bare R number is read in the part of the line', [c for c, _m in Q.report_end_findings(dict(line, note='Gee (R451 pp. 403-404)'))] == ['NOTE_PAGE_BEYOND_REPORT'])
    Q._STATE['rec'] = {'lines': {'army-hq:0900': {'method': 'read by eye on a 300 dpi render of the scanned page'}}, 'note_readings': {'k': {'dpis': [300, 600], 'lines': ['us-1c:0900']}}}
    dl = {'type': 'evidence', 'id': 'army-hq:0900', 'image': {'pdf_page': 1, 'dpi': 300}, 'note': 'the page (p. 155, read at 400 dpi) reads 2d.'}
    ok('QC-27 NOTE_DPI_RECORD: a note naming 400 dpi where the records of the line carry 300 is a hit, 300 is not',
       [c for c, _m in Q.dpi_findings(dl)] == ['NOTE_DPI_RECORD'] and not Q.dpi_findings(dict(dl, note='the page (p. 155, read at 300 dpi) reads 2d.')))
    ok('QC-27 NOTE_DPI_RECORD: a note reading of the scan record (dpis 300 and 600) carries both', not Q.dpi_findings({'type': 'evidence', 'id': 'us-1c:0900', 'note': 'at 300 and 600 dpi the digit is blurred'}) and [c for c, _m in Q.dpi_findings({'type': 'evidence', 'id': 'us-1c:0900', 'note': 'at 900 dpi the digit is blurred'})] == ['NOTE_DPI_RECORD'])
    Q.reset()
    ir = {'crop': {'file': 'x.png', 'sha256': 'e' * 64, 'box': [0, 0, 1, 1]}, 'printed_reading': 'Capt. Ephraim Wood, 125th Infantry.', 'changes': [{'ocr': '135th', 'printed': '125th'}]}
    Q26._STATE['crops'] = {'e' * 64: ['Lieut.', 'Charles', 'Clark,', '83d', 'Infantry']}
    Q._STATE['crops2'] = {'e' * 64: ['Lieut', 'Clark']}
    ok('QC-27 CROP_TOKEN_ABSENT: a changed token that neither engine reads in the crop is a hit', [c for c, _m in Q.crop_absent_findings({'type': 'evidence', 'id': 'g:1', 'image_read': ir})] == ['CROP_TOKEN_ABSENT'])
    Q._STATE['crops2'] = {'e' * 64: ['Capt.', 'Ephraim', 'Wood,', '125th']}
    ok('QC-27 CROP_TOKEN_ABSENT: a token that the second engine reads is no hit', not Q.crop_absent_findings({'type': 'evidence', 'id': 'g:1', 'image_read': ir}))
    Q.reset()
    Q26.reset()
    sp = {'type': 'evidence', 'id': 'us-2c-2d3d:0900', 'as_of': '1863-07-02/1863-07-03', 'note': 'The quoted passage and its anchors give no day; 3 July 1863 are the span the statement describes, not a day.'}
    ok('QC-27 NOTE_SPAN_ONE_DATE: one date for a span is a hit, both ends are not',
       [c for c, _m in Q.span_findings(sp)] == ['NOTE_SPAN_ONE_DATE'] and not Q.span_findings(dict(sp, note='The quoted passage and its anchors give no single day; 2 July 1863 and 3 July 1863 are the ends of the span the statement describes.')))
    cx = {'type': 'evidence', 'id': 'cs-heth:0900', 'as_of_basis': [{'day': '1863-07-01', 'offset': 2367968, 'text': 'x', 'context': {'offset': 2377622, 'text': 'October 3, 1863'}}]}
    ok('QC-27 AS_OF_CONTEXT_AFTER: a context that follows the text by pages is a hit in an Official Records line only',
       [c for c, _m in Q.context_findings(cx, types.SimpleNamespace(kind='or27'))] == ['AS_OF_CONTEXT_AFTER'] and not Q.context_findings(cx, types.SimpleNamespace(kind='statevol')))

def fp1a_tests():
    import kit_evidence_fp1a as Q
    import kit_evidence_rules as RU
    ok('FP1 lane A: the four rules are in the contract and all four are errors (SCAN_HELD_CLAIMED_UNHELD promoted by FP2 lane R)', all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and [RU.level(c) for c in Q.CODES] == ['error', 'error', 'error', 'error'])
    ok('FP1 LABEL_READ_MULTI_ROW: a label_read of three corps is a hit, one corps is not', [c for c, _m in Q.label_findings({'type': 'evidence', 'id': 'us-1c:0900', 'value': {'label_read': 'First Army Corps (Reynolds) . . Second Army Corps (Hancock) . Third Army Corps (Sickles)'}})] == ['LABEL_READ_MULTI_ROW'] and not Q.label_findings({'type': 'evidence', 'id': 'us-1c:0900', 'value': {'label_read': 'First Army Corps (Reynolds)'}}))
    ok('FP1 VALUE_NOTE_FRAGMENT: a value.note ending in a semicolon is a hit, a full stop is not', [c for c, _m in Q.fragment_findings({'type': 'evidence', 'id': 'us-1c:0900', 'value': {'note': 'Fox, Regimental Losses (1889);'}})] == ['VALUE_NOTE_FRAGMENT'] and not Q.fragment_findings({'type': 'evidence', 'id': 'us-1c:0900', 'value': {'note': 'Fox, Regimental Losses (1889).'}}))
    ok('FP1 KILLED_ROW_SERVICE_AFTER: the roll template on a killed line is a hit, on another event it is not', [c for c, _m in Q.killed_findings({'type': 'evidence', 'id': 'us-1c:0900', 'value': {'event': 'killed'}, 'note': 'The two dates put him in this rank before 1 July 1863 and keep him in the service after 3 July 1863 (a bound computed from the row).'})] == ['KILLED_ROW_SERVICE_AFTER'] and not Q.killed_findings({'type': 'evidence', 'id': 'us-1c:0900', 'value': {'event': 'other'}, 'note': 'keep him in the service after 3 July 1863'}))
    Q.reset()
    Q._STATE['held'] = {'NY-GB-1900-v2'}
    ok('FP1 SCAN_HELD_CLAIMED_UNHELD: a not-held sentence on a line of a held source is a hit, of an unheld source it is not', [c for c, _m in Q.held_findings({'type': 'evidence', 'id': 'us-1c:0900', 'source_id': 'NY-GB-1900-v2', 'note': 'no scan of this volume is held to correct it'})] == ['SCAN_HELD_CLAIMED_UNHELD'] and not Q.held_findings({'type': 'evidence', 'id': 'us-1c:0900', 'source_id': 'us-1c:0219', 'note': 'no scan of this volume is held to correct it'}))
    Q.reset()
def fp1e_tests():
    import kit_evidence_fp1e as Q
    import kit_evidence_rules as RU
    ok('FP1 lane E: the eight rules are in the contract and in RULE_CODES; all eight are errors (OCR_CORRECTED_IS_LAYER promoted by FP2 lane R, the other three by DEC-PROMOTE-FP2)',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all((RU.level(c) == 'warning') == (c in Q.ADVISORY_CODES) for c in Q.CODES) and len(Q.ADVISORY_CODES) == 0 and all(RU.level(c) == 'error' for c in Q.CODES))
    b = {'type': 'evidence', 'id': 'us-art-corps:0900', 'unit_id': 'us-1c-art-2me', 'field': 'dress', 'kit_field': 'badge', 'as_of': '1863-03-21/1863-07-03',
         'value': {'items': [{'printed': 'sphere badge', 'note': "the color is the division's by the circular; no passage names the color of this battery"}]}}
    ok('FP1E BADGE_COLOUR_BY_DIVISION: the division colour of a battery is a hit, the corrected note is not',
       [c for c, _m in Q.badge_findings(b)] == ['BADGE_COLOUR_BY_DIVISION'] and not Q.badge_findings(dict(b, value={'items': [{'printed': 'sphere badge', 'note': 'no passage names the color of this battery'}]})))
    ok('FP1E BADGE_START_UNPLACED: a start on 21 March for a battery not bracketed by both tables is a hit',
       [c for c, _m in Q.badge_findings(dict(b, unit_id='us-2c-art-1usi', value={'items': [{'printed': 'x', 'note': 'n'}]}))] == ['BADGE_START_UNPLACED'])
    p = {'type': 'evidence', 'id': 'us-art-reserve-horse:0900', 'field': 'casualties', 'value': {'label_read': '3d United States, Batteries F and K', 'scope': 'battery'}}
    ok('FP1E ROW_PAIR_SCOPE: a pair row scoped battery is a hit, consolidated is not',
       [c for c, _m in Q.pair_scope_findings(p)] == ['ROW_PAIR_SCOPE'] and not Q.pair_scope_findings(dict(p, value={'label_read': '3d United States, Batteries F and K', 'scope': 'consolidated Batteries F and K'})))
    ok('FP1E NOTE_PAGE_END_NO_FIELD: a note that names the end page without the field is a hit',
       [c for c, _m in Q.page_end_findings({'type': 'evidence', 'id': 'g:1', 'note': 'x (p. 234 for the end)'})] == ['NOTE_PAGE_END_NO_FIELD'] and not Q.page_end_findings({'type': 'evidence', 'id': 'g:1', 'note': 'x (p. 234 for the end)', 'printed_page_end': 234}))
    ok('FP1E NOTE_HEADING_OF_PART: the false sentence is a hit', [c for c, _m in Q.heading_findings({'type': 'evidence', 'id': 'g:1', 'note': 'the battery is named by the heading of its part of the report'})] == ['NOTE_HEADING_OF_PART'])


def fp1b_tests():
    import kit_evidence_fp1b as Q
    import kit_evidence_rules as RU
    ok('FP1 lane B: the seven rules are in the contract and the rule list; four are errors a waiver can excuse, COMBINED_KINDS_UNPRINTED is advisory',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.ADVISORY_CODES else 'error') for c in Q.CODES))
    banes = {'type': 'evidence', 'id': 'us-2c-2d3d:0900', 'unit_id': 'us-2c-2d-webb-72pa', 'note': "the book prints for the organization, 'between the 14th of August and the 31st of September, 1861', p. 15"}
    ok('FP1 NOTE_OTHER_UNIT_SENTENCE: the 106th Pennsylvania\'s sentence on a line of the 72d is a hit, on a line of the 106th it is not',
       [c for c, _m in Q.line_findings(banes)] == ['NOTE_OTHER_UNIT_SENTENCE'] and not Q.line_findings(dict(banes, unit_id='us-2c-2d-webb-106pa')))
    ok('FP1 NOTE_FOX_STATE_VOLUME: "the Ohio volume (FOX-1889 p. 312-313)" is a hit, "Fox, Regimental Losses (FOX-1889 p. 313)" is not',
       [c for c, _m in Q.line_findings({'type': 'evidence', 'id': 'g:1', 'note': 'and of the Ohio volume (FOX-1889 p. 312-313)'})] == ['NOTE_FOX_STATE_VOLUME'] and not Q.line_findings({'type': 'evidence', 'id': 'g:1', 'note': 'and of Fox, Regimental Losses (FOX-1889 p. 313)'}))
    ok('FP1 ANCHOR_LAYER_MISPRINT: an anchor that copies WILLAKD\'S is a hit, the cut anchor is not',
       [c for c, _m in Q.line_findings({'type': 'evidence', 'id': 'g:1', 'anchor': [{'text': "ONE HUNDRED AND ELEVENTH NEW YORK INFANTRY. WILLAKD'S BRIGADE", 'offset': 1}]})] == ['ANCHOR_LAYER_MISPRINT']
       and not Q.line_findings({'type': 'evidence', 'id': 'g:1', 'anchor': [{'text': 'ONE HUNDRED AND ELEVENTH NEW YORK INFANTRY.', 'offset': 1}]}))
    t2 = {'type': 'evidence', 'id': 'g:1', 'basis': 'organization_table', 'unit_id': 'us-2c-2d', 'note': 'Hays, R115, has the Third Division within about 3 miles'}
    ok('FP1 ORGTABLE_DIVISION_CLAUSE: Hays\'s report on a Second Division table line and Harrow\'s on a Third Division line are hits, the own division\'s is not',
       [c for c, _m in Q.line_findings(t2)] == ['ORGTABLE_DIVISION_CLAUSE'] and [c for c, _m in Q.line_findings(dict(t2, unit_id='us-2c-3d', note='Harrow, R099 p. 419'))] == ['ORGTABLE_DIVISION_CLAUSE']
       and not Q.line_findings(dict(t2, unit_id='us-2c-3d')) and not Q.line_findings(dict(t2, basis='report_text')))
    cb = {'type': 'evidence', 'id': 'g:1', 'quote': 'we lost 4 officers and 65 men.', 'value': {'combined': [{'kinds': ['killed', 'wounded'], 'total': 69}]}, 'note': 'x'}
    ok('FP1 COMBINED_KINDS_UNPRINTED: kinds the quote does not print are a hit, a note that says the kinds are not printed or a quote that prints them is not',
       [c for c, _m in Q.line_findings(cb)] == ['COMBINED_KINDS_UNPRINTED'] and not Q.line_findings(dict(cb, note='the sentence prints no kind'))
       and not Q.line_findings(dict(cb, quote='4 officers and 65 men killed and wounded')))


def fp2v_tests():
    import kit_evidence_fp2v as Q
    import kit_evidence_rules as RU
    ok('FP3 lane V: the seven rules are in the contract and the rule codes; the four that still have hits in other groups are warnings, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2V_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-2c-2d3d:0900', 'source_id': 'OR27-1', 'field': 'officer', 'basis': 'casualty_list', 'quote': 'Capt. A. B., 1st Infantry.', 'note': 'x', 'value': {'company': None, 'rank_printed': 'Capt.'}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2V_COMPANY_UNDECLARED: a company named beside company null is a hit; the declaring sentence, a printed company or a carried company is not',
       cs(note='Coates names Company E.') == ['FP2V_COMPANY_UNDECLARED'] and not cs(note='Coates names Company E. Company E stays out of value.company because neither the quote nor an anchor of this line prints it.')
       and not cs(note='Coates names Company E.', quote='Capt. A. B., Company E.') and not cs(note='Coates names Company E.', value={'company': 'E', 'rank_printed': 'Capt.'}))
    ok('FP2V_NOTE_NEXT_LINE_POINTER fires on (next lines) and (line below) only',
       cs(note='prints 331 as Present (next lines): x') == ['FP2V_NOTE_NEXT_LINE_POINTER'] and cs(note='the footnote (line below; the layer prints 3)') == ['FP2V_NOTE_NEXT_LINE_POINTER'] and not cs(note='the heading line above the row names the battalion'))
    dress = dict(field='dress', basis='regimental_history')
    ok('FP2V_SHARE_MAJORITY_NOT_PRINTED: share majority on a quote of no quantity word is a hit, null or a printed word is not',
       cs(quote='the men carried heavy knapsacks', value={'items': [{'printed': 'knapsacks', 'share': 'majority'}]}, **dress) == ['FP2V_SHARE_MAJORITY_NOT_PRINTED']
       and not cs(quote='the men carried heavy knapsacks', value={'items': [{'printed': 'knapsacks', 'share': None}]}, **dress)
       and not cs(quote='the fatigue dress had been generally worn', value={'items': [{'printed': 'blouse', 'share': 'most'}]}, **dress))
    two = 'James Huston, 82d Infantry. Capt. Jonah C. Hoyt, 82d Infantry.'
    ok('FP2V_QUOTE_OTHER_ENTRY: a quote without the man\'s rank that carries a second entry is a hit, the one entry with its rank is not',
       cs(quote=two, value={'rank_printed': 'Lieut. Col.', 'company': None}) == ['FP2V_QUOTE_OTHER_ENTRY'] and not cs(quote='Lieut. Col. James Huston, 82d Infantry.', value={'rank_printed': 'Lieut. Col.', 'company': None}))
    ok('FP2V_NOTE_INTACT_DAMAGED_QUOTE: the intact sentence on a quote that holds < is a hit, on a clean quote it is not',
       cs(note='the passage is partly damaged; the words quoted are intact', quote='uniform, lia<l been worn') == ['FP2V_NOTE_INTACT_DAMAGED_QUOTE'] and not cs(note='the words quoted are intact', quote='uniform, had been worn'))
    fox = dict(report_id='FOX-S002', unit_id='us-2c-2d-harrow', field='casualties', value={'wounded': {'total': 568}})
    ok('FP2V_FOX_TABLE_CAVEAT: the wounded figure of Fox\'s table without the footnote is a hit, with it not',
       cs(**fox) == ['FP2V_FOX_TABLE_CAVEAT'] and not cs(note='the wounded column includes the mortally wounded', **fox))
    ok('FP2V_FALSE_SENTENCE fires on the rewritten sentences only',
       cs(note='The full name is printed by the same book where it first names the colonel of the 19th Maine (anchor).') == ['FP2V_FALSE_SENTENCE']
       and cs(note='Darrow (OR27-1-R103 pp. 425-426) prints x') == ['FP2V_FALSE_SENTENCE'] and not cs(note='Darrow (OR27-1-R103 p. 426) prints x'))
def fp2y_tests():
    import kit_evidence_fp2y as Q
    import kit_evidence_rules as RU
    ok('FP3 lane Y: the five rules are in the contract and the rule codes; the one that still has a hit in another group is a warning, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2Y_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-rodes:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2Y_OCR_CORRECTED_GLITCH: a corrected-mode quote with the layer comma after an initial is a hit, the full stop or an image_read clears it',
       cs(quote='5th Alabama, Col. J, M. Hall.', quote_mode='ocr_corrected') == ['FP2Y_OCR_CORRECTED_GLITCH'] and not cs(quote='5th Alabama, Col. J. M. Hall.', quote_mode='ocr_corrected')
       and not cs(quote='5th Alabama, Col. J, M. Hall.', quote_mode='ocr_corrected', image_read={'pdf_page': 1}) and not cs(quote='Company B, Capt. George M. Patterson.', quote_mode='ocr_corrected'))
    ok('FP2Y_NOTE_KIT_RECKONS: the kit as the basis of a span is a hit',
       cs(note='the span is the army stay as the kit reckons it') == ['FP2Y_FALSE_SENTENCE', 'FP2Y_NOTE_KIT_RECKONS'] and cs(note='the span as the kit reckons') == ['FP2Y_NOTE_KIT_RECKONS'] and not cs(note='the span is the army stay as the report reckons it'))
    ok('FP2Y_BASIS_KIND_LEFT_CAMP: left camp with N men on a taken_into_action line is a hit, a named kind or estimate_in_report clears it',
       cs(field='strength', basis='taken_into_action', quote='left camp on the morning of June 9, with 220 men') == ['FP2Y_BASIS_KIND_LEFT_CAMP']
       and not cs(field='strength', basis='estimate_in_report', quote='left camp on the morning of June 9, with 220 men')
       and not cs(field='strength', basis='taken_into_action', quote='left camp for the action with 220 men'))
    ok('FP2Y_QUOTE_CARRIES_UNQUOTED: a note that says the quote carries a sentence the quote lacks is a hit',
       cs(note="The quote carries the sentence beginning 'My command was increased by the addition of Jenkins' brigade'.", quote='although armed with the most approved Enfield musket') == ['FP2Y_QUOTE_CARRIES_UNQUOTED']
       and not cs(note="The quote carries the sentence beginning 'although armed with the most'.", quote='although armed with the most approved Enfield musket'))
    ok('FP2Y_FALSE_SENTENCE: the rewritten sentences are hits',
       cs(note="Stuart's report of 3 July: that officer") == ['FP2Y_FALSE_SENTENCE'] and cs(note='The day is that of the charge; it is not printed beside the passage.') == ['FP2Y_FALSE_SENTENCE']
       and not cs(note="Stuart's report of 20 August 1863 (p. 698)"))
def fp2u_tests():
    import kit_evidence_fp2u as Q
    import kit_evidence_rules as RU

    def cs(**kw):
        o = {'type': 'evidence', 'id': 'us-1c:0900'}
        o.update(kw)
        return [c for c, _m in Q.line_findings(o)]
    ok('FP3 lane U: the five rules are in the contract and the rule codes; the one that still has a hit in another lane\'s line is a warning, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2U_WARNING_CODES else 'error') for c in Q.CODES))
    ok('FP2U_SCOPE_NAMES_DAY / FP2U_NOTE_LINE_ORDER fire on their sentence only',
       cs(note='as_of is 1 July 1863: the scope of this line names the day.') == ['FP2U_SCOPE_NAMES_DAY'] and not cs(note='as_of is 1 July 1863: the passage describes the retreat of the first day.')
       and cs(value={'note': 'the line before in the file, 0076, carries the table'}) == ['FP2U_NOTE_LINE_ORDER'] and not cs(value={'note': 'the table of OR27-1 p. 156 prints the name'}))
    ok('FP2U_NAME_WAIVER_JOHN: the waiver that says the scan prints john is a hit, the capital-J reading is not',
       cs(waive_rules={'NAME_TOKEN_MISREAD': "the scan prints 'john' where the text layer prints 'fJohn'"}) == ['FP2U_NAME_WAIVER_JOHN']
       and not cs(waive_rules={'NAME_TOKEN_MISREAD': "the scan prints '[John' where the text layer prints 'fJohn'"}))
    ok('FP2U_MARKER_CALLED_MONUMENT / FP2U_FALSE_SENTENCE fire on their sentence only',
       cs(note='inscription of the monument on the Mummasburg road') == ['FP2U_MARKER_CALLED_MONUMENT'] and not cs(note='inscription of the position marker near the Mummasburg Road')
       and cs(note='Doubleday, OR27-1-R029 pp. 245-257') == ['FP2U_FALSE_SENTENCE'] and not cs(note='Doubleday, OR27-1-R029 pp. 243-257'))


def fp2c1_tests():
    import kit_evidence_fp2c1 as Q
    import kit_evidence_rules as RU

    def cs(**kw):
        o = {'type': 'evidence', 'id': 'us-1c:0900', 'source_id': 'us-1c:0473', 'printed_page': 12}
        o.update(kw)
        return [c for c, _m in Q.line_findings(o)]
    ok('FP4 lane C1: the seven rules are in the contract and the rule codes; the one that still has hits in other lanes\' lines is a warning, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP4C1_WARNING_CODES else 'error') for c in Q.CODES))
    ok('FP4C1_PAGE_NULL_SCAN_HELD: a line of a held volume of us-1c with a null page is a hit, a page or another group is not',
       cs(printed_page=None) == ['FP4C1_PAGE_NULL_SCAN_HELD'] and not cs() and not cs(printed_page=None, id='us-2c-1d:0900') and not cs(printed_page=None, source_id='us-1c:0216'))
    ok('FP4C1_BRACKET_MISREAD_SILENT / FP4C1_RANK_ABBR_LAYER_SILENT: a silent layer misprint is a hit, a note that names the layer is not',
       cs(quote='Major [Clinton H.J Meneely, aide-de-camp') == ['FP4C1_BRACKET_MISREAD_SILENT'] and not cs(quote='Major [Clinton H.J Meneely, aide-de-camp', note='The text layer prints "[Clinton H.J" where the scan prints "[Clinton H.]".')
       and cs(quote='Brig. Gten. James S. Wadsworth.') == ['FP4C1_RANK_ABBR_LAYER_SILENT'] and not cs(quote='Brig. Gen. James S. Wadsworth.'))
    ok('FP4C1_DITTO_PRINTED_AS_RANK / FP4C1_SHARE_ALL_BAYONET_CHARGE / FP4C1_LABEL_OF_OTHER_ROW fire on their shape only',
       cs(quote='William C. Phelps do. [As. Sur.] Aug. 4', note='the roll prints him as As. Sur. with a date') == ['FP4C1_DITTO_PRINTED_AS_RANK'] and not cs(quote='William C. Phelps do. [As. Sur.] Aug. 4', note='the rank cell prints a ditto, the roll prints him as As. Sur.')
       and cs(kit_field='bayonet', quote='repulsed them by a bayonet charge', value={'weapons': [{'share': 'all'}]}) == ['FP4C1_SHARE_ALL_BAYONET_CHARGE'] and not cs(kit_field='bayonet', quote='repulsed them by a bayonet charge', value={'weapons': [{'share': None}]})
       and cs(quote=']4-3tl Pennsylvania 1 1 20', value={'label_read': '149th Pennsylvania'}) == ['FP4C1_LABEL_OF_OTHER_ROW'] and not cs(quote=']4-3tl Pennsylvania 1 1 20', value={'label_read': '149th Pennsylvania'}, note='the label is the 143d Pennsylvania of the first row'))
    ok('FP4C1_FALSE_SENTENCE fires on the rewritten sentence only',
       cs(quote='The regiment was under command of Maj. Charles Northrup after my capture.', note='The quote and the text around it state no day; as_of is the span of the battle.') == ['FP4C1_FALSE_SENTENCE'] and not cs(quote='The regiment was under command of Maj. Charles Northrup after my capture.', note='The quote prints no day.'))


def fp2x2_tests():
    import kit_evidence_fp2x2 as Q
    import kit_evidence_rules as RU
    ok('FP3 lane X2: the five rules are in the contract and the rule codes; the one that still has hits in another group is a warning, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2X2_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'army-hq:0900', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2X2_FALSE_SENTENCE: a rewritten sentence is a hit, the rations sentence is a hit on a clothing line only',
       cs(note="the 9th entry; the reason 'fell out later' than 3 p. m.") == ['FP2X2_FALSE_SENTENCE'] and cs(note='x') == []
       and cs(note='the inclosure prints no day on which the rations were carried.', value={'items': [{'printed': 'one great-coat'}]}) == ['FP2X2_FALSE_SENTENCE']
       and cs(note='the inclosure prints no day on which the rations were carried.', value={'items': [{'printed': 'eight days marching rations'}]}) == [])
    ok('FP2X2_MARCH_WAIVER_AFTER_BATTLE: the march sentence on an as_of after the battle is a hit, before it is not',
       cs(as_of='1863-07-09', waive_rules={'ASOF_SRC_DAY': 'the entry is of the march into Pennsylvania'}) == ['FP2X2_MARCH_WAIVER_AFTER_BATTLE']
       and cs(as_of='1863-06-25', waive_rules={'ASOF_SRC_DAY': 'the entry is of the march into Pennsylvania'}) == [])
    ok('FP2X2_SHARE_MOST_UNPRINTED: most without a word of quantity is a hit, with a count of companies it is not',
       cs(quote='The clothing of the men is of cotton.', value={'items': [{'printed': 'cotton', 'share': 'most'}]}) == ['FP2X2_SHARE_MOST_UNPRINTED']
       and cs(quote='Nine companies were armed with muskets.', value={'weapons': [{'printed': 'muskets', 'share': 'most'}]}) == []
       and cs(quote='The clothing of the men is of cotton.', value={'items': [{'printed': 'cotton', 'share': None}]}) == [])
    ok('FP2X2_NAME_INITIAL_FOR_FULL: an initial for a printed middle name is a hit, the printed form is not',
       cs(field='commander', quote='succeeded by John Rudolph Tappen', value={'name': 'John R. Tappen'}) == ['FP2X2_NAME_INITIAL_FOR_FULL']
       and cs(field='commander', quote='succeeded by John Rudolph Tappen', value={'name': 'John Rudolph Tappen'}) == []
       and cs(field='commander', quote='Maj. John R. Tappen', value={'name': 'John R. Tappen'}) == [])
    ok('FP2X2_POINT_VALUE_OPEN_NOTE: a point value whose note says no upper bound is printed is a hit, an open range is not',
       cs(field='strength', note='188 or slightly more; no upper bound is printed', value={'low': 188, 'high': 188}) == ['FP2X2_POINT_VALUE_OPEN_NOTE']
       and cs(field='strength', note='188 or slightly more; no upper bound is printed', value={'low': 188, 'high': None}) == [])
    ok('FP3 lane X2: gap and source lines are not read',
       Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'fell out later'}) == [] and Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'fell out later'}) == [])
def fp2w_tests():
    import kit_evidence_fp2w as Q
    import kit_evidence_rules as RU
    ok('FP3 lane W: the four rules are in the contract and the rule codes; the two with hits in groups of other lanes are warnings, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP3W_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-3c-1d:0900', 'source_id': 'OR27-1', 'quote': 'Capt. Hem-y V. Fuller, 64th Infantry.', 'note': 'x', 'value': {'name': 'Henry V. Fuller', 'rank_printed': 'Capt.'}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP3W_NAME_QUOTE_LAYER: a layer misprint of a stated name kept in the quote is a hit; corrected with image_read, or a misprint of a word the line does not state, it is not',
       cs(note='the OCR reads "Hem-y"') == ['FP3W_NAME_QUOTE_LAYER'] and not cs(note='the OCR reads "Hem-y"', quote_mode='ocr_corrected', image_read={'x': 1}) and not cs(note='the OCR reads "WiUis"', quote='Capt. WiUis G. Babcock'))
    ok('FP3W_SPLIT_DIGIT_TOKEN: a figure split by the layer in a text quote is a hit; the corrected quote and an image row are not',
       cs(quote='On the 1 8th of January, two days before') == ['FP3W_SPLIT_DIGIT_TOKEN'] and not cs(quote='On the 18th of January, two days before') and not cs(quote='On the 1 8th of January, two days before', quote_mode='image_row'))
    ok('FP3W_FALSE_SENTENCE: a rewritten false sentence is a hit in a note and in a waiver',
       cs(note='Address (a 1900 volume): x') == ['FP3W_FALSE_SENTENCE'] and cs(waive_rules={'ASOF_NOTE_DAY_UNPROVEN': 'the day 2 July is printed only in the sentence that names the three days of the battle together'}) == ['FP3W_FALSE_SENTENCE']
       and not cs(note='Address (vol. 2, printed 1902): x'))
    old = {'id': 'us-2c-1d:0081', 'type': 'evidence', 'field': 'commander', 'value': {'change': {'event': 'other', 'date': '1863-07-02'}}}
    new = {'id': 'us-2c-1d:0386', 'type': 'evidence', 'field': 'commander', 'value': {'change': {'event': 'assumed_command', 'date': '1863-06-30'}}, 'supersedes': 'us-2c-1d:0081', 'quote': 'x', 'note': 'x'}
    ok('FP3W_SUPERSEDE_OTHER_EVENT: a commander line that supersedes another event of the man is a hit, the same event or no event is not',
       [c for c, _m in Q.line_findings(new, {old['id']: old, new['id']: new})] == ['FP3W_SUPERSEDE_OTHER_EVENT']
       and not Q.line_findings(dict(new, value={'change': {'event': 'other'}}), {old['id']: old, new['id']: new}) and not Q.line_findings(new, {new['id']: new}))


def fp2s_tests():
    import kit_evidence_fp2s as Q
    import kit_evidence_rules as RU
    ok('FP2 lane S: the nine rules are in the contract and the rule codes; the one that still has hits in another group is a warning, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2S_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-early:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2S_EARLY_PAGE_SPAN / FP2S_NOTE_GAP_LINE_POINTER / FP2S_PAGE_NOT_GIVEN / FP2S_FALSE_SENTENCE fire on their sentence only',
       cs(waive_rules={'ASOF_WIDE': 'so the declared span 4 to 11 June (p. 236 to p. 238) is kept'}) == ['FP2S_EARLY_PAGE_SPAN'] and not cs(waive_rules={'ASOF_WIDE': 'so the declared span 4 to 11 June (p. 237 to p. 238) is kept'})
       and cs(note='No statement was found (see the gap line).') == ['FP2S_NOTE_GAP_LINE_POINTER'] and not cs(note='No statement was found in the held texts searched.')
       and cs(note='the page is not given by the text file') == ['FP2S_PAGE_NOT_GIVEN']
       and cs(note="the rest of the army's arms were still the old calibre .69 smooth-bore") == ['FP2S_FALSE_SENTENCE'] and not cs(note="most of the army's arms were still the old calibre .69 smooth-bore"))
    ok('FP2S_COLONEL_RANK_WORD: the colonel sentence on a lieutenant colonel is a hit, on a colonel it is not',
       cs(note='the Eighteenth Georgia prints the colonel here', value={'rank': 'Lieutenant Colonel'}) == ['FP2S_COLONEL_RANK_WORD'] and not cs(note='the Sixteenth Georgia prints the colonel here', value={'rank': 'Colonel'}))
    ok('FP2S_TABLE_CLAUSE_OFF_TABLE: the table clause on a report line is a hit, on a table row it is not',
       cs(basis='report_text', value={'detail': Q.TABLE_CLAUSE + ' (x): y'}) == ['FP2S_TABLE_CLAUSE_OFF_TABLE'] and not cs(basis='organization_table', value={'detail': Q.TABLE_CLAUSE + ' (x): y'}))
    ok('FP2S_SURNAME_NOT_IN_QUOTE: the surname sentence with the surname outside the quote is a hit, inside it is not',
       cs(note='The quote prints the surname; x', quote='that officer', value={'name': 'A. G. Jenkins'}) == ['FP2S_SURNAME_NOT_IN_QUOTE'] and not cs(note='The quote prints the surname; x', quote="Jenkins' men", value={'name': 'A. G. Jenkins'}))
    ok('FP2S_FIELD_RETURN_HEADING: the damaged-heading sentence without the scan reading is a hit',
       cs(note='row of the field return, whose own heading the text layer prints damaged ("JLT.Y 20")') == ['FP2S_FIELD_RETURN_HEADING'] and not cs(note="whose own heading the text layer prints damaged; the scan prints 'FIELD RETURN FOR JULY 20.'"))
    ok('FP2S_EARLY_SPAN_10_JUNE: an Early sentence of the span without the 10 June anchor is a hit, with it not',
       cs(as_of='1863-06-04/1863-06-11', offset=588253, field='arms') == ['FP2S_EARLY_SPAN_10_JUNE'] and not cs(as_of='1863-06-04/1863-06-11', offset=588253, field='arms', anchor=[{'text': 'The official tri-monthly report of my division of the 10th of June, made at this place,', 'offset': 586631}]))


def fp2c3_tests():
    import kit_evidence_fp2c3 as Q
    import kit_evidence_rules as RU
    ok('FP4 lane C3: the nine rules are in the contract and the rule codes, at the level of FP4C3_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP4C3_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-5c:9000', 'source_id': 'OR27-1', 'printed_page': 161, 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP4C3_NOTE_OCR_MISPRINTS_UNNAMED / FP4C3_NOTE_EDIT_HISTORY fire on their sentence only',
       cs(note='The OCR misprints part of the line; the corrected quote was read from the scan (p. 161).') == ['FP4C3_NOTE_OCR_MISPRINTS_UNNAMED']
       and not cs(note='The text layer prints "Stkes." for "Sykes."; the corrected quote was read from the scan (p. 161).')
       and cs(note="The earlier note's 'left Philadelphia' was wrong: the regiment left Erie.") == ['FP4C3_NOTE_EDIT_HISTORY'] and not cs(note='the regiment left Erie for Pittsburgh'))
    ok('FP4C3_PAGE_END_MISSING: the running head of the next page in the quote without printed_page_end is a hit, with it it is not',
       cs(quote='armed with spurious THE FIFTH ARMY CORPS. 162 Enfield rifles') == ['FP4C3_PAGE_END_MISSING'] and not cs(quote='armed with spurious THE FIFTH ARMY CORPS. 162 Enfield rifles', printed_page_end=162)
       and not cs(quote='THIRD ARMY CORPS. 2 killed and wounded'))
    hd = dict(quote_mode='image_row', quote='Third Brigade. Col. P. Keqis de Trobriahd.')
    ok('FP4C3_HEADING_NAMES_SILENT: the layer\'s misprint of a heading name in the quote needs the word in the note',
       cs(note='the quote is the heading of the brigade block', **hd) == ['FP4C3_HEADING_NAMES_SILENT'] and not cs(note='the OCR prints "Keqis de Trobriahd"; the scan prints "P. Regis de Trobriand"', **hd))
    ok('FP4C3_UNIT_ONLY_HEADING_FALSE: the sentence with an anchor that prints the designation is a hit',
       cs(note='the unit is named only by the report heading', anchor=[{'text': 'the Second Regiment U. S. Infantry in the battle', 'offset': 1}]) == ['FP4C3_UNIT_ONLY_HEADING_FALSE']
       and not cs(note='the unit is named only by the report heading', anchor=[{'text': 'the battle of July 2', 'offset': 1}]))
    ok('FP4C3_FALSE_SENTENCE: the 600 dpi claim of the 302 ppi scan is a hit',
       cs(note='The last digit of this aggregate (15,513) is read on the scan at 600 dpi (open 3)') == ['FP4C3_FALSE_SENTENCE'] and not cs(note='the last digit reads 3 or 8 on the 302 ppi scan'))


def fp5p_tests():
    import kit_evidence_fp5p as Q
    import kit_evidence_rules as RU
    ok('FP5 probe lane: the seven rules are in the contract and the rule codes at error level',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP5P_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-cav:0900', 'source_id': 'OR27-1', 'value': {}, 'note': 'x'}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP5P_SUM_FALSE: a false sum of a check or a note is a hit, a true one and the tail of a longer sum are not',
       cs(checks=['1+4+5+2 = 13 killed enlisted']) == ['FP5P_SUM_FALSE'] and not cs(checks=['1+4+5+2 = 12 killed enlisted']) and not cs(note='1 of the Staff row + 133 + 28 + 19 + 19 = 200'))
    ok('FP5P_CITE_OUTSIDE_REPORT: a page outside the pages of the report is a hit, a page inside and a table of organization are not',
       cs(note='(Reynolds, OR27-1-R096 p. 417)') == ['FP5P_CITE_OUTSIDE_REPORT'] and not cs(note='(Reynolds, OR27-1-R096 pp. 413-415)') and not cs(note='(OR27-1-R009 p. 157)'))
    ok('FP5P_NOT_HELD_VOLUME_HELD / FP5P_FALSE_SENTENCE: Ford named before the words no scan is held is a hit, another volume is not',
       cs(note="Ford's History of the Fifteenth Massachusetts (page heads; no scan of the volume is held)") == ['FP5P_NOT_HELD_VOLUME_HELD'] and not cs(note='Bates, vol. 2 (no PDF of that volume is held)')
       and cs(note='Organization of the Army of Northern Virginia as printed in OR27-3 (Correspondence, pp. 1058-1063)') == ['FP5P_FALSE_SENTENCE'] and not cs(note='Organization of the Army of Northern Virginia as printed in OR27-3 (Correspondence, pp. 1058-1065)'))
    ok('FP5P_BRIGADE_OF_OTHER_DIVISION: a brigade of the Second Division on a line of the First Division is a hit, the right division is not',
       sorted({c for c, _m in Q.line_findings(dict(base, unit_ids=['us-2c-1d-zook'], note='the heading of the Third Brigade of the Second Division'))}) == ['FP5P_BRIGADE_OF_OTHER_DIVISION']
       and not Q.line_findings(dict(base, unit_ids=['us-2c-1d-zook'], note='the heading of the Third Brigade of the First Division')))


def fp6p_tests():
    import kit_evidence_fp6p as Q
    import kit_evidence_rules as RU
    ok('FP6 probe lane: the seven rules are in the contract and the rule codes, at the level of FP6P_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP6P_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-hood:0900', 'source_id': 'OR27-2', 'quote_mode': 'image_row', 'value': {}, 'note': 'x'}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP6P_MISPRINT_TOKEN_SILENT: a quote that keeps the layer misprint Lonffstreet is a hit unless a text of the line names it',
       cs(quote='First Army Corps, Lonffstreet') == ['FP6P_MISPRINT_TOKEN_SILENT'] and not cs(quote='First Army Corps, Lonffstreet', note='The text layer prints "Lonffstreet" for "Longstreet"') and not cs(quote='First Army Corps, Longstreet'))
    ok('FP6P_ORDINAL_DAMAGED_SILENT: a damaged ordinal at the head of the quote with an ordinal label_read is a hit, a clean ordinal and a named one are not',
       cs(quote='(iOth Georgia', value={'label_read': '60th Georgia'}) == ['FP6P_ORDINAL_DAMAGED_SILENT'] and not cs(quote='60th Georgia', value={'label_read': '60th Georgia'})
       and not cs(quote='(iOth Georgia', value={'label_read': '60th Georgia'}, note='the OCR prints (iOth'))
    ok('FP6P_MOST_LABELS_PRINTED: lacks most row labels on a page that prints most of them is a hit, another page is not',
       cs(printed_page=714, note='The OCR of this page lacks most row labels;') == ['FP6P_MOST_LABELS_PRINTED'] and not cs(printed_page=345, note='The OCR of this page lacks most row labels;'))
    ok('FP6P_FALSE_SENTENCE: the sentence about the evening of the final assault is a hit',
       cs(note='The succession is the evening of the final assault.') == ['FP6P_FALSE_SENTENCE'] and not cs(note='The succession is that of the final assault of 3 July.'))


def fp7p_tests():
    import kit_evidence_fp7p as Q
    import kit_evidence_rules as RU
    ok('FP7 probe lane P: the three rules are in the contract and the rule codes, at the level of FP7P_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP7P_WARNING_CODES else 'error') for c in Q.CODES))
    rep = {'type': 'evidence', 'id': 'us-art-corps:0900', 'unit_id': 'us-3c-art-4usk', 'field': 'guns', 'basis': 'report_text', 'tier': 'documented', 'value': {},
           'quote': 'not having a sufficient number of men to man my six guns, I sent a section of the battery to the rear', 'anchor': [{'text': 'Seeley was severely wounded,', 'offset': 1}]}
    def cs(o, **kw):
        return sorted({c for c, _m in Q.line_findings(dict(o, **kw))})
    ok('FP7P_REPORT_UNIT_UNDESIGNATED: a report line whose quote and anchors name an officer only is a hit; the heading of the report as an anchor, the tier inferred and a designation in the quote are not',
       cs(rep) == ['FP7P_REPORT_UNIT_UNDESIGNATED'] and not cs(rep, tier='inferred')
       and not cs(rep, anchor=rep['anchor'] + [{'text': 'Report of Ldeut. Robert James, Battery K, Fourth U. 8. Artillery.', 'offset': 2}])
       and not cs(rep, quote="Captain Cooper's battery of four 3-inch guns"))
    org = {'type': 'evidence', 'id': 'us-cav:0900', 'unit_id': 'us-cav-1d-merritt-6us', 'field': 'commander', 'basis': 'organization_table', 'tier': 'documented', 'value': {},
           'quote': 'Lieut. Nicholas Nolan. Capt. Ira W. Claflin.'}
    ok('FP7P_ORGROW_MAN_ONLY: an organization-table commander row that holds the names of men only is a hit; a heading anchor or a designation is not',
       cs(org) == ['FP7P_ORGROW_MAN_ONLY'] and not cs(org, anchor=[{'text': '6th United States: Maj. Samuel H. Starr.', 'offset': 3}]) and not cs(org, quote='6th United States, Capt. Ira W. Claflin.') and not cs(org, tier='inferred'))
    wv = {'type': 'evidence', 'id': 'army-hq:0900', 'unit_id': 'US.SUP.ENGINEER', 'field': 'roster', 'basis': 'organization_table', 'tier': 'documented', 'value': {}, 'quote': 'ENGINEER BRIGADE.'}
    ok("FP7P_WAIVER_PLAN_NAME: a waiver that gives a plan name the plan does not hold is a hit, the plan's own name is not",
       cs(wv, waive_rules={'TIER_UNIT': "the plan's name 'Engineer Brigade' has no further token"}) == ['FP7P_WAIVER_PLAN_NAME'] and not cs(wv, waive_rules={'TIER_UNIT': "the plan's name of the unit is 'Pioneers and engineers'"}))


def fp7bc_tests():
    import kit_evidence_fp7bC as Q
    import kit_evidence_rules as RU
    ok('FP7b lane C: the three rules are in the contract and the rule codes, at the level of FP7BC_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP7BC_WARNING_CODES else 'error') for c in Q.CODES))

    def cs(o, **kw):
        return sorted({c for c, _m in Q.line_findings(dict(o, **kw))})
    row = {'type': 'evidence', 'id': 'us-2c-1d:0900', 'value': {'row': [1, 26, 4, 49, None, None, 80]}, 'checks': ['the five figures add to the printed aggregate 80']}
    ok('FP7BC_CHECK_FIGURE_COUNT: five figures for a row of four figures is a hit, four (in words or digits) is not',
       cs(row) == ['FP7BC_CHECK_FIGURE_COUNT'] and not cs(row, checks=['the four figures add to the printed aggregate 80']) and not cs(row, checks=['the 4 figures add to the printed aggregate 80']))
    off = {'type': 'evidence', 'id': 'us-art-corps:0900', 'value': {'name': 'Robert James', 'rank_printed': 'Lieut.'}, 'quote': 'the command devolved upon Second Lieut. Robert James.'}
    ok('FP7BC_RANK_PRINTED_ORDINAL: rank_printed without the ordinal that the quote prints before the name is a hit, with it is not',
       cs(off) == ['FP7BC_RANK_PRINTED_ORDINAL'] and not cs(off, value={'name': 'Robert James', 'rank_printed': 'Second Lieut.'}))
    ok('FP7BC_FALSE_SENTENCE: a rewritten false sentence is a hit, its correction is not',
       cs({'type': 'evidence', 'id': 'x', 'note': 'Wainwright: no other day until July 3 after the sentence.'}) == ['FP7BC_FALSE_SENTENCE']
       and not cs({'type': 'evidence', 'id': 'x', 'note': 'Wainwright: no other day until its next heading, July 2.'}))


def fp8c_tests():
    import kit_evidence_fp8c as Q
    import kit_evidence_rules as RU
    ok('FP8 lane C: the rules are in the contract and the rule codes, at the level of FP8C_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP8C_WARNING_CODES else 'error') for c in Q.CODES))

    def cs(o):
        return sorted({c for c, _m in Q.line_findings(o)})
    ok('FP8C_FALSE_SENTENCE: a rewritten false sentence is a hit, its correction is not',
       cs({'type': 'evidence', 'id': 'x', 'note': 'Merrill: the sentence follows the sentence that dates Captain Dyer (instantly killed on the 2d).'}) == ['FP8C_FALSE_SENTENCE']
       and not cs({'type': 'evidence', 'id': 'x', 'note': 'Merrill: the sentence follows the sentence that dates Lieutenant Dyer (instantly killed on the 2d).'}))
    ok('FP8C_NEGATIVE_UNSOURCED: an absence on 1 July without a source is a hit, with a source in the sentence it is not',
       cs({'type': 'evidence', 'id': 'x', 'note': 'The regiment was not on the field on 1 July.'}) == ['FP8C_NEGATIVE_UNSOURCED']
       and not cs({'type': 'evidence', 'id': 'x', 'note': 'The regiment was not on the field on 1 July (Hancock, OR27-1-R076).'}))
    ok('FP8C_COLUMN_ORDER_STOCK: the column-order sentence is a hit off p. 290 of OR27-2, not on it',
       cs({'type': 'evidence', 'id': 'x', 'source_id': 'OR27-2', 'printed_page': 291, 'note': 'The OCR of this page misprints some names and the order of its two columns.'}) == ['FP8C_COLUMN_ORDER_STOCK']
       and not cs({'type': 'evidence', 'id': 'x', 'source_id': 'OR27-2', 'printed_page': 290, 'note': 'The OCR of this page misprints some names and the order of its two columns.'}))


def fp7br2_tests():
    import kit_evidence_fp7bR2 as Q
    import kit_evidence_rules as RU
    ok('FP7b lane R2: the rule is in the contract and the rule codes, at the level of FP7BR2_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP7BR2_WARNING_CODES else 'error') for c in Q.CODES))

    def cs(o):
        return sorted({c for c, _m in Q.line_findings(o)})
    ok('FP7BR2_FALSE_SENTENCE: a rewritten false sentence is a hit, its correction is not',
       cs({'type': 'evidence', 'id': 'x', 'note': 'Tier inferred: the quote names the person but not the unit; the Second Corps is named only by the report heading (anchor).'}) == ['FP7BR2_FALSE_SENTENCE']
       and not cs({'type': 'evidence', 'id': 'x', 'note': 'the Second Corps is named by the report heading (anchor) and by the narrative of the report, not by the quoted sentence.'}))


def fp8b_tests():
    import kit_evidence_fp8b as Q
    import kit_evidence_rules as RU
    ok('FP8 lane B: the three rules are in the contract and the rule codes, at the level of FP8B_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP8B_WARNING_CODES else 'error') for c in Q.CODES))

    def cs(o):
        return sorted({c for c, _m in Q.line_findings(o)})
    ok('FP8B_STOCK_COLUMN_ORDER: the stock sentence of the cavalry table is a hit, its rewritten form is not',
       cs({'type': 'evidence', 'id': 'x', 'note': 'The OCR of this page misprints some names and the order of its two columns; the scan was read for each line.'}) == ['FP8B_STOCK_COLUMN_ORDER']
       and not cs({'type': 'evidence', 'id': 'x', 'note': 'The OCR of this page misprints some names; the scan was read for each line.'}))
    row = {'type': 'evidence', 'id': 'cs-heth:9000', 'report_id': 'OR27-2-R424', 'quote': '47th Virginia, Col. Robert M. Mayo,', 'note': 'The organization table prints the units.'}
    ok('FP8B_ORGROW_END_COMMA: an exact table quote ending on a comma is a hit, a cut quote, a note naming the comma and a corrected quote are not',
       cs(row) == ['FP8B_ORGROW_END_COMMA'] and not cs(dict(row, quote='47th Virginia, Col. Robert M. Mayo')) and not cs(dict(row, note='The page prints a full stop where the layer prints a comma.'))
       and not cs(dict(row, quote_mode='ocr_corrected')))
    g = {'type': 'evidence', 'id': 'cs-cav:9000', 'field': 'guns', 'tier': 'documented', 'value': {'state': 'engaged'}, 'quote': "Hart's battery a section of 12-pounder howitzer", 'anchor': [{'text': 'with seven Napoleons, one'}]}
    ok('FP8B_ENGAGED_NOT_CARRIED: a documented engaged guns line whose quote and anchors say nothing of fire is a hit, an anchor that says it, tier inferred and state present are not',
       cs(g) == ['FP8B_ENGAGED_NOT_CARRIED'] and not cs(dict(g, anchor=[{'text': "Hart's batteries engaged their right battery"}])) and not cs(dict(g, tier='inferred')) and not cs(dict(g, value={'state': 'present'})))


def fp8a_tests():
    import kit_evidence_fp8a as Q
    import kit_evidence_rules as RU
    ok('FP8 lane A: the four rules are in the contract and the rule codes, at the level of FP8A_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP8A_WARNING_CODES else 'error') for c in Q.CODES))

    def cs(o):
        return sorted({c for c, _m in Q.line_findings(o)})
    ok('FP8A_FALSE_SENTENCE: the Black Hats of the 24th Michigan given to another regiment is a hit, the 24th Michigan itself and the corrected sentence are not',
       cs({'type': 'evidence', 'id': 'x', 'unit_id': 'us-1c-1d-meredith-6wi', 'note': "The same book prints (p. 142) that the regiment was furnished with the 'Black Hats' 'peculiar to the Iron Brigade'."}) == ['FP8A_FALSE_SENTENCE']
       and not cs({'type': 'evidence', 'id': 'x', 'unit_id': 'us-1c-1d-meredith-24mi', 'note': "The same book prints (p. 142) that the regiment was furnished with the 'Black Hats' 'peculiar to the Iron Brigade'."})
       and not cs({'type': 'evidence', 'id': 'x', 'unit_id': 'us-1c-1d-meredith-6wi', 'note': "The same book prints (p. 142), in its narrative of the Twenty-fourth Michigan, that that regiment was furnished with the 'Black Hats'."}))
    ok('FP8A_LAYER_WORD_SILENT: a quote with the layer word is a hit unless a text of the line names it',
       cs({'type': 'evidence', 'id': 'x', 'quote': "My loss diiring the two and a half hours' fighting was 7 men wounded", 'note': 'Ames for 2 July.'}) == ['FP8A_LAYER_WORD_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': "My loss diiring the two and a half hours' fighting was 7 men wounded", 'note': "The text layer prints 'diiring' for 'during'."}))
    ok('FP8A_BRACKET_MISPRINT_SILENT: an opening bracket with no closing bracket within 50 characters is a hit unless the line speaks of a bracket',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'Lieutenant [Samuel M.] Morgan, acting assistant adjutant-general ; Lieutenant [Frederick M. j Hallock, aide-de-camp, and Lieutenants Bratton and Mead', 'note': 'x.'}) == ['FP8A_BRACKET_MISPRINT_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'Lieutenant [Samuel M.] Morgan, acting assistant adjutant-general ; Lieutenant [Frederick M. j Hallock, aide-de-camp, and Lieutenants Bratton and Mead', 'note': "The layer prints the letter 'j' for the closing bracket."}))
    ok('FP8A_ENGAGED_UNSUPPORTED: state engaged at documented with no engagement word in the quote and the anchors is a hit; an anchor that says engagement is not',
       cs({'type': 'evidence', 'id': 'x', 'tier': 'documented', 'basis': 'report_text', 'value': {'state': 'engaged'}, 'quote': "one section of 12-pounder Napoleons (K, Fifth U. S. Artillery)", 'anchor': [{'text': 'On the morning of the 2d, the batteries moved.'}]}) == ['FP8A_ENGAGED_UNSUPPORTED']
       and not cs({'type': 'evidence', 'id': 'x', 'tier': 'documented', 'basis': 'report_text', 'value': {'state': 'engaged'}, 'quote': "one section of 12-pounder Napoleons", 'anchor': [{'text': 'In this engagement, or artillery duel, Lieutenant Geary had 1 killed'}]})
       and not cs({'type': 'evidence', 'id': 'x', 'tier': 'inferred', 'basis': 'report_text', 'value': {'state': 'engaged'}, 'quote': "one section of 12-pounder Napoleons"}))


def fp8r3_tests():
    import kit_evidence_fp8r3 as Q
    import kit_evidence_rules as RU
    ok('FP8 residual lane R3: the five rules are in the contract and the rule codes, at the level of FP8R3_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP8R3_WARNING_CODES else 'error') for c in Q.CODES))

    def cs(o):
        return sorted({c for c, _m in Q.line_findings(o)})
    ok('FP8R3_LAYER_WORD_SILENT: a quote with the layer word is a hit unless a text of the line names it',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'the effective strength of the Ninetieth Pennsylvania at the battle of Gettys burg was 21 officers', 'note': 'Adjutant General, 22 June 1888.'}) == ['FP8R3_LAYER_WORD_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'the effective strength of the Ninetieth Pennsylvania at the battle of Gettys burg was 21 officers', 'note': "The text layer splits 'Gettys burg' where the page prints 'Gettys-' / 'burg'."}))
    ok('FP8R3_HYPHEN_SPACE_SILENT: a space before a hyphen inside a word is a hit unless the line names the spacing',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'the fire of the Sixty -ninth Pennsylvania Volunteers', 'note': 'Webb.'}) == ['FP8R3_HYPHEN_SPACE_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'the fire of the Sixty -ninth Pennsylvania Volunteers', 'note': 'The text layer prints "Sixty -ninth" with a space before the hyphen.'}))
    ok('FP8R3_GLYPH_SILENT: a bullet between words is a hit unless the line speaks of the mark',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'They went in with \u2022 348 men and 27 officers', 'note': 'Fox.'}) == ['FP8R3_GLYPH_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'They went in with \u2022 348 men and 27 officers', 'note': 'The text layer prints a bullet after with (a speck on the page).'}))
    ok('FP8R3_BRACKET_SPACE_SILENT: a space before a closing bracket is a hit unless the line speaks of the closing bracket',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'Captain [A. ] Hupp\'s battery (Lieutenant [C. B. ] Griffin commanding)', 'note': 'Dance.'}) == ['FP8R3_BRACKET_SPACE_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'Captain [A. ] Hupp\'s battery', 'note': 'The text layer prints a space before the closing bracket of "[A. ]".'}))
    ok('FP8R3_MARK_SPACING_SILENT: a space before a comma or a doubled full stop is a hit unless the line speaks of the comma or the full stops; an image_row quote is not read',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'Pee Dee (South Carolina) Artillery , Lieut. William E. Zimmerman.', 'note': 'The table prints the unit.'}) == ['FP8R3_MARK_SPACING_SILENT']
       and cs({'type': 'evidence', 'id': 'x', 'quote': 'Here Lieut. Col. David M.. Jones was severely wounded', 'note': 'x.'}) == ['FP8R3_MARK_SPACING_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'Pee Dee (South Carolina) Artillery , Lieut. William E. Zimmerman.', 'note': 'The layer prints a space before the comma.'})
       and not cs({'type': 'evidence', 'id': 'x', 'quote_mode': 'image_row', 'quote': '23d Massachusetts ,', 'note': 'x.'}))
    ok('FP8R3_DASH_FORM_SILENT: a spaced hyphen for a dash is a hit unless the line speaks of the dash or the hyphen',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'July 16. - Moved to near Berlin, Md.', 'note': 'Report of 15 August.'}) == ['FP8R3_DASH_FORM_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'July 16. - Moved to near Berlin, Md.', 'note': 'The quote writes the dash as a spaced hyphen.'})
       and not cs({'type': 'evidence', 'id': 'x', 'quote_mode': 'image_row', 'quote': 'Total - 4', 'note': 'x.'}))
    cap = {'type': 'evidence', 'id': 'x', 'tier': 'documented', 'basis': 'report_text', 'quote': "Captain [E. A.] Marye's section of rifled guns was run forward", 'note': 'Brunson.'}
    ok('FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED: a documented line that names the section by its captain only is a hit; tier inferred, a designation in the quote or an anchor, and a table row are not',
       cs(cap) == ['FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED'] and not cs(dict(cap, tier='inferred'))
       and not cs(dict(cap, anchor=[{'text': 'the Fredericksburg (Virginia) Artillery'}])) and not cs(dict(cap, basis='organization_table')))


def fp9_tests():
    import kit_evidence_fp9 as Q
    import kit_evidence_rules as RU
    ok('FP9 fix lane: the twelve rules are in the contract and the rule codes, at the level of FP9_WARNING_CODES',
       len(Q.CODES) == 12 and all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP9_WARNING_CODES else 'error') for c in Q.CODES))

    def cs(o):
        return sorted({c for c, _m in Q.line_findings(o)})
    ok('FP9_SAME_WORDS_CLAIM: a note that says another letter gives the same words is a hit; a note that says what each prints is not',
       cs({'type': 'evidence', 'id': 'x', 'note': 'a letter quoted for Battery F (the letter for Battery C gives the same figure in the same words).'}) == ['FP9_SAME_WORDS_CLAIM']
       and not cs({'type': 'evidence', 'id': 'x', 'note': 'the letter for Battery C gives the same figure, printed 5 officers in numerals.'}))
    tb = {'type': 'evidence', 'id': 'x', 'field': 'strength', 'basis': 'present_for_duty', 'value': {'men': 'officers_and_men', 'low': 10292}, 'quote': 'Cavalry 9,536 756 10,292', 'note': 'Same line of the table: total 10,292.'}
    ok('FP9_BASIS_TABLE_TOTAL: the sum of the two figures before it in a bare row at basis present_for_duty is a hit; basis effective_total and a quote that speaks of present for duty are not',
       cs(tb) == ['FP9_BASIS_TABLE_TOTAL'] and not cs(dict(tb, basis='effective_total')) and not cs(dict(tb, quote='present for duty 9,536 756 10,292')))
    pl = {'type': 'evidence', 'id': 'x', 'field': 'roster', 'basis': 'state_volume', 'as_of': '1862-09-02', 'value': {'place': 'First Brigade, Second Division, Second Army Corps (attached to the 1st Minnesota)'}, 'quote': 'x', 'note': 'History.'}
    ok('FP9_PLACE_OTHER_DATE: a numbered place on a line of 1862 is a hit unless the note calls it a grouping of another date; a line of 1863 and a table row are not',
       cs(pl) == ['FP9_PLACE_OTHER_DATE'] and not cs(dict(pl, note='The place is the grouping of the table of 1863.')) and not cs(dict(pl, as_of='1863-07-02')) and not cs(dict(pl, basis='organization_table')))
    ok('FP9_APOSTROPHE_SILENT: a lost apostrophe is a hit unless a text of the line names the apostrophe',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'HETH S DIVISION. Maj. Gen. Henry Heth.', 'note': 'Table.'}) == ['FP9_APOSTROPHE_SILENT']
       and cs({'type': 'evidence', 'id': 'x', 'quote': "Manly 's (North Carolina) battery", 'note': 'Addenda.'}) == ['FP9_APOSTROPHE_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'HETH S DIVISION.', 'note': 'The layer prints no apostrophe.'}))
    ok('FP9_ORGROW_COLON_SILENT: a colon between two names of one row is a hit unless the line names the colon; a unit label before a colon is not',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'Col. Strong Vincent: Col. James C. Rice.', 'note': 'Table.'}) == ['FP9_ORGROW_COLON_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'Col. Strong Vincent: Col. James C. Rice.', 'note': 'The layer prints a colon after Vincent.'})
       and not cs({'type': 'evidence', 'id': 'x', 'quote': '75th Ohio: Col. Andrew L. Harris.', 'note': 'Table.'}))
    ok('FP9_STRAY_QUOTEMARK_SILENT: a quotation mark between two names or a double apostrophe inside a sentence is a hit unless the line names the mark',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'Col. David J. Nevin. " Lieut. Col. Theodore B. Hamilton.', 'note': 'Table.'}) == ['FP9_STRAY_QUOTEMARK_SILENT']
       and cs({'type': 'evidence', 'id': 'x', 'quote': "and some were'' armed with a carbine", 'note': 'Crowninshield.'}) == ['FP9_STRAY_QUOTEMARK_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': "and some were'' armed with a carbine", 'note': 'The layer prints two apostrophes after were.'}))
    ok('FP9_OCR_TOKEN_SILENT: a layer word that is no word of the page is a hit unless the line names it',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'were each presented with a stand oi colors.', 'note': 'Parker.'}) == ['FP9_OCR_TOKEN_SILENT']
       and cs({'type': 'evidence', 'id': 'x', 'quote': 'also reported to me about twilight ot the same day.', 'note': 'Doubleday.'}) == ['FP9_OCR_TOKEN_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'were each presented with a stand oi colors.', 'note': "The layer prints 'oi' for 'of'."}))
    ok('FP9_HYPHEN_FOR_DOT_SILENT: a hyphen and a space after a function word before a capital is a hit unless the line names the hyphen',
       cs({'type': 'evidence', 'id': 'x', 'quote': 'Lieutenants Ruth and- Funk were all wounded.', 'note': 'Biddle.'}) == ['FP9_HYPHEN_FOR_DOT_SILENT']
       and not cs({'type': 'evidence', 'id': 'x', 'quote': 'Lieutenants Ruth and- Funk were all wounded.', 'note': 'The layer prints a hyphen where the page prints a raised dot.'}))
    fl = {'type': 'evidence', 'id': 'x', 'field': 'dress', 'kit_field': 'flag_or_instrument', 'quote': 'Sergt. McDermott, color-bearer, was wounded, the shot shivering the flag-staff', 'value': {'items': [{'printed': 'the color-bearer wounded', 'share': 'all'}]}}
    ok('FP9_SHARE_FLAG_UNPRINTED: share all on a flag item with no word of quantity in the quote is a hit; null and a printed quantity word are not',
       cs(fl) == ['FP9_SHARE_FLAG_UNPRINTED'] and not cs(dict(fl, value={'items': [{'printed': 'x', 'share': None}]})) and not cs(dict(fl, quote='all the colors of the regiment were lost')))
    gc = {'type': 'evidence', 'id': 'x', 'unit_id': 'us-2c', 'tier': 'documented', 'basis': 'estimate_in_report', 'quote': 'The strength of the corps in the action was about 10,000 officers and men.', 'anchor': [{'text': 'Brig. Gen. John Gibbon, commanding Second Division,', 'offset': 1}]}
    ok('FP9_GENERIC_CORPS_DOCUMENTED: a documented line of a corps whose quote says the corps and no designation is printed is a hit; tier inferred, a designation in an anchor and a battery are not',
       cs(gc) == ['FP9_GENERIC_CORPS_DOCUMENTED'] and not cs(dict(gc, tier='inferred')) and not cs(dict(gc, anchor=[{'text': 'commanding Second Army Corps.', 'offset': 1}])) and not cs(dict(gc, unit_id='us-11c-art-4usg')))
    ok('FP9_TIER_REASON_SCAN: the sentence that a name read from the scan makes the line inferred is a hit',
       cs({'type': 'evidence', 'id': 'x', 'note': 'The text layer prints Williaui; the scan reads William, so the name is read from the scan and the line is inferred.'}) == ['FP9_TIER_REASON_SCAN']
       and not cs({'type': 'evidence', 'id': 'x', 'note': 'The quote does not name the regiment, so the line is inferred.'}))
    lo = {'type': 'evidence', 'id': 'x', 'source_id': 'ORSER3-v2', 'note': 'Official Records, Series III, General Orders No. 126.'}
    ok('FP9_LAYER_ONLY_PAGE_UNSTATED: a line of a volume with no page model that names no page and has no printed_page is a hit; a page in the note or the field is not',
       cs(lo) == ['FP9_LAYER_ONLY_PAGE_UNSTATED'] and not cs(dict(lo, note=lo['note'] + ' Page p. 519.')) and not cs(dict(lo, printed_page=519)))


def fp7ba_tests():
    import kit_evidence_fp7ba as Q
    import kit_evidence_rules as RU
    ok('FP7b lane A: the three rules are in the contract and the rule codes; the two that still have hits in other groups are warnings, the false-sentence rule is an error',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP7BA_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-12c:9000', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(src=None, start=None, end=None, **kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw), src, start, end)})
    class S:
        raw = "Captain Latham\u2019s battery.\u2014Has present two Napoleons"
    ok('FP7BA_LAYER_DASH_HYPHEN: a note that says the layer prints a hyphen where the layer prints an em dash is a hit; a layer hyphen or a note without the claim is not',
       cs(S, 0, len(S.raw), note='the held text prints a hyphen there') == ['FP7BA_LAYER_DASH_HYPHEN'] and not cs(S, 0, len(S.raw), note='the held text prints the same dash')
       and not cs(None, None, None, note='the held text prints a hyphen there'))
    ok('FP7BA_ONLY_HEADING_FIRST_SENTENCE: a note that says only the heading names the regiment while an anchor is the first sentence naming it is a hit; a heading-only anchor is not',
       cs(note='the unit is named only by the report heading', anchor=[{'text': 'by this regiment (Twenty-ninth Ohio Volunteer Infantry) in', 'offset': 1}]) == ['FP7BA_ONLY_HEADING_FIRST_SENTENCE']
       and not cs(note='the unit is named only by the report heading', anchor=[{'text': 'Report of Capt. Wilbur F. Stevens, Twenty-ninth Ohio Infantry.', 'offset': 1}]))
    ok('FP7BA_FALSE_SENTENCE: a rewritten false sentence is a hit, its true rewrite is not',
       cs(note='the history names no later change of dress.') == ['FP7BA_FALSE_SENTENCE'] and not cs(note='the history prints on p. 9 that the hats reached the regiment')
       and cs(value={'note': "on the brigade's left some 30 rods in advance"}) == ['FP7BA_FALSE_SENTENCE'])


def fp2d1_tests():
    import kit_evidence_fp2d1 as Q
    import kit_evidence_rules as RU
    ok('FP5 lane D1: the five rules are in the contract and the rule codes, at the level of FP5D1_WARNING_CODES',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP5D1_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-cav:9000', 'source_id': 'OR27-1', 'printed_page': 185, 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP5D1_CHECK_SUM_FALSE: an addition that does not match the cell or the stated result is a hit, a partial sum and a right sum are not',
       cs(checks=['1+1+1+0 killed officers'], value={'killed': {'officers': 1}}) == ['FP5D1_CHECK_SUM_FALSE'] and not cs(checks=['0+0+1+0 = 1 killed officers'], value={'killed': {'officers': 1}})
       and cs(checks=['99 = 7+20+32+41']) == ['FP5D1_CHECK_SUM_FALSE'] and not cs(note='1 of the Staff row + 133 + 28 + 19 + 19 = 200'))
    org = dict(basis='organization_table', quote='39th New York (four companies), Maj. Hugo Hildebrandt.')
    ok('FP5D1_ROLE_BATTALION_UNPRINTED: a battalion role on a quote that prints companies is a hit, a printed battalion is not',
       cs(value={'role': 'major commanding the battalion'}, **org) == ['FP5D1_ROLE_BATTALION_UNPRINTED'] and not cs(value={'role': 'major commanding the regiment (four companies)'}, **org)
       and not cs(value={'role': 'major commanding the battalion'}, basis='organization_table', quote='10th New York (battailion), Maj. George F. Hopper.'))
    ok('FP5D1_FALSE_SENTENCE: the sentence about the Reserve batteries on the morning of 2 July is a hit',
       cs(note='Hunt describes the batteries of the Artillery Reserve sent to the Eleventh Corps on the morning of 2 July.') == ['FP5D1_FALSE_SENTENCE'] and not cs(note='the report prints no hour for the placing of these batteries'))


def fp2z_tests():
    import kit_evidence_fp2z as Q
    import kit_evidence_rules as RU
    ok('FP3 lane Z: the eight rules are in the contract and the rule codes at error level',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2Z_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-cav:0900', 'source_id': 'us-cav:0001', 'printed_page': 296, 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2Z_DEDICATION_READ / FP2Z_EMPTY_QUOTED_WAIVER / FP2Z_FALSE_SENTENCE fire on their sentence only',
       cs(note='the sketch read at the monument dedication') == ['FP2Z_DEDICATION_READ'] and not cs(note='the Historical Sketch printed in the dedication section')
       and cs(waive_numbers="the printed figure is the bound ('')") == ['FP2Z_EMPTY_QUOTED_WAIVER'] and not cs(waive_numbers="the printed figure is the bound ('less than 900 muskets')")
       and cs(note='a regimental history, twelve years after the war') == ['FP2Z_FALSE_SENTENCE'] and not cs(note='a regimental history, ten years after the war and twelve after the battle'))
    ok('FP2Z_NOTE_QUOTE_PRINTS_KILLED: the claim without the word in the quote is a hit, with the word or with the denial it is not',
       cs(note='the quote prints a corporal and a private killed') == ['FP2Z_NOTE_QUOTE_PRINTS_KILLED'] and not cs(note='the quote prints a corporal and a private killed', quote='2 men killed')
       and not cs(note="the quote prints 'total loss' and no kinds, so killed is read"))
    ok('FP2Z_BADGE_ASOF_START: a Toombs line that opens on 1 June is a hit, on 5 June it is not',
       cs(source_id='NJ-TOOMBS-1888', as_of='1863-06-01/1863-07-31') == ['FP2Z_BADGE_ASOF_START'] and not cs(source_id='NJ-TOOMBS-1888', as_of='1863-06-05/1863-07-31'))
    tot = dict(report_id='OR27-1-R013', printed_page=185, value={'label_read': 'Total First Division', 'scope': 'division'})
    ok('FP2Z_TOTAL_FAIRFIELD_CAVEAT: a total row without the Fairfield footnote is a hit, with it in note and scope it is not',
       cs(**tot) == ['FP2Z_TOTAL_FAIRFIELD_CAVEAT'] and not cs(note='Fairfield, Pa.', **dict(tot, value={'label_read': 'Total First Division', 'scope': 'division (includes Fairfield)'})))
    ok('FP2Z_NAME_LETTER_QUOTE: the layer II. for the H. of the stated name is a hit, a corrected quote is not',
       cs(field='commander', basis='organization_table', quote='Col. Frederick II. Collier.', value={'name': 'Frederick H. Collier'}) == ['FP2Z_NAME_LETTER_QUOTE']
       and not cs(field='commander', basis='organization_table', quote='Col. Frederick H. Collier.', quote_mode='ocr_corrected', value={'name': 'Frederick H. Collier'}))
    ok('FP2Z_PAGE_NULL_SCAN_HELD: a null page on a line of a held source is a hit, on another source it is not',
       cs(printed_page=None) == ['FP2Z_PAGE_NULL_SCAN_HELD'] and not cs(printed_page=None, source_id='us-cav:0007'))

def fp2c5_tests():
    import kit_evidence_fp2c5 as Q
    import kit_evidence_rules as RU
    ok('FP4 lane C5: the three rules are in the contract and the rule codes; the one that still has hits in other groups is a warning, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2C5_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-pender:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}, 'printed_page': 5}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2C5_PAGE_NULL_SCAN_HELD: a null page on a line of a held (group, source) pair is a hit, on another source or with a page it is not',
       cs(source_id='cs-pender:0007', printed_page=None) == ['FP2C5_PAGE_NULL_SCAN_HELD'] and not cs(source_id='cs-pender:0007', printed_page=233) and not cs(source_id='cs-pender:0001', printed_page=None))
    ok('FP2C5_QUOTE_DAMAGED_WORD_SILENT: an exact quote that keeps the layer word is a hit unless the note names it; image_read or a corrected mode is no hit',
       cs(quote='our battle-flag is marked Avith 87 holes') == ['FP2C5_QUOTE_DAMAGED_WORD_SILENT'] and not cs(quote='our battle-flag is marked Avith 87 holes', note="The text layer prints 'Avith' for 'with'.")
       and not cs(quote='marked with 87 holes', quote_mode='ocr_corrected') and not cs(quote='Field return commanded by Ool. J. M. Williams', quote_mode='image_row'))
    ok('FP2C5_FALSE_SENTENCE: a rewritten false sentence is a hit, its true rewrite is not',
       cs(note="the chapter counts the days of the battle ('On the 3d'), so the second day is 2 July") == ['FP2C5_FALSE_SENTENCE'] and cs(waive_rules={'ASOF_ENDPOINT': "'at early dawn of the 15th' stands 12,100 characters before the quote"}) == ['FP2C5_FALSE_SENTENCE']
       and not cs(note="the chapter's ordinals are not a calendar count; 2 July is read from Lang's letter"))
def fp2d2_tests():
    import kit_evidence_fp2d2 as Q
    import kit_evidence_rules as RU
    ok('FP5 lane D2: the four rules are in the contract and the rule codes, all at error',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2D2_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-2c-1d:0900', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}, 'printed_page': 5, 'field': 'strength'}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2D2_FALSE_SENTENCE: a rewritten false sentence is a hit, its true rewrite is not',
       cs(note="so the heading's 1 July holds no service of this man.") == ['FP2D2_FALSE_SENTENCE'] and cs(waive_rules={'TIER_UNIT_NAME': 'the heading of the block of the Third Brigade of the Second Division as the OCR prints it'}) == ['FP2D2_FALSE_SENTENCE']
       and not cs(note="so no service of this man on 1 July is claimed: the span is the roster heading's.") and cs(offset=1693878, note='next names July 3 about 7,000 characters after the quote') == ['FP2D2_FALSE_SENTENCE']
       and not cs(offset=1691811, note='next names July 3 about 7,000 characters after the quote'))
    ok('FP2D2_QUOTE_LAYER_WORD_SILENT: an exact quote that keeps the layer word is a hit unless a note names it; a corrected mode is no hit',
       cs(quote='1st Maryland, Potomac Home hrigade. Col. William P. Maulsby.') == ['FP2D2_QUOTE_LAYER_WORD_SILENT'] and not cs(quote='Potomac Home hrigade.', note="The text layer prints 'hrigade' for 'Brigade'.")
       and not cs(quote='Potomac Home hrigade.', quote_mode='ocr_corrected'))
    ok('FP2D2_AGGREGATE_CELL_BLOT: a stored reading of a blot cell of the July 31 abstract is a hit, a null cell is not',
       cs(as_of='1863-07-31', value={'label_read': 'Sixth Army Corps (Sedgwick)', 'row_columns': ['present_for_duty_officers', 'present_for_duty_men', 'aggregate_present'], 'row': [867, 12833, 15513]}) == ['FP2D2_AGGREGATE_CELL_BLOT']
       and not cs(as_of='1863-07-31', value={'label_read': 'Sixth Army Corps (Sedgwick)', 'row_columns': ['present_for_duty_officers', 'present_for_duty_men', 'aggregate_present'], 'row': [867, 12833, None]})
       and not cs(as_of='1863-07-31', value={'label_read': 'Third Army Corps (French)', 'row_columns': ['aggregate_present'], 'row': [15129]}))
    ok('FP2D2_ROSTER_ROW_DAY_UNNAMED: a wounded or captured row of the roster of the 140th Pennsylvania whose note names no company roster is a hit',
       cs(field='officer', source_id='us-2c-1d:0272', value={'event': 'wounded'}) == ['FP2D2_ROSTER_ROW_DAY_UNNAMED']
       and not cs(field='officer', source_id='us-2c-1d:0272', value={'event': 'wounded'}, note="Stewart's Roster of Company A (p. 458) prints 'Wounded July 2, 1863' in his row")
       and not cs(field='officer', source_id='us-2c-1d:0272', value={'event': None}))
def fp2e2_tests():
    import kit_evidence_fp2e2 as Q
    import kit_evidence_rules as RU
    ok('FP6 lane E2: the two rules are in the contract and the rule codes, all at error',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2E2_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-2c-1d:0900', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}, 'printed_page': 5, 'field': 'strength'}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2E2_FALSE_SENTENCE: a rewritten false sentence is a hit, its true rewrite is not',
       cs(note="the days of the engagement of the regiment's brigade (Cooper's report of the brigade, OR27-1 p. 579, covers 2 and 3 July)") == ['FP2E2_FALSE_SENTENCE']
       and cs(checks=['the aggregate-present column adds to 100,202 against the printed 100,152 on the figures as read']) == ['FP2E2_FALSE_SENTENCE']
       and cs(note="it stands in Chapter XLIV, headed 'THE THIRD DAY'S BATTLE' (the anchor), after the cannonade") == ['FP2E2_FALSE_SENTENCE']
       and cs(offset=1693061, note='the sentence lies inside the narrative of 2 July') == ['FP2E2_FALSE_SENTENCE'] and not cs(offset=1691811, note='the sentence lies inside the narrative of 2 July')
       and not cs(note="it stands in Chapter XLV, headed 'THE FIRST MINNESOTA ON THE THIRD DAY' (the anchor)")
       and not cs(note="the heading of Maj. Frederick Cooper's report of the regiment prints them (OR27-1-R178 p. 578)"))
    ok('FP2E2_QUOTE_LAYER_WORD_SILENT: an exact or image_row quote that keeps the layer word is a hit unless a note names it; a corrected mode is no hit',
       cs(quote='Second Army Cforps (Hays)', quote_mode='image_row') == ['FP2E2_QUOTE_LAYER_WORD_SILENT'] and cs(quote='29th Pennsylvania, Col. William Rickards, .jr.') == ['FP2E2_QUOTE_LAYER_WORD_SILENT']
       and not cs(quote='Second Army Cforps (Hays)', quote_mode='image_row', note="The text layer prints 'Cforps' for 'Corps' in the quote.")
       and not cs(quote='First Brigade. Col. John B. McIntosh. Mrst', quote_mode='ocr_corrected') and not cs(quote='Mrstly', note='x'))
def fp2c2_tests():
    import kit_evidence_fp2c2 as Q
    import kit_evidence_rules as RU
    ok('FP4 lane C2: the four rules are in the contract and the rule codes; two stand at warning while other lanes hold hits, the page and false-sentence rules at error',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2C2_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-2c-2d3d:0900', 'source_id': 'MN-1ST-1916', 'printed_page': 346, 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2C2_OCR_NO_IMAGE_READ: a corrected officer quote of the casualty list without the scan reading is a hit, with it or on another report it is not',
       cs(report_id='OR27-1-R013', field='officer', quote_mode='ocr_corrected') == ['FP2C2_OCR_NO_IMAGE_READ']
       and not cs(report_id='OR27-1-R013', field='officer', quote_mode='ocr_corrected', image_read={'pdf_page': 212}) and not cs(report_id='OR27-1-R009', field='officer', quote_mode='ocr_corrected'))
    ok('FP2C2_PAGE_NULL_HELD: a null page on a line of a held source of the two groups is a hit, a page or another source is not',
       cs(printed_page=None) == ['FP2C2_PAGE_NULL_HELD'] and not cs(printed_page=346) and not cs(printed_page=None, source_id='us-2c-2d3d:0001'))
    ok('FP2C2_LAYER_LETTER_SILENT: a quote that keeps the layer Begiment is a hit unless a note names it',
       cs(printed_page=1, quote='Commanding Begiment.') == ['FP2C2_LAYER_LETTER_SILENT'] and not cs(printed_page=1, quote='Commanding Begiment.', note="the layer prints 'Begiment' where the scan prints 'Regiment'")
       and not cs(printed_page=1, quote='the first of July 1 was placed', note='x'))
    ok('FP2C2_FALSE_SENTENCE: the double-dagger template and the unprinted evening are hits, their rewrites are not',
       cs(printed_page=1, note='a dagger wounded, a double dagger captured, ** killed in a subsequent battle (the key is printed under each page; x)') == ['FP2C2_FALSE_SENTENCE']
       and cs(printed_page=1, note="commencing fire in the evening of 2 July") == ['FP2C2_FALSE_SENTENCE']
       and not cs(printed_page=1, note="the key printed under p. 141 reads '*Killed at Gettysburg.' and halting after about 5 o'clock on 2 July"))

def fp2aa_tests():
    import kit_evidence_fp2aa as Q
    import kit_evidence_rules as RU
    ok('FP3 lane AA: the five rules are in the contract and the rule codes; the two that still have hits in other groups are warnings, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2AA_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-pender:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2AA_FALSE_SENTENCE fires on a rewritten false sentence (note, value statement) and not on its true rewrite',
       cs(note='the OCR prints guns where the history of the 33rd North Carolina quotes the same sentence with men') == ['FP2AA_FALSE_SENTENCE']
       and cs(value={'statement': "the regiment's color-bearers were shot down at the works in the charge"}) == ['FP2AA_FALSE_SENTENCE']
       and cs(note='The only statement of the bayonets of this regiment in the held texts is Tate') == ['FP2AA_FALSE_SENTENCE']
       and not cs(note="The Official Records print '800 guns'; Clark vol. 2 quotes the sentence with 'men'") and not cs(value={'statement': 'the regiment lost 3 color-bearers in the charge, the last at the works'}))
    ok('FP2AA_DESIGNATION_ORDINAL: a designation without the ordinal that the detail prints for the same name elsewhere is a hit',
       cs(field='roster', value={'designation': 'Richmond (Virginia) Howitzers', 'detail': 'Two batteries: Richmond (Virginia) Howitzers, Capt. A, and 3d Richmond (Virginia) Howitzers, Capt. B'}) == ['FP2AA_DESIGNATION_ORDINAL']
       and not cs(field='roster', value={'designation': '2d Richmond (Virginia) Howitzers', 'detail': 'Two batteries: 2d Richmond (Virginia) Howitzers, Capt. A, and 3d Richmond (Virginia) Howitzers, Capt. B'}))
    ok('FP2AA_ANDREWS_LIST_DAY: a one-day line of the casualty list of R505 without a basis is a hit, with one it is not',
       cs(report_id='OR27-2-R505', printed_page=544, as_of='1863-07-02') == ['FP2AA_ANDREWS_LIST_DAY']
       and not cs(report_id='OR27-2-R505', printed_page=544, as_of='1863-07-02', as_of_basis=[{'day': '1863-07-02'}]) and not cs(report_id='OR27-2-R505', printed_page=543, as_of='1863-07-02'))
    ok('FP2AA_FIGURE_DROPPED: the second figure of the sentence outside the value is a hit, inside the value note it is not',
       cs(field='strength', quote='took into this battle 1,932 men and came out with 613 fit for duty', value={'low': 1932, 'high': 1932}) == ['FP2AA_FIGURE_DROPPED']
       and not cs(field='strength', quote='took into this battle 1,932 men and came out with 613 fit for duty', value={'low': 1932, 'high': 1932, 'note': "came out with 613"}))
    ok('FP2AA_ROW_ORDINAL_UNDISCLOSED: a quote ordinal other than the label ordinal and named by the note is no hit, silent it is',
       cs(quote_mode='image_row', quote='34th Georgia', value={'label_read': '24th Georgia'}) == ['FP2AA_ROW_ORDINAL_UNDISCLOSED']
       and not cs(quote_mode='image_row', quote='34th Georgia', note='the OCR prints 34th; the scan reads 24th', value={'label_read': '24th Georgia'})
       and not cs(quote_mode='image_row', quote='24th Georgia', value={'label_read': '24th Georgia'}))


def fp2d3_tests():
    import kit_evidence_fp2d3 as Q
    import kit_evidence_rules as RU
    ok('FP5 lane D3: the six rules are in the contract and the rule codes; FP2D3_TOTAL_LABEL_PRINTED is a warning (a hit in another lane\'s group), the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2D3_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-pender:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2D3_NOTE_GENERIC_OCR fires on the bare template note of a corrected quote without image_read, not on a note that names the words, nor with image_read',
       cs(quote_mode='ocr_corrected', note='The OCR of this page is corrected from the scan.') == ['FP2D3_NOTE_GENERIC_OCR']
       and not cs(quote_mode='ocr_corrected', note='The text layer prints "WUliam" for "William".')
       and not cs(quote_mode='ocr_corrected', note='The OCR of this page is corrected from the scan.', image_read={}))
    ok('FP2D3_ORG31_RANGE: the organization table of 31 July runs to p. 1065',
       cs(note='printed in OR27-3 (Correspondence, pp. 1058-1063), headed') == ['FP2D3_ORG31_RANGE'] and not cs(note='printed in OR27-3 (Correspondence, pp. 1058-1065), headed'))
    ok('FP2D3_WAIVER_YOUNG_RANK: Colonel Young in a line of the report R551 is a hit, Captain Young is not',
       cs(report_id='OR27-2-R551', waive_rules={'ASOF_SRC_DAY': "Colonel Young's letter is headed"}) == ['FP2D3_WAIVER_YOUNG_RANK']
       and not cs(report_id='OR27-2-R551', waive_rules={'ASOF_SRC_DAY': "Captain Young's letter is headed"}) and not cs(note="McClellan on Colonel Young's charge"))
    ok('FP2D3_FALSE_SENTENCE fires on a rewritten false sentence (note, value note, waiver) and not on its true rewrite',
       cs(note='The period covers the fights at Brandy Station, Aldie, Middleburg and Upperville before the march into Pennsylvania as well as Gettysburg.') == ['FP2D3_FALSE_SENTENCE']
       and cs(waive_numbers='the printed brigade total (74 killed) is the figure supplied by the brigade, not the sum') == ['FP2D3_FALSE_SENTENCE']
       and not cs(note='The return prints the span June 9 to August 1, 1863, inclusive, and a footnote referring to the inclosure to Stuart\'s report.'))
    ok('FP2D3_HEADING_MISPRINT_SILENT: the layer\'s misprint of a heading as the quote needs the layer\'s reading in the note',
       cs(quote_mode='image_row', quote="Doles' Bngade.", note='the quote is the nearest printed label') == ['FP2D3_HEADING_MISPRINT_SILENT']
       and not cs(quote_mode='image_row', quote="Doles' Bngade.", note="the quote is the layer's reading (\"Doles' Bngade.\"; the scan prints \"Doles' Brigade.\")"))
    ok('FP2D3_TOTAL_LABEL_PRINTED: the layer\'s label Total with the row\'s figures against a note that says the label is lacking',
       Q.total_label_printed('Total \n\n33 \n\n217 \n\n455', 0, 'Total (Perry)', [33, 217, 455]) is not None
       and Q.total_label_printed('Posey Brigade \n\n33 \n\n217 \n\n455', 0, 'Total (Perry)', [33, 217, 455]) is None
       and Q.total_label_printed('Total \n\n7 \n\n9', 0, '10th Georgia', [7, 9]) is None)


def fp2e3_tests():
    import kit_evidence_fp2e3 as Q
    import kit_evidence_rules as RU
    ok('FP6 lane E3: the seven rules are in the contract and the rule codes; FP6E3_PRINTED_NOT_IN_QUOTE is a warning (two lines of other groups hold a hit), the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP6E3_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-x:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP6E3_CORPS_TOTAL_LABEL: the Total row of a corps is not explained by the lacking division labels; a division row is not read',
       cs(quote_mode='image_row', value={'label_read': 'Total Third Army Corps'}, note='The OCR of these pages lacks most division labels: the quote is a heading.') == ['FP6E3_CORPS_TOTAL_LABEL']
       and not cs(quote_mode='image_row', value={'label_read': "Anderson's division"}, note='The OCR of these pages lacks most division labels: the quote is a heading.'))
    ok('FP6E3_RANK_PRINTED_LT: Lt. Col. is a hit on a line of OR27-2, Lieut. Col. is not',
       cs(value={'rank_printed': 'Lt. Col.'}) == ['FP6E3_RANK_PRINTED_LT'] and not cs(value={'rank_printed': 'Lieut. Col.'}))
    ok('FP6E3_MISPRINT_QUOTE_SILENT: the layer\'s misprint kept in a quote needs the layer\'s reading in the note',
       cs(quote='abandon two rifled pieces behwiging to Captain') == ['FP6E3_MISPRINT_QUOTE_SILENT'] and not cs(quote='abandon two rifled pieces behwiging to Captain', note='the text layer prints "behwiging" for "belonging"'))
    ok('FP6E3_PRINTED_NOT_IN_QUOTE: a printed word that neither the quote nor an anchor prints is a hit',
       cs(field='guns', basis='report_text', quote='with six of my rifled pieces', value={'pieces': [{'printed': 'six of the battalion rifled pieces'}]}) == ['FP6E3_PRINTED_NOT_IN_QUOTE']
       and not cs(field='guns', basis='report_text', quote='with six of my rifled pieces', value={'pieces': [{'printed': 'six of my rifled pieces'}]}))
    ok('FP6E3_FALSE_SENTENCE fires on a rewritten false sentence and not on its true rewrite',
       cs(note="the OCR prints howitzer>s") == ['FP6E3_FALSE_SENTENCE'] and not cs(note="the text layer breaks the word at the line end ('howitz-' and 'ers')"))
    ok('FP6E3_TOTAL_LABEL_IN_BLOCK: the label Total in the block of the brigade against a note that says the label is lacking; a quote that is another brigade\'s heading is not read',
       Q.total_in_block('Mahone\'s Brigade. 6th Virginia 3 12 Total 7 1 60 Wright\'s Brigade.', 0, "Mahone's Brigade.", 'Total (Mahone)') is not None
       and Q.total_in_block('Doles\' Brigade. 9 4 Total 23 167 2d North Carolina 4', 0, "Doles' Brigade.", 'Total (Ramseur)') is None
       and Q.total_in_block('Mahone\'s Brigade. 6th Virginia 3 12 11 Wright\'s Brigade. Total', 0, "Mahone's Brigade.", 'Total (Mahone)') is None)


def fp2f2_tests():
    import kit_evidence_fp2f2 as Q
    import kit_evidence_rules as RU
    ok('FP7 lane F2: the four rules are in the contract and the rule codes; FP7F2_SAME_ROW_LAYER_SILENT is a warning (six lines of other groups hold a hit), the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP7F2_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-x:0900', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(lines=None, **kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw), lines=lines)})
    ok('FP7F2_FALSE_SENTENCE fires on McKeen cited for the halt of 1 July and not on its rewrite',
       cs(note="its brigades halted 2 to 3 miles south of Gettysburg that evening (Hancock's report, and the reports of Brooke, McKeen and Mulholland)") == ['FP7F2_FALSE_SENTENCE']
       and not cs(note="the brigades arrived that evening within 2 or 3 miles of Gettysburg (Kelly, OR27-1-R082; Brooke, OR27-1-R092; Mulholland, OR27-1-R087)"))
    ok('FP7F2_FALSE_SENTENCE reads value notes and waivers too',
       cs(value={'note': "it is the nine-months' brigade of the First Corps"}) == ['FP7F2_FALSE_SENTENCE'] and cs(waive_rules={'X': 'it guarded the corps trains'}) == ['FP7F2_FALSE_SENTENCE'])
    ok('FP7F2_NOTE_EDIT_HISTORY fires on a note that narrates its own earlier version',
       cs(note='so the period is the span 2 to 3 July 1863 (it was 2 July before this review).') == ['FP7F2_NOTE_EDIT_HISTORY'] and not cs(note='so the period is the span 2 to 3 July 1863.'))
    ok('FP7F2_ENGAGED_PRINTED: engaged not_stated beside a quote that prints going into the ranks',
       cs(field='roster', quote='Every pioneer and musician who could carry a musket went into the ranks.', value={'engaged': 'not_stated'}) == ['FP7F2_ENGAGED_PRINTED']
       and not cs(field='roster', quote='Every pioneer and musician who could carry a musket went into the ranks.', value={'engaged': 'partly'}))
    ok('FP7F2_QUOTE_MARK_SILENT: a glyph of the layer in an exact quote needs the note to name it; a corrected or image_row quote is not read',
       cs(quote='The men of t!ie Irish Brigade wore sprigs') == ['FP7F2_QUOTE_MARK_SILENT'] and not cs(quote='The men of t!ie Irish Brigade wore sprigs', note="The text layer prints 't!ie' for 'the'")
       and not cs(quote='The men of t!ie Irish Brigade', quote_mode='image_row'))
    a = dict(base, id='us-x:0901', offset=100, quote='66th Ohio, Lieut. Cpl. Eugene Powell.', note='The organization table prints the units.')
    b = dict(base, id='us-x:0902', offset=100, quote='66th Ohio, Lieut. Col. Eugene Powell.', quote_mode='ocr_corrected')
    ok('FP7F2_SAME_ROW_LAYER_SILENT: the layer\'s Cpl. kept beside a corrected sibling with a silent note; a note that names it is not a hit',
       sorted({c for c, _m in Q.line_findings(a, lines={a['id']: a, b['id']: b})}) == ['FP7F2_SAME_ROW_LAYER_SILENT']
       and not Q.line_findings(dict(a, note='The text layer prints "Cpl." for "Col."'), lines={a['id']: a, b['id']: b}))
def fp2f3_tests():
    import kit_evidence_fp2f3 as Q
    import kit_evidence_rules as RU
    ok('FP7 lane F3: the three rules are in the contract and the rule codes; FP7F3_NAME_QUOTE_NO_IMAGE_READ is a warning (sixteen lines of other groups hold a hit), the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP7F3_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-x:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}}

    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP7F3_LAYER_TOKEN_SILENT: the layer\'s token kept in a quote needs the layer\'s token in the note; image_read.printed_reading may not hold it',
       cs(quote='gallantry a.nd energy') == ['FP7F3_LAYER_TOKEN_SILENT'] and not cs(quote='gallantry a.nd energy', note="the quote keeps the layer's 'a.nd'; the scan prints 'and'")
       and cs(quote='Capt. J. L. Massie.', quote_mode='ocr_corrected', image_read={'printed_reading': 'Capt. J. L. M>issie.'}) == ['FP7F3_LAYER_TOKEN_SILENT'])
    ok('FP7F3_FALSE_SENTENCE fires on a rewritten false sentence and not on its true rewrite',
       cs(note="The end 2 August is printed in the statement.") == ['FP7F3_FALSE_SENTENCE'] and not cs(note="The end 2 August is the dateline of Garnett's report (No. 554)."))
    row = {'row': [229, 1269, 375, 1873], 'label_read': "Total Johnson's division"}
    ok('FP7F3_FALSE_SENTENCE: \'this row\'s own printed label\' on a quote that holds the figures of another row; a layer misreading of the row\'s own figure is not one',
       cs(quote_mode='image_row', quote='Total 10 40 50 229 1.269 375', value=row, note="The quote is this row's own printed label, as the text layer reads it.") == ['FP7F3_FALSE_SENTENCE']
       and not cs(quote_mode='image_row', quote='Total .58 308 61 481', value={'row': [58, 302, 61, 421]}, note="The quote is this row's own printed label, as the text layer reads it.")
       and not cs(quote_mode='image_row', quote='32d North Carolina', value={'row': [26, 116, 142]}, note="The quote is this row's own printed label, as the text layer reads it."))
    ok('FP7F3_NAME_QUOTE_NO_IMAGE_READ is not read without the text layer and not on a quote that is not corrected',
       not cs(quote_mode='ocr_corrected', quote='Lieut. Col. George E. Tayloe.', value={'name': 'George E. Tayloe'}) and not cs(quote='Lieut. Col. George E. Tayloe.', value={'name': 'George E. Tayloe'}))


def fp7bb_tests():
    import kit_evidence_fp7bB as Q
    import kit_evidence_rules as RU
    ok('FP7b lane B: the four rules are in the contract and the rule codes; the row letter is a warning (12 lines of other lanes hold hits), the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP7BB_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-x:0900', 'source_id': 'OR27-2', 'quote': 'x', 'note': 'x', 'value': {}}

    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP7BB_FALSE_SENTENCE fires on a rewritten false sentence and not on its true rewrite',
       cs(note="the inclosures there (OR27-2-R565, pp. 712-714) print separate returns") == ['FP7BB_FALSE_SENTENCE'] and not cs(note="the inclosures there (OR27-2-R565, pp. 712-715) print separate returns")
       and cs(note='the quote says only \'Captain Graham\' and \'his command\' (DEC-FP7P-UNITNAMED)') == ['FP7BB_FALSE_SENTENCE'])
    ok('FP7BB_ANCHOR_MISPRINT_SILENT: an anchor that keeps Oettysburg needs the token in a text of the line',
       cs(anchor=[{'text': "division left at Oettysburg, Pa.,", 'offset': 1}]) == ['FP7BB_ANCHOR_MISPRINT_SILENT']
       and not cs(anchor=[{'text': "division left at Oettysburg, Pa.,", 'offset': 1}], note="The anchor keeps the layer's 'Oettysburg' for 'Gettysburg'.")
       and not cs(anchor=[{'text': "division left at", 'offset': 1}]))
    ok('FP7BB_ROW_LETTER_SILENT: a lone letter beside figures in an image_row quote needs a note that names it; an initial is not one',
       cs(quote_mode='image_row', quote='Total M 356 317 731') == ['FP7BB_ROW_LETTER_SILENT']
       and not cs(quote_mode='image_row', quote='Total M 356 317 731', note='The text layer prints M where the scan prints 58.')
       and not cs(quote_mode='image_row', quote='Maj. J. A. Smith 356 317'))


def fp2e1_tests():
    import kit_evidence_fp2e1 as Q
    import kit_evidence_rules as RU
    ok('FP6 lane E1: the four rules are in the contract and the rule codes, at error level',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2E1_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-1c:0900', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}}

    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2E1_LAYER_WORD_SILENT fires on a quote that keeps the layer\'s CoL while no note names it, not on a note that names it, a corrected quote, or the scan\'s word',
       cs(quote='15th Massachusetts: CoL George H. Ward.') == ['FP2E1_LAYER_WORD_SILENT']
       and not cs(quote='15th Massachusetts: CoL George H. Ward.', note='The OCR reads "CoL" for "Col."')
       and not cs(quote='15th Massachusetts: Col. George H. Ward.', quote_mode='ocr_corrected') and not cs(quote="Knap's Independent Pennsylvania"))
    ok('FP2E1_FALSE_SENTENCE: a cut citation, the order-table template on an undated change, the 69th Pennsylvania sentence on another row',
       cs(note="Kepler 32 (Kepler, History of the Three Months' and Three Years' Servic).") == ['FP2E1_FALSE_SENTENCE']
       and cs(note='this line dates the change from the report.', value={'change': {'date': None}}) == ['FP2E1_FALSE_SENTENCE']
       and not cs(note='this line dates the change from the report.', value={'change': {'date': '1863-07-02'}})
       and cs(quote='Seventy-first', note="(the OCR text prints the 69th Pennsylvania's present as 328; the scan reads 329)") == ['FP2E1_FALSE_SENTENCE'])
    ok('FP2E1_NOTE_READING_KEY: a note reading that the record does not hold for the line is a hit',
       cs(note='see note reading fp6e1-no-such-key') == ['FP2E1_NOTE_READING_KEY'])
    ok('FP2E1_HUNT_DAY_AFTER: a documented line of Hunt p. 235 whose day anchor stands after the quote is a hit, an inferred one is not',
       cs(report_id='OR27-1-R028', tier='documented', printed_page=235, offset=776690, anchor=[{'text': 'The batteries', 'offset': 780948}]) == ['FP2E1_HUNT_DAY_AFTER']
       and not cs(report_id='OR27-1-R028', tier='inferred', printed_page=235, offset=776690, anchor=[{'text': 'The batteries', 'offset': 780948}]))


def fp2f1_tests():
    import kit_evidence_fp2f1 as Q
    import kit_evidence_rules as RU
    ok('FP7 lane F1: the five rules are in the contract and the rule codes, at error level',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2F1_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-3c-1d:0900', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}}

    def cs(lines=None, **kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw), lines=lines)})
    ok('FP2F1_FALSE_SENTENCE: the quotation that no report prints, a derived sum that names the state volumes while every derived_from line is Hunt\'s',
       cs(note="(its own report or Birney's start the fighting 'on the morning of the 2d')") == ['FP2F1_FALSE_SENTENCE']
       and not cs(note="Birney prints 'On the morning of July 2, about 9 o'clock'")
       and cs(lines={'a:1': {'type': 'evidence', 'id': 'a:1', 'basis': 'report_text'}}, basis='derived', derived_from=['a:1'], note='the state volumes give six') == ['FP2F1_FALSE_SENTENCE']
       and not cs(lines={'a:1': {'type': 'evidence', 'id': 'a:1', 'basis': 'state_volume'}}, basis='derived', derived_from=['a:1'], note='the state volumes give six'))
    L = {'g:1': {'type': 'evidence', 'id': 'g:1', 'conflict': {'key': 'k', 'alt': 'A'}, 'value': {'total': 1647}, 'quote': 'row'},
         'g:2': {'type': 'evidence', 'id': 'g:2', 'conflict': {'key': 'k', 'alt': 'B'}, 'value': {'total': 1600}, 'quote': 'over 1,600'}}
    ok('FP2F1_ALT_LETTER: the own letter and a letter whose line carries another figure are hits, the right letter is not',
       cs(lines=L, conflict={'key': 'k', 'alt': 'B'}, note="Carried against Harrow's statement (alternative B).") == ['FP2F1_ALT_LETTER']
       and cs(lines=L, conflict={'key': 'k', 'alt': 'C'}, note='Carried against Gibbon\'s "over 1,600" (alternative A).') == ['FP2F1_ALT_LETTER']
       and not cs(lines=L, conflict={'key': 'k', 'alt': 'C'}, note='Carried against Gibbon\'s "over 1,600" (alternative B).'))
    sib = {'type': 'evidence', 'id': 'g:3', 'source_id': 'OR27-1', 'offset': 5, 'quote': 'x', 'note': 'The text layer prints "Hof mann." where the scan prints "Hofmann."'}
    ok('FP2F1_SIBLING_ROW_SILENT: a quote that keeps the word that a line of the same row has read on the scan is a hit unless a text of the line names it or the quote is corrected',
       cs(lines={'g:3': sib}, offset=5, quote='Col. J. William Hof mann.') == ['FP2F1_SIBLING_ROW_SILENT']
       and not cs(lines={'g:3': sib}, offset=5, quote='Col. J. William Hof mann.', note='The layer prints Hof mann.')
       and not cs(lines={'g:3': sib}, offset=5, quote='Col. J. William Hofmann.', quote_mode='ocr_corrected'))
    ok('FP2F1_MARK_AS_X_SILENT: the layer\'s X for the double dagger of a heading, silent or named',
       cs(quote='Second Brigade.X Col. Pennock Huey.') == ['FP2F1_MARK_AS_X_SILENT'] and not cs(quote='Second Brigade.X Col. Pennock Huey.', note='the layer prints the mark as X'))
    ok('FP2F1_TIER_HEADING_ONLY: a documented line of Lieutenant James\'s report whose quote and anchors do not print Battery K, Fourth U. S.',
       cs(report_id='OR27-1-R186', tier='documented', quote='I had 9 horses killed') == ['FP2F1_TIER_HEADING_ONLY']
       and not cs(report_id='OR27-1-R186', tier='inferred', quote='I had 9 horses killed')
       and not cs(report_id='OR27-1-R186', tier='documented', quote='Battery K, Fourth U. S. Artillery, lost 9 horses'))


def fp2c4_tests():
    import kit_evidence_fp2c4 as Q
    import kit_evidence_rules as RU
    ok('FP4 lane C4: the seven rules are in the contract and the rule codes; the three that still have hits in other groups are warnings, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2C4_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'army-hq:0900', 'source_id': 'OR27-1', 'quote': 'x', 'note': 'x', 'value': {}}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP2C4_PAGE_NULL_SCAN_HELD: a null page on a line of a held source of the group is a hit, on another source or with a page it is not',
       cs(source_id='FREMANTLE-1864', printed_page=None) == ['FP2C4_PAGE_NULL_SCAN_HELD'] and not cs(source_id='FREMANTLE-1864', printed_page=293) and not cs(source_id='SOME-OTHER', printed_page=None))
    ok('FP2C4_QUOTE_GLITCH_NOTE_SILENT: a damaged word in an exact quote that no text names is a hit, named in the note or in ocr_corrected mode it is not',
       cs(quote='3 enlisted men kiUed, and 24 wounded') == ['FP2C4_QUOTE_GLITCH_NOTE_SILENT'] and not cs(quote='3 enlisted men kiUed, and 24 wounded', note='the layer prints "kiUed" for killed')
       and not cs(quote='3 enlisted men kiUed, and 24 wounded', quote_mode='ocr_corrected') and not cs(quote="Capt. McCartney and Lieut. McGilvery") and cs(quote='all im,pedimenta had been') == ['FP2C4_QUOTE_GLITCH_NOTE_SILENT'])
    ok('FP2C4_UNIT_ONLY_BY_HEADING: the sentence on a line with an anchor is a hit unless the note says anchor',
       cs(note='the unit is named only by the report heading (Twenty-sixth Wisconsin)', anchor=[{'text': 'x', 'offset': 1}]) == ['FP2C4_UNIT_ONLY_BY_HEADING']
       and not cs(note='the unit is named only by the report heading (anchor)', anchor=[{'text': 'x', 'offset': 1}]) and not cs(note='the unit is named only by the report heading'))
    ok('FP2C4_NOTE_FULLNAME_TWICE: two sentences are a hit, one is not',
       cs(note='the full name is that of the organization table. The quote prints the surname; the full name Hans Boebel is that of the organization table (p. 164)') == ['FP2C4_NOTE_FULLNAME_TWICE']
       and not cs(note='the full name Hans Boebel is that of the organization table (p. 164)'))
    ok('FP2C4_NAME_MISREAD_NOTE_SILENT: a waiver naming the layer word beside a note that does not is a hit',
       cs(note='x', waive_rules={'NAME_TOKEN_MISREAD': "the scan prints 'William' where the text layer prints 'WiUiam'."}) == ['FP2C4_NAME_MISREAD_NOTE_SILENT']
       and not cs(note='The text layer prints "WiUiam" for William', waive_rules={'NAME_TOKEN_MISREAD': "the scan prints 'William' where the text layer prints 'WiUiam'."}))
    ok('FP2C4_FALSE_SENTENCE fires on a rewritten false sentence and not on its true rewrite',
       cs(note='the wagon trains were parked at Westminster during the battle') == ['FP2C4_FALSE_SENTENCE'] and cs(waive_rules={'ASOF_WIDE': 'the trains had been assembled by an unstated time and stayed there'}) == ['FP2C4_FALSE_SENTENCE']
       and cs(note="the day of the figures themselves (Schenck's returns) is not printed") == ['FP2C4_FALSE_SENTENCE'] and not cs(note="the wagon trains 'had been assembled at Westminster' by an unstated time"))
    ok('FP2C4_LEGIBLE_HEADING_DAMAGED: the sentence beside a damaged heading word is a hit, beside a clean heading it is not',
       cs(quote='Col. WnMAM Gamble.', note='the quote is the nearest legible heading of the block') == ['FP2C4_LEGIBLE_HEADING_DAMAGED'] and not cs(quote='Capt. John C. Tidball.', note='the quote is the nearest legible heading of the block'))


def fp2q_tests():
    import kit_evidence_fp2q as Q
    import kit_evidence_rules as RU
    ok('FP2 lane Q: the four rules are in the contract and the rule codes at error level',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP2Q_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'officer', 'tier': 'inferred', 'as_of': '1863-07-02', 'quote': 'x', 'value': {}}
    ok('FP2Q_KEY_CAPTURED_OR_MISSING: the gloss is a hit, the printed key is not',
       [c for c, _m in Q.line_findings(dict(base, note='a double dagger captured or missing, ** killed'))] == ['FP2Q_KEY_CAPTURED_OR_MISSING'] and not Q.line_findings(dict(base, note='a double dagger captured, ** killed')))
    nm = 'The OCR of the list has "Cos"; the scan reads "John F. Cox". The quote does not print John F. Cox; it is read from the report heading or the surrounding passage.'
    ok('FP2Q_NAME_PRINTED_AND_DENIED: the denial beside the layer\'s reading of the row is a hit, the denial alone or the layer\'s reading alone is not',
       [c for c, _m in Q.line_findings(dict(base, note=nm))] == ['FP2Q_NAME_PRINTED_AND_DENIED']
       and not Q.line_findings(dict(base, note='The quote does not print Winfield S. Hancock; it is read from the report heading or the surrounding passage.')) and not Q.line_findings(dict(base, note='The OCR reads "Cos"; the scan reads "Cox".')))
    ok('FP2Q_STALE_UNIT_SENTENCE: the duplicate (below) sentence and the stale closing on a one-day as_of are hits, the closing on a span is not',
       [c for c, _m in Q.line_findings(dict(base, note='The unit was not engaged on 1 July (below). The unit was not engaged on 1 July: x.'))] == ['FP2Q_STALE_UNIT_SENTENCE']
       and [c for c, _m in Q.line_findings(dict(base, note='x. No loss of this unit is dated 1 July: as_of starts on 2 July, the day the unit began.'))] == ['FP2Q_STALE_UNIT_SENTENCE']
       and not Q.line_findings(dict(base, as_of='1863-07-02/1863-07-03', note='x. No loss of this unit is dated 1 July: as_of starts on 2 July, the day the unit began.')))
    sh = dict(base, field='arms', value={'weapons': [{'printed': 'Springfield rifle', 'share': 'some'}]}, note='It shows the issue arm of the regiment in July 1863, not the share.')
    ok('FP2Q_SHARE_DENIED_BY_NOTE: a share word beside a note that denies the share is a hit, a null share or a silent note is not',
       [c for c, _m in Q.line_findings(sh)] == ['FP2Q_SHARE_DENIED_BY_NOTE'] and not Q.line_findings(dict(sh, value={'weapons': [{'printed': 'Springfield rifle', 'share': None}]})) and not Q.line_findings(dict(sh, note='The arm of the regiment.')))


def fp2r_tests():
    import kit_evidence_fp2r as Q
    import kit_evidence_rules as RU
    ok('FP2 lane R: the eight rules are in the contract and the rule codes; the two with hits in other groups are warnings, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.ADVISORY_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'army-hq:0900', 'note': 'x'}
    ok('NOTE_REPORT_TITLE_WRONG / NOTE_OR_PART_WRONG fire on their sentence only',
       [c for c, _m in Q.line_findings(dict(base, note="Revised Report of the Select Committee on the Soldiers' National Cemetery, 1867"))] == ['NOTE_REPORT_TITLE_WRONG']
       and [c for c, _m in Q.line_findings(dict(base, note='OR vol. 25 part 1, the order of battle (OR-25-1, p. 22)'))] == ['NOTE_OR_PART_WRONG']
       and not Q.line_findings(dict(base, note='OR vol. 25 part 2 (OR-25-1, p. 22); Revised report made to the Legislature of Pennsylvania'))
       and not Q.line_findings(dict(base, note='OR27-1 part 1, p. 155')))
    ok('SIDEARM_LONG_ARM: a carbine on a sidearm_sword line is a hit, on a weapon line it is not',
       [c for c, _m in Q.line_findings(dict(base, kit_field='sidearm_sword', value={'weapons': [{'printed': 'an old sabre'}, {'printed': 'a condemned carbine'}]}))] == ['SIDEARM_LONG_ARM']
       and not Q.line_findings(dict(base, kit_field='weapon', value={'weapons': [{'printed': 'a condemned carbine'}]}))
       and not Q.line_findings(dict(base, kit_field='sidearm_sword', value={'weapons': [{'printed': 'an old sabre'}, {'printed': 'pistols'}]})))
    ok('ASOF_END_CALENDAR: "the end of the window is the last day of April" is a hit, a printed day is not',
       [c for c, _m in Q.line_findings(dict(base, note='the end of the window is the last day of April.'))] == ['ASOF_END_CALENDAR']
       and not Q.line_findings(dict(base, note='the end of the window is the day of departure, 29 April.')))
    ok('NOTE_LINE_ID_POINTER: "(0113 and 0166)", "line 0275" and a full line id in a note are hits; a year in parentheses is not',
       [c for c, _m in Q.line_findings(dict(base, note="Moody's report (0113 and 0166) prints no day"))] == ['NOTE_LINE_ID_POINTER']
       and [c for c, _m in Q.line_findings(dict(base, note='The line before it (0275) is the same sentence'))] == ['NOTE_LINE_ID_POINTER']
       and [c for c, _m in Q.line_findings(dict(base, note='alternative A of its conflict set, us-art-reserve-horse:0155'))] == ['NOTE_LINE_ID_POINTER']
       and not Q.line_findings(dict(base, note='Pennsylvania at Gettysburg (1914), p. 4 (0.5 mile)')))
    ok('DOC_NOTE_SEQUENCE_DAY: a documented line whose note reads the day from the sequence is a hit, an inferred one is not',
       [c for c, _m in Q.line_findings(dict(base, tier='documented', note='the day, 2 July, is read from that sequence.'))] == ['DOC_NOTE_SEQUENCE_DAY']
       and not Q.line_findings(dict(base, tier='inferred', note='the day, 2 July, is read from that sequence.')))
    ok('SHARE_NOT_PRINTED: share some on a quote with no word of quantity is a hit, with one or with share null it is not',
       [c for c, _m in Q.line_findings(dict(base, field='dress', quote='in spite of his bare feet', value={'items': [{'printed': 'bare feet', 'share': 'some'}]}))] == ['SHARE_NOT_PRINTED']
       and not Q.line_findings(dict(base, field='dress', quote='some wore bare feet', value={'items': [{'printed': 'bare feet', 'share': 'some'}]}))
       and not Q.line_findings(dict(base, field='dress', quote='in spite of his bare feet', value={'items': [{'printed': 'bare feet', 'share': None}]})))
    ok('ANCHOR_OTHER_BATTERY: an anchor in the paragraphs of another battery is a hit, in the unit\'s own is not, a heading is not read',
       [c for c, _m in Q.line_findings(dict(base, unit_id='us-5c-art-5usi', anchor=[{'text': 'On the 3d instant, the section in reserve was posted', 'offset': 60}]), None, None, None, None)] == []
       and class_raw_battery(Q))


def class_raw_battery(Q):
    class S:
        raw = 'x' * 20 + '\n\nBattery  L,  First  Ohio  Artillery,  Capt.  Gibbs,  moved  up.\n\nOn  the  3d  instant,  the  section  in  reserve  was  posted.\n\nBattery  I,  Fifth  United  States,  Lieut.  Watson.\n\nThe  battery  lost  2  men.'
    raw = S.raw
    a_other = {'text': 'On the 3d instant, the section in reserve was posted.', 'offset': raw.index('On  the  3d')}
    a_own = {'text': 'The battery lost 2 men.', 'offset': raw.index('The  battery  lost')}
    a_head = {'text': 'Revised report of casualties', 'offset': raw.index('On  the  3d')}
    base = {'type': 'evidence', 'id': 'us-art-corps:0900', 'unit_id': 'us-5c-art-5usi', 'note': 'x'}
    return ([c for c, _m in Q.line_findings(dict(base, anchor=[a_other]), S)] == ['ANCHOR_OTHER_BATTERY']
            and not Q.line_findings(dict(base, anchor=[a_own]), S) and not Q.line_findings(dict(base, anchor=[a_head]), S))


def fp1h_tests():
    import kit_evidence_fp1h as Q
    import kit_evidence_rules as RU
    ok('FP1 lane H: the seven rules are in the contract and the rule codes; the three that still have hits in other groups are warnings, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.FP1H_WARNING_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'cs-heth:0900', 'source_id': 'OR27-2', 'quote': "Pender's division", 'note': 'x', 'value': {'label_read': "Pender's division"}}
    ok('FP1H_ORDINAL_LABEL_ND: 42nd is a hit, 42d is not, a state volume is not read',
       [c for c, _m in Q.line_findings(dict(base, value={'label_read': '42nd Mississippi'}))] == ['FP1H_ORDINAL_LABEL_ND'] and not Q.line_findings(dict(base, value={'label_read': '42d Mississippi'})) and not Q.line_findings(dict(base, source_id='ME-GB-1898', value={'label_read': '42nd Mississippi'})))
    ok('FP1H_ROW_LABEL_CALLED_HEADING: the heading sentence on an own-label quote is a hit; on a neighbour label it is not',
       [c for c, _m in Q.line_findings(dict(base, note='The quote is a heading and the row is read from the scan.'.replace('The quote', 'the quote')))] == ['FP1H_ROW_LABEL_CALLED_HEADING'] and not Q.line_findings(dict(base, note='the quote is a heading and the row is read from the scan.', quote='Third Army Corps')))
    ok('FP1H_PLACE_NOT_PRINTED / FP1H_BENNING_ORDER / FP1H_NOTE_QUOTATION_INSIDE_REPORT / FP1H_ALEXANDER_PAGE_ADDS / FP1H_EARLY_WAIVER_ONLY_DAY fire on their sentence only',
       [c for c, _m in Q.line_findings(dict(base, note='the advance across Willoughby Run on the morning of 1 July'))] == ['FP1H_PLACE_NOT_PRINTED']
       and [c for c, _m in Q.line_findings(dict(base, note="Benning's report puts the order to attack, which he received from Hood, at about 2 or 3 p. m."))] == ['FP1H_BENNING_ORDER']
       and [c for c, _m in Q.line_findings(dict(base, note="the account is a quotation inside another officer's report"))] == ['FP1H_NOTE_QUOTATION_INSIDE_REPORT']
       and [c for c, _m in Q.line_findings(dict(base, note='Alexander, Military Memoirs of a Confederate: the page adds that the figures are the returns'))] == ['FP1H_ALEXANDER_PAGE_ADDS']
       and [c for c, _m in Q.line_findings(dict(base, waive_rules={'ASOF_WIDE': 'the only day near it is 11 June, when the march resumed'}))] == ['FP1H_EARLY_WAIVER_ONLY_DAY']
       and not Q.line_findings(base) and not Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'Willoughby Run'}))


def fp1g_tests():
    import kit_evidence_fp1g as Q
    import kit_evidence_rules as RU
    ok('FP1 lane G: the four rules are in the contract and waivable, two errors and two advisory (VALUE_PRINTED_LAYER_MISPRINT promoted by FP2 lane R)', all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and RU.level('NOTE_FALSE_CORRECTION_CLAIM') == 'error' and all(RU.level(c) == 'warning' for c in Q.ADVISORY_CODES))
    line = {'type': 'evidence', 'id': 'cs-art-3c:0900', 'quote': "Letcher (\\'irginia) Artillery, Capt. T. A. Brander.", 'note': 'The OCR misprints part of the line; the corrected quote was read from the scan.'}
    ok('FP1 NOTE_FALSE_CORRECTION_CLAIM: a claimed correction with no ocr_corrected mode is a hit, the mode clears it',
       [c for c, _m in Q.line_findings(line)] == ['NOTE_FALSE_CORRECTION_CLAIM'] and not Q.line_findings(dict(line, quote_mode='ocr_corrected', quote='Letcher (Virginia) Artillery, Capt. T. A. Brander.')))
    lab = {'type': 'evidence', 'id': 'cs-anderson:0900', 'source_id': 'OR27-2', 'value': {'label_read': '3rd Georgia'}, 'quote': 'x'}
    ok('FP1 LABEL_READ_ORDINAL: 3rd is a hit, 3d is not', [c for c, _m in Q.line_findings(lab)] == ['LABEL_READ_ORDINAL'] and not Q.line_findings(dict(lab, value={'label_read': '3d Georgia'})))
    pr = {'type': 'evidence', 'id': 'cs-art-1c:0900', 'quote': 'x', 'value': {'pieces': [{'printed': 'two lO-pounder Parrotts'}]}}
    ok('FP1 VALUE_PRINTED_LAYER_MISPRINT: lO-pounder is a hit, 10-pounder is not', [c for c, _m in Q.line_findings(pr)] == ['VALUE_PRINTED_LAYER_MISPRINT'] and not Q.line_findings(dict(pr, value={'pieces': [{'printed': 'two 10-pounder Parrotts'}]})))
    dm = {'type': 'evidence', 'id': 'cs-art-3c:0901', 'quote': "Albemarle (^'irgi^ia) ArtilleiTr, Capt. James W. Wyatt.", 'note': 'The table prints the unit.'}
    ok('FP1 DAMAGED_QUOTE_NOTE_SILENT: a damaged quote with a silent note is a hit, a note that names the layer clears it',
       [c for c, _m in Q.line_findings(dm)] == ['DAMAGED_QUOTE_NOTE_SILENT'] and not Q.line_findings(dict(dm, note='The text layer prints (^irgi^ia) for (Virginia).')))
    errs, waived = RU.resolve(dict(line, waive_rules={'NOTE_FALSE_CORRECTION_CLAIM': 'the quote is the raw text layer and the note describes the scan reading of the line before it'}), Q.line_findings(line))
    ok('FP1 NOTE_FALSE_CORRECTION_CLAIM: a waiver with a reason clears the hit', not errs and waived == ['NOTE_FALSE_CORRECTION_CLAIM'])
def qc27c_tests():
    import kit_evidence_qc27c as Q
    import kit_evidence_rules as RU
    ok('QC-27 part C: PAGE_RANGE_DETERMINABLE is an error in the contract that a waiver can excuse', all(c in dict(K.ERRORS) and c in RU.RULE_CODES and RU.level(c) == 'error' for c in Q.CODES))
    line = {'type': 'evidence', 'id': 'us-3c-1d:0900', 'source_id': 'PA-GB-1914a', 'printed_page': '348-349', 'quote': 'x'}
    ok('QC-27 PAGE_RANGE_DETERMINABLE: the range string of the page model is a hit', [c for c, _m in Q.line_findings(line)] == ['PAGE_RANGE_DETERMINABLE'])
    ok('QC-27 PAGE_RANGE_DETERMINABLE: an integer, a page pair (printed_page_end) and a degenerate range are no hit', not Q.line_findings(dict(line, printed_page=348)) and not Q.line_findings(dict(line, printed_page=348, printed_page_end=349)) and not Q.line_findings(dict(line, printed_page='348-348')))
    ok('QC-27 PAGE_RANGE_DETERMINABLE: an en dash is the same range and a gap line is not read', Q.page_range('348\u2013349') == (348, 349) and not Q.line_findings({'type': 'gap', 'id': 'x:1', 'printed_page': '1-2'}))
    w = dict(line, waive_rules={'PAGE_RANGE_DETERMINABLE': 'no held scan shows this page: the leaf is a blank plate and the volume prints no folio on it'})
    errs, waived = RU.resolve(w, Q.line_findings(w))
    ok('QC-27 PAGE_RANGE_DETERMINABLE: a waiver with a reason clears the hit, and on an integer line it is stale', not errs and waived == ['PAGE_RANGE_DETERMINABLE'] and [c for c, _m in RU.resolve(dict(w, printed_page=348), [])[0]] == ['WAIVER'])


def fp1d_tests():
    import kit_evidence_fp1d as Q
    import kit_evidence_rules as RU
    ok('FP1 lane D: NOTE_REANCHORED, NOTE_TITLE_CUT and NOTE_LINE_POINTER (promoted by FP2 lane S) are errors, all in the contract', all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and RU.level('NOTE_REANCHORED') == 'error' and RU.level('NOTE_TITLE_CUT') == 'error' and RU.level('NOTE_LINE_POINTER') == 'error')
    line = {'type': 'evidence', 'id': 'us-3c-1d:0900', 'note': 'x (next line). y', 'value': {'note': 'ok'}, 'quote': 'q'}
    ok('FP1 NOTE_LINE_POINTER: a pointer at the next, previous, above or below line, or "see its note", is a hit', all([c for c, _m in Q.line_findings(dict(line, note=t))] == ['NOTE_LINE_POINTER'] for t in ('a (next line).', 'a (previous line).', 'a (line above).', 'a (line below).', 'dated 1861 to 1863, see its note)')))
    ok('FP1 NOTE_LINE_POINTER: the quote and the anchors are not read, and a clean note is no hit', not Q.line_findings(dict(line, note='clean', quote='(next line)', anchor=[{'text': 'see its note', 'offset': 1}])))
    ok('FP1 NOTE_REANCHORED: the re-anchoring sentence is a hit', [c for c, _m in Q.line_findings(dict(line, note='Re-anchored to the re-fetched text of the source (see the source line).'))] == ['NOTE_REANCHORED'])
    ok('FP1 NOTE_TITLE_CUT: a title cut in the middle of a word is a hit, the whole title is none', [c for c, _m in Q.line_findings(dict(line, note='a History of the 148th Pennsylvan p. 760'))] == ['NOTE_TITLE_CUT'] and not Q.line_findings(dict(line, note='a History of the 148th Pennsylvania Volunteers, p. 760')))
    ok('FP1 lane D rules read evidence lines only', not Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': '(next line)'}))
def fp1f_tests():
    import kit_evidence_fp1f as Q
    import kit_evidence_rules as RU
    ok('FP1 lane F: the six rules are errors in the contract that a waiver can excuse', all(c in dict(K.ERRORS) and c in RU.RULE_CODES and RU.level(c) == 'error' for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-5c:0900', 'field': 'roster', 'value': {'designation': '11th United States', 'kind': 'regiment', 'engaged': 'not_stated', 'detail': 'Six companies present.'}}
    ok('FP1 DETAIL_COMPANIES_PRESENT: "Six companies present." is a hit, the table\'s own count is not', [c for c, _m in Q.line_findings(base)] == ['DETAIL_COMPANIES_PRESENT'] and not Q.line_findings(dict(base, value=dict(base['value'], detail="Six companies, as the table prints the regiment ('six companies')."))))
    cas = {'type': 'evidence', 'id': 'us-5c:0901', 'field': 'casualties', 'quote': 'the regiment lost 8 enlisted men killed, 60 wounded', 'value': {'killed': {'total': 8}, 'wounded': {'total': 60}, 'missing': {}}}
    ok('FP1 KIND_TOTAL_WITH_RANK: a printed rank with a bare total is a hit, an enlisted figure is not', [c for c, _m in Q.line_findings(cas)] == ['KIND_TOTAL_WITH_RANK'] and not Q.line_findings(dict(cas, value=dict(cas['value'], killed={'enlisted': 8}))))
    bad = {'type': 'evidence', 'id': 'us-6c:0902', 'kit_field': 'weapon', 'note': 'as_of is 2 July 1863: a declared choice, not a day any source gives for the badge.'}
    ok('FP1 NOTE_BADGE_TEMPLATE_OFF_FIELD: the badge sentence on an arms line is a hit, on a badge line it is not', [c for c, _m in Q.line_findings(bad)] == ['NOTE_BADGE_TEMPLATE_OFF_FIELD'] and not Q.line_findings(dict(bad, kit_field='badge')))
    ok('FP1 rules: ENFORCE_ALL is True (DEC-PROMOTE-FP2): a line of a group that lane F does not own is read as an error, a gap line is not read', Q.ENFORCE_ALL is True and [c for c, _m in Q.line_findings(dict(base, id='us-12c:0900'))] == ['DETAIL_COMPANIES_PRESENT'] and RU.level('DETAIL_COMPANIES_PRESENT') == 'error' and not Q.line_findings({'type': 'gap', 'id': 'us-5c:0903'}))
    ci = {'type': 'evidence', 'id': 'us-1c:0904', 'as_of_basis': [{'day': '1863-07-01', 'offset': 10, 'text': 'July 1.', 'context': {'offset': 1, 'text': 'circular received August 18, 1863, I have the honor'}}]}
    ok('FP1 AS_OF_CONTEXT_CIRCULAR: a circular date as context is a hit in every group (ENFORCE_ALL), a dateline is not', [c for c, _m in Q.line_findings(ci)] == ['AS_OF_CONTEXT_CIRCULAR'] and [c for c, _m in Q.line_findings(dict(ci, id='us-6c:0904'))] == ['AS_OF_CONTEXT_CIRCULAR'] and not Q.line_findings(dict(ci, id='us-6c:0904', as_of_basis=[dict(ci['as_of_basis'][0], context={'offset': 1, 'text': 'Headquarters Third Brigade, August 3, 1863.'})])))
def fp1c_tests():
    import kit_evidence_fp1c as Q
    import kit_evidence_rules as RU
    ok('FP1 lane C: the five rules are in the contract and all are errors that a waiver can excuse (the two advisory ones promoted by FP2 lane R)', all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and [RU.level(c) for c in Q.CODES] == ['error', 'error', 'error', 'error', 'error'])
    o = {'type': 'evidence', 'id': 'us-11c:0900', 'note': 'The OCR text runs the words of the line out of order ("Brig. G\u00abn. Adelbeet Ames."); the scan (p. 164) reads "Brig. Gen. Adelbert Ames.".'}
    ok('FP1 NOTE_LAYER_ORDER_FALSE: a layer string that runs in the order of the scan reading is a hit; a real scramble is not',
       [c for c, _m in Q.line_findings(o)] == ['NOTE_LAYER_ORDER_FALSE'] and not Q.line_findings(dict(o, note='The OCR text runs the words of the line out of order ("82d Sal- IlUnois, Lieut. Col. Edward S. omon."); the scan (p. 164) reads "82d Illinois, Lieut. Col. Edward S. Salomon.".')))
    m = {'type': 'evidence', 'id': 'us-12c:0900', 'note': "Lockwood: 'arrived, and reported to the First Division, at 8 a. m. July 3' (OR27-1-R282 p. 804)"}
    ok('FP1 NOTE_LAYER_MISQUOTE: a note that quotes Lockwood as July 3 is a hit, July 2 is not', [c for c, _m in Q.line_findings(m)] == ['NOTE_LAYER_MISQUOTE'] and not Q.line_findings(dict(m, note=m['note'].replace('July 3', 'July 2'))))
    c = {'type': 'evidence', 'id': 'us-11c:0901', 'field': 'strength', 'report_id': 'OR27-1-R008', 'printed_page': 153, 'value': {'label_read': 'Total Eleventh Army Corps', 'scope': 'Total Eleventh Army Corps'}}
    ok('FP1 STRENGTH_CAVEAT_NOT_CARRIED: the Eleventh Corps total without the Battery K caveat is a hit, with it not',
       [x for x, _m in Q.line_findings(c)] == ['STRENGTH_CAVEAT_NOT_CARRIED'] and not Q.line_findings(dict(c, value=dict(c['value'], scope="its Artillery Brigade row 'Does not include Battery K, First Ohio Light Artillery'"))))
    t = {'type': 'evidence', 'id': 'us-12c:0902', 'note': 'swords on the evening of 2 July;', 'quote': 'x', 'as_of_basis': [{'day': '1863-07-02', 'offset': 1, 'text': 'On the afternoon of the 2d of July'}]}
    ok('FP1 TIME_OF_DAY_NOTE_VS_BASIS: evening in the note against afternoon in the basis is a hit', [x for x, _m in Q.line_findings(t)] == ['TIME_OF_DAY_NOTE_VS_BASIS'])


def fp2t_tests():
    import kit_evidence_fp2t as Q
    import kit_evidence_rules as RU
    ok('FP3 lane T: the seven rules are in the contract and the rule codes; the three with hits in lines of another lane are warnings, the others errors',
       all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and all(RU.level(c) == ('warning' if c in Q.ADVISORY_CODES else 'error') for c in Q.CODES))
    base = {'type': 'evidence', 'id': 'us-1c:0900', 'field': 'officer', 'value': {}, 'quote': 'x', 'note': 'x', 'as_of': '1863-07-01'}
    def cs(**kw):
        return sorted({c for c, _m in Q.line_findings(dict(base, **kw))})
    ok('FP3T_FALSE_SENTENCE fires on the five rewritten sentences only',
       cs(note="the report of the Third Brigade (OR27-1) names 'Captain Flagg, assistant inspector-general (killed on July 3)'") == ['FP3T_FALSE_SENTENCE']
       and cs(value={'note': 'Rowley: Captain Flagg, acting assistant inspector-general of the division, killed on 3 July by a shell.'}) == ['FP3T_FALSE_SENTENCE']
       and cs(note="Musser: the regiment 'lost but slightly' on the remaining days") == [] and cs(note="names 'Lieut. Lyman R. Nicholson' and the regiment 'lost but slightly' on the remaining days;") == ['FP3T_FALSE_SENTENCE']
       and cs(value={'note': 'cartridges for 82 men were received after the battle.'}) == ['FP3T_FALSE_SENTENCE'] and not cs(value={'note': 'cartridges for 82 men were received on Cemetery Hill after the retreat of 1 July.'})
       and cs(note="the quote's 'this gallant regiment' is the 147th New York") == ['FP3T_FALSE_SENTENCE'] and not cs(note="the sentence that holds the quote opens 'The loss of this gallant regiment'"))
    ok('FP3T_NO_DAY_BUT_PRINTED: a "gives no day" note on a quote that prints the ordinal days is a hit, a quote without them or a note that counts the days is not',
       cs(note='The quoted passage and its anchors give no day.', quote='commanded the regiment during the second and third days of the battle.') == ['FP3T_NO_DAY_BUT_PRINTED']
       and not cs(note='The quoted passage and its anchors give no day.', quote='commanded the regiment.') and not cs(note='The quote prints the span itself.', quote='during the second and third days of the battle.'))
    st = {'field': 'strength', 'source_id': 'FOX-1889', 'value': {'note': "the engaged figure is Fox's, a compilation from the rolls; the casualty total 1,153 equals the Union return."}}
    ok('FP3T_ENGAGED_FROM_ROLLS: the rolls sentence on a Fox strength line is a hit, on a casualty line or without the sentence it is not',
       cs(**st) == ['FP3T_ENGAGED_FROM_ROLLS'] and not cs(**dict(st, field='casualties')) and not cs(**dict(st, value={'note': "the engaged figure is Fox's own"})))
    ok('FP3T_SCOPE_NAMES_DAY / FP3T_MARKER_NOT_MONUMENT fire on their sentence only',
       cs(note='as_of is 1 July 1863: the scope of this line names the day.') == ['FP3T_SCOPE_NAMES_DAY'] and not cs(note='as_of is 1 July 1863: the side-heading July 1. opens the account.')
       and cs(quote='KILLED 11, WOUNDED 62, CAPTURED 159 OUT OF 275 ENGAGED.', note='inscription of the monument on the Mummasburg road') == ['FP3T_MARKER_NOT_MONUMENT']
       and not cs(quote='KILLED 11, WOUNDED 62, CAPTURED 159 OUT OF 275 ENGAGED.', note='inscription of the position marker near the Mummasburg Road'))
    dl = {'report_id': 'OR27-1-R062', 'as_of_basis': [{'day': '1863-07-01', 'offset': 1, 'text': 'x', 'context': {'offset': 2, 'text': 'Rappahannock, Va. ,. September 13, 1863. Colonel: I have'}}]}
    ok('FP3T_DATELINE_LAYER_13: the layer\'s September 13 in the context of Wister\'s or Dwight\'s report is a hit, the year alone or another report is not',
       cs(**dl) == ['FP3T_DATELINE_LAYER_13'] and cs(**dict(dl, report_id='OR27-1-R065')) == ['FP3T_DATELINE_LAYER_13'] and not cs(**dict(dl, report_id='OR27-1-R063'))
       and not cs(**dict(dl, as_of_basis=[{'day': '1863-07-01', 'offset': 1, 'text': 'x', 'context': {'offset': 2, 'text': '1863. Colonel: I have the honor'}}])))
    class Src:                                                      # a report with its own record: the opening scope sentence names July 1, 2, and 3, a later passage July 2
        kind = 'or27'
        raw = 'No. 62. Report of Col. W. battle of Gettysburg on July 1, 2, and 3. The march began on the morning of July 1. QUOTE here.'
        def record_at(self, off):
            return ('OR27-1-R062', 0, len(self.raw))
    n = dict(base, note='the report names July 1 earlier and no later day before the quote.')
    q = Src.raw.index('QUOTE')
    ok('FP3T_NEG_DAY_CLAIM: the claim before a quote that follows "July 1, 2, and 3" is a hit, a note that names the opening scope or a line whose own as_of is the day named is not',
       [c for c, _m in Q.line_findings(n, Src(), q)] == ['FP3T_NEG_DAY_CLAIM']
       and not Q.line_findings(dict(n, note="the opening sentence gives the scope as July 1, 2, and 3; the narrative names no later day before the quote."), Src(), q)
       and not Q.line_findings(dict(n, as_of='1863-07-01/1863-07-03'), Src(), q) and not Q.line_findings(n, Src(), 20)
       and not Q.line_findings(dict(n, note='x'), Src(), q))


def fp2p_tests():
    import kit_evidence_fp2p as Q
    import kit_evidence_rules as RU
    ok('FP2 lane P: the four rules are in the contract; all four are errors that a waiver can excuse (BASIS_KIND_NOT_NAMED promoted by DEC-PROMOTE-FP2)', all(c in dict(K.ERRORS) and c in RU.RULE_CODES for c in Q.CODES) and [RU.level(c) for c in Q.CODES] == ['error', 'error', 'error', 'error'])
    src = {'us-1c:0900': {'type': 'source', 'id': 'us-1c:0900', 'title': 'Two Reunions of the 142d Regiment, Pa. Vols. (Warren, 1890)'}}
    c = {'type': 'evidence', 'id': 'us-1c:0901', 'source_id': 'us-1c:0900', 'value': {'note': 'Warren, 1889, after the retreat'}}
    ok('FP2 CITATION_YEAR_MISMATCH: a year that differs from the title of the line\'s source is a hit, the title year is not', [x for x, _m in Q.line_findings(c, lines=src)] == ['CITATION_YEAR_MISMATCH'] and not Q.line_findings(dict(c, value={'note': 'Warren, 1890, after the retreat'}), lines=src))
    p = {'type': 'evidence', 'id': 'us-1c:0902', 'unit_id': 'u', 'field': 'officer', 'value': {'name': 'Dillon', 'event': 'other'}}
    o = {'type': 'evidence', 'id': 'us-1c:0903', 'unit_id': 'u', 'field': 'officer', 'value': {'name': 'Dillon', 'event': 'wounded'}, 'supersedes': 'us-1c:0902'}
    ls = {'us-1c:0902': p, 'us-1c:0903': o}
    ok('FP2 SUPERSEDES_OTHER_FACT: a supersession across two events of the man is a hit, the same event is not', [x for x, _m in Q.line_findings(o, lines=ls)] == ['SUPERSEDES_OTHER_FACT'] and not Q.line_findings(dict(o, value={'name': 'Richard S. Dillon', 'event': 'other'}), lines=ls))
    s = {'type': 'evidence', 'id': 'us-1c:0904', 'as_of': '1863-07-02/1863-07-03', 'note': 'The quoted passage and its anchors give no day; 2 July 1863 and 3 July 1863 are the span the statement describes, not a day the report prints near the quotation.',
         'as_of_basis': [{'day': '1863-07-02', 'offset': 1, 'text': 'a'}, {'day': '1863-07-03', 'offset': 2, 'text': 'b'}]}
    ok('FP2 SPAN_SENTENCE_DAYS_PRINTED: the template sentence beside a basis that prints both days is a hit, beside one day it is not', [x for x, _m in Q.line_findings(s)] == ['SPAN_SENTENCE_DAYS_PRINTED'] and not Q.line_findings(dict(s, as_of_basis=s['as_of_basis'][:1])))
    k = {'type': 'evidence', 'id': 'us-1c:0905', 'field': 'strength', 'basis': 'taken_into_action', 'quote': 'Three hundred and forty officers and enlisted men marched in the ranks of the regiment.'}
    ok('FP2 BASIS_KIND_NOT_NAMED: marched in the ranks under taken_into_action is a hit, estimate_in_report or a named kind is not', [x for x, _m in Q.line_findings(k)] == ['BASIS_KIND_NOT_NAMED'] and not Q.line_findings(dict(k, basis='estimate_in_report')) and not Q.line_findings(dict(k, quote='it numbered 17 officers when it entered the engagement')))


def qc25b_tests():
    import kit_evidence_qc25b as Q
    import kit_evidence_qc22a as Q22A
    import kit_evidence_rules as RU
    import kit_ocr_figuretoken as FT
    ok('QC-25 part A: the four rules are errors that a waiver can excuse', all(c in dict(K.ERRORS) and c in RU.RULE_CODES and RU.level(c) == 'error' for c in Q.CODES))
    d = {k: cue for k, _s, _y, cue in Q.dates_of('Col. Wister, 13 September 1863 (p. 334). The report of 31 August. The attack of July 2 and the as_of 2 to 3 July 1863.')}
    ok('QC-25 NOTE_REPORT_DATE_MISREAD: a date given as the date of a report is read in either order (13 September, August 31)', d.get('M:sep:13') and d.get('M:aug:31'))
    ok('QC-25 NOTE_REPORT_DATE_MISREAD: the day of a battle and the span of as_of are no dateline', not d.get('M:jul:2') and not d.get('M:jul:3'))
    path = 'qc25b-selftest'
    Q._STATE[path] = {1: [(1000, 5, 100, 311, 'Kice', 'Rice')]}
    Q25A = Q.Q25A
    text = 'x' * 990 + 'Major Kice, Nineteenth Massachusetts Volunteers, were wounded.' + 'y' * 20
    Q25A._STATE[('text', 1)] = text
    line = {'type': 'evidence', 'id': 'us-2c-2d3d:0900', 'source_id': 'OR27-1', 'offset': 994, 'quote': 'Major Kice, Nineteenth Massachusetts Volunteers, were wounded.', 'note': 'Hall.', 'value': {'name': 'Rice'}}
    hit = Q.name_findings(line, path, 994, 994 + len(line['quote']))
    ok('QC-25 NAME_TOKEN_MISREAD: a quote that holds the layer\'s word where the table marks it misread', [c for c, _m in hit] == ['NAME_TOKEN_MISREAD'])
    ok('QC-25 NAME_TOKEN_MISREAD: a note that names the layer\'s word as the misprint is no hit', not Q.name_findings(dict(line, note='The text layer prints Kice; the scan prints Rice.'), path, 994, 994 + len(line['quote'])))
    ok('QC-25 NAME_TOKEN_MISREAD: an ocr_corrected quote is the page\'s reading and no hit', not Q.name_findings(dict(line, quote_mode='ocr_corrected', quote='Major Rice, Nineteenth Massachusetts Volunteers, were wounded.'), path, 994, 994 + len(line['quote'])))
    ok('QC-25 NAME_TOKEN_MISREAD: the reading keeps the case of the layer\'s token', FT._case_like('HAREIS', 'harris') == 'HARRIS' and FT._case_like('Kice', 'rice') == 'Rice' and FT._case_like('E', 'R') == 'R')
    Q._STATE.pop(path, None)
    Q25A._STATE.pop(('text', 1), None)
    ok('QC-25 NOTE_UNIT_ATTRIBUTION: a brigade gloss that disagrees with the place of the unit\'s roster line', [c for c, _m in Q.unit_findings({'type': 'evidence', 'id': 'us-cav:0900', 'unit_id': 'u1', 'note': 'the address in the section of the First Pennsylvania Cavalry (Second Brigade, Second Division, Cavalry Corps)'},
                                                                  {'r': {'type': 'evidence', 'id': 'r', 'field': 'roster', 'unit_id': 'u1', 'value': {'place': 'First Brigade (McIntosh), Second Division'}}})] == ['NOTE_UNIT_ATTRIBUTION'])
    ok('QC-25 NOTE_UNIT_ATTRIBUTION: a division named for another unit is not read', not Q.unit_findings({'type': 'evidence', 'id': 'us-12c:0900', 'unit_id': 'u1', 'note': 'the 137th New York (Second Division) printed it'},
                                                                                                          {'r': {'type': 'evidence', 'id': 'r', 'field': 'roster', 'unit_id': 'u1', 'value': {'place': 'First Brigade, First Division'}}}))
    ok('QC-25 NOTE_TIME_OF_DAY_UNPRINTED: a time word tied to another day does not count as printed', not Q._prints_time('On the 4th, nine companies went out on picket in the evening.', 'evening', 2) and Q._prints_time('On the 2d the line formed in the evening.', 'evening', 2))
    ok('QC-25 NOTE_TIME_OF_DAY_UNPRINTED: an hour of the afternoon counts, an hour of the morning does not', Q._prints_time('the regiment arrived about 3 p. m.', 'afternoon', 2) and not Q._prints_time('the regiment arrived about 9 a. m.', 'afternoon', 2))
    row = {'type': 'evidence', 'id': 'us-1c:0900', 'unit_id': 'us-1c-3d-stannard-13vt', 'field': 'casualties', 'basis': 'casualty_return', 'as_of': '1863-07-01/1863-07-04', 'note': 'The return prints no day.'}
    ok('QC-25 RETURN_ROW_FIRST_DAY_LATE: a row of the Vermont brigade without the first day', [c for c, _m in Q22A.first_day_findings(row)] == ['RETURN_ROW_FIRST_DAY_LATE'])
    ok('QC-25 RETURN_ROW_FIRST_DAY_LATE: the sentence of the late arrival clears it', not Q22A.first_day_findings(dict(row, note='The brigade reached the field too late to take part in the battle of 1 July, so no loss of it is dated 1 July.')))


def qc24c_tests():
    import kit_evidence_qc24c as Q
    m = {'type': 'evidence', 'id': 'us-3c-2d:0900', 'unit_id': 'us-3c-2d-carr-11nj', 'field': 'strength', 'basis': 'taken_into_action', 'tier': 'documented', 'as_of': '1863-07-02', 'quote': 'Number engaged, 275 ;',
         'value': {'low': 275, 'high': 275, 'men': 'officers_and_men', 'scope': 'regiment'}}
    ok('QC-24 MEN_SPLIT_UNPRINTED: a figure of men engaged with no split printed', [c for c, _m in Q.line_findings(m)] == ['MEN_SPLIT_UNPRINTED'])
    ok('QC-24 MEN_SPLIT_UNPRINTED: not_stated is no hit', not Q.line_findings(dict(m, value=dict(m['value'], men='not_stated'))))
    ok('QC-24 MEN_SPLIT_UNPRINTED: a printed split (and its OCR form) is no hit', not Q.line_findings(dict(m, quote='about 160 ofiicers and men')) and not Q.line_findings(dict(m, quote='386, all told')))
    d = {'type': 'evidence', 'id': 'cs-art-3c:0900', 'unit_id': None, 'unit_name': 'Company A (Ross), Sumter Battalion', 'field': 'roster', 'basis': 'organization_table', 'tier': 'documented', 'as_of': '1863-07-01/1863-07-03',
         'quote': 'Company A, Capt. Hugh M. Ross.', 'value': {'designation': 'Company A, Sumter Battalion', 'kind': 'battery', 'place': 'Sumter Battalion (Lane)'}}
    ok('QC-24 DOC_TABLE_DESIGNATION_UNANCHORED: a battalion that only the heading prints', [c for c, _m in Q.line_findings(d)] == ['DOC_TABLE_DESIGNATION_UNANCHORED'])
    ok('QC-24 DOC_TABLE_DESIGNATION_UNANCHORED: the heading as an anchor, the name in value.detail, or an inferred line is no hit', not Q.line_findings(dict(d, anchor=[{'text': 'Artillery (Sumter Battalion). Maj. John Lane.', 'offset': 1}]))
       and not Q.line_findings(dict(d, value=dict(d['value'], detail='the Sumter Battalion is the heading above the row'))) and not Q.line_findings(dict(d, tier='inferred')))
    g = {'type': 'evidence', 'id': 'us-1c:0900', 'unit_id': 'us-1c-2d-baxter-90pa', 'field': 'arms', 'basis': 'state_volume', 'tier': 'inferred', 'as_of': '1863-07-01/1863-07-03', 'quote': 'altered smooth-bore muskets, which were not exchanged',
         'value': {'weapons': [{'printed': 'altered smooth-bore muskets', 'note': 'the catalog has no item for an altered, flintlock-converted smooth-bore musket'}]}}
    ok('QC-24 VALUE_NOTE_GLOSS: a catalog remark with a word the passage does not print', [c for c, _m in Q.line_findings(g)] == ['VALUE_NOTE_GLOSS'])
    ok('QC-24 VALUE_NOTE_GLOSS: the remark without the gloss is no hit', not Q.line_findings(dict(g, value={'weapons': [{'printed': 'altered smooth-bore muskets', 'note': 'the catalog has no item for altered smooth-bore muskets'}]})))
    k = {'type': 'evidence', 'id': 'us-1c:0901', 'unit_id': 'us-1c-3d-stone-150pa', 'field': 'dress', 'basis': 'regimental_history', 'tier': 'inferred', 'as_of': '1863-07-01', 'quote': 'shelter-tent', 'value': {'items': [{'printed': 'shelter-tent', 'note': 'the kit marks the shelter half as unlikely in July 1863'}]}}
    ok('QC-24 VALUE_NOTE_GLOSS: a statement about what the kit marks', [c for c, _m in Q.line_findings(k)] == ['VALUE_NOTE_GLOSS'])


def qc25c_tests():
    import kit_evidence_qc25c as Q
    r = {'type': 'evidence', 'id': 'us-art-corps:0900', 'unit_id': 'us-3c-art-4ny', 'field': 'casualties', 'basis': 'report_statement', 'tier': 'documented', 'as_of': '1863-07-02', 'quote': 'the loss of 2 brave men and the wounding of 10 privates',
         'value': {'killed': {'total': 2}, 'wounded': {'total': 10}, 'missing': {}, 'total': None, 'period': '1863-07-02', 'scope': 'battery'}, 'note': "Captain Smith's report; the return gives 13 (2 killed, 10 wounded, 1 missing)."}
    ok('QC-25 REPORT_RETURN_NO_KEY: the return gives another total and no key', [c for c, _m in Q.line_findings(r)] == ['REPORT_RETURN_NO_KEY'])
    ok('QC-25 REPORT_RETURN_NO_KEY: a conflict key, a distinct_basis or the same figure is no hit', not Q.line_findings(dict(r, conflict={'key': 'us-3c-art-4ny|casualties|loss-at-gettysburg', 'alt': 'B'}))
       and not Q.line_findings(dict(r, distinct_basis='the report counts the killed and the wounded and prints no missing: they agree on every kind they share'))
       and not Q.line_findings(dict(r, note='the return gives the same 12 (2 killed, 10 wounded).')))
    ok('QC-25 REPORT_RETURN_NO_KEY: a return row is not read', not Q.line_findings(dict(r, basis='casualty_return')))
    t = {'type': 'evidence', 'id': 'cs-anderson:0900', 'unit_id': 'cs-3c-anderson-mahone-12va', 'field': 'commander', 'basis': 'organization_table', 'tier': 'inferred', 'as_of': '1863-07-01/1863-07-03', 'source_id': 'OR27-2',
         'report_id': 'OR27-2-R424', 'offset': 1100881, 'quote': '12th Virginia, Col. D. A. Weisiger.', 'value': {'name': 'D. A. Weisiger', 'rank': 'Colonel', 'order': 1}}
    s = dict(t, id='cs-anderson:0901', field='roster', tier='documented', value={'designation': '12th Virginia'})
    ok('QC-25 TIER_SIBLING_QUOTE: an inferred row beside a documented row of the same quote', [c for c, _m in Q.line_findings(t, {t['id']: t, s['id']: s})] == ['TIER_SIBLING_QUOTE'])
    ok('QC-25 TIER_SIBLING_QUOTE: documented, another day or no file is no hit', not Q.line_findings(dict(t, tier='documented'), {t['id']: t, s['id']: s}) and not Q.line_findings(dict(t, as_of='1863-06-14'), {t['id']: dict(t, as_of='1863-06-14'), s['id']: s})
       and not Q.line_findings(t))
    a = {'type': 'evidence', 'id': 'cs-anderson:0902', 'unit_id': 'cs-3c-anderson-wright', 'field': 'commander', 'basis': 'report_text', 'tier': 'documented', 'as_of': '1863-07-23', 'quote': "Wright's brigade, under command of Colonel Walker",
         'value': {'name': 'Walker', 'rank': 'Colonel', 'order': 4, 'change': {'event': 'assumed_command', 'date': '1863-07-23', 'detail': 'detached to Manassas Gap'}}}
    ok('QC-25 ASSUMED_COMMAND_UNPRINTED: a dated assuming that the quote does not print', [c for c, _m in Q.line_findings(a)] == ['ASSUMED_COMMAND_UNPRINTED'])
    ok('QC-25 ASSUMED_COMMAND_UNPRINTED: event other, an undated succession or a printed devolving is no hit', not Q.line_findings(dict(a, value=dict(a['value'], change={'event': 'other', 'date': '1863-07-23'})))
       and not Q.line_findings(dict(a, tier='inferred', value=dict(a['value'], change={'event': 'assumed_command', 'date': None}))) and not Q.line_findings(dict(a, quote='the command devolved upon Captain McCurry')))


def qc23b_tests():
    import kit_evidence_qc23b as Q
    b = {'type': 'evidence', 'id': 'us-2c-2d3d:0900', 'field': 'dress', 'kit_field': 'badge', 'tier': 'inferred', 'as_of': '1863-01-25/1863-04-27',
         'value': {'items': [{'printed': 'a clover-leaf (trefoil) of white cloth sewed on the cap', 'item_id': 'badge_II_white', 'share': 'all'}]}}
    ok('QC-23 BADGE_BEFORE_CIRCULAR: a corps badge whose span begins before the circular of 21 March 1863', any(c == 'BADGE_BEFORE_CIRCULAR' for c, _m in Q.line_findings(b)))
    ok('QC-23 BADGE_BEFORE_CIRCULAR: a span that begins on 21 March 1863 is not a hit', not Q.line_findings(dict(b, as_of='1863-03-21/1863-04-27')))
    ok('QC-23 BADGE_BEFORE_CIRCULAR: a dress line that is no corps badge is not read', not Q.line_findings(dict(b, kit_field='coat', value={'items': [{'printed': 'a green band', 'item_id': None}]})))
    m = {'type': 'evidence', 'id': 'us-3c-2d:0900', 'field': 'strength', 'basis': 'taken_into_action', 'tier': 'documented', 'as_of': '1863-07-02/1863-07-03',
         'quote': 'The strength of the brigade at the commencement of the action was 1,837 officers and men'}
    ok('QC-23 MOMENT_SPAN_WIDE: a figure at the commencement of the action carried on two days', any(c == 'MOMENT_SPAN_WIDE' for c, _m in Q.line_findings(m)))
    ok('QC-23 MOMENT_SPAN_WIDE: the same figure on one day is not a hit', not Q.line_findings(dict(m, as_of='1863-07-02')))
    ok('QC-23 MOMENT_SPAN_WIDE: a figure that names no moment is not a hit', not Q.line_findings(dict(m, quote='The brigade numbered 1,837 officers and men in the battle')))
    e = {'unit_id': 'us-2c-art-1rib', 'name': '1st RI B', 'level': 'battery', 'search_terms': ['1st Rhode Island', 'First Rhode Island', 'Battery A', 'Battery B', "Perrin's"], 'current': {'commander': 'T. F. Brown wounded; Perrin'}}
    q = {'type': 'evidence', 'id': 'us-art-corps:0900', 'unit_id': 'us-2c-art-1rib', 'field': 'casualties', 'basis': 'state_volume', 'tier': 'documented', 'quote': 'Our casualties of July 2d were one officer wounded, three men killed',
         'anchor': [{'text': '1863.] FIRST RHODE ISLAND LIGHT ARTILLERY. 203', 'offset': 5}]}
    ok('QC-23 DOC_BATTERY_UNNAMED: a quote and an anchor that name the regiment and not the battery', any(c == 'DOC_BATTERY_UNNAMED' for c, _m in Q.line_findings(q, e)))
    ok('QC-23 DOC_BATTERY_UNNAMED: an anchor that prints the head of the battery is not a hit', not Q.line_findings(dict(q, anchor=q['anchor'] + [{'text': '204 HISTORY OF BATTERY B,', 'offset': 9}]), e))
    ok('QC-23 DOC_BATTERY_UNNAMED: the commander of the battery in the quote is not a hit', not Q.line_findings(dict(q, quote="Brown's battery lost three men killed"), e))
    ok('QC-23 DOC_BATTERY_UNNAMED: a list of letters before the regiment is read', not Q.line_findings(dict(q, anchor=[{'text': 'F and B, First Rhode Island Artillery', 'offset': 5}]), e))
    ok('QC-23 DOC_BATTERY_UNNAMED: tier inferred is not read', not Q.line_findings(dict(q, tier='inferred'), e))
    import kit_day_probe as DP
    ok('QC-23 probe tier R: the clean title of the index names the regiment the OCR title garbles', DP.report_unit_match('Report of Col. Andrew H. Tippin, Sioety-eighth Pennsylvania In- fantry.', 'Col. Andrew H. Tippin, Sixty-eighth Pennsylvania Infantry.', 'report', {68}, 'pa'))
    ok('QC-23 probe tier R: a report of a brigade is no regiment\'s report', not DP.report_unit_match('', 'Brig. Gen. C. K. Graham, commanding Third Brigade.', 'report', {68}, 'pa'))
    ok('QC-23 probe: a relative day word opens the next day', DP.day_sections_seq('On July 2 we engaged the enemy, fired and charged; many were killed and wounded.\n\nEarly upon the following morning we moved to the rear.')[3] <= 2)


def qc26b_tests():
    import kit_evidence_qc26b as Q
    n = {'type': 'evidence', 'id': 'army-hq:0900', 'unit_id': 'default.union.infantry', 'field': 'dress', 'tier': 'inferred', 'basis': 'report_text',
         'note': 'Report of the chief quartermaster of the Third Corps, 24 May 1863, on the Chancellorsville marches: the men were limited to one great-coat. Inferred.'}
    ok('QC-26 NULL_ASOF_DATED_NOTE: no as_of and a note that dates the report', [c for c, _m in Q.line_findings(n)] == ['NULL_ASOF_DATED_NOTE'])
    ok('QC-26 NULL_ASOF_DATED_NOTE: an as_of, or a note that says the line carries no day, is no hit', not Q.line_findings(dict(n, as_of='1863-04-29/1863-05-24'))
       and not Q.line_findings(dict(n, note=n['note'] + ' The report prints no day for the state, so the line carries no as_of.')))
    ok('QC-26 NULL_ASOF_DATED_NOTE: a date beyond the first 160 characters (another paper) is not read', not Q.line_findings(dict(n, note='Haskell on the hospitals: ' + 'x' * 160 + ' the circular of 24 March 1862.')))
    c = {'type': 'evidence', 'id': 'cs-heth:0900', 'unit_id': 'cs-3c-heth-pettigrew-26nc', 'field': 'commander', 'basis': 'organization_table', 'tier': 'inferred', 'as_of': '1863-07-01/1863-07-03',
         'quote': 'Col. Henry K. Burgwyn, jr.', 'value': {'name': 'Henry K. Burgwyn, jr.', 'rank': 'Colonel', 'order': 1},
         'anchor': [{'text': 'Cul. Collett Leventhorpe. 26th North Carolina: Col. Henry K. Burgwyn, jr. Capt. H. C. Albright. 47th North Carolina,', 'offset': 5}],
         'note': "The unit's designation (26th North Carolina) is printed in the row just before the quote; the quote begins at the person, so the line is inferred from the table position."}
    e = {'unit_id': 'cs-3c-heth-pettigrew-26nc', 'name': '26th NC', 'level': 'regiment', 'search_terms': ['26th North Carolina']}
    ok('QC-26 TIER_COMMANDER_ANCHORED: an anchor that holds the man beside the unit of an inferred table commander', [x for x, _m in Q.line_findings(c, e)] == ['TIER_COMMANDER_ANCHORED'])
    ok('QC-26 TIER_COMMANDER_ANCHORED: documented, another note or an anchor without the unit is no hit', not Q.line_findings(dict(c, tier='documented'), e) and not Q.line_findings(dict(c, note='The quote does not hold the commander.'), e)
       and not Q.line_findings(dict(c, anchor=[{'text': 'Col. Henry K. Burgwyn, jr. Capt. H. C. Albright.', 'offset': 5}]), e))
    a = {'type': 'evidence', 'id': 'cs-hood:0900', 'unit_id': 'cs-1c-hood-law-4al', 'field': 'casualties', 'basis': 'report_statement', 'tier': 'documented', 'as_of': '1863-07-01/1863-07-03',
         'note': "Footnote of the Addenda return (p. 339): 'According to regimental reports, the total loss was' (killed, wounded and missing together; no division by kind). The list names the Fourth Alabama with 87."}
    ok('QC-26 ADDENDA_FOOTNOTE_OWN_REPORT: a documented footnote line of the Addenda return that names no report', [x for x, _m in Q.line_findings(a)] == ['ADDENDA_FOOTNOTE_OWN_REPORT'])
    ok('QC-26 ADDENDA_FOOTNOTE_OWN_REPORT: inferred, the footnote that prints no day and the regiment\'s own report named is no hit', not Q.line_findings(dict(a, tier='inferred', as_of='1863-07-02/1863-07-03',
       note=a['note'] + " The footnote prints no day; the span is read from the regiment's own report (Lieut. Col. Scruggs, OR27-2-R443 pp. 391-392).")))


def qc27b_tests():
    import kit_evidence_qc27b as Q
    d = {'type': 'evidence', 'id': 'us-5c:0900', 'unit_id': 'us-5c-1d-vincent-20me', 'field': 'dress', 'kit_field': 'flag_or_instrument', 'basis': 'state_volume', 'tier': 'inferred', 'as_of': '1863-07-01/1863-07-03',
         'quote': 'At one moment it looked as if the colors of the Twentieth Maine must be lost.', 'anchor': [{'text': 'the Color-Sergeant was standing his ground', 'offset': 5}], 'note': 'The passage prints no day.'}
    ok('QC-27 ASOF_BEFORE_LEDGER_ARRIVAL: a flag line of the Fifth Corps that begins on 1 July', [x for x, _m in Q.line_findings(d)] == ['ASOF_BEFORE_LEDGER_ARRIVAL'])
    ok('QC-27 ASOF_BEFORE_LEDGER_ARRIVAL: the day of arrival, a table row, or a first day that an anchor prints is no hit', not Q.line_findings(dict(d, as_of='1863-07-02')) and not Q.line_findings(dict(d, basis='organization_table'))
       and not Q.line_findings(dict(d, anchor=[{'text': 'On the evening of July 1 the regiment lay at Hanover', 'offset': 5}])))
    ok('QC-27 ASOF_BEFORE_LEDGER_ARRIVAL: an event floor or a named-period convention is no gate', 'us-1c-3d-stannard' not in Q.gates() and 'cs-1c-pickett' not in Q.gates() and not Q.line_findings(dict(d, unit_id='us-1c-3d-stannard-13vt')))
    a = {'type': 'evidence', 'id': 'us-cav:0900', 'unit_id': 'us-cav-2d-mcintosh-1pa', 'field': 'arms', 'basis': 'state_volume', 'tier': 'inferred', 'as_of': '1863-07-16',
         'quote': 'the balance of the regiment present, consisting of company A; B; E and F, remained mounted with drawn sabers', 'value': {'weapons': [{'printed': 'drawn sabers', 'weapon_id': None, 'share': None}]}}
    ok('QC-27 WEAPONS_COMPANIES_UNCARRIED: a quote that prints companies and a weapons item without them', [x for x, _m in Q.line_findings(a)] == ['WEAPONS_COMPANIES_UNCARRIED'])
    ok('QC-27 WEAPONS_COMPANIES_UNCARRIED: the companies carried, or no companies in the quote, is no hit', not Q.line_findings(dict(a, value={'weapons': [{'printed': 'drawn sabers', 'companies': 'A, B, E and F'}]}))
       and not Q.line_findings(dict(a, quote='the balance of the regiment present remained mounted with drawn sabers')))
    old = {'type': 'evidence', 'id': 'us-1c:0398', 'quote': 'It lost on THIS field, KILLED 11 OUT OF 275 ENGAGED.', 'value': {'note': 'Monument inscription; per the volume, present for duty at the last roll-call before the battle.'},
           'note': "the volume says elsewhere that the inscription's numbers are those present for duty at the last roll-call before the battle, and that its list of participants has 100 men and 6 officers more."}
    new = {'type': 'evidence', 'id': 'us-1c:0463', 'supersedes': 'us-1c:0398', 'value': {'note': 'the inscription of the position marker; Fox prints 248 (B).'}, 'note': ''}
    ok('QC-27 SUPERSEDE_CAVEAT_LOST: a superseding line that drops the caveat of the line it supersedes', [x for x, _m in Q.line_findings(new, {'us-1c:0398': old, 'us-1c:0463': new})] == ['SUPERSEDE_CAVEAT_LOST'])
    ok('QC-27 SUPERSEDE_CAVEAT_LOST: the caveat carried is no hit', not Q.line_findings(dict(new, note='The volume says (p. 58) that the numbers are those present for duty at the last roll-call before the battle; the list has 100 men and 6 officers more.'), {'us-1c:0398': old}))
    raw = 'Colonel Smith was mortally wounded. Very respectfully, your obedient servant,\n\nJOS. R. DAVIS,\nColonel.\n\nHeadquarters, August 22, 1863. Pettigrew moved to the front.'
    o = {'type': 'evidence', 'id': 'cs-heth:0900', 'basis': 'report_text', 'anchor': [{'text': 'Pettigrew moved to the front', 'offset': raw.index('Pettigrew')}]}
    ok('QC-27 ANCHOR_AFTER_SIGNATURE: an anchor behind the signature of the report of the quote', [x for x, _m in Q.line_findings(o, None, raw, 0, 33)] == ['ANCHOR_AFTER_SIGNATURE'])
    ok('QC-27 ANCHOR_AFTER_SIGNATURE: an anchor before the signature is no hit', not Q.line_findings(dict(o, anchor=[{'text': 'Colonel Smith', 'offset': 0}]), None, raw, 17, 33))


def main():
    tests()
    qc16_tests()
    qc17_tests()
    qc18b_tests()
    qc19a_tests()
    qc19b_tests()
    qc20a_tests()
    qc20b_tests()
    qc21a_tests()
    qc22a_tests()
    qc23a_tests()
    qc24a_tests()
    qc22b_tests()
    qc23b_tests()
    qc23c_tests()
    qc24b_tests()
    qc25a_tests()
    qc25b_tests()
    qc26a_tests()
    qc27a_tests()
    fp1e_tests()
    qc27c_tests()
    fp1g_tests()
    fp1a_tests()
    fp1h_tests()
    fp2s_tests()
    fp2v_tests()
    fp2z_tests()
    fp5p_tests()
    fp6p_tests()
    fp7p_tests()
    fp7ba_tests()
    fp7bc_tests()
    fp7br2_tests()
    fp8a_tests()
    fp8b_tests()
    fp8c_tests()
    fp8r3_tests()
    fp9_tests()
    fp2c3_tests()
    fp2d1_tests()
    fp2aa_tests()
    fp2d3_tests()
    fp2e1_tests()
    fp2f1_tests()
    fp2e3_tests()
    fp2f2_tests()
    fp2f3_tests()
    fp7bb_tests()
    fp2c2_tests()
    fp2c4_tests()
    fp2y_tests()
    fp2c5_tests()
    fp2d2_tests()
    fp2e2_tests()
    fp2x2_tests()
    fp2u_tests()
    fp2c1_tests()
    fp2w_tests()
    fp2q_tests()
    fp2r_tests()
    fp1b_tests()
    fp1d_tests()
    fp1f_tests()
    fp1c_tests()
    fp2p_tests()
    fp2t_tests()
    qc24c_tests()
    qc25c_tests()
    qc26b_tests()
    qc27b_tests()
    qc18_tests()
    plan_tests()
    try:
        import kit_overrides_selftest as OT
        OT.run(ok)
    except ImportError:
        pass
    print('\n%d checks, %d failed' % (N[0], len(FAILS)))
    for f in FAILS:
        print('  FAILED:', f)
    return 1 if FAILS else 0


if __name__ == '__main__':
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    sys.exit(main())
