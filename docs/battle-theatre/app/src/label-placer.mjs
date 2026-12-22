// Label placement for the evidence overlay: text labels never print over each other and never run off a long line of text. Tier marks (outlines, glyphs, the
// individual triangles) are NOT labels and are never skipped here: only the words are placed or left out, and the full name always stays on the card.
// Pure: no DOM, no canvas (the caller passes a measure function), so a node test can run it.
export class LabelPlacer {
  constructor(w, h, margin = 2) { this.w = w; this.h = h; this.margin = margin; this.boxes = []; this.placed = 0; this.skipped = 0; }
  reset(w = this.w, h = this.h) { this.w = w; this.h = h; this.boxes.length = 0; this.placed = 0; this.skipped = 0; }
  // try to claim the box (x, y = top-left, in css px). Refused when it leaves the picture or overlaps a claimed box (the first claim wins: call in priority order).
  claim(x, y, bw, bh) {
    const m = this.margin; if (x < 0 || y < 0 || x + bw > this.w || y + bh > this.h) { this.skipped++; return false; }
    for (let i = 0, B = this.boxes; i < B.length; i++) { const b = B[i]; if (x < b[0] + b[2] + m && x + bw + m > b[0] && y < b[1] + b[3] + m && y + bh + m > b[1]) { this.skipped++; return false; } }
    this.boxes.push([x, y, bw, bh]); this.placed++; return true;
  }
}
// shorten text to at most maxW pixels with an ellipsis; measure(text) -> width. The returned text is a prefix of the original plus the ellipsis (or the original unchanged).
export function ellipsize(text, maxW, measure) {
  if (measure(text) <= maxW) return text;
  let lo = 0, hi = text.length; while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (measure(text.slice(0, mid).trimEnd() + '…') <= maxW) lo = mid; else hi = mid - 1; }
  return lo > 0 ? text.slice(0, lo).trimEnd() + '…' : '';
}
