**Their words:**

(through a question) "Fix it here, round 3 (Recommended)", on the job 5 edit-proposal bug that came back in a second form.

last round on this one. if the fix check finds another shape, do not fix again: when the stale path does not stand alone on the line, name the line as stale and edit nothing

**What I did:**

- The round 2 fix check on job 5's `_apply` found the span itself inside a longer path earlier on the line (`./test` inside `./test-fast`, `src/index.ts` inside `web/src/index.ts`). That was the second round on the same problem, so I stopped and asked; the person chose a round 3 fix here.
- I wrote a test for both shapes, saw both fail, then made `_apply` match the span only where it stands alone (job 2's folder-check edges). When it doesn't stand alone, the proposal closes and nothing is edited. `./test` passed and `./check` has no FAIL.
- The person then made this the last round. I briefed the fix check with that call: a stale path that doesn't stand alone and so gets no edit isn't a finding; only a wrong edit to the person's file is. The fix check is still running.

**Files changed:** uncommitted: job 5 (33 files), my conflict resolution, and `proposals.py` and `tests/test_plugin_proposals.py` (rounds 2 and 3).

**Where it stands:** waiting for the round 3 fix check.
