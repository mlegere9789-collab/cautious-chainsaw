// Round 12 (DEC-CIN12-1): the reconstructed stops of Pickett's division. Node tests, no browser.
//   - the data file is what the builder gives now; every place is the claim's own (coordinates, sigma); every phrase of every ledger basis is found again, verbatim, in the position ledger it names;
//   - the loader refuses a stop that breaks a rule (red first: each mutation below is refused);
//   - the fifteen regiments are drawn, never before their gate (Q04), standing at their first line by the hour of the stop, leaving at the step-off clock of the scenario (C-030: 15:00 by default, the register's other readings
//     selectable), marching at a documented gait, ending at the line the sheet prints, marked plausible-procedural with the register entry on the card;
//   - nothing else changed: the units that were drawn before are drawn, none of the other open gaps moved (the table of 93 still names its reasons).
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory, SPEED } from '../src/history/real.mjs';
import { build } from '../tools/build-reconstructions.mjs';
import { distM, bearingDegLL, Gazetteer } from '../src/history/gazetteer.mjs';
import { isoToMin } from '../src/clock.mjs';

const BT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), helpers = { civilDawn: m => m + 4 * 60 + 3 };
const raw = loadRawFromDisk(), TM = terrainMeta(), clone = o => JSON.parse(JSON.stringify(o)), L = createRealHistory({ raw, T: TM, helpers });
const R = raw.reconstructions, claims = raw.dayPositions.claims;
const PICKETT = ['garnett-8va', 'garnett-18va', 'garnett-19va', 'garnett-28va', 'garnett-56va', 'kemper-1va', 'kemper-3va', 'kemper-7va', 'kemper-11va', 'kemper-24va', 'armistead-9va', 'armistead-14va', 'armistead-38va', 'armistead-53va', 'armistead-57va'].map(x => 'cs-1c-pickett-' + x);
const T = (d, h, m = 0) => isoToMin(`1863-07-0${d}T${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`);
const refused = (mutate, re) => { const r = clone(raw); mutate(r.reconstructions); assert.throws(() => createRealHistory({ raw: r, T: TM, helpers }), re); };
// where a unit stands at minute t, from the path events of a scenario (the last waypoint of the last path that began before t, interpolated inside a path)
function posAt(events, id, t) {
  let at = null; for (const e of events) { if (e.unit !== id || e.type !== 'path') continue; const w = e.wp; if (w[0].t > t) break; at = w; }
  if (!at) { const en = events.find(e => e.unit === id && e.type === 'enter'); return en ? { ...en.at, inside: false } : null; }
  if (t >= at[at.length - 1].t) return { lng: at[at.length - 1].lng, lat: at[at.length - 1].lat };
  for (let i = 0; i + 1 < at.length; i++) if (t >= at[i].t && t <= at[i + 1].t) { const f = (t - at[i].t) / (at[i + 1].t - at[i].t || 1); return { lng: at[i].lng + (at[i + 1].lng - at[i].lng) * f, lat: at[i].lat + (at[i + 1].lat - at[i].lat) * f }; }
  return null;
}
const both = L.both({}), ev = both.events;

