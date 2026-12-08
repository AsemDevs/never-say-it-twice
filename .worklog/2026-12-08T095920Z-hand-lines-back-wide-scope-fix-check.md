**Their words:**

(none since the last entry)

**What I did:**

- My reviewer on the hand-lines patch found 1 bug: `covers_the_project` skips root files, so a project with code at its root counts as covered by a subfolder scope. A `tests/**` rule could then propose removing a line the root code needs.
- Its notes:
  1. The dedupe change also lets near-copies of kept rules through.
  2. The file walk has no deadline or cap.
  3. The known-limit wording is now kept silently.
- I sent the bug and the notes back to the job 5 session and stashed the patch.
- The job 4 session sent the wide-scope ask, round 2 (sha 7fbca795…), with a regression test per bug. The ask now fires only for a plain single-glob `base/**` folder rule.
- I applied it on `0eb152c` and rewrote my DECISIONS bullet to match. `./test` passed. I started a fix check; it is still running.

**Files changed:** uncommitted: the wide-scope ask round 2 and its DECISIONS bullet. Stashed: hand-lines, and the first wide-scope patch.

**Where it stands:** waiting for the wide-scope fix check. Queue: the evals patch with the reader limit; hand-lines and the no-add tag come back later.
