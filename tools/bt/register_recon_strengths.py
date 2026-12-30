#!/usr/bin/env python3
"""Register entries of DEC-RECON-STRENGTHS-1 (idempotent): the marked reconstruction of unit strengths that no held source prints (tools/bt/oob_reconstruct.py).

    python3 -I tools/bt/register_recon_strengths.py        writes register/EG-RECON-STR-{1,2,3}.md, their search logs, the rows of register_index.json and a dated note on the entries it extends
                                                           (EG-0927 required-set, EG-0929 strength-conflict-set, EG-0931 table-gap, EG-0932 table-inferred-only, EG-0942, EG-CAV-07, EG-CAV-09)

The counts and the unit lists are read from history/units.json (the adoption and reconstruction records written by oob_adopt.apply), so a rebuild of the layer data and a re-run of this script keep the
register in step. Every sentence that says a search found nothing is a statement about a scan whose pattern and count are in the search log; nothing here is a measurement of the record.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
REG = os.path.join(G, 'register')
SL = os.path.join(REG, 'search_logs')
UNITS = os.path.join(BT, 'history', 'units.json')
DATE = '2026-12-30'
MARK = '[DEC-RECON-STRENGTHS-1]'
TEMPLATE = """# {id}: {title}

| Field | Content |
|---|---|
| ID | {id} |
| Requirement IDs | {rids} |
| Category | {cat} |
| Description | {desc} |
| Why literal 100% is not possible or blocked | {why} |
| Evidence searched | {searched} |
| Autonomous substitute applied | {subst} |
| Strongest evidence-based reconstruction | {recon} |
| Confidence tier | {tier} |
| Competing values | {competing} |
| Product marking | {marking} |
| Visual and audio impact | {impact} |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | {owner_q} |
| Agent recommendation | {rec} |
| Status | {status} |
| Owner decision and date | (filled only from the Decision Log) |
"""


def S(src, loc, result, note):
    return {'source_id': src, 'locator': loc, 'date_searched': DATE, 'result': result, 'note': note}


def units_of(doc, pred):
    return sorted(u['id'] for u in doc['units'] if pred(u))


def show(ids, n=30):
    return ', '.join(ids[:n]) + (' (and %d more; the full list is the units of history/units.json whose strength_verified says so)' % (len(ids) - n) if len(ids) > n else '')


def md(e):
    return TEMPLATE.format(**{**e, 'rids': ', '.join(e['rids']), 'owner_q': e['owner_q'] or 'none (work continues)', 'rec': e['rec'] or '-'})


def main():
    with open(UNITS, encoding='utf-8') as f:
        doc = json.load(f)
    cnt = doc['meta']['oob_adoption']['counts']
    rec = units_of(doc, lambda u: (u.get('strength_verified') or {}).get('status') == 'reconstructed')
    prox = units_of(doc, lambda u: (u.get('strength_verified') or {}).get('flag') == 'aggregate_proxy')
    opn = units_of(doc, lambda u: u.get('strength_reconstruction_open'))
    why = {}
    for u in doc['units']:
        o = u.get('strength_reconstruction_open')
        if o:
            why.setdefault(o['why'], []).append(u['id'])
    methods = {}
    for u in doc['units']:
        r = u.get('strength_verified') or {}
        if r.get('status') == 'reconstructed':
            methods[r['method']] = methods.get(r['method'], 0) + 1
    capped = sum(1 for u in doc['units'] if any(c['cap'] == 'parent_total' for c in ((u.get('strength_verified') or {}).get('caps') or [])))
    common_log = [
        S('KIT-FILES', 'kit/verified_oob.json units[].gaps (the gap lines of the evidence passes) and kit/evidence/*.jsonl', 'negative',
          'each unit of the reconstruction has a gap line (field strength, result not_found) or no strength line; the lines name the Official Records reports and the terms searched. Nothing new is claimed from them here.'),
        S('STATE-VOLUMES', 'scan of 47 held OCR texts (tmp/library/ws9/prior, tmp/library/misc, tmp/library/ws9: New York at Gettysburg vols. 1 to 3, Pennsylvania at Gettysburg, Maine at Gettysburg, Michigan at Gettysburg, Vermont at Gettysburg, New Jersey final report, Fox 1889, Bachelder, the Southern Historical Society papers and others; newspapers excluded): the unit designation (ordinal in figures or words and the state) followed within 700 characters by a figure pattern (went into action, took into action, present for duty, effective, engaged, numbered, strength, "N officers and N men")',
          'negative', '210 table-gap leaf units of infantry and cavalry on the field, 195 with a designation the scan could form; 22 units had a window, 73 windows in all. Each window was read: none states the strength of the unit at the battle. They are the same words of another regiment (an ordinal inside "One hundred and fifty-fourth" or "One hundred and twenty-sixth"), a figure of another date or of the whole war (roll, mustered-out strength), a brigade or division figure, or a regiment that the kit evidence already holds (126th New York, 20th Massachusetts, 154th New York). No evidence line was added.'),
        S('OR-27-1..3', 'earlier passes: the gap lines of the 26 kit evidence groups (regex over the division, brigade and regiment reports of each group, whole text)', 'negative', 'the figure is not in the reports; the gap lines carry the patterns and report ids searched'),
        S('PRINT-SOURCES', 'Busey and Martin, Regimental Strengths and Losses at Gettysburg (1982; 4th ed. 2005)', 'blocked', 'print only; not held and not to be obtained by this pass (it holds the regimental strengths that would settle most of these units; an owner decision whether a licensed copy is sought)'),
    ]
    entries = {
        'EG-RECON-STR-1': dict(
            id='EG-RECON-STR-1', title='Strength of a leaf unit that no held source prints: a range reconstructed from the strengths of its peers, held under the total of its formation', rids=['R04', 'R10'], cat='evidence missing (reconstructed)',
            desc='%d leaf units on the field have no strength in the verified table that can stand for the men in the fight (the table gap, or only figures of another date or kind). The layer draws each with a range computed by tools/bt/oob_reconstruct.py (%s). Units: %s.' % (len(rec), ', '.join('%s %d' % (k, v) for k, v in sorted(methods.items())), show(rec)),
            why='No report or return held prints these strengths; the print source that does (Busey and Martin) is not held. A range of other units is not the unit: the reconstruction says nothing about any one regiment or battery.',
            searched='%s Scripted searches of the held texts for a printed figure of each unit (search log %s): nothing found. Earlier passes: the gap lines of the kit evidence groups.' % (DATE, 'register/search_logs/EG-RECON-STR-1.json'),
            subst='The layer draws the top of the reconstructed range (contract strengthDrawn), marked plausible-procedural, source KIT-OOB-RECON, never documented; the procedural share it replaces stays on the record (shares_replaced) and the loss pools still add up (a unit is never given more loss than its drawn strength).',
            recon='Method (deterministic, no clock, no random number): the range is the 25th to 75th percentile (nearest rank) of the strengths adopted for the peers of the unit: leaf units of the same army, level and arm, taken from the nearest set of at least three (the brigade, the division, the corps, the army, last the other army, flagged cross_army). An artillery battalion, brigade or group is the number of batteries the verified table lists under it times the battery range. Caps: the unit\'s own roll or aggregate of the 7 days before the battle or in it; and the total of the nearest formation that has one (the best eligible range of its table row, else the figure the PDF prints, weak): the leaves share what the documented siblings leave (%d units are capped by it); where that leaves less than half the lower quartile of the peers, or nothing, the unit is not reconstructed (register entry EG-RECON-STR-3). Nothing is lifted from below.' % capped,
            tier='plausible-procedural', competing='-',
            marking='Unit card: strength tier plausible-procedural, the words "RECONSTRUCTED, not documented", the method, the peers and the caps (strength.reconstruction); source KIT-OOB-RECON listed in the source table; the figure is never shown as a documented count.',
            impact='%d drawn units; the figures drawn change by the difference between the reconstructed top and the procedural share (the total of figures drawn moves by about 1 per cent).' % len(rec),
            owner_q='Accept the method (interquartile range of the peers, held under the formation total), choose another, or obtain Busey and Martin (print) so that the units are documented.',
            rec='Keep the marked reconstruction until a printed regimental strength is read for the unit; never read it as history.', status='open', log=common_log),
        'EG-RECON-STR-2': dict(
            id='EG-RECON-STR-2', title='A unit whose only battle-day figure is an aggregate of the men present: drawn as that figure, marked inferred', rids=['R04', 'R10'], cat='evidence missing (figure of another kind)',
            desc='%d unit(s) have in the verified table a figure of the men present (aggregate_present) dated in or just before the battle and no figure of the fighting strength. The aggregate counts every man present, detached and extra-duty men included, so it is an upper estimate of the men in the fight. Units: %s.' % (len(prox), ', '.join(prox) or '-'),
            why='The report prints the men present, not the men taken into action.',
            searched='%s the table row of each unit (kit/verified_oob.json) and the evidence lines it cites; no other figure of the unit dated in or just before the battle.' % DATE,
            subst='The range of the aggregate is adopted as the unit\'s range, tier inferred (never documented), flag aggregate_proxy; the basis says it is an upper estimate; it is carried as an ordinary adopted record, so the gate compares it with the table range of the same basis.',
            recon='The unit\'s own printed figure of another kind is the strongest figure the record holds for it.', tier='inferred', competing='-',
            marking='Unit card: strength tier inferred, "INFERRED, not documented, RECONSTRUCTED from the unit\'s own printed figure of another kind", the flag aggregate_proxy.', impact='%d unit(s).' % len(prox),
            owner_q='Accept an aggregate of the men present as the range of a unit with no engaged strength, or leave such units to the peer reconstruction.', rec='Keep it until an engaged strength is read.', status='open',
            log=[S('KIT-FILES', 'kit/verified_oob.json units[].strength.figures of the units listed', 'found', 'one aggregate_present figure each, dated in or just before the battle, no taken_into_action, present_for_duty, effective_total or estimate_in_report figure of that date')]),
        'EG-RECON-STR-3': dict(
            id='EG-RECON-STR-3', title='Units left without a reconstructed strength: too few peers, no battery count, or a formation total that does not fit', rids=['R04', 'R10'], cat='evidence missing',
            desc='%d unit(s) are not reconstructed: %s. Units: %s.' % (len(opn), '; '.join('%s: %d' % (k.replace('_', ' '), len(v)) for k, v in sorted(why.items())), show(opn, 40)),
            why='no_peer_set: fewer than three units of the same army, level and arm hold an adopted strength (small battalions, headquarters); no_battery_count: the verified table lists no battery under the artillery group, so the number of batteries is not in the record; blocked_parent_total: the total of the formation and the documented siblings leave less than half the lower quartile of the peers, so the total and the siblings do not fit the peers and a range that small would claim a precision the record lacks.',
            searched='%s the table rows, the peer sets and the totals (tools/bt/oob_reconstruct.py --report); each unit\'s record `strength_reconstruction_open` says which of the three it is and why.' % DATE,
            subst='The unit keeps the layer\'s procedural share (tier plausible-procedural, equal share of the figure of the nearest figured ancestor); no figure is added.',
            recon='The procedural share is the strongest statement the record supports for these units.', tier='plausible-procedural', competing='-',
            marking='Unit card: the procedural share and its basis; this id in the unit record.', impact='%d unit(s) keep their equal share.' % len(opn),
            owner_q='Whether a headquarters is to carry a staff figure, and whether the weak PDF totals of the brigades concerned may give way to the documented sibling figures.', rec='Leave them as they are until a source prints the figure.', status='open',
            log=[S('KIT-FILES', 'oob_reconstruct.reconstruct open_units', 'negative', '; '.join('%s: %s' % (k, ', '.join(v)) for k, v in sorted(why.items())))]),
    }
    idx_path = os.path.join(G, 'register_index.json')
    with open(idx_path, encoding='utf-8') as f:
        idx = json.load(f)
    os.makedirs(SL, exist_ok=True)
    for eid, e in entries.items():
        log = e.pop('log')
        with open(os.path.join(REG, eid + '.md'), 'w', encoding='utf-8') as f:
            f.write(md(e))
        with open(os.path.join(SL, eid + '.json'), 'w', encoding='utf-8') as f:
            json.dump(log, f, indent=1, ensure_ascii=False)
        row = {k: e[k] for k in ('id', 'title', 'rids', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'competing', 'marking', 'impact', 'owner_q', 'rec', 'status')}
        row['source_file'] = 'tools/bt/register_recon_strengths.py'
        idx = [x for x in idx if x.get('id') != eid] + [row]
    # a dated note on the entries this work extends (their own text stays; the note is added once)
    notes = {
        'EG-0927': ('Evidence searched', 'the %d leaf units that the table does not require a strength for (the layer draws one) are reconstructed under EG-RECON-STR-1/-2 (%d units drawn with a marked range, %d left open under EG-RECON-STR-3); the gate item stays BLOCKED-INPUT (the table has no figure to compare).' % (len(rec), len(rec) + len(prox), len(opn))),
        'EG-0929': ('Strongest evidence-based reconstruction', 'every alternative of a conflict set is a separate choice (strength_verified.selectable, one per letter of the table, each with its tier and the figure it would draw): the 36 leaf units and the 12 formations carry them, layer.strengthFor(id, alt) returns the record the layer would hold if one were chosen, no alternative is the default. The gate item stays FAIL (the layer holds no figure the owner has not chosen).'),
        'EG-0931': ('Evidence searched', 'scripted search of the held state volumes, Fox and the other held texts for 195 table-gap units: nothing found (register/search_logs/EG-RECON-STR-1.json); the %d units that the layer draws are reconstructed under EG-RECON-STR-1 (marked plausible-procedural). The gate items stay BLOCKED-INPUT: a reconstruction is not a verified table figure and is never entered into the table.' % len(rec)),
        'EG-0932': ('Evidence searched', 'the inferred figures of the table enter the layer marked inferred (DEC-OOB-INFERRED-1); the units left (inferred lines dated outside the battle, aggregates and rolls) are drawn from the aggregate of the men present where one is dated in or just before the battle (EG-RECON-STR-2) or from their peers (EG-RECON-STR-1).'),
        'EG-0942': ('Evidence searched', 'a unit of level person is drawn as one man (EG-RECON-STR-1, method person); a headquarters and an artillery group with no battery count stay with no figure (EG-RECON-STR-3).'),
    }
    notes2 = [
        ('EG-CAV-09', 'Evidence searched', 'no cavalry regulation, tactics or equipment manual is held (tmp/library, tmp/digits2, tmp/kit-plan searched by file name; OR27 parts 1 to 3 by pattern in the earlier log): the number of company officers and the Confederate cavalry furniture have no held source. A further obstacle that no source removes: Q20.3 counts a weapon item on EVERY figure of a drawn unit (the field `weapon` must cover all n figures) while the manifest rule gives an officer no long arm (manifest.mjs, bit-identical to the reference), so one officer figure turns this failure into another; the officer condition itself reads `rank != private`, which a sergeant would satisfy without being what the item names, and that would pass the gate by changing the record, not by evidence. Nothing was changed in the product.'),
        ('EG-CAV-09', 'Strongest evidence-based reconstruction', 'ready for approval (not applied): Confederate cavalry draw the captured Federal bridle (`bridle_union_cav`), the M1860 light cavalry sabre (`m1860_light_cav_saber`, OR27-1-R336 Pleasonton pp. 909 and 912 prints sabres taken from the Confederate cavalry) and the bugle of the Union default, each marked plausible-procedural and captured (the rule that a Confederate may wear captured Union items allows it); Union cavalry draw the card\'s printed commander as a field officer once the officer\'s long-arm question above is answered. The gate\'s officer item stays FAIL until then.'),
        ('EG-CAV-07', 'Evidence searched', 'OR27-2-R467 Ewell, p. 443 prints that White\'s cavalry battalion (35th Virginia), sent by Early direct to Gettysburg, "charged and routed the Twenty-sixth Regiment Pennsylvania Militia" in front of Gettysburg: the battalion was at Gettysburg in the raid before the battle (no day in the quoted words; the timeline row\'s 26 June stays seeded_unverified). The 33 undrawn cavalry units still have no printed road; the arrivals lane owns them.'),
    ]
    for eid, (field, text) in [(k, v) for k, v in notes.items()] + [(a, (b, c)) for a, b, c in notes2]:
        row = next(x for x in idx if x['id'] == eid)
        key = {'Evidence searched': 'searched', 'Strongest evidence-based reconstruction': 'recon'}[field]
        row[key] = re.sub(r' ?\[DEC-RECON-STRENGTHS-1\] %s %s.*$' % (DATE, re.escape(text[:40])), '', row[key], flags=re.S) if False else row[key]
        if text[:60] not in row[key]:
            row[key] = row[key] + ' %s %s %s' % (MARK, DATE, text)
        p = os.path.join(REG, eid + '.md')
        with open(p, encoding='utf-8') as f:
            body = f.read()
        lines = body.split('\n')
        for i, ln in enumerate(lines):
            if ln.startswith('| %s | ' % field):
                lines[i] = '| %s | %s |' % (field, row[key])
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(lines))
    with open(idx_path, 'w', encoding='utf-8') as f:
        json.dump(idx, f, indent=1, ensure_ascii=False)
    print('registered EG-RECON-STR-1..3 (%d reconstructed, %d proxy, %d open); index %d' % (len(rec), len(prox), len(opn), len(idx)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
