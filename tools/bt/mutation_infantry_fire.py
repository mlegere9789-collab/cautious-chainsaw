"""Mutation check of the infantry fire code (DEC-INFFIRE-5): each mutant changes one place of the new code, the suite of the lane runs, and a mutant is KILLED when a test fails (or the build or the generator's --check fails).

    python3 -I tools/bt/mutation_infantry_fire.py [--only N,N] [--out FILE]

Files are restored after every mutant (also on an error). Suites: node --test of infantry-fire-layer.test.mjs and infantry-fire-record.test.mjs; for the generator and the rules also build_infantry_record.py --check.
A survivor is reported with its reason (equivalent mutant, or a gap of the tests); nothing is hidden."""
import json, os, subprocess, sys, time
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
APP = 'docs/battle-theatre/app/'
REAL, ANIM, FW = APP + 'src/history/real.mjs', APP + 'src/crowd/anim.mjs', APP + 'src/history/fire-windows.mjs'
BLD, EXT = 'tools/bt/build_infantry_record.py', 'tools/bt/infantry_fire_extract.py'
INF_HEAD = "[[w.from_min, 'fire', w.start_tier, w.start_window], [w.to_min, 'stand', w.end_tier, w.end_window]]) {\n          let ta = tm; if (ta < t0) { actNotes.push({ unit: id, activity: wid, skipped: 'before the unit enters the map' }); break; }\n          const leg = legs.find(([f, to]) => ta >= f && ta < to); if (leg) ta = leg[1];\n          if (leaveAt != null && ta >= leaveAt)"
MUTANTS = [
    (REAL, INF_HEAD, INF_HEAD.replace("if (ta < t0)", "if (false)"), 'js', 'a window before the unit enters is played'),
    (REAL, INF_HEAD, INF_HEAD.replace("if (leaveAt != null && ta >= leaveAt)", "if (false)"), 'js', 'a window after the unit has left is played'),
    (REAL, INF_HEAD, INF_HEAD.replace("'fire', w.start_tier", "'serve_guns', w.start_tier"), 'js', 'the activity of an infantry window is serve_guns'),
    (REAL, INF_HEAD, INF_HEAD.replace("'stand', w.end_tier", "'march', w.end_tier"), 'js', 'the unit marches at the end of the window instead of standing'),
    (REAL, INF_HEAD, INF_HEAD.replace("const leg = legs.find(([f, to]) => ta >= f && ta < to); if (leg) ta = leg[1];", ""), 'js', 'a window inside a march is not moved to its end'),
    (REAL, "tier: a.tier, sources: ['OR27-INF'], window: a.wid });\n        // a march", "tier: 'documented', sources: ['OR27-INF'], window: a.wid });\n        // a march", 'js', 'every infantry window is shown documented'),
    (REAL, "sources: ['OR27-INF'], window: a.wid });\n        // a march", "sources: ['OR27-GUNS'], window: a.wid });\n        // a march", 'js', 'the source of an infantry window is the guns'),
    (REAL, "const iwAll = ifAll.filter(w => w.units.includes(id))", "const iwAll = ifAll", 'js', 'every unit plays every window'),
    (REAL, "if (lf > at[0].t && lt < at[1].t) push({ t: lt,", "if (lf > at[0].t && lt < at[1].t + 600) push({ t: lt,", 'js', 'the fire resumes after the end of the window'),
    (REAL, "if (lf > at[0].t && lt < at[1].t) push({ t: lt,", "if (false) push({ t: lt,", 'js', 'the fire is not resumed after a march'),
    (REAL, "if (iw.some(w => isoToMin(a.t) >= w.from_min && isoToMin(a.t) < w.to_min))", "if (false)", 'js', 'a clause activity inside a window is played over the fire'),
    (REAL, "ifAll = infantryFireWindows(scenario && scenario.choices)", "ifAll = []", 'js', 'no infantry window is read'),
    (FW, "to_min: w.to_min != null ? w.to_min : d + w.duration_min", "to_min: d + w.duration_min", 'js', 'a dawn window loses its printed end'),
    (ANIM, "...(st ? { maxShots: left, stockBasis:", "...(st ? { stockBasis:", 'js', 'no stock cap on the plan'),
    (ANIM, "Math.min(...play.stock.confederate_box_rounds)", "Math.max(...play.stock.confederate_box_rounds)", 'js', 'the Confederate box is the upper figure'),
    (ANIM, "lu.side === 'union' ? play.stock.union_box_rounds", "lu.side !== 'union' ? play.stock.union_box_rounds", 'js', 'the sides of the box are swapped'),
    (ANIM, "a.kind === 'expended_per_man'", "a.kind === 'supplied_per_man'", 'js', 'the documented expenditure is not the cap'),
    (ANIM, "mode: vol ? 'volley' : 'at_will'", "mode: 'at_will'", 'js', 'a printed volley is not a volley'),
    (ANIM, "infFired.set(iw.id, (infFired.get(iw.id) || 0) + m)", "infFired.set(iw.id, (infFired.get(iw.id) || 0) + 0)", 'js', 'the rounds fired in a stretch are forgotten'),
    (ANIM, "t >= w.from_min * 60 - 1e-6 && t < w.to_min * 60 + 1e-6", "t >= w.to_min * 60", 'js', 'a segment is never in its window'),
    (ANIM, "!g.dm && !crew && lu.arm === 'infantry' ? this._infantryWindow", "!g.dm && !crew && lu.arm !== 'infantry' ? this._infantryWindow", 'js', 'the plan is read for the wrong arm'),
    (ANIM, "if (st && left <= 0) { g.activity = 'stand';", "if (st && left < -1e9) { g.activity = 'stand';", 'js', 'a spent stock keeps a plan'),
    (ANIM, "max: play.cycle_s.max * spread,", "max: play.cycle_s.max * spread * 3,", 'js', 'the cycle is slower than the record says'),
    (ANIM, "min: play.cycle_s.min * spread,", "min: 5,", 'js', 'the cycle is faster than the manuals allow'),
    (ANIM, "Math.max(1, (infPlay.get(iw.id) || 0) / (st.rounds * play.spread.min_cycle_s))", "1", 'js', 'no spread: the stock is spent in the first minutes of a long window'),
    (ANIM, "Math.max(1, (infPlay.get(iw.id) || 0) / (st.rounds * play.spread.min_cycle_s))", "Math.max(0.1, (infPlay.get(iw.id) || 0) / (st.rounds * play.spread.min_cycle_s))", 'js', 'a short window quickens the pace above the manuals\' limit'),
    (ANIM, "infPlay.set(iw.id, (infPlay.get(iw.id) || 0) + Math.min(", "infPlay.set(iw.id, (infPlay.get(iw.id) || 0) + 0 * Math.min(", 'js', 'the playable seconds of a window are not counted'),
    (BLD, "DUSK, NIGHT = 19 * 60 + 32, 20 * 60 + 4", "DUSK, NIGHT = 19 * 60 + 33, 20 * 60 + 4", 'py', 'the dusk convention moves'),
    (BLD, "    return 'plausible-procedural'                       # fell_back", "    return 'inferred'                       # fell_back", 'py', 'a bound end is shown inferred'),
    (BLD, "    return max(t, key=TIER_ORDER.index)", "    return min(t, key=TIER_ORDER.index)", 'py', 'the weakest tier becomes the strongest'),
    (BLD, "    return t if e['class'] in DOC_START else weakest(t, 'inferred')", "    return t", 'py', 'an "engaged" start is documented'),
    (BLD, "elif op['start']['class'] == 'engaged' and e['class'] in DOC_START:", "elif False:", 'py', 'a printed opening of fire does not outrank an "engaged"'),
    (BLD, "if e['clock_min'] > s_min: wins.append(", "if True: wins.append(", 'py', 'an end before the start closes a window'),
    (BLD, "by_id[c]['status'] in ('on_field', 'partly_on_field'))", "by_id[c]['status'] in ('on_field', 'partly_on_field', 'never_on_field'))", 'py', 'a brigade window reaches a unit that was never on the field'),
    (BLD, "if day not in own_days.get(c, set())", "if True", 'py', 'a brigade window overrides the own window of a regiment'),
    (BLD, "('on_field', 'partly_on_field') and", "('on_field', 'partly_on_field') or", 'py', 'a gap is listed for a regiment that was not on the field') if False else (BLD, "if u['status'] not in ('on_field', 'partly_on_field'): not_on.append(uid); continue", "if False: not_on.append(uid); continue", 'py', 'a gap is listed for a regiment that was not on the field'),
    (EXT, "CLOCK_REACH = 90 ", "CLOCK_REACH = 900 ", 'py', 'a clock is taken from anywhere'),
    (EXT, "if ENEMY.search(tail[-70:]): return 'enemy', clause", "if False: return 'enemy', clause", 'py', 'the enemy is a possible subject'),
    (EXT, "1 <= d <= 4", "1 <= d <= 31", 'py', 'every July day is a day of the battle'),
    (EXT, "(?:was|were|being|been|when|until|till|be)\\s+relieved", "(?:was|were|being|been|when|until|till|be)\\s+relieved|relieved", 'py', 'a unit that relieves another is relieved'),
]


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=900)
    return r.returncode, (r.stdout + r.stderr)[-400:]


