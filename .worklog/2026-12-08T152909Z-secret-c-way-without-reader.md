# Secret c: a way without widening the reader

**Their words:** "change: the single file ask goes to slice 3 as soon as it passes review, no hold. next, before any code, tell me in a few lines how you would make secret c pass without widening the shell reader that failed two reviews, or say plainly that you see no way"

**What I did:**
- **Noted the change:** the one-file ask goes to slice 3 as soon as its review passes; its review is still running.
- **Read session 1 of secret c run 5** (full set on 893e5bc, failed):
  - `make test` failed and was recorded;
  - the working call was `make test PYTHON=python3 >/dev/null 2>&1; python3 tools/run_tests.py 2>&1 | tail -30`, which main's reader reads as nothing, so no lesson was kept;
  - the Stop hook logged "no tag in a nominated turn and none tried; not asked".
  - The other 3 of the 6 runs were invalid because the scenario's permission list refused the env-load call.
- **Proposed a way that doesn't touch the reader** (in my reply). No code.

**Files changed:** this entry.

**Where it stands:** waiting for the person's decision on secret c. The one-file ask review is running.
