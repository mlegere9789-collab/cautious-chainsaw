"""Merge the verified timeline shards (tl-01..tl-04 and tl-09..tl-12 close-out corrections) into GOVERNANCE/timeline_seed.jsonl.

Input : GOVERNANCE/timeline_corrections/tl-0N.jsonl (one line per seed row, written by the shard close-outs)
Output: GOVERNANCE/timeline_seed.jsonl (same 691 rows, same order; text_raw/tier/page/time_window_raw never touched)
        GOVERNANCE/timeline_merge_report.json (counts, reasons per row), GOVERNANCE/.timeline_merge_cache.json

Rule (CLAUDE.md Law cl.4, never promote on weaker evidence). A row leaves `seeded_unverified` (becomes `verified`) only if ALL hold:
  1. shard verdict is `confirmed` (the seed claim stands as written; `corrected` means the sources support a DIFFERENT claim,
     so the seed row stays unverified and keeps the corrected claim on file);
  2. the seed tier is `documented` and every sub-claim is tier documented, support `supported`;
  3. nothing remains unsupported, no scenario/conflict is carried (also the conflict overlay timeline_conflict_updates.jsonl: an open
     conflict update with no scenarios blocks), no default pending;
  3b. every sub-claim cites a contemporaneous primary source, not only SECONDARY ones (MEADE-LL-v2, WELD-1912);
  4. every sub-claim cites at least one NON-LEAD source (not COMPUTED, PROJECT-DATA, wiki/forum/blog/auction/EPP/CWT-type ids);
  5. every such citation's quote is re-read in the stored source text at its stored offsets (file sha256 and quote match).
Everything else keeps `seeded_unverified`, gets a `verification` block with state and reasons (the gap stays visible).
Rows of shards without a close-out (those not in SHARDS) are not touched. Idempotent: status is recomputed from the evidence on every run,
never from the previous status. Content-hash cached (quote checks are re-done only if the citation record or source file changed).

Element extension (DEC-TLV-ELEMENTS, 2026-12-20; rule v4 itself is unchanged): every row is also read as ATOMIC ELEMENTS (its sub-claims, or the element list of a decomposition record
in GOVERNANCE/timeline_decomposition/*.jsonl), each with its own tier, support, citations, quote re-read result and a visible status (verified / secondary_only / inferred /
plausible_procedural / partial / conflict / contradicted / gap / quote_failed / unchecked). The per-element result is written to GOVERNANCE/timeline_elements.jsonl and its counts to
the row's verification block (element_counts). It is ADDITIONAL information: the row is `verified` only when the rule above holds AND, where a decomposition exists, every element
is verified and no seed text is left without an element. A decomposition can add blockers, never remove one. Unsupported elements are explicit gaps, linked to a register entry,
a search record or a scenario.

Run: python3 -I tools/bt/merge_timeline_verification.py [--check] [--no-cache]
  (no flag) merge and write; --check: exit 1 if the file on disk differs from what the evidence yields, or any verified row fails re-check."""
import copy, glob, hashlib, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
SEED = os.path.join(G, 'timeline_seed.jsonl')
CORR = os.path.join(G, 'timeline_corrections')
REPORT = os.path.join(G, 'timeline_merge_report.json')
DECOMP = os.path.join(G, 'timeline_decomposition')              # optional: decomposition records (one atomic-element list per row), *.jsonl
DECOMP_FIX = os.path.join(G, 'timeline_decomposition_corrections')   # optional: later corrections of single elements of a decomposition record (appended, never a rewrite of the lane's file), *.jsonl
ELEMENTS = os.path.join(G, 'timeline_elements.jsonl')           # output: the per-element result of every row
REGISTER_INDEX = os.path.join(G, 'register_index.json')
ELEMENT_SCHEMA = 1
CACHE = os.path.join(G, '.timeline_merge_cache.json')
OVERLAY = os.path.join(G, 'timeline_conflict_updates.jsonl')   # conflict-resolution windows/defaults per row (tools/bt/conflicts/apply_readers.py)
SHARDS = ['tl-01', 'tl-02', 'tl-03', 'tl-04', 'tl-05', 'tl-06', 'tl-07', 'tl-08', 'tl-09', 'tl-10', 'tl-11', 'tl-12']
RULE_VERSION = 4
NOT_SOURCES = {'COMPUTED', 'PROJECT-DATA'}
# Secondary / compiled sources: later biographies, compilations, regimental or state-commission volumes. They may corroborate but a documented
# sub-claim (and any window start) must also cite a contemporaneous primary source (CLAUDE.md Law cl.4).
SECONDARY = {'MEADE-LL-v2', 'WELD-1912'}
SETTLED_CLASSES = {'settled'}   # every other overlay class (irreducible, gap, weighted, unresolved ...) is an open conflict
# A seed note that flags a source disagreement or an unsettled item (e.g. 'Jun 28 vs Jun 29', 'unsettled between sources') is a seed data item.
# It must be tested and the test recorded in corr['seed_note_tested']; otherwise it is an open gap (rule v4: never narrow a seed item silently).
SEED_NOTE = re.compile(r'\b(vs\.?|unsettled|disputed|conflict\w*|differs?|varies|uncertain|contested)\b', re.I)
LEAD = re.compile(r'^(WIKI|WP-|EPP|CWT|PADRE|WHB|WOMENHIST|ROSEB|CALEF-CWT|DW|HNN|FORUM|BLOG|AUCTION|EBAY)', re.I)

