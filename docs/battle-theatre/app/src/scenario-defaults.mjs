// The default view of the source conflicts. Pure functions, no DOM, no fetch: unit-tested in node (tests/scenario-defaults.test.mjs).
// Each of the 47 register conflicts opens on its delegated default (data/conflict-defaults.json), labelled with its tier and "default chosen under
// delegated authority, reversible by the owner". The plan's recommended value and every other printed value stay selectable, and one control switches
// every conflict to the plan's recommended value. Option keys: 'delegated' (the default), 'recommended' (the plan's value), 'v0'.. (printed values),
// 'x:<scenario id>' (values added from the primary record), 'range' (show every value). Conflicts with no delegated default (the weather ones) keep
// 'recommended' and are unaffected.
export const DELEGATED_KEY = 'delegated', PDF_KEY = 'recommended';
// the class of a resolved conflict as the viewer says it (a gap or a window is marked, never filled in)
export const CLASS_WORD = { settled: 'Settled', weighted: 'Weighted (best-supported value, others stay selectable)', irreducible: 'Irreducible (the sources cannot be reconciled; the window or range is shown)', gap: 'Gap (no source settles it; marked, nothing invented)' };
export const DELEGATED_NOTE = 'Default chosen under delegated authority, reversible by the owner';
export const PDF_LABEL = 'PDF recommended, pending owner';
const norm = s => String(s == null ? '' : s).toLowerCase().replace(/[^a-z0-9:]+/g, ' ').trim();

