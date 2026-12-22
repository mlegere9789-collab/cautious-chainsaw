"""Decomposition builder of the timeline verification lane (DEC-TLV-ELEMENTS, 2026-12-20).

A decomposition record cuts a seed row into ATOMIC ELEMENTS, each with a span of the printed row, its own tier / support / citations, and a visible status computed by
tools/bt/merge_timeline_verification.py (element_results). Authoring is a small table per row (see decomp_batch*.py):

    R('T2-008', tags='HN-WF; HN-KH')
      .el('time',  'Jul 1 evening (about 18:00-21:00)', 'The works begin on the evening of Jul 1, about 18:00-21:00', 'inferred', 'unsupported', note='...')
      .el('action', 'First rudimentary works begin', base=1)                 # base=n: claim, tier, support and citations of sub-claim n of the shard record
      .gap('action', 'the rest of the division follows by nightfall', 'The rest of the division follows by nightfall', search=['rest of the division', ...])

Rules kept by construction: a span must occur in the seed row (the merge tool checks it again); an element with no citation is a gap, marked with the row's register entry
and, where a search was run, its search record (pattern, files, number of hits, what was read); a new citation is cut from the held text with tools/bt/tl_cite_text.py at raw
offsets, so the merge rule's own re-read finds it again. Nothing is invented: a quotation that is not found raises.
"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import tl_cite_text as T, merge_timeline_verification as M, tl_group_edit as E

G = M.G
OR_DIR = os.path.join(ROOT, 'tmp', 'library', 'or27')
OR1, OR2, OR3 = [os.path.join(OR_DIR, f) for f in ('cu31924077699761_djvu.txt', 'cu31924077700262_djvu.txt', 'cu31924077728255_djvu.txt')]
# the three held volumes: cu31924077699761 = part 1, cu31924077700262 = part 3, cu31924077728255 = part 2 (checked by the citations of the shard records)
OR_PART = {1: OR1, 2: OR3, 3: OR2}
OR_FILES = [OR1, OR3, OR2]
OR_CLASS = 'Tier 2: official report or report of 1863 written within weeks (OR27)'

SEED = {r['id']: r for r in M.load_jsonl(M.SEED)}
BASE = {}
for _f in sorted(glob.glob(os.path.join(G, 'timeline_corrections', 'tl-*.jsonl'))):
    for _l in open(_f, encoding='utf-8'):
        _r = json.loads(_l); BASE[_r['id']] = _r
for _f in ('batch-01.proposals.jsonl', 'egtl-22.proposals.jsonl'):          # the evaluated proposals of the earlier part of the lane carry new, relocation-checked citations
    for _l in open(os.path.join(HERE, _f), encoding='utf-8'):
        _r = json.loads(_l); BASE[_r['id']] = _r
REGISTER = {e['id'] for e in json.load(open(M.REGISTER_INDEX, encoding='utf-8'))}
_REQ = {}
for _s in json.load(open(os.path.join(G, 'requirements.json'), encoding='utf-8'))['sub_requirements']:
    _m = re.match(r'Timeline row (T\d-\d+)', _s['text'])
    if _m:
        _REQ[_m.group(1)] = _s['register_ids']


def row_register(i):
    """The open register entry a row's gaps are filed under: its own EG-TL entry when there is one, else the close-out entry of its row, else its first covering entry."""
    ids = [x for x in _REQ.get(i, []) if x in REGISTER]
    if 'EG-TL-' + i in REGISTER:
        return 'EG-TL-' + i
    close = [x for x in ids if 'close-out' in next((e.get('title', '') for e in _IDX if e['id'] == x), '')]
    return (close or ids or [None])[0]


_IDX = json.load(open(M.REGISTER_INDEX, encoding='utf-8'))
_SCAN = {}


def scan(pattern, files=None, ctx=160, flags=re.I):
    """Search the normalized view of the held texts (tl_cite_text.view) for a regular expression. -> (hits, [context strings])."""
    out, n = [], 0
    for p in files or OR_FILES:
        if p not in _SCAN:
            _SCAN[p] = T._read(p)
        data, text, nt, mp = _SCAN[p]
        for m in re.finditer(pattern, nt, flags):
            n += 1
            if len(out) < 40:
                out.append('%s@%d: ...%s...' % (os.path.basename(p)[:20], mp[m.start()], nt[max(0, m.start() - ctx):m.end() + ctx]))
    return n, out