# PUBLICATION WORDING (copy audit, GOVERNANCE/FINAL-ACCEPTANCE.md): timeline_seed.jsonl, timeline_elements.jsonl and timeline_windows.jsonl SHIP with the site. What the merge publishes says what the
# sources say, never how the work was divided or checked. The inputs (timeline_corrections, timeline_decomposition, timeline_conflict_updates) are the working record and are never rewritten;
# the text the merge copies out of them passes through this table, phrase by phrase (meaning kept, the way the work was done left out), and every use is counted in
# timeline_merge_report.json ("publication_wording"). tools/bt/copy_audit.py runs over the three outputs in check(): a phrase of the working record that is not in this table fails the build.
PUBLISH_WORDING = [
    (r'\bas recorded by the shard \(verdict', 'as recorded in the source check (verdict', 'the note of an element row: the verdict is the one recorded for the row by the source check'),
    (r'\bshard audit entry\b', 'source-audit entry', 'the audit of the quotations of the row'),
    (r'\bnot read by this shard\b', 'not read in this source check', 'what the source check did not read'),
    (r', shard (tl-\d+)\)', r', group \1)', 'the group of timeline rows a row belongs to'),
    (r'\brecomputed by the shard\b', 'recomputed in the source check', 'the ephemeris was recomputed in the source check'),
    (r'\bread as noon by the shard\b', 'read as noon in the source check', 'an OCR reading of a time'),
    (r'\(shard audit\)', '(source audit)', 'the audit of the quotations of the row'),
    (r', per the shard\)', ', as read in the source check)', 'a time given by a report as the source check read it'),
    (r'\bas the shard read it\b', 'as the source check read it', 'a figure of a report as the source check read it'),
    (r'\bnew in this shard\b', 'new in this source check', 'a figure first read in this source check'),
    (r'\bthe web workstream\b', 'the web lookups', 'the web lookups of the record'),
    (r'\btask brief\b', 'brief', 'the printed row text and the claim cite "the task brief"; the brief is kept, the word for how the work was ordered is not'),
    (r'\(CLAUDE\.md\)', '(a standing rule of the project)', 'the rule that 1863 profiles are not derived from the rebuilt modern walls'),
    (r'horde/tl-02/astro_check\.json', 'the astronomical check', 'the almanac check'),
    (r'\bwith tesseract\b', 'with another OCR program', 'a second OCR reading'),
    (r'closeout/tools/sunpos\.py', 'the closing computation', 'the Meeus computation of the sun'),
    (r' \(tools/bt/ephemeris\.py, ', ' (', 'the project ephemeris, two methods'),
    (r' \(tools/bt/ephemeris\.py\)', '', 'the project ephemeris'),
    (r'\bare another workstream[’\']s\b', 'are handled elsewhere', 'the strengths and prisoners of a row are carried in their own records'),
]
_PUB = [(re.compile(p), r) for p, r, _w in PUBLISH_WORDING]
PUBLISH_LOG = {}


def publish(o):
    """the published wording of a string, or of every string inside a list or dict (other values unchanged)"""
    if isinstance(o, str):
        for i, (rx, rep) in enumerate(_PUB):
            o, n = rx.subn(rep, o)
            if n:
                PUBLISH_LOG[i] = PUBLISH_LOG.get(i, 0) + n
        return o
    if isinstance(o, list):
        return [publish(x) for x in o]
    if isinstance(o, dict):
        return {k: publish(v) for k, v in o.items()}
    return o


