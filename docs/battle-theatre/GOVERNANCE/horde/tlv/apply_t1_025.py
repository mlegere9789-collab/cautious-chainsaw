"""Re-scope of the correction record of T1-025 to its seed claim (task DEC-DELEG-K, 2026-12-20), dry-run through the merge rule before it is written.

Seed row: "Jun 28 early morning | Frederick, MD | Army of the Potomac | Meade assumes command (had led V Corps; Sykes takes V Corps) | documented | Hour not stated".
The QC of 2026-11-24 demoted the row because the record's own claim added an hour (delivery about 03:00, headquarters reached just after daylight) and
a camp (Ballinger's Creek) that rest on MEADE-LL-v2 only (secondary). Those are not in the seed claim (the seed says the hour is not stated). They are
taken out of the sub-claims and kept visible as `context_not_claimed` (unverified); the seed claim itself is carried by Meade's own dispatch of
Jun 28, 7 a.m. from Frederick, Hancock's report and the Itinerary of the Army of the Potomac, all in OR27 vol. 1.
Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/apply_t1_025.py [--write]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import tl_cite_text as T, tl_group_edit as E

OR1 = os.path.join(ROOT, 'tmp', 'library', 'or27', 'cu31924077699761_djvu.txt')


def main(write):
    rows = E.load('tl-01')
    r = next(x for x in rows if x['id'] == 'T1-025')
    old = {c['key']: c for c in r['citations']}
    f = T.cite_text(OR1, ["Frederick, Md., Jime 28, 1863—7 a. m. (Received 10 a. m.)", "The order placing me in command of this army is received. As_ a soldier, I obey it"],
                    'meade7f', 'OR27', 'Official Records Ser.I vol.27', '61', 'running heads of the OCR text (tools/bt/or27_pages.py)', pick=0)
    f.update({'part': 1, 'report_id': 'OR27-1-R006', 'author': 'Maj. Gen. George G. Meade', 'source_class': 'official report, order or dispatch of 1863 (printed 1889)',
              'note': 'The OCR prints the month of the heading as Jime; the heading is "Frederick, Md., June 28, 1863, 7 a. m. (Received 10 a. m.)". Meade writes from Frederick.'})
    keep = [f, old['hancock_assumed'], old['it_sykes']]
    r['verdict'] = 'confirmed'
    r['corrected_claim'] = {
        'event': 'Meade assumes command of the Army of the Potomac (Jun 28, by 07:00; the hour is not stated); Sykes takes the V Corps',
        'unit': 'Army of the Potomac: Maj. Gen. G. G. Meade (had commanded the V Corps), Maj. Gen. G. Sykes takes the V Corps',
        'place': 'Frederick, Md.',
        'time_window': {'text': 'Jun 28, early morning, by 07:00 (Meade\'s dispatch of 7 a.m. from Frederick says the order placing him in command is received and obeyed); the hour is not stated (the seed says so)',
                        'start': None, 'end': '1863-06-28T07:00',
                        'basis': 'End: Meade OR27-1-R006 p.61 (heading and text of the 7 a.m. dispatch); Hancock OR27-1-R076 p.367 ("that day assumed command"). No start: no contemporaneous source gives the hour of delivery or of assumption.'},
        'text': 'On Jun 28, 1863, at Frederick, Md., Meade acknowledged and obeyed the order placing him in command of the Army of the Potomac (dispatch of 7 a.m., received 10 a.m.); Hancock writes that Meade "had that day assumed command of the army"; the Itinerary records that he relinquished the Fifth Corps to Maj. Gen. Sykes and assumed command of the Army of the Potomac, relieving Maj. Gen. Hooker. The hour of the assumption is not stated in the sources held (the seed row says so).',
        'tier': 'documented',
        'context_not_claimed': ['Delivery of the order by Col. Hardie at about 03:00 and arrival at Hooker\'s headquarters just after daylight (MEADE-LL-v2, secondary: Meade\'s son, 1913): not part of the seed claim, no contemporaneous source, NOT verified here.',
                                'Meade\'s camp at Ballinger\'s Creek near Frederick on the afternoon of Jun 27 (MEADE-LL-v2, secondary): not part of the seed claim, NOT verified here.'],
        'marking': 'the hour is shown as not stated; the secondary context is not drawn as documented'}
    r['sub_claims'] = [
        {'n': 1, 'claim': "Meade's dispatch to Halleck, headed Frederick, Md., Jun 28, 1863, 7 a. m. (received 10 a. m.): the order placing him in command of the army is received and obeyed", 'tier': 'documented', 'support': 'supported', 'citations': ['meade7f']},
        {'n': 2, 'claim': 'Hancock: on the morning of Jun 28 the Second Corps was ordered into camp near Monocacy Junction by Maj. Gen. Meade, who had that day assumed command of the army', 'tier': 'documented', 'support': 'supported', 'citations': ['hancock_assumed']},
        {'n': 3, 'claim': 'Meade relinquished command of the Fifth Corps to Maj. Gen. George Sykes and assumed command of the Army of the Potomac, relieving Maj. Gen. Joseph Hooker', 'tier': 'documented', 'support': 'supported', 'citations': ['it_sykes']}]
    r['citations'] = keep
    r['remains_unsupported'] = []
    r['recheck_applied'] = (r.get('recheck_applied') or '') + (' || Re-scoped 2026-12-20 (task DEC-DELEG-K, tools/bt/tl_cite_text.py, horde/tlv/apply_t1_025.py): the QC finding of 2026-11-24 '
        '(03:00 and just-after-daylight rest on MEADE-LL-v2 only) is answered by taking those two items out of the claim, not by relabelling them: the seed claim says "Hour not stated", '
        'so they were additions of the shard; they are kept in corrected_claim.context_not_claimed as unverified secondary context. The three remaining sub-claims are OR27 passages re-found at their stored offsets.')
    r['searched'] = (r.get('searched') or []) + ['2026-12-20: OR27 part 1 "placing me in command of this army" -> 1 hit (R006 p.61, heading Frederick, Md., Jun 28 7 a.m.); "assume command of the Army of the Potomac" -> the Itinerary footnote only']
    st = E.dry_status('tl-01', rows)
    print('T1-025', st['T1-025'])
    if write and st['T1-025'][0] == 'verified':
        p = os.path.join(E.CORR, 'tl-01.jsonl')
        with open(p + '.tmpwrite', 'w', encoding='utf-8', newline='') as fh:
            for x in rows:
                fh.write(json.dumps(x, ensure_ascii=False) + '\n')
        os.replace(p + '.tmpwrite', p)
        print('written')
    return st['T1-025'][0] == 'verified'


if __name__ == '__main__':
    sys.exit(0 if main('--write' in sys.argv) else 1)
