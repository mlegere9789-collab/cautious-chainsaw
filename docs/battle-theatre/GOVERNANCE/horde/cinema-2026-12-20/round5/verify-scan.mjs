// the light state the page reported for each scanned minute against the pure function of that minute (the frame belongs to the minute it says)
import fs from 'node:fs'; import path from 'node:path';
const A = path.resolve('docs/battle-theatre/app/src'); const { Environment } = await import(A + '/environment.mjs');
const root = new URL('file:///home/user/cautious-chainsaw/docs/battle-theatre/');
const env = new Environment(JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root)))); const o = {};
let n = 0, bad = 0, worst = 0; const files = fs.readdirSync('tmp/cinema5/scan-final').filter(f => f.endsWith('.jsonl'));
for (const f of files) for (const l of fs.readFileSync('tmp/cinema5/scan-final/' + f, 'utf8').split('\n')) { if (!l.trim()) continue; let r; try { r = JSON.parse(l); } catch { continue; } const s = env.sample(r.t, {}), w = env.weatherAt(r.t, {}), L = env.light(s, { nightFloor: 0.34 }, w, o); n++;
  const d = Math.max(Math.abs(L.exposure - r.ex), Math.abs(L.adapt - r.adapt), Math.abs(L.keyMoon - r.keyMoon)); worst = Math.max(worst, d); if (d > 2e-4 || r.tt !== r.t) { bad++; if (bad < 5) console.log('MISMATCH', r.t, L.exposure, r.ex, L.adapt, r.adapt, r.tt); } }
console.log(`verified ${n} scanned minutes against the pure function: ${bad} mismatches, worst difference ${worst.toExponential(2)} (page values are rounded to 4 decimals)`);
