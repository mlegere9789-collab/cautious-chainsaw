// Label placement for the evidence overlay: text labels never print over each other and never run off a long line of text. Tier marks (outlines, glyphs, the
// individual triangles) are NOT labels and are never skipped here: only the words are placed or left out, and the full name always stays on the card.
// Pure: no DOM, no canvas (the caller passes a measure function), so a node test can run it.
export class LabelPlacer {
  constructor(w, h, margin = 2) { this.w = w; this.h = h; this.margin = margin; this.boxes = []; this.placed = 0; this.skipped = 0; }
  // would the box be accepted? (the test of claim() without the claim and without counting a refusal: a label that has several places to try asks first)
  free(x, y, bw, bh) {
    const m = this.margin; if (x < 0 || y < 0 || x + bw > this.w || y + bh > this.h) return false;
    for (let i = 0, B = this.boxes; i < B.length; i++) { const b = B[i]; if (x < b[0] + b[2] + m && x + bw + m > b[0] && y < b[1] + b[3] + m && y + bh + m > b[1]) return false; }
    return true;
  }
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

// Software-GL review 2026-12-24, defect D5: a name was cut with an ellipsis at a fixed width or a fixed number of characters, and the cut fell inside a number ("about 14..." for "about 14:00-15:00 Jul 1").
// fitLabel wraps a name on up to `maxLines` lines of at most `maxW` px; only when it does not fit is the END of it left out, and then only words that hold no digit (a number, a date, an hour, a count of guns is evidence: it is
// never cut, and nothing in front of a digit is left out); if that is not enough the name is allowed one more line, up to `hardLines`, and past that it is wrapped whole. The whole name is always on the card.
// Pure: measure(text) -> width in px. Returns { lines: [string], cut: bool }.
export const hasDigit = (w) => /[0-9]/.test(w);
export function wrapWords(words, maxW, measure) {
  const lines = []; let cur = '';
  for (const w of words) { const t = cur ? cur + ' ' + w : w; if (cur && measure(t) > maxW) { lines.push(cur); cur = w; } else cur = t; }
  if (cur) lines.push(cur); return lines;
}
export function fitLabel(text, maxW, measure, maxLines = 2, hardLines = 4) {
  const words = String(text).split(/\s+/).filter(Boolean); if (!words.length) return { lines: [], cut: false };
  const all = wrapWords(words, maxW, measure); if (all.length <= maxLines) return { lines: all, cut: false };
  for (let L = maxLines; L <= Math.max(maxLines, hardLines); L++) {
    if (all.length <= L) return { lines: all, cut: false };
    // the longest prefix whose left-out tail holds no digit and which, with the ellipsis, wraps on L lines
    let lastDigit = -1; for (let i = words.length - 1; i >= 0; i--) if (hasDigit(words[i])) { lastDigit = i; break; }
    for (let k = words.length - 1; k >= Math.max(1, lastDigit + 1); k--) {
      const w = words.slice(0, k); w[k - 1] = w[k - 1].replace(/[,;:]+$/, '') + '…'; const lines = wrapWords(w, maxW, measure); if (lines.length <= L) return { lines, cut: true };
    }
  }
  return { lines: all, cut: false };       // the digits will not let the name be shortened inside the allowed lines: it is drawn whole
}