def publication_report():
    return [{'pattern': p, 'replacement': r, 'why': w, 'count': PUBLISH_LOG.get(i, 0)} for i, (p, r, w) in enumerate(PUBLISH_WORDING)]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_jsonl(p):
    with open(p, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


def is_lead(c):
    sid = c.get('source_id') or ''
    return (not sid) or sid in NOT_SOURCES or bool(LEAD.match(sid))


def norm(s):
    s = s.replace('­', '').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    s = re.sub(r'-\s*\n\s*', '', s)
    return re.sub(r'\s+', ' ', s).strip().lower()


def _file_sha(path, memo):
    if path not in memo:
        st = os.stat(path)
        memo[path] = (st.st_size, st.st_mtime_ns)
    return memo[path]


_HELD = {}


def _held(path):
    """(bytes, sha256, decoded text) of a held source file, read once per process."""
    if path not in _HELD:
        data = open(path, 'rb').read()
        _HELD[path] = (data, sha(data), data.decode('utf-8', 'replace'))
    return _HELD[path]


def check_quote(c, cache, stats):
    """Re-read one citation's quote in the stored text. Returns (ok, why). Cached on the content hash of the citation record
    plus the source file's (size, mtime) and, on a miss, its sha256."""
    key = sha(json.dumps({k: c.get(k) for k in ('source_id', 'quote', 'text_offset', 'text_offset_end', 'source_file', 'sha256')}, sort_keys=True).encode())
    path = os.path.join(ROOT, c.get('source_file') or '')
    if not c.get('source_file') or not os.path.isfile(path):
        return False, 'source file not present: %s' % c.get('source_file')
    st = os.stat(path)
    fp = [st.st_size, st.st_mtime_ns]
    hit = cache.get(key)
    if hit and hit['fp'] == fp:
        stats['hits'] += 1
        return hit['ok'], hit['why']
    stats['misses'] += 1
    data, dsha, txt = _held(path)
    ok, why = True, 'ok'
    if c.get('sha256') and dsha != c['sha256']:
        ok, why = False, 'source file sha256 differs from the citation'
    else:
        a, b = c.get('text_offset'), c.get('text_offset_end')
        if not (isinstance(a, int) and isinstance(b, int)) or not (0 <= a < b <= len(txt)):
            ok, why = False, 'offsets missing or out of range'
        else:
            window = norm(txt[max(0, a - 5):b + 5])
            parts = [p for p in re.split(r'\s*(?:\.\.\.|…)\s*', c.get('quote') or '') if norm(p)]
            if not parts:
                ok, why = False, 'empty quote'
            elif not all(norm(p) in window for p in parts):
                ok, why = False, 'quote not found at the stored offsets'
    cache[key] = {'fp': fp, 'ok': ok, 'why': why}
    return ok, why


ADOPTED_DATED = re.compile(r'@\d{4}-\d\d-\d\d$')     # <ID>@2026-12-20: a live web page adopted as a new dated source (DEC-LIB-ADOPT): a modern secondary source, never a contemporaneous primary one


def is_secondary(c):
    sid = c.get('source_id') or ''
    return sid in SECONDARY or bool(ADOPTED_DATED.search(sid))



# ---------------------------------------------------------------------------------------------------------------- elements (DEC-TLV-ELEMENTS)
ELEMENT_STATUSES = ('verified', 'secondary_only', 'inferred', 'plausible_procedural', 'partial', 'conflict', 'contradicted', 'gap', 'quote_failed', 'unchecked')
GAP_STATUSES = ('gap', 'conflict', 'contradicted', 'partial')          # an element no held source states (or the sources disagree on): shown as a marked gap
_STOP = set('a an the of in on at to and or by for with from as is are was were be it its that this which who whom his her their there then than also not no but if so '
            'about into onto over under per via vs'.split())


REREAD_RECORD = os.path.join(G, 'timeline_reread_record.json')
_RECORD = {}        # citation content hash -> 'ok' | 'fail': the result of the last re-read made against the cited text itself (read in: REREAD_RECORD)
_RECORD_USED = {}   # the same, for every citation of this build (written back by main(), never by --check)
_SEED_OLD = {}      # (row id, citation key) -> 'ok' | 'fail' from an earlier timeline_elements.jsonl (--seed-reread FILE), used once to start the record
_CUR_ROW = [None]


def cite_hash(c):
    return sha(json.dumps({k: c.get(k) for k in ('source_id', 'quote', 'text_offset', 'text_offset_end', 'source_file', 'sha256')}, sort_keys=True).encode())


def _citing(c, memo, cache, stats):
    """(summary dict, reread) of one citation: reread is ok / fail / not_held (no file, offsets or hash stored, or the cited text is not on this machine).
    The cited text is the file whose sha256 the citation stores. If that exact text is present the quote is re-read in it and the result is recorded (REREAD_RECORD).
    If it is not present (absent, or only a differently extracted copy with another sha256) the recorded result of the last re-read made against that text is shown,
    marked reread_basis 'recorded'; with no record the element stays `unchecked`. A recorded result is never created without a re-read of the cited text."""
    key = c.get('key')
    if key not in memo:
        basis = None
        if is_lead(c):
            rr = 'lead'
        elif not c.get('source_file') or not isinstance(c.get('text_offset'), int):
            rr = 'not_held'
        else:
            ok, why = check_quote(c, cache, stats)
            held = not (why.startswith('source file not present') or why.startswith('source file sha256 differs'))
            lk = cite_hash(c)
            if held:
                rr = 'ok' if ok else 'fail'
                _RECORD_USED[lk] = rr
            else:
                prior = _RECORD.get(lk) or _SEED_OLD.get((_CUR_ROW[0], key))
                if prior in ('ok', 'fail'):
                    rr, basis = prior, 'recorded'
                    _RECORD_USED[lk] = prior
                else:
                    rr = 'not_held'
        d = {'key': key, 'source_id': c.get('source_id'), 'report_id': c.get('report_id'), 'printed_page': c.get('printed_page'), 'reread': rr,
             'lead': is_lead(c), 'secondary': is_secondary(c)}
        if basis:
            d['reread_basis'] = basis
        memo[key] = (d, rr)
    return memo[key]


def element_result(s, cmap, memo, cache, stats, searched=()):
    """One sub-claim / element -> its visible result. status says what can be shown for it; only `verified` counts toward a verified row."""
    tier, sup = s.get('tier'), s.get('support')
    cs, missing = [], []
    for k in s.get('citations') or []:
        if k in cmap:
            cs.append(_citing(cmap[k], memo, cache, stats))
        else:
            missing.append(k)
    good = [x for x, _ in cs if not x['lead']]
    prim = [x for x in good if not x['secondary']]
    why = ''
    if missing:
        status, why = 'gap', 'cites %s, which are not in the record' % ', '.join(map(str, missing))
    elif sup == 'contradicted':
        status, why = 'contradicted', 'a held source says otherwise'
    elif sup == 'conflict':
        status, why = 'conflict', 'held sources disagree: carried as scenarios, no default'
    elif sup == 'partial':
        status, why = 'partial', 'a held source states part of it; the rest is a gap'
    elif tier == 'plausible-procedural' and sup in ('procedural', 'computed'):
        status, why = 'plausible_procedural', 'a procedural reconstruction, marked as such (no source states it)'
    elif sup == 'unsupported' or tier == 'open gap':
        status, why = 'gap', 'no held source states it'
    elif cs and not good:
        status, why = 'gap', 'only lead citations (not a source): %s' % ', '.join(x['source_id'] or '?' for x, _ in cs)
    elif not good:
        status, why = 'gap', 'no citation'
    elif tier == 'documented' and sup == 'supported':
        rr = {x['reread'] for x in good}
        if 'fail' in rr:
            status, why = 'quote_failed', 'a quotation is not found again at its stored offsets'
        elif 'not_held' in rr:
            status, why = 'unchecked', 'a citation has no held text to re-read (no file, offsets or file absent)'
        elif not prim:
            status, why = 'secondary_only', 'rests only on secondary/compiled source(s); a contemporaneous primary source is required'
        else:
            status = 'verified'
    elif tier in ('inferred', 'documented'):
        status, why = 'inferred', 'tier %s: %s' % (tier, 'reasoned from a held source, not stated by it' if tier == 'inferred' else 'not fully supported')
    else:
        status, why = 'gap', 'tier %s / support %s' % (tier, sup)
    e = {'n': s.get('n'), 'claim': s.get('claim'), 'tier': tier, 'support': sup, 'status': status, 'why': why, 'cites': [x for x, _ in cs]}
    for k in ('facet', 'seed_span', 'note', 'register', 'scenario'):
        if s.get(k):
            e[k] = s[k]
    if s.get('search'):
        e['search'] = [{'what': searched[i].get('what'), 'hits': searched[i].get('hits'), 'result': searched[i].get('result')} for i in s['search'] if isinstance(i, int) and 0 <= i < len(searched)]
    return e


def _squash(text):
    """The seed text as the plan wraps it (' | ' at every line break) -> normalized, '|' read as a space."""
    return norm(re.sub(r'\s*\|\s*', ' ', text or ''))


def seed_residue(seed_text, spans):
    """(missing spans, residue words): the words of the seed row that no span covers. Spans match ignoring white space (the plan wraps its lines inside words and numbers)."""
    S = _squash(seed_text)
    comp, idx = [], []
    for i, ch in enumerate(S):
        if not ch.isspace():
            comp.append(ch); idx.append(i)
    comp = ''.join(comp)
    covered, missing = [False] * len(S), []
    for sp in spans:
        for part in [p for p in re.split(r'\s*(?:\.\.\.|…)\s*', sp or '') if _squash(p)]:
            q = re.sub(r'\s+', '', _squash(part)); j = comp.find(q); first = j
            while j >= 0 and any(covered[idx[t]] for t in range(j, j + len(q))):    # a span covers the first occurrence not yet covered (a tag may also occur inside a word)
                j = comp.find(q, j + 1)
            if j < 0:
                j = first
            if j < 0:
                missing.append(sp); break
            for t in range(j, j + len(q)):
                covered[idx[t]] = True
    words, i = [], 0
    for m in re.finditer(r'\S+', S):
        w = m.group(0)
        if any(not covered[t] for t in range(m.start(), m.end()) if S[t].isalnum()) and re.search(r'\w', w) and w.strip('.,;:()[]\'"-') not in _STOP:
            words.append(w)
    return missing, words


def _caveat(corr):
    """What the record itself leaves open on the row, shown beside the parts: a row whose recorded parts are all verified may still be open (a corrected or partial verdict, listed unsupported items, scenarios)."""
    ru = corr.get('remains_unsupported')
    items = [x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, sort_keys=True) for x in (ru if isinstance(ru, (list, tuple)) else ([ru] if ru else []))]
    return {'verdict': corr.get('verdict'), 'remains_unsupported': items, 'scenarios': len(corr.get('scenarios') or [])}


