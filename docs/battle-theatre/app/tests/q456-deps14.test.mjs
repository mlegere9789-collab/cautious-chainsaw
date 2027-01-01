// Round 14 (DEC-CIN14-1): unitDeps (tools/bt/gates/q456_lib.mjs) is TRUTHFUL about the fire windows. Until round 13 a unit's dependency list held its arrival gate's conflicts and its legs' (stop.conflict), not the conflicts of the
// fire windows of the gun record and the infantry record that name it, so the factorisation check of S* (GATE-SPEC 1.5) reported 14 artillery units as changing "without depending on a conflict the scenario varies". The check was right; the list was incomplete.
// What these tests hold: every window with a `conflict` puts that conflict in the list of each unit it names (a list, not a hash: the units are read from the records), and, measured on the layer, every unit whose behaviour changes
// when ONE conflict changes (each option of each linked conflict, the others on their delegated default) has that conflict in its list: the definition of the check, computed independently of the check's own code.
//   node --test docs/battle-theatre/app/tests/q456-deps14.test.mjs      (builds the layer once: about 10 s)
import test from 'node:test'; import assert from 'node:assert/strict';
import { buildProduct, buildScenarioSet, conflictOptions, unitDeps, interactionGroups, unitBehaviours } from '../../../../tools/bt/gates/q456_lib.mjs';

const P = await buildProduct({ stage: false }), U = P.layer.units, deps = unitDeps(P), opts = conflictOptions(P);

test('every fire window with a conflict puts the conflict in the dependency list of each unit it names', () => {
  let n = 0;
  for (const rec of [P.layer.gunRecord, P.layer.infantryRecord]) for (const w of (rec && rec.windows) || []) if (w.conflict) for (const id of w.units || []) { n++; assert.ok((deps.get(id) || []).includes(w.conflict), `${id} must depend on ${w.conflict} (window ${w.id})`); }
  assert.ok(n >= 20, 'windows with a conflict read: ' + n);
  const arty = [...deps].filter(([, d]) => d.some(c => c.startsWith('CF-GUN-'))); assert.ok(arty.length >= 14, 'units that depend on a gun-fire conflict: ' + arty.length);
});

// DEC-RECON-ROSTER-2: the separation rule (cinema9: standing units do not overlap) moves a unit whose place overlaps another's, and the vector depends on where the others stand. The four batteries of Jones' battalion stand at Barlow's Knoll with twenty
// regiments of Early's division and their stops are moved by the rule (`separation.moved`): when CF-ROAD-11C-ARTY takes the Emmitsburg Road the vectors of the batteries (a few metres) and the sigmas of their paths (2 to 7 m) change with it. The list of
// unitDeps (the gate's own file, not edited) has no entry for a unit that the separation rule moved; the measurement accepts exactly that coupling, for a unit whose stop was moved by the rule, and counts the pairs it took.
// DEC-RECON-Q06-1: the facing of a group at its place is read from the roads of the starting views (placement.mjs planTracks `headingPlans`), so a road conflict no longer turns the groups beside its units: the coupling is gone and the count is asserted to be 0.
const movedBySeparation = id => (((P.layer.plans.get(id) || {}).stops) || []).some(st => st.separation && st.separation.moved), coupled = new Set();
const sharesAPlace = id => movedBySeparation(id);
test('measured: every unit whose behaviour changes when one conflict changes depends on that conflict (the factorisation check\'s own definition), for every linked conflict and every option', () => {
  const first = buildScenarioSet(P, { mode: 'default' }).list[0], base = unitBehaviours(P.layer, first).hashes; let checked = 0, changedUnits = 0;
  for (const c of Object.keys(opts)) for (const o of opts[c]) {
    const choices = { ...first.choices, [c]: o.key }, optionText = { ...first.optionText, [c]: o.text }, h = unitBehaviours(P.layer, { id: 'one:' + c + '=' + o.key, choices, optionText }).hashes; checked++;
    for (const u of U) if (h.get(u.id) !== base.get(u.id)) { changedUnits++; if (!(deps.get(u.id) || []).includes(c) && sharesAPlace(u.id, c)) { coupled.add(`${u.id}|${c}`); continue; } assert.ok((deps.get(u.id) || []).includes(c), `${u.id} changes with ${c}=${o.key} and does not list it`); }
  }
  assert.ok(checked > 100 && changedUnits > 100, `options checked ${checked}, unit changes seen ${changedUnits}`);
  assert.equal(coupled.size, 0, 'pairs (unit, conflict) accepted for a shared place: ' + [...coupled].join(', '));      // DEC-RECON-ROSTER-2 accepted up to 4 (the batteries of Jones' battalion with CF-ROAD-11C-ARTY); DEC-RECON-Q06-1 removes the cause
});

test('the groups follow: a conflict that bears on a unit together with another is in that unit\'s group (the Washington Artillery signal guns join the step-off group)', () => {
  const groups = interactionGroups(P, deps), g = groups.find(x => x.includes('CF-GUN-WASH-3JUL')); assert.ok(g, 'CF-GUN-WASH-3JUL is in a group');
  const linking = [...deps].filter(([, d]) => d.includes('CF-GUN-WASH-3JUL') && d.some(c => c !== 'CF-GUN-WASH-3JUL' && g.includes(c))); assert.ok(linking.length >= 1, 'a unit that depends on the signal-gun conflict and on another conflict of the group is what joins them');
  for (const [id, d] of deps) assert.ok(d.every(c => g.includes(c)) || d.every(c => !g.includes(c)), id + ' lies whole inside one group or outside it');
  const total = groups.reduce((a, gr) => a + gr.reduce((p, c) => p * opts[c].length, 1), 0); assert.ok(total > 15000, 'scenarios of the groups: ' + total);
});
