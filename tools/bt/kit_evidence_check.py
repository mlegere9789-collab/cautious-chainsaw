"""Validate kit evidence files (docs/battle-theatre/kit/evidence/<group>.jsonl) against the contract of PLAN.md.

    python -I tools/bt/kit_evidence_check.py <group> [--file PATH] [--json OUT] [--coverage] [--require-complete] [--diff] [--quiet]
    python -I tools/bt/kit_evidence_check.py --all [--json OUT] [--quiet]          every <group>.jsonl that exists
    python -I tools/bt/kit_evidence_check.py examples --any-unit                     the worked examples (examples.jsonl)
    python -I tools/bt/kit_evidence_check.py --contract                              the contract as Markdown (what PLAN.md prints)
Exit code 1 when any line has an ERROR (or, with --require-complete, when a unit's required field is neither evidenced nor recorded as a gap).
A line with an ERROR is reported and never applied. The check re-matches every quote in the local source text: nothing is taken on trust.
The text of every line is also audited with the packer's own copy-audit rules (tools/bt/pack_theatre.mjs, run through node): a free-text member that says how the data was made is the error AUDIT."""
import argparse, collections, copy, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_evidence_lib as K
import kit_evidence_rules as RU
import kit_evidence_qc12 as Q12
import kit_evidence_rowsum as RS
import kit_evidence_qc13 as Q13
import kit_evidence_qc14 as Q14
import kit_evidence_qc15 as Q15
import kit_evidence_qc16 as Q16
import kit_evidence_qc17 as Q17
import kit_evidence_qc18 as Q18
import kit_evidence_qc18b as Q18B
import kit_evidence_qc19a as Q19A
import kit_evidence_qc19b as Q19B
import kit_evidence_qc20b as Q20B
import kit_evidence_qc20a as Q20A
import kit_evidence_qc21a as Q21A
import kit_evidence_qc22a as Q22A
import kit_evidence_qc21b as Q21B
import kit_evidence_qc22b as Q22B
import kit_evidence_qc23a as Q23A
import kit_evidence_qc23b as Q23B
import kit_evidence_qc23c as Q23C
import kit_evidence_qc24b as Q24B
import kit_evidence_qc25a as Q25A
import kit_evidence_qc24c as Q24C
import kit_evidence_qc24a as Q24A
import kit_evidence_qc25c as Q25C
import kit_evidence_qc26b as Q26B
import kit_evidence_qc27b as Q27B
import kit_evidence_qc25b as Q25B
import kit_evidence_qc26a as Q26A
import kit_evidence_qc27a as Q27A
import kit_evidence_qc27c as Q27C
import kit_evidence_fp1g as FP1G
import kit_evidence_fp1a as F1A
import kit_evidence_fp1h as FP1H
import kit_evidence_fp2s as FP2S
import kit_evidence_fp2v as FP2V
import kit_evidence_fp2z as FP2Z
import kit_evidence_fp5p as FP5P
import kit_evidence_fp6p as FP6P
import kit_evidence_fp7p as FP7P
import kit_evidence_fp7ba as FP7BA
import kit_evidence_fp7bC as FP7BC
import kit_evidence_fp7bR2 as FP7BR2
import kit_evidence_fp8a as FP8A
import kit_evidence_fp8b as FP8B
import kit_evidence_fp8c as FP8C
import kit_evidence_fp8r3 as FP8R3
import kit_evidence_fp9 as FP9
import kit_evidence_fp2c3 as FP2C3
import kit_evidence_fp2d1 as FP2D1
import kit_evidence_fp2aa as FP2AA
import kit_evidence_fp2d3 as FP2D3
import kit_evidence_fp2e1 as FP2E1
import kit_evidence_fp2f1 as FP2F1
import kit_evidence_fp2e3 as FP2E3
import kit_evidence_fp2f2 as FP2F2
import kit_evidence_fp2f3 as FP2F3
import kit_evidence_fp7bB as FP7BB
import kit_evidence_fp2c2 as FP2C2
import kit_evidence_fp2c4 as FP2C4
import kit_evidence_fp2y as FP2Y
import kit_evidence_fp2c5 as FP2C5
import kit_evidence_fp2d2 as FP2D2
import kit_evidence_fp2e2 as FP2E2
import kit_evidence_fp2x2 as FP2X2
import kit_evidence_fp2u as FP2U
import kit_evidence_fp2c1 as FP2C1
import kit_evidence_fp2w as FP2W
import kit_evidence_fp2q as FP2Q
import kit_evidence_fp1b as FP1B
import kit_evidence_fp1e as FP1E
import kit_evidence_fp1d as FP1D
import kit_evidence_fp1f as FP1F
import kit_evidence_fp1c as FP1C
import kit_evidence_fp2p as FP2P
import kit_evidence_fp2r as FP2R
import kit_evidence_fp2t as FP2T
import kit_evidence_digitread as DR
import kit_evidence_asofnote as AN
import kit_gap_precision as GP

EV = K.EV
RESULTS = ('not_found', 'ocr_unreadable', 'source_unavailable', 'host_blocked', 'page_missing')
IMAGE_MODES = ('ocr_corrected', 'image_row')
NONSUBSTANTIVE = {'note', 'text_figure', 'scope', 'label_read', 'row', 'detail', 'rank_printed', 'caliber_in'}


class Result:
    def __init__(self, group, path, strict=False):
        self.group, self.path = group, path
        self.strict = strict       # --strict: the content rules of kit_evidence_rules.py are errors (default off: the checker behaves as before)
        self.errors, self.warnings = [], []
        self.lines = {}            # id -> obj (all parsed lines with an id)
        self.accepted = []         # ids of evidence lines without an error
        self.rejected = set()
        self.superseded = set()
        self.declared = {}         # declared sources
        self.counts = collections.Counter()
        self.coverage = {}

    def err(self, lineno, lid, code, msg):
        self.errors.append({'line': lineno, 'id': lid, 'code': code, 'msg': msg})
        if lid:
            self.rejected.add(lid)

    def warn(self, lineno, lid, code, msg):
        self.warnings.append({'line': lineno, 'id': lid, 'code': code, 'msg': msg})


def sin(x, container):
    """x in container for a value that may not be hashable (a malformed line)."""
    return isinstance(x, str) and x in container


BREAKDOWN_KEYS = {'strength': ('officers', 'enlisted', 'companies')}     # a breakdown one line gives and another does not is detail, not a different figure (same low, high and men)


def canon(v, field=None):
    drop = set(BREAKDOWN_KEYS.get(field, ()))
    if field == 'roster':
        drop.add('engaged')               # roster lines are compared on the unit and, apart, on what they state of engagement (see values_differ): 'not_stated' says nothing a line stating it could contradict

    def strip(x):
        if isinstance(x, dict):
            return {k: strip(y) for k, y in x.items() if k not in NONSUBSTANTIVE and (x is not v or k not in drop)}
        if isinstance(x, list):
            return [strip(y) for y in x]
        return x
    return json.dumps(strip(v), sort_keys=True, ensure_ascii=False)


def values_differ(members):
    """True when the lines of one identity state different values of the quantity. Roster lines: the unit as printed must agree, and so must the engagement the lines that state it give (yes / no / partly);
    a line whose engaged is 'not_stated' is no rival of a line that states it."""
    if len({canon(o['value'], o.get('field')) for _l, o in members}) > 1:
        return True
    if members and members[0][1].get('field') in BREAKDOWN_KEYS:
        # a breakdown that one line gives and another leaves out is detail; two lines that both give it must give the same (4 officers and 100 men against 5 officers and 99 men is a second statement of the figure)
        for k in BREAKDOWN_KEYS[members[0][1]['field']]:
            if len({json.dumps(o['value'][k], sort_keys=True) for _l, o in members if isinstance(o.get('value'), dict) and o['value'].get(k) is not None}) > 1:
                return True
    if members and members[0][1].get('field') == 'roster':
        stated = {o['value'].get('engaged') for _l, o in members if isinstance(o.get('value'), dict) and o['value'].get('engaged') not in (None, 'not_stated')}
        return len(stated) > 1
    return False


def identity(o):
    """The quantity a line states; a line that declares a `moment` (one time of one day) is a quantity of its own, so one unit at two moments of a day is an order in time and not a source conflict."""
    base = _identity(o)
    m = o.get('moment')
    return base + (' '.join(m.lower().split()),) if isinstance(m, str) and m.strip() else base