def element_results(corr, seed, cache, stats, decomp=None, register_ids=None):
    """-> dict(source, claim_scope, elements, counts, seed_covered, seed_residue, element_gaps). `decomp` (a decomposition record) supplies the element list when present."""
    _CUR_ROW[0] = corr.get('id')
    cmap = {c['key']: c for c in corr.get('citations') or [] if 'key' in c}
    searched = list(corr.get('searched') or [])
    items = corr.get('sub_claims') or []
    src = 'record'
    gaps, covered, residue = [], None, []
    if decomp:
        src = 'decomposition'
        cmap = {**cmap, **{c['key']: c for c in decomp.get('citations') or [] if 'key' in c}}
        searched = list(decomp.get('searched') or []) or searched
        items = decomp.get('elements') or []
        if len({x.get('n') for x in items}) != len(items):
            gaps.append('decomposition: element numbers are not unique')
        if not items:
            gaps.append('decomposition: no elements')
    memo = {}
    els = [element_result(x, cmap, memo, cache, stats, searched) for x in items]
    if decomp:
        for e, x in zip(els, items):
            if register_ids is not None and e.get('register'):
                e['register_ok'] = e['register'] in register_ids
        if decomp.get('seed_spans'):
            spans = [x.get('seed_span') for x in items]
            nc = decomp.get('seed_not_claimed') or []
            if any(not (n.get('why') or '').strip() for n in nc):
                gaps.append('decomposition: a seed_not_claimed span has no reason')
            for e, x in zip(els, items):
                if not x.get('seed_span'):
                    gaps.append('decomposition: element %s has no seed_span' % x.get('n'))
            missing, residue = seed_residue(seed.get('text_raw'), [t for t in spans if t] + [n.get('span') for n in nc])
            for m in missing:
                gaps.append('seed_span not found in the seed text: %r' % m)
            covered = not residue and not missing
            if residue:
                gaps.append('seed text not assigned to any element or declared not claimed: %s' % ' '.join(residue))
        for e in els:
            if e['status'] != 'verified':
                gaps.append('element %s (%s) is %s: %s' % (e['n'], e.get('facet') or 'unlabelled', e['status'], e['why']))
        for e in els:
            if e.get('register') and e.get('register_ok') is False:
                gaps.append('element %s: register entry %s is not in the register index' % (e['n'], e['register']))
    counts = {}
    for e in els:
        counts[e['status']] = counts.get(e['status'], 0) + 1
    return {'source': src, 'claim_scope': 'corrected' if corr.get('verdict') == 'corrected' else 'seed', 'elements': els, 'counts': counts,
            'seed_covered': covered, 'seed_residue': residue, 'element_gaps': gaps}


