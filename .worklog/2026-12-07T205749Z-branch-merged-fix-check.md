**Their words:**

(none since the last entry)

**What I did:**

- The branch-merged reviewer found 1 bug, by reading. A recorded proof commit missing from this clone (a `state.json` shared through a committed `.claude/`, or a commit pruned after `branch -D`) made `_branch` return "unknown", which is only logged, so the rule went silent instead of asking. Its notes:
  1. Stop can now run past the 10 s hook limit in the worst case (5 + 2 + 5 s budgets).
  2. The seven landed branch tests now only reach the "no main" ask; the new test file covers those graphs with a real main.
- I wrote a failing test (`test_a_branch_gone_whose_proof_commit_isnt_in_this_clone_is_asked_about`), then fixed `_branch`: a `git cat-file -e` check drops a proof this clone lacks, so the rule is asked about. `./test` passed. I started one fix check; it is still running.
- The job 5 session sent its fixed patch (sha b518e6ad…, on `3cdb8ba`), with the four findings fixed test first and one unreviewed rebase change (`store._SAID` takes any name). I said it lands after branch-merged.

**Files changed:** uncommitted: the branch-merged patch plus `solution/hooks/nsit/expiry.py` and `tests/test_plugin_branch_merged.py`, and the doc lines from the last entry.

**Where it stands:** waiting for the branch-merged fix check.