def _identity(o):
    f, v, u = o['field'], o.get('value') or {}, o.get('unit_id') or ('name:%s|%s' % (o['unit_name'].strip(), o.get('parent_unit_id')) if isinstance(o.get('unit_name'), str) and o['unit_name'].strip() else None)       # a unit the roster lacks is named by unit_name under its parent: its lines are compared with each other
    kf, ao = o.get('kit_field'), o.get('as_of')
    if f == 'roster':
        return (u, f)
    if f == 'commander':
        return (u, f, v.get('order'))
    if f == 'officer':
        return (u, f, str(v.get('name', '')).lower(), v.get('role'))
    if f == 'strength':
        return (u, f, o.get('basis'), ao, v.get('men'))
    if f == 'casualties':
        return (u, f, o.get('basis'), v.get('period'))
    if f in ('arms', 'dress'):
        return (u, f, kf, ao)
    if f == 'guns':
        return (u, f, v.get('state'), ao, v.get('scope'))
    return (u, f, ao)


class Kit:
    """Current values of the kit tables, for --diff only."""

    def __init__(self):
        def ld(n):
            with open(os.path.join(K.BT, 'kit', n), encoding='utf-8') as f:
                return json.load(f)
        self.ab = ld('artillery_batteries.json')
        self.cu = ld('cavalry_units.json')
        self.ks = ld('kit_specs.json')

    def now(self, unit_entry, field, kit_field=None):
        for k in (unit_entry or {}).get('kit', []):
            kid = k['id']
            c = self.ab['batteries'].get(kid) or self.cu['cards'].get(kid)
            if field == 'guns' and c and 'guns_printed' in c:
                return 'kit %s: %s (%s, %s)' % (kid, c['guns_printed'], c.get('tier'), ','.join(c.get('source_keys', [])[:3]))
            if field == 'commander' and c:
                return 'kit %s: %s' % (kid, c.get('commanders_printed') or c.get('commander_printed'))
            u = self.ks['units'].get(kid)
            if field in ('arms', 'dress') and u and kit_field in u.get('fields', {}):
                f = u['fields'][kit_field]
                return 'kit %s.%s: %s (%s)' % (kid, kit_field, '; '.join(a['item'] for a in f['allowed']), f['tier'])
        return None


def is_lead(rec):
    return bool(rec.get('lead')) or rec.get('class') in K.LEAD_CLASSES


_OTHERS = {}


def other_group_lines(group):
    """[(group, id, obj, local_path)]: every evidence line of the other groups' evidence files (a line another line supersedes is left out), cached by file stamp. A line that does not parse is skipped:
    its own group's check reports it."""
    out = []
    reg = {sid: rec.get('local_path') for sid, rec in K.registry().items()}
    for fn in sorted(os.listdir(K.EV)):
        if not fn.endswith('.jsonl') or fn in ('examples.jsonl',) or fn[:-6] == group:
            continue
        fp = os.path.join(K.EV, fn)
        st = (os.path.getmtime(fp), os.path.getsize(fp))
        hit = _OTHERS.get(fp)
        if hit is None or hit[0] != st:
            objs, declared = [], {}
            with open(fp, encoding='utf-8') as f:
                for raw in f:
                    if not raw.strip():
                        continue
                    try:
                        o = json.loads(raw)
                    except ValueError:
                        continue
                    if isinstance(o, dict):
                        objs.append(o)
                        if o.get('type') == 'source' and isinstance(o.get('id'), str):
                            declared[o['id']] = o.get('local_path')
            sup = {o['supersedes'] for o in objs if isinstance(o.get('supersedes'), str)}
            rows = []
            for o in objs:
                if o.get('type') == 'evidence' and isinstance(o.get('id'), str) and o['id'] not in sup:
                    rows.append((fn[:-6], o['id'], o, declared.get(o.get('source_id')) or reg.get(o.get('source_id'))))
            hit = _OTHERS[fp] = (st, rows)
        out.extend(hit[1])
    return out


