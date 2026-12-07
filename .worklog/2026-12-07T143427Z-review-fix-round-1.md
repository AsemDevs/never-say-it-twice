**Their words:** none since the last entry (the reviewer reported).

**What I did:**

- The reviewer reported one bug, found by reading, and one note:
  - bug: a bare `not`, `can't` or `cannot` in the forbids list made tool swaps ("Use pnpm install, not npm install") and plain statements ("I can't run the tests here", "not staged for commit") count as forbidding. That brings back the guard ask and the backstop for how-to rules.
  - note: the forbids test applies to the whole turn, not to each rule.
- Fix round 1: I dropped the bare `not` and `can't`. `can't`, `cannot` and `could not` now count only after "we" or "you", and "use" can't sit between the negation and the verb. I pinned six such shapes as forbidding nothing. Measured again on all three sets: unchanged (19 of 20 blind keep-outs, 3 of 20 how-tos, nothing on the older sets).
- I updated DECISIONS to match, put the reviewer's note (and the "no git rebase" miss) on the spec's Finishing list, and added the approved Haiku line to CLAUDE.md's Evals bullet.
- `./test` passed. I started a fresh reviewer for the fix check; it's running.

**Files changed:** the plugin's nominate module, the nominate tests, DECISIONS.md, CLAUDE.md, the spec.

**Where it stands:** waiting for the fix check; then commit, push and CI.
