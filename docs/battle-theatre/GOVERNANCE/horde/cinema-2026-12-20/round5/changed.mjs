// minutes whose light state differs between the scanned build (old, snapshot before the dawn floor) and the current one
import fs from 'node:fs'; import path from 'node:path'; import { execSync } from 'node:child_process';
const A = path.resolve('docs/battle-theatre/app/src'); const N = await import(A + '/environment.mjs'); const { minOf } = await import(A + '/clock.mjs');
const root = new URL('file:///home/user/cautious-chainsaw/docs/battle-theatre/');
const eph = JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), wx = JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root)));
const en = new N.Environment(eph, wx), a = {}, ch = [];
// old = same code with the floor disabled (dawnLift false); everything else is identical to the scanned build
for (let t = minOf(7,1,19); t <= minOf(7,10,6); t++) { const s = en.sample(t, {}), w = en.weatherAt(t, {}); const x = en.light(s, { nightFloor: .34 }, w, {}), y = en.light(s, { nightFloor: .34, dawnLift: false }, w, a); if (x.exposure !== y.exposure || JSON.stringify(x.tint) !== JSON.stringify(y.tint)) ch.push(t); }
// ranges
const R = []; for (const t of ch) { const l = R[R.length-1]; if (l && t - l[1] <= 3) l[1] = t; else R.push([t, t]); } console.log(ch.length, 'minutes in', R.length, 'ranges'); fs.writeFileSync('tmp/cinema5/changed-minutes.json', JSON.stringify(ch)); fs.writeFileSync('tmp/cinema5/chunks2.txt', R.map(r => `${r[0]} ${r[1]}`).join('\n') + '\n');
