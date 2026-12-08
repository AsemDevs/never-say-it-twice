**Their words:** none since the last entry.

**What I did:**

- The anchor fix-check agent (briefed with `reviewer.md`) reported back. It told me:
  - Both fixes close the ignored-folder listing. It checked mixed-case keys, odd remote names, included and worktree config, a normal repo with no false alarm, and git before 2.44 emulated.
  - One bug is open, in older code rather than this unit: in `_branch` (expiry.py around line 306), `git cat-file -e <proof>^{commit}` in a partial clone fetches a commit the clone lacks, on git before 2.44 (Ubuntu 22.04 ships 2.34), where `GIT_NO_LAZY_FETCH` does nothing. It reproduced this by dropping the variable on git 2.55, and saw a new pack fetched.
  - Notes:
    - `remote.origin.promisor=false` counts as a partial clone;
    - on git 2.44+ the new test passes with either fix alone, so nothing pins the config check;
    - the DECISIONS line doesn't say other calls are unguarded on old git.
- The ignored-folder fix holds, but the same outcome (a fetch) is still reachable through another path. I stopped to ask the person rather than widen the fix on my own.

**Files changed:** this entry.

**Where it stands:** blocked, waiting for the person's call on how far the old-git guard should reach. The pre-check (round 3 or park) and the "fetch" reviewer line also wait on them.
