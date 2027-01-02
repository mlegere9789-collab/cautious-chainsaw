// The top ribbon's gap clause, read from the layer's own count of units that have no place (never a fixed claim).
export function ribbonGap(counts) {
  const n = counts && Number.isFinite(counts.not_drawn) ? counts.not_drawn : null;
  if (n == null) return 'the count of units without a place is not read';
  if (n === 0) return 'no unit is without a place (open gap: none)';
  return n.toLocaleString('en-US') + (n === 1 ? ' unit has' : ' units have') + ' no place yet (open gap)';
}
// The renderer warning, shown at every window width in its own element (never inside the ribbon's hideable part): WebGPU is the one path where weather and effects are not drawn.
export function rendererWarning(api) {
  return api === 'webgpu' ? 'WebGPU: weather and effects are not drawn, they have not been seen on this path (WebGL2 is the default)' : '';
}
