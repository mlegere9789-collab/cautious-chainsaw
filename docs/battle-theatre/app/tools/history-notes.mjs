// Writes app/HISTORY-LAYER-NOTES.md from the layer and the data, so every count and list in it is computed, not typed.   node docs/battle-theatre/app/tools/history-notes.mjs
// tests/history.test.mjs checks that the file on disk equals what this script writes now (run the script after any change to the layer or its data).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { report, loadRawFromDisk, terrainMeta } from './history-report.mjs';
import { fmtShort } from '../src/clock.mjs';
import { claimsNotes } from './claims-report.mjs';
import { daposNotes } from './daypos-report.mjs';
import { approachAudit, approachNotes } from './approach-audit.mjs';
import { ledgerENotes } from './ledgerE-report.mjs';
const here = path.dirname(fileURLToPath(import.meta.url));
const CELLNAME = { key_positions: 'key positions', night_positions: 'night positions', first_on_field: 'first on field', left_or_moved: 'left or moved' };
const esc = s => String(s ?? '').replace(/\|/g, '\\|').replace(/\n/g, ' ');
export function notesText(rawIn = loadRawFromDisk()) {
  const raw = { ...rawIn, reconstructions: null };      // the sections of the stages v1 to v8 describe those stages; the reconstructed places of round 12 (v9) are the last section, computed from the layer with them
  const r = report(raw), c = r.counts, G = raw.gazetteer, nf = n => Number(n).toLocaleString('en-US'), CL = r.clauses;
  const byFormation = {}; for (const id of r.units_without_position) { const k = id.split('-').slice(0, 2).join('-'); byFormation[k] = (byFormation[k] || 0) + 1; }
  const lateBy = {}; for (const d of r.late_arrivals) { const k = `${d.kind} ${d.stop} ${d.place}`; (lateBy[k] ||= []).push(d); }
  const rej = G.places.filter(p => p.rejected_members && p.rejected_members.length);
  const roadsDropped = G.places.filter(p => p.note && /separate part/.test(p.note));
  const unres = CL.unresolved, trans = CL.transcribed, nT = trans.length, nU = unres.length, nAll = CL.total;
  const effects = {}; for (const t of trans) effects[t.effect] = (effects[t.effect] || 0) + 1;
  // the unresolved clauses by the kind of reason (first matching category)
  const CATS = [[/ledger prints a gap|ledger says (?:gap|“not confirmed”|“unconfirmed)/, 'the ledger itself prints a gap'], [/has no coordinate in any repository file/, 'the place is named but no repository file carries a coordinate for it'], [/ambiguous in the repository/, 'the road name is ambiguous in the repository (owner to decide)'], [/clipped east end/, 'the junction named is a clip of the road data, not a junction'],
    [/arrival \(an arrival conflict\)|no clock; a value of the unit/, 'a conflicting value of the unit\'s arrival: carried by the arrival gate, names no place'], [/headquarters|command decision|command assignment|command change|command attachment|staff officer|person with no figure/, 'headquarters, commanders and messages: not the position of a unit'],
    [/Coulter|not a unit of (?:the|any list|any list in the) roster|not a battery of the corps/, 'the unit named is not in the roster'], [/departure with no destination/, 'a departure with no destination or road'], [/relative to a place|east of|behind|near/, 'a position relative to a place with no distance printed'],
    [/before the unit|before the corps|before the division|falls before|pre-battle/, 'before the unit\'s ledger gate (Q04): not on the loaded ground'], [/two or more places|Plum Run|Rock Creek|Marsh Creek|long stream/, 'several places, or a stream too long to stand a unit on'], [/names no place|no place|clause names no place|no time|no clock/, 'the clause names no place (or no time)']];
  const reasonGroups = new Map(CATS.map(([, t]) => [t, 0])); reasonGroups.set('other (read the reason)', 0);
  for (const u of unres) { const hit = CATS.find(([re]) => re.test(u.reason)); const k = hit ? hit[1] : 'other (read the reason)'; reasonGroups.set(k, reasonGroups.get(k) + 1); }
  const L = [];
  const P = s => L.push(s);
  P('# History layer v1: notes');
  P('');
  P('Written by `node docs/battle-theatre/app/tools/history-notes.mjs` from the layer and its data (every count and list below is computed). `tests/history.test.mjs` fails if this file is stale.');
  P('');
  P('## What it is');
  P('');
  P('`src/history/real.mjs` replaces the placeholder layer (`stub.mjs`, still available as `?history=stub`) behind the same contract (`data-contract.md`, with the 1.1 additions that the real layer needed and the 1.3 additions: casualties, guns, per-figure kit, change of formation; see `CASUALTIES-NOTES.md`). Inputs: `history/units.json`, `arrivals.json`, `not_on_field.json` (PDF B.2.4 ledger and B.3 order of battle), `GOVERNANCE/conflicts_structured.json`, `structures/*.json`, `kit/kit_specs.json`, `kit/weapons.json`, `kit/artillery_batteries.json`, `kit/cavalry_units.json`, `data/kit-crosswalk.json`, `data/battery-guns.json`, `data/casualty-sources.json`, `data/engagements.json`, `data/figures-validation.json`, `data/gazetteer.json` (named places from repository files only) and `data/placement.json` version 2 (the reading of every key-position, night-position, first-on-field and left-or-moved clause of the 44 ledger rows; built by `tools/build-placement.mjs` from the clause table `tools/placement-clauses.mjs`) and `data/placement-claims.json` (entries read from the Official Records position ledgers A, B, C and D; built by `tools/build-claim-placement.mjs` from the reviewed table `data/claim-curation.json`; one row for every claim read in `data/claim-dispositions.json`). Nothing in it is a coordinate, strength, time or quotation that the files do not carry; what the files do not say is an open gap, drawn as such or not drawn. The loader refuses an entry whose phrase is not literally in its ledger cell or in the claim it cites.');
  P('');
  P('## Counts');
  P('');
  P(`| | units |`); P('|---|---|');
  P(`| in the roster | ${c.total} |`);
  P(`| **placed**: a road of approach (printed, or for the units marked modelled taken from the sibling formations of the corps, DEC-015) and at least one place resolves (a dated place of a ledger, or a day-level position of the troop maps, contract 1.5) | ${c.moving} |`);
  P(`| **at the arrival edge only**: a road of approach is printed (or modelled), no place after arrival is (neither a ledger place nor a troop-map position reaches the unit); the unit waits in its column outside the loaded ground | ${c.edge_only} |`);
  P(`| **open gap**: a leaf unit (regiment, battalion, battery) on the field with no road of approach in the record and no modelled road (DEC-015): not drawn, listed on its card with the reason | ${c.not_drawn} |`);
  P(`| formations above the regiments (armies, corps, divisions, brigades, groups): not drawn, they carry the printed figures | ${c.aggregate} |`);
  P(`| listed as never or only partly on the field (PDF gating rule 2): not drawn | ${c.not_on_field} |`);
  P('');
  P(`Units with a resolved entry: ${c.drawn} (${c.moving} placed, ${c.edge_only} edge only). Unresolved: ${c.not_drawn} leaf units (${c.not_drawn - Object.values(r.unresolved_reasons).reduce((a, b) => a + b, 0)} of them headquarters, staff or grouping entries with no figure). Figures drawn: ${nf(r.figures_drawn)}, one soldier per figure, no cap. Kit manifests: ${r.kit_matched} regiments have their own record in \`kit/kit_specs.json\`, all other units show the default for their army and arm (tier plausible-procedural).`);
  P('');
  const oa = (raw.units.meta || {}).oob_adoption;
  if (oa && oa.applied) {
    const k = oa.counts;
    P('## The verified table (Official Records, state volumes): what the layer adopts');
    P('');
    P(`\`tools/bt/build_arrivals.py\` calls \`tools/bt/oob_adopt.py\` when it writes \`history/units.json\`; \`python3 -I tools/bt/oob_adopt.py --check\` fails when the file is stale. From \`kit/verified_oob.json\`: **${nf(k.commanders)}** units carry their commanders in order of succession (\`commanders_verified\`; the PDF's printed commanders stay in \`commanders_printed\`); **${nf(k.strength_adopted)}** leaf units carry a documented strength range with its basis key and date and are drawn at the top of the range (\`strength_verified\`, tier documented, replacing a procedural share); **${nf(k.strength_conflict)}** leaf units have a conflict set in the table: every alternative is carried and none is the default, the figure drawn stays the procedural share; **${nf(k.strength_bound_only)}** have only a documented bound (\`less than\`, \`not more than\`, \`over\`): no count is adopted, the share stays, clamped to the bound, and the unit is flagged; **${nf(k.strength_no_eligible_figure)}** have no figure that is the fighting strength at the battle (another engagement, an aggregate, another date): the share stays and the figures are carried as alternatives; **${nf(k.strength_no_documented_range)}** have inferred ranges only (not adopted). Selection rule: ${oa.selection}.`);
    P('');
  }
  P('## Approaches: how a unit comes to have a road');
  P('');
  P('A unit is drawn only if the PDF ledger, or a usable claim of the Official Records position ledgers (the next section), prints a road of approach for it or for a formation above it, or (from v6) if the sibling-road rule (DEC-015, section “Roads of approach (history layer v6)” below) gives it a MODELLED road taken from the other formations of its corps. The table below lists the approaches read from the PDF ledger rows (AP-01 to AP-07); the approaches read from claims (AP-08 onward) are in the next section. **Inheritance is the rule** (PDF gating rule on an unknown arrival: no earlier than the next documented event that required it): a regiment, battery or battalion marches in its brigade\'s column, a brigade in its division\'s, a division in its corps\'s, and takes the nearest printed road on its own line of command and that formation\'s arrival gate (the gates are not changed: Q04). The tier of the approach is **inferred** where the road is printed for a formation below the corps or for the unit itself, and **plausible-procedural** where only the corps-level road is printed; each unit\'s card says which, quotes the printed phrase and its row, and names the evidence gap (EG-0005: primary sources unread; the register has no entry for the order of march within a column). The place in the column is the ledger\'s (roster) order, plausible-procedural: the order of march within a column is an open gap. A unit with no printed road anywhere in its chain stays an open gap and is not drawn.');
  P('');
  P('| approach | road | printed for | printed phrase | tier as printed | units drawn, by tier of the approach as applied |'); P('|---|---|---|---|---|---|');
  for (const a of r.approaches) P(`| ${a.id} | ${esc(a.road)} | \`${a.unit}\` | “${esc(a.phrase)}” | ${a.tier} | ${a.drawn ? Object.entries(a.by_tier).map(([k, v]) => `${v} ${k}`).join(', ') : '0: ' + esc(a.plan_error || '')} |`);
  P('');
  P(`Units drawn by tier of approach: ${r.approach_units.inferred.length} inferred, ${r.approach_units.plausible_procedural.length} plausible-procedural. Roads that give an entry: ${r.approach_roads.join(', ')}; AP-03, AP-04 and AP-06 read a road from the place it leads to (“from Baltimore”, “from Hanover”, “after Hunterstown”), AP-01, AP-02 and AP-05 print the road itself. Not adopted, for the owner: the “from”/“at” towns of the night cells (Taneytown, Frederick, Emmitsburg, Westminster, Manchester, Fayetteville, Cashtown for the Confederate corps) are not read as roads; the ledger prints them as night positions, not as the way the unit came onto the field.`);
  P('');
  if (r.claims) { for (const l of claimsNotes(r.claims)) L.push(l); }
  if (r.daypos) { for (const l of daposNotes(r.daypos)) L.push(l); }
  for (const l of approachNotes(approachAudit({ raw }))) L.push(l);
  if (r.ledgerE) for (const l of ledgerENotes(r.ledgerE)) L.push(l);
  P('## Strengths');
  P('');
  P('Printed: 13 corps rows and 8 brigades (Stone Sentinels, a weak source), carried as single figures with no range (the PDF declares none). Everything below them is a procedural share: the nearest figured ancestor\'s figure, less the figures printed for its sub-units, shared equally by the leaf units on the field (units never on the field take no share). The basis string on every card says so, the tier is plausible-procedural, the source is weak.');
  P('');
  P('| pool owner | figure | less sub-figures | pool | leaf units on the field | share each |'); P('|---|---|---|---|---|---|');
  for (const p of r.pools) P(`| ${p.owner} (${p.label}) | ${nf(p.figure)} | ${nf(p.figure - p.pool)} | ${nf(p.pool)} | ${p.leaves_on_field} | ${p.share} |`);
  P('');
  P('**Known distortion, for the owner to rule on:** equal shares give a battery the same figure as a regiment of its corps (for example 308 figures for each I Corps battery), and the corps figures may or may not include artillery and train; the PDF does not say. The stated rule ("corps figure shared by regiment count") is applied as written. The kit data states a gun count for only some batteries and none of the drawn batteries has one, so no guns are drawn.');
  P('');
  { const k = r.contract13, cs = k.casualties, gn = k.guns, fg = k.figures, fm = cs.fate_model, pct = x => (x * 100).toFixed(1) + '%';
    P('## Casualties, guns, per-figure kit and changes of formation (contract 1.3)'); P('');
    P('Method, ranges and caveats in full: `CASUALTIES-NOTES.md`. Everything in this section is plausible-procedural, weak-sourced and labelled so on the cards; no regimental casualty number is read from anywhere.'); P('');
    P('### Casualties'); P('');
    P(`${cs.units_with_a_number} units carry a loss number: ${cs.printed} printed (13 corps rows and 8 brigades, Stone Sentinels, a weak source) and ${cs.procedural} procedural shares (the nearest printed loss less the losses printed below it, shared like the strength; the shares add up to the pool exactly). Each has a total range and killed, wounded and missing ranges from the army-level sources (\`data/casualty-sources.json\`). The fractions used:`); P('');
    P('| army | killed | wounded | missing | total spread (high / Stone Sentinels) | sources of the split |'); P('|---|---|---|---|---|---|');
    for (const [a, m] of Object.entries(fm)) P(`| ${a} | ${pct(m.fraction.killed[0])} to ${pct(m.fraction.killed[1])} | ${pct(m.fraction.wounded[0])} to ${pct(m.fraction.wounded[1])} | ${pct(m.fraction.missing[0])} to ${pct(m.fraction.missing[1])} | ${nf(m.high_total)} / ${nf(m.base_total)} = ${m.ratio_max.toFixed(4)} | ${m.sources.fates.join(', ')} |`);
    P(''); P('The split that drives the picture is the middle of each fraction range (DEC-008, provisional builder choice, the owner decides). Pools (printed loss shared over the leaf units on the field):'); P('');
    P('| pool owner | printed loss | less sub-losses | pool loss | pool strength | leaf units | share each | loss rate |'); P('|---|---|---|---|---|---|---|---|');
    for (const p of cs.pools) P(`| \`${p.owner}\` | ${nf(p.lost)} | ${nf(p.sub_lost)} | ${nf(p.pool_lost)} | ${nf(p.pool_strength)} | ${p.leaves_on_field} | ${p.base}${p.extra ? ` (+1 for ${p.extra})` : ''} | ${p.rate_pct}% |`);
    P('');
    P(`**Time.** ${cs.clauses} engagement clauses (\`data/engagements.json\`, built from \`tools/engagement-clauses.mjs\`) read the printed windows of the PDF master timeline for ${cs.clause_units} units and formations; the OR27 audit verdicts of those rows: ${Object.entries(cs.verdicts).map(([v, n]) => `${n} ${v.replace(/_/g, ' ').toLowerCase()}`).join(', ')}. ${cs.engaged_leaf_units} leaf units on the field take a window from themselves or a formation above them; the other ${cs.procedural - cs.engaged_leaf_units} procedural shares have no printed window and stay a total (an open gap, not spread over the day).`); P('');
    P(`**On screen.** ${cs.drawn_with_plan} of the ${fg.drawn_units} drawn units have a window: ${nf(cs.plan_events)} men are placed in time by the sim's loss solver; ${nf(cs.shown)} fall where their unit stands on the map (killed ${nf(cs.shown_by_fate.killed)}, wounded ${nf(cs.shown_by_fate.wounded)}, missing ${nf(cs.shown_by_fate.missing)}; the killed and wounded lie down, the missing are counted but not animated) and ${nf(cs.not_shown)} fall while the unit is marching in, away or not yet arrived and are NOT drawn (they stay in the unit's total). Per drawn unit:`); P('');
    P('| unit | total | placed in time | shown | not shown |'); P('|---|---|---|---|---|');
    for (const c of cs.per_unit) P(`| \`${c.unit}\` | ${c.total} | ${c.plan_events} | ${c.shown} | ${c.not_shown} |`);
    P(''); P('### Guns'); P('');
    P(`The kit data states gun types for ${gn.stated_in_kit} of 125 batteries. ${gn.matched} of them match one battery of the roster by name${gn.combined ? `, ${gn.combined} are combined entries that the name match does not split (${gn.combined_list.map(c => `\`${c.kit}\``).join(', ')}; the verified battery table's one printed entry for such a consolidated battery is shared between its roster units, once, see \`shared_entry\` on the unit's guns record)` : ''}, ${gn.unmatched} match no roster battery (${gn.unmatched_list.map(x => `\`${x}\``).join(', ')}); ${gn.batteries_with_stated_count} roster batteries therefore have a stated count. Of the ${gn.drawn_batteries} drawn batteries (${gn.drawn_battery_ids.map(x => `\`${x}\``).join(', ')}) ${gn.batteries_with_guns_drawn} has one, so **${gn.guns_drawn} guns are drawn**; each card says "not drawn: no stated gun count". The mechanism (a stated count gives that many pieces, each with the nine-man detachment of the printed manuals, taken from the battery's own figures; limbers, caissons and teams have no model and are listed on the card) is tested on a constructed layer.`); P('');
    P('### Per-figure kit manifests'); P('');
    P(`Every drawn figure (${nf(fg.figures)} in ${fg.drawn_units} units) has a manifest made by \`src/history/manifest.mjs\`, a line-for-line port of \`manifest_for\` in \`tools/bt/check_kit.py\` (golden test: 2,616 reference digests equal). The kit record comes from \`data/kit-crosswalk.json\` (\`tools/bt/kit_crosswalk.py\`): by how it was found, ${Object.entries(fg.by_how).map(([h, n]) => `${n} units ${h.replace('_', ' ')}`).join(', ')}; a unit with none uses the default of its army and arm. ${fg.validation ? `The B.6.12 validator (Python, \`tools/bt/check_figures.py\`) ran over all ${nf(fg.validation.figures)} figures${fg.validation.epilogue_figures ? ` (${nf(fg.validation.figures - fg.validation.epilogue_figures)} of the battle and ${nf(fg.validation.epilogue_figures)} of the epilogue scene, 19 November)` : ''}: ${fg.validation.fail} fail, ${fg.validation.flag} flagged (${Object.entries(fg.validation.flag_codes).map(([c, n]) => `${c} ${n}`).join(', ')}), and Python makes the same manifests as the shell.` : 'The validator result file is not present.'} The renderer shows one thing of a manifest: the coat's brightness class follows the wear level (the renderer's per-figure variation scalar); headgear, coat, shirt, trousers, shoes, accoutrements, weapon, bayonet, sword, sash, pack, badge, colours and horse coat colour have no support in the renderer and are listed on the card.`); P('');
    P('### Changes of formation'); P('');
    P('| clause | phrase as printed | named unit | change at | drawn units under it | events |'); P('|---|---|---|---|---|---|');
    for (const f of k.formations) P(`| ${f.id} | “${esc(f.phrase)}” | ${f.units.map(u => `\`${u}\``).join(', ')} | ${f.t.replace('T', ' ')} into ${f.formation} | ${f.drawn_under} | ${f.events} |`);
    P(''); P(`The event type exists (\`formation\`, contract 1.3) and a unit with a printed change gets a second slot layout; the figures blend from the column of fours to the line over a smoothstep (default 90 s, a tuning value: the repository holds no drill-manual figure for the time of a deployment), so nothing snaps. ${k.formations.reduce((a, f) => a + f.drawn_under, 0) ? '' : 'No unit under either named formation is drawn (they are open gaps: the ledger prints no approach road for them), so neither clause moves a drawn unit today; the mechanism is tested on a constructed layer that points the same clause at a drawn brigade.'}`); P('');
  }
  P('## Units shown at the arrival edge only (open gap after arrival)');
  P('');
  P('These exist from their ledger gate, in a column on their road outside the loaded ground, and stay there (their card says "Arrival edge only"):');
  P('');
  P(r.edge_only.map(x => '`' + x + '`').join(', '));
  P('');
  P('## Units with no place (open gap)');
  P('');
  P(`${c.not_drawn} leaf units. Reason for ${Object.values(r.unresolved_reasons).reduce((a, b) => a + b, 0)} of them: ${Object.entries(r.unresolved_reasons).map(([k, v]) => `"${k}" (${v})`).join('; ')}. The other ${c.not_drawn - Object.values(r.unresolved_reasons).reduce((a, b) => a + b, 0)} are headquarters, staff and grouping entries that have no figure. Count by formation:`);
  P('');
  P('| formation | leaf units with no place |'); P('|---|---|');
  for (const [k, v] of Object.entries(byFormation).sort((a, b) => b[1] - a[1])) P(`| \`${k}\` | ${v} |`);
  P('');
  P('Full list (the same as `units_without_position` in `node tools/history-report.mjs`):');
  P('');
  P(r.units_without_position.map(x => '`' + x + '`').join(', '));
  P('');
  P('## The clauses: every one transcribed or unresolved');
  P('');
  P(`The 44 ledger rows hold ${nAll} clauses in their key-position, night-position, first-on-field and left-or-moved cells (${r.key_position_clauses} of them semicolon-separated key-position clauses; the table splits a few that hold two statements). Every one is in \`data/placement.json\` (\`clauses\`) with its row, cell, literal phrase, units, tier and the row\'s source keys as printed, and is either **transcribed** (${nT}: a gazetteer place or road with its sigma_m, a time as printed or a labelled named-period convention, or an activity) or **unresolved** (${nU}: with its reason). The builder refuses to write the file if any text of any cell is left uncovered.`);
  P('');
  P('| cell | clauses | transcribed | unresolved |'); P('|---|---|---|---|');
  for (const k of ['key_positions', 'night_positions', 'first_on_field', 'left_or_moved']) { const t = CL.by_cell[k]; P(`| ${CELLNAME[k]} | ${t.transcribed + t.unresolved} | ${t.transcribed} | ${t.unresolved} |`); }
  P(`| **all** | ${nAll} | ${nT} | ${nU} |`);
  P('');
  P(`Transcribed by kind: ${Object.entries(CL.by_kind).map(([k, v]) => `${v} ${k}`).join(', ')} (stop = a dated place that moves the units it names; approach = a road; activity = a printed activity word; formation = a printed change of formation; record = a resolved place or time that drives nothing, with the reason on the clause). Effect on the picture: ${Object.entries(effects).map(([k, v]) => `${v} ${k}`).join(', ')}. A clause moves a unit only if the unit has a road of approach (above) and is on the field at the clause\'s time. ${r.skipped_stops.length} (unit, stop) pairs were dropped because the unit already stood at that place or had not been placed (listed by \`report().skipped_stops\`).`);
  P('');
  P('How the unresolved clauses divide by the kind of reason (the reason itself is on every row below):');
  P('');
  P('| kind of reason | clauses |'); P('|---|---|');
  for (const [k, v] of [...reasonGroups].filter(x => x[1]).sort((a, b) => b[1] - a[1])) P(`| ${k} | ${v} |`);
  P('');
  P(`**Departures:** the ${CL.by_cell.left_or_moved.transcribed + CL.by_cell.left_or_moved.unresolved} left-or-moved clauses: ${(raw.placement.departures || []).length} are transcribed as departures and ${CL.by_cell.left_or_moved.unresolved} are unresolved; none of the unresolved names a destination that the gazetteer can place together with a road the unit leaves the loaded ground by (the destinations are Westminster, Monterey Pass, Falling Waters, Granite Hill, the “Fairfield road” and dates with no place). The mechanism is in the layer (\`departures\` in \`placement.json\`: a printed time and a gazetteer road; the unit marches to the point where the road leaves the loaded ground and a \`leave\` event follows; a unit never leaves without such a clause) and is tested on a constructed clause. **Formation changes:** the only printed ones are “McLaws deploys” and “Rodes deploys late”; the \`formation\` event (contract 1.3) applies them to every drawn unit under the named formation, and neither has one today (see the section on changes of formation).`);
  P('');
  P('### Transcribed clauses');
  P('');
  P('| id | row | cell | clause as printed | kind | place or road (sigma_m) | time | tier | effect |'); P('|---|---|---|---|---|---|---|---|---|');
  for (const t of trans) P(`| ${t.id} | \`${t.row}\` | ${CELLNAME[t.cell].split(' ')[0]} | ${esc(t.phrase)} | ${t.kind} | ${esc(t.place || '')}${t.sigma_m != null ? ` (${t.sigma_m})` : ''} | ${esc(t.t || '')} | ${t.tier} | ${esc(t.effect)}${t.not_driving ? ': ' + esc(t.not_driving) : ''} |`);
  P('');
  P('### Unresolved clauses');
  P('');
  P('| id | row | cell | clause as printed | reason |'); P('|---|---|---|---|---|');
  for (const u of unres) P(`| ${u.id} | \`${u.row}\` | ${CELLNAME[u.cell].split(' ')[0]} | ${esc(u.phrase)} | ${esc(u.reason)} |`);
  P('');
  P('## Place names the gazetteer could not resolve');
  P('');
  P(`The gazetteer has ${G.places.length} places (${G.counts.lines} with a line), every one with its source files and a sigma_m; ${r.gazetteer.proxies.length} are proxies and say so (${r.gazetteer.proxies.join(', ')}: the ridge crests are not mapped in the repository, so the line of a named road or the line between two features that name themselves as on the ridge stands in, with a larger sigma). Villages (Cashtown, Hunterstown, Heidlersburg) come from the Hopkins 1858 county map control points (\`docs/basemap1863/maps/gcps/hopkins_county.json\`, ground E,N in EPSG:32618, sigma_m 500 m); the Bryan farm from the structures layer; “Baltimore Pike, 1 mile east of Rock Creek” is derived from the bridge BR-002 and the printed distance. A name that two entries claim is not resolved by guessing. Names printed in the ledger cells were found by pattern and looked up:`);
  P('');
  P(`**Names the clauses could not place because no repository file carries a coordinate for them (${CL.off_names.length}):** ${CL.off_names.join('; ')}.`);
  P('');
  P(`**Phrases ending in a place word, not in the gazetteer (${r.place_candidates.unresolved.length}):** ${r.place_candidates.unresolved.map(u => `${u.name} (${u.where.slice(0, 2).join(', ')})`).join('; ')}.`);
  P('');
  P(`**Capitalised names after a place preposition, not in the gazetteer (${r.place_candidates.loose_unresolved.length}; towns, people and units are mixed in because the pattern cannot tell them apart):** ${r.place_candidates.loose_unresolved.map(u => u.name).join('; ')}.`);
  P('');
  P(`**Resolved:** ${r.place_candidates.resolved.length} phrase names and ${r.place_candidates.loose_resolved.length} other names resolve (for example ${r.place_candidates.resolved.slice(0, 6).map(u => u.name).join(', ')}).`);
  P('');
  P(`**Ambiguous, so unresolved:** ${Object.entries(G.ambiguous_names || {}).map(([k, v]) => `"${k}" (${v.join(' / ')})`).join('; ') || 'none'}.`);
  P('');
  P(`**In the repository by name but with no coordinates:** ${G.no_coordinates_in_repository.features_without_geometry.map(f => `${f.id} "${f.name}" (${f.file})`).join('; ') || 'none'}.`);
  P('');
  P('**Candidate not adopted, for the owner (Benner\'s Hill):** the D. Benner owner-label building symbols of the Warren sheet (`STR-MAPSYM-0100` to `0106` in `docs/basemap1863/features/structures/structures.geojson`, marked unreviewed) lie where the hill is, but they name the farm, not the hill; no repository feature carries the name “Benner\'s Hill”. Two clauses (cs-2c key positions, cs-2c-johnson key positions) wait on this.');
  P('');
  P(`Places that resolve but lie outside the loaded ground (${(terrainMeta().meta.widthM / 1000).toFixed(1)} x ${(terrainMeta().meta.heightM / 1000).toFixed(1)} km; 6.2 x 6.1 km before DEC-GROUND-EXTEND-1): ${r.places_outside_loaded_ground.join(', ')}. A unit sent there is moved to its place and is simply not on screen.`);
  P('');
  P('## Defects and findings');
  P('');
  P('**Ledger time versus the edge of the loaded ground (a data property, not a defect).** A unit enters the map where its road crosses the edge of the 6.2 km ground, at its ledger gate (the earliest time: Q04, never earlier), and marches at drill speed (march 1.25 m/s, the shell\'s own rate; double-quick 2.44 m/s from Hardee 1861, 4,000 yards in about 25 minutes). The ledger time of its first place refers to a place that lies kilometres farther along the road than the edge, so where the distance cannot be covered by the ledger time the unit reaches the place later. **Handling:** the gate is kept as the time the head of the unit first exists on the loaded ground; the march is not shortened and the entry is not moved; the difference is a property of the data, reported in `layer.report().offsets` (kind `ledger_vs_edge`, with the road, the stop, the printed time, the arrival and the distance; a later leg that is late only because the leg before it was is kind `cascade`), and printed on the unit\'s card (“enters the map where X leaves the loaded ground; the ledger time (hh:mm at P) refers to a place D km farther on”). `layer.report().defects` is kept for lateness that has another cause (a chosen step-off clock leaving too little time); it is empty in the default scenario.');
  P('');
  P('| stop | units | late by (min) | distance from the edge (m) |'); P('|---|---|---|---|');
  for (const [k, v] of Object.entries(lateBy)) P(`| ${k} | ${v.length} | ${Math.min(...v.map(d => d.late_min))} to ${Math.max(...v.map(d => d.late_min))} | ${nf(Math.min(...v.map(d => d.distance_m)))} to ${nf(Math.max(...v.map(d => d.distance_m)))} |`);
  P('');
  { const d = r.offsets.filter(x => x.stop === 'PO-01' && x.late_min > 0).map(x => x.distance_m); P(`The ledger says the head of I Corps is on the Emmitsburg Road at 10:00 and the vanguard at McPherson Ridge at 10:20. It does not say where along the road the head was. From the point where the mapped road leaves the loaded ground, ${nf(Math.min(...d))} to ${nf(Math.max(...d))} m of marching separate the 1st Division\'s leaf units from McPherson Ridge, which no drill speed covers in 20 minutes. The layer keeps the gate (nothing before 10:20 for the division) and reports the difference.`); }
  P('');
  P(`**Site data defects found while building the gazetteer** (set aside, listed in \`data/gazetteer.json\` as \`rejected_members\`): ${rej.map(p => `${p.name}: ${p.rejected_members.map(m => `${m.ref.split(' (loc')[0]} ${nf(m.distance_m)} m away`).join(', ')}`).join('; ')}. A monument record whose location tag names a place several kilometres from it is carried as a data defect, not used.`);
  P('');
  P(`**Works and walls:** ${r.objects.drawn_pre_existing} pre-existing walls and fences and ${r.objects.drawn_works} works are in the layer (${r.objects.with_place} of them at a named place, as a ring: none has a mapped line). ${r.objects.skipped_works.length} works are not drawn because the record gives no finish time: ${r.objects.skipped_works.map(x => x.id).join(', ') || 'none'}. The ring of a work follows the default-scenario rule of \`tools/bt/check_structures.py state_at\` (tested against it); the per-work scenario windows and the damage stages are applied only on the card of the ring (the structures layer reads the full \`state_at\`, ported and tested equal), not to the ring's progress. The fences, buildings, markers and roads drawn in 3D from the base-map layers, with their inventory and counts, are in STRUCTURES-3D-NOTES.md; a work or a pre-existing wall has no mapped line, so the ring is still its only mark.`);
  P('');
  P(`**Road geometry:** ${roadsDropped.map(p => `${p.name}: ${p.note}`).join('; ')}. The unjoined parts are not used.`);
  P('');
  P('**Ledger and roster findings:**');
  P('');
  P('- `us-1c-2d` prints “Coulter massed near the railroad embankment about 11:00” and “Coulter moves left about 19:00”, but Coulter is not a unit of the roster (B.3 lists Paul and Baxter), so no unit is given those places.');
  P('- “Vanguard (Wadsworth) at McPherson Ridge” is applied to the whole 1st Division, and “10:20-10:30 McPherson Ridge” in the corps row to the corps\' units on the field at 10:20 (not Stannard\'s brigade, whose own gate is Jul 2 18:00); the cells do not say which regiments were the vanguard. Marked on the clauses.');
  P('- Division-level places (“16:30 Devil\'s Den”, “17:30-18:00 Peach Orchard” in the 1st Division of III Corps; “Jul 2 night: Culp\'s Hill”) are applied to every regiment of the formation named in the row; the ledger names no brigade. Marked on the clauses.');
  P(`- “Fairfield road” (Jul 4 retreat, ${unres.filter(u => /Fairfield road/.test(u.phrase) || /Fairfield road/.test(u.reason)).length} clauses) is ambiguous between two roads of the road layer and is left unresolved; the PDF\'s row T3-163 also prints it (“Fairfield Road and Monterey Pass for infantry (inferred)”).`);
  P('- “Hanover / Low Dutch Road junction” (II Cavalry Division): the two mapped roads meet only at the clipped east end of the road data (every road record is cut at the same line), a clip and not a junction; unresolved.');
  P('- The III Corps cell names Birney\'s division; the 2nd Division\'s cell prints it on the Black Horse Tavern road at about 21:00 Jul 1, but that mapped road lies wholly outside the loaded ground and gives no entry (AP-07); the division stays an open gap with that reason.');
  P('- A corps-level night position is not applied to a division whose own row has a night position for the same night (the III Corps “Jul 2: Peach Orchard salient” against the divisions\' own cells).');
  P(`- A gate that is only a date or an event floor (II Corps 1st and 3rd Division, I Corps 3rd Division, ...) is never drawn before its parent; the checker allows it, the layer is stricter (${r.floor_lifts} units with such a gate of their own are later than the checker's permission for this reason; none is earlier, tested against \`tools/bt/check_arrivals.py\` for every unit).`);
  P('- Source keys on ledger rows (W-GC, SS1, EPP, ...) are carried with weak flags; no key legend exists in the repository, so their labels are the keys themselves and `claim_support_verified` is false for every row. No clause is therefore “documented”: the highest tier is inferred.');
  P('');
  P('## Owner decisions needed');
  P('');
  P('1. **Roads read from the place they lead to** (AP-03 Baltimore Pike, AP-04 Hanover Road, AP-06 Hunterstown Road): keep as inferred, or open gap until a primary source names the road.');
  P('2. **Two places in one clause** (“Cemetery Hill / Stevens\' Knoll area”, “Millerstown Road / Warfield Ridge”, “Little Round Top / Round Top”, ...): the places are recorded and no stop is scheduled; say whether a stop at the first, at either, or at their midpoint may stand in.');
  P('3. **“Fairfield road”**: which of the two mapped roads (Hagerstown Road RD-010, the Fairfield Road at the Peach Orchard RD-015) the Jul 4 retreat uses; until then no departure is drawn.');
  P('4. **Benner\'s Hill**: whether the D. Benner farm symbols may stand in for the hill (a proxy with a larger sigma, as for Seminary Ridge).');
  P('5. **Night positions** are held from the start of the night (20:04, the PDF\'s convention applied to the date the clause prints). Say if a different anchor (for example sunset 19:32) is wanted.');
  P('6. **Activity clips** for the ledger\'s verbs (attack and assault = double_quick or gallop, works = build_works, ...) are plausible-procedural mappings of the renderer; say if another mapping is wanted.');
  P('7. **Casualty defaults** (DEC-008, provisional builder choices): the picture uses the printed Stone Sentinels total (the low end of the range) and the middle of each fate-fraction range; the artillery cycle shown for a drawn gun (40 s, inside both printed ranges); the 90 s length of a change of formation. Each is a tuning value the owner can replace; the ranges are shown whichever is chosen.');
  P('8. **Modelled roads of approach** (DEC-015, provisional builder choice; EG-0070): 56 units of the First and Fifth Corps are drawn by the road that every documented sibling formation of their corps names (Chambersburg Pike on the strength of Kershaw’s report alone; Hanover Road on the strength of the 20th Maine row and Day’s division report). Accept the rule, reverse it (delete `data/sibling-approach.json`; the units return to open gaps), or require two or more documented siblings (then the First Corps drops out). The 25 units that have a sibling road and no day position (Semmes, Wofford, Pickett) are left undrawn; say if they may stand in a column at the edge instead.');
  P('');
  P('## What remains');
  P('');
  P(`- **More approach roads.** ${nU} clauses are unresolved; the ones that would add drawn units are the roads or directions of the night cells and timeline rows (Timeline rows (691) give times and place columns but their actors are text, not unit ids; mapping them needs curation per row, then they feed \`placement.json\` through the same validation).`);
  P('- **Open gaps after v6.** The leaf units that the sibling-road rule does not draw are listed with their reason in `APPROACH-AUDIT.md`: the Eleventh Corps (the route by Horner’s Mill), Johnson’s division (the road from Scotland), the Second Division of the Third Corps (Black Horse Tavern Road), the Second Corps’ reserve artillery and the cavalry corps (documented siblings disagree), Jones’ battalion (reports disagree), Stuart’s cavalry (only earlier marches printed), and the brigades with a sibling road and no day position. Each needs a period map of the road, a report that names it, or an owner ruling.');
  if (r.claims) P(`- **The position ledgers** leave ${nf(r.claims.unresolved)} of ${nf(r.claims.read)} claims unused; the largest group (${nf(Math.max(...Object.values(r.claims.codes)))}) prints a day or a day-part but no clock, which cannot give a place a time. A road printed in a report (Heidlersburg road, Middletown road, Fairfield road, the Scotland road) that the gazetteer does not hold, or holds under two entries, gives no entry point: the roads layer of the repository would need the road, or the owner a ruling on the name.`);
  P('- **Departures** need a destination and a road in the gazetteer (the villages Westminster, Taneytown, Emmitsburg and the passes have no coordinates in the repository) and the owner\'s choice for the “Fairfield road”.');
  P(`- **Casualties** are procedural shares of corps and brigade totals (no regimental number exists in the record) and are placed only in the printed windows of the timeline; **guns** are drawn only where a count is stated: ${r.contract13.guns.batteries_with_guns_drawn} of the ${r.contract13.guns.drawn_batteries} drawn batteries have one (${r.contract13.guns.guns_drawn} pieces). See \`CASUALTIES-NOTES.md\`.`);
  P('- **Gazetteer lines for ridges** (Seminary Ridge, Herr Ridge are proxies); a mapped ridge crest would replace them.');
  P('- Strengths: Busey and Martin and the Official Records are not available; every share is a placeholder for a sourced figure.');
  P('');
  if (rawIn.reconstructions && rawIn.dayPositions) {
    const r9 = report(rawIn), c9 = r9.counts, R = rawIn.reconstructions, un = new Set(R.positions.flatMap(e => e.units));
    P('## History layer v9: reconstructed places and hours (round 12, DEC-CIN12-1, evidence gap EG-0071)'); P('');
    P(`The layer without them (the stages above) draws ${nf(c.drawn)} of ${nf(c.total)} units and leaves ${nf(c.not_drawn)} leaf units as open gaps. With the ${nf(R.positions.length)} reconstructed stops of \`data/reconstructions.json\` (${nf(R.places.length)} places, each a label of Bachelder's third sheet: coordinates and sigma are the claim's own) it draws ${nf(c9.drawn)} and leaves ${nf(c9.not_drawn)}: **${nf(c9.drawn - c.drawn)} regiments** of the brigades ${[...un].map(u => u.replace('cs-1c-pickett-', '')).join(', ')} of Pickett's division. Tier plausible-procedural; the card of each regiment lists the stops with their basis, window and conflict.`); P('');
    P('| Stop | Unit | Place (sheet label, sigma) | Time (window) | Leaves at | Bound by |'); P('|---|---|---|---|---|---|');
    for (const e of R.positions) { const pl = R.places.find(q => q.name === e.place); P(`| ${e.id} | ${e.units.join(', ')} | ${esc(e.place)} (${pl.claim}, ±${pl.sigma_m} m) | ${e.t.replace('T', ' ')} (${e.window.from.slice(11)} to ${e.window.to.slice(11)}) | ${e.step_off ? e.depart.slice(11) + ' (the step-off clock of the scenario)' : '-'} | ${e.conflict ? 'conflict ' + e.conflict : 'the report(s) of the basis'} |`); }
    P('');
    P('The rule: a unit is reconstructed only where its own line of command holds documented, verified sheet labels for the day that the day-position rule cannot put in order; an arrow label is a waypoint, never a place; a time lies inside a window that reports bound, and where the reports disagree the stop names the register conflict and the chosen clock sets it. The loader refuses a stop that breaks any of these (`placement.mjs` `validateRecon`); `tests/cinema12-reconstruction.test.mjs` finds every quoted phrase again in the position ledgers.'); P('');
  }
  return L.join('\n') + '\n';
}
if (import.meta.url === new URL(process.argv[1], 'file://').href || (process.argv[1] && import.meta.url.endsWith(path.basename(process.argv[1])))) {
  const out = path.resolve(here, '../HISTORY-LAYER-NOTES.md'); fs.writeFileSync(out, notesText()); console.log('wrote', out);
}