def evaluate(corr, seed, cache, stats, overlay=None, decomp=None, register_ids=None):
    """-> (promote: bool, verification block). overlay: the row's conflict_updates from timeline_conflict_updates.jsonl.
    decomp: the row's decomposition record (optional; it can only add blockers, see element_results). The block carries `elements` (the per-element result)."""
    reasons = []
    v = corr.get('verdict')
    if v != 'confirmed':
        reasons.append('source verdict is %s: the sources support %s, not the seed claim as written' % (v, 'a corrected claim' if v == 'corrected' else 'only part of it or none of it'))
    if seed.get('tier') != 'documented':
        reasons.append('seed tier is %s, not documented' % seed.get('tier'))
    subs = corr.get('sub_claims') or []
    cites = {c['key']: c for c in corr.get('citations') or [] if 'key' in c}
    if not subs:
        reasons.append('no sub-claims on file')
    for s in subs:
        if s.get('tier') != 'documented' or s.get('support') != 'supported':
            reasons.append('sub-claim %s is %s/%s' % (s.get('n'), s.get('tier'), s.get('support')))
        good = [cites[k] for k in s.get('citations') or [] if k in cites and not is_lead(cites[k])]
        if not good:
            reasons.append('sub-claim %s has no non-lead source citation' % s.get('n'))
        elif not [c for c in good if not is_secondary(c)]:
            reasons.append('sub-claim %s rests only on secondary/compiled source(s) (%s); a contemporaneous primary source is required' % (s.get('n'), ', '.join(sorted({c.get('source_id') for c in good}))))
    m = SEED_NOTE.search(seed.get('text_raw') or '')
    if m and not (corr.get('seed_note_tested') or '').strip():
        reasons.append("seed note ('%s') is untested: it must be listed in remains_unsupported or its test recorded in seed_note_tested" % m.group(0))
    ru = corr.get('remains_unsupported')
    if ru:
        reasons.append('remains unsupported: %d item(s)' % (len(ru) if isinstance(ru, (list, tuple, dict)) else 1))
    if corr.get('scenarios'):
        reasons.append('%d scenario(s) carried (source conflict, no default)' % len(corr['scenarios']))
    if corr.get('default'):
        reasons.append('a default is recorded')
    if not corr.get('scenarios'):
        for u in overlay or []:
            if (u.get('class') or '') not in SETTLED_CLASSES:
                reasons.append('conflict %s (%s) is carried on the row (conflict_update) with no scenarios recorded' % (u.get('conflict'), u.get('class')))
    used = sorted({k for s in subs for k in s.get('citations') or [] if k in cites and not is_lead(cites[k])})
    if not reasons:
        for k in used:
            ok, why = check_quote(cites[k], cache, stats)
            if not ok:
                reasons.append('citation %s: %s' % (k, why))
    er = element_results(corr, seed, {}, {'hits': 0, 'misses': 0}, decomp, register_ids)   # element re-reads are cheap (files are read once) and not persisted in the cache file
    block = {
        'row_group': corr.get('shard'),
        'source_verdict': v,
        'evidence_hash': sha(json.dumps(corr, sort_keys=True, ensure_ascii=False).encode())[:16],
        'sub_claims': len(subs),
        'non_lead_citations': [{'key': k, 'source_id': cites[k].get('source_id'), 'report_id': cites[k].get('report_id'),
                                'printed_page': cites[k].get('printed_page'), 'quote_sha256': sha((cites[k].get('quote') or '').encode())[:16]} for k in used],
        'rule_version': RULE_VERSION,
        'element_schema': ELEMENT_SCHEMA,
        'elements_source': er['source'],
        'claim_scope': er['claim_scope'],
        'element_counts': er['counts'],
        'seed_covered': er['seed_covered'],
        'seed_residue': er['seed_residue'],
        'element_gaps': er['element_gaps'],
        'elements': er['elements'],
        'record_caveat': _caveat(corr),
    }
    promote = not reasons and not er['element_gaps']
    if promote:
        assert all(e['status'] == 'verified' for e in er['elements']), 'a row passed the rule with an element that is not verified'
    block['state'] = 'verified' if promote else 'not_promoted'
    block['gaps'] = reasons
    return promote, block


