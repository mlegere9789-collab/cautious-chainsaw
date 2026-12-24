// Packs the Battle Theatre page shell (docs/battle-theatre/app) as a separate, drag-and-drop-able staging site.
//   node tools/bt/pack_theatre.mjs [--out deliver/bt-staging/dist] [--zip-dir deliver] [--no-zip]
// Emits a deterministic dist (same inputs -> same bytes, same zip, same hash): the shell plus the sibling files it can request at runtime. The files are found by a trace:
//   1. pages: app/index.html and every page of a static section (SECTIONS, e.g. app/roster): scripts, the import map, style sheets, images, links to other local pages;
//   2. modules: the import graph from the pages' scripts: static import, export-from, import('literal'), bare names through the import map, and computed imports with a literal
//      prefix (import('./ext/' + name): every module of that folder; a folder index that default-exports a list of names says which of them the page loads);
//   3. file addresses in the code: URLS.<key> + 'file' (also urls.<key>, template strings and `${URLS.<key>}folder/${id}.ext`), new URL('relative', import.meta.url), fetch('literal'),
//      new Worker('literal') and the like; an address that ends in '/' or stops at a placeholder takes the folder (or every file with that prefix, and only those with the printed ending);
//   4. style sheets: url(...) and @import;
//   5. folders that ship whole: SHIP_WHOLE (the shell's module folder, so no computed import can miss a module; every module in it is scanned like a loaded one), INCLUDE and
//      EXTRA_DIRS (data read through a base path the scan cannot follow) and the static sections; EXCLUDE (files of those folders that no page loads, and work folders such as rosters/data2/qa)
//      is applied to every one of these routes, an index file that names a path included: an excluded path is never added to the build and never scanned;
//   6. the load census (loadCensus): the syntax tree of every shipped module and inline script is read independently of the patterns above; every address the code loads is evaluated and compared with the
//      build, what is found missing is shipped and named in the notes, what cannot be placed is a finding (trace-report.json "loadCensus"; tests/bt-pack fails on it; `--census` prints it).
// What the trace cannot prove is checked by a REAL run (tools/bt/verify_staging.mjs) and listed by the trace itself: computed imports of an unknown form and file-like literals of loaded
// modules that are not in the build (tests/bt-pack keeps a reviewed list of both). The directory layout of docs/battle-theatre is kept (the shell resolves its siblings by relative
// URL). Rewritten on the way out: app/index.html (home links, noindex, build stamp) and the files of PROJECT (reduced to the fields the shell reads). Files matching WITHHELD are never
// shipped, are listed in MANIFEST.json and are reported by the real run. Nothing is uploaded or deployed by this tool.
// The copy audit (AUDIT_RE for the tools, the makers and the AI names; AUDIT_PROCESS for the words of the working process: workstream, shard, the working folder GOVERNANCE/horde, the task brief) runs on the finished dist. A build with hits exits 2, prints every line, and its zip is named gettysburg-BT-staging-<id>-AUDIT-HITS-<n>.zip: the plain
// name means "clean" and nothing else (the zips of earlier flagged builds are removed by the next pack; a clean zip never is). tools/bt/verify_staging.mjs does the whole honest run
// (snapshot, pack, static checks, browser walk of the dist and of the source, comparison); tests/bt-pack holds the self-tests of both tools.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import zlib from 'node:zlib'; import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';

const here = path.dirname(fileURLToPath(import.meta.url));
export const REPO = path.resolve(here, '../..');
export const BT = path.join(REPO, 'docs/battle-theatre');
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const posix = p => p.split(path.sep).join('/');