// conflicts: the list data.mjs builds; file: data/conflict-defaults.json (or null). Adds options in place and returns the list.
export function applyDelegatedDefaults(conflicts, file) {
  const D = file && file.conflicts ? file.conflicts : {};
  for (const c of conflicts) {
    const d = D[c.id]; if (!d) continue;
    const have = new Set(c.options.flatMap(o => [norm(o.label), norm(o.text)]));
    const added = [];
    for (const s of d.scenarios || []) {
      if (s.id === d.default_scenario_id || /^PDF recommended default/i.test(s.label)) continue;       // the default and the plan's value are carried under their own keys
      const n = norm(s.label); if (have.has(n)) continue; have.add(n);
      added.push({ key: 'x:' + s.id, label: s.label, text: s.label, added: s.source || 'added from the primary record', ...(s.reason_not_chosen ? { reason: s.reason_not_chosen } : {}), ...(s.tier ? { tier: s.tier } : {}) });
    }
    const NO_CLOCK = (d.class ? `${CLASS_WORD[d.class] || d.class}: no single instant is drawn; the window or gap is shown` : d.default_label);   // a text with no clock: the arrival layer leaves its own gate unchanged and invents none
    const rec = c.options.find(o => o.key === PDF_KEY), range = c.options.find(o => o.key === 'range'), rest = c.options.filter(o => o !== rec && o !== range);
    c.options = [{ key: DELEGATED_KEY, label: d.default_label, text: d.class ? (d.drawn_text || NO_CLOCK) : d.default_label, delegated: true, tier: d.tier }, rec, ...rest, ...added, range].filter(Boolean);
    c.delegated = { id: d.default_scenario_id, label: d.default_label, tier: d.tier, basis: d.basis, pdf: d.pdf_recommended_default, rationale: d.rationale, note: d.product_label || DELEGATED_NOTE,
      ...(d.class ? { cls: d.class, clsWord: CLASS_WORD[d.class] || d.class, mode: d.mode, window: d.window, drawnText: d.drawn_text, animation: d.animation, panel: d.source_panel_text, holds: d.holds, previous: d.previous_default, positions: d.positions, scenarios: d.scenarios, whatWouldChange: d.what_would_change_it, resolution: d.resolution_file, range: d.range, clamped: d.drawn_clamped, ownerNote: d.owner_note, failedSearches: d.failed_searches_count } : {}) };
    c.status = 'DELEGATED_DEFAULT_REVERSIBLE';
  }
  return conflicts;
}
export const withDefault = conflicts => conflicts.filter(c => c.delegated);
// the intro of the Sources drawer, counted from the list itself: which entries open on a delegated default and which (the weather, gun and fire-time entries among them) open on the plan's value, pending the owner
export function sourcesIntro(conflicts) {
  const nDef = withDefault(conflicts).length, rest = conflicts.length - nDef;
  return { nDef, rest, text: `Each entry is a place where the sources give different values. ${nDef === conflicts.length ? 'Every entry opens' : nDef + ' of the ' + conflicts.length + ' entries open'} on a default chosen under delegated authority, reversible by the owner, shown with its tier.${rest ? ` The other ${rest} have no delegated default yet: each opens on the plan's own recommended value, pending the owner's decision.` : ''} Every other value, including the plan's own recommended value, stays selectable. Pick any value to see the theatre follow it where it can; entries marked "Used in this preview" change what you see, the rest are carried and listed.` };
}
// round 16 (DEC-CIN16-ENGINE-1): a ROAD conflict (CF-ROAD-*, kind 'road') has no value in the plan: the PDF prints no road for these units, so nothing is "pending the owner" as the plan's value. Its starting view is a delegated choice
// like the others; "the plan's recommended value" for it is the same starting view (`noPdfDefault`).
// whether the delegated defaults of the REGISTER conflicts were read (a road conflict has its own starting view whether or not the defaults file is there: it does not make the plan's values a delegated view)
export const hasDefaults = conflicts => conflicts.some(c => c.delegated && !c.noPdfDefault);
export const pdfKeyOf = c => (c && c.noPdfDefault ? DELEGATED_KEY : PDF_KEY);
export const defaultChoices = conflicts => Object.fromEntries(withDefault(conflicts).map(c => [c.id, DELEGATED_KEY]));
export const pdfChoices = conflicts => Object.fromEntries(withDefault(conflicts).map(c => [c.id, pdfKeyOf(c)]));
export const currentKey = (sc, c) => (sc.choices && sc.choices[c.id]) || pdfKeyOf(c);   // an absent choice is the plan's value (the weather conflicts have no delegated default)
export function optionLabel(c, o) { return o.key === PDF_KEY ? PDF_LABEL : o.key === DELEGATED_KEY ? `${o.label} (default, ${o.tier})` : o.label; }
export function newScenario(conflicts) { return { id: 'delegated-defaults', label: 'Delegated defaults', choices: defaultChoices(conflicts) }; }
export function scenarioId(kind) { return kind === 'pdf' ? 'pdf-recommended' : kind === 'delegated' ? 'delegated-defaults' : 'custom'; }
// how a scenario differs from the delegated defaults / from the plan's values
export function scenarioKind(sc, conflicts) {
  const ch = sc.choices || {}; let dDiff = 0, pDiff = 0;
  for (const c of conflicts) { const k = ch[c.id] || pdfKeyOf(c), base = c.delegated ? DELEGATED_KEY : PDF_KEY; if (k !== base) dDiff++; if (k !== pdfKeyOf(c)) pDiff++; }
  return { kind: dDiff === 0 ? 'delegated' : pDiff === 0 ? 'pdf' : 'custom', dDiff, pDiff };
}
export function scenarioText(sc, conflicts) {
  const k = scenarioKind(sc, conflicts);
  return k.kind === 'delegated' ? 'Delegated defaults (reversible by the owner)' : k.kind === 'pdf' ? 'PDF recommended values, pending owner' : `Custom: ${k.dDiff} choice${k.dDiff > 1 ? 's' : ''} differ${k.dDiff > 1 ? '' : 's'} from the delegated defaults`;
}
export const scenarioIsDefault = (sc, conflicts) => scenarioKind(sc, conflicts).kind === 'delegated';
// set one conflict (returns the scenario's choices object, mutated); the delegated default is stored explicitly, so 'recommended' is stored explicitly too
export function setChoice(sc, conflicts, c, key) { sc.choices = sc.choices || {}; if (!c.delegated && key === PDF_KEY) delete sc.choices[c.id]; else sc.choices[c.id] = key; sc.id = scenarioId(scenarioKind(sc, conflicts).kind); return sc; }
export function resetToDelegated(sc, conflicts) { sc.choices = defaultChoices(conflicts); sc.id = 'delegated-defaults'; return sc; }
export function switchToPdf(sc, conflicts) { sc.choices = pdfChoices(conflicts); sc.id = 'pdf-recommended'; return sc; }
// the visible marker of a window, a range, an unresolved set or a gap (null for a settled or weighted single value); and the whole label of the chosen value (a closed select clips it)
export function classChip(d) { const word = d.cls === 'gap' ? 'Gap' : d.mode === 'window' ? 'Window' : d.mode === 'range' ? 'Range' : d.mode === 'unresolved_set' ? 'Unresolved set' : ''; return word ? { word, kind: d.cls === 'gap' ? 'gap' : d.mode } : null; }
export function selectedLabel(c, key) { const o = c.options.find(x => x.key === key); return o ? optionLabel(c, o) : ''; }

