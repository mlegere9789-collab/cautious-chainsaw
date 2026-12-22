// Builds app/data/reconstructions.json: the RECONSTRUCTED stops of round 12 (DEC-CIN12-1, evidence-gap entry EG-0071).
//   node docs/battle-theatre/app/tools/build-reconstructions.mjs            writes the file
//   node docs/battle-theatre/app/tools/build-reconstructions.mjs --check    exits 1 if the file on disk differs from what this spec gives now
// A reconstructed stop is where the layer draws a unit whose record places it nowhere SINGLE: the three brigades of Pickett's division on 3 July have, on the Bachelder sheet of that day, two labels each (the
// first line on Seminary Ridge and the line at the Union position) and a dashed arrow between them; the day-position rule (daypos.mjs, rule 1) refuses an unordered set of labels, and the sibling-road rule needs a
// single place before it draws a unit, so 15 regiments were an open gap. The places below are the sheet's own labels (coordinates and sigma copied from data/daypositions.json by this builder); the order of the three
// is the order of the sheet's arrow (first line, arrow label, line at the Union position) and of the reports; the hours are bounded by the reports and by the conflict register (C-030, the infantry step-off).
// Nothing here is a coordinate of the builder's: every coordinate is a claim's own. Nothing is a time of the builder's that a report does not bound (the window of each stop says which).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), BT = path.resolve(here, '../..'), OUT = path.join(BT, 'app/data/reconstructions.json');
const claims = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/daypositions.json'), 'utf8')).claims;

// the sheet's labels the stops stand on (role: start = the first line, end = the line at the Union position, arrow = the label of the dashed arrow, used as a waypoint of the march and never as a place to stand)
const P = [
  ['RP-GARNETT-START', 'cs-1c-pickett-garnett', 'TM3-127', 'start', 'Garnett: first line on Seminary Ridge (Bachelder 1876, sheet 3)'],
  ['RP-GARNETT-ARROW', 'cs-1c-pickett-garnett', 'TM3-088', 'arrow', 'Garnett: the arrow toward the Union line (Bachelder 1876, sheet 3)'],
  ['RP-GARNETT-END', 'cs-1c-pickett-garnett', 'TM3-084', 'end', 'Garnett: the line at the Union position (Bachelder 1876, sheet 3)'],
  ['RP-KEMPER-START', 'cs-1c-pickett-kemper', 'TM3-117', 'start', 'Kemper: first line on Seminary Ridge (Bachelder 1876, sheet 3)'],
  ['RP-KEMPER-ARROW', 'cs-1c-pickett-kemper', 'TM3-090', 'arrow', 'Kemper: the arrow toward the Union line (Bachelder 1876, sheet 3)'],
  ['RP-KEMPER-END', 'cs-1c-pickett-kemper', 'TM3-087', 'end', 'Kemper: the line at the Union position (Bachelder 1876, sheet 3)'],
  ['RP-ARMISTEAD-START', 'cs-1c-pickett-armistead', 'TM3-125', 'start', 'Armistead: first line on Seminary Ridge (Bachelder 1876, sheet 3)'],
  ['RP-ARMISTEAD-ARROW', 'cs-1c-pickett-armistead', 'TM3-089', 'arrow', 'Armistead: the arrow toward the Union line (Bachelder 1876, sheet 3)'],
  ['RP-ARMISTEAD-END', 'cs-1c-pickett-armistead', 'TM3-086', 'end', 'Armistead: the line at the Union position (Bachelder 1876, sheet 3)'],
];
const places = P.map(([id, unit, claim, role, name]) => { const c = claims[claim]; if (!c || c.unit !== unit) throw new Error(`${id}: claim ${claim} is not a claim of ${unit}`); return { id, name, unit, claim, role, kind: role === 'arrow' ? 'reconstructed waypoint' : 'reconstructed position', lng: c.lng, lat: c.lat, sigma_m: c.sigma_m, printed: c.printed, line_state: c.line_state, sheet: c.sheet }; });
const name = id => places.find(p => p.id === id).name;