def check_group(group, path, any_unit=False, want_diff=False, strict=False):
    gdoc = K.groups_doc()
    R = Result(group, path, strict)
    if any_unit:
        units = {u['unit_id']: (g, u) for g in gdoc['groups'] for u in g['units']}
    else:
        g = next((g for g in gdoc['groups'] if g['id'] == group), None)
        if g is None:
            raise SystemExit('%s is not a group of groups.json (%s)' % (group, ', '.join(x['id'] for x in gdoc['groups'])))
        units = {u['unit_id']: (g, u) for u in g['units']}
    kit = Kit() if want_diff else None
    cat = gdoc['catalog']
    parsed = []
    with open(path, encoding='utf-8') as f:
        for n, raw in enumerate(f, 1):
            if not raw.strip():
                continue
            try:
                o = json.loads(raw)
            except ValueError as e:
                R.err(n, None, 'JSON', 'line %d: %s' % (n, e))
                continue
            if not isinstance(o, dict):
                R.err(n, None, 'JSON', 'line %d is not an object' % n)
                continue
            parsed.append((n, o))
    # pass 1: ids, types, source declarations
    seen = {}
    for n, o in parsed:
        lid = o.get('id')
        t = o.get('type')
        if not sin(t, K.LINE_TYPES):
            R.err(n, lid if isinstance(lid, str) else None, 'TYPE', 'type %r' % (t,))
            continue
        if not isinstance(lid, str) or not K.ID_RE.match(lid) or lid.split(':')[0] != group:
            R.err(n, lid if isinstance(lid, str) else None, 'ID', 'id %r must look like %s:0001' % (lid, group))
            continue
        if lid in seen:
            R.err(n, lid, 'ID', 'id %s is used on lines %d and %d' % (lid, seen[lid], n))
            continue
        seen[lid] = n
        R.lines[lid] = o
        R.counts[t] += 1
        extra = set(o) - K.ALLOWED_KEYS[t]
        if extra:
            R.err(n, lid, 'KEYS', 'keys not allowed on a %s line: %s' % (t, ', '.join(sorted(extra))))
        miss = K.REQUIRED_KEYS[t] - set(o)
        if t == 'evidence' and o.get('basis') == 'derived':
            miss -= {'source_id', 'quote'}
        if t == 'evidence' and o.get('tier') == 'plausible-procedural':
            miss -= {'source_id', 'quote'}
        if miss:
            R.err(n, lid, 'KEYS', 'missing keys: %s' % ', '.join(sorted(miss)))
        if t == 'source':
            declare(R, n, o)
    # pass 2: lines
    order = {lid: n for lid, n in seen.items()}
    for n, o in parsed:
        lid = o.get('id')
        if lid not in seen or seen[lid] != n or lid in R.rejected and o.get('type') == 'source':
            continue
        t = o['type']
        if t == 'gap':
            check_gap(R, n, o, units)
        elif t == 'evidence':
            check_evidence(R, n, o, units, order, kit, cat)
    # pass 2b: the copy audit of the text of every line (the packer's own rules)
    audit_pass(R, parsed, seen)
    # pass 3: supersession, conflicts, collisions
    for lid, o in R.lines.items():
        s = o.get('supersedes')
        if s:
            if not sin(s, R.lines) or order.get(s, 1 << 30) >= order[lid]:
                R.err(order[lid], lid, 'SUPERSEDES', 'supersedes %r: no earlier line of this file' % s)
            else:
                R.superseded.add(s)
    active = [(lid, o) for lid, o in R.lines.items() if o['type'] == 'evidence' and lid not in R.rejected and lid not in R.superseded and o.get('tier') in ('documented', 'inferred')]
    groups_by_id = collections.defaultdict(list)
    for lid, o in active:
        if (o.get('unit_id') is None and not (isinstance(o.get('unit_name'), str) and o['unit_name'].strip())) or not isinstance(o.get('value'), dict):
            continue
        groups_by_id[identity(o)].append((lid, o))
    sets = collections.defaultdict(list)
    for lid, o in R.lines.items():
        c = o.get('conflict')
        if c is None or o['type'] != 'evidence':
            continue
        if not (isinstance(c, dict) and set(c) == {'key', 'alt'} and isinstance(c['key'], str) and K.CONFLICT_RE.match(c['key']) and isinstance(c['alt'], str) and 0 < len(c['alt']) <= 20):
            R.err(order[lid], lid, 'CONFLICT', 'conflict must be {"key": "<unit>|<field>|<detail>", "alt": "A"}')
            continue
        sets[c['key']].append((lid, o))
    for key, members in sets.items():
        alts = [o['conflict']['alt'] for _l, o in members]
        shape = {(o.get('unit_id'), o.get('field'), o.get('kit_field')) for _l, o in members}
        if len(members) < 2 or len(set(alts)) != len(alts) or len(shape) != 1:
            for lid, _o in members:
                R.err(order[lid], lid, 'CONFLICT', 'conflict set %r needs at least two lines of one unit and field with different alt labels' % key)
    in_set = {lid for ms in sets.values() for lid, _o in ms}
    for ident, whole in groups_by_id.items():
        for members in Q19B.disjoint_parts(whole[0][1]['field'], whole):          # QC 19: two commander lines of one order whose dated windows share no day are two moments, not rivals (DEC-QC19-SUPERSEDE)
            if values_differ(members) and not all(lid in in_set for lid, _o in members):
                ids = ', '.join(l for l, _o in members)
                for lid, _o in members[1:]:
                    if lid not in in_set:
                        R.err(order[lid], lid, 'CONFLICT', 'lines %s state different values of the same quantity %s and declare no conflict (set conflict: {"key", "alt"} on each, or supersede the wrong line)' % (ids, ' '.join(str(x) for x in ident)))
    if strict:
        live = [(lid, o) for lid, o in active if lid not in R.rejected and isinstance(o.get('value'), dict) and o.get('unit_id')]
        paths = {sid: rec.get('local_path') for sid, rec in list(K.registry().items()) + list(R.declared.items())}
        same_passage = RU.same_passage_findings(live, paths, other_group_lines(R.group))
        for lid, msg in RU.disagreements(live, in_set).items():
            R.err(order[lid], lid, 'FIGURE_DISAGREE', msg)
        fired = {}
        for code, found in (('CONFLICT_MEMBER', RU.conflict_membership(live)), ('ASOF_ARRIVAL', RU.arrival_findings(live)), ('ASOF_SIBLING', RU.sibling_findings(live)),
                            ('ASOF_CORPS_DAY1', RU.corps_day1_findings(live)), ('COMPONENT_CLASH', RU.component_clash(live)),
                            ('SAME_PASSAGE_ASOF', same_passage), ('NOTE_ASOF_STALE', RU.note_stale_findings(live)), ('COMPUTED_BOUND', RU.computed_bound_findings(live)),
                            ('ENGAGED_YES_UNSUPPORTED', RU.engaged_findings(live)), ('BREAKDOWN_SUM', RU.breakdown_findings(live)), ('DUPLICATE_LINE', RU.duplicate_findings(live)),
                            ('PROCESS_TRACE', RU.process_trace_findings(live)), ('ENGAGED_NO_UNSUPPORTED', RU.engaged_no_findings(live)), ('ENGAGED_MISREAD', RU.engaged_misread_findings(live)),
                            ('DISTINCT_BASIS_VS_CONFLICT', Q12.distinct_basis_findings(live)), ('SAME_PASSAGE_TIER', Q12.same_passage_tier_findings(live, paths)), ('DETAIL_UNITS_IN_QUOTE', Q12.detail_units_findings(live)),
                            ('RANK_PRINTED_FORM', {k: v for k, v in Q12.rank_printed_findings(live).items() if v.startswith('RANK_PRINTED_FORM')}), ('RANK_NOT_PRINTED', {k: v for k, v in Q12.rank_printed_findings(live).items() if v.startswith('RANK_NOT_PRINTED')}),
                            ('DIGITS_WAIVER_NOT_SCANNED', Q12.digits_waiver_findings(live)), ('ROW_ARITHMETIC', RS.row_arithmetic_findings(live)),
                            ('NOTE_COPIED_FAR', Q15.copied_groups(dict(live))),
                            ('SUPERSEDE_UNDERIVED', Q18B.supersede_underived(live)), ('NOTE_FIGURE_OCR', Q18B.figure_ocr_findings(live)),
                            ('SUPERSEDE_DAY', Q19B.supersede_day([(lid, o) for lid, o in R.lines.items() if o['type'] == 'evidence' and lid not in R.rejected])),
                            ('LIST_DAY_WIDER', Q19B.list_day_wider(live)), ('CONFLICT_PERIOD_KEY', Q21B.conflict_period_findings(live)), ('NOTE_ORGTABLE_PAGE', Q22A.orgtable_page_findings(live)), ('DERIVED_ON_ALTERNATIVE', Q22B.derived_alternative_findings(live))):
            fired.setdefault(code, set()).update(found)
            for lid, msg in found.items():
                good, _bad = RU.waivers(R.lines[lid])
                if code == 'SAME_PASSAGE_ASOF' and 'ASOF_SIBLING' in good and code not in good:
                    good = dict(good, **{code: good['ASOF_SIBLING']})            # one reason covers both readings of the same shared sentence
                if code in good:
                    R.warn(order[lid], lid, 'RULE_WAIVED', '%s: %s' % (code, good[code]))
                elif RU.level(code) == 'warning':
                    R.warn(order[lid], lid, code, msg)
                else:
                    R.err(order[lid], lid, code, msg)
        for lid, msg in RU.stale_group_waivers(live, fired).items():          # a waiver of a group rule that finds nothing on its line (the line-level rules report theirs in RU.resolve)
            R.err(order[lid], lid, 'WAIVER', msg)
        for lid, o in R.lines.items():                                                                       # QC 12: a gap searched with other words says nothing of its field
            msg = Q12.gap_terms_findings(o) if isinstance(o, dict) and o.get('type') == 'gap' else None
            if msg:
                R.err(order[lid], lid, 'GAP_TERMS_COVER_FIELD', msg)
        for lid, o in R.lines.items():                                                                       # QC 13: a gap says what was run, and the run covered all held sources
            if isinstance(o, dict) and o.get('type') == 'gap':
                for code, msg in Q13.gap_scope_findings(o) + Q13.gap_search_findings(o) + Q13.gap_recall_findings(o) + Q14.gap_findings(o) + FP5P.gap_findings(o):
                    (R.warn if RU.level(code) == 'warning' and not (code == 'GAP_SEARCH_ALL_SOURCES' and GP.error_level(R.group, o)) else R.err)(order[lid], lid, code, msg)
        for lid, msg in RU.moment_in_conflict_set([(lid, o) for lid, o in R.lines.items() if o['type'] == 'evidence']).items():
            R.err(order[lid], lid, 'FIGURE_DISAGREE', msg)
    R.accepted = [lid for lid, o in R.lines.items() if o['type'] == 'evidence' and lid not in R.rejected and lid not in R.superseded]
    coverage(R, units)
    return R


def audit_pass(R, parsed, seen):
    """The packer's copy audit (kit_evidence_lib.audit_strings) over every string of every line: the text of a line can reach shipped data, and a shipped file must not say how it was made.
    A hit in a free-text member (note, basis_note, detail, terms ...) is an error of that line; a hit in a quoted or printed member (quote, printed name, label) is a warning, because a quotation cannot be altered."""
    items = []
    for n, o in parsed:
        lid = o.get('id')
        if not isinstance(lid, str) or seen.get(lid) != n:
            continue
        for key, path, s in K.audit_texts(o):
            items.append((n, lid, key, path, s))
    hits = K.audit_strings([it[4] for it in items])
    if hits is None:
        R.warn(0, None, 'AUDIT_SKIPPED', 'node or tools/bt/pack_theatre.mjs is not available: the text of the lines was not audited')
        return
    done = set()
    for i, word in hits:
        n, lid, key, path, s = items[i]
        code = 'AUDIT_QUOTE' if key in K.QUOTE_LIKE_KEYS else 'AUDIT'
        if (lid, code, path) in done:
            continue
        done.add((lid, code, path))
        at = s.lower().find(word.lower().strip('("\'\u201c\u2018>['))
        msg = '%s has "%s": ...%s...' % (path, word, s[max(0, at - 40): at + len(word) + 40].replace('\n', ' ')) if at >= 0 else '%s has "%s"' % (path, word)
        if code == 'AUDIT':
            R.err(n, lid, code, msg)
        else:
            R.warn(n, lid, code, msg)


def declare(R, n, o):
    lid = o['id']
    reg = K.registry()
    if o['id'] in reg or o['id'] in R.declared:
        R.err(n, lid, 'DECLARE', 'source id %s already exists' % o['id'])
        return
    cls = o.get('class')
    if cls not in K.DECLARABLE_CLASSES:
        R.err(n, lid, 'DECLARE', 'class %r is not one of %s' % (cls, ', '.join(K.DECLARABLE_CLASSES)))
        return
    lp = o.get('local_path')
    p = os.path.join(K.ROOT, lp) if isinstance(lp, str) else None
    if not p or not os.path.isfile(p) or not os.path.abspath(p).startswith(os.path.join(K.ROOT, 'tmp') + os.sep) and not os.path.abspath(p).startswith(os.path.join(K.ROOT, 'docs') + os.sep):
        R.err(n, lid, 'DECLARE', 'local_path %r is not a file under tmp/ or docs/' % lp)
        return
    sha = K.sha256_file(p)
    if o.get('sha256') and o['sha256'] != sha:
        R.err(n, lid, 'DECLARE', 'sha256 differs from the file (%s)' % sha)
        return
    rp = os.path.relpath(p, K.ROOT).replace('\\', '/')
    if rp.startswith('docs/battle-theatre/GOVERNANCE/horde/ws-kit/roll-reads/') and rp.endswith('.txt'):
        # a roll reading (kit_rollread.py): the text, the spec and the record agree, every crop of a row has its hash
        import kit_rollread as RR
        for m in RR.verify_static(os.path.basename(rp)[:-4]):
            R.err(n, lid, 'DECLARE', 'roll reading: %s' % m)
        if R.errors and R.errors[-1]['id'] == lid:
            return
    with open(p, encoding='utf-8', newline='') as f:
        chars = len(f.read())
    R.declared[o['id']] = {'title': o['title'], 'class': cls, 'class_note': 'declared in the evidence file of group %s' % R.group, 'lead': cls in K.LEAD_CLASSES, 'local_path': lp, 'sha256': sha, 'chars': chars,
                           'part': o.get('part'), 'index': None, 'page_model': 'none', 'url': o.get('url')}


