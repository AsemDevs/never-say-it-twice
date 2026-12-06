**Their words:**

(none since the last entry: this reply was started by the reviewer's final report on the fail-closed fix)

**What I did:**

- The reviewer's final report repeated the same single finding: a session 1 path not starting with `/` didn't fail closed. It grepped every saved transcript and found only absolute `file_path`s. It said whether Claude Code expands `~` is unverified, and that the finding drops to a nit if deliberate path forms count as nits. It also repeated its three nits.
- With the tree released, I made the one-line fix: a session 1 Edit or Write counts as placed only if its raw `file_path` is absolute and normalises inside the trial; anything else makes the run invalid. Extended the regression test with the `~`, leading-space and relative forms, plus an absolute Write and Edit inside `packages/cli` that stay valid. Updated the README and DECISIONS sentences.
- `./test` passed. Started the reviewer, scoped to this change only, as the person asked.

**Files changed:** evals/grade.py, tests/test_evals_grade.py, evals/README.md, DECISIONS.md (uncommitted, with the rest of f).

**Where it stands:** not finished: waiting for the reviewer; then commit, push ("yes push") and f ×3 ("yes run f").
