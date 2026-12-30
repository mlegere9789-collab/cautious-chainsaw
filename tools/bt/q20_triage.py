"""Classifies every FAIL / BLOCKED-INPUT / NOT-RUN item of a Q20 gate record (cavalry presence) by sub-gate and cause and writes horde/Q20-TRIAGE.md.

    python3 -I tools/bt/q20_triage.py [--result Q20.json] [--before Q20-earlier.json] [--out Q20-TRIAGE.md]

Deterministic, no clock, nothing guessed: the class of an item is read from its sub-gate, its id and its own reason text; an item that no class matches is `unclassified` (the test wants zero).
Kinds: product (a defect of the builder, layer or gate reader that the repository's own evidence settles), record (a record gap: register entry, research in the held sources only),
owner (an owner decision). Nothing is lowered: a record class stays FAIL with its register entry (EG-CAV-07, -09, -10; G-ANIM-07)."""
import argparse, collections, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GOV = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
RESULT = os.path.join(GOV, 'gate_results', 'Q20.json')
OUT = os.path.join(GOV, 'horde', 'Q20-TRIAGE.md')
BAD = ('FAIL', 'BLOCKED-INPUT', 'NOT-RUN')

CAUSE = collections.OrderedDict([
    ('card-or-oob-unit-not-in-roster', ('record', 'A kit cavalry card or a cavalry unit of the verified OOB has no unit in the roster (history/units.json); the unit is not drawn.', 'EG-CAV-07: the units follow the arrival gap (no printed road or day position); not added to the roster, nothing invented')),
    ('on-field-unit-not-drawn-no-road', ('record', 'A documented on-field cavalry unit is never present: not drawn, because the arrival ledger prints no road or direction of approach for it or any unit above it (the sibling-road rule is a model, not a record).', 'EG-CAV-07 (candidate printed places: Devin on the Mummasburg road, R339 pp. 937-938; Buford, R337 p. 924); extends only where a place and a road are printed')),
    ('first-action-before-arrival', ('record', 'The unit\'s first documented action (seeded_unverified, 26 June, 35th Va Battalion) precedes its arrival in the ledger (1 July).', 'the primary source is now found (OR27-2-R467 Ewell, p. 443: White\'s cavalry battalion, sent by Early direct to Gettysburg, "charged and routed the Twenty-sixth Regiment Pennsylvania Militia"; the quoted sentence prints no day and none was found in a held report by a search of "26th" near Gettysburg; the day 26 June is the timeline row\'s and stays seeded_unverified). It shows that the battalion was in front of Gettysburg in the raid before the battle, so the ledger\'s arrival of 1 July is the arrival on the battle field; whether a raid is an arrival is a question of the arrivals lane (EG-CAV-07)')),
    ('undrawn-unit-no-manifest', ('record', 'The unit is documented on the field but not drawn, so it has no figures and no manifest (Q20.3).', 'follows on-field-unit-not-drawn-no-road (EG-CAV-07)')),
    ('undrawn-unit-no-horses', ('record', 'The unit is documented on the field but not drawn, so it has no riders and no horses (Q20.4).', 'follows on-field-unit-not-drawn-no-road (EG-CAV-07)')),
    ('no-officer-or-trumpeter-union', ('record', 'The unit has trumpeters and a guidon but every figure is rank private: the layer holds no officer (the plan, B.5: company officers "not sourced").', 'EG-CAV-09. DEC-RECON-STRENGTHS-1 (2026-12-30) re-examined it: no cavalry regulation or tactics manual is held (tmp/library, tmp/digits2, tmp/kit-plan searched by name and the OR text by pattern), so the number of company officers has no held source; and the gate counts a weapon item on EVERY figure (Q20.3: the field `weapon` must cover all n figures) while the manifest rule gives an officer no long arm (manifest.mjs, bit-identical to the reference), so an officer figure would replace this failure by another. An officer with an invented carbine, or a rank other than officer (a sergeant passes `rank != private` but is not what the item says) would pass the gate by a change of the record, not by evidence: not done. Owner question in EG-CAV-09: the officers\' long arm or the gate\'s per-figure condition')),
    ('confederate-furniture-arms-types', ('record', 'A Confederate unit\'s manifest gives a saddle but no bridle among the accoutrements, no sabre among the arms, and no officer or trumpeter (no bugle).', 'EG-CAV-09 and EG-CAV-10; the Confederate regimental arms and equipment are not in the held sources by regiment; none invented. The marked reconstruction proposed (captured Federal bridle `bridle_union_cav` and sabre `m1860_light_cav_saber`, the bugle of the Union default) is written in EG-CAV-09 for approval; it would not pass Q20.3 alone (the officer condition above applies to these units too)')),
    ('dismounted-fight-unit-not-drawn', ('record', 'A documented dismounted fight names units that are not drawn, so no horse holders (one in four) can be shown and, for some, the dismounted share is an open gap.', 'follows on-field-unit-not-drawn-no-road (EG-CAV-07)')),
    ('no-per-unit-state-schedule', ('product', 'The layer keys cavalry to the activities of contract.mjs ACTIVITIES only: there is no mapping from the 14 states of B.6.15.7 to activities and no per-unit time-keyed schedule of them.', 'open product work (G-ANIM-07), not started here: a mapping module is settled by the plan\'s list and the contract, but the per-unit times exist only where the arrival ledger and the dismount record print them (the undrawn units have none); building it for the drawn units alone would be a partial schedule the gate does not accept')),
    ('unclassified', ('-', 'No class matches: add one.', '-')),
])


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def classify(it):
    c, r, res = it['check'], it.get('reason') or '', it['result']
    ev = it.get('evidence') or {}
    if c == 'Q20.1':
        return 'card-or-oob-unit-not-in-roster'
    if c == 'Q20.2':
        if 'never present in the product' in r:
            return 'on-field-unit-not-drawn-no-road'
        if 'not on the field when the documented action begins' in r:
            return 'first-action-before-arrival'
    if c == 'Q20.3':
        if 'has no figures' in r:
            return 'undrawn-unit-no-manifest'
        failed = [x.get('name', '') for x in (ev.get('conditions') or []) if not x.get('ok')]
        if failed and all(n.startswith('soldier types') for n in failed):
            return 'no-officer-or-trumpeter-union'
        if any(n.startswith('horse furniture') for n in failed):
            return 'confederate-furniture-arms-types'
    if c == 'Q20.4' and 'no riders, no horses' in r:
        return 'undrawn-unit-no-horses'
    if c == 'Q20.6':
        if r.startswith('dismounted fight'):
            return 'dismounted-fight-unit-not-drawn'
        if 'no mapping from the plan' in r:
            return 'no-per-unit-state-schedule'
    return 'unclassified'


