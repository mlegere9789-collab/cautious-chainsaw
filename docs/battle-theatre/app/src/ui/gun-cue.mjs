import { TIER_STYLE } from '../config.mjs';
// DEC-CIN16-VISUAL-14: what the card of a battery says while a window that names its pieces is played (the Great Cannonade): the window's tier, which pieces serve and on what basis. `pc` is history/fire-windows.mjs piecesOf(window, unit.guns).
export function gunCueText(w, pc) {
  const t = k => (TIER_STYLE[k] || TIER_STYLE['open gap']).label.toLowerCase();
  const part = pc && pc.n < pc.of ? `Partly played: ${pc.n} of ${pc.of} pieces serve${pc.stand_in ? ' (a stand-in, ' + t(pc.tier) + ': the report names the battery and the time, not each piece)' : ' (named by the report, ' + t(pc.tier) + ')'}; the others stand.` : pc ? `Every piece present serves (${t(pc.tier)}: the report names the battery and the time, not each piece).` : '';
  return `Firing: the window is ${t(w.tier)} (start ${t(w.start_tier)}, end ${t(w.end_tier)}). ${part}`.trim();
}
