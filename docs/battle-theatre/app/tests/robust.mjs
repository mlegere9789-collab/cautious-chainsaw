// Round 10 (DEC-CIN10-2): a measuring step that survives the loss of its page. The step is run again on a fresh browser when the failure is the page's (a crash, a closed target, a destroyed context) and never when it is the
// test's own (an assertion, a timeout of the code under test): those are rethrown at once. At most `tries` runs; the last failure is thrown, so a frame that cannot be measured is a failure with its reason, never a skip.
export const crashed = e => /Target (page, context or browser has been )?(crashed|closed)|Browser has been closed|Page crashed|has been closed|Protocol error|Connection closed|Execution context was destroyed/i.test(String((e && e.message) || e));
export function makeRobust({ restart, say = () => { } }) {
  return async function robust(label, fn, tries = 3) {
    let err;
    for (let k = 0; k < tries; k++) {
      try { return await fn(); } catch (e) {
        err = e; if (!crashed(e) || k === tries - 1) break;
        say(`# ${label}: the page was lost (${String(e.message).split('\n')[0].slice(0, 80)}); fresh browser, restart ${k + 1} of ${tries - 1}`);
        try { await restart(); } catch (e2) { err = e2; if (!crashed(e2)) break; }
      }
    }
    throw err;
  };
}
