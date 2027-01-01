import os, subprocess, sys, json, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_strength_search as S


def test_designation_regex():
    rx = S.designation_regex('8th SC')
    assert rx.search('the 8th South Carolina went') and rx.search('8th S. C. regiment')
    assert not rx.search('the 18th South Carolina')
    assert S.designation_regex('Cobb\'s Legion') is None


def test_dickert_line_in_group_file():
    lines = [json.loads(l) for l in open(os.path.join(ROOT, 'docs/battle-theatre/kit/evidence/cs-mclaws.jsonl'), encoding='utf-8')]
    ev = next(l for l in lines if l['id'] == 'cs-mclaws:0177')
    assert ev['value']['low'] == 215 and ev['tier'] == 'inferred' and ev['printed_page'] == 239
    src = next(l for l in lines if l['id'] == ev['source_id'])
    assert src['class'] == 'regimental_or_state_history'
    assert os.path.exists(os.path.join(ROOT, 'docs/battle-theatre/kit/evidence/strength_search_candidates.json'))
