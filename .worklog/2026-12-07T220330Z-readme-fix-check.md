**Their words:**

(none since the last entry)

**What I did:**

- The README reviewer found 2 bugs, both claims the code doesn't back:
  1. "All the session-start checks share 5 seconds": the stale-line walk runs a second time for proposals with a fresh 5 s, so in a very slow repo the hook can pass its 10 s limit and Claude is told nothing at session start.
  2. A refused duplicate "ends with no rule and no ask": a duplicate of an unguarded rule in a flagged turn brings the guard ask.
- Its notes:
  1. The Network list leaves out the git user-name call.
  2. The `.lock` file appears in every project at the first session start.
  3. Job 4 also reads the last part of a `;` chain.
- I fixed both claims in `README.md` to match the code, and the Network list (note 1). The double walk itself is already on the Finishing list under "Job 5's edges".
- `./test` passed and `./check` has no FAIL. I started a fix check; it is still running.

**Files changed:** uncommitted: the README patch (`README.md`, `DECISIONS.md`, `notes/spec.md`, both manifests) plus my three README edits.

**Where it stands:** waiting for the fix check.
