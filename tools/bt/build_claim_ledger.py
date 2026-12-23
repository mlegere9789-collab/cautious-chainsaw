#!/usr/bin/env python3
"""Section P claim ledger (R21, gate Q19.7): builds docs/battle-theatre/GOVERNANCE/claim_ledger.json from the records that already exist.

    python3 -I tools/bt/build_claim_ledger.py            build (skipped when the content hash of every input is unchanged)
    python3 -I tools/bt/build_claim_ledger.py --force    rebuild even when the hash is unchanged
    python3 -I tools/bt/build_claim_ledger.py --check    no write: exit 1 unless the file is current for its inputs AND every span of it re-finds its quote

Inputs (read-only; nothing is invented, no source is re-read for a new claim, only the stored quotes are re-found):
  kit evidence    docs/battle-theatre/kit/evidence/<group>.jsonl      evidence lines: source id, offset, quote
  timeline        GOVERNANCE/timeline_corrections/*.jsonl            sub_claims with citations (source, offset, quote)
  conflicts       GOVERNANCE/conflicts/resolutions/C-*.json          position support (source, text_offset, quote)
  positions       history/positions/positions_[A-E].jsonl            report id, printed page, quote (offset re-found inside the report)
  library         GOVERNANCE/library/adopted_sources_2026-12-20.json and adopted_quotations_2026-12-20.jsonl (DEC-LIB-ADOPT): the ledger members restored by hash after the container
                  replacement (declared as sources of the finder), the live pages adopted as new dated sources <ID>@2026-12-20 and the quotations that moved to them; a record that cites
                  the old id is not edited: its quotation is moved only where adopted_quotations says it re-found verbatim (the span then carries moved_from), a source that is NOT HELD
                  reads as 'NOT HELD' (never as a missing registry entry)
Not read yet (listed in meta.inputs_not_read, never silently dropped): register entries, rosters, troop maps, day positions, vegetation and memorial claims.

Tables (P.2): claims (one row per atomic claim), claim_support (one row per span of a claim), conflicts (the claims that disagree, from the resolutions).
A span is {text_id, offset, length, page, record_id, quote}: offset/length are character offsets in the stored text; quote is re-found by Source.locate (the kit
quote checker, tools/bt/kit_evidence_lib.py). A claim with no re-findable span is kept with span null and status 'no-span' with its reason, and counted.
independence_group: the witness group the record states (conflict support `group`); otherwise 'src:<source id>' with independence_basis 'source_id_only',
which is NOT a finding of independence (Q19.3 reads the Source Manifest, not this field). Deterministic: no clock, sorted rows."""
import bisect
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import kit_evidence_lib as K  # noqa: E402

ROOT = K.ROOT
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
GOV = os.path.join(BT, 'GOVERNANCE')
OUT = os.path.join(GOV, 'claim_ledger.json')
ADOPT_SRC = os.path.join(GOV, 'library', 'adopted_sources_2026-12-20.json')
ADOPT_Q = os.path.join(GOV, 'library', 'adopted_quotations_2026-12-20.jsonl')
VERSION = 1
SCHEMA = 'claim-ledger-1'
INPUTS_NOT_READ = ['register entries (GOVERNANCE/register)', 'rosters', 'troop-map claims', 'day positions', 'vegetation and memorial claims', 'evidence_corrections (fence, terrain, web lookups)']


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, '/')


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def input_files():
    fs = sorted(glob.glob(os.path.join(BT, 'kit', 'evidence', '*.jsonl')))
    fs += sorted(glob.glob(os.path.join(GOV, 'timeline_corrections', '*.jsonl')))
    fs += sorted(glob.glob(os.path.join(GOV, 'conflicts', 'resolutions', 'C-*.json')))
    fs += sorted(glob.glob(os.path.join(BT, 'history', 'positions', 'positions_[A-E].jsonl')))
    fs.append(os.path.join(BT, 'kit', 'evidence', 'sources.json'))
    fs += [f for f in (ADOPT_SRC, ADOPT_Q) if os.path.exists(f)]
    return fs


