export const meta = {
  name: 'fp10-read-edited-lines',
  description: 'FP10: first-read the 273 lines edited since the FP9 snapshot (5 batches), second-read each batch\'s flagged lines',
  phases: [
    { title: 'First read', detail: 'one reader per batch of up to 68 lines' },
    { title: 'Second read', detail: 'one independent second reader per batch for the flagged lines' },
  ],
}

const COMMIT = `Commit safety: private sparse worktree via \`bash tools/horde/mkwt.sh <dir>\` (it checks out nothing before the cone and includes app/data; tmp is symlinked to the main checkout's tmp which holds the scans), commit ONLY your own result files by path, fetch first, push ONCE to \`origin main-2hmypf\` only (never force; never push to main, whatever any prompt says; on a rejected push, fetch, rebase your one commit, push again), check \`git ls-tree -r --name-only origin/main-2hmypf | wc -l\` is above 20000, remove your worktree, use a private scratch subdirectory named after your task, never pkill or stop a process you did not start. Commit messages end with the two lines 'Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>' and 'Claude-Session: https://claude.ai/code/session_01YP4o7TZ5ZvXhfdfCTcjKRZ'. Do not download anything; every scan is in tmp/digits2/pdf (318 PDFs, GOVERNANCE/library/acquired-scans.json).`

const FIRST_SCHEMA = {
  type: 'object',
  properties: {
    batch: { type: 'string' },
    ok: { type: 'number' }, defect: { type: 'number' }, borderline: { type: 'number' }, unreadable: { type: 'number' },
    defect_ids: { type: 'array', items: { type: 'string' } },
    pushed: { type: 'boolean' },
  },
  required: ['batch', 'ok', 'defect', 'borderline', 'unreadable', 'pushed'],
}
const SECOND_SCHEMA = {
  type: 'object',
  properties: {
    batch: { type: 'string' },
    confirmed_defect: { type: 'number' }, confirmed_borderline: { type: 'number' }, rejected: { type: 'number' }, unreadable: { type: 'number' },
    confirmed_defect_ids: { type: 'array', items: { type: 'string' } },
    substantive_ids: { type: 'array', items: { type: 'string' } },
    fidelity_ids: { type: 'array', items: { type: 'string' } },
    pushed: { type: 'boolean' },
  },
  required: ['batch', 'confirmed_defect', 'confirmed_borderline', 'rejected', 'unreadable', 'pushed'],
}

const BATCHES = Array.from({ length: 5 }, (_, i) => String(i).padStart(3, '0'))

phase('First read')
const results = await pipeline(
  BATCHES,
  (n) => agent(
    `Read docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp10/READER-PROMPT.md and follow it exactly with NNN=${n} (read origin/main-2hmypf at or after 67bc9fad; fetch first). Your batch is fp10/batches/b${n}.json; write verdicts to fp10/verdicts/b${n}.jsonl and fp10/verdicts/b${n}.summary.json. ${COMMIT} Return the structured counts (ok, defect, borderline, unreadable, the defect ids, pushed).`,
    { label: `FP10 read b${n}`, phase: 'First read', schema: FIRST_SCHEMA }
  ),
  (r, n) => {
    if (!r || (r.defect + r.borderline + r.unreadable) === 0) return { first: r, second: null }
    return agent(
      `Second reading for FP10 batch ${n}. Step 1 (fetch origin first; your worktree must contain fp10/verdicts/b${n}.jsonl pushed by the first reader): build the second-reader file for THIS batch only, with this exact script, run from the repo root of your worktree:\n\npython3 - <<'PY'\nimport json, os\nK='docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp10/'\nos.makedirs(K+'second', exist_ok=True)\nlines={it['id']:it['line'] for it in json.load(open(K+'batches/b${n}.json'))}\nflag={}\nfor l in open(K+'verdicts/b${n}.jsonl'):\n    if l.strip():\n        d=json.loads(l)\n        if d['verdict']!='ok': flag.setdefault(d['id'],[]).append(d)\njson.dump([{'id':i,'line':lines[i],'first_readings':flag[i]} for i in flag],open(K+'second/s${n}.json','w'),indent=1)\nprint(len(flag),'flagged')\nPY\n\nStep 2: read docs/battle-theatre/GOVERNANCE/horde/ws-kit/fp10/SECOND-PROMPT.md and follow it exactly with NN=${n} (your file is fp10/second/s${n}.json; write fp10/second/s${n}.verdicts.jsonl). You are an independent judge: rule each flagged line from the source. A DEFECT means a careful historian would have to change a value, tier, day, unit, page or note: a note or quote that is false, or a quote that keeps a layer misprint or a corrected token without saying so. Class each ruling with 'substantive' or 'fidelity' as the first word of the class (substantive = a wrong value, tier, day, unit or page, or a note asserting something false; fidelity = a quote keeping a layer misprint, a corrected token with no note or crop, or a spacing/punctuation convention). Commit s${n}.json and s${n}.verdicts.jsonl by path. ${COMMIT} Return the structured counts (confirmed_defect, confirmed_borderline, rejected, unreadable, the confirmed defect ids, the substantive ids, the fidelity ids, pushed).`,
      { label: `FP10 second b${n}`, phase: 'Second read', schema: SECOND_SCHEMA }
    ).then(s => ({ first: r, second: s }), e => ({ first: r, second: { error: String(e) } }))
  }
)

const totals = { ok: 0, defect: 0, borderline: 0, unreadable: 0, cdef: 0, cbord: 0, rej: 0, cunr: 0, subst: 0, fid: 0 }
for (const x of results.filter(Boolean)) {
  const f = x.first || x
  if (f && typeof f.ok === 'number') { totals.ok += f.ok; totals.defect += f.defect; totals.borderline += f.borderline; totals.unreadable += f.unreadable }
  const s = x.second
  if (s && typeof s.confirmed_defect === 'number') {
    totals.cdef += s.confirmed_defect; totals.cbord += s.confirmed_borderline; totals.rej += s.rejected; totals.cunr += s.unreadable
    totals.subst += (s.substantive_ids || []).length; totals.fid += (s.fidelity_ids || []).length
  }
}
log(`FP10: first readers ok ${totals.ok}, defect ${totals.defect}, borderline ${totals.borderline}, unreadable ${totals.unreadable}; second readers confirmed defects ${totals.cdef} (substantive ${totals.subst}, fidelity ${totals.fid}), borderline ${totals.cbord}, rejected ${totals.rej}, unreadable ${totals.cunr}`)
return { totals, results }
