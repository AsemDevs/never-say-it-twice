**Their words:**

(none since the last entry)

**What I did:**

- My reviewer on the wide-scope ask found 5 bugs, by reading:
  1. A fixed folder deeper than one level never fires.
  2. The narrower scope drops what follows the wildcard (`src/**/*.ts` offers `src/api/**`).
  3. A replace loses the rule's until, anchor and moment.
  4. With the end ask in the same block, two replaces of one rule lose one answer silently.
  5. A narrowed rule keeps its wide guard.
- Its notes: unscrubbed paths in the touched file, the cap treated as complete, and several globs collapsing to one.
- As with job 5's first review, I sent all of it back to the job 4 session for a fixed patch and stashed the patch and my DECISIONS line.
- Applied the job 5 session's hand-lines patch (sha 19b855d8…, clean on `0eb152c`). `./test` passed. I started a reviewer, pointed at the two changed tests and at job 5's own paths; it is still running.

**Files changed:** uncommitted: the hand-lines patch. Stashed: the wide-scope ask.

**Where it stands:** waiting for the hand-lines reviewer; then the evals patch with the reader limit; the wide-scope ask and the no-add tag come back later.