// the reports the stops rest on: every phrase is at most 15 words and is found again, verbatim, in the claim's record by tests/cinema12-reconstruction.test.mjs (the OCR of the record is carried as printed)
const L = (claim, report, page, phrase, says, field = 'quote') => ({ kind: 'ledger_claim', claim, report, page, phrase, field, says });
const B = (claim, says) => ({ kind: 'bachelder', claim, says });
const C030 = { kind: 'conflict', id: 'C-030', says: 'Infantry step-off: reports of 1863 give 13:50 (Alexander), about 14:30 (Peyton) and 15:00 exactly (Hall, Webb, Davis, Harrow); the register carries all of them as selectable scenarios (resolution of 2026-11-24: drawn at 15:00, the hour of most witnesses of the best class); a chosen clock sets the step-off here and the march of about a mile follows it at common time.' };
const GARNETT_TIME = L('PD-1c-pickett-garnett-02', 'OR27-2-R441', '385', '12 m. we were ordered to take position behind the crest of the hill', 'Maj. Peyton (Garnett\u2019s brigade): ordered at noon to take position behind the crest of the hill on which the artillery stood (documented, own report).');
const SEMINARY = L('POS-E-CS-1C-PICKETT-003', 'BL3-S034', '342~343', 'When I took Pickett to the crest of Seminary Ridge and explained where his', 'Longstreet, 1896: took Pickett to the crest of Seminary Ridge; the column of about 4,900 men stood there about 1 o\u2019clock (inferred; the page is interpolated).');
const REACHED = L('PD-1c-pickett-armistead-02', 'OR27-1-R104', '428', 'over the fence with probably over 100 of his command and with several battle-flags', 'Brig. Gen. Webb (Union): Armistead came over the fence in front of Webb\u2019s brigade with over 100 men and several battle-flags (documented: the brigade reached the Union line).');
const HALL = L('PD-1c-pickett-garnett-05', 'OR27-1-R109', '440', 'Generals Garnett and Armistead were picked up near this point', 'Col. Hall (Union): Garnett and Armistead were picked up near the position of Hall\u2019s right (documented: the brigades\u2019 end at the Union line).');
const KEMPER_REL = L('PD-1c-pickett-kemper-01', 'OR27-2-R441', '386', 'General Kemper being some 50 or GO yards behind and to the right, and', 'Maj. Peyton: Kemper some 50 or 60 yards behind and to the right of Garnett (the record\u2019s OCR reads "GO" for 60; carried as printed).');
const ARMISTEAD_REL = L('PD-1c-pickett-armistead-01', 'OR27-2-R441', '386', 'this moment. General Kemper came up on the I\'ight and General Armistead in rear', 'Maj. Peyton: Kemper came up on the right and Armistead in rear (the record\u2019s OCR reads "I\'ight" for "right").');

