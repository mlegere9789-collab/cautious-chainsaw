import fs from 'node:fs';
const { Environment } = await import('/home/user/cautious-chainsaw/docs/battle-theatre/app/src/environment.mjs');
const root = '/home/user/cautious-chainsaw/docs/battle-theatre/';
const env = new Environment(JSON.parse(fs.readFileSync(root+'environment/ephemeris_1863.json')), JSON.parse(fs.readFileSync(root+'environment/weather_timeline.json')));
const order = fs.readFileSync('/home/user/cautious-chainsaw/docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round11/night/scan-order.txt','utf8').trim().split(',').map(Number);
const FLOOR = +(process.argv[3]||0.38);
const out = order.map(t => { const s = env.sample(t, {}), w = env.weatherAt(t, {}), l = env.light(s, { nightFloor: FLOOR }, w, {}); return { t, ex: l.exposure, exb: l.exposureBase, adapt: l.adapt, sunAlt: s.sunAlt, moonAlt: s.moonAlt, moonUp: s.moonUp, moonIllum: s.moonIllum, keyMoon: l.keyMoon, sh: l.tint.shadow, night: l.tint.night, lum: l.lum, nightLux: l.nightLux, cloud: w && w.cloud }; });
fs.writeFileSync(process.argv[2], JSON.stringify(out)); console.log(out.length, out[0]);
