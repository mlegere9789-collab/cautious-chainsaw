// The far cloth (round 11, DEC-CIN11-2): the numbers both backends of the figure pass share. A bearer beyond the radius of the 3D levels is drawn as one instance of a strip of `cols` quads (6 vertices each) for the cloth and a quad
// (6 vertices) for the staff: TRIANGLES, `cols * 6 + 6` vertices an instance, one instance per bearer. top = the top of the cloth above the staff's foot (src/figures3d/flags.mjs buildFlagCloth: 2.60 m); the cloth hangs from there by the
// kind's hoist. All of it is look (plausible-procedural, marked with the tier of the colours); no figure, flag or colour is added: the bearers are the figures of the manifests (src/history/colours.mjs).
export const FAR_CLOTH = Object.freeze({ cols: 6, top: 2.60, staffW: 0.045 });
export const farClothVertices = () => FAR_CLOTH.cols * 6 + 6;
// the figures that carry a colour: the instance table's variant -> its flag kind (varInfo word 3, bits 8..15, 1-based)
export function bearerList(inst, varInfo, count) {
  const out = []; for (let i = 0; i < count; i++) { const v = inst[i * 4] & 65535; if (((varInfo[v * 4 + 3] >> 8) & 255) > 0) out.push(i); } return Uint32Array.from(out);
}