// folder keys of app/src/config.mjs, relative to docs/battle-theatre. The trace reads the keys from config.mjs itself (a new key is followed without a change here); this table is
// the fallback and is checked against config.mjs by the self-test.
export const URL_KEYS = { app: 'app/', proto: 'render/prototype/', gov: 'GOVERNANCE/', env: 'environment/', data: 'app/data/', hist: 'history/', structures: 'structures/', kit: 'kit/' };
// entry pages of the shell
export const PAGES = ['app/index.html'];
// loaded through a base path the literal scan cannot see (renderer: base + 'data/aerial.jpg', world: terrain.json / height.bin)
export const EXTRA_DIRS = ['render/prototype/data'];
// explicit include list (dynamic loads the scan cannot see; each entry is a folder or file under docs/battle-theatre, relative to it). Verified by tools/bt/verify_staging.mjs.
export const INCLUDE = ['app/data/audio3d', 'app/data/fx3d'];
// module folders that ship whole: a module the page reaches only through a computed import is then never missing. Modules in them that no page loads are scanned too (superset).
export const SHIP_WHOLE = ['app/src'];
// static sections beside the shell (pages with no build step). Shipped whole when the folder exists; every page, script, style sheet and index file in them is scanned.
export const SECTIONS = ['app/roster'];
// files of a shipped folder that no page of this build loads. Each entry says how that was found out: no shipped module names the file outside a comment (tests/bt-pack/pack.test.mjs
// checks it again on every run and fails when a module starts to name one), and the real run of 2026-11-13 (tools/bt/verify_staging.mjs, 227 requests, the whole theatre with figures,
// effects, sound, drawers and added layers) never asked for it. They are folders that ship whole because a loader names its folder (`new URL('../../data/audio3d/', import.meta.url)`,
// `URLS.data + 'fx3d/'`) and lists the files it needs by name; the rest of the folder is left out so that the zip holds what the page loads and nothing else. Listed in MANIFEST.json ("leftOut").
// An entry names a file or a FOLDER (every file under it). A path under an entry is refused by EVERY route of the trace (a page, an import, an address in the code, a folder address, a style sheet, an index
// file that names it, the census) before it is added to the build, so it is never shipped, never scanned for what it names in its turn, and never reached through an index that lists it. The census calls a
// load of such a path "excluded" (a finding: the page would answer 404), and MANIFEST.json lists the entry with the number of files that were refused, when any route reached it.
// rosters/data2/qa is of the second kind: not a folder that ships whole with a few files left out, but a WORK folder beside the roster data that no route may carry (request note bt-rosters-roster-qa-work-files.md;
// DD-ROS-QA-05): the page reads of the independent sample of the roster data, one verdict per page, the draw and its statistics, the claims check and the ledger of the derived texts. It is not roster data: no unit
// file, no entry of rosters/data2/INDEX.json and no page of the roster section names it (tests/bt-pack reads the real index for it), whether the section reads the index (the index route ships INDEX.json and
// the files it names) or takes the whole folder (`new URL('../../rosters/data2/', import.meta.url)`: everything but this folder ships). A summary of the sample for the roster page is a small file made elsewhere
// (app/roster/data/), never a file of this folder.
export const EXCLUDE = [
  { path: 'app/data/audio3d/documented-reports.json', why: 'not requested by any page of this build' },
  { path: 'app/data/audio3d/gaps.json', why: 'not requested by any page of this build' },
  { path: 'app/data/audio3d/measurements.json', why: 'not requested by any page of this build' },
  { path: 'app/data/audio3d/weapons-sound-map.json', why: 'not requested by any page of this build' },
  { path: 'rosters/data2/qa', why: 'a working folder beside the roster data, not roster data: no unit file, index entry or roster page names it' },
];
// not loaded by the shell today; listed in the manifest so the owner can see they were considered, never shipped
export const NOT_LOADED = ['GOVERNANCE/timeline_verified.jsonl', 'GOVERNANCE/decisions/conflict_defaults.json'];
// referenced by the shell but not shippable as they stand. Never copied into the build; listed in MANIFEST.json; the real run reports every link that reaches one (a failing check).
export const WITHHELD = [
  { id: 'register-entries', match: /^GOVERNANCE\/register\/.*\.md$/, pattern: 'GOVERNANCE/register/**/*.md',
    why: 'The working copies of the evidence-gap register entries are not part of this staging copy. The "Open register entry" links of the unit card and the event panel answer 404 in this build until a public copy of the entries exists.' },
];
// working files of which the shell reads only some fields: the build carries those fields and nothing else. The trace fails when a shipped module reads the file in a way not listed here.
export const PROJECT = [
  { path: 'GOVERNANCE/register_index.json', keep: ['id'], readers: [{ file: 'app/src/data.mjs', use: /register_index\.json'\)\)\.map\(r => r\.id\)/ }],
    why: 'The shell reads only the entry ids (to know which timeline rows have a register entry); the other fields of the working file are not part of this copy.' },
];
// computed imports the trace cannot resolve by itself, reviewed: { file: RegExp on the module path, arg: RegExp on the import() argument, covered: how the target is shipped }
export const KNOWN_COMPUTED = [];
// not shipped by a whole-folder rule (a direct reference by name or by ending still ships such a file)
const SKIP_IN_FOLDERS = /(^|\/)\.[^/]+$|\.(md|map|orig|bak|tmp|log)$|~$|\.(test|spec)\.[mc]?js$/i;
const CODE_EXT = /\.(mjs|js)$/i, FILE_EXT = 'json|jsonl|gz|bin|png|jpe?g|webp|gif|svg|glb|gltf|ktx2|wav|ogg|mp3|m4a|flac|wasm|csv|txt|geojson|css|html?|mjs|js|woff2?|ttf|otf|md';

export const IMPORT_RE = /(?<![\w$.'"`])(?:import|export)\s*(?:[^'";]*?\sfrom\s*)?['"]([^'"\n]+)['"]|(?<![\w$.])import\(\s*['"]([^'"\n]+)['"]\s*[),]/g;   // [1] static, [2] import('literal')
const IMPORT_CALL_RE = /(?<![\w$.])import\(\s*([^)]{0,200})/g;                                                                              // every import( call, classified below
const MODULE_NAME = /^(?:node:[\w/.-]+|(?:@[\w.-]+\/)?[\w.-]+(?:\/[\w./-]+)*)$/;                                                             // a bare module name (anything else the pattern caught is not an import)
const URLS_CAT_RE = /\b(URLS|urls)\.([A-Za-z_]\w*)\s*\+\s*(?:(['"])([^'"]*)\3|`([^`]*)`)(\s*\+)?/g;                                         // URLS.data + 'file' | URLS.data + `figures3d/${name}.json` | URLS.data + 'tiles/' + z
const URLS_TPL_RE = /\$\{\s*(?:[\w$]+\.)*(URLS|urls)\.([A-Za-z_]\w*)\s*\}([^`]*)`/g;                                                       // `${URLS.gov}register/${id}.md`
const META_URL_RE = /new URL\(\s*(?:(['"])([^'"]*)\1|`([^`]*)`)\s*(\+[^,]*)?,\s*import\.meta\.url\s*\)/g;                                  // new URL('../../data/audio3d/', import.meta.url)
const DOC_REF_RE = /\b(fetch|new\s+(?:Shared)?Worker|new\s+Audio|addModule|importScripts|serviceWorker\.register)\(\s*(?:(['"])([^'"]*)\2|`([^`]*)`)\s*(\+)?/g;   // resolved against the page
const SRC_ASSIGN_RE = new RegExp(String.raw`\.(?:src|href)\s*=\s*(['"])([^'"]+\.(?:${FILE_EXT}))\1`, 'g');
const LITERAL_RE = new RegExp(String.raw`(['"\`])((?:\.{0,2}\/)?[\w@.-]+(?:\/[\w@.-]+)*\.(?:${FILE_EXT}))\1`, 'g');                           // a whole string that is a file path
export const CSS_URL_RE = /url\(\s*(['"]?)([^'")]+)\1\s*\)|@import\s+(['"])([^'"]+)\3/g;
const EXTERNAL = /^(?:[a-z][a-z0-9+.-]*:|\/\/|#)/i;

function walk(dir) { const o = []; for (const e of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1)) { const p = path.join(dir, e.name); if (e.isDirectory()) o.push(...walk(p)); else o.push(p); } return o; }
const isFile = p => { try { return fs.statSync(p).isFile(); } catch { return false; } };
const isDir = p => { try { return fs.statSync(p).isDirectory(); } catch { return false; } };
const cut = s => s.replace(/[?#].*$/, '');
// the literal part of a template: text before the first placeholder, text after the last one
function tpl(s) { const i = s.indexOf('${'); if (i < 0) return { prefix: s, suffix: '', hole: false }; const j = s.lastIndexOf('}'); return { prefix: s.slice(0, i), suffix: j > i ? s.slice(j + 1) : '', hole: true }; }
// URL keys as config.mjs declares them: `key: new URL('relative', here).href` with here = the folder of config.mjs
function readUrlKeys(root, fallback) {
  const keys = { ...fallback }, cfg = path.join(root, 'app/src/config.mjs'); if (!isFile(cfg)) return keys;
  for (const m of fs.readFileSync(cfg, 'utf8').matchAll(/^\s*([A-Za-z_]\w*):\s*new URL\('([^']+)',\s*here\)/gm)) { const rel = posix(path.relative(root, path.resolve(path.dirname(cfg), m[2]))); keys[m[1]] = rel === '' ? '' : rel + '/'; }
  return keys;
}
// names a folder index lists: `export default ['a.mjs', 'sub/b.mjs']` (null when the index does not have that shape)
function indexList(file) {
  if (!isFile(file)) return null; const m = /export\s+default\s*\[([\s\S]*?)\]/.exec(fs.readFileSync(file, 'utf8')); if (!m) return null;
  const body = m[1].replace(/\/\/[^\n]*|\/\*[\s\S]*?\*\//g, ''), names = [...body.matchAll(/(['"`])([^'"`]+)\1/g)].map(x => x[2]);
  return body.replace(/(['"`])[^'"`]*\1/g, '').replace(/[\s,]/g, '') === '' ? names : null;       // anything but string literals: not a plain list
}

export function trace(opts = {}) {
  const root = path.resolve(opts.root || BT), c = opts.cfg || {};
  const cfg = { pages: c.pages || PAGES, extraDirs: c.extraDirs || EXTRA_DIRS, include: c.include || INCLUDE, shipWhole: c.shipWhole || SHIP_WHOLE, sections: c.sections || SECTIONS, exclude: c.exclude || EXCLUDE,
    withheld: c.withheld || WITHHELD, project: c.project || PROJECT, knownComputed: c.knownComputed || KNOWN_COMPUTED, urlKeys: readUrlKeys(root, c.urlKeys || URL_KEYS) };
  const files = new Map(), problems = [], notes = [], withheld = new Map(), computed = [], literals = [], external = new Set(), importMap = new Map();
  const rel = abs => posix(path.relative(root, abs)), inRoot = abs => abs === root || abs.startsWith(root + path.sep);
  const reached = [], later = [], seenMod = new Map(), seenPage = new Set(), seenCss = new Set(), seenJson = new Set(), pageDirs = new Set();
  // EXCLUDE: a file or folder that no route may carry. The refusal is made here, where every route ends, so an excluded file is not shipped, not scanned for what it names, and not followed through an index.
  const exPath = e => (typeof e === 'string' ? e : e.path).replace(/\/+$/, ''), keptOut = new Map();     // entry path -> the files a route asked for and the build refused
  const excludedBy = r => cfg.exclude.find(e => { const d = exPath(e); return r === d || r.startsWith(d + '/'); });
  const ship = (abs, why) => {
    if (!inRoot(abs)) { notes.push(`outside the packed folder, not shipped: ${rel(abs)} (${why})`); return false; }
    const r = rel(abs); for (const w of cfg.withheld) if (w.match.test(r)) { if (!withheld.has(w.id)) withheld.set(w.id, { id: w.id, pattern: w.pattern, why: w.why, files: new Set(), referencedBy: new Set() }); const e = withheld.get(w.id); e.files.add(r); e.referencedBy.add(why); return false; }
    const ex = excludedBy(r); if (ex) { const d = exPath(ex); if (!keptOut.has(d)) keptOut.set(d, new Set()); keptOut.get(d).add(r); return false; }
    if (!files.has(abs)) files.set(abs, new Set()); files.get(abs).add(why); return true;
  };
  const follow = (abs, mode, why) => { if (CODE_EXT.test(abs)) (mode === 'reached' ? reached : later).push({ f: abs, mode, why }); else if (/\.css$/i.test(abs)) scanCss(abs, mode); else if (/\.html?$/i.test(abs) && mode === 'reached') scanPage(abs); };
  // a folder: every file in it (optionally only those with an ending); modules in it are scanned as 'shipped, not known to be loaded'
  const shipDir = (abs, why, suffix = '') => { let n = 0; for (const f of walk(abs)) { if (suffix ? !f.endsWith(suffix) : SKIP_IN_FOLDERS.test(rel(f))) continue; n++; if (ship(f, why) && CODE_EXT.test(f)) later.push({ f, mode: 'shipped', why }); } return n; };
  // a reference from code or markup. kind: 'file' (exact), 'prefix' (literal part of an address that continues with a computed part). severity: 'problem' | 'note' | null when it is missing
  const ref = (abs, why, { mode = 'reached', kind = 'file', suffix = '', missing = 'problem' } = {}) => {
    const miss = msg => { if (missing === 'problem' && mode === 'reached') problems.push(msg); else if (missing) notes.push(msg); return false; };
    if (kind === 'file') {
      if (isFile(abs)) { if (ship(abs, why)) follow(abs, mode, why); return true; }
      if (isDir(abs)) return shipDir(abs, why, suffix) > 0 || miss(`empty folder: ${rel(abs)} (${why})`);
      return miss(`missing: ${rel(abs)} (${why})`);
    }
    if (kind === 'folder') {         // the literal part of a computed address names a folder: its files are taken; an empty or absent folder has nothing to take yet
      if (!isDir(abs)) { notes.push(`folder of a computed address is not there: ${rel(abs)}/ (${why})`); return false; }
      if (shipDir(abs, why, suffix) === 0) notes.push(`nothing to take yet in ${rel(abs)}/${suffix ? ' (ending in ' + suffix + ')' : ''} (${why})`); return true;
    }
    const dir = path.dirname(abs), pre = path.basename(abs); if (!isDir(dir)) return miss(`missing folder: ${rel(dir)} (${why})`);
    let any = false; for (const f of walk(dir)) if (path.dirname(f) === dir && path.basename(f).startsWith(pre) && (!suffix || f.endsWith(suffix))) { any = true; if (ship(f, why)) follow(f, mode === 'reached' ? 'shipped' : mode, why); }
    return any || miss(`no file with prefix ${rel(abs)} (${why})`);
  };
  // an address printed in code: literal text, or a template / concatenation whose literal part is a prefix
  const address = (baseAbs, text, isTpl, concat, why, o) => {
    const t = isTpl ? tpl(text) : { prefix: text, suffix: '', hole: false }, q = cut(t.prefix), open = (t.hole || concat) && q === t.prefix;
    if (q === '' && !open) { notes.push(`base address used alone, nothing to follow (${why})`); return false; }
    if (q === '' && open) notes.push(`address with no literal part: the whole folder ${rel(baseAbs)}/ is taken${t.suffix ? ' (files ending in ' + t.suffix + ')' : ''} (${why})`);
    return ref(path.resolve(baseAbs, q), why, { ...o, kind: !open ? 'file' : q === '' || q.endsWith('/') ? 'folder' : 'prefix', suffix: open ? t.suffix : '' });
  };
  const inComment = (src, i) => { const ls = src.lastIndexOf('\n', i - 1) + 1, line = src.slice(ls, i); return /(^|[^:'"`])\/\/|^\s*\*|\/\*/.test(line); };

  function scanCode(src, file, mode, isModule = true) {
    const r = rel(file), dir = path.dirname(file), docDirs = [...pageDirs], fatal = mode === 'reached';
    if (isModule) {
      for (const m of src.matchAll(IMPORT_RE)) {
        const s = m[1] ?? m[2], dyn = m[1] == null, why = `import in ${r}`, cm = inComment(src, m.index);
        if (s.startsWith('.') || s.startsWith('/')) {
          if (s.startsWith('//')) { external.add(`${s} (${why})`); continue; }
          const abs = s.startsWith('/') ? path.join(root, cut(s)) : path.resolve(dir, cut(s));
          if (isFile(abs)) { if (!inRoot(abs)) { (fatal && !cm ? problems : notes).push(`import leaves the packed folder: ${s} in ${r}`); continue; } if (ship(abs, why)) follow(abs, mode, why); }
          else if (dyn || !fatal || cm) notes.push(`missing: ${rel(abs)} (${dyn ? 'import() with a literal name' : 'import'} in ${r}; the page copes only if that call is guarded)`);
          else problems.push(`missing: ${rel(abs)} (${why})`);
          continue;
        }
        if (/^https?:\/\//i.test(s)) { external.add(`${s} (${why})`); continue; }
        if (!MODULE_NAME.test(s)) continue;
        let t = importMap.get(s); if (!t) for (const [k, v] of importMap) if (k.endsWith('/') && s.startsWith(k)) { t = path.join(v, s.slice(k.length)); break; }
        if (t) { if (isFile(t)) { if (ship(t, `import map entry '${s}' used by ${r}`)) follow(t, mode, why); } else (fatal && !cm ? problems : notes).push(`missing: ${rel(t)} (import map entry '${s}' used by ${r})`); }
        else (fatal && !cm ? problems : notes).push(`'${s}' is imported by ${r} and the page's import map does not map it`);
      }
      for (const m of src.matchAll(IMPORT_CALL_RE)) {
        const arg = m[1].trim(), why = `computed import in ${r}`; let x;
        if (/^(['"])[^'"]*\1\s*(?:,|$)/.test(arg)) continue;                                                        // literal: IMPORT_RE
        if ((x = /^(['"])([^'"]*)\1\s*\+/.exec(arg)) || (x = /^`([^`$]*)\$\{/.exec(arg))) {
          const pre = x[2] ?? x[1], cm = inComment(src, m.index); if (!pre.startsWith('.')) { computed.push({ file: r, arg: arg.slice(0, 120), status: cm ? 'comment' : 'unresolved', why: 'the literal part is not a relative path' }); continue; }
          const abs = path.resolve(dir, pre);
          if (cm && !(pre.endsWith('/') ? isDir(abs) : isDir(path.dirname(abs)))) { computed.push({ file: r, arg: arg.slice(0, 120), status: 'comment' }); continue; }
          if (pre.endsWith('/') && isDir(abs)) {
            const idx = path.join(abs, 'index.mjs'), list = indexList(idx), all = walk(abs).filter(f => CODE_EXT.test(f) && !SKIP_IN_FOLDERS.test(rel(f)));
            const loaded = list ? list.map(n => path.resolve(abs, n)) : all;
            if (list) { if (ship(idx, `${why} (the list of ${rel(abs)}/)`)) follow(idx, mode, why); } else if (all.length) notes.push(`no plain list in ${rel(idx)}: every module of ${rel(abs)}/ counts as loaded (${r})`);
            for (const f of loaded) { if (isFile(f)) { if (ship(f, `${why} (${list ? 'listed by ' + rel(idx) : 'every module of ' + rel(abs) + '/'})`)) follow(f, mode, why); } else (fatal ? problems : notes).push(`missing: ${rel(f)} (listed by ${rel(idx)}, loaded by ${r})`); }
            for (const f of all) if (ship(f, `module of ${rel(abs)}/ (${why})`) && !loaded.includes(f) && f !== idx) later.push({ f, mode: 'shipped', why });
            computed.push({ file: r, arg: arg.slice(0, 120), status: 'folder', folder: rel(abs) + '/', index: list ? rel(idx) : null, modules: loaded.map(rel).sort() });
          } else if (pre.endsWith('/')) { notes.push(`folder of a computed import does not exist yet: ${rel(abs)}/ (${r})`); computed.push({ file: r, arg: arg.slice(0, 120), status: 'folder-missing', folder: rel(abs) + '/' }); }
          else { ref(abs, why, { mode, kind: 'prefix', missing: 'note' }); computed.push({ file: r, arg: arg.slice(0, 120), status: 'prefix', prefix: rel(abs) }); }
          continue;
        }
        if (/^`[^`$]*`/.test(arg)) { const s = arg.slice(1, arg.indexOf('`', 1)); if (s.startsWith('.')) ref(path.resolve(dir, s), why, { mode, missing: 'note' }); continue; }
        if (/^(?:\(?\s*)?(?:[\w$]+\.)*(?:URLS|urls)\.[A-Za-z_]\w*\s*\+\s*['"`]/.test(arg)) { computed.push({ file: r, arg: arg.slice(0, 120), status: 'address' }); continue; }   // URLS.proto + 'src/webgl2.mjs': followed below
        const known = cfg.knownComputed.find(k => k.file.test(r) && k.arg.test(arg));
        computed.push({ file: r, arg: arg.slice(0, 120), status: known ? 'reviewed' : inComment(src, m.index) ? 'comment' : 'unresolved', ...(known ? { covered: known.covered } : {}) });
      }
    }
    const keyBase = (obj, key, why) => { const b = cfg.urlKeys[key]; if (b == null) { (obj === 'URLS' && fatal ? problems : notes).push(`unknown ${obj} key ${key} in ${r}`); return null; } return path.join(root, b); };
    for (const m of src.matchAll(URLS_CAT_RE)) { const why = `${m[1]}.${m[2]} in ${r}`, base = keyBase(m[1], m[2], why); if (base) address(base, m[4] ?? m[5], m[4] == null, !!m[6], why, { mode, missing: inComment(src, m.index) ? 'note' : 'problem' }); }
    for (const m of src.matchAll(URLS_TPL_RE)) { const why = `${m[1]}.${m[2]} template in ${r}`, base = keyBase(m[1], m[2], why); if (base) address(base, m[3], true, false, why, { mode, missing: inComment(src, m.index) ? 'note' : 'problem' }); }
    for (const m of src.matchAll(META_URL_RE)) {
      const text = m[2] ?? m[3]; if (!/^\.\.?(\/|$)/.test(text)) { if (!EXTERNAL.test(text) && text !== '') address(dir, text, m[2] == null, !!m[4], `new URL in ${r}`, { mode, missing: 'note' }); continue; }
      address(dir, text === '.' ? './' : text, m[2] == null, !!m[4], `new URL in ${r}`, { mode, missing: inComment(src, m.index) ? 'note' : 'problem' });
    }
    // addresses the browser resolves against the page (fetch('data/x.json'), new Worker('w.js')): tried against every page folder and the file's own folder; never a problem by itself
    const docRef = (text, isTpl, concat, why) => { if (EXTERNAL.test(text)) { if (/^https?:|^\/\//i.test(text)) external.add(`${text} (${why})`); return; } if (!/[/.]/.test(text)) return; let hit = false;
      for (const d of new Set([...docDirs, dir])) { const t = isTpl ? tpl(text) : { prefix: text, hole: false, suffix: '' }, q = cut(t.prefix), abs = text.startsWith('/') ? path.join(root, q) : path.resolve(d, q); if (q && (isFile(abs) || isDir(abs) || ((t.hole || concat) && isDir(path.dirname(abs))))) hit = address(text.startsWith('/') ? root : d, text.startsWith('/') ? text.slice(1) : text, isTpl, concat, why, { mode, missing: null }) || hit; }
      if (!hit) notes.push(`not found from any page folder: ${text.slice(0, 100)} (${why})`); };
    for (const m of src.matchAll(DOC_REF_RE)) docRef(m[3] ?? m[4], m[3] == null, !!m[5], `${m[1].replace(/\s+/g, ' ')}() in ${r}`);
    for (const m of src.matchAll(SRC_ASSIGN_RE)) docRef(m[2], false, false, `address assigned in ${r}`);
    if (fatal) { const specs = new Set(isModule ? [...src.matchAll(IMPORT_RE)].map(m => m[1] ?? m[2]) : []); for (const m of src.matchAll(LITERAL_RE)) if (!EXTERNAL.test(m[2]) && !specs.has(m[2])) literals.push({ literal: m[2], file: r, comment: inComment(src, m.index) }); }
  }
  function scanCss(file, mode = 'reached') {
    if (seenCss.has(file)) return; seenCss.add(file); const src = fs.readFileSync(file, 'utf8').replace(/\/\*[\s\S]*?\*\//g, ''), r = rel(file);
    for (const m of src.matchAll(CSS_URL_RE)) { const s = (m[2] ?? m[4]).trim(); if (EXTERNAL.test(s)) { if (/^https?:|^\/\//i.test(s)) external.add(`${s} (style sheet ${r})`); continue; } ref(s.startsWith('/') ? path.join(root, cut(s)) : path.resolve(path.dirname(file), cut(s)), `style sheet ${r}`, { mode }); }
  }
  const attr = (tag, name) => { const m = new RegExp(`\\b${name}\\s*=\\s*(?:"([^"]*)"|'([^']*)'|([^\\s>]+))`, 'i').exec(tag); return m ? (m[1] ?? m[2] ?? m[3]) : null; };
  function scanPage(file) {
    if (seenPage.has(file)) return; seenPage.add(file); if (!ship(file, 'page')) return;
    const html = fs.readFileSync(file, 'utf8').replace(/<!--[\s\S]*?-->/g, ''), r = rel(file), dir = path.dirname(file); pageDirs.add(dir);
    const local = (s, why, o = {}) => { if (s == null || s === '' || EXTERNAL.test(s)) { if (s && /^https?:|^\/\//i.test(s)) external.add(`${s} (${why})`); return; } const abs = s.startsWith('/') ? path.join(root, cut(s)) : path.resolve(dir, cut(s)); if (!inRoot(abs)) return notes.push(`leaves the packed folder: ${s} (${why})`); if (isDir(abs)) { const idx = path.join(abs, 'index.html'); return isFile(idx) ? scanPage(idx) : notes.push(`folder link without an index page: ${s} (${why})`); } if (/\.html?$/i.test(abs) && isFile(abs)) return scanPage(abs); ref(abs, why, o); };
    for (const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
      const type = (attr(m[1], 'type') || '').toLowerCase(), src = attr(m[1], 'src');
      if (type === 'importmap') { let j = null; try { j = JSON.parse(m[2]); } catch { problems.push(`import map of ${r} does not parse`); } for (const [k, v] of Object.entries({ ...(j && j.imports), ...Object.assign({}, ...Object.values((j && j.scopes) || {})) })) { if (EXTERNAL.test(v)) { external.add(`${v} (import map of ${r})`); continue; } const abs = v.startsWith('/') ? path.join(root, v) : path.resolve(dir, v); importMap.set(k, abs); if (!k.endsWith('/')) ref(abs, `import map of ${r} (${k})`, {}); else if (isDir(abs)) shipDir(abs, `import map of ${r} (${k})`); } continue; }
      if (src) local(src, `script of ${r}`); else if (!type || /module|javascript/.test(type)) scanCode(m[2], file, 'reached', type === 'module');
    }
    for (const m of html.matchAll(/<link\b([^>]*)>/gi)) { const h = attr(m[1], 'href'), relAttr = (attr(m[1], 'rel') || '').toLowerCase(); if (h && !/^(canonical|alternate|dns-prefetch|preconnect)$/.test(relAttr)) local(h, `${relAttr || 'link'} of ${r}`); }
    for (const m of html.matchAll(/<(?:img|source|audio|video|track|embed|iframe|input|object|use|image)\b([^>]*)>/gi)) { for (const a of ['src', 'poster', 'data', 'href', 'xlink:href']) { const v = attr(m[1], a); if (v) local(v, `${a} in ${r}`); } const ss = attr(m[1], 'srcset'); if (ss) for (const part of ss.split(',')) local(part.trim().split(/\s+/)[0], `srcset in ${r}`); }
    for (const m of html.matchAll(/<a\b([^>]*)>/gi)) { const h = attr(m[1], 'href'); if (h) local(h, `link in ${r}`, { missing: 'problem' }); }
    for (const m of html.matchAll(/<meta\b([^>]*)>/gi)) if (/refresh/i.test(attr(m[1], 'http-equiv') || '')) { const u = /url\s*=\s*['"]?([^'";]+)/i.exec(attr(m[1], 'content') || ''); if (u) local(u[1].trim(), `refresh in ${r}`); }
    for (const m of html.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>|\bstyle\s*=\s*"([^"]*)"/gi)) for (const u of (m[1] ?? m[2]).matchAll(CSS_URL_RE)) { const s = (u[2] ?? u[4]).trim(); if (!EXTERNAL.test(s)) local(s, `style in ${r}`); }
  }
  // an index file of a static section: every string in it that names a file of the site is followed (the per-unit files a page loads on demand)
  function scanJson(file, sectionRoot) {
    if (seenJson.has(file)) return; seenJson.add(file); let j; try { j = JSON.parse(fs.readFileSync(file, 'utf8')); } catch { return notes.push(`does not parse as JSON: ${rel(file)}`); }
    const re = new RegExp(String.raw`^(?:\.{0,2}\/)?[\w@.-]+(?:\/[\w@.-]+)*\.(?:${FILE_EXT})$`), r = rel(file), miss = new Set();
    const visit = v => { if (typeof v === 'string') { if (v.length < 300 && re.test(v)) { const hit = [path.dirname(file), sectionRoot].map(d => path.resolve(d, v)).find(isFile); if (hit) { if (inRoot(hit) && ship(hit, `listed in ${r}`) && /\.json$/i.test(hit)) scanJson(hit, sectionRoot); } else miss.add(v); } } else if (Array.isArray(v)) v.forEach(visit); else if (v && typeof v === 'object') Object.values(v).forEach(visit); };
    visit(j); if (miss.size) notes.push(`${miss.size} file name(s) in ${r} do not resolve beside it or in the section (e.g. ${[...miss].slice(0, 3).join(', ')})`);
  }

  // ---- 1. pages, 2. the modules they load
  for (const p of cfg.pages) { const abs = path.join(root, p); if (isFile(abs)) scanPage(abs); else problems.push(`missing: ${p} (page)`); }
  const sections = [];
  for (const s of cfg.sections) { const abs = path.join(root, s); if (!isDir(abs)) continue; const all = walk(abs).filter(f => !SKIP_IN_FOLDERS.test(rel(f))); sections.push({ path: s, files: all.length, pages: all.filter(f => /\.html?$/i.test(f)).map(rel) });
    for (const f of all) if (/\.html?$/i.test(f)) scanPage(f);
    for (const f of all) { if (!ship(f, `section ${s}`)) continue; if (CODE_EXT.test(f)) reached.push({ f, mode: 'reached', why: `section ${s}` }); else if (/\.css$/i.test(f)) scanCss(f); }
    for (const f of all) if (/\.json$/i.test(f)) scanJson(f, abs);
  }
  const drain = q => { while (q.length) { const { f, mode } = q.shift(); const was = seenMod.get(f); if (was === 'reached' || was === mode) continue; seenMod.set(f, mode); if (!isFile(f)) continue; scanCode(fs.readFileSync(f, 'utf8'), f, mode, true); } };
  drain(reached);
  // ---- 5. folders that ship whole; then the modules that are shipped without being known to be loaded (their own references are followed too: a superset)
  for (const d of cfg.shipWhole) { const abs = path.join(root, d); if (isDir(abs)) shipDir(abs, `folder shipped whole: ${d}`); else problems.push(`missing: ${d} (SHIP_WHOLE)`); }
  for (const d of cfg.extraDirs) { const abs = path.join(root, d); if (isDir(abs)) shipDir(abs, 'EXTRA_DIRS'); else problems.push(`missing: ${d} (EXTRA_DIRS)`); }
  for (const d of cfg.include) { const abs = path.join(root, d); if (isDir(abs)) shipDir(abs, 'INCLUDE'); else if (isFile(abs)) ship(abs, 'INCLUDE'); else problems.push(`missing: ${d} (INCLUDE)`); }
  for (let guard = 0; (reached.length || later.length) && guard < 1e4; guard++) { drain(reached); const l = later.splice(0); drain(l); }
  // ---- index files of a section's data that live OUTSIDE the section (rosters/data2/INDEX.json): a JSON file that code or a page of a section loads is followed like the section's own index files,
  // so that the per-unit files its entries name (the ones the page loads on demand) ship too. Names are resolved beside the index file.
  for (let again = true, guard = 0; again && guard < 20; guard++) {
    again = false;
    for (const [abs, whys] of [...files]) if (/\.json$/i.test(abs) && !seenJson.has(abs) && [...whys].some(w => cfg.sections.some(sec => w.includes(' in ' + sec + '/')))) { const n = files.size; scanJson(abs, path.dirname(abs)); if (files.size > n) again = true; }
  }
  // ---- 6. the census (loadCensus, below): the syntax tree of every shipped module is read once more, independently of the patterns above. What it evaluates to a file, a folder or a name prefix that is
  // in the repository and not in the build is shipped now and named in the notes (the patterns are then behind the code); what it cannot place stays in the result for the report and the self-tests.
  const censusArgs = () => ({ root, files: [...files.keys()].map(rel), urlKeys: cfg.urlKeys, pages: [...seenPage].map(rel), leftOut: cfg.exclude.map(e => ({ path: typeof e === 'string' ? e : e.path })), withheld: cfg.withheld, known: c.knownLoads || KNOWN_LOADS });
  let census = loadCensus(censusArgs()); const byCensus = [];
  for (let round = 0; round < 6 && census.available; round++) {
    const miss = census.entries.filter(e => e.status === 'missing' && e.ship); if (!miss.length) break;
    const had = new Set(files.keys());
    for (const e of miss) ref(path.join(root, e.ship.path), `load census: ${e.how} in ${e.file}:${e.line}`, { mode: 'shipped', kind: e.ship.kind, suffix: e.ship.suffix || '', missing: null });
    for (let guard = 0; (reached.length || later.length) && guard < 1e4; guard++) { drain(reached); const l = later.splice(0); drain(l); }
    const added = [...files.keys()].filter(f => !had.has(f)); if (!added.length) break;
    for (const f of added) byCensus.push({ path: rel(f), why: [...files.get(f)].sort()[0] });
    census = loadCensus(censusArgs());
  }
  if (!census.available) problems.push(census.reason);
  const leftOut = [];       // the entries of EXCLUDE that some route reached, with the number of files that were refused (an entry no route reaches has nothing to leave out and is not listed)
  for (const e of cfg.exclude) { const d = exPath(e), n = keptOut.has(d) ? keptOut.get(d).size : 0; if (n) leftOut.push({ path: d, files: n, why: typeof e === 'string' ? '' : e.why || '' }); }
  const shippedByCensus = byCensus.filter(x => files.has(path.join(root, x.path)));        // not the ones EXCLUDE refused
  if (shippedByCensus.length) notes.push(`${shippedByCensus.length} file(s) are in the build because the load census found a load of them that the patterns of the trace do not follow (extend the patterns): ${shippedByCensus.slice(0, 6).map(x => x.path).join(', ')}${shippedByCensus.length > 6 ? ', ...' : ''}`);
  // ---- working files that are shipped reduced: every shipped module that names one must be a listed reader, reading it the listed way
  const projected = [];
  for (const p of cfg.project) { const abs = path.join(root, p.path); if (!files.has(abs)) continue; const base = path.basename(p.path); let ok = true;
    for (const f of files.keys()) { if (!/\.(mjs|js|html?)$/i.test(f)) continue; const src = fs.readFileSync(f, 'utf8'); if (!src.includes(base)) continue; const rd = p.readers.find(x => x.file === rel(f));
      if (!rd) { ok = false; problems.push(`${p.path} is shipped reduced to [${p.keep}] and ${rel(f)} names it: add the reader to PROJECT after checking which fields it reads`); }
      else if (!rd.use.test(src)) { ok = false; problems.push(`${p.path} is shipped reduced to [${p.keep}] and ${rel(f)} no longer reads it the listed way: review PROJECT`); } }
    if (ok) projected.push({ path: p.path, keeps: p.keep, why: p.why }); }
  // ---- file-like literals of loaded modules that the build does not contain (a base-path load the scan cannot follow would show up here)
  const shipped = [...files.keys()].map(rel).sort(), tails = new Set(); for (const r of shipped) { const seg = r.split('/'); for (let i = 0; i < seg.length; i++) tails.add(seg.slice(i).join('/')); }
  const held = new Set(); for (const w of withheld.values()) for (const r of w.files) { const seg = r.split('/'); for (let i = 0; i < seg.length; i++) held.add(seg.slice(i).join('/')); }
  const unshipped = new Map(); for (const l of literals) { const k = l.literal.replace(/^(?:\.{0,2}\/)+/, ''); if (tails.has(k)) continue; const id = `${k} in ${l.file}`; if (!unshipped.has(id)) unshipped.set(id, { literal: l.literal, file: l.file, comment: l.comment, withheld: held.has(k) }); }
  const why = {}; for (const [f, s] of files) why[rel(f)] = [...s].sort();
  return { root, files: shipped, leftOut, problems: [...new Set(problems)], notes: [...new Set(notes)].sort(), why, urlKeys: cfg.urlKeys,
    withheld: [...withheld.values()].map(w => ({ id: w.id, pattern: w.pattern, why: w.why, files: w.files.size, referencedBy: [...w.referencedBy].sort() })),
    projected, sections, pages: [...seenPage].map(rel).sort(), modules: { loaded: [...seenMod].filter(([, m]) => m === 'reached').map(([f]) => rel(f)).sort(), shippedOnly: [...seenMod].filter(([f, m]) => m === 'shipped' && files.has(f)).map(([f]) => rel(f)).sort() },
    computedImports: computed, unshippedLiterals: [...unshipped.values()].sort((a, b) => (a.file + a.literal < b.file + b.literal ? -1 : 1)), external: [...external].sort(), census, byCensus: shippedByCensus };
}

// ---- transforms of the files that differ from the repository copy
const STAMP_STYLE = 'position:fixed;left:8px;bottom:6px;z-index:2147483000;font:11px/1.3 ui-monospace,Menlo,Consolas,monospace;color:#c9c9d6;background:rgba(13,13,24,.72);padding:2px 7px;border-radius:4px;pointer-events:none';
export const stampHTML = v => `<div id="bt-build-stamp" style="${STAMP_STYLE}" aria-label="Build version">Battle Theatre staging build ${v}</div>`;
function transformIndex(html, v) {
  let o = html;
  const rep = (re, b, what) => { if (!re.test(o)) throw new Error('app/index.html no longer contains ' + what); o = o.replace(re, b); };
  rep(/<meta name="bt-home" content="[^"]*">/, '<meta name="bt-home" content="../">', 'the bt-home meta tag');
  rep(/(id="home-link"\s+href=")[^"]*"/, '$1../"', 'the home link');
  if (/<meta name="robots"/i.test(o)) rep(/<meta name="robots"[^>]*>/i, '<meta name="robots" content="noindex, nofollow">', 'the robots meta tag');
  else rep(/(<meta name="color-scheme"[^>]*>|<meta charset="[^"]*">)/, '$1\n<meta name="robots" content="noindex, nofollow">', 'a meta tag to put the robots tag after');
  rep(/<\/body>/, stampHTML(v) + '\n</body>', 'the end of the body');
  return o;
}
function projectJson(buf, keep, name) {
  const j = JSON.parse(buf.toString('utf8')); if (!Array.isArray(j)) throw new Error(name + ' is not a list: PROJECT cannot reduce it');
  return Buffer.from(JSON.stringify(j.map(e => Object.fromEntries(keep.filter(k => k in e).map(k => [k, e[k]])))) + '\n');
}
const rootIndex = v => `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><meta http-equiv="refresh" content="0; url=app/index.html"><link rel="canonical" href="app/index.html">
<title>Battle Theatre (staging)</title>
<style>:root{color-scheme:dark}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0d0d18;color:#e6e6f0;font:16px/1.5 system-ui,sans-serif}main{padding:16px;max-width:34rem}a{color:#8fb8ff}small{color:#9a9ab0}</style></head>
<body><main><h1>Battle Theatre</h1><p>This is a staging copy for testing. <a href="app/index.html">Open the Battle Theatre</a>.</p><small>Staging build ${v}</small></main></body></html>
`;
const HEADERS = `# Staging copy: keep out of search engines, always revalidate (Netlify serves a content ETag, so unchanged files return 304).
/*
  X-Robots-Tag: noindex, nofollow
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  Cache-Control: public, max-age=0, must-revalidate

/*.mjs
  Content-Type: text/javascript; charset=utf-8
/*.jsonl
  Content-Type: application/x-ndjson; charset=utf-8
/*.bin
  Content-Type: application/octet-stream
# No Cross-Origin-Opener-Policy / Cross-Origin-Embedder-Policy: the shell uses no SharedArrayBuffer and no cross-origin isolation.
`;
const TOML = `# Static site, no build step: drop the folder or the zip.
[build]
  publish = "."
[[redirects]]
  from = "/"
  to = "/app/index.html"
  status = 200
`;

// ---- publication filter: the shipped copy of a data file does not carry a member that names the program that made it
// A JSON member is removed from the SHIPPED copy only when the copy audit above would report it: `"generated": ...` (any value, the keys generated_at/_by/_on/_from too) and the keys of a maker
// group (built_by, made_with, generator, builder, build_script ...) whose value is a script path. The working files keep their members; nothing else in a file changes (text-level edit, then proved:
// the edited file parses and equals the parsed original with exactly those members taken out; any difference stops the pack). Every removal is listed in trace-report.json and counted in MANIFEST.json.
// A shipped module that reads such a key (`x.generated`, `x['builder']`) stops the pack: the filter must never take away what the page uses.
export const SCRUB_MAKER_MEMBERS = true;      // false: the maker members ship as they are and the copy audit reports them (delegated decision DD-STG-01)
const MAKER_KEY = /^(?:generated(?:_?(?:at|by|on|from))?|(?:built|made|produced|written|created|exported|compiled)[_ -]?(?:by|with)|generator|builder|build[_-]?(?:script|tool))$/i;
export const isMakerMember = (key, valueText) => MAKER_KEY.test(key) && (/^generated/i.test(key) ? !/^[{[]/.test(valueText) : /^"[^"\n]*(?:\/|\.(?:mjs|cjs|js|py|sh)\b)/.test(valueText));
const JSON_WS = /\s/;
/** The scalar members of a JSON text that `want(key, valueText)` accepts: [{ start, end, key, value }] (start: the quote that opens the key, end: just after the value). One pass; strings are skipped whole. */
export function jsonMembers(text, want) {
  const out = [], stack = [], n = text.length; let i = 0;
  const ws = () => { while (i < n && JSON_WS.test(text[i])) i++; };
  const str = () => { let j = i + 1; while (j < n && text[j] !== '"') { if (text[j] === '\\') j++; j++; } const t = text.slice(i, j + 1); i = j + 1; return t; };
  while (i < n) {
    const c = text[i];
    if (c === '{') { stack.push({ o: true, key: true }); i++; } else if (c === '[') { stack.push({ o: false }); i++; } else if (c === '}' || c === ']') { stack.pop(); i++; }
    else if (c === ',') { const t = stack[stack.length - 1]; if (t && t.o) t.key = true; i++; }
    else if (c === '"') {
      const t = stack[stack.length - 1];
      if (t && t.o && t.key) {
        const start = i, keyText = str(); ws(); if (text[i] !== ':') continue; i++; ws(); t.key = false;
        let value; if (text[i] === '"') value = str(); else if (/[-\dtfn]/.test(text[i] || '')) { let j = i; while (j < n && !/[\s,}\]]/.test(text[j])) j++; value = text.slice(i, j); i = j; } else continue;   // an object or array value: its members are met by the loop
        let key; try { key = JSON.parse(keyText); } catch { continue; }
        if (want(key, value)) out.push({ start, end: i, key, value });
      } else str();
    } else i++;
  }
  return out;
}
function dropMember(text, m) {      // the text without the member and without a comma it would leave dangling
  let k = m.end; while (k < text.length && JSON_WS.test(text[k])) k++;
  if (text[k] === ',') { k++; while (k < text.length && JSON_WS.test(text[k])) k++; return text.slice(0, m.start) + text.slice(k); }
  let j = m.start - 1; while (j >= 0 && JSON_WS.test(text[j])) j--;
  return text[j] === ',' ? text.slice(0, j) + text.slice(m.end) : text.slice(0, m.start) + text.slice(m.end);
}
const stripped = v => Array.isArray(v) ? v.map(stripped) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).filter(([k, x]) => !(x === null || typeof x !== 'object') || !isMakerMember(k, JSON.stringify(x))).map(([k, x]) => [k, stripped(x)])) : v;
/** Removes the maker members of one JSON (or JSON-lines) text. Returns { text, removed: [{ key, value }] }; throws when the result is not exactly the original minus those members. */
export function scrubMakerMembers(text, name = 'a file') {
  if (!/"(?:generated|built|made|produced|written|created|exported|compiled|generator|builder|build)/i.test(text)) return { text, removed: [] };
  const lines = /\.jsonl$/i.test(name) ? text.split('\n') : [text], removed = [];
  const out = lines.map(line => {
    let cur = line, guard = 0; if (!cur.trim()) return cur;
    for (;; guard++) {
      const m = jsonMembers(cur, isMakerMember)[0]; if (!m) break; if (guard > 500) throw new Error(`${name}: more than 500 maker members: the filter refuses`);
      removed.push({ key: m.key, value: m.value.slice(0, 120) }); cur = dropMember(cur, m);
    }
    if (guard) { let a, b; try { a = JSON.parse(line); b = JSON.parse(cur); } catch (e) { throw new Error(`${name}: the file does not parse after the maker members were removed (${e.message})`); } if (JSON.stringify(stripped(a)) !== JSON.stringify(b)) throw new Error(`${name}: the edit changed more than the maker members`); }
    return cur;
  });
  return { text: out.join('\n'), removed };
}

// ---- deterministic zip (stored order = sorted, fixed timestamp 1980-01-01, deflate level 9)
// Names that break on Windows or in a case-insensitive extraction (the same rules as tools/release/windows_zip_audit.py name_findings and collision_findings): reserved device names with or
// without an extension, a trailing dot or space, the characters < > : " | ? * \\ and control characters, an empty or dot component, a path over 240 UTF-16 units (260 minus a 20 character extraction
// folder), a depth over 32, a file over 100 MB (decimal), names that differ only by case, Unicode normalisation or a trailing dot/space, a name that is both a file and a folder. Returns the problems (empty: portable).
const WIN_RESERVED = new Set(['CON', 'PRN', 'AUX', 'NUL', ...Array.from({ length: 9 }, (_, i) => 'COM' + (i + 1)), ...Array.from({ length: 9 }, (_, i) => 'LPT' + (i + 1))]);
export function portableNameProblems(entries) {   // entries: [[name, byteLength]]
  const out = [], seen = new Map(), files = new Set(), dirs = new Set(), key = c => c.normalize('NFKC').toLowerCase().normalize('NFC').replace(/[. ]+$/, '');
  for (const [name, len] of entries) {
    const parts = name.split('/');
    if (name === '' || name.startsWith('/') || /^[A-Za-z]:/.test(name)) out.push(`${name}: empty or absolute path`);
    if (name.length > 240) out.push(`${name}: ${name.length} UTF-16 units is over 240`);
    if (parts.length > 32) out.push(`${name}: depth ${parts.length} is over 32`);
    if (len > 100e6) out.push(`${name}: ${len} bytes is over 100 MB`);
    for (const c of parts) {
      if (c === '' || c === '.' || c === '..') out.push(`${name}: empty or dot component`);
      else {
        if (WIN_RESERVED.has(c.split('.')[0].replace(/ +$/, '').toUpperCase())) out.push(`${name}: component "${c}" is a reserved device name`);
        if (/[. ]$/.test(c)) out.push(`${name}: component "${c}" ends in a dot or a space`);
        if (/[<>:"|?*\\\u0000-\u001f\u007f]/.test(c)) out.push(`${name}: component "${c}" has a character that Windows forbids`);
      }
    }
    files.add(name); for (let i = 1; i < parts.length; i++) dirs.add(parts.slice(0, i).join('/'));
    for (let i = 1; i <= parts.length; i++) { const pre = parts.slice(0, i).join('/'), k = parts.slice(0, i).map(key).join('/'); if (!seen.has(k)) seen.set(k, new Set()); seen.get(k).add(pre); }
  }
  for (const set of seen.values()) if (set.size > 1) out.push(`names that collide on a case-insensitive filesystem: ${[...set].sort().join(' | ')}`);
  for (const f of files) if (dirs.has(f)) out.push(`${f}: is both a file and a folder`);
  return out;
}

export function makeZip(entries) {   // entries: [{name, data}] sorted by caller
  const parts = [], central = []; let off = 0;
  for (const { name, data } of entries) {
    const nm = Buffer.from(name), raw = data, def = zlib.deflateRawSync(raw, { level: 9 }), useDef = def.length < raw.length, body = useDef ? def : raw, crc = zlib.crc32(raw);
    const lh = Buffer.alloc(30); lh.writeUInt32LE(0x04034b50, 0); lh.writeUInt16LE(20, 4); lh.writeUInt16LE(0x0800, 6); lh.writeUInt16LE(useDef ? 8 : 0, 8); lh.writeUInt16LE(0, 10); lh.writeUInt16LE(0x21, 12);
    lh.writeUInt32LE(crc, 14); lh.writeUInt32LE(body.length, 18); lh.writeUInt32LE(raw.length, 22); lh.writeUInt16LE(nm.length, 26); lh.writeUInt16LE(0, 28);
    parts.push(lh, nm, body);
    const ch = Buffer.alloc(46); ch.writeUInt32LE(0x02014b50, 0); ch.writeUInt16LE(20, 4); ch.writeUInt16LE(20, 6); ch.writeUInt16LE(0x0800, 8); ch.writeUInt16LE(useDef ? 8 : 0, 10); ch.writeUInt16LE(0, 12); ch.writeUInt16LE(0x21, 14);
    ch.writeUInt32LE(crc, 16); ch.writeUInt32LE(body.length, 20); ch.writeUInt32LE(raw.length, 24); ch.writeUInt16LE(nm.length, 28); ch.writeUInt32LE(0o100644 << 16 >>> 0, 38); ch.writeUInt32LE(off, 42);
    central.push(ch, nm); off += 30 + nm.length + body.length;
  }
  const cd = Buffer.concat(central), end = Buffer.alloc(22); end.writeUInt32LE(0x06054b50, 0); end.writeUInt16LE(entries.length, 8); end.writeUInt16LE(entries.length, 10); end.writeUInt32LE(cd.length, 12); end.writeUInt32LE(off, 16);
  return Buffer.concat([...parts, cd, end]);
}

// ---- copy audit: nothing in the shipped files may say how the site was made (GOVERNANCE/FINAL-ACCEPTANCE.md, copy audit rules)
// names of tools and makers; statements that a file was made by a tool; the word "agent" where it means a maker of the site (not a figure of the simulation, not a person of 1863);
// markers of internal notes. Case-insensitive. The words of the working process (a unit of work, a working folder) are AUDIT_PROCESS further down: hits of kind 'process'.
const AUDIT_KEY_GENERATED = String.raw`"generated(?:_?(?:at|by|on|from))?"\s*:`;
const AUDIT_KEY_MAKER = String.raw`"(?:(?:built|made|produced|written|created|exported|compiled)[_ -]?(?:by|with)|generator|builder|build[_-]?(?:script|tool))"\s*:\s*"[^"\n]*(?:\/|\.(?:mjs|cjs|js|py|sh)\b)`;
// Statements that name the program that made a file or a piece of data. Added 2026-11-14, after a read of the real shipped files showed forms that the rules above did not see: "Written to data/x.json by
// tools/y.mjs", "Derived from a.geojson by app/tools/build-z.mjs", "(built from the layers by tools/build-w.mjs)" (also when the comment wraps to the next line), "recomputed by build_kit_data.py", "(tools/build-gazetteer.mjs)",
// "(node tools/x.mjs writes this file)", `generated_by: '...'` in a module. A builder cited as the MAKER of something is a production note; a checker or a test cited as the method of a reading is evidence
// (counted for review by auditReview(), not failed). A program that SHIPS in the build is a part of the product ("the times are made per scenario by real.mjs"), not a maker of the site: lineHit() lets such a
// name pass (only in a module's own comments and strings; never for a maker key, a data or text file, or a path with tools/ in it). Case-insensitive; every part is a plain pattern so that other tools can read them (tools/bt/kit_evidence_lib.py reads AUDIT_RE).
const PROD_VERB = String.raw`(?:(?:auto-?|machine-)?generated|re-?generated|produced|built|re-?built|written|made|created|compiled|exported|derived|assembled|extracted|converted|recomputed)`;
const PROD_GAP = String.raw`(?:(?!\.\s)[^\n]){0,140}?`;                                                                  // up to 140 characters on the line, never across the end of a sentence (". ")
const PROD_SCRIPT = String.raw`(?:[\w.-]+\/)*[\w.-]+\.(?:py|mjs|cjs|js|sh)\b`;
export const AUDIT_PRODUCTION = [
  String.raw`\b${PROD_VERB}\b${PROD_GAP}\b(?:by|with|using|via)\s+(?:the\s+|a\s+|an\s+)?(?:${PROD_SCRIPT}|(?:[\w.-]+\/)*tools\/[\w./*-]+)`,           // <verb> ... by|with <script file, or anything under tools/>
  String.raw`\b(?:node|python3?)\s+${PROD_SCRIPT}[^.\n]{0,40}\b(?:writes|wrote|builds|generates|produces|makes|creates|regenerates|rebuilds)\b`,       // (node tools/x.mjs writes this file)
  String.raw`\b(?:written|generated|built|produced|exported)\s+(?:to|into)\b${PROD_GAP}\(\s*${PROD_SCRIPT}\s*\)`,                                         // written to data/x.json (build-x.mjs)
  String.raw`\(\s*(?:[\w.-]+\/)*(?:build|make|generate)[-_][\w.-]*\.(?:py|mjs|cjs|js|sh)\s*\)`,                                                          // a builder named by itself in brackets: (tools/build-x.mjs)
  String.raw`(?:^|[\s{,(])["']?(?:generated_by|generated_from|built_by|made_by|produced_by|written_by)["']?\s*:\s*["'][^"'\n]*(?:\/|\.(?:mjs|cjs|js|py|sh)\b)`, // generated_by: 'tools/x.mjs' (a key in code, quoted or not)
];
export const AUDIT_RE = new RegExp([
  String.raw`\b(claude|anthropic|chatgpt|openai|gpt-?\d|(?:large )?language models?|LLMs?|subagents?|sub-agents?|artificial intelligence|AI[- ](?:generated|assisted|written|made|built|reviewed)|(?:generated|written|built|made|reviewed|authored) (?:by|with) (?:an? )?(?:AI|automated|machine))\b`,
  String.raw`\b(?:(?:auto-?|machine-)?generated|written|built|produced|made|derived|exported) (?:by|with|from) (?:the |a |an )?(?:(?:[\w.-]+\/)*tools\/|script|generator|build script|program)`,
  String.raw`\b(?:auto-?|machine-)?(?:generated|produced) (?:by|with|from) (?:the |a |an )?[\w./-]+\.(?:py|mjs|cjs|js|sh)\b`,
  AUDIT_KEY_GENERATED,
  AUDIT_KEY_MAKER,                                                                                                                                                              // a key that names the program that made the file: "built_by": "tools/build-x.mjs"
  ...AUDIT_PRODUCTION,                                                                                                                                                          // statements that name the program that made a file (above)
  String.raw`do not edit by hand|\bhand-edit`,
  String.raw`\b(?:earlier|previous|prior|another|research|review(?:ing)?|coding|scout|background|worker|parallel|automated|independent)[ -]agents?\b`,
  String.raw`\bagents?(?:'s|’s)?[ -](?:read|reads|reading|re-?read|trace[ds]?|tracing|recommendations?|recommend(?:s|ed)?|propos(?:es|ed|al)|found|finds|findings?|pass(?:es)?|runs?|ran|sessions?|briefs?|reports?|reported|notes?|noted|wrote|output|lookups?|search(?:es|ed)?|check(?:s|ed)?|verified|review(?:s|ed)?|extract(?:s|ed|ion)?|transcri(?:bed|ption)|summar(?:y|ies|i[sz]ed)|opened|fetched|could not|cannot|did not|was unable|decided|chose|judged|estimated|guess(?:ed)?)\b`,
  String.raw`\bby (?:an|the|another|each|one) agent\b`,
  String.raw`\bautomated (?:by|reads?|fetch(?:es|ing)?|lookups?|review(?:s|ers?)?|pass(?:es)?|sub-?agents?|agents?|sessions?|pipeline|research(?:ers?)?)\b`,
  String.raw`\bowner to confirm\b`,
].join('|'), 'i');
// the two letters as a word (case-sensitive, between spaces or punctuation)
export const AUDIT_CS_RE = /(?:^|[\s("'“‘>\[])(AI|A\.I\.)(?=$|[\s)."'”’,;:!?<\]])/;
// Words of the working process: how the work was divided and checked. The owner's rule keeps the way the site was made out of every shipped file, and a unit of work ("workstream 6", "shard terrain-1", a folder of
// GOVERNANCE/horde, "the task brief", "in this round") says how it was made as much as a tool name does. Until 2026-11-16 these words were only COUNTED for review (AUDIT_REVIEW_RE) and a build whose files said "no source
// was opened by this workstream" in 20 lines of 7 files still got the clean name: a count that fails nothing is not a gate. They are hits now, read with the same line rules and the same reviewed allowances (AUDIT_ALLOW)
// as every other rule, and they are kept OUT of AUDIT_RE so that the tools that read AUDIT_RE (tools/bt/kit_evidence_lib.py, tests of other lanes) keep the rules they were written against; a tool that wants the same
// strictness reads AUDIT_PROCESS_RE too (request note bt-spec-health-process-words-*.md). Every part is a plain pattern. What stays a count (auditReview): the words the product also uses in another sense (a render
// "pass", "this session" of a page, the plain word "horde") and the labels of identifiers (ws6, ws10, "Round 3").
export const AUDIT_PROCESS = [
  String.raw`\bworkstreams?(?![a-z])`,                                                                                 // "workstream 6", "this workstream"
  String.raw`\bshards?(?![a-z])`,                                                                                      // "shard terrain-1", "the shards' extraction" (a unit of work of the process)
  String.raw`\bhorde\/|\/horde\b`,                                                                                      // the working folder GOVERNANCE/horde/... (the plain word "horde" of a source stays a count)
  String.raw`\btask briefs?\b`,                                                                                         // "the task brief says evening"
  String.raw`\b(?:research|later|earlier|previous|prior|coding|working) sessions?\b`,                                   // a session of the work ("this session" and "1st Session" of Congress are not)
  String.raw`\b(?:in|during|for) this round\b`,                                                                         // "not located in this round", "unverified on a GPU in this round"
];
export const AUDIT_PROCESS_RE = new RegExp(AUDIT_PROCESS.join('|'), 'i');
// names that are searched in binary files too (image and audio metadata)
export const AUDIT_BIN_RE = /claude|anthropic|chatgpt|openai|midjourney|stable.diffusion/i;
// reviewed exceptions, decided one match at a time: { file: RegExp on the shipped path, match: RegExp on the matched word, before: RegExp on the text of the line in front of the match, after: RegExp on the text
// behind it, why }. A match is not a hit only when EVERY given part fits; any other match of the same line (and of the same file) is still one. Nothing here silences a file or a folder.
// The roster unit files (rosters/data2, gzip, one JSON row per line: [row number, "printed name", "rank", "printed remarks", page]) print men's names exactly as the registers of 1861-65 give them,
// and a man may be named Claude. A printed given name in the NAME field is data, not a statement about how the site was made (FINAL-ACCEPTANCE: "as the way the site was built"); the same word
// anywhere else in a row (remarks), in the header line of a file or in any page, style sheet or index file stays a hit.
const NAME_WORD = String.raw`(?:[A-Z][A-Za-z.'’-]*|[a-z]{1,3}\.?)`;                                                  // a printed name word: capitalised (or an initial), or a short particle (van, de, von, jr.)
export const AUDIT_ALLOW = [
  { file: /^rosters\/data2\/.+\.jsonl\.gz$/, match: /^Claude$/, before: new RegExp(String.raw`^\[\d+,"(?:${NAME_WORD},?\s+){0,4}$`), after: new RegExp(String.raw`^[.,]?(?:\s+${NAME_WORD},?){0,4}"`),
    why: 'a given name printed in the name field of a roster row (the second element of the row array); the row is never altered' },
  { file: /^rosters\/data2\/.+\.flags\.json\.gz$/, match: /^Claude$/, before: new RegExp(String.raw`"normalised_names":\[(?:"(?:[^"\\]|\\.)*",)*"(?:${NAME_WORD}\s+){0,3}$`), after: new RegExp(String.raw`^(?:\s+${NAME_WORD}){0,3}"`),
    why: 'the same printed given name, normalised ("Given Surname"), in the name list of a flag file' },
  // DEC-REGRESS-1 (2026-12-24, delegated, reversible): the two capital letters AI inside the NAME field of a roster row, or inside one entry of normalised_names, are the text layer of the printed register
  // (OCR; a second initial or a given name cut short: "Heury AI. Eddy", "Johu AI", "AI'Vev, James", "Jesse AI. Walker"), not the word. The same token in the remarks, the header line of a file, an index or any page stays a hit.
  { file: /^rosters\/data2\/.+\.jsonl\.gz$/, match: /^AI$/, before: new RegExp(String.raw`^\[\d+,"(?:${NAME_WORD},?\s+){0,4}$`), after: new RegExp(String.raw`^[.,'’]*(?:\s*${NAME_WORD},?){0,4}"`),
    why: 'OCR of a printed initial or given name in the name field of a roster row (DEC-REGRESS-1); the row is never altered' },
  { file: /^rosters\/data2\/.+\.flags\.json\.gz$/, match: /^AI$/, before: new RegExp(String.raw`"normalised_names":\[(?:"(?:[^"\\]|\\.)*",)*"(?:${NAME_WORD}\s+){0,3}$`), after: new RegExp(String.raw`^[.,'’]*(?:\s*${NAME_WORD}){0,3}"`),
    why: 'the same OCR token, normalised, in the name list of a flag file (DEC-REGRESS-1)' },
];
// Every word of the working process that the packer knows, as one list. Since 2026-11-16 most of them FAIL (AUDIT_PROCESS above); this list stays exported for the tools that read it (tests/photomatch-q16.test.mjs
// keeps a text clear of all of them) and is never shortened. What auditReview() only COUNTS, because the product also uses the word in another sense or because it is the label of an identifier, is AUDIT_REVIEW_ONLY.
export const AUDIT_REVIEW_RE = /\b(workstreams?|horde|shards?|task brief|research session|this session|later session|our pass|this pass)\b/gi;
const BINARY = /\.(jpe?g|png|bin|zip|webp|gif|glb|wav|ogg|mp3|m4a|flac|woff2?|ttf|otf|wasm|ktx2|pdf)$/i;
const AUDIT_RE_ALL = new RegExp(AUDIT_RE.source, 'gi'), AUDIT_CS_RE_ALL = new RegExp(AUDIT_CS_RE.source, 'g'), AUDIT_PROCESS_RE_ALL = new RegExp(AUDIT_PROCESS_RE.source, 'gi');
// The four statement forms of AUDIT_PRODUCTION (the fifth is a key). A statement that ends in the name of a program that ships in this build is about the product ("made per scenario by real.mjs"), not about its maker.
const PROD_STATEMENT_ALL = new RegExp(AUDIT_PRODUCTION.slice(0, 4).join('|'), 'gi'), PROD_STATEMENT = new RegExp(AUDIT_PRODUCTION.slice(0, 4).join('|'), 'i');
const AUDIT_MAKER_KEY = new RegExp([AUDIT_KEY_GENERATED, AUDIT_KEY_MAKER, AUDIT_PRODUCTION[4]].join('|'), 'i'), PROD_END = /(?:^|[\s/(])([\w.-]+\.(?:py|mjs|cjs|js|sh))\)?$/;
const shippedProgram = (word, shipped) => { if (!shipped || AUDIT_MAKER_KEY.test(word) || !PROD_STATEMENT.test(word) || /\btools\//.test(word)) return false; const t = PROD_END.exec(word); return !!(t && shipped.has(t[1])); };
// the hit of one line (one per line, as the count in the zip name says): the first match that no reviewed allowance covers; the words of AUDIT_RE come before the two letters of AUDIT_CS_RE. A match the
// allowances cover does not hide a later match of the same line. start = where the matched word begins in the line. shipped = the file names of the build (a program that ships is not a maker of the site).
function lineHit(L, rel, extra = {}, shipped = null) {
  for (const [re, kind] of [[AUDIT_RE_ALL, null], [AUDIT_PROCESS_RE_ALL, 'process'], [AUDIT_CS_RE_ALL, null]]) {
    re.lastIndex = 0; let m;
    while ((m = re.exec(L))) {
      if (m[0] === '') { re.lastIndex++; continue; }
      const word = (m[1] && m[0].length <= 4 ? m[1] : m[0]).trim(), start = m[1] && m[0].length <= 4 ? m.index + m[0].length - m[1].length : m.index;
      if (AUDIT_ALLOW.some(a => a.file.test(rel) && (!a.match || a.match.test(word)) && (!a.before || a.before.test(L.slice(0, start))) && (!a.after || a.after.test(L.slice(start + word.length))))) continue;
      if (shippedProgram(word, shipped)) continue;
      return { file: rel, line: 0, match: word, text: L.slice(Math.max(0, m.index - 50), m.index + 80), ...(kind ? { kind } : {}), ...extra };
    }
  }
  return null;
}
// a production statement that wraps onto the next line of a comment ("(data/x.json, built by" / "// tools/build-y.mjs from ..."): the end of the line and the start of the next one (comment marks cut) are read as one;
// only a match that crosses the line end counts here, everything else is lineHit's
const stripLead = s => s.replace(/^\s*(?:\/\/+|\/\*+|\*+|#+)?\s*/, '');
function wrapHit(L, next, rel, extra = {}, shipped = null) {
  const tail = L.slice(-200), joined = tail + ' ' + stripLead(next).slice(0, 200); PROD_STATEMENT_ALL.lastIndex = 0; let m;
  while ((m = PROD_STATEMENT_ALL.exec(joined))) {
    if (m[0] === '') { PROD_STATEMENT_ALL.lastIndex++; continue; }
    if (m.index >= tail.length || m.index + m[0].length <= tail.length + 1) continue;
    const word = m[0].trim(); if (shippedProgram(word, shipped)) continue;
    return { file: rel, line: 0, match: word, text: joined.slice(Math.max(0, m.index - 50), m.index + 80), wrapped: true, ...extra };
  }
  return null;
}
/** The copy audit of a finished dist. `prefix` goes in front of every path: it audits a folder in place under the name it would have in a build (the roster data with 'rosters/data2/', so that the reviewed
 *  allowances that name that folder apply). A hit of kind 'process' is a word of the working process (AUDIT_PROCESS). */
export function audit(dist, { prefix = '' } = {}) {
  const all = walk(dist);
  return auditFiles(all, f => prefix + posix(path.relative(dist, f)), new Set(all.map(f => path.basename(f))));
}
/** The audit over a list of files: relOf(file) is the path the build gives the file, shippedNames the file names of the build (a program that ships is not a maker of the site). */
export function auditFiles(files, relOf, shippedNames) {
  const hits = [];
  for (const f of files) {
    const rel = relOf(f); if (AUDIT_RE.test(rel)) hits.push({ file: rel, where: 'name' }); else if (AUDIT_PROCESS_RE.test(rel)) hits.push({ file: rel, where: 'name', kind: 'process' });
    let buf = fs.readFileSync(f), gz = false;
    if (/\.gz$/i.test(f)) {       // a gzip file is opened: what is inside is shipped too (the roster unit files are .jsonl.gz)
      try { buf = zlib.gunzipSync(buf); gz = true; } catch (e) { hits.push({ file: rel, where: 'unreadable', match: 'gzip: ' + String(e.message).slice(0, 60) }); continue; }
    }
    if (BINARY.test(f) || (gz && buf.subarray(0, 8192).includes(0))) { const m = AUDIT_BIN_RE.exec(buf.toString('latin1')); if (m) hits.push({ file: rel, where: 'binary', match: m[0], ...(gz ? { gzip: true } : {}) }); continue; }
    const lines = buf.toString('utf8').split('\n'), prog = /\.(mjs|cjs|js|html?)$/i.test(f) ? shippedNames : null;      // only a program's own comments and strings can describe the product: a data or text file that names a program as its maker is a hit, shipped or not
    for (let i = 0; i < lines.length; i++) { const ex = gz ? { gzip: true } : {}, h = lineHit(lines[i], rel, ex, prog) || (i + 1 < lines.length ? wrapHit(lines[i], lines[i + 1], rel, ex, prog) : null); if (h) hits.push({ ...h, line: i + 1 }); }
  }
  return hits;
}
// paths of the repository's scripts cited in shipped text ("tools/bt/check_x.py", "app/tools/build-y.mjs"): a checker cited as the method of a reading is evidence, a builder cited as the maker of a file is
// a production note (the audit above catches the explicit forms); the rest is counted here so that the acceptance copy audit can rule on it
export const AUDIT_TOOLPATH_RE = /\b(?:docs\/battle-theatre\/)?(?:app\/)?tools\/[\w./-]+\.(?:mjs|cjs|py|js|sh)\b/g;
// What auditReview() still only counts (the acceptance review rules on it; it fails nothing): the plain word "horde" (a source may say it; the working folder GOVERNANCE/horde/ is a hit), "this session" of a page, a render
// "pass" ("this pass's data" of a shader), and the labels of identifiers: ws6, ws10 (lower case: the upper-case source ids of the library, WS9:..., are opaque ids of a source) and "Round 3".
export const AUDIT_REVIEW_ONLY = [['horde', /\bhorde\b(?!\/)(?<!\/horde)/gi], ['this session', /\bthis session\b/gi], ['our pass', /\bour pass\b/gi], ['this pass', /\bthis pass\b/gi], ['ws label', /\bws\d+[\w-]*/g], ['round label', /\bRound \d+\b/g]];
export function auditReview(dist) {
  const out = {}, add = (k, rel) => { const o = out[k] || (out[k] = { count: 0, files: {} }); o.count++; o.files[rel] = (o.files[rel] || 0) + 1; };
  for (const f of walk(dist)) { if (BINARY.test(f)) continue; const rel = posix(path.relative(dist, f)), text = fs.readFileSync(f, 'utf8'); for (const [k, re] of AUDIT_REVIEW_ONLY) for (const m of text.matchAll(re)) add(k, rel); for (const m of text.matchAll(AUDIT_TOOLPATH_RE)) add('tool path', rel); }
  return out;
}

// ---- independent census of the loads in the shipped code
// trace() reads the code with regular expressions, so it can only follow the forms it has a pattern for. This census reads the SYNTAX TREE of every shipped module and of the inline scripts of the
// pages (acorn, a declared devDependency of the repository) and lists every address the code loads, whatever the name of the function that loads it: (1) every string expression built on a folder key
// of config.mjs (`URLS.data + 'x.json'`, `${urls.kit}a/${id}.json`, `ctx.urls.data`, an alias `const U = URLS.data`, a destructured `const { data } = URLS`, `URLS['data']`), also when it is handed to a
// helper such as opt(...) or getJSON(...); (2) every call of the platform that loads something (fetch and the fetch functions that are passed in, new Worker / Audio / Request / EventSource, import(),
// importScripts, new URL(x, base), an assigned .src or .href with a literal part). Each address is evaluated as far as the code itself says (literals, templates, concatenation, a unique const, a
// function parameter, the module's own folder) and compared with the BUILD: resolved (a shipped file, or a shipped file with that folder or name prefix), plumbing (the address is a parameter of a helper:
// the callers are listed on their own), external, withheld on purpose (WITHHELD), reviewed (KNOWN_LOADS below, with the reason), or a finding: MISSING (in the repository, not in the build), DANGLING (not in the
// repository either), EXCLUDED (the code asks for a file that EXCLUDE leaves out), OUTSIDE (leaves the packed folder) and UNREVIEWED (a form this census cannot evaluate: someone must look at it).
// trace() runs it as its last step and SHIPS what it finds MISSING (the reason is recorded: "load census: ... in file:line", and the trace notes name every such file, because the patterns are then behind
// the code); the findings that remain are in trace-report.json ("loadCensus") and tests/bt-pack fails on them. Loads whose address comes from DATA (the file names in app/data/audio3d/sources.json)
// cannot be seen by any scan of code: they have their own tripwire in tests/bt-pack ("recorded sounds").
export const KNOWN_LOADS = [
  { file: /^app\/src\/fx-host\.mjs$/, arg: /^url \+ f$/, covered: 'the loader of the effects data: the one call that creates it passes URLS.data + "fx3d/" (listed on its own); the files of that folder that no page loads are in EXCLUDE' },
  { file: /^app\/src\/audio3d\/index\.mjs$/, arg: /^new URL\(name, baseUrl\)(?:\.href)?$/, covered: 'the sound data loader: the base is new URL("../../data/audio3d/", import.meta.url) in the caller (listed on its own); the files it asks for are in INCLUDE app/data/audio3d' },
  { file: /^app\/src\/audio3d\/loader\.mjs$/, arg: /^new URL\(s\.file, baseUrl\)(?:\.href)?$/, covered: 'the recorded sounds: the file names come from app/data/audio3d/sources.json; no page calls loadRecordings today (tests/bt-pack has the tripwire "recorded sounds")' },
  { file: /^render\/prototype\/src\/(?:webgl2|webgpu)\.mjs$/, arg: /^base \+ 'data\/aerial\.jpg'$/, covered: 'the shell always passes base: URLS.proto (src/render-host.mjs); the default "./" is the prototype page of the renderer; render/prototype/data ships whole (EXTRA_DIRS)' },
];
export const CENSUS_OK = new Set(['resolved', 'plumbing', 'external', 'withheld', 'reviewed', 'inline-data']);
const CENSUS_RAW = new Map();      // sha256 of a source (+ the folder keys) -> its raw loads: the parse is the slow part and the tests ask many times
const censusLib = (() => { let lib; return () => { if (lib === undefined) { try { const req = createRequire(import.meta.url); lib = { acorn: req('acorn'), walker: req('acorn-walk') }; } catch (e) { lib = { error: String(e.message).split('\n')[0] }; } } return lib; }; })();
const lit = s => ({ t: 'lit', s }), HOLE = { t: 'hole' }, MOD = { t: 'mod' };
/** The raw loads of one source text: [{ line, how, address, alts }] (alts = the alternatives the address can take; each is a list of parts: lit, base, mod, param, hole). Throws on a text that does not parse. */
function censusRaw(code, urlKeys) {
  const { acorn, walker } = censusLib(), ck = sha(Buffer.from(code)) + Object.keys(urlKeys).sort().join(','); if (CENSUS_RAW.has(ck)) return CENSUS_RAW.get(ck);
  let ast; try { ast = acorn.parse(code, { ecmaVersion: 'latest', sourceType: 'module', allowHashBang: true, locations: true }); } catch (e1) { ast = acorn.parse(code, { ecmaVersion: 'latest', sourceType: 'script', allowHashBang: true, locations: true }); }
  const txt = n => code.slice(n.start, n.end).replace(/\s+/g, ' ').trim(), has = k => Object.prototype.hasOwnProperty.call(urlKeys, k), raw = [], seen = new Map();
  const cross = (A, B) => { const o = []; for (const a of A) for (const b of B) { o.push([...a, ...b]); if (o.length > 12) return o; } return o; };
  const fnParams = fn => { const o = new Set(); const add = p => { if (!p) return; if (p.type === 'Identifier') o.add(p.name); else if (p.type === 'AssignmentPattern') add(p.left); else if (p.type === 'RestElement') add(p.argument); else if (p.type === 'ObjectPattern') p.properties.forEach(q => add(q.value || q.argument)); else if (p.type === 'ArrayPattern') p.elements.forEach(add); }; fn.params.forEach(add); return o; };
  const decl = new Map(), keyAlias = new Map();
  const isKeyHolder = o => o && ((o.type === 'Identifier' && /^(URLS|urls)$/.test(o.name)) || (o.type === 'MemberExpression' && !o.computed && /^(URLS|urls)$/.test(o.property.name)));
  const baseKey = n => { if (!n || n.type !== 'MemberExpression' || !isKeyHolder(n.object)) return null; const k = n.computed ? (n.property.type === 'Literal' ? String(n.property.value) : null) : n.property.name; return k && has(k) ? k : null; };
  walker.fullAncestor(ast, (n, _s, anc) => {
    if (n.type !== 'VariableDeclarator') return;
    if (n.id.type === 'Identifier') { if (!decl.has(n.id.name)) decl.set(n.id.name, []); decl.get(n.id.name).push({ init: n.init, anc: anc.slice(0, -1) }); }
    else if (n.id.type === 'ObjectPattern' && isKeyHolder(n.init)) for (const p of n.id.properties) if (p.type === 'Property' && p.key.type === 'Identifier' && p.value.type === 'Identifier' && has(p.key.name)) keyAlias.set(p.value.name, p.key.name);
  });
  const enclosing = anc => anc.filter(a => /Function/.test(a.type)).reverse();
  function ev(n, anc, depth = 0) {          // the alternatives of an expression
    if (!n || depth > 8) return [[HOLE]];
    switch (n.type) {
      case 'Literal': return typeof n.value === 'string' ? [[lit(n.value)]] : [[HOLE]];
      case 'TemplateLiteral': { let a = [[]]; n.quasis.forEach((q, i) => { a = cross(a, [[lit(q.value.cooked ?? '')]]); if (n.expressions[i]) a = cross(a, ev(n.expressions[i], anc, depth + 1)); }); return a; }
      case 'BinaryExpression': return n.operator === '+' ? cross(ev(n.left, anc, depth + 1), ev(n.right, anc, depth + 1)) : [[HOLE]];
      case 'AwaitExpression': case 'ChainExpression': return ev(n.argument || n.expression, anc, depth + 1);
      case 'ConditionalExpression': return [...ev(n.consequent, anc, depth + 1), ...ev(n.alternate, anc, depth + 1)];
      case 'LogicalExpression': return n.operator === '&&' ? ev(n.right, anc, depth + 1) : [...ev(n.right, anc, depth + 1), ...ev(n.left, anc, depth + 1)];
      case 'MetaProperty': return [[MOD]];
      case 'MemberExpression': {
        if (n.object.type === 'MetaProperty' && !n.computed && n.property.name === 'url') return [[MOD]];
        const k = baseKey(n); if (k) return [[{ t: 'base', key: k }]];
        if (!n.computed && /^(href|pathname)$/.test(n.property.name)) return ev(n.object, anc, depth + 1);
        return [[HOLE]];
      }
      case 'NewExpression': if (n.callee.type === 'Identifier' && n.callee.name === 'URL' && n.arguments.length) { const rel = ev(n.arguments[0], anc, depth + 1); return n.arguments[1] ? cross(ev(n.arguments[1], anc, depth + 1), rel) : rel; }
        if (n.callee.type === 'Identifier' && n.callee.name === 'Request' && n.arguments.length) return ev(n.arguments[0], anc, depth + 1); return [[HOLE]];
      case 'CallExpression': if (n.callee.type === 'Identifier' && n.callee.name === 'String' && n.arguments.length === 1) return ev(n.arguments[0], anc, depth + 1); return [[HOLE]];
      case 'Identifier': {
        for (const f of enclosing(anc)) if (fnParams(f).has(n.name)) return [[{ t: 'param', name: n.name }]];
        if (keyAlias.has(n.name)) return [[{ t: 'base', key: keyAlias.get(n.name) }]];
        const d = decl.get(n.name); if (d && d.length === 1 && d[0].init) return ev(d[0].init, d[0].anc, depth + 1);
        return [[HOLE]];
      }
      default: return [[HOLE]];
    }
  }
  const note = (node, how, anc) => {         // node: the address expression
    const k = node.start + ':' + node.end; if (seen.has(k)) { const e = seen.get(k); if (!e.how.includes(how)) e.how += ', ' + how; return; }
    const e = { line: node.loc.start.line, how, address: txt(node).slice(0, 140), alts: ev(node, anc) }; seen.set(k, e); raw.push(e);
  };
  const LOADCALL = /^(fetch\w*|importScripts)$/;
  walker.fullAncestor(ast, (n, _s, anc) => {
    anc = anc.slice(0, -1);
    if (n.type === 'MemberExpression' && baseKey(n)) {          // (1) a string expression built on a folder key: evaluated once, at its outermost concatenation or template
      let top = n, i = anc.length - 1; while (i >= 0 && ((anc[i].type === 'BinaryExpression' && anc[i].operator === '+') || anc[i].type === 'TemplateLiteral' || anc[i].type === 'AwaitExpression')) { top = anc[i]; i--; }
      const parent = anc[i], aliasOnly = top === n && parent && ((parent.type === 'VariableDeclarator' && parent.init === n) || (parent.type === 'MemberExpression' && parent.object === n) || (parent.type === 'Property' && parent.shorthand));
      if (!aliasOnly) note(top, 'keyed address', anc.slice(0, i + 1));
    }
    let arg = null, how = null;                                   // (2) the calls of the platform that load something
    if (n.type === 'CallExpression') { const c = n.callee, nm = c.type === 'Identifier' ? c.name : c.type === 'MemberExpression' && !c.computed ? c.property.name : ''; if (LOADCALL.test(nm) || (c.type === 'MemberExpression' && /^(addModule|register)$/.test(nm) && /serviceWorker|audioWorklet|Worklet/i.test(txt(c.object)))) { arg = n.arguments[0]; how = nm + '()'; } }
    else if (n.type === 'NewExpression' && n.callee.type === 'Identifier') { const nm = n.callee.name; if (/^(Worker|SharedWorker|Audio|Request|EventSource)$/.test(nm)) { arg = n.arguments[0]; how = 'new ' + nm; } else if (nm === 'URL' && n.arguments.length >= 2) { arg = n; how = 'new URL(…, base)'; } }
    else if (n.type === 'ImportExpression') { if (n.source.type !== 'Literal') { arg = n.source; how = 'import()'; } }       // import('literal') is read and judged by trace() itself (a missing one is a note: the call may be guarded)
    else if (n.type === 'AssignmentExpression' && n.operator === '=' && n.left.type === 'MemberExpression' && !n.left.computed && /^(src|href)$/.test(n.left.property.name)) { if (ev(n.right, anc).some(a => a.some(x => (x.t === 'lit' && /[./]/.test(x.s)) || x.t === 'base'))) { arg = n.right; how = '.' + n.left.property.name + ' ='; } }
    if (arg && !(arg.type === 'Literal' && typeof arg.value !== 'string')) note(arg, how, anc);
  });
  CENSUS_RAW.set(ck, raw); return raw;
}
/**
 * The census of the loads of the shipped code against a build. files: the build's file list (paths under root). Returns { available, scanned, loads, counts, findings, entries, parseErrors }; findings are the entries whose
 * status is not in CENSUS_OK. An entry with status 'missing' carries `ship` ({ kind: 'file'|'folder'|'prefix', path, suffix }): what the build would need to hold the answer.
 */
export function loadCensus({ root = BT, files, urlKeys = URL_KEYS, pages = [], leftOut = [], withheld = WITHHELD, known = KNOWN_LOADS } = {}) {
  const lib = censusLib(); if (lib.error) return { available: false, reason: `the load census could not run: acorn is not installed (${lib.error}); run npm ci`, entries: [], findings: [], counts: {}, parseErrors: [] };
  root = path.resolve(root); const shippedList = [...new Set(files)], shipped = new Set(shippedList), pageDirs = pages.map(p => posix(path.dirname(p)));
  const statSync = r => { try { return fs.statSync(path.join(root, r)); } catch { return null; } }, exists = r => !!statSync(r), isDirRepo = r => { const s = statSync(r); return !!(s && s.isDirectory()); };
  const norm = r => posix(path.posix.normalize(r)).replace(/^\.\//, ''), entries = [], parseErrors = [];
  function target(full, open, suffix) {
    full = norm(full); if (full.startsWith('../') || full === '..') return { status: 'outside', detail: 'leaves the packed folder: ' + full };
    const probe = open ? full + 'x' + (suffix || '') : full;
    for (const w of withheld) if (w.match.test(probe)) return { status: 'withheld', detail: w.pattern, target: full };
    for (const e of leftOut) if (probe === e.path || probe.startsWith(e.path + '/')) return { status: 'excluded', detail: 'the code asks for a file that the build leaves out on purpose (EXCLUDE): ' + e.path, target: full };
    const dirLike = full === '' || full.endsWith('/');
    if (!open && !dirLike) {
      if (shipped.has(full)) return { status: 'resolved', target: full };
      if (isDirRepo(full)) return shippedList.some(f => f.startsWith(full + '/')) ? { status: 'resolved', target: full + '/' } : { status: 'missing', detail: 'a folder with nothing in the build', target: full, ship: { kind: 'file', path: full } };
      return exists(full) ? { status: 'missing', detail: 'in the repository, not in the build', target: full, ship: { kind: 'file', path: full } } : { status: 'dangling', detail: 'not in the repository', target: full };
    }
    if (shippedList.some(f => f.startsWith(full) && (!suffix || f.endsWith(suffix)))) return { status: 'resolved', target: full + '*' + (suffix || '') };
    const dir = dirLike ? full.replace(/\/$/, '') : posix(path.dirname(full)), kind = dirLike ? 'folder' : 'prefix';
    return dir === '' || dir === '.' || isDirRepo(dir) ? { status: 'missing', detail: 'nothing with that start is in the build', target: full + '*' + (suffix || ''), ship: { kind, path: full, suffix: suffix || '' } } : { status: 'dangling', detail: 'no such folder in the repository', target: full + '*' };
  }
  const tails = t => shippedList.some(f => f === t || f.endsWith('/' + t));
  function classify(parts, relFile) {
    const P = []; for (const x of parts) { if (x.t === 'lit') { if (x.s === '') continue; if (P.length && P[P.length - 1].t === 'lit') { P[P.length - 1] = lit(P[P.length - 1].s + x.s); continue; } } P.push(x); }
    if (!P.length) return { status: 'empty' };
    const head = P[0]; let i = 1, p = head.t === 'lit' ? head.s : ''; while (i < P.length && P[i].t === 'lit') { p += P[i].s; i++; }
    let open = i < P.length, suffix = open && P[P.length - 1].t === 'lit' ? P[P.length - 1].s : '';
    const q = p.search(/[?#]/); if (q >= 0) { p = p.slice(0, q); open = false; suffix = ''; }                  // 'x.json?v=' + build: the file is the part before the query
    if (head.t === 'base') return target((urlKeys[head.key] || '') + p, open, suffix);
    if (head.t === 'mod') return target(posix(path.dirname(relFile)) + '/' + p, open, suffix);
    if (head.t === 'lit') {
      if (/^(?:#|javascript:|mailto:|tel:|data:|blob:)/i.test(p)) return { status: 'inline-data' };
      if (/^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(p)) return { status: 'external', detail: p.slice(0, 80) };
      if (p === '') return { status: 'unknown' };
      if (p.startsWith('/')) return target(p.slice(1), open, suffix);
      const cands = [...new Set([...pageDirs, posix(path.dirname(relFile))])].map(d => target(d + '/' + p.replace(/[?#].*$/, ''), open, suffix));
      return cands.find(c => ['resolved', 'withheld', 'excluded'].includes(c.status)) || cands.find(c => c.status === 'missing') || cands[0] || { status: 'unknown' };
    }
    if (P.length === 1) return head.t === 'param' ? { status: 'plumbing', detail: 'parameter ' + head.name } : { status: 'unknown' };      // the address starts with a parameter or something unknown: a literal tail can still be looked for
    const tail = P[P.length - 1];
    if (tail.t === 'lit' && /[./]/.test(tail.s) && P.slice(1, -1).every(x => x.t === 'lit')) { const t = tail.s.replace(/[?#].*$/, ''); return tails(t) ? { status: 'resolved', detail: 'by its tail (the base is a parameter)', target: '*' + t } : { status: 'dangling', detail: 'no file of the build ends with ' + t, target: '*' + t }; }
    return { status: head.t === 'param' ? 'open-plumbing' : 'unknown' };
  }
  const rank = s => ({ missing: 6, dangling: 6, outside: 6, excluded: 6, 'open-plumbing': 4, unknown: 4, plumbing: 1, empty: 0 })[s] ?? 2;
  const scan = (code, relFile) => {
    let raw; try { raw = censusRaw(code, urlKeys); } catch (e) { parseErrors.push(`${relFile}: ${e.message}`); return; }
    for (const r of raw) {
      const res = r.alts.map(a => classify(a, relFile)); let worst = res[0]; for (const x of res) if (rank(x.status) > rank(worst.status)) worst = x; if (worst.status === 'empty') continue;
      let { status, detail } = worst; const bad = !CENSUS_OK.has(status);
      if (bad) { const k = known.find(k => k.file.test(relFile) && k.arg.test(r.address)); if (k) { status = 'reviewed'; detail = k.covered; } else if (status === 'unknown' || status === 'open-plumbing') status = 'unreviewed'; }
      entries.push({ file: relFile, line: r.line, how: r.how, address: r.address, status, ...(detail ? { detail } : {}), ...(worst.target ? { target: worst.target } : {}), ...(status === 'missing' && worst.ship ? { ship: worst.ship } : {}), alternatives: r.alts.length });
    }
  };
  for (const f of shippedList) if (/\.(mjs|js)$/i.test(f) && exists(f)) scan(fs.readFileSync(path.join(root, f), 'utf8'), f);
  for (const p of pages) { if (!exists(p)) continue; const html = fs.readFileSync(path.join(root, p), 'utf8').replace(/<!--[\s\S]*?-->/g, ''); for (const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) { const type = (/\btype\s*=\s*["']?([^"'\s>]+)/i.exec(m[1]) || [])[1] || ''; if (!/\bsrc\s*=/.test(m[1]) && m[2].trim() && (!type || /module|javascript/i.test(type))) scan(m[2], p); } }
  entries.sort((a, b) => a.file < b.file ? -1 : a.file > b.file ? 1 : a.line - b.line); const counts = {}; for (const e of entries) counts[e.status] = (counts[e.status] || 0) + 1;
  return { available: true, scanned: shippedList.filter(f => /\.(mjs|js)$/i.test(f)).length, pagesScanned: pages.length, parseErrors, loads: entries.length, counts, findings: entries.filter(e => !CENSUS_OK.has(e.status)), entries };
}

/** Where the bytes of a build are: { 'app/src': n, 'app/data': n, 'render/prototype': n, 'rosters/data2': n, ... } over the emitted files (app, render and rosters are split one level further). Sorted by size, largest first. */
export function sizeByFolder(emitted) {
  const sum = {}; for (const [r, b] of emitted) { const s = r.split('/'), k = s.length === 1 ? '(root files)' : ['app', 'render', 'rosters'].includes(s[0]) && s.length > 2 ? s[0] + '/' + s[1] : s[0]; sum[k] = (sum[k] || 0) + b.length; }
  return Object.fromEntries(Object.entries(sum).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)));
}
export function pack({ root = BT, out = path.join(REPO, 'deliver/bt-staging/dist'), zipDir = path.join(REPO, 'deliver'), zip = true, cfg } = {}) {
  root = path.resolve(root); const t = trace({ root, cfg }), { files, problems } = t; if (problems.length) throw new Error('trace problems:\n' + problems.join('\n'));
  const proj = new Map(t.projected.map(p => [p.path, p]));
  // the publication filter (above): the maker members of the data files. A key the shipped code reads would stop the pack.
  const scrub = new Map(); for (const r of files) if (SCRUB_MAKER_MEMBERS && /\.jsonl?$/i.test(r) && !proj.has(r)) { const x = scrubMakerMembers(fs.readFileSync(path.join(root, r), 'utf8'), r); if (x.removed.length) scrub.set(r, { buf: Buffer.from(x.text), removed: x.removed }); }
  { const keys = new Set([...scrub.values()].flatMap(x => x.removed.map(y => y.key))), code = files.filter(f => /\.(mjs|js|html?)$/i.test(f)).map(f => [f, fs.readFileSync(path.join(root, f), 'utf8').replace(/\/\*[\s\S]*?\*\/|(^|[^:'"`\\])\/\/[^\n]*/g, '$1')]);
    for (const k of keys) { const re = new RegExp(String.raw`(?:\.|\[\s*['"\`])${k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\b`); for (const [f, src] of code) if (re.test(src)) throw new Error(`the maker key "${k}" is removed from shipped data files and ${f} reads a property of that name: review SCRUB before packing`); } }
  const build = v => {
    const m = new Map();
    for (const r of files) { const b = fs.readFileSync(path.join(root, r)); m.set(r, r === 'app/index.html' ? Buffer.from(transformIndex(b.toString('utf8'), v)) : proj.has(r) ? projectJson(b, proj.get(r).keeps, r) : scrub.has(r) ? scrub.get(r).buf : b); }
    m.set('index.html', Buffer.from(rootIndex(v))); m.set('_headers', Buffer.from(HEADERS)); m.set('netlify.toml', Buffer.from(TOML)); return m;
  };
  // the version names the bytes of the build: every emitted file (with the stamp left blank), so two different builds never share a name
  const blank = build('00000000'), version = sha(Buffer.from([...blank.keys()].sort().map(r => r + ' ' + sha(blank.get(r))).join('\n'))).slice(0, 8), emitted = build(version);
  fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
  const manifest = { name: 'Battle Theatre staging', version, source: 'docs/battle-theatre', files: [...emitted].map(([r, b]) => ({ path: r, bytes: b.length, sha256: sha(b) })).sort((a, b) => a.path < b.path ? -1 : 1),
    scrubbed: [...scrub].map(([r, x]) => ({ path: r, members: x.removed.length })), notLoadedByShell: NOT_LOADED, leftOut: t.leftOut.map(l => ({ path: l.path, files: l.files, why: l.why })), withheld: t.withheld.map(w => ({ pattern: w.pattern, files: w.files, why: w.why })), reduced: t.projected.map(p => ({ path: p.path, keeps: p.keeps, why: p.why })) };
  emitted.set('MANIFEST.json', Buffer.from(JSON.stringify(manifest, null, 1) + '\n'));
  const names = [...emitted.keys()].sort();
  { const bad = portableNameProblems(names.map(n => [n, emitted.get(n).length])); if (bad.length) throw new Error(`${bad.length} name/size problem(s) that break on Windows or a drag-and-drop upload (tools/release/windows_zip_audit.py has the rules); first: ${bad[0]}`); }
  for (const n of names) { const p = path.join(out, n); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, emitted.get(n)); }
  const count = re => files.filter(f => re.test(f)).length;
  const res = { version, out, files: names.length, bytes: names.reduce((a, n) => a + emitted.get(n).length, 0), traced: files,
    counts: { modules: count(/^app\/src\/.*\.mjs$/), modulesLoaded: t.modules.loaded.length, appData: count(/^app\/data\//), sectionFiles: t.sections.reduce((a, s) => a + s.files, 0), renderer: count(/^render\//), other: files.length - count(/^app\/src\/.*\.mjs$/) - count(/^app\/data\//) - count(/^render\//) },
    trace: { notes: t.notes, withheld: t.withheld, projected: t.projected, sections: t.sections, pages: t.pages, modules: t.modules, computedImports: t.computedImports, unshippedLiterals: t.unshippedLiterals, external: t.external, why: t.why } };
  res.scrubbed = [...scrub].map(([r, x]) => ({ path: r, removed: x.removed })); res.bytesByFolder = sizeByFolder(emitted);
  res.audit = audit(out); res.auditReview = auditReview(out);
  res.census = t.census; res.byCensus = t.byCensus;
  if (zip) {   // a build that fails the copy audit never gets the clean name: the name says so (the owner decides what to do with it; GOVERNANCE/FINAL-ACCEPTANCE.md accepts only a clean one)
    const zbuf = makeZip(names.map(name => ({ name, data: emitted.get(name) }))), zn = `gettysburg-BT-staging-${version}${res.audit.length ? '-AUDIT-HITS-' + res.audit.length : ''}.zip`; fs.mkdirSync(zipDir, { recursive: true });
    fs.writeFileSync(path.join(zipDir, zn), zbuf); res.zip = path.join(zipDir, zn); res.zipBytes = zbuf.length; res.zipSha256 = sha(zbuf);
    fs.writeFileSync(res.zip + '.sha256', `${res.zipSha256}  ${zn}\n`);
    // zips of earlier builds that failed the audit are never worth keeping (a clean zip is: it may be in the owner's hands)
    for (const f of fs.readdirSync(zipDir)) if (/^gettysburg-BT-staging-[0-9a-f]{8}-AUDIT-HITS-\d+\.zip(\.sha256)?$/.test(f) && f !== zn && f !== zn + '.sha256') fs.rmSync(path.join(zipDir, f), { force: true });
  }
  res.clean = res.audit.length === 0;
  // the trace report sits beside the dist, never inside it
  const git = (() => { try { return execFileSync('git', ['rev-parse', '--short', 'HEAD'], { cwd: REPO, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(); } catch { return null; } })();   // for the reader of the report only: never part of the build, so the build stays a function of the files
  fs.writeFileSync(path.join(path.dirname(out), 'trace-report.json'), JSON.stringify({ built: { at: new Date().toISOString(), gitHead: git, root }, version, zip: res.zip ? path.basename(res.zip) : null, zipBytes: res.zipBytes, zipSha256: res.zipSha256, files: res.files, bytes: res.bytes, bytesByFolder: res.bytesByFolder, counts: res.counts, ...res.trace, scrubbed: res.scrubbed, audit: res.audit, auditReview: res.auditReview, loadCensus: res.census, shippedByCensus: res.byCensus }, null, 1) + '\n');
  return res;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url) && process.argv.includes('--census')) {      // node tools/bt/pack_theatre.mjs --census [--all]: the census of the loads, nothing is packed or written
  const t = trace(), c = t.census;
  if (!c.available) { console.error(c.reason); process.exit(3); }
  if (t.byCensus.length) console.log(`shipped by the census (the patterns of the trace did not follow them): ${t.byCensus.map(x => x.path).join(', ')}`);
  console.log(`load census: ${c.loads} loads in ${c.scanned} modules and ${c.pagesScanned} page(s): ${Object.entries(c.counts).map(([k, v]) => v + ' ' + k).join(', ')}; ${c.findings.length} finding(s); ${c.parseErrors.length} parse error(s)`);
  for (const e of c.entries) if (process.argv.includes('--all') || !['resolved', 'inline-data'].includes(e.status)) console.log(`${e.status.padEnd(10)} ${e.file}:${e.line} [${e.how}] ${e.address.slice(0, 100)}${e.detail ? ' => ' + e.detail.slice(0, 100) : ''}`);
  for (const e of c.parseErrors) console.error('parse error: ' + e);
  process.exit(c.findings.length || c.parseErrors.length ? 2 : 0);
}
else if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2), opt = k => { const i = a.indexOf(k); return i >= 0 ? path.resolve(a[i + 1]) : undefined; };
  const r = pack({ out: opt('--out'), zipDir: opt('--zip-dir'), zip: !a.includes('--no-zip') }), t = r.trace;
  const review = Object.fromEntries(Object.entries(r.auditReview).map(([k, v]) => [k, v.count]));
  console.log(JSON.stringify({ version: r.version, out: r.out, files: r.files, bytes: r.bytes, zip: r.zip, zipBytes: r.zipBytes, zipSha256: r.zipSha256, clean: r.clean, bytesByFolder: r.bytesByFolder, counts: r.counts, pages: t.pages.length, sections: t.sections.map(s => `${s.path} (${s.files} files)`),
    withheld: t.withheld.map(w => `${w.pattern}: ${w.files} files`), reduced: t.projected.map(p => p.path), computedImports: t.computedImports.filter(c => c.status !== 'address').map(c => `${c.status}: ${c.file}: ${c.arg}`),
    unshippedLiterals: t.unshippedLiterals.length, external: t.external, notes: t.notes.length, auditHits: r.audit.length, auditProcessWordHits: r.audit.filter(h => h.kind === 'process').length, wordsCountedForReview: review,
    loadCensus: r.census.available ? { loads: r.census.loads, ...r.census.counts, findings: r.census.findings.length } : r.census.reason }, null, 1));
  console.log('trace report: ' + path.join(path.dirname(r.out), 'trace-report.json'));
  if (r.census.available && r.census.findings.length) { console.error('LOAD CENSUS FINDINGS (a load of the shipped code that the build does not clearly answer; see "loadCensus" in the trace report):'); for (const e of r.census.findings) console.error(' ', `${e.status} ${e.file}:${e.line} [${e.how}] ${e.address.slice(0, 100)}${e.detail ? ' => ' + e.detail : ''}`); }
  if (r.audit.length) { console.error('COPY AUDIT HITS:'); for (const h of r.audit) console.error(' ', JSON.stringify(h)); console.error(`NOT AN ACCEPTABLE BUILD: ${r.audit.length} hit(s). ${r.zip ? 'The zip carries "-AUDIT-HITS-' + r.audit.length + '" in its name so that it is never taken for a clean one. ' : ''}Fix the source file named by each hit (or ask its owner), then pack again.`); process.exit(2); }
}
