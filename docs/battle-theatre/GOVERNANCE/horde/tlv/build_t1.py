"""Builds GOVERNANCE/timeline_decomposition/tlv-t1-<n>.jsonl for the T1 series from the decomposition tables (decomp_t1_*.py); the builder of build_t2.py, plus a refusal
of any record whose search record was left unread. Run: python3 -I docs/battle-theatre/GOVERNANCE/horde/tlv/build_t1.py tlv-t1-1 decomp_t1_01a decomp_t1_01b ..."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_t2, decomp_lib as D

_rec = D.R.record
# wording of the working record that must not be carried into a shipped record (the quotation and its reading are never touched)
CLEAN = [(re.compile(r'was quoted by the shard for the neighbouring rows'), 'was quoted in the source check for the neighbouring rows'), (re.compile(r'as quoted in the shard evidence'), 'as quoted in the source check'), (re.compile(r'the shard evidence for (T\d-\d+)'), r'the source check of \1'), (re.compile(r'horde/tl-\d+/closeout/tools/sunpos\.py'), 'the closing computation'), (re.compile(r'horde/tl-\d+/closeout/astro_check\.py and horde/tl-\d+/astro_check\.json'), 'the astronomical check'), (re.compile(r'horde/[^\s,;)]+'), 'the project record'), (re.compile(r'; line of the web workstream[^)]*'), ''), (re.compile(r'saved by the web-evidence workstream'), 'saved from the web evidence'), (re.compile(r'web-evidence workstream'), 'web evidence')]


def _clean(o, key=None):
    if isinstance(o, dict):
        return {k: (v if k in ('quote', 'reading') else _clean(v, k)) for k, v in o.items()}
    if isinstance(o, list):
        return [_clean(v, key) for v in o]
    if isinstance(o, str):
        for rx, rep in CLEAN:
            o = rx.sub(rep, o)
    return o


def _checked(self, lane='tlv-01'):
    for s in self.searched:
        if 'UNREAD' in (s.get('result') or ''):
            raise SystemExit('%s: a search record is unread (%r)' % (self.id, s['pattern']))
    rec = _rec(self, lane)
    return _clean(rec)


D.R.record = _checked

if __name__ == '__main__':
    build_t2.main(sys.argv[1], sys.argv[2:])