const LINES = L('PD-1c-pickett-06', 'OR27-2-R430', '360', 'advance was made in very handsome style, all the troops keeping their lines accurately', 'Lt. Gen. Longstreet: the advance was made in very handsome style, all the troops keeping their lines accurately (documented: the division advanced in lines; the row T3-101 gives the order of the lines: Kemper right, Garnett left, Armistead behind).');
const WIN_START = { from: '1863-07-03T09:00', to: '1863-07-03T14:30' };      // from the reach of the field (Peyton: about 9 a.m.) to the latest step-off of the register (14:30, Peyton)
const WIN_CHARGE = { from: '1863-07-03T14:00', to: '1863-07-03T17:00' };      // the earliest step-off of the register (14:00) to the repulse "before 5" of the line reports (C-030 resolution)
const CHARGE_T = '1863-07-03T15:15', STEP_OFF = '1863-07-03T15:00';
const stops = [];
const brig = (key, unit, t0, startBasis, whoNote, endExtra, echelon = null) => {
  stops.push({ id: `RC-${key}-1`, units: [unit], place: name(`RP-${key}-START`), t: t0, t_basis: 'reconstructed', window: WIN_START, mode: 'arrive', abreast: true, formation: 'line', face_to: name(`RP-${key}-END`), tier: 'plausible-procedural',
    basis: [...startBasis, LINES, B(P.find(p => p[0] === `RP-${key}-START`)[2], 'Bachelder 1876, sheet 3: the first line of the brigade on Seminary Ridge (label read by eye in the ink layer; the place is documented for the day, the hour is not printed).')],
    note: `${whoNote} The brigade stands at its first line on Seminary Ridge from this hour, its five regiments abreast and deployed into line (two ranks), facing the line it will advance to (the row T3-101: Kemper right, Garnett left, Armistead behind; the label\u2019s own place, \u00b1${places.find(p => p.id === `RP-${key}-START`).sigma_m} m; the slot of each regiment inside it, and the hour inside the window, are the builder\u2019s). Before it the brigade marches from the road of its approach (a modelled road, EG-0070) and waits there: no report prints its place before this one.` });
  stops.push({ id: `RC-${key}-2`, units: [unit], place: name(`RP-${key}-END`), t: CHARGE_T, depart: STEP_OFF, step_off: true, conflict: 'C-030', via: [name(`RP-${key}-ARROW`)], t_basis: 'reconstructed', window: WIN_CHARGE, mode: 'arrive', tier: 'plausible-procedural', ...(echelon ? { echelon_back_m: echelon.back_m, echelon_basis: echelon.basis } : {}),
    basis: [...endExtra, C030, B(P.find(p => p[0] === `RP-${key}-END`)[2], 'Bachelder 1876, sheet 3: the brigade\u2019s line at the Union position (a row of short solid blocks under the brigade\u2019s name; its line state is not one of the four of the legend, so no state is claimed).'), B(P.find(p => p[0] === `RP-${key}-ARROW`)[2], 'Bachelder 1876, sheet 3: the dashed arrow of the brigade, labelled with its name, runs from the first line toward the Union line (an arrow, not a position: used as a waypoint of the march).')],
    note: `The step-off. The brigade leaves its first line at the step-off clock of the scenario (15:00 by default; the register's other readings stay selectable) and marches at common time, by the waypoint of the sheet's arrow, to the line the sheet prints at the Union position. The march ends where it ends (about a quarter of an hour at common time); no halt, fence, loss or check is drawn that no report times. The place at the end is documented for the day (the label), the order of the three labels is the order of the arrow and of the reports, and the hour is the reconstruction's.${echelon ? ` The line stands ${echelon.back_m} m behind the label\u2019s own place along its heading (the label is \u00b1${places.find(p => p.id === `RP-${key}-END`).sigma_m} m, so the line is inside it; Round 13, DEC-CIN13-1): ${echelon.why}` : ''}` });
};
brig('GARNETT', 'cs-1c-pickett-garnett', '1863-07-03T12:00', [GARNETT_TIME], 'Documented: at 12 m. the brigade was ordered to take position behind the crest of the hill (its own report).', [HALL, L('PD-1c-pickett-garnett-04', 'OR27-2-R441', '386', 'At 2.30 p. m. , the artillery fire having to some extent abated', 'Maj. Peyton: at 2.30 p. m., the artillery fire having to some extent abated, the order to advance was given at the crest from which the brigade started (800 to 1,000 yards from the enemy\u2019s line).')]);
brig('KEMPER', 'cs-1c-pickett-kemper', '1863-07-03T13:00', [SEMINARY, KEMPER_REL], 'Inferred: the division stood at the crest of Seminary Ridge about 1 o\u2019clock (Longstreet); Kemper stood behind and to the right of Garnett.', [KEMPER_REL], { back_m: 54.9, basis: [KEMPER_REL], why: 'Peyton puts Kemper "some 50 or 60 yards" behind Garnett (taken at 60 yards, 54.9 m, the upper figure: the most the label\u2019s uncertainty allows); the lines reach the wall together and merge there, which is not drawn.' });
brig('ARMISTEAD', 'cs-1c-pickett-armistead', '1863-07-03T13:00', [SEMINARY, ARMISTEAD_REL], 'Inferred: the division stood at the crest of Seminary Ridge about 1 o\u2019clock (Longstreet); Armistead stood in rear of Garnett.', [REACHED, ARMISTEAD_REL], { back_m: 66, basis: [ARMISTEAD_REL, KEMPER_REL], why: 'Peyton puts Armistead "in rear" (no distance); the plan\u2019s row T3-101 (a lead, unverified) says a few yards behind, so 11 m (12 yards) behind Kemper\u2019s line, 66 m behind the label, the most that 90 percent of the label\u2019s uncertainty allows; the distance behind Kemper is a gap (EG-0071).' });

