// Fills the content-hash cache of the scenario behaviours (q456_lib.mjs BehaviourCache) for the whole of S*, so that the gates Q04, Q05 and Q06 read the behaviour of every scenario instead of recomputing it (about 0.19 s a scenario).
//   node tools/bt/gates/q456_warm.mjs [--part i/n] [--reverse]     part i of n takes the blocks whose number modulo n is i (run the parts as separate processes; a block is written only when every scenario of it is computed)
// The result is exactly what prepareScenarios computes: the same unitBehaviours, the same hashes; nothing is sampled.
import { buildProduct, buildScenarioSet, unitBehaviours, deltaOf, BehaviourCache, BLOCK, parseArgs, chunkOf } from './q456_lib.mjs';

const args = parseArgs(process.argv.slice(2)), part = chunkOf({ chunk: args.part }) || { i: 0, n: 1 };
const P = await buildProduct({ stage: false }), S = buildScenarioSet(P, {});
const first = S.list.find(s => s.id === 'delegated'); unitBehaviours(P.layer, first);
const cache = new BehaviourCache(P, S), nb = Math.ceil(S.list.length / BLOCK), t0 = Date.now(); let done = 0, kept = 0;
const order = Array.from({ length: nb }, (_, b) => b); if (args.reverse) order.reverse();      // --reverse: a second process of the same part works from the other end (a block already written is skipped; two processes writing the same block write the same bytes)
for (const b of order) {
  if (b % part.n !== part.i) continue;
  const ids = cache.ids(b);
  if (cache.load(b)) { kept++; continue; }
  for (const sc of S.list.slice(b * BLOCK, (b + 1) * BLOCK)) { if (sc.id === 'delegated') continue; cache.put(sc, deltaOf(unitBehaviours(P.layer, sc).hashes)); }
  if (!cache.load(b)) throw new Error('block ' + b + ' was not written (' + ids.length + ' scenarios)');
  done++; process.stderr.write('block ' + b + '/' + nb + ' written, ' + Math.round((Date.now() - t0) / 1000) + ' s, rss ' + Math.round(process.memoryUsage().rss / 1e6) + ' MB\n');
}
process.stderr.write('part ' + part.i + '/' + part.n + ': ' + done + ' blocks computed, ' + kept + ' already present, key dir ' + cache.dir + '\n');