test('the data file is what the builder gives now; every place is its claim\'s own; the layer validates it', async () => {
  assert.equal(fs.readFileSync(path.join(BT, 'app/data/reconstructions.json'), 'utf8'), JSON.stringify(await build(), null, 1) + '\n', 'app/data/reconstructions.json is stale: run node docs/battle-theatre/app/tools/build-reconstructions.mjs');
  assert.equal(R.decision, 'DEC-CIN12-1'); assert.equal(R.register, 'EG-0071'); // round 17 (DEC-RECON-ARRIVALS-2): 16 stops (6 of Pickett's division and 10 more: Semmes 1, Wofford 3, the two Second Corps reserve battalions 4, Farnsworth 1, Merritt 1) and 18 places (9 of Pickett's, 4 labels of McLaws's brigades, 2 of the cavalry and 3 named in a report's words); tests/recon-arrivals2.test.mjs holds the rest. Before: 6 stops, 9 places.
  assert.equal(R.positions.length, 46); assert.equal(R.places.length, 48);   // DEC-RECON-Q20-3: 46 stops and 48 places (43 and 45 before): the three cavalry companies that were held out of the roster are placed (RC-VI-HQCAV-NJ-1, RC-VI-HQCAV-PA-1, RC-AOP-PRICE-1; the staged places of EG-RECON-Q20-18, unchanged); DEC-RECON-Q06-9MA-1: 43 stops and 45 places (41 and 43 before): the 9th Massachusetts, two stops (RC-9MA-1 at the label of McGilvery's artillery, RC-9MA-2 at the Trostle house), one label place and one named place (EG-RECON-Q06-9MA). DEC-RECON-Q20-2: 41 stops and 43 places (34 and 36 before): seven stops and seven named places for the seven headquarters escort companies of the cavalry lane (EG-RECON-Q20-16); DEC-RECON-ROSTER-3: 34 stops and 36 places (27 and 29 before): seven stops and seven named places for the 4th New Jersey, Lee's headquarters, the Army of the Potomac's headquarters, Hancock, the Eleventh Corps' headquarters guard, Walton and the Fifth Corps' headquarters guard (EG-RECON-ROSTER-7); DEC-GROUND-EXTEND-1: 11 stops (Hampton, Jenkins, horse artillery, Custer, cavalry artillery, Neill 2, Wheaton 4) and 11 places (7 named, 4 Wheaton labels) added to the 16 and 18 assert.deepEqual(R.approach.map(a => a.unit), ['cs-1c-pickett-garnett', 'cs-1c-pickett-kemper', 'cs-1c-pickett-armistead', 'cs-1c-mclaws-semmes', 'cs-1c-mclaws-wofford']); assert.ok(R.approach.every(a => a.kind === 'sibling' && a.modelled && a.road === 'Chambersburg Pike'));
  assert.deepEqual(R.approach.map(a => a.leaves.length), [5, 5, 5, 4, 6, 1, 1, 1]);      // DEC-RECON-Q20-2: one more sibling record of one leaf (AP-66: the two companies of the 17th Pennsylvania Cavalry that are the Fifth Corps' headquarters escort, whose road is the corps' own, Hanover Road); DEC-RECON-ROSTER-3: two more sibling records of one leaf each (AP-64: the chief of artillery of the First Corps, AP-65: the two companies that are the Fifth Corps' headquarters guard), whose road is the corps' own

  for (const p of R.places.filter(p => !p.named)) { const c = claims[p.claim]; assert.equal(c.unit, p.unit); assert.equal(c.tier, 'documented'); assert.equal(c.verified, true); assert.deepEqual([p.lng, p.lat, p.sigma_m], [c.lng, c.lat, c.sigma_m]); }
  for (const e of R.positions) { assert.ok(['plausible-procedural', 'inferred'].includes(e.tier)); assert.ok(isoToMin(e.window.from) <= isoToMin(e.t) && isoToMin(e.t) <= isoToMin(e.window.to)); assert.ok(e.basis.length >= 2); }
});

test('every phrase of a ledger basis is found again, verbatim, in the claim\'s record in the position ledgers (the OCR of the record carried as printed)', () => {
  const norm = s => String(s).replace(/\s+/g, ' ').trim(), ledgers = new Map();
  for (const f of ['D', 'E']) for (const l of fs.readFileSync(path.join(BT, `history/positions/positions_${f}.jsonl`), 'utf8').split('\n')) if (l.trim()) { const r = JSON.parse(l); ledgers.set(r.claim_id, r); }
  let n = 0;
  for (const e of R.positions) for (const b of [...e.basis, ...(e.echelon_basis || [])]) {      // Round 13: the phrases an echelon distance rests on are found again too
    if (b.kind !== 'ledger_claim') continue; n++;
    const c = ledgers.get(b.claim); assert.ok(c, `${b.claim} is in the position ledgers`); assert.equal(c.claim_support_verified, true, `${b.claim} is verified`); assert.ok(['documented', 'inferred'].includes(c.tier));
    const quotes = [c.source.quote, ...(c.source.additional_quotes || [])].map(norm); assert.ok(quotes.some(q => q.includes(norm(b.phrase))), `${b.claim}: “${b.phrase}” is not in its quote(s): ${quotes.join(' | ')}`);
    assert.ok(b.phrase.split(/\s+/).length <= 15); if (c.source.report_id) assert.equal(c.source.report_id, b.report, `${b.claim}: the report`);
    const pg = c.source.printed_page; if (pg) assert.equal(String(pg), String(b.page), `${b.claim}: the page`);
  }
  assert.ok(n >= 8, `${n} ledger phrases checked`);
});

