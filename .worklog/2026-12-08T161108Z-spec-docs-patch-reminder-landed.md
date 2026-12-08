**Their words:**

while you wait for the round 3 review: prepare a docs only patch for notes/spec.md. the open boxes that are review edges become one plain known edges list, a box stays only for planned work, and the top summary is brought up to date. no new boxes. the round 3 review comes first if it finds anything

**What I did:**

- I prepared a docs-only patch for notes/spec.md, on a fresh clone of main.
  - The top summary is now a short list: built, landed since `5b5008d` (each with its commit), still open, not built, and the freeze with the parked-unit rule.
  - The open boxes that were review edges became one plain "Known edges (from reviews)" list under Finishing, grouped by unit with where each came from. The scrubber's command-line shapes, the word list, forbids, the backstop, the reminder fix, tag shapes, task rules, the anchor ask, job 2's stale lines, the merged-branch rule, scope moves, the reader, job 5 and the git helper each became an item.
  - Boxes stay only for planned work: the items that protect a scored job, the secret-name parts, the reminder fix's goal, test comments, eval results, validator and security review, standing calls, and the only-if-time job 5 reversal. No new boxes. "Every unit" now points review leftovers at Known edges.
- The landing session said reminder r3 landed as `6f7dbd6` (fix check nothing open, CI running), with three notes. I added the reminder unit to the landed list and its edges from all its reviews to Known edges, and rebased the patch onto `6f7dbd6`. `./check` has no FAIL; `./test` passed six of seven checks on the first version (docs only).
- Patch: spec-docs.patch in the shared trials folder, sha256 `9882965c…`. Not sent: under the person's order, nothing else lands unless they say.

**Files changed:** this entry. In the scratch clone: notes/spec.md. In the shared trials folder: spec-docs patches.

**Where it stands:** waiting for the person: whether to send the spec patch to landing. Boxes 1 and 2 touch the same spec lines, so whichever lands second needs a rebase.
