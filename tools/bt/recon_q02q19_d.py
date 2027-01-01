#!/usr/bin/env python3
"""DEC-RECON-Q02Q19-4 (idempotent): the procedural statements and source ids that four classes of Q02.2 / Q02.5 lacked, written from each record's own text.

    python3 -I tools/bt/recon_q02q19_d.py --apply     writes the blocks into the data files and EG-RECON-Q02Q19-4 into the register
    python3 -I tools/bt/recon_q02q19_d.py --check     exit 1 if a file differs from what --apply would write

What it writes (Law cl. 3, 4, 7; nothing is made documented, no number, quote or source is invented):
  * data.audio_commands : the 8 command phrases (tier plausible-procedural: the utterance) get a procedural block and the open register id EG-RECON-Q02Q19-4.
  * data.audio_sources  : the 13 recordings of tier plausible-procedural get a procedural block built from the entry's own fields (family, weaponMatch, howRecorded, caveats, sha256) and the
                          open register id of the sound family they stand in for (EG-AUD-G01, -G03, -G04, EG-0002).
  * data.fx_weapons     : a documented charge names the printed work its own basis names (GIBBON-1860 or FIELDART-1863, both resolve in the Source Manifest); a plausible-procedural charge
                          gets a procedural block from its own basis and the open register id EG-FX-G10 (which that basis already names).
  * kit.kit_specs       : the one scene-evidence record whose every source is a lead (Wikipedia article, Prologue) is flagged weak_source true.
Not written: anything that needs a premise claim (Q02.4), an extract (Q02.3), a manifest entry (Q02.6) or an independence record (Q19.3/Q19.4): those are owed from the sources.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recon_q02q19 as R  # noqa: E402

ROOT, BT, G = R.ROOT, R.BT, R.G
load, dump, fmt_of = R.load, R.dump, R.fmt_of
DEC = 'DEC-RECON-Q02Q19-4'
E4 = 'EG-RECON-Q02Q19-4'
ENTRY = dict(
    id=E4, title='The voice of the command phrases: no recording of an 1863 voice, accent or cadence exists, so the utterance is synthesised from printed manual words and authored gaps',
    rids=['R06'],
    desc='The 8 command phrases of app/data/audio3d/commands.json (fire by squad, by company, commence and cease firing, bayonet, charge bayonet, artillery load, artillery ready-fire) say printed manual words (each word is printed in the drill manual item the phrase cites). How a parade-ground voice sounded in 1863, its accent, pitch and the gaps between the words, is not recorded anywhere held.',
    why='No recording of an 1863 voice exists and no held text states pitch, accent or cadence; the file\'s own statement is that the utterance is a reconstruction (tier plausible-procedural) and the words are documented.',
    searched='2026-12-31 No new source search: the statements are copied from the file\'s own _doc, tier_words and tier_voice, from src/audio3d/synth-voice.mjs and src/audio3d/bank.mjs (pitch 135 + 18 x (variant mod 3) Hz, gaps listed in each phrase). Audio gap EG-AUD-G09 records that nobody has listened to the voices.',
    subst='The phrase is voiced by the formant synthesiser from its words and gaps; it is marked plausible-procedural in the sound panel and never offered as a recording or as the words of a person.',
    recon='The words are the manual\'s; the voice is a synthesiser\'s stand-in. The entry says so and adds nothing else.',
    marking='The tier pill of the sound family (plausible-procedural) and this entry named in each phrase\'s procedural block.',
    owner_q='none (work continues).')

E5 = 'EG-RECON-Q02Q19-5'
ENTRY5 = dict(
    id=E5, title='Conflict options and defaults of tier plausible-procedural that no held source prints: each states in its record how its value stands, from its own label, source and reason',
    rids=['R03'],
    desc='49 members of app/data/conflict-defaults.json (24 scenarios, 15 positions, 8 previous defaults, 2 conflict-level defaults) are tier plausible-procedural: the plan\'s own midpoint, a first delegated default kept selectable, or a stand-in range. Their records already say why (reason_not_chosen, label, basis); the builder now copies that into a procedural block.',
    why='No held report, diary or book prints these values as such (the records\' own reasons); some are the plan\'s midpoints of two printed values.',
    searched='2026-12-31 No new search: the statements are copied from each record\'s own label, source, reason_not_chosen and basis by tools/bt/build_conflict_defaults.mjs; the searches are those of the conflict\'s resolution file (resolution_file of the conflict) and of the entries that CONFLICT_REGISTER names.',
    subst='Each option stays as written, selectable and marked plausible-procedural; none is made documented and no default among conflicting sources is picked or changed.',
    recon='The record\'s own reason, stated as documented_context; nothing is added.',
    marking='The tier pill of the scenario in the conflict panel; this entry named in each block.',
    owner_q='none (work continues); the owner decides defaults of conflicting sources, none is taken here.')
AUDIO_REG = {'small_arms': 'EG-AUD-G01', 'artillery_report': 'EG-AUD-G01', 'voices_crowd': 'EG-AUD-G03', 'shell_flight': 'EG-AUD-G04', 'signals_drum': 'EG-0002', 'horses_wheels': 'EG-0002'}
NO_RANDOM_FILE = 'no random draw: a fixed file named in this record'


def block(generator, seed, distribution, ctx, substitute):
    return {'generator': generator, 'seed': seed, 'distribution': distribution, 'documented_context': ctx, 'substitute': substitute, 'recorded_by': DEC}


def audio_commands(d):
    for ph in d['phrases']:
        ph['procedural'] = block(
            'docs/battle-theatre/app/data/audio3d/commands.json: the phrase %s is voiced by commandPhrase in src/audio3d/synth-voice.mjs from this record\'s words and gaps (seconds between words), base pitch 135 + 18 x (variant mod 3) Hz (src/audio3d/bank.mjs)' % ph['id'],
            'deterministic: the breath noise of each word comes from a seeded integer generator (src/audio3d/rng.mjs makeRng, its own header: the same events sound identical on a replay); the seed is the event seed, not a per-run draw',
            'none applies to the words and gaps: fixed lists in this record (gaps %s); the three pitch variants are fixed values' % json.dumps(ph.get('gaps')),
            'the words %s are printed in the drill manual item %s (file _doc: every word is printed in a drill manual item); the 1863 voice, accent and cadence are not recorded (file _doc)' % (', '.join(ph['words']), ', '.join(ph['items'])),
            'a synthesised parade-ground shout with authored gaps stands in for the unrecorded voice; it is never a recording and never the quotation of a person (file _doc)')
        ph['register'] = E4


def audio_sources(d):
    for s in d['sources']:
        if s.get('tier') != 'plausible-procedural':
            continue
        s['procedural'] = block(
            'docs/battle-theatre/app/data/audio3d/sources.json: entry %s is a modern recording (%s, licence %s) kept as a stand-in for the sound family "%s" of src/audio3d/catalog.mjs; it is not a generated value' % (s['ledgerId'], s.get('author'), s.get('licence'), s.get('family')),
            '%s (sha256 %s)' % (NO_RANDOM_FILE, s.get('sha256')),
            'none applies: one recording',
            'weaponMatch "%s" (ledger: type = a real recording of the right type of weapon or call, model not identified; related = stand-in or reference only); howRecorded: %s; caveats: %s' % (s.get('weaponMatch'), s.get('howRecorded'), s.get('caveats')),
            'a modern recording stands in for the unrecorded 1863 sound; every entry is a modern recording and never evidence of the 1863 sound (ledger _doc)')
        s['register'] = AUDIO_REG[s['family']]


def fx_weapons(d):
    def mark(c):
        if not isinstance(c, dict) or 'tier' not in c:
            return
        b = c.get('basis') or ''
        if c['tier'] == 'documented':
            keys = []
            if 'Gibbon 1860' in b:
                keys.append('GIBBON-1860')
            if 'Instruction for Field Artillery' in b:
                keys.append('FIELDART-1863')
            if keys:
                c['sources'] = keys
                c['sources_basis'] = 'the printed work that this record\'s own basis names'
        elif c['tier'] == 'plausible-procedural':
            if 'scaled from the documented 60 grains' in b:
                rule = 'grains = 60 x (caliber / 0.58)^2 rounded to 0.1 (bore-area scaling of the documented 60 grains of the rifled musket, Gibbon 1860, drill/drill_infantry.json INF-AMMO-06)'
                ctx = 'the record\'s own basis: %s' % b
                sub = 'the scaled charge stands in for a charge no held manual prints for this arm; it stays plausible-procedural (open gap FX-G10)'
            else:
                rule = 'a fixed stand-in charge of 1.0 lb for a gun whose kit row is a gap with no table'
                ctx = 'the record\'s own basis: %s' % b
                sub = 'the stand-in stays plausible-procedural; no charge is printed for the piece in a held manual (open gap FX-G10)'
            c['procedural'] = block('docs/battle-theatre/app/tools/build-fx3d-data.mjs: ' + rule, 'no random draw: a fixed rule applied once per weapon; the same kit row gives the same value',
                                    'none applies: one value per weapon', ctx, sub)
            c['register'] = 'EG-FX-G10'

    for w in d['weapons'].values():
        mark(w.get('charge'))
        for v in (w.get('charge_by_proj') or {}).values():
            mark(v)


def kit_specs(d):
    for r in d.get('scene_evidence_records') or []:
        ks = r.get('source_keys') or []
        if ks and all(k in ('Wiki-HomeRebel', 'Prologue') for k in ks):
            rest = {k: v for k, v in r.items() if k not in ('weak_source', 'weak_source_basis')}
            r.clear()       # the key order of the builder (kit_gaps.py DEVILS_DEN: weak keys after tier_note, the register id added after them by kit_register.py)
            for k, v in rest.items():
                if k == 'register':
                    r['weak_source'] = True
                    r['weak_source_basis'] = 'every source key of the record is a lead (Wikipedia article, Prologue magazine page); the record states an open gap (G15) and carries no kit value'
                r[k] = v


def patches():
    return [('app/data/audio3d/commands.json', audio_commands), ('app/data/audio3d/sources.json', audio_sources), ('app/data/fx3d/weapons.json', fx_weapons), ('kit/kit_specs.json', kit_specs)]


def register_files():
    idx_path = os.path.join(G, 'register_index.json')
    idx = load(idx_path)
    for e in (dict(ENTRY), dict(ENTRY5)):
        yield from one_entry(idx, e)
    yield idx_path, idx


def one_entry(idx, e):
    E4 = e['id']
    yield os.path.join(R.REG, E4 + '.md'), R.TEMPLATE.format(**{**e, 'rids': ', '.join(e['rids'])})
    row = {'id': E4, 'title': e['title'], 'rids': e['rids'], 'cat': 'evidence missing (reconstructed)', 'desc': e['desc'], 'why': e['why'], 'searched': e['searched'], 'subst': e['subst'], 'recon': e['recon'],
           'tier': 'plausible-procedural', 'competing': '-', 'marking': e['marking'], 'impact': 'none: the values drawn are unchanged; only the statement of how each was made is added to the record.',
           'owner_q': e['owner_q'], 'rec': 'Keep the marked reconstruction until a printed source for the value is read; never read it as history.', 'status': 'open', 'source_file': 'tools/bt/recon_q02q19_d.py'}
    for i, x in enumerate(idx):
        if x['id'] == E4:
            idx[i] = row
            break
    else:
        idx.append(row)


def main(argv):
    check = '--check' in argv
    if not check and '--apply' not in argv:
        print(__doc__)
        return 2
    changed = []
    for rel, fn in patches():
        p = os.path.join(BT, *rel.split('/'))
        d = load(p)
        fmt = fmt_of(p)
        before = json.dumps(d, sort_keys=True)
        fn(d)
        if json.dumps(d, sort_keys=True) != before:
            changed.append(rel)
            if not check:
                dump(p, d, fmt)
    for p, content in register_files():
        if isinstance(content, str):
            cur = open(p, encoding='utf-8').read() if os.path.isfile(p) else None
            if cur != content:
                changed.append(os.path.relpath(p, ROOT))
                if not check:
                    with open(p, 'w', encoding='utf-8', newline='\n') as f:
                        f.write(content)
        else:
            cur = load(p)
            if cur != content:
                changed.append(os.path.relpath(p, ROOT))
                if not check:
                    dump(p, content)
    print(('stale: ' if check else 'written: ') + (', '.join(changed) if changed else 'nothing (up to date)'))
    return 1 if (check and changed) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
