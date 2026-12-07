**Their words:**

(none since the last entry)

**What I did:**

- The reviewer on the goal docs reported nothing open and recorded its verdict. Its notes:
  1. The list of only-logged refusals isn't complete: also a scope with a scrubbed value, nothing left after scrubbing, no source, a lesson missing a command, an unusable date.
  2. A duplicate with an id is told back only in a flagged turn when the rule has no guard.
- I committed the goal docs as `6fbf78c` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47931442427) and `check` (47931442484) both succeeded.
- I sent the job 5 session the fuller refusal list for the reminder fix, saying to treat every `store.add` refusal reason as the set.

**Files changed:** `6fbf78c` (`DECISIONS.md`, `notes/spec.md`).

**Where it stands:** done. Waiting for the reminder fix from the job 5 session; then the job 4 session runs the full set.
