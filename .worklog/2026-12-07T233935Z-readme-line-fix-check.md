**Their words:**

(none since the last entry)

**What I did:**

- The reviewer on the calls docs unit found 5 bugs, all in my rewritten README backstop line. It promised more than the code does:
  1. misplaced tags next to a valid closing tag;
  2. a duplicate of a guarded rule in a flagged turn;
  3. refused guard and end tags;
  4. a proposal blocking again after a block;
  5. a flagged turn's earlier-message tag getting only the plain ask.
- I rewrote the line as a list of what is told back, what is only logged, and the after-block exception, then started a fix check. `./test` passed and `./check` has no FAIL.
- The job 5 session handed over the end-ask patch (sha 9ec1985d…, on `febd6fe`), with expiry a 6/6, b 3/3 and c 3/3 on its tree, and proposals only for scope c and d. I queued it after this docs unit.
- I told that session the reader widening is the job 4 session's change.
- The job 4 session says its person holds the full set until both the anchor ask and its reader widening are on main. That matches my person's call; I'll tell it when both land.

**Files changed:** uncommitted: `README.md`, `DECISIONS.md`, `notes/spec.md`.

**Where it stands:** waiting for the fix check; then the end-ask patch, then the reader widening.