_ADOPT = {}


def adoption():
    """(declared sources, not-held ids, moves) of the library records of 2026-12-20; empty when the records do not exist.
    declared: id -> {title, class, local_path, sha256} for the restored members and the adopted dated sources; not_held: old id -> the id that replaced it;
    moves: (file, record id, key) -> the line of adopted_quotations (outcome moved, source_text_changed_quotation_no_longer_found, page_not_held)."""
    if 'a' in _ADOPT:
        return _ADOPT['a']
    declared, not_held, moves = {}, {}, {}
    if os.path.exists(ADOPT_SRC):
        with open(ADOPT_SRC, encoding='utf-8') as f:
            d = json.load(f)
        for r in d.get('restored', []):
            declared[r['id']] = {'title': r.get('title'), 'class': r.get('class'), 'local_path': r['text_path'], 'sha256': r['text_sha256']}
        for a in d.get('adopted', []):
            declared[a['id']] = {'title': a.get('title'), 'class': a.get('class'), 'local_path': a['text_path'], 'sha256': a['text_sha256']}
            not_held[a['replaces']] = a['id']
    if os.path.exists(ADOPT_Q):
        for n, o in jl(ADOPT_Q):
            moves.setdefault((o['file'], o.get('record'), o.get('key')), o)
    _ADOPT['a'] = (declared, not_held, moves)
    return _ADOPT['a']


def input_hash(files=None):
    h = hashlib.sha256()
    h.update(('%s|%d' % (SCHEMA, VERSION)).encode())
    h.update(open(__file__, 'rb').read())
    for p in files or input_files():
        h.update(rel(p).encode())
        h.update(open(p, 'rb').read())
    return h.hexdigest()


def jl(path):
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if line:
                try:
                    yield n, json.loads(line)
                except ValueError:
                    continue


# ---------------------------------------------------------------------------------------------------------------- spans
def root_group(sid):
    return 'src:OR27' if re.match(r'^OR27(-\d)?$', sid or '') else 'src:%s' % sid


def split_quote(q):
    """A quote with ellipses is several fragments; each must be re-found (same rule as merge_timeline_verification.check_quote)."""
    parts = [p.strip() for p in re.split(r'\s*(?:\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…)\s*', q or '') if K.norm(p)]      # '[...]' (the ellipsis of the conflict resolutions) too
    return parts