class R:
    """One row's decomposition."""
    ALL = {}

    def __init__(self, rid, tags='', basis=None):
        self.id, self.seed, self.base = rid, SEED[rid], BASE[rid]
        self.els, self.nc, self.cites, self.searched = [], [], {}, []
        self.cmap = {c['key']: c for c in self.base['citations']}
        self.basis = basis
        self.nc.append({'span': self.seed['tier'], 'why': "the plan's own tier mark (audited separately: the row's tier rule is not changed by this record)"})
        if tags:
            self.nc.append({'span': tags, 'why': "the plan's source tags: leads the plan names, not citations"})
        R.ALL[rid] = self

    # -- citations ------------------------------------------------------------------------------------------------------------------
    def cite(self, key, part, piece, rid, author, page, basis='running heads of the OCR text (tools/bt/or27_pages.py)', pick=0):
        """A new OR27 citation cut from the held text (raises when the words are not there)."""
        c = T.cite_text(OR_PART[part], [piece] if isinstance(piece, str) else piece, 'd_' + key, 'OR27', 'Official Records Ser.I vol.27', page, basis, pick=pick)
        c.update({'part': part, 'report_id': rid, 'author': author, 'source_class': 'official report, order or dispatch of 1863 (printed 1889)', 'evidence_class': OR_CLASS})
        self.cites[c['key']] = c
        return c['key']

    def cite_re(self, key, part, regex, expect=None, pick=0):
        """A new OR27 citation: the quotation is the raw text matched by `regex` (a tolerant pattern over the normalized view, tools/bt/tl_group_edit.cite); report id, author and
        printed page come from the running-head model. Raises when there is no hit."""
        c = E.cite(part, regex, 'd_' + key, pick=pick, expect=expect)
        c['evidence_class'] = OR_CLASS
        self.cites[c['key']] = c
        return c['key']

    def _use(self, keys):
        out = []
        for k in keys:
            if k in self.cites:
                out.append(k)
            elif 'd_' + k in self.cites:
                out.append('d_' + k)
            elif k in self.cmap:
                self.cites[k] = self.cmap[k]; out.append(k)
            else:
                raise KeyError('%s: no citation %s' % (self.id, k))
        return out

    # -- searches ---------------------------------------------------------------------------------------------------------------------
    def look(self, what, pattern, read=None, files=None):
        """Run a search of the held text now and record it: pattern, files, hits, and WHAT WAS READ among the hits (the caller states it; hits are not skipped silently)."""
        n, ctx = scan(pattern, files)
        if read is None:
            if n and os.environ.get('TLV_DRY'):
                print('UNREAD %s %r: %d hit(s)' % (self.id, pattern, n))
                for c in ctx[:8]:
                    print('    ', c[:330])
                read = 'UNREAD'
            elif n:
                raise ValueError('%s: %d hit(s) for %r: read them and say what they are (read=...)' % (self.id, n, pattern))
        if read is None:
            read = 'no hit in the held text'
        rec = {'what': what, 'where': 'Official Records vol. 27 parts 1 to 3, held text (tmp/library/or27, normalized view of tools/bt/tl_cite_text.py)' if files is None else 'held text %s' % ', '.join(os.path.basename(f) for f in files),
               'pattern': pattern, 'hits': n, 'result': read}
        self.searched.append(rec)
        return len(self.searched) - 1

    # -- elements -----------------------------------------------------------------------------------------------------------------------
    def el(self, facet, span, claim=None, tier=None, support=None, cites=(), base=None, note=None, search=(), scenario=None, register=None):
        if base is not None:
            b = next(x for x in self.base['sub_claims'] if x['n'] == base)
            claim = claim or b['claim']; tier = tier or b['tier']; support = support or b['support']; cites = list(b.get('citations') or []) + list(cites)
            if b.get('note') and not note:
                note = b['note']
        keys = self._use(cites)
        e = {'n': len(self.els) + 1, 'facet': facet, 'seed_span': span, 'claim': claim, 'tier': tier, 'support': support, 'citations': keys}
        if note:
            e['note'] = note
        if search:
            e['search'] = list(search)
        if scenario:
            e['scenario'] = list(scenario)
        gapish = support in ('unsupported', 'conflict', 'contradicted', 'partial') or tier == 'open gap' or not keys
        if gapish:
            e['register'] = register or row_register(self.id)
        self.els.append(e)
        return self

    def gap(self, facet, span, claim, note=None, search=(), tier='open gap'):
        return self.el(facet, span, claim, tier, 'unsupported', (), note=note, search=search)

    def notclaimed(self, span, why):
        self.nc.append({'span': span, 'why': why})
        return self

    def record(self, lane='tlv-01'):
        used = {k for e in self.els for k in e['citations']}
        return {'id': self.id, 'decomposition_v': 1, 'lane': lane, 'basis': self.basis or 'the seed row cut into atomic elements; each element checked on its own against the held text (2026-12-20)',
                'seed_spans': True, 'seed_not_claimed': self.nc, 'citations': [self.cites[k] for k in sorted(used)], 'elements': self.els, 'searched': self.searched}


def write(path, ids):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for i in ids:
            f.write(json.dumps(R.ALL[i].record(), ensure_ascii=False) + '\n')