def src_of(R, sid):
    if not isinstance(sid, str):
        return None
    reg = K.registry()
    return reg.get(sid) or R.declared.get(sid)


def check_gap(R, n, o, units):
    lid = o['id']
    ids = o.get('unit_ids') if o.get('unit_ids') is not None else ([o['unit_id']] if o.get('unit_id') else [])
    fields = o.get('fields') if o.get('fields') is not None else ([o['field']] if o.get('field') else [])
    if not isinstance(ids, list):
        ids = [ids]
    if not ids or any(not sin(u, units) for u in ids):
        R.err(n, lid, 'UNIT', 'a gap line names units of this group in unit_id or unit_ids (unknown: %s)' % ', '.join(str(u) for u in ids if not sin(u, units)) if ids else 'a gap line names units of this group in unit_id or unit_ids')
    if not isinstance(fields, list) or not fields or any(not sin(f, K.FIELDS) for f in fields):
        R.err(n, lid, 'FIELD', 'fields: %s' % ', '.join(K.FIELDS))
    sr = o.get('searched')
    if not isinstance(sr, list) or not sr or not all(isinstance(x, dict) and x.get('terms') and (src_of(R, x.get('source_id')) is not None) for x in sr):
        R.err(n, lid, 'GAP', 'searched: a list of {"source_id": <known source>, "terms": "<what you searched>"}')
    if o.get('result') not in RESULTS:
        R.err(n, lid, 'GAP', 'result is one of %s' % ', '.join(RESULTS))
    if o.get('kit_field') is not None and o['kit_field'] not in K.KIT_FIELDS and o['kit_field'] != '*':
        R.err(n, lid, 'KITFIELD', 'kit_field %r' % o['kit_field'])