class Finder:
    def __init__(self, declared):
        self.declared = declared
        self.bad = {}

    def source(self, sid):
        if sid in self.bad:
            raise self.bad[sid]
        nh = adoption()[1]
        if sid in nh and sid not in self.declared:
            self.bad[sid] = LookupError('source %s is NOT HELD (its page changed upstream; adopted as %s on 2026-12-20, DEC-LIB-ADOPT); the quotation of the old id is not re-read' % (sid, nh[sid]))
            raise self.bad[sid]
        try:
            src = K.get_source(sid, dict(adoption()[0], **self.declared))
            lim = int(os.environ.get('KIT_LOW_MEM') or 0)       # dry-run helper: keep at most KIT_LOW_MEM held source texts (oldest dropped, re-read on need); the output does not change, the peak RSS does (unbounded otherwise: over 9 GB)
            while lim and len(K._SRC) > lim:
                K._SRC.pop(next(iter(K._SRC)))
            return src
        except KeyError:
            e = LookupError('source id %s is in no registry or declared source' % sid)
        except FileNotFoundError:
            e = LookupError('source text of %s is not stored here' % sid)
        except Exception as ex:               # a corrupt or unreadable cache must not stop the build: recorded as the reason
            e = LookupError('source text of %s could not be read (%s)' % (sid, type(ex).__name__))
        self.bad[sid] = e
        raise e

    def find(self, sid, quote, hint=None, record=None, ocr=False):
        """-> (list of spans, reason). A span: {text_id, offset, length, page, record_id, quote, via, at_hint, hits}."""
        try:
            src = self.source(sid)
        except LookupError as e:
            return [], str(e)
        frags = split_quote(quote)
        if not frags:
            return [], 'empty quote'
        spans = []
        for fr in frags:
            hits = src.locate(fr, limit=200)
            if record:
                hits = [h for h in hits if src.record_at(h['start'])[0] == record] or []
            if not hits and ocr and hint is not None:
                # the line declares an OCR-corrected quote (read against the page image): the span is the stored OCR text the existing fuzzy aligner matches near the stored offset;
                # its quote is that stored text (so it re-finds verbatim) and the corrected reading is carried beside it
                fz = src.fuzzy(fr, hint)
                if fz:
                    a = bisect.bisect_left(src.nmap, fz['start'])
                    b = bisect.bisect_right(src.nmap, fz['end'] - 1)
                    stored = src.f[a:b]
                    hh = [h for h in src.locate(stored, limit=200) if h['start'] == fz['start']]
                    if hh:
                        page, _lo, _hi, _n = src.page_at(hh[0]['start'])
                        spans.append({'text_id': sid, 'offset': hh[0]['start'], 'length': hh[0]['end'] - hh[0]['start'], 'page': page, 'record_id': src.record_at(hh[0]['start'])[0],
                                      'quote': stored, 'corrected_quote': fr, 'match': 'ocr_aligned', 'score': fz['score'], 'via': hh[0]['via'], 'at_stored_offset': True, 'hits': 1})
                        continue
            if not hits:
                return [], 'quote not re-found in %s%s' % (sid, (' within %s' % record) if record else '')
            if hint is not None:
                h = min(hits, key=lambda x: (abs(x['start'] - hint), x['start']))
                at_hint = abs(h['start'] - hint) <= max(5, len(fr))
            else:
                h = hits[0]
                at_hint = None
            page, _lo, _hi, _n = src.page_at(h['start'])
            spans.append({'text_id': sid, 'offset': h['start'], 'length': h['end'] - h['start'], 'page': page, 'record_id': src.record_at(h['start'])[0],
                          'quote': fr, 'match': 'verbatim', 'via': h['via'], 'at_stored_offset': at_hint, 'hits': len(hits)})
        return spans, None


# ---------------------------------------------------------------------------------------------------------------- builders
def row(cid, datum, text, tier, sid, spans, reason, kind, group, basis, as_of, origin):
    return {'claim_id': cid, 'datum_id': datum, 'text': text, 'tier': tier, 'source_id': sid,
            'span': spans[0] if spans else None, '_spans': spans, 'status': 'span' if spans else 'no-span', 'no_span_reason': None if spans else (reason or 'no quote recorded'),
            'kind': kind, 'independence_group': group, 'independence_basis': basis, 'as_of': as_of, 'origin': origin}


def from_kit(F, out):
    files = sorted(glob.glob(os.path.join(BT, 'kit', 'evidence', '*.jsonl')))
    declared = {}
    recs = []
    for p in files:
        for n, o in jl(p):
            if o.get('type') == 'source' and o.get('id') and o.get('local_path'):
                declared[o['id']] = {'title': o.get('title'), 'class': o.get('class'), 'local_path': o['local_path'], 'sha256': o.get('sha256')}
            elif o.get('type') == 'evidence':
                recs.append((rel(p), n, o))
    F.declared.update(declared)
    for path, n, o in recs:
        v = o.get('value')
        text = v.get('statement') if isinstance(v, dict) and isinstance(v.get('statement'), str) else json.dumps(v, sort_keys=True, ensure_ascii=False)
        sid = o.get('source_id')
        if o.get('quote') and sid:
            spans, why = F.find(sid, (o.get('image_read') or {}).get('ocr_reading') or o['quote'], o.get('offset') if isinstance(o.get('offset'), int) else None, ocr=o.get('quote_mode') in ('ocr_corrected', 'image_row'))
        else:
            spans, why = [], 'the evidence line records no quote' if not o.get('quote') else 'the evidence line names no source'
        out.append(row('CL-KIT-%s' % o['id'], 'kit:%s:%s' % (o.get('unit_id'), o.get('field')), text, o.get('tier'), sid, spans, why, 'kit-evidence:%s' % o.get('field'),
                       root_group(sid), 'source_id_only', o.get('as_of'), {'file': path, 'id': o['id']}))