// the modelled roads of the reconstructed units: the sibling rule of DEC-015 (tools/sibling-rule.mjs) run on the layer built with the stops above, its record for Pickett's division split at the brigades (the unit each stop is attached to)
async function approachFor(stopsDoc) {
  const { loadRawFromDisk } = await import('./history-report.mjs'), { buildSibling } = await import('./build-sibling-approach.mjs');
  const raw = { ...loadRawFromDisk({ reconstructions: false }), reconstructions: stopsDoc }, r = buildSibling({ raw }); if (r.errors.length) throw new Error(r.errors.join('; '));
  const units = new Set(stopsDoc.positions.flatMap(e => e.units)), recs = r.doc.approach.filter(a => a.leaves.some(l => [...units].some(u => l.startsWith(u + '-'))));
  if (recs.length !== 1) throw new Error(`expected one sibling record over the reconstructed units, found ${recs.length}`);
  const rec = recs[0], first = 1 + Math.max(...JSON.parse(fs.readFileSync(path.join(BT, 'app/data/sibling-approach.json'), 'utf8')).approach.map(a => +/\d+/.exec(a.id)[0])), out = [];
  [...units].forEach((u, i) => { const leaves = rec.leaves.filter(l => l.startsWith(u + '-')); out.push({ ...rec, id: `AP-${first + i}`, unit: u, leaves, added_in: 'round 12', note: `${u} has no road of approach on its line of command. Every documented formation of ${rec.formation} (${rec.siblings.length}) names ${rec.road}; no report on the line of command names another road, one the repository cannot place, or one outside the loaded ground. The road is MODELLED from the siblings, not printed for this unit, and the unit stands at reconstructed places (EG-0071).` }); });
  return out;
}
export async function build() {
  const doc = buildStops(); doc.approach = await approachFor(doc); return doc;
}
function buildStops() {
  return {
    version: 1, built_by: 'tools/build-reconstructions.mjs', decision: 'DEC-CIN12-1', register: 'EG-0071', tier: 'plausible-procedural',
    note: 'RECONSTRUCTED stops (round 12): the three brigades of Pickett\u2019s division on 3 July (15 regiments), which the layer left undrawn because their sheet has two position labels each and an arrow (the order of the labels is not given by their line states). Each stop stands on a label of Bachelder\u2019s third sheet whose coordinates and sigma are the claim\u2019s own, at an hour that a report bounds; the order (first line, arrow, line at the Union position) is that of the arrow and of the reports. Plausible-procedural: the slot of each regiment inside its place, the march between the places and the hours inside the windows. Marked on every card (EG-0071). The loader (src/history/placement.mjs, validateRecon) checks every place against the claim and every stop against its window; tests/cinema12-reconstruction.test.mjs finds each phrase again in the position ledgers.',
    rule: [
      '1. A unit is reconstructed only where its own line of command holds sheet labels (position claims, tier documented, verified) for the day and the day-position rule leaves them unordered; no label of another unit is borrowed.',
      '2. A place is a label\u2019s own coordinates and sigma; an arrow label is a waypoint, never a place to stand.',
      '3. A time is inside a window that reports bound; where the reports disagree the stop names the conflict of the register and the chosen clock sets it (a step-off stop leaves at that clock and marches at common time).',
      '4. Tier plausible-procedural, marked on the card; the evidence-gap entry is EG-0071; the decision DEC-CIN12-1 (reversible: delete the file, the layer is as it was).'],
    places, positions: stops,
  };
}
const text = d => JSON.stringify(d, null, 1) + '\n';
if (process.argv[1] && import.meta.url.endsWith(path.basename(process.argv[1]))) {
  const doc = await build();
  if (process.argv.includes('--check')) { const cur = fs.existsSync(OUT) ? fs.readFileSync(OUT, 'utf8') : ''; if (cur !== text(doc)) { console.error('app/data/reconstructions.json is stale: run node docs/battle-theatre/app/tools/build-reconstructions.mjs'); process.exit(1); } console.log('app/data/reconstructions.json is current'); }
  else { fs.writeFileSync(OUT, text(doc)); console.log('app/data/reconstructions.json written:', doc.places.length, 'places,', doc.positions.length, 'stops'); }
}