def check_evidence(R, n, o, units, order, kit, cat):
    lid = o['id']
    E = lambda code, msg: R.err(n, lid, code, msg)
    W = lambda code, msg: R.warn(n, lid, code, msg)
    # unit
    uid = o.get('unit_id')
    entry = None
    if uid is None:
        if not (isinstance(o.get('unit_name'), str) and sin(o.get('parent_unit_id'), units)):
            E('UNIT', 'unit_id null needs unit_name and a parent_unit_id of this group')
    elif not sin(uid, units):
        E('UNIT', 'unit_id %r is not a unit of this group' % (uid,))
    else:
        entry = units[uid][1]
    f = o.get('field')
    if not sin(f, K.FIELDS):
        E('FIELD', 'field %r' % (f,))
        return
    kf = o.get('kit_field')
    if f == 'arms':
        if kf not in K.ARMS_KIT_FIELDS:
            E('KITFIELD', 'arms needs kit_field in %s' % ', '.join(K.ARMS_KIT_FIELDS))
    elif f == 'dress':
        if kf not in K.DRESS_KIT_FIELDS:
            E('KITFIELD', 'dress needs kit_field in %s' % ', '.join(K.DRESS_KIT_FIELDS))
    elif kf is not None:
        E('KITFIELD', 'kit_field belongs to arms and dress lines only')
    tier = o.get('tier')
    if tier not in K.TIERS:
        E('TIER', 'tier %r is one of %s' % (tier, ', '.join(K.TIERS)))
        return
    basis = o.get('basis')
    if not sin(basis, K.BASES[f]):
        E('BASIS', 'basis %r for %s is one of %s' % (basis, f, ', '.join(K.BASES[f])))
    # value
    errs = []
    K.check_value(K.FIELD_SPECS[f], o.get('value'), 'value', errs)
    for m in errs:
        E('VALUE', m)
    if not errs and isinstance(o.get('value'), dict):
        v = o['value']
        if f == 'arms':
            for w in v['weapons']:
                if w.get('weapon_id') is not None and w['weapon_id'] not in cat['weapons']:
                    E('VALUE', 'weapon_id %r is not in the weapon catalog (groups.json catalog.weapons); use null and describe it in printed' % w['weapon_id'])
        elif f == 'dress':
            for it in v['items']:
                if it.get('item_id') is not None and it['item_id'] not in cat['kit_items']:
                    E('VALUE', 'item_id %r is not in the item catalog (groups.json catalog.kit_items); use null and describe it in printed' % it['item_id'])
        elif f == 'guns':
            for pc in v['pieces']:
                for tid in ([pc['type_id']] if pc.get('type_id') else []) + list(pc.get('type_candidates') or []):
                    if tid not in cat['artillery_pieces']:
                        E('VALUE', 'piece type %r is not in the catalog (groups.json catalog.artillery_pieces)' % tid)
            if v.get('total') is not None and all(isinstance(pc.get('count'), int) for pc in v['pieces']) and sum(pc['count'] for pc in v['pieces']) != v['total']:
                E('VALUE', 'total %d is not the sum of the piece counts %d' % (v['total'], sum(pc['count'] for pc in v['pieces'])))
    if o.get('as_of') is not None and not (isinstance(o['as_of'], str) and K.DATE_RE.match(o['as_of'])):
        E('DATE', 'as_of %r' % (o['as_of'],))
    elif isinstance(o.get('as_of'), str) and not re.match(r'^1863-(06-(2[6-9]|30)|07-(0[1-9]|1[0-6]))', o['as_of']):
        W('OFF_FIELD', 'as_of %s is outside 26 June to 16 July 1863' % o['as_of'])
    if isinstance(o.get('value'), dict):
        for k in ('from', 'to'):
            if isinstance(o['value'].get(k), str) and not K.DATE_RE.match(o['value'][k]):
                E('DATE', 'value.%s %r' % (k, o['value'][k]))
    if f == 'strength' and isinstance(o.get('value'), dict):
        v = o['value']
        if isinstance(v.get('low'), int) and isinstance(v.get('high'), int) and v['low'] > v['high']:
            E('VALUE', 'strength low %d is above high %d' % (v['low'], v['high']))
    if f == 'casualties' and isinstance(o.get('value'), dict) and isinstance(o['value'].get('combined'), list) and not errs:
        for c in o['value']['combined']:
            if len(set(c['kinds'])) != len(c['kinds']):
                E('VALUE', 'combined kinds %s repeat a kind' % c['kinds'])
            if isinstance(c.get('officers'), int) and isinstance(c.get('enlisted'), int) and c['officers'] + c['enlisted'] != c['total']:
                E('VALUE', 'combined officers %d and enlisted %d add to %d, not the total %d' % (c['officers'], c['enlisted'], c['officers'] + c['enlisted'], c['total']))
    if entry is not None and f in ('guns', 'horses', 'ammunition') and entry.get('arm') not in ('artillery', 'cavalry') and f == 'guns' and entry['level'] not in ('artillery_brigade', 'artillery_battalion', 'artillery_group', 'battery'):
        W('UNIT_FIELD', 'guns on a %s' % entry['level'])
    if entry is not None and f == 'arms' and entry.get('arm') == 'artillery':
        W('UNIT_FIELD', 'arms of an artillery unit: the pieces go in a guns line')
    # derived / inferred / procedural
    df = o.get('derived_from')
    if df is not None:
        if not (isinstance(df, list) and df and all(isinstance(x, str) and x in R.lines and order.get(x, 1 << 30) < order[lid] for x in df)):
            E('DERIVED', 'derived_from lists ids of earlier lines of this file')
    if basis == 'derived' and not df:
        E('DERIVED', 'a derived line needs derived_from')
    if tier == 'inferred' and not (df or (isinstance(o.get('note'), str) and o['note'].strip())):
        E('DERIVED', 'an inferred line says in note why the quote supports the value, or lists derived_from')
    if tier == 'plausible-procedural':
        if not (isinstance(o.get('note'), str) and o['note'].strip() and isinstance(o.get('register_proposal'), str) and o['register_proposal'].strip()):
            E('PROCEDURAL', 'plausible-procedural lines need note and register_proposal')
        return
    if basis == 'derived' and not o.get('quote'):
        if tier == 'documented':
            E('TIER', 'a derived line is inferred at most')
        return
    # source and quote
    sid = o.get('source_id')
    rec = src_of(R, sid)
    if rec is None:
        E('SOURCE', 'source_id %r is not in sources.json and not declared' % (sid,))
        return
    if tier in ('documented', 'inferred') and is_lead(rec):
        E('LEAD', 'source %s is a lead (%s): it can support a gap note or a lead value, never a documented or inferred line' % (sid, rec['class']))
    if rec.get('part') is not None and (type(o.get('part')) is not int or o.get('part') != rec['part']):
        E('PART', 'part must be %s for %s' % (rec['part'], sid))
    if rec.get('part') is None and o.get('part') is not None:
        E('PART', 'part is null for %s' % sid)
    q = o.get('quote')
    mode = o.get('quote_mode', 'exact')
    if not sin(mode, K.QUOTE_MODES):
        E('QUOTE', 'quote_mode %r is one of %s' % (mode, ', '.join(K.QUOTE_MODES)))
        return
    qmin = 3 if mode == 'image_row' else K.QUOTE_MIN
    if not isinstance(q, str) or len(K.norm(q)) < qmin or len(K.norm(q)) > K.QUOTE_MAX:
        E('QUOTE', 'quote must be %d to %d characters' % (qmin, K.QUOTE_MAX))
        return
    if len(K.norm(q)) > 400:
        W('LONG_QUOTE', '%d characters' % len(K.norm(q)))
    off = o.get('offset')
    if not isinstance(off, int) or isinstance(off, bool) or off < 0:
        E('OFFSET', 'offset is the character offset of the first character of the quote in the source text')
        return
    try:
        src = K.get_source(sid, R.declared)
    except FileNotFoundError as e:
        E('SOURCE', str(e))
        return
    start = end = None
    hits = src.locate(q)
    if mode in ('exact', 'image_row'):
        if not hits:
            ci = src.locate_ci(q)
            E('QUOTE_NOT_FOUND', 'not in %s (copy the text exactly; the OCR errors stay)%s' % (sid, ' - a case-insensitive match exists at offset %d' % ci if ci is not None else ''))
            return
        good = [h for h in hits if h['start'] == off]
        if not good:
            E('OFFSET', 'the quote starts at offset %s, not %d' % (', '.join(str(h['start']) for h in hits[:6]), off))
            return
        start, end = good[0]['start'], good[0]['end']
        if good[0]['via'] == 'hyphen':
            W('HYPHEN', 'matched with line-end hyphenation ignored')
    elif o.get('image_read') is not None:
        # DEC-OCR-DIGIT: a digit or an ordinal corrected to the printed reading, on a scan record (kit_evidence_digitread.py)
        start, end, ierrs = DR.verify(o, src, lid, off, entry)
        for m in ierrs:
            E('IMAGE_READ', m)
        if start is None:
            return
        W('OCR_DIGIT_CORRECTED', 'a digit or an ordinal corrected to the scan: %s' % '; '.join('%s -> %s' % (c['ocr'], c['printed']) for c in o['image_read']['changes'] if isinstance(c, dict)))
    else:
        if hits and any(h['start'] == off for h in hits):
            start, end = off, next(h['end'] for h in hits if h['start'] == off)
        else:
            fz = src.fuzzy(q, off)
            if not fz or abs(fz['start'] - off) > 80:
                E('QUOTE_NOT_FOUND', 'ocr_corrected: no passage of %s within 4,000 characters of offset %d matches the quote closely (>= 0.88 per token on average)' % (sid, off))
                return
            start, end = fz['start'], fz['end']
            W('OCR_CORRECTED', 'matched at %.3f similarity at offset %d' % (fz['score'], start))
    if o.get('image_read') is not None and mode != 'ocr_corrected':
        E('IMAGE_READ', 'image_read belongs to quote_mode ocr_corrected (a digit or an ordinal corrected to the printed reading)')
    if mode in IMAGE_MODES:
        im = o.get('image')
        ok = isinstance(im, dict) and isinstance(im.get('pdf_page'), int) and isinstance(im.get('dpi'), int) and 40 <= im['dpi'] <= 400 and set(im) <= {'pdf_page', 'dpi', 'note'}
        if not ok:
            E('IMAGE', 'quote_mode %s needs image {"pdf_page": N, "dpi": D}' % mode)
        elif src.kind == 'or27' and src.leafmap:
            r = src.leafmap.at(start)
            if r and im['pdf_page'] != r['leaf'] + 1:
                E('IMAGE', 'pdf_page %d is not the scan page of offset %d (it is %d)' % (im['pdf_page'], start, r['leaf'] + 1))
        if mode == 'image_row':
            if f not in ('casualties', 'strength'):
                E('IMAGE', 'image_row is for rows of a return of casualties or an abstract of strength')
            else:
                v = o.get('value') if isinstance(o.get('value'), dict) else {}
                if not isinstance(v.get('row'), list) or not isinstance(v.get('row_columns'), list) or len(v['row']) != len(v['row_columns']):
                    E('IMAGE', 'value.row (the printed figures in print order) and value.row_columns (their column names, same length) are required')
    # page and report
    page, lo, hi, note = src.page_at(start)
    pg = o.get('printed_page')
    rng = re.match(r'^(\d+)-(\d+)$', pg) if isinstance(pg, str) else None
    if pg is not None and not (type(pg) is int or rng):
        E('PAGE', 'printed_page is an integer, or a range "a-b" where the page model of a state volume knows only the range')
    elif src.kind == 'or27':
        if page is None:
            W('PAGE_UNCHECKED', note)
        elif pg != page:
            E('PAGE', 'printed_page is %s by the leaf map, not %r (do not take pages from or27_find: its running-head model can be off by pages)' % (page, pg))
    elif lo is not None:
        if pg is None:
            W('PAGE_UNCHECKED', 'give printed_page (%s by %s)' % ('%s-%s' % (lo, hi) if hi != lo else lo, note))
        elif rng:
            if (int(rng.group(1)), int(rng.group(2))) != (lo, hi):
                E('PAGE', 'printed_page range %s is not the range %s-%s of the page model (%s)' % (pg, lo, hi, note))
        elif not (lo <= pg <= hi):
            E('PAGE', 'printed_page %s is outside %s-%s (%s)' % (pg, lo, hi, note))
        elif hi != lo:
            W('PAGE_RANGE', 'the page model knows only %s-%s; %s is your reading of the running heads near the passage' % (lo, hi, pg))
    else:
        W('PAGE_UNCHECKED', note)
    if page is not None:
        pe, _l, _h, _n = src.page_at(max(start, end - 1))
        if pe is not None and pe != page and o.get('printed_page_end') != pe:
            W('PAGE_END', 'the quote ends on page %s' % pe)
    rid, rs, re_ = src.record_at(start)
    if rid != o.get('report_id'):
        edge = None
        if rid is not None and rs is not None and (start - rs < 2000 or re_ - start < 2000):
            edge = src.record_at(max(0, rs - 1))[0] if start - rs < 2000 else src.record_at(re_)[0]
        if edge is not None and edge == o.get('report_id'):
            W('REPORT_EDGE', 'the quote is near the edge of %s and %s' % (rid, edge))
        else:
            E('REPORT', 'the quote lies in %s, not %r' % (rid, o.get('report_id')))
    # numbers
    if tier == 'documented' and mode in ('exact', 'ocr_corrected') and isinstance(o.get('value'), dict):
        need = K.value_numbers(f, o['value'])
        have = K.numbers_in_text(K.norm(q))
        miss = [x for x in need if x not in have]
        if miss:
            if o.get('waive_numbers'):
                W('NUMBERS_WAIVED', '%s: %s' % (miss, o['waive_numbers']))
            else:
                E('NUMBERS', 'numbers %s of value are not in the quote' % miss)
    if mode == 'image_row' and not errs and isinstance(o.get('value'), dict) and isinstance(o['value'].get('row'), list) and isinstance(o['value'].get('row_columns'), list) and len(o['value']['row']) == len(o['value']['row_columns']):
        v = o['value']
        row, cols = v['row'], v['row_columns']
        waived = bool(o.get('waive_numbers'))
        if f == 'casualties':
            if tuple(cols) not in K.CAS_LAYOUTS:
                E('IMAGE', 'row_columns of a casualty row is one of: %s' % ' / '.join(', '.join(l) for l in K.CAS_LAYOUTS))
            else:
                for name, cell in zip(cols, row):
                    if name == 'aggregate':
                        want = v.get('total')
                    else:
                        cat, _, part = name.partition('_')
                        want = v[cat].get(part or 'total')
                    if (cell or 0) != (want or 0):
                        E('CHECK', 'value.%s is %s but the row figure read for %s is %s' % ('total' if name == 'aggregate' else name.replace('_', '.'), want, name, cell))
                parts = sum((c or 0) for n_, c in zip(cols, row) if n_ != 'aggregate')
                agg = row[cols.index('aggregate')]
                if agg is not None and parts != agg:
                    if waived:
                        W('NUMBERS_WAIVED', 'the figures add to %d, the print says %s: %s' % (parts, agg, o['waive_numbers']))
                    else:
                        E('CHECK', 'the figures add to %d but the printed aggregate is %s: a figure was misread (or the print footnotes the row: waive_numbers with the reason)' % (parts, agg))
        else:
            used = [x for x in (v.get('low'), v.get('high')) if x is not None]
            if any(x not in [c for c in row if c is not None] for x in used):
                E('CHECK', 'low and high must be figures of value.row (the printed figure is the value; a sum of two columns is a derived line)')
            idn = v.get('identity')
            if idn is None:
                W('NO_IDENTITY', 'no identity of the printed row was given (a total that the other cells add up to)')
            elif max(idn['sum'] + [idn['equals']]) >= len(row) or any(row[k] is None for k in idn['sum'] + [idn['equals']]):
                E('CHECK', 'identity points at cells that do not exist or are empty')
            elif sum(row[k] for k in idn['sum']) != row[idn['equals']]:
                if waived:
                    W('NUMBERS_WAIVED', 'identity does not hold in the print: %s' % o['waive_numbers'])
                else:
                    E('CHECK', 'identity fails: cells %s add to %d, cell %d is %d: a figure was misread' % (idn['sum'], sum(row[k] for k in idn['sum']), idn['equals'], row[idn['equals']]))
    if f == 'casualties' and tier == 'documented' and mode == 'exact' and not errs and isinstance(o.get('value'), dict):
        v = o['value']
        tot = sum((v[k].get('total') if v[k].get('total') is not None else (v[k].get('officers') or 0) + (v[k].get('enlisted') or 0)) for k in ('killed', 'wounded', 'missing'))
        if v.get('total') is not None and tot != v['total'] and K.casualty_kinds_stated(v):         # a statement that gives only the aggregate (no kind stated) has nothing to add up: its figure is checked against the quote
            E('CHECK', 'killed, wounded and missing add to %d, not the stated total %s' % (tot, v['total']))
        if o.get('basis') == 'casualty_return':
            E('TABLE', 'a row of the Return of Casualties has scrambled columns in the OCR: use quote_mode image_row')
    if R.strict:
        # content rules (kit_evidence_rules.py): dates, names, enlisted_only, hedges; each can be waived with a stated reason (waive_rules)
        for c, m in RU.shape_errors(o):
            E(c, m)
        anchor_text, anchor_recs = check_anchors(R, n, o, src, E)
        bdays, bfind = Q15.basis_verify(o, src, start, end)          # as_of_basis: the structured basis of the days (the days it proves stand beside the quote and the anchors)
        for c, m in bfind:
            E(c, m)
        fp2v_found = FP2V.line_findings(o)          # FP3 fix lane V: added to the findings of the call below (a separate resolve would call every other waiver stale)
        o_n = Q15.rules_view(o, R.lines)         # a name carried from the line this one supersedes is read as the name the line's own quote prints (SUPERSEDE_NAME judges the carry)
        errs_r, waived = RU.resolve(o, RU.line_findings(o_n, entry, (anchor_text + ' ' + Q15.basis_support_text(o, bdays)).strip(), anchors=anchor_recs, ctx=quote_context(src, start, end)) + Q13.line_findings(o_n, entry, anchor_recs, bdays) + Q14.line_findings(o_n, entry, anchor_recs, src, start, end) + Q15.line_findings(o, R.lines) + Q16.line_findings(o, anchor_recs) + Q17.line_findings(o) + Q18B.line_findings(o) + Q19A.line_findings(o) + Q19B.line_findings(o) + Q20B.line_findings(o) + Q20A.line_findings(o, getattr(src, 'raw', None), start, end) + Q21A.line_findings(o, getattr(src, 'raw', None), start, end) + Q21B.line_findings(o) + Q22B.line_findings(o, getattr(src, 'raw', None), start, end) + Q23B.line_findings(o, entry, R.lines) + Q23C.line_findings(o, entry, R.lines) + Q24B.line_findings(o) + Q25A.line_findings(o, getattr(src, 'raw', None), start, end) + Q24C.line_findings(o, entry, R.lines) + Q22A.line_findings(o, getattr(src, 'raw', None), start, end) + Q23A.line_findings(o, getattr(src, 'raw', None), start, end) + Q24A.line_findings(o, src, start, end, R.lines, R.declared) + Q25C.line_findings(o, R.lines, getattr(src, 'raw', None)) + Q26B.line_findings(o, entry) + Q27B.line_findings(o, R.lines, getattr(src, 'raw', None), start, end) + Q25B.line_findings(o, src, start, end, R.lines) + Q26A.line_findings(o, src, start, end, R.lines) + Q27A.line_findings(o, src, start, end, R.lines) + FP2D3.line_findings(o, src, start, end, R.lines) + FP2E3.line_findings(o, src, start, end, R.lines) + FP2F3.line_findings(o, src, start, end, R.lines) + FP7BB.line_findings(o, src, start, end, R.lines) + FP2F2.line_findings(o, src, start, end, R.lines) + FP6P.line_findings(o, src, start, end, R.lines) + FP7P.line_findings(o, src, start, end, R.lines) + FP7BA.line_findings(o, src, start, end, R.lines) + FP7BC.line_findings(o) + FP7BR2.line_findings(o) + FP8A.line_findings(o) + FP8B.line_findings(o) + FP8C.line_findings(o, src, start, end, R.lines, R.declared) + FP8R3.line_findings(o) + FP9.line_findings(o) + FP2E1.line_findings(o, src, start, end, R.lines) + FP2F1.line_findings(o, src, start, end, R.lines) + Q27C.line_findings(o, src, start, end, R.lines) + FP1G.line_findings(o, src, start, end, R.lines) + F1A.line_findings(o) + FP1H.line_findings(o) + FP2S.line_findings(o) + FP2Z.line_findings(o) + FP5P.line_findings(o, src, start, end, R.lines) + FP2C3.line_findings(o, src, start, end, R.lines) + FP2D1.line_findings(o, src, start, end, R.lines) + FP2AA.line_findings(o) + FP2C2.line_findings(o) + FP2Y.line_findings(o) + FP2C5.line_findings(o) + FP2D2.line_findings(o) + FP2E2.line_findings(o) + FP2W.line_findings(o, R.lines) + FP2X2.line_findings(o) + FP2U.line_findings(o) + FP2C1.line_findings(o) + FP2C4.line_findings(o) + FP1B.line_findings(o, src, start, end, R.lines) + FP1C.line_findings(o, src, start, end, R.lines) + FP1F.line_findings(o, src, start, end, R.lines) + FP1E.line_findings(o, src, start, end, R.lines) + FP1D.line_findings(o, src, start, end, R.lines) + FP2P.line_findings(o, src, start, end, R.lines) + FP2Q.line_findings(o) + Q18.line_findings(o, entry, anchor_recs) + AN.line_findings(o, src, start, end, anchor_recs, bdays) + FP2R.line_findings(o, src, start, end, R.lines) + FP2T.line_findings(o, src, start, end, R.lines) + fp2v_found)
        for c, m in errs_r:
            (W if RU.level(c) == 'warning' else E)(c, m)
        for c in waived:
            W('RULE_WAIVED', '%s: %s' % (c, o['waive_rules'][c]))
    if kit is not None and tier in ('documented', 'inferred') and entry is not None:
        now = kit.now(entry, f, kf)
        if now:
            R.warn(n, lid, 'KIT_NOW', now)