def from_timeline(F, out):
    for p in sorted(glob.glob(os.path.join(GOV, 'timeline_corrections', '*.jsonl'))):
        for n, o in jl(p):
            cits = {c.get('key'): c for c in o.get('citations') or []}
            cc = o.get('corrected_claim') or {}
            tw = (cc.get('time_window') or {}) if isinstance(cc, dict) else {}
            as_of = (tw.get('start') or '')[:10] or None
            subs = o.get('sub_claims') or [{'n': 1, 'claim': cc.get('text') if isinstance(cc, dict) else None, 'tier': cc.get('tier') if isinstance(cc, dict) else None, 'citations': list(cits)}]
            for s in subs:
                spans, whys, sids = [], [], []
                for k in s.get('citations') or []:
                    c = cits.get(k)
                    if not c:
                        whys.append('citation %s not in the record' % k)
                        continue
                    sid = c.get('source_id')
                    if sid == 'OR27' and c.get('part'):
                        sid = 'OR27-%s' % c['part']
                    sids.append(sid)
                    hint, moved = c.get('text_offset') if isinstance(c.get('text_offset'), int) else None, None
                    mv = adoption()[2].get((rel(p), o['id'], c.get('key')))
                    if mv and mv.get('source_id') == sid:
                        if mv['outcome'] == 'moved':
                            sid, hint, moved = mv['new_source_id'], mv['new_offset'], {'source_id': c.get('source_id'), 'text_offset': c.get('text_offset'), 'adopted': 'DEC-LIB-ADOPT 2026-12-20'}
                        elif mv.get('note'):                    # source text changed, quotation no longer found / the page is not held: stays visibly unsupported
                            whys.append('%s: %s' % (k, mv['note']))
                            continue
                    if c.get('quote') and sid:
                        sp, why = F.find(sid, c['quote'], hint)
                        for x in sp:
                            if moved:
                                x['moved_from'] = moved
                        spans += sp
                        if why:
                            whys.append('%s: %s' % (k, why))
                    else:
                        whys.append('%s: no quote recorded' % k)
                sid0 = sids[0] if sids else None
                out.append(row('CL-TL-%s-%s-%s' % (os.path.basename(p)[:-6], o['id'], s.get('n')), 'timeline:%s' % o['id'], s.get('claim'), s.get('tier'), sid0, spans, '; '.join(whys) or 'the sub-claim cites nothing',
                               'timeline-subclaim', root_group(sid0), 'source_id_only', as_of, {'file': rel(p), 'id': o['id'], 'sub_claim': s.get('n')}))


def from_conflicts(F, out, conflicts):
    for p in sorted(glob.glob(os.path.join(GOV, 'conflicts', 'resolutions', 'C-*.json'))):
        try:
            with open(p, encoding='utf-8') as fh:
                r = json.load(fh)
        except ValueError:
            continue
        ids = []
        used = set()
        for pos in r.get('positions') or []:
            for si, s in enumerate(pos.get('support') or []):
                sid = s.get('source')
                if sid in ('OR27', 'OR') and s.get('part'):
                    sid = 'OR27-%s' % s['part']
                sup_id = s.get('id') or '%s-s%d' % (pos['id'], si + 1)
                hint, moved = s.get('text_offset') if isinstance(s.get('text_offset'), int) else None, None
                mv = adoption()[2].get((rel(p), s.get('id') or pos['id'], None))
                skip = None
                if mv and mv.get('source_id') == sid:
                    if mv['outcome'] == 'moved':
                        sid, hint, moved = mv['new_source_id'], mv['new_offset'], {'source_id': s.get('source'), 'text_offset': s.get('text_offset'), 'adopted': 'DEC-LIB-ADOPT 2026-12-20'}
                    elif mv.get('note'):
                        skip = mv['note']
                if skip:
                    spans, why = [], skip
                elif s.get('quote') and sid:
                    spans, why = F.find(sid, s['quote'], hint)
                    for x in spans:
                        if moved:
                            x['moved_from'] = moved
                else:
                    spans, why = [], 'no quote recorded'
                cid = 'CL-CF-%s' % sup_id
                if cid in used:                       # the same support record is reused under a second position: one claim row per (position, support)
                    cid = '%s@%s' % (cid, pos['id'])
                used.add(cid)
                ids.append(cid)
                grp = s.get('group')
                out.append(row(cid, 'conflict:%s' % pos['id'], pos.get('label'), pos.get('tier'), sid, spans, why, 'conflict-support', ('witness:%s' % grp) if grp else root_group(sid),
                               'recorded_group' if grp else 'source_id_only', (s.get('written') or {}).get('date'), {'file': rel(p), 'id': sup_id, 'position': pos['id']}))
        conflicts.append({'conflict_id': r.get('id'), 'topic': r.get('topic'), 'positions': [x['id'] for x in r.get('positions') or []], 'claim_ids': sorted(ids)})