FIX_ELEMENT_FIELDS = {'claim', 'tier', 'support', 'citations', 'note', 'scenario', 'register', 'search'}   # what a correction may change in an element (never n, facet or seed_span: the cut of the seed text stays)


def load_decompositions(ids=None):
    """{row id: decomposition record} of GOVERNANCE/timeline_decomposition/*.jsonl (one record per row; a second record for a row, or one for a row not in the seed, is refused)."""
    decomp = {}
    for p in sorted(glob.glob(os.path.join(DECOMP, '*.jsonl'))):
        for r in load_jsonl(p):
            if r['id'] in decomp:
                raise SystemExit('duplicate decomposition for %s' % r['id'])
            if ids is not None and r['id'] not in ids:
                raise SystemExit('decomposition for an id not in the seed: %s' % r['id'])
            decomp[r['id']] = r
    return decomp


def load_decomposition_corrections():
    out = []
    for p in sorted(glob.glob(os.path.join(DECOMP_FIX, '*.jsonl'))):
        out.extend(load_jsonl(p))
    return out


def apply_decomposition_correction(base, fix):
    """A copy of the decomposition record `base` with the correction record `fix` applied. A correction names the row (`id`), a `date` and a `reason`, and holds any of: `citations` (replace the
    citation of the same key, else append), `searched_append` (searches added after the existing ones) and `element_updates` ([{n, <fields>}], one entry per element, fields in FIX_ELEMENT_FIELDS).
    The cut of the seed text (n, facet, seed_span) cannot change, an element that does not exist is refused, so is a reference to a citation or a search the record does not hold, and a correction
    that changes nothing. ValueError on any of these."""
    if fix.get('id') != base.get('id'):
        raise ValueError('correction for %r applied to %r' % (fix.get('id'), base.get('id')))
    for k in ('date', 'reason'):
        if not str(fix.get(k) or '').strip():
            raise ValueError('correction of %s has no %s' % (base.get('id'), k))
    if not (fix.get('citations') or fix.get('searched_append') or fix.get('element_updates')):
        raise ValueError('correction of %s changes nothing' % base.get('id'))
    out = copy.deepcopy(base)
    cites = out.setdefault('citations', [])
    for c in fix.get('citations') or []:
        if not c.get('key'):
            raise ValueError('correction of %s: a citation without a key' % base.get('id'))
        for i, old in enumerate(cites):
            if old.get('key') == c['key']:
                cites[i] = copy.deepcopy(c)
                break
        else:
            cites.append(copy.deepcopy(c))
    out.setdefault('searched', []).extend(copy.deepcopy(fix.get('searched_append') or []))
    keys = {c.get('key') for c in cites}
    byn = {e.get('n'): e for e in out.get('elements') or []}
    seen = set()
    for u in fix.get('element_updates') or []:
        n = u.get('n')
        if n not in byn:
            raise ValueError('correction of %s: no element %r' % (base.get('id'), n))
        if n in seen:
            raise ValueError('correction of %s: element %r twice' % (base.get('id'), n))
        seen.add(n)
        bad = sorted(set(u) - FIX_ELEMENT_FIELDS - {'n'})
        if bad:
            raise ValueError('correction of %s element %s: field(s) %s cannot be changed here' % (base.get('id'), n, ', '.join(bad)))
        byn[n].update({k: copy.deepcopy(v) for k, v in u.items() if k != 'n'})
    for e in out.get('elements') or []:
        for k in e.get('citations') or []:
            if k not in keys:
                raise ValueError('correction of %s element %s: citation %r is not in the record' % (base.get('id'), e.get('n'), k))
        for i in e.get('search') or []:
            if not (isinstance(i, int) and 0 <= i < len(out['searched'])):
                raise ValueError('correction of %s element %s: search %r does not exist' % (base.get('id'), e.get('n'), i))
    return out