def quote_context(src, start, end):
    """The source text 400 characters before and 300 after the quote, kept inside the report (or section) that holds the quote: {"before", "after"}; None when the quote was not located."""
    if start is None or end is None:
        return None
    try:
        rid, rs, re_ = src.record_at(start)
    except Exception:
        rid, rs, re_ = None, None, None
    raw = src.raw
    lo = max(0, start - 400)
    hi = min(len(raw), end + 300)
    if rid is not None and isinstance(rs, int) and isinstance(re_, int):
        lo, hi = max(lo, rs), min(hi, re_)
    blo = max(0, start - RU.PROBE_BACK)
    head = ''
    if rid is not None and isinstance(rs, int) and isinstance(re_, int):
        blo = max(blo, rs)
        head = raw[rs:min(re_, rs + RU.PROBE_HEAD)]
    back = raw[blo:start] if blo < start else ''
    rlo, rhi = max(0, start - RU.REPORT_WINDOW), min(len(raw), end + RU.REPORT_WINDOW)
    tail = ''
    if rid is not None and isinstance(rs, int) and isinstance(re_, int):
        rlo, rhi = max(rlo, rs), min(rhi, re_)
        tail = raw[max(rs, re_ - RU.PROBE_HEAD):re_]
    pb = back.rsplit('\n\n', 1)[-1] if '\n\n' in back else (back if blo == 0 or (rid is not None and blo == rs) else '')       # the paragraph of the quote before it (empty when the paragraph is longer than the window)
    return {'before': raw[lo:start] if lo < start else '', 'after': raw[end:hi] if hi > end else '',
            'back': back, 'head': head, 'rpt': raw[rlo:rhi], 'tail': tail, 'para_before': pb, 'ntext': getattr(src, 'ntext', None)}