def from_positions(F, out):
    for p in sorted(glob.glob(os.path.join(BT, 'history', 'positions', 'positions_[A-E].jsonl'))):
        for n, o in jl(p):
            s = o.get('source') or {}
            rid = s.get('report_id') or s.get('record_id')
            m = re.match(r'^OR27-(\d)-', rid or '')
            hint = s.get('quote_offset') if isinstance(s.get('quote_offset'), int) else None
            if m:
                sid, record = 'OR27-%s' % m.group(1), rid
            else:
                sid, record = s.get('source_id'), None
            if s.get('quote') and sid:
                spans, why = F.find(sid, s['quote'], hint, record=record)
            else:
                spans, why = [], 'no quote recorded' if not s.get('quote') else 'the record names neither an Official Records report id nor a source id'
            for sp in spans:
                sp['printed_page_recorded'] = s.get('printed_page')
            out.append(row('CL-POS-%s' % o['claim_id'], 'position:%s' % o['claim_id'], o.get('activity'), o.get('tier'), sid, spans, why, 'position:%s' % o.get('kind'), root_group(sid),
                           'source_id_only', (o.get('when') or {}).get('date'), {'file': rel(p), 'id': o['claim_id'], 'report_id': rid}))


def build():
    claims, conflicts = [], []
    F = Finder({})
    from_kit(F, claims)
    from_timeline(F, claims)
    from_conflicts(F, claims, conflicts)
    from_positions(F, claims)
    seen = {}
    for r in claims:                                    # a record id reissued in a file (a later line for the same id) keeps both rows: '#2', '#3' by input order, never merged
        k = r['claim_id']
        seen[k] = seen.get(k, 0) + 1
        if seen[k] > 1:
            r['claim_id'] = '%s#%d' % (k, seen[k])
    claims.sort(key=lambda r: r['claim_id'])
    support = []
    for r in claims:
        for i, sp in enumerate(r.pop('_spans')):
            d = {'claim_id': r['claim_id'], 'datum_id': r['datum_id'], 'fragment': i, 'independence_group': r['independence_group']}
            d.update(sp)
            support.append(d)
    conflicts.sort(key=lambda c: c['conflict_id'] or '')
    reasons = {}
    for r in claims:
        if not r['span']:
            k = re.sub(r'[A-Za-z0-9.@-]*\d[A-Za-z0-9.@-]*', '<id>', r['no_span_reason'])[:80]
            reasons[k] = reasons.get(k, 0) + 1
    by_kind = {}
    for r in claims:
        k = r['kind'].split(':')[0]
        d = by_kind.setdefault(k, {'claims': 0, 'with_span': 0, 'no_span': 0})
        d['claims'] += 1
        d['with_span' if r['span'] else 'no_span'] += 1
    meta = {'schema': SCHEMA, 'builder_version': VERSION, 'input_hash': input_hash(), 'claims': len(claims), 'with_span': sum(1 for r in claims if r['span']), 'no_span': sum(1 for r in claims if not r['span']),
            'claim_support_rows': len(support), 'ocr_aligned_spans': sum(1 for s in support if s.get('match') == 'ocr_aligned'),
            'no_span_by_reason': dict(sorted(reasons.items())), 'conflicts': len(conflicts), 'by_origin': by_kind, 'inputs_not_read': INPUTS_NOT_READ,
            'note': 'A claim with no re-findable span has span null and status no-span; it is counted and fails Q19.7 (P.4). Nothing here is a finding of independence.'}
    return {'meta': meta, 'claims': claims, 'claim_support': support, 'conflicts': conflicts}


