// The far cloth (round 11, DEC-CIN11-2): the numbers both backends of the figure pass share. A bearer beyond the radius of the 3D levels is drawn as one instance of a strip of `cols` quads (6 vertices each) for the cloth and a quad
// (6 vertices) for the staff: TRIANGLES, `cols * 6 + 6` vertices an instance, one instance per bearer. top = the top of the cloth above the staff's foot (src/figures3d/flags.mjs buildFlagCloth: 2.60 m); the cloth hangs from there by the
// kind's hoist. All of it is look (plausible-procedural, marked with the tier of the colours); no figure, flag or colour is added: the bearers are the figures of the manifests (src/history/colours.mjs).
export const FAR_CLOTH = Object.freeze({ cols: 6, top: 2.60, staffW: 0.045 });
export const farClothVertices = () => FAR_CLOTH.cols * 6 + 6;
// the figures that carry a colour: the instance table's variant -> its flag kind (varInfo word 3, bits 8..15, 1-based)
export function bearerList(inst, varInfo, count) {
  const out = []; for (let i = 0; i < count; i++) { const v = inst[i * 4] & 65535; if (((varInfo[v * 4 + 3] >> 8) & 255) > 0) out.push(i); } return Uint32Array.from(out);
}

// dress by scene day (data.mjs dress.apply): the whole texture rows (4096 records each) that hold the rewritten ranges [first, n] of the instance table, merged: [[row0, row1, Uint32Array(4096 * (row1 - row0) * 4)]].
// The last row is padded with zeros as at the first upload.
export function instRows(inst, ranges) {
  const rows = ranges.map(([f, n]) => [Math.floor(f / 4096), Math.floor((f + n - 1) / 4096) + 1]).sort((a, b) => a[0] - b[0]), merged = [];
  for (const r of rows) { const l = merged[merged.length - 1]; if (l && r[0] <= l[1]) l[1] = Math.max(l[1], r[1]); else merged.push(r.slice()); }
  return merged.map(([r0, r1]) => { const tmp = new Uint32Array(4096 * (r1 - r0) * 4), a = inst.subarray(r0 * 4096 * 4, Math.min(inst.length, r1 * 4096 * 4)); tmp.set(a); return [r0, r1, tmp]; });
}
