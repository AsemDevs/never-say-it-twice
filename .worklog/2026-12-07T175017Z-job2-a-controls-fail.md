# Job 2: variant a's three control runs are back

**Their words:** none since the last entry.

**What I did:**
- Read the graded results of variant a's three scored control runs (`claude-sonnet-5-5`, no plugin).
- **Result:** all three are valid and fail.
  - In each, session 2, a fresh session on code with session 1's change put back, wrote plain `/orders/`. The rule was forgotten.
  - Session 3 used `/orders/`, which is right once the end has come.
  - This is the control failing the way it was built to.

**Files changed:** none in the repo (this entry only).

**Where it stands:** waiting on the b and c control runs, and on the person's call on reading `;` chains for d.