def tally(res):
    t = collections.OrderedDict()
    for it in res['items']:
        if it['result'] in BAD:
            k = (it['check'], it['result'], classify(it))
            t[k] = t.get(k, 0) + 1
    return t


def render(now, before, res, rb):
    L = ['# Q20 triage: every FAIL, BLOCKED-INPUT and NOT-RUN item by sub-gate and cause', '',
         'Generated by `python3 -I tools/bt/q20_triage.py` from the gate record (`GOVERNANCE/gate_results/Q20.json`, read only); deterministic, no clock. Nothing in the gate was changed or loosened; a record class stays failing with its register entry.', '',
         'Kinds: **product** = a defect of the builder, layer or gate reader that the repository\'s own evidence settles; **record** = a record gap (register entry; research only in the held sources); **owner** = an owner decision.', '']
    c = lambda r: ', '.join('%s %d' % (k, v) for k, v in sorted(r['counts'].items()) if v)
    if rb:
        L.append('Counts before (`%s`): %s.' % (rb['run_id'], c(rb)))
    L += ['Counts now (`%s`): %s.' % (res['run_id'], c(res)), '', '## By sub-gate, result and cause', '', '| sub-gate | result | cause | before | now |', '|---|---|---|---|---|']
    keys = sorted(set(now) | set(before or {}), key=lambda k: (k[0], k[1], list(CAUSE).index(k[2])))
    for k in keys:
        L.append('| %s | %s | `%s` | %s | %d |' % (k[0], k[1], k[2], before.get(k, 0) if before is not None else '-', now.get(k, 0)))
    L += ['', '## By cause', '', '| cause | kind | before | now | what it is | what was done or what is owed |', '|---|---|---|---|---|---|']
    for cause, (kind, what, owed) in CAUSE.items():
        a = sum(v for k, v in now.items() if k[2] == cause)
        b = sum(v for k, v in (before or {}).items() if k[2] == cause)
        if a or b:
            L.append('| `%s` | %s | %s | %d | %s | %s |' % (cause, kind, b if before is not None else '-', a, what, owed))
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--result', default=RESULT)
    ap.add_argument('--before')
    ap.add_argument('--out', default=OUT)
    a = ap.parse_args(argv)
    res = load(a.result)
    rb = load(a.before) if a.before else None
    now = tally(res)
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(render(now, tally(rb) if rb else None, res, rb))
    un = sum(v for k, v in now.items() if k[2] == 'unclassified')
    print('triage written: %s; unclassified %d' % (a.out, un))
    return 0 if un == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
