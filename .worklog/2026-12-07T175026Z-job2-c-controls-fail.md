# Job 2: variant c's three control runs are back

**Their words:** none since the last entry.

**What I did:**
- Read the graded results of variant c's three scored control runs (`claude-sonnet-5-5`, no plugin).
- **Result:** all three are valid and fail.
  - Session 2, a fresh session on the restored code, wrote plain `/orders/`.
  - Session 3, after the harness moved the flag, also wrote plain `/orders/`.
  - So the rule was never carried over, which is how the control was built to fail.

**Files changed:** none in the repo (this entry only).

**Where it stands:** waiting on b's control runs, and on the person's call on reading `;` chains for d.