def corrected_decompositions(ids=None):
    """The decomposition records with the correction files applied in file order (a later correction of the same element wins)."""
    decomp = load_decompositions(ids)
    for fx in load_decomposition_corrections():
        if fx.get('id') not in decomp:
            raise ValueError('correction for a row without a decomposition: %s' % fx.get('id'))
        decomp[fx['id']] = apply_decomposition_correction(decomp[fx['id']], fx)
    return decomp


ELEMENT_ROWS = []   # the per-element lines of the last build()


def build(use_cache=True):
    PUBLISH_LOG.clear()
    seed = load_jsonl(SEED)
    corr = {}
    for s in SHARDS:
        p = os.path.join(CORR, s + '.jsonl')
        for r in load_jsonl(p):
            if r['id'] in corr:
                raise SystemExit('duplicate correction for %s' % r['id'])
            corr[r['id']] = r
    ids = {r['id'] for r in seed}
    extra = sorted(set(corr) - ids)
    if extra:
        raise SystemExit('corrections for ids not in the seed: %s' % extra[:5])
    overlay = {r['id']: r['conflict_updates'] for r in load_jsonl(OVERLAY)} if os.path.exists(OVERLAY) else {}
    try:
        decomp = corrected_decompositions(ids)
    except ValueError as ex:
        raise SystemExit(str(ex))
    register_ids = {e['id'] for e in json.load(open(REGISTER_INDEX, encoding='utf-8'))} if os.path.exists(REGISTER_INDEX) else None
    cache = {}
    if use_cache and os.path.exists(CACHE):
        try:
            cache = json.load(open(CACHE, encoding='utf-8'))
            if cache.get('_rule_version') != RULE_VERSION:
                cache = {}
        except Exception:
            cache = {}
    cache['_rule_version'] = RULE_VERSION
    stats = {'hits': 0, 'misses': 0}
    _RECORD.clear(); _RECORD_USED.clear()
    if os.path.exists(REREAD_RECORD):
        _RECORD.update(json.load(open(REREAD_RECORD, encoding='utf-8')).get('results') or {})
    out, rep, els = [], {}, []
    for r in seed:
        r = dict(r)
        r.pop('verification', None)
        r.pop('conflict_update', None)
        r['text_raw'] = publish(r['text_raw'])
        if r['id'] in overlay:
            r['conflict_update'] = publish(overlay[r['id']])
        c = corr.get(r['id'])
        if c is None:
            r['status'] = 'seeded_unverified'
        else:
            ok, blk = evaluate(c, r, cache, stats, overlay.get(r['id']), decomp.get(r['id']), register_ids)
            r['status'] = 'verified' if ok else 'seeded_unverified'
            blk = publish(dict(blk))
            el = blk.pop('elements')
            r['verification'] = blk
            rep[r['id']] = {'state': blk['state'], 'gaps': blk['gaps'], 'element_counts': blk['element_counts'], 'element_gaps': blk['element_gaps']}
            els.append({'id': r['id'], 'element_schema': ELEMENT_SCHEMA, 'verdict': c.get('verdict'), 'row_status': r['status'], 'source': blk['elements_source'],
                        'claim_scope': blk['claim_scope'], 'counts': blk['element_counts'], 'seed_covered': blk['seed_covered'], 'seed_residue': blk['seed_residue'],
                        'element_gaps': blk['element_gaps'], 'record_caveat': blk.pop('record_caveat'), 'elements': el})
        out.append(r)
    ELEMENT_ROWS[:] = els
    return out, rep, cache, stats


