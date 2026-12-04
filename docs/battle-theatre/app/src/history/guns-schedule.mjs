// Guns by date (gate Q14.5, DEC-DELEG-K K7): the count of a battery's schedule at a time. Pure, browser-safe (the builder tools/build-guns.mjs makes the steps from kit/guns_by_date.json).
// steps: [{ from_min, count }] in time order, minutes since 1863-06-01 00:00; the last step that has begun holds; before the first documented day the first step holds.
export const scheduleCountAt = (steps, tMin) => { let c = steps[0].count; for (const s of steps) if (s.from_min <= tMin) c = s.count; return c; };
// the same for the world builder's compact form [[from_min, count], ...]
export const gunsOnField = (pairs, tMin) => { let c = pairs[0][1]; for (const [f, n] of pairs) if (f <= tMin) c = n; return c; };