def dump(d):
    return json.dumps(d, indent=0, ensure_ascii=False, sort_keys=True) + '\n'


# ---------------------------------------------------------------------------------------------------------------- verification
def verify(ledger, declared=None, only=None):
    """Every span of the ledger re-finds its quote at its offset in the stored text. -> list of problems (empty = clean)."""
    F = Finder(declared or {})
    if declared is None:
        for p in sorted(glob.glob(os.path.join(BT, 'kit', 'evidence', '*.jsonl'))):
            for n, o in jl(p):
                if o.get('type') == 'source' and o.get('id') and o.get('local_path'):
                    F.declared[o['id']] = {'title': o.get('title'), 'class': o.get('class'), 'local_path': o['local_path'], 'sha256': o.get('sha256')}
    bad = []
    first = {}
    for sp in ledger['claim_support']:
        if only is not None and sp['claim_id'] not in only:
            continue
        if sp['fragment'] == 0:
            first[sp['claim_id']] = sp
        try:
            src = F.source(sp['text_id'])
        except LookupError as e:
            bad.append((sp['claim_id'], str(e)))
            continue
        if not any(h['start'] == sp['offset'] and h['end'] - h['start'] == sp['length'] for h in src.locate(sp['quote'], limit=2000)):
            bad.append((sp['claim_id'], 'quote not found at offset %s length %s of %s' % (sp['offset'], sp['length'], sp['text_id'])))
    for r in ledger['claims']:
        if only is not None and r['claim_id'] not in only:
            continue
        f = first.get(r['claim_id'])
        if (r['span'] is None) != (r['status'] == 'no-span') or (r['span'] is None) != (f is None):
            bad.append((r['claim_id'], 'status, span and claim_support disagree'))
        elif f is not None and any(r['span'].get(k) != f.get(k) for k in ('text_id', 'offset', 'length', 'quote')):
            bad.append((r['claim_id'], 'claim span differs from its first claim_support row'))
    return bad


def main(argv):
    check = '--check' in argv
    force = '--force' in argv
    cur = input_hash()
    old = None
    if os.path.isfile(OUT):
        try:
            old = json.load(open(OUT, encoding='utf-8'))
        except ValueError:
            old = None
    fresh = bool(old) and old.get('meta', {}).get('input_hash') == cur
    if check:
        if not fresh:
            print('claim_ledger.json is missing or stale for its inputs (content hash differs)')
            return 1
        bad = verify(old)
        for b in bad[:20]:
            print('  %s: %s' % b)
        print('claim_ledger.json: %d claims, %d with span, %d no-span; %d span problem(s)' % (old['meta']['claims'], old['meta']['with_span'], old['meta']['no_span'], len(bad)))
        return 1 if bad else 0
    if fresh and not force:
        print('claim_ledger.json is current (inputs unchanged); nothing written')
        return 0
    led = build()
    text = dump(led)
    if os.path.isfile(OUT) and open(OUT, encoding='utf-8').read() == text:
        print('claim_ledger.json unchanged')
    else:
        tmp = OUT + '.tmp'
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        os.replace(tmp, OUT)
    m = led['meta']
    print('claim_ledger.json: %d claims, %d with span, %d no-span, %d support rows, %d conflicts' % (m['claims'], m['with_span'], m['no_span'], m['claim_support_rows'], m['conflicts']))
    for k, v in sorted(m['by_origin'].items()):
        print('  %-16s %s' % (k, v))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