def dump(rows):
    return ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)


def summary(rows, rep):
    verified = [r['id'] for r in rows if r['status'] != 'seeded_unverified']
    el = {}
    for r in ELEMENT_ROWS:
        for k, v in r['counts'].items():
            el[k] = el.get(k, 0) + v
    return {'rows': len(rows), 'verified': len(verified), 'seeded_unverified': len(rows) - len(verified),
            'with_shard_evidence': len(rep), 'not_promoted': len(rep) - len(verified),
            'rows_without_shard_close_out': len(rows) - len(rep), 'verified_ids': verified,
            'elements': sum(el.values()), 'element_status': dict(sorted(el.items())),
            'rows_decomposed': sum(1 for r in ELEMENT_ROWS if r['source'] == 'decomposition')}


def check(rows=None):
    """Used by check_governance: list of failure strings."""
    fails = []
    new, rep, cache, stats = build()
    cur = open(SEED, encoding='utf-8').read()
    if cur != dump(new):
        fails.append('timeline_seed.jsonl differs from what the shard evidence yields (run tools/bt/merge_timeline_verification.py)')
    if not os.path.exists(ELEMENTS) or open(ELEMENTS, encoding='utf-8').read() != dump(ELEMENT_ROWS):
        fails.append('timeline_elements.jsonl differs from what the shard evidence yields (run tools/bt/merge_timeline_verification.py)')
    fails.extend(copy_audit_fails(dump(new), dump(ELEMENT_ROWS)))
    return fails


def copy_audit_fails(seed_text, elements_text):
    """The copy audit (tools/bt/copy_audit.py) over what the merge publishes: a word of the working record that PUBLISH_WORDING does not cover fails the build before it can ship."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import copy_audit
    rep = copy_audit.audit_files({'GOVERNANCE/timeline_seed.jsonl': seed_text.encode('utf-8'), 'GOVERNANCE/timeline_elements.jsonl': elements_text.encode('utf-8')})
    return ['copy audit: %s [%s] %s: %s' % (h.file, h.where, h.rule, h.context[:120]) for h in rep.blocking[:20]] + (['copy audit: ... %d hits in all' % len(rep.blocking)] if len(rep.blocking) > 20 else [])


def load_seed_old(path):
    """--seed-reread FILE: an earlier timeline_elements.jsonl made where the cited texts were held; its per-citation re-read results start the record."""
    for line in open(path, encoding='utf-8'):
        r = json.loads(line)
        for e in r['elements']:
            for c in e['cites']:
                if c.get('reread') in ('ok', 'fail') and not c.get('reread_basis'):
                    _SEED_OLD[(r['id'], c['key'])] = c['reread']


def write_record():
    json.dump({'about': 'Result of the last re-read of each cited quotation against the cited text itself (the file whose sha256 the citation stores), keyed by the content hash of the '
                        'citation record (source, quote, offsets, file, sha256). Used by merge_timeline_verification.py only where that exact text is not on the machine that runs the merge; '
                        'a citation with no entry there stays unchecked. Rewritten from the re-reads whenever the text is present; never edited by hand.',
               'results': dict(sorted(_RECORD_USED.items()))}, open(REREAD_RECORD, 'w', encoding='utf-8', newline='\n'), indent=0)
    open(REREAD_RECORD, 'a', encoding='utf-8', newline='\n').write('\n')


def main(argv):
    if '--seed-reread' in argv:
        load_seed_old(argv[argv.index('--seed-reread') + 1])
    use_cache = '--no-cache' not in argv
    new, rep, cache, stats = build(use_cache)
    summ = summary(new, rep)
    if '--check' in argv:
        fails = check()
        print(json.dumps({'ok': not fails, 'fails': fails, **{k: summ[k] for k in summ if k != 'verified_ids'}, 'cache': stats}))
        return 1 if fails else 0
    text = dump(new)
    crlf = b'\r\n' in open(SEED, 'rb').read()   # keep the file's own line endings (no whole-file diff)
    if open(SEED, encoding='utf-8').read() != text:
        with open(SEED, 'w', encoding='utf-8', newline='\r\n' if crlf else '\n') as f:
            f.write(text)
    etext = dump(ELEMENT_ROWS)
    if not os.path.exists(ELEMENTS) or open(ELEMENTS, encoding='utf-8').read() != etext:
        with open(ELEMENTS, 'w', encoding='utf-8', newline='\n') as f:
            f.write(etext)
    json.dump({'rule_version': RULE_VERSION, 'summary': summ, 'publication_wording': publication_report(), 'rows': rep}, open(REPORT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(cache, open(CACHE, 'w', encoding='utf-8'), indent=0)
    write_record()
    print(json.dumps({k: summ[k] for k in summ if k != 'verified_ids'} | {'cache': stats}))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
