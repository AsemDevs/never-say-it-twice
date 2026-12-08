**Their words:**

(none since the last entry)

**What I did:**

- The shell-block landing reviewer found 3 bypasses and 2 bugs, all by reading:
  1. A `cd` is never followed, across calls or in subshells. A write after `cd apps/api` misses its guard. A bare `cd` into the plugin's own rule folder now passes, which main denied.
  2. A heredoc-fed program (`python3 - <<'EOF'`, `git apply`, `patch`) writing the plugin's own rule file passes; main denied it.
  3. A guard with no literal folder (`**/migrations/**`, `*.lock`) blocks every tree write: `git checkout main`, `rm`, `mv`, `git restore`.
  4. `source`, `.`, `eval` and `bash -lc` make a read in the same call that names the guarded folder be denied.
  5. A bare `git clean -fd` passes any guard.
- The finishing session's last two fixes hold for their tested shapes.
- The unit has had three fix rounds there, so under the two-round rule I stopped it. I stashed it (the tree is back on `70165b5`) and told that session to wait for the person's call.

**Files changed:** none.

**Where it stands:** waiting for the person on shell-block. Queue: the handoff rewrite, spec boxes, then walk-budget (waiting on the person's confirmation).