def check_anchors(R, n, o, src, E):
    """(text, records): the text of the anchors of a line (headings or captions that name what the quote leaves out), each found in the same source at its offset and inside the same report; the records
    are {"text", "offset", "ctx"} with ctx the source text 300 characters either side of the anchor."""
    if not isinstance(o.get('anchor'), list):
        return '', []
    texts, recs = [], []
    for a in o['anchor']:
        if not (isinstance(a, dict) and isinstance(a.get('text'), str) and isinstance(a.get('offset'), int)):
            continue
        hits = [h for h in src.locate(a['text']) if h['start'] == a['offset']]
        if not hits:
            E('ANCHOR', 'the anchor text is not in %s at offset %d (copy the text exactly; the OCR errors stay)' % (o.get('source_id'), a['offset']))
            continue
        rid = src.record_at(a['offset'])[0]
        if rid != o.get('report_id'):
            E('ANCHOR', 'the anchor lies in %s, not in the report %s of the line' % (rid, o.get('report_id')))
            continue
        texts.append(a['text'])
        recs.append({'text': a['text'], 'offset': a['offset'], 'ctx': src.raw[max(0, a['offset'] - 300): hits[0]['end'] + 300]})
    return ' '.join(texts), recs


def coverage(R, units):
    addressed = collections.defaultdict(set)
    for lid, o in R.lines.items():
        if o['type'] == 'evidence' and lid not in R.rejected and lid not in R.superseded and o.get('unit_id') in units:
            addressed[o['unit_id']].add(o['field'])
        elif o['type'] == 'gap' and lid not in R.rejected:
            ids = o.get('unit_ids') if o.get('unit_ids') is not None else ([o['unit_id']] if o.get('unit_id') else [])
            fields = o.get('fields') if o.get('fields') is not None else ([o['field']] if o.get('field') else [])
            for u in ids:
                if u in units:
                    addressed[u].update(fields)
    miss = {}
    n_req = n_done = 0
    for uid, (g, u) in units.items():
        req = u.get('required') or []
        n_req += len(req)
        n_done += sum(1 for x in req if x in addressed[uid])
        m = [x for x in req if x not in addressed[uid]]
        if m:
            miss[uid] = m
    R.coverage = {'required_pairs': n_req, 'addressed_pairs': n_done, 'units_with_open_pairs': len(miss), 'open': miss}


def summarize(R, quiet=False, show_cov=False):
    ev = [o for o in R.lines.values() if o['type'] == 'evidence']
    tiers = collections.Counter(o.get('tier') for o in ev if o['id'] in R.accepted)
    print('%s: %d lines (%d evidence, %d gap, %d source); accepted %d (%s); rejected %d; superseded %d; %d errors, %d warnings' % (
        R.group, sum(R.counts.values()), R.counts['evidence'], R.counts['gap'], R.counts['source'], len(R.accepted), ', '.join('%s %d' % kv for kv in sorted(tiers.items())) or 'none',
        len(R.rejected), len(R.superseded), len(R.errors), len(R.warnings)))
    c = R.coverage
    print('   coverage: %d of %d required (unit, field) pairs evidenced or recorded as gaps; %d units have open pairs' % (c['addressed_pairs'], c['required_pairs'], c['units_with_open_pairs']))
    if not quiet:
        for e in R.errors[:200]:
            print('  ERROR %-16s line %-5s %-18s %s' % (e['code'], e['line'], e['id'], e['msg']))
        for w in R.warnings[:200]:
            if w['code'] in ('KIT_NOW',) or not quiet:
                print('  warn  %-16s line %-5s %-18s %s' % (w['code'], w['line'], w['id'], w['msg']))
    if show_cov:
        for u, m in c['open'].items():
            print('  open  %-44s %s' % (u, ', '.join(m)))


def contract_markdown():
    L = ['**Line types**', '', '| type | meaning |', '|---|---|'] + ['| `%s` | %s |' % (k, v) for k, v in K.LINE_TYPES.items()] + ['']
    L += ['**Keys of an evidence line** (`*` = required)', '', '| key | rule |', '|---|---|']
    rules = {
        'type': 'always `evidence`', 'id': 'unique in the file, `<group>:<4 digits>`, never reused (a correction is a new line with `supersedes`)', 'unit_id': 'a unit id of groups.json for this group, or `null` with `unit_name` and `parent_unit_id` (a unit the plan lacks: reported, never applied)',
        'unit_name': 'printed name of a unit the plan lacks', 'parent_unit_id': 'closest unit of the group that contains it', 'field': 'one of the fields below', 'kit_field': 'required for `arms` (`weapon`, `bayonet`, `sidearm_sword`) and `dress` (the other ten kit fields)',
        'value': 'the structured value of the field (schemas below)', 'basis': 'a basis token of the field (below): what kind of passage or figure this is', 'basis_note': 'free words on the basis (kind of return, who wrote the report)',
        'tier': '`documented`, `inferred` or `plausible-procedural`', 'as_of': 'the date or minute (or range `a/b`) the value is true for; ISO', 'source_id': 'a key of `sources.json`, or the `id` of a `type: source` line of the same file; none for a derived line',
        'part': 'Official Records part (1, 2, 3) of the source, null for other sources', 'report_id': 'the Official Records report (`OR27-1-R037`) or state-volume section (`NY1-S012`) that contains the quote, from the tool',
        'printed_page': 'printed page of the start of the quote, from the tool (leaf map for the Official Records); for a state volume, the page that the running head or the folio of the held scan prints, as an integer; the range string "16-18" of the page model only on a line that waives PAGE_RANGE_DETERMINABLE with the reason that no held scan shows the page (QC 27, part C)', 'printed_page_end': 'when the quote runs onto the next page', 'offset': 'character offset of the first character of the quote in the source text (UTF-8, newline kept)',
        'quote': '%d to %d characters copied from the source text (whitespace may be collapsed; a row label of an `image_row` line may be as short as 3); the shortest passage that supports exactly this claim' % (K.QUOTE_MIN, K.QUOTE_MAX), 'quote_mode': '`exact` (default), `ocr_corrected`, `image_row`',
        'image': '`{"pdf_page", "dpi"}`: the scanned page you read, required by `ocr_corrected` and `image_row`',
        'image_read': '`{"pdf_page", "dpi", "pdf", "pdf_sha256", "crop": {"file", "sha256", "box"}, "ocr_reading", "printed_reading", "changes": [{"ocr", "printed", "kind"?}]}`: an `ocr_corrected` line that corrects a digit or an ordinal of the text layer to what the page prints (DEC-OCR-DIGIT), or, with `"kind": "name"` or `"numberword"` on a change, a name token the line itself states or a spelled number (DEC-OCR-NAME); the page was read at 300 dpi or more, the crop is kept under GOVERNANCE/horde/ws-kit/digit-reads/, the OCR reading is found exactly at the offset, the quote differs from it by the declared changes and nothing else (at most 8 name or number-word changes, at least 1 token unchanged), and digit-scan-record.json holds the same correction (verdict `corrected`)', 'checks': 'free list of identities you verified by hand (the tool checks casualty rows itself)',
        'conflict': '`{"key": "<unit>|<field>|<detail>", "alt": "A"}`: the line is one alternative of a source conflict; give every alternative the same key', 'supersedes': 'id of an earlier line of this file that this line replaces',
        'derived_from': 'ids of earlier lines this value is computed from (required for `basis: derived`)', 'note': 'why the quote supports the value (required for `inferred` and `plausible-procedural`)', 'register_proposal': 'file name of the proposed register entry (required for `plausible-procedural`)',
        'waive_numbers': 'the reason, when a number of the value cannot appear in the quote (for example a sum of two printed figures)', 'example': 'true only in examples.jsonl',
        'as_of_basis': '`[{"day", "offset", "text"}]` (optional `how` printed, reckoned or window, `context`, `from`, `days`): where the printed day of as_of (or of value.change.date) stands, when the quote and the anchors do not carry it: the text is found at the offset in the report of the quote (a plain text: within 6,000 characters), names the day, a bare day (the 3d) needs a `context` printing the month; a reckoned day is a printed day plus a counted number of days ("for a week"); checked by ASOF_DAY_IN_SUPPORT and AS_OF_BASIS',
        'anchor': '`[{"text", "offset"}]`: a heading or caption of the same report, found in the source at that offset, that names the unit, person or "enlisted" that the quote leaves out',
        'hedge': '`{"word", "bound"}`: the bound word of the quote ("less than", "about", "over" ...) and its kind (`upper`, `lower`, `approx`); required when the quote hedges a recorded figure',
        'distinct_basis': 'a sentence saying how this figure differs in kind or period from another accepted line of the unit with a different figure (checked: period, scope or kinds must differ); the alternative is a shared `conflict` key',
        'moment': 'the time of day (morning, forenoon, noon, afternoon, evening, night, dusk, dawn; "earlier in the day" and "later in the day" with the day named in the note) of a line that gives one unit at one of two moments of one day, with a single-day `as_of` and a `distinct_basis`; lines of one unit with different moments are an order in time, never alternatives of a `conflict` set',
        'waive_rules': '`{"<RULE>": "<reason>"}` (%s): the line is correct as it stands, and why (25+ characters); a waiver with no finding to excuse is an error, and ASOF_HOUR has no waiver. Rules at the level warning (%s) list their hits and keep the line; a waiver turns the hit into a RULE_WAIVED warning' % (', '.join(RU.RULE_CODES), ', '.join(sorted(set(RU.RULE_LEVEL) | set(RU.ADVISORY))))}
    req = K.REQUIRED_KEYS['evidence']
    for k in ['type', 'id', 'unit_id', 'unit_name', 'parent_unit_id', 'field', 'kit_field', 'value', 'basis', 'basis_note', 'tier', 'as_of', 'source_id', 'part', 'report_id', 'printed_page', 'printed_page_end', 'offset', 'quote', 'quote_mode', 'image', 'image_read', 'checks',
              'conflict', 'supersedes', 'derived_from', 'note', 'register_proposal', 'waive_numbers', 'anchor', 'hedge', 'distinct_basis', 'moment', 'waive_rules', 'as_of_basis', 'example']:
        L.append('| `%s`%s | %s |' % (k, '*' if k in req else '', rules[k]))
    L += ['', '**A gap line** (`type: gap`) records a failed lookup: `id`*, `unit_id` or `unit_ids`*, `field` or `fields`* (a list is allowed), optional `kit_field` (`*` = every dress field), `searched`* (list of `{"source_id", "terms"}`), `result`* (%s), `note`, `register_proposal`, `scope` (a `not_found` gap says what was run over the full-text index of all held texts: `{"index", "sources", "sig", "unit_terms", "field_terms", "passages", "parent_level"}`, written by `tools/bt/kit_gap_search.py`; rules GAP_SCOPE_DECLARED and GAP_SEARCH_ALL_SOURCES). A `not_found` gap also states the recall of the search that found nothing: `scope.recall` `{"test", "by_field": {field: [recall %%, low %%, high %%, found, n]}, "limits": [...]}` and the sentence "Recall of the search ..." in the note, as GOVERNANCE/horde/ws-kit/gap-search-recall.json declares them for the fields of the gap (tools/bt/kit_gap_recall.py stamp writes both): a gap means "not found by a search of that recall", not "absent from the held texts".' % ', '.join('`%s`' % x for x in RESULTS), '']
    L += ['**A source line** (`type: source`) declares a text that `sources.json` lacks; its `id` (a line id) is the `source_id` that evidence lines cite: `id`*, `title`*, `class`* (%s), `local_path`* (under `tmp/`), `sha256` (checked if given), `url`, `part`, `note`.' % ', '.join('`%s`' % x for x in K.DECLARABLE_CLASSES), '']
    L += ['**Fields, bases and values**', '', '| field | meaning | basis tokens | value |', '|---|---|---|---|']

    def show(t, depth=0):
        k = t[0]
        if k == 'null':
            return show(t[1]) + ' or null'
        if k == 'int':
            return 'integer'
        if k == 'num':
            return 'number'
        if k == 'str':
            return 'string'
        if k == 'bool':
            return 'true/false'
        if k == 'date':
            return 'ISO date'
        if k == 'enum':
            return '/'.join(map(str, t[1]))
        if k == 'list':
            return '[%s]' % show(t[1])
        if k == 'map':
            return '{name: %s}' % show(t[1])
        if k == 'obj':
            return '{' + ', '.join(['%s*: %s' % (a, show(b)) for a, b in t[1].items()] + ['%s: %s' % (a, show(b)) for a, b in t[2].items()]) + '}'
        return k
    for f, d in K.FIELDS.items():
        L.append('| `%s` | %s | %s | `%s` |' % (f, d, ', '.join('`%s`' % b for b in K.BASES[f]), show(K.FIELD_SPECS[f]).replace('|', '/')))
    L += ['', '**Quote modes**', '', '| mode | rule |', '|---|---|'] + ['| `%s` | %s |' % (k, v) for k, v in K.QUOTE_MODES.items()] + ['']
    L += ['**Errors** (the line is rejected and never applied)', '', '| code | meaning |', '|---|---|'] + ['| `%s` | %s |' % (k, v) for k, v in K.ERRORS.items()] + ['']
    L += ['**Warnings** (the line is kept and flagged)', '', '| code | meaning |', '|---|---|'] + ['| `%s` | %s |' % (k, v) for k, v in K.WARNINGS.items()]
    return '\n'.join(L)