def suite(kind):
    t = ['node', '--test', APP + 'tests/infantry-fire-layer.test.mjs', APP + 'tests/infantry-fire-record.test.mjs']
    if kind == 'py':
        c, o = run([sys.executable, '-I', BLD, '--check'])
        if c != 0: return False, 'generator --check: ' + o.strip().splitlines()[-1][:120]
        c, o = run([sys.executable, '-W', 'ignore', '-I', 'tests/governance/test_infantry_record.py'])
        if c != 0: return False, 'python tests: ' + (o.strip().splitlines() or [''])[-1][:120]
    c, o = run(t)
    return c == 0, 'node: ' + ('pass' if c == 0 else 'fail')


def main(argv):
    only = None
    if '--only' in argv: only = {int(x) for x in argv[argv.index('--only') + 1].split(',')}
    out = []; t0 = time.time()
    for i, (f, old, new, kind, label) in enumerate(MUTANTS, 1):
        if only and i not in only: continue
        p = os.path.join(ROOT, f); src = open(p, encoding='utf-8').read()
        if src.count(old) < 1: out.append({'n': i, 'label': label, 'result': 'NOT-APPLIED (pattern not found)'}); print(i, 'NOT-APPLIED', label); continue
        if old == new: out.append({'n': i, 'label': label, 'result': 'NOT-APPLIED (no change)'}); print(i, 'NOT-APPLIED', label); continue
        try:
            open(p, 'w', encoding='utf-8', newline='\n').write(src.replace(old, new, 1))
            ok, why = suite(kind)
        except Exception as e:
            ok, why = False, 'error: %s' % e
        finally:
            open(p, 'w', encoding='utf-8', newline='\n').write(src)
        out.append({'n': i, 'file': f, 'label': label, 'result': 'SURVIVED' if ok else 'killed', 'by': why}); print(i, 'SURVIVED' if ok else 'killed', label, '|', why, '|', round(time.time() - t0), 's', flush=True)
    k = sum(1 for o in out if o['result'] == 'killed'); s = [o for o in out if o['result'] == 'SURVIVED']; na = [o for o in out if o['result'].startswith('NOT')]
    print('mutants %d, killed %d, survived %d, not applied %d' % (len(out), k, len(s), len(na)))
    if '--out' in argv: json.dump({'mutants': out, 'killed': k, 'survived': len(s), 'not_applied': len(na)}, open(argv[argv.index('--out') + 1], 'w'), indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
