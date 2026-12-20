// The holding strip: units of the order of battle with no documented position, shown as marks in a labelled band at the bottom margin of the map (the top of the time dock), outside the picture.
// DEC-Q23-UNPLACED (GOVERNANCE/decision_log.md), register EG-UI-0001. The strip is NOT the field:
//   * a mark here has no world coordinate: nothing in this file reads or writes a position (`stage.cx`, `stage.cz`, `geo`, `T.h`) and the marks carry the unit's index only to open its card;
//   * the strip never moves with time: the set is the units that have no place at any time, not a march;
//   * the units are not counted as present on the field anywhere: they are not in `stage.present`, the soldier instancing, the Q01 figures or the timeline.
// Which units: the open-gap units the layer does not draw (the same test as the gap tray of the overlay, the Units list of Views and the count in the clock panel).
import { glyphSVG } from '../overlay.mjs';
import { esc, regLink } from './util.mjs';

export const HOLD_H = 40;      // css px the strip adds to the dock (styles.css --hold-h): the clock, panels and the open-gap tray stand above it
export const HOLDING_LABEL = 'Position not documented';
export const HOLDING_NOT_FIELD = 'This strip is not the field: no place is documented for these units, so none is placed.';

// one test for the strip, the card, the gap tray, the Units list and the counts
export const isUnplaced = u => !!u && u.tier === 'open gap' && !u.drawn;

// the open-gap units that have no place: a plain list of { index, id, short, name, side, register }, with no coordinate in it
export function holdingUnits(layer) {
  const out = [];
  for (let i = 0, n = layer.units.length; i < n; i++) { const u = layer.units[i]; if (isUnplaced(u)) out.push({ index: i, id: u.id, short: u.short, name: u.name, side: u.side, register: u.register || null }); }
  return out;
}

const sideWord = s => (s === 'union' ? 'Union' : 'Confederate');

// the strip's markup: the label, the statement that it is not the field, and one entry per unit (the mark opens the card; the register entry is a link beside it, never inside the button)
export function holdingHtml(units) {
  if (!units.length) return '';
  const items = units.map(u => `<li class="holding-item" data-gap-unit="${esc(u.id)}"><button type="button" class="holding-mark" data-unit-index="${u.index}" aria-label="${esc(`${u.name}, ${sideWord(u.side)}: position not documented, not on the field. Open its card.`)}" title="${esc(u.name)}">${glyphSVG('open gap', 14)}<span>${esc(u.short)}</span></button>`
    + (u.register ? regLink(u.register, u.register) : '<span class="holding-noreg" title="No register entry names this gap yet">no entry</span>') + '</li>').join('');
  return `<p class="holding-head"><b>${HOLDING_LABEL}</b> · ${units.length} ${units.length === 1 ? 'unit' : 'units'} <span class="holding-note">${esc(HOLDING_NOT_FIELD)}</span></p><ul class="holding-list" aria-label="${HOLDING_LABEL}: ${units.length} units, not on the field">${items}</ul>`;
}

export function mountHoldingStrip(th) {
  const sc = th.scope, dock = th.root.querySelector('.dock'); if (!dock) return null;
  const units = holdingUnits(th.layer); let el = dock.querySelector('#bt-holding');
  if (!el) { el = document.createElement('section'); el.id = 'bt-holding'; el.className = 'holding'; el.setAttribute('aria-label', `${HOLDING_LABEL}: units that are not on the field`); dock.insertBefore(el, dock.firstChild); }
  const show = () => { const on = units.length > 0 && !!th.state.overlay; el.hidden = !on; th.root.dataset.hold = on ? 'on' : 'off'; };
  el.innerHTML = holdingHtml(units);
  sc.on(el, 'click', e => { const b = e.target.closest && e.target.closest('.holding-mark'); if (!b) return; th.select(+b.dataset.unitIndex); });
  const mark = i => el.querySelectorAll('.holding-mark').forEach(b => { if (+b.dataset.unitIndex === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
  th.bus.on('select', mark, sc); th.bus.on('overlay', show, sc);
  show(); sc.add(() => { th.root.dataset.hold = 'off'; });
  return { el, units };
}