def verify_images(R, path):
    """Re-render the pages behind the group file: the image_read lines (DEC-OCR-DIGIT, DEC-OCR-NAME) and the roll readings its declared sources are (kit_rollread.py). -> 1 when a crop is not the page, else 0."""
    import kit_evidence_digitread as DR
    import kit_rollread as RR
    ok = miss = bad = 0
    with open(path, encoding='utf-8') as f:
        for ln in f:
            if not ln.strip() or 'image_read' not in ln:
                continue
            o = json.loads(ln)
            if o.get('type') == 'evidence' and o.get('image_read') is not None:
                st, msg = DR.verify_image(o)
                ok += st == 'ok'
                miss += st == 'pdf_missing'
                if st == 'FAIL':
                    bad += 1
                    print('  verify-images FAIL %s: %s' % (o['id'], msg))
    rok = rmiss = rbad = 0
    for sid, rec in sorted(R.declared.items()):
        lp = (rec.get('local_path') or '').replace('\\', '/')
        if lp.startswith('docs/battle-theatre/GOVERNANCE/horde/ws-kit/roll-reads/') and lp.endswith('.txt'):
            st, errs = RR.verify_pages(os.path.basename(lp)[:-4])
            rok += st == 'ok'
            rmiss += st == 'pdf_missing'
            if st == 'FAIL':
                rbad += 1
                print('  verify-images FAIL %s: %s' % (sid, '; '.join(errs)[:400]))
    print('verify-images: image_read lines %d verified, %d volume not held, %d failed; roll readings %d verified, %d volume not held, %d failed' % (ok, miss, bad, rok, rmiss, rbad))
    return 1 if (bad or rbad) else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('group', nargs='?')
    ap.add_argument('--file')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--json')
    ap.add_argument('--coverage', action='store_true')
    ap.add_argument('--require-complete', action='store_true')
    ap.add_argument('--diff', action='store_true')
    ap.add_argument('--any-unit', action='store_true')
    ap.add_argument('--quiet', action='store_true')
    ap.add_argument('--contract', action='store_true')
    ap.add_argument('--verify-images', action='store_true', help='also re-render the scan pages of the group\'s image_read lines and of its roll readings from the volumes held under tmp/ and compare every crop pixel by pixel (a volume that is not held is listed, not failed)')
    ap.add_argument('--strict', action='store_true', help='also apply the content rules of kit_evidence_rules.py (ASOF_NARROW, ASOF_HOUR, ASOF_WIDE, ASOF_REPORT_DAY, ASOF_POINT, ASOF_REPORT_ARRIVAL, TIER_UNIT, VALUE_NAMES, FIGURE_DISAGREE, ENLISTED, HEDGE; warnings: ASOF_SRC_DAY, ASOF_ENDPOINT, ASOF_SIGNATURE, ASOF_SIBLING, ASOF_CORPS_DAY1, COMPONENT_CLASH, WAIVER_TRUTH)')
    a = ap.parse_args(argv)
    if a.contract:
        print(contract_markdown())
        return 0
    gdoc = K.groups_doc()
    if a.all:
        targets = [(g['id'], os.path.join(EV, g['id'] + '.jsonl')) for g in gdoc['groups'] if os.path.exists(os.path.join(EV, g['id'] + '.jsonl'))]
    elif a.group:
        targets = [(a.group, a.file or os.path.join(EV, a.group + '.jsonl'))]
    else:
        ap.error('a group id or --all')
    bad = 0
    out = {}
    for g, p in targets:
        if not os.path.exists(p):
            print('%s: no file %s' % (g, os.path.relpath(p, K.ROOT)))
            bad += 1
            continue
        R = check_group(g, p, a.any_unit, a.diff, a.strict)
        summarize(R, a.quiet, a.coverage or a.require_complete)
        out[g] = {'errors': R.errors, 'warnings': R.warnings, 'accepted': R.accepted, 'rejected': sorted(R.rejected), 'superseded': sorted(R.superseded), 'coverage': R.coverage, 'counts': dict(R.counts), 'declared_sources': R.declared}
        if R.errors or (a.require_complete and R.coverage['units_with_open_pairs']):
            bad += 1
        if a.verify_images:
            bad += verify_images(R, p)
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
            f.write('\n')
    return 1 if bad else 0


if __name__ == '__main__':
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    sys.exit(main(sys.argv[1:]))
