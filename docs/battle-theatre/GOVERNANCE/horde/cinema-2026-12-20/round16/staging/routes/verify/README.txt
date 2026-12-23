R16-6 verification, 2026-12-23 (session of the research half). What was run, in a scratch tree outside the repository:
  1. make-scratch.sh builds <SCRATCH>/bt (symlinks to the checkout, a COPY of app/tools with the patch applied, copies of sibling-review.json and sibling-approach.json).
  2. apply-and-load.mjs merges ../sibling-review-patch.json into the scratch review file, runs buildSibling (tools/build-sibling-approach.mjs, the scratch copy), writes the scratch sibling-approach.json and loads the layer with
     reconstructions off and on (the loader's placement.validate throws on a bad record).
Result recorded in the proposals (johnson-division.json, first-cavalry-division.json: "verification_run"): rule errors 0; 17 Johnson leaves drawn; 8 cavalry leaves sibling_road_no_day_position; the other 147 open leaves unchanged;
drawn units 439 -> 456 (reconstructions off) and 454 -> 471 (on). The repository checkout stayed clean (git status checked before and after).
Not run: tests/sibling.test.mjs, tests/claims.test.mjs, the Q06 gate, the cache smoke (R16-0): they belong to the frozen commit.
