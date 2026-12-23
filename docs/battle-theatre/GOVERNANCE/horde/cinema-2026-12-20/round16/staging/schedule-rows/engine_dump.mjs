// R16-3: what the application's own state engine (app/src/structures/state.mjs) says about the ids of a data set: knows(), rowsFor() and the state at a few minutes.
// usage: node engine_dump.mjs <repo root> <dir with structures.json, state_schedule.json, works_stages.json, hospitals.json> <file with the ids to ask (JSON list)> [<times JSON list>]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [root, dir, idsFile, timesArg] = process.argv.slice(2);
const { makeStateEngine } = await import(pathToFileURL(path.join(root, 'docs/battle-theatre/app/src/structures/state.mjs')).href);
const rj = n => JSON.parse(fs.readFileSync(path.join(dir, n), 'utf8'));
const E = makeStateEngine({ structures: rj('structures.json'), sched: rj('state_schedule.json'), works: rj('works_stages.json'), hospitals: rj('hospitals.json') });
const ids = JSON.parse(fs.readFileSync(idsFile, 'utf8')), times = timesArg ? JSON.parse(timesArg) : [];
const out = { known: {}, rows: {}, scenarios: {}, state: {} };
for (const id of ids) {
  out.known[id] = E.knows(id); out.rows[id] = E.rowsFor(id); out.scenarios[id] = E.scenariosFor(id);
  if (times.length && out.known[id]) { out.state[id] = {}; for (const t of times) { try { const r = E.stateAt(id, t, 'default'); out.state[id][t] = [r.state, r.status, r.present ?? null]; } catch (e) { out.state[id][t] = ['ERROR ' + e.message, null, null]; } } }
}
process.stdout.write(JSON.stringify(out));