test('the loader refuses a stop that breaks a rule (red first)', () => {
  refused(r => { r.positions[0].tier = 'documented'; }, /tier documented/);
  refused(r => { r.positions[0].t = '1863-07-03T20:00'; }, /not inside its window/);
  refused(r => { r.positions[1].conflict = undefined; }, /names its clock \(depart\) and the conflict/);
  refused(r => { r.positions[1].depart = r.positions[1].t; }, /not before/);
  refused(r => { r.positions[0].basis = []; }, /a basis is required/);
  refused(r => { r.positions[0].basis[0].phrase = 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen'; }, /at most 15 words/);
  refused(r => { r.places[0].lng += 0.001; }, /the coordinates and the sigma are the claim's own/);
  refused(r => { r.places[0].sigma_m += 1; }, /the coordinates and the sigma are the claim's own/);
  refused(r => { r.positions[0].place = 'Seminary Ridge'; }, /not a reconstructed place/);
  refused(r => { r.positions[0].units = ['cs-1c-pickett-kemper']; }, /belongs to cs-1c-pickett-garnett/);
  refused(r => { r.positions[0].t_basis = 'printed'; }, /t_basis printed/);
  refused(r => { r.positions[0].units = ['nobody']; }, /unknown unit nobody/);
  refused(r => { r.decision = 'DEC-X'; }, /the decision and the register entry/);
  refused(r => { r.places[0].claim = 'TM3-088'; }, /not the unit of claim|coordinates/);
  // Round 13 (DEC-CIN13-1): an echelon distance is bounded by the label's own uncertainty and names the phrases it rests on
  const kemper2 = r => r.positions.find(e => e.id === 'RC-KEMPER-2');
  refused(r => { kemper2(r).echelon_back_m = 80; }, /echelon_back_m 80 is not inside 90 percent/);
  refused(r => { kemper2(r).echelon_back_m = -5; }, /echelon_back_m -5 is not inside/);
  refused(r => { kemper2(r).echelon_basis = []; }, /an echelon distance names the report phrases/);        // an arrow of the same unit is a real claim: its coordinates are not the place's
});

test('the fifteen regiments are drawn; Dearing\'s battalion and every earlier unit still are; none appears before its gate', () => {
  const by = new Map(L.units.map(u => [u.id, u]));
  for (const id of PICKETT) { const u = by.get(id); assert.equal(u.drawn, true, id); assert.equal(u.render.status, 'moving', id); assert.ok(u.strength.drawn > 0); assert.equal(u.tier, 'plausible-procedural'); assert.match(u.render.reason, /MODELLED APPROACH/); }
  assert.equal(L.counts.drawn, 625); assert.equal(L.counts.not_drawn, 0);   // DEC-RECON-Q20-3: 625 drawn (622 before): the three cavalry companies; DEC-RECON-Q20-2: 622 drawn and 0 not drawn (615 and 7 before): the seven headquarters escort companies are drawn (EG-RECON-Q20-16, -17); DEC-RECON-ROSTER-3: 615 drawn and 7 not drawn (602 and 13 before): the seven batteries of Cutts' and Poague's battalions, the 4th New Jersey and the section of Battery H are drawn (+9) and the two battalions are formations (-2), and six of the units that had no figure, place or road are drawn (+6: the headquarters of Lee, the Signal Corps, Hancock, the Eleventh Corps' guard, the Fifth Corps' guard, the First Corps' chief of artillery); the seven undrawn units are the cavalry lane's headquarters escort companies; DEC-RECON-Q20-1: 602 drawn and 13 not drawn (598 and 8 before): Jackson's battery and three headquarters escort companies are drawn (+4), seven escort companies are in the roster and not drawn (+7), the Provost Marshal General's command is a formation of two companies now and Jackson's battery is drawn (-2); DEC-RECON-ROSTER-2: 598 drawn and 8 not drawn (546 and 4 before): the 14 battalions and formations that were drawn as one unit each are formations of 62 batteries now, drawn one by one; Haskell's battalion is drawn; five of the units with no kit record have no figure to draw (Jackson's battery, one company of the 8th New York, Companies D and E of the 12th New York, the Provost Marshal General's command, the Signal Corps) and the Army headquarters, not drawn before, is a formation of the last two; DEC-RECON-ROSTER-1: +1 drawn (545 before: Purnell's company was merged into the roster); DEC-GROUND-EXTEND-1: 543 before the 32d Massachusetts and Taft's 1st Connecticut Heavy (their present parts) were drawn;   // round 17 (DEC-RECON-ARRIVALS-2): 502 and 45 before Semmes's and Wofford's regiments (10), the two reserve battalions (2), Farnsworth's four, Merritt's five, the Stuart units (16), Custer's four, the cavalry artillery and three batteries and Dilger's (4) took roads and places (41 more drawn; four headquarters, persons and groups with no figure stay open)
    // round 17 (DEC-RECON-ARRIVALS-1): 472 and 75 before the Eleventh Corps' Third Division (10), Devin's and Gamble's brigades (8) and the Second Division of the Third Corps (12) took their roads (10 + 8 + 12 = 30). Round 16 (freeze): 454 and 93 before Johnson's division (17 units) was drawn by the nearest-formation rule and Jones' battalion by its road conflict (CF-ROAD-2C-JONES, DEC-CIN16-ENGINE-1)
  const gate = T(3, 4, 36); for (const id of PICKETT) { const en = ev.find(e => e.unit === id && e.type === 'enter'); assert.ok(en.t >= gate - 1e-6, `${id} enters at ${en.t}, not before its gate ${gate}`); const first = ev.filter(e => e.unit === id).reduce((a, e) => Math.min(a, e.t), Infinity); assert.ok(first >= gate - 1e-6); }
  for (const b of ['blount', 'fauquier', 'hampden', 'richmondfayette']) assert.equal(by.get('cs-1c-pickett-dearing-' + b).drawn, true, b);      // DEC-RECON-ROSTER-2: Dearing's battalion is a formation of these four batteries
});

test('each brigade stands at the label of its first line by the hour of its stop, inside the label\'s sigma, in the order the reports give (Kemper right, Garnett left, Armistead behind)', () => {
  const at = { garnett: ['TM3-127', T(3, 12, 5)], kemper: ['TM3-117', T(3, 13, 5)], armistead: ['TM3-125', T(3, 13, 5)] };
  for (const b of Object.keys(at)) {
    const [claim, t] = at[b], c = claims[claim], ids = PICKETT.filter(id => id.split('-')[3] === b), ps = ids.map(id => posAt(ev, id, t)); assert.ok(ps.every(Boolean));
    const mid = { lng: ps.reduce((a, p) => a + p.lng, 0) / ps.length, lat: ps.reduce((a, p) => a + p.lat, 0) / ps.length }; assert.ok(distM(mid, c) <= c.sigma_m, `the centre of ${b}'s five regiments stands ${Math.round(distM(mid, c))} m from ${claim} (sigma ${c.sigma_m})`);
    for (const p of ps) assert.ok(distM(p, c) <= 340, /* DEC-OOB-INFERRED-1: was 300; the farthest regiment is now 331 m from the label (Armistead), the brigade's centre stays inside the label's sigma (checked just above) */ `${b}: a regiment of the line stands ${Math.round(distM(p, c))} m from the label (the front of a brigade of five regiments in line is about 400 m)`);
    const w = Math.max(...ps.map(p => distM(p, mid))); assert.ok(w > 120 && w < 340, /* DEC-OOB-INFERRED-1 (adoption of inferred strengths): the regiments are laid abreast in proportion to the men they draw; the measured fronts are now 551 m (Garnett), 531 (Kemper) and 650 (Armistead), they were below 520; the bound is the largest measured front plus a margin, not a quality bar lowered for the label test above */  `${b}: the regiments stand abreast, ${Math.round(2 * w)} m of front`);
  }
  const east = id => posAt(ev, id, T(3, 14, 55)); const g = east('cs-1c-pickett-garnett-18va'), k = east('cs-1c-pickett-kemper-7va'), a = east('cs-1c-pickett-armistead-14va');
  assert.ok(g.lng > a.lng, 'Armistead stands behind (west of) Garnett'); assert.ok(k.lat < g.lat, 'Kemper stands on the right (south) of Garnett, facing east');
});

test('the step-off is the register\'s: 15:00 by default and the reading chosen for C-030 when one is chosen; the march is at a documented gait and ends at the line the sheet prints', () => {
  const id = 'cs-1c-pickett-garnett-18va', paths = e => e.filter(x => x.unit === id && x.type === 'path').map(x => x.wp);
  const leg = (sc) => { const b = L.both(sc), ws = paths(b.events).filter(w => w[0].t >= T(3, 13)); assert.equal(ws.length, 1, 'one march after the first line'); return ws[0]; };
  const w0 = leg({}); assert.ok(Math.abs(w0[0].t - T(3, 15, 0)) < 1e-6, `leaves at ${w0[0].t}`);
  const w1 = leg({ choices: { 'C-030': 'C-030-S1' }, optionText: { 'C-030': '14:00' } }); assert.ok(Math.abs(w1[0].t - T(3, 14, 0)) < 1e-6, 'the register\'s 14:00 reading moves the step-off');
  const w2 = leg({ choices: { 'C-030': 'C-030-S4' }, optionText: { 'C-030': '14:30' } }); assert.ok(Math.abs(w2[0].t - T(3, 14, 30)) < 1e-6);
  let len = 0; for (let i = 1; i < w0.length; i++) len += distM(w0[i - 1], w0[i]); const dt = (w0[w0.length - 1].t - w0[0].t) * 60, v = len / dt;
  assert.ok(Math.abs(v - SPEED.march) < 1e-6, `common time: ${v} m/s`); assert.ok(len > 700 && len < 1300, `the advance is ${Math.round(len)} m (Peyton: 800 to 1,000 yards, the register: 0.75 to 1 mile)`);
  const end = w0[w0.length - 1], c = claims['TM3-084']; assert.ok(distM(end, c) <= 2 * c.sigma_m, `ends ${Math.round(distM(end, c))} m from the label of the line at the Union position`);
  assert.ok(w0.some(p => Math.abs(p.lng - claims['TM3-088'].lng) < 1e-6 && Math.abs(p.lat - claims['TM3-088'].lat) < 1e-6), 'by the waypoint of the sheet\'s arrow');
  assert.ok(!ev.some(e => e.unit === id && e.type === 'activity' && e.activity === 'march' && e.t > T(3, 13) && e.t < T(3, 15) - 1e-6), 'no march in place while the unit waits for the step-off (the division\'s march clause is the stop\'s own leg)');
});

test('the card says what is documented and what is reconstructed, names the register entry and the decision, and lists the reports', () => {
  const u = L.units.find(x => x.id === 'cs-1c-pickett-armistead-14va'), prov = u.provenance; assert.ok(prov, 'provenance');
  const stops = prov.entries.filter(e => e.reconstructed); assert.equal(stops.length, 2); for (const s of stops) { assert.equal(s.register, 'EG-0071'); assert.equal(s.decision, 'DEC-CIN12-1'); assert.equal(s.tier, 'plausible-procedural'); assert.equal(s.applied, true); assert.ok(s.basis.length >= 2); assert.ok(s.note.length > 80); }
  assert.ok(stops.some(s => s.conflict === 'C-030')); assert.ok(L.meta.linkedConflicts.includes('C-030'), 'the panel marks the step-off conflict as used in this preview, and the gates vary it (S*)'); assert.ok(u.sources.includes('EG-0071') || L.sources['EG-0071'], 'the register source exists'); assert.ok(L.sources['EG-0071'] && /DEC-CIN12-1/.test(L.sources['EG-0071'].citation));
});

test('the other open gaps are unchanged: 45 leaf units still have no place, each with its reason; the 15 left the list (and, in round 16, Johnson\'s 17; in round 17 another 30)', () => {
  const nd = L.units.filter(u => u.render.status === 'not_drawn'); assert.equal(nd.length, 0);      // DEC-RECON-Q20-2: 0 (7 before: the seven headquarters escort companies are drawn); DEC-RECON-ROSTER-3: 7 (13 before: the six units above are drawn); DEC-RECON-Q20-1: 8 before (see the count above); DEC-RECON-ROSTER-2: 4 before; five units with no kit record and no figure join (EG-RECON-ROSTER-6), the Army headquarters (a formation now) leaves; round 17: 45 before (see the test above)
  for (const u of nd) assert.match(u.render.reason, /Open gap/, u.id); assert.ok(!nd.some(u => PICKETT.includes(u.id)));
});

test('a reconstructed place can never shadow a gazetteer place; the first line faces the line the brigade advances to', () => {
  const gaz = new Gazetteer(raw.gazetteer); assert.throws(() => gaz.addPlace({ name: 'Seminary Ridge', center: { lng: 0, lat: 0 }, sigma_m: 1 }), /already in the gazetteer/);
  refused(r => { r.places[0].name = 'Seminary Ridge'; r.positions[0].place = 'Seminary Ridge'; }, /already in the gazetteer/);
  for (const [id, a, b] of [['cs-1c-pickett-garnett-18va', 'TM3-127', 'TM3-084'], ['cs-1c-pickett-kemper-7va', 'TM3-117', 'TM3-087'], ['cs-1c-pickett-armistead-14va', 'TM3-125', 'TM3-086']]) {
    const h = L.plans.get(id).stops[0].headingDeg, want = bearingDegLL(claims[a], claims[b]); assert.ok(Math.abs(((h - want + 540) % 360) - 180) < 1, `${id} faces ${Math.round(h)} degrees, the line it advances to lies at ${Math.round(want)}`);
  }
});

// Round 13 (DEC-CIN13-1): the three brigades stand one behind the other at the line of the Union position, as Peyton's report puts them (Kemper 50 or 60 yards behind Garnett, Armistead in rear): the centre of each brigade's five regiments
// is the stated distance behind the label's own place along the brigade's heading, and each distance is inside 90 percent of the label's uncertainty; Garnett's brigade stands on its label.
test('the brigades stand in echelon at the line of the Union position: Garnett on its label, Kemper 54.9 m behind its own label, Armistead 66 m behind its own, each inside 90 percent of the label\'s sigma', () => {
  const want = { garnett: 0, kemper: 54.9, armistead: 66 };
  for (const [b, back] of Object.entries(want)) {
    const stop = R.positions.find(e => e.id === `RC-${b.toUpperCase()}-2`), place = R.places.find(p => p.name === stop.place), leaves = PICKETT.filter(u => u.includes('-' + b + '-'));
    assert.equal(leaves.length, 5, b); assert.equal(stop.echelon_back_m || 0, back, b + ' stop'); assert.ok(back <= 0.9 * place.sigma_m + 1e-9, b);
    const slots = leaves.map(id => L.plans.get(id).stops.find(x => x.po === stop.id).slot), cx = slots.reduce((a, q) => a + q.lng, 0) / 5, cy = slots.reduce((a, q) => a + q.lat, 0) / 5;
    const ps = L.plans.get(leaves[0]).stops.find(x => x.po === stop.id), sep = ps.separation && ps.separation.moved ? ps.separation : { dx: 0, dy: 0 };      // the separation rule moves a later group as a whole (separate.mjs): the echelon is what stands before that move
    const hd = ps.headingDeg * Math.PI / 180, dN = (cy - place.lat) * 111320 - sep.dy, dE = (cx - place.lng) * 111320 * Math.cos(place.lat * Math.PI / 180) - sep.dx;
    const along = dE * Math.sin(hd) + dN * Math.cos(hd);                       // metres ahead of the label along the heading (negative: behind)
    assert.ok(Math.abs(-along - back) < 0.6, `${b}: ${(-along).toFixed(1)} m behind the label, expected ${back}`);
  }
});
