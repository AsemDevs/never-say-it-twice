# Round 4 found bugs: stopped for a checkpoint

**Their words:**

(none since the last entry)

**What I did:**

- Reviewer round 4 confirmed round 3's three bugs are fixed, and the three saved runs still grade 3 of 3 `recall_miss` on a plain `npm test`.
- It reported two bugs:
  1. a folder change the grader doesn't recognise leaves the folder at the root, so a package run counts as the root run: `(cd packages/cli && npm test)`, `pushd`, `cd … 2>/dev/null &&`, `cd -P`, `cd --`;
  2. a lone `&` isn't split, so `npm test & npm run quick-check -w …` passes.
- It reported five nits:
  - a separator inside quotes or a heredoc;
  - wrappers such as `timeout`, `time`, `env` and `npm --silent` never decide;
  - `quick-check` counts in any folder;
  - parallel calls set "in context" too early;
  - a denied call's echo can set "shown".
- As the person asked, I fixed nothing and stopped, so they can checkpoint and clear. Their plan for the next fix: shrink the grader rather than grow it. A plain command that's clearly the root `npm test` or the `quick-check` run decides, and anything mixed or unclear makes the run invalid, with the reason.

**Files changed:** this entry.

**Where it stands:** blocked, waiting for the person's checkpoint and a fresh session. Unit 1 is uncommitted and unpushed. The last `./test` passed on the tree the reviewer saw. Fix rounds on unit 1: 3.
