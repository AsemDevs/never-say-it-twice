**Their words:**

(none since the last entry)

**What I did:**

- The stale-half-lines landing reviewer found one bug (by reading).
  - A moved file's match skips a copy at the project root. With `docs/setup.md` at the root and `packages/ui/docs/setup.md` elsewhere, the deeper file is named as the one, and job 5 proposes the wrong path. Main named neither.
  - Its notes: the MAX_ITEMS cap can split a line's stale spans; raw ref names go into the reason unscrubbed; unchecked code spans count as still true.
- I stashed the patch and sent it back to the job 5 session for round 2, with the scenario and a regression-test request.
- I applied the stop-ask patch (sha edb027c0…, clean on `be6ffee`). I replaced the README bullet at line 176 with the job 4 session's text. `./test` passed.
- The job 5 session said its `./test` run in this checkout failed (1 failure, 3 errors). Both tests it named pass here when re-run, so its run most likely caught the patch half-applied. I asked it to test only in its own clone.
- I started the stop-ask landing reviewer; it is still running.

**Files changed:** none committed. Uncommitted: the stop-ask patch and the README bullet.

**Where it stands:** waiting for the stop-ask reviewer. Queue after it: the handoff rewrite, spec boxes, and stale-half-lines round 2 when it arrives.