// ---- ROAD conflicts (round 16, DEC-CIN16-ENGINE-1): the conflicts of data/placement-claims.json `road_conflicts` as conflicts of the product. The starting view is the delegated option (labelled as a delegated choice, with its tier);
// every other reading is an option under its own key (the reading's key); the card of each reading lists the page and the words (`words`, written from the claims and the approach records and re-checked by tests).
export const NO_ROAD_PDF = 'The plan prints no road of approach for these units: there is no PDF recommended value, so nothing here is pending the owner as the plan\u2019s value; the starting view is a delegated choice';
const wordsText = r => (r.words || []).map(w => `${w.source || w.report}, p. ${w.page}${w.ref ? ' (' + w.ref + ')' : ''}: \u201c${w.phrase}\u201d`).join('; ');
export function roadConflictsToConflicts(rcs) {
  const D = {}, out = [];
  for (const rc of rcs || []) {
    const start = rc.readings.find(r => r.key === rc.start), alts = rc.readings.filter(r => r !== start), lab = r => `${r.road}: ${r.label}`;
    const one = r => `${lab(r)} [${r.key === rc.start ? 'starting view, ' : ''}tier ${r.tier}] ${wordsText(r)}`;
    out.push({ id: rc.id, kind: 'road', topic: rc.topic, printed: { values: rc.readings.map(one).join(' | '), recommended: NO_ROAD_PDF, others: rc.note || '' },
      options: alts.map(r => ({ key: r.key, label: lab(r), text: lab(r), tier: r.tier, ...(r.why_not_default ? { reason: r.why_not_default } : {}) })), status: 'PDF_RECOMMENDED_DEFAULT_PENDING_OWNER_DECISION', register: rc.register, noPdfDefault: true, road: { units: rc.units, start: rc.start } });
    D[rc.id] = { default_scenario_id: rc.id + ':' + rc.start, default_label: lab(start), tier: start.tier, basis: rc.decision, pdf_recommended_default: 'no value (the plan prints no road of approach for these units)', rationale: start.why, scenarios: [], product_label: DELEGATED_NOTE,
      positions: rc.readings.map(r => ({ label: lab(r), tier: r.tier, stance: r.key === rc.start ? 'default' : 'selectable', reason_not_chosen: r.why_not_default || '' })) };
  }
  applyDelegatedDefaults(out, { conflicts: D });
  // a road conflict has no class (window, range, gap): the panel reads its readings (road, tier, page and words) and the reason each is not the starting view from these two fields
  for (const c of out) { c.noPdfDefault = true; c.options = c.options.filter(o => o.key !== PDF_KEY && o.key !== 'range'); c.delegated.positions = D[c.id].positions; c.delegated.panel = c.printed.values; const rc = rcs.find(r => r.id === c.id); c.delegated.cls = rc.class; c.delegated.clsWord = CLASS_WORD[rc.class] || rc.class; c.delegated.clsWhy = rc.class_why; }
  return out;
}
