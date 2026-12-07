**Their words:**

name scrub to finishing. yes runs call. haiku stays at the end, one plugin run per variant, smoke only, reported apart. update claude.md haiku. when job 5 lands, message the finishing session too

**What I did:**

- The job 4 session sent branch-merged rebased onto `3cdb8ba`. I checked the hash and applied it with `--3way` (13 files, clean).
- Recorded the person's calls:
  - DECISIONS "Runs while building": the final set is now required, 3 Sonnet plugin runs per variant for all six jobs once the queue has landed, with no more control runs, and a variant passes with 2 of 3. One Haiku plugin run per variant goes with it, smoke only, reported apart. DECISIONS "Evals" points there.
  - `CLAUDE.md`'s eval rule: Haiku runs with the final set only, as a smoke check.
  - `notes/spec.md` Finishing: the final-set item updated, and the source-name review's notes added as "The source name's cleaning order".
  - `reviewer.md`: re-added the `./check` line I had stashed with job 5.
- `./test` passed and `./check` has no FAIL. I started one reviewer on the branch-merged code; it is still running.
- Noted for later: when job 5 lands, message the finishing session too.

**Files changed:** uncommitted: the branch-merged patch (13 files), `DECISIONS.md`, `CLAUDE.md`, `notes/spec.md`, `.claude/agents/reviewer.md`.

**Where it stands:** waiting for the branch-merged reviewer.
